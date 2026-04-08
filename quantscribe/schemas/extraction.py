"""LLM output schemas."""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator


class CitationTrace(BaseModel):
    chunk_id: str = Field(default="")
    bank_name: str
    document_type: str
    fiscal_year: str
    page_number: int = Field(ge=1)
    section_header: Optional[str] = None
    relevance_score: float = Field(default=0.0, ge=0.0, le=1.0)
    source_excerpt: str = Field(max_length=500)


class ExtractedMetric(BaseModel):
    metric_name: str
    metric_value: Optional[float] = None
    metric_unit: Optional[str] = None
    qualitative_value: Optional[str] = None
    confidence: Literal["high", "medium", "low"]
    citation: CitationTrace

    @model_validator(mode="after")
    def ensure_at_least_one_value(self) -> "ExtractedMetric":
        if self.metric_value is None and self.qualitative_value is None:
            self.qualitative_value = "not_disclosed"
        return self


class ThematicExtraction(BaseModel):
    bank_name: str
    fiscal_year: str
    theme: str
    risk_score: float = Field(ge=0.0, le=10.0)
    risk_rating: Literal["very_low", "low", "moderate", "high", "critical"]
    summary: str = Field(max_length=1000)
    extracted_metrics: list[ExtractedMetric] = Field(min_length=1)
    sentiment_score: float = Field(ge=-1.0, le=1.0)