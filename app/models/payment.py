from sqlalchemy import Column, String, Numeric, ForeignKey, Enum as SQLEnum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class PaymentType(str, enum.Enum):
    MAINTENANCE = "maintenance"
    EXTRAORDINARY = "extraordinary"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    VALIDATED = "validated"
    REJECTED = "rejected"


class Payment(Base):
    __tablename__ = "payments"

    id = Column(String, primary_key=True, index=True)
    department_id = Column(String, ForeignKey("departments.id"), nullable=False)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    type = Column(SQLEnum(PaymentType), nullable=False)
    status = Column(SQLEnum(PaymentStatus), nullable=False, default=PaymentStatus.PENDING)
    receipt_url = Column(String, nullable=True)
    payment_date = Column(DateTime(timezone=True), nullable=True)
    validated_at = Column(DateTime(timezone=True), nullable=True)
    validated_by = Column(String, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    department = relationship("Department", back_populates="payments")
    validator = relationship("User", foreign_keys=[validated_by])

