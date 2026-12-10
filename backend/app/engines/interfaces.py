"""Engine interfaces (abstract base classes) for dependency injection."""
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class NormalizationResult:
    original: str
    normalized: str
    is_valid_tamil: bool
    unicode_form: str
    execution_time_ms: float = 0.0


@dataclass
class TokenFeatures:
    word: str
    normalized: str
    prefixes: list[str] = field(default_factory=list)
    suffixes: list[str] = field(default_factory=list)
    probable_pos: str | None = None
    word_length: int = 0
    char_classes: list[str] = field(default_factory=list)
    agglutination_level: int = 0
    root_fragments: list[str] = field(default_factory=list)
    morphology_metadata: dict = field(default_factory=dict)


@dataclass
class LemmaCandidate:
    candidate: str
    path: list[dict] = field(default_factory=list)
    operations: list[str] = field(default_factory=list)
    initial_confidence: float = 0.5
    source_engine: str = "unknown"


@dataclass
class MorphResult:
    input_word: str
    output_word: str
    strategy: str
    confidence: float
    rule_applied: str | None = None


@dataclass
class SandhiResult:
    input_word: str
    resolved_forms: list[str] = field(default_factory=list)
    rule_applied: str | None = None
    confidence: float = 0.0


@dataclass
class ConfidenceScore:
    rule_confidence: float = 0.0
    grammar_confidence: float = 0.0
    dictionary_confidence: float = 0.0
    corpus_confidence: float = 0.0
    reverse_validation_confidence: float = 0.0
    context_confidence: float = 0.0
    memory_confidence: float = 0.0
    transformation_confidence: float = 0.0
    final_score: float = 0.0


class INormalizationEngine(ABC):
    @abstractmethod
    async def normalize(self, word: str) -> NormalizationResult: ...


class ITokenAnalyzer(ABC):
    @abstractmethod
    async def analyze(self, word: str) -> TokenFeatures: ...


class ICandidateGenerator(ABC):
    @abstractmethod
    async def generate(self, features: TokenFeatures) -> list[LemmaCandidate]: ...


class IMorphologicalEngine(ABC):
    @abstractmethod
    async def transform(self, word: str) -> list[MorphResult]: ...


class ISandhiEngine(ABC):
    @abstractmethod
    async def resolve(self, word: str) -> SandhiResult: ...


class IConfidenceEngine(ABC):
    @abstractmethod
    async def score(
        self, candidate: str, original: str, path: list[dict]
    ) -> ConfidenceScore: ...
