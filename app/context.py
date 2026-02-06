"""
CONTEXT — Per-Request Shared State

The context is created fresh for EVERY GraphQL request.
It carries resources that resolvers need — primarily the DB session.

In a real app you'd also put:
  - current_user (from auth middleware)
  - DataLoader instances (for N+1 batching)
  - Feature flags, tracing spans, etc.
"""

from fastapi import Depends
from strawberry.fastapi import BaseContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db


class Context(BaseContext):
    def __init__(self, db: AsyncSession):
        self.db = db


async def get_context(db: AsyncSession = Depends(get_db)):
    """FastAPI dependency that builds the GraphQL context."""
    return Context(db=db)
