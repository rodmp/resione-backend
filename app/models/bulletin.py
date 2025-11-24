from sqlalchemy import Column, String, ForeignKey, DateTime, Boolean, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Bulletin(Base):
    __tablename__ = "bulletins"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(String, nullable=False)
    images = Column(ARRAY(String), nullable=True)  # Array of image URLs
    is_important = Column(Boolean, default=False)
    condominium_id = Column(String, ForeignKey("condominiums.id"), nullable=False, index=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    created_by_user = relationship("User", back_populates="created_bulletins")

