from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.dashboard import DashboardSummary
from backend.app.services.dashboard_service import get_dashboard_summary

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def read_dashboard_summary(
    store_id: int = 1,
    db: Session = Depends(get_db),
) -> DashboardSummary:
    return get_dashboard_summary(db=db, store_id=store_id)
