"""SandhiRule ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, Integer, Boolean, DateTime, Index, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class SandhiRule(Base):
    __tablename__ = "sandhi_rules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_name: Mapped[str] = mapped_column(String(256), nullable=False)
    sandhi_type: Mapped[str] = mapped_column(String(64), nullable=False)
    input_pattern: Mapped[str] = mapped_column(Text, nullable=False)
    output_pattern: Mapped[str] = mapped_column(Text, nullable=False)
    reverse_pattern: Mapped[str | None] = mapped_column(Text)
    example_before: Mapped[str | None] = mapped_column(String(256))
    example_after: Mapped[str | None] = mapped_column(String(256))
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_sandhi_type_active", "sandhi_type", "active"),
        Index("ix_sandhi_priority", "priority"),
    )
