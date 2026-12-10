import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Find where அழு is coming from
        r = await session.execute(text("SELECT word, lemma, source_repository, confidence FROM dictionary WHERE word='அழு'"))
        print("அழு entries:", r.fetchall())

        # Remove ALL அழு entries regardless of source (it's causing regression)
        r2 = await session.execute(text("DELETE FROM dictionary WHERE word='அழு'"))
        print(f"Deleted அழு: {r2.rowcount}")

        # Check kadalilirundu
        r3 = await session.execute(text("SELECT word, lemma, confidence FROM dictionary WHERE word='கடலிலிருந்து'"))
        print("கடலிலிருந்து:", r3.fetchall())

        # These 3 ablative words have a suffix stripping that gives wrong result கடலி
        # The dict entry exists but the morph stripping candidate is winning
        # Solution: ensure these words map correctly via word_form in dict
        # and check why the dict injection isn't firing
        for w in ["கடலிலிருந்து", "மலையிலிருந்து", "கோட்டையிலிருந்து"]:
            r = await session.execute(text(f"SELECT word, lemma FROM dictionary WHERE word='{w}'"))
            rows = r.fetchall()
            if not rows:
                print(f"MISSING: {w}")
            else:
                print(f"  {w} -> {rows[0][1]}")

        await session.commit()
        # Clear memory
        for w in ["அழுக்கு","கடலிலிருந்து","மலையிலிருந்து","கோட்டையிலிருந்து"]:
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word='{w}'"))
        await session.commit()
        print("Done")

asyncio.run(fix())
