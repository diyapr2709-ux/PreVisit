from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.agents.growth_agent import GrowthAgent
from backend.schemas.growth import (
    GrowthDelta,
    GrowthSessionSaved,
    PatientGrowthCard,
    SessionData,
    TherapistPatternBrief,
)
from backend.storage.session_store import SessionStore

router = APIRouter(prefix="/growth", tags=["growth"])

_store = SessionStore()
_agent = GrowthAgent(_store)


@router.post("/session", response_model=GrowthSessionSaved)
def save_growth_session(session: SessionData) -> GrowthSessionSaved:
    return _agent.save_session(session)


@router.get("/patient-card/{patient_id}", response_model=PatientGrowthCard)
def get_patient_card(patient_id: str) -> PatientGrowthCard:
    try:
        return _agent.get_patient_growth_card(patient_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/therapist-brief/{patient_id}", response_model=TherapistPatternBrief)
def get_therapist_brief(patient_id: str) -> TherapistPatternBrief:
    try:
        return _agent.get_therapist_pattern_brief(patient_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/delta/{patient_id}", response_model=GrowthDelta)
def get_growth_delta(patient_id: str) -> GrowthDelta:
    try:
        return _agent.get_growth_delta(patient_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
