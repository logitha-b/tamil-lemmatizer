"""GrammarPattern repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.grammar import GrammarPattern
from app.repositories.base import BaseRepository


class GrammarRepository(BaseRepository[GrammarPattern]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(GrammarPattern, session)

    async def get_by_pos(self, part_of_speech: str) -> list[GrammarPattern]:
        stmt = (
            select(GrammarPattern)
            .where(GrammarPattern.part_of_speech == part_of_speech)
            .order_by(GrammarPattern.confidence.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_as_dicts(self) -> list[dict]:
        stmt = select(GrammarPattern)
        result = await self.session.execute(stmt)
        patterns = result.scalars().all()
        return [
            {
                "pos": p.part_of_speech,
                "tense": p.tense,
                "person": p.person,
                "gender": p.gender,
                "number": p.number,
                "case": p.case,
                "suffix_pattern": p.suffix_pattern,
                "confidence": p.confidence,
                "valid_suffixes": [p.suffix_pattern] if p.suffix_pattern else [],
            }
            for p in patterns
        ]
