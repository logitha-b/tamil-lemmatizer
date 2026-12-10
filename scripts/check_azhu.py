import sys, asyncio
sys.path.insert(0, '/app')
async def d():
    from app.core.database import AsyncSessionFactory
    from app.engines.dictionary_engine import DictionaryEngine
    from app.repositories.dictionary_repository import DictionaryRepository
    import logging; logging.disable(logging.CRITICAL)
    async with AsyncSessionFactory() as session:
        eng = DictionaryEngine(DictionaryRepository(session))
        for w in ["அழு", "அழுக்கு"]:
            v = await eng.verify(w)
            print(f"verify({w}): type={v['match_type']} lemma={v['matched_lemma']} conf={v['confidence']:.2f}")
asyncio.run(d())
