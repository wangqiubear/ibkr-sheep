from fastapi import APIRouter

from app.core.responses import ok

router = APIRouter()


@router.post("/login")
def login() -> dict:
    # 第一阶段先保留登录接口形态；正式账号安全在交付前完成。
    return ok({"user": {"username": "debug", "role": "admin"}})


@router.post("/logout")
def logout() -> dict:
    return ok({"logged_out": True})

