from datetime import UTC, datetime

from fastapi import APIRouter

from app.core.config import settings
from app.core.responses import ok
from app.models.schemas import IbkrStatus
from app.services.ibkr_client import ibkr_client

router = APIRouter()


@router.get("/status")
def status() -> dict:
    auth = ibkr_client.check_auth_status()
    return ok(IbkrStatus(
        environment=settings.ibkr_env,
        connected=auth["reachable"] and auth["connected"],
        authenticated=auth["authenticated"],
        message=auth["message"],
        login_url=auth.get("login_url", ""),
        updated_at=datetime.now(tz=UTC),
    ))


@router.post("/reconnect")
def reconnect() -> dict:
    return ok({"requested": True, "message": "Reconnect placeholder accepted."})
