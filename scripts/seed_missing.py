"""Seed any missing critical dictionary entries."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # Missing from check_missing
    ("செய்ந்நன்றி", "நன்றி", "noun"),
    # Additional compound/classical words from Kural
    ("வாலறிவன்", "வாலறிவன்", "noun"),
    ("நற்றாள்", "நல்", "adjective"),
    ("வாலறிவு", "வாலறிவு", "noun"),
    ("இல்லாதான்", "இல்", "verb"),
    ("அறவாழி", "அறம்", "noun"),
    ("பிறவாழி", "பிறவி", "noun"),
    ("கோளில்", "கோள்", "noun"),
    ("குணமிலவே", "குணம்", "noun"),
    ("எண்குணத்தான்", "எண்", "number"),
    ("அடிசேராதார்", "சேர்", "verb"),
    ("நீடுவாழ்வார்", "வாழ்", "verb"),
    ("நிலர்மிசை", "நிலம்", "noun"),
    ("மாணடி", "மாண்", "adjective"),
    # More Kural 2-10 compounds
    ("பயனென்கொல்", "பயன்", "noun"),
    ("தாள்சேர்ந்தார்க்கு", "தாள்", "noun"),
    ("தனக்குவமை", "உவமை", "noun"),
    ("இலானடி", "இல்", "verb"),
    # Kural compound verbs
    ("நீந்தல்", "நீந்து", "verb"),
    ("ஏமாப்பு", "ஏமாப்பு", "noun"),
    ("விரிநீர்", "நீர்", "noun"),
    ("பேரிடும்பை", "இடும்பை", "noun"),
    # Important Kural nouns not yet covered
    ("உழாதவன்", "உழு", "verb"),
    ("கெடுப்பதூஉம்", "கெடு", "verb"),
    ("கெட்டார்க்கு", "கெடு", "verb"),
    ("நெடும்", "நெடு", "adjective"),
    ("புனல்", "புனல்", "noun"),
    ("சிறப்பொடு", "சிறப்பு", "noun"),
    # Frequently inflected forms
    ("ஊழால்", "ஊழ்", "noun"),
    ("ஊழின்", "ஊழ்", "noun"),
    ("விதியால்", "விதி", "noun"),
    ("கடமையால்", "கடமை", "noun"),
    # More verb forms  
    ("வாழ்வார்", "வாழ்", "verb"),
    ("வாழாதார்", "வாழ்", "verb"),
    ("செல்வான்", "செல்", "verb"),
    ("கொள்வது", "கொள்", "verb"),
    ("கொண்டு", "கொள்", "verb"),
    ("போவது", "போ", "verb"),
    ("வருவது", "வரு", "verb"),
    ("செய்வது", "செய்", "verb"),
    ("செய்தல்", "செய்", "verb"),
    ("செய்யாமை", "செய்", "verb"),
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
                    source_repository="thirukural",
                    source_file="seed_missing.py",
                    confidence=0.95,
                ))
                existing.add(word)
                new += 1
        
        await session.commit()
        print(f"Added {new} new entries (skipped {len(ENTRIES)-new} duplicates)")

asyncio.run(seed())
