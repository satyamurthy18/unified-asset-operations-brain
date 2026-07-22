from agents.base_agent import BaseAgent


class LessonsAgent(BaseAgent):
    agent_name = "lessons"
    agent_label = "Lessons Learned & Failure Intelligence"

    def build_prompt(self, query: str, context: str, history: list | None) -> str:
        return f"""You are a Lessons Learned & Failure Intelligence Engine.

Analyze incident reports, near-miss records, audit findings, and quality non-conformances
in the retrieved context to identify systemic patterns.

Query:
{query}

Retrieved historical records:
{context}

Provide:
1. **Pattern Analysis** — recurring failure modes or near-miss themes
2. **Systemic Issues** — organizational/process gaps (not just one-off events)
3. **Cross-Document Links** — equipment, procedures, or teams involved repeatedly
4. **Proactive Warnings** — conditions that could lead to similar incidents
5. **Recommended Actions** — for operations, maintenance, and management
6. **Industry Best Practices** — general guidance where internal data is thin

Highlight patterns invisible to individual document review. Prioritize safety-critical findings.
"""
