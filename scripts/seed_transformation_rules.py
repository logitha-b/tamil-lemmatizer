#!/usr/bin/env python3
"""
Seed the transformation_rules table with a comprehensive starter set of
Tamil morphological transformation rules, covering all major rule types.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import get_settings
from app.models.transformation_rule import TransformationRule

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

RULES = [
    # ── Suffix stripping (nominal) ──────────────────────────────────────────
    {"rule_name": "strip_plural_kal", "rule_type": "suffix_stripping",
     "pattern": "கள்$", "replacement": "", "confidence_score": 0.88},
    {"rule_name": "strip_plural_kal2", "rule_type": "suffix_stripping",
     "pattern": "கள$", "replacement": "", "confidence_score": 0.82},
    {"rule_name": "strip_accusative_ai", "rule_type": "suffix_stripping",
     "pattern": "ஐ$", "replacement": "", "confidence_score": 0.80},
    {"rule_name": "strip_accusative_yai", "rule_type": "suffix_stripping",
     "pattern": "யை$", "replacement": "", "confidence_score": 0.80},
    {"rule_name": "strip_dative_kku", "rule_type": "suffix_stripping",
     "pattern": "க்கு$", "replacement": "", "confidence_score": 0.82},
    {"rule_name": "strip_dative_ukku", "rule_type": "suffix_stripping",
     "pattern": "உக்கு$", "replacement": "", "confidence_score": 0.78},
    {"rule_name": "strip_locative_il", "rule_type": "suffix_stripping",
     "pattern": "இல்$", "replacement": "", "confidence_score": 0.78},
    {"rule_name": "strip_locative_ile", "rule_type": "suffix_stripping",
     "pattern": "இலே$", "replacement": "", "confidence_score": 0.75},
    {"rule_name": "strip_ablative_irunthu", "rule_type": "suffix_stripping",
     "pattern": "இருந்து$", "replacement": "", "confidence_score": 0.76},
    {"rule_name": "strip_instrumental_al", "rule_type": "suffix_stripping",
     "pattern": "ஆல்$", "replacement": "", "confidence_score": 0.74},
    {"rule_name": "strip_sociative_odu", "rule_type": "suffix_stripping",
     "pattern": "ஓடு$", "replacement": "", "confidence_score": 0.74},
    {"rule_name": "strip_genitive_in", "rule_type": "suffix_stripping",
     "pattern": "இன்$", "replacement": "", "confidence_score": 0.72},

    # ── Tense normalization (verbal) ────────────────────────────────────────
    {"rule_name": "tense_present_3m", "rule_type": "tense_normalization",
     "pattern": "கிறான்$", "replacement": "", "confidence_score": 0.85},
    {"rule_name": "tense_present_3f", "rule_type": "tense_normalization",
     "pattern": "கிறாள்$", "replacement": "", "confidence_score": 0.85},
    {"rule_name": "tense_present_3n", "rule_type": "tense_normalization",
     "pattern": "கிறது$", "replacement": "", "confidence_score": 0.85},
    {"rule_name": "tense_present_1s", "rule_type": "tense_normalization",
     "pattern": "கிறேன்$", "replacement": "", "confidence_score": 0.84},
    {"rule_name": "tense_present_2s", "rule_type": "tense_normalization",
     "pattern": "கிறாய்$", "replacement": "", "confidence_score": 0.84},
    {"rule_name": "tense_present_3pl", "rule_type": "tense_normalization",
     "pattern": "கிறார்கள்$", "replacement": "", "confidence_score": 0.83},
    {"rule_name": "tense_present_1pl", "rule_type": "tense_normalization",
     "pattern": "கிறோம்$", "replacement": "", "confidence_score": 0.83},
    {"rule_name": "tense_past_3m", "rule_type": "tense_normalization",
     "pattern": "ந்தான்$", "replacement": "", "confidence_score": 0.83},
    {"rule_name": "tense_past_3f", "rule_type": "tense_normalization",
     "pattern": "ந்தாள்$", "replacement": "", "confidence_score": 0.83},
    {"rule_name": "tense_past_3n", "rule_type": "tense_normalization",
     "pattern": "ந்தது$", "replacement": "", "confidence_score": 0.83},
    {"rule_name": "tense_past_1s", "rule_type": "tense_normalization",
     "pattern": "ந்தேன்$", "replacement": "", "confidence_score": 0.82},
    {"rule_name": "tense_past_2s", "rule_type": "tense_normalization",
     "pattern": "ந்தாய்$", "replacement": "", "confidence_score": 0.82},
    {"rule_name": "tense_future_3m", "rule_type": "tense_normalization",
     "pattern": "வான்$", "replacement": "", "confidence_score": 0.80},
    {"rule_name": "tense_future_3f", "rule_type": "tense_normalization",
     "pattern": "வாள்$", "replacement": "", "confidence_score": 0.80},
    {"rule_name": "tense_future_1s", "rule_type": "tense_normalization",
     "pattern": "வேன்$", "replacement": "", "confidence_score": 0.80},

    # ── Case normalization ──────────────────────────────────────────────────
    {"rule_name": "case_norm_idam", "rule_type": "case_normalization",
     "pattern": "இடம்$", "replacement": "", "confidence_score": 0.72},
    {"rule_name": "case_norm_idamirunthu", "rule_type": "case_normalization",
     "pattern": "இடமிருந்து$", "replacement": "", "confidence_score": 0.70},
    {"rule_name": "case_norm_paal", "rule_type": "case_normalization",
     "pattern": "பால்$", "replacement": "", "confidence_score": 0.68},

    # ── Plural reduction ────────────────────────────────────────────────────
    {"rule_name": "plural_mar", "rule_type": "plural_reduction",
     "pattern": "மர்$", "replacement": "மர", "confidence_score": 0.70},

    # ── Derivational ────────────────────────────────────────────────────────
    {"rule_name": "verbal_noun_thal", "rule_type": "derivational",
     "pattern": "தல்$", "replacement": "", "confidence_score": 0.76},
    {"rule_name": "verbal_noun_al", "rule_type": "derivational",
     "pattern": "அல்$", "replacement": "", "confidence_score": 0.75},
    {"rule_name": "verbal_noun_kai", "rule_type": "derivational",
     "pattern": "கை$", "replacement": "", "confidence_score": 0.72},
    {"rule_name": "adj_suffix_ana", "rule_type": "derivational",
     "pattern": "ஆன$", "replacement": "", "confidence_score": 0.70},
    {"rule_name": "adv_suffix_aka", "rule_type": "derivational",
     "pattern": "ஆக$", "replacement": "", "confidence_score": 0.70},

    # ── Negative stripping ──────────────────────────────────────────────────
    {"rule_name": "neg_villai", "rule_type": "negative_stripping",
     "pattern": "வில்லை$", "replacement": "", "confidence_score": 0.65},
    {"rule_name": "neg_aatha", "rule_type": "negative_stripping",
     "pattern": "ஆத$", "replacement": "", "confidence_score": 0.65},
    {"rule_name": "neg_maatu", "rule_type": "negative_stripping",
     "pattern": "மாட்டான்$", "replacement": "", "confidence_score": 0.65},
]


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        from sqlalchemy import select, func
        existing = await session.scalar(
            select(func.count()).select_from(TransformationRule)
        )
        if existing and existing > 0:
            logger.info(f"Transformation rules already seeded ({existing} records). Skipping.")
            return

        rules = [TransformationRule(**r) for r in RULES]
        session.add_all(rules)
        await session.commit()
        logger.info(f"Seeded {len(rules)} transformation rules.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
