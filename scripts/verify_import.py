#!/usr/bin/env python3
"""Verify that dictionary and corpus data was imported correctly."""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry
from app.models.corpus import CorpusFrequency

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        dict_count = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        corpus_unigrams = await session.scalar(
            select(func.count()).select_from(CorpusFrequency)
            .where(CorpusFrequency.ngram_type == "unigram")
        )
        corpus_bigrams = await session.scalar(
            select(func.count()).select_from(CorpusFrequency)
            .where(CorpusFrequency.ngram_type == "bigram")
        )

    logger.info(f"Dictionary entries: {dict_count or 0}")
    logger.info(f"Corpus unigrams: {corpus_unigrams or 0}")
    logger.info(f"Corpus bigrams: {corpus_bigrams or 0}")

    if not dict_count or dict_count == 0:
        logger.warning("No dictionary entries found! Run import_dictionary.py first.")
    if not corpus_unigrams or corpus_unigrams == 0:
        logger.warning("No corpus data found! Run import_corpus.py first.")
    else:
        logger.info("Verification passed.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
