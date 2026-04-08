"""
Table chunker.

Keeps tables as atomic units. If a table exceeds the token limit,
splits at row boundaries and repeats column headers in every sub-chunk.

Rules:
1. NEVER split mid-row.
2. If the table fits within max_tokens, keep it as one chunk.
3. If it exceeds max_tokens, split at row boundaries.
4. ALWAYS prepend column headers to every sub-chunk.
"""

from __future__ import annotations

from typing import Optional

from quantscribe.schemas.etl import ChunkMetadata, PageType, TextChunk
from quantscribe.config import get_settings
from quantscribe.logging_config import get_logger

logger = get_logger("quantscribe.chunking.table")
