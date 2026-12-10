import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Remove bad entries that have lemma=அழு (wrong verb root for அழுகு/weep)
        # These should be அழு→அழு not அழமாட்டார்கள்→அழு
        r = await session.execute(text("DELETE FROM dictionary WHERE lemma = 'அழு' AND word != 'அழு'"))
        await session.commit()
        print(f"Removed {r.rowcount} bad அழு lemma entries")
        # Also clear transformation memory for அழுக்கு
        r2 = await session.execute(text("DELETE FROM transformation_memory WHERE word = 'அழுக்கு'"))
        await session.commit()
        print(f"Cleared {r2.rowcount} memory entries for அழுக்கு")
        # Verify
        r3 = await session.execute(text("SELECT COUNT(*) FROM dictionary WHERE lemma='அழு'"))
        print(f"Remaining அழு lemma entries: {r3.scalar()}")
asyncio.run(fix())
