"""Pydantic v2 schemas for transformation rules."""
from __future__ import annotations
import uuid
from datetime import datetime
from pydantic import BaseModel, Field


class RuleCreate(BaseModel):
    rule_name: str = Field(min_length=1, max_length=256)
    rule_type: str = Field(min_length=1, max_length=64)
    pattern: str = Field(min_length=1)
    replacement: str
    confidence_score: float = Field(ge=0.0, le=1.0, default=0.5)
    active: bool = True


class RuleUpdate(BaseModel):
    rule_name: str | None = Field(default=None, min_length=1, max_length=256)
    pattern: str | None = None
    replacement: str | None = None
    confidence_score: float | None = Field(default=None, ge=0.0, le=1.0)
    active: bool | None = None


class RuleRead(BaseModel):
    id: uuid.UUID
    rule_name: str
    rule_type: str
    pattern: str
    replacement: str
    success_count: int
    failure_count: int
    confidence_score: float
    frequency: int
    active: bool
    last_updated: datetime
    created_at: datetime

    model_config = {"from_attributes": True}
