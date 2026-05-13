from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import accounts, auth, ibkr, market_data, orders, system
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(
        title="IBKR Sheep API",
        version="0.1.0",
        description="第一阶段：IBKR 信息展示 API，不包含任何真实下单路径。",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(system.router)
    app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
    app.include_router(ibkr.router, prefix="/api/ibkr", tags=["ibkr"])
    app.include_router(accounts.router, prefix="/api/accounts", tags=["accounts"])
    app.include_router(market_data.router, prefix="/api", tags=["market-data"])
    app.include_router(orders.router, prefix="/api", tags=["orders"])

    return app


app = create_app()

