import json
import os
from typing import Optional
import anthropic
from .schema import PatientGrowthCard, TherapistPatternBrief
from .prompts import GROWTH_SYSTEM_PROMPT, GROWTH_PATIENT_TOOL, GROWTH_THERAPIST_TOOL

_client: Optional[anthropic.Anthropic] = None

def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    return _client

MODEL = os.environ.get("MODEL", "claude-sonnet-4-6")

FIRST_SESSION_GROWTH_CARD = PatientGrowthCard(
    streak_themes=[],
    tone_trend="This is your first session — we'll start tracking your journey from here.",
    progress_markers=[],
    weekly_affirmation="Starting therapy takes courage. You showed up, and that matters."
)

FIRST_SESSION_PATTERN_BRIEF = TherapistPatternBrief(
    recurring_concerns=[],
    avoidance_evolution="First session — no prior history to compare.",
    tone_trajectory="Baseline session.",
    clinical_flag=None
)


def _build_history_prompt(current: dict, history: list[dict]) -> str:
    sessions = history + [current]
    records = []
    for i, s in enumerate(sessions, 1):
        records.append(
            f"Session {i} ({s.get('session_date', 'unknown date')}):\n"
            f"  Topics: {', '.join(s.get('surface_topics', []))}\n"
            f"  Tone: {s.get('tone_marker', 'unknown')}\n"
            f"  Real concern (analyst read): {s.get('analyst_read', '')}\n"
            f"  Avoided: {', '.join(s.get('avoidance_flags', []))}"
        )
    return "\n\n".join(records)


def _compute_growth(current: dict, history: list[dict]) -> tuple[PatientGrowthCard, TherapistPatternBrief, dict]:
    prompt = _build_history_prompt(current, history)

    patient_resp = _get_client().messages.create(
        model=MODEL,
        max_tokens=1024,
        system=GROWTH_SYSTEM_PROMPT,
        tools=[GROWTH_PATIENT_TOOL],
        tool_choice={"type": "tool", "name": "generate_patient_growth_card"},
        messages=[{"role": "user", "content": prompt}],
    )
    patient_block = next(b for b in patient_resp.content if b.type == "tool_use")
    patient_card = PatientGrowthCard(**patient_block.input)

    therapist_resp = _get_client().messages.create(
        model=MODEL,
        max_tokens=1024,
        system=GROWTH_SYSTEM_PROMPT,
        tools=[GROWTH_THERAPIST_TOOL],
        tool_choice={"type": "tool", "name": "generate_therapist_pattern_brief"},
        messages=[{"role": "user", "content": prompt}],
    )
    therapist_block = next(b for b in therapist_resp.content if b.type == "tool_use")
    pattern_brief = TherapistPatternBrief(**therapist_block.input)

    growth_delta = {
        "streak_themes": patient_card.streak_themes,
        "tone_trend": patient_card.tone_trend,
        "recurring_concerns": pattern_brief.recurring_concerns,
        "avoidance_evolution": pattern_brief.avoidance_evolution,
    }

    return patient_card, pattern_brief, growth_delta


def run_growth(state: dict) -> dict:
    """LangGraph GROWTH_node — saves session, computes longitudinal patterns, returns growth cards."""
    from backend.storage.session_store import save_session

    patient_id = state.get("patient_id", "unknown")
    history = state.get("session_history", [])

    current_session = {
        "surface_topics": state.get("surface_topics", []),
        "analyst_read": state.get("therapist_brief", {}).get("analyst_read", ""),
        "tone_marker": state.get("tone_markers", "flat"),
        "avoidance_flags": state.get("therapist_brief", {}).get("avoidance_flags", []),
    }

    if not history:
        patient_growth_card = FIRST_SESSION_GROWTH_CARD
        pattern_brief = FIRST_SESSION_PATTERN_BRIEF
        growth_delta = None
    else:
        patient_growth_card, pattern_brief, growth_delta = _compute_growth(current_session, history)

    current_session["growth_delta"] = growth_delta
    save_session(patient_id, current_session)

    return {
        **state,
        "patient_growth_card": patient_growth_card.model_dump(),
        "therapist_pattern_brief": pattern_brief.model_dump(),
        "growth_delta": growth_delta,
    }
