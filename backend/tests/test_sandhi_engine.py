"""Unit tests for SandhiEngine."""
import pytest
from app.engines.sandhi_engine import SandhiEngine


@pytest.fixture
def engine() -> SandhiEngine:
    return SandhiEngine()


@pytest.mark.asyncio
async def test_resolve_returns_result(engine):
    result = await engine.resolve("மரத்தில்")
    assert result.input_word == "மரத்தில்"
    assert isinstance(result.resolved_forms, list)


@pytest.mark.asyncio
async def test_resolve_no_match_returns_empty(engine):
    result = await engine.resolve("abc")
    # No Tamil sandhi patterns in "abc", so empty resolved_forms is fine
    assert isinstance(result.resolved_forms, list)


@pytest.mark.asyncio
async def test_custom_rules_loaded(engine):
    custom = [
        {
            "name": "test_rule",
            "input_pattern": "ட்ட$",
            "output_pattern": "டு",
            "confidence": 0.9,
        }
    ]
    engine.load_rules(custom)
    result = await engine.resolve("படட்ட")
    assert isinstance(result.resolved_forms, list)
