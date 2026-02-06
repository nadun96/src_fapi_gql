"""
DATABASE LAYER — Async Engine & Session Factory

This module sets up the async SQLAlchemy engine and session.
In production, you'd swap the URL for PostgreSQL + asyncpg:
    "postgresql+asyncpg://user:pass@host/db"

Why async?
- A sync DB call BLOCKS the entire thread while waiting for the DB.
- An async DB call YIELDS control back to the event loop, letting
  FastAPI handle other requests while the DB query runs.
- This dramatically improves throughput under concurrent load.
"""

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base

# aiosqlite is the async driver for SQLite (swap for asyncpg in prod)
DATABASE_URL = "sqlite+aiosqlite:///./books.db"

# echo=True logs SQL statements — turn off in production
engine = create_async_engine(DATABASE_URL, echo=False)

# async_sessionmaker replaces sessionmaker for async usage
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevents lazy-load errors after commit
)

# Base class for all ORM models
Base = declarative_base()


async def init_db():
    """Create all tables. Called once at app startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncSession:  # type: ignore[misc]
    """
    Dependency that yields an async DB session per request.
    The session is automatically closed when the request ends.
    """
    async with AsyncSessionLocal() as session:
        yield session
