from qdrant_client import QdrantClient
from qdrant_client.http.models import (
    Distance,
    VectorParams,
    PointStruct,
)

from models.document import DocumentChunk


class VectorStore:

    def __init__(
        self,
        collection_name: str = "industrial_documents",
        embedding_size: int = 1024,
    ):

        self.collection_name = collection_name

        self.client = QdrantClient(":memory:")

        collections = [
            c.name
            for c in self.client.get_collections().collections
        ]

        if self.collection_name not in collections:

            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=embedding_size,
                    distance=Distance.COSINE,
                ),
            )

    def index_chunks(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ):

        points = []

        for chunk, embedding in zip(chunks, embeddings):

            payload = {
                "document_id": chunk.document_id,
                "document_name": chunk.document_name,
                "text": chunk.text,
                "section": chunk.metadata.section,
                "token_count": chunk.token_count,
            }

            points.append(
                PointStruct(
                    id=chunk.id,
                    vector=embedding,
                    payload=payload,
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
        )

    def search(
        self,
        embedding: list[float],
        limit: int = 5,
    ):

        return self.client.query_points(
            collection_name=self.collection_name,
            query=embedding,
            limit=limit,
        ).points