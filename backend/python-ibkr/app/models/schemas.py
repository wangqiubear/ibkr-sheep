from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class IbkrStatus(BaseModel):
    environment: Literal["paper", "live"]
    connected: bool
    authenticated: bool
    has_session: bool = False
    message: str
    login_url: str = ""
    updated_at: datetime


class GatewaySessionRequest(BaseModel):
    session_cookie: str


class AccountSummary(BaseModel):
    account_id: str
    net_liquidation: Decimal
    cash_balance: Decimal
    buying_power: Decimal
    margin_used: Decimal
    day_pnl: Decimal
    unrealized_pnl: Decimal
    realized_pnl: Decimal
    currency: str
    source_updated_at: datetime


class Position(BaseModel):
    account_id: str
    contract_id: str
    symbol: str
    asset_class: Literal["STK", "ETF"]
    quantity: Decimal
    average_cost: Decimal
    market_price: Decimal
    market_value: Decimal
    unrealized_pnl: Decimal
    day_pnl: Decimal
    currency: str
    source_updated_at: datetime


class Quote(BaseModel):
    contract_id: str
    symbol: str
    last_price: Decimal
    bid_price: Decimal
    ask_price: Decimal
    open_price: Decimal
    high_price: Decimal
    low_price: Decimal
    previous_close: Decimal
    change_percent: Decimal
    volume: int
    source_updated_at: datetime


class Candle(BaseModel):
    contract_id: str
    symbol: str
    timeframe: str
    open_price: Decimal
    high_price: Decimal
    low_price: Decimal
    close_price: Decimal
    volume: int
    candle_time: datetime


class OrderStatus(BaseModel):
    order_id: str
    account_id: str
    symbol: str
    side: Literal["BUY", "SELL"]
    status: str
    mode: Literal["readonly", "paper", "live"]
    updated_at: datetime

