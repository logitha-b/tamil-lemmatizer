"""Fix stale memory cache and wrong dictionary entries for Kural 1330."""
import sys, asyncio
sys.path.insert(0, '/app')

async def fix():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import text, select

    async with AsyncSessionFactory() as session:
        # 1. Clear all stale transformation memory
        # (any cached result that contradicts our new dictionary)
        words_to_clear = [
            "காமத்திற்கு", "கூடி", "முயங்கப்", "கூட",
            "ஊடுதல்", "அதற்கின்பம்", "பெறின்", "முயங்கி",
            "தழுவி", "கூடினான்", "ஊடினான்",
        ]
        cleared = 0
        for word in words_to_clear:
            r = await session.execute(
                text(f"DELETE FROM transformation_memory WHERE word = '{word}'")
            )
            cleared += r.rowcount

        print(f"Cleared {cleared} stale memory entries")

        # 2. Fix கூட in dictionary — it maps to itself but should map to கூடு
        r = await session.execute(
            text("UPDATE dictionary SET lemma = 'கூடு' WHERE word = 'கூட' AND lemma = 'கூட'")
        )
        print(f"Fixed {r.rowcount} கூட dictionary entries (கூட → கூடு)")

        # 3. Also clear a broader set of memory that may have wrong results
        r = await session.execute(
            text("DELETE FROM transformation_memory WHERE average_confidence < 0.85 AND lemma NOT IN (SELECT DISTINCT lemma FROM dictionary)")
        )
        print(f"Cleared {r.rowcount} additional low-confidence uncorroborated memory entries")

        await session.commit()

        # 4. Verify final state
        for word in ["காமத்திற்கு", "கூடி", "முயங்கப்", "கூட"]:
            r = await session.execute(
                text(f"SELECT word, lemma FROM dictionary WHERE word = '{word}'")
            )
            row = r.fetchone()
            r2 = await session.execute(
                text(f"SELECT word, lemma FROM transformation_memory WHERE word = '{word}'")
            )
            mem = r2.fetchone()
            print(f"  {word}: dict={row[1] if row else 'missing'}, memory={mem[1] if mem else 'cleared'}")

asyncio.run(fix())
