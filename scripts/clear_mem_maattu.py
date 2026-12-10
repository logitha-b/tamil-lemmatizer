import sys, asyncio
sys.path.insert(0, '/app')
async def clr():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        r = await session.execute(text("DELETE FROM transformation_memory WHERE word LIKE '%மாட்ட%'"))
        await session.commit()
        print(f'Cleared {r.rowcount} மாட்டு entries')
asyncio.run(clr())
