from fastapi import APIRouter, HTTPException
from backend.api.models import TherapistBriefResponse

router = APIRouter()

# Shared reference to session results (populated by session router)
def _get_results_store():
    from backend.api.routes.session import _results
    return _results


@router.get("/brief", response_model=TherapistBriefResponse)
async def therapist_brief(patient_id: str):
    state = _get_results_store().get(patient_id)
    if not state:
        raise HTTPException(status_code=404, detail="No session results found for this patient.")
    return TherapistBriefResponse(
        therapist_brief=state.get("therapist_brief"),
        therapist_pattern_brief=state.get("therapist_pattern_brief"),
    )
