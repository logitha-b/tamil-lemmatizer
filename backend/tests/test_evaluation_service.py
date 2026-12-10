"""Unit tests for EvaluationService."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.evaluation_service import EvaluationService
from app.schemas.evaluation import EvaluationRequest, EvaluationSample
from app.schemas.lemma import LemmatizeResponse, LemmaCandidate, ScoreBreakdown


def make_lemmatize_response(word: str, lemma: str, confidence: float = 0.8):
    candidate = MagicMock(spec=LemmaCandidate)
    candidate.candidate = lemma
    candidate.reverse_match = True
    candidate.is_dictionary_verified = True
    candidate.scores = MagicMock(spec=ScoreBreakdown)
    candidate.scores.rule_score = 0.7
    return LemmatizeResponse(
        original_word=word,
        normalized_word=word,
        lemma=lemma,
        confidence=confidence,
        all_candidates=[candidate],
        explanation=None,
        execution_time_ms=5.0,
    )


def make_lemmatize_service(word_to_lemma: dict):
    svc = MagicMock()

    async def mock_lemmatize(req):
        lemma = word_to_lemma.get(req.word, req.word)
        return make_lemmatize_response(req.word, lemma)

    svc.lemmatize = AsyncMock(side_effect=mock_lemmatize)
    return svc


@pytest.mark.asyncio
async def test_evaluation_perfect_accuracy():
    mapping = {"மரம்": "மரம்", "பூ": "பூ"}
    lemmatize_svc = make_lemmatize_service(mapping)
    service = EvaluationService(lemmatize_svc)

    req = EvaluationRequest(samples=[
        EvaluationSample(word="மரம்", expected_lemma="மரம்"),
        EvaluationSample(word="பூ", expected_lemma="பூ"),
    ])
    report = await service.evaluate(req)

    assert report.total_samples == 2
    assert report.accuracy == 1.0
    assert report.f1_score == 1.0


@pytest.mark.asyncio
async def test_evaluation_zero_accuracy():
    mapping = {"மரம்": "wrong"}
    lemmatize_svc = make_lemmatize_service(mapping)
    service = EvaluationService(lemmatize_svc)

    req = EvaluationRequest(samples=[
        EvaluationSample(word="மரம்", expected_lemma="மரம்"),
    ])
    report = await service.evaluate(req)

    assert report.total_samples == 1
    assert report.accuracy == 0.0


@pytest.mark.asyncio
async def test_evaluation_partial_accuracy():
    mapping = {"w1": "correct1", "w2": "wrong"}
    lemmatize_svc = make_lemmatize_service(mapping)
    service = EvaluationService(lemmatize_svc)

    req = EvaluationRequest(samples=[
        EvaluationSample(word="w1", expected_lemma="correct1"),
        EvaluationSample(word="w2", expected_lemma="correct2"),
    ])
    report = await service.evaluate(req)

    assert report.total_samples == 2
    assert report.accuracy == 0.5


@pytest.mark.asyncio
async def test_evaluation_report_has_all_metrics():
    mapping = {"w1": "w1"}
    svc = make_lemmatize_service(mapping)
    service = EvaluationService(svc)
    req = EvaluationRequest(samples=[EvaluationSample(word="w1", expected_lemma="w1")])
    report = await service.evaluate(req)

    assert hasattr(report, "accuracy")
    assert hasattr(report, "precision")
    assert hasattr(report, "recall")
    assert hasattr(report, "f1_score")
    assert hasattr(report, "reverse_validation_accuracy")
    assert hasattr(report, "rule_coverage")
    assert hasattr(report, "dictionary_coverage")
    assert hasattr(report, "average_execution_time_ms")
    assert hasattr(report, "detailed_results")
    assert len(report.detailed_results) == 1
