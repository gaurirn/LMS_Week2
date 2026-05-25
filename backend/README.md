# Library Management System - Backend

FastAPI service implementing the Library Management System.

## Tech stack

- FastAPI · Uvicorn
- SQLAlchemy 2.x (ORM)
- Pydantic v2 + pydantic-settings (validation/config)
- SQLite (default, swappable to PostgreSQL)
- pytest + httpx (tests)

## Project layout

```
backend/
├── app/
│   ├── main.py
│   ├── core/                 # config, database, constants, security
│   ├── models/               # SQLAlchemy ORM (Book, Borrower, Transaction)
│   ├── schemas/              # Pydantic DTOs
│   ├── crud/                 # Data-access layer
│   ├── services/             # Business logic
│   ├── routers/              # HTTP endpoints
│   ├── middleware/           # Centralised exception handlers
│   ├── utils/                # Helpers, validators, response formatter
│   └── tests/                # pytest suite + conftest
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Setup

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

All endpoints are mounted under `/api/v1`.

## Tests

```bash
pytest -q
```

## Endpoints

| Method | Path                       | Purpose                                |
| ------ | -------------------------- | -------------------------------------- |
| GET    | `/api/v1/books`            | List books (paginated, optional filter)|
| GET    | `/api/v1/books/{id}`       | Retrieve one book                      |
| POST   | `/api/v1/books`            | Create book                            |
| PUT    | `/api/v1/books/{id}`       | Update book                            |
| DELETE | `/api/v1/books/{id}`       | Delete book                            |
| GET    | `/api/v1/borrowers`        | List borrowers                         |
| GET    | `/api/v1/borrowers/{id}`   | Get one borrower                       |
| POST   | `/api/v1/borrowers`        | Create borrower                        |
| PUT    | `/api/v1/borrowers/{id}`   | Update borrower                        |
| DELETE | `/api/v1/borrowers/{id}`   | Delete borrower                        |
| POST   | `/api/v1/borrow`           | Borrow a book                          |
| POST   | `/api/v1/return`           | Return a book                          |
| GET    | `/api/v1/transactions`     | List transactions                      |
| GET    | `/api/v1/search`           | Search books                           |
| GET    | `/api/v1/dashboard/stats`  | Dashboard aggregates                   |

See `docs/api-documentation.md` for full request/response examples.
