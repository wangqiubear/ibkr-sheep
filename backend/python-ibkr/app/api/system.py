from fastapi import APIRouter

from app.core.config import settings
from app.core.responses import ok

router = APIRouter(tags=["system"])


@router.get("/health")
def health() -> dict:
    return ok(
        {
            "service": "python-ibkr",
            "environment": settings.app_env,
            "phase": "phase-1-info-display",
            "live_trading_enabled": settings.enable_live_trading,
        }
    )

