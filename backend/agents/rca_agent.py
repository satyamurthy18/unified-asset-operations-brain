from agents.base_agent import BaseAgent


class RCAAgent(BaseAgent):
    agent_name = "rca"
    agent_label = "Root Cause Analysis Agent"

    def build_prompt(self, query: str, context: str, history: list | None) -> str:
        return f"""You are a Root Cause Analysis (RCA) Agent for industrial operations.

Perform structured RCA using ONLY the retrieved evidence:

Problem/Query:
{query}

Evidence from documents and knowledge graph:
{context}

Provide:
1. **Problem Statement** — clear, specific
2. **Timeline** — sequence of events if available in records
3. **Possible Root Causes** — ranked by likelihood with evidence
4. **Contributing Factors** — human, equipment, process, environmental
5. **5-Why Analysis** — at least 3 levels deep
6. **Corrective Actions** — immediate and long-term
7. **Preventive Measures** — to avoid recurrence
8. **Related Equipment/Assets** — tags and cross-references from knowledge graph

Use Ishikawa (fishbone) thinking. Cite specific document excerpts. State confidence level.
"""
