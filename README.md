# Library Management System

A centralised, full-stack library management application with an ETL analytics
pipeline. Phase 1 covers books, borrowers, borrow/return transactions, search,
and a live dashboard. Phase 2 adds a Python/Pandas ETL pipeline that imports
CSV datasets, cleans data, and populates analytics-ready reporting tables,
surfaced through dedicated API endpoints and a dashboard UI.

> **Stack:** FastAPI · SQLAlchemy · SQLite · Pydantic v2 · Pandas · React 18 ·
> React Router · Axios · Vite.

---

## Table of contents

1. [Features](#features)
2. [ETL workflow (Phase 2)](#etl-workflow-phase-2)
3. [Architecture overview](#architecture-overview)
4. [Tech stack](#tech-stack)
5. [Project structure](#project-structure)
6. [Installation](#installation)
7. [Running the backend](#running-the-backend)
8. [Running the ETL pipeline](#running-the-etl-pipeline)
9. [Running the frontend](#running-the-frontend)
10. [Docker Compose](#docker-compose)
11. [API endpoints](#api-endpoints)
12. [Analytics API endpoints](#analytics-api-endpoints)
13. [Sample requests & responses](#sample-requests--responses)
14. [Postman testing examples](#postman-testing-examples)
15. [Tests](#tests)
16. [Screenshots](#screenshots)
17. [Future enhancements](#future-enhancements)

---

## Features

**Phase 1 – Core library management:**
- Book management: add/edit/delete books with ISBN uniqueness enforced.
- Borrower management: add/edit/delete borrowers with unique emails.
- Borrow workflow: only available books can be borrowed; book is
  marked unavailable atomically with creating the transaction.
- Return workflow: marks return date and flips the book back to available.
- Search: keyword (any field) plus dedicated title/author/category
  filters, all partial-matching and case-insensitive.
- Dashboard: total books, available, borrowed, total borrowers,
  active loans, recent activity.
- Strict server- and client-side validation; uniform `{success, message,
  data}` JSON envelope; centralised error handling.
- Auto-generated Swagger and ReDoc docs.

**Phase 2 – ETL analytics pipeline:**
- CSV datasets for books (55), borrowers (55), and transactions (120+)
  stored in `datasets/`.
- Python/Pandas ETL pipeline: Extract → Transform → Load with full
  audit logging.
- Pre-computed analytics tables: most borrowed books, category stats,
  monthly trends, overdue transactions.
- Six new analytics API endpoints.
- Analytics dashboard page with KPI tiles, bar charts, column charts,
  category cards, overdue table, and ETL run history.

## ETL workflow (Phase 2)

```
datasets/
  books.csv          ─┐
  borrowers.csv       ├─► Extract ─► Transform ─► Load ─► Analytics tables
  transactions.csv   ─┘
```

### Stage 1 – Extract (`backend/etl/extract.py`)

Reads the three CSV files from `datasets/` into Pandas DataFrames.
No transformation is applied at this stage — raw data is preserved so
the transform stage can log exactly what was cleaned.

### Stage 2 – Transform (`backend/etl/transform.py`)

Cleans each DataFrame independently:

| Dataset      | Transformations applied                                            |
| ------------ | ------------------------------------------------------------------ |
| books        | Strip whitespace, normalise availability_status, drop nulls on required fields, deduplicate by ISBN |
| borrowers    | Strip whitespace, lowercase email, drop nulls, deduplicate by email |
| transactions | Parse borrow_date/return_date with `pd.to_datetime`, drop invalid dates, drop exact duplicates |

All dropped rows are counted and logged as warnings.

### Stage 3 – Load (`backend/etl/load.py`)

1. **Upsert books** – insert new books; update title/author/category for existing ISBNs.
2. **Upsert borrowers** – insert new borrowers; update name/phone for existing emails.
3. **Insert transactions** – skip rows where book or borrower was not found; skip
   duplicate (book_id, borrower_id, borrow_date) combos.
4. **Update availability** – reset all books to `available`, then mark books with
   active loans (no return_date) as `borrowed`.
5. **Compute analytics tables** (refreshed on every run):
   - `book_borrow_analytics` – borrow count, active borrows, avg duration per book.
   - `category_analytics` – total borrows, unique books, active borrows per category.
   - `monthly_trend_analytics` – new borrows and returns per calendar month.
   - `overdue_analytics` – active loans past the 14-day threshold.
6. **Write ETL run log** – status, record counts, duration, and any error message.

### Running the pipeline

```bash
cd backend
python -m etl.etl_pipeline
```

Expected output:

```
2026-05-21 10:00:00 | INFO | etl_pipeline | ============================================================
2026-05-21 10:00:00 | INFO | etl_pipeline | Library Management System – ETL Pipeline Starting
2026-05-21 10:00:00 | INFO | etl_pipeline | [1/3] EXTRACT – Reading CSV datasets...
2026-05-21 10:00:00 | INFO | etl_pipeline | [1/3] EXTRACT done – 230 records extracted in 0.05s
2026-05-21 10:00:00 | INFO | etl_pipeline | [2/3] TRANSFORM – Cleaning and validating data...
2026-05-21 10:00:00 | INFO | etl_pipeline | [2/3] TRANSFORM done – 230 clean records in 0.02s
2026-05-21 10:00:00 | INFO | etl_pipeline | [3/3] LOAD – Persisting data and computing analytics...
2026-05-21 10:00:00 | INFO | etl_pipeline | [3/3] LOAD done – Books: 55 | Borrowers: 55 | Transactions: 120
2026-05-21 10:00:00 | INFO | etl_pipeline | ETL Pipeline completed successfully in 0.48s
```

### Dataset files (`datasets/`)

| File                | Records | Description                                 |
| ------------------- | ------- | ------------------------------------------- |
| `books.csv`         | 55      | Title, author, category, ISBN, status       |
| `borrowers.csv`     | 55      | Name, email, phone                          |
| `transactions.csv`  | 120+    | ISBN, email, borrow_date, return_date       |
| **Total**           | **230+**| Exceeds the 150-record requirement          |

## Architecture overview

```
CSV datasets (datasets/)
        │
        ▼
ETL Pipeline (backend/etl/)
  extract.py → transform.py → load.py
        │                        │
        │                        ▼
        │              Analytics tables (SQLite)
        │              book_borrow_analytics
        │              category_analytics
        │              monthly_trend_analytics
        │              overdue_analytics
        │              etl_run_log
        ▼
Router (HTTP) → Service (business rules) → CRUD (data access) → SQLAlchemy → SQLite
                                       ↑
                            Pydantic schemas (DTOs)
                                       ↑
                            Middleware (error envelope)
```

The backend strictly separates concerns: routers do parsing, services
hold rules, CRUD is the only place that issues SQL. Swapping SQLite
for PostgreSQL only requires changing `DATABASE_URL`.

The ETL pipeline runs independently of the web server. It can be
scheduled as a cron job or triggered on demand; it writes both the raw
data (books, borrowers, transactions) and pre-aggregated analytics into
the same SQLite database.

On the frontend, the same separation applies: pages compose
components, components are presentational, hooks fetch data, services
wrap Axios, and the AppContext holds cross-cutting UI state
(sidebar + toasts).

## Tech stack

| Layer        | Technology                                |
| ------------ | ----------------------------------------- |
| Backend      | FastAPI, Uvicorn                          |
| ORM          | SQLAlchemy 2.x                            |
| Validation   | Pydantic v2, pydantic-settings            |
| Database     | SQLite (swappable to PostgreSQL)          |
| ETL          | Python + Pandas 2.x + openpyxl            |
| Frontend     | React 18, React Router DOM 6              |
| HTTP client  | Axios + centralised service layer         |
| Build        | Vite                                      |
| Tests        | pytest + httpx                            |
| Containers   | Docker + docker-compose                   |

## Project structure

```
library-management-system/
├── datasets/                     # Phase 2: CSV input files for ETL
│   ├── books.csv                 # 55 books across 8 categories
│   ├── borrowers.csv             # 55 borrowers
│   └── transactions.csv         # 120+ borrow/return records
│
├── backend/
│   ├── etl/                      # Phase 2: ETL pipeline
│   │   ├── extract.py            # Stage 1: read CSVs into DataFrames
│   │   ├── transform.py          # Stage 2: clean data with Pandas
│   │   ├── load.py               # Stage 3: upsert + compute analytics
│   │   └── etl_pipeline.py       # Orchestrator + CLI entry point
│   ├── app/
│   │   ├── main.py
│   │   ├── core/                 # config, database, constants, security
│   │   ├── models/               # ORM: Book, Borrower, Transaction
│   │   │   └── analytics_model.py  # Phase 2: analytics + ETL log tables
│   │   ├── schemas/              # Pydantic DTOs
│   │   │   └── analytics_schema.py # Phase 2: analytics response schemas
│   │   ├── crud/                 # data-access layer
│   │   │   └── analytics_crud.py   # Phase 2: analytics queries
│   │   ├── services/             # business logic
│   │   │   └── analytics_service.py  # Phase 2: analytics service
│   │   ├── routers/              # HTTP endpoints
│   │   │   └── analytics_router.py   # Phase 2: 6 analytics endpoints
│   │   ├── middleware/           # centralised exception handlers
│   │   ├── utils/                # validators, helpers, response formatter
│   │   └── tests/                # pytest suite + conftest
│   ├── requirements.txt          # + pandas, openpyxl (Phase 2)
│   ├── Dockerfile
│   └── README.md
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/           # Navbar, Sidebar, BookCard, ...
│   │   ├── pages/                # Dashboard, BooksPage, ...
│   │   │   └── AnalyticsPage.jsx # Phase 2: analytics dashboard
│   │   ├── services/             # Axios + per-entity service modules
│   │   │   └── analyticsService.js  # Phase 2
│   │   ├── hooks/                # useBooks, useBorrowers, useTransactions
│   │   │   └── useAnalytics.js   # Phase 2
│   │   ├── context/              # AppContext
│   │   ├── styles/               # global.css, dashboard.css, forms.css
│   │   │   └── analytics.css     # Phase 2
│   │   ├── utils/                # constants.js, helpers.js
│   │   ├── routes/               # AppRoutes.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   ├── Dockerfile
│   ├── package.json
│   └── README.md
│
├── docs/
│   ├── api-documentation.md
│   ├── setup-guide.md
│   ├── database-schema.md
│   ├── postman-collection.json
│   ├── sample-data.json
│   └── screenshots/README.md
│
├── docker-compose.yml
├── .gitignore
└── README.md (this file)
```

## Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm 9+
- (Optional) Docker 24+ and docker-compose v2

### Clone

```bash
git clone <your-repo-url> library-management-system
cd library-management-system
```

## Running the backend

```bash
cd backend
python -m venv .venv
# Activate venv:
#   Windows: .venv\Scripts\activate
#   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- Swagger UI: <http://localhost:8000/docs>
- ReDoc:      <http://localhost:8000/redoc>

## Running the frontend

```bash
cd frontend
npm install
npm run dev
```

Opens <http://localhost:5173>. Vite proxies `/api/*` to
`http://localhost:8000`, so no CORS configuration is required.

## Docker Compose

```bash
docker compose up --build
```

This builds two containers — `backend` on `:8000` and `frontend` on
`:5173` (served by nginx, with `/api` reverse-proxied to the
backend service).

## API endpoints

All endpoints are mounted under `/api/v1`.

| Method | Path                          | Purpose                       |
| ------ | ----------------------------- | ----------------------------- |
| GET    | `/books`                      | List books                    |
| GET    | `/books/{id}`                 | Get one book                  |
| POST   | `/books`                      | Create book                   |
| PUT    | `/books/{id}`                 | Update book                   |
| DELETE | `/books/{id}`                 | Delete book                   |
| GET    | `/borrowers`                  | List borrowers                |
| GET    | `/borrowers/{id}`             | Get one borrower              |
| POST   | `/borrowers`                  | Create borrower               |
| PUT    | `/borrowers/{id}`             | Update borrower               |
| DELETE | `/borrowers/{id}`             | Delete borrower               |
| POST   | `/borrow`                     | Borrow a book                 |
| POST   | `/return`                     | Return a book                 |
| GET    | `/transactions`               | List transactions             |
| GET    | `/search`                     | Search books                  |
| GET    | `/dashboard/stats`            | Dashboard aggregates          |

See [`docs/api-documentation.md`](docs/api-documentation.md) for full
request/response examples.

## Analytics API endpoints

All analytics endpoints are under `/api/v1/analytics` and require the ETL
pipeline to have been run at least once to return data.

| Method | Path                              | Query params              | Purpose                                      |
| ------ | --------------------------------- | ------------------------- | -------------------------------------------- |
| GET    | `/analytics/summary`              | —                         | Overall KPI summary (totals, overdue count, last ETL run) |
| GET    | `/analytics/most-borrowed`        | `limit` (1–50, default 10)| Top N most borrowed books with borrow counts |
| GET    | `/analytics/category-stats`       | —                         | Per-category borrow totals, unique books, active borrows |
| GET    | `/analytics/monthly-trends`       | `months` (1–60, default 12)| Monthly new borrows and returns for the last N months |
| GET    | `/analytics/overdue`              | —                         | Active loans past the 14-day threshold       |
| GET    | `/analytics/etl-history`          | `limit` (1–50, default 10)| ETL run audit log with status and record counts |

### Analytics summary response

`GET /api/v1/analytics/summary`

```json
{
  "success": true,
  "message": "Analytics summary retrieved.",
  "data": {
    "total_books": 55,
    "total_borrowers": 55,
    "total_transactions": 120,
    "active_loans": 14,
    "overdue_loans": 3,
    "most_borrowed_category": "Fiction",
    "last_etl_run": "2026-05-21T10:00:00",
    "last_etl_status": "success"
  }
}
```

### Most borrowed books response

`GET /api/v1/analytics/most-borrowed?limit=3`

```json
{
  "success": true,
  "message": "Most borrowed books retrieved.",
  "data": {
    "total": 55,
    "items": [
      {
        "id": 1,
        "book_id": 12,
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "category": "Fiction",
        "isbn": "9780743273565",
        "borrow_count": 8,
        "active_borrows": 1,
        "avg_borrow_duration_days": 11.4,
        "last_borrowed_date": "2026-04-10T00:00:00",
        "computed_at": "2026-05-21T10:00:00"
      }
    ]
  }
}
```

### Overdue transactions response

`GET /api/v1/analytics/overdue`

```json
{
  "success": true,
  "message": "Overdue transactions retrieved.",
  "data": {
    "total": 3,
    "overdue_threshold_days": 14,
    "items": [
      {
        "id": 1,
        "transaction_id": 45,
        "book_id": 7,
        "book_title": "1984",
        "book_isbn": "9780451524935",
        "borrower_id": 3,
        "borrower_name": "John Smith",
        "borrower_email": "john@example.com",
        "borrow_date": "2026-04-20T00:00:00",
        "days_overdue": 17,
        "computed_at": "2026-05-21T10:00:00"
      }
    ]
  }
}
```

## Sample requests & responses

### Create a book

`POST /api/v1/books`

```json
{
  "title": "Clean Architecture",
  "author": "Robert C. Martin",
  "category": "Software Engineering",
  "isbn": "9780134494166"
}
```

Response `201 Created`:

```json
{
  "success": true,
  "message": "Book created successfully.",
  "data": {
    "book_id": 1,
    "title": "Clean Architecture",
    "author": "Robert C. Martin",
    "category": "Software Engineering",
    "isbn": "9780134494166",
    "availability_status": "available",
    "created_at": "2026-05-14T08:30:00",
    "updated_at": "2026-05-14T08:30:00"
  }
}
```

### Borrow a book

`POST /api/v1/borrow`

```json
{ "book_id": 1, "borrower_id": 1 }
```

Response `200 OK`:

```json
{
  "success": true,
  "message": "Book borrowed successfully.",
  "data": {
    "transaction_id": 1,
    "book_id": 1,
    "borrower_id": 1,
    "borrow_date": "2026-05-14T08:31:11",
    "return_date": null,
    "book": { "book_id": 1, "title": "Clean Architecture", "availability_status": "borrowed", ... },
    "borrower": { "borrower_id": 1, "borrower_name": "Jane Doe", ... }
  }
}
```

### Validation error

`POST /api/v1/books` with `{}` returns `422`:

```json
{
  "success": false,
  "message": "One or more fields failed validation.",
  "data": {
    "errors": [
      { "field": "title", "message": "Field required", "type": "missing" },
      { "field": "author", "message": "Field required", "type": "missing" },
      { "field": "category", "message": "Field required", "type": "missing" },
      { "field": "isbn", "message": "Field required", "type": "missing" }
    ]
  }
}
```

## Postman testing examples

A ready-to-import collection is in
[`docs/postman-collection.json`](docs/postman-collection.json). Quick
calls:

1. `GET http://localhost:8000/api/v1/books?page=1&page_size=10`
2. `POST http://localhost:8000/api/v1/books` with the JSON body above.
3. `POST http://localhost:8000/api/v1/borrowers` — see docs for body.
4. `POST http://localhost:8000/api/v1/borrow` — `{ "book_id": 1, "borrower_id": 1 }`.
5. `POST http://localhost:8000/api/v1/return` — `{ "transaction_id": 1 }`.
6. `GET http://localhost:8000/api/v1/search?keyword=martin`.
7. `GET http://localhost:8000/api/v1/dashboard/stats`.

## Tests

```bash
cd backend
pytest -q
```

The suite covers happy paths plus negative cases for: duplicate ISBN
(409), duplicate email (409), invalid email (422), missing fields
(422), 404 on missing ids, borrow when unavailable (409), return twice
(409), delete-while-borrowed prevention (409), search, and dashboard
aggregates.

## Screenshots

Placeholder slots; drop screenshots into `docs/screenshots/`:

- `dashboard.png` — totals + recent activity.
- `books.png` — books grid with filters.
- `borrowers.png` — borrowers list with edit/delete.
- `transactions.png` — table view, active filter, return action.
- `borrow.png` — borrow page with book/borrower pickers.
- `search.png` — multi-field search results.
- `swagger.png` — auto-generated Swagger UI.

## Future enhancements

- AI book recommendations from borrowing history.
- Semantic search using sentence embeddings.
- Overdue notifications (email/SMS) for active loans past N days.
- JWT-based authentication and admin/staff roles (scaffolded in
  `app/core/security.py`).
- PostgreSQL migration (already configurable via `DATABASE_URL`).
- Cloud deployment: Render / Fly.io / AWS App Runner / GCP Cloud Run.
- Analytics dashboard with rich charts (D3 / Recharts).
