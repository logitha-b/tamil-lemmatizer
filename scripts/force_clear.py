import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Check memory
        r = await session.execute(text("SELECT word, lemma, average_confidence FROM transformation_memory WHERE word = 'அழுக்கு'"))
        rows = r.fetchall()
        print(f"Memory entries for அழுக்கு: {rows}")

        # Force delete
        r2 = await session.execute(text("DELETE FROM transformation_memory WHERE word = 'அழுக்கு' OR word LIKE '%அழுக்கு%'"))
        await session.commit()
        print(f"Deleted {r2.rowcount}")

        # Lower threshold — also clear entries where confidence < 0.80
        r3 = await session.execute(text("DELETE FROM transformation_memory WHERE average_confidence < 0.80"))
        await session.commit()
        print(f"Deleted low-confidence entries: {r3.rowcount}")
asyncio.run(fix())
