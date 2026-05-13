from fastapi import APIRouter

from app.core.responses import fail, ok
from app.models.schemas import OrderStatus
from app.services import mock_data

router = APIRouter()


@router.get("/orders")
def list_orders() -> dict:
    return ok([OrderStatus(**item) for item in mock_data.orders()])


@router.get("/orders/{order_id}")
def get_order(order_id: str) -> dict:
    data = mock_data.orders()[0] | {"order_id": order_id}
    return ok(OrderStatus(**data))


@router.post("/orders/preview")
def preview_order() -> dict:
    return fail("ORDER_DISABLED_PHASE_1", "第一阶段不启用订单预览。")


@router.post("/orders")
def submit_order() -> dict:
    return fail("ORDER_DISABLED_PHASE_1", "第一阶段不存在任何真实下单路径。")


@router.post("/orders/{order_id}/cancel")
def cancel_order(order_id: str) -> dict:
    return fail("ORDER_CANCEL_DISABLED_PHASE_1", f"第一阶段不启用撤单：{order_id}")


@router.get("/trade-change-logs")
def trade_change_logs() -> dict:
    return ok([])


@router.get("/audit-logs")
def audit_logs() -> dict:
    return ok([])


@router.get("/conditional-orders")
def conditional_orders() -> dict:
    return ok([])


@router.post("/conditional-orders")
def create_conditional_order() -> dict:
    return fail("CONDITION_DISABLED_PHASE_1", "第一阶段条件单只保留接口，不启用创建。")


@router.get("/rules")
def rules() -> dict:
    return ok([])


@router.get("/rules/{rule_id}/signals")
def rule_signals(rule_id: str) -> dict:
    return ok({"rule_id": rule_id, "signals": []})

