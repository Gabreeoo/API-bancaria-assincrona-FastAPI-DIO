from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.transaction import TransactionStatus, TransactionType

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class AccountCreate(BaseModel):
    owner_name: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)
    cpf: str = Field(..., pattern=r"^\d{3}\.\d{3}\.\d{3}-\d{2}$")

    @field_validator("cpf")
    @classmethod
    def validate_cpf_format(cls, v: str) -> str:
        return v.strip()


class AccountResponse(BaseModel):
    id: str
    owner_name: str
    email: str
    cpf: str
    account_number: str
    agency: str
    balance: float
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AccountSummary(BaseModel):
    id: str
    owner_name: str
    account_number: str
    agency: str

    model_config = {"from_attributes": True}

class DepositRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Valor do depósito (deve ser positivo)")
    description: Optional[str] = None


class WithdrawalRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Valor do saque (deve ser positivo)")
    description: Optional[str] = None


class TransferRequest(BaseModel):
    target_account_number: str = Field(..., description="Número da conta destino")
    amount: float = Field(..., gt=0, description="Valor a transferir")
    description: Optional[str] = None


class PixRequest(BaseModel):
    pix_key: str = Field(..., description="Chave PIX (email ou CPF) do destinatário")
    amount: float = Field(..., gt=0)
    description: Optional[str] = None


class TransactionResponse(BaseModel):
    id: str
    sender_id: Optional[str]
    receiver_id: Optional[str]
    amount: float
    transaction_type: TransactionType
    status: TransactionStatus
    description: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    model_config = {"from_attributes": True}


class BalanceResponse(BaseModel):
    account_number: str
    agency: str
    balance: float
    owner_name: str
