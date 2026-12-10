"""Unit tests for ContextValidator."""
import pytest
from app.engines.context_validator import ContextValidator


@pytest.mark.asyncio
async def test_context_validator_no_context():
    validator = ContextValidator(corpus_repository=None)
    result = await validator.validate("மரம்", [])
    assert result["context_score"] == 0.5
    assert "evidence" in result


@pytest.mark.asyncio
async def test_context_validator_no_repo():
    validator = ContextValidator(corpus_repository=None)
    result = await validator.validate("மரம்", ["நல்ல", "பெரிய"])
    assert result["context_score"] == 0.5


@pytest.mark.asyncio
async def test_context_validator_with_bigram_hit():
    from unittest.mock import AsyncMock, MagicMock
    entry = MagicMock()
    entry.normalized_frequency = 0.1

    repo = MagicMock()
    repo.get_bigram_frequency = AsyncMock(return_value=entry)

    validator = ContextValidator(corpus_repository=repo)
    result = await validator.validate("மரம்", ["நல்ல"])
    assert result["context_score"] > 0.3
