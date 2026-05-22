from __future__ import annotations

import logging
import ssl
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from functools import wraps
from typing import Any, Callable

import httpx

from app.core.config import settings
from app.services.gateway_manager import gateway_manager

logger = logging.getLogger(__name__)


def _retry_on_transient(
    max_retries: int = 3,
    backoff_base: float = 1.0,
):
    """对瞬态网络错误进行有限重试，不重试 4xx/5xx 业务错误。"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exc: Exception | None = None
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except (httpx.ConnectError, httpx.RemoteProtocolError, httpx.ReadError) as exc:
                    last_exc = exc
                    if attempt < max_retries:
                        wait = backoff_base * (2 ** attempt)
                        logger.debug("Transient error on %s (attempt %d/%d), retrying in %.1fs: %s",
                                     func.__name__, attempt + 1, max_retries, wait, exc)
                        time.sleep(wait)
                    else:
                        raise
            raise last_exc  # type: ignore[misc]
        return wrapper
    return decorator


@dataclass(frozen=True)
class HistoryWindow:
    period: str
    bar: str


def _normalize_base_url(base_url: str) -> str:
    return base_url.rstrip("/")


def _should_disable_ssl_verify(base_url: str) -> bool:
    lowered = base_url.lower()
    return "localhost" in lowered or "127.0.0.1" in lowered or "::1" in lowered


def _to_decimal(value: Any) -> Decimal:
    if value is None:
        return Decimal("0")
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def _to_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    if value is None:
        return datetime.now(tz=UTC)

    if isinstance(value, (int, float)):
        seconds = float(value)
        if seconds > 10**12:
            seconds /= 1000.0
        elif seconds > 10**11:
            seconds /= 1000.0
        return datetime.fromtimestamp(seconds, tz=UTC)

    if isinstance(value, str):
        text = value.strip()
        if not text:
            return datetime.now(tz=UTC)
        if text.isdigit():
            return _to_datetime(int(text))
        try:
            return datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return datetime.now(tz=UTC)

    return datetime.now(tz=UTC)


def _extract_rows(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [row for row in payload if isinstance(row, dict)]

    if isinstance(payload, dict):
        for key in ("data", "bars", "results", "candles", "history"):
            value = payload.get(key)
            if isinstance(value, list):
                return [row for row in value if isinstance(row, dict)]

        if any(key in payload for key in ("o", "h", "l", "c", "t")):
            return [payload]

    raise ValueError("Unexpected IBKR history payload shape.")


def _resolve_history_window(timeframe: str, period: str | None, bar: str | None) -> HistoryWindow:
    if period and bar:
        return HistoryWindow(period=period, bar=bar)

    normalized = timeframe.lower()
    if normalized in {"1d", "day", "intraday"}:
        return HistoryWindow(period="1d", bar="30min")
    if normalized in {"1w", "week"}:
        return HistoryWindow(period="1w", bar="1d")
    if normalized in {"1m", "month"}:
        return HistoryWindow(period="1m", bar="1d")

    return HistoryWindow(period="1m", bar="1d")


def _build_http_client() -> httpx.Client:
    base_url = _normalize_base_url(settings.ibkr_api_base_url)
    verify = not _should_disable_ssl_verify(base_url)
    limits = httpx.Limits(max_keepalive_connections=2, max_connections=10)
    if not verify:
        ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        ssl_context.minimum_version = ssl.TLSVersion.MINIMUM_SUPPORTED
        ssl_context.maximum_version = ssl.TLSVersion.MAXIMUM_SUPPORTED
        verify = ssl_context  # type: ignore[assignment]
    return httpx.Client(
        base_url=base_url,
        timeout=settings.ibkr_api_timeout_seconds,
        verify=verify,
        follow_redirects=False,
        http2=False,
        limits=limits,
    )


class IBKRClient:
    def __init__(self) -> None:
        self._client: httpx.Client | None = None
        self._session_cookie: str | None = None  # 内存中的 Gateway 会话，不落盘

    def _available(self) -> bool:
        return bool(settings.ibkr_api_base_url.strip())

    @property
    def has_session(self) -> bool:
        return bool(self._session_cookie)

    def set_gateway_session(self, cookie_value: str) -> None:
        """设置 Gateway 的 x-sess-uuid 会话 cookie（仅内存）。"""
        self._session_cookie = cookie_value.strip() or None
        if self._client is not None:
            self._client.cookies.set("x-sess-uuid", self._session_cookie, domain="127.0.0.1")
            logger.info("Gateway 会话已更新。")
        else:
            logger.info("Gateway 会话已记录（将在下次请求时生效）。")

    def _get_client(self) -> httpx.Client:
        if self._client is None:
            self._client = _build_http_client()
            if self._session_cookie:
                self._client.cookies.set("x-sess-uuid", self._session_cookie, domain="127.0.0.1")
        return self._client

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
        self._session_cookie = None

    def _extract_amount(self, value: Any) -> Decimal:
        """IBKR 可能返回裸数字或 {amount, currency} 对象。"""
        if value is None:
            return Decimal("0")
        if isinstance(value, (int, float, Decimal)):
            return Decimal(str(value))
        if isinstance(value, dict):
            return _to_decimal(value.get("amount", value.get("value", 0)))
        return _to_decimal(value)

    def check_auth_status(self) -> dict[str, Any]:
        """探测 Gateway 连通性与 IBKR 认证状态。

        如果已设置内存会话 cookie，用它来查询认证状态；
        否则仅做可达性检查，提示用户在浏览器完成 IBKR 登录。
        """
        login_url = gateway_manager.login_url

        if not self._available():
            return {
                "reachable": False,
                "authenticated": False,
                "connected": False,
                "has_session": self.has_session,
                "login_url": login_url,
                "message": "IBKR Gateway URL 未配置，请在 .env 中设置 IBKR_API_BASE_URL。",
            }

        client = self._get_client()

        # 1) 先确认 Gateway 进程可达
        try:
            probe = client.get("/")
        except httpx.ConnectError:
            return {
                "reachable": False,
                "authenticated": False,
                "connected": False,
                "has_session": self.has_session,
                "login_url": login_url,
                "message": "无法连接 Gateway，请确认 Gateway 已启动。",
            }
        except Exception as exc:
            logger.warning("Gateway probe failed: %s", exc)
            return {
                "reachable": False,
                "authenticated": False,
                "connected": False,
                "has_session": self.has_session,
                "login_url": login_url,
                "message": f"Gateway 探测异常: {exc}",
            }

        # 2) Gateway 可达，检查 IBKR 认证状态
        try:
            resp = client.get("/v1/api/iserver/auth/status")
            if resp.status_code < 400:
                data = resp.json()
                authenticated = bool(data.get("authenticated", False))
                connected = bool(data.get("connected", False))
                if authenticated:
                    return {
                        "reachable": True,
                        "authenticated": True,
                        "connected": connected,
                        "has_session": self.has_session,
                        "login_url": login_url,
                        "message": "IBKR 认证已完成，数据接口可用。",
                    }
                msg = (
                    "已设置 Gateway 会话但尚未认证，请确认浏览器已登录。"
                    if self.has_session
                    else f"请在浏览器中打开 {login_url} 完成 IBKR 登录，然后将 x-sess-uuid cookie 粘贴到设置页。"
                )
                return {
                    "reachable": True,
                    "authenticated": False,
                    "connected": False,
                    "has_session": self.has_session,
                    "login_url": login_url,
                    "message": msg,
                }
        except Exception:
            pass

        return {
            "reachable": True,
            "authenticated": False,
            "connected": False,
            "has_session": self.has_session,
            "login_url": login_url,
            "message": f"Gateway 可达。请在浏览器中打开 {login_url} 完成登录，然后将 x-sess-uuid cookie 提交到 /api/ibkr/auth/session。",
        }

    def authenticate(self) -> bool:
        """检测当前内存会话是否已在 Gateway 通过认证。

        如果已通过 set_gateway_session() 设置了会话 cookie，
        则向 Gateway 查询该会话的认证状态。返回 True 表示可用。
        """
        if not self._available() or not self._session_cookie:
            return False

        client = self._get_client()
        try:
            resp = client.get("/v1/api/iserver/auth/status")
            if resp.status_code == 200:
                data = resp.json()
                if data.get("authenticated"):
                    return True
        except Exception:
            pass
        return False

    @_retry_on_transient()
    def list_accounts(self) -> list[dict[str, Any]]:
        """从 IBKR 获取账户列表。"""
        if not self._available():
            return []

        resp = self._get_client().get("/v1/api/portfolio/accounts")
        resp.raise_for_status()
        payload = resp.json()
        if isinstance(payload, list):
            return [
                {
                    "account_id": item.get("accountId", item.get("account_id", "")),
                    "alias": item.get("accountTitle", item.get("alias", "")),
                }
                for item in payload
                if isinstance(item, dict)
            ]
        return []

    @_retry_on_transient()
    def account_summary(self, account_id: str) -> dict[str, Any] | None:
        """从 IBKR 获取账户摘要。

        IBKR v1 API 返回格式为每字段 {amount, currency, value, ...}。
        """
        if not self._available():
            return None

        resp = self._get_client().get(f"/v1/api/portfolio/{account_id}/summary")
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, dict):
            return None

        def _field_amount(key: str) -> Decimal:
            field = data.get(key)
            if isinstance(field, dict):
                return _to_decimal(field.get("amount", 0))
            return Decimal("0")

        def _field_currency(key: str, default: str = "USD") -> str:
            field = data.get(key)
            if isinstance(field, dict):
                return str(field.get("currency") or default)
            return default

        net_liq = _field_amount("netliquidation")
        cash = _field_amount("totalcashvalue")
        buying_power = _field_amount("buyingpower")
        available = _field_amount("availablefunds")
        excess_liq = _field_amount("excessliquidity")
        equity_with_loan = _field_amount("equitywithloanvalue")
        gross_position = _field_amount("grosspositionvalue")
        init_margin = _field_amount("initmarginreq")
        maint_margin = _field_amount("maintmarginreq")
        sma = _field_amount("sma")
        currency = _field_currency("netliquidation")

        # P&L 通过计算得出（IBKR v1 summary 不直接提供）
        return {
            "account_id": account_id,
            "net_liquidation": net_liq,
            "cash_balance": cash,
            "buying_power": buying_power,
            "available_funds": available,
            "excess_liquidity": excess_liq,
            "equity_with_loan": equity_with_loan,
            "gross_position_value": gross_position,
            "init_margin_req": init_margin,
            "maint_margin_req": maint_margin,
            "sma": sma,
            "margin_used": Decimal("0"),
            "day_pnl": Decimal("0"),
            "unrealized_pnl": Decimal("0"),
            "realized_pnl": Decimal("0"),
            "currency": currency,
            "source_updated_at": datetime.now(tz=UTC),
        }

    @_retry_on_transient()
    def positions(self, account_id: str) -> list[dict[str, Any]]:
        """从 IBKR 获取持仓列表。"""
        if not self._available():
            return []

        resp = self._get_client().get(f"/v1/api/portfolio/{account_id}/positions/0")
        resp.raise_for_status()
        payload = resp.json()
        if not isinstance(payload, list):
            return []

        results: list[dict[str, Any]] = []
        ts = datetime.now(tz=UTC)
        for item in payload:
            if not isinstance(item, dict):
                continue
            conid = item.get("conid") or item.get("contract_id")
            if conid is None:
                continue
            symbol = item.get("ticker") or item.get("contractDesc") or item.get("symbol", "")
            quantity = _to_decimal(item.get("position", item.get("quantity", 0)))
            avg_cost = _to_decimal(item.get("avgCost", item.get("average_cost", 0)))
            mkt_price = _to_decimal(item.get("mktPrice", item.get("market_price", 0)))
            mkt_value = _to_decimal(item.get("mktValue", item.get("market_value", 0)))
            unrealized = _to_decimal(item.get("unrealizedPnl", item.get("unrealized_pnl", 0)))
            day_pnl = _to_decimal(item.get("dayPnl", item.get("day_pnl", 0)))

            results.append({
                "account_id": account_id,
                "contract_id": str(conid),
                "symbol": str(symbol).upper(),
                "asset_class": str(item.get("assetClass", "STK")),
                "quantity": quantity,
                "average_cost": avg_cost,
                "market_price": mkt_price,
                "market_value": mkt_value,
                "unrealized_pnl": unrealized,
                "day_pnl": day_pnl,
                "currency": item.get("currency", "USD"),
                "source_updated_at": ts,
            })

        return results

    def search_contracts(self, symbol: str, sec_type: str = "STK") -> list[dict[str, Any]]:
        if not self._available():
            return []

        response = self._get_client().get(
            "/v1/api/iserver/secdef/search",
            params={"symbol": symbol.upper(), "secType": sec_type},
        )
        response.raise_for_status()
        payload = response.json()
        rows = _extract_rows(payload)

        results: list[dict[str, Any]] = []
        for item in rows:
            conid = item.get("conid") or item.get("contract_id")
            if conid is None:
                continue
            asset_class = item.get("secType") or item.get("assetClass") or sec_type
            results.append(
                {
                    "contract_id": str(conid),
                    "symbol": item.get("symbol", symbol.upper()),
                    "asset_class": asset_class,
                    "exchange": item.get("exchange", "SMART"),
                    "currency": item.get("currency", "USD"),
                }
            )

        return results

    def _ensure_marketdata_ready(self) -> None:
        if not self._available():
            return

        client = self._get_client()
        try:
            client.get("/v1/api/iserver/accounts").raise_for_status()
        except Exception:
            return

    def _snapshot_payload(self, contract_id: str) -> list[dict[str, Any]]:
        client = self._get_client()
        response = client.get(
            "/v1/api/iserver/marketdata/snapshot",
            params={
                "conids": contract_id,
                "fields": "31,84,86,88,7295",
            },
        )
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, list):
            return [row for row in payload if isinstance(row, dict)]
        if isinstance(payload, dict):
            data = payload.get("data")
            if isinstance(data, list):
                return [row for row in data if isinstance(row, dict)]
            if any(key in payload for key in ("31", "84", "86", "88")):
                return [payload]
        return []

    def quote_snapshot(self, contract_id: str, symbol: str) -> dict[str, Any] | None:
        if not self._available():
            return None

        self._ensure_marketdata_ready()

        rows = self._snapshot_payload(contract_id)
        if not rows:
            rows = self._snapshot_payload(contract_id)
        if not rows:
            return None

        item = rows[0]
        last_price = item.get("31") or item.get("last") or item.get("lastPrice")
        bid_price = item.get("84") or item.get("bid") or last_price
        ask_price = item.get("86") or item.get("ask") or last_price
        volume = item.get("88") or item.get("volume") or 0

        if last_price is None:
            return None

        last_decimal = _to_decimal(last_price)
        bid_decimal = _to_decimal(bid_price)
        ask_decimal = _to_decimal(ask_price)
        # IBKR field 7295 = previous close (unadjusted)
        prev_close = item.get("7295") or item.get("close") or item.get("previousClose") or item.get("prevClose")
        prev_close_decimal = _to_decimal(prev_close) if prev_close is not None else last_decimal

        return {
            "contract_id": contract_id,
            "symbol": symbol.upper(),
            "last_price": last_decimal,
            "bid_price": bid_decimal,
            "ask_price": ask_decimal,
            "open_price": _to_decimal(item.get("open") or last_decimal),
            "high_price": _to_decimal(item.get("high") or last_decimal),
            "low_price": _to_decimal(item.get("low") or last_decimal),
            "previous_close": prev_close_decimal,
            "change_percent": (
                ((last_decimal - prev_close_decimal) / prev_close_decimal) * Decimal("100")
                if prev_close_decimal
                else Decimal("0")
            ),
            "volume": int(volume or 0),
            "source_updated_at": _to_datetime(item.get("updated") or item.get("t")),
        }

    def historical_candles(
        self,
        contract_id: str,
        symbol: str,
        timeframe: str = "1d",
        *,
        exchange: str = "SMART",
        period: str | None = None,
        bar: str | None = None,
    ) -> list[dict[str, Any]]:
        if not self._available():
            return []

        window = _resolve_history_window(timeframe, period, bar)
        response = self._get_client().get(
            "/v1/api/iserver/marketdata/history",
            params={
                "conid": contract_id,
                "exchange": exchange,
                "period": window.period,
                "bar": window.bar,
                "outsideRth": "true",
                "useRTH": "0",
            },
        )
        response.raise_for_status()
        payload = response.json()
        rows = _extract_rows(payload)

        candles: list[dict[str, Any]] = []
        for item in rows:
            timestamp = item.get("t") or item.get("time") or item.get("date")
            candle_time = _to_datetime(timestamp)
            open_price = item.get("o", item.get("open"))
            high_price = item.get("h", item.get("high"))
            low_price = item.get("l", item.get("low"))
            close_price = item.get("c", item.get("close"))

            if open_price is None or high_price is None or low_price is None or close_price is None:
                continue

            candles.append(
                {
                    "contract_id": contract_id,
                    "symbol": symbol.upper(),
                    "timeframe": timeframe,
                    "open_price": _to_decimal(open_price),
                    "high_price": _to_decimal(high_price),
                    "low_price": _to_decimal(low_price),
                    "close_price": _to_decimal(close_price),
                    "volume": int(item.get("v", item.get("volume", 0)) or 0),
                    "candle_time": candle_time,
                }
            )

        return candles


ibkr_client = IBKRClient()


def fallback_history_mock(
    contract_id: str,
    symbol: str,
    timeframe: str,
) -> list[dict[str, Any]]:
    base = datetime.now(tz=UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    rows: list[dict[str, Any]] = []
    price = Decimal("185.00")
    for index in range(30):
        open_price = price + Decimal(index) * Decimal("0.45")
        close_price = open_price + Decimal("0.35")
        rows.append(
            {
                "contract_id": contract_id,
                "symbol": symbol.upper(),
                "timeframe": timeframe,
                "open_price": open_price,
                "high_price": close_price + Decimal("1.20"),
                "low_price": open_price - Decimal("0.90"),
                "close_price": close_price,
                "volume": 1000000 + index * 12500,
                "candle_time": base - timedelta(days=29 - index),
            }
        )
    return rows
