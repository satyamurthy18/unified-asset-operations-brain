from fastapi import APIRouter, HTTPException

from services.graph.graph_service import GraphService

router = APIRouter(prefix="/graph", tags=["Knowledge Graph"])

graph_service = GraphService()


@router.get("/entity/{entity}")
def search_entity(entity: str):
    try:
        return {
            "success": True,
            "results": graph_service.search_entity(entity),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/neighbors/{entity}")
def neighbors(entity: str):
    try:
        return {
            "success": True,
            "results": graph_service.get_neighbors(entity),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/build")
def build_graph(text: str):
    try:
        graph = graph_service.build_from_text(text)

        return {
            "success": True,
            "graph": graph,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))