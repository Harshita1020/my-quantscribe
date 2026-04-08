"""FAISS index wrapper for a single bank."""

from __future__ import annotations
import json
from pathlib import Path
import faiss
import numpy as np
from quantscribe.schemas.etl import TextChunk
from quantscribe.logging_config import get_logger

logger = get_logger("quantscribe.retrieval.bank_index")


class BankIndex:
    def __init__(self, index_name: str, dimension: int = 384):
        self.index_name = index_name
        self.dimension = dimension
        self.index = faiss.IndexFlatIP(dimension)
        self.metadata_store: list[dict] = []

    @property
    def size(self) -> int:
        return self.index.ntotal

    def add(self, embeddings: np.ndarray, chunks: list[TextChunk]) -> None:
        self.index.add(embeddings)
        for chunk in chunks:
            entry = chunk.metadata.model_dump()
            entry["content"] = chunk.content
            entry["content_type"] = chunk.content_type
            self.metadata_store.append(entry)
        logger.info("vectors_added", index=self.index_name, count=len(embeddings), total=self.size)

    def search(self, query_vector: np.ndarray, top_k: int = 5) -> list[dict]:
        if self.size == 0:
            return []
        scores, indices = self.index.search(query_vector, min(top_k, self.size))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            results.append({"metadata": self.metadata_store[idx], "score": float(score)})
        return results

    def save(self, directory: str | Path) -> None:
        dir_path = Path(directory)
        dir_path.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(dir_path / f"{self.index_name}.faiss"))
        with open(dir_path / f"{self.index_name}_metadata.json", "w", encoding="utf-8") as f:
            json.dump(self.metadata_store, f, indent=2, ensure_ascii=False)
        logger.info("index_saved", index=self.index_name, vectors=self.size)

    def load(self, directory: str | Path) -> None:
        dir_path = Path(directory)
        self.index = faiss.read_index(str(dir_path / f"{self.index_name}.faiss"))
        with open(dir_path / f"{self.index_name}_metadata.json", "r", encoding="utf-8") as f:
            self.metadata_store = json.load(f)
        logger.info("index_loaded", index=self.index_name, vectors=self.size)