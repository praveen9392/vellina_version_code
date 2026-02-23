"""Pydantic schemas for ``Project`` and employee assignment validation."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.core.constants import ProjectStatus


class ProjectCreate(BaseModel):
    """Payload to manually create a new project (admin only).

    Attributes:
        name: Short project name.
        description: Optional description.
        client_id: UUID of the client user who owns the project.
        service_id: Optional UUID of the service being delivered.
    """

    name: str = Field(..., min_length=2, max_length=255)
    description: str | None = None
    client_id: uuid.UUID
    service_id: uuid.UUID | None = None


class ProjectUpdate(BaseModel):
    """Payload for updating a project (admin or employee).

    Attributes:
        name: Updated project name.
        description: Updated project description.
        status: New lifecycle status.
    """

    name: str | None = Field(None, min_length=2, max_length=255)
    description: str | None = None
    status: ProjectStatus | None = None


class AssignEmployeeRequest(BaseModel):
    """Payload to assign an employee to a project.

    Attributes:
        employee_id: UUID of the employee user to assign.
    """

    employee_id: uuid.UUID


class ProjectResponse(BaseModel):
    """Project data returned by API endpoints.

    Attributes:
        id: UUID primary key.
        name: Project name.
        description: Optional description.
        client_id: Owning client UUID.
        service_id: Related service UUID, if any.
        status: Current lifecycle status.
        created_at: UTC creation timestamp.
    """

    id: uuid.UUID
    name: str
    description: str | None
    client_id: uuid.UUID
    service_id: uuid.UUID | None
    status: ProjectStatus
    created_at: datetime

    model_config = {"from_attributes": True}
