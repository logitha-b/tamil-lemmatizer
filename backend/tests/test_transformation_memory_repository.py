"""Unit tests for TransformationMemoryRepository (uses real DB session via fixture)."""
import pytest
from app.repositories.transformation_memory_repository import (
    TransformationMemoryRepository, compute_path_hash,
)


def test_compute_path_hash_deterministic():
    steps = [{"rule_name": "suffix_strip"}, {"rule_name": "tense_norm"}]
    h1 = compute_path_hash(steps)
    h2 = compute_path_hash(steps)
    assert h1 == h2
    assert len(h1) == 64  # SHA-256 hex


def test_compute_path_hash_different_for_different_steps():
    steps_a = [{"rule_name": "rule_a"}]
    steps_b = [{"rule_name": "rule_b"}]
    assert compute_path_hash(steps_a) != compute_path_hash(steps_b)


def test_compute_path_hash_empty():
    h = compute_path_hash([])
    assert isinstance(h, str)
    assert len(h) == 64
