"""
ETL Load Stage
Inserts cleaned DataFrames into the main database tables, then computes
and persists analytics-ready reporting tables.

Load order:
  1. books      – upsert by isbn
  2. borrowers  – upsert by email
  3. transactions – insert only new rows (skip if book/borrower not found)
  4. Update book availability_status based on active transactions
  5. Refresh all analytics tables (book_borrow, category, monthly_trend, overdue)
  6. Write an ETL run-log entry
"""

import logging
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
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

logger = logging.getLogger(__name__)

OVERDUE_DAYS = 14


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ---------------------------------------------------------------------------
# 1-3. Load core tables
# ---------------------------------------------------------------------------

def load_books(df: pd.DataFrame, session: Session) -> dict[str, int]:
    """Upsert books; return {isbn: book_id} mapping."""
    isbn_to_id: dict[str, int] = {}
    for _, row in df.iterrows():
        existing = session.query(Book).filter_by(isbn=row["isbn"]).first()
        if existing:
            existing.title = row["title"]
            existing.author = row["author"]
            existing.category = row["category"]
            existing.updated_at = _now()
            isbn_to_id[row["isbn"]] = existing.book_id
        else:
            book = Book(
                title=row["title"],
                author=row["author"],
                category=row["category"],
                isbn=row["isbn"],
                availability_status=row.get("availability_status", "available"),
                created_at=_now(),
                updated_at=_now(),
            )
            session.add(book)
            session.flush()
            isbn_to_id[row["isbn"]] = book.book_id
    session.commit()
    logger.info("Loaded %d books", len(isbn_to_id))
    return isbn_to_id


def load_borrowers(df: pd.DataFrame, session: Session) -> dict[str, int]:
    """Upsert borrowers; return {email: borrower_id} mapping."""
    email_to_id: dict[str, int] = {}
    for _, row in df.iterrows():
        existing = session.query(Borrower).filter_by(email=row["email"]).first()
        if existing:
            existing.borrower_name = row["borrower_name"]
            existing.phone = row.get("phone", existing.phone)
            existing.updated_at = _now()
            email_to_id[row["email"]] = existing.borrower_id
        else:
            borrower = Borrower(
                borrower_name=row["borrower_name"],
                email=row["email"],
                phone=row.get("phone", ""),
                created_at=_now(),
                updated_at=_now(),
            )
            session.add(borrower)
            session.flush()
            email_to_id[row["email"]] = borrower.borrower_id
    session.commit()
    logger.info("Loaded %d borrowers", len(email_to_id))
    return email_to_id


def load_transactions(
    df: pd.DataFrame,
    isbn_to_id: dict[str, int],
    email_to_id: dict[str, int],
    session: Session,
) -> int:
    """Insert transactions that don't already exist. Returns count inserted."""
    loaded = 0
    skipped = 0
    for _, row in df.iterrows():
        book_id = isbn_to_id.get(row["book_isbn"])
        borrower_id = email_to_id.get(row["borrower_email"])
        if not book_id or not borrower_id:
            skipped += 1
            continue

        borrow_date: datetime = row["borrow_date"]
        return_date = row["return_date"] if pd.notna(row["return_date"]) else None

        # Skip if an identical transaction already exists
        exists = (
            session.query(Transaction)
            .filter_by(book_id=book_id, borrower_id=borrower_id, borrow_date=borrow_date)
            .first()
        )
        if exists:
            continue

        tx = Transaction(
            book_id=book_id,
            borrower_id=borrower_id,
            borrow_date=borrow_date,
            return_date=return_date,
        )
        session.add(tx)
        loaded += 1

    session.commit()
    if skipped:
        logger.warning("Skipped %d transactions (book/borrower not found)", skipped)
    logger.info("Loaded %d new transactions", loaded)
    return loaded


def update_book_availability(session: Session) -> None:
    """Set books as 'borrowed' if they have an active (unreturned) loan."""
    # Reset all to available first
    session.query(Book).update({"availability_status": "available"})

    # Find all books with active loans
    active_book_ids = (
        session.query(Transaction.book_id)
        .filter(Transaction.return_date.is_(None))
        .distinct()
        .all()
    )
    active_ids = [r[0] for r in active_book_ids]
    if active_ids:
        session.query(Book).filter(Book.book_id.in_(active_ids)).update(
            {"availability_status": "borrowed"}, synchronize_session="fetch"
        )
    session.commit()
    logger.info("Updated availability for %d books with active loans", len(active_ids))


# ---------------------------------------------------------------------------
# 4-5. Analytics tables
# ---------------------------------------------------------------------------

def _clear_analytics(session: Session) -> None:
    session.query(BookBorrowAnalytics).delete()
    session.query(CategoryAnalytics).delete()
    session.query(MonthlyTrendAnalytics).delete()
    session.query(OverdueAnalytics).delete()
    session.commit()


def compute_book_borrow_analytics(session: Session) -> None:
    computed_at = _now()
    rows = (
        session.query(
            Book.book_id,
            Book.title,
            Book.author,
            Book.category,
            Book.isbn,
        )
        .all()
    )
    for book_id, title, author, category, isbn in rows:
        txns = session.query(Transaction).filter_by(book_id=book_id).all()
        borrow_count = len(txns)
        active_borrows = sum(1 for t in txns if t.return_date is None)

        durations = [
            (t.return_date - t.borrow_date).days
            for t in txns
            if t.return_date is not None
        ]
        avg_duration = round(sum(durations) / len(durations), 1) if durations else 0.0

        last_borrowed = max((t.borrow_date for t in txns), default=None)

        session.add(
            BookBorrowAnalytics(
                book_id=book_id,
                title=title,
                author=author,
                category=category,
                isbn=isbn,
                borrow_count=borrow_count,
                active_borrows=active_borrows,
                avg_borrow_duration_days=avg_duration,
                last_borrowed_date=last_borrowed,
                computed_at=computed_at,
            )
        )
    session.commit()
    logger.info("Computed book_borrow_analytics for %d books", len(rows))


def compute_category_analytics(session: Session) -> None:
    computed_at = _now()
    categories = session.query(Book.category).distinct().all()
    for (category,) in categories:
        books_in_cat = session.query(Book).filter_by(category=category).all()
        book_ids = [b.book_id for b in books_in_cat]

        txns = session.query(Transaction).filter(Transaction.book_id.in_(book_ids)).all()
        total_borrows = len(txns)
        unique_books = len({t.book_id for t in txns})
        active_borrows = sum(1 for t in txns if t.return_date is None)

        durations = [
            (t.return_date - t.borrow_date).days
            for t in txns
            if t.return_date is not None
        ]
        avg_duration = round(sum(durations) / len(durations), 1) if durations else 0.0

        session.add(
            CategoryAnalytics(
                category=category,
                total_borrows=total_borrows,
                unique_books_borrowed=unique_books,
                active_borrows=active_borrows,
                avg_borrow_duration_days=avg_duration,
                computed_at=computed_at,
            )
        )
    session.commit()
    logger.info("Computed category_analytics for %d categories", len(categories))


def compute_monthly_trend_analytics(session: Session) -> None:
    computed_at = _now()
    txns = session.query(Transaction).all()
    if not txns:
        return

    monthly: dict[tuple, dict] = {}
    for t in txns:
        key = (t.borrow_date.year, t.borrow_date.month)
        if key not in monthly:
            monthly[key] = {"new_borrows": 0, "returns": 0}
        monthly[key]["new_borrows"] += 1
        if t.return_date:
            ret_key = (t.return_date.year, t.return_date.month)
            if ret_key not in monthly:
                monthly[ret_key] = {"new_borrows": 0, "returns": 0}
            monthly[ret_key]["returns"] += 1

    MONTH_NAMES = [
        "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]

    for (year, month), stats in sorted(monthly.items()):
        active_loans = (
            session.query(Transaction)
            .filter(
                Transaction.borrow_date <= datetime(year, month, 28),
                (Transaction.return_date.is_(None)) | (Transaction.return_date > datetime(year, month, 1)),
            )
            .count()
        )
        session.add(
            MonthlyTrendAnalytics(
                year=year,
                month=month,
                month_label=f"{MONTH_NAMES[month]} {year}",
                new_borrows=stats["new_borrows"],
                returns=stats["returns"],
                active_loans=active_loans,
                computed_at=computed_at,
            )
        )
    session.commit()
    logger.info("Computed monthly_trend_analytics for %d months", len(monthly))


def compute_overdue_analytics(session: Session) -> None:
    computed_at = _now()
    cutoff = _now()

    active_txns = session.query(Transaction).filter(Transaction.return_date.is_(None)).all()
    overdue_count = 0
    for t in active_txns:
        days_overdue = (cutoff - t.borrow_date).days
        if days_overdue < OVERDUE_DAYS:
            continue

        book = session.query(Book).filter_by(book_id=t.book_id).first()
        borrower = session.query(Borrower).filter_by(borrower_id=t.borrower_id).first()
        if not book or not borrower:
            continue

        session.add(
            OverdueAnalytics(
                transaction_id=t.transaction_id,
                book_id=t.book_id,
                book_title=book.title,
                book_isbn=book.isbn,
                borrower_id=t.borrower_id,
                borrower_name=borrower.borrower_name,
                borrower_email=borrower.email,
                borrow_date=t.borrow_date,
                days_overdue=days_overdue,
                computed_at=computed_at,
            )
        )
        overdue_count += 1

    session.commit()
    logger.info("Computed overdue_analytics: %d overdue transactions", overdue_count)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def load_all(
    clean: dict[str, pd.DataFrame],
) -> dict[str, int]:
    """
    Load all cleaned data into the DB and recompute analytics tables.
    Returns a summary dict with record counts.
    """
    start = datetime.now()
    session: Session = SessionLocal()
    summary = {
        "books_loaded": 0,
        "borrowers_loaded": 0,
        "transactions_loaded": 0,
        "status": "success",
        "error": None,
    }
    try:
        isbn_to_id = load_books(clean["books"], session)
        email_to_id = load_borrowers(clean["borrowers"], session)
        tx_loaded = load_transactions(clean["transactions"], isbn_to_id, email_to_id, session)
        update_book_availability(session)

        # Refresh analytics tables
        _clear_analytics(session)
        compute_book_borrow_analytics(session)
        compute_category_analytics(session)
        compute_monthly_trend_analytics(session)
        compute_overdue_analytics(session)

        summary["books_loaded"] = len(isbn_to_id)
        summary["borrowers_loaded"] = len(email_to_id)
        summary["transactions_loaded"] = tx_loaded

    except Exception as exc:
        session.rollback()
        summary["status"] = "failed"
        summary["error"] = str(exc)
        logger.error("ETL load stage failed: %s", exc, exc_info=True)
    finally:
        duration = (datetime.now() - start).total_seconds()
        log_entry = ETLRunLog(
            run_at=_now(),
            status=summary["status"],
            records_extracted=len(clean["books"]) + len(clean["borrowers"]) + len(clean["transactions"]),
            records_transformed=summary["books_loaded"] + summary["borrowers_loaded"] + summary["transactions_loaded"],
            records_loaded=summary["transactions_loaded"],
            error_message=summary["error"],
            duration_seconds=round(duration, 2),
        )
        session.add(log_entry)
        session.commit()
        session.close()

    return summary
