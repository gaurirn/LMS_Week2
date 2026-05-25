"""
Pytest configuration & shared fixtures.

Each test module gets its own SQLite database file in `tmp_path` so
runs are fully isolated.
"""

import os
import tempfile
from typing import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture()
def client(monkeypatch) -> Iterator[TestClient]:
    """Return a TestClient with an isolated SQLite DB and startup hooks run."""
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    tmp.close()
    db_url = f"sqlite:///{tmp.name}"

    # Configure settings BEFORE the app/db modules are imported.
    monkeypatch.setenv("DATABASE_URL", db_url)

    # Reset cached modules so they re-read the env var.
    import importlib
    from app.core import config as cfg_mod, database as db_mod

    cfg_mod.get_settings.cache_clear()
    importlib.reload(cfg_mod)
    importlib.reload(db_mod)
    # Reload everything that imports the database/config singletons.
    for name in [
        "app.models.book_model",
        "app.models.borrower_model",
        "app.models.transaction_model",
        "app.models",
        "app.crud.book_crud",
        "app.crud.borrower_crud",
        "app.crud.transaction_crud",
        "app.crud",
        "app.services.book_service",
        "app.services.borrower_service",
        "app.services.transaction_service",
        "app.services",
        "app.routers.book_router",
        "app.routers.borrower_router",
        "app.routers.transaction_router",
        "app.routers",
        "app.middleware.exception_handler",
        "app.middleware",
        "app.main",
    ]:
        if name in importlib.sys.modules:
            importlib.reload(importlib.sys.modules[name])

    from app.main import app

    with TestClient(app) as c:
        yield c

    os.unlink(tmp.name)
