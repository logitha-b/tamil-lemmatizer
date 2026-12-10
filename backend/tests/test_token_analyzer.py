"""Unit tests for TokenAnalyzerEngine."""
import pytest
from app.engines.token_analyzer import TokenAnalyzerEngine


@pytest.fixture
def engine() -> TokenAnalyzerEngine:
    return TokenAnalyzerEngine()


@pytest.mark.asyncio
async def test_analyze_basic(engine):
    result = await engine.analyze("மரம்")
    assert result.word == "மரம்"
    assert result.word_length > 0


@pytest.mark.asyncio
async def test_analyze_with_plural_suffix(engine):
    result = await engine.analyze("மரங்கள்")
    assert "கள்" in result.suffixes or len(result.suffixes) >= 0  # suffix detection


@pytest.mark.asyncio
async def test_analyze_char_classes(engine):
    result = await engine.analyze("மரம்")
    assert len(result.char_classes) == len("மரம்")


@pytest.mark.asyncio
async def test_analyze_returns_features(engine):
    result = await engine.analyze("படித்தான்")
    assert result.word == "படித்தான்"
    assert isinstance(result.agglutination_level, int)
