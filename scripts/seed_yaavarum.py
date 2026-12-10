import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        # Add யாவரும் → யாவர் (emphatic -உம் suffix on pronoun)
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        entries = [
            ("யாவரும்",  "யாவர்",  "pronoun"),
            ("யாவர்",    "யாவர்",  "pronoun"),
            ("யாவன்",    "யாவன்",  "pronoun"),
            ("யாவள்",    "யாவள்",  "pronoun"),
            ("யாது",     "யாது",   "pronoun"),
            ("யாண்டு",   "யாண்டு", "adverb"),
            ("யாண்டும்", "யாண்டு", "adverb"),
            # Clear wrong cache
        ]
        new = 0
        for w, l, p in entries:
            if w not in existing:
                session.add(DictionaryEntry(word=w, lemma=l, part_of_speech=p,
                    source_repository="thirukural", source_file="seed_yaavarum.py", confidence=0.97))
                existing.add(w); new += 1
        await session.commit()
        # Clear stale memory
        r = await session.execute(text("DELETE FROM transformation_memory WHERE word = 'யாவரும்'"))
        await session.commit()
        print(f"Added {new} entries, cleared {r.rowcount} memory entries")
asyncio.run(fix())
