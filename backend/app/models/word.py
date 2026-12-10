"""Words table ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, DateTime, Index, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Word(Base):
    __tablename__ = "words"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    word: Mapped[str] = mapped_column(String(256), nullable=False)
    normalized_word: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(16), nullable=False, default="ta")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_words_normalized_word", "normalized_word"),
        Index("ix_words_language_status", "language", "status"),
    )
