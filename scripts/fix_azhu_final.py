import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Remove all ThamizhiMorph entries that have lemma=அழு (wrong)
        r = await session.execute(text(
            "DELETE FROM dictionary WHERE lemma='அழு' AND source_repository='thamizhi-morph'"
        ))
        print(f"Deleted lemma=அழு entries: {r.rowcount}")
        await session.commit()
        # Clear memory for அழுக்கு
        await session.execute(text("DELETE FROM transformation_memory WHERE word='அழுக்கு'"))
        await session.commit()
        # Verify
        r2 = await session.execute(text("SELECT COUNT(*) FROM dictionary WHERE lemma='அழு'"))
        print(f"Remaining lemma=அழு: {r2.scalar()}")
asyncio.run(fix())
