from fastapi import APIRouter

from app.core.responses import ok
from app.models.schemas import AccountSummary, Position
from app.services import mock_data

router = APIRouter()


@router.get("")
def list_accounts() -> dict:
    return ok([{"account_id": "DU0000000", "alias": "Paper Account"}])


@router.get("/{account_id}/summary")
def get_summary(account_id: str) -> dict:
    return ok(AccountSummary(**mock_data.account_summary(account_id)))


@router.get("/{account_id}/positions")
def get_positions(account_id: str) -> dict:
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

