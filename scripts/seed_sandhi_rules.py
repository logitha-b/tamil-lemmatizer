#!/usr/bin/env python3
"""
Seed the sandhi_rules table with core Tamil punarcci (புணர்ச்சி) rules.
These cover the most common sandhi transformations in literary and colloquial Tamil.
"""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import get_settings
from app.models.sandhi import SandhiRule

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

SANDHI_RULES = [
    # Doubling (இரட்டிப்பு)
    {"rule_name": "kk_to_k", "sandhi_type": "doubling",
     "input_pattern": "க்க", "output_pattern": "க",
     "confidence": 0.80, "priority": 10},
    {"rule_name": "tt_to_t", "sandhi_type": "doubling",
     "input_pattern": "த்த", "output_pattern": "த",
     "confidence": 0.80, "priority": 10},
    {"rule_name": "pp_to_p", "sandhi_type": "doubling",
     "input_pattern": "ப்ப", "output_pattern": "ப",
     "confidence": 0.78, "priority": 9},
    {"rule_name": "cc_to_c", "sandhi_type": "doubling",
     "input_pattern": "ச்ச", "output_pattern": "ச",
     "confidence": 0.75, "priority": 9},
    {"rule_name": "nn_to_n", "sandhi_type": "doubling",
     "input_pattern": "ன்ன", "output_pattern": "ன",
     "confidence": 0.72, "priority": 8},
    {"rule_name": "rr_to_r", "sandhi_type": "doubling",
     "input_pattern": "ற்ற", "output_pattern": "ற",
     "confidence": 0.72, "priority": 8},

    # Assimilation (ஒற்றொழிபு)
    {"rule_name": "n_r_to_l", "sandhi_type": "assimilation",
     "input_pattern": "ன்ற", "output_pattern": "ல்",
     "confidence": 0.70, "priority": 7},
    {"rule_name": "m_p_to_mb", "sandhi_type": "assimilation",
     "input_pattern": "ம்ப", "output_pattern": "ம்ம",
     "confidence": 0.65, "priority": 6},
    {"rule_name": "n_k_to_ng", "sandhi_type": "assimilation",
     "input_pattern": "ன்க", "output_pattern": "ங்க",
     "confidence": 0.68, "priority": 7},

    # Glide insertion (உடம்படுமெய்)
    {"rule_name": "vowel_y_glide", "sandhi_type": "glide_insertion",
     "input_pattern": "([அஆஇஈஉஊ])([அஆ])", "output_pattern": r"\1ய்\2",
     "confidence": 0.75, "priority": 8},
    {"rule_name": "vowel_v_glide", "sandhi_type": "glide_insertion",
     "input_pattern": "([உஊ])([அஆ])", "output_pattern": r"\1வ்\2",
     "confidence": 0.72, "priority": 7},

    # Elision (புணர்ச்சி விகாரம்)
    {"rule_name": "m_elision", "sandhi_type": "elision",
     "input_pattern": "ம்$", "output_pattern": "",
     "confidence": 0.70, "priority": 6},
    {"rule_name": "l_elision", "sandhi_type": "elision",
     "input_pattern": "ல்$", "output_pattern": "",
     "confidence": 0.68, "priority": 6},
    {"rule_name": "r_elision", "sandhi_type": "elision",
     "input_pattern": "ர்$", "output_pattern": "",
     "confidence": 0.65, "priority": 5},

    # Compound (சேர்ந்துவரும்)
    {"rule_name": "pulli_drop", "sandhi_type": "compound",
     "input_pattern": "்([கசடதபற])", "output_pattern": r"\1",
     "confidence": 0.60, "priority": 5,
     "example_before": "மரத்தின்", "example_after": "மரத்தின்"},
]


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        from sqlalchemy import select, func
        existing = await session.scalar(
            select(func.count()).select_from(SandhiRule)
        )
        if existing and existing > 0:
            logger.info(f"Sandhi rules already seeded ({existing} records). Skipping.")
            return

        rules = [SandhiRule(**r) for r in SANDHI_RULES]
        session.add_all(rules)
        await session.commit()
        logger.info(f"Seeded {len(rules)} sandhi rules.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
