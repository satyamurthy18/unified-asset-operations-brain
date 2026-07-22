from agents.base_agent import BaseAgent
from services.ai.prompt_builder import PromptBuilder


class MaintenanceAgent(BaseAgent):
    agent_name = "maintenance"
    agent_label = "Maintenance Intelligence Agent"

    def build_prompt(self, query: str, context: str, history: list | None) -> str:
        return f"""You are a Maintenance Intelligence Agent for an industrial plant.

Using ONLY the retrieved context and knowledge graph, provide:
1. Equipment status assessment (if data available)
2. Recommended maintenance actions (preventive/predictive)
3. Priority level (Critical / High / Medium / Low)
4. Estimated impact on uptime if deferred
5. Required spare parts or tools mentioned in documents

If work order history or failure records are in context, reference them specifically.

Retrieved Context:
{context}

User Question:
{query}

Be specific, cite equipment tags/codes from context, and flag data gaps explicitly.
"""
