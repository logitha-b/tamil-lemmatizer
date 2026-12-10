from fastapi import APIRouter, Depends
from app.engines.evolution_graph import EvolutionGraphBuilder
from app.dependencies import get_graph_builder

router = APIRouter(prefix="/graph", tags=["Graph"])

@router.get("")
async def get_graph(graph: EvolutionGraphBuilder = Depends(get_graph_builder)) -> dict:
    return {"node_count": graph.node_count, "edge_count": graph.edge_count, "graph": graph.to_dict()}
