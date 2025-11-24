from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.condominium import Condominium
from app.schemas.condominium import Condominium as CondominiumSchema, CondominiumCreate, CondominiumUpdate
from app.core.dependencies import get_current_active_user, require_role
from app.models.user import User
from app.services.tenant_service import create_condominium_with_schema
from app.utils.id_generator import generate_id

router = APIRouter()


@router.get("/", response_model=List[CondominiumSchema])
async def get_condominiums(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Get all condominiums (only for super admins)."""
    condominiums = db.query(Condominium).offset(skip).limit(limit).all()
    return condominiums


@router.get("/{condominium_id}", response_model=CondominiumSchema)
async def get_condominium(
    condominium_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific condominium by ID."""
    condominium = db.query(Condominium).filter(Condominium.id == condominium_id).first()
    if not condominium:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condominium not found"
        )
    return condominium


@router.post("/", response_model=CondominiumSchema, status_code=status.HTTP_201_CREATED)
async def create_condominium(
    condominium_data: CondominiumCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Create a new condominium and its database schema."""
    try:
        condominium = create_condominium_with_schema(
            db=db,
            name=condominium_data.name,
            address=condominium_data.address
        )
        return condominium
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating condominium: {str(e)}"
        )


@router.put("/{condominium_id}", response_model=CondominiumSchema)
async def update_condominium(
    condominium_id: str,
    condominium_data: CondominiumUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Update a condominium."""
    condominium = db.query(Condominium).filter(Condominium.id == condominium_id).first()
    if not condominium:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condominium not found"
        )
    
    update_data = condominium_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(condominium, field, value)
    
    db.commit()
    db.refresh(condominium)
    return condominium


@router.delete("/{condominium_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_condominium(
    condominium_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"]))
):
    """Delete a condominium (and optionally its schema)."""
    condominium = db.query(Condominium).filter(Condominium.id == condominium_id).first()
    if not condominium:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Condominium not found"
        )
    
    # TODO: Opcionalmente eliminar el schema de PostgreSQL
    # db.execute(text(f'DROP SCHEMA IF EXISTS "{condominium.schema_name}" CASCADE'))
    
    db.delete(condominium)
    db.commit()
    return None

