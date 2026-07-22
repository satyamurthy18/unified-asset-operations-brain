from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from agents.compliance_agent import ComplianceAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.lessons_agent import LessonsAgent
from agents.maintenance_agent import MaintenanceAgent
from agents.rca_agent import RCAAgent
from agents.router import AgentRouter

router = APIRouter(prefix="/chat", tags=["Chat"])

agent_router = AgentRouter()
agents = {
    "knowledge": KnowledgeAgent(),
    "maintenance": MaintenanceAgent(),
    "compliance": ComplianceAgent(),
    "rca": RCAAgent(),
    "lessons": LessonsAgent(),
}


class ChatRequest(BaseModel):
    query: str
    context: str | None = ""
    history: list = []


@router.post("/")
def chat(request: ChatRequest):
    try:
        route = agent_router.route(request.query)
        agent = agents[route["agent"]]
        result = agent.run(request.query, request.history)
        result["route_reason"] = route["reason"]
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
