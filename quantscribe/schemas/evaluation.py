"""Evaluation schemas."""

from __future__ import annotations
from pydantic import BaseModel, Field


class EvalTestCase(BaseModel):
    test_id: str
    query_theme: str
    bank_name: str
    fiscal_year: str = Field(pattern=r"^FY\d{2}$")
    expected_metrics: dict[str, float]
    expected_pages: list[int]
    source_document: str


class EvalResult(BaseModel):
    test_id: str
    numerical_accuracy: dict[str, bool]
    schema_valid: bool
    context_precision: float = Field(ge=0.0, le=1.0)
    faithfulness: float = Field(ge=0.0, le=1.0)
    retrieval_hit: bool
    overall_pass: bool