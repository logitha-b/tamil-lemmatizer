"""Unicode Normalizer Engine - NFC normalization for Tamil text."""
from __future__ import annotations
import time
import unicodedata
import re
from app.engines.interfaces import INormalizationEngine, NormalizationResult
from app.core.logging import get_logger

logger = get_logger(__name__)

# Tamil Unicode block: U+0B80–U+0BFF
TAMIL_PATTERN = re.compile(r"[\u0B80-\u0BFF]")

# Known duplicate Tamil Unicode sequences to canonicalize
DUPLICATE_MAP: dict[str, str] = {
    "\u0B95\u0BCD\u0BB7": "\u0B9A\u0BCD",  # க்ஷ → ச் (approximate example)
}


class UnicodeNormalizerEngine(INormalizationEngine):
    """
    Normalizes Tamil Unicode text:
    - Applies NFC normalization
    - Removes duplicate representations
    - Standardizes combining characters
    - Validates Tamil encoding
    """

    async def normalize(self, word: str) -> NormalizationResult:
        start = time.perf_counter()
        logger.debug("normalizing_word", word=word)

        if not word or not word.strip():
            return NormalizationResult(
                original=word,
                normalized="",
                is_valid_tamil=False,
                unicode_form="NFC",
                execution_time_ms=0.0,
            )

        # Step 1: Apply NFC normalization
        normalized = unicodedata.normalize("NFC", word.strip())

        # Step 2: Remove zero-width characters
        normalized = re.sub(r"[\u200B-\u200D\uFEFF]", "", normalized)

        # Step 3: Apply known duplicate canonicalizations
        for src, dst in DUPLICATE_MAP.items():
            normalized = normalized.replace(src, dst)

        # Step 4: Validate Tamil characters present
        is_valid = bool(TAMIL_PATTERN.search(normalized))

        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("normalization_complete", normalized=normalized, is_valid=is_valid, ms=elapsed)

        return NormalizationResult(
            original=word,
            normalized=normalized,
            is_valid_tamil=is_valid,
            unicode_form="NFC",
            execution_time_ms=elapsed,
        )

    def is_tamil(self, char: str) -> bool:
        """Check if a character is in the Tamil Unicode block."""
        return bool(TAMIL_PATTERN.match(char))

    def get_char_category(self, char: str) -> str:
        """Return Unicode general category for a Tamil character."""
        return unicodedata.category(char)
