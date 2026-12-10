"""Unit tests for RuleEvolutionEngine."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from app.engines.rule_evolution_engine import RuleEvolutionEngine


def make_mock_rule(rule_id, success, failure, confidence, freq=15):
    rule = MagicMock()
    rule.id = rule_id
    rule.rule_name = f"rule_{rule_id}"
    rule.success_count = success
    rule.failure_count = failure
    rule.confidence_score = confidence
    rule.frequency = freq
    return rule


@pytest.fixture
def engine():
    repo = MagicMock()
    repo.increment_success = AsyncMock()
    repo.increment_failure = AsyncMock()
    repo.update_by_id = AsyncMock(return_value=True)
    repo.get_rules_for_retirement = AsyncMock(return_value=[])
    repo.get_rules_for_promotion = AsyncMock(return_value=[])
    return RuleEvolutionEngine(repo)


@pytest.mark.asyncio
async def test_compute_confidence_zero(engine):
    score = await engine.compute_confidence(0, 0)
    assert score == 0.5


@pytest.mark.asyncio
async def test_compute_confidence_all_success(engine):
    score = await engine.compute_confidence(100, 0)
    assert score > 0.9


@pytest.mark.asyncio
async def test_compute_confidence_all_failure(engine):
    score = await engine.compute_confidence(0, 100)
    assert score < 0.1


@pytest.mark.asyncio
async def test_compute_confidence_bounded(engine):
    score = await engine.compute_confidence(50, 50)
    assert 0.0 <= score <= 1.0


@pytest.mark.asyncio
async def test_update_rule_success(engine):
    await engine.update_rule_outcome("rule-1", success=True)
    engine._repo.increment_success.assert_called_once_with("rule-1")
    engine._repo.increment_failure.assert_not_called()


@pytest.mark.asyncio
async def test_update_rule_failure(engine):
    await engine.update_rule_outcome("rule-1", success=False)
    engine._repo.increment_failure.assert_called_once_with("rule-1")


@pytest.mark.asyncio
async def test_evolution_cycle_empty(engine):
    result = await engine.run_evolution_cycle()
    assert result["retired"] == 0
    assert result["promoted"] == 0
    assert "execution_time_ms" in result


@pytest.mark.asyncio
async def test_discover_rules_from_corrections(engine):
    corrections = [
        {"original_word": "மரங்கள்", "correct_lemma": "மரம்"},
        {"original_word": "மலர்கள்", "correct_lemma": "மலர்"},
    ]
    # Not enough observations (threshold=10), so empty result expected
    result = await engine.discover_rules_from_corrections(corrections)
    assert isinstance(result, list)


@pytest.mark.asyncio
async def test_discover_rules_sufficient_observations(engine):
    # Create 15 identical corrections so the suffix hits the threshold
    suffix = "கள்"
    corrections = [
        {"original_word": f"word{i}{suffix}", "correct_lemma": f"word{i}"}
        for i in range(15)
    ]
    result = await engine.discover_rules_from_corrections(corrections)
    assert len(result) >= 1
    assert any(suffix in r["pattern"] for r in result)
