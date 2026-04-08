"""ETL & Chunking schemas."""

from __future__ import annotations
import hashlib
from enum import Enum
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


class PageType(str, Enum):
    NARRATIVE = "narrative"
    TABULAR = "tabular"
    MIXED = "mixed"
    GRAPHICAL = "graphical"


class ChunkMetadata(BaseModel):
    chunk_id: str
    bank_name: str = Field(examples=["HDFC_BANK", "SBI", "ICICI_BANK", "AXIS_BANK"])
    document_type: Literal["annual_report", "earnings_call", "investor_presentation"]
    fiscal_year: str = Field(pattern=r"^FY\d{2}$")
    page_number: int = Field(ge=1)
    section_header: Optional[str] = None
    page_type: PageType
    chunk_index: int = Field(ge=0)
    token_count: int = Field(ge=1)
    parse_version: str

    @field_validator("bank_name")
    @classmethod
    def normalize_bank_name(cls, v: str) -> str:
        return v.upper().replace(" ", "_").replace("-", "_")

    @staticmethod
    def generate_chunk_id(bank_name, document_type, fiscal_year, page_number, chunk_index) -> str:
        raw = f"{bank_name}_{document_type}_{fiscal_year}_{page_number}_{chunk_index}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]


class ParsedPage(BaseModel):
    page_number: int = Field(ge=1)
    page_type: PageType
    raw_text: Optional[str] = None
    tables: Optional[list[dict]] = None
    extraction_warnings: list[str] = Field(default_factory=list)
    confidence_score: float = Field(ge=0.0, le=1.0)


class TextChunk(BaseModel):
    content: str = Field(min_length=10)
    metadata: ChunkMetadata
    content_type: Literal["narrative", "table_text", "table_structured"]