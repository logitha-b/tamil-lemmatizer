"""RuleStatistics ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime, JSON, Index, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class RuleStatistics(Base):
    __tablename__ = "rule_statistics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("transformation_rules.id"), nullable=False, index=True
    )
    period: Mapped[str] = mapped_column(String(32), nullable=False)  # daily | weekly | monthly
    total_applications: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    successful_applications: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_applications: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    average_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    examples: Mapped[list | None] = mapped_column(JSON)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_rule_stats_rule_period", "rule_id", "period"),
    )
