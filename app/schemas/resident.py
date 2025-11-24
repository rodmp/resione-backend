from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from app.models.resident import ResidentType


class ResidentBase(BaseModel):
    name: str
    email: EmailStr
    phone: str
    type: ResidentType


class ResidentCreate(ResidentBase):
    pass


class ResidentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    type: Optional[ResidentType] = None


class Resident(ResidentBase):
    id: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

