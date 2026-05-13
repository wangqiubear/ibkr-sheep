from fastapi import APIRouter

from app.core.responses import ok
from app.models.schemas import IbkrStatus
from app.services import mock_data

router = APIRouter()


@router.get("/status")
def status() -> dict:
    return ok(IbkrStatus(**mock_data.ibkr_status()))


@router.post("/reconnect")
def reconnect() -> dict:
    # 真实重连逻辑由后续 IBKR adapter 完成；当前只保留接口。
    return ok({"requested": True, "message": "Reconnect placeholder accepted."})

