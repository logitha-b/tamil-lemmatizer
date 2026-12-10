import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        r = await session.execute(text("SELECT word, lemma, source_repository FROM dictionary WHERE word='அழு' OR lemma='அழு'"))
        for row in r.fetchall():
            print(row)
        # Delete ALL அழு entries as word (not as lemma of something else)
        r2 = await session.execute(text("DELETE FROM dictionary WHERE word='அழு'"))
        print(f"Deleted: {r2.rowcount}")
        await session.commit()
        # Verify
        r3 = await session.execute(text("SELECT word, lemma, source_repository FROM dictionary WHERE word='அழு'"))
        print("Remaining:", r3.fetchall())
asyncio.run(fix())
