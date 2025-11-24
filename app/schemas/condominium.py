from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CondominiumBase(BaseModel):
    name: str
    address: str


class CondominiumCreate(CondominiumBase):
    pass


class CondominiumUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None


class Condominium(CondominiumBase):
    id: str
    schema_name: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

