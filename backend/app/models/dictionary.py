"""Dictionary table ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Index, JSON, func, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class DictionaryEntry(Base):
    __tablename__ = "dictionary"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lemma: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    word: Mapped[str] = mapped_column(String(256), nullable=False)
    part_of_speech: Mapped[str | None] = mapped_column(String(64))
    meaning: Mapped[str | None] = mapped_column(Text)
    source_repository: Mapped[str | None] = mapped_column(String(128))
    source_file: Mapped[str | None] = mapped_column(String(512))
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    metadata_json: Mapped[dict | None] = mapped_column("metadata", JSON)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_dictionary_lemma", "lemma"),
        Index("ix_dictionary_word", "word"),
        Index("ix_dictionary_pos", "part_of_speech"),
    )
