from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.bulletin import Bulletin
from app.schemas.bulletin import Bulletin as BulletinSchema, BulletinCreate, BulletinUpdate
from app.core.dependencies import get_current_active_user, require_role
from app.core.tenant import get_current_tenant
from app.models.user import User
from app.utils.id_generator import generate_id

router = APIRouter()


@router.get("/", response_model=List[BulletinSchema])
async def get_bulletins(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all bulletins for current tenant."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    bulletins = db.query(Bulletin).filter(
        Bulletin.condominium_id == tenant_id
    ).offset(skip).limit(limit).order_by(Bulletin.created_at.desc()).all()
    return bulletins


@router.get("/{bulletin_id}", response_model=BulletinSchema)
async def get_bulletin(
    bulletin_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific bulletin by ID."""
    bulletin = db.query(Bulletin).filter(Bulletin.id == bulletin_id).first()
    if not bulletin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bulletin not found"
        )
    return bulletin


@router.post("/", response_model=BulletinSchema, status_code=status.HTTP_201_CREATED)
async def create_bulletin(
    title: str,
    content: str,
    is_important: bool = False,
    images: List[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Create a new bulletin."""
    # TODO: Upload images to S3 and get URLs
    image_urls = []
    if images:
        for image in images:
            # Placeholder: In production, upload to S3
            image_urls.append(f"https://example.com/images/{image.filename}")
    
    tenant_id = get_current_tenant() or current_user.condominium_id
    new_bulletin = Bulletin(
        id=generate_id(),
        title=title,
        content=content,
        is_important=is_important,
        images=image_urls if image_urls else None,
        condominium_id=tenant_id,
        created_by=current_user.id
    )
    db.add(new_bulletin)
    db.commit()
    db.refresh(new_bulletin)
    return new_bulletin


@router.put("/{bulletin_id}", response_model=BulletinSchema)
async def update_bulletin(
    bulletin_id: str,
    bulletin_data: BulletinUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Update a bulletin."""
    bulletin = db.query(Bulletin).filter(Bulletin.id == bulletin_id).first()
    if not bulletin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bulletin not found"
        )
    
    update_data = bulletin_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(bulletin, field, value)
    
    db.commit()
    db.refresh(bulletin)
    return bulletin


@router.delete("/{bulletin_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bulletin(
    bulletin_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Delete a bulletin."""
    bulletin = db.query(Bulletin).filter(Bulletin.id == bulletin_id).first()
    if not bulletin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bulletin not found"
        )
    
    db.delete(bulletin)
    db.commit()
    return None

