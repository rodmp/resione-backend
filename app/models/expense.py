from sqlalchemy import Column, String, Numeric, ForeignKey, Enum as SQLEnum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class ExpenseCategory(str, enum.Enum):
    MAINTENANCE = "maintenance"
    SECURITY = "security"
    SUPPLIER = "supplier"
    SERVICE = "service"


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(String, primary_key=True, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    category = Column(SQLEnum(ExpenseCategory), nullable=False)
    description = Column(String, nullable=False)
    receipt_url = Column(String, nullable=True)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    creator = relationship("User", foreign_keys=[created_by])

