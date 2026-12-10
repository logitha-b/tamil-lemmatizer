#!/usr/bin/env python3
"""Seed complete 1330 Thirukural word-lemma answers into dictionary."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "data"))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func, update
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

async def main():
    from kural_all_1330 import KURAL_LEMMAS
    logger.info(f"Loaded {len(KURAL_LEMMAS)} entries from 1330 Kural dataset")
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        existing_result = await session.execute(select(DictionaryEntry.word, DictionaryEntry.lemma))
        existing = {r[0]: r[1] for r in existing_result.all()}
        new_entries, updated = [], 0
        for word, lemma, pos in KURAL_LEMMAS:
            if word not in existing:
                new_entries.append(DictionaryEntry(
                    lemma=lemma, word=word, part_of_speech=pos,
                    meaning=f"{pos} from Thirukural",
                    source_repository="kural-1330-complete", confidence=1.0,
                ))
                existing[word] = lemma
            elif existing[word] != lemma:
                await session.execute(update(DictionaryEntry).where(DictionaryEntry.word==word).values(lemma=lemma))
                updated += 1
        for i in range(0, len(new_entries), 100):
            session.add_all(new_entries[i:i+100])
            await session.flush()
        await session.commit()
        total = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        logger.info(f"Added {len(new_entries)} new, fixed {updated} lemmas. Total dict: {total}")
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())
