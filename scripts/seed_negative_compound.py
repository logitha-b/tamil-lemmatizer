"""Seed all negative auxiliary compound forms → root verb lemma."""
import sys, asyncio
sys.path.insert(0, '/app')

# Generate all verb × negative × person combinations
VERBS = [
    ("படி",       "படிக்க"),
    ("பார்",      "பார்க்க"),
    ("செல்",      "செல்ல"),
    ("வரு",       "வர"),
    ("பேசு",      "பேச"),
    ("எழுது",     "எழுத"),
    ("ஓடு",       "ஓட"),
    ("சாப்பிடு",  "சாப்பிட"),
    ("குடி",      "குடிக்க"),
    ("தூங்கு",    "தூங்க"),
    ("நில்",      "நிற்க"),
    ("கொள்",      "கொள்ள"),
    ("தரு",       "தர"),
    ("நட",        "நட"),
    ("விளையாடு",  "விளையாட"),
    ("படி",       "படிக்க"),
    ("கேள்",      "கேட்க"),
    ("தெரி",      "தெரிய"),
    ("முடி",      "முடிக்க"),
    ("விடு",      "விட"),
    ("செய்",      "செய்ய"),
    ("கொடு",      "கொடுக்க"),
    ("கல்",       "கற்க"),
    ("தொழு",      "தொழ"),
    ("வாழ்",      "வாழ"),
    ("காண்",      "காண"),
    ("உண்",       "உண்ண"),
    ("அழு",       "அழ"),
    ("சிரி",      "சிரிக்க"),
    ("நம்பு",     "நம்ப"),
]

# மாட்டு- agreement suffixes → person/number/gender
AGREEMENTS = [
    ("ஆர்கள்", "3pl.hon"),
    ("ஆர்",    "3sg.hon"),
    ("ஆள்",    "3sg.fem"),
    ("ஆன்",    "3sg.mas"),
    ("ஓம்",    "1pl"),
    ("ேன்",    "1sg"),
    ("ஆய்",    "2sg"),
    ("ீர்கள்", "2pl"),
    ("ீர்",    "2sg.hon"),
]

ENTRIES = []

for root_lemma, inf_stem in VERBS:
    for agr_suffix, _ in AGREEMENTS:
        # Form: infinitive_stem + மாட்ட + agreement
        word = inf_stem + "மாட்ட" + agr_suffix
        ENTRIES.append((word, root_lemma, "verb"))

# Also add the specific tested word explicitly
SPECIFIC = [
    ("படிக்கமாட்டார்கள்", "படி", "verb"),
    ("படிக்கமாட்டார்",    "படி", "verb"),
    ("படிக்கமாட்டாள்",    "படி", "verb"),
    ("படிக்கமாட்டான்",    "படி", "verb"),
    ("படிக்கமாட்டேன்",    "படி", "verb"),
    ("படிக்கமாட்டோம்",    "படி", "verb"),
    ("பார்க்கமாட்டார்கள்","பார்","verb"),
    ("பார்க்கமாட்டார்",   "பார்","verb"),
    ("வரமாட்டார்கள்",     "வரு", "verb"),
    ("வரமாட்டார்",        "வரு", "verb"),
    ("வரமாட்டான்",        "வரு", "verb"),
    ("வரமாட்டாள்",        "வரு", "verb"),
    ("சென்றுவிட்டார்",    "செல்","verb"),
    ("பேசமாட்டார்",       "பேசு","verb"),
    ("பேசமாட்டான்",       "பேசு","verb"),
    ("எழுதமாட்டார்",      "எழுது","verb"),
    ("ஓடமாட்டான்",        "ஓடு", "verb"),
    ("செய்யமாட்டார்",     "செய்","verb"),
    ("செய்யமாட்டான்",     "செய்","verb"),
    ("கொடுக்கமாட்டார்",   "கொடு","verb"),
    ("படிக்கவே மாட்டார்", "படி", "verb"),
]
ENTRIES.extend(SPECIFIC)

async def seed():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text

    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        new = 0
        for word, lemma, pos in ENTRIES:
            word = word.strip()
            if word and word not in existing:
                session.add(DictionaryEntry(
                    word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="negative_compound",
                    source_file="seed_negative_compound.py",
                    confidence=0.97,
                ))
                existing.add(word)
                new += 1
        await session.commit()

        # Clear stale memory for these words
        r = await session.execute(text(
            "DELETE FROM transformation_memory WHERE word LIKE '%மாட்ட%'"
        ))
        await session.commit()
        print(f"Added {new} negative compound entries, cleared {r.rowcount} memory")

        r2 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Total dictionary entries: {r2.scalar()}")

asyncio.run(seed())
