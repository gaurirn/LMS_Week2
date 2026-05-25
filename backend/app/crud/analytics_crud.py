"""Data-access layer for analytics tables."""

from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.analytics_model import (
    BookBorrowAnalytics,
    CategoryAnalytics,
    ETLRunLog,
    MonthlyTrendAnalytics,
    OverdueAnalytics,
)
from app.models.book_model import Book
from app.models.borrower_model import Borrower
from app.models.transaction_model import Transaction


def get_most_borrowed_books(
    session: Session, limit: int = 10
) -> List[BookBorrowAnalytics]:
    return (
        session.query(BookBorrowAnalytics)
        .order_by(BookBorrowAnalytics.borrow_count.desc())
        .limit(limit)
        .all()
    )


def get_category_stats(session: Session) -> List[CategoryAnalytics]:
    return (
        session.query(CategoryAnalytics)
        .order_by(CategoryAnalytics.total_borrows.desc())
        .all()
    )


def get_monthly_trends(
    session: Session, months: int = 12
) -> List[MonthlyTrendAnalytics]:
    return (
        session.query(MonthlyTrendAnalytics)
        .order_by(
            MonthlyTrendAnalytics.year.desc(),
            MonthlyTrendAnalytics.month.desc(),
        )
        .limit(months)
        .all()
    )


def get_overdue_transactions(session: Session) -> List[OverdueAnalytics]:
    return (
        session.query(OverdueAnalytics)
        .order_by(OverdueAnalytics.days_overdue.desc())
        .all()
    )


def get_etl_run_history(session: Session, limit: int = 10) -> List[ETLRunLog]:
    return (
        session.query(ETLRunLog)
        .order_by(ETLRunLog.run_at.desc())
        .limit(limit)
        .all()
    )


def get_last_etl_run(session: Session) -> Optional[ETLRunLog]:
    return session.query(ETLRunLog).order_by(ETLRunLog.run_at.desc()).first()


def get_analytics_summary(session: Session) -> dict:
    total_books = session.query(Book).count()
    total_borrowers = session.query(Borrower).count()
    total_transactions = session.query(Transaction).count()
    active_loans = session.query(Transaction).filter(Transaction.return_date.is_(None)).count()
    overdue_count = session.query(OverdueAnalytics).count()

    top_category_row = (
        session.query(CategoryAnalytics)
        .order_by(CategoryAnalytics.total_borrows.desc())
        .first()
    )
    most_borrowed_category = top_category_row.category if top_category_row else "N/A"

    last_run = get_last_etl_run(session)

    return {
        "total_books": total_books,
        "total_borrowers": total_borrowers,
        "total_transactions": total_transactions,
        "active_loans": active_loans,
        "overdue_loans": overdue_count,
        "most_borrowed_category": most_borrowed_category,
        "last_etl_run": last_run.run_at if last_run else None,
        "last_etl_status": last_run.status if last_run else None,
    }
