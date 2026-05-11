from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.database import init_db
from app.routers import auth, accounts, transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="🏦 API Bancária Assíncrona",
    description=(
        "API REST bancária completa construída com **FastAPI** e **SQLAlchemy assíncrono**.\n\n"
        "## Funcionalidades\n"
        "- Cadastro e autenticação via JWT\n"
        "- Depósito e saque\n"
        "- Transferência entre contas\n"
        "- PIX (por e-mail ou CPF)\n"
        "- Extrato de transações\n"
        "- Rotas protegidas por Bearer Token\n\n"
        "## Como usar\n"
        "1. Crie uma conta em `/auth/register`\n"
        "2. Faça login em `/auth/login` para obter o token\n"
        "3. Clique em **Authorize** e insira `Bearer <token>`\n"
        "4. Use as demais rotas normalmente"
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(transactions.router)


@app.get("/", tags=["Root"])
async def root():
    return JSONResponse({
        "message": "API Bancária Assíncrona",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0",
    })


@app.get("/health", tags=["Root"])
async def health():
    return {"status": "ok"}