"""TransformationMemory ORM model - successful path cache."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime, JSON, Index, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class TransformationMemory(Base):
    __tablename__ = "transformation_memory"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    word: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    lemma: Mapped[str] = mapped_column(String(256), nullable=False, index=True)
    path_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    ordered_steps: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
    execution_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    average_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    last_used: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_tmem_word_lemma", "word", "lemma"),
        Index("ix_tmem_path_hash", "path_hash"),
    )
