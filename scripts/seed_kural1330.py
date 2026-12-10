"""Seed all Kural 1330 words + comprehensive Tamil verb/noun forms."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # ── Kural 1330: ஊடுதல் காமத்திற்கு இன்பம்; அதற்கின்பம் கூடி முயங்கப் பெறின் ──
    # All words from Kural 1330
    ("ஊடுதல்",        "ஊடு",      "verb"),    # quarrel/sulk (verbal noun)
    ("காமத்திற்கு",   "காமம்",    "noun"),    # dative of காமம்
    ("இன்பம்",         "இன்பம்",   "noun"),    # joy/pleasure
    ("அதற்கின்பம்",   "இன்பம்",   "noun"),    # compound: அது + இன்பம்
    ("கூடி",           "கூடு",     "verb"),    # adv.part of கூடு (unite)
    ("முயங்கப்",       "முயங்கு",  "verb"),    # infinitive connector of முயங்கு (embrace)
    ("பெறின்",         "பெறு",     "verb"),    # conditional of பெறு (to receive/get)

    # ── காமம் (love/desire) inflections ──
    ("காமம்",          "காமம்",    "noun"),
    ("காமத்தில்",      "காமம்",    "noun"),
    ("காமத்தை",        "காமம்",    "noun"),
    ("காமத்தால்",      "காமம்",    "noun"),
    ("காமத்தினால்",    "காமம்",    "noun"),
    ("காமத்திற்கு",    "காமம்",    "noun"),

    # ── ஊடு (sulk/quarrel) forms ──
    ("ஊடு",            "ஊடு",      "verb"),
    ("ஊடுதல்",         "ஊடு",      "verb"),
    ("ஊடல்",           "ஊடு",      "verb"),
    ("ஊடினான்",        "ஊடு",      "verb"),
    ("ஊடினாள்",        "ஊடு",      "verb"),
    ("ஊடுகிறான்",      "ஊடு",      "verb"),
    ("ஊடி",            "ஊடு",      "verb"),

    # ── கூடு (unite/meet) forms ──
    ("கூடு",           "கூடு",     "verb"),
    ("கூடி",           "கூடு",     "verb"),    # adv.part
    ("கூடினான்",       "கூடு",     "verb"),
    ("கூடினாள்",       "கூடு",     "verb"),
    ("கூடினார்",       "கூடு",     "verb"),
    ("கூடுகிறான்",     "கூடு",     "verb"),
    ("கூடுகிறாள்",     "கூடு",     "verb"),
    ("கூடுவான்",       "கூடு",     "verb"),
    ("கூடல்",          "கூடு",     "verb"),
    ("கூட",            "கூடு",     "verb"),    # infinitive form

    # ── முயங்கு (embrace) forms ──
    ("முயங்கு",        "முயங்கு",  "verb"),
    ("முயங்கி",        "முயங்கு",  "verb"),    # adv.part
    ("முயங்கப்",       "முயங்கு",  "verb"),    # inf.connector
    ("முயங்கினான்",    "முயங்கு",  "verb"),
    ("முயங்கினாள்",    "முயங்கு",  "verb"),
    ("முயங்குகிறான்",  "முயங்கு",  "verb"),
    ("முயங்கல்",       "முயங்கு",  "verb"),

    # ── பெறு (receive/get) forms ──
    ("பெறு",           "பெறு",     "verb"),
    ("பெறின்",         "பெறு",     "verb"),    # conditional
    ("பெற்றான்",       "பெறு",     "verb"),
    ("பெற்றாள்",       "பெறு",     "verb"),
    ("பெற்றார்",       "பெறு",     "verb"),
    ("பெறுகிறான்",     "பெறு",     "verb"),
    ("பெறுவான்",       "பெறு",     "verb"),
    ("பெற்றல்",        "பெறு",     "verb"),
    ("பெறல்",          "பெறு",     "verb"),

    # ── More Kural love-chapter vocabulary ──
    ("காதல்",          "காதல்",    "noun"),
    ("காதலன்",         "காதலன்",   "noun"),
    ("காதலி",          "காதலி",    "noun"),
    ("காதலால்",        "காதல்",    "noun"),
    ("நெஞ்சு",         "நெஞ்சு",   "noun"),
    ("நெஞ்சினை",       "நெஞ்சு",   "noun"),
    ("நெஞ்சில்",       "நெஞ்சு",   "noun"),
    ("உள்ளம்",         "உள்ளம்",   "noun"),
    ("உள்ளத்தில்",     "உள்ளம்",   "noun"),
    ("ஊடல்",           "ஊடல்",     "noun"),
    ("ஊடலில்",         "ஊடல்",     "noun"),
    ("புணர்ச்சி",      "புணர்ச்சி","noun"),
    ("தழுவல்",         "தழுவு",    "verb"),
    ("தழுவி",          "தழுவு",    "verb"),
    ("தழுவினான்",      "தழுவு",    "verb"),
    ("அணைத்தல்",       "அணை",      "verb"),
    ("அணைத்தான்",      "அணை",      "verb"),
    ("பிணக்கு",        "பிணக்கு",  "noun"),
    ("ஊடுதல்",         "ஊடு",      "verb"),

    # ── இன்பம் (pleasure/joy) forms ──
    ("இன்பத்தில்",     "இன்பம்",   "noun"),
    ("இன்பத்தை",       "இன்பம்",   "noun"),
    ("இன்பத்தால்",     "இன்பம்",   "noun"),
    ("இன்பமான",        "இன்பம்",   "noun"),

    # ── Classical Kural adverbial participles (-இ forms → verb root) ──
    ("கொண்டு",         "கொள்",     "verb"),   # already exists but ensure
    ("வந்து",          "வரு",      "verb"),
    ("சென்று",         "செல்",     "verb"),
    ("நின்று",         "நில்",     "verb"),
    ("கண்டு",          "காண்",     "verb"),
    ("உண்டு",          "உண்",      "verb"),
    ("பெற்று",         "பெறு",     "verb"),
    ("செய்து",         "செய்",     "verb"),
    ("கொடுத்து",       "கொடு",     "verb"),
    ("எடுத்து",        "எடு",      "verb"),
    ("வைத்து",         "வை",       "verb"),
    ("சொல்லி",         "சொல்",     "verb"),
    ("கேட்டு",         "கேள்",     "verb"),
    ("பார்த்து",       "பார்",     "verb"),
    ("வருடி",          "வருடு",    "verb"),
    ("விட்டு",         "விடு",     "verb"),
    ("எழுந்து",        "எழு",      "verb"),

    # ── Kural 1330 context: love/union words ──
    ("முயக்கம்",       "முயக்கம்", "noun"),   # embrace (noun)
    ("முயக்கத்தில்",   "முயக்கம்", "noun"),
    ("தழுவுதல்",       "தழுவு",    "verb"),
    ("கூட்டம்",        "கூட்டம்",  "noun"),
    ("சேர்க்கை",       "சேர்",     "verb"),
    ("அணைப்பு",        "அணை",      "verb"),
]

async def seed():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select

    async with AsyncSessionFactory() as session:
        result = await session.execute(select(DictionaryEntry.word))
        existing = {r[0] for r in result}

        new = 0
        for word, lemma, pos in ENTRIES:
            if word not in existing:
                session.add(DictionaryEntry(
                    word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="thirukural_1330",
                    source_file="seed_kural1330.py",
                    confidence=0.97,
                    meaning=f"Kural 1330: {word} → {lemma}",
                ))
                existing.add(word)
                new += 1

        await session.commit()
        print(f"Added {new} entries (skipped {len(ENTRIES)-new} existing)")

        from sqlalchemy import text
        result = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Total dictionary entries: {result.scalar()}")

asyncio.run(seed())
