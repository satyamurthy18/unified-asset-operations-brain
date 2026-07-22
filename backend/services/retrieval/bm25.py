from rank_bm25 import BM25Okapi

from models.document import DocumentChunk


class BM25Retriever:

    def __init__(self):

        self.model = None

        self.chunks = []

    def build(
        self,
        chunks: list[DocumentChunk],
    ):

        self.chunks = chunks

        corpus = [
            chunk.text.lower().split()
            for chunk in chunks
        ]

        self.model = BM25Okapi(corpus)

    def search(
        self,
        query: str,
        top_k: int = 5,
    ):

        if self.model is None:
            return []

        scores = self.model.get_scores(
            query.lower().split()
        )

        ranked = sorted(
            zip(self.chunks, scores),
            key=lambda x: x[1],
            reverse=True,
        )

        return ranked[:top_k]