"""GrammarPattern ORM model."""
import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Index, JSON, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class GrammarPattern(Base):
    __tablename__ = "grammar_patterns"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pattern_name: Mapped[str] = mapped_column(String(256), nullable=False)
    part_of_speech: Mapped[str | None] = mapped_column(String(64), index=True)
    tense: Mapped[str | None] = mapped_column(String(32))
    person: Mapped[str | None] = mapped_column(String(16))
    gender: Mapped[str | None] = mapped_column(String(16))
    number: Mapped[str | None] = mapped_column(String(16))
    case: Mapped[str | None] = mapped_column(String(32))
    suffix_pattern: Mapped[str | None] = mapped_column(String(256))
    agreement_rules: Mapped[dict | None] = mapped_column(JSON)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        Index("ix_grammar_pos", "part_of_speech"),
        Index("ix_grammar_tense_person", "tense", "person"),
    )
