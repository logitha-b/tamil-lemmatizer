"""Unit tests for UnicodeNormalizerEngine."""
import pytest
from app.engines.unicode_normalizer import UnicodeNormalizerEngine


@pytest.fixture
def engine() -> UnicodeNormalizerEngine:
    return UnicodeNormalizerEngine()


@pytest.mark.asyncio
async def test_normalize_nfc(engine):
    result = await engine.normalize("மரம்")
    assert result.normalized == "மரம்"
    assert result.is_valid_tamil is True
    assert result.unicode_form == "NFC"


@pytest.mark.asyncio
async def test_normalize_strips_zero_width(engine):
    word_with_zwsp = "மரம்\u200B"
    result = await engine.normalize(word_with_zwsp)
    assert "\u200B" not in result.normalized


@pytest.mark.asyncio
async def test_normalize_empty(engine):
    result = await engine.normalize("")
    assert result.normalized == ""
    assert result.is_valid_tamil is False


@pytest.mark.asyncio
async def test_normalize_non_tamil(engine):
    result = await engine.normalize("hello")
    assert result.is_valid_tamil is False


@pytest.mark.asyncio
async def test_normalize_strips_whitespace(engine):
    result = await engine.normalize("  மரம்  ")
    assert result.normalized == "மரம்"


@pytest.mark.asyncio
async def test_is_tamil(engine):
    assert engine.is_tamil("ம") is True
    assert engine.is_tamil("a") is False
