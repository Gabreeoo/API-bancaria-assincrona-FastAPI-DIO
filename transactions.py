from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_account
from app.models.account import Account
from app.schemas.schemas import (
    DepositRequest,
    PixRequest,
    TransactionResponse,
    TransferRequest,
    WithdrawalRequest,
)
from app.services import transaction_service

router = APIRouter(prefix="/transactions", tags=["Transações"])


@router.post("/deposit", response_model=TransactionResponse, status_code=201, summary="Realizar depósito")
async def deposit(
    data: DepositRequest,
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
):
    """Deposita um valor na conta autenticada."""
    return await transaction_service.deposit(db, current, data)


@router.post("/withdraw", response_model=TransactionResponse, status_code=201, summary="Realizar saque")
async def withdraw(
    data: WithdrawalRequest,
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
):
    """Saca um valor da conta autenticada (requer saldo suficiente)."""
    return await transaction_service.withdraw(db, current, data)


@router.post("/transfer", response_model=TransactionResponse, status_code=201, summary="Transferência bancária")
async def transfer(
    data: TransferRequest,
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
):
    """Transfere valor para outra conta pelo número da conta."""
    return await transaction_service.transfer(db, current, data)


@router.post("/pix", response_model=TransactionResponse, status_code=201, summary="Enviar PIX")
async def pix(
    data: PixRequest,
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
):
    """Envia PIX usando e-mail ou CPF como chave."""
    return await transaction_service.pix(db, current, data)


@router.get("/statement", response_model=List[TransactionResponse], summary="Extrato bancário")
async def statement(
    limit: int = Query(default=20, ge=1, le=100, description="Número máximo de transações"),
    current: Account = Depends(get_current_account),
    db: AsyncSession = Depends(get_db),
):
    """Retorna o extrato das últimas transações da conta."""
    return await transaction_service.get_statement(db, current, limit)
