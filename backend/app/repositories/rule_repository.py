"""TransformationRule repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.transformation_rule import TransformationRule
from app.repositories.base import BaseRepository


class RuleRepository(BaseRepository[TransformationRule]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(TransformationRule, session)

    async def get_active_rules(self, rule_type: str | None = None) -> list[TransformationRule]:
        stmt = select(TransformationRule).where(TransformationRule.active == True)
        if rule_type:
            stmt = stmt.where(TransformationRule.rule_type == rule_type)
        stmt = stmt.order_by(TransformationRule.confidence_score.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def increment_success(self, rule_id: str) -> None:
        import uuid
        from sqlalchemy import update
        stmt = (
            update(TransformationRule)
            .where(TransformationRule.id == uuid.UUID(rule_id))
            .values(
                success_count=TransformationRule.success_count + 1,
                frequency=TransformationRule.frequency + 1,
            )
        )
        await self.session.execute(stmt)

    async def increment_failure(self, rule_id: str) -> None:
        import uuid
        from sqlalchemy import update
        stmt = (
            update(TransformationRule)
            .where(TransformationRule.id == uuid.UUID(rule_id))
            .values(failure_count=TransformationRule.failure_count + 1)
        )
        await self.session.execute(stmt)

    async def get_rules_for_retirement(self, threshold: float) -> list[TransformationRule]:
        stmt = (
            select(TransformationRule)
            .where(
                TransformationRule.active == True,
                TransformationRule.confidence_score < threshold,
                TransformationRule.frequency >= 10,
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_rules_for_promotion(self, threshold: float) -> list[TransformationRule]:
        stmt = (
            select(TransformationRule)
            .where(
                TransformationRule.active == True,
                TransformationRule.confidence_score >= threshold,
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
