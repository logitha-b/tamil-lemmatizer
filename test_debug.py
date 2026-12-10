import asyncio, sys
sys.path.insert(0, '/app')

async def t():
    from app.engines.morphological_engine import MorphologicalEngine
    e = MorphologicalEngine()
    for w in ['வீட்டுக்கு', 'பார்க்கிறார்கள்']:
        r = await e.transform(w)
        print(f'\n{w}:')
        for x in r:
            print(f'  conf={x.confidence:.2f} -> {x.output_word}  rule={x.rule_applied}')

asyncio.run(t())
