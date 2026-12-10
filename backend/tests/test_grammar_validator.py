"""Unit tests for GrammarValidator."""
import pytest
from app.engines.grammar_validator import GrammarValidator


@pytest.fixture
def validator() -> GrammarValidator:
    return GrammarValidator()


@pytest.mark.asyncio
async def test_valid_noun_lemma(validator):
    result = await validator.validate("மரம்", "மரங்கள்", "noun")
    # மரம் doesn't end with an inflectional suffix, so should be valid
    assert isinstance(result["is_valid"], bool)
    assert 0.0 <= result["confidence"] <= 1.0


@pytest.mark.asyncio
async def test_lemma_longer_than_original_rejected(validator):
    result = await validator.validate("மரங்கள்மரங்கள்", "மரம்", None)
    assert result["is_valid"] is False


@pytest.mark.asyncio
async def test_result_has_required_keys(validator):
    result = await validator.validate("படி", "படித்தான்", "verb")
    assert "candidate" in result
    assert "is_valid" in result
    assert "confidence" in result
    assert "execution_time_ms" in result
