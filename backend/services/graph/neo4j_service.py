from neo4j import GraphDatabase

from config.settings import settings


class Neo4jService:
    """
    Handles all Neo4j database operations.
    """

    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(
                settings.NEO4J_USERNAME,
                settings.NEO4J_PASSWORD,
            ),
        )

    def close(self):
        self.driver.close()

    def create_graph(self, graph: dict):
        with self.driver.session() as session:
            for node in graph["nodes"]:
                session.execute_write(self._create_node, node)

            for edge in graph["edges"]:
                session.execute_write(self._create_edge, edge)

    @staticmethod
    def _create_node(tx, node):
        query = """
        MERGE (n:Entity {id:$id})
        SET n.label=$label,
            n.type=$type
        """

        tx.run(
            query,
            id=node["id"],
            label=node["label"],
            type=node["type"],
        )

    @staticmethod
    def _create_edge(tx, edge):
        query = """
        MATCH (a:Entity {id:$source})
        MATCH (b:Entity {id:$target})
        MERGE (a)-[r:RELATED_TO {label:$label}]->(b)
        """

        tx.run(
            query,
            source=edge["source"],
            target=edge["target"],
            label=edge["label"],
        )

    def search_entity(self, entity_name: str):
        query = """
        MATCH (n:Entity)
        WHERE toLower(n.label) CONTAINS toLower($name)
        RETURN n
        LIMIT 20
        """

        with self.driver.session() as session:
            result = session.run(query, name=entity_name)
            return [record["n"] for record in result]

    def get_neighbors(self, entity_name: str):
        query = """
        MATCH (a:Entity)-[r]->(b:Entity)
        WHERE a.id=$name
        RETURN a,r,b
        """

        with self.driver.session() as session:
            result = session.run(query, name=entity_name)
            return [record.data() for record in result]