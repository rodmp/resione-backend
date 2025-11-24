from sqlalchemy import Column, String, ForeignKey, Enum as SQLEnum, DateTime, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class IncidentType(str, enum.Enum):
    LEAK = "leak"
    ELECTRICAL = "electrical"
    DAMAGE = "damage"
    COMMON_AREA = "common_area"


class IncidentStatus(str, enum.Enum):
    REPORTED = "reported"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(String, primary_key=True, index=True)
    department_id = Column(String, ForeignKey("departments.id"), nullable=False)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    reported_by = Column(String, ForeignKey("users.id"), nullable=False)
    type = Column(SQLEnum(IncidentType), nullable=False)
    description = Column(String, nullable=False)
    status = Column(SQLEnum(IncidentStatus), nullable=False, default=IncidentStatus.REPORTED)
    assigned_to = Column(String, ForeignKey("users.id"), nullable=True)
    evidence = Column(ARRAY(String), nullable=True)  # Array of image URLs
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    department = relationship("Department", back_populates="incidents")
    reported_by_user = relationship("User", foreign_keys=[reported_by], back_populates="reported_incidents")
    assigned_to_user = relationship("User", foreign_keys=[assigned_to], back_populates="assigned_incidents")

