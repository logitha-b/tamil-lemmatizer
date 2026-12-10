"""UserCorrection ORM model - feedback from users."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Index, func, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class UserCorrection(Base):
    __tablename__ = "user_corrections"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    original_word: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    predicted_lemma: Mapped[str] = mapped_column(String(256), nullable=False)
    correct_lemma: Mapped[str] = mapped_column(String(256), nullable=False)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), index=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    notes: Mapped[str | None] = mapped_column(Text)
    processed: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_correction_word", "original_word"),
        Index("ix_correction_processed", "processed"),
    )
