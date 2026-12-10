"""
Remove 2,707 participle/non-root forms from ThamizhiMorph entries.
These are adverbial/relative participle forms incorrectly loaded as roots.
"""
import sys, asyncio
sys.path.insert(0, '/app')

PARTICIPLE_SUFFIXES = [
    "ந்து","ட்டு","த்து","ண்டு",
    "ிய","ிட","ிக்க","ிரு",
    "ந்த","ட்ட","த்த","ண்ட",
    "ன்ற","கின்ற","கிற","கும்",
    "ால்","ாத","ாமல்","ாமை","ாது",
    "வேண்டும்","லாம்","லாமோ","வேண்டாம்",
    "ிக்கொண்ட",
]

async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text

    async with AsyncSessionFactory() as session:
        r = await session.execute(text(
            "SELECT word FROM dictionary WHERE source_repository = 'thamizhi-morph'"
        ))
        words = [row[0] for row in r.fetchall()]
        print(f"ThamizhiMorph entries: {len(words)}")

        to_delete = []
        for word in words:
            for suf in PARTICIPLE_SUFFIXES:
                if word.endswith(suf) and len(word) > len(suf) + 1:
                    to_delete.append(word)
                    break

        print(f"Entries to remove: {len(to_delete)}")

        # Delete in batches
        deleted = 0
        for i in range(0, len(to_delete), 100):
            batch = to_delete[i:i+100]
            placeholders = ",".join(f"'{w}'" for w in batch)
            r = await session.execute(text(
                f"DELETE FROM dictionary WHERE word IN ({placeholders}) AND source_repository = 'thamizhi-morph'"
            ))
            deleted += r.rowcount

        await session.commit()
        print(f"Deleted: {deleted} entries")

        # Clear all stale memory
        r2 = await session.execute(text(
            "DELETE FROM transformation_memory WHERE lemma IN (SELECT word FROM dictionary WHERE source_repository = 'thamizhi-morph' AND confidence < 0.9)"
        ))
        # Also clear memory for the specific CAT3 words
        cat3_words = [
            "குளிர்ந்தான்","கரைந்தான்","அழுகினான்","துள்ளினான்",
            "நெளிந்தான்","சாய்ந்தான்","கோணினான்",
            "மலர்களால்","திடல்களில்","சுழல்களில்","அழல்களில்",
            "குளிர்வில்லை","கரையவில்லை","நெளியவில்லை",
        ]
        for w in cat3_words:
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word = '{w}'"))
        await session.commit()

        r3 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Dictionary entries remaining: {r3.scalar()}")

asyncio.run(fix())
