from typing import Dict, Optional

from models.document import Document


class DocumentStore:
    """
    In-memory document store.
    Replace with PostgreSQL/MongoDB in production.
    """

    def __init__(self):
        self.documents: Dict[str, Document] = {}

    def add(self, document: Document):
        self.documents[document.id] = document

    def get(self, document_id: str) -> Optional[Document]:
        return self.documents.get(document_id)

    def delete(self, document_id: str):
        if document_id in self.documents:
            del self.documents[document_id]

    def list(self):
        return list(self.documents.values())

    def exists(self, document_id: str) -> bool:
        return document_id in self.documents

    def clear(self):
        self.documents.clear()