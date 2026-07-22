from models.document import Document
from services.retrieval.pipeline import RetrievalPipeline


class RetrievalService:
    def __init__(self):
        self.pipeline = RetrievalPipeline()

    def index(self, document: Document):
        self.pipeline.index_document(document)

    def search(self, query: str, top_k: int = 5):
        return self.pipeline.search(
            query=query,
            top_k=top_k,
        )

    def get(self, document_id: str):
        return self.pipeline.get_document(document_id)

    def delete(self, document_id: str):
        self.pipeline.delete_document(document_id)