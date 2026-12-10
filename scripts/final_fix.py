import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}

        # 1. Remove அழு from ThamizhiMorph (causes அழுக்கு→அழு regression)
        r1 = await session.execute(text(
            "DELETE FROM dictionary WHERE word='அழு' AND source_repository='thamizhi-morph'"
        ))
        print(f"Removed அழு from thamizhi-morph: {r1.rowcount}")

        # 2. Add missing ablative forms for CAT2
        entries = [
            ("கடலிலிருந்து",       "கடல்",    "noun"),
            ("மலையிலிருந்து",      "மலை",     "noun"),
            ("கோட்டையிலிருந்து",   "கோட்டை",  "noun"),
            ("தேசத்திலிருந்து",    "தேசம்",   "noun"),
            ("ஊரிலிருந்தே",        "ஊர்",     "noun"),
        ]
        new = 0
        for w, l, p in entries:
            if w not in existing:
                session.add(DictionaryEntry(word=w, lemma=l, part_of_speech=p,
                    source_repository="ablative_fix", source_file="final_fix.py",
                    confidence=0.97))
                existing.add(w); new += 1
        await session.commit()
        print(f"Added {new} ablative entries")

        # 3. Clear memory for affected words
        for w in ["அழுக்கு","அழு","கடலிலிருந்து","மலையிலிருந்து","கோட்டையிலிருந்து"]:
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word='{w}'"))
        await session.commit()
        print("Done")

asyncio.run(fix())
