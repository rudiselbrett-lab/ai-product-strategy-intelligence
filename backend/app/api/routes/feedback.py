from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.domain import PRODUCT_AREAS, SEGMENTS, SENTIMENTS, SOURCES
from app.db.session import get_db
from app.schemas.feedback import FeedbackListOut, FeedbackStatsOut, ImportResultOut
from app.services import feedback as feedback_service

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


def _validate(value: str | None, allowed: list[str], name: str) -> None:
    if value is not None and value not in allowed:
        raise HTTPException(422, f"invalid {name} '{value}'; expected one of {allowed}")


@router.post("/import", response_model=ImportResultOut)
def import_mock_data(db: Session = Depends(get_db)) -> dict:
    """Load data/mock_feedback.csv into the database (idempotent)."""
    try:
        return feedback_service.import_csv(db)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("", response_model=FeedbackListOut)
def list_feedback(
    product_area: str | None = None,
    source: str | None = None,
    segment: str | None = None,
    sentiment: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> dict:
    _validate(product_area, PRODUCT_AREAS, "product_area")
    _validate(source, SOURCES, "source")
    _validate(segment, SEGMENTS, "segment")
    _validate(sentiment, SENTIMENTS, "sentiment")
    return feedback_service.list_feedback(
        db,
        product_area=product_area,
        source=source,
        segment=segment,
        sentiment=sentiment,
        limit=limit,
        offset=offset,
    )


@router.get("/stats", response_model=FeedbackStatsOut)
def feedback_stats(db: Session = Depends(get_db)) -> dict:
    """Dataset overview: counts by product area, source, sentiment, segment, month."""
    return feedback_service.stats(db)
