"""Word repository - data access for the words table."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.word import Word
from app.repositories.base import BaseRepository


class WordRepository(BaseRepository[Word]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(Word, session)

    async def get_by_normalized(self, normalized_word: str) -> Word | None:
        stmt = select(Word).where(Word.normalized_word == normalized_word)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_create(self, word: str, normalized: str, language: str = "ta") -> tuple[Word, bool]:
        existing = await self.get_by_normalized(normalized)
        if existing:
            return existing, False
        new_word = Word(word=word, normalized_word=normalized, language=language)
        created = await self.create(new_word)
        return created, True
