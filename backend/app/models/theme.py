from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Theme(Base):
    """A recurring customer problem or desire surfaced by the Signal Analysis
    Engine, with its evidence trail."""

    __tablename__ = "themes"

    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    analysis_run_id: Mapped[str] = mapped_column(String(24), index=True)
    name: Mapped[str] = mapped_column(String(120))
    product_area: Mapped[str] = mapped_column(String(32), index=True)
    customer_problem: Mapped[str] = mapped_column(Text)
    sentiment: Mapped[str] = mapped_column(String(16))
    mention_count: Mapped[int] = mapped_column(Integer)
    trend: Mapped[str] = mapped_column(String(16))
    opportunity_hypothesis: Mapped[str] = mapped_column(Text)
    sample_record_ids: Mapped[list] = mapped_column(JSONB, default=list)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
