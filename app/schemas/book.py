"""
SCHEMAS LAYER — GraphQL Types & Inputs (Public Interface)

These define what the API consumer sees and interacts with.
Separated from DB models so we can:
  - Hide internal fields (e.g., password hashes)
  - Shape data differently for the API vs the DB
  - Add computed/virtual fields

This module also implements CURSOR-BASED PAGINATION, the
industry-standard approach used by GitHub, Shopify, Relay, etc.
"""

import strawberry
import base64
from typing import List, Optional, Generic, TypeVar

from app.models.book import BookDB


# ---------------------------------------------------------------------------
# OBJECT TYPES — What the server sends back
# ---------------------------------------------------------------------------


@strawberry.type
class BookType:
    """A single book visible to the API consumer."""

    id: int
    title: str
    author: str
    published_year: int

    @classmethod
    def from_db(cls, instance: BookDB) -> "BookType":
        """Convert a SQLAlchemy model → GraphQL type."""
        return cls(
            id=instance.id,
            title=instance.title,
            author=instance.author,
            published_year=instance.published_year,
        )


# ---------------------------------------------------------------------------
# INPUT TYPES — What the client sends in
# ---------------------------------------------------------------------------


@strawberry.input
class BookInput:
    """Fields required to create a new book."""

    title: str
    author: str
    published_year: int


# ---------------------------------------------------------------------------
# PAGINATION TYPES — Cursor-based (Relay-style)
# ---------------------------------------------------------------------------
#
# Cursor-based pagination uses an OPAQUE CURSOR (base64-encoded ID) to
# mark position. This is superior to offset-based pagination because:
#
#   Offset: "Give me items 20-30"
#     → Breaks if items are inserted/deleted between pages
#     → DB must still scan & skip the first 20 rows
#
#   Cursor: "Give me 10 items AFTER this cursor"
#     → Stable regardless of inserts/deletes
#     → DB uses indexed WHERE id > X (fast)
#
# The Relay specification defines this structure:
#   Connection → edges[] + pageInfo
#   Edge       → node + cursor
#   PageInfo   → hasNextPage, hasPreviousPage, startCursor, endCursor


def encode_cursor(id: int) -> str:
    """Encode a book ID into an opaque cursor string."""
    return base64.b64encode(f"book:{id}".encode()).decode()


def decode_cursor(cursor: str) -> int:
    """Decode a cursor string back into a book ID."""
    decoded = base64.b64decode(cursor.encode()).decode()
    # Format is "book:123"
    return int(decoded.split(":")[1])


@strawberry.type
class PageInfo:
    """Metadata about the current page of results."""

    has_next_page: bool
    has_previous_page: bool
    start_cursor: Optional[str]
    end_cursor: Optional[str]


@strawberry.type
class BookEdge:
    """
    A single item in the paginated list.
    'node'   = the actual book data
    'cursor' = opaque pointer to this item's position
    """

    node: BookType
    cursor: str


@strawberry.type
class BookConnection:
    """
    The paginated response wrapper.
    'edges'     = list of BookEdge items
    'page_info' = pagination metadata
    'total_count' = total number of books (useful for UI "Page X of Y")
    """

    edges: List[BookEdge]
    page_info: PageInfo
    total_count: int
