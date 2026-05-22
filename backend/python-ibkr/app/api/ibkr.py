from datetime import UTC, datetime

from fastapi import APIRouter

from app.core.config import settings
from app.core.responses import ok
from app.models.schemas import GatewaySessionRequest, IbkrStatus
from app.services.ibkr_client import ibkr_client

router = APIRouter()


@router.get("/status")
def status() -> dict:
    auth = ibkr_client.check_auth_status()
    return ok(IbkrStatus(
        environment=settings.ibkr_env,
        connected=auth["reachable"] and auth["connected"],
        authenticated=auth["authenticated"],
        has_session=auth.get("has_session", False),
        message=auth["message"],
        login_url=auth.get("login_url", ""),
        updated_at=datetime.now(tz=UTC),
    ))


@router.post("/auth/session")
def set_session(body: GatewaySessionRequest) -> dict:
    """提交 Gateway x-sess-uuid cookie 以激活 API 访问。

    cookie 仅保存在内存中，不会写入任何文件。
    """
    ibkr_client.set_gateway_session(body.session_cookie)
    auth = ibkr_client.check_auth_status()
    return ok({
        "accepted": True,
        "has_session": ibkr_client.has_session,
        "authenticated": auth["authenticated"],
        "message": auth["message"],
    })


@router.post("/reconnect")
def reconnect() -> dict:
    return ok({"requested": True, "message": "Reconnect placeholder accepted."})
