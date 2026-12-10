"""Token Analyzer Engine - extracts morphological features from Tamil tokens."""
from __future__ import annotations
import time
import re
from app.engines.interfaces import ITokenAnalyzer, TokenFeatures
from app.core.logging import get_logger

logger = get_logger(__name__)

# Tamil vowels (uyir), consonants (mey), vowel-consonant combinations (uyirmey)
TAMIL_VOWELS = list("அஆஇஈஉஊஎஏஐஒஓஔ")
TAMIL_CONSONANTS = list("கங்சஞடணதநபமயரலவழளறன")

# Common Tamil suffixes organized by morphological category
SUFFIX_DATABASE: dict[str, list[str]] = {
    "plural": ["கள்", "கள"],
    "accusative": ["ஐ", "யை"],
    "dative": ["க்கு", "உக்கு", "வுக்கு"],
    "genitive": ["இன்", "அன்", "ஓன்"],
    "locative": ["இல்", "இலே", "ல்"],
    "ablative": ["இருந்து", "லிருந்து"],
    "instrumental": ["ஆல்", "ஆலே"],
    "tense_past": ["த்", "ந்த்", "ட்ட்"],
    "tense_present": ["கிற்", "கிரேன்"],
    "tense_future": ["வ்", "ப்"],
    "person_1sg": ["என்", "யேன்"],
    "person_2sg": ["அய்", "ஆய்"],
    "person_3sg_m": ["ஆன்", "வன்"],
    "person_3sg_f": ["ஆள்", "வள்"],
    "person_3sg_n": ["அது", "ஆது"],
    "person_pl": ["ஆர்கள்", "வர்கள்", "ஓம்"],
    "verbal_noun": ["அல்", "தல்", "கை"],
    "negative": ["ஆத", "இல்லை", "மாட்"],
}

# Common Tamil prefixes
PREFIX_DATABASE: list[str] = [
    "மா", "சு", "குன்று", "ஒரு", "பல", "நல்",
    "கொள்", "வை", "செய்", "தா", "போ",
]


class TokenAnalyzerEngine(ITokenAnalyzer):
    """
    Analyzes a Tamil token to extract:
    - prefixes and suffixes
    - probable part-of-speech
    - character classes (vowel, consonant, uyirmey)
    - agglutination level
    - possible root fragments
    - morphology metadata
    """

    async def analyze(self, word: str) -> TokenFeatures:
        start = time.perf_counter()
        logger.debug("analyzing_token", word=word)

        prefixes = self._extract_prefixes(word)
        suffixes, suffix_categories = self._extract_suffixes(word)
        char_classes = self._classify_chars(word)
        agglutination_level = len(suffixes)
        root_fragments = self._extract_root_fragments(word, prefixes, suffixes)
        probable_pos = self._infer_pos(suffix_categories, word)

        elapsed = (time.perf_counter() - start) * 1000

        features = TokenFeatures(
            word=word,
            normalized=word,
            prefixes=prefixes,
            suffixes=suffixes,
            probable_pos=probable_pos,
            word_length=len(word),
            char_classes=char_classes,
            agglutination_level=agglutination_level,
            root_fragments=root_fragments,
            morphology_metadata={
                "suffix_categories": suffix_categories,
                "execution_time_ms": elapsed,
            },
        )
        logger.debug("token_analysis_complete", pos=probable_pos, suffixes=suffixes)
        return features

    def _extract_prefixes(self, word: str) -> list[str]:
        found: list[str] = []
        for prefix in sorted(PREFIX_DATABASE, key=len, reverse=True):
            if word.startswith(prefix) and len(word) > len(prefix) + 1:
                found.append(prefix)
                break
        return found

    def _extract_suffixes(self, word: str) -> tuple[list[str], list[str]]:
        found_suffixes: list[str] = []
        found_categories: list[str] = []
        remaining = word
        for category, suffixes in SUFFIX_DATABASE.items():
            for suffix in sorted(suffixes, key=len, reverse=True):
                if remaining.endswith(suffix) and len(remaining) > len(suffix) + 1:
                    found_suffixes.append(suffix)
                    found_categories.append(category)
                    remaining = remaining[: -len(suffix)]
                    break
        return found_suffixes, found_categories

    def _classify_chars(self, word: str) -> list[str]:
        classes: list[str] = []
        for ch in word:
            if ch in TAMIL_VOWELS:
                classes.append("vowel")
            elif ch in TAMIL_CONSONANTS:
                classes.append("consonant")
            elif ch == "்":
                classes.append("pulli")
            else:
                classes.append("uyirmey")
        return classes

    def _extract_root_fragments(
        self, word: str, prefixes: list[str], suffixes: list[str]
    ) -> list[str]:
        fragment = word
        for p in prefixes:
            if fragment.startswith(p):
                fragment = fragment[len(p):]
        for s in suffixes:
            if fragment.endswith(s):
                fragment = fragment[: -len(s)]
        return [fragment] if fragment and fragment != word else []

    def _infer_pos(self, categories: list[str], word: str) -> str | None:
        if any(c in categories for c in ["tense_past", "tense_present", "tense_future"]):
            return "verb"
        if any(c in categories for c in ["plural", "accusative", "dative", "locative"]):
            return "noun"
        if "verbal_noun" in categories:
            return "verbal_noun"
        if any(c in categories for c in ["person_1sg", "person_2sg", "person_3sg_m",
                                          "person_3sg_f", "person_3sg_n"]):
            return "pronoun"
        return None
