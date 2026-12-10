"""Pydantic v2 schemas for dictionary operations."""
import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class DictionaryEntryRead(BaseModel):
    id: uuid.UUID
    lemma: str
    word: str
    part_of_speech: str | None
    meaning: str | None
    source_repository: str | None
    confidence: float
    created_at: datetime

    model_config = {"from_attributes": True}


class DictionaryVerificationResult(BaseModel):
    word: str
    is_verified: bool
    matched_lemma: str | None = None
    match_type: str | None = None  # exact | fuzzy | inflection | compound
    confidence: float = 0.0
    entries: list[DictionaryEntryRead] = Field(default_factory=list)
