"""Evolution Graph Builder - directed transformation graph using NetworkX."""
from __future__ import annotations
import time
import json
from datetime import datetime, timezone
import networkx as nx
from app.core.logging import get_logger

logger = get_logger(__name__)


class EvolutionGraphBuilder:
    """
    Builds and maintains a directed graph of word transformations.
    - Nodes = intermediate word states
    - Edges = transformation steps with metadata
    Supports persistence, replay, pruning and path finding.
    """

    def __init__(self) -> None:
        self._graph: nx.DiGraph = nx.DiGraph()

    def add_transformation(
        self,
        source_state: str,
        target_state: str,
        transformation_name: str,
        rule_id: str | None = None,
        confidence: float = 0.5,
        execution_time_ms: float = 0.0,
    ) -> None:
        """Add a node-edge pair to the graph."""
        self._graph.add_node(source_state, node_type="intermediate")
        self._graph.add_node(target_state, node_type="intermediate")
        self._graph.add_edge(
            source_state,
            target_state,
            transformation_name=transformation_name,
            rule_id=rule_id,
            confidence=confidence,
            execution_time_ms=execution_time_ms,
            frequency=1,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        logger.debug("graph_edge_added", source=source_state, target=target_state, transform=transformation_name)

    def find_all_paths(self, source: str, target: str) -> list[list[str]]:
        """Find all simple paths from source to target."""
        try:
            return list(nx.all_simple_paths(self._graph, source, target))
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    def get_best_path(self, source: str, target: str) -> list[str] | None:
        """Return the highest-confidence path using edge weight."""
        try:
            # Use negative confidence as weight for shortest path
            for u, v, data in self._graph.edges(data=True):
                self._graph[u][v]["weight"] = 1.0 - data.get("confidence", 0.5)
            path = nx.shortest_path(self._graph, source, target, weight="weight")
            return path
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def prune_low_confidence_edges(self, threshold: float = 0.2) -> int:
        """Remove edges below confidence threshold."""
        to_remove = [
            (u, v) for u, v, d in self._graph.edges(data=True)
            if d.get("confidence", 1.0) < threshold
        ]
        self._graph.remove_edges_from(to_remove)
        # Remove isolated nodes
        isolated = list(nx.isolates(self._graph))
        self._graph.remove_nodes_from(isolated)
        logger.info("graph_pruned", edges_removed=len(to_remove), nodes_removed=len(isolated))
        return len(to_remove)

    def to_dict(self) -> dict:
        """Serialize graph for persistence."""
        return {
            "nodes": list(self._graph.nodes(data=True)),
            "edges": [
                {"source": u, "target": v, **d}
                for u, v, d in self._graph.edges(data=True)
            ],
        }

    def from_dict(self, data: dict) -> None:
        """Restore graph from serialized dict."""
        self._graph = nx.DiGraph()
        for node, attrs in data.get("nodes", []):
            self._graph.add_node(node, **attrs)
        for edge in data.get("edges", []):
            src = edge.pop("source")
            tgt = edge.pop("target")
            self._graph.add_edge(src, tgt, **edge)

    @property
    def node_count(self) -> int:
        return self._graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self._graph.number_of_edges()
