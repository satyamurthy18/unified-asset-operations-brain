from typing import Dict, List, Optional

from services.ai.citation_service import CitationService


class ResponseFormatter:
    """
    Formats AI responses into a standardized API response.
    """

    @staticmethod
    def success(
        answer: str,
        chunks: Optional[List[Dict]] = None,
        graph: Optional[Dict] = None,
    ) -> Dict:
        citations = []

        if chunks:
            citations = CitationService.generate(chunks)
            answer = CitationService.attach(answer, chunks)

        return {
            "success": True,
            "answer": answer,
            "citations": citations,
            "graph": graph or {},
        }

    @staticmethod
    def error(message: str) -> Dict:
        return {
            "success": False,
            "answer": "",
            "error": message,
            "citations": [],
            "graph": {},
        }

    @staticmethod
    def document_summary(summary: str, metadata: Dict) -> Dict:
        return {
            "success": True,
            "summary": summary,
            "metadata": metadata,
        }

    @staticmethod
    def graph_response(
        nodes: List[Dict],
        edges: List[Dict],
    ) -> Dict:
        return {
            "success": True,
            "nodes": nodes,
            "edges": edges,
        }

    @staticmethod
    def chat_response(
        answer: str,
        chunks: Optional[List[Dict]] = None,
        graph: Optional[Dict] = None,
        history: Optional[List[Dict]] = None,
    ) -> Dict:
        citations = []

        if chunks:
            citations = CitationService.generate(chunks)
            answer = CitationService.attach(answer, chunks)

        return {
            "success": True,
            "answer": answer,
            "citations": citations,
            "graph": graph or {},
            "history": history or [],
        }