"""Model registry: imports every model so Alembic can see all tables.

This module is imported **only** by:
- ``alembic/env.py`` – to populate ``Base.metadata`` before running migrations.
- ``app/db/init_db.py`` – before calling ``Base.metadata.create_all()``.

Do **not** import this module from model files or anywhere inside the app
package at module-level, as that would recreate the circular import that
this file was introduced to prevent.
"""

# Importing ``Base`` first ensures the ``DeclarativeBase`` registry exists
# before any model class is parsed.
from app.db.base import Base  # noqa: F401

# ---------------------------------------------------------------------------
# Register all ORM models with Base.metadata.
# The import order does not matter – SQLAlchemy resolves ForeignKeys lazily.
# ---------------------------------------------------------------------------
from app.models.user import User  # noqa: F401
from app.models.company import Company  # noqa: F401
from app.models.service import Service  # noqa: F401
from app.models.service_request import ServiceRequest  # noqa: F401
from app.models.project import Project, ProjectEmployee  # noqa: F401
from app.models.message import Message  # noqa: F401
