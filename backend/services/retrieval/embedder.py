from sentence_transformers import SentenceTransformer

from models.document import DocumentChunk


class EmbeddingService:
    """
    Generates semantic embeddings for document chunks.
    """

    def __init__(
        self,
        model_name: str = "BAAI/bge-large-en-v1.5",
    ):
        self.model = SentenceTransformer(model_name)

    def embed_chunks(
        self,
        chunks: list[DocumentChunk],
    ) -> list[list[float]]:

        texts = [chunk.text for chunk in chunks]

        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=True,
        )

        return embeddings.tolist()

    def embed_query(
        self,
        query: str,
    ) -> list[float]:

        embedding = self.model.encode(
            query,
            normalize_embeddings=True,
        )

        return embedding.tolist()