"""Morphological Transformation Engine — Comprehensive Tamil suffix stripping with stem restoration."""
from __future__ import annotations
import time
import re
from abc import ABC, abstractmethod
from app.engines.interfaces import IMorphologicalEngine, MorphResult
from app.core.logging import get_logger

logger = get_logger(__name__)


class MorphStrategy(ABC):
    name: str = "base"

    @abstractmethod
    def apply(self, word: str) -> list[MorphResult]: ...


class SuffixStrippingStrategy(MorphStrategy):
    """Strip nominal case/plural/derivational suffixes and restore stem."""
    name = "suffix_stripping"

    # (suffix, stem_fix_pattern, stem_fix_replacement, confidence)
    # stem_fix_pattern: regex on remaining stem after stripping suffix
    # stem_fix_replacement: what to replace the match with
    # If stem_fix_pattern == "" and stem_fix_replacement != "" → append to stem
    RULES: list[tuple[str, str, str, float]] = [
        # ── Plural ─────────────────────────────────────────────────────
        # மரங்கள் → மரம் (ங்→ம்), புத்தகங்கள் → புத்தகம்
        ("கள்",       "ங்$",     "ம்",   0.90),
        ("கள்",       "ர்$",     "ர்",   0.85),   # மாணவர்கள் → மாணவர்
        ("கள்",       "",        "",     0.75),
        ("கள",        "ங்$",     "ம்",   0.87),
        ("கள",        "",        "",     0.72),
        # ── Accusative ─────────────────────────────────────────────────
        ("யை",        "",        "",     0.80),
        ("ஐ",         "த்த$",   "ம்",   0.82),
        ("ஐ",         "",        "",     0.76),
        # ── Dative ─────────────────────────────────────────────────────
        ("க்கு",      "த்த$",   "ம்",   0.84),
        ("க்கு",      "ட்டு$",  "டு",   0.92),   # வீட்டுக்கு → வீடு
        ("க்கு",      "ட்ட$",   "டு",   0.82),
        ("க்கு",      "",        "",     0.76),
        ("உக்கு",     "ட்டு$",  "டு",   0.90),
        ("உக்கு",     "",        "",     0.74),
        ("வுக்கு",    "",        "",     0.74),
        # ── Locative ───────────────────────────────────────────────────
        ("ட்டில்",    "",        "டு",   0.90),   # வீட்டில் → வீ+டு=வீடு
        ("தில்",      "த்$",    "ம்",   0.84),
        ("தில்",      "",        "",     0.76),
        ("யில்",      "",        "",     0.76),
        ("இல்",       "த்த$",   "ம்",   0.82),
        ("இல்",       "ட்ட$",   "டு",   0.80),
        ("இல்",       "",        "",     0.74),
        ("இலே",       "",        "",     0.70),
        ("ல்",        "ட்ட$",   "டு",   0.80),
        ("ல்",        "த்த$",   "ம்",   0.78),
        # ── Ablative ───────────────────────────────────────────────────
        ("லிருந்து",  "ட்டி$",  "டு",   0.92),   # வீட்டிலிருந்து → வீடு
        ("லிருந்து",  "த்$",    "ம்",   0.88),   # நகரத்திலிருந்து → நகரம்
        ("லிருந்து",  "ல்$",    "ல்",   0.86),   # கடலிலிருந்து → கடல்
        ("லிருந்து",  "ய்$",    "ய்",   0.84),
        ("லிருந்து",  "",        "",     0.82),
        ("திலிருந்து","த்$",    "ம்",   0.88),
        ("திலிருந்து","",        "",     0.82),
        ("யிலிருந்து","",        "",     0.86),   # பள்ளியிலிருந்து → பள்ளி
        ("இலிருந்து", "",        "",     0.80),
        ("இருந்து",   "",        "",     0.72),
        # ── Instrumental ───────────────────────────────────────────────
        ("யினால்",    "",        "",     0.88),   # தீயினால் → தீ, நாவினால் → நா
        ("இனால்",     "",        "",     0.86),
        ("தினால்",    "த்$",    "ம்",   0.84),   # மரத்தினால் → மரம்
        ("தால்",      "த்$",    "ம்",   0.80),
        ("யால்",      "",        "",     0.76),
        ("ஆல்",       "",        "",     0.74),
        # ── Genitive ───────────────────────────────────────────────────
        ("தின்",      "த்$",    "ம்",   0.80),
        ("யின்",      "",        "",     0.76),
        ("உடைய",      "",        "",     0.74),
        # ── Sociative ──────────────────────────────────────────────────
        ("யோடு",      "",        "",     0.74),
        ("உடன்",      "",        "",     0.72),
        ("யுடன்",     "",        "",     0.72),
        ("ஓடு",       "",        "",     0.70),
        # ── Benefactive / Dative ──────────────────────────────────────
        # காமத்திற்கு → காமம் : strip திற்கு → காமத் → த்$→ம் → காமம்
        ("த்திற்கு",  "த்$",    "ம்",   0.92),   # காமத்திற்கு → காமம்
        ("திற்கு",    "த்$",    "ம்",   0.88),
        ("திற்கு",    "",        "",     0.76),
        ("யிற்கு",    "",        "",     0.74),
        ("கிற்கு",    "",        "",     0.72),
        ("றிற்கு",    "",        "",     0.70),
        # ── Comitative / other ─────────────────────────────────────────
        ("ஆக",        "",        "",     0.70),   # adverb marker
        ("ஆகி",       "",        "",     0.68),
        ("ஆன",        "",        "",     0.70),   # adjective suffix
        ("ஆய்",       "",        "",     0.68),
        ("என",        "",        "",     0.65),
        # ── Emphatic -உம் suffix ────────────────────────────────────────
        # யாவரும் → யாவர், எவரும் → எவர், யாண்டும் → யாண்டு
        ("ரும்",      "ர்$",     "ர்",   0.82),   # யாவரும் → யாவர்
        ("லும்",      "",        "",     0.76),   # எல்லாரும்-type
        ("னும்",      "",        "",     0.74),   # அவனும் → அவன்
        ("ளும்",      "",        "",     0.74),   # அவளும் → அவள்
        ("தும்",      "",        "",     0.72),
        ("டும்",      "",        "",     0.70),
        ("ஏ",         "",        "",     0.65),   # emphasis
        # ── Verbal particles / deriv. ──────────────────────────────────
        ("தெல்லாம்",  "த்$",    "த்து", 0.86),   # எழுத்தெல்லாம் → எழுத்து
        ("எல்லாம்",   "த்த$",   "த்து", 0.84),
        ("எல்லாம்",   "ங்$",    "ம்",   0.82),
        ("எல்லாம்",   "",        "",     0.70),
        # ── Tamil classical suffixes ───────────────────────────────────
        ("கண்",       "",        "",     0.68),   # locative (classical)
        ("கட்கு",     "",        "",     0.68),   # dative plural (classical)
        # Classical emphasis/discourse particles — முதற்றே → முதல்
        # முதற்றே: strip ற்றே → முத, then append ல் → முதல்
        ("ற்றே",      "",       "ல்",   0.88),   # முதல் sandhi form
        ("த்தே",      "த்$",    "து",   0.82),
        ("ன்றே",      "",       "",     0.75),
        ("ரே",        "",       "",     0.68),
        ("வே",        "",       "",     0.66),
        ("ஏ",         "",       "",     0.64),   # emphasis particle
    ]

    def apply(self, word: str) -> list[MorphResult]:
        results: list[MorphResult] = []
        seen: set[str] = set()
        for suffix, fix_pattern, fix_replacement, confidence in self.RULES:
            if word.endswith(suffix) and len(word) > len(suffix) + 1:
                stem = word[: -len(suffix)]
                if fix_pattern:
                    try:
                        stem = re.sub(fix_pattern, fix_replacement, stem)
                    except re.error:
                        pass
                elif fix_replacement:
                    stem = stem + fix_replacement
                if stem and stem not in seen:
                    seen.add(stem)
                    results.append(MorphResult(
                        input_word=word, output_word=stem,
                        strategy=self.name, confidence=confidence,
                        rule_applied=f"strip_{suffix}",
                    ))
        return results


class PluralReductionStrategy(SuffixStrippingStrategy):
    """Specific strategy for plural reduction without stem alteration."""
    name = "plural_reduction"
    RULES = [
        ("கள்", "", "", 0.75),
        ("கள", "", "", 0.72),
    ]


class TenseNormalizationStrategy(MorphStrategy):
    """Remove verbal tense+agreement suffixes and restore verb root."""
    name = "tense_normalization"

    RULES: list[tuple[str, str, str, float]] = [
        # ── Present tense ──────────────────────────────────────────────
        # படிக்கிறாள் → படி (strip க்கிறாள், then க்$→"")
        ("க்கிறார்கள்",  "க்$",  "",    0.91),  # பார்க்கிறார்கள் → பார்
        ("க்கிறான்",     "க்$",  "",    0.90),
        ("க்கிறாள்",     "க்$",  "",    0.90),
        ("க்கிறது",      "க்$",  "",    0.90),
        ("க்கிறார்",     "க்$",  "",    0.90),
        ("க்கிறார்கள்",  "க்$",  "",    0.90),
        ("க்கிறேன்",     "க்$",  "",    0.89),
        ("க்கிறோம்",     "க்$",  "",    0.88),
        ("க்கிறீர்கள்",  "க்$",  "",    0.86),
        ("க்கிறீர்",     "க்$",  "",    0.86),
        ("க்கிறாய்",     "க்$",  "",    0.86),
        ("கிறான்",       "",     "",    0.88),
        ("கிறாள்",       "",     "",    0.88),
        ("கிறது",        "",     "",    0.88),
        ("கிறார்",       "",     "",    0.88),
        ("கிறார்கள்",    "",     "",    0.87),
        ("கிறேன்",       "",     "",    0.87),
        ("கிறோம்",       "",     "",    0.85),
        ("கிறீர்கள்",    "",     "",    0.84),
        ("கிறீர்",       "",     "",    0.84),
        ("கிறாய்",       "",     "",    0.84),

        # ── Past: irregular செல் form ──────────────────────────────────
        ("ன்றான்",   "ச்செ$|செ$",  "செல்",  0.87),
        ("ன்றாள்",   "ச்செ$|செ$",  "செல்",  0.87),
        ("ன்றார்",   "ச்செ$|செ$",  "செல்",  0.86),
        ("ன்றனர்",   "ச்செ$|செ$",  "செல்",  0.85),
        ("ன்றது",    "ச்செ$|செ$",  "செல்",  0.85),
        ("ன்றேன்",   "ச்செ$|செ$",  "செல்",  0.85),
        ("ன்றோம்",   "ச்செ$|செ$",  "செல்",  0.84),

        # ── Past: doubled த்த (படித்தான் → படி, பார்த்தான் → பார்) ───
        ("த்தான்",   "த்$",   "",    0.87),
        ("த்தாள்",   "த்$",   "",    0.87),
        ("த்தார்",   "த்$",   "",    0.86),
        ("த்தனர்",   "த்$",   "",    0.85),
        ("த்தது",    "த்$",   "",    0.85),
        ("த்தேன்",   "த்$",   "",    0.85),
        ("த்தோம்",   "த்$",   "",    0.84),
        ("த்தாய்",   "த்$",   "",    0.84),
        ("த்தீர்",   "த்$",   "",    0.83),

        # ── Past: doubled ட்ட (சாப்பிட்டான் → சாப்பிடு) ─────────────
        # சாப்பிட்டான்: strip ட்டான் → சாப்பி, then append டு → சாப்பிடு
        ("ட்டான்",   "ி$",    "ிடு", 0.92),  # சாப்பி → சாப்பிடு (highest priority)
        ("ட்டான்",   "ட்$",   "டு",  0.90),  # if stem ends ட்: restore டு
        ("ட்டான்",   "",      "",    0.76),
        ("ட்டாள்",   "ி$",    "ிடு", 0.92),
        ("ட்டாள்",   "ட்$",   "டு",  0.90),
        ("ட்டாள்",   "",      "",    0.76),
        ("ட்டார்",   "ி$",    "ிடு", 0.91),
        ("ட்டார்",   "ட்$",   "டு",  0.89),
        ("ட்டனர்",   "ி$",    "ிடு", 0.90),
        ("ட்டனர்",   "ட்$",   "டு",  0.88),
        ("ட்டது",    "ி$",    "ிடு", 0.90),
        ("ட்டது",    "ட்$",   "டு",  0.88),
        ("ட்டேன்",   "ி$",    "ிடு", 0.89),
        ("ட்டேன்",   "ட்$",   "டு",  0.87),
        ("ட்டோம்",   "ி$",    "ிடு", 0.88),
        ("ட்டோம்",   "ட்$",   "டு",  0.86),
        ("ட்டாய்",   "ி$",    "ிடு", 0.88),
        ("ட்டாய்",   "ட்$",   "டு",  0.86),

        # ── Past: -ந்த- forms (வந்தான், நின்றான்) ─────────────────────
        ("ந்தான்",   "ந்$",   "",    0.82),
        ("ந்தாள்",   "ந்$",   "",    0.82),
        ("ந்தார்",   "ந்$",   "",    0.81),
        ("ந்தனர்",   "ந்$",   "",    0.80),
        ("ந்தது",    "ந்$",   "",    0.80),
        ("ந்தேன்",   "ந்$",   "",    0.80),
        ("ந்தோம்",   "ந்$",   "",    0.79),

        # ── Past: -இன்- forms (ஓடினான் → ஓடு, எழுதினார் → எழுது) ────
        # Strip suffix → bare consonant stem, then append ு
        ("ினான்",    "",      "ு",   0.88),
        ("ினாள்",    "",      "ு",   0.88),
        ("ினார்",    "",      "ு",   0.87),
        ("ினேன்",    "",      "ு",   0.87),
        ("ினோம்",    "",      "ு",   0.86),
        ("ினர்",     "",      "ு",   0.86),
        ("ினாய்",    "",      "ு",   0.85),
        ("இனான்",    "",      "ு",   0.88),
        ("இனாள்",    "",      "ு",   0.88),
        ("இனார்",    "",      "ு",   0.87),
        ("இனேன்",    "",      "ு",   0.87),
        ("இனர்",     "",      "ு",   0.86),

        # ── Past: -ட்- forms (விட்டான், கொட்டான்) ────────────────────
        ("ட்டு",     "",      "",    0.78),

        # ── Future tense ───────────────────────────────────────────────
        ("வான்",     "",      "",    0.80),
        ("வாள்",     "",      "",    0.80),
        ("வார்",     "",      "",    0.79),
        ("வேன்",     "",      "",    0.79),
        ("வோம்",     "",      "",    0.78),
        ("வீர்",     "",      "",    0.77),
        ("வாய்",     "",      "",    0.77),
        ("ப்பான்",   "ப்$",   "",    0.79),  # படிப்பான் → படி
        ("ப்பாள்",   "ப்$",   "",    0.79),
        ("ப்பார்",   "ப்$",   "",    0.78),
        ("ப்பேன்",   "ப்$",   "",    0.78),
        ("ப்போம்",   "ப்$",   "",    0.77),
        # Future neuter / verbal noun forms
        ("வது",      "",      "",    0.82),   # செய்வது → செய்
        ("பது",      "",      "",    0.82),   # என்பது → என், நடப்பது → நட
        ("கிறது",    "",      "",    0.84),   # நடக்கிறது → நட
        ("கின்றது",  "",      "",    0.83),
        ("யது",      "",      "",    0.76),   # ஆனது, ஆயது → ஆ

        # ── Negative ───────────────────────────────────────────────────
        # ── Negative Auxiliary -மாட்டு- family (FULL CHAIN RULES) ──────
        # படிக்கமாட்டார்கள் → படி (4-step chain)
        # Chain: strip கள் → strip ஆர் → strip மாட்டு → strip க்க
        # Full compound rules (highest priority — strip entire neg-aux+agreement)
        ("க்கமாட்டார்கள்", "க்$",  "",    0.94),  # படிக்கமாட்டார்கள் → படி
        ("க்கமாட்டாள்கள்", "க்$",  "",    0.94),
        ("க்கமாட்டான்கள்", "க்$",  "",    0.94),
        ("க்கமாட்டார்",    "க்$",  "",    0.93),  # படிக்கமாட்டார் → படி
        ("க்கமாட்டாள்",    "க்$",  "",    0.93),
        ("க்கமாட்டான்",    "க்$",  "",    0.93),
        ("க்கமாட்டோம்",    "க்$",  "",    0.92),
        ("க்கமாட்டேன்",    "க்$",  "",    0.92),
        ("க்கமாட்டாய்",    "க்$",  "",    0.92),
        # Without doubled க்க
        ("மாட்டார்கள்",    "",     "",    0.90),   # வரமாட்டார்கள் → வர (then k-rule)
        ("மாட்டாள்கள்",    "",     "",    0.90),
        ("மாட்டான்கள்",    "",     "",    0.90),
        ("மாட்டார்",       "",     "",    0.89),   # வரமாட்டார் → வர
        ("மாட்டாள்",       "",     "",    0.89),
        ("மாட்டான்",       "",     "",    0.89),
        ("மாட்டோம்",       "",     "",    0.88),
        ("மாட்டேன்",       "",     "",    0.88),
        ("மாட்டாய்",       "",     "",    0.87),
        # ── Other negative forms ─────────────────────────────────
        ("மாட்டான்", "மாட்$", "",    0.78),
        ("மாட்டாள்", "மாட்$", "",    0.78),
        ("மாட்டார்", "மாட்$", "",    0.77),
        ("மாட்டேன்", "மாட்$", "",    0.77),
        ("வில்லை",   "",      "",    0.72),
        # Negative + emphasis — ஆறாதே → ஆறு (ஆறு + ஆத + ஏ = will not heal)
        ("ஆதே",      "",      "",    0.78),
        # Classical -உம் addition suffix (உள்ளாறும் → உள்ளாறு → ஆறு)
        ("ாறும்",    "ா$",   "ாறு",  0.82),  # உள்ளாறும் → உள்ளாறு → needs further

        # ── Negative -வில்லை: restore final vowel ─────────────────
        # படிக்கவில்லை → strip வில்லை → படிக்க → strip க → படி
        # வரவில்லை → strip வில்லை → வர → + உ → வரு
        ("க்கவில்லை","க்$",   "",    0.88),   # படிக்கவில்லை → படி
        ("யவில்லை",  "",      "",    0.86),   # செய்யவில்லை → செய்
        ("வில்லை",   "ர$",    "ரு",  0.84),   # வரவில்லை → வரு
        ("வில்லை",   "ச$",    "சு",  0.84),   # பேசவில்லை → பேசு
        ("வில்லை",   "ட$",    "டு",  0.84),   # ஓடவில்லை → ஓடு
        ("வில்லை",   "ழ$",    "ழு",  0.82),
        ("வில்லை",   "",      "",    0.78),

        # ── Negative future -ாது ──────────────────────────────────
        # கூடாது → கூடு, படிக்காது → படி
        ("க்காது",   "க்$",   "",    0.86),   # படிக்காது → படி
        ("யாது",     "",      "",    0.84),   # செய்யாது → செய்
        ("ாது",      "ர$",    "ரு",  0.84),   # வராது → வரு
        ("ாது",      "ட$",    "டு",  0.84),   # கூடாது → கூடு
        ("ாது",      "ச$",    "சு",  0.82),   # பேசாது → பேசு
        ("ாது",      "",      "",    0.78),

        # ── Adj+plural -அவர்கள் ───────────────────────────────────
        # படித்தவர்கள் → படி, வந்தவர்கள் → வரு
        ("த்தவர்கள்","த்$",   "",    0.86),   # படித்தவர்கள் → படி
        ("ந்தவர்கள்","ந்$",   "",    0.84),   # வந்தவர்கள் → வரு (then morph handles)
        ("னவர்கள்",  "",      "",    0.80),
        ("றவர்கள்",  "",      "",    0.80),
        ("யவர்கள்",  "",      "",    0.80),

        # ── Verbal noun / infinitive ───────────────────────────────────
        ("தல்",      "",      "",    0.80),   # ஊடுதல் → ஊடு
        ("கை",       "",      "",    0.74),
        ("டல்",      "",      "டு",  0.74),  # ஓடல் → ஓடு
        ("தற்கு",    "",      "",    0.74),
        ("க்க",      "க்$",   "",    0.76),  # infinitive க்க → drop
        # Infinitive -க ending (நிற்க → நிற் → ல் restoration handled in stem)
        # நிற்க: strip க → நிற் → ற்$→ல் gives நில்
        ("ற்க",      "ற்$",   "ல்",  0.86),  # நிற்க → நில்
        ("ல்க",      "",      "",    0.76),
        # Classical imperative
        ("க",        "க்$",   "",    0.72),   # strip bare infinitive க
        # ── Adverbial participle (-இ connective) ──────────────────────
        # கூடி → கூடு, தழுவி → தழுவு, பெறி → பெறு, முயங்கி → முயங்கு
        # Strip final இ, if stem ends in consonant restore ு
        # But careful: words naturally ending in இ (like அறி, படி) should not be altered
        # Rule: only apply when len(stem) > 2
        ("ங்கி",     "",      "ங்கு",  0.88),  # முயங்கி → முயங்கு
        ("ண்டி",     "",      "ண்டு",  0.86),  # தொண்டி → தொண்டு
        ("ல்லி",     "",      "ல்லு",  0.82),
        ("ட்டி",     "",      "ட்டு",  0.80),
        ("ர்ந்தி",   "",      "ர்",    0.78),

        # ── Adverbial / infinitive connector -ப் ─────────────────────
        # முயங்கப் → முயங்கு, உண்ணப் → உண்
        ("ங்கப்",    "",      "ங்கு",  0.90),   # முயங்கப் → முயங்கு
        ("க்கப்",    "க்$",   "",      0.88),   # படிக்கப் → படி
        ("ப்",       "ப்$",   "பு",    0.76),   # general ப் → restore பு
        # ── Classical conditional -இன் ────────────────────────────────
        # பெறின் → பெறு, தருவின் → தரு, செய்யின் → செய்
        ("றின்",     "",      "று",    0.86),   # பெறின் → பெறு
        ("வின்",     "",      "",      0.78),   # தருவின் → தரு
        # ── Classical/literary ─────────────────────────────────────────
        ("ஆள்",      "",      "",    0.72),
        ("ஆர்",      "",      "",    0.70),
    ]

    def apply(self, word: str) -> list[MorphResult]:
        results: list[MorphResult] = []
        seen: set[str] = set()
        for suffix, fix_pattern, fix_replacement, confidence in self.RULES:
            if word.endswith(suffix) and len(word) > len(suffix) + 1:
                stem = word[: -len(suffix)]
                if fix_pattern:
                    try:
                        stem = re.sub(fix_pattern, fix_replacement, stem)
                    except re.error:
                        pass
                elif fix_replacement:
                    stem = stem + fix_replacement
                if stem and stem not in seen:
                    seen.add(stem)
                    results.append(MorphResult(
                        input_word=word, output_word=stem,
                        strategy=self.name, confidence=confidence,
                        rule_applied=f"tense_{suffix}",
                    ))
        return results


class StemRestorationStrategy(MorphStrategy):
    """Fix common Tamil stem-change patterns on the bare stem."""
    name = "stem_restoration"

    PATTERNS: list[tuple[str, str, float]] = [
        # Geminate restoration
        (r"த்த$",   "த்து",  0.84),   # எழுத்த → எழுத்து
        (r"ட்ட$",   "டு",    0.84),
        (r"ண்ண$",   "ண்",    0.80),
        (r"ல்ல$",   "ல்",    0.80),
        (r"ர்ர$",   "ர்",    0.78),
        (r"ன்ன$",   "ன்",    0.78),
        # Nasal + consonant
        (r"ங்க$",   "ம்",    0.82),
        (r"ங்$",    "ம்",    0.90),   # மரங் → மரம்
        # Trailing conjuncts → restore vowel
        (r"ட்டி$",  "டு",    0.88),   # வீட்டி → வீடு
        (r"க்$",    "",      0.84),   # பார்க் → பார்
        (r"ட்$",    "டு",    0.82),
        (r"ச்$",    "சு",    0.78),
        (r"ப்$",    "பு",    0.78),
        (r"ற்$",    "ல்",    0.86),   # நிற் → நில், கொற் → கொல்
        (r"ண்$",    "ண",     0.72),
        (r"ர்$",    "ர்",    0.70),
    ]

    def apply(self, word: str) -> list[MorphResult]:
        results: list[MorphResult] = []
        for pattern, replacement, confidence in self.PATTERNS:
            try:
                if re.search(pattern, word):
                    restored = re.sub(pattern, replacement, word)
                    if restored != word and restored:
                        results.append(MorphResult(
                            input_word=word, output_word=restored,
                            strategy=self.name, confidence=confidence,
                            rule_applied=f"restore_{pattern}",
                        ))
            except re.error:
                pass
        return results


class ChainedVerbStrategy(MorphStrategy):
    """
    Handles morphologically rich Tamil compound verb chains by iteratively
    stripping auxiliary verb suffixes from right to left until a root verb emerges.

    Examples:
      சென்றுகொண்டிருந்தானென்றால் → செல்
      படித்திருக்காவிட்டால்       → படி
      போய்க்கொண்டிருந்தாளென்று   → போ
      வந்திருக்காவிட்டால்         → வரு
      படிக்காமல்போய்விட்டான்      → படி
    """
    name = "chained_verb"

    # Right-to-left strippable auxiliary suffixes (ordered longest→shortest)
    # Each is an auxiliary/modal/quotative that wraps the main verb
    CHAIN_SUFFIXES: list[tuple[str, float]] = [
        # Quotative endings
        ("என்றால்",       0.92),
        ("என்று",         0.92),
        ("என்றதால்",      0.90),
        ("என்றதால",       0.90),
        ("என்ற",          0.88),
        ("என்பதால்",      0.90),
        # Combined tense+quotative endings (e.g. தாளென்றால், தானென்று)
        ("தாளென்றால்",    0.93),
        ("தானென்றால்",    0.93),
        ("தாரென்றால்",    0.93),
        ("தேனென்றால்",    0.93),
        ("தோமென்றால்",    0.92),
        ("தாளென்று",      0.93),
        ("தானென்று",      0.93),
        ("தாரென்று",      0.93),
        ("தேனென்று",      0.92),
        ("கிறாளென்றால்",  0.93),
        ("கிறானென்றால்",  0.93),
        ("கிறாரென்றால்",  0.93),
        ("கிறேனென்றால்",  0.92),
        ("கிறாளென்று",    0.93),
        ("கிறானென்று",    0.93),
        ("கிறாரென்று",    0.93),
        # Conditional endings
        ("ாவிட்டால்",     0.93),   # -காவிட்டால் (if not done)
        ("விட்டால்",      0.90),
        ("விட்டாலும்",    0.88),
        # Perfect conditional: -திருந்தால், -இருந்தால்
        ("த்திருந்தால்",  0.93),   # படித்திருந்தால் → படி
        ("திருந்தால்",    0.92),   # பார்த்திருந்தால் → பார்
        ("யிருந்தால்",    0.91),
        ("இருந்தால்",     0.90),
        ("திருந்தாலும்",  0.90),
        ("யிருந்தாலும்",  0.89),
        ("இருந்தாலும்",   0.88),
        # Progressive/continuous aux
        ("கொண்டிருக்கிறான்", 0.94),
        ("கொண்டிருக்கிறாள்", 0.94),
        ("கொண்டிருக்கிறார்", 0.94),
        ("கொண்டிருக்கிறோம்", 0.93),
        ("கொண்டிருக்கிறேன்", 0.93),
        ("கொண்டிருந்தான்",  0.93),
        ("கொண்டிருந்தாள்",  0.93),
        ("கொண்டிருந்தார்",  0.93),
        ("கொண்டிருந்தோம்",  0.92),
        ("கொண்டிருந்தேன்",  0.92),
        # Perfect aux: -இருக்கிறான் / -இருந்தான்
        ("இருக்கிறான்",   0.93),
        ("இருக்கிறாள்",   0.93),
        ("இருக்கிறார்",   0.93),
        ("இருக்கிறேன்",   0.92),
        ("இருக்கிறோம்",   0.92),
        ("இருந்தான்",     0.92),
        ("இருந்தாள்",     0.92),
        ("இருந்தார்",     0.92),
        ("இருந்தேன்",     0.91),
        ("இருந்தோம்",     0.91),
        # Negative conditional: -காவிட்டால்
        ("க்காவிட்டால்",  0.93),
        ("காவிட்டால்",    0.91),
        # Concessive: -ஆலும், -ஆனாலும்
        ("ஆனாலும்",       0.88),
        ("ஆலும்",         0.86),
        ("என்றாலும்",     0.88),
        # Purposive: -வதற்காக
        ("வதற்காக",       0.86),
        ("வதற்கு",        0.86),
        # Completive: -விட்டான் etc
        ("விட்டான்",      0.88),
        ("விட்டாள்",      0.88),
        ("விட்டார்",      0.87),
        ("விட்டேன்",      0.87),
        ("விட்டோம்",      0.86),
        # Modal: -வேண்டும், -வேண்டும்போல்
        ("வேண்டும்",      0.84),
        ("வேண்டுமென்று",  0.84),
        # Temporal: -போது, -போதும்
        ("போது",          0.82),
        ("போதும்",        0.82),
        # Manner: -படி, -வாறு
        ("வாறு",          0.80),
    ]

    # After stripping chain suffixes, normalize the remaining adv. participle
    # e.g. சென்று → செல், வந்து → வரு, படித்து → படி
    ADV_PART_MAP: dict[str, str] = {
        "சென்று":   "செல்",
        "வந்து":    "வரு",
        "நின்று":   "நில்",
        "கொண்டு":  "கொள்",
        "கண்டு":   "காண்",
        "உண்டு":   "உண்",
        "பெற்று":  "பெறு",
        "செய்து":  "செய்",
        "கொடுத்து":"கொடு",
        "விட்டு":  "விடு",
        "எடுத்து": "எடு",
        "வைத்து":  "வை",
        "கேட்டு":  "கேள்",
        "கேட்டுக்":"கேள்",   # handle க் residue
        "சொல்லி":  "சொல்",
        "பார்த்து": "பார்",
        "எழுந்து":  "எழு",
        "இருந்து":  "இரு",
        "ஓடி":     "ஓடு",
        "பேசி":    "பேசு",
        "படித்து":  "படி",
        "எழுதி":   "எழுது",
        "குடித்து": "குடி",
        "தூங்கி":   "தூங்கு",
        "நடந்து":  "நட",
        "விளையாடி":"விளையாடு",
    }

    def _clean_residue(self, stem: str) -> str:
        """Clean up residual conjunct consonants left after chain stripping."""
        # Remove trailing க் (e.g. கேட்டுக் → கேட்டு)
        if stem.endswith("க்"):
            stem = stem[:-2]
        if stem.endswith("ட்"):
            stem = stem[:-2] + "டு"
        if stem.endswith("த்"):
            stem = stem[:-2] + "து"
        return stem

    def apply(self, word: str) -> list[MorphResult]:
        """Iteratively strip chain suffixes until verb root found."""
        if len(word) < 6:
            return []

        results: list[MorphResult] = []
        current = word
        stripped_any = False
        min_confidence = 1.0

        # Strip up to 6 auxiliary layers
        for _ in range(6):
            changed = False
            for suffix, conf in self.CHAIN_SUFFIXES:
                if current.endswith(suffix) and len(current) > len(suffix) + 2:
                    current = current[: -len(suffix)]
                    min_confidence = min(min_confidence, conf)
                    stripped_any = True
                    changed = True
                    break
            if not changed:
                break

        if not stripped_any or current == word:
            return []

        # Clean up residual conjunct consonants
        current = self._clean_residue(current)

        # Map known adv.participle forms to root
        final = self.ADV_PART_MAP.get(current, current)

        # Apply -து/-டு/-த்து → root restoration
        if final.endswith("த்து"):
            final = final[:-3]   # எழுத்து → எழு  (approx)
        elif final.endswith("ந்து"):
            final = final[:-3]
        elif final.endswith("ட்டு"):
            final = final[:-3] + "டு"

        if final and final != word and len(final) >= 2:
            results.append(MorphResult(
                input_word=word,
                output_word=final,
                strategy=self.name,
                confidence=min(0.95, min_confidence),
                rule_applied="chain_strip",
            ))

        return results


class MorphologicalEngine(IMorphologicalEngine):
    def __init__(self) -> None:
        self._strategies: list[MorphStrategy] = [
            ChainedVerbStrategy(),      # First: handle deep compound chains
            SuffixStrippingStrategy(),
            TenseNormalizationStrategy(),
            StemRestorationStrategy(),
        ]

    def add_strategy(self, strategy: MorphStrategy) -> None:
        self._strategies.append(strategy)

    async def transform(self, word: str) -> list[MorphResult]:
        start = time.perf_counter()
        results: list[MorphResult] = []
        seen: set[str] = set()

        for strategy in self._strategies:
            for result in strategy.apply(word):
                if result.output_word not in seen and result.output_word:
                    results.append(result)
                    seen.add(result.output_word)

        # Sort by confidence — best candidate first
        results.sort(key=lambda r: r.confidence, reverse=True)

        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("morphological_transform", word=word, candidates=len(results), ms=elapsed)
        return results
