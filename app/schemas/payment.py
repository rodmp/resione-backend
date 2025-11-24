from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal
from app.models.payment import PaymentType, PaymentStatus
from app.schemas.department import Department


class PaymentBase(BaseModel):
    department_id: str
    amount: Decimal
    type: PaymentType


class PaymentCreate(PaymentBase):
    receipt_url: Optional[str] = None
    payment_date: Optional[datetime] = None


class PaymentUpdate(BaseModel):
    amount: Optional[Decimal] = None
    type: Optional[PaymentType] = None
    status: Optional[PaymentStatus] = None
    receipt_url: Optional[str] = None
    payment_date: Optional[datetime] = None


class PaymentValidate(BaseModel):
    reason: Optional[str] = None


class Payment(PaymentBase):
    id: str
    status: PaymentStatus
    receipt_url: Optional[str] = None
    payment_date: Optional[datetime] = None
    validated_at: Optional[datetime] = None
    validated_by: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    department: Optional[Department] = None

    class Config:
        from_attributes = True

