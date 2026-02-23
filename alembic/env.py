"""Alembic environment configuration.

This module is executed by Alembic when running ``alembic upgrade`` or
``alembic revision``. It reads the ``DATABASE_URL`` from the application
settings so the same ``.env`` file drives both the app and migrations.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import settings
import app.db.all_models  # noqa: F401 – registers all models with Base.metadata
from app.db.base import Base  # noqa: F401

# ---------------------------------------------------------------------------
# Alembic Config object (from alembic.ini)
# ---------------------------------------------------------------------------
config = context.config

# Override the sqlalchemy.url with our application setting so we never
# need to hardcode the connection string in alembic.ini.
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Set up Python logging as configured in alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (no live DB connection required).

    Generates SQL script from the migration files without connecting to the
    database. Useful for review or air-gapped environments.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode (live DB connection).

    Creates a real connection to the database and applies migrations
    within a transaction that is rolled back on failure.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),  # type: ignore[arg-type]
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
