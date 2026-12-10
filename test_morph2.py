import asyncio, sys
sys.path.insert(0, '/app')

async def t():
    from app.engines.morphological_engine import MorphologicalEngine
    e = MorphologicalEngine()
    tests = [
        # Originally failing
        ('ஓடினான்',          'ஓடு'),
        ('எழுதினார்',         'எழுது'),
        ('வீட்டிலிருந்து',    'வீடு'),
        ('எழுத்தெல்லாம்',    'எழுத்து'),
        ('பகவன்',            'பகவன்'),   # should NOT be stripped
        # More inan forms
        ('குடித்தான்',        'குடி'),
        ('பேசினார்',         'பேசு'),
        ('வந்தான்',          'வந்தான்'),  # irregular — just keep as is
        ('வருகிறேன்',         'வரு'),
        # Sentence test (Kural 1)
        ('அகர',              'அகர'),
        ('முதல',             'முதல'),
        ('ஆதி',              'ஆதி'),
        ('உலகு',             'உலகு'),
    ]
    ok = 0
    for w, exp in tests:
        r = await e.transform(w)
        got = r[0].output_word if r else w
        mark = 'OK' if got == exp else f'XX got:{got}'
        if got == exp: ok += 1
        print(mark, w)
    print(f'Score:{ok}/{len(tests)}')

asyncio.run(t())
