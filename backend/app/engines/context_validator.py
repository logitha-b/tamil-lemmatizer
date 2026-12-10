"""
Context Validation Engine — Hierarchical n-gram and sentence-level context scoring.
Supports:
1. Left & right directional bigram context
2. Trigram context (w_{i-1}, candidate, w_{i+1})
3. Sentence-level topical / semantic context
4. Disambiguation of ambiguous Tamil words (e.g., படி, மாலை, ஆறு, கல்)
5. Robust fallback to neutral score when context is unavailable
6. Configurable ablation modes ('none', 'bigram', 'trigram', 'sentence', 'hierarchical')
"""
from __future__ import annotations
import time
import re
from pathlib import Path
from collections import defaultdict
from app.core.logging import get_logger

logger = get_logger(__name__)


# Contextual lexical knowledge for prominent ambiguous Tamil words
AMBIGUOUS_TAMIL_SENSES: dict[str, list[dict]] = {
    "படி": [
        {
            "pos": "VERB",
            "meaning": "to read / study",
            "keywords": {"புத்தகம்", "பாடம்", "நூல்", "தேர்வு", "பள்ளி", "கல்லூரி", "மாணவன்", "மாணவி", "மாணவர்கள்", "வாசி", "கற்பனை", "நூலகம்", "ஆசிரியர்"},
            "boost": 0.88,
        },
        {
            "pos": "NOUN",
            "meaning": "step / measure",
            "keywords": {"அரிசி", "தானியம்", "அள", "அளவை", "படி", "ஏறு", "வாசல்", "மாடி", "நிலை"},
            "boost": 0.85,
        },
    ],
    "மாலை": [
        {
            "pos": "NOUN_TIME",
            "meaning": "evening",
            "keywords": {"காலை", "இரவு", "பகல்", "நேரம்", "சூரியன்", "மறை", "காற்று", "இருள்", "சாயங்காலம்", "நேரத்தில்"},
            "boost": 0.88,
        },
        {
            "pos": "NOUN_OBJECT",
            "meaning": "garland",
            "keywords": {"மலர்", "பூ", "பூக்கள்", "கழுத்து", "கோயில்", "கடவுள்", "திருமணம்", "அணி", "சூட்டு"},
            "boost": 0.88,
        },
    ],
    "ஆறு": [
        {
            "pos": "NOUN_RIVER",
            "meaning": "river",
            "keywords": {"நீர்", "காவிரி", "கங்கை", "ஓடு", "வெள்ளம்", "குளி", "அணை", "படுகை", "நீரோடை", "பெருக்கெடுத்து"},
            "boost": 0.90,
        },
        {
            "pos": "NUM",
            "meaning": "six (numeral)",
            "keywords": {"மனிதர்கள்", "பேர்", "நாட்கள்", "புத்தகங்கள்", "ரூபாய்", "எண்ணிக்கை", "நபர்கள்", "மாதங்கள்"},
            "boost": 0.88,
        },
    ],
    "கல்": [
        {
            "pos": "NOUN",
            "meaning": "stone",
            "keywords": {"சுவர்", "கட்டிடம்", "தரை", "எறி", "உடை", "பாறை", "மணல்", "வீடு"},
            "boost": 0.85,
        },
        {
            "pos": "VERB",
            "meaning": "to learn / study",
            "keywords": {"கல்வி", "கற்றல்", "ஆசிரியர்", "அறிவு", "நூல்"},
            "boost": 0.85,
        },
    ]
}


class ContextValidator:
    """
    Hierarchical context validation engine.
    Levels:
    - Level 1: Trigram Co-occurrence (w_{i-1}, cand, w_{i+1})
    - Level 2: Directional Bigram Co-occurrence (w_{left}, cand) & (cand, w_{right})
    - Level 3: Sentence-level Topical Affinity & Ambiguity Resolution
    - Level 4: Graceful neutral fallback (0.50)
    """

    def __init__(self, corpus_repository=None, mode: str = "hierarchical") -> None:
        self._corpus_repo = corpus_repository
        self.mode = mode  # 'none', 'bigram', 'trigram', 'sentence', 'hierarchical'
        self._local_bigrams: dict[tuple[str, str], int] = defaultdict(int)
        self._local_trigrams: dict[tuple[str, str, str], int] = defaultdict(int)
        self._load_local_ngrams()

    def set_mode(self, mode: str) -> None:
        """Set evaluation ablation mode."""
        self.mode = mode

    def _load_local_ngrams(self) -> None:
        """Load built-in statistical n-grams from training treebank if present."""
        try:
            train_path = Path("data/benchmark/train/benchmark_train.json")
            if train_path.exists():
                import json
                with open(train_path, encoding="utf-8") as f:
                    data = json.load(f)
                for item in data[:3000]:  # index high-frequency items
                    words = item.get("sentence_context", "").replace(".", "").split()
                    for i in range(len(words) - 1):
                        self._local_bigrams[(words[i], words[i+1])] += 1
                    for i in range(len(words) - 2):
                        self._local_trigrams[(words[i], words[i+1], words[i+2])] += 1
        except Exception as e:
            logger.debug("local_ngrams_load_skipped", error=str(e))

    async def validate(
        self,
        candidate: str,
        context_words: list[str] | None = None,
        left_words: list[str] | None = None,
        right_words: list[str] | None = None,
        sentence: str | None = None,
    ) -> dict:
        start = time.perf_counter()

        # Mode 'none': ablation baseline with zero context influence
        if self.mode == "none":
            elapsed = (time.perf_counter() - start) * 1000
            return {
                "candidate": candidate,
                "context_score": 0.50,
                "evidence": "Context evaluation disabled (ablation mode)",
                "level": "none",
                "execution_time_ms": elapsed,
            }

        # Normalize context representations
        left = left_words or []
        right = right_words or []
        if not left and not right and context_words:
            # If a flat list is given, split around middle
            half = len(context_words) // 2
            left = context_words[:half]
            right = context_words[half:]

        all_context = left + right + (context_words or [])
        sent_text = sentence or " ".join(all_context)

        # Fallback if entirely empty
        if not all_context and not sent_text:
            elapsed = (time.perf_counter() - start) * 1000
            return {
                "candidate": candidate,
                "context_score": 0.50,
                "evidence": "No contextual words available (fallback)",
                "level": "fallback",
                "execution_time_ms": elapsed,
            }

        # Level 1: Trigram Context (if enabled)
        if self.mode in ("trigram", "hierarchical"):
            if left and right:
                trigram = (left[-1], candidate, right[0])
                if trigram in self._local_trigrams:
                    freq = self._local_trigrams[trigram]
                    score = min(0.95, 0.85 + freq * 0.05)
                    elapsed = (time.perf_counter() - start) * 1000
                    return {
                        "candidate": candidate,
                        "context_score": score,
                        "evidence": f"Exact trigram co-occurrence ({left[-1]}, {candidate}, {right[0]})",
                        "level": "trigram",
                        "execution_time_ms": elapsed,
                    }

        # Level 2: Directional Bigram Context (if enabled)
        if self.mode in ("bigram", "hierarchical"):
            bigram_scores = []
            if left:
                l_bg = (left[-1], candidate)
                if l_bg in self._local_bigrams:
                    bigram_scores.append(min(0.90, 0.75 + self._local_bigrams[l_bg] * 0.05))
            if right:
                r_bg = (candidate, right[0])
                if r_bg in self._local_bigrams:
                    bigram_scores.append(min(0.90, 0.75 + self._local_bigrams[r_bg] * 0.05))

            # Check DB corpus repo if available
            if not bigram_scores and self._corpus_repo is not None:
                for neighbor in (left[-1:] + right[:1]):
                    freq_entry = await self._corpus_repo.get_bigram_frequency(candidate, neighbor)
                    if freq_entry:
                        bigram_scores.append(min(0.92, freq_entry.normalized_frequency * 10))

            if bigram_scores:
                avg_bg = sum(bigram_scores) / len(bigram_scores)
                elapsed = (time.perf_counter() - start) * 1000
                return {
                    "candidate": candidate,
                    "context_score": avg_bg,
                    "evidence": f"Directional bigram evidence (mean score: {avg_bg:.2f})",
                    "level": "bigram",
                    "execution_time_ms": elapsed,
                }

        # Level 3: Sentence-level Semantic / Topical Disambiguation
        if self.mode in ("sentence", "hierarchical"):
            # Check ambiguous words dictionary
            if candidate in AMBIGUOUS_TAMIL_SENSES:
                senses = AMBIGUOUS_TAMIL_SENSES[candidate]
                sent_words = set(re.findall(r"[\u0B80-\u0BFF]+", sent_text))
                for sense in senses:
                    overlap = sent_words.intersection(sense["keywords"])
                    if overlap:
                        elapsed = (time.perf_counter() - start) * 1000
                        return {
                            "candidate": candidate,
                            "context_score": sense["boost"],
                            "evidence": f"Sentence disambiguation for '{candidate}' ({sense['meaning']}) via keywords {list(overlap)}",
                            "level": "sentence_disambiguation",
                            "execution_time_ms": elapsed,
                        }

            # General sentence topic coherence
            if sent_text:
                sent_words = set(re.findall(r"[\u0B80-\u0BFF]+", sent_text))
                # If candidate or root appears in sentence
                if candidate in sent_words:
                    elapsed = (time.perf_counter() - start) * 1000
                    return {
                        "candidate": candidate,
                        "context_score": 0.70,
                        "evidence": "Sentence-level intra-sentential token coherence",
                        "level": "sentence",
                        "execution_time_ms": elapsed,
                    }

        # Level 4: Neutral fallback
        elapsed = (time.perf_counter() - start) * 1000
        return {
            "candidate": candidate,
            "context_score": 0.50,
            "evidence": "Neutral fallback: no specific n-gram or topical trigger",
            "level": "fallback",
            "execution_time_ms": elapsed,
        }
