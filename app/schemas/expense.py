from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal
from app.models.expense import ExpenseCategory


class ExpenseBase(BaseModel):
    amount: Decimal
    category: ExpenseCategory
    description: str


class ExpenseCreate(ExpenseBase):
    receipt_url: Optional[str] = None


class ExpenseUpdate(BaseModel):
    amount: Optional[Decimal] = None
    category: Optional[ExpenseCategory] = None
    description: Optional[str] = None
    receipt_url: Optional[str] = None


class Expense(ExpenseBase):
    id: str
    receipt_url: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

