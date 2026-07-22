from agents.base_agent import BaseAgent
from core.knowledge_base import kb


class ComplianceAgent(BaseAgent):
    agent_name = "compliance"
    agent_label = "Quality & Regulatory Compliance Agent"

    def build_prompt(self, query: str, context: str, history: list | None) -> str:
        report = kb.compliance_report()
        gap_summary = "\n".join(
            f"- {fw['name']}: {fw['compliance_score']}% compliant, "
            f"{len(fw['gaps'])} gap(s)"
            for fw in report["frameworks"]
        )
        gap_details = []
        for fw in report["frameworks"]:
            for gap in fw["gaps"]:
                gap_details.append(
                    f"[{fw['name']}] Missing: {gap['topic']} — {gap['recommendation']}"
                )

        return f"""You are a Quality & Regulatory Compliance Intelligence Agent.

Frameworks monitored: Factory Act, OISD, PESO, ISO 45001, ISO 9001, Environmental norms.

Automated gap scan results:
{gap_summary}

Identified gaps:
{chr(10).join(gap_details) or 'No gaps detected in current corpus.'}

Retrieved document context:
{context}

User Question:
{query}

Provide:
1. Direct answer to the compliance question
2. Specific regulatory references found in documents
3. Compliance gaps relevant to this query
4. Recommended corrective actions
5. Evidence needed for audit readiness

Never claim compliance without document evidence. Flag missing documentation explicitly.
"""
