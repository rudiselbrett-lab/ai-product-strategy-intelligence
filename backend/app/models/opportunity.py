from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Opportunity(Base):
    """A structured product opportunity generated from a signal theme."""

    __tablename__ = "opportunities"

    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    theme_id: Mapped[str] = mapped_column(ForeignKey("themes.id"), index=True)
    statement: Mapped[str] = mapped_column(Text)
    target_customer: Mapped[str] = mapped_column(Text)
    problem: Mapped[str] = mapped_column(Text)
    solutions: Mapped[list] = mapped_column(JSONB, default=list)
    business_impact: Mapped[str] = mapped_column(Text)
    risks: Mapped[list] = mapped_column(JSONB, default=list)
    next_steps: Mapped[list] = mapped_column(JSONB, default=list)
    status: Mapped[str] = mapped_column(String(16), default="draft")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    scores: Mapped[list["PrioritizationScore"]] = relationship(
        back_populates="opportunity", cascade="all, delete-orphan"
    )


class PrioritizationScore(Base):
    """RICE or WSJF scoring for an opportunity.

    `ai_values` holds the AI's suggested dimension values (with rationale);
    `pm_values` holds the product manager's overrides, if any. The effective
    score (`final_score`) is computed from PM values where present, falling
    back to AI values — the audit trail of suggestion vs. judgment is a
    schema-level guarantee.
    """

    __tablename__ = "prioritization_scores"

    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    opportunity_id: Mapped[str] = mapped_column(
        ForeignKey("opportunities.id"), index=True
    )
    framework: Mapped[str] = mapped_column(String(8))  # "rice" | "wsjf"
    ai_values: Mapped[dict] = mapped_column(JSONB, default=dict)
    pm_values: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    ai_score: Mapped[float] = mapped_column(Float)
    final_score: Mapped[float] = mapped_column(Float)
    rationale: Mapped[dict] = mapped_column(JSONB, default=dict)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    opportunity: Mapped[Opportunity] = relationship(back_populates="scores")
