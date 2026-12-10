"""Clear transformation memory cache for words that are now correctly handled."""
import sys, asyncio
sys.path.insert(0, '/app')

# Words that were previously lemmatized incorrectly and cached
WORDS_TO_CLEAR = [
    "படித்தாள்", "படித்தார்", "படித்தனர்",
    "பார்த்தாள்", "பார்த்தார்",
    "வந்தாள்", "வந்தார்",
    "போனாள்", "போனார்",
    "சொன்னாள்", "சொன்னார்",
    "உலகு",  # was cached with wrong lemma
]

async def clear():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text

    async with AsyncSessionFactory() as session:
        cleared = 0
        for word in WORDS_TO_CLEAR:
            result = await session.execute(
                text(f"DELETE FROM transformation_memory WHERE word = '{word}'")
            )
            if result.rowcount > 0:
                cleared += result.rowcount
                print(f"  Cleared {result.rowcount} records for '{word}'")
        
        await session.commit()
        print(f"\nTotal cleared: {cleared} cached entries")
        
        # Check remaining count
        result = await session.execute(text("SELECT COUNT(*) FROM transformation_memory"))
        total = result.scalar()
        print(f"Remaining memory entries: {total}")

asyncio.run(clear())
