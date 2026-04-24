from __future__ import annotations

from datetime import date, datetime, timezone
from typing import List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SessionData(BaseModel):
    patient_id: str = Field(..., min_length=1)
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    session_date: date = Field(default_factory=lambda: _utc_now().date())
    topics: List[str] = Field(default_factory=list)
    tone_score: float = Field(default=0.0, ge=-1.0, le=1.0)
    avoidance_score: float = Field(default=0.0, ge=0.0, le=10.0)
    progress_markers: List[str] = Field(default_factory=list)
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=_utc_now)


class GrowthSessionSaved(BaseModel):
    patient_id: str
    session_id: str
    total_sessions: int
    saved: bool = True


class PatientGrowthCard(BaseModel):
    patient_id: str
    total_sessions: int
    last_session_date: Optional[date] = None
    recurring_topics: List[str] = Field(default_factory=list)
    tone_trend: str
    avoidance_evolution: str
    progress_markers: List[str] = Field(default_factory=list)


class TherapistPatternBrief(BaseModel):
    patient_id: str
    recurring_topics: List[str] = Field(default_factory=list)
    tone_observation: str
    avoidance_observation: str
    progress_highlights: List[str] = Field(default_factory=list)
    recommended_focus: List[str] = Field(default_factory=list)


class GrowthDelta(BaseModel):
    patient_id: str
    previous_session_id: Optional[str] = None
    latest_session_id: Optional[str] = None
    tone_delta: float = 0.0
    tone_trend: str
    avoidance_delta: float = 0.0
    avoidance_trend: str
    new_topics: List[str] = Field(default_factory=list)
    repeated_topics: List[str] = Field(default_factory=list)
    new_progress_markers: List[str] = Field(default_factory=list)
