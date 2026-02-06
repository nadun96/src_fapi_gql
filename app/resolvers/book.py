"""
RESOLVERS LAYER — Business Logic (The Glue)

Resolvers connect GraphQL fields to actual data operations.
Each resolver:
  1. Gets the DB session from context
  2. Performs the database operation (async)
  3. Converts DB models → GraphQL types
  4. Returns the result

All resolvers are ASYNC to take advantage of the async DB engine.
"""

from typing import List, Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.book import BookDB
from app.schemas.book import (
    BookType,
    BookInput,
    BookConnection,
    BookEdge,
    PageInfo,
    encode_cursor,
    decode_cursor,
)


async def resolve_books(
    info,
    first: int = 10,
    after: Optional[str] = None,
) -> BookConnection:
    """
    Fetch books with CURSOR-BASED PAGINATION.

    Args:
        first: Number of items to return (default 10, max 100)
        after: Cursor — return items AFTER this position

    How it works:
        1. If 'after' cursor is provided, decode it to get the last seen ID
        2. Query books WHERE id > last_seen_id (fast indexed lookup)
        3. Fetch first+1 items to check if there's a next page
        4. Build edges with cursors and return the connection
    """
    db: AsyncSession = info.context.db

    # Clamp page size to prevent abuse
    first = min(first, 100)

    # --- Build the query ---
    query = select(BookDB).order_by(BookDB.id)

    has_previous_page = False

    if after:
        # Decode cursor → ID, then filter
        last_id = decode_cursor(after)
        query = query.where(BookDB.id > last_id)
        has_previous_page = True  # If there's an 'after', something came before

    # Fetch one extra to determine if there's a next page
    query = query.limit(first + 1)

    result = await db.execute(query)
    rows = result.scalars().all()

    # --- Determine pagination ---
    has_next_page = len(rows) > first
    books = rows[:first]  # Trim the extra item

    # --- Get total count (for UI "showing X of Y") ---
    count_result = await db.execute(select(func.count(BookDB.id)))
    total_count = count_result.scalar() or 0

    # --- Build edges ---
    edges = [
        BookEdge(
            node=BookType.from_db(book),
            cursor=encode_cursor(book.id),
        )
        for book in books
    ]

    # --- Build page info ---
    page_info = PageInfo(
        has_next_page=has_next_page,
        has_previous_page=has_previous_page,
        start_cursor=edges[0].cursor if edges else None,
        end_cursor=edges[-1].cursor if edges else None,
    )

    return BookConnection(
        edges=edges,
        page_info=page_info,
        total_count=total_count,
    )


async def resolve_book_by_id(info, book_id: int) -> Optional[BookType]:
    """Fetch a single book by its ID."""
    db: AsyncSession = info.context.db

    result = await db.execute(select(BookDB).where(BookDB.id == book_id))
    book = result.scalar_one_or_none()

    if book is None:
        return None

    return BookType.from_db(book)


async def resolve_add_book(info, book_in: BookInput) -> BookType:
    """
    Create a new book in the database.

    Steps:
      1. Convert GraphQL input → DB model
      2. Add to session, commit, refresh (to get generated ID)
      3. Convert DB model → GraphQL type and return
    """
    db: AsyncSession = info.context.db

    new_book = BookDB(
        title=book_in.title,
        author=book_in.author,
        published_year=book_in.published_year,
    )

    db.add(new_book)
    await db.commit()
    await db.refresh(new_book)

    return BookType.from_db(new_book)
