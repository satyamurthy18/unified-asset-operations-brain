from typing import Dict, List, Optional


class PromptBuilder:
    """
    Builds prompts for different AI tasks.
    """

    SYSTEM_PROMPT = """
You are Unified Asset & Operations Brain.

Responsibilities:
- Answer only using the supplied context whenever possible.
- If information is unavailable, clearly state that.
- Never hallucinate.
- Be concise, factual, and professional.
- Include reasoning only when requested.
"""

    @staticmethod
    def build_rag_prompt(
        query: str,
        context: str,
        history: Optional[List[Dict]] = None,
    ) -> str:
        prompt = [PromptBuilder.SYSTEM_PROMPT]

        if history:
            prompt.append("\nConversation History:")
            for msg in history:
                role = msg.get("role", "user").upper()
                content = msg.get("content", "")
                prompt.append(f"{role}: {content}")

        prompt.append("\nRetrieved Context:")
        prompt.append(context)

        prompt.append("\nUser Question:")
        prompt.append(query)

        prompt.append(
            "\nAnswer using only the retrieved context. "
            "If the answer cannot be determined, explicitly say so."
        )

        return "\n".join(prompt)

    @staticmethod
    def build_summary_prompt(text: str) -> str:
        return f"""
Summarize the following document.

Document:
{text}

Provide:
- Executive Summary
- Key Points
- Risks
- Action Items
"""

    @staticmethod
    def build_entity_prompt(text: str) -> str:
        return f"""
Extract all important entities from the following text.

Return:
- Person
- Organization
- Asset
- Equipment
- Location
- Date
- Process
- Incident

Text:
{text}
"""

    @staticmethod
    def build_rca_prompt(problem: str, context: str) -> str:
        return f"""
Perform Root Cause Analysis.

Problem:
{problem}

Context:
{context}

Provide:
1. Possible Root Causes
2. Evidence
3. Impact
4. Recommended Fixes
5. Preventive Actions
"""

    @staticmethod
    def build_compliance_prompt(text: str) -> str:
        return f"""
Review the following document for compliance issues.

Document:
{text}

Return:
- Compliance Violations
- Missing Information
- Risk Level
- Recommendations
"""