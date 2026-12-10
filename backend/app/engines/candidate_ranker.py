"""Candidate Ranking Engine - ranks lemma candidates by combined score."""
from __future__ import annotations
import time
from dataclasses import dataclass, field
from app.engines.confidence_engine import ConfidenceEngine
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class RankedCandidate:
    candidate: str
    final_score: float
    dictionary_score: float = 0.0
    grammar_score: float = 0.0
    rule_score: float = 0.0
    context_score: float = 0.0
    corpus_score: float = 0.0
    transformation_score: float = 0.0
    reverse_validation_score: float = 0.0
    memory_score: float = 0.0
    is_dictionary_verified: bool = False
    is_grammar_valid: bool = True
    reverse_match: bool = False
    source_engine: str = "unknown"
    path: list[dict] = field(default_factory=list)
    ranking_justification: str = ""


class CandidateRanker:
    """
    Combines all individual scores into a final ranking.
    Uses deterministic tie-breaking without arbitrary heuristic score boosts.
    Returns candidates sorted by final_score descending.
    """

    def __init__(self, confidence_engine: ConfidenceEngine) -> None:
        self._confidence = confidence_engine

    def rank(self, scored_candidates: list[dict]) -> list[RankedCandidate]:
        start = time.perf_counter()
        ranked: list[RankedCandidate] = []

        for sc in scored_candidates:
            final = self._confidence.compute_weighted_score(
                rule=sc.get("rule_score", 0.0),
                grammar=sc.get("grammar_score", 0.0),
                dictionary=sc.get("dictionary_score", 0.0),
                corpus=sc.get("corpus_score", 0.0),
                reverse=sc.get("reverse_validation_score", 0.0),
                context=sc.get("context_score", 0.0),
                memory=sc.get("memory_score", 0.0),
                transformation=sc.get("transformation_score", 0.0),
            )

            # Build explainable justification
            signals = []
            if sc.get("dictionary_score", 0.0) >= 0.8:
                signals.append("Verified in lexical dictionary")
            if sc.get("grammar_score", 0.0) >= 0.7:
                signals.append("Grammatically compliant morphology")
            if sc.get("rule_score", 0.0) >= 0.7:
                signals.append("High rule-match confidence")
            if sc.get("reverse_match", False):
                signals.append("Reversible surface reconstruction")
            if sc.get("context_score", 0.0) >= 0.7:
                signals.append("Strong contextual co-occurrence")
            if sc.get("memory_score", 0.0) > 0.3:
                signals.append("Validated transformation memory")
            
            justification = "; ".join(signals) if signals else "Morphological candidate"

            ranked.append(
                RankedCandidate(
                    candidate=sc["candidate"],
                    final_score=final,
                    dictionary_score=sc.get("dictionary_score", 0.0),
                    grammar_score=sc.get("grammar_score", 0.0),
                    rule_score=sc.get("rule_score", 0.0),
                    context_score=sc.get("context_score", 0.0),
                    corpus_score=sc.get("corpus_score", 0.0),
                    transformation_score=sc.get("transformation_score", 0.0),
                    reverse_validation_score=sc.get("reverse_validation_score", 0.0),
                    memory_score=sc.get("memory_score", 0.0),
                    is_dictionary_verified=sc.get("is_dictionary_verified", False),
                    is_grammar_valid=sc.get("is_grammar_valid", True),
                    reverse_match=sc.get("reverse_match", False),
                    source_engine=sc.get("source_engine", "unknown"),
                    path=sc.get("path", []),
                    ranking_justification=justification,
                )
            )

        # Deterministic sorting:
        # 1. Primary: final_score descending
        # 2. Secondary: rule_score descending
        # 3. Tertiary: grammar_score descending
        # 4. Quaternary: dictionary_score descending
        # 5. Quinary: shorter lemma length (favors true roots over unstripped affixes)
        # 6. Senary: candidate lexicographical order (strictly deterministic)
        ranked.sort(
            key=lambda c: (
                -c.final_score,
                -c.rule_score,
                -c.grammar_score,
                -c.dictionary_score,
                len(c.candidate),
                c.candidate,
            )
        )

        elapsed = (time.perf_counter() - start) * 1000
        logger.info(
            "candidates_ranked",
            count=len(ranked),
            best=ranked[0].candidate if ranked else None,
            ms=elapsed,
        )
        return ranked
