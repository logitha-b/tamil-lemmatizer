"""Fix all chapter test failures — add missing dictionary entries and clear stale cache."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # ── Ch3 fixes ──────────────────────────────────────────────────
    ("நீத்தார்",         "நீந்து",      "verb"),   # those who have renounced (past of நீந்து)
    ("நீத்தோர்",         "நீந்து",      "verb"),
    ("நீத்தல்",          "நீந்து",      "verb"),
    # ── Ch4 fixes ──────────────────────────────────────────────────
    ("அறத்தினூஉங்கு",    "அறம்",        "noun"),   # ablative of அறம் (classical form)
    ("அறத்தினால்",       "அறம்",        "noun"),
    ("அறத்தில்",         "அறம்",        "noun"),
    ("அறத்தை",           "அறம்",        "noun"),
    ("அறத்தோடு",         "அறம்",        "noun"),
    # ── Ch9 fixes ──────────────────────────────────────────────────
    ("விருந்தோம்பி",     "ஓம்பு",       "verb"),   # adv.part of விருந்தோம்பு
    ("விருந்தோம்பல்",    "ஓம்பு",       "verb"),
    ("விருந்தோம்பான்",   "ஓம்பு",       "verb"),
    # ── Ch10 fixes ─────────────────────────────────────────────────
    ("விளைவிக்கும்",     "விளை",        "verb"),   # causative of விளை
    ("விளைவிக்க",        "விளை",        "verb"),
    ("விளைவிக்கிறான்",   "விளை",        "verb"),
    # ── Ch12 fixes ─────────────────────────────────────────────────
    ("தகுதி",            "தகுதி",       "noun"),   # fitness/qualification (NOT தகு)
    ("தகுதியுடைய",       "தகுதி",       "noun"),
    ("தகுதியான",         "தகுதி",       "noun"),
    # ── Ch13 fixes ─────────────────────────────────────────────────
    ("அடங்காமை",         "அடங்கு",      "verb"),   # inability to control (neg. verbal noun)
    ("அடங்காதோர்",       "அடங்கு",      "verb"),
    ("அடங்கல்",          "அடங்கு",      "verb"),
    ("அடங்குதல்",        "அடங்கு",      "verb"),
    # ── Ch20 fixes ─────────────────────────────────────────────────
    ("சான்றோர்க்கு",     "சான்று",      "noun"),   # dative of சான்றோர்
    ("சான்றோர்க்கும்",   "சான்று",      "noun"),
    ("சான்றோரை",         "சான்று",      "noun"),
    # ── Ch39 fixes ─────────────────────────────────────────────────
    ("படைகுடி",          "படை",         "noun"),   # compound படை+குடி
    ("கூழ்அமைச்சு",      "அமைச்சு",     "noun"),   # food+minister compound
    # ── Ch70 fixes ─────────────────────────────────────────────────
    ("தன்வலியும்",       "வலிமை",       "noun"),   # own strength + um suffix
    ("வினைவலியும்",      "வினை",        "noun"),
    ("துணைவலியும்",      "துணை",        "noun"),
    ("மாற்றான்வலியும்",  "வலிமை",       "noun"),
    # ── Ch119 fixes ────────────────────────────────────────────────
    ("காமத்துக்",        "காமம்",       "noun"),   # dative of காமம்
    ("காமத்துக்கு",      "காமம்",       "noun"),
    ("காமத்தோடு",        "காமம்",       "noun"),
    ("காமத்தினால்",      "காமம்",       "noun"),
    # More காமம் forms
    ("காமத்தில்",        "காமம்",       "noun"),
    ("காமத்தை",          "காமம்",       "noun"),
    # ── Additional general fixes ───────────────────────────────────
    # வழங்கி → வழங்கு (adv.part)
    ("வழங்கி",           "வழங்கு",      "verb"),
    ("வழங்கிய",          "வழங்கு",      "verb"),
    ("வழங்குகிறான்",     "வழங்கு",      "verb"),
    ("வழங்கினான்",       "வழங்கு",      "verb"),
    # More classical forms
    ("உய்க்கும்",        "உய்",         "verb"),
    ("உய்த்து",          "உய்",         "verb"),
    ("ஓம்பப்படும்",      "ஓம்பு",       "verb"),
    ("விழுப்பம்",        "விழுப்பம்",   "noun"),
    ("விழுப்பத்து",      "விழுப்பம்",   "noun"),
    # நோக்கு forms
    ("நோக்கினாள்",       "நோக்கு",      "verb"),
    ("நோக்கினான்",       "நோக்கு",      "verb"),
    ("நோக்கினார்",       "நோக்கு",      "verb"),
    ("நோக்கி",           "நோக்கு",      "verb"),
    ("நோக்குகிறான்",     "நோக்கு",      "verb"),
    # உயிர் compound forms
    ("உயிர்வாழ்க்கை",   "வாழ்க்கை",   "noun"),
    ("உயிருண்ணும்",      "உயிர்",       "noun"),
    # Additional verb adverbial participles
    ("தணந்தமை",          "தணவு",        "noun"),
    ("தணவாத",            "தண",          "adjective"),
    ("உணர்த்தும்",       "உணர்",        "verb"),
    ("மன்னா",            "மன்",         "verb"),   # imperative negative
    ("செல்வமும்",        "செல்வம்",     "noun"),
    ("வானகமும்",         "வானகம்",      "noun"),
    ("வையகமும்",         "வையகம்",      "noun"),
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
                    source_repository="thirukural_chapters",
                    source_file="seed_chapter_fixes.py",
                    confidence=0.97,
                ))
                existing.add(word)
                new += 1

        await session.commit()

        # Clear stale memory for all fixed words
        words_to_clear = [e[0] for e in ENTRIES]
        placeholders = ", ".join(f"'{w}'" for w in words_to_clear)
        r = await session.execute(
            text(f"DELETE FROM transformation_memory WHERE word IN ({placeholders})")
        )
        await session.commit()
        print(f"Added {new} entries, cleared {r.rowcount} stale memory records")

        r2 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Total dictionary entries: {r2.scalar()}")

asyncio.run(seed())
