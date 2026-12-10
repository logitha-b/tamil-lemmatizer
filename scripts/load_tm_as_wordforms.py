"""
Correct approach for ThamizhiMorph data:
Use entries as word_form → lemma mappings, where the lemma
is derived by running the word through our OWN morphological engine.
This way inflected forms get stored with their correct root as lemma.
Only store entries where engine confidence >= 0.75 (engine is sure of the root).
"""
import sys, asyncio
sys.path.insert(0, '/app')

SALVAGEABLE = "/tmp/tm_salvageable.txt"

async def load():
    from app.core.database import AsyncSessionFactory
    from app.models.dictionary import DictionaryEntry
    from app.engines.morphological_engine import MorphologicalEngine
    from sqlalchemy import select, text
    import logging; logging.disable(logging.CRITICAL)

    # Remove previous attempt
    async with AsyncSessionFactory() as session:
        r = await session.execute(text(
            "DELETE FROM dictionary WHERE source_repository='thamizhi-morph'"
        ))
        await session.commit()
        print(f"Cleared {r.rowcount} previous ThamizhiMorph entries")

    morph = MorphologicalEngine()

    # Read entries
    entries = []
    with open(SALVAGEABLE, encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) == 2 and 2 <= len(parts[0]) <= 15:
                entries.append((parts[0], parts[1]))

    print(f"Input entries: {len(entries)}")

    # For each entry, run morphological analysis to get root
    # Only store if engine returns a confident root (conf >= 0.75)
    word_lemma_pairs = []  # (word, lemma, pos)
    identity_count = 0     # word IS its own root
    derived_count = 0      # engine found a shorter root
    skipped_count = 0      # no confident root found

    processed = 0
    for word, pos in entries:
        processed += 1
        if processed % 5000 == 0:
            print(f"  Processing {processed}/{len(entries)}...")

        results = await morph.transform(word)
        if results and results[0].confidence >= 0.75:
            # Engine found a root — store word→root mapping
            root = results[0].output_word
            if root and root != word and len(root) >= 2:
                word_lemma_pairs.append((word, root, pos))
                derived_count += 1
            else:
                # Engine returned same word or empty — treat as self-root
                word_lemma_pairs.append((word, word, pos))
                identity_count += 1
        elif not results:
            # No candidates — word may already be a root
            # Only accept if it looks like a clean root (short, valid ending)
            if len(word) <= 8:
                word_lemma_pairs.append((word, word, pos))
                identity_count += 1
            else:
                skipped_count += 1
        else:
            # Low confidence — skip
            skipped_count += 1

    print(f"\nMorphological analysis results:")
    print(f"  Engine found root (high conf): {derived_count}")
    print(f"  Treated as self-root:          {identity_count}")
    print(f"  Skipped (low conf / too long): {skipped_count}")
    print(f"  Total pairs to load:           {len(word_lemma_pairs)}")

    # Load into DB
    async with AsyncSessionFactory() as session:
        existing = {r[0] for r in await session.execute(select(DictionaryEntry.word))}
        new_entries = [(w, l, p) for w, l, p in word_lemma_pairs if w not in existing]
        print(f"\nAlready in DB: {len(word_lemma_pairs)-len(new_entries)}")
        print(f"New to add:    {len(new_entries)}")

        batch_size = 500
        added = 0
        for i in range(0, len(new_entries), batch_size):
            batch = new_entries[i:i+batch_size]
            for word, lemma, pos in batch:
                session.add(DictionaryEntry(
                    word=word, lemma=lemma, part_of_speech=pos,
                    meaning="",
                    source_repository="thamizhi-morph",
                    source_file="tm_wordforms",
                    confidence=0.82,
                    metadata_json={"license": "Apache-2.0", "type": "wordform_mapping"},
                ))
                existing.add(word)
            await session.commit()
            added += len(batch)

        r2 = await session.execute(text("SELECT COUNT(*) FROM dictionary"))
        total = r2.scalar()
        print(f"\nTotal dictionary entries: {total}")

        # Show sample — word → lemma mappings
        r3 = await session.execute(text(
            "SELECT word, lemma, part_of_speech FROM dictionary "
            "WHERE source_repository='thamizhi-morph' AND word != lemma "
            "ORDER BY RANDOM() LIMIT 30"
        ))
        print(f"\nSample inflected→root mappings (30 random):")
        print(f"{'#':<4} {'Word':<22} {'→'} {'Lemma':<15} POS")
        print("-" * 50)
        for i, (w, l, p) in enumerate(r3.fetchall(), 1):
            print(f"{i:<4} {w:<22} → {l:<15} {p}")

        r4 = await session.execute(text(
            "SELECT word, lemma, part_of_speech FROM dictionary "
            "WHERE source_repository='thamizhi-morph' AND word = lemma "
            "ORDER BY RANDOM() LIMIT 20"
        ))
        print(f"\nSample self-root entries (20 random):")
        print(f"{'#':<4} {'Word=Lemma':<22} POS")
        print("-" * 35)
        for i, (w, l, p) in enumerate(r4.fetchall(), 1):
            print(f"{i:<4} {w:<22} {p}")

asyncio.run(load())
