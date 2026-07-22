from storage.document_store import DocumentStore
from storage.graph_store import GraphStore
from storage.vector_store import VectorStore


class Storage:
    def __init__(self):
        self.documents = DocumentStore()
        self.vectors = VectorStore()
        self.graph = GraphStore()


storage = Storage()