"""SandhiRule repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.sandhi import SandhiRule
from app.repositories.base import BaseRepository


class SandhiRepository(BaseRepository[SandhiRule]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(SandhiRule, session)

    async def get_active_rules(self, sandhi_type: str | None = None) -> list[SandhiRule]:
        stmt = (
            select(SandhiRule)
            .where(SandhiRule.active == True)
            .order_by(SandhiRule.priority.desc(), SandhiRule.confidence.desc())
        )
        if sandhi_type:
            stmt = stmt.where(SandhiRule.sandhi_type == sandhi_type)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_as_dicts(self) -> list[dict]:
        """Return all active sandhi rules as dicts for engine loading."""
        active = await self.get_active_rules()
        return [
            {
                "name": r.rule_name,
                "input_pattern": r.input_pattern,
                "output_pattern": r.output_pattern,
                "reverse_pattern": r.reverse_pattern,
                "confidence": r.confidence,
                "priority": r.priority,
            }
            for r in active
        ]
