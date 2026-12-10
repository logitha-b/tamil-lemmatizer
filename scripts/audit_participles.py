"""
Audit 8,868 ThamizhiMorph entries for adverbial/relative participle forms
that were incorrectly classified as roots.
These are the forms causing CAT3 regression.
"""
import sys, asyncio, unicodedata
sys.path.insert(0, '/app')

# Participle suffixes that were NOT in the original filter
# These are non-finite verb forms — NOT roots
PARTICIPLE_SUFFIXES = [
    # Adverbial participles (வினையெச்சம்) — end in vowel/conjunct
    "ந்து", "ட்டு", "த்து", "ண்டு", "ல்து",
    "ிய", "ிட", "ிவிட", "ிக்க", "ிரு",
    # Relative participles (பெயரெச்சம்)
    "ிய", "ந்த", "ட்ட", "த்த", "ண்ட",
    "ன்ற", "கின்ற", "கிற", "வரும்", "கும்",
    # Conditional / other non-finite
    "ால்", "ாத", "ாமல்", "ாமை", "ாது",
    # Negative participles
    "ாத", "ாமல்",
    # Modal forms that are NOT roots
    "வேண்டும்", "லாம்", "லாமோ", "வேண்டாம்",
    # Common verb+particle combos that look like roots but aren't
    "ிவிடு", "ிவர", "ிவந்த", "ிக்கொண்ட",
]

async def audit():
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text

    async with AsyncSessionFactory() as session:
        # Get all ThamizhiMorph entries
        r = await session.execute(text(
            "SELECT word, lemma, part_of_speech FROM dictionary WHERE source_repository = 'thamizhi-morph'"
        ))
        entries = r.fetchall()
        print(f"Total ThamizhiMorph entries: {len(entries)}")

        flagged = []
        clean = []

        for word, lemma, pos in entries:
            is_participle = False
            matched_suf = None
            for suf in PARTICIPLE_SUFFIXES:
                if word.endswith(suf) and len(word) > len(suf) + 1:
                    is_participle = True
                    matched_suf = suf
                    break
            if is_participle:
                flagged.append((word, lemma, pos, matched_suf))
            else:
                clean.append((word, lemma, pos))

        print(f"Participle/non-root forms flagged: {len(flagged)}")
        print(f"Clean root entries: {len(clean)}")
        print(f"Flagged fraction: {100*len(flagged)//len(entries)}%")

        print(f"\nTop 30 flagged entries:")
        for w, l, p, s in flagged[:30]:
            print(f"  {w} (suffix={s}) pos={p}")

        # Show which suffixes matched most
        from collections import Counter
        suf_counts = Counter(s for _,_,_,s in flagged)
        print(f"\nTop suffix patterns causing false positives:")
        for suf, count in suf_counts.most_common(15):
            print(f"  {suf}: {count}")

        # Save flagged IDs for removal/tagging
        flagged_words = [w for w,_,_,_ in flagged]
        print(f"\nFlagged words saved: {len(flagged_words)}")

        return flagged_words, len(entries)

flagged_words, total = asyncio.run(audit())
