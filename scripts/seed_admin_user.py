#!/usr/bin/env python3
"""
Create the initial admin user. Run once after migrations.
"""
import asyncio
import logging
import os
import sys
import warnings
from pathlib import Path

# Suppress passlib bcrypt version warning
warnings.filterwarnings("ignore", message=".*bcrypt.*")

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import get_settings
from app.core.security import hash_password
from app.models.user import User

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@aetln.local")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@123!")


async def main() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        from sqlalchemy import select
        existing = await session.scalar(
            select(User).where(User.username == ADMIN_USERNAME)
        )
        if existing:
            logger.info(f"Admin user '{ADMIN_USERNAME}' already exists. Skipping.")
            await engine.dispose()
            return

        admin = User(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            hashed_password=hash_password(ADMIN_PASSWORD),
            role="admin",
            is_active=True,
        )
        session.add(admin)
        await session.commit()
        logger.info(f"Admin user '{ADMIN_USERNAME}' created successfully.")
        if ADMIN_PASSWORD == "Admin@123!":
            logger.warning(
                "SECURITY: Using default admin password. "
                "Set ADMIN_PASSWORD env var before deploying to production."
            )

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
