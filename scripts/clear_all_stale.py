"""Clear ALL stale transformation memory entries that contradict the dictionary."""
import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Strategy: delete memory entries where the cached lemma differs from
        # what the dictionary says the correct lemma should be
        r = await session.execute(text("""
            DELETE FROM transformation_memory tm
            WHERE EXISTS (
                SELECT 1 FROM dictionary d
                WHERE d.word = tm.word
                AND d.lemma != tm.lemma
            )
        """))
        await session.commit()
        print(f"Cleared {r.rowcount} contradictory memory entries")

        # Also clear the specific அழுக்கு entry
        r2 = await session.execute(text("DELETE FROM transformation_memory WHERE word = 'அழுக்கு'"))
        await session.commit()
        print(f"Cleared {r2.rowcount} அழுக்கு entries")

        # Show remaining count
        r3 = await session.execute(text("SELECT COUNT(*) FROM transformation_memory"))
        print(f"Remaining memory entries: {r3.scalar()}")
asyncio.run(fix())
