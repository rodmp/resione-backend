from sqlalchemy import Column, String, DateTime, Enum as SQLEnum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    SUBADMIN = "subadmin"
    RESIDENT = "resident"
    TENANT = "tenant"


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    email = Column(String, nullable=False, index=True)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.RESIDENT)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Unique constraint: email must be unique per condominium
    __table_args__ = (
        {'sqlite_autoincrement': True},
    )

    # Relationships
    condominium = relationship("Condominium", back_populates="users")
    created_departments = relationship("Department", foreign_keys="Department.created_by", back_populates="created_by_user")
    created_notifications = relationship("Notification", back_populates="created_by_user")
    created_bulletins = relationship("Bulletin", back_populates="created_by_user")
    reported_incidents = relationship("Incident", foreign_keys="Incident.reported_by", back_populates="reported_by_user")
    assigned_incidents = relationship("Incident", foreign_keys="Incident.assigned_to", back_populates="assigned_to_user")
    chat_participations = relationship("ChatParticipant", back_populates="user")
    sent_messages = relationship("ChatMessage", back_populates="sender")

