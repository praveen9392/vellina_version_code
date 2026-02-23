"""SQLAlchemy ORM model for the ``service_requests`` table.

A client raises a service request to indicate interest in a particular service.
An admin then approves or rejects it; approval automatically triggers project
creation via the service layer.
"""

import uuid

from sqlalchemy import Enum, ForeignKey, Text,Column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import  relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from app.core.constants import ServiceRequestStatus
from app.db.base import Base


class ServiceRequest(Base):
    """ORM representation of the ``service_requests`` table.

    Attributes:
        id: Auto-generated UUID primary key.
        client_id: FK to the :class:`~app.models.user.User` (role = client)
            who submitted the request.
        service_id: FK to the requested :class:`~app.models.service.Service`.
        description: Optional free-text description from the client.
        status: Current lifecycle state of the request (pending / approved /
            rejected).
        created_at: UTC timestamp set automatically on row insertion.
    """
    __tablename__ = "service_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    client_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    service_id = Column(
        UUID(as_uuid=True),
        ForeignKey("services.id", ondelete="CASCADE"),
        nullable=False,
    )

    description = Column(Text, nullable=True)

    status = Column(
        Enum(ServiceRequestStatus, name="servicerequeststatus", create_type=True),
        default=ServiceRequestStatus.PENDING,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    client = relationship("User", back_populates="service_requests")
    service = relationship("Service", back_populates="service_requests")

    def __repr__(self):
        return f"<ServiceRequest id={self.id} client_id={self.client_id} status={self.status}>"