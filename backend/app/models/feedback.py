from datetime import date, datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import Date, DateTime, Index, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.config import get_settings
from app.models.base import Base


class FeedbackRecord(Base):
    """A single customer signal: feedback, ticket, survey, review, or request."""

    __tablename__ = "feedback_records"

    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    customer_id: Mapped[str] = mapped_column(String(24), index=True)
    customer_segment: Mapped[str] = mapped_column(String(32), index=True)
    date: Mapped[date] = mapped_column(Date, index=True)
    source: Mapped[str] = mapped_column(String(32), index=True)
    channel: Mapped[str] = mapped_column(String(32))
    product_area: Mapped[str] = mapped_column(String(32), index=True)
    feedback_text: Mapped[str] = mapped_column(Text)
    sentiment: Mapped[str] = mapped_column(String(16), index=True)

    # Source-specific fields (null when not applicable)
    severity: Mapped[str | None] = mapped_column(String(16))       # support tickets
    star_rating: Mapped[int | None] = mapped_column(Integer)       # app reviews
    nps_score: Mapped[int | None] = mapped_column(Integer)         # surveys

    # Populated in Phase 2 for semantic clustering; nullable so Phase 1
    # carries no embedding cost.
    embedding: Mapped[list[float] | None] = mapped_column(
        Vector(get_settings().embedding_dim), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (Index("ix_feedback_area_date", "product_area", "date"),)
