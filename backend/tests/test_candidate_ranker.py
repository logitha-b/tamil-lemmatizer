"""Unit tests for CandidateRanker."""
import pytest
from app.engines.candidate_ranker import CandidateRanker
from app.engines.confidence_engine import ConfidenceEngine


@pytest.fixture
def ranker() -> CandidateRanker:
    return CandidateRanker(ConfidenceEngine())


def _make_scored(candidate: str, **scores) -> dict:
    defaults = {
        "candidate": candidate,
        "path": [],
        "source_engine": "test",
        "rule_score": 0.5,
        "dictionary_score": 0.5,
        "grammar_score": 0.5,
        "corpus_score": 0.5,
        "context_score": 0.5,
        "transformation_score": 0.5,
        "reverse_validation_score": 0.5,
        "memory_score": 0.5,
        "is_dictionary_verified": False,
        "is_grammar_valid": True,
        "reverse_match": False,
    }
    defaults.update(scores)
    return defaults


def test_rank_returns_sorted_descending(ranker):
    candidates = [
        _make_scored("low", dictionary_score=0.1, rule_score=0.1),
        _make_scored("high", dictionary_score=0.9, rule_score=0.9),
        _make_scored("mid", dictionary_score=0.5, rule_score=0.5),
    ]
    ranked = ranker.rank(candidates)
    assert ranked[0].candidate == "high"
    assert ranked[-1].candidate == "low"


def test_rank_empty_input(ranker):
    assert ranker.rank([]) == []


def test_rank_single_candidate(ranker):
    ranked = ranker.rank([_make_scored("மரம்")])
    assert len(ranked) == 1
    assert ranked[0].candidate == "மரம்"


def test_rank_score_bounded(ranker):
    ranked = ranker.rank([_make_scored("test", rule_score=1.0, dictionary_score=1.0)])
    assert 0.0 <= ranked[0].final_score <= 1.0
