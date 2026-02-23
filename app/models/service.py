import uuid

from sqlalchemy import Column, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from app.db.base import Base
from sqlalchemy.sql import func



class Service(Base):
    __tablename__ = "services"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    service_requests = relationship("ServiceRequest", back_populates="service")
    projects = relationship("Project", back_populates="service")

    def __repr__(self):
        return f"<Service id={self.id} name={self.name!r}>"