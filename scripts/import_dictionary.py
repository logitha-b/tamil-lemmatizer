#!/usr/bin/env python3
"""
Import dictionary data from cloned repositories into PostgreSQL.
Supports agarathi and open-tamil dictionary formats.
"""
import asyncio
import json
import logging
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import get_settings
from app.models.dictionary import DictionaryEntry

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

settings = get_settings()
RESOURCES_DIR = Path(__file__).parent.parent / "data" / "resources"


def parse_agarathi_entry(line: str) -> dict | None:
    """Parse a single line from agarathi dictionary files."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    parts = line.split("\t")
    if len(parts) >= 2:
        return {"lemma": parts[0], "word": parts[0], "meaning": parts[1] if len(parts) > 1 else None}
    return {"lemma": line, "word": line, "meaning": None}


def parse_open_tamil_entry(data: dict) -> dict | None:
    """Parse an entry from open-tamil dictionary JSON."""
    if "word" not in data:
        return None
    return {
        "lemma": data.get("root", data["word"]),
        "word": data["word"],
        "part_of_speech": data.get("pos"),
        "meaning": data.get("meaning") or data.get("definition"),
    }


async def import_entries(entries: list[dict], source: str, session_factory) -> int:
    count = 0
    batch: list[DictionaryEntry] = []

    async with session_factory() as session:
        for entry in entries:
            if not entry or not entry.get("lemma"):
                continue
            record = DictionaryEntry(
                lemma=entry["lemma"],
                word=entry.get("word", entry["lemma"]),
                part_of_speech=entry.get("part_of_speech"),
                meaning=entry.get("meaning"),
                source_repository=source,
                confidence=1.0,
            )
            batch.append(record)
            if len(batch) >= 500:
                session.add_all(batch)
                await session.flush()
                count += len(batch)
                batch = []
                logger.info(f"  Imported {count} entries from {source}...")

        if batch:
            session.add_all(batch)
            await session.flush()
            count += len(batch)

        await session.commit()

    return count


async def main() -> None:
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    total = 0

    # Import from agarathi
    agarathi_dir = RESOURCES_DIR / "agarathi"
    if agarathi_dir.exists():
        logger.info("Importing from agarathi...")
        entries: list[dict] = []
        for txt_file in agarathi_dir.rglob("*.txt"):
            with open(txt_file, encoding="utf-8", errors="ignore") as f:
                for line in f:
                    entry = parse_agarathi_entry(line)
                    if entry:
                        entry["source_file"] = str(txt_file)
                        entries.append(entry)
        n = await import_entries(entries, "agarathi", session_factory)
        total += n
        logger.info(f"Agarathi: {n} entries imported.")

    # Import from open-tamil
    open_tamil_dir = RESOURCES_DIR / "open-tamil"
    if open_tamil_dir.exists():
        logger.info("Importing from open-tamil...")
        entries = []
        for json_file in open_tamil_dir.rglob("*.json"):
            try:
                with open(json_file, encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        entry = parse_open_tamil_entry(item)
                        if entry:
                            entries.append(entry)
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
        n = await import_entries(entries, "open-tamil", session_factory)
        total += n
        logger.info(f"Open-Tamil: {n} entries imported.")

    await engine.dispose()
    logger.info(f"Dictionary import complete. Total: {total} entries.")


if __name__ == "__main__":
    asyncio.run(main())
