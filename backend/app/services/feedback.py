"""Feedback domain logic: CSV import, querying, and dataset statistics."""

import csv
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import FeedbackRecord

# repo_root/data — resolved relative to this file so it works from any CWD.
DATA_DIR = Path(__file__).resolve().parents[3] / "data"


def import_csv(db: Session, csv_path: Path | None = None) -> dict:
    """Idempotent import of the mock dataset: existing record IDs are skipped."""
    path = csv_path or (DATA_DIR / "mock_feedback.csv")
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found — run backend/scripts/generate_mock_data.py first"
        )

    existing = set(db.scalars(select(FeedbackRecord.id)).all())
    imported = skipped = 0

    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            if row["record_id"] in existing:
                skipped += 1
                continue
            db.add(
                FeedbackRecord(
                    id=row["record_id"],
                    customer_id=row["customer_id"],
                    customer_segment=row["customer_segment"],
                    date=row["date"],
                    source=row["source"],
                    channel=row["channel"],
                    product_area=row["product_area"],
                    feedback_text=row["feedback_text"],
                    sentiment=row["sentiment"],
                    severity=row["severity"] or None,
                    star_rating=int(row["star_rating"]) if row["star_rating"] else None,
                    nps_score=int(row["nps_score"]) if row["nps_score"] else None,
                )
            )
            imported += 1

    db.commit()
    return {"imported": imported, "skipped_existing": skipped, "source_file": str(path)}


def list_feedback(
    db: Session,
    *,
    product_area: str | None = None,
    source: str | None = None,
    segment: str | None = None,
    sentiment: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> dict:
    query = select(FeedbackRecord)
    if product_area:
        query = query.where(FeedbackRecord.product_area == product_area)
    if source:
        query = query.where(FeedbackRecord.source == source)
    if segment:
        query = query.where(FeedbackRecord.customer_segment == segment)
    if sentiment:
        query = query.where(FeedbackRecord.sentiment == sentiment)

    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(
        query.order_by(FeedbackRecord.date.desc()).limit(limit).offset(offset)
    ).all()
    return {"total": total, "limit": limit, "offset": offset, "items": items}


def stats(db: Session) -> dict:
    def _group_by(column) -> dict[str, int]:
        rows = db.execute(
            select(column, func.count()).group_by(column).order_by(func.count().desc())
        ).all()
        return {str(k): v for k, v in rows}

    month = func.to_char(FeedbackRecord.date, "YYYY-MM")
    by_month = dict(
        db.execute(select(month, func.count()).group_by(month).order_by(month)).all()
    )

    return {
        "total_records": db.scalar(select(func.count(FeedbackRecord.id))),
        "by_product_area": _group_by(FeedbackRecord.product_area),
        "by_source": _group_by(FeedbackRecord.source),
        "by_sentiment": _group_by(FeedbackRecord.sentiment),
        "by_segment": _group_by(FeedbackRecord.customer_segment),
        "by_month": by_month,
    }
