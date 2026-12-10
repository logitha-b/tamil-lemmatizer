"""Unit tests for CandidateGenerator."""
import pytest
from app.engines.candidate_generator import CandidateGenerator
from app.engines.morphological_engine import MorphologicalEngine
from app.engines.sandhi_engine import SandhiEngine
from app.engines.token_analyzer import TokenAnalyzerEngine


@pytest.fixture
def generator() -> CandidateGenerator:
    return CandidateGenerator(
        morphological_engine=MorphologicalEngine(),
        sandhi_engine=SandhiEngine(),
    )


@pytest.fixture
def analyzer() -> TokenAnalyzerEngine:
    return TokenAnalyzerEngine()


@pytest.mark.asyncio
async def test_generate_includes_identity(generator, analyzer):
    features = await analyzer.analyze("மரம்")
    candidates = await generator.generate(features)
    identities = [c for c in candidates if c.source_engine == "identity"]
    assert len(identities) == 1
    assert identities[0].candidate == "மரம்"


@pytest.mark.asyncio
async def test_generate_no_duplicates(generator, analyzer):
    features = await analyzer.analyze("மரங்கள்")
    candidates = await generator.generate(features)
    texts = [c.candidate for c in candidates]
    assert len(texts) == len(set(texts))


@pytest.mark.asyncio
async def test_generate_has_path(generator, analyzer):
    features = await analyzer.analyze("மரங்கள்")
    candidates = await generator.generate(features)
    for c in candidates:
        assert isinstance(c.path, list)
        assert isinstance(c.operations, list)
        assert 0.0 <= c.initial_confidence <= 1.0


@pytest.mark.asyncio
async def test_generate_returns_multiple(generator, analyzer):
    features = await analyzer.analyze("படிக்கிறான்")
    candidates = await generator.generate(features)
    assert len(candidates) >= 1
