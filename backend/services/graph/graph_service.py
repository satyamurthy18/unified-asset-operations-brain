from typing import Dict, Optional

from models.document import Document
from services.graph.graph_builder import GraphBuilder
from services.graph.neo4j_service import Neo4jService


class GraphService:
    """
    High-level service for building and querying the knowledge graph.
    """

    def __init__(self):
        self.builder = GraphBuilder()
        self.neo4j = Neo4jService()

    def build_from_document(self, document: Document) -> Dict:
        graph = self.builder.build(document.text)
        self.neo4j.create_graph(graph)
        return graph

    def build_from_text(self, text: str) -> Dict:
        graph = self.builder.build(text)
        self.neo4j.create_graph(graph)
        return graph

    def search_entity(self, entity_name: str):
        return self.neo4j.search_entity(entity_name)

    def get_neighbors(self, entity_name: str):
        return self.neo4j.get_neighbors(entity_name)

    def visualize_entity(self, entity_name: str) -> Dict:
        entity = self.search_entity(entity_name)
        neighbors = self.get_neighbors(entity_name)

        return {
            "entity": entity,
            "neighbors": neighbors,
        }

    def close(self):
        self.neo4j.close()