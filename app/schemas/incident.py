from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.incident import IncidentType, IncidentStatus
from app.schemas.department import Department
from app.schemas.user import UserResponse


class IncidentBase(BaseModel):
    department_id: str
    type: IncidentType
    description: str


class IncidentCreate(IncidentBase):
    evidence: Optional[List[str]] = None  # URLs of uploaded images


class IncidentUpdate(BaseModel):
    status: Optional[IncidentStatus] = None
    assigned_to: Optional[str] = None
    evidence: Optional[List[str]] = None


class Incident(IncidentBase):
    id: str
    reported_by: str
    status: IncidentStatus
    assigned_to: Optional[str] = None
    evidence: Optional[List[str]] = None
    department: Optional[Department] = None
    reported_by_user: Optional[UserResponse] = None
    assigned_to_user: Optional[UserResponse] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

