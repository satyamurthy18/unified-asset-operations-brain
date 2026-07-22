from sentence_transformers import CrossEncoder

from models.document import DocumentChunk


class Reranker:

    def __init__(
        self,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
    ):

        self.model = CrossEncoder(model_name)

    def rerank(
        self,
        query: str,
        chunks: list[DocumentChunk],
    ):

        pairs = [
            [query, chunk.text]
            for chunk in chunks
        ]

        scores = self.model.predict(pairs)

        ranked = sorted(
            zip(chunks, scores),
            key=lambda x: x[1],
            reverse=True,
        )

        return [
            c
            for c, _
            in ranked
        ]