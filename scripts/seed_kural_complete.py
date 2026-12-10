"""
Seed the database with the complete Thirukural word-lemma dataset.
Merges with existing entries — skips duplicates.
"""
import sys, asyncio, os
sys.path.insert(0, '/app')
sys.path.insert(0, '/app/data')

async def seed():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select
    from kural_complete_1330 import KURAL_LEMMAS

    print(f"Loading {len(KURAL_LEMMAS)} entries from kural_complete_1330...")

    async with AsyncSessionFactory() as session:
        # Get existing words to avoid duplicates
        result = await session.execute(select(DictionaryEntry.word))
        existing_words = {r[0] for r in result}
        print(f"Existing dictionary words: {len(existing_words)}")

        new_entries = []
        skipped = 0
        for word, lemma, pos in KURAL_LEMMAS:
            if word in existing_words:
                skipped += 1
                continue
            entry = DictionaryEntry(
                word=word,
                lemma=lemma,
                part_of_speech=pos,
                source_repository="thirukural",
                source_file="kural_complete_1330.py",
                confidence=0.95,
                meaning=f"Thirukural: {word} → {lemma}",
            )
            new_entries.append(entry)
            existing_words.add(word)

        print(f"New entries to add: {len(new_entries)}, skipped: {skipped}")

        # Batch insert
        batch_size = 100
        total_added = 0
        for i in range(0, len(new_entries), batch_size):
            batch = new_entries[i:i+batch_size]
            session.add_all(batch)
            await session.commit()
            total_added += len(batch)
            print(f"  Inserted {total_added}/{len(new_entries)}...")

        print(f"\nDone! Added {total_added} new entries.")

        # Final count
        from sqlalchemy import func, text
        result = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        total = result.scalar()
        print(f"Total dictionary entries now: {total}")

asyncio.run(seed())
