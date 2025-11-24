from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from app.schemas.user import UserResponse


class ChatMessageBase(BaseModel):
    message: str


class ChatMessageCreate(ChatMessageBase):
    pass


class ChatMessage(ChatMessageBase):
    id: str
    chat_id: str
    sender_id: str
    sender: Optional[UserResponse] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Chat(BaseModel):
    id: str
    participants: List[UserResponse]
    last_message: Optional[ChatMessage] = None
    unread_count: int = 0
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

