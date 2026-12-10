"""Sandhi Resolution Engine - reverses Tamil sandhi using database-backed rules."""
from __future__ import annotations
import time
from app.engines.interfaces import ISandhiEngine, SandhiResult
from app.core.logging import get_logger

logger = get_logger(__name__)

# Built-in seed rules (production rules loaded from DB at runtime)
BUILTIN_SANDHI_RULES: list[dict] = [
    {
        "name": "vowel_elision_a",
        "input_pattern": "அ$",
        "output_pattern": "",
        "example_before": "மரம்",
        "example_after": "மரத்தில்",
        "confidence": 0.80,
    },
    {
        "name": "doubling_k",
        "input_pattern": "க்க",
        "output_pattern": "க",
        "confidence": 0.75,
    },
    {
        "name": "doubling_t",
        "input_pattern": "த்த",
        "output_pattern": "த",
        "confidence": 0.75,
    },
    {
        "name": "n_assimilation",
        "input_pattern": "ன்ற",
        "output_pattern": "ல்",
        "confidence": 0.72,
    },
]


class SandhiEngine(ISandhiEngine):
    """
    Resolves Tamil sandhi (புணர்ச்சி) by applying reversal rules.
    Rules are loaded from the database; built-in rules serve as fallback seeds.
    """

    def __init__(self, db_rules: list[dict] | None = None) -> None:
        self._rules = db_rules if db_rules is not None else BUILTIN_SANDHI_RULES

    def load_rules(self, rules: list[dict]) -> None:
        """Replace rules from database at startup."""
        self._rules = rules

    async def resolve(self, word: str) -> SandhiResult:
        import re
        start = time.perf_counter()
        logger.debug("sandhi_resolve", word=word)

        resolved_forms: list[str] = []
        best_rule: str | None = None
        best_conf: float = 0.0

        for rule in self._rules:
            pattern = rule["input_pattern"]
            replacement = rule.get("output_pattern", "")
            try:
                if re.search(pattern, word):
                    candidate = re.sub(pattern, replacement, word)
                    if candidate and candidate != word and candidate not in resolved_forms:
                        resolved_forms.append(candidate)
                        if rule["confidence"] > best_conf:
                            best_conf = rule["confidence"]
                            best_rule = rule["name"]
            except re.error:
                continue

        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("sandhi_resolved", word=word, forms=resolved_forms, ms=elapsed)

        return SandhiResult(
            input_word=word,
            resolved_forms=resolved_forms,
            rule_applied=best_rule,
            confidence=best_conf,
        )
