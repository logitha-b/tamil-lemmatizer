import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        word = "அழுக்கு"
        r = await session.execute(text(f"DELETE FROM transformation_memory WHERE word = '{word}'"))
        await session.commit()
        print(f"Cleared {r.rowcount} memory entries for {word}")
        # Also check if அழு is in dict as valid lemma (should not be)
        r2 = await session.execute(text("SELECT word, lemma FROM dictionary WHERE word='அழு' OR lemma='அழு'"))
        for row in r2.fetchall():
            print(f"Found: word={row[0]}, lemma={row[1]}")
asyncio.run(fix())
