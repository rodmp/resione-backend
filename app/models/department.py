from sqlalchemy import Column, String, Integer, ForeignKey, Enum as SQLEnum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class DepartmentStatus(str, enum.Enum):
    OCCUPIED = "occupied"
    VACANT = "vacant"
    MAINTENANCE = "maintenance"


class Department(Base):
    __tablename__ = "departments"

    id = Column(String, primary_key=True, index=True)
    number = Column(String, nullable=False, index=True)
    building = Column(String, nullable=False)
    floor = Column(Integer, nullable=True)
    status = Column(SQLEnum(DepartmentStatus), nullable=False, default=DepartmentStatus.VACANT)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    owner_id = Column(String, ForeignKey("residents.id"), nullable=True)
    tenant_id = Column(String, ForeignKey("residents.id"), nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    owner = relationship("Resident", foreign_keys=[owner_id], back_populates="owned_departments")
    tenant = relationship("Resident", foreign_keys=[tenant_id], back_populates="rented_departments")
    created_by_user = relationship("User", foreign_keys=[created_by])
    payments = relationship("Payment", back_populates="department")
    incidents = relationship("Incident", back_populates="department")

