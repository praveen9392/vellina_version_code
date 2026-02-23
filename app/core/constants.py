"""Application-wide constants.

Centralising enumerations and literal strings here prevents magic strings
from spreading through the codebase and makes future changes trivial.
"""

from enum import Enum


class UserRole(str, Enum):
    """Defines all possible user roles in the system.

    Using ``str`` as a mixin ensures the enum serialises to its string
    value automatically in JSON responses and database columns.

    Attributes:
        ADMIN: Full system access.
        EMPLOYEE: Assigned to projects, can update project status.
        CLIENT: Can raise service requests and view own projects.
    """

    ADMIN = "admin"
    EMPLOYEE = "employee"
    CLIENT = "client"


class ProjectStatus(str, Enum):
    """Lifecycle statuses for a project.

    Attributes:
        NOT_STARTED: Project created but work not yet begun.
        IN_PROGRESS: Active development/delivery underway.
        COMPLETED: Project fully delivered.
    """

    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class ServiceRequestStatus(str, Enum):
    """Statuses for a client service request.

    Attributes:
        PENDING: Awaiting admin decision.
        APPROVED: Admin approved; project auto-created.
        REJECTED: Admin rejected the request.
    """

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
