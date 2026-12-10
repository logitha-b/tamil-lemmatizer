"""Candidate Lemma Generator - generates multiple lemma hypotheses."""
from __future__ import annotations
import time
from app.engines.interfaces import (
    ICandidateGenerator, LemmaCandidate, TokenFeatures
)
from app.engines.morphological_engine import MorphologicalEngine
from app.engines.sandhi_engine import SandhiEngine
from app.core.logging import get_logger

logger = get_logger(__name__)


class CandidateGenerator(ICandidateGenerator):
    """
    Generates lemma candidates by applying multiple transformation strategies:
    - Morphological stripping
    - Sandhi resolution
    - Direct word as candidate (identity)
    - Root fragment extraction
    Each candidate records the transformation path and initial confidence.
    """

    def __init__(
        self,
        morphological_engine: MorphologicalEngine,
        sandhi_engine: SandhiEngine,
    ) -> None:
        self._morph = morphological_engine
        self._sandhi = sandhi_engine

    async def generate(self, features: TokenFeatures) -> list[LemmaCandidate]:
        start = time.perf_counter()
        candidates: list[LemmaCandidate] = []
        seen: set[str] = set()

        # Strategy 1: Identity (word itself as candidate)
        if features.normalized not in seen:
            candidates.append(
                LemmaCandidate(
                    candidate=features.normalized,
                    path=[{"step": "identity", "input": features.normalized}],
                    operations=["identity"],
                    initial_confidence=0.3,
                    source_engine="identity",
                )
            )
            seen.add(features.normalized)

        # Strategy 2: Morphological transformations
        morph_results = await self._morph.transform(features.normalized)
        for mr in morph_results:
            if mr.output_word not in seen:
                candidates.append(
                    LemmaCandidate(
                        candidate=mr.output_word,
                        path=[{
                            "step": mr.strategy,
                            "input": mr.input_word,
                            "output": mr.output_word,
                            "rule": mr.rule_applied,
                        }],
                        operations=[mr.strategy],
                        initial_confidence=mr.confidence,
                        source_engine="morphological",
                    )
                )
                seen.add(mr.output_word)

        # Strategy 3: Sandhi resolution
        sandhi_result = await self._sandhi.resolve(features.normalized)
        for resolved in sandhi_result.resolved_forms:
            if resolved not in seen:
                candidates.append(
                    LemmaCandidate(
                        candidate=resolved,
                        path=[{
                            "step": "sandhi_resolution",
                            "input": features.normalized,
                            "output": resolved,
                            "rule": sandhi_result.rule_applied,
                        }],
                        operations=["sandhi_resolution"],
                        initial_confidence=sandhi_result.confidence,
                        source_engine="sandhi",
                    )
                )
                seen.add(resolved)

        # Strategy 4: Root fragments from token analysis
        for fragment in features.root_fragments:
            if fragment not in seen and len(fragment) > 1:
                candidates.append(
                    LemmaCandidate(
                        candidate=fragment,
                        path=[{"step": "root_extraction", "input": features.normalized, "output": fragment}],
                        operations=["root_extraction"],
                        initial_confidence=0.4,
                        source_engine="token_analyzer",
                    )
                )
                seen.add(fragment)

        elapsed = (time.perf_counter() - start) * 1000
        logger.info("candidates_generated", count=len(candidates), word=features.normalized, ms=elapsed)
        return candidates
