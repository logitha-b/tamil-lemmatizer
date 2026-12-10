"""Dictionary Engine - verifies lemma candidates against the dictionary."""
from __future__ import annotations
import time
from app.core.logging import get_logger

logger = get_logger(__name__)


class DictionaryEngine:
    """
    Verifies lemma candidates against the loaded dictionary.
    Supports: exact, fuzzy, near, inflection, and compound lookups.
    Dictionary is used only for VERIFICATION, never as the primary predictor.
    """

    def __init__(self, dictionary_repository) -> None:  # type: ignore[valid-type]
        self._repo = dictionary_repository

    async def verify(self, candidate: str) -> dict:
        start = time.perf_counter()

        # Priority 1: word-form match — candidate is stored as a word with a specific lemma
        # This takes HIGHEST priority: if உலகு→உலகம் is in dict, return உலகம் not உலகு
        word_matches = await self._repo.find_by_word(candidate)
        if word_matches:
            best_lemma = word_matches[0].lemma
            is_self = best_lemma == candidate
            elapsed = (time.perf_counter() - start) * 1000
            if is_self:
                logger.debug("dict_exact_match", candidate=candidate, ms=elapsed)
            else:
                logger.debug("dict_word_form_match", candidate=candidate, lemma=best_lemma, ms=elapsed)
            return {
                "is_verified": True,
                "match_type": "exact" if is_self else "word_form",
                "confidence": 1.0,
                "matched_lemma": best_lemma,
                "entries": word_matches,
                "execution_time_ms": elapsed,
            }

        # Priority 2: exact lemma match — candidate IS a recognized lemma
        exact = await self._repo.find_by_lemma(candidate)
        if exact:
            elapsed = (time.perf_counter() - start) * 1000
            logger.debug("dict_exact_match", candidate=candidate, ms=elapsed)
            return {
                "is_verified": True,
                "match_type": "exact",
                "confidence": 1.0,
                "matched_lemma": candidate,
                "entries": exact,
                "execution_time_ms": elapsed,
            }

        # Fuzzy match
        fuzzy = await self._repo.fuzzy_search(candidate)
        if fuzzy:
            elapsed = (time.perf_counter() - start) * 1000
            logger.debug("dict_fuzzy_match", candidate=candidate, ms=elapsed)
            return {
                "is_verified": True,
                "match_type": "fuzzy",
                "confidence": 0.65,
                "matched_lemma": fuzzy[0].lemma,
                "entries": fuzzy,
                "execution_time_ms": elapsed,
            }

        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("dict_no_match", candidate=candidate, ms=elapsed)
        return {
            "is_verified": False,
            "match_type": None,
            "confidence": 0.0,
            "matched_lemma": None,
            "entries": [],
            "execution_time_ms": elapsed,
        }
