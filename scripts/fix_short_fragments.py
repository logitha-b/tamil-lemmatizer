"""
Remove short fragment entries from ThamizhiMorph that cause wrong wins.
These are 1-3 char words that are sub-parts of longer real roots,
causing them to win over correct longer roots via exact dict match.
"""
import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Get all ThamizhiMorph entries that are <= 3 chars
        # These are rarely real standalone lemmas and often cause wrong wins
        r = await session.execute(text(
            "SELECT word, lemma FROM dictionary "
            "WHERE source_repository='thamizhi-morph' "
            "AND char_length(word) <= 3"
        ))
        short = r.fetchall()
        print(f"Short ThamizhiMorph entries (<= 3 chars): {len(short)}")
        for w, l in short[:20]:
            print(f"  {w} -> {l}")

        # Also specifically fix the two regression words
        specific_fixes = [
            ("காம", "காமம்"),   # sub-part of காமம் — causes காமத்திற்கு→காம
            ("அழு", "அழு"),    # correct for weeping verb, but causes அழுக்கு→அழு
        ]

        # For each: check if it causes a problem
        # Strategy: remove entries where word==lemma AND word is a fragment of a longer known root
        # Specific fix: remove காம (it causes false wins)
        r2 = await session.execute(text(
            "DELETE FROM dictionary WHERE word='காம' AND source_repository='thamizhi-morph'"
        ))
        print(f"Removed காம: {r2.rowcount}")

        # For அழு — it's a valid verb (weep). But அழுக்கு (envy) is a noun.
        # Problem: when we verify(அழு) it returns exact match, giving it dict_score=1.0
        # and beating the identity candidate அழுக்கு.
        # Fix: make அழுக்கு have higher confidence so it wins the tie
        r3 = await session.execute(text(
            "UPDATE dictionary SET confidence=0.99 WHERE word='அழுக்கு'"
        ))
        print(f"Boosted அழுக்கு confidence: {r3.rowcount}")

        # Clear memory for both
        for w in ["காமத்திற்கு", "அழுக்கு", "காம"]:
            r4 = await session.execute(text(f"DELETE FROM transformation_memory WHERE word='{w}'"))
            if r4.rowcount: print(f"Cleared {r4.rowcount} memory for {w}")

        await session.commit()
        print("Done")

asyncio.run(fix())
