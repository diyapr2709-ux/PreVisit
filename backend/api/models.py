from pydantic import BaseModel
from typing import Optional


class ChatRequest(BaseModel):
    patient_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    done: bool
    turn_number: int
    patient_prep_card: Optional[dict] = None
    patient_growth_card: Optional[dict] = None


class SessionResultsResponse(BaseModel):
    patient_prep_card: Optional[dict] = None
    patient_growth_card: Optional[dict] = None


class TherapistBriefResponse(BaseModel):
    therapist_brief: Optional[dict] = None
    therapist_pattern_brief: Optional[dict] = None


class DeleteRequest(BaseModel):
    patient_id: str
