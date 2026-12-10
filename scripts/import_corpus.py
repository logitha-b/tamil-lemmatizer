#!/usr/bin/env python3
"""
Process Tamil corpus files and build unigram/bigram/trigram frequency tables.
"""
import asyncio
import logging
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.dialects.postgresql import insert
from app.core.config import get_settings
from app.models.corpus import CorpusFrequency

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

settings = get_settings()
RESOURCES_DIR = Path(__file__).parent.parent / "data" / "resources"
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]+")


def normalize_token(token: str) -> str:
    return unicodedata.normalize("NFC", token.strip())


def tokenize_line(line: str) -> list[str]:
    return [normalize_token(t) for t in TAMIL_RE.findall(line) if len(t) > 0]


def build_ngrams(tokens: list[str]) -> tuple[Counter, Counter, Counter]:
    unigrams: Counter = Counter(tokens)
    bigrams: Counter = Counter(zip(tokens, tokens[1:]))
    trigrams: Counter = Counter(zip(tokens, tokens[1:], tokens[2:]))
    return unigrams, bigrams, trigrams


async def bulk_upsert(session_factory, ngram_data: list[dict]) -> None:
    async with session_factory() as session:
        for item in ngram_data:
            stmt = insert(CorpusFrequency).values(**item)
            stmt = stmt.on_conflict_do_update(
                constraint=None,
                index_elements=["ngram", "ngram_type"],
                set_={"frequency": CorpusFrequency.frequency + item["frequency"]},
            )
            await session.execute(stmt)
        await session.commit()


async def main() -> None:
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    corpus_dir = RESOURCES_DIR / "tamil-corpus"
    if not corpus_dir.exists():
        logger.error("Tamil corpus not found. Run clone_resources.py first.")
        sys.exit(1)

    all_unigrams: Counter = Counter()
    all_bigrams: Counter = Counter()
    all_trigrams: Counter = Counter()

    for txt_file in corpus_dir.rglob("*.txt"):
        logger.info(f"Processing {txt_file.name}...")
        with open(txt_file, encoding="utf-8", errors="ignore") as f:
            for line in f:
                tokens = tokenize_line(line)
                if tokens:
                    u, b, t = build_ngrams(tokens)
                    all_unigrams.update(u)
                    all_bigrams.update(b)
                    all_trigrams.update(t)

    total_unigrams = sum(all_unigrams.values())
    logger.info(f"Unique unigrams: {len(all_unigrams)}, total tokens: {total_unigrams}")

    # Batch insert
    batch_size = 1000

    def make_records(counter: Counter, ngram_type: str, total: int) -> list[dict]:
        return [
            {
                "ngram": " ".join(k) if isinstance(k, tuple) else k,
                "ngram_type": ngram_type,
                "frequency": v,
                "normalized_frequency": v / max(total, 1),
                "source_corpus": "tamil-corpus",
            }
            for k, v in counter.items()
        ]

    for ngram_type, counter, total in [
        ("unigram", all_unigrams, total_unigrams),
        ("bigram", all_bigrams, sum(all_bigrams.values())),
        ("trigram", all_trigrams, sum(all_trigrams.values())),
    ]:
        records = make_records(counter, ngram_type, total)
        for i in range(0, len(records), batch_size):
            batch = records[i: i + batch_size]
            await bulk_upsert(session_factory, batch)
        logger.info(f"{ngram_type}: {len(records)} records inserted/updated.")

    await engine.dispose()
    logger.info("Corpus import complete.")


if __name__ == "__main__":
    asyncio.run(main())
