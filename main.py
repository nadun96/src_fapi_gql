"""
MAIN — Application Entry Point

This file is intentionally thin. It only:
  1. Creates the FastAPI app
  2. Registers the startup event (to init the DB)
  3. Mounts the GraphQL router

All business logic lives in the app/ package.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

from app.db.database import init_db
from app.schema import schema
from app.context import get_context


# --- LIFESPAN (runs once at startup / shutdown) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    await init_db()
    yield


# --- APP ---
app = FastAPI(title="GraphQL Books API", lifespan=lifespan)

graphql_app = GraphQLRouter(schema, context_getter=get_context)
app.include_router(graphql_app, prefix="/ql")
