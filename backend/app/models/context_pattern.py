"""ContextPattern ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime, JSON, Index, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class ContextPattern(Base):
    __tablename__ = "context_patterns"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pattern_type: Mapped[str] = mapped_column(String(32), nullable=False)  # ngram | dependency
    context_window: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    target_pos: Mapped[str | None] = mapped_column(String(64))
    frequency: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.5)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_ctx_pattern_type", "pattern_type"),
    )
