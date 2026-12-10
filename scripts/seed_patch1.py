import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        entries = [
            # துறந்தோர் → துறவு (those who renounced)
            ("துறந்தோர்",    "துறவு",      "noun"),
            ("துறந்தவர்",    "துறவு",      "noun"),
            ("துறந்தான்",    "துறவு",      "verb"),
            ("துறந்தாள்",    "துறவு",      "verb"),
            ("துறந்தார்",    "துறவு",      "verb"),
            # அழுக்கு — dirt/envy noun, should NOT be stemmed to அழு
            ("அழுக்கு",     "அழுக்கு",    "noun"),
            ("அழுக்காறு",   "அழுக்காறு",  "noun"),
            ("அழுக்கினால்", "அழுக்கு",    "noun"),
            ("அழுக்கை",     "அழுக்கு",    "noun"),
            # More துறவு forms
            ("துறவோர்",     "துறவு",      "noun"),
            ("துறவற்கு",    "துறவு",      "noun"),
        ]
        new = 0
        for w, l, p in entries:
            if w not in existing:
                session.add(DictionaryEntry(word=w, lemma=l, part_of_speech=p,
                    source_repository="thirukural", source_file="seed_patch1.py",
                    confidence=0.97))
                existing.add(w); new += 1
        await session.commit()
        # Clear stale memory
        words = [e[0] for e in entries]
        r = await session.execute(text(f"DELETE FROM transformation_memory WHERE word IN ({','.join(repr(w) for w in words)})"))
        await session.commit()
        print(f"Added {new} entries, cleared {r.rowcount} memory records")
asyncio.run(fix())
