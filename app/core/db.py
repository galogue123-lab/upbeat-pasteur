"""Database engine and session management."""
from typing import Generator
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings

# Create engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
)


def get_engine():
    """Get database engine."""
    return engine


def get_session() -> Generator[Session, None, None]:
    """
    Dependency to get database session.
    
    Yields:
        Session: SQLModel database session
    """
    with Session(engine) as session:
        yield session


def init_db() -> None:
    """
    Initialize database by creating all tables.
    
    Note: For production, use Alembic for migrations instead.
    """
    # Import all models here to ensure they are registered with SQLModel
    from app.models import user  # noqa: F401
    from app.models import client  # noqa: F401
    from app.models import site  # noqa: F401
    from app.models import lead  # noqa: F401
    from app.models import quote  # noqa: F401
    from app.models import job  # noqa: F401
    from app.models import job_cost  # noqa: F401
    from app.models import template  # noqa: F401
    from app.models import document  # noqa: F401
    from app.models import expense  # noqa: F401
    from app.models import budget  # noqa: F401
    from app.models import campaign  # noqa: F401
    
    SQLModel.metadata.create_all(engine)
