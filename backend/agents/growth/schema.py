from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field


class GrowthSessionData(BaseModel):
    patient_id: str
    session_id: str
    date: date
    topics: List[str] = Field(default_factory=list)
    tone: str
    avoidance: str
    progress_markers: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


class PatientGrowthCard(BaseModel):
    patient_id: str
    session_count: int
    recurring_topics: List[str]
    tone_trend: str
    avoidance_evolution: str
    progress_markers: List[str]
    summary: str


class TherapistPatternBrief(BaseModel):
    patient_id: str
    top_patterns: List[str]
    suggestions: List[str]
    brief: str


class GrowthDelta(BaseModel):
    patient_id: str
    from_date: Optional[date]
    to_date: Optional[date]
    tone_change: str
    avoidance_change: str
    new_topics: List[str]
    progress_markers_added: List[str]
    delta_summary: str
