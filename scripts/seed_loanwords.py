"""Add common Tamil loanwords and short words to prevent wrong fuzzy matches."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # Loanwords that should return themselves as lemma
    ("கார்",         "கார்",        "noun"),   # car (also cloud in classical)
    ("பஸ்",          "பஸ்",         "noun"),   # bus
    ("ஜன்னல்",       "சன்னல்",      "noun"),   # window (normalized form)
    ("சன்னல்",       "சன்னல்",      "noun"),   # window (standard Tamil)
    ("கம்ப்யூட்டர்", "கம்ப்யூட்டர்","noun"),   # computer
    ("டெலிவிஷன்",    "டெலிவிஷன்",  "noun"),   # television
    ("ரேடியோ",       "ரேடியோ",      "noun"),   # radio
    ("போன்",         "போன்",        "noun"),   # phone
    ("மொபைல்",       "மொபைல்",      "noun"),   # mobile
    ("லேப்டாப்",     "லேப்டாப்",    "noun"),   # laptop
    ("இன்டர்நெட்",   "இன்டர்நெட்",  "noun"),   # internet
    ("வீடியோ",       "வீடியோ",      "noun"),   # video
    # கார் also has classical meaning (rain/cloud) — add both
    ("காரில்",       "கார்",        "noun"),
    ("கார்கள்",      "கார்",        "noun"),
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
                    source_repository="loanwords", source_file="seed_loanwords.py", confidence=0.90))
                existing.add(word); new += 1
        await session.commit()
        # Clear memory for these words
        words = [e[0] for e in ENTRIES]
        phs = ",".join(f"'{w}'" for w in words)
        await session.execute(text(f"DELETE FROM transformation_memory WHERE word IN ({phs})"))
        await session.commit()
        r = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Added {new} entries. Total: {r.scalar()}")
asyncio.run(seed())
