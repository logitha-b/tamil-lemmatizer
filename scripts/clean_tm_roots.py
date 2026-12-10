"""
Remove bad entries that were loaded by the over-permissive filter.
Add stricter rules targeting the actual failures seen in the sample.
Then reload with the tighter filter.
"""
import sys, os, unicodedata, asyncio, re
sys.path.insert(0, '/app')

SALVAGEABLE = "/tmp/tm_salvageable.txt"

# Additional inflection patterns the previous filter missed
# These are NOT root-final patterns — they're inflected verb/noun forms
ADDITIONAL_INFLECTIONS = [
    # Adverbial participles (verb+-இ, verb+-து, verb+-ந்து, verb+-ட்டு)
    "ட்டு","ந்து","த்து","ர்ந்து","ல்லி","ண்டு","ய்து",
    # Past/present verbal forms that slipped through
    "தனர்","தன","தனர","கிறான","கிறாள","கிறார","கிறோம","கிறேன",
    "ரானாம்","ளானாம்","தானாம்","னாம்",
    # Emphatic particles on inflected forms
    "டும்","தும்","லும்","னும்","ளும்",
    # These specific patterns are clearly NOT roots
    "பட்டு","விட்டு","கொண்டு","கொள்ள","கொண்ட",
    # Forms with idam/udaimai
    "ளிடம்","ரிடம்","னிடம்","னுடன்","ளுடன்","ருடன்",
    # Plural accusative
    "களை","ங்களை",
    # Verbal noun in ல்
    "க்கலாம்","லாம்","லலாம்",
    # Future
    "ருப்பேன்","ருப்போம்","ருப்பார்","ரிப்பேன்",
    "கிறானாம்","யிருப்பேன்",
]

# STRICT root validator — much tighter than before
STRICT_ENDINGS = [
    # Clean noun endings (no verbal markers)
    "ம்","ல்","ர்","ன்","ள்","ண்","ழ்",
    # Short verb roots
    "டு","து","று","ழு","வு",
    # Adjective/noun endings
    "கை","யை","ழை","ரை","னை","ளை","டை","சை",
    "மை","ணி","லி","ரி","னி",
    # Common noun endings
    "டம்","தம்","னம்","லம்","ரம்",
    "கம்","சம்","பம்",
]

def is_strict_root(word):
    w = word.strip()
    if not w: return False
    if len(w) < 2 or len(w) > 9:  # tighter: max 9 chars
        return False
    if not any('\u0b80' <= c <= '\u0bff' for c in w):
        return False
    # Reject any word with additional inflections
    for infl in ADDITIONAL_INFLECTIONS:
        if w.endswith(infl):
            return False
    # Must end in strict ending
    for ending in STRICT_ENDINGS:
        if w.endswith(ending):
            return True
    # Short words ending in pure vowel are ok
    last = w[-1]
    if '\u0b85' <= last <= '\u0b94' and len(w) <= 6:
        return True
    return False

async def clean_and_reload():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text

    async with AsyncSessionFactory() as session:
        # Step 1: Remove all previously loaded ThamizhiMorph entries
        r = await session.execute(text(
            "DELETE FROM dictionary WHERE source_repository='thamizhi-morph'"
        ))
        await session.commit()
        print(f"Removed {r.rowcount} previously loaded ThamizhiMorph entries")

        # Step 2: Re-read salvageable entries and apply strict filter
        entries = []
        with open(SALVAGEABLE, encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split('\t')
                if len(parts) == 2:
                    entries.append((parts[0], parts[1]))

        strict = [(w, pos) for w, pos in entries if is_strict_root(w)]
        print(f"Strict filter: {len(strict)} pass out of {len(entries)}")

        # Step 3: Get existing words
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        new_entries = [(w, pos) for w, pos in strict if w not in existing]
        print(f"New (not in DB): {len(new_entries)}")

        # Step 4: Load in batches
        batch_size = 500
        added = 0
        for i in range(0, len(new_entries), batch_size):
            batch = new_entries[i:i+batch_size]
            for word, pos in batch:
                session.add(DictionaryEntry(
                    word=word, lemma=word, part_of_speech=pos,
                    meaning="",
                    source_repository="thamizhi-morph",
                    source_file="tm_unique_nouns+verbs_strict",
                    confidence=0.80,
                    metadata_json={"license": "Apache-2.0"},
                ))
                existing.add(word)
            await session.commit()
            added += len(batch)

        r2 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        total = r2.scalar()
        print(f"Total dictionary entries: {total}")

        # Step 5: Show random sample for quality check
        r3 = await session.execute(text(
            "SELECT word, part_of_speech FROM dictionary "
            "WHERE source_repository='thamizhi-morph' "
            "ORDER BY RANDOM() LIMIT 40"
        ))
        rows = r3.fetchall()
        print(f"\nRandom sample of 40 loaded ThamizhiMorph entries:")
        print(f"{'#':<4} {'Word':<22} POS")
        print("-" * 32)
        for i, (w, p) in enumerate(rows, 1):
            print(f"{i:<4} {w:<22} {p}")

        # Step 6: Count by POS
        r4 = await session.execute(text(
            "SELECT part_of_speech, COUNT(*) FROM dictionary "
            "WHERE source_repository='thamizhi-morph' "
            "GROUP BY part_of_speech ORDER BY COUNT(*) DESC"
        ))
        print(f"\nBy POS:")
        for pos, count in r4.fetchall():
            print(f"  {pos}: {count}")

asyncio.run(clean_and_reload())
