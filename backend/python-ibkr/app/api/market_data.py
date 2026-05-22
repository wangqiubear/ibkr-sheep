from fastapi import APIRouter, Query

from app.core.responses import ok
from app.models.schemas import Candle, Quote
from app.services import mock_data
from app.services.ibkr_client import fallback_history_mock, ibkr_client

router = APIRouter()


@router.get("/contracts/search")
def search_contracts(q: str = Query(default="AAPL")) -> dict:
    symbol = q.strip().upper()
    if not symbol:
        return ok([])

    try:
        results = ibkr_client.search_contracts(symbol)
        if results:
            return ok(results)
    except Exception:
        pass

    fallback_contracts = {
        "WDC": "173152",
        "IREN": "606941",
        "MSTR": "472049",
    }

    return ok(
        [
            {
                "contract_id": fallback_contracts.get(symbol, "756733"),
                "symbol": symbol,
                "asset_class": "STK" if symbol != "SPY" else "ETF",
                "exchange": "SMART",
                "currency": "USD",
            }
        ]
    )


@router.get("/market-data/{contract_id}/quote")
def get_quote(contract_id: str, symbol: str = Query(default="AAPL")) -> dict:
    try:
        real_quote = ibkr_client.quote_snapshot(contract_id, symbol)
        if real_quote:
            return ok(Quote(**real_quote))
    except Exception:
        pass

    return ok(Quote(**mock_data.quote(contract_id, symbol)))


@router.get("/market-data/{contract_id}/candles")
def get_candles(
    contract_id: str,
    symbol: str = Query(default="AAPL"),
    timeframe: str = Query(default="1d"),
    period: str | None = Query(default=None),
    bar: str | None = Query(default=None),
) -> dict:
    rows = []
    try:
        rows = ibkr_client.historical_candles(
            contract_id,
            symbol,
            timeframe,
            period=period,
            bar=bar,
        )
    except Exception:
        rows = []

    if not rows:
        rows = fallback_history_mock(contract_id, symbol, timeframe)

    return ok([Candle(**item) for item in rows])
