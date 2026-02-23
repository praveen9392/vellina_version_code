"""Employee routes: project viewing and status updates.

Employees can view their assigned projects and update project statuses,
but they cannot add or remove themselves from projects.

Endpoints:
    GET  /employee/projects              – View assigned projects.
    PUT  /employee/projects/{project_id}/status – Update project status.
    POST /employee/messages              – Send a message.
    GET  /employee/messages              – View own messages.
"""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_employee
from app.db.session import get_db
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse
from app.schemas.project import ProjectResponse, ProjectUpdate
from app.services import message_service, project_service

router = APIRouter(prefix="/employee", tags=["Employee"])


@router.get(
    "/projects",
    response_model=list[ProjectResponse],
    summary="List projects assigned to this employee",
)
def my_projects(
    current_user: User = Depends(require_employee),
    db: Session = Depends(get_db),
) -> list[ProjectResponse]:
    """Return all projects the current employee is assigned to.

    Args:
        current_user: Authenticated employee user.
        db: Injected database session.
    """
    return project_service.list_projects_for_employee(db, current_user.id)  # type: ignore[return-value]


@router.put(
    "/projects/{project_id}/status",
    response_model=ProjectResponse,
    summary="Update status of an assigned project",
)
def update_project_status(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    current_user: User = Depends(require_employee),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Update the status of a project the employee is assigned to.

    Args:
        project_id: UUID of the project to update.
        data: Validated update payload (status field is expected).
        current_user: Authenticated employee user.
        db: Injected database session.

    Returns:
        Updated :class:`~app.schemas.project.ProjectResponse`.
    """
    return project_service.update_project_status(db, project_id, data)  # type: ignore[return-value]


@router.post(
    "/messages",
    response_model=MessageResponse,
    summary="Send a message to another user",
)
def send_message(
    data: MessageCreate,
    current_user: User = Depends(require_employee),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Send a direct message from this employee.

    Args:
        data: Validated message payload.
        current_user: Authenticated employee (set as sender).
        db: Injected database session.
    """
    return message_service.send_message(db, data, current_user.id)  # type: ignore[return-value]


@router.get(
    "/messages",
    response_model=list[MessageResponse],
    summary="Get all messages for this employee",
)
def my_messages(
    current_user: User = Depends(require_employee),
    db: Session = Depends(get_db),
) -> list[MessageResponse]:
    """Return all messages sent to or by the current employee.

    Args:
        current_user: Authenticated employee user.
        db: Injected database session.
    """
    return message_service.list_messages_for_user(db, current_user.id)  # type: ignore[return-value]
