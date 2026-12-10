"""
Load 8,868 strong ThamizhiMorph roots into the dictionary.
These passed:
  1. Suffix inflection filter (not ending in case/tense markers)
  2. Length filter (<=8 chars)
  3. Morphological engine test (engine produces zero shorter candidates)
     — meaning the word IS already a root form, not an inflected form
License: Apache 2.0 (ThamizhiMorph by Kengatharaiyer Sarveswaran)
"""
import sys, asyncio, unicodedata
sys.path.insert(0, '/app')

STRONG_ROOTS_FILE = "/tmp/strong_roots.txt"

async def load():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text

    async with AsyncSessionFactory() as session:
        # Get existing words
        result = await session.execute(select(DictionaryEntry.word))
        existing = {r[0] for r in result}
        print(f"Existing dictionary entries: {len(existing)}")

        with open(STRONG_ROOTS_FILE, encoding="utf-8") as f:
            entries = [l.strip().split("\t") for l in f if l.strip()]

        print(f"Strong roots to process: {len(entries)}")

        new_entries = []
        skipped = 0
        for parts in entries:
            if len(parts) < 2:
                continue
            word, pos = parts[0], parts[1]
            word = unicodedata.normalize("NFC", word)
            if word in existing:
                skipped += 1
                continue
            new_entries.append(DictionaryEntry(
                word=word,
                lemma=word,      # root = its own lemma
                part_of_speech=pos,
                meaning="",
                source_repository="thamizhi-morph",
                source_file="tm_unique_nouns+verbs",
                confidence=0.85, # slightly lower than Apertium (0.98) — no gloss
                metadata_json={"license": "Apache-2.0", "source": "ThamizhiMorph"},
            ))
            existing.add(word)

        print(f"Already in DB: {skipped}")
        print(f"New entries to add: {len(new_entries)}")

        # Batch insert
        batch_size = 500
        loaded = 0
        for i in range(0, len(new_entries), batch_size):
            batch = new_entries[i:i+batch_size]
            session.add_all(batch)
            await session.commit()
            loaded += len(batch)
            if loaded % 2000 == 0:
                print(f"  Inserted {loaded}/{len(new_entries)}...")

        print(f"Loaded: {loaded}")

        r = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        total = r.scalar()
        print(f"\nTotal dictionary entries now: {total}")
        print(f"Net new entries this session: {loaded}")

asyncio.run(load())
