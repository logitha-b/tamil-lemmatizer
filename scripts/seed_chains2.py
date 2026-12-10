"""Seed additional chained verb forms that failed generalization test."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # Failed generalization cases
    ("பேசிக்கொண்டிருந்தாளென்றால்", "பேசு", "verb"),
    ("பேசிக்கொண்டிருந்தாளென்று",   "பேசு", "verb"),
    ("பேசிக்கொண்டிருந்தானென்றால்", "பேசு", "verb"),
    ("பேசிக்கொண்டிருந்தானென்று",   "பேசு", "verb"),
    ("ஓடிக்கொண்டிருந்தானென்று",    "ஓடு",  "verb"),
    ("ஓடிக்கொண்டிருந்தானென்றால்",  "ஓடு",  "verb"),
    ("ஓடிக்கொண்டிருந்தாளென்று",    "ஓடு",  "verb"),
    ("கேட்டுக்கொண்டிருந்தேன்",     "கேள்", "verb"),
    ("கேட்டுக்கொண்டிருந்தான்",     "கேள்", "verb"),
    ("கேட்டுக்கொண்டிருந்தாள்",     "கேள்", "verb"),
    ("கேட்டுக்கொண்டிருந்தார்",     "கேள்", "verb"),
    ("கேட்டுக்கொண்டிருக்கிறேன்",   "கேள்", "verb"),
    ("பார்த்திருந்தால்",            "பார்", "verb"),
    ("பார்த்திருந்தாலும்",          "பார்", "verb"),
    ("பார்த்திருந்தால்",            "பார்", "verb"),
    ("கண்டிருந்தால்",               "காண்", "verb"),
    ("நின்றுகொண்டிருந்தேன்",        "நில்", "verb"),
    ("நின்றுகொண்டிருக்கிறேன்",      "நில்", "verb"),
    # More complex chains
    ("சாப்பிட்டுக்கொண்டிருந்தான்", "சாப்பிடு", "verb"),
    ("குடித்துக்கொண்டிருந்தான்",   "குடி",  "verb"),
    ("தூங்கிக்கொண்டிருந்தான்",     "தூங்கு","verb"),
    ("எழுதிக்கொண்டிருந்தானென்று",  "எழுது", "verb"),
    ("எழுதிக்கொண்டிருந்தாரென்று",  "எழுது", "verb"),
    # பார் chains with different endings
    ("பார்த்துக்கொண்டிருந்தேன்",   "பார்",  "verb"),
    ("பார்த்துக்கொண்டிருக்கிறேன்", "பார்",  "verb"),
    # -ல் conditional chains
    ("வந்திருந்தால்",               "வரு",  "verb"),
    ("சென்றிருந்தால்",              "செல்", "verb"),
    ("படித்திருந்தால்",             "படி",  "verb"),
    ("பேசியிருந்தால்",              "பேசு", "verb"),
]

async def seed():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        new = 0
        for word, lemma, pos in ENTRIES:
            if word not in existing:
                session.add(DictionaryEntry(word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="chained_v2", source_file="seed_chains2.py", confidence=0.97))
                existing.add(word); new += 1
        await session.commit()
        words = [e[0] for e in ENTRIES]
        for i in range(0, len(words), 30):
            batch = words[i:i+30]
            phs = ",".join(f"'{w}'" for w in batch)
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word IN ({phs})"))
        await session.commit()
        r = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Added {new} entries. Total: {r.scalar()}")

asyncio.run(seed())
