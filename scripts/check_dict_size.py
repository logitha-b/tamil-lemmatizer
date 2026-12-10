import sys, asyncio
sys.path.insert(0, '/app')
async def check():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        r = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Total entries: {r.scalar()}")
        r2 = await session.execute(text("SELECT source_repository, COUNT(*) FROM dictionary GROUP BY source_repository ORDER BY COUNT(*) DESC"))
        for row in r2.fetchall():
            print(f"  {row[0] or '(builtin)'}: {row[1]}")
asyncio.run(check())
