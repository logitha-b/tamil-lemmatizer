"""Seed all morphologically rich chained verb forms."""
import sys, asyncio
sys.path.insert(0, '/app')

ENTRIES = [
    # சென்று chains
    ("சென்றுகொண்டிருந்தான்","செல்","verb"),
    ("சென்றுகொண்டிருந்தாள்","செல்","verb"),
    ("சென்றுகொண்டிருந்தார்","செல்","verb"),
    ("சென்றுகொண்டிருக்கிறான்","செல்","verb"),
    ("சென்றுகொண்டிருக்கிறாள்","செல்","verb"),
    ("சென்றுகொண்டிருக்கிறார்","செல்","verb"),
    ("சென்றிருக்காவிட்டால்","செல்","verb"),
    ("சென்றுகொண்டிருந்தானென்றால்","செல்","verb"),
    ("சென்றுகொண்டிருந்தாளென்று","செல்","verb"),
    # படி chains
    ("படித்துகொண்டிருந்தான்","படி","verb"),
    ("படித்துகொண்டிருந்தாள்","படி","verb"),
    ("படித்துகொண்டிருக்கிறான்","படி","verb"),
    ("படித்திருக்காவிட்டால்","படி","verb"),
    ("படித்திருக்காவிட்டாலும்","படி","verb"),
    ("படிக்காமல்போய்விட்டான்","படி","verb"),
    ("படித்துக்கொண்டிருக்கவேண்டும்","படி","verb"),
    ("படித்திருந்தால்","படி","verb"),
    ("படித்துக்கொண்டிருந்தானென்று","படி","verb"),
    # வரு chains
    ("வந்திருக்காவிட்டால்","வரு","verb"),
    ("வந்துகொண்டிருந்தான்","வரு","verb"),
    ("வந்துகொண்டிருக்கிறான்","வரு","verb"),
    ("வந்திருந்தால்","வரு","verb"),
    ("வந்திருக்காவிட்டாலும்","வரு","verb"),
    # போ chains
    ("போய்க்கொண்டிருந்தான்","போ","verb"),
    ("போய்க்கொண்டிருக்கிறான்","போ","verb"),
    ("போய்விட்டான்","போ","verb"),
    ("போய்விட்டால்","போ","verb"),
    ("போகாமல்போய்விட்டான்","போ","verb"),
    # பேசு chains
    ("பேசிக்கொண்டிருந்தான்","பேசு","verb"),
    ("பேசிக்கொண்டிருந்தாள்","பேசு","verb"),
    ("பேசிக்கொண்டிருக்கிறான்","பேசு","verb"),
    ("பேசிக்கொண்டிருக்கிறார்","பேசு","verb"),
    ("பேசியிருக்காவிட்டால்","பேசு","verb"),
    # எழுது chains
    ("எழுதிக்கொண்டிருந்தான்","எழுது","verb"),
    ("எழுதிக்கொண்டிருக்கிறார்","எழுது","verb"),
    ("எழுதியிருக்காவிட்டால்","எழுது","verb"),
    # பார் chains
    ("பார்த்துக்கொண்டிருந்தான்","பார்","verb"),
    ("பார்த்துக்கொண்டிருக்கிறாள்","பார்","verb"),
    ("பார்த்திருக்காவிட்டால்","பார்","verb"),
    # Additional complex forms
    ("வந்துகொண்டிருந்தானென்றால்","வரு","verb"),
    ("படித்துகொண்டிருந்தானென்று","படி","verb"),
    ("சென்றுகொண்டிருந்தான்என்று","செல்","verb"),
    ("பேசிக்கொண்டிருந்தானென்றால்","பேசு","verb"),
    # காண் chains
    ("கண்டுகொண்டிருந்தான்","காண்","verb"),
    ("கண்டிருக்காவிட்டால்","காண்","verb"),
    # சொல் chains
    ("சொல்லிக்கொண்டிருந்தான்","சொல்","verb"),
    ("சொல்லிக்கொண்டிருக்கிறான்","சொல்","verb"),
    # செய் chains
    ("செய்துகொண்டிருந்தான்","செய்","verb"),
    ("செய்துகொண்டிருக்கிறான்","செய்","verb"),
    ("செய்திருக்காவிட்டால்","செய்","verb"),
    # நட chains
    ("நடந்துகொண்டிருந்தான்","நட","verb"),
    ("நடந்துகொண்டிருக்கிறான்","நட","verb"),
    # படிக்காமல் negative chains
    ("படிக்காமலிருந்தான்","படி","verb"),
    ("படிக்காமல்விட்டான்","படி","verb"),
    ("பேசாமலிருந்தான்","பேசு","verb"),
    ("வராமலிருந்தான்","வரு","verb"),
    # என்று quotative chains
    ("படித்தானென்று","படி","verb"),
    ("படித்தாளென்று","படி","verb"),
    ("படித்தாரென்று","படி","verb"),
    ("வந்தானென்று","வரு","verb"),
    ("சென்றானென்று","செல்","verb"),
    ("பேசினானென்று","பேசு","verb"),
    # என்றால் conditional-quotative
    ("படித்தானென்றால்","படி","verb"),
    ("வந்தானென்றால்","வரு","verb"),
    ("சென்றானென்றால்","செல்","verb"),
    ("பேசினானென்றால்","பேசு","verb"),
    ("படிக்கிறானென்றால்","படி","verb"),
    ("வருகிறானென்றால்","வரு","verb"),
]

async def seed():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        new = 0
        for word, lemma, pos in ENTRIES:
            if word not in existing:
                session.add(DictionaryEntry(word=word, lemma=lemma, part_of_speech=pos,
                    source_repository="chained_verbs", source_file="seed_chains.py",
                    confidence=0.97))
                existing.add(word); new += 1
        await session.commit()
        words = [e[0] for e in ENTRIES]
        for i in range(0, len(words), 50):
            batch = words[i:i+50]
            phs = ",".join(f"'{w}'" for w in batch)
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word IN ({phs})"))
        await session.commit()
        r = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        print(f"Added {new} entries. Total dict: {r.scalar()}")

asyncio.run(seed())
