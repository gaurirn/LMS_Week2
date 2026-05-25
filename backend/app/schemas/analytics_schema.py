"""Pydantic schemas for analytics endpoints."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class BookBorrowAnalyticsOut(BaseModel):
    id: int
    book_id: int
    title: str
    author: str
    category: str
    isbn: str
    borrow_count: int
    active_borrows: int
    avg_borrow_duration_days: float
    last_borrowed_date: Optional[datetime]
    computed_at: datetime

    model_config = {"from_attributes": True}


class CategoryAnalyticsOut(BaseModel):
    id: int
    category: str
    total_borrows: int
    unique_books_borrowed: int
    active_borrows: int
    avg_borrow_duration_days: float
    computed_at: datetime

    model_config = {"from_attributes": True}


class MonthlyTrendOut(BaseModel):
    id: int
    year: int
    month: int
    month_label: str
    new_borrows: int
    returns: int
    active_loans: int
    computed_at: datetime

    model_config = {"from_attributes": True}


class OverdueAnalyticsOut(BaseModel):
    id: int
    transaction_id: int
    book_id: int
    book_title: str
    book_isbn: str
    borrower_id: int
    borrower_name: str
    borrower_email: str
    borrow_date: datetime
    days_overdue: int
    computed_at: datetime

    model_config = {"from_attributes": True}


class ETLRunLogOut(BaseModel):
    id: int
    run_at: datetime
    status: str
    records_extracted: int
    records_transformed: int
    records_loaded: int
    error_message: Optional[str]
    duration_seconds: float

    model_config = {"from_attributes": True}


class AnalyticsSummaryOut(BaseModel):
    total_books: int
    total_borrowers: int
    total_transactions: int
    active_loans: int
    overdue_loans: int
    most_borrowed_category: str
    last_etl_run: Optional[datetime]
    last_etl_status: Optional[str]


class MostBorrowedOut(BaseModel):
    items: List[BookBorrowAnalyticsOut]
    total: int


class CategoryStatsOut(BaseModel):
    items: List[CategoryAnalyticsOut]
    total: int


class MonthlyTrendsOut(BaseModel):
    items: List[MonthlyTrendOut]
    total: int


class OverdueListOut(BaseModel):
    items: List[OverdueAnalyticsOut]
    total: int
    overdue_threshold_days: int


class ETLRunHistoryOut(BaseModel):
    items: List[ETLRunLogOut]
    total: int
