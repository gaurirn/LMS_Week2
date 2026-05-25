"""
Library Management System - Backend Application Package

FastAPI service implementing a layered/clean architecture:
    routers -> services -> crud -> models (SQLAlchemy) -> SQLite
Schemas (Pydantic) define the public contract, middleware handles
cross-cutting concerns, and utils contains reusable helpers.
"""

__version__ = "1.0.0"
