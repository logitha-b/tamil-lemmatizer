"""Grammar Validation Engine - validates Tamil morphological grammar patterns."""
from __future__ import annotations
import time
from app.core.logging import get_logger

logger = get_logger(__name__)

# Seed grammar pattern rules; full rules loaded from GrammarPatterns table
SEED_GRAMMAR_PATTERNS: list[dict] = [
    {"pos": "noun", "valid_suffixes": ["கள்", "ஐ", "க்கு", "இல்", "ஆல்", "இன்", "ஓடு"]},
    {"pos": "verb", "valid_suffixes": ["கிறான்", "கிறாள்", "கிறது", "ந்தான்", "வான்"]},
    {"pos": "adjective", "valid_suffixes": ["ஆன", "இய"]},
    {"pos": "adverb", "valid_suffixes": ["ஆக", "ஆய்"]},
]


class GrammarValidator:
    """
    Validates lemma candidates against known Tamil grammar patterns.
    Returns a grammar confidence score and rejection reason if invalid.
    """

    def __init__(self, patterns: list[dict] | None = None) -> None:
        self._patterns = patterns or SEED_GRAMMAR_PATTERNS

    def load_patterns(self, patterns: list[dict]) -> None:
        self._patterns = patterns

    async def validate(
        self, candidate: str, original: str, probable_pos: str | None
    ) -> dict:
        start = time.perf_counter()
        is_valid = True
        confidence = 0.8  # default: pass unless we detect a specific violation
        rejection_reason: str | None = None

        if probable_pos:
            matching = [p for p in self._patterns if p.get("pos") == probable_pos]
            if matching:
                pattern = matching[0]
                valid_suffixes: list[str] = pattern.get("valid_suffixes", [])
                # The candidate (lemma) should NOT end with inflectional suffixes
                # EXCEPTION: if the candidate IS the original word (identity case),
                # the suffix check doesn't apply — the word itself may be a root
                # e.g. அழுக்கு IS a noun lemma that ends in க்கு
                # EXCEPTION: if candidate is shorter than original by at least 1 char,
                # it has already been stripped and the suffix is the root form
                if candidate != original:
                    for suffix in valid_suffixes:
                        if candidate.endswith(suffix) and len(candidate) > len(suffix) + 1:
                            # Only reject if the candidate still has significant content
                            # before the suffix (i.e. the suffix is NOT part of the root)
                            # Don't reject very short candidates — the suffix may be root
                            stem = candidate[:-len(suffix)]
                            if len(stem) >= 2:
                                is_valid = False
                                confidence = 0.2
                                rejection_reason = f"Lemma ends with inflectional suffix: {suffix}"
                                break

        # Basic sanity: lemma should be shorter than or equal to original
        if len(candidate) > len(original) + 2:
            is_valid = False
            confidence = 0.1
            rejection_reason = "Candidate longer than original word"

        elapsed = (time.perf_counter() - start) * 1000
        result = {
            "candidate": candidate,
            "is_valid": is_valid,
            "confidence": confidence,
            "rejection_reason": rejection_reason,
            "execution_time_ms": elapsed,
        }
        logger.debug("grammar_validation", **result)
        return result
