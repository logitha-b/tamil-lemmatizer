"""Unit tests for ExplainabilityEngine."""
import pytest
from app.engines.explainability_engine import ExplainabilityEngine


@pytest.fixture
def engine() -> ExplainabilityEngine:
    return ExplainabilityEngine()


@pytest.mark.asyncio
async def test_explain_returns_required_keys(engine):
    result = await engine.explain(
        original_word="மரங்கள்",
        normalized_word="மரங்கள்",
        all_candidates=[{"candidate": "மரம்", "path": []}],
        selected_candidate={"candidate": "மரம்", "path": []},
        rules_used=["suffix_strip_கள்"],
        dictionary_verified=True,
        grammar_valid=True,
        context_evidence=None,
        corpus_evidence=None,
        reverse_validation={"exact_match": False},
        final_confidence=0.82,
    )
    required_keys = [
        "original_word", "normalized_word", "candidates_evaluated",
        "selected_path", "rules_used", "dictionary_verified",
        "grammar_valid", "reverse_validation_passed",
        "final_confidence", "human_readable",
    ]
    for key in required_keys:
        assert key in result, f"Missing key: {key}"


@pytest.mark.asyncio
async def test_explain_human_readable_contains_lemma(engine):
    result = await engine.explain(
        original_word="படித்தான்",
        normalized_word="படித்தான்",
        all_candidates=[],
        selected_candidate={"candidate": "படி", "path": []},
        rules_used=[],
        dictionary_verified=False,
        grammar_valid=True,
        context_evidence=None,
        corpus_evidence=None,
        reverse_validation={"exact_match": True},
        final_confidence=0.75,
    )
    assert "படி" in result["human_readable"]
    assert "75%" in result["human_readable"]


@pytest.mark.asyncio
async def test_explain_reverse_validation_flag(engine):
    result = await engine.explain(
        original_word="w", normalized_word="w",
        all_candidates=[], selected_candidate={"candidate": "r", "path": []},
        rules_used=[], dictionary_verified=False, grammar_valid=True,
        context_evidence=None, corpus_evidence=None,
        reverse_validation={"exact_match": True},
        final_confidence=0.9,
    )
    assert result["reverse_validation_passed"] is True
