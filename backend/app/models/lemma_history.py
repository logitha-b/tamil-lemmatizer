"""LemmaHistory ORM model - tracks all lemmatization predictions."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Index, JSON, func, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class LemmaHistory(Base):
    __tablename__ = "lemma_history"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    original_word: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    predicted_lemma: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    rule_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    grammar_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    dictionary_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    corpus_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    reverse_validation_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    engine_version: Mapped[str] = mapped_column(String(32), nullable=False, default="1.0.0")
    transformation_path: Mapped[dict | None] = mapped_column(JSON)
    explanation: Mapped[str | None] = mapped_column(Text)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_lemma_history_word", "original_word"),
        Index("ix_lemma_history_lemma", "predicted_lemma"),
        Index("ix_lemma_history_timestamp", "timestamp"),
    )
