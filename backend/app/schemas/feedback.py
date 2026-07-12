"""API contracts for feedback endpoints."""

from datetime import date

from pydantic import BaseModel, ConfigDict


class FeedbackRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    customer_id: str
    customer_segment: str
    date: date
    source: str
    channel: str
    product_area: str
    feedback_text: str
    sentiment: str
    severity: str | None = None
    star_rating: int | None = None
    nps_score: int | None = None


class FeedbackListOut(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[FeedbackRecordOut]


class FeedbackStatsOut(BaseModel):
    total_records: int
    by_product_area: dict[str, int]
    by_source: dict[str, int]
    by_sentiment: dict[str, int]
    by_segment: dict[str, int]
    by_month: dict[str, int]


class ImportResultOut(BaseModel):
    imported: int
    skipped_existing: int
    source_file: str
