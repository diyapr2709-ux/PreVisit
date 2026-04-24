from pydantic import BaseModel
from typing import Optional


class ConversationTurn(BaseModel):
    role: str  # "patient" | "intake"
    content: str


class IntakeChatRequest(BaseModel):
    patient_id: str
    message: str


class IntakeChatResponse(BaseModel):
    reply: str
    done: bool
    turn_number: int


class IntakePayload(BaseModel):
    patient_id: str
    raw_transcript: str
    surface_topics: list[str]
    tone_markers: str
    avoidance_signals: list[str]
    urgency_flag: bool
