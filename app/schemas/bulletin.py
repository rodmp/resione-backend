from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.schemas.user import UserResponse


class BulletinBase(BaseModel):
    title: str
    content: str
    is_important: bool = False


class BulletinCreate(BulletinBase):
    images: Optional[List[str]] = None  # URLs of uploaded images


class BulletinUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_important: Optional[bool] = None
    images: Optional[List[str]] = None


class Bulletin(BulletinBase):
    id: str
    images: Optional[List[str]] = None
    created_by: str
    created_by_user: Optional[UserResponse] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

