"""Pydantic schemas for ``ServiceRequest`` request/response validation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.core.constants import ServiceRequestStatus


class ServiceRequestCreate(BaseModel):
    """Payload for a client to raise a new service request.

    Attributes:
        service_id: UUID of the desired service.
        description: Optional client notes about the request.
    """

    service_id: uuid.UUID
    description: str | None = Field(None, max_length=2000)


class ServiceRequestStatusUpdate(BaseModel):
    """Payload for an admin to approve or reject a service request.

    Attributes:
        status: New status – must be ``approved`` or ``rejected``.
    """

    status: ServiceRequestStatus


class ServiceRequestResponse(BaseModel):
    """Service request data returned by API endpoints.

    Attributes:
        id: UUID primary key.
        client_id: UUID of the requesting client user.
        service_id: UUID of the requested service.
        description: Client's description, if provided.
        status: Current status (pending / approved / rejected).
        created_at: UTC creation timestamp.
    """

    id: uuid.UUID
    client_id: uuid.UUID
    service_id: uuid.UUID
    description: str | None
    status: ServiceRequestStatus
    created_at: datetime

    model_config = {"from_attributes": True}
