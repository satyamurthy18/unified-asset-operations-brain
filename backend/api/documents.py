from fastapi import APIRouter, File, HTTPException, UploadFile

from services.graph.graph_service import GraphService
from services.ingestion.ingestion_service import IngestionService
from services.retrieval.pipeline import RetrievalPipeline

router = APIRouter(prefix="/documents", tags=["Documents"])

ingestion_service = IngestionService()
retrieval_pipeline = RetrievalPipeline()
graph_service = GraphService()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    try:
        contents = await file.read()

        with open(file.filename, "wb") as f:
            f.write(contents)

        document = ingestion_service.ingest(file.filename)

        retrieval_pipeline.index_document(document)

        graph = graph_service.build_from_document(document)

        return {
            "success": True,
            "document_id": document.id,
            "filename": document.name,
            "graph_nodes": len(graph["nodes"]),
            "graph_edges": len(graph["edges"]),
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}")
def get_document(document_id: str):
    try:
        document = retrieval_pipeline.get_document(document_id)

        return {
            "success": True,
            "document": document,
        }

    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{document_id}")
def delete_document(document_id: str):
    try:
        retrieval_pipeline.delete_document(document_id)

        return {
            "success": True,
            "message": "Document deleted successfully.",
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))