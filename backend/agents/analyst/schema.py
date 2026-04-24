from pydantic import BaseModel, Field
from typing import Optional


class IntakePayload(BaseModel):
    patient_id: str
    raw_transcript: str
    surface_topics: list[str]
    tone_markers: str  # flat | agitated | withdrawn | hopeful
    avoidance_signals: list[str]
    urgency_flag: bool


class PatientPrepCard(BaseModel):
    what_came_up: str = Field(..., description="2-3 plain language sentences about what is on the patient's mind")
    real_vs_surface: str = Field(..., description="Gentle reframe of the underlying concern vs what was said")
    questions_to_bring: list[str] = Field(..., min_length=3, max_length=3)
    affirmation: str = Field(..., description="One sentence validating that showing up matters")


class TherapistBrief(BaseModel):
    session_context: str = Field(..., description="What the patient talked about, tone, and engagement level")
    analyst_read: str = Field(..., description="Real underlying concern beneath the surface complaint")
    avoidance_flags: list[str] = Field(..., description="Topics or patterns the patient avoided or minimized")
    suggested_focus: str = Field(..., description="Recommended opening area for the therapist")
    growth_delta: Optional[dict] = Field(None, description="Change from last session, injected from GROWTH agent")


class AnalystOutput(BaseModel):
    patient_prep_card: PatientPrepCard
    therapist_brief: TherapistBrief
