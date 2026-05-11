from datetime import datetime
from typing import List

from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account
from app.models.transaction import Transaction, TransactionStatus, TransactionType
from app.schemas.schemas import DepositRequest, WithdrawalRequest, TransferRequest, PixRequest
from app.services.account_service import get_account_by_number, get_account_by_id


async def deposit(db: AsyncSession, account: Account, data: DepositRequest) -> Transaction:
    account.balance += data.amount

    tx = Transaction(
        receiver_id=account.id,
        amount=data.amount,
        transaction_type=TransactionType.DEPOSIT,
        status=TransactionStatus.COMPLETED,
        description=data.description or "Depósito",
        completed_at=datetime.utcnow(),
    )
    db.add(tx)
    await db.flush()
    await db.refresh(tx)
    return tx


async def withdraw(db: AsyncSession, account: Account, data: WithdrawalRequest) -> Transaction:
    if account.balance < data.amount:
        raise HTTPException(status_code=400, detail="Saldo insuficiente.")

    account.balance -= data.amount

    tx = Transaction(
        sender_id=account.id,
        amount=data.amount,
        transaction_type=TransactionType.WITHDRAWAL,
        status=TransactionStatus.COMPLETED,
        description=data.description or "Saque",
        completed_at=datetime.utcnow(),
    )
    db.add(tx)
    await db.flush()
    await db.refresh(tx)
    return tx


async def transfer(db: AsyncSession, account: Account, data: TransferRequest) -> Transaction:
    if account.balance < data.amount:
        raise HTTPException(status_code=400, detail="Saldo insuficiente.")

    target = await get_account_by_number(db, data.target_account_number)

    if target.id == account.id:
        raise HTTPException(status_code=400, detail="Não é possível transferir para a própria conta.")

    if not target.is_active:
        raise HTTPException(status_code=400, detail="Conta destino está desativada.")

    account.balance -= data.amount
    target.balance += data.amount

    tx = Transaction(
        sender_id=account.id,
        receiver_id=target.id,
        amount=data.amount,
        transaction_type=TransactionType.TRANSFER,
        status=TransactionStatus.COMPLETED,
        description=data.description or f"Transferência para {target.owner_name}",
        completed_at=datetime.utcnow(),
    )
    db.add(tx)
    await db.flush()
    await db.refresh(tx)
    return tx


async def pix(db: AsyncSession, account: Account, data: PixRequest) -> Transaction:
    if account.balance < data.amount:
        raise HTTPException(status_code=400, detail="Saldo insuficiente.")

    # Resolve pix key (email or CPF)
    from sqlalchemy import select as sa_select
    from app.models.account import Account as AccountModel

    stmt = sa_select(AccountModel).where(
        or_(AccountModel.email == data.pix_key, AccountModel.cpf == data.pix_key)
    )
    result = await db.execute(stmt)
    target = result.scalar_one_or_none()

    if not target:
        raise HTTPException(status_code=404, detail="Chave PIX não encontrada.")

    if target.id == account.id:
        raise HTTPException(status_code=400, detail="Não é possível fazer PIX para si mesmo.")

    if not target.is_active:
        raise HTTPException(status_code=400, detail="Conta destino está desativada.")

    account.balance -= data.amount
    target.balance += data.amount

    tx = Transaction(
        sender_id=account.id,
        receiver_id=target.id,
        amount=data.amount,
        transaction_type=TransactionType.PIX,
        status=TransactionStatus.COMPLETED,
        description=data.description or f"PIX para {target.owner_name}",
        completed_at=datetime.utcnow(),
    )
    db.add(tx)
    await db.flush()
    await db.refresh(tx)
    return tx


async def get_statement(db: AsyncSession, account: Account, limit: int = 20) -> List[Transaction]:
    stmt = (
        select(Transaction)
        .where(
            or_(Transaction.sender_id == account.id, Transaction.receiver_id == account.id)
        )
        .order_by(Transaction.created_at.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
