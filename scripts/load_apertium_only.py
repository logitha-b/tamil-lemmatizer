"""
Load ONLY the 384 Apertium-tam clean root entries.
These are verified root lemmas with POS + English gloss.
License: GPL v3 — acceptable for local/private use.
"""
import sys, os, re, unicodedata, asyncio
sys.path.insert(0, '/app')

LEXC_FILE = "/tmp/lexicons/apertium_tam.lexc"

POS_MAP = {
    "Noun": "noun", "NounStems": "noun",
    "Adj": "adjective", "Adjectives": "adjective",
    "Adv": "adverb", "Adverbs": "adverb",
    "VbEri": "verb", "VbEdu": "verb", "VbPara": "verb",
    "VbVirumbu": "verb", "VbAzhu": "verb", "Verbs": "verb",
    "Post": "postposition", "Postpositions": "postposition",
    "Num": "number", "Numerals": "number",
    "Determiners": "determiner",
}

def parse_apertium_lexc(path):
    entries = []
    current_section = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("LEXICON "):
                current_section = line.split()[1]
                continue
            if not line or line.startswith("!") or line.startswith("%"):
                continue
            # Format: Tamil_Word POS_class ; ! "transliteration" ! "meaning"
            m = re.match(r'^(\S+)\s+(\w+)\s*;.*?!\s*"([^"]*)"(?:\s*!\s*"([^"]*)")?', line)
            if m:
                word = m.group(1).strip()
                pos_class = m.group(2).strip()
                transliteration = m.group(3).strip()
                meaning = m.group(4).strip() if m.group(4) else ""
                pos = POS_MAP.get(pos_class, POS_MAP.get(current_section, "noun"))
                word = re.sub(r'[%<>{}]', '', word).strip()
                word = unicodedata.normalize("NFC", word)
                if word and any('\u0b80' <= c <= '\u0bff' for c in word):
                    entries.append((word, pos, meaning, transliteration))
    return entries

async def load():
    print("=== Loading Apertium-tam clean entries (Option A) ===\n")
    entries = parse_apertium_lexc(LEXC_FILE)
    print(f"Parsed from lexc: {len(entries)} entries")

    # Show full list for verification
    print(f"\n{'#':<4} {'Word':<25} {'POS':<15} {'Meaning':<30} Transliteration")
    print("-" * 85)
    for i, (w, p, m, t) in enumerate(entries, 1):
        print(f"{i:<4} {w:<25} {p:<15} {m:<30} {t}")

    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from sqlalchemy import select, text

    async with AsyncSessionFactory() as session:
        result = await session.execute(select(DictionaryEntry.word))
        existing = {r[0] for r in result}

        new_entries = []
        skipped = []
        for word, pos, meaning, transliteration in entries:
            if word in existing:
                skipped.append(word)
                continue
            new_entries.append(DictionaryEntry(
                word=word,
                lemma=word,        # root = lemma (self-mapping for root words)
                part_of_speech=pos,
                meaning=meaning if meaning else transliteration,
                source_repository="apertium-tam",
                source_file="apertium-tam.tam.lexc",
                confidence=0.98,   # Apertium entries are high-quality verified roots
                metadata_json={"transliteration": transliteration, "license": "GPL-3.0"},
            ))

        print(f"\n--- Load summary ---")
        print(f"Total parsed:        {len(entries)}")
        print(f"Already in DB:       {len(skipped)}")
        print(f"New to add:          {len(new_entries)}")

        if new_entries:
            session.add_all(new_entries)
            await session.commit()
            print(f"Loaded:              {len(new_entries)} entries")

        # Clear any stale memory for these words
        words = [e[0] for e in entries]
        for i in range(0, len(words), 50):
            batch = words[i:i+50]
            phs = ",".join(f"'{w}'" for w in batch)
            await session.execute(text(f"DELETE FROM transformation_memory WHERE word IN ({phs})"))
        await session.commit()

        result2 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        total = result2.scalar()
        print(f"Total dictionary entries now: {total}")

asyncio.run(load())
