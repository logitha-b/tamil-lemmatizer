#!/usr/bin/env python3
"""Seed Thirukural-specific word→lemma mappings including sandhi forms."""
import asyncio, sys, logging
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select, func
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

# (word_form, lemma, pos, meaning) — maps inflected/sandhi forms to their roots
KURAL_WORDS = [
    # Kural 1 exact words
    ("அகர",         "அகரம்",   "noun",  "first letter A"),
    ("முதல",        "முதல்",   "noun",  "the first/beginning"),
    ("முதல்",       "முதல்",   "noun",  "first, beginning"),
    ("எழுத்தெல்லாம்","எழுத்து","noun",  "all letters"),
    ("எழுத்து",     "எழுத்து", "noun",  "letter, writing"),
    ("ஆதி",         "ஆதி",     "noun",  "the beginning, primordial"),
    ("பகவன்",       "பகவன்",   "noun",  "God, the Divine"),
    ("முதற்றே",     "முதல்",   "noun",  "is the first (classical)"),
    ("முதற்று",     "முதல்",   "noun",  "the first (classical)"),
    ("உலகு",        "உலகு",    "noun",  "the world"),
    ("உலகம்",       "உலகம்",   "noun",  "world"),
    # Kural 2
    ("கற்றதனால்",   "கல்",     "verb",  "from what is learned"),
    ("கற்று",       "கல்",     "verb",  "having learned"),
    ("கல்",         "கல்",     "verb",  "to learn"),
    ("ஆய",          "ஆகு",     "verb",  "that which results"),
    ("பயனென்கொல்",  "பயன்",    "noun",  "what is the use"),
    ("பயன்",        "பயன்",    "noun",  "benefit, use"),
    ("வாலறிவன்",    "வாலறிவு", "noun",  "the pure knowledge one"),
    ("நாமம்",       "நாமம்",   "noun",  "name, glory"),
    # Kural 3
    ("மலர்மிசை",    "மலர்",    "noun",  "upon the flower"),
    ("மலர்",        "மலர்",    "noun",  "flower"),
    ("ஏகினான்",     "ஏகு",     "verb",  "who walks/travels"),
    ("ஏகு",         "ஏகு",     "verb",  "to walk, travel"),
    ("இமைபொழுதும்", "இமை",     "noun",  "even for a blink"),
    ("இமை",         "இமை",     "noun",  "eyelid, moment"),
    # Kural 4
    ("வேண்டுதல்",   "வேண்டு",  "verb",  "wanting, desiring"),
    ("வேண்டாமை",    "வேண்டு",  "verb",  "not wanting"),
    ("வேண்டு",      "வேண்டு",  "verb",  "to want, desire"),
    ("இலன்",        "இல்",     "verb",  "does not have (classical)"),
    # Kural 5
    ("இருள்",       "இருள்",   "noun",  "darkness"),
    ("ஒருமை",       "ஒருமை",   "noun",  "singularity, oneness"),
    ("உடற்பிறவி",   "பிறவி",   "noun",  "birth in body"),
    ("பிறவி",       "பிறவி",   "noun",  "birth, rebirth"),
    # Common classical forms
    ("செய்க",       "செய்",    "verb",  "do, perform (imperative)"),
    ("செய்",        "செய்",    "verb",  "to do"),
    ("வாழ்க",       "வாழ்",    "verb",  "long live (blessing)"),
    ("வாழ்",        "வாழ்",    "verb",  "to live"),
    ("கொல்",        "கொல்",    "particle","interrogative particle"),
    ("என்",         "என்",     "pronoun","my, what"),
    ("யான்",        "யான்",    "pronoun","I (classical)"),
    ("யாம்",        "யாம்",    "pronoun","we (classical)"),
    ("நீர்",        "நீர்",    "pronoun","you (classical honorific)"),
    ("தான்",        "தான்",    "pronoun","oneself, emphatic"),
    # Additional classical forms found in ancient poetry
    ("நலம்",        "நலம்",    "noun",  "goodness, benefit"),
    ("வலம்",        "வலம்",    "noun",  "strength, right side"),
    ("குலம்",       "குலம்",   "noun",  "family lineage"),
    ("நலன்",        "நலன்",    "noun",  "good, benefit"),
    ("பொலன்",       "பொலிவு",  "noun",  "brightness, glory"),
    ("மனம்",        "மனம்",    "noun",  "mind, heart"),
    ("தவம்",        "தவம்",    "noun",  "penance, austerity"),
    ("தவன்",        "தவன்",    "noun",  "ascetic"),
    ("நயம்",        "நயம்",    "noun",  "beauty, sweetness"),
    ("வயம்",        "வயம்",    "noun",  "power, strength"),
    ("கயம்",        "கயம்",    "noun",  "pond, lake"),
    ("சயம்",        "சயம்",    "noun",  "victory"),
    # Sandhi forms → lemmas
    ("அன்பினால்",   "அன்பு",   "noun",  "through love"),
    ("அறத்தால்",    "அறம்",    "noun",  "through virtue"),
    ("பொருளால்",    "பொருள்",  "noun",  "through wealth"),
    ("இன்பத்தால்",  "இன்பம்",  "noun",  "through pleasure"),
    ("துன்பத்தால்", "துன்பம்", "noun",  "through sorrow"),
    ("கல்வியால்",   "கல்வி",   "noun",  "through education"),
    ("அறிவால்",     "அறிவு",   "noun",  "through wisdom"),
    ("நட்பால்",     "நட்பு",   "noun",  "through friendship"),
    ("ஒழுக்கத்தால்","ஒழுக்கம்","noun", "through discipline"),
    ("மனத்தால்",    "மனம்",    "noun",  "through mind"),
    # Verb sandhi forms
    ("வந்து",       "வரு",     "verb",  "having come"),
    ("போய்",        "போ",      "verb",  "having gone"),
    ("கண்டு",       "காண்",    "verb",  "having seen"),
    ("சொன்னான்",    "சொல்",    "verb",  "he said"),
    ("கொண்டான்",    "கொள்",    "verb",  "he took"),
    ("கொள்",        "கொள்",    "verb",  "to take, hold"),
    ("நின்றான்",    "நில்",    "verb",  "he stood"),
    ("கொடுத்தான்",  "கொடு",    "verb",  "he gave"),
    ("எடுத்தான்",   "எடு",     "verb",  "he took"),
    ("படித்தான்",   "படி",     "verb",  "he studied"),
    ("எழுதினான்",   "எழுது",   "verb",  "he wrote"),
    ("பேசினான்",    "பேசு",    "verb",  "he spoke"),
    ("ஓடினான்",     "ஓடு",     "verb",  "he ran"),
    ("சாப்பிட்டான்","சாப்பிடு","verb", "he ate"),
]


async def main():
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        existing_result = await session.execute(select(DictionaryEntry.word))
        existing_words = set(r[0] for r in existing_result.all())

        new_entries = []
        for word, lemma, pos, meaning in KURAL_WORDS:
            if word not in existing_words:
                new_entries.append(DictionaryEntry(
                    lemma=lemma, word=word,
                    part_of_speech=pos, meaning=meaning,
                    source_repository="thirukural-forms", confidence=1.0,
                ))
                existing_words.add(word)

        session.add_all(new_entries)
        await session.commit()
        total = await session.scalar(select(func.count()).select_from(DictionaryEntry))
        logger.info(f"Added {len(new_entries)} Kural word forms. Total: {total}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
