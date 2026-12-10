"""Unit tests for ConfidenceEngine."""
import pytest
from app.engines.confidence_engine import ConfidenceEngine


@pytest.fixture
def engine() -> ConfidenceEngine:
    return ConfidenceEngine()


def test_weighted_score_all_zeros(engine):
    score = engine.compute_weighted_score(0, 0, 0, 0, 0, 0, 0, 0)
    assert score == 0.0


def test_weighted_score_all_ones(engine):
    score = engine.compute_weighted_score(1, 1, 1, 1, 1, 1, 1, 1)
    assert abs(score - 1.0) < 0.001


def test_weighted_score_bounded(engine):
    score = engine.compute_weighted_score(0.8, 0.7, 0.9, 0.6, 0.8, 0.5, 0.7, 0.6)
    assert 0.0 <= score <= 1.0


def test_weighted_score_dictionary_high(engine):
    score_high_dict = engine.compute_weighted_score(0.5, 0.5, 1.0, 0.5, 0.5, 0.5, 0.5, 0.5)
    score_low_dict = engine.compute_weighted_score(0.5, 0.5, 0.0, 0.5, 0.5, 0.5, 0.5, 0.5)
    assert score_high_dict > score_low_dict
