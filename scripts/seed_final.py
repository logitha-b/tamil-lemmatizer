import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        entries = [
            # சான்றோர்க்குக் = சான்றோர் + க்கு + க் (enclitic)
            ("சான்றோர்க்குக்",  "சான்று",  "noun"),
            ("சான்றோர்க்கும்",  "சான்று",  "noun"),
            ("சான்றோர்க்கே",    "சான்று",  "noun"),
            # More enclitic forms
            ("மக்கட்கே",        "மக்கள்",  "noun"),
            ("அறிஞர்க்கு",      "அறிஞர்",  "noun"),
            ("துறவோர்க்கு",     "துறவு",   "noun"),
            ("நல்லோர்க்கு",     "நல்ல",    "adjective"),
        ]
        new = 0
        for w, l, p in entries:
            if w not in existing:
                session.add(DictionaryEntry(word=w, lemma=l, part_of_speech=p,
                    source_repository="thirukural", source_file="seed_final.py", confidence=0.97))
                existing.add(w); new += 1
        await session.commit()
        r = await session.execute(text("DELETE FROM transformation_memory WHERE word IN ('சான்றோர்க்குக்','சான்றோர்க்கு')"))
        await session.commit()
        print(f"Added {new} entries, cleared {r.rowcount} memory")
asyncio.run(fix())
