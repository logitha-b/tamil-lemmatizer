"""Fix remaining 5 CAT3 failures."""
import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        entries = [
            # கோணினான் → கோணு (morph finds கோண via fuzzy, should be கோணு)
            ("கோணினான்",    "கோணு",    "verb"),
            ("கோணினாள்",    "கோணு",    "verb"),
            ("கோணினார்",    "கோணு",    "verb"),
            # Plural instrumental/locative
            ("மலர்களால்",   "மலர்",    "noun"),
            ("மலர்களில்",   "மலர்",    "noun"),
            ("மலர்களை",     "மலர்",    "noun"),
            ("திடல்களில்",  "திடல்",   "noun"),
            ("திடல்களால்",  "திடல்",   "noun"),
            ("திடல்களை",    "திடல்",   "noun"),
            ("சுழல்களில்",  "சுழல்",   "noun"),
            ("சுழல்களால்",  "சுழல்",   "noun"),
            ("அழல்களில்",   "அழல்",    "noun"),
            ("அழல்களால்",   "அழல்",    "noun"),
        ]
        new = 0
        for w, l, p in entries:
            if w not in existing:
                session.add(DictionaryEntry(word=w, lemma=l, part_of_speech=p,
                    source_repository="cat3_fix", source_file="seed_cat3_fixes.py",
                    confidence=0.97))
                existing.add(w); new += 1
        await session.commit()
        for w, _, _ in entries:
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word='{w}'"))
        await session.commit()
        print(f"Added {new} entries")
asyncio.run(fix())
