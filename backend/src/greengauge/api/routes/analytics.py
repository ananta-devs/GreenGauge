"""FastAPI route: analytics and comparison."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ...storage.database import get_db
from ...analytics.session_analytics import SessionAnalytics
from ...api.schemas.schemas import AnalyticsSummary, CompareRequest, CompareResponse

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
def analytics_summary(db: Session = Depends(get_db)):
    data = SessionAnalytics.compute_summary(db)
    return AnalyticsSummary(**data)


@router.post("/compare", response_model=CompareResponse)
def compare_sessions(payload: CompareRequest, db: Session = Depends(get_db)):
    result = SessionAnalytics.compare_sessions(db, payload.session_ids)
    return CompareResponse(**result)


@router.get("/compare")
def compare_sessions_get(session_ids: str, db: Session = Depends(get_db)):
    """Accept comma-separated session IDs: ?session_ids=id1,id2"""
    ids = [s.strip() for s in session_ids.split(",") if s.strip()]
    if len(ids) < 2:
        raise HTTPException(status_code=422, detail="Provide at least 2 session IDs.")
    result = SessionAnalytics.compare_sessions(db, ids)
    return CompareResponse(**result)
