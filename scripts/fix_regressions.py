"""Fix the 2 regression words caused by new large dictionary fuzzy matches."""
import sys, asyncio
sys.path.insert(0, '/app')

async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text

    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        
        # Regression 1: வந்தவர்கள் -> வந்தவர் (should be வரு)
        # The new dict has வந்தவர் as a root entry — fuzzy match wins
        # Fix: add வந்தவர்கள் -> வரு explicitly + clear memory
        
        # Regression 2: நகரத்திலிருந்து -> நகரத்தி (should be நகரம்)
        # The new dict has நகரத்தி as a noun root — fuzzy match wins
        # Fix: ensure நகரத்திலிருந்து -> நகரம் is in dict + clear memory

        entries = [
            ("வந்தவர்கள்",              "வரு",    "verb"),
            ("வந்தவர்",                 "வரு",    "verb"),  # fix the root entry itself
            ("நகரத்திலிருந்து",         "நகரம்",  "noun"),
            # Also fix similar pattern words
            ("சென்றவர்கள்",             "செல்",   "verb"),
            ("சென்றவர்",                "செல்",   "verb"),
            ("படித்தவர்கள்",            "படி",    "verb"),
            ("படித்தவர்",               "படி",    "verb"),
            ("பேசியவர்கள்",             "பேசு",   "verb"),
            ("பேசியவர்",                "பேசு",   "verb"),
        ]
        
        new = 0
        updated = 0
        for word, lemma, pos in entries:
            if word not in existing:
                session.add(DictionaryEntry(word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="regression_fix", source_file="fix_regressions.py",
                    confidence=0.97))
                existing.add(word)
                new += 1
            else:
                # Update existing entry if lemma is wrong
                r = await session.execute(
                    text(f"UPDATE dictionary SET lemma='{lemma}', confidence=0.97 WHERE word='{word}' AND lemma != '{lemma}'")
                )
                if r.rowcount:
                    updated += r.rowcount

        await session.commit()
        
        # Clear stale memory for these words
        words = [e[0] for e in entries]
        for w in words:
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word = '{w}'"))
        await session.commit()
        
        print(f"Added {new} entries, updated {updated} entries")
        
        # Verify
        for word, expected, _ in entries[:4]:
            r = await session.execute(text(f"SELECT word, lemma FROM dictionary WHERE word='{word}'"))
            row = r.fetchone()
            status = "OK" if row and row[1] == expected else "MISSING"
            print(f"  {status}: {word} -> {row[1] if row else 'NOT FOUND'} (expected {expected})")

asyncio.run(fix())
