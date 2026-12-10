import asyncio, sys
sys.path.insert(0, '/app')

async def t():
    from app.core.database import AsyncSessionFactory
    from app.repositories.dictionary_repository import DictionaryRepository
    from app.engines.morphological_engine import MorphologicalEngine
    from app.engines.dictionary_engine import DictionaryEngine

    async with AsyncSessionFactory() as s:
        repo = DictionaryRepository(s)
        deng = DictionaryEngine(repo)
        morph = MorphologicalEngine()

        # Test Kural 1 words
        words = ['அகர', 'முதல', 'எழுத்தெல்லாம்', 'ஆதி', 'பகவன்', 'முதற்றே', 'உலகு']
        for w in words:
            cands = await morph.transform(w)
            morph_top = cands[0].output_word if cands else w
            dr = await deng.verify(w)
            dict_lemma = dr['matched_lemma'] if dr['is_verified'] else None
            # Final: prefer dict-verified morph result, else dict lemma, else morph
            final = dict_lemma if dict_lemma else morph_top
            print(f'{w} -> morph:{morph_top} dict:{dict_lemma} FINAL:{final}')

asyncio.run(t())
