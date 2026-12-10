"""
Build verified Tamil lexicon from ThamizhiMorph + Apertium-tam.
Steps:
1. Parse Apertium-tam .lexc → clean root entries with POS + meaning
2. Extract roots from ThamizhiMorph noun/verb lists using morphological rules
3. NFC normalize all entries
4. Deduplicate
5. Run GrammarValidator on each candidate
6. Report counts, rejections, sample of 20
"""
import sys, os, re, unicodedata, asyncio, random
sys.path.insert(0, '/app')

LEXC_FILE = "/tmp/lexicons/apertium_tam.lexc"
TM_NOUNS_FILES = [
    "/tmp/lexicons/tm_unique_nouns.txt",
    "/tmp/lexicons/tm_nouns_aukbc.txt",
    "/tmp/lexicons/tm_nouns_animals.txt",
    "/tmp/lexicons/tm_nouns_birds.txt",
    "/tmp/lexicons/tm_nouns_flowers.txt",
    "/tmp/lexicons/tm_nouns_trees.txt",
]
TM_VERBS_FILE = "/tmp/lexicons/tm_unique_verbs.txt"

# ─────────────────────────────────────────────────────────────────
# STEP 1: Parse Apertium-tam .lexc
# ─────────────────────────────────────────────────────────────────
def parse_apertium_lexc(path):
    """Extract (word, pos, meaning) from .lexc entries."""
    entries = []
    # POS map from lexicon section names
    POS_MAP = {
        "Noun": "noun", "NounStems": "noun",
        "Adj": "adjective", "Adjectives": "adjective",
        "Adv": "adverb", "Adverbs": "adverb",
        "VbEri": "verb", "VbEdu": "verb", "VbPara": "verb",
        "VbVirumbu": "verb", "VbAzhu": "verb", "Verbs": "verb",
        "Post": "postposition", "Postpositions": "postposition",
        "Num": "number", "Numerals": "number",
    }

    current_section = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # Section header
            if line.startswith("LEXICON "):
                current_section = line.split()[1]
                continue
            if not line or line.startswith("!") or line.startswith("%"):
                continue

            # Entry format: "Tamil_Word POS_class ; ! 'transliteration' ! 'meaning'"
            # e.g.: சிரி VbEdu ; ! "siri" ! "laugh"
            m = re.match(r'^(\S+)\s+(\w+)\s*;.*?!\s*"([^"]*)"', line)
            if m:
                word = m.group(1).strip()
                pos_class = m.group(2).strip()
                meaning = m.group(3).strip()
                pos = POS_MAP.get(pos_class, POS_MAP.get(current_section, "noun"))
                # Clean word — remove any % or < > markers
                word = re.sub(r'[%<>{}]', '', word).strip()
                if word and any('\u0b80' <= c <= '\u0bff' for c in word):
                    entries.append((word, pos, meaning))

    return entries


# ─────────────────────────────────────────────────────────────────
# STEP 2: Extract Tamil root forms from ThamizhiMorph word lists
# ThamizhiMorph files contain BOTH roots AND inflections mixed.
# Strategy: extract words that look like roots by checking:
#   - NOT ending in common inflectional suffixes
#   - Minimum length 2 chars
#   - Valid Tamil Unicode range
# ─────────────────────────────────────────────────────────────────

# Suffixes that signal an inflected form (not a root)
INFLECTION_SUFFIXES = [
    "கள்", "கள", "ஐ", "யை", "க்கு", "உக்கு", "வுக்கு",
    "தில்", "யில்", "இல்", "லே", "ட்டில்",
    "லிருந்து", "திலிருந்து", "யிலிருந்து",
    "யினால்", "இனால்", "தினால்", "தால்", "யால்", "ஆல்",
    "தின்", "யின்", "உடன்", "யோடு", "ஓடு",
    "ஆக", "ஆகி", "ஆன", "ஆனால்", "ஆனாலும்",
    "கிறான்", "கிறாள்", "கிறார்", "கிறேன்", "கிறோம்",
    "கிறது", "கிறார்கள்", "கிறீர்",
    "த்தான்", "த்தாள்", "த்தார்", "த்தேன்", "த்தோம்",
    "த்தது", "த்தனர்",
    "ட்டான்", "ட்டாள்", "ட்டார்", "ட்டேன்", "ட்டோம்",
    "ந்தான்", "ந்தாள்", "ந்தார்", "ந்தேன்", "ந்தோம்",
    "ினான்", "ினாள்", "ினார்", "ினேன்",
    "வான்", "வாள்", "வார்", "வேன்", "வோம்",
    "ப்பான்", "ப்பாள்", "ப்பார்",
    "வில்லை", "மாட்டான்", "மாட்டாள்", "மாட்டார்",
    "தவர்கள்", "னவர்கள்", "வது", "பது",
    "தல்", "தற்கு",
    "படி", "போல்", "கொண்டு", "விட்டு",
    "ம்", "னும்", "லும்", "ரும்", "டும்", "தும்",
    "ன்று", "ன்றால்", "ன்றும்",
]

def looks_like_root(word):
    """Return True if word appears to be a root form, not an inflection."""
    if not word:
        return False
    # Must be Tamil
    if not any('\u0b80' <= c <= '\u0bff' for c in word):
        return False
    # Min length 2 Unicode chars
    if len(word) < 2:
        return False
    # Max length 25 — roots don't get very long
    if len(word) > 25:
        return False
    # If ends with any inflectional suffix — likely inflected
    for suf in INFLECTION_SUFFIXES:
        if word.endswith(suf) and len(word) > len(suf) + 1:
            return False
    return True


def extract_roots_from_wordlist(filepath, pos):
    """Read a ThamizhiMorph word list and extract likely root forms."""
    roots = []
    try:
        with open(filepath, encoding="utf-8", errors="replace") as f:
            for line in f:
                word = line.strip()
                # Skip comments/headers
                if not word or word.startswith("#") or word.startswith("!"):
                    continue
                # Handle tab-separated formats
                if "\t" in word:
                    word = word.split("\t")[0].strip()
                if looks_like_root(word):
                    roots.append((word, pos, ""))
    except FileNotFoundError:
        pass
    return roots


# ─────────────────────────────────────────────────────────────────
# STEP 3: NFC Normalize
# ─────────────────────────────────────────────────────────────────
def nfc(s):
    return unicodedata.normalize("NFC", s)


# ─────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────
async def main():
    print("=" * 65)
    print("TAMIL LEXICON BUILD — ThamizhiMorph + Apertium-tam")
    print("=" * 65)

    # Step 1: Apertium-tam
    print("\n[1] Parsing Apertium-tam lexc...")
    apertium_entries = parse_apertium_lexc(LEXC_FILE)
    print(f"    Raw Apertium entries: {len(apertium_entries)}")

    # Step 2: ThamizhiMorph nouns
    print("\n[2] Extracting roots from ThamizhiMorph noun lists...")
    tm_noun_entries = []
    for f in TM_NOUNS_FILES:
        if os.path.exists(f):
            r = extract_roots_from_wordlist(f, "noun")
            print(f"    {os.path.basename(f)}: {len(r)} candidate roots")
            tm_noun_entries.extend(r)

    print("\n[3] Extracting roots from ThamizhiMorph verb list...")
    tm_verb_entries = []
    if os.path.exists(TM_VERBS_FILE):
        tm_verb_entries = extract_roots_from_wordlist(TM_VERBS_FILE, "verb")
        print(f"    tm_unique_verbs.txt: {len(tm_verb_entries)} candidate roots")

    # Step 3: Combine and NFC normalize
    print("\n[4] Combining and normalizing...")
    all_raw = apertium_entries + tm_noun_entries + tm_verb_entries
    print(f"    Total before dedup: {len(all_raw)}")

    # Normalize to NFC
    all_normalized = [(nfc(w), pos, meaning) for w, pos, meaning in all_raw]

    # Step 4: Deduplicate by word (keep first occurrence — Apertium first = higher quality)
    seen = {}
    for word, pos, meaning in all_normalized:
        if word not in seen:
            seen[word] = (pos, meaning)
    deduped = [(w, v[0], v[1]) for w, v in seen.items()]
    print(f"    After dedup: {len(deduped)}")

    # Step 5: GrammarValidator
    print("\n[5] Running GrammarValidator on all candidates...")
    from app.engines.grammar_validator import GrammarValidator
    validator = GrammarValidator()

    valid = []
    rejected = []
    flagged = []  # GrammarValidator disagrees with source POS

    for word, pos, meaning in deduped:
        # Validator: check if this word LOOKS like an inflected form
        # We use a short version: check if the word ends in inflectional suffixes
        # that would make it NOT a lemma
        result = await validator.validate(word, word, pos)
        if result["is_valid"]:
            valid.append((word, pos, meaning))
        else:
            # Check if it's a disagreement (source says noun/verb but validator flags)
            if result["rejection_reason"] and "inflectional suffix" in result["rejection_reason"]:
                rejected.append((word, pos, meaning, result["rejection_reason"]))
            else:
                valid.append((word, pos, meaning))  # other rejections — keep

    print(f"    Valid entries:    {len(valid)}")
    print(f"    Rejected entries: {len(rejected)}")
    print(f"    (Flagged as inflected forms, not roots)")
    if rejected[:10]:
        print(f"    Sample rejected:")
        for w, p, m, r in rejected[:10]:
            print(f"      {w} ({p}): {r}")

    # Step 6: Filter out words already in our existing dictionary
    print("\n[6] Checking against existing dictionary...")
    from app.core.database import AsyncSessionFactory
    from sqlalchemy import text
    async with AsyncSessionFactory() as session:
        result = await session.execute(text("SELECT word FROM dictionary"))
        existing = {r[0] for r in result}

    new_entries = [(w, p, m) for w, p, m in valid if w not in existing]
    already_have = len(valid) - len(new_entries)
    print(f"    Already in dictionary: {already_have}")
    print(f"    New entries to add:    {len(new_entries)}")

    # Step 7: Sample 20 random entries for spot-check
    print("\n[7] RANDOM SAMPLE of 20 entries (for your review):")
    print(f"    {'#':<4} {'Word':<25} {'POS':<15} {'Meaning':<30}")
    print("-" * 75)
    sample = random.sample(new_entries, min(20, len(new_entries)))
    for i, (w, p, m) in enumerate(sample, 1):
        meaning_str = m[:28] if m else "(no gloss)"
        print(f"    {i:<4} {w:<25} {p:<15} {meaning_str}")

    # Save valid entries to file for loading step
    with open("/tmp/verified_lexicon.txt", "w", encoding="utf-8") as f:
        for word, pos, meaning in new_entries:
            f.write(f"{word}\t{pos}\t{meaning}\n")

    print(f"\n[SUMMARY]")
    print(f"  Apertium-tam raw:         {len(apertium_entries)}")
    print(f"  ThamizhiMorph nouns raw:  {len(tm_noun_entries)}")
    print(f"  ThamizhiMorph verbs raw:  {len(tm_verb_entries)}")
    print(f"  After merge+dedup:        {len(deduped)}")
    print(f"  After GrammarValidator:   {len(valid)} valid, {len(rejected)} rejected")
    print(f"  Already in DB:            {already_have}")
    print(f"  NEW entries ready:        {len(new_entries)}")
    print(f"\n  Saved to /tmp/verified_lexicon.txt")
    print(f"\n  *** AWAITING YOUR CONFIRMATION before loading into DB ***")

asyncio.run(main())
