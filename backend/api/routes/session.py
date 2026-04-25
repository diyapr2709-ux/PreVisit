import os
from uuid import uuid4
from fastapi import APIRouter, HTTPException
from backend.api.models import ChatRequest, ChatResponse, SessionResultsResponse, DeleteRequest
from backend.agents.intake.agent import start_session, chat, extract_payload, clear_session
from backend.storage.session_store import get_history, get_latest_growth_delta, delete_patient_data
from backend.graph.pipeline import get_pipeline

router = APIRouter()

# In-memory results cache per patient_id (cleared after retrieval)
_results: dict[str, dict] = {}


@router.get("/start")
async def session_start(patient_id: str = None):
    if not patient_id:
        patient_id = os.environ.get("PATIENT_ID", "demo_patient_001")
    opening = start_session(patient_id)
    return {"patient_id": patient_id, "reply": opening}


@router.post("/chat", response_model=ChatResponse)
async def session_chat(req: ChatRequest):
    result = chat(req.patient_id, req.message)

    if result.done:
        try:
            payload = extract_payload(req.patient_id)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Extraction failed: {e}")

        initial_state = {
            "patient_id": payload.patient_id,
            "session_id": str(uuid4()),
            "raw_transcript": payload.raw_transcript,
            "surface_topics": payload.surface_topics,
            "tone_markers": payload.tone_markers,
            "avoidance_signals": payload.avoidance_signals,
            "urgency_flag": payload.urgency_flag,
            "growth_delta": get_latest_growth_delta(payload.patient_id),
            "session_history": get_history(payload.patient_id, limit=4),
        }

        try:
            pipeline = get_pipeline()
            final_state = pipeline.invoke(initial_state)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Pipeline failed: {e}")

        _results[req.patient_id] = final_state
        clear_session(req.patient_id)

        return ChatResponse(
            reply=result.reply,
            done=True,
            turn_number=result.turn_number,
            patient_prep_card=final_state.get("patient_prep_card"),
            patient_growth_card=final_state.get("patient_growth_card"),
        )

    return ChatResponse(reply=result.reply, done=False, turn_number=result.turn_number)


@router.get("/results", response_model=SessionResultsResponse)
async def session_results(patient_id: str):
    state = _results.get(patient_id)
    if not state:
        raise HTTPException(status_code=404, detail="No results found. Complete a session first.")
    return SessionResultsResponse(
        patient_prep_card=state.get("patient_prep_card"),
        patient_growth_card=state.get("patient_growth_card"),
    )


@router.delete("/data")
async def delete_data(req: DeleteRequest):
    delete_patient_data(req.patient_id)
    _results.pop(req.patient_id, None)
    return {"deleted": True, "patient_id": req.patient_id}
