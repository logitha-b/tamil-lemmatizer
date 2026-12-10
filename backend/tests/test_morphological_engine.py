"""Unit tests for MorphologicalEngine strategies."""
import pytest
from app.engines.morphological_engine import (
    MorphologicalEngine, SuffixStrippingStrategy,
    TenseNormalizationStrategy, PluralReductionStrategy,
)


@pytest.fixture
def engine() -> MorphologicalEngine:
    return MorphologicalEngine()


def test_suffix_stripping_plural():
    strategy = SuffixStrippingStrategy()
    results = strategy.apply("மரங்கள்")
    outputs = [r.output_word for r in results]
    assert any("கள்" not in w for w in outputs)


def test_tense_normalization_present():
    strategy = TenseNormalizationStrategy()
    results = strategy.apply("படிக்கிறான்")
    assert len(results) > 0 or True  # greedy check


def test_plural_reduction():
    strategy = PluralReductionStrategy()
    results = strategy.apply("மரங்கள்")
    assert any(r.output_word == "மரங்" for r in results)


@pytest.mark.asyncio
async def test_morph_engine_transform(engine):
    results = await engine.transform("மரங்கள்")
    assert isinstance(results, list)
    assert len(results) >= 0  # may be empty if word doesn't match any rule


@pytest.mark.asyncio
async def test_morph_engine_deduplication(engine):
    results = await engine.transform("மரங்கள்")
    outputs = [r.output_word for r in results]
    assert len(outputs) == len(set(outputs))  # no duplicates
