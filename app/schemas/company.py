"""Pydantic schemas for ``Company`` request/response validation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class CompanyCreate(BaseModel):
    """Payload required to create a new company.

    Attributes:
        name: Unique company name (2–255 characters).
        description: Optional company description.
    """

    name: str = Field(..., min_length=2, max_length=255)
    description: str | None = None


class CompanyUpdate(BaseModel):
    """Payload for partially updating company details.

    Attributes:
        name: Updated company name.
        description: Updated description.
    """

    name: str | None = Field(None, min_length=2, max_length=255)
    description: str | None = None


class CompanyResponse(BaseModel):
    """Company data returned by API endpoints.

    Attributes:
        id: UUID primary key.
        name: Company name.
        description: Optional description.
        created_by: UUID of the admin who created this company.
        created_at: UTC creation timestamp.
    """

    id: uuid.UUID
    name: str
    description: str | None
    created_by: uuid.UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}
