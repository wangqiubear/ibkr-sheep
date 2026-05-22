import logging

from fastapi import APIRouter

from app.core.responses import ok
from app.models.schemas import AccountSummary, Position
from app.services import mock_data
from app.services.go_client import go_client
from app.services.ibkr_client import ibkr_client

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("")
def list_accounts() -> dict:
    try:
        accounts = ibkr_client.list_accounts()
        if accounts:
            return ok(accounts)
    except Exception as exc:
        logger.warning("IBKR list_accounts failed: %s", exc)

    return ok([{"account_id": "DU0000000", "alias": "Paper Account"}])


@router.get("/{account_id}/summary")
def get_summary(account_id: str) -> dict:
    try:
        summary = ibkr_client.account_summary(account_id)
        if summary:
            return ok(AccountSummary(**summary))
    except Exception as exc:
        logger.warning("IBKR account_summary(%s) failed: %s", account_id, exc)

    return ok(AccountSummary(**mock_data.account_summary(account_id)))


def _to_float(value: object) -> float:
    """Decimal / str / int → float，用于 JSON 序列化。"""
    from decimal import Decimal
    if isinstance(value, Decimal):
        return float(value)
    return float(str(value))


@router.get("/{account_id}/positions")
def get_positions(account_id: str) -> dict:
    try:
        raw = ibkr_client.positions(account_id)
        if raw:
            # 收集行情快照（获取 previous_close），只负责从 IBKR 拉取原始数据
            quotes: list[dict] = []
            for pos in raw:
                try:
                    q = ibkr_client.quote_snapshot(pos["contract_id"], pos["symbol"])
                    if q:
                        quotes.append({
                            "symbol": pos["symbol"],
                            "previous_close": _to_float(q.get("previous_close", 0) or 0),
                        })
                except Exception:
                    quotes.append({"symbol": pos["symbol"], "previous_close": 0})

            # 所有计算逻辑交给 Go Analysis 服务
            _numeric_fields = {"quantity", "average_cost", "market_price", "market_value", "unrealized_pnl", "day_pnl"}
            _skip_fields = {"source_updated_at"}
            raw_floats = [
                {k: _to_float(v) if k in _numeric_fields else v
                 for k, v in p.items() if k not in _skip_fields}
                for p in raw
            ]
            enriched = go_client.enrich_positions(raw_floats, quotes)
            # 补回 Go 不需要但前端需要的元数据字段
            _ts_map = {p["contract_id"]: p.get("source_updated_at") for p in raw}
            for item in enriched:
                item.setdefault("source_updated_at", _ts_map.get(item.get("contract_id")))
            return ok([Position(**item) for item in enriched])
    except Exception as exc:
        logger.warning("IBKR positions(%s) failed: %s", account_id, exc)

    return ok([Position(**item) for item in mock_data.positions(account_id)])


@router.get("/{account_id}/change-logs")
def get_change_logs(account_id: str) -> dict:
    return ok(
        [
            {
                "account_id": account_id,
                "change_type": "snapshot",
                "summary": "Debug mock account snapshot generated.",
            }
        ]
    )
