"""HTTP routers."""

from app.routers.analytics_router import router as analytics_router  # noqa: F401
from app.routers.book_router import router as book_router  # noqa: F401
from app.routers.borrower_router import router as borrower_router  # noqa: F401
from app.routers.transaction_router import (  # noqa: F401
    router as transaction_router,
    dashboard_router,
    search_router,
)
