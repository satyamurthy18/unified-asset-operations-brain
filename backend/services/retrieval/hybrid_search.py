from services.retrieval.embedder import EmbeddingService
from services.retrieval.vector_store import VectorStore
from services.retrieval.bm25 import BM25Retriever
from services.retrieval.reranker import Reranker


class HybridRetriever:

    def __init__(self):

        self.embedder = EmbeddingService()

        self.vector_store = VectorStore()

        self.bm25 = BM25Retriever()

        self.reranker = Reranker()

    def build_index(
        self,
        chunks,
    ):

        embeddings = self.embedder.embed_chunks(
            chunks
        )

        self.vector_store.index_chunks(
            chunks,
            embeddings,
        )

        self.bm25.build(
            chunks
        )

    def search(
        self,
        query: str,
        top_k: int = 5,
    ):

        embedding = self.embedder.embed_query(
            query
        )

        vector_results = self.vector_store.search(
            embedding,
            limit=top_k * 2,
        )

        bm25_results = self.bm25.search(
            query,
            top_k * 2,
        )

        merged = {}

        for result in vector_results:

            payload = result.payload

            merged[payload["text"]] = payload

        for chunk, _ in bm25_results:

            merged[chunk.text] = {
                "text": chunk.text,
                "document_id": chunk.document_id,
                "document_name": chunk.document_name,
                "section": chunk.metadata.section,
            }

        return list(
            merged.values()
        )[: top_k * 2]