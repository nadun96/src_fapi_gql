# GraphQL — A Complete Guide

## Table of Contents

1. [What is GraphQL?](#what-is-graphql)
2. [The Problem GraphQL Solves](#the-problem-graphql-solves)
3. [GraphQL vs REST — Side by Side](#graphql-vs-rest--side-by-side)
4. [Core Concepts](#core-concepts)
   - [Schema](#1-schema)
   - [Types](#2-types)
   - [Queries](#3-queries)
   - [Mutations](#4-mutations)
   - [Subscriptions](#5-subscriptions)
   - [Resolvers](#6-resolvers)
5. [How a GraphQL Request Works (Step by Step)](#how-a-graphql-request-works-step-by-step)
6. [The Type System in Detail](#the-type-system-in-detail)
7. [Pagination — The Industry Standard Way](#pagination--the-industry-standard-way)
8. [Async Databases — Why the Industry Uses Them](#async-databases--why-the-industry-uses-them)
9. [Clean Architecture — This Project's Structure](#clean-architecture--this-projects-structure)
10. [GraphQL in the Industry](#graphql-in-the-industry)
11. [Common Patterns & Best Practices](#common-patterns--best-practices)
12. [Running This Project](#running-this-project)
13. [Learning Path](#learning-path)

---

## What is GraphQL?

GraphQL is a **query language for APIs** and a **runtime for executing those queries** with your existing data. It was developed internally by Facebook in 2012 and open-sourced in 2015.

Think of it this way:

- **SQL** is a query language for **databases**
- **GraphQL** is a query language for **APIs**

Instead of the server deciding what data to send back (like REST does), **the client decides exactly what data it needs**, and the server returns precisely that — nothing more, nothing less.

```
┌───────────┐         GraphQL Query          ┌───────────┐
│           │  ──────────────────────────►    │           │
│  Client   │  "Give me title and author"    │  Server   │
│ (Browser) │                                │  (API)    │
│           │  ◄──────────────────────────   │           │
└───────────┘   { title, author } only!      └───────────┘
```

---

## The Problem GraphQL Solves

### The REST Problem: Over-fetching & Under-fetching

Imagine you're building a mobile app that shows a list of book titles. With REST:

**Over-fetching** — You call `GET /api/books` and get back:

```json
[
  {
    "id": 1,
    "title": "Dune",
    "author": "Frank Herbert",
    "published_year": 1965,
    "isbn": "978-0441172719",
    "page_count": 688,
    "publisher": "Chilton Books",
    "synopsis": "A very long text..."
  }
]
```

You only needed the `title`, but the server sent **everything**. That's wasted bandwidth, especially on mobile.

**Under-fetching** — You need a book's title AND its reviews. REST forces two calls:

```
GET /api/books/1          → { title, author, ... }
GET /api/books/1/reviews  → [ { rating, text }, ... ]
```

Two round trips to the server. On slow networks, this is painful.

### The GraphQL Solution

With GraphQL, one request gets exactly what you need:

```graphql
query {
  book(id: 1) {
    title
    reviews {
      rating
      text
    }
  }
}
```

Response:

```json
{
  "data": {
    "book": {
      "title": "Dune",
      "reviews": [
        { "rating": 5, "text": "Masterpiece!" }
      ]
    }
  }
}
```

**One request. Exact data. No waste.**

---

## GraphQL vs REST — Side by Side

| Aspect | REST | GraphQL |
|---|---|---|
| **Endpoints** | Many (`/users`, `/books`, `/reviews`) | One (`/graphql`) |
| **Data shape** | Server decides | Client decides |
| **Over-fetching** | Common problem | Eliminated |
| **Under-fetching** | Requires multiple calls | Single query |
| **Versioning** | `/api/v1/`, `/api/v2/` | No versioning needed (evolve schema) |
| **Documentation** | External (Swagger/OpenAPI) | Built-in (introspection) |
| **HTTP methods** | GET, POST, PUT, DELETE | POST only (typically) |
| **Caching** | Easy (HTTP caching by URL) | More complex (needs client-side tools) |
| **Learning curve** | Lower | Higher initially |
| **Tooling** | Mature | Rapidly growing |

---

## Core Concepts

### 1. Schema

The **schema** is the contract between the client and the server. It defines:

- What data can be **queried** (read)
- What data can be **mutated** (created/updated/deleted)
- The **shape** of all data types

Think of it as the "menu" at a restaurant — it tells you everything you can order.

```graphql
# This is a GraphQL Schema Definition Language (SDL) example
type Query {
  books(first: Int, after: String): BookConnection!
  book(bookId: Int!): Book
}

type Mutation {
  addBook(bookIn: BookInput!): Book!
}
```

The `!` means "non-nullable" — the field is guaranteed to have a value.

---

### 2. Types

Types are the building blocks of a GraphQL schema. Everything in GraphQL revolves around types.

#### Scalar Types (Primitives)

```
Int       → Integer (e.g., 42)
Float     → Decimal (e.g., 3.14)
String    → Text (e.g., "hello")
Boolean   → true / false
ID        → Unique identifier (serialized as String)
```

#### Object Types

Define the shape of your data:

```graphql
type Book {
  id: Int!
  title: String!
  author: String!
  published_year: Int!
}
```

In this project (Python + Strawberry), this is defined in `app/schemas/book.py`:

```python
@strawberry.type
class BookType:
    id: int
    title: str
    author: str
    published_year: int
```

#### Input Types

Special types used to **send data to the server** (for mutations):

```graphql
input BookInput {
  title: String!
  author: String!
  published_year: Int!
}
```

In Python:

```python
@strawberry.input
class BookInput:
    title: str
    author: str
    published_year: int
```

#### Why separate Input vs Object types?

- **Object types** = what the server *sends back* (output)
- **Input types** = what the client *sends in* (input)

They might look similar but serve different purposes. Object types can have resolvers and circular references; input types cannot.

---

### 3. Queries

Queries are how you **read/fetch** data. They are the GraphQL equivalent of a `GET` request.

```graphql
# Paginated query: get first 5 books
query {
  books(first: 5) {
    edges {
      node {
        id
        title
        author
      }
      cursor
    }
    pageInfo {
      hasNextPage
      endCursor
    }
    totalCount
  }
}

# Query with arguments: get a specific book
query {
  book(bookId: 1) {
    title
    publishedYear
  }
}

# Named query (good practice for debugging)
query GetFirstPage {
  books(first: 10) {
    edges {
      node { title }
    }
  }
}
```

The server responds with JSON matching the exact shape of your query:

```json
{
  "data": {
    "books": {
      "edges": [
        {
          "node": { "id": 1, "title": "Dune", "author": "Frank Herbert" },
          "cursor": "Ym9vazox"
        }
      ],
      "pageInfo": {
        "hasNextPage": true,
        "endCursor": "Ym9vazox"
      },
      "totalCount": 42
    }
  }
}
```

---

### 4. Mutations

Mutations are how you **write/modify** data. They are the GraphQL equivalent of `POST`, `PUT`, `DELETE`.

```graphql
mutation {
  addBook(bookIn: {
    title: "Neuromancer"
    author: "William Gibson"
    publishedYear: 1984
  }) {
    id
    title
  }
}
```

Key insight: **A mutation also returns data**, so the client immediately gets the created/updated object without a second request.

```json
{
  "data": {
    "addBook": {
      "id": 3,
      "title": "Neuromancer"
    }
  }
}
```

---

### 5. Subscriptions

Subscriptions provide **real-time data** via WebSockets. When data changes on the server, connected clients are automatically notified.

```graphql
subscription {
  bookAdded {
    id
    title
  }
}
```

This keeps a connection open. Whenever a new book is added, the client receives a push notification with the new book's data. (Not implemented in this project, but it's a core concept.)

---

### 6. Resolvers

Resolvers are **functions that actually fetch the data** for each field in your schema. They are the bridge between GraphQL and your data source (database, REST API, file, etc.).

```
Query         →  Resolver Function        →  Data Source
──────         ────────────────────         ───────────
books     →    resolve_books()          →    SQLite DB (async)
book      →    resolve_book_by_id()     →    SQLite DB (async)
addBook   →    resolve_add_book()       →    SQLite DB (async)
```

In this project (`app/resolvers/book.py`):

```python
async def resolve_books(info, first: int = 10, after: Optional[str] = None) -> BookConnection:
    db: AsyncSession = info.context.db       # Get async DB session
    query = select(BookDB).order_by(BookDB.id)

    if after:
        last_id = decode_cursor(after)
        query = query.where(BookDB.id > last_id)

    query = query.limit(first + 1)           # +1 to check for next page
    result = await db.execute(query)         # ASYNC database call
    rows = result.scalars().all()
    # ... build and return BookConnection
```

**Every field** in a GraphQL schema has a resolver. For simple fields (like `title: str`), the framework generates a default resolver that just returns the attribute value.

---

## How a GraphQL Request Works (Step by Step)

Here's what happens when a client sends a paginated query to this project:

```
Step 1: Client sends POST request
─────────────────────────────────
POST /ql
Content-Type: application/json

{
  "query": "{ books(first: 2) { edges { node { title } cursor } pageInfo { hasNextPage endCursor } } }"
}


Step 2: FastAPI receives the request
─────────────────────────────────────
FastAPI routes /ql → GraphQLRouter
  → get_context() runs
  → Async DB session is created
  → Context object is built with the session


Step 3: Strawberry parses & validates the query
────────────────────────────────────────────────
Parser checks:
  ✓ "books" exists in Query type
  ✓ "first" is a valid argument (Int)
  ✓ "edges", "node", "cursor" exist in BookConnection / BookEdge
  ✓ "pageInfo", "hasNextPage", "endCursor" exist in PageInfo
  ✗ Would reject "foo" (not in schema)


Step 4: Async resolver executes
───────────────────────────────
resolve_books(info, first=2) is called
  → info.context.db gives the AsyncSession
  → SELECT * FROM books ORDER BY id LIMIT 3  (first+1)
  → await db.execute(query)  ← NON-BLOCKING!
  → While waiting, FastAPI handles other requests
  → Results come back → build edges + cursors + pageInfo


Step 5: Response is shaped & returned
──────────────────────────────────────
{
  "data": {
    "books": {
      "edges": [
        { "node": { "title": "Dune" }, "cursor": "Ym9vazox" },
        { "node": { "title": "1984" }, "cursor": "Ym9vazoy" }
      ],
      "pageInfo": {
        "hasNextPage": true,
        "endCursor": "Ym9vazoy"
      }
    }
  }
}


Step 6: Client requests next page
──────────────────────────────────
{
  "query": "{ books(first: 2, after: \"Ym9vazoy\") { edges { node { title } } } }"
}
→ Cursor decoded → id=2
→ SELECT * FROM books WHERE id > 2 ORDER BY id LIMIT 3
→ Returns next batch!
```

---

## The Type System in Detail

GraphQL's type system is what makes it powerful. Here's a deeper look:

### Nullability

```graphql
String    → Can be null (nullable)
String!   → Cannot be null (non-nullable)
[String]  → Nullable list of nullable strings
[String!] → Nullable list of non-nullable strings
[String!]!→ Non-nullable list of non-nullable strings
```

### Enums

```graphql
enum Genre {
  FICTION
  NON_FICTION
  SCIENCE
  FANTASY
}

type Book {
  title: String!
  genre: Genre!
}
```

### Interfaces

```graphql
interface Media {
  title: String!
  year: Int!
}

type Book implements Media {
  title: String!
  year: Int!
  author: String!
}

type Movie implements Media {
  title: String!
  year: Int!
  director: String!
}
```

### Fragments (Client-side reuse)

```graphql
fragment BookBasics on BookType {
  id
  title
  author
}

query {
  books(first: 10) {
    edges {
      node {
        ...BookBasics
      }
    }
  }
}
```

### Variables (Parameterized queries)

```graphql
query GetPage($count: Int!, $cursor: String) {
  books(first: $count, after: $cursor) {
    edges {
      node { title }
      cursor
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}

# Variables sent separately:
# { "count": 10, "cursor": "Ym9vazox" }
```

---

## Pagination — The Industry Standard Way

### Why Paginate?

Returning ALL records in a single response is dangerous:

- **10 records?** Fine.
- **10,000 records?** Slow response, high memory usage.
- **1,000,000 records?** Server crashes, network timeout, client freezes.

Every production GraphQL API uses pagination.

### Two Approaches

#### Offset-based (Simple but Flawed)

```graphql
# "Give me items 20 through 30"
query {
  books(offset: 20, limit: 10) {
    title
  }
}
```

**Problems:**
- If a book is deleted while you're paginating, you skip an item or see a duplicate
- The database still scans and skips the first 20 rows (`OFFSET 20` is slow on large tables)
- Not suitable for real-time feeds where data changes frequently

#### Cursor-based (Industry Standard) ✅

```graphql
# "Give me 10 items AFTER this position"
query {
  books(first: 10, after: "Ym9vazoy") {
    edges {
      node { title }
      cursor
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

**Advantages:**
- Stable even when data is inserted or deleted between page loads
- Database uses `WHERE id > X` which is an indexed O(log n) lookup — blazing fast
- Used by GitHub, Shopify, Facebook, Relay, and most production APIs

### How Cursors Work in This Project

```
Step 1: ENCODE — Book ID → Opaque Cursor
─────────────────────────────────────────
  Book ID 42  →  base64("book:42")  →  "Ym9vazo0Mg=="

  Why opaque? So clients can't reverse-engineer pagination
  logic or make assumptions about cursor format.


Step 2: CLIENT sends cursor to get next page
─────────────────────────────────────────────
  { books(first: 5, after: "Ym9vazo0Mg==") { ... } }


Step 3: DECODE — Cursor → Book ID for SQL query
────────────────────────────────────────────────
  "Ym9vazo0Mg=="  →  base64_decode  →  "book:42"  →  42
  SQL: SELECT * FROM books WHERE id > 42 ORDER BY id LIMIT 6
                                                      ↑
                                                  first+1 to detect next page


Step 4: BUILD Response
──────────────────────
  Got 6 rows? → has_next_page = True, return first 5
  Got 5 or fewer? → has_next_page = False, return all
```

### The Connection / Edge / Node Pattern (Relay Spec)

This is the industry-standard structure for paginated responses:

```
BookConnection                    ← "The paginated list"
├── edges[]                       ← "Array of wrapped items"
│   ├── BookEdge                  ← "One item in the list"
│   │   ├── node: BookType        ← "The actual data"
│   │   └── cursor: String        ← "Position marker for this item"
│   └── ...
├── pageInfo                      ← "Pagination metadata"
│   ├── hasNextPage: Boolean
│   ├── hasPreviousPage: Boolean
│   ├── startCursor: String
│   └── endCursor: String
└── totalCount: Int               ← "Total items across all pages"
```

Implementation in this project (`app/schemas/book.py`):

```python
@strawberry.type
class PageInfo:
    has_next_page: bool
    has_previous_page: bool
    start_cursor: Optional[str]
    end_cursor: Optional[str]

@strawberry.type
class BookEdge:
    node: BookType       # The actual book
    cursor: str          # This item's cursor

@strawberry.type
class BookConnection:
    edges: List[BookEdge]
    page_info: PageInfo
    total_count: int
```

### Pagination Query Examples

```graphql
# First page — 5 items
query {
  books(first: 5) {
    edges {
      node { id title author }
      cursor
    }
    pageInfo {
      hasNextPage
      endCursor        # ← Save this!
    }
    totalCount
  }
}

# Next page — use endCursor from previous response
query {
  books(first: 5, after: "Ym9vazo1") {
    edges {
      node { id title author }
      cursor
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

---

## Async Databases — Why the Industry Uses Them

### The Problem with Sync

```python
# SYNC — Blocks the thread
def resolve_books(info):
    db = info.context.db
    result = db.query(BookDB).all()   # Thread is BLOCKED here
    return result                      # Nothing else can run until DB responds
```

When a sync resolver runs a database query, the entire thread **freezes** until the DB responds. If 100 users hit your API at the same time, you need 100 threads — each one sitting idle waiting for I/O.

### The Async Solution

```python
# ASYNC — Yields control back to event loop
async def resolve_books(info):
    db = info.context.db
    result = await db.execute(query)   # Yields control while waiting
    return result                       # Event loop handles other requests meanwhile
```

With `await`, the event loop is told: *"I'm waiting for the database — go handle other requests."* When the database responds, execution resumes exactly where it left off.

### Visual Comparison

```
SYNC (Thread-based):
────────────────────
Thread 1: [Request A ████ WAITING... ████ Response A]
Thread 2:            [Request B ████ WAITING... ████ Response B]
Thread 3:                       [Request C ████ WAITING... ████ Response C]
→ 3 threads consumed, mostly idle


ASYNC (Event-loop):
───────────────────
Event Loop: [Req A ██]                    [Req A contd ██ → Response A]
                     [Req B ██]      [Req B contd ██ → Response B]
                              [Req C ██]                [Req C ██ → Response C]
→ 1 thread handles all 3, no idle waiting!
```

### What Changed in This Project

| Component | Before (Sync) | After (Async) |
|---|---|---|
| **Engine** | `create_engine()` | `create_async_engine()` |
| **Session** | `sessionmaker()` | `async_sessionmaker()` |
| **Session type** | `Session` | `AsyncSession` |
| **Driver** | `sqlite:///` | `sqlite+aiosqlite:///` |
| **Queries** | `db.query(BookDB).all()` | `await db.execute(select(BookDB))` |
| **Commit** | `db.commit()` | `await db.commit()` |
| **Resolvers** | `def resolve_books()` | `async def resolve_books()` |
| **Dependency** | `yield` generator | `async with` context manager |

### Production Database Drivers

| Database | Sync Driver | Async Driver |
|---|---|---|
| SQLite | `sqlite3` (built-in) | `aiosqlite` |
| PostgreSQL | `psycopg2` | `asyncpg` ✅ (most common in production) |
| MySQL | `mysqlclient` | `aiomysql` |
| SQL Server | `pyodbc` | `aioodbc` |

In production, you'd simply swap the connection string:

```python
# Development
DATABASE_URL = "sqlite+aiosqlite:///./books.db"

# Production
DATABASE_URL = "postgresql+asyncpg://user:pass@host:5432/mydb"
```

---

## Clean Architecture — This Project's Structure

### Why Not One Big File?

A single `main.py` works for learning, but in production:

- **Multiple developers** edit different features → merge conflicts in one file
- **Testing** is hard when everything is coupled together
- **Finding code** takes longer as the file grows
- **Reuse** is impossible (can't import just the models)

### The Clean Architecture Principle

Each layer has a **single responsibility** and only depends on the layer below it:

```
┌─────────────────────────────────────────────────────────────┐
│                      main.py                                │
│              Thin entry point. Creates app,                 │
│              mounts router, runs startup.                   │
├─────────────────────────────────────────────────────────────┤
│                   app/schema.py                             │
│           Wires Query + Mutation root types.                │
│           The "API map" — what operations exist.            │
├──────────────────────┬──────────────────────────────────────┤
│  app/resolvers/      │         app/context.py               │
│  Business logic.     │     Per-request shared state.        │
│  Async functions     │     Carries DB session,              │
│  that fetch/save.    │     auth info, etc.                  │
├──────────────────────┴──────────────────────────────────────┤
│                   app/schemas/                              │
│          GraphQL Types & Inputs.                            │
│          The "public interface" — what clients see.         │
│          Pagination types (Connection, Edge, PageInfo).     │
├─────────────────────────────────────────────────────────────┤
│                   app/models/                               │
│          SQLAlchemy ORM Models.                             │
│          The "internal storage" — database tables.          │
│          NEVER exposed directly to the API.                 │
├─────────────────────────────────────────────────────────────┤
│                   app/db/                                   │
│          Async engine, session factory, init_db().          │
│          Infrastructure — how we connect to the DB.         │
└─────────────────────────────────────────────────────────────┘
```

### Project File Structure

```
gql/
├── main.py                    # Entry point (thin)
├── pyproject.toml             # Dependencies
├── README.md                  # This file
│
└── app/                       # Application package
    ├── __init__.py
    ├── schema.py              # Root Query & Mutation types
    ├── context.py             # Per-request context (DB session)
    │
    ├── db/                    # DATABASE LAYER
    │   ├── __init__.py
    │   └── database.py        # Async engine, session factory
    │
    ├── models/                # ORM LAYER
    │   ├── __init__.py
    │   └── book.py            # BookDB table definition
    │
    ├── schemas/               # GRAPHQL TYPES LAYER
    │   ├── __init__.py
    │   └── book.py            # BookType, BookInput, pagination types
    │
    └── resolvers/             # BUSINESS LOGIC LAYER
        ├── __init__.py
        └── book.py            # resolve_books, resolve_add_book, etc.
```

### How the Layers Connect

```
Client Request
      │
      ▼
┌─ main.py ──────────────────────────────────────────────┐
│  app = FastAPI()                                       │
│  graphql_app = GraphQLRouter(schema, context_getter)   │
└────────────────────────────┬───────────────────────────┘
                             │
      ┌──────────────────────┼──────────────────────┐
      ▼                      ▼                      ▼
 app/context.py        app/schema.py          app/db/database.py
 Creates Context       Defines Query          Provides AsyncSession
 with DB session       & Mutation types       via get_db()
      │                      │
      │                      ▼
      │              app/resolvers/book.py
      │              Async resolver functions
      └──────────►   access db via info.context.db
                             │
                     ┌───────┴────────┐
                     ▼                ▼
            app/models/book.py   app/schemas/book.py
            BookDB (internal)    BookType (public)
            Database table       API response shape
```

### Each File's Responsibility

| File | Responsibility | Depends On |
|---|---|---|
| `main.py` | Create app, mount router, startup | schema, context |
| `app/schema.py` | Define root Query & Mutation types | resolvers, schemas |
| `app/context.py` | Build per-request context with DB session | db |
| `app/resolvers/book.py` | Business logic: fetch, paginate, create | models, schemas |
| `app/schemas/book.py` | GraphQL types, inputs, pagination types | models |
| `app/models/book.py` | SQLAlchemy table definitions | db |
| `app/db/database.py` | Async engine, session factory, init | — (no app deps) |

### Scaling the Architecture

When the project grows, you add more files — not bigger files:

```
app/
├── models/
│   ├── book.py          # Books table
│   ├── user.py          # Users table (new!)
│   └── review.py        # Reviews table (new!)
│
├── schemas/
│   ├── book.py          # Book GraphQL types
│   ├── user.py          # User GraphQL types (new!)
│   └── review.py        # Review GraphQL types (new!)
│
├── resolvers/
│   ├── book.py          # Book resolvers
│   ├── user.py          # User resolvers (new!)
│   └── review.py        # Review resolvers (new!)
│
├── services/            # NEW LAYER (optional)
│   ├── email.py         # Email sending logic
│   └── search.py        # Full-text search logic
│
└── middleware/           # NEW LAYER (optional)
    ├── auth.py          # JWT validation
    └── rate_limit.py    # Rate limiting
```

---

## GraphQL in the Industry

### Who Uses GraphQL?

| Company | Usage |
|---|---|
| **Meta (Facebook)** | Created GraphQL. Powers News Feed, Messenger, Instagram |
| **GitHub** | Their v4 API is entirely GraphQL (REST is v3) |
| **Shopify** | Storefront and Admin APIs are GraphQL-first |
| **Netflix** | Uses a federated GraphQL gateway for microservices |
| **Twitter/X** | Migrated many internal APIs to GraphQL |
| **Airbnb** | Uses GraphQL for frontend applications |
| **PayPal** | Checkout and merchant APIs |
| **The New York Times** | Content delivery APIs |
| **Atlassian** | Jira, Confluence APIs |
| **Pinterest** | Mobile app data layer |

### Common Industry Use Cases

#### 1. Backend for Frontend (BFF)

The most common pattern. GraphQL acts as a single gateway that aggregates data from multiple backend services:

```
┌──────────┐
│  Mobile   │──┐
│   App     │  │    ┌─────────────┐    ┌──────────────┐
└──────────┘  ├──►│   GraphQL   │──►│  Users Service│
┌──────────┐  │    │   Gateway    │──►│  Orders Service│
│   Web    │──┤    │             │──►│  Products Svc │
│   App    │  │    └─────────────┘    └──────────────┘
└──────────┘  │
┌──────────┐  │
│  Smart   │──┘
│   TV     │
└──────────┘
```

#### 2. API Gateway (Federation)

Large companies split their GraphQL schema across teams using **Apollo Federation**:

```
                    ┌────────────────────┐
                    │  Federated Gateway │
                    └────────┬───────────┘
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │ Users Subgraph│ │Orders Subgraph│ │Products Sub. │
    │  (Team A)     │ │  (Team B)     │ │  (Team C)    │
    └──────────────┘ └──────────────┘ └──────────────┘
```

#### 3. Mobile Applications

GraphQL is especially popular for mobile because:
- **Bandwidth savings**: Request only needed fields
- **Single round trip**: Reduce latency on cellular networks
- **No versioning**: Evolve API without breaking old app versions
- **Pagination**: Load data page-by-page as user scrolls

### Industry Tools & Ecosystem

| Tool | Purpose |
|---|---|
| **Apollo Server/Client** | Most popular JS/TS GraphQL framework |
| **Strawberry** | Modern Python GraphQL library (used here) |
| **Hasura** | Auto-generates GraphQL API from a database |
| **Apollo Federation** | Compose multiple GraphQL services |
| **GraphQL Code Generator** | Generates typed client code from schema |
| **Relay** | Facebook's GraphQL client (uses cursor pagination) |
| **DataLoader** | Batching & caching to solve the N+1 problem |
| **GraphiQL / Apollo Studio** | Interactive query editors |

---

## Common Patterns & Best Practices

### 1. The N+1 Problem

The most common performance pitfall in GraphQL:

```graphql
query {
  books {           # 1 query to get all books
    author {        # N queries to get each author (one per book!)
      name
    }
  }
}
```

**Solution: DataLoader** — batches individual lookups into a single query.

```python
# Without DataLoader: 100 books = 101 queries
# With DataLoader:    100 books = 2 queries (1 for books, 1 for all authors)
```

### 2. Always Paginate

Never return unbounded lists in production. This project uses cursor-based pagination on the `books` query — see the [Pagination](#pagination--the-industry-standard-way) section.

### 3. Error Handling

GraphQL returns errors alongside data (partial success is possible):

```json
{
  "data": {
    "book": null
  },
  "errors": [
    {
      "message": "Book not found",
      "locations": [{ "line": 2, "column": 3 }],
      "path": ["book"]
    }
  ]
}
```

### 4. Authentication & Authorization

Typically handled via the context:

```python
class Context(BaseContext):
    def __init__(self, db: AsyncSession, current_user: User):
        self.db = db
        self.current_user = current_user

# In a resolver:
async def resolve_secret_data(info):
    if not info.context.current_user.is_admin:
        raise PermissionError("Not authorized")
    return await get_secret_data(info.context.db)
```

### 5. Schema Design Principles

- **Think in graphs, not endpoints**: Model relationships between objects
- **Design for the client**: What does the UI need?
- **Always paginate lists**: Use cursor-based connections
- **Use async I/O**: Don't block threads waiting for databases
- **Separate layers**: DB models ≠ GraphQL types
- **Make fields non-nullable by default**: Only allow null when meaningful

---

## Running This Project

```bash
# Install dependencies (includes aiosqlite for async SQLite)
uv sync

# Start the server
uv run uvicorn main:app --reload

# Open the GraphQL playground in your browser
# → http://localhost:8000/ql
```

### Example Queries to Try in the Playground

**Add some books first:**

```graphql
mutation {
  addBook(bookIn: {
    title: "Dune"
    author: "Frank Herbert"
    publishedYear: 1965
  }) {
    id
    title
  }
}
```

```graphql
mutation {
  addBook(bookIn: {
    title: "1984"
    author: "George Orwell"
    publishedYear: 1949
  }) {
    id
    title
  }
}
```

**Get first page of books (paginated):**

```graphql
query {
  books(first: 2) {
    edges {
      node {
        id
        title
        author
        publishedYear
      }
      cursor
    }
    pageInfo {
      hasNextPage
      hasPreviousPage
      endCursor
    }
    totalCount
  }
}
```

**Get next page using the cursor:**

```graphql
query {
  books(first: 2, after: "Ym9vazoy") {
    edges {
      node {
        id
        title
        author
      }
      cursor
    }
    pageInfo {
      hasNextPage
      endCursor
    }
  }
}
```

**Get a single book by ID:**

```graphql
query {
  book(bookId: 1) {
    title
    author
    publishedYear
  }
}
```

---

## Learning Path

### Beginner

1. Understand the difference between REST and GraphQL
2. Learn the SDL (Schema Definition Language)
3. Write basic queries and mutations
4. Understand types, fields, and resolvers
5. Build a simple CRUD API (like this project!)

### Intermediate

6. Implement cursor-based pagination (Connection/Edge/Node)
7. Convert to async database operations
8. Learn about the N+1 problem and DataLoader
9. Add authentication/authorization via context
10. Structure code with clean architecture

### Advanced

11. Schema federation and stitching
12. Subscriptions and real-time features
13. Custom scalars and directives
14. Performance monitoring and tracing
15. Schema governance across teams

### Recommended Resources

- [Official GraphQL Docs](https://graphql.org/learn/)
- [How to GraphQL](https://www.howtographql.com/) — Free full-stack tutorial
- [Strawberry Docs](https://strawberry.rocks/docs) — Python library used here
- [Relay Pagination Spec](https://relay.dev/graphql/connections.htm) — The cursor pagination standard
- [Apollo Docs](https://www.apollographql.com/docs/) — Industry-standard tooling
- [GraphQL Spec](https://spec.graphql.org/) — The formal specification
