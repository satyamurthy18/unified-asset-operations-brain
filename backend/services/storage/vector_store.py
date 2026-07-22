from typing import Dict, List

import numpy as np


class VectorStore:
    """
    Simple in-memory vector database.
    """

    def __init__(self):
        self.embeddings: List[np.ndarray] = []
        self.metadata: List[Dict] = []

    def add(self, embedding: np.ndarray, metadata: Dict):
        self.embeddings.append(embedding)
        self.metadata.append(metadata)

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
    ):
        if not self.embeddings:
            return []

        scores = []

        for i, embedding in enumerate(self.embeddings):
            similarity = np.dot(
                query_embedding,
                embedding,
            ) / (
                np.linalg.norm(query_embedding)
                * np.linalg.norm(embedding)
            )

            scores.append((similarity, self.metadata[i]))

        scores.sort(reverse=True, key=lambda x: x[0])

        return scores[:top_k]

    def clear(self):
        self.embeddings.clear()
        self.metadata.clear()