"""TransformationMemory repository with cache analytics and linguistic validation."""
from __future__ import annotations
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.transformation_memory import TransformationMemory
from app.repositories.base import BaseRepository
from app.core.logging import get_logger

logger = get_logger(__name__)


def compute_path_hash(steps: list[dict]) -> str:
    path_str = json.dumps([s.get("rule_name") or s.get("rule") for s in steps], sort_keys=True)
    return hashlib.sha256(path_str.encode()).hexdigest()


@dataclass
class MemoryEntry:
    word: str
    lemma: str
    path_hash: str
    ordered_steps: list[dict]
    execution_count: int
    average_confidence: float
    last_used: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class TransformationMemoryRepository(BaseRepository[TransformationMemory]):
    def __init__(self, session: AsyncSession | None = None) -> None:
        if session is not None:
            super().__init__(TransformationMemory, session)
        else:
            self.session = None  # in-memory mode
        self._in_memory_store: dict[str, list[MemoryEntry]] = {}
        self.hits: int = 0
        self.misses: int = 0

    def get_cache_stats(self) -> dict:
        total = self.hits + self.misses
        return {
            "hits": self.hits,
            "misses": self.misses,
            "total_queries": total,
            "hit_rate": (self.hits / total) if total else 0.0,
            "cached_words_count": len(self._in_memory_store),
        }

    def reset_stats(self) -> None:
        self.hits = 0
        self.misses = 0

    def clear_memory(self) -> None:
        self._in_memory_store.clear()
        self.reset_stats()

    async def find_by_word(self, word: str) -> list[TransformationMemory | MemoryEntry]:
        if self.session is not None:
            try:
                stmt = (
                    select(TransformationMemory)
                    .where(TransformationMemory.word == word)
                    .order_by(TransformationMemory.execution_count.desc())
                )
                result = await self.session.execute(stmt)
                return list(result.scalars().all())
            except Exception as e:
                logger.debug("db_memory_query_failed_falling_back_to_in_memory", error=str(e))
        return list(self._in_memory_store.get(word, []))

    async def find_best_path(self, word: str) -> TransformationMemory | MemoryEntry | None:
        records = await self.find_by_word(word)
        if not records:
            self.misses += 1
            return None

        best = max(records, key=lambda r: r.average_confidence * r.execution_count)
        if best.average_confidence >= 0.70:
            self.hits += 1
            return best

        self.misses += 1
        return None

    async def record_successful_path(
        self,
        word: str,
        lemma: str,
        steps: list[dict],
        confidence: float,
        is_linguistically_valid: bool = True,
    ) -> TransformationMemory | MemoryEntry | None:
        # Avoid caching incorrect or low-confidence lemma predictions
        if confidence < 0.70 or not is_linguistically_valid:
            logger.debug("memory_recording_rejected_low_confidence", word=word, conf=confidence)
            return None

        # Prevent absurd or over-stemmed transformations (e.g. single letter lemmas from long words)
        if len(lemma) < 2 and len(word) > 3:
            logger.debug("memory_recording_rejected_overstem", word=word, lemma=lemma)
            return None

        path_hash = compute_path_hash(steps)

        # Database storage
        if self.session is not None:
            try:
                stmt = select(TransformationMemory).where(
                    TransformationMemory.word == word,
                    TransformationMemory.path_hash == path_hash,
                )
                result = await self.session.execute(stmt)
                existing = result.scalar_one_or_none()

                if existing:
                    n = existing.execution_count
                    existing.execution_count = n + 1
                    existing.average_confidence = (existing.average_confidence * n + confidence) / (n + 1)
                    existing.last_used = datetime.now(timezone.utc)
                    await self.session.flush()
                    return existing

                memory = TransformationMemory(
                    word=word,
                    lemma=lemma,
                    path_hash=path_hash,
                    ordered_steps=steps,
                    execution_count=1,
                    average_confidence=confidence,
                )
                return await self.create(memory)
            except Exception as e:
                logger.debug("db_memory_save_failed_using_in_memory", error=str(e))

        # In-memory storage
        entries = self._in_memory_store.setdefault(word, [])
        for entry in entries:
            if entry.path_hash == path_hash and entry.lemma == lemma:
                n = entry.execution_count
                entry.execution_count = n + 1
                entry.average_confidence = (entry.average_confidence * n + confidence) / (n + 1)
                entry.last_used = datetime.now(timezone.utc)
                return entry

        new_entry = MemoryEntry(
            word=word,
            lemma=lemma,
            path_hash=path_hash,
            ordered_steps=steps,
            execution_count=1,
            average_confidence=confidence,
        )
        entries.append(new_entry)
        return new_entry
