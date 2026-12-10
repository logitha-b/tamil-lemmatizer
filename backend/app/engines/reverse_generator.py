"""Reverse Generation Validator - regenerates original from lemma to verify."""
from __future__ import annotations
import time
from app.core.logging import get_logger

logger = get_logger(__name__)


class ReverseGenerator:
    """
    Given a predicted lemma and the transformation path, replays the steps
    in reverse to regenerate the original surface form.
    Exact match increases confidence; mismatch reduces it.
    """

    async def validate(
        self,
        original_word: str,
        lemma: str,
        transformation_path: list[dict],
    ) -> dict:
        start = time.perf_counter()

        regenerated = await self._regenerate(lemma, transformation_path)
        match = regenerated == original_word
        confidence = 0.9 if match else 0.2

        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("reverse_validation", original=original_word, lemma=lemma,
                     regenerated=regenerated, match=match)

        return {
            "lemma": lemma,
            "original_word": original_word,
            "regenerated": regenerated,
            "exact_match": match,
            "confidence": confidence,
            "execution_time_ms": elapsed,
        }

    async def _regenerate(self, lemma: str, path: list[dict]) -> str:
        """Replay transformation steps in reverse."""
        word = lemma
        for step in reversed(path):
            step_type = step.get("step", "")
            rule_applied = step.get("rule", "")
            original_input = step.get("input", "")
            original_output = step.get("output", "")

            # For suffix stripping: re-apply the stripped suffix
            if "strip" in step_type and original_input and original_output is not None:
                suffix = original_input[len(original_output):] if original_output else ""
                if suffix and word == original_output:
                    word = word + suffix

            # For sandhi resolution: attempt reverse sandhi (best-effort)
            elif step_type == "sandhi_resolution":
                pass  # Sandhi reversal requires complex rules; pass for now

        return word
