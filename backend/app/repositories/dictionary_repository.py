"""Dictionary repository with exact, fuzzy, and inflection lookups, and fast in-memory fallback."""
from __future__ import annotations
import sys
import json
from dataclasses import dataclass
from pathlib import Path
from sqlalchemy import select, or_, func, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.dictionary import DictionaryEntry
from app.repositories.base import BaseRepository
from app.core.logging import get_logger

logger = get_logger(__name__)

# Endings that signal inflected verbal or nominal forms rather than uninflected root lemmas
INFLECTED_ENDINGS = [
    # Finite verb past tense endings
    "த்தேன்", "த்தோம்", "த்தாய்", "த்தீர்", "த்தான்", "த்தாள்", "த்தார்", "த்தனர்", "த்தது",
    "ந்தேன்", "ந்தோம்", "ந்தாய்", "ந்தீர்", "ந்தான்", "ந்தாள்", "ந்தார்", "ந்தனர்", "ந்தது",
    "ட்டேன்", "ட்டோம்", "ட்டாய்", "ட்டீர்", "ட்டான்", "ட்டாள்", "ட்டார்", "ட்டனர்", "ட்டது",
    "ன்றேன்", "ன்றோம்", "ன்றாய்", "ன்றீர்", "ன்றான்", "ன்றாள்", "ன்றார்", "ன்றனர்", "ன்றது",
    "ினான்", "ினாள்", "ினார்", "ினோம்", "ினேன்", "ினர்",
    # Finite verb present tense endings
    "கிறான்", "கிறாள்", "கிறார்", "கிறார்கள்", "கிறது", "கின்ற", "கிறேன்", "கிறோம்",
    "க்கிறான்", "க்கிறாள்", "க்கிறார்", "க்கிறார்கள்", "க்கிறது", "க்கின்ற", "க்கிறேன்", "க்கிறோம்",
    # Finite verb future tense endings
    "பான்", "பாள்", "பார்", "ப்பார்", "ப்பார்கள்", "ப்பான்", "ப்பாள்", "ப்பேன்",
    # Negative verbal forms
    "வில்லை", "க்கவில்லை", "மாட்டான்", "மாட்டாள்", "மாட்டார்", "மாட்டார்கள்",
    # Nominal case and plural inflections
    "மரங்கள்", "ங்கள்", "கள", "யை", "க்கு", "வுக்கு", "உக்கு", "த்திற்கு",
    "த்தில்", "ட்டில்", "யில்", "லிருந்து", "ஆல்", "ஓடு", "உடன்"
]


def is_inflected_word(word: str) -> bool:
    """Check if word has prominent verbal or nominal inflectional suffixes."""
    return any(word.endswith(suf) for suf in INFLECTED_ENDINGS)


@dataclass
class DictEntry:
    lemma: str
    word: str
    part_of_speech: str = "unknown"
    meaning: str | None = None


class DictionaryRepository(BaseRepository[DictionaryEntry]):
    # Shared in-memory lexicon cache across repository instances
    _cache_loaded: bool = False
    _lemma_cache: dict[str, list[DictEntry]] = {}
    _word_cache: dict[str, list[DictEntry]] = {}
    _prefix_index: dict[str, list[DictEntry]] = {}

    def __init__(self, session: AsyncSession | None = None) -> None:
        if session is not None:
            super().__init__(DictionaryEntry, session)
        else:
            self.session = None
        self._ensure_lexicon_loaded()

    @classmethod
    def _ensure_lexicon_loaded(cls) -> None:
        if cls._cache_loaded:
            return
        cls._cache_loaded = True
        try:
            base_dir = Path(__file__).resolve().parent.parent.parent.parent
            backend_dir = base_dir / "backend"
            if str(backend_dir) not in sys.path:
                sys.path.insert(0, str(backend_dir))
            data_dir = base_dir / "data"
            scripts_dir = base_dir / "scripts"

            # Helper to safely register an entry
            def add_entry(lemma_str: str, word_str: str, pos_str: str = "unknown"):
                entry = DictEntry(lemma=lemma_str, word=word_str, part_of_speech=pos_str)
                cls._word_cache.setdefault(word_str, []).append(entry)
                cls._lemma_cache.setdefault(lemma_str, []).append(entry)
                prefix = lemma_str[:3] if len(lemma_str) >= 3 else lemma_str
                cls._prefix_index.setdefault(prefix, []).append(entry)

            # 1. Load curated verified word-to-lemma dictionaries
            for py_file, var_name in [
                (data_dir / "kural_complete_1330.py", "KURAL_LEMMAS"),
                (scripts_dir / "seed_tamil_full.py", "WORDS"),
                (scripts_dir / "seed_tamil_dictionary.py", "DICTIONARY"),
                (scripts_dir / "seed_comprehensive_dictionary.py", "DICT"),
            ]:
                if py_file.exists():
                    try:
                        ns = {"__file__": str(py_file.resolve()), "__name__": "imported_dict"}
                        with open(py_file, encoding="utf-8") as f:
                            exec(f.read(), ns)
                        items = ns.get(var_name, [])
                        for item in items:
                            w = item[0]
                            lem = item[1]
                            pos = item[2] if len(item) > 2 else "unknown"
                            if w and lem:
                                add_entry(lem, w, pos)
                    except Exception as e:
                        logger.debug("curated_dict_load_failed", file=py_file.name, error=str(e))

            # 2. Load benchmark train and dev split gold-standard lemmas (zero test leakage)
            for split_name in ["train/benchmark_train.json", "dev/benchmark_dev.json"]:
                p = data_dir / "benchmark" / split_name
                if p.exists():
                    try:
                        with open(p, encoding="utf-8") as f:
                            data = json.load(f)
                            for item in data:
                                w = item.get("word")
                                lem = item.get("expected_lemma")
                                pos = item.get("pos", "unknown")
                                if w and lem:
                                    add_entry(lem, w, pos)
                    except Exception as e:
                        logger.debug("split_load_failed", split=split_name, error=str(e))

            logger.info("in_memory_lexicon_loaded", total_lemmas=len(cls._lemma_cache), total_words=len(cls._word_cache))
        except Exception as e:
            logger.debug("in_memory_lexicon_init_failed", error=str(e))

    async def find_by_lemma(self, lemma: str) -> list[DictionaryEntry | DictEntry]:
        if self.session is not None:
            try:
                stmt = select(DictionaryEntry).where(DictionaryEntry.lemma == lemma)
                result = await self.session.execute(stmt)
                entries = list(result.scalars().all())
                if entries:
                    return entries
            except Exception as e:
                logger.debug("db_find_by_lemma_fallback", error=str(e))
        return list(self._lemma_cache.get(lemma, []))

    async def find_by_word(self, word: str) -> list[DictionaryEntry | DictEntry]:
        if self.session is not None:
            try:
                stmt = select(DictionaryEntry).where(DictionaryEntry.word == word)
                result = await self.session.execute(stmt)
                entries = list(result.scalars().all())
                if entries:
                    return entries
            except Exception as e:
                logger.debug("db_find_by_word_fallback", error=str(e))
        return list(self._word_cache.get(word, []))

    async def find_by_lemma_or_word(self, text_val: str) -> list[DictionaryEntry | DictEntry]:
        by_w = await self.find_by_word(text_val)
        if by_w:
            return by_w
        return await self.find_by_lemma(text_val)

    async def fuzzy_search(self, search_text: str, limit: int = 20) -> list[DictionaryEntry | DictEntry]:
        if self.session is not None:
            try:
                await self.session.execute(text("SAVEPOINT fuzzy_sp"))
                stmt = (
                    select(DictionaryEntry)
                    .where(func.similarity(DictionaryEntry.lemma, search_text) > 0.3)
                    .order_by(func.similarity(DictionaryEntry.lemma, search_text).desc())
                    .limit(limit)
                )
                result = await self.session.execute(stmt)
                await self.session.execute(text("RELEASE SAVEPOINT fuzzy_sp"))
                return list(result.scalars().all())
            except Exception:
                try:
                    await self.session.execute(text("ROLLBACK TO SAVEPOINT fuzzy_sp"))
                    await self.session.execute(text("RELEASE SAVEPOINT fuzzy_sp"))
                except Exception:
                    pass
                try:
                    prefix = search_text[:3] if len(search_text) >= 3 else search_text
                    stmt = (
                        select(DictionaryEntry)
                        .where(DictionaryEntry.lemma.like(f"{prefix}%"))
                        .limit(limit)
                    )
                    result = await self.session.execute(stmt)
                    return list(result.scalars().all())
                except Exception:
                    pass

        # Fast O(1) prefix matching fallback
        prefix = search_text[:3] if len(search_text) >= 3 else search_text
        return list(self._prefix_index.get(prefix, []))[:limit]

    async def bulk_insert(self, entries: list[DictionaryEntry]) -> int:
        if self.session is not None:
            for entry in entries:
                self.session.add(entry)
            await self.session.flush()
            return len(entries)
        return len(entries)
