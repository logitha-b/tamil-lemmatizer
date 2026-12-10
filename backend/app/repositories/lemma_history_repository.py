"""LemmaHistory repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.lemma_history import LemmaHistory
from app.repositories.base import BaseRepository


class LemmaHistoryRepository(BaseRepository[LemmaHistory]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(LemmaHistory, session)

    async def get_by_word(self, word: str, limit: int = 10) -> list[LemmaHistory]:
        stmt = (
            select(LemmaHistory)
            .where(LemmaHistory.original_word == word)
            .order_by(LemmaHistory.timestamp.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_recent(self, limit: int = 50) -> list[LemmaHistory]:
        stmt = (
            select(LemmaHistory)
            .order_by(LemmaHistory.timestamp.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
