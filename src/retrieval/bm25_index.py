"""A small in-memory BM25 index."""

import math
from collections import Counter

from src.retrieval.notes_loader import Passage
from src.retrieval.text import tokens


class Bm25Index:
    def __init__(self, passages: list[Passage], k1: float = 1.5, b: float = 0.75):
        self.passages, self.k1, self.b = passages, k1, b
        self.by_id = {p.id: p for p in passages}
        self._tf = [Counter(tokens(p.title) + tokens(p.text)) for p in passages]
        self._len = [sum(tf.values()) for tf in self._tf]
        self._avg = sum(self._len) / len(passages)
        df = Counter(t for tf in self._tf for t in tf)
        n = len(passages)
        self._idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def search(self, query: str, k: int = 4) -> list[tuple[Passage, float]]:
        terms = set(tokens(query))
        scored = []
        for passage, tf, length in zip(self.passages, self._tf, self._len, strict=True):
            norm = self.k1 * (1 - self.b + self.b * length / self._avg)
            score = sum(
                self._idf[t] * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in terms if t in tf
            )
            if score > 0:
                scored.append((passage, score))
        return sorted(scored, key=lambda pair: (-pair[1], pair[0].id))[:k]
