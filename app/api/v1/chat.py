from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.chat import Chat, ChatMessage
from app.models.chat import ChatParticipant
from app.schemas.chat import Chat as ChatSchema, ChatMessage as ChatMessageSchema, ChatMessageCreate
from app.core.dependencies import get_current_active_user
from app.core.tenant import get_current_tenant
from app.models.user import User
from app.utils.id_generator import generate_id

router = APIRouter()


@router.get("/", response_model=List[ChatSchema])
async def get_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all chats for current user."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    # Get all chats where user is a participant and belong to current tenant
    participant_chats = db.query(ChatParticipant).join(Chat).filter(
        ChatParticipant.user_id == current_user.id,
        Chat.condominium_id == tenant_id
    ).all()
    
    chat_ids = [p.chat_id for p in participant_chats]
    chats = db.query(Chat).filter(Chat.id.in_(chat_ids)).all()
    
    # Format response with participants and last message
    result = []
    for chat in chats:
        participants = db.query(User).join(ChatParticipant).filter(
            ChatParticipant.chat_id == chat.id
        ).all()
        
        last_message = db.query(ChatMessage).filter(
            ChatMessage.chat_id == chat.id
        ).order_by(ChatMessage.created_at.desc()).first()
        
        participant = next((p for p in participant_chats if p.chat_id == chat.id), None)
        unread_count = participant.unread_count if participant else 0
        
        result.append({
            "id": chat.id,
            "participants": participants,
            "last_message": last_message,
            "unread_count": unread_count,
            "created_at": chat.created_at,
            "updated_at": chat.updated_at,
        })
    
    return result


@router.get("/{chat_id}/messages", response_model=List[ChatMessageSchema])
async def get_chat_messages(
    chat_id: str,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get messages for a specific chat."""
    # Verify user is participant
    participant = db.query(ChatParticipant).filter(
        ChatParticipant.chat_id == chat_id,
        ChatParticipant.user_id == current_user.id
    ).first()
    
    if not participant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a participant of this chat"
        )
    
    messages = db.query(ChatMessage).filter(
        ChatMessage.chat_id == chat_id
    ).offset(skip).limit(limit).order_by(ChatMessage.created_at).all()
    
    # Reset unread count
    participant.unread_count = 0
    db.commit()
    
    return messages


@router.post("/{chat_id}/messages", response_model=ChatMessageSchema, status_code=status.HTTP_201_CREATED)
async def send_message(
    chat_id: str,
    message_data: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Send a message in a chat."""
    # Verify user is participant
    participant = db.query(ChatParticipant).filter(
        ChatParticipant.chat_id == chat_id,
        ChatParticipant.user_id == current_user.id
    ).first()
    
    if not participant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a participant of this chat"
        )
    
    new_message = ChatMessage(
        id=generate_id(),
        chat_id=chat_id,
        sender_id=current_user.id,
        message=message_data.message
    )
    db.add(new_message)
    
    # Increment unread count for other participants
    other_participants = db.query(ChatParticipant).filter(
        ChatParticipant.chat_id == chat_id,
        ChatParticipant.user_id != current_user.id
    ).all()
    for p in other_participants:
        p.unread_count += 1
    
    db.commit()
    db.refresh(new_message)
    return new_message

