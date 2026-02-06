"""
SCHEMA — GraphQL Root Types

This is the "API map" — it wires together:
  - Query fields   → read resolvers
  - Mutation fields → write resolvers

The schema is the single source of truth for what the API can do.
"""

import strawberry
from typing import List, Optional

from app.schemas.book import BookType, BookInput, BookConnection
from app.resolvers.book import resolve_books, resolve_book_by_id, resolve_add_book


@strawberry.type
class Query:
    """All read operations."""

    # Paginated list of books
    books: BookConnection = strawberry.field(resolver=resolve_books)

    # Single book lookup
    book: Optional[BookType] = strawberry.field(resolver=resolve_book_by_id)


@strawberry.type
class Mutation:
    """All write operations."""

    add_book: BookType = strawberry.mutation(resolver=resolve_add_book)


schema = strawberry.Schema(query=Query, mutation=Mutation)
