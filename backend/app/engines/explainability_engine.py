"""Explainability Engine - generates human-readable transformation explanations."""
from __future__ import annotations
import time
from app.core.logging import get_logger

logger = get_logger(__name__)


class ExplainabilityEngine:
    """
    Generates a structured explanation for a lemmatization prediction including:
    - Original word and normalization result
    - All candidates evaluated
    - Selected transformation path
    - Rules used
    - Dictionary verification, grammar validation, context and corpus evidence
    - Reverse validation result
    - Final confidence score
    - Human-readable explanation text
    """

    async def explain(
        self,
        original_word: str,
        normalized_word: str,
        all_candidates: list[dict],
        selected_candidate: dict,
        rules_used: list[str],
        dictionary_verified: bool,
        grammar_valid: bool,
        context_evidence: str | None,
        corpus_evidence: str | None,
        reverse_validation: dict,
        final_confidence: float,
    ) -> dict:
        start = time.perf_counter()

        # Build detailed step-by-step transformation path
        detailed_path = self._build_detailed_path(
            original_word, selected_candidate.get("path", []),
            selected_candidate.get("candidate", "")
        )

        human_readable = self._build_human_readable(
            original_word=original_word,
            normalized_word=normalized_word,
            lemma=selected_candidate.get("candidate", ""),
            rules_used=rules_used,
            dictionary_verified=dictionary_verified,
            grammar_valid=grammar_valid,
            reverse_match=reverse_validation.get("exact_match", False),
            confidence=final_confidence,
            detailed_path=detailed_path,
        )

        elapsed = (time.perf_counter() - start) * 1000
        logger.info("explanation_generated", word=original_word, confidence=final_confidence)

        return {
            "original_word": original_word,
            "normalized_word": normalized_word,
            "candidates_evaluated": len(all_candidates),
            "selected_path": selected_candidate.get("path", []),
            "rules_used": rules_used,
            "dictionary_verified": dictionary_verified,
            "grammar_valid": grammar_valid,
            "context_evidence": context_evidence,
            "corpus_evidence": corpus_evidence,
            "reverse_validation_passed": reverse_validation.get("exact_match", False),
            "final_confidence": final_confidence,
            "human_readable": human_readable,
            "execution_time_ms": elapsed,
        }

    # ── Tamil morpheme labels ──────────────────────────────────────────
    MORPHEME_LABELS: dict[str, tuple[str, str]] = {
        # suffix → (morpheme_removed, type_of_morpheme)
        "strip_கள்":          ("கள் (-khal)",        "Plural Marker"),
        "strip_கள":           ("கள (-khal)",         "Plural Marker"),
        "tense_க்கமாட்டார்கள்":("க்கமாட்டார்கள்",  "Negative + Honorific Plural"),
        "tense_க்கமாட்டார்":  ("க்கமாட்டார்",      "Negative + Honorific"),
        "tense_க்கமாட்டாள்":  ("க்கமாட்டாள்",      "Negative + 3sg Fem"),
        "tense_க்கமாட்டான்":  ("க்கமாட்டான்",      "Negative + 3sg Masc"),
        "tense_மாட்டார்கள்":  ("மாட்டார்கள்",       "Negative Aux + Honorific Plural"),
        "tense_மாட்டார்":     ("மாட்டார்",          "Negative Auxiliary (will not)"),
        "tense_மாட்டாள்":     ("மாட்டாள்",          "Negative Auxiliary (will not)"),
        "tense_மாட்டான்":     ("மாட்டான்",          "Negative Auxiliary (will not)"),
        "tense_மாட்டேன்":     ("மாட்டேன்",          "Negative Auxiliary (will not)"),
        "tense_மாட்டோம்":     ("மாட்டோம்",          "Negative Auxiliary (will not)"),
        "tense_த்தான்":       ("த்தான்",            "Past Tense + 3sg Masc"),
        "tense_த்தாள்":       ("த்தாள்",            "Past Tense + 3sg Fem"),
        "tense_த்தார்":       ("த்தார்",            "Past Tense + Honorific"),
        "tense_க்கிறான்":     ("க்கிறான்",          "Present Tense + 3sg Masc"),
        "tense_க்கிறாள்":     ("க்கிறாள்",          "Present Tense + 3sg Fem"),
        "tense_க்கிறார்":     ("க்கிறார்",          "Present Tense + Honorific"),
        "tense_க்கிறார்கள்":  ("க்கிறார்கள்",       "Present Tense + Honorific Plural"),
        "tense_க்கவில்லை":   ("க்கவில்லை",         "Negative Present"),
        "tense_வில்லை":       ("வில்லை",            "Negative Marker"),
        "tense_க்காது":       ("க்காது",            "Negative Future"),
        "tense_வது":          ("வது",               "Verbal Noun Suffix"),
        "tense_பது":          ("பது",               "Verbal Noun Suffix"),
        "tense_க்க":          ("க்க",               "Infinitive Suffix"),
        "tense_ற்க":          ("ற்க",               "Classical Infinitive Suffix"),
        "tense_தல்":          ("தல்",               "Verbal Noun (Gerund)"),
        "tense_ட்டான்":       ("ட்டான்",            "Past Tense + 3sg Masc"),
        "tense_ினான்":        ("ினான்",             "Past Tense -in- + 3sg Masc"),
        "tense_ினார்":        ("ினார்",             "Past Tense -in- + Honorific"),
        "strip_ஐ":            ("ஐ (-ai)",           "Accusative Case"),
        "strip_யை":           ("யை (-yai)",         "Accusative Case"),
        "strip_க்கு":         ("க்கு (-kku)",       "Dative Case"),
        "strip_த்திற்கு":     ("த்திற்கு",          "Dative Case (oblique)"),
        "strip_ட்டில்":       ("ட்டில் (-ttil)",    "Locative Case"),
        "strip_யில்":         ("யில் (-yil)",       "Locative Case"),
        "strip_இல்":          ("இல் (-il)",         "Locative Case"),
        "strip_லிருந்து":     ("லிருந்து (-lirundu)","Ablative Case"),
        "strip_யிலிருந்து":   ("யிலிருந்து",        "Ablative Case"),
        "strip_திலிருந்து":   ("திலிருந்து",        "Ablative Case (oblique)"),
        "strip_யினால்":       ("யினால் (-yinaal)",  "Instrumental Case"),
        "strip_இனால்":        ("இனால் (-inaal)",    "Instrumental Case"),
        "strip_தினால்":       ("தினால்",            "Instrumental Case (oblique)"),
        "strip_ற்றே":         ("ற்றே",              "Classical Emphasis Particle"),
        "tense_ந்தான்":       ("ந்தான்",            "Past Tense -ndh- + 3sg Masc"),
        "tense_ந்தார்":       ("ந்தார்",            "Past Tense -ndh- + Honorific"),
        "dictionary_lookup":  ("—",                 "Dictionary Lookup"),
        "dictionary_identity":("—",                 "Dictionary Identity"),
        "suffix_stripping":   ("—",                 "Suffix Stripping"),
        "tense_normalization":("—",                 "Tense Normalization"),
        "sandhi_resolution":  ("—",                 "Sandhi Resolution"),
    }

    def _build_detailed_path(
        self, original: str, path: list[dict], lemma: str
    ) -> list[dict]:
        """Build a detailed step-by-step morpheme analysis."""
        # Check if we can derive a more detailed chain from the rule applied
        steps = []
        word = original

        for i, step in enumerate(path):
            rule = step.get("rule", step.get("step", ""))
            label = self.MORPHEME_LABELS.get(rule, (rule, "Morphological Rule"))
            morpheme, morph_type = label
            out = step.get("output", step.get("output_state", lemma))
            steps.append({
                "step": i + 1,
                "input": word,
                "output": out,
                "morpheme_removed": morpheme,
                "type_of_morpheme": morph_type,
                "rule": rule,
            })
            word = out

        # Special case: detect compound negative forms and expand into sub-steps
        expanded = []
        for step in steps:
            rule = step.get("rule", "")
            if "மாட்டார்கள்" in rule or "மாட்டார்" in rule:
                expanded.extend(self._expand_negative_chain(
                    step["input"], step["output"]
                ))
            else:
                expanded.append(step)

        return expanded if expanded else steps

    def _expand_negative_chain(self, word_in: str, final_out: str) -> list[dict]:
        """Expand a negative auxiliary compound into its 4 logical steps."""
        steps = []
        step_num = 1

        # Detect which chain applies
        chains = [
            # (suffix_to_detect, morpheme_removed, type, reconstruction)
            ("கள்",    "கள் (-khal)",        "Plural Marker"),
            ("ஆர்",    "ஆர் (-aar)",         "Honorific 3rd Person Suffix"),
            ("மாட்டு", "மாட்டு (-maattu)",   "Negative Auxiliary Verb (will not)"),
            ("க்க",    "க்க (-kka)",         "Infinitive Suffix / Sandhi"),
        ]

        current = word_in
        for morpheme, label, mtype in chains:
            if current.endswith(morpheme):
                stripped = current[:-len(morpheme)]
                # Apply stem restoration if needed
                if morpheme == "ஆர்" and stripped.endswith("ட்"):
                    stripped = stripped  # keep as-is for மாட்டு detection
                steps.append({
                    "step": step_num,
                    "input": current,
                    "output": stripped,
                    "morpheme_removed": label,
                    "type_of_morpheme": mtype,
                    "rule": f"strip_{morpheme}",
                })
                current = stripped
                step_num += 1

        # If we didn't get to final_out through the chain, add the final step
        if current != final_out and steps:
            steps.append({
                "step": step_num,
                "input": current,
                "output": final_out,
                "morpheme_removed": "—",
                "type_of_morpheme": "Stem",
                "rule": "stem",
            })

        return steps if steps else [{
            "step": 1, "input": word_in, "output": final_out,
            "morpheme_removed": "—", "type_of_morpheme": "Direct", "rule": "direct",
        }]

    def _build_human_readable(
        self,
        original_word: str,
        normalized_word: str,
        lemma: str,
        rules_used: list[str],
        dictionary_verified: bool,
        grammar_valid: bool,
        reverse_match: bool,
        confidence: float,
        detailed_path: list[dict] | None = None,
    ) -> str:
        conf_pct_str = f"{confidence * 100:.0f}%" if round(confidence * 100, 4).is_integer() else f"{confidence:.2%}"
        lines = [
            f"Word: {original_word}",
            f"Normalized: {normalized_word}",
            f"Lemma: {lemma}",
            f"Confidence: {conf_pct_str}",
            "",
            "Transformation Steps:",
            f"{'Step':<6} {'Morpheme Removed':<30} {'Type':<35} {'Result'}",
            "-" * 90,
        ]

        if detailed_path:
            for step in detailed_path:
                lines.append(
                    f"{step['step']:<6} {step['morpheme_removed']:<30} "
                    f"{step['type_of_morpheme']:<35} {step['output']}"
                )
        elif rules_used:
            for i, rule in enumerate(rules_used, 1):
                lines.append(f"{i:<6} {rule:<30} {'Applied':<35} —")

        lines += [
            "",
            f"Dictionary Verified: {'Yes' if dictionary_verified else 'No'}",
            f"Grammar Valid: {'Yes' if grammar_valid else 'No'}",
            f"Reverse Validation: {'Passed' if reverse_match else 'Partial match'}",
        ]
        return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# MORPHEME CHAIN BUILDER — builds step-by-step morpheme analysis
# ─────────────────────────────────────────────────────────────────────────────

class MorphemeChainBuilder:
    """
    Builds a detailed morpheme-by-morpheme transformation chain
    for any Tamil word → lemma derivation.
    """

    # Ordered suffix chains: (suffix_to_check, morpheme_label, morpheme_type)
    # Listed from longest/most-specific to shortest
    SUFFIX_CHAIN: list[tuple[str, str, str]] = [
        # Negative auxiliary chains (longest first)
        ("க்கமாட்டார்கள்", "க்கமாட்டார்கள்",   "Negative Aux + Honorific Plural"),
        ("க்கமாட்டாள்கள்", "க்கமாட்டாள்கள்",   "Negative Aux + 3sg Fem Plural"),
        ("க்கமாட்டான்கள்", "க்கமாட்டான்கள்",   "Negative Aux + 3sg Mas Plural"),
        ("க்கமாட்டார்",    "க்கமாட்டார்",      "Negative Aux + Honorific"),
        ("க்கமாட்டாள்",    "க்கமாட்டாள்",      "Negative Aux + 3sg Fem"),
        ("க்கமாட்டான்",    "க்கமாட்டான்",      "Negative Aux + 3sg Mas"),
        ("க்கமாட்டேன்",    "க்கமாட்டேன்",      "Negative Aux + 1sg"),
        ("க்கமாட்டோம்",    "க்கமாட்டோம்",      "Negative Aux + 1pl"),
        ("மாட்டார்கள்",    "மாட்டார்கள்",       "Negative Aux + Honorific Plural"),
        ("மாட்டாள்கள்",    "மாட்டாள்கள்",       "Negative Aux + 3sg Fem Plural"),
        ("மாட்டான்கள்",    "மாட்டான்கள்",       "Negative Aux + 3sg Mas Plural"),
        ("மாட்டார்",       "மாட்டார் (-maattu)", "Negative Auxiliary (will not) + Honorific"),
        ("மாட்டாள்",       "மாட்டாள் (-maattu)", "Negative Auxiliary (will not) + 3sg Fem"),
        ("மாட்டான்",       "மாட்டான் (-maattu)", "Negative Auxiliary (will not) + 3sg Mas"),
        ("மாட்டேன்",       "மாட்டேன் (-maattu)", "Negative Auxiliary (will not) + 1sg"),
        ("மாட்டோம்",       "மாட்டோம் (-maattu)", "Negative Auxiliary (will not) + 1pl"),
        # Plural
        ("ர்கள்",          "ர்கள் (-rkhal)",    "Plural Marker (Honorific)"),
        ("ள்கள்",          "ள்கள் (-lkhal)",    "Plural Marker"),
        ("கள்",            "கள் (-khal)",       "Plural Marker"),
        # Tense + agreement
        ("க்கிறார்கள்",    "க்கிறார்கள்",       "Present Tense + Honorific Plural"),
        ("க்கிறார்",       "க்கிறார்",          "Present Tense + Honorific"),
        ("க்கிறாள்",       "க்கிறாள்",          "Present Tense + 3sg Fem"),
        ("க்கிறான்",       "க்கிறான்",          "Present Tense + 3sg Mas"),
        ("க்கிறேன்",       "க்கிறேன்",          "Present Tense + 1sg"),
        ("த்தார்கள்",      "த்தார்கள்",         "Past Tense + Honorific Plural"),
        ("த்தார்",         "த்தார் (-ttaar)",   "Past Tense + Honorific"),
        ("த்தாள்",         "த்தாள் (-ttaal)",   "Past Tense + 3sg Fem"),
        ("த்தான்",         "த்தான் (-ttaan)",   "Past Tense + 3sg Mas"),
        ("த்தேன்",         "த்தேன் (-tten)",    "Past Tense + 1sg"),
        ("ட்டார்கள்",      "ட்டார்கள்",         "Past Tense + Honorific Plural"),
        ("ட்டார்",         "ட்டார்",            "Past Tense + Honorific"),
        ("ட்டான்",         "ட்டான்",            "Past Tense + 3sg Mas"),
        ("ட்டாள்",         "ட்டாள்",            "Past Tense + 3sg Fem"),
        ("ினார்",          "ினார் (-inaar)",    "Past Tense + Honorific"),
        ("ினான்",          "ினான் (-inaan)",    "Past Tense + 3sg Mas"),
        ("ினாள்",          "ினாள் (-inaal)",    "Past Tense + 3sg Fem"),
        ("ந்தார்",         "ந்தார் (-nthaar)",  "Past Tense + Honorific"),
        ("ந்தான்",         "ந்தான் (-nthaan)",  "Past Tense + 3sg Mas"),
        # Negative -வில்லை
        ("க்கவில்லை",      "க்கவில்லை",         "Negative Present"),
        ("யவில்லை",        "யவில்லை",           "Negative Present"),
        ("வில்லை",         "வில்லை (-villai)",  "Negative Marker"),
        # Negative future -ாது
        ("க்காது",         "க்காது (-kaathu)",  "Negative Future"),
        ("யாது",           "யாது",              "Negative Future"),
        ("ாது",            "ாது (-aathu)",      "Negative Future"),
        # Case suffixes
        ("டிலிருந்து",     "டிலிருந்து",        "Ablative Case"),
        ("திலிருந்து",     "திலிருந்து",        "Ablative Case (oblique)"),
        ("யிலிருந்து",     "யிலிருந்து",        "Ablative Case"),
        ("லிருந்து",       "லிருந்து (-lirundu)","Ablative Case"),
        ("த்திற்கு",       "த்திற்கு (-tthirkku)","Dative Case (oblique)"),
        ("க்கு",           "க்கு (-kku)",       "Dative Case"),
        ("ட்டில்",         "ட்டில் (-ttil)",    "Locative Case"),
        ("யில்",           "யில் (-yil)",       "Locative Case"),
        ("இல்",            "இல் (-il)",         "Locative Case"),
        ("யினால்",         "யினால் (-yinaal)",  "Instrumental Case"),
        ("இனால்",          "இனால் (-inaal)",    "Instrumental Case"),
        ("யை",             "யை (-yai)",         "Accusative Case"),
        # Infinitive / verbal noun
        ("க்கவில்",        "க்க",               "Infinitive Stem"),
        ("க்க",            "க்க (-kka)",        "Infinitive Suffix"),
        ("ற்க",            "ற்க (-rkka)",       "Classical Infinitive"),
        ("வது",            "வது (-vadhu)",      "Verbal Noun Suffix"),
        ("பது",            "பது (-badhu)",      "Verbal Noun Suffix"),
        ("தல்",            "தல் (-thal)",       "Gerund Suffix"),
        # Stem consonant clusters
        ("ட்",             "ட் (final cluster)","Stem Consonant"),
        ("க்",             "க் (final cluster)","Stem Consonant"),
    ]

    @classmethod
    def build(
        cls, original: str, lemma: str, path: list[dict]
    ) -> list[dict]:
        """
        Build a detailed step-by-step morpheme chain from original word to lemma.
        Returns list of steps with input, output, morpheme_removed, type_of_morpheme.
        """
        steps = []
        current = original
        step_num = 1

        # Try to strip suffix by suffix
        for suffix, label, mtype in cls.SUFFIX_CHAIN:
            if len(current) > len(suffix) + 1 and current.endswith(suffix):
                stripped = current[:-len(suffix)]
                # Stem restoration
                restored = cls._restore_stem(stripped, suffix)
                steps.append({
                    "step_index":        step_num - 1,
                    "engine":            "morphological",
                    "rule_name":         f"strip_{suffix}",
                    "input_state":       current,
                    "output_state":      restored,
                    "confidence":        0.88,
                    "execution_time_ms": 0.0,
                    "morpheme_removed":  label,
                    "type_of_morpheme":  mtype,
                })
                current = restored
                step_num += 1
                if current == lemma:
                    break

        # If we didn't reach the lemma, add a final dictionary step
        if current != lemma and steps:
            steps.append({
                "step_index":        step_num - 1,
                "engine":            "dictionary",
                "rule_name":         "dictionary_lookup",
                "input_state":       current,
                "output_state":      lemma,
                "confidence":        0.95,
                "execution_time_ms": 0.0,
                "morpheme_removed":  "—",
                "type_of_morpheme":  "Dictionary Verification",
            })
        elif not steps:
            # Fall back to the original path if no suffix matched
            for i, step in enumerate(path):
                steps.append({
                    "step_index":        i,
                    "engine":            step.get("step", "morphological"),
                    "rule_name":         step.get("rule", ""),
                    "input_state":       step.get("input", original),
                    "output_state":      step.get("output", lemma),
                    "confidence":        step.get("confidence", 0.8),
                    "execution_time_ms": 0.0,
                    "morpheme_removed":  step.get("rule", "—"),
                    "type_of_morpheme":  "Morphological Rule",
                })

        return steps

    @classmethod
    def _restore_stem(cls, stem: str, suffix_removed: str) -> str:
        """Apply stem restoration after suffix removal."""
        import re
        # க்$→"" (strip final க்)
        if re.search(r"க்$", stem):
            return re.sub(r"க்$", "", stem)
        # ட்$→டு
        if re.search(r"ட்$", stem) and suffix_removed not in ("ட்",):
            return re.sub(r"ட்$", "டு", stem)
        # த்$→ம் for noun obliques
        if re.search(r"த்$", stem) and "திற்கு" in suffix_removed:
            return re.sub(r"த்$", "ம்", stem)
        # ர$→ரு
        if re.search(r"ர$", stem) and "வில்லை" in suffix_removed:
            return stem + "ு"
        # ச$→சு
        if re.search(r"ச$", stem) and "வில்லை" in suffix_removed:
            return stem + "ு"
        return stem
