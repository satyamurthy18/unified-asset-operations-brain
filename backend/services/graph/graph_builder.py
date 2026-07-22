from typing import Dict, List

from services.graph.entity_extractor import EntityExtractor
from services.graph.relationship_extractor import RelationshipExtractor


class GraphBuilder:
    """
    Builds a knowledge graph representation from document text.
    """

    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.relationship_extractor = RelationshipExtractor()

    def build(self, text: str) -> Dict:
        entities = self.entity_extractor.extract(text)
        relationships = self.relationship_extractor.extract(text)

        nodes = self._build_nodes(entities)
        edges = self._build_edges(relationships)

        return {
            "nodes": nodes,
            "edges": edges,
        }

    def _build_nodes(self, entities: List[Dict]) -> List[Dict]:
        nodes = []
        seen = set()

        for entity in entities:
            key = (entity["text"], entity["label"])

            if key in seen:
                continue

            seen.add(key)

            nodes.append(
                {
                    "id": entity["text"],
                    "label": entity["text"],
                    "type": entity["label"],
                }
            )

        return nodes

    def _build_edges(self, relationships: List[Dict]) -> List[Dict]:
        edges = []

        for relation in relationships:
            edges.append(
                {
                    "source": relation["source"],
                    "target": relation["target"],
                    "label": relation["relation"],
                }
            )

        return edges
