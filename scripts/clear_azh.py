import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    words = ["அழுக்கு", "அழுக்காறு", "துறந்தோர்"]
    async with AsyncSessionFactory() as session:
        for w in words:
            r = await session.execute(text(f"DELETE FROM transformation_memory WHERE word = '{w}'"))
            if r.rowcount:
                print(f"Cleared {r.rowcount} for '{w}'")
        await session.commit()
asyncio.run(fix())
