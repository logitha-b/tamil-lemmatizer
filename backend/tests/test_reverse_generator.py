"""Unit tests for ReverseGenerator."""
import pytest
from app.engines.reverse_generator import ReverseGenerator


@pytest.fixture
def generator() -> ReverseGenerator:
    return ReverseGenerator()


@pytest.mark.asyncio
async def test_reverse_exact_match(generator):
    # If lemma == original and path is identity
    result = await generator.validate(
        original_word="மரம்",
        lemma="மரம்",
        transformation_path=[{"step": "identity", "input": "மரம்", "output": "மரம்"}],
    )
    assert result["exact_match"] is True
    assert result["confidence"] == 0.9


@pytest.mark.asyncio
async def test_reverse_mismatch(generator):
    result = await generator.validate(
        original_word="மரங்கள்",
        lemma="மரம்",
        transformation_path=[],
    )
    assert result["exact_match"] is False
    assert result["confidence"] == 0.2


@pytest.mark.asyncio
async def test_reverse_returns_dict(generator):
    result = await generator.validate("test", "test", [])
    assert "regenerated" in result
    assert "execution_time_ms" in result
