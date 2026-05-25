# Setup Guide

Step-by-step instructions for running the Library Management System
locally on Windows, macOS, or Linux.

## 1. Prerequisites

- **Python 3.10+** (`python --version`)
- **Node.js 18+** and **npm 9+** (`node --version` / `npm --version`)
- (Optional) **Docker 24+** with the compose plugin.

## 2. Project layout

```
library-management-system/
├── backend/      # FastAPI service
├── frontend/     # React (Vite) SPA
├── docs/         # Documentation
├── docker-compose.yml
└── README.md
```

## 3. Backend setup

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

### Configure

Copy `.env.example` to `.env` to override defaults:

```env
DATABASE_URL=sqlite:///./library.db
DEBUG=True
SECRET_KEY=change-me-in-production
```

### Run

```bash
uvicorn app.main:app --reload --port 8000
```

The server runs at <http://localhost:8000>; Swagger UI at `/docs`.

### Tests

```bash
pytest -q
```

### Seed sample data

After the backend is running, from a shell with `httpx` or `curl`:

```bash
python - <<'PY'
import json, urllib.request
data = json.load(open("../docs/sample-data.json"))
for book in data["books"]:
    req = urllib.request.Request(
        "http://localhost:8000/api/v1/books",
        data=json.dumps(book).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    print(urllib.request.urlopen(req).status)
for borrower in data["borrowers"]:
    req = urllib.request.Request(
        "http://localhost:8000/api/v1/borrowers",
        data=json.dumps(borrower).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    print(urllib.request.urlopen(req).status)
PY
```

## 4. Frontend setup

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Opens <http://localhost:5173>. The Vite dev server proxies `/api/*`
to `http://localhost:8000`, so there is no CORS configuration to do.

## 5. Docker Compose

```bash
docker compose up --build
```

- Backend container exposed on `:8000`.
- Frontend container (nginx) exposed on `:5173`. Nginx reverse-proxies
  `/api/` to the backend service.

## 6. Production build

Backend:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Frontend:

```bash
cd frontend
npm run build
npm run preview
```

Serve `frontend/dist` from your reverse proxy.

## 7. Troubleshooting

- **`ModuleNotFoundError: app`** — run `uvicorn` from inside `backend/`.
- **CORS errors** — confirm your frontend origin is listed in
  `CORS_ALLOW_ORIGINS` in `app/core/config.py` (defaults cover dev).
- **SQLite locked** — close any other process holding `library.db`.
- **`port 8000 already in use`** — change the port: `uvicorn ... --port 8001`,
  and update `vite.config.js` proxy target accordingly.
