"""Pydantic schemas for ``Service`` request/response validation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ServiceCreate(BaseModel):
    """Payload to register a new service offering.

    Attributes:
        name: Unique service name (e.g., "Mobile App Development").
        description: Optional detailed description.
    """

    name: str = Field(..., min_length=2, max_length=255)
    description: str | None = None


class ServiceUpdate(BaseModel):
    """Payload for partially updating a service.

    Attributes:
        name: Updated service name.
        description: Updated description.
    """

    name: str | None = Field(None, min_length=2, max_length=255)
    description: str | None = None


class ServiceResponse(BaseModel):
    """Service data returned by API endpoints.

    Attributes:
        id: UUID primary key.
        name: Service name.
        description: Optional description.
        created_by: UUID of the admin who created this service.
        created_at: UTC creation timestamp.
    """

    id: uuid.UUID
    name: str
    description: str | None
    created_by: uuid.UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}
