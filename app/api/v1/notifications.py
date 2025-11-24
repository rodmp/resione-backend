from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.notification import Notification
from app.schemas.notification import Notification as NotificationSchema, NotificationCreate
from app.core.dependencies import get_current_active_user, require_role
from app.core.tenant import get_current_tenant
from app.models.user import User
from app.utils.id_generator import generate_id

router = APIRouter()


@router.get("/", response_model=List[NotificationSchema])
async def get_notifications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all notifications for current tenant."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    notifications = db.query(Notification).filter(
        Notification.condominium_id == tenant_id
    ).offset(skip).limit(limit).all()
    return notifications


@router.get("/{notification_id}", response_model=NotificationSchema)
async def get_notification(
    notification_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific notification by ID."""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    return notification


@router.post("/", response_model=NotificationSchema, status_code=status.HTTP_201_CREATED)
async def create_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Create a new notification."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    new_notification = Notification(
        id=generate_id(),
        title=notification_data.title,
        message=notification_data.message,
        type=notification_data.type,
        sent_to=notification_data.recipients,
        condominium_id=tenant_id,
        created_by=current_user.id
    )
    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)
    return new_notification


@router.post("/{notification_id}/send", response_model=NotificationSchema)
async def send_notification(
    notification_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Send a notification (push/email)."""
    notification = db.query(Notification).filter(Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )
    
    # TODO: Implement actual sending logic (Firebase, SES, etc.)
    notification.sent_at = datetime.utcnow()
    
    db.commit()
    db.refresh(notification)
    return notification

