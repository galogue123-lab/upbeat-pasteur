"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlmodel import select

from app.api.v1 import admin_router
from app.api.v1.router import router as api_v1_router
from app.core.config import settings
from app.core.db import get_session, init_db
from app.core.security import hash_password
from app.models.user import User

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def create_superuser() -> None:
    """Create first superuser if it doesn't exist."""
    try:
        with next(get_session()) as session:
            # Check if superuser exists
            existing_user = session.exec(
                select(User).where(User.email == settings.FIRST_SUPERUSER_EMAIL)
            ).first()

            if not existing_user:
                superuser = User(
                    email=settings.FIRST_SUPERUSER_EMAIL,
                    hashed_password=hash_password(settings.FIRST_SUPERUSER_PASSWORD),
                    full_name="System Administrator",
                    is_active=True,
                    is_superuser=True,
                    role="admin",
                )
                session.add(superuser)
                session.commit()
                logger.info(f"Created superuser: {settings.FIRST_SUPERUSER_EMAIL}")
            else:
                logger.info(
                    f"Superuser already exists: {settings.FIRST_SUPERUSER_EMAIL}"
                )
    except Exception as e:
        logger.error(f"Failed to create superuser: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan context manager for startup and shutdown events.

    Args:
        app: FastAPI application instance

    Yields:
        None
    """
    # Startup: Initialize database and create superuser
    logger.info("Starting up...")
    init_db()
    create_superuser()
    logger.info("Startup complete")
    yield
    # Shutdown: Clean up resources if needed
    logger.info("Shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS + ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle validation errors."""
    logger.warning(
        f"Validation error at {request.url.path}: {exc.errors()}",
        extra={"path": request.url.path, "errors": exc.errors()},
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "path": request.url.path,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle all unhandled exceptions."""
    logger.error(
        f"Unhandled exception at {request.url.path}: {str(exc)}",
        exc_info=True,
        extra={"path": request.url.path},
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal Server Error",
            "path": request.url.path,
        },
    )


@app.get("/")
def root() -> JSONResponse:
    """
    Root endpoint - redirects to /admin/

    Returns:
        JSONResponse: Redirect to /admin/
    """
    from fastapi.responses import RedirectResponse

    return RedirectResponse(
        url="/admin/", status_code=status.HTTP_307_TEMPORARY_REDIRECT
    )


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        dict: Status with "ok"
    """
    return {"status": "ok"}


@app.get("/health")
def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        dict: Status information
    """
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
    }


# Include API v1 router
app.include_router(api_v1_router, prefix=settings.API_V1_STR)
app.include_router(admin_router.router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
