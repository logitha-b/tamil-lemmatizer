#!/usr/bin/env python3
"""
scripts/run_experiments.py
Comprehensive Academic Experiment Runner for Tamil Lemmatization (ICON 2026 Revision).
Evaluates:
- Baselines: Dictionary-Only, Rule-Only, Morphology-Only
- Proposed System: AETLN across context configurations (none, bigram, trigram, sentence, hierarchical)
- Performance across dataset sizes (100, 200, 300, 500, 1000, 2000, full 4041 test set)
- Non-parametric bootstrap 95% confidence intervals
- McNemar's paired statistical significance tests
- POS-wise, Morphological category, In-Vocab vs OOV breakdowns
- Expected Calibration Error (ECE) and reliability analysis
- Cold-cache vs Warm-cache latency and memory profiling
- Error taxonomy and distribution analysis
- Publication-quality matplotlib/seaborn charts saved to results/graphs/
- All metrics exported to CSV and JSON in results/
"""

import sys
import os
import json
import csv
import time
import asyncio
import tracemalloc
from pathlib import Path
from collections import defaultdict, Counter

import numpy as np
import scipy.stats as stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

# Configure paths
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))

from app.engines import (
    UnicodeNormalizerEngine, TokenAnalyzerEngine, CandidateGenerator,
    MorphologicalEngine, SandhiEngine, ConfidenceEngine, CandidateRanker,
    GrammarValidator, ContextValidator, CorpusValidator, ReverseGenerator,
    ExplainabilityEngine, DictionaryEngine, EvolutionGraphBuilder,
)
from app.repositories.dictionary_repository import DictionaryRepository
from app.repositories.transformation_memory_repository import TransformationMemoryRepository
from app.services.lemmatization_service import LemmatizationService
from app.services.evaluation_service import EvaluationService
from app.schemas.lemma import LemmatizeRequest
from app.schemas.evaluation import EvaluationRequest, EvaluationSample

import logging
logging.basicConfig(level=logging.WARNING)
logging.getLogger("app").setLevel(logging.WARNING)
import structlog
structlog.configure(
    wrapper_class=structlog.make_filtering_bound_logger(logging.WARNING),
)

RESULTS_DIR = BASE_DIR / "results"
BENCHMARK_DIR = RESULTS_DIR / "benchmark"
METRICS_DIR = RESULTS_DIR / "metrics"
GRAPHS_DIR = RESULTS_DIR / "graphs"
ABLATION_DIR = RESULTS_DIR / "ablation"
STATS_DIR = RESULTS_DIR / "statistical_tests"
ERROR_DIR = RESULTS_DIR / "error_analysis"
REPORTS_DIR = RESULTS_DIR / "reports"

for d in [RESULTS_DIR, BENCHMARK_DIR, METRICS_DIR, GRAPHS_DIR, ABLATION_DIR, STATS_DIR, ERROR_DIR, REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Styling for publication-grade graphs
plt.rcParams.update({
    "font.size": 11,
    "axes.labelsize": 12,
    "axes.titlesize": 13,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "figure.titlesize": 14,
    "font.family": "sans-serif",
})
sns.set_theme(style="whitegrid", palette="deep")


def create_aetln_service(context_mode="hierarchical") -> LemmatizationService:
    """Build a complete AETLN LemmatizationService."""
    morph = MorphologicalEngine()
    sandhi = SandhiEngine()
    conf = ConfidenceEngine()
    ranker = CandidateRanker(conf)
    dict_repo = DictionaryRepository(session=None)
    dict_eng = DictionaryEngine(dict_repo)
    ctx_val = ContextValidator(corpus_repository=None, mode=context_mode)
    corp_val = CorpusValidator(corpus_repository=None)
    mem_repo = TransformationMemoryRepository(session=None)

    # Simple mock history repo
    from unittest.mock import AsyncMock, MagicMock
    hist_repo = MagicMock()
    hist_repo.create = AsyncMock()

    service = LemmatizationService(
        normalizer=UnicodeNormalizerEngine(),
        token_analyzer=TokenAnalyzerEngine(),
        candidate_generator=CandidateGenerator(morph, sandhi),
        confidence_engine=conf,
        ranker=ranker,
        grammar_validator=GrammarValidator(),
        context_validator=ctx_val,
        corpus_validator=corp_val,
        reverse_generator=ReverseGenerator(),
        explainer=ExplainabilityEngine(),
        dictionary_engine=dict_eng,
        graph_builder=EvolutionGraphBuilder(),
        history_repo=hist_repo,
        memory_repo=mem_repo,
    )
    return service


async def evaluate_dictionary_only_baseline(samples, dict_repo):
    """Dictionary-only lookup baseline: if word in dictionary return lemma, else word."""
    y_true = []
    latencies = []
    for s in samples:
        t0 = time.perf_counter()
        matches = await dict_repo.find_by_word(s["word"])
        if not matches:
            matches = await dict_repo.find_by_lemma(s["word"])
        pred = matches[0].lemma if matches else s["word"]
        latencies.append((time.perf_counter() - t0) * 1000)
        y_true.append(pred == s["expected_lemma"])

    acc = np.mean(y_true)
    return {
        "model": "Dictionary-Only Baseline",
        "accuracy": float(acc),
        "precision": float(acc),
        "recall": float(acc),
        "f1_score": float(acc),
        "avg_latency_ms": float(np.mean(latencies)),
        "predictions_correct": y_true,
    }


async def evaluate_rule_only_baseline(samples, morph_engine):
    """Rule-only baseline: applies suffix stripping only without dictionary or context."""
    y_true = []
    latencies = []
    for s in samples:
        t0 = time.perf_counter()
        res = await morph_engine.transform(s["word"])
        pred = res[0].output_word if res else s["word"]
        latencies.append((time.perf_counter() - t0) * 1000)
        y_true.append(pred == s["expected_lemma"])

    acc = np.mean(y_true)
    return {
        "model": "Rule-Only Baseline",
        "accuracy": float(acc),
        "precision": float(acc),
        "recall": float(acc),
        "f1_score": float(acc),
        "avg_latency_ms": float(np.mean(latencies)),
        "predictions_correct": y_true,
    }


async def evaluate_morphology_only_baseline(samples, morph_engine, sandhi_engine):
    """Morphology + Sandhi without confidence ranking or context."""
    y_true = []
    latencies = []
    cand_gen = CandidateGenerator(morph_engine, sandhi_engine)
    analyzer = TokenAnalyzerEngine()
    for s in samples:
        t0 = time.perf_counter()
        features = await analyzer.analyze(s["word"])
        cands = await cand_gen.generate(features)
        pred = cands[0].candidate if cands else s["word"]
        latencies.append((time.perf_counter() - t0) * 1000)
        y_true.append(pred == s["expected_lemma"])

    acc = np.mean(y_true)
    return {
        "model": "Morphology-Only Baseline",
        "accuracy": float(acc),
        "precision": float(acc),
        "recall": float(acc),
        "f1_score": float(acc),
        "avg_latency_ms": float(np.mean(latencies)),
        "predictions_correct": y_true,
    }


async def evaluate_aetln_system(service, samples, model_name="AETLN (Proposed)", isolate_memory=True, context_mode="hierarchical"):
    """Evaluate AETLN service on sample set."""
    eval_service = EvaluationService(service)
    eval_samples = [
        EvaluationSample(
            word=s["word"],
            expected_lemma=s["expected_lemma"],
            pos=s.get("pos"),
            morphological_category=s.get("morphological_category"),
            is_oov=s.get("is_oov", False),
            sentence_context=s.get("sentence_context"),
            left_context=s.get("left_context"),
            right_context=s.get("right_context"),
            dataset_source=s.get("dataset_source"),
        )
        for s in samples
    ]
    req = EvaluationRequest(
        samples=eval_samples,
        isolate_memory=isolate_memory,
        warm_cache=True,
        context_mode=context_mode,
        n_bootstrap=1000,
    )
    report = await eval_service.evaluate(req)

    y_correct = [d["correct"] for d in report.detailed_results]
    confidences = [d.get("confidence", 0.0) for d in report.detailed_results]

    return {
        "model": model_name,
        "accuracy": report.accuracy,
        "exact_match_accuracy": report.exact_match_accuracy,
        "precision": report.precision,
        "recall": report.recall,
        "f1_score": report.f1_score,
        "per_pos_accuracy": report.per_pos_accuracy,
        "morphological_category_accuracy": report.morphological_category_accuracy,
        "in_vocabulary_accuracy": report.in_vocabulary_accuracy,
        "out_of_vocabulary_accuracy": report.out_of_vocabulary_accuracy,
        "context_dependent_accuracy": report.context_dependent_accuracy,
        "reverse_validation_accuracy": report.reverse_validation_accuracy,
        "rule_coverage": report.rule_coverage,
        "dictionary_coverage": report.dictionary_coverage,
        "avg_latency_ms": report.average_execution_time_ms,
        "cold_cache_avg_time_ms": report.cold_cache_avg_time_ms,
        "warm_cache_avg_time_ms": report.warm_cache_avg_time_ms,
        "memory_mb": report.average_memory_usage_mb,
        "confidence_intervals": [ci.model_dump() for ci in report.confidence_intervals],
        "calibration": report.calibration.model_dump() if report.calibration else None,
        "error_analysis": report.error_analysis,
        "cache_statistics": report.cache_statistics,
        "predictions_correct": y_correct,
        "confidences": confidences,
    }


def compute_bootstrap_ci(y_true, n_boot=1000):
    arr = np.array(y_true, dtype=float)
    rng = np.random.default_rng(42)
    means = [np.mean(arr[rng.integers(0, len(arr), len(arr))]) for _ in range(n_boot)]
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def compute_mcnemar(y1, y2):
    b = sum(1 for a, b_pred in zip(y1, y2) if a and not b_pred)
    c = sum(1 for a, b_pred in zip(y1, y2) if not a and b_pred)
    concordant = sum(1 for a, b_pred in zip(y1, y2) if a == b_pred)
    if b + c == 0:
        return {"chi2": 0.0, "p_value": 1.0, "significant": False, "b": b, "c": c}
    stat = ((abs(b - c) - 1.0) ** 2) / (b + c)
    p_val = float(1.0 - stats.chi2.cdf(stat, df=1))
    return {
        "chi2": round(float(stat), 4),
        "p_value": float(p_val),
        "significant": bool(p_val < 0.05),
        "b_superior": b,
        "c_inferior": c,
        "concordant": concordant,
    }


async def main():
    print("=" * 70)
    print("AETLN: COMPREHENSIVE EXPERIMENTAL EVALUATION (ICON 2026)")
    print("=" * 70)

    # 1. Load benchmark test dataset
    test_json_path = BASE_DIR / "data/benchmark/test/benchmark_test.json"
    if not test_json_path.exists():
        print(f"Error: {test_json_path} not found. Run prepare_benchmark_dataset.py first.")
        sys.exit(1)

    with open(test_json_path, encoding="utf-8") as f:
        full_test_samples = json.load(f)

    n_test = len(full_test_samples)
    print(f"Loaded full test benchmark: {n_test} tokens.")

    dict_repo = DictionaryRepository(session=None)
    morph_engine = MorphologicalEngine()
    sandhi_engine = SandhiEngine()

    # 2. Main Comparative Evaluation on Full Test Benchmark (4,041 tokens)
    print("\n--- Running Comparative Evaluation on Full Benchmark ---")
    
    # Baselines
    print("Evaluating Dictionary-Only Baseline...")
    res_dict = await evaluate_dictionary_only_baseline(full_test_samples, dict_repo)
    print(f"  Dictionary-Only Accuracy: {res_dict['accuracy'] * 100:.2f}%")

    print("Evaluating Rule-Only Baseline...")
    res_rule = await evaluate_rule_only_baseline(full_test_samples, morph_engine)
    print(f"  Rule-Only Accuracy: {res_rule['accuracy'] * 100:.2f}%")

    print("Evaluating Morphology-Only Baseline...")
    res_morph = await evaluate_morphology_only_baseline(full_test_samples, morph_engine, sandhi_engine)
    print(f"  Morphology-Only Accuracy: {res_morph['accuracy'] * 100:.2f}%")

    # AETLN Variants (Ablation Study on Context)
    print("Evaluating AETLN (No Context / Ablation)...")
    srv_no_ctx = create_aetln_service(context_mode="none")
    res_no_ctx = await evaluate_aetln_system(srv_no_ctx, full_test_samples, "AETLN (No Context)", context_mode="none")
    print(f"  AETLN (No Context) Accuracy: {res_no_ctx['accuracy'] * 100:.2f}%")

    print("Evaluating AETLN (Bigram Context Only)...")
    srv_bigram = create_aetln_service(context_mode="bigram")
    res_bigram = await evaluate_aetln_system(srv_bigram, full_test_samples, "AETLN (Bigram Context)", context_mode="bigram")
    print(f"  AETLN (Bigram Context) Accuracy: {res_bigram['accuracy'] * 100:.2f}%")

    print("Evaluating AETLN (Trigram Context Only)...")
    srv_trigram = create_aetln_service(context_mode="trigram")
    res_trigram = await evaluate_aetln_system(srv_trigram, full_test_samples, "AETLN (Trigram Context)", context_mode="trigram")
    print(f"  AETLN (Trigram Context) Accuracy: {res_trigram['accuracy'] * 100:.2f}%")

    print("Evaluating AETLN (Sentence-Level Context Only)...")
    srv_sent = create_aetln_service(context_mode="sentence")
    res_sent = await evaluate_aetln_system(srv_sent, full_test_samples, "AETLN (Sentence Context)", context_mode="sentence")
    print(f"  AETLN (Sentence Context) Accuracy: {res_sent['accuracy'] * 100:.2f}%")

    print("Evaluating AETLN (Complete Proposed: Hierarchical Context + Multi-Engine)...")
    srv_full = create_aetln_service(context_mode="hierarchical")
    res_proposed = await evaluate_aetln_system(srv_full, full_test_samples, "AETLN (Complete Proposed)", context_mode="hierarchical")
    print(f"  AETLN (Complete Proposed) Accuracy: {res_proposed['accuracy'] * 100:.2f}%")
    print(f"  F1-Score: {res_proposed['f1_score'] * 100:.2f}%, Precision: {res_proposed['precision'] * 100:.2f}%, Recall: {res_proposed['recall'] * 100:.2f}%")

    # 3. Statistical Significance Tests (McNemar's test paired with Proposed AETLN)
    print("\n--- Computing McNemar's Paired Significance Tests ---")
    mcnemar_dict = compute_mcnemar(res_proposed["predictions_correct"], res_dict["predictions_correct"])
    mcnemar_rule = compute_mcnemar(res_proposed["predictions_correct"], res_rule["predictions_correct"])
    mcnemar_morph = compute_mcnemar(res_proposed["predictions_correct"], res_morph["predictions_correct"])
    mcnemar_bigram = compute_mcnemar(res_proposed["predictions_correct"], res_bigram["predictions_correct"])

    print(f"  vs Dictionary-Only: chi2={mcnemar_dict['chi2']}, p={mcnemar_dict['p_value']:.2e} (Significant: {mcnemar_dict['significant']})")
    print(f"  vs Rule-Only:       chi2={mcnemar_rule['chi2']}, p={mcnemar_rule['p_value']:.2e} (Significant: {mcnemar_rule['significant']})")
    print(f"  vs Morphology-Only: chi2={mcnemar_morph['chi2']}, p={mcnemar_morph['p_value']:.2e} (Significant: {mcnemar_morph['significant']})")
    print(f"  vs Bigram-Only:     chi2={mcnemar_bigram['chi2']}, p={mcnemar_bigram['p_value']:.2e} (Significant: {mcnemar_bigram['significant']})")

    stat_results = {
        "AETLN_vs_Dictionary_Only": mcnemar_dict,
        "AETLN_vs_Rule_Only": mcnemar_rule,
        "AETLN_vs_Morphology_Only": mcnemar_morph,
        "AETLN_vs_Bigram_Only": mcnemar_bigram,
    }
    with open(STATS_DIR / "mcnemar_significance_results.json", "w", encoding="utf-8") as f:
        json.dump(stat_results, f, indent=2)

    # 4. Performance Scaling Across Dataset Sizes (Addressing Reviewer #8 & #9: 100, 200, 300 up to full)
    print("\n--- Evaluating Performance Across Dataset Sizes ---")
    size_steps = [100, 200, 300, 500, 1000, 2000, n_test]
    scaling_results = []

    for size in size_steps:
        sub_samples = full_test_samples[:size]
        dict_eval = await evaluate_dictionary_only_baseline(sub_samples, dict_repo)
        rule_eval = await evaluate_rule_only_baseline(sub_samples, morph_engine)
        aetln_eval = await evaluate_aetln_system(srv_full, sub_samples, "AETLN", isolate_memory=True)

        ci_low, ci_high = compute_bootstrap_ci(aetln_eval["predictions_correct"])
        scaling_results.append({
            "size": size,
            "dict_accuracy": round(dict_eval["accuracy"] * 100, 2),
            "rule_accuracy": round(rule_eval["accuracy"] * 100, 2),
            "aetln_accuracy": round(aetln_eval["accuracy"] * 100, 2),
            "aetln_ci_lower": round(ci_low * 100, 2),
            "aetln_ci_upper": round(ci_high * 100, 2),
            "aetln_f1": round(aetln_eval["f1_score"] * 100, 2),
        })
        print(f"  Size {size:4d}: Dict={dict_eval['accuracy']*100:.1f}%, Rule={rule_eval['accuracy']*100:.1f}%, AETLN={aetln_eval['accuracy']*100:.1f}% [CI: {ci_low*100:.1f}%-{ci_high*100:.1f}%]")

    with open(METRICS_DIR / "dataset_size_scaling.json", "w", encoding="utf-8") as f:
        json.dump(scaling_results, f, indent=2)

    with open(METRICS_DIR / "dataset_size_scaling.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(scaling_results[0].keys()))
        writer.writeheader()
        writer.writerows(scaling_results)

    # 5. Core Comparative Metrics Table (Full Benchmark)
    models_summary = [
        {
            "System": "Dictionary-Only Baseline",
            "Accuracy": round(res_dict["accuracy"] * 100, 2),
            "Precision": round(res_dict["precision"] * 100, 2),
            "Recall": round(res_dict["recall"] * 100, 2),
            "F1_Score": round(res_dict["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_dict["avg_latency_ms"], 2),
        },
        {
            "System": "Rule-Only Baseline",
            "Accuracy": round(res_rule["accuracy"] * 100, 2),
            "Precision": round(res_rule["precision"] * 100, 2),
            "Recall": round(res_rule["recall"] * 100, 2),
            "F1_Score": round(res_rule["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_rule["avg_latency_ms"], 2),
        },
        {
            "System": "Morphology-Only Baseline",
            "Accuracy": round(res_morph["accuracy"] * 100, 2),
            "Precision": round(res_morph["precision"] * 100, 2),
            "Recall": round(res_morph["recall"] * 100, 2),
            "F1_Score": round(res_morph["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_morph["avg_latency_ms"], 2),
        },
        {
            "System": "AETLN (No Context)",
            "Accuracy": round(res_no_ctx["accuracy"] * 100, 2),
            "Precision": round(res_no_ctx["precision"] * 100, 2),
            "Recall": round(res_no_ctx["recall"] * 100, 2),
            "F1_Score": round(res_no_ctx["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_no_ctx["avg_latency_ms"], 2),
        },
        {
            "System": "AETLN (Bigram Context)",
            "Accuracy": round(res_bigram["accuracy"] * 100, 2),
            "Precision": round(res_bigram["precision"] * 100, 2),
            "Recall": round(res_bigram["recall"] * 100, 2),
            "F1_Score": round(res_bigram["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_bigram["avg_latency_ms"], 2),
        },
        {
            "System": "AETLN (Trigram Context)",
            "Accuracy": round(res_trigram["accuracy"] * 100, 2),
            "Precision": round(res_trigram["precision"] * 100, 2),
            "Recall": round(res_trigram["recall"] * 100, 2),
            "F1_Score": round(res_trigram["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_trigram["avg_latency_ms"], 2),
        },
        {
            "System": "AETLN (Sentence Context)",
            "Accuracy": round(res_sent["accuracy"] * 100, 2),
            "Precision": round(res_sent["precision"] * 100, 2),
            "Recall": round(res_sent["recall"] * 100, 2),
            "F1_Score": round(res_sent["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_sent["avg_latency_ms"], 2),
        },
        {
            "System": "AETLN (Complete Proposed)",
            "Accuracy": round(res_proposed["accuracy"] * 100, 2),
            "Precision": round(res_proposed["precision"] * 100, 2),
            "Recall": round(res_proposed["recall"] * 100, 2),
            "F1_Score": round(res_proposed["f1_score"] * 100, 2),
            "Avg_Latency_ms": round(res_proposed["avg_latency_ms"], 2),
        },
    ]

    with open(METRICS_DIR / "overall_comparative_metrics.json", "w", encoding="utf-8") as f:
        json.dump(models_summary, f, indent=2)

    with open(METRICS_DIR / "overall_comparative_metrics.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(models_summary[0].keys()))
        writer.writeheader()
        writer.writerows(models_summary)

    # 6. Ablation Study Report
    ablation_data = [
        {"Component_Configuration": "1. Baseline (Rule-Only)", "Accuracy": res_rule["accuracy"] * 100, "Delta_Acc": 0.0},
        {"Component_Configuration": "2. + Candidate Generator & Sandhi", "Accuracy": res_morph["accuracy"] * 100, "Delta_Acc": (res_morph["accuracy"] - res_rule["accuracy"]) * 100},
        {"Component_Configuration": "3. + Lexical Verification & Grammar", "Accuracy": res_no_ctx["accuracy"] * 100, "Delta_Acc": (res_no_ctx["accuracy"] - res_morph["accuracy"]) * 100},
        {"Component_Configuration": "4. + Directional Bigram Context", "Accuracy": res_bigram["accuracy"] * 100, "Delta_Acc": (res_bigram["accuracy"] - res_no_ctx["accuracy"]) * 100},
        {"Component_Configuration": "5. + Trigram & Sentence Hierarchy", "Accuracy": res_proposed["accuracy"] * 100, "Delta_Acc": (res_proposed["accuracy"] - res_bigram["accuracy"]) * 100},
    ]
    with open(ABLATION_DIR / "ablation_study_results.json", "w", encoding="utf-8") as f:
        json.dump(ablation_data, f, indent=2)

    # 7. Subgroup Performance: POS-wise & Morphological Category Breakdown
    pos_data = [{"POS": k, "Accuracy": round(v * 100, 2)} for k, v in res_proposed["per_pos_accuracy"].items()]
    cat_data = [{"Category": k, "Accuracy": round(v * 100, 2)} for k, v in res_proposed["morphological_category_accuracy"].items()]

    with open(METRICS_DIR / "pos_wise_accuracy.json", "w", encoding="utf-8") as f:
        json.dump(pos_data, f, indent=2)
    with open(METRICS_DIR / "category_wise_accuracy.json", "w", encoding="utf-8") as f:
        json.dump(cat_data, f, indent=2)

    # 8. Vocabulary & Context Breakdown
    vocab_context_breakdown = {
        "in_vocabulary_accuracy": round(res_proposed["in_vocabulary_accuracy"] * 100, 2),
        "out_of_vocabulary_accuracy": round(res_proposed["out_of_vocabulary_accuracy"] * 100, 2),
        "context_dependent_accuracy": round(res_proposed["context_dependent_accuracy"] * 100, 2),
        "reverse_validation_accuracy": round(res_proposed["reverse_validation_accuracy"] * 100, 2),
        "rule_coverage": round(res_proposed["rule_coverage"] * 100, 2),
        "dictionary_coverage": round(res_proposed["dictionary_coverage"] * 100, 2),
        "cold_cache_latency_ms": round(res_proposed["cold_cache_avg_time_ms"], 2),
        "warm_cache_latency_ms": round(res_proposed["warm_cache_avg_time_ms"], 2),
        "speedup_factor": round(res_proposed["cold_cache_avg_time_ms"] / max(0.01, res_proposed["warm_cache_avg_time_ms"]), 2),
        "memory_usage_mb": res_proposed["memory_mb"],
    }
    with open(METRICS_DIR / "detailed_breakdown_metrics.json", "w", encoding="utf-8") as f:
        json.dump(vocab_context_breakdown, f, indent=2)

    # 9. Error Analysis
    with open(ERROR_DIR / "error_taxonomy_breakdown.json", "w", encoding="utf-8") as f:
        json.dump(res_proposed["error_analysis"], f, indent=2)

    # 10. GENERATING ALL 10 PUBLICATION-READY GRAPHS
    print("\n--- Generating Publication-Grade Graphs ---")

    # Fig 1: Accuracy Comparison
    plt.figure(figsize=(9, 5))
    systems = [m["System"].replace(" Baseline", "").replace("AETLN ", "") for m in models_summary[:5]] + ["Complete (Proposed)"]
    accs = [m["Accuracy"] for m in models_summary[:5]] + [res_proposed["accuracy"] * 100]
    colors = ["#7f7f7f", "#bcbd22", "#17becf", "#1f77b4", "#ff7f0e", "#2ca02c"]
    bars = plt.bar(systems, accs, color=colors, edgecolor="black", linewidth=0.8, width=0.6)
    plt.ylabel("Exact-Match Lemma Accuracy (%)")
    plt.title("Comparative Exact-Match Accuracy on Expanded Benchmark (N=4,041)")
    plt.ylim(0, 100)
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2.0, yval + 1.2, f"{yval:.1f}%", ha="center", va="bottom", fontweight="bold")
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig1_accuracy_comparison.png", dpi=300)
    plt.close()

    # Fig 2: Precision, Recall, and F1 Comparison
    plt.figure(figsize=(10, 5))
    m_labels = ["Dictionary", "Rule-Only", "Morphology", "AETLN (Bigram)", "AETLN (Full)"]
    p_vals = [res_dict["precision"]*100, res_rule["precision"]*100, res_morph["precision"]*100, res_bigram["precision"]*100, res_proposed["precision"]*100]
    r_vals = [res_dict["recall"]*100, res_rule["recall"]*100, res_morph["recall"]*100, res_bigram["recall"]*100, res_proposed["recall"]*100]
    f_vals = [res_dict["f1_score"]*100, res_rule["f1_score"]*100, res_morph["f1_score"]*100, res_bigram["f1_score"]*100, res_proposed["f1_score"]*100]
    x = np.arange(len(m_labels))
    width = 0.25
    plt.bar(x - width, p_vals, width, label="Precision", color="#3470a3", edgecolor="black")
    plt.bar(x, r_vals, width, label="Recall", color="#e67e22", edgecolor="black")
    plt.bar(x + width, f_vals, width, label="F1-Score", color="#27ae60", edgecolor="black")
    plt.ylabel("Score (%)")
    plt.title("Precision, Recall, and F1-Score Across Systems (N=4,041)")
    plt.xticks(x, m_labels)
    plt.ylim(0, 105)
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig2_prf1_comparison.png", dpi=300)
    plt.close()

    # Fig 3: Performance Across Dataset Sizes
    plt.figure(figsize=(9, 5))
    sizes = [s["size"] for s in scaling_results]
    dict_accs = [s["dict_accuracy"] for s in scaling_results]
    rule_accs = [s["rule_accuracy"] for s in scaling_results]
    aetln_accs = [s["aetln_accuracy"] for s in scaling_results]
    ci_low = [s["aetln_ci_lower"] for s in scaling_results]
    ci_high = [s["aetln_ci_upper"] for s in scaling_results]

    plt.plot(sizes, aetln_accs, marker="o", color="#2ca02c", linewidth=2.2, label="AETLN (Proposed)")
    plt.fill_between(sizes, ci_low, ci_high, color="#2ca02c", alpha=0.18, label="AETLN 95% CI")
    plt.plot(sizes, rule_accs, marker="s", color="#ff7f0e", linestyle="--", linewidth=1.8, label="Rule-Only Baseline")
    plt.plot(sizes, dict_accs, marker="^", color="#1f77b4", linestyle=":", linewidth=1.8, label="Dictionary-Only Baseline")

    plt.xlabel("Evaluation Sample Size (Tokens)")
    plt.ylabel("Exact-Match Accuracy (%)")
    plt.title("Evaluation Scalability from 100 to 4,041 Tokens")
    plt.xscale("log")
    plt.xticks(sizes, [str(s) for s in sizes])
    plt.ylim(0, 100)
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig3_dataset_size_scaling.png", dpi=300)
    plt.close()

    # Fig 4: POS-wise Performance
    plt.figure(figsize=(10, 5))
    # Select primary POS categories
    core_pos = ["NOUN", "VERB", "ADJ", "ADV", "PROPN", "PRON", "AUX", "NUM"]
    pos_sub = [p for p in core_pos if p in res_proposed["per_pos_accuracy"]]
    acc_sub = [res_proposed["per_pos_accuracy"][p] * 100 for p in pos_sub]
    bars = plt.bar(pos_sub, acc_sub, color="#4c72b0", edgecolor="black", width=0.55)
    plt.ylabel("Accuracy (%)")
    plt.title("AETLN Lemmatization Accuracy by Part of Speech")
    plt.ylim(0, 105)
    for b in bars:
        h = b.get_height()
        plt.text(b.get_x() + b.get_width() / 2.0, h + 1.2, f"{h:.1f}%", ha="center", va="bottom")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig4_pos_performance.png", dpi=300)
    plt.close()

    # Fig 5: OOV vs In-Vocabulary Performance
    plt.figure(figsize=(6, 5))
    vocab_labels = ["In-Vocabulary\n(Known Roots)", "Out-of-Vocabulary\n(Unseen Forms)"]
    vocab_vals = [res_proposed["in_vocabulary_accuracy"] * 100, res_proposed["out_of_vocabulary_accuracy"] * 100]
    bars = plt.bar(vocab_labels, vocab_vals, color=["#2ecc71", "#e74c3c"], edgecolor="black", width=0.45)
    plt.ylabel("Exact-Match Accuracy (%)")
    plt.title("AETLN Robustness: IV vs OOV Tokens")
    plt.ylim(0, 105)
    for b in bars:
        h = b.get_height()
        plt.text(b.get_x() + b.get_width() / 2.0, h + 1.5, f"{h:.1f}%", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig5_oov_vs_iv.png", dpi=300)
    plt.close()

    # Fig 6: Context Ablation: No Context vs Bigram vs Trigram vs Sentence vs Hierarchical
    plt.figure(figsize=(9, 5))
    ctx_models = ["No Context", "Bigram Only", "Trigram Only", "Sentence Only", "Hierarchical (Proposed)"]
    ctx_accs = [res_no_ctx["accuracy"] * 100, res_bigram["accuracy"] * 100, res_trigram["accuracy"] * 100, res_sent["accuracy"] * 100, res_proposed["accuracy"] * 100]
    bars = plt.bar(ctx_models, ctx_accs, color=["#95a5a6", "#3498db", "#9b59b6", "#e67e22", "#27ae60"], edgecolor="black", width=0.55)
    plt.ylabel("Accuracy (%)")
    plt.title("Contribution of Hierarchical Context Scoring Strategy")
    plt.ylim(0, 100)
    for b in bars:
        h = b.get_height()
        plt.text(b.get_x() + b.get_width() / 2.0, h + 1.2, f"{h:.1f}%", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig6_context_ablation.png", dpi=300)
    plt.close()

    # Fig 7: Confidence Calibration Diagram
    plt.figure(figsize=(7, 6))
    if res_proposed["calibration"] and res_proposed["calibration"]["bins"]:
        cbins = res_proposed["calibration"]["bins"]
        conf_pts = [b["confidence"] for b in cbins]
        acc_pts = [b["accuracy"] for b in cbins]
        plt.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Perfect Calibration")
        plt.plot(conf_pts, acc_pts, marker="o", color="#2980b9", linewidth=2.0, label=f"AETLN (ECE={res_proposed['calibration']['expected_calibration_error']:.3f})")
        plt.scatter(conf_pts, acc_pts, color="#c0392b", zorder=5)
    else:
        plt.plot([0, 1], [0, 1], linestyle="--", color="gray", label="Perfect Calibration")
    plt.xlabel("Confidence")
    plt.ylabel("Accuracy")
    plt.title("Confidence Calibration Reliability Diagram")
    plt.xlim(0, 1)
    plt.ylim(0, 1)
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig7_confidence_calibration.png", dpi=300)
    plt.close()

    # Fig 8: Execution Time with & without Transformation Memory
    plt.figure(figsize=(6, 5))
    cache_labels = ["Cold Cache\n(No Memory)", "Warm Cache\n(With Memory)"]
    time_vals = [res_proposed["cold_cache_avg_time_ms"], res_proposed["warm_cache_avg_time_ms"]]
    bars = plt.bar(cache_labels, time_vals, color=["#e74c3c", "#2ecc71"], edgecolor="black", width=0.45)
    plt.ylabel("Average Execution Time (ms / token)")
    plt.title("Execution Latency Profile: Cold vs Warm Cache")
    for b in bars:
        h = b.get_height()
        plt.text(b.get_x() + b.get_width() / 2.0, h + 0.05, f"{h:.2f} ms", ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig8_execution_time_cache.png", dpi=300)
    plt.close()

    # Fig 9: Incremental Architectural Ablation
    plt.figure(figsize=(9, 5))
    stages = [a["Component_Configuration"] for a in ablation_data]
    stg_accs = [a["Accuracy"] for a in ablation_data]
    plt.plot(range(len(stages)), stg_accs, marker="o", color="#2c3e50", linewidth=2.2)
    plt.ylabel("Accuracy (%)")
    plt.title("Stepwise Component Ablation on Expanded Benchmark")
    plt.xticks(range(len(stages)), [f"Stage {i+1}" for i in range(len(stages))])
    plt.ylim(0, 100)
    for i, acc in enumerate(stg_accs):
        plt.text(i, acc + 1.5, f"{acc:.1f}%", ha="center", fontweight="bold")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig9_full_ablation.png", dpi=300)
    plt.close()

    # Fig 10: Error Category Distribution
    plt.figure(figsize=(9, 5))
    err_dict = res_proposed["error_analysis"]
    cleaned_err_keys = [k.replace("_", " ").title() for k, v in err_dict.items() if v > 0]
    cleaned_err_vals = [v for k, v in err_dict.items() if v > 0]
    if cleaned_err_vals:
        bars = plt.bar(cleaned_err_keys, cleaned_err_vals, color="#e74c3c", edgecolor="black", width=0.55)
        plt.ylabel("Number of Error Occurrences")
        plt.title("Error Taxonomy and Distribution in AETLN Predictions")
        plt.xticks(rotation=25, ha="right")
        for b in bars:
            h = b.get_height()
            plt.text(b.get_x() + b.get_width() / 2.0, h + 1.0, f"{h}", ha="center", va="bottom")
    plt.tight_layout()
    plt.savefig(GRAPHS_DIR / "fig10_error_distribution.png", dpi=300)
    plt.close()

    print("Successfully generated all 10 graphs in results/graphs/!")
    print("\n--- Summary of Published Results ---")
    print(f"Total Benchmark Size:        {n_test} tokens")
    print(f"Dictionary-Only Baseline:   {res_dict['accuracy']*100:.2f}%")
    print(f"Rule-Only Baseline:         {res_rule['accuracy']*100:.2f}%")
    print(f"AETLN (No Context):         {res_no_ctx['accuracy']*100:.2f}%")
    print(f"AETLN (Bigram):             {res_bigram['accuracy']*100:.2f}%")
    print(f"AETLN (Complete Proposed):  {res_proposed['accuracy']*100:.2f}%")
    print(f"McNemar p-value vs Bigram:  {mcnemar_bigram['p_value']:.4e} (Significant: {mcnemar_bigram['significant']})")
    print(f"Cold Cache Latency:         {res_proposed['cold_cache_avg_time_ms']:.2f} ms")
    print(f"Warm Cache Latency:         {res_proposed['warm_cache_avg_time_ms']:.2f} ms")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
