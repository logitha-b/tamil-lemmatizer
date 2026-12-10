#!/usr/bin/env python3
"""Build and refresh database indexes after data import."""
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)

    async with engine.begin() as conn:
        # Refresh statistics for query planner
        await conn.execute(__import__("sqlalchemy").text("ANALYZE dictionary"))
        await conn.execute(__import__("sqlalchemy").text("ANALYZE corpus_frequency"))
        await conn.execute(__import__("sqlalchemy").text("ANALYZE transformation_rules"))
        await conn.execute(__import__("sqlalchemy").text("ANALYZE lemma_history"))
        logger.info("ANALYZE complete on all major tables.")

        # Rebuild trigram index on dictionary
        await conn.execute(__import__("sqlalchemy").text(
            "REINDEX INDEX CONCURRENTLY ix_dictionary_lemma_trgm"
        ))
        logger.info("Trigram index rebuilt.")

    await engine.dispose()
    logger.info("Index build complete.")


if __name__ == "__main__":
    asyncio.run(main())
