from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.notification import NotificationType


class NotificationBase(BaseModel):
    title: str
    message: str
    type: NotificationType


class NotificationCreate(NotificationBase):
    send_email: bool = False
    send_push: bool = True
    recipients: Optional[List[str]] = None  # List of user IDs, None = all users


class Notification(NotificationBase):
    id: str
    sent_to: Optional[List[str]] = None
    sent_at: Optional[datetime] = None
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True

