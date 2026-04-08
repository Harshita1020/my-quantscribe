"""Peer comparison report schema."""

from __future__ import annotations
from pydantic import BaseModel, Field
from quantscribe.schemas.extraction import ThematicExtraction


class PeerRankEntry(BaseModel):
    bank: str
    risk_score: float = Field(ge=0.0, le=10.0)
    rank: int = Field(ge=1)


class PeerComparisonReport(BaseModel):
    query_theme: str
    peer_group: list[str] = Field(min_length=2)
    extractions: list[ThematicExtraction]
    peer_ranking: list[PeerRankEntry]
    cross_cutting_insights: str = Field(max_length=2000)
    generated_at: str