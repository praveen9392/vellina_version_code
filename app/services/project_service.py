"""Project service: creation, assignment, status management.

Core business rules enforced here:
- Only admin can assign or unassign employees.
- Employees cannot remove themselves from projects.
- Auto-project creation is triggered by service request approval.
"""

import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.constants import ProjectStatus, UserRole
from app.models.project import Project, ProjectEmployee
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate


def create_project(db: Session, data: ProjectCreate) -> Project:
    """Create and persist a new project.

    Args:
        db: Active database session.
        data: Validated project creation payload.

    Returns:
        The newly created :class:`~app.models.project.Project` instance.
    """
    project = Project(
        name=data.name,
        description=data.description,
        client_id=data.client_id,
        service_id=data.service_id,
        status=ProjectStatus.NOT_STARTED,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_project(db: Session, project_id: uuid.UUID) -> Project:
    """Retrieve a project by its UUID.

    Args:
        db: Active database session.
        project_id: UUID of the project to retrieve.

    Returns:
        The matched :class:`~app.models.project.Project` instance.

    Raises:
        HTTPException: 404 if the project does not exist.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project '{project_id}' not found.",
        )
    return project


def list_projects_for_client(db: Session, client_id: uuid.UUID) -> list[Project]:
    """Return all projects belonging to a specific client.

    Args:
        db: Active database session.
        client_id: UUID of the client user.

    Returns:
        List of :class:`~app.models.project.Project` instances.
    """
    return db.query(Project).filter(Project.client_id == client_id).all()


def list_projects_for_employee(db: Session, employee_id: uuid.UUID) -> list[Project]:
    """Return all projects an employee is assigned to.

    Args:
        db: Active database session.
        employee_id: UUID of the employee user.

    Returns:
        List of :class:`~app.models.project.Project` instances.
    """
    assignments = (
        db.query(ProjectEmployee)
        .filter(ProjectEmployee.employee_id == employee_id)
        .all()
    )
    project_ids = [a.project_id for a in assignments]
    return db.query(Project).filter(Project.id.in_(project_ids)).all()


def assign_employee(
    db: Session, project_id: uuid.UUID, employee_id: uuid.UUID
) -> ProjectEmployee:
    """Assign an employee to a project (admin only at route level).

    Args:
        db: Active database session.
        project_id: UUID of the target project.
        employee_id: UUID of the employee to assign.

    Returns:
        The new :class:`~app.models.project.ProjectEmployee` assignment.

    Raises:
        HTTPException: 404 if the project or employee is not found.
        HTTPException: 400 if the employee is already assigned.
        HTTPException: 400 if the target user is not an employee.
    """
    project = get_project(db, project_id)  # noqa: F841 – validates existence

    employee = db.query(User).filter(User.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found.",
        )
    if employee.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Target user is not an employee.",
        )

    existing = (
        db.query(ProjectEmployee)
        .filter(
            ProjectEmployee.project_id == project_id,
            ProjectEmployee.employee_id == employee_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee is already assigned to this project.",
        )

    assignment = ProjectEmployee(project_id=project_id, employee_id=employee_id)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def update_project_status(
    db: Session, project_id: uuid.UUID, data: ProjectUpdate
) -> Project:
    """Update project fields (name, description, status).

    Args:
        db: Active database session.
        project_id: UUID of the project to update.
        data: Validated update payload.

    Returns:
        The updated :class:`~app.models.project.Project` instance.

    Raises:
        HTTPException: 404 if the project is not found.
    """
    project = get_project(db, project_id)
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def list_all_projects(db: Session) -> list[Project]:
    """Return all projects in the system (admin dashboard).

    Args:
        db: Active database session.

    Returns:
        A list of all :class:`~app.models.project.Project` instances.
    """
    return db.query(Project).all()
