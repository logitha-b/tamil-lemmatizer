"""Seed Kural 392 and all எ-/அ-/மெய்ப்- compound words."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # ── Kural 392: எப்பொருள் எத்தன்மைத் தாயினும் அப்பொருள்
    #               மெய்ப்பொருள் காண்பது அறிவு ──────────────────
    ("எப்பொருள்",      "பொருள்",    "noun"),    # எ + பொருள்
    ("எத்தன்மைத்",    "தன்மை",     "noun"),    # எ + தன்மை (த் = sandhi)
    ("எத்தன்மை",      "தன்மை",     "noun"),
    ("தாயினும்",       "ஆகு",       "verb"),    # ஆகு + இனும் (even if it is)
    ("அப்பொருள்",      "பொருள்",    "noun"),    # அ + பொருள்
    ("மெய்ப்பொருள்",   "பொருள்",    "noun"),    # மெய் + பொருள்
    ("காண்பது",        "காண்",      "verb"),    # காண் + பது (verbal noun)
    ("அறிவு",          "அறிவு",     "noun"),

    # ── More எ- interrogative compounds ──────────────────────────
    ("எந்நலம்",        "நலம்",      "noun"),
    ("எக்கால்",        "கால்",      "noun"),
    ("எவ்வியல்பு",     "இயல்பு",    "noun"),
    ("எவ்வுலகம்",      "உலகம்",     "noun"),
    ("எவ்வழி",         "வழி",       "noun"),
    ("எவர்க்கும்",     "எவர்",      "pronoun"),
    ("எவ்வெவர்",       "எவர்",      "pronoun"),

    # ── More அ- demonstrative compounds ──────────────────────────
    ("அத்தன்மை",       "தன்மை",     "noun"),
    ("அந்நிலை",        "நிலை",      "noun"),
    ("அந்நலம்",        "நலம்",      "noun"),
    ("அக்கால்",        "கால்",      "noun"),
    ("அவ்வழி",         "வழி",       "noun"),
    ("அவ்வியல்பு",     "இயல்பு",    "noun"),
    ("அக்குணம்",       "குணம்",     "noun"),
    ("அந்நூல்",        "நூல்",      "noun"),

    # ── மெய்- compounds ───────────────────────────────────────────
    ("மெய்ப்பொருள்",   "பொருள்",    "noun"),
    ("மெய்யுணர்தல்",   "உணர்",      "verb"),
    ("மெய்யுணர்வு",    "உணர்வு",    "noun"),
    ("மெய்ம்மை",       "மெய்",      "noun"),

    # ── தன்மை (nature/quality) forms ─────────────────────────────
    ("தன்மை",          "தன்மை",     "noun"),
    ("தன்மைத்",        "தன்மை",     "noun"),   # sandhi form
    ("தன்மையை",        "தன்மை",     "noun"),
    ("தன்மையால்",      "தன்மை",     "noun"),
    ("தன்மையினால்",    "தன்மை",     "noun"),

    # ── காண் (see/understand) forms ──────────────────────────────
    ("காண்",           "காண்",      "verb"),
    ("காண்பது",        "காண்",      "verb"),
    ("காண்பதுவே",      "காண்",      "verb"),
    ("கண்டான்",        "காண்",      "verb"),
    ("கண்டாள்",        "காண்",      "verb"),
    ("கண்டார்",        "காண்",      "verb"),
    ("காணும்",         "காண்",      "verb"),
    ("காண்கிறான்",     "காண்",      "verb"),
    ("காணாதோர்",       "காண்",      "verb"),

    # ── ஆகு (be/become) classical forms ─────────────────────────
    ("தாயினும்",       "ஆகு",       "verb"),   # KEY: even if it is
    ("ஆயினும்",        "ஆகு",       "verb"),   # even though it is
    ("ஆயினேனும்",      "ஆகு",       "verb"),
    ("ஆகிலும்",        "ஆகு",       "verb"),
    ("ஆனாலும்",        "ஆகு",       "verb"),
    ("ஆம்",            "ஆகு",       "verb"),
    ("ஆவது",           "ஆகு",       "verb"),
    ("ஆயது",           "ஆகு",       "verb"),

    # ── பொருள் (meaning/thing) forms ─────────────────────────────
    ("பொருள்",         "பொருள்",    "noun"),
    ("பொருளை",         "பொருள்",    "noun"),
    ("பொருளால்",       "பொருள்",    "noun"),
    ("பொருளின்",       "பொருள்",    "noun"),
    ("பொருட்கு",       "பொருள்",    "noun"),

    # ── More compound verb forms in Kural ─────────────────────────
    ("சொல்லாற்றல்",    "சொல்",      "noun"),
    ("நற்பொருள்",      "பொருள்",    "noun"),
    ("தீவினை",         "வினை",      "noun"),
    ("நல்வினை",        "வினை",      "noun"),
    ("பெரும்பொருள்",   "பொருள்",    "noun"),
    ("சிறுமை",         "சிறுமை",    "noun"),
    ("பெருமை",         "பெருமை",    "noun"),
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
                session.add(DictionaryEntry(
                    word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="thirukural_392",
                    source_file="seed_kural392.py",
                    confidence=0.97,
                    meaning=f"Kural 392: {word} → {lemma}",
                ))
                existing.add(word)
                new += 1

        await session.commit()

        # Clear any stale memory for these words
        words = [e[0] for e in ENTRIES]
        placeholders = ", ".join(f"'{w}'" for w in words)
        r = await session.execute(
            text(f"DELETE FROM transformation_memory WHERE word IN ({placeholders})")
        )
        await session.commit()
        print(f"Added {new} entries, cleared {r.rowcount} stale memory records")

        r2 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Total dictionary entries: {r2.scalar()}")

asyncio.run(seed())
