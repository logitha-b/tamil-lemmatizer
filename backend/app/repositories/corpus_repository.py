"""CorpusFrequency repository."""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.corpus import CorpusFrequency
from app.repositories.base import BaseRepository


class CorpusRepository(BaseRepository[CorpusFrequency]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(CorpusFrequency, session)

    async def get_frequency(self, ngram: str, ngram_type: str = "unigram") -> CorpusFrequency | None:
        stmt = (
            select(CorpusFrequency)
            .where(CorpusFrequency.ngram == ngram, CorpusFrequency.ngram_type == ngram_type)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_bigram_frequency(self, word1: str, word2: str) -> CorpusFrequency | None:
        bigram = f"{word1} {word2}"
        return await self.get_frequency(bigram, "bigram")

    async def upsert_frequency(
        self, ngram: str, ngram_type: str, delta: int = 1, source: str | None = None
    ) -> None:
        from sqlalchemy.dialects.postgresql import insert
        stmt = insert(CorpusFrequency).values(
            ngram=ngram, ngram_type=ngram_type, frequency=delta, source_corpus=source
        )
        stmt = stmt.on_conflict_do_update(
            index_elements=["ngram", "ngram_type"],
            set_={"frequency": CorpusFrequency.frequency + delta},
        )
        await self.session.execute(stmt)
