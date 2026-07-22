"""Industrial entity extraction and knowledge-graph construction."""

from __future__ import annotations

import re
from typing import Any

REGULATORY = re.compile(
    r"\b(?:ISO|OSHA|ASME|ASTM|IEC|EN|BS|API|NFPA|OISD|PESO|ANSI|DIN|IS|"
    r"Factory Act|Environmental Protection|BIS|QMS|IATF)[- ]?\d[\d.\-]*\b",
    re.I,
)
EQUIPMENT_CODE = re.compile(r"\b[A-Z]{1,6}-\d{2,6}[A-Z]?\b")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
MONEY = re.compile(r"[$₹€£]\s?\d[\d,]*(?:\.\d+)?")
DATE = re.compile(
    r"\b\d{1,2}[/\-][A-Za-z]{3,9}[/\-]\d{2,4}\b|"
    r"\b\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}\b|"
    r"\b[A-Za-z]{3,9}\s\d{1,2},?\s\d{4}\b",
)
PERSON = re.compile(
    r"(?:Inspector|Technician|Approved by|Reported by|Prepared by|Supervisor|"
    r"Signed by|Reviewed by|Author|Manager|Engineer)\s*[:\-]?\s*"
    r"[A-Z][a-zA-Z.\-]+(?:\s[A-Z][a-zA-Z.\-]+){0,2}|"
    r"\b[A-Z]\.\s[A-Z][a-z]+\b",
)

ENTITY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("regulatory", REGULATORY),
    ("code", EQUIPMENT_CODE),
    ("email", EMAIL),
    ("money", MONEY),
    ("date", DATE),
    ("person", PERSON),
]

TYPE_LABEL = {
    "code": "Identifier/Code",
    "regulatory": "Regulatory/Standard",
    "person": "Personnel",
    "date": "Date",
    "email": "Email",
    "money": "Monetary",
    "document": "Document",
}


def extract_entities(text: str) -> list[dict[str, Any]]:
    entities: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for label, pattern in ENTITY_PATTERNS:
        for match in pattern.finditer(text):
            value = match.group(0).strip()
            key = (label, value.lower())
            if key in seen:
                continue
            seen.add(key)
            entities.append(
                {
                    "text": value,
                    "label": label,
                    "start": match.start(),
                    "end": match.end(),
                }
            )

    return entities


def build_document_graph(
    doc_id: str,
    doc_name: str,
    text: str,
) -> dict[str, list[dict[str, str]]]:
    entities = extract_entities(text)
    nodes: list[dict[str, str]] = [
        {"id": doc_id, "label": doc_name, "type": "document"},
    ]
    edges: list[dict[str, str]] = []
    seen_nodes: set[str] = {doc_id}

    for entity in entities:
        node_id = entity["text"]
        if node_id not in seen_nodes:
            nodes.append(
                {
                    "id": node_id,
                    "label": node_id,
                    "type": entity["label"],
                }
            )
            seen_nodes.add(node_id)
        edges.append(
            {
                "source": doc_id,
                "target": node_id,
                "label": "mentions",
            }
        )

    # Cross-link entities that appear in the same sentence
    sentences = re.split(r"[.!?\n]+", text)
    for sentence in sentences:
        sent_entities = extract_entities(sentence)
        ids = [e["text"] for e in sent_entities]
        for i, src in enumerate(ids):
            for tgt in ids[i + 1 :]:
                edges.append(
                    {
                        "source": src,
                        "target": tgt,
                        "label": "co_occurs",
                    }
                )

    return {"nodes": nodes, "edges": edges}


def merge_graphs(graphs: list[dict[str, list]]) -> dict[str, list]:
    node_map: dict[str, dict] = {}
    edges: list[dict] = []
    edge_keys: set[tuple] = set()

    for graph in graphs:
        for node in graph.get("nodes", []):
            node_map[node["id"]] = node
        for edge in graph.get("edges", []):
            key = (edge["source"], edge["target"], edge.get("label", ""))
            if key not in edge_keys:
                edge_keys.add(key)
                edges.append(edge)

    return {"nodes": list(node_map.values()), "edges": edges}
