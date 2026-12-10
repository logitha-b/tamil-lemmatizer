"""Unit tests for EvolutionGraphBuilder."""
import pytest
from app.engines.evolution_graph import EvolutionGraphBuilder


@pytest.fixture
def graph() -> EvolutionGraphBuilder:
    return EvolutionGraphBuilder()


def test_add_transformation(graph):
    graph.add_transformation("மரங்கள்", "மரம்", "suffix_strip", confidence=0.8)
    assert graph.node_count == 2
    assert graph.edge_count == 1


def test_find_all_paths(graph):
    graph.add_transformation("A", "B", "step1")
    graph.add_transformation("B", "C", "step2")
    paths = graph.find_all_paths("A", "C")
    assert len(paths) > 0
    assert paths[0] == ["A", "B", "C"]


def test_get_best_path(graph):
    graph.add_transformation("X", "Y", "high_conf", confidence=0.9)
    graph.add_transformation("X", "Z", "low_conf", confidence=0.2)
    graph.add_transformation("Z", "Y", "mid", confidence=0.5)
    path = graph.get_best_path("X", "Y")
    assert path is not None
    assert "X" in path and "Y" in path


def test_prune_low_confidence(graph):
    g = EvolutionGraphBuilder()
    g.add_transformation("A", "B", "weak", confidence=0.1)
    g.add_transformation("B", "C", "strong", confidence=0.9)
    removed = g.prune_low_confidence_edges(threshold=0.5)
    assert removed == 1


def test_serialization_roundtrip(graph):
    graph.add_transformation("A", "B", "step1", confidence=0.7)
    data = graph.to_dict()
    g2 = EvolutionGraphBuilder()
    g2.from_dict(data)
    assert g2.node_count == graph.node_count
    assert g2.edge_count == graph.edge_count
