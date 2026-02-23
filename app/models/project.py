"""SQLAlchemy ORM models for ``projects`` and ``project_employees`` tables.

``Project`` represents a deliverable created either manually by an admin or
automatically when a :class:`~app.models.service_request.ServiceRequest` is
approved.

``ProjectEmployee`` is the many-to-many association table linking projects
to the employees assigned to them.

Business rule enforced at service layer:
    * Employees **cannot** remove themselves from a project.
    * Only admins may assign or unassign employees.
"""

import uuid

from sqlalchemy import Enum, ForeignKey, String, Text,Column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

from app.core.constants import ProjectStatus
from app.db.base import Base


class Project(Base):
    """ORM representation of the ``projects`` table.

    Attributes:
        id: Auto-generated UUID primary key.
        name: Short, descriptive project name.
        description: Optional longer description.
        client_id: FK to the client :class:`~app.models.user.User` who
            owns this project.
        service_id: FK to the :class:`~app.models.service.Service` being
            delivered.
        status: Current lifecycle state (not_started / in_progress /
            completed).
        created_at: UTC timestamp set automatically on row insertion.
    """

    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    client_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    service_id = Column(
        UUID(as_uuid=True),
        ForeignKey("services.id", ondelete="SET NULL"),
        nullable=True,
    )

    status = Column(
        Enum(ProjectStatus, name="projectstatus", create_type=True),
        default=ProjectStatus.NOT_STARTED,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    client = relationship("User", back_populates="projects_as_client")
    service = relationship("Service", back_populates="projects")
    employee_assignments = relationship(
        "ProjectEmployee", back_populates="project", cascade="all, delete-orphan"
    )
    messages = relationship("Message", back_populates="project")

    def __repr__(self):
        return f"<Project id={self.id} name={self.name!r} status={self.status}>"
    
class ProjectEmployee(Base):
    __tablename__ = "project_employees"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
    )

    employee_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    assigned_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    project = relationship("Project", back_populates="employee_assignments")
    employee = relationship("User", back_populates="project_assignments")

    def __repr__(self):
        return f"<ProjectEmployee project_id={self.project_id} employee_id={self.employee_id}>"