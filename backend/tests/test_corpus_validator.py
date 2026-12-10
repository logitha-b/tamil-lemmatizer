"""Unit tests for CorpusValidator."""
import pytest
from app.engines.corpus_validator import CorpusValidator


@pytest.mark.asyncio
async def test_corpus_validator_no_repo():
    """Without a corpus repo, returns neutral 0.5 score."""
    validator = CorpusValidator(corpus_repository=None)
    result = await validator.validate("மரம்")
    assert result["corpus_score"] == 0.5
    assert result["candidate"] == "மரம்"
    assert "execution_time_ms" in result


@pytest.mark.asyncio
async def test_corpus_validator_with_mock_repo():
    from unittest.mock import AsyncMock, MagicMock
    entry = MagicMock()
    entry.frequency = 10000
    entry.normalized_frequency = 0.01

    repo = MagicMock()
    repo.get_frequency = AsyncMock(return_value=entry)

    validator = CorpusValidator(corpus_repository=repo)
    result = await validator.validate("மரம்")
    assert result["corpus_score"] > 0.5


@pytest.mark.asyncio
async def test_corpus_validator_unseen_word():
    from unittest.mock import AsyncMock, MagicMock
    repo = MagicMock()
    repo.get_frequency = AsyncMock(return_value=None)

    validator = CorpusValidator(corpus_repository=repo)
    result = await validator.validate("unknownword")
    assert result["corpus_score"] == 0.2
