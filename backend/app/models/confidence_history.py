"""ConfidenceHistory ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Index, func, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class ConfidenceHistory(Base):
    __tablename__ = "confidence_history"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("transformation_rules.id"), index=True
    )
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)  # rule | lemma | engine
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    confidence_value: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_conf_history_entity", "entity_type", "entity_id"),
        Index("ix_conf_history_timestamp", "recorded_at"),
    )
