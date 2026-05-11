import random
import string
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password, create_access_token
from app.models.account import Account
from app.schemas.schemas import AccountCreate, LoginRequest


def _generate_account_number() -> str:
    return "".join(random.choices(string.digits, k=6)) + "-" + random.choice(string.digits)


async def create_account(db: AsyncSession, data: AccountCreate) -> Account:
    # Check duplicates
    result = await db.execute(select(Account).where(Account.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="E-mail já cadastrado.")

    result = await db.execute(select(Account).where(Account.cpf == data.cpf))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="CPF já cadastrado.")

    account_number = _generate_account_number()
    account = Account(
        owner_name=data.owner_name,
        email=data.email,
        hashed_password=hash_password(data.password),
        cpf=data.cpf,
        account_number=account_number,
    )
    db.add(account)
    await db.flush()
    await db.refresh(account)
    return account


async def authenticate(db: AsyncSession, data: LoginRequest) -> str:
    result = await db.execute(select(Account).where(Account.email == data.email))
    account: Optional[Account] = result.scalar_one_or_none()

    if not account or not verify_password(data.password, account.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas.")

    if not account.is_active:
        raise HTTPException(status_code=403, detail="Conta desativada.")

    token = create_access_token({"sub": account.id, "email": account.email})
    return token


async def get_account_by_id(db: AsyncSession, account_id: str) -> Account:
    result = await db.execute(select(Account).where(Account.id == account_id))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=404, detail="Conta não encontrada.")
    return account


async def get_account_by_number(db: AsyncSession, account_number: str) -> Account:
    result = await db.execute(select(Account).where(Account.account_number == account_number))
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=404, detail="Conta destino não encontrada.")
    return account


async def deactivate_account(db: AsyncSession, account: Account) -> Account:
    account.is_active = False
    await db.flush()
    return account
