"""Pydantic v2 schemas for user feedback."""
import uuid
from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    original_word: str = Field(min_length=1, max_length=256)
    predicted_lemma: str = Field(min_length=1, max_length=256)
    correct_lemma: str = Field(min_length=1, max_length=256)
    notes: str | None = Field(default=None, max_length=1024)
    confidence: float = Field(ge=0.0, le=1.0, default=1.0)


class FeedbackResponse(BaseModel):
    id: uuid.UUID
    original_word: str
    predicted_lemma: str
    correct_lemma: str
    message: str = "Feedback recorded. Thank you."
