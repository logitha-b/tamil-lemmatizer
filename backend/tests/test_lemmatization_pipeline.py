"""
Integration tests for the full lemmatization pipeline.
Uses real engine instances with mocked repositories to avoid DB dependency.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock

from app.engines import (
    UnicodeNormalizerEngine, TokenAnalyzerEngine, CandidateGenerator,
    MorphologicalEngine, SandhiEngine, ConfidenceEngine, CandidateRanker,
    GrammarValidator, ContextValidator, CorpusValidator, ReverseGenerator,
    ExplainabilityEngine, DictionaryEngine, EvolutionGraphBuilder,
)
from app.services.lemmatization_service import LemmatizationService
from app.schemas.lemma import LemmatizeRequest, SentenceLemmatizeRequest


def make_mock_dict_engine():
    engine = MagicMock()
    engine.verify = AsyncMock(return_value={
        "is_verified": False, "match_type": None,
        "confidence": 0.0, "matched_lemma": None, "entries": [],
    })
    return engine


def make_mock_history_repo():
    repo = MagicMock()
    repo.create = AsyncMock()
    return repo


def make_mock_memory_repo():
    repo = MagicMock()
    repo.find_best_path = AsyncMock(return_value=None)
    repo.record_successful_path = AsyncMock()
    return repo


def build_service() -> LemmatizationService:
    morph = MorphologicalEngine()
    sandhi = SandhiEngine()
    conf = ConfidenceEngine()
    return LemmatizationService(
        normalizer=UnicodeNormalizerEngine(),
        token_analyzer=TokenAnalyzerEngine(),
        candidate_generator=CandidateGenerator(morph, sandhi),
        confidence_engine=conf,
        ranker=CandidateRanker(conf),
        grammar_validator=GrammarValidator(),
        context_validator=ContextValidator(corpus_repository=None),
        corpus_validator=CorpusValidator(corpus_repository=None),
        reverse_generator=ReverseGenerator(),
        explainer=ExplainabilityEngine(),
        dictionary_engine=make_mock_dict_engine(),
        graph_builder=EvolutionGraphBuilder(),
        history_repo=make_mock_history_repo(),
        memory_repo=make_mock_memory_repo(),
    )


@pytest.mark.asyncio
async def test_lemmatize_simple_word():
    service = build_service()
    req = LemmatizeRequest(word="மரம்", explain=True)
    response = await service.lemmatize(req)

    assert response.original_word == "மரம்"
    assert isinstance(response.lemma, str)
    assert len(response.lemma) > 0
    assert 0.0 <= response.confidence <= 1.0
    assert response.execution_time_ms >= 0.0


@pytest.mark.asyncio
async def test_lemmatize_with_plural_suffix():
    service = build_service()
    req = LemmatizeRequest(word="மரங்கள்", explain=True)
    response = await service.lemmatize(req)

    assert response.original_word == "மரங்கள்"
    assert response.lemma is not None
    # The plural candidate should be in all_candidates
    candidates = [c.candidate for c in response.all_candidates]
    assert len(candidates) >= 1


@pytest.mark.asyncio
async def test_lemmatize_returns_explanation_when_requested():
    service = build_service()
    req = LemmatizeRequest(word="படித்தான்", explain=True)
    response = await service.lemmatize(req)

    assert response.explanation is not None
    assert response.explanation.original_word == "படித்தான்"
    assert isinstance(response.explanation.human_readable, str)
    assert len(response.explanation.human_readable) > 0


@pytest.mark.asyncio
async def test_lemmatize_no_explanation_when_not_requested():
    service = build_service()
    req = LemmatizeRequest(word="மரம்", explain=False)
    response = await service.lemmatize(req)
    assert response.explanation is None


@pytest.mark.asyncio
async def test_lemmatize_records_history():
    service = build_service()
    req = LemmatizeRequest(word="வருகிறான்", explain=False)
    await service.lemmatize(req)
    service._history_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_lemmatize_sentence():
    service = build_service()
    req = SentenceLemmatizeRequest(sentence="மரம் பூ பழம்")
    response = await service.lemmatize_sentence(req)

    assert response.original_sentence == "மரம் பூ பழம்"
    assert len(response.tokens) == 3
    for token in response.tokens:
        assert token.token in ["மரம்", "பூ", "பழம்"]
        assert isinstance(token.lemma, str)
        assert token.position >= 0


@pytest.mark.asyncio
async def test_lemmatize_uses_memory_when_hit():
    service = build_service()
    memory_hit = MagicMock()
    memory_hit.lemma = "மரம்"
    memory_hit.average_confidence = 0.92
    service._memory_repo.find_best_path = AsyncMock(return_value=memory_hit)

    req = LemmatizeRequest(word="மரங்கள்", explain=False)
    response = await service.lemmatize(req)

    assert response.lemma == "மரம்"
    assert response.confidence == 0.92


@pytest.mark.asyncio
async def test_lemmatize_with_context():
    service = build_service()
    req = LemmatizeRequest(
        word="படிக்கிறான்",
        context=["அவன்", "நன்றாக"],
        explain=False,
    )
    response = await service.lemmatize(req)
    assert response.lemma is not None
    assert 0.0 <= response.confidence <= 1.0


@pytest.mark.asyncio
async def test_all_candidates_have_scores():
    service = build_service()
    req = LemmatizeRequest(word="மரங்கள்", explain=False)
    response = await service.lemmatize(req)

    for c in response.all_candidates:
        s = c.scores
        assert 0.0 <= s.dictionary_score <= 1.0
        assert 0.0 <= s.grammar_score <= 1.0
        assert 0.0 <= s.final_score <= 1.0
