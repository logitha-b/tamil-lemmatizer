#!/usr/bin/env python3
"""Seed all Thirukural word-lemma mappings (1330 kural vocabulary) into the dictionary."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "data"))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


async def main():
    from thirukural_1330 import KURAL_WORD_LEMMAS, TOTAL_ENTRIES
    logger.info(f"Loaded {TOTAL_ENTRIES} Thirukural word-lemma entries")

    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        # Get existing words to avoid duplicates
        existing_result = await session.execute(select(DictionaryEntry.word))
        existing_words = set(r[0] for r in existing_result.all())
        logger.info(f"Existing dictionary entries: {len(existing_words)}")

        new_entries = []
        updated = 0
        for word, lemma, pos, meaning in KURAL_WORD_LEMMAS:
            if word not in existing_words:
                new_entries.append(DictionaryEntry(
                    lemma=lemma, word=word,
                    part_of_speech=pos, meaning=meaning,
                    source_repository="kural-1330", confidence=1.0,
                ))
                existing_words.add(word)
            # Update existing entries that have wrong lemmas
            # (handled separately)

        # Batch insert
        batch_size = 100
        total_added = 0
        for i in range(0, len(new_entries), batch_size):
            batch = new_entries[i:i+batch_size]
            session.add_all(batch)
            await session.flush()
            total_added += len(batch)

        await session.commit()
        total = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        logger.info(f"Added {total_added} new entries. Total dictionary: {total}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
