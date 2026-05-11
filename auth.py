from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.schemas import AccountCreate, AccountResponse, LoginRequest, Token
from app.services.account_service import create_account, authenticate

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/register", response_model=AccountResponse, status_code=201, summary="Criar nova conta")
async def register(data: AccountCreate, db: AsyncSession = Depends(get_db)):
    """Cria uma nova conta bancária."""
    return await create_account(db, data)


@router.post("/login", response_model=Token, summary="Login e geração de token JWT")
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Autentica o usuário e retorna um token JWT Bearer."""
    token = await authenticate(db, data)
    return Token(access_token=token)
