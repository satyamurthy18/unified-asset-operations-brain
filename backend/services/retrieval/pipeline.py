from models.document import Document

from services.retrieval.chunker import DocumentChunker
from services.retrieval.hybrid_search import HybridRetriever


class RetrievalPipeline:

    def __init__(self):
        self.chunker = DocumentChunker()
        self.retriever = HybridRetriever()
        self.documents = {}

    def build(self, documents: list[Document]):
        chunks = []

        for document in documents:
            self.documents[document.id] = document
            chunks.extend(self.chunker.chunk_document(document))

        self.retriever.build_index(chunks)

    def index_document(self, document: Document):
        self.documents[document.id] = document

        chunks = self.chunker.chunk_document(document)

        self.retriever.build_index(chunks)

    def ask(self, question: str):
        return self.retriever.search(question)

    def get_document(self, document_id: str):
        if document_id not in self.documents:
            raise Exception("Document not found")

        return self.documents[document_id]

    def delete_document(self, document_id: str):
        if document_id not in self.documents:
            raise Exception("Document not found")

        del self.documents[document_id]