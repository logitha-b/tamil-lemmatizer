"""Unit tests for TrainingService."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.training_service import TrainingService
from app.schemas.training import TrainingRequest


def make_rule_repo():
    repo = MagicMock()
    repo.get_rules_for_retirement = AsyncMock(return_value=[])
    repo.get_rules_for_promotion = AsyncMock(return_value=[])
    repo.create = AsyncMock()
    repo.update_by_id = AsyncMock(return_value=True)
    repo.increment_success = AsyncMock()
    repo.increment_failure = AsyncMock()
    return repo


def make_evolution_engine(repo):
    from app.engines.rule_evolution_engine import RuleEvolutionEngine
    engine = RuleEvolutionEngine(repo)
    return engine


def make_session():
    session = MagicMock()

    async def mock_execute(stmt):
        result = MagicMock()
        result.scalars.return_value.all.return_value = []
        return result

    session.execute = AsyncMock(side_effect=mock_execute)
    session.flush = AsyncMock()
    return session


@pytest.mark.asyncio
async def test_training_returns_response():
    repo = make_rule_repo()
    evolution = make_evolution_engine(repo)
    session = make_session()
    service = TrainingService(repo, evolution, session)

    req = TrainingRequest(source="rules", max_iterations=10)
    result = await service.run_training(req)

    assert result.rules_created >= 0
    assert result.rules_retired >= 0
    assert result.rules_promoted >= 0
    assert result.execution_time_ms >= 0
    assert isinstance(result.message, str)


@pytest.mark.asyncio
async def test_training_all_source():
    repo = make_rule_repo()
    evolution = make_evolution_engine(repo)
    session = make_session()
    service = TrainingService(repo, evolution, session)

    req = TrainingRequest(source="all", max_iterations=50)
    result = await service.run_training(req)
    assert result is not None


@pytest.mark.asyncio
async def test_training_feedback_source_no_corrections():
    repo = make_rule_repo()
    evolution = make_evolution_engine(repo)
    session = make_session()
    service = TrainingService(repo, evolution, session)

    req = TrainingRequest(source="feedback", max_iterations=10)
    result = await service.run_training(req)
    # No unprocessed corrections in mock → 0 new rules
    assert result.rules_created == 0
