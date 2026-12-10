"""Fix நகரத்திலிருந்து -> நகரம் regression."""
import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Check what's in dict for நகரத்திலிருந்து
        r = await session.execute(text("SELECT word, lemma, confidence FROM dictionary WHERE word = 'நகரத்திலிருந்து'"))
        rows = r.fetchall()
        print(f"Dict entries: {rows}")

        # Check what's in dict for நகரத்தி (the wrong result)
        r2 = await session.execute(text("SELECT word, lemma, source_repository FROM dictionary WHERE word = 'நகரத்தி' OR lemma = 'நகரத்தி'"))
        rows2 = r2.fetchall()
        print(f"நகரத்தி entries: {rows2}")

        # Delete any entries that have நகரத்தி as lemma (these cause wrong fuzzy hits)
        r3 = await session.execute(text("DELETE FROM dictionary WHERE (word = 'நகரத்தி' OR lemma = 'நகரத்தி') AND source_repository = 'thamizhi-morph'"))
        print(f"Removed {r3.rowcount} bad நகரத்தி entries")

        # Clear all memory for this word
        r4 = await session.execute(text("DELETE FROM transformation_memory WHERE word = 'நகரத்திலிருந்து'"))
        print(f"Cleared {r4.rowcount} memory for நகரத்திலிருந்து")

        # Ensure நகரத்திலிருந்து -> நகரம் is in dict with high confidence
        r5 = await session.execute(text("UPDATE dictionary SET confidence = 0.99 WHERE word = 'நகரத்திலிருந்து'"))
        print(f"Updated confidence for நகரத்திலிருந்து: {r5.rowcount}")

        await session.commit()

asyncio.run(fix())
