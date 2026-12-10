import asyncio, sys
sys.path.insert(0, '/app')

async def t():
    from app.engines.morphological_engine import MorphologicalEngine
    e = MorphologicalEngine()
    tests = [
        ('மரங்கள்',        'மரம்'),
        ('படித்தான்',      'படி'),
        ('சென்றான்',       'செல்'),
        ('வீட்டில்',        'வீடு'),
        ('வீட்டுக்கு',     'வீடு'),
        ('சாப்பிட்டான்',   'சாப்பிடு'),
        ('பார்க்கிறார்கள்','பார்'),
        ('படிக்கிறாள்',    'படி'),
        ('புத்தகங்கள்',    'புத்தகம்'),
        ('பேசுகிறாள்',     'பேசு'),
        ('குழந்தைகள்',     'குழந்தை'),
        ('மாணவர்கள்',      'மாணவர்'),
    ]
    ok = 0
    for w, exp in tests:
        r = await e.transform(w)
        got = r[0].output_word if r else w
        mark = 'OK' if got == exp else f'XX got:{got}'
        if got == exp:
            ok += 1
        print(mark, w)
    print(f'Score:{ok}/{len(tests)}')

asyncio.run(t())
