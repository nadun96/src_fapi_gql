"""
MODELS LAYER — SQLAlchemy ORM Models (Internal Storage)

These represent the actual database tables.
They are NEVER exposed directly to the API consumer.
"""

from sqlalchemy.orm import Mapped, mapped_column
from app.db.database import Base


class BookDB(Base):
    """
    The 'books' table in the database.

    Mapped[] syntax tells both SQLAlchemy and the type checker
    exactly what Python type each column maps to.
    """

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(index=True)
    author: Mapped[str] = mapped_column()
    published_year: Mapped[int] = mapped_column()
