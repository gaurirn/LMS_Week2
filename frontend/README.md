# Library Management System - Frontend

React + Vite SPA that consumes the FastAPI backend.

## Tech stack

- React 18, React Router DOM 6
- Axios (centralised service layer with interceptors)
- Vite (dev server + build)
- Hand-rolled CSS design system (no UI framework required)

## Project layout

```
frontend/
├── public/
├── src/
│   ├── components/      # Navbar, Sidebar, cards, modals, forms, etc.
│   ├── pages/           # Route-level components
│   ├── services/        # Axios instance + per-entity service modules
│   ├── hooks/           # useBooks, useBorrowers, useTransactions, ...
│   ├── context/         # AppContext (sidebar + toasts)
│   ├── styles/          # global.css, dashboard.css, forms.css
│   ├── utils/           # constants.js, helpers.js
│   ├── routes/          # AppRoutes.jsx
│   ├── App.jsx
│   └── main.jsx
├── index.html
├── vite.config.js
├── Dockerfile
├── package.json
└── README.md
```

## Setup

```bash
cd frontend
npm install
npm run dev
```

The app opens at <http://localhost:5173>. The Vite dev server proxies
`/api/*` to `http://localhost:8000`, so no CORS configuration is
required.

## Build

```bash
npm run build
npm run preview
```

## Configuration

Override the API base URL via `VITE_API_BASE_URL` in a `.env` file
(defaults to `/api/v1`).
