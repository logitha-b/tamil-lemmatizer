"""Training pipeline service - incremental learning from corrections and corpus."""
from __future__ import annotations
import time
from app.repositories.rule_repository import RuleRepository
from app.repositories.user_repository import UserRepository
from app.engines.rule_evolution_engine import RuleEvolutionEngine
from app.models.transformation_rule import TransformationRule
from app.schemas.training import TrainingRequest, TrainingResponse
from app.core.logging import get_logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)


class TrainingService:
    def __init__(
        self,
        rule_repo: RuleRepository,
        evolution_engine: RuleEvolutionEngine,
        session: AsyncSession,
    ) -> None:
        self._rule_repo = rule_repo
        self._evolution = evolution_engine
        self._session = session

    async def run_training(self, request: TrainingRequest) -> TrainingResponse:
        start = time.perf_counter()
        rules_created = 0
        rules_updated = 0
        rules_retired = 0
        rules_promoted = 0

        if request.source in ("feedback", "all"):
            # Load unprocessed corrections
            from app.models.user_correction import UserCorrection
            stmt = select(UserCorrection).where(UserCorrection.processed == False).limit(
                request.max_iterations
            )
            result = await self._session.execute(stmt)
            corrections = list(result.scalars().all())
            correction_dicts = [
                {
                    "original_word": c.original_word,
                    "correct_lemma": c.correct_lemma,
                }
                for c in corrections
            ]
            candidate_rules = await self._evolution.discover_rules_from_corrections(correction_dicts)
            for rule_dict in candidate_rules:
                new_rule = TransformationRule(
                    rule_name=rule_dict["rule_name"],
                    rule_type=rule_dict["rule_type"],
                    pattern=rule_dict["pattern"],
                    replacement=rule_dict["replacement"],
                    confidence_score=rule_dict["initial_confidence"],
                )
                await self._rule_repo.create(new_rule)
                rules_created += 1

            # Mark corrections as processed
            for c in corrections:
                c.processed = True
            await self._session.flush()

        if request.source in ("rules", "all"):
            result = await self._evolution.run_evolution_cycle()
            rules_retired += result["retired"]
            rules_promoted += result["promoted"]

        elapsed = (time.perf_counter() - start) * 1000
        logger.info("training_complete", created=rules_created, retired=rules_retired,
                    promoted=rules_promoted, ms=elapsed)

        return TrainingResponse(
            rules_created=rules_created,
            rules_updated=rules_updated,
            rules_retired=rules_retired,
            rules_promoted=rules_promoted,
            confidence_improvements=rules_promoted,
            execution_time_ms=elapsed,
            message=f"Training complete. {rules_created} rules created, {rules_retired} retired.",
        )
