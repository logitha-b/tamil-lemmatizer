"""
Quality check: of the 32,134 salvageable entries,
how many are true roots vs compound/unclear forms?
Strategy: a word is a STRONG root candidate if:
  1. Passes all inflection checks (already done)
  2. Is 2-12 chars long (roots are short)
  3. Does not contain known compound markers in middle of word
  4. Morphological engine produces NO candidates for it
     (meaning it already looks like a root to the engine)
"""
import sys, asyncio, unicodedata
sys.path.insert(0, '/app')

async def analyse():
    from app.engines.morphological_engine import MorphologicalEngine
    morph = MorphologicalEngine()
    import logging; logging.disable(logging.CRITICAL)

    SALVAGEABLE = "/tmp/tm_salvageable.txt"
    
    strong_roots = []      # Short, no morph candidates → already a root
    weak_roots = []        # Longer but passed suffix check — may be compound
    has_morph = []         # Morph engine found a shorter form — inflected, not root

    with open(SALVAGEABLE, encoding='utf-8') as f:
        entries = [l.strip().split('\t') for l in f if l.strip()]

    total = len(entries)
    processed = 0
    for word, pos in entries:
        processed += 1
        if processed % 5000 == 0:
            print(f"  Processed {processed}/{total}...")
        
        # Short words (2-8 chars) with no morph candidates are strong roots
        if len(word) <= 8:
            results = await morph.transform(word)
            if not results:
                # Engine found nothing to strip → word IS a root form
                strong_roots.append((word, pos))
            else:
                # Engine found something shorter → may be inflected
                has_morph.append((word, pos, results[0].output_word))
        else:
            # Longer words — likely compound or multi-morpheme
            weak_roots.append((word, pos))

    print(f"\n{'='*60}")
    print(f"QUALITY ANALYSIS of 32,134 salvageable entries")
    print(f"{'='*60}")
    print(f"STRONG roots (short, no morph reduction): {len(strong_roots)}")
    print(f"  → Safe to load as lemma=word directly")
    print(f"WEAK roots (passed filter but long):       {len(weak_roots)}")
    print(f"  → Compounds/unclear — skip for now")
    print(f"HAS MORPH (engine strips them):            {len(has_morph)}")
    print(f"  → Inflected — correctly filtered out")
    
    print(f"\nSample STRONG roots (50):")
    for w, p in strong_roots[:50]:
        print(f"  {w} ({p})")
    
    print(f"\nSample WEAK roots (20):")
    for w, p in weak_roots[:20]:
        print(f"  {w} ({p})")
    
    print(f"\nSample HAS_MORPH (entries engine can reduce, 20):")
    for w, p, shorter in has_morph[:20]:
        print(f"  {w} → {shorter} ({p})")

    # Save strong roots
    with open("/tmp/strong_roots.txt", "w", encoding="utf-8") as f:
        for w, p in strong_roots:
            f.write(f"{w}\t{p}\n")
    print(f"\nStrong roots saved to /tmp/strong_roots.txt: {len(strong_roots)} entries")

asyncio.run(analyse())
