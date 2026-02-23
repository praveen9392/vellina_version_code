"""Pydantic schemas for ``User`` request/response validation.

Schemas are split into purpose-specific classes to prevent leaking sensitive
data (e.g., ``password_hash``) in API responses and to enforce strict
validation on input.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.constants import UserRole


class UserCreate(BaseModel):
    """Payload required to register a new user.

    Attributes:
        name: Full display name (2–255 characters).
        email: Valid RFC-5321 email address.
        password: Plaintext password; min 8 chars, hashed before storage.
        role: Role to assign (admin / employee / client).
        company_id: Optional company association for client users.
    """

    name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: UserRole
    company_id: uuid.UUID | None = None

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        """Validate password has at least one digit and one letter.

        Args:
            v: Raw password string.

        Returns:
            The validated password string if it passes all checks.

        Raises:
            ValueError: If password lacks required character types.
        """
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit.")
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter.")
        return v


class UserUpdate(BaseModel):
    """Payload for partially updating a user profile.

    All fields are optional; only provided fields are updated.

    Attributes:
        name: Updated display name.
        is_active: Toggle user active/inactive status.
        company_id: Reassign user to a different company.
    """

    name: str | None = Field(None, min_length=2, max_length=255)
    is_active: bool | None = None
    company_id: uuid.UUID | None = None


class UserResponse(BaseModel):
    """Public-facing user representation returned by API endpoints.

    Attributes:
        id: UUID primary key.
        name: Display name.
        email: Email address.
        role: Assigned role.
        company_id: Associated company, if any.
        is_active: Whether the account is active.
        created_at: UTC creation timestamp.
    """

    id: uuid.UUID
    name: str
    email: EmailStr
    role: UserRole
    company_id: uuid.UUID | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
