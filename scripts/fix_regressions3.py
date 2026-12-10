import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Clear stale memory
        for w in ["காமத்திற்கு","அழுக்கு","காமம்"]:
            r = await session.execute(text(f"DELETE FROM transformation_memory WHERE word='{w}'"))
            if r.rowcount: print(f"Cleared {r.rowcount} memory for {w}")
        await session.commit()
        # Verify dict entries
        for w, expected in [("காமத்திற்கு","காமம்"),("அழுக்கு","அழுக்கு")]:
            r = await session.execute(text(f"SELECT word, lemma, confidence FROM dictionary WHERE word='{w}'"))
            rows = r.fetchall()
            print(f"  {w}: {rows}")
            # Fix if wrong
            r2 = await session.execute(text(
                f"UPDATE dictionary SET lemma='{expected}', confidence=0.97 WHERE word='{w}' AND lemma != '{expected}'"
            ))
            if r2.rowcount: print(f"  Updated lemma for {w} -> {expected}")
        await session.commit()
asyncio.run(fix())
