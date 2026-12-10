"""Confidence Engine - combines multiple signals into a weighted final score."""
from __future__ import annotations
import time
import numpy as np
from app.engines.interfaces import IConfidenceEngine, ConfidenceScore
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


class ConfidenceEngine(IConfidenceEngine):
    """
    Combines 8 confidence components:
    1. Morphological rule confidence (from transformation rules applied)
    2. Grammar confidence (from grammar pattern validation)
    3. Dictionary confidence (verified in dictionary)
    4. Corpus confidence (frequency-based signal)
    5. Reverse validation confidence (does re-generation match original?)
    6. Context confidence (sentence context evidence)
    7. Transformation memory confidence (seen this path before?)
    8. Transformation confidence (composite transformation quality)
    into a single normalized, calibrated weighted score.
    """

    def __init__(self, custom_weights: dict[str, float] | None = None) -> None:
        self._weights = self._normalize_weights(custom_weights or {
            "dictionary": settings.weight_dictionary,
            "grammar": settings.weight_grammar,
            "rule": settings.weight_rule,
            "context": settings.weight_context,
            "corpus": settings.weight_corpus,
            "transformation": settings.weight_transformation,
            "reverse": settings.weight_reverse,
            "memory": settings.weight_memory,
        })

    @property
    def weights(self) -> dict[str, float]:
        return dict(self._weights)

    def set_weights(self, new_weights: dict[str, float]) -> None:
        self._weights = self._normalize_weights(new_weights)

    def _normalize_weights(self, weights: dict[str, float]) -> dict[str, float]:
        total = sum(weights.values())
        if total <= 0.0:
            # Fallback uniform
            return {k: 1.0 / len(weights) for k in weights}
        return {k: v / total for k, v in weights.items()}

    async def score(
        self,
        candidate: str,
        original: str,
        path: list[dict],
        grammar_score: float | None = None,
        dictionary_score: float | None = None,
        corpus_score: float | None = None,
        reverse_validation_score: float | None = None,
        context_score: float | None = None,
        memory_score: float | None = None,
        transformation_score: float | None = None,
        **kwargs,
    ) -> ConfidenceScore:
        rule_conf = self._extract_path_confidence(path)

        # Extract metadata from kwargs or path if not directly supplied
        g_conf = grammar_score if grammar_score is not None else kwargs.get("grammar_confidence", 0.70)
        d_conf = dictionary_score if dictionary_score is not None else kwargs.get("dictionary_confidence", 0.0)
        c_conf = corpus_score if corpus_score is not None else kwargs.get("corpus_confidence", 0.50)
        r_conf = reverse_validation_score if reverse_validation_score is not None else kwargs.get("reverse_validation_confidence", 0.50)
        ctx_conf = context_score if context_score is not None else kwargs.get("context_confidence", 0.50)
        m_conf = memory_score if memory_score is not None else kwargs.get("memory_confidence", 0.30)
        t_conf = transformation_score if transformation_score is not None else rule_conf

        final = self.compute_weighted_score(
            rule=rule_conf,
            grammar=g_conf,
            dictionary=d_conf,
            corpus=c_conf,
            reverse=r_conf,
            context=ctx_conf,
            memory=m_conf,
            transformation=t_conf,
        )

        return ConfidenceScore(
            rule_confidence=rule_conf,
            grammar_confidence=g_conf,
            dictionary_confidence=d_conf,
            corpus_confidence=c_conf,
            reverse_validation_confidence=r_conf,
            context_confidence=ctx_conf,
            memory_confidence=m_conf,
            transformation_confidence=t_conf,
            final_score=final,
        )

    def compute_weighted_score(
        self,
        rule: float,
        grammar: float,
        dictionary: float,
        corpus: float,
        reverse: float,
        context: float,
        memory: float,
        transformation: float,
        custom_weights: dict[str, float] | None = None,
    ) -> float:
        start = time.perf_counter()
        w = self._normalize_weights(custom_weights) if custom_weights else self._weights

        score = (
            rule * w.get("rule", 0.20)
            + grammar * w.get("grammar", 0.15)
            + dictionary * w.get("dictionary", 0.45)
            + corpus * w.get("corpus", 0.05)
            + reverse * w.get("reverse", 0.03)
            + context * w.get("context", 0.05)
            + memory * w.get("memory", 0.02)
            + transformation * w.get("transformation", 0.05)
        )
        elapsed = (time.perf_counter() - start) * 1000
        logger.debug("confidence_computed", score=score, ms=elapsed)
        return min(1.0, max(0.0, score))

    def _extract_path_confidence(self, path: list[dict]) -> float:
        if not path:
            return 0.3
        confidences = [step.get("confidence", 0.5) for step in path]
        return sum(confidences) / len(confidences)

    @staticmethod
    def evaluate_calibration(
        confidences: list[float],
        ground_truths: list[bool],
        n_bins: int = 10,
    ) -> dict:
        """
        Compute calibration metrics:
        - Expected Calibration Error (ECE)
        - Maximum Calibration Error (MCE)
        - Reliability diagram bin details
        """
        if not confidences or len(confidences) != len(ground_truths):
            return {"ece": 0.0, "mce": 0.0, "bins": []}

        confs = np.array(confidences)
        labels = np.array(ground_truths, dtype=float)

        bin_boundaries = np.linspace(0, 1, n_bins + 1)
        ece = 0.0
        mce = 0.0
        bins_data = []

        for i in range(n_bins):
            bin_lower = bin_boundaries[i]
            bin_upper = bin_boundaries[i + 1]

            in_bin = (confs > bin_lower) & (confs <= bin_upper) if i > 0 else (confs >= bin_lower) & (confs <= bin_upper)
            prop_in_bin = np.mean(in_bin)

            if prop_in_bin > 0:
                acc_in_bin = np.mean(labels[in_bin])
                conf_in_bin = np.mean(confs[in_bin])
                diff = abs(acc_in_bin - conf_in_bin)
                ece += diff * prop_in_bin
                mce = max(mce, diff)

                bins_data.append({
                    "bin_lower": float(bin_lower),
                    "bin_upper": float(bin_upper),
                    "confidence": float(conf_in_bin),
                    "accuracy": float(acc_in_bin),
                    "count": int(np.sum(in_bin)),
                    "error": float(diff),
                })

        return {
            "ece": float(ece),
            "mce": float(mce),
            "bins": bins_data,
        }
