from pydantic import BaseModel, Field
from typing import Optional


class SessionRecord(BaseModel):
    session_id: str
    session_date: str
    surface_topics: list[str]
    analyst_read: str
    tone_marker: str
    avoidance_flags: list[str]
    growth_delta: Optional[dict] = None


class PatientGrowthCard(BaseModel):
    streak_themes: list[str] = Field(..., description="Topics appearing repeatedly across sessions")
    tone_trend: str = Field(..., description="Directional change in emotional tone")
    progress_markers: list[str] = Field(..., description="Concrete observable changes over time")
    weekly_affirmation: str = Field(..., description="One sentence acknowledging the patient's growth")


class TherapistPatternBrief(BaseModel):
    recurring_concerns: list[str] = Field(..., description="Topics flagged across 2+ sessions")
    avoidance_evolution: str = Field(..., description="Has patient started engaging with previously avoided topics?")
    tone_trajectory: str = Field(..., description="Directional change in emotional tone over recent sessions")
    clinical_flag: Optional[str] = Field(None, description="Any pattern warranting clinical attention")
