"""Dynamic Rule Evolution Engine - tracks, promotes, merges and retires rules."""
from __future__ import annotations
import time
from app.core.logging import get_logger
from app.core.config import get_settings

logger = get_logger(__name__)
settings = get_settings()


class RuleEvolutionEngine:
    """
    Manages the lifecycle of transformation rules:
    - Updates confidence scores based on success/failure
    - Promotes high-performing rules
    - Retires consistently failing rules
    - Merges duplicate patterns
    - Archives obsolete rules
    """

    def __init__(self, rule_repository) -> None:  # type: ignore[valid-type]
        self._repo = rule_repository

    async def update_rule_outcome(
        self, rule_id: str, success: bool, new_confidence: float | None = None
    ) -> None:
        """Record a success or failure for a rule and update its confidence."""
        if success:
            await self._repo.increment_success(rule_id)
        else:
            await self._repo.increment_failure(rule_id)

        if new_confidence is not None:
            await self._repo.update_by_id(
                __import__("uuid").UUID(rule_id),
                {"confidence_score": new_confidence},
            )

    async def compute_confidence(self, success: int, failure: int) -> float:
        """Wilson score lower bound for confidence estimate."""
        n = success + failure
        if n == 0:
            return 0.5
        p = success / n
        z = 1.96  # 95% confidence interval
        numerator = p + z * z / (2 * n) - z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
        denominator = 1 + z * z / n
        return max(0.0, min(1.0, numerator / denominator))

    async def run_evolution_cycle(self) -> dict:
        """Run one evolution cycle: retire weak rules, promote strong ones."""
        start = time.perf_counter()
        retired = 0
        promoted = 0

        # Retire weak rules
        weak_rules = await self._repo.get_rules_for_retirement(
            settings.rule_retirement_threshold
        )
        for rule in weak_rules:
            computed = await self.compute_confidence(rule.success_count, rule.failure_count)
            if computed < settings.rule_retirement_threshold:
                await self._repo.update_by_id(rule.id, {"active": False})
                retired += 1
                logger.info("rule_retired", rule_id=str(rule.id), rule_name=rule.rule_name)

        # Promote high-confidence rules
        strong_rules = await self._repo.get_rules_for_promotion(
            settings.rule_promotion_threshold
        )
        for rule in strong_rules:
            computed = await self.compute_confidence(rule.success_count, rule.failure_count)
            if computed >= settings.rule_promotion_threshold:
                await self._repo.update_by_id(rule.id, {"confidence_score": computed})
                promoted += 1
                logger.info("rule_promoted", rule_id=str(rule.id), confidence=computed)

        elapsed = (time.perf_counter() - start) * 1000
        logger.info("evolution_cycle_complete", retired=retired, promoted=promoted, ms=elapsed)
        return {"retired": retired, "promoted": promoted, "execution_time_ms": elapsed}

    async def discover_rules_from_corrections(
        self, corrections: list[dict]
    ) -> list[dict]:
        """
        Discover new candidate rules from repeated successful corrections.
        Returns a list of candidate rule dicts for human/automated review.
        """
        from collections import Counter
        patterns: Counter = Counter()

        for correction in corrections:
            original = correction.get("original_word", "")
            correct = correction.get("correct_lemma", "")
            if original and correct and len(original) > len(correct):
                suffix = original[len(correct):]
                if suffix:
                    patterns[suffix] += 1

        candidate_rules = []
        for suffix, count in patterns.most_common(20):
            if count >= settings.min_rule_observations:
                candidate_rules.append({
                    "rule_name": f"auto_strip_{suffix}",
                    "rule_type": "suffix_stripping",
                    "pattern": f"{suffix}$",
                    "replacement": "",
                    "initial_confidence": min(0.5 + count / 100, 0.85),
                })

        logger.info("rules_discovered", count=len(candidate_rules))
        return candidate_rules
