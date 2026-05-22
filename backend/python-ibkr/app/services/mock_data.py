from datetime import UTC, datetime, timedelta
from decimal import Decimal


def now() -> datetime:
    return datetime.now(tz=UTC)


def ibkr_status() -> dict:
    return {
        "environment": "paper",
        "connected": True,
        "authenticated": True,
        "message": "Debug mock: IBKR paper session placeholder.",
        "updated_at": now(),
    }


def account_summary(account_id: str = "DU0000000") -> dict:
    return {
        "account_id": account_id,
        "net_liquidation": Decimal("100000.00"),
        "cash_balance": Decimal("25000.00"),
        "buying_power": Decimal("50000.00"),
        "margin_used": Decimal("0.00"),
        "day_pnl": Decimal("123.45"),
        "unrealized_pnl": Decimal("456.78"),
        "realized_pnl": Decimal("0.00"),
        "currency": "USD",
        "source_updated_at": now(),
    }


def positions(account_id: str = "DU0000000") -> list[dict]:
    ts = now()
    return [
        {
            "account_id": account_id,
            "contract_id": "265598",
            "symbol": "AAPL",
            "asset_class": "STK",
            "quantity": Decimal("10"),
            "average_cost": Decimal("185.20"),
            "market_price": Decimal("191.12"),
            "market_value": Decimal("1911.20"),
            "unrealized_pnl": Decimal("59.20"),
            "day_pnl": Decimal("12.30"),
            "currency": "USD",
            "source_updated_at": ts,
        },
        {
            "account_id": account_id,
            "contract_id": "756733",
            "symbol": "SPY",
            "asset_class": "ETF",
            "quantity": Decimal("5"),
            "average_cost": Decimal("510.00"),
            "market_price": Decimal("522.40"),
            "market_value": Decimal("2612.00"),
            "unrealized_pnl": Decimal("62.00"),
            "day_pnl": Decimal("-4.50"),
            "currency": "USD",
            "source_updated_at": ts,
        },
    ]


def quote(contract_id: str, symbol: str) -> dict:
    symbol = symbol.upper()
    price_map = {
        "WDC": Decimal("66.42"),
        "IREN": Decimal("11.87"),
        "MSTR": Decimal("403.18"),
    }
    last_price = price_map.get(symbol, Decimal("191.12"))
    bid_price = last_price - Decimal("0.02")
    ask_price = last_price + Decimal("0.02")
    open_price = last_price - Decimal("1.10")
    high_price = last_price + Decimal("1.48")
    low_price = last_price - Decimal("1.72")
    previous_close = last_price - Decimal("0.86")
    return {
        "contract_id": contract_id,
        "symbol": symbol,
        "last_price": last_price,
        "bid_price": bid_price,
        "ask_price": ask_price,
        "open_price": open_price,
        "high_price": high_price,
        "low_price": low_price,
        "previous_close": previous_close,
        "change_percent": ((last_price - previous_close) / previous_close * Decimal("100")).quantize(Decimal("0.01")),
        "volume": 73210000 if symbol == "MSTR" else 18200000 if symbol == "WDC" else 12800000,
        "source_updated_at": now(),
    }


def candles(contract_id: str, symbol: str, timeframe: str = "1d") -> list[dict]:
    base = now().replace(hour=0, minute=0, second=0, microsecond=0)
    rows: list[dict] = []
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


def orders(account_id: str = "DU0000000") -> list[dict]:
    return [
        {
            "order_id": "readonly-1",
            "account_id": account_id,
            "symbol": "AAPL",
            "side": "BUY",
            "status": "Filled",
            "mode": "readonly",
            "updated_at": now(),
        }
    ]
