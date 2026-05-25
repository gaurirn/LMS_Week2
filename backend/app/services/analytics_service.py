"""Business logic layer for analytics."""

from sqlalchemy.orm import Session

from app.crud import analytics_crud
from app.schemas.analytics_schema import (
    AnalyticsSummaryOut,
    CategoryStatsOut,
    ETLRunHistoryOut,
    MostBorrowedOut,
    MonthlyTrendsOut,
    OverdueListOut,
)

OVERDUE_THRESHOLD_DAYS = 14


def get_most_borrowed(session: Session, limit: int = 10) -> MostBorrowedOut:
    items = analytics_crud.get_most_borrowed_books(session, limit=limit)
    return MostBorrowedOut(items=items, total=len(items))


def get_category_stats(session: Session) -> CategoryStatsOut:
    items = analytics_crud.get_category_stats(session)
    return CategoryStatsOut(items=items, total=len(items))


def get_monthly_trends(session: Session, months: int = 12) -> MonthlyTrendsOut:
    items = analytics_crud.get_monthly_trends(session, months=months)
    # Return in chronological order for chart display
    items = list(reversed(items))
    return MonthlyTrendsOut(items=items, total=len(items))


def get_overdue(session: Session) -> OverdueListOut:
    items = analytics_crud.get_overdue_transactions(session)
    return OverdueListOut(
        items=items,
        total=len(items),
        overdue_threshold_days=OVERDUE_THRESHOLD_DAYS,
    )


def get_summary(session: Session) -> AnalyticsSummaryOut:
    data = analytics_crud.get_analytics_summary(session)
    return AnalyticsSummaryOut(**data)


def get_etl_history(session: Session, limit: int = 10) -> ETLRunHistoryOut:
    items = analytics_crud.get_etl_run_history(session, limit=limit)
    return ETLRunHistoryOut(items=items, total=len(items))
