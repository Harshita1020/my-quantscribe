"""Embedding pipeline with L2 normalization."""

from __future__ import annotations
import numpy as np
from quantscribe.schemas.etl import TextChunk
from quantscribe.config import get_settings
from quantscribe.logging_config import get_logger

logger = get_logger("quantscribe.embeddings")


class EmbeddingPipeline:
    def __init__(self, model_name: str | None = None):
        from sentence_transformers import SentenceTransformer
        settings = get_settings()
        self.model_name = model_name or settings.embedding_model
        self.model = SentenceTransformer(self.model_name)
        self.max_tokens = settings.embedding_max_tokens
        self.dimension = settings.embedding_dimension
        logger.info("embedding_pipeline_init", model=self.model_name, dim=self.dimension)

    def embed_chunks(self, chunks: list[TextChunk], batch_size: int | None = None) -> np.ndarray:
        settings = get_settings()
        bs = batch_size or settings.embedding_batch_size
        texts = []
        for chunk in chunks:
            approx_tokens = len(chunk.content.split())
            if approx_tokens > self.max_tokens:
                logger.warn("chunk_exceeds_max_tokens", chunk_id=chunk.metadata.chunk_id, approx_tokens=approx_tokens)
            texts.append(chunk.content)
        embeddings = self.model.encode(texts, batch_size=bs, show_progress_bar=True, normalize_embeddings=True)
        logger.info("chunks_embedded", count=len(texts), shape=embeddings.shape)
        return embeddings.astype(np.float32)

    def embed_query(self, query: str) -> np.ndarray:
        embedding = self.model.encode([query], normalize_embeddings=True)
        return embedding.astype(np.float32)