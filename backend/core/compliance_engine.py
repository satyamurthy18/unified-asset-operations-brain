"""Regulatory compliance gap detection for Indian industrial operations."""

from __future__ import annotations

from typing import Any

REGULATORY_FRAMEWORKS: list[dict[str, Any]] = [
    {
        "id": "factory_act",
        "name": "Factories Act, 1948",
        "keywords": [
            "factory act",
            "occupational safety",
            "workplace safety",
            "emergency exit",
            "first aid",
            "working hours",
        ],
        "required_topics": [
            "workplace safety procedures",
            "emergency response plan",
            "personnel training records",
            "incident reporting process",
        ],
    },
    {
        "id": "oisd",
        "name": "OISD Standards (Oil Industry Safety Directorate)",
        "keywords": ["oisd", "oil industry", "hazardous area", "fire safety", "gas detection"],
        "required_topics": [
            "fire and gas detection systems",
            "hazardous area classification",
            "permit to work system",
            "emergency shutdown procedure",
        ],
    },
    {
        "id": "peso",
        "name": "PESO (Petroleum & Explosives Safety Organisation)",
        "keywords": ["peso", "pressure vessel", "explosive", "storage tank", "hydro test"],
        "required_topics": [
            "pressure equipment inspection schedule",
            "certificate of fitness",
            "leak test records",
        ],
    },
    {
        "id": "iso45001",
        "name": "ISO 45001 — Occupational Health & Safety",
        "keywords": ["iso 45001", "iso45001", "ohs", "occupational health"],
        "required_topics": [
            "hazard identification",
            "risk assessment methodology",
            "management review",
            "corrective action tracking",
        ],
    },
    {
        "id": "iso9001",
        "name": "ISO 9001 — Quality Management",
        "keywords": ["iso 9001", "iso9001", "quality management", "qms"],
        "required_topics": [
            "document control procedure",
            "non-conformance handling",
            "internal audit schedule",
            "management of change",
        ],
    },
    {
        "id": "environmental",
        "name": "Environmental Compliance (CPCB / SPCB norms)",
        "keywords": ["cpcb", "spcb", "effluent", "emission", "environmental"],
        "required_topics": [
            "emission monitoring records",
            "effluent treatment procedure",
            "waste disposal log",
        ],
    },
]


def _topic_covered(corpus_lower: str, topic: str) -> bool:
    words = topic.lower().split()
    if len(words) <= 2:
        return topic.lower() in corpus_lower
    hits = sum(1 for w in words if len(w) > 3 and w in corpus_lower)
    return hits >= max(2, len(words) // 2)


def analyze_compliance(corpus_text: str, document_names: list[str]) -> dict[str, Any]:
    corpus_lower = corpus_text.lower()
    frameworks: list[dict] = []
    total_gaps = 0

    for fw in REGULATORY_FRAMEWORKS:
        keyword_hits = sum(1 for kw in fw["keywords"] if kw in corpus_lower)
        applicable = keyword_hits > 0 or any(
            kw in corpus_lower for kw in fw["name"].lower().split()
        )

        if not applicable and fw["id"] in ("factory_act", "iso45001"):
            applicable = True

        gaps: list[dict] = []
        covered: list[str] = []

        for topic in fw["required_topics"]:
            if _topic_covered(corpus_lower, topic):
                covered.append(topic)
            else:
                gaps.append(
                    {
                        "topic": topic,
                        "severity": "high" if applicable else "medium",
                        "recommendation": f"Add or upload documentation covering: {topic}",
                    }
                )

        total_gaps += len(gaps)
        score = round((len(covered) / len(fw["required_topics"])) * 100) if fw["required_topics"] else 100

        frameworks.append(
            {
                "id": fw["id"],
                "name": fw["name"],
                "applicable": applicable,
                "compliance_score": score,
                "topics_covered": covered,
                "gaps": gaps,
                "documents_reviewed": len(document_names),
            }
        )

    overall = round(
        sum(f["compliance_score"] for f in frameworks) / len(frameworks)
    )

    return {
        "overall_score": overall,
        "total_gaps": total_gaps,
        "frameworks": frameworks,
        "summary": (
            f"Reviewed {len(document_names)} document(s). "
            f"Found {total_gaps} compliance gap(s) across {len(frameworks)} frameworks."
        ),
    }
