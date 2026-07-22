"""Shared RAG logic for all specialist agents."""

from __future__ import annotations

import time
from typing import Any

from core.knowledge_base import kb
from services.ai.gemini_service import GeminiService
from services.ai.prompt_builder import PromptBuilder


class BaseAgent:
    agent_name = "knowledge"
    agent_label = "Expert Knowledge Copilot"

    def __init__(self) -> None:
        self.llm = GeminiService()
        self.top_k = 6

    def retrieve(self, query: str) -> tuple[str, list[dict]]:
        chunks = kb.search(query, top_k=self.top_k)
        context = "\n\n---\n\n".join(
            f"[Source: {c['document_name']}]\n{c['text']}" for c in chunks
        )
        return context, chunks

    def graph_context(self, query: str) -> str:
        query_lower = query.lower()
        related = []
        for node in kb.graph.get("nodes", []):
            if node["type"] == "document":
                continue
            if any(tok in node["id"].lower() for tok in query_lower.split() if len(tok) > 3):
                related.append(f"- {node['type']}: {node['label']}")
        if not related:
            related = [
                f"- {n['type']}: {n['label']}"
                for n in kb.graph.get("nodes", [])[:15]
                if n["type"] != "document"
            ]
        return "Knowledge Graph entities:\n" + "\n".join(related[:20])

    def format_citations(self, chunks: list[dict]) -> list[dict]:
        seen = set()
        citations = []
        for chunk in chunks:
            key = chunk.get("document_id")
            if key in seen:
                continue
            seen.add(key)
            citations.append(
                {
                    "doc_name": chunk.get("document_name", "Unknown"),
                    "excerpt": chunk.get("excerpt", chunk.get("text", "")[:200]),
                    "document_id": chunk.get("document_id"),
                }
            )
        return citations

    def confidence(self, chunks: list[dict]) -> str:
        if not chunks:
            return "low"
        top = chunks[0].get("score", 0)
        if top >= 0.25:
            return "high"
        if top >= 0.12:
            return "medium"
        return "low"

    def run(self, query: str, history: list | None = None) -> dict[str, Any]:
        start = time.time()
        context, chunks = self.retrieve(query)
        graph_ctx = self.graph_context(query)
        full_context = f"{context}\n\n{graph_ctx}"

        prompt = self.build_prompt(query, full_context, history)
        answer = self._generate(prompt, query, full_context, history)

        kb.record_query()
        doc_ids = {c["document_id"] for c in chunks}
        elapsed = int((time.time() - start) * 1000)

        return {
            "success": True,
            "agent": self.agent_name,
            "agent_label": self.agent_label,
            "answer": answer,
            "citations": self.format_citations(chunks),
            "confidence": self.confidence(chunks),
            "elapsed_ms": elapsed,
            "passages_used": len(chunks),
            "docs_used": len(doc_ids),
        }

    def build_prompt(self, query: str, context: str, history: list | None) -> str:
        return PromptBuilder.build_rag_prompt(query, context, history)

    def _generate(
        self,
        prompt: str,
        query: str,
        context: str,
        history: list | None,
    ) -> str:
        try:
            return self.llm.generate(query=prompt)
        except Exception:
            return self._fallback_answer(query, context)

    @staticmethod
    def _fallback_answer(query: str, context: str) -> str:
        if not context.strip():
            return (
                "No relevant documents found in the knowledge base. "
                "Please upload maintenance records, SOPs, or inspection reports first."
            )
        return (
            f"Based on retrieved documents (offline mode — set GEMINI_API_KEY for full AI answers):\n\n"
            f"Query: {query}\n\n"
            f"Relevant excerpts:\n{context[:1500]}"
        )
