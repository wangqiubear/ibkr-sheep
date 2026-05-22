import logging

from fastapi import APIRouter

from app.core.responses import ok
from app.models.schemas import AccountSummary, Position
from app.services import mock_data
from app.services.ibkr_client import ibkr_client

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("")
def list_accounts() -> dict:
    try:
        accounts = ibkr_client.list_accounts()
        if accounts:
            return ok(accounts)
    except Exception as exc:
        logger.warning("IBKR list_accounts failed: %s", exc)

    return ok([{"account_id": "DU0000000", "alias": "Paper Account"}])


@router.get("/{account_id}/summary")
def get_summary(account_id: str) -> dict:
    try:
        summary = ibkr_client.account_summary(account_id)
        if summary:
            return ok(AccountSummary(**summary))
    except Exception as exc:
        logger.warning("IBKR account_summary(%s) failed: %s", account_id, exc)

    return ok(AccountSummary(**mock_data.account_summary(account_id)))


@router.get("/{account_id}/positions")
def get_positions(account_id: str) -> dict:
    try:
        positions = ibkr_client.positions(account_id)
        if positions:
            return ok([Position(**item) for item in positions])
    except Exception as exc:
        logger.warning("IBKR positions(%s) failed: %s", account_id, exc)

    return ok([Position(**item) for item in mock_data.positions(account_id)])


@router.get("/{account_id}/change-logs")
def get_change_logs(account_id: str) -> dict:
    return ok(
        [
            {
                "account_id": account_id,
                "change_type": "snapshot",
                "summary": "Debug mock account snapshot generated.",
            }
        ]
    )
