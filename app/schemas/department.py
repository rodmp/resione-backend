from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.department import DepartmentStatus
from app.schemas.resident import Resident


class DepartmentBase(BaseModel):
    number: str
    building: str
    floor: Optional[int] = None
    status: DepartmentStatus = DepartmentStatus.VACANT


class DepartmentCreate(DepartmentBase):
    owner_id: Optional[str] = None
    tenant_id: Optional[str] = None


class DepartmentUpdate(BaseModel):
    number: Optional[str] = None
    building: Optional[str] = None
    floor: Optional[int] = None
    status: Optional[DepartmentStatus] = None
    owner_id: Optional[str] = None
    tenant_id: Optional[str] = None


class Department(DepartmentBase):
    id: str
    owner_id: Optional[str] = None
    tenant_id: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    owner: Optional[Resident] = None
    tenant: Optional[Resident] = None

    class Config:
        from_attributes = True

