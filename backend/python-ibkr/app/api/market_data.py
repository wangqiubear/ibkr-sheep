from fastapi import APIRouter, Query

from app.core.responses import ok
from app.models.schemas import Candle, Quote
from app.services import mock_data

router = APIRouter()


@router.get("/contracts/search")
def search_contracts(q: str = Query(default="AAPL")) -> dict:
    symbol = q.upper()
    return ok(
        [
            {
                "contract_id": "265598" if symbol == "AAPL" else "756733",
                "symbol": symbol,
                "asset_class": "STK" if symbol != "SPY" else "ETF",
                "exchange": "SMART",
                "currency": "USD",
            }
        ]
    )


@router.get("/market-data/{contract_id}/quote")
def get_quote(contract_id: str, symbol: str = Query(default="AAPL")) -> dict:
    return ok(Quote(**mock_data.quote(contract_id, symbol)))


@router.get("/market-data/{contract_id}/candles")
def get_candles(
    contract_id: str,
    symbol: str = Query(default="AAPL"),
    timeframe: str = Query(default="1d"),
) -> dict:
    # Python 负责提供统一 API；K 线聚合和周期转换由 Go 服务承接。
    rows = mock_data.candles(contract_id, symbol, timeframe)
    return ok([Candle(**item) for item in rows])

