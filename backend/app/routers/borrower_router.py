"""
Borrower Router

Endpoints
---------
    GET    /borrowers
    GET    /borrowers/{id}
    POST   /borrowers
    PUT    /borrowers/{id}
    DELETE /borrowers/{id}
"""

from typing import Optional

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app.core.constants import Messages
from app.core.database import get_db
from app.schemas.borrower_schema import (
    BorrowerCreate,
    BorrowerListResponse,
    BorrowerResponse,
    BorrowerUpdate,
)
from app.schemas.common_schema import APIResponse
from app.services.borrower_service import (
    BorrowerService,
    borrower_service,
)

router = APIRouter(prefix="/borrowers", tags=["Borrowers"])


def get_borrower_service() -> BorrowerService:
    return borrower_service


@router.get(
    "",
    response_model=APIResponse[BorrowerListResponse],
    summary="List borrowers (paginated)",
)
def list_borrowers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    service: BorrowerService = Depends(get_borrower_service),
):
    data = service.list_borrowers(
        db, page=page, page_size=page_size, keyword=keyword
    )
    return APIResponse[BorrowerListResponse](data=data)


@router.get(
    "/{borrower_id}",
    response_model=APIResponse[BorrowerResponse],
    summary="Get a borrower by id",
)
def get_borrower(
    borrower_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    service: BorrowerService = Depends(get_borrower_service),
):
    return APIResponse[BorrowerResponse](
        data=service.get_borrower(db, borrower_id)
    )


@router.post(
    "",
    response_model=APIResponse[BorrowerResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a borrower",
)
def create_borrower(
    payload: BorrowerCreate,
    db: Session = Depends(get_db),
    service: BorrowerService = Depends(get_borrower_service),
):
    return APIResponse[BorrowerResponse](
        message=Messages.BORROWER_CREATED,
        data=service.create_borrower(db, payload),
    )


@router.put(
    "/{borrower_id}",
    response_model=APIResponse[BorrowerResponse],
    summary="Update a borrower",
)
def update_borrower(
    payload: BorrowerUpdate,
    borrower_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    service: BorrowerService = Depends(get_borrower_service),
):
    return APIResponse[BorrowerResponse](
        message=Messages.BORROWER_UPDATED,
        data=service.update_borrower(db, borrower_id, payload),
    )


@router.delete(
    "/{borrower_id}",
    response_model=APIResponse[None],
    summary="Delete a borrower",
)
def delete_borrower(
    borrower_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    service: BorrowerService = Depends(get_borrower_service),
):
    service.delete_borrower(db, borrower_id)
    return APIResponse[None](message=Messages.BORROWER_DELETED, data=None)
