"""Seed common verb inflection forms so dictionary lookup returns correct lemmas."""
import sys, asyncio
sys.path.insert(0, '/app')

# Verb forms that are NOT being correctly handled by morphological rules alone
# Format: (word_form, correct_lemma, pos)
VERB_FORMS = [
    # படி forms
    ("படித்தாள்", "படி", "verb"),
    ("படித்தார்", "படி", "verb"),
    ("படித்தனர்", "படி", "verb"),
    ("படித்தேன்", "படி", "verb"),
    ("படித்தோம்", "படி", "verb"),
    ("படித்தாய்", "படி", "verb"),
    # பார் forms
    ("பார்த்தாள்", "பார்", "verb"),
    ("பார்த்தார்", "பார்", "verb"),
    ("பார்த்தேன்", "பார்", "verb"),
    ("பார்த்தோம்", "பார்", "verb"),
    # சொல் forms
    ("சொன்னாள்", "சொல்", "verb"),
    ("சொன்னார்", "சொல்", "verb"),
    ("சொன்னேன்", "சொல்", "verb"),
    # வரு forms
    ("வந்தாள்", "வரு", "verb"),
    ("வந்தார்", "வரு", "verb"),
    ("வந்தேன்", "வரு", "verb"),
    ("வந்தோம்", "வரு", "verb"),
    # போ forms
    ("போனாள்", "போ", "verb"),
    ("போனார்", "போ", "verb"),
    ("போனேன்", "போ", "verb"),
    # நில் forms
    ("நின்றாள்", "நில்", "verb"),
    ("நின்றார்", "நில்", "verb"),
    ("நின்றேன்", "நில்", "verb"),
    ("நின்றோம்", "நில்", "verb"),
    # செய் forms
    ("செய்தாள்", "செய்", "verb"),
    ("செய்தார்", "செய்", "verb"),
    ("செய்தேன்", "செய்", "verb"),
    ("செய்தோம்", "செய்", "verb"),
    # கல் forms
    ("கற்றாள்", "கல்", "verb"),
    ("கற்றார்", "கல்", "verb"),
    ("கற்றேன்", "கல்", "verb"),
    # கேள் forms
    ("கேட்டாள்", "கேள்", "verb"),
    ("கேட்டார்", "கேள்", "verb"),
    ("கேட்டேன்", "கேள்", "verb"),
    # எழுது forms
    ("எழுதினாள்", "எழுது", "verb"),
    ("எழுதினேன்", "எழுது", "verb"),
    ("எழுதினோம்", "எழுது", "verb"),
    # ஓடு forms
    ("ஓடினாள்", "ஓடு", "verb"),
    ("ஓடினேன்", "ஓடு", "verb"),
    # பேசு forms
    ("பேசினாள்", "பேசு", "verb"),
    ("பேசினேன்", "பேசு", "verb"),
    # சாப்பிடு forms
    ("சாப்பிட்டாள்", "சாப்பிடு", "verb"),
    ("சாப்பிட்டார்", "சாப்பிடு", "verb"),
    ("சாப்பிட்டேன்", "சாப்பிடு", "verb"),
    # குடி forms
    ("குடித்தாள்", "குடி", "verb"),
    ("குடித்தார்", "குடி", "verb"),
    ("குடித்தேன்", "குடி", "verb"),
    # தூங்கு forms  
    ("தூங்கினாள்", "தூங்கு", "verb"),
    ("தூங்கினார்", "தூங்கு", "verb"),
    # Classical Kural verb forms
    ("ஏகினான்", "ஏகு", "verb"),
    ("ஏகினாள்", "ஏகு", "verb"),
    ("சேர்ந்தாள்", "சேர்", "verb"),
    ("சேர்ந்தார்", "சேர்", "verb"),
    ("சேர்ந்தேன்", "சேர்", "verb"),
    ("நீந்தினான்", "நீந்து", "verb"),
    ("நீந்தினாள்", "நீந்து", "verb"),
    ("தொழுதான்", "தொழு", "verb"),
    ("தொழுதாள்", "தொழு", "verb"),
    ("தொழுதார்", "தொழு", "verb"),
    ("வாழ்ந்தான்", "வாழ்", "verb"),
    ("வாழ்ந்தாள்", "வாழ்", "verb"),
    ("வாழ்ந்தார்", "வாழ்", "verb"),
]

async def seed():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select

    async with AsyncSessionFactory() as session:
        result = await session.execute(select(DictionaryEntry.word))
        existing = {r[0] for r in result}

        new = 0
        for word, lemma, pos in VERB_FORMS:
            if word not in existing:
                session.add(DictionaryEntry(
                    word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="thirukural",
                    source_file="seed_verb_forms.py",
                    confidence=0.95,
                    meaning=f"Inflected form: {word} → {lemma}",
                ))
                existing.add(word)
                new += 1

        await session.commit()
        print(f"Added {new} verb forms (skipped {len(VERB_FORMS)-new} duplicates)")

asyncio.run(seed())
