"""FastAPI application entry point.

This module creates the FastAPI application instance, registers all API
routers, configures CORS, and triggers database initialisation on startup.

Run locally::

    uvicorn app.main:app --reload

Deploy on Render::

    uvicorn app.main:app --host 0.0.0.0 --port 10000
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, auth, client, employee, message
from app.core.config import settings
from app.db.init_db import init_db

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        A fully configured :class:`FastAPI` application instance.
    """
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description=(
            "Production-grade Role-Based Software Company Management API. "
            "Built with FastAPI, SQLAlchemy, PostgreSQL, and JWT authentication."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # ------------------------------------------------------------------
    # CORS – adjust ``allow_origins`` to your frontend domain in production
    # ------------------------------------------------------------------
    # application.add_middleware(
    #     CORSMiddleware,
    #     allow_origins=["*"],  # Replace with specific origins in production
    #     allow_credentials=True,
    #     allow_methods=["*"],
    #     allow_headers=["*"],
    # )

    # ------------------------------------------------------------------
    # Routers
    # ------------------------------------------------------------------
    application.include_router(auth.router)
    application.include_router(admin.router)
    application.include_router(employee.router)
    application.include_router(client.router)
    application.include_router(message.router)

    # ------------------------------------------------------------------
    # Startup event
    # ------------------------------------------------------------------
    @application.on_event("startup")
    def on_startup() -> None:
        """Initialise database tables and seed admin user on first boot."""
        logger.info("Starting %s v%s …", settings.PROJECT_NAME, settings.VERSION)
        init_db()
        logger.info("Application ready.")

    return application


app: FastAPI = create_app()


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------


@app.get("/health", tags=["Health"], summary="Health check endpoint")
def health_check() -> dict:
    """Return a simple health status used by load balancers and uptime monitors.

    Returns:
        A dictionary with ``status`` and ``version`` keys.
    """
    return {"status": "ok", "version": settings.VERSION}
