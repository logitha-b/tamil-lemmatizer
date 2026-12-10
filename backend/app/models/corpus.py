"""CorpusFrequency ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, Index, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class CorpusFrequency(Base):
    __tablename__ = "corpus_frequency"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ngram: Mapped[str] = mapped_column(String(512), nullable=False)
    ngram_type: Mapped[str] = mapped_column(String(16), nullable=False)  # unigram | bigram | trigram
    frequency: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    normalized_frequency: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    source_corpus: Mapped[str | None] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_corpus_ngram", "ngram"),
        Index("ix_corpus_ngram_type", "ngram_type"),
        Index("ix_corpus_frequency", "frequency"),
    )
