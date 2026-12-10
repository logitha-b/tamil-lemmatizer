"""Pydantic v2 schemas for training pipeline."""
from pydantic import BaseModel, Field


class TrainingRequest(BaseModel):
    source: str = Field(pattern="^(feedback|corpus|rules|all)$", default="all")
    max_iterations: int = Field(ge=1, le=1000, default=100)
    confidence_threshold: float = Field(ge=0.0, le=1.0, default=0.6)


class TrainingResponse(BaseModel):
    rules_created: int
    rules_updated: int
    rules_retired: int
    rules_promoted: int
    confidence_improvements: int
    execution_time_ms: float
    message: str
