"""Admin routes: full system management restricted to admin role.

Endpoints:
    GET    /admin/dashboard
    POST   /admin/employees
    DELETE /admin/employees/{employee_id}
    POST   /admin/clients
    GET    /admin/employees
    GET    /admin/clients
    POST   /admin/companies
    GET    /admin/companies
    POST   /admin/services
    GET    /admin/services
    POST   /admin/projects
    GET    /admin/projects
    POST   /admin/projects/{project_id}/assign
    PUT    /admin/projects/{project_id}
    GET    /admin/service-requests
    POST   /admin/service-requests/{request_id}/approve
    POST   /admin/service-requests/{request_id}/reject
"""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.constants import ProjectStatus, ServiceRequestStatus, UserRole
from app.db.session import get_db
from app.models.project import Project
from app.models.service_request import ServiceRequest
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyResponse
from app.schemas.project import (
    AssignEmployeeRequest,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)
from app.schemas.service import ServiceCreate, ServiceResponse
from app.schemas.service_request import ServiceRequestResponse
from app.schemas.user import UserCreate, UserResponse
from app.services import (
    company_service,
    project_service,
    service_request_service,
    service_service,
    user_service,
)

router = APIRouter(prefix="/admin", tags=["Admin"])



@router.get("/dashboard", summary="Admin dashboard statistics")
def dashboard(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    """Return aggregate statistics for the admin dashboard.

    Args:
        _: Enforces admin role (result discarded).
        db: Injected database session.

    Returns:
        A dictionary containing counts of users, projects, and pending
        service requests.
    """
    total_users = db.query(func.count(User.id)).scalar()
    total_employees = (
        db.query(func.count(User.id)).filter(User.role == UserRole.EMPLOYEE).scalar()
    )
    total_clients = (
        db.query(func.count(User.id)).filter(User.role == UserRole.CLIENT).scalar()
    )
    total_projects = db.query(func.count(Project.id)).scalar()
    active_projects = (
        db.query(func.count(Project.id))
        .filter(Project.status == ProjectStatus.IN_PROGRESS)
        .scalar()
    )
    pending_requests = (
        db.query(func.count(ServiceRequest.id))
        .filter(ServiceRequest.status == ServiceRequestStatus.PENDING)
        .scalar()
    )

    return {
        "total_users": total_users,
        "total_employees": total_employees,
        "total_clients": total_clients,
        "total_projects": total_projects,
        "active_projects": active_projects,
        "pending_service_requests": pending_requests,
    }


# ---------------------------------------------------------------------------
# Employee management
# ---------------------------------------------------------------------------


@router.post(
    "/employees",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new employee account",
)
def create_employee(
    data: UserCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserResponse:
    """Register a new employee user.

    Args:
        data: Validated user creation payload (role must be ``employee``).
        admin: Authenticated admin user (role enforced by dep).
        db: Injected database session.

    Returns:
        The newly created employee's :class:`~app.schemas.user.UserResponse`.
    """
    data.role = UserRole.EMPLOYEE
    return user_service.create_user(db, data)  # type: ignore[return-value]


@router.get("/employees", response_model=list[UserResponse], summary="List all employees")
def list_employees(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[UserResponse]:
    """Return all active employee users.

    Args:
        _: Admin role guard.
        db: Injected database session.
    """
    return user_service.list_users_by_role(db, UserRole.EMPLOYEE)  # type: ignore[return-value]


@router.delete(
    "/employees/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Deactivate an employee account",
)
def delete_employee(
    employee_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """Soft-delete (deactivate) an employee account.

    Args:
        employee_id: UUID of the employee to deactivate.
        _: Admin role guard.
        db: Injected database session.
    """
    user_service.deactivate_user(db, employee_id)


# ---------------------------------------------------------------------------
# Client management
# ---------------------------------------------------------------------------


@router.post(
    "/clients",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new client account",
)
def create_client(
    data: UserCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserResponse:
    """Register a new client user.

    Args:
        data: Validated user creation payload.
        _: Admin role guard.
        db: Injected database session.
    """
    data.role = UserRole.CLIENT
    return user_service.create_user(db, data)  # type: ignore[return-value]


@router.get("/clients", response_model=list[UserResponse], summary="List all clients")
def list_clients(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[UserResponse]:
    """Return all active client users."""
    return user_service.list_users_by_role(db, UserRole.CLIENT)  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Company management
# ---------------------------------------------------------------------------


@router.post(
    "/companies",
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new company",
)
def create_company(
    data: CompanyCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CompanyResponse:
    """Create a new client company record."""
    return company_service.create_company(db, data, admin.id)  # type: ignore[return-value]


@router.get("/companies", response_model=list[CompanyResponse], summary="List all companies")
def list_companies(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[CompanyResponse]:
    """Return all companies."""
    return company_service.list_companies(db)  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Service management
# ---------------------------------------------------------------------------


@router.post(
    "/services",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new service offering",
)
def create_service(
    data: ServiceCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ServiceResponse:
    """Register a new service offering (admin only)."""
    return service_service.create_service(db, data, admin.id)  # type: ignore[return-value]


@router.get("/services", response_model=list[ServiceResponse], summary="List all services")
def list_services(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[ServiceResponse]:
    """Return all available services."""
    return service_service.list_services(db)  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Project management
# ---------------------------------------------------------------------------


@router.post(
    "/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Manually create a new project",
)
def create_project(
    data: ProjectCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Create a project manually (bypasses service request flow)."""
    return project_service.create_project(db, data)  # type: ignore[return-value]


@router.get("/projects", response_model=list[ProjectResponse], summary="List all projects")
def list_projects(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[ProjectResponse]:
    """Return all projects in the system."""
    return project_service.list_all_projects(db)  # type: ignore[return-value]


@router.post(
    "/projects/{project_id}/assign",
    response_model=dict,
    summary="Assign an employee to a project",
)
def assign_employee(
    project_id: uuid.UUID,
    data: AssignEmployeeRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> dict:
    """Assign an employee to a project (admin only).

    Args:
        project_id: UUID of the target project.
        data: Payload containing the employee UUID to assign.
        _: Admin role guard.
        db: Injected database session.

    Returns:
        Confirmation message with assignment details.
    """
    assignment = project_service.assign_employee(db, project_id, data.employee_id)
    return {
        "message": "Employee assigned successfully.",
        "project_id": str(assignment.project_id),
        "employee_id": str(assignment.employee_id),
    }


@router.put(
    "/projects/{project_id}",
    response_model=ProjectResponse,
    summary="Update a project",
)
def update_project(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Update project name, description, or status."""
    return project_service.update_project_status(db, project_id, data)  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Service request management
# ---------------------------------------------------------------------------


@router.get(
    "/service-requests",
    response_model=list[ServiceRequestResponse],
    summary="List all service requests",
)
def list_service_requests(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[ServiceRequestResponse]:
    """Return all service requests for admin review."""
    return service_request_service.list_all_service_requests(db)  # type: ignore[return-value]


@router.post(
    "/service-requests/{request_id}/approve",
    response_model=ServiceRequestResponse,
    summary="Approve a service request (auto-creates project)",
)
def approve_request(
    request_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ServiceRequestResponse:
    """Approve a service request and auto-generate a project."""
    return service_request_service.approve_service_request(db, request_id)  # type: ignore[return-value]


@router.post(
    "/service-requests/{request_id}/reject",
    response_model=ServiceRequestResponse,
    summary="Reject a service request",
)
def reject_request(
    request_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ServiceRequestResponse:
    """Reject a pending service request."""
    return service_request_service.reject_service_request(db, request_id)  # type: ignore[return-value]
