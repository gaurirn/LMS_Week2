"""
Analytics / Reporting ORM Models

These tables are computed and populated exclusively by the ETL pipeline.
The API reads from them directly for fast, pre-aggregated responses.
"""

from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class BookBorrowAnalytics(Base):
    """Per-book borrowing statistics."""

    __tablename__ = "book_borrow_analytics"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    book_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    author: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    isbn: Mapped[str] = mapped_column(String(20), nullable=False)
    borrow_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active_borrows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    avg_borrow_duration_days: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    last_borrowed_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    computed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class CategoryAnalytics(Base):
    """Per-category borrowing aggregates."""

    __tablename__ = "category_analytics"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    total_borrows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unique_books_borrowed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active_borrows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    avg_borrow_duration_days: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    computed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class MonthlyTrendAnalytics(Base):
    """Monthly borrowing and return counts."""

    __tablename__ = "monthly_trend_analytics"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    month_label: Mapped[str] = mapped_column(String(20), nullable=False)
    new_borrows: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    returns: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active_loans: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    computed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class OverdueAnalytics(Base):
    """Overdue transactions (active loans past the 14-day threshold)."""

    __tablename__ = "overdue_analytics"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    transaction_id: Mapped[int] = mapped_column(Integer, nullable=False)
    book_id: Mapped[int] = mapped_column(Integer, nullable=False)
    book_title: Mapped[str] = mapped_column(String(200), nullable=False)
    book_isbn: Mapped[str] = mapped_column(String(20), nullable=False)
    borrower_id: Mapped[int] = mapped_column(Integer, nullable=False)
    borrower_name: Mapped[str] = mapped_column(String(120), nullable=False)
    borrower_email: Mapped[str] = mapped_column(String(255), nullable=False)
    borrow_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    days_overdue: Mapped[int] = mapped_column(Integer, nullable=False)
    computed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class ETLRunLog(Base):
    """Audit log of every ETL pipeline execution."""

    __tablename__ = "etl_run_log"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    run_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    records_extracted: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_transformed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    records_loaded: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str] = mapped_column(Text, nullable=True)
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
