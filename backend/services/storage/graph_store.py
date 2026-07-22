from typing import Dict, List


class GraphStore:
    """
    Stores graph data in memory.
    Neo4j remains the persistent graph database.
    """

    def __init__(self):
        self.nodes: Dict[str, Dict] = {}
        self.edges: List[Dict] = []

    def add_graph(self, graph: Dict):
        for node in graph["nodes"]:
            self.nodes[node["id"]] = node

        self.edges.extend(graph["edges"])

    def get_nodes(self):
        return list(self.nodes.values())

    def get_edges(self):
        return self.edges

    def clear(self):
        self.nodes.clear()
        self.edges.clear()