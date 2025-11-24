from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.resident import Resident
from app.schemas.resident import Resident as ResidentSchema, ResidentCreate, ResidentUpdate
from app.core.dependencies import get_current_active_user, require_role
from app.core.tenant import get_current_tenant
from app.models.user import User
from app.utils.id_generator import generate_id

router = APIRouter()


@router.get("/", response_model=List[ResidentSchema])
async def get_residents(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all residents for current tenant."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    residents = db.query(Resident).filter(
        Resident.condominium_id == tenant_id
    ).offset(skip).limit(limit).all()
    return residents


@router.get("/{resident_id}", response_model=ResidentSchema)
async def get_resident(
    resident_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific resident by ID."""
    resident = db.query(Resident).filter(Resident.id == resident_id).first()
    if not resident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resident not found"
        )
    return resident


@router.post("/", response_model=ResidentSchema, status_code=status.HTTP_201_CREATED)
async def create_resident(
    resident_data: ResidentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Create a new resident."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    new_resident = Resident(
        id=generate_id(),
        **resident_data.model_dump(),
        condominium_id=tenant_id
    )
    db.add(new_resident)
    db.commit()
    db.refresh(new_resident)
    return new_resident


@router.put("/{resident_id}", response_model=ResidentSchema)
async def update_resident(
    resident_id: str,
    resident_data: ResidentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Update a resident."""
    resident = db.query(Resident).filter(Resident.id == resident_id).first()
    if not resident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resident not found"
        )
    
    update_data = resident_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(resident, field, value)
    
    db.commit()
    db.refresh(resident)
    return resident


@router.delete("/{resident_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_resident(
    resident_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Delete a resident."""
    resident = db.query(Resident).filter(Resident.id == resident_id).first()
    if not resident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resident not found"
        )
    
    db.delete(resident)
    db.commit()
    return None

