from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_account
from app.models.account import Account
from app.schemas.schemas import AccountResponse, BalanceResponse
from app.services.account_service import deactivate_account

router = APIRouter(prefix="/accounts", tags=["Contas"])


@router.get("/me", response_model=AccountResponse, summary="Dados da conta autenticada")
async def get_my_account(current: Account = Depends(get_current_account)):
    """Retorna os dados completos da conta autenticada."""
    return current


@router.get("/me/balance", response_model=BalanceResponse, summary="Consultar saldo")
async def get_balance(current: Account = Depends(get_current_account)):
    """Retorna o saldo atual da conta."""
    return BalanceResponse(
        account_number=current.account_number,
        agency=current.agency,
        balance=current.balance,
        owner_name=current.owner_name,
    )


@router.delete("/me", status_code=204, summary="Desativar conta")
async def deactivate_my_account(
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
):
    """Desativa permanentemente a conta autenticada."""
    await deactivate_account(db, current)
