"""
Load verified ThamizhiMorph root words into dictionary.
Uses a 3-layer filter:
  1. Suffix/inflection check (already done — 32,134 pass)
  2. Length filter: 2-10 chars (roots are short in Tamil)
  3. Valid Tamil word structure: ends in a valid Tamil word-final form
     Tamil words end in: vowel, ம், ல், ர், ன், ள், ட்டு, டு, து, து, வு, etc.
     NOT in: consonant clusters like ட்ட, ந்த (those are tense markers)
"""
import sys, os, re, unicodedata, asyncio
sys.path.insert(0, '/app')

SALVAGEABLE = "/tmp/tm_salvageable.txt"

# ── Valid Tamil root-final patterns ──────────────────────────────
# A word is likely a root if it ends in one of these patterns
VALID_ENDINGS = [
    # Vowel endings (very common for roots)
    "அ","ஆ","இ","ஈ","உ","ஊ","எ","ஏ","ஒ","ஓ",
    # Vowel + consonant endings (common nouns)
    "ம்","ல்","ர்","ன்","ள்","ண்","ழ்","ய்","வ்",
    "டு","து","று","ழு","வு","யு",
    "டம்","தம்","னம்","லம்","ரம்","ழம்","வம்",
    "கம்","சம்","பம்","டல்","தல்","கல்","பல்",
    "ணி","லி","ரி","யி","ழி","டி","தி","னி",
    "கை","யை","ழை","ரை","னை","ளை","டை","சை",
    "மை","பை","நை","வை","கவு","தவு",
    "ணு","லு","ரு","யு","ழு",
    "கு","சு","டு","து","னு","ரு","ழு","வு","பு",
    "அர்","அன்","அள்","ஆர்","ஆன்","ஆள்",
    "ஓர்","ஓன்","ஓள்",
    # Special classical Tamil endings
    "ல","ர","ன","ள","ண","ழ",
]

# These endings signal clearly inflected forms — reject even if short
REJECT_ENDINGS = [
    # Past tense markers on stem
    "த்த","ட்ட","ந்த","ன்ற",
    # Present on stem  
    "கிற","கின்ற",
    # Case markers
    "ன்று","ம்படி","தான","தாக","யாக","போல",
    # Verbal markers
    "வேண்டும","வேண்டா","வேண்டி",
]

def is_valid_root(word):
    """
    Returns True if word is likely a Tamil root form.
    """
    w = word.strip()
    if not w: return False
    
    # Length: 2-10 chars
    if len(w) < 2 or len(w) > 10:
        return False
    
    # Must be Tamil
    if not any('\u0b80' <= c <= '\u0bff' for c in w):
        return False
    
    # Must not end in inflection reject patterns
    for reject in REJECT_ENDINGS:
        if w.endswith(reject):
            return False
    
    # Must end in a valid Tamil word-final pattern
    for ending in VALID_ENDINGS:
        if w.endswith(ending):
            return True
    
    # Fallback: if none of the above match, check it ends in
    # a vowel character (Tamil vowel range U+0B85-U+0B94)
    last = w[-1]
    if '\u0b85' <= last <= '\u0b94':
        return True
    
    return False

async def load():
    print("=== Loading ThamizhiMorph root words (3-layer filter) ===\n")
    
    # Read salvageable entries
    entries = []
    with open(SALVAGEABLE, encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) == 2:
                entries.append((parts[0], parts[1]))
    
    print(f"Input (post suffix-filter): {len(entries)} entries")
    
    # Apply root structure filter
    filtered = [(w, pos) for w, pos in entries if is_valid_root(w)]
    rejected = len(entries) - len(filtered)
    print(f"After root-structure filter: {len(filtered)} pass, {rejected} rejected")
    
    # Load into DB
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text
    
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        
        already_have = sum(1 for w, _ in filtered if w in existing)
        new_entries_data = [(w, pos) for w, pos in filtered if w not in existing]
        
        print(f"Already in DB: {already_have}")
        print(f"New to add: {len(new_entries_data)}")
        
        # Batch insert
        batch_size = 500
        added = 0
        for i in range(0, len(new_entries_data), batch_size):
            batch = new_entries_data[i:i+batch_size]
            for word, pos in batch:
                session.add(DictionaryEntry(
                    word=word,
                    lemma=word,         # root = self-lemma
                    part_of_speech=pos,
                    meaning="",
                    source_repository="thamizhi-morph",
                    source_file="tm_unique_nouns+verbs",
                    confidence=0.80,    # lower than Apertium's 0.98 — less verified
                    metadata_json={"license": "Apache-2.0", "source": "ThamizhiMorph"},
                ))
                existing.add(word)
            await session.commit()
            added += len(batch)
            print(f"  Inserted {added}/{len(new_entries_data)}...")
        
        r = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        total = r.scalar()
        print(f"\nDone. Total dictionary entries: {total}")
        
        # Show sample of what was loaded
        r2 = await session.execute(text(
            "SELECT word, lemma, part_of_speech FROM dictionary "
            "WHERE source_repository='thamizhi-morph' "
            "ORDER BY RANDOM() LIMIT 30"
        ))
        rows = r2.fetchall()
        print(f"\nRandom sample of 30 loaded entries:")
        print(f"{'#':<4} {'Word':<20} {'Lemma':<20} POS")
        print("-" * 50)
        for i, (w, l, p) in enumerate(rows, 1):
            print(f"{i:<4} {w:<20} {l:<20} {p}")

asyncio.run(load())
