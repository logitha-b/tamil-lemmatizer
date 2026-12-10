"""Corpus Validation Engine - rewards common lemmas, penalizes rare ones."""
from __future__ import annotations
import time
import math
from app.core.logging import get_logger

logger = get_logger(__name__)


class CorpusValidator:
    """
    Uses corpus frequency statistics to compute a corpus confidence score.
    Never overrides morphology — only adjusts ranking signal.
    Supports unigram, bigram and trigram frequency lookup.
    """

    def __init__(self, corpus_repository=None) -> None:  # type: ignore[valid-type]
        self._corpus_repo = corpus_repository
        self._max_freq: int = 1_000_000  # estimated corpus max; updated at runtime

    async def validate(self, candidate: str) -> dict:
        start = time.perf_counter()
        corpus_score = 0.5  # neutral default if corpus unavailable

        if self._corpus_repo is not None:
            entry = await self._corpus_repo.get_frequency(candidate, "unigram")
            if entry and entry.frequency > 0:
                # Log-normalized score: common words score near 1
                corpus_score = min(1.0, math.log1p(entry.frequency) / math.log1p(self._max_freq))
            else:
                corpus_score = 0.2  # not in corpus: mild penalty

        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("corpus_validation", candidate=candidate, score=corpus_score)
        return {
            "candidate": candidate,
            "corpus_score": corpus_score,
            "execution_time_ms": elapsed,
        }
