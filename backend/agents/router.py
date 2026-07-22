from typing import Dict


class AgentRouter:
    """Routes user requests to the appropriate specialist agent."""

    def route(self, query: str) -> Dict:
        text = query.lower()

        if any(w in text for w in [
            "near miss", "near-miss", "incident", "lessons learned",
            "lesson learned", "pattern", "recurring", "systemic",
            "audit finding", "non-conformance", "ncr",
        ]):
            return {"agent": "lessons", "reason": "Lessons learned / failure pattern query."}

        if any(w in text for w in [
            "failure", "fault", "issue", "error", "root cause", "rca",
            "breakdown", "repair", "why did", "downtime cause",
        ]):
            return {"agent": "rca", "reason": "Root Cause Analysis request detected."}

        if any(w in text for w in [
            "compliance", "audit", "policy", "regulation", "standard",
            "iso", "safety", "oisd", "peso", "factory act", "gap",
            "violation", "regulatory",
        ]):
            return {"agent": "compliance", "reason": "Compliance-related request detected."}

        if any(w in text for w in [
            "maintenance", "service", "inspection", "schedule",
            "preventive", "predictive", "equipment", "work order",
            "spare part", "pm schedule", "overhaul",
        ]):
            return {"agent": "maintenance", "reason": "Maintenance request detected."}

        return {"agent": "knowledge", "reason": "General knowledge retrieval."}
