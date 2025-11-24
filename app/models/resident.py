from sqlalchemy import Column, String, Enum as SQLEnum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class ResidentType(str, enum.Enum):
    OWNER = "owner"
    TENANT = "tenant"


class Resident(Base):
    __tablename__ = "residents"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, index=True)
    phone = Column(String, nullable=False)
    type = Column(SQLEnum(ResidentType), nullable=False)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owned_departments = relationship("Department", foreign_keys="Department.owner_id", back_populates="owner")
    rented_departments = relationship("Department", foreign_keys="Department.tenant_id", back_populates="tenant")

