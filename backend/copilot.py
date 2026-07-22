from agents.compliance_agent import ComplianceAgent
from agents.knowledge_agent import KnowledgeAgent
from agents.lessons_agent import LessonsAgent
from agents.maintenance_agent import MaintenanceAgent
from agents.rca_agent import RCAAgent
from agents.router import AgentRouter


class Copilot:
    """Main AI Copilot with multi-agent routing."""

    def __init__(self):
        self.router = AgentRouter()
        self.agents = {
            "knowledge": KnowledgeAgent(),
            "maintenance": MaintenanceAgent(),
            "compliance": ComplianceAgent(),
            "rca": RCAAgent(),
            "lessons": LessonsAgent(),
        }

    def chat(self, query: str, context: str = "", history=None):
        route = self.router.route(query)
        agent = self.agents[route["agent"]]
        result = agent.run(query, history)
        result["route_reason"] = route["reason"]
        return result


copilot = Copilot()
