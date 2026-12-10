"""Pydantic v2 schemas for comprehensive evaluation and benchmarking."""
from __future__ import annotations
from typing import Any
from pydantic import BaseModel, Field


class EvaluationSample(BaseModel):
    word: str
    expected_lemma: str
    pos: str | None = None
    morphological_category: str | None = None
    is_oov: bool = False
    sentence_context: str | None = None
    left_context: list[str] | None = None
    right_context: list[str] | None = None
    dataset_source: str | None = None


class EvaluationRequest(BaseModel):
    samples: list[EvaluationSample] | None = Field(default=None, description="Optional custom samples list")
    dataset_name: str | None = Field(default=None, description="Preset benchmark dataset name: 'benchmark_test', 'benchmark_dev', 'benchmark_train'")
    export_format: str = Field(default="json", pattern="^(json|csv)$")
    isolate_memory: bool = Field(default=True, description="Isolate transformation memory to prevent test leakage (cold cache)")
    warm_cache: bool = Field(default=False, description="Run a warm-cache evaluation pass")
    context_mode: str = Field(default="hierarchical", pattern="^(none|bigram|trigram|sentence|hierarchical)$")
    batch_size: int = Field(default=100, ge=1, le=5000)
    calculate_significance: bool = Field(default=True)
    n_bootstrap: int = Field(default=1000, ge=100, le=5000)


class ConfidenceInterval(BaseModel):
    metric: str
    mean: float
    ci_lower: float
    ci_upper: float
    confidence_level: float = 0.95


class CalibrationBin(BaseModel):
    bin_lower: float
    bin_upper: float
    confidence: float
    accuracy: float
    count: int
    error: float


class CalibrationReport(BaseModel):
    expected_calibration_error: float
    max_calibration_error: float
    bins: list[CalibrationBin] = Field(default_factory=list)


class EvaluationReport(BaseModel):
    total_samples: int
    successful_samples: int
    failed_samples: int
    accuracy: float
    exact_match_accuracy: float
    precision: float = 0.0
    recall: float = 0.0
    precision_macro: float = 0.0
    recall_macro: float = 0.0
    f1_score: float
    per_pos_accuracy: dict[str, float] = Field(default_factory=dict)
    morphological_category_accuracy: dict[str, float] = Field(default_factory=dict)
    in_vocabulary_accuracy: float = 0.0
    out_of_vocabulary_accuracy: float = 0.0
    context_dependent_accuracy: float = 0.0
    reverse_validation_accuracy: float = 0.0
    rule_coverage: float = 0.0
    dictionary_coverage: float = 0.0
    average_execution_time_ms: float = 0.0
    cold_cache_avg_time_ms: float = 0.0
    warm_cache_avg_time_ms: float = 0.0
    average_memory_usage_mb: float = 0.0
    confidence_intervals: list[ConfidenceInterval] = Field(default_factory=list)
    calibration: CalibrationReport | None = None
    error_analysis: dict[str, Any] = Field(default_factory=dict)
    cache_statistics: dict[str, Any] = Field(default_factory=dict)
    detailed_results: list[dict] = Field(default_factory=list)
