from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from agents.compliance_agent import ComplianceAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.lessons_agent import LessonsAgent
from agents.maintenance_agent import MaintenanceAgent
from agents.rca_agent import RCAAgent
from agents.router import AgentRouter
from core.knowledge_base import kb

router = APIRouter(prefix="/api", tags=["Platform API"])

agent_router = AgentRouter()
agents = {
    "knowledge": KnowledgeAgent(),
    "maintenance": MaintenanceAgent(),
    "compliance": ComplianceAgent(),
    "rca": RCAAgent(),
    "lessons": LessonsAgent(),
}


class AskRequest(BaseModel):
    query: str
    history: list = []


@router.get("/documents")
def list_documents():
    return {
        "documents": kb.list_documents(),
        "stats": kb.get_stats(),
    }


@router.get("/documents/{doc_id}")
def get_document(doc_id: str):
    doc = kb.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    try:
        kb.delete_document(doc_id)
        return {"success": True, "stats": kb.get_stats()}
    except KeyError:
        raise HTTPException(status_code=404, detail="Document not found")


@router.delete("/documents")
def clear_documents():
    kb.clear()
    return {"success": True, "stats": kb.get_stats()}


@router.post("/ingest")
async def ingest_files(files: list[UploadFile] = File(...)):
    results = []
    for upload in files:
        try:
            content = await upload.read()
            info = kb.ingest_file(upload.filename or "upload.txt", content)
            results.append({"status": "ingested", "message": "OK", **info})
        except Exception as exc:
            results.append(
                {
                    "status": "error",
                    "message": str(exc),
                    "filename": upload.filename,
                }
            )
    return {
        "results": results,
        "documents": kb.list_documents(),
        "stats": kb.get_stats(),
    }


@router.get("/graph")
def get_graph():
    return kb.graph


@router.post("/ask")
def ask(request: AskRequest):
    route = agent_router.route(request.query)
    agent = agents[route["agent"]]
    result = agent.run(request.query, request.history)
    result["route_reason"] = route["reason"]
    return result


@router.get("/compliance")
def compliance_report():
    if not kb.documents:
        return {
            "success": False,
            "message": "Upload documents first to run compliance analysis.",
            "report": None,
        }
    return {"success": True, "report": kb.compliance_report()}


@router.get("/dashboard")
def dashboard():
    stats = kb.get_stats()
    compliance = kb.compliance_report() if kb.documents else None
    return {
        "stats": stats,
        "compliance_overview": {
            "overall_score": compliance["overall_score"] if compliance else None,
            "total_gaps": compliance["total_gaps"] if compliance else None,
        },
        "agents": [
            {"id": "knowledge", "label": "Expert Knowledge Copilot", "status": "active"},
            {"id": "maintenance", "label": "Maintenance Intelligence", "status": "active"},
            {"id": "compliance", "label": "Regulatory Compliance", "status": "active"},
            {"id": "rca", "label": "Root Cause Analysis", "status": "active"},
            {"id": "lessons", "label": "Lessons Learned Engine", "status": "active"},
        ],
    }


@router.post("/seed-demo")
def seed_demo():
    result = kb.seed_demo()
    return {
        "success": True,
        **result,
        "stats": kb.get_stats(),
        "documents": kb.list_documents(),
    }
