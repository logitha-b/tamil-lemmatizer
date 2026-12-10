"""Pydantic v2 schemas for lemmatization requests and responses."""
from __future__ import annotations
import uuid
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class TransformationStep(BaseModel):
    step_index: int
    engine: str
    rule_name: str | None = None
    input_state: str
    output_state: str
    confidence: float = Field(ge=0.0, le=1.0)
    execution_time_ms: float = Field(ge=0.0)


class ScoreBreakdown(BaseModel):
    dictionary_score: float = Field(ge=0.0, le=1.0, default=0.0)
    grammar_score: float = Field(ge=0.0, le=1.0, default=0.0)
    rule_score: float = Field(ge=0.0, le=1.0, default=0.0)
    context_score: float = Field(ge=0.0, le=1.0, default=0.0)
    corpus_score: float = Field(ge=0.0, le=1.0, default=0.0)
    transformation_score: float = Field(ge=0.0, le=1.0, default=0.0)
    reverse_validation_score: float = Field(ge=0.0, le=1.0, default=0.0)
    memory_score: float = Field(ge=0.0, le=1.0, default=0.0)
    final_score: float = Field(ge=0.0, le=1.0, default=0.0)


class LemmaCandidate(BaseModel):
    candidate: str
    transformation_path: list[TransformationStep] = Field(default_factory=list)
    scores: ScoreBreakdown = Field(default_factory=ScoreBreakdown)
    source_engine: str
    is_dictionary_verified: bool = False
    is_grammar_valid: bool = True
    reverse_generated: str | None = None
    reverse_match: bool = False


class LemmatizeRequest(BaseModel):
    word: str = Field(min_length=1, max_length=256, description="Tamil word to lemmatize")
    context: list[str] | None = Field(default=None, description="Surrounding words for context scoring")
    sentence: str | None = Field(default=None, description="Full sentence for sentence-level context")
    left_context: list[str] | None = Field(default=None, description="Left neighboring tokens")
    right_context: list[str] | None = Field(default=None, description="Right neighboring tokens")
    isolate_memory: bool = Field(default=False, description="Disable transformation memory cache for cold evaluation")
    explain: bool = Field(default=True, description="Include full explanation in response")

    @field_validator("word")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip()


class ExplanationResult(BaseModel):
    original_word: str
    normalized_word: str
    candidates_evaluated: int
    selected_path: list[TransformationStep] = Field(default_factory=list)
    rules_used: list[str] = Field(default_factory=list)
    dictionary_verified: bool
    grammar_valid: bool
    context_evidence: str | None = None
    corpus_evidence: str | None = None
    reverse_validation_passed: bool
    final_confidence: float
    human_readable: str

    @field_validator("selected_path", mode="before")
    @classmethod
    def normalise_path(cls, v: list) -> list:
        """Accept raw step dicts and fill in required TransformationStep fields."""
        result = []
        for i, step in enumerate(v or []):
            if isinstance(step, dict):
                result.append({
                    "step_index":        step.get("step_index", i),
                    "engine":            step.get("engine", step.get("step", "unknown")),
                    "rule_name":         step.get("rule_name", step.get("rule")),
                    "input_state":       step.get("input_state", step.get("input", "")),
                    "output_state":      step.get("output_state", step.get("output", "")),
                    "confidence":        min(1.0, max(0.0, float(step.get("confidence", 0.5)))),
                    "execution_time_ms": float(step.get("execution_time_ms", 0.0)),
                })
            else:
                result.append(step)
        return result


class LemmatizeResponse(BaseModel):
    request_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    original_word: str
    normalized_word: str
    lemma: str
    confidence: float = Field(ge=0.0, le=1.0)
    all_candidates: list[LemmaCandidate] = Field(default_factory=list)
    explanation: ExplanationResult | None = None
    execution_time_ms: float
    engine_version: str = "1.0.0"


class SentenceLemmatizeRequest(BaseModel):
    sentence: str = Field(min_length=1, max_length=4096)
    explain: bool = Field(default=False)


class CompoundPart(BaseModel):
    """A single component of a compound/agglutinated word."""
    surface: str       # The surface form as it appears in the compound
    lemma: str         # The lemma/root of this component
    meaning: str = ""  # Optional gloss


class TokenLemma(BaseModel):
    token: str
    lemma: str
    confidence: float
    position: int
    # Compound decomposition — populated when token is a compound word
    is_compound: bool = False
    components: list[CompoundPart] = Field(default_factory=list)


class SentenceLemmatizeResponse(BaseModel):
    request_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    original_sentence: str
    tokens: list[TokenLemma]
    execution_time_ms: float
