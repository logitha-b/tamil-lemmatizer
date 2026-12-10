import sys, asyncio
sys.path.insert(0, '/app')
async def fix():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        # Fix சுழல்களில் → சுழல் (not சுழல்களி)
        bad_entries = [
            ("சுழல்களில்",   "சுழல்"),
            ("சுழல்களிலும்", "சுழல்"),
            ("சுழல்களை",     "சுழல்"),
            ("சுழல்களால்",   "சுழல்"),
        ]
        fixed = 0
        for word, correct_lemma in bad_entries:
            r = await session.execute(text(
                f"UPDATE dictionary SET lemma='{correct_lemma}', confidence=0.97 WHERE word='{word}'"
            ))
            fixed += r.rowcount
        await session.commit()
        # Also clear memory
        for word, _ in bad_entries:
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word='{word}'"))
        await session.commit()
        print(f"Fixed {fixed} entries")
asyncio.run(fix())
