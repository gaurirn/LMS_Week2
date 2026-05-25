"""
Analytics API Endpoints

All routes are prefixed with /analytics (mounted under /api/v1).

GET /analytics/summary          – overall KPI summary
GET /analytics/most-borrowed    – top N most borrowed books
GET /analytics/category-stats   – category-wise borrowing aggregates
GET /analytics/monthly-trends   – monthly borrow/return trends
GET /analytics/overdue          – overdue transaction list
GET /analytics/etl-history      – ETL run audit log
"""

import logging

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analytics_schema import (
    AnalyticsSummaryOut,
    CategoryStatsOut,
    ETLRunHistoryOut,
    MostBorrowedOut,
    MonthlyTrendsOut,
    OverdueListOut,
)
from app.schemas.common_schema import APIResponse
from app.services import analytics_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=APIResponse[AnalyticsSummaryOut])
def analytics_summary(session: Session = Depends(get_db)):
    data = analytics_service.get_summary(session)
    return APIResponse[AnalyticsSummaryOut](
        message="Analytics summary retrieved.", data=data
    )


@router.get("/most-borrowed", response_model=APIResponse[MostBorrowedOut])
def most_borrowed(
    limit: int = Query(default=10, ge=1, le=50, description="Number of books to return"),
    session: Session = Depends(get_db),
):
    data = analytics_service.get_most_borrowed(session, limit=limit)
    return APIResponse[MostBorrowedOut](
        message="Most borrowed books retrieved.", data=data
    )


@router.get("/category-stats", response_model=APIResponse[CategoryStatsOut])
def category_stats(session: Session = Depends(get_db)):
    data = analytics_service.get_category_stats(session)
    return APIResponse[CategoryStatsOut](
        message="Category statistics retrieved.", data=data
    )


@router.get("/monthly-trends", response_model=APIResponse[MonthlyTrendsOut])
def monthly_trends(
    months: int = Query(default=12, ge=1, le=60, description="Number of recent months"),
    session: Session = Depends(get_db),
):
    data = analytics_service.get_monthly_trends(session, months=months)
    return APIResponse[MonthlyTrendsOut](
        message="Monthly borrowing trends retrieved.", data=data
    )


@router.get("/overdue", response_model=APIResponse[OverdueListOut])
def overdue_transactions(session: Session = Depends(get_db)):
    data = analytics_service.get_overdue(session)
    return APIResponse[OverdueListOut](
        message="Overdue transactions retrieved.", data=data
    )


@router.get("/etl-history", response_model=APIResponse[ETLRunHistoryOut])
def etl_history(
    limit: int = Query(default=10, ge=1, le=50),
    session: Session = Depends(get_db),
):
    data = analytics_service.get_etl_history(session, limit=limit)
    return APIResponse[ETLRunHistoryOut](
        message="ETL run history retrieved.", data=data
    )
