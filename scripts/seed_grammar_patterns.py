#!/usr/bin/env python3
"""
Seed the grammar_patterns table with foundational Tamil morphological patterns.
These cover nominal cases, verbal tenses, persons, genders and numbers.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import get_settings
from app.models.grammar import GrammarPattern

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

GRAMMAR_PATTERNS = [
    # Noun cases
    {"pattern_name": "nominative", "part_of_speech": "noun",
     "case": "nominative", "suffix_pattern": "", "confidence": 1.0},
    {"pattern_name": "accusative_ai", "part_of_speech": "noun",
     "case": "accusative", "suffix_pattern": "ஐ", "confidence": 1.0},
    {"pattern_name": "accusative_yai", "part_of_speech": "noun",
     "case": "accusative", "suffix_pattern": "யை", "confidence": 1.0},
    {"pattern_name": "dative_kku", "part_of_speech": "noun",
     "case": "dative", "suffix_pattern": "க்கு", "confidence": 1.0},
    {"pattern_name": "dative_ukku", "part_of_speech": "noun",
     "case": "dative", "suffix_pattern": "உக்கு", "confidence": 0.95},
    {"pattern_name": "genitive_in", "part_of_speech": "noun",
     "case": "genitive", "suffix_pattern": "இன்", "confidence": 1.0},
    {"pattern_name": "locative_il", "part_of_speech": "noun",
     "case": "locative", "suffix_pattern": "இல்", "confidence": 1.0},
    {"pattern_name": "locative_le", "part_of_speech": "noun",
     "case": "locative", "suffix_pattern": "இலே", "confidence": 0.90},
    {"pattern_name": "ablative_irunthu", "part_of_speech": "noun",
     "case": "ablative", "suffix_pattern": "இருந்து", "confidence": 1.0},
    {"pattern_name": "instrumental_al", "part_of_speech": "noun",
     "case": "instrumental", "suffix_pattern": "ஆல்", "confidence": 1.0},
    {"pattern_name": "sociative_odu", "part_of_speech": "noun",
     "case": "sociative", "suffix_pattern": "ஓடு", "confidence": 0.95},

    # Plural
    {"pattern_name": "plural_kal", "part_of_speech": "noun",
     "number": "plural", "suffix_pattern": "கள்", "confidence": 1.0},
    {"pattern_name": "plural_kal2", "part_of_speech": "noun",
     "number": "plural", "suffix_pattern": "கள", "confidence": 0.90},

    # Verb tenses
    {"pattern_name": "past_tense_masculine", "part_of_speech": "verb",
     "tense": "past", "gender": "masculine", "person": "3rd",
     "number": "singular", "suffix_pattern": "ந்தான்", "confidence": 1.0},
    {"pattern_name": "past_tense_feminine", "part_of_speech": "verb",
     "tense": "past", "gender": "feminine", "person": "3rd",
     "number": "singular", "suffix_pattern": "ந்தாள்", "confidence": 1.0},
    {"pattern_name": "past_tense_neuter", "part_of_speech": "verb",
     "tense": "past", "gender": "neuter", "person": "3rd",
     "number": "singular", "suffix_pattern": "ந்தது", "confidence": 1.0},
    {"pattern_name": "past_tense_1st_sg", "part_of_speech": "verb",
     "tense": "past", "person": "1st", "number": "singular",
     "suffix_pattern": "ந்தேன்", "confidence": 1.0},
    {"pattern_name": "past_tense_2nd_sg", "part_of_speech": "verb",
     "tense": "past", "person": "2nd", "number": "singular",
     "suffix_pattern": "ந்தாய்", "confidence": 1.0},
    {"pattern_name": "present_tense_masculine", "part_of_speech": "verb",
     "tense": "present", "gender": "masculine", "person": "3rd",
     "number": "singular", "suffix_pattern": "கிறான்", "confidence": 1.0},
    {"pattern_name": "present_tense_feminine", "part_of_speech": "verb",
     "tense": "present", "gender": "feminine", "person": "3rd",
     "number": "singular", "suffix_pattern": "கிறாள்", "confidence": 1.0},
    {"pattern_name": "present_tense_neuter", "part_of_speech": "verb",
     "tense": "present", "gender": "neuter", "person": "3rd",
     "number": "singular", "suffix_pattern": "கிறது", "confidence": 1.0},
    {"pattern_name": "present_tense_1st_sg", "part_of_speech": "verb",
     "tense": "present", "person": "1st", "number": "singular",
     "suffix_pattern": "கிறேன்", "confidence": 1.0},
    {"pattern_name": "future_tense_masculine", "part_of_speech": "verb",
     "tense": "future", "gender": "masculine", "person": "3rd",
     "number": "singular", "suffix_pattern": "வான்", "confidence": 1.0},
    {"pattern_name": "future_tense_feminine", "part_of_speech": "verb",
     "tense": "future", "gender": "feminine", "person": "3rd",
     "number": "singular", "suffix_pattern": "வாள்", "confidence": 1.0},
    {"pattern_name": "future_tense_1st_sg", "part_of_speech": "verb",
     "tense": "future", "person": "1st", "number": "singular",
     "suffix_pattern": "வேன்", "confidence": 1.0},

    # Verbal nouns
    {"pattern_name": "verbal_noun_al", "part_of_speech": "verbal_noun",
     "suffix_pattern": "அல்", "confidence": 0.95},
    {"pattern_name": "verbal_noun_thal", "part_of_speech": "verbal_noun",
     "suffix_pattern": "தல்", "confidence": 0.95},
    {"pattern_name": "verbal_noun_kai", "part_of_speech": "verbal_noun",
     "suffix_pattern": "கை", "confidence": 0.90},

    # Adjective
    {"pattern_name": "adjective_ana", "part_of_speech": "adjective",
     "suffix_pattern": "ஆன", "confidence": 0.90},
    {"pattern_name": "adjective_iya", "part_of_speech": "adjective",
     "suffix_pattern": "இய", "confidence": 0.85},

    # Adverb
    {"pattern_name": "adverb_aka", "part_of_speech": "adverb",
     "suffix_pattern": "ஆக", "confidence": 0.90},
]


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        # Check existing count
        from sqlalchemy import select, func
        existing = await session.scalar(
            select(func.count()).select_from(GrammarPattern)
        )
        if existing and existing > 0:
            logger.info(f"Grammar patterns already seeded ({existing} records). Skipping.")
            return

        patterns = [GrammarPattern(**p) for p in GRAMMAR_PATTERNS]
        session.add_all(patterns)
        await session.commit()
        logger.info(f"Seeded {len(patterns)} grammar patterns.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
