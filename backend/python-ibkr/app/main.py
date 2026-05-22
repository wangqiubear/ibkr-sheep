import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import accounts, auth, ibkr, market_data, orders, system
from app.core.config import settings
from app.services.gateway_manager import gateway_manager

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.auto_start_gateway and settings.ibkr_api_base_url.strip():
        logger.info("Auto-starting IBKR Gateway...")
        if gateway_manager.start():
            ready = gateway_manager.wait_ready()
            if ready["reachable"]:
                logger.info("Gateway is ready. Open %s to complete IBKR login.", gateway_manager.login_url)
                from app.services.ibkr_client import ibkr_client
                authenticated = ibkr_client.authenticate()
                if authenticated:
                    logger.info("Gateway API 认证成功，数据接口已就绪。")
                else:
                    logger.info("Gateway API 未认证，请在浏览器中登录或配置 IBKR_USERNAME/IBKR_PASSWORD。")
            else:
                logger.warning("Gateway started but not reachable: %s", ready.get("message"))
        else:
            logger.warning("Failed to start Gateway.")
    yield
    if gateway_manager.is_running():
        logger.info("Shutting down IBKR Gateway...")
        gateway_manager.stop()


def create_app() -> FastAPI:
    app = FastAPI(
        title="IBKR Sheep API",
        version="0.1.0",
        description="第一阶段：IBKR 信息展示 API，不包含任何真实下单路径。",
        lifespan=lifespan,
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
