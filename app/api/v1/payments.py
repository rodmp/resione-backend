from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.payment import Payment, PaymentStatus
from app.schemas.payment import Payment as PaymentSchema, PaymentCreate, PaymentUpdate, PaymentValidate
from app.core.dependencies import get_current_active_user, require_role
from app.core.tenant import get_current_tenant
from app.models.user import User
from app.utils.id_generator import generate_id

router = APIRouter()


@router.get("/", response_model=List[PaymentSchema])
async def get_payments(
    skip: int = 0,
    limit: int = 100,
    status_filter: PaymentStatus | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all payments for current tenant."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    query = db.query(Payment).filter(Payment.condominium_id == tenant_id)
    if status_filter:
        query = query.filter(Payment.status == status_filter)
    payments = query.offset(skip).limit(limit).all()
    return payments


@router.get("/{payment_id}", response_model=PaymentSchema)
async def get_payment(
    payment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific payment by ID."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    return payment


@router.post("/", response_model=PaymentSchema, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new payment."""
    tenant_id = get_current_tenant() or current_user.condominium_id
    new_payment = Payment(
        id=generate_id(),
        **payment_data.model_dump(),
        condominium_id=tenant_id,
        status=PaymentStatus.PENDING
    )
    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)
    return new_payment


@router.put("/{payment_id}", response_model=PaymentSchema)
async def update_payment(
    payment_id: str,
    payment_data: PaymentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a payment."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    update_data = payment_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payment, field, value)
    
    db.commit()
    db.refresh(payment)
    return payment


@router.post("/{payment_id}/validate", response_model=PaymentSchema)
async def validate_payment(
    payment_id: str,
    validate_data: PaymentValidate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Validate a payment."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    payment.status = PaymentStatus.VALIDATED
    payment.validated_at = datetime.utcnow()
    payment.validated_by = current_user.id
    
    db.commit()
    db.refresh(payment)
    return payment


@router.post("/{payment_id}/reject", response_model=PaymentSchema)
async def reject_payment(
    payment_id: str,
    validate_data: PaymentValidate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "subadmin"]))
):
    """Reject a payment."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    payment.status = PaymentStatus.REJECTED
    payment.validated_at = datetime.utcnow()
    payment.validated_by = current_user.id
    
    db.commit()
    db.refresh(payment)
    return payment

