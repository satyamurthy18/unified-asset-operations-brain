from typing import Dict, List


class CitationService:
    """
    Builds citations for retrieved document chunks.
    """

    @staticmethod
    def generate(chunks: List[Dict]) -> List[Dict]:
        citations = []

        seen = set()

        for chunk in chunks:
            source = chunk.get("source", "Unknown")
            page = chunk.get("page", "N/A")

            key = (source, page)

            if key in seen:
                continue

            seen.add(key)

            citations.append(
                {
                    "source": source,
                    "page": page,
                }
            )

        return citations

    @staticmethod
    def format(citations: List[Dict]) -> str:
        if not citations:
            return ""

        lines = ["\nSources:"]

        for i, citation in enumerate(citations, start=1):
            lines.append(
                f"[{i}] {citation['source']} (Page {citation['page']})"
            )

        return "\n".join(lines)

    @staticmethod
    def attach(answer: str, chunks: List[Dict]) -> str:
        citations = CitationService.generate(chunks)

        if not citations:
            return answer

        return answer + "\n\n" + CitationService.format(citations)