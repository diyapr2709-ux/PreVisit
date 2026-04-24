import os
from typing import Optional
import anthropic
from .schema import IntakePayload, PatientPrepCard, TherapistBrief
from .prompts import PATIENT_SYSTEM_PROMPT, THERAPIST_SYSTEM_PROMPT

_client: Optional[anthropic.Anthropic] = None

def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    return _client

MODEL = os.environ.get("MODEL", "claude-sonnet-4-6")

PATIENT_CARD_TOOL = {
    "name": "generate_patient_prep_card",
    "description": "Generate a prep card to help the patient prepare for their therapy session",
    "input_schema": {
        "type": "object",
        "properties": {
            "what_came_up": {
                "type": "string",
                "description": "2-3 plain language sentences about what seems to be on the patient's mind"
            },
            "real_vs_surface": {
                "type": "string",
                "description": "One gentle sentence reframing what might really be driving things beneath what the patient said"
            },
            "questions_to_bring": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Exactly 3 specific questions to open with in the therapy session",
                "minItems": 3,
                "maxItems": 3
            },
            "affirmation": {
                "type": "string",
                "description": "One genuine sentence validating that showing up to therapy matters"
            }
        },
        "required": ["what_came_up", "real_vs_surface", "questions_to_bring", "affirmation"]
    }
}

THERAPIST_BRIEF_TOOL = {
    "name": "generate_therapist_brief",
    "description": "Generate a clinical brief for the therapist summarizing the patient's pre-session intake",
    "input_schema": {
        "type": "object",
        "properties": {
            "session_context": {
                "type": "string",
                "description": "What the patient talked about, their tone, and engagement level (1-2 sentences)"
            },
            "analyst_read": {
                "type": "string",
                "description": "What you infer is the real underlying concern, distinct from the surface complaint (1-2 sentences)"
            },
            "avoidance_flags": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Specific topics or patterns the patient seemed to avoid or minimize"
            },
            "suggested_focus": {
                "type": "string",
                "description": "Specific, actionable recommended opening area for the therapist (1-2 sentences)"
            }
        },
        "required": ["session_context", "analyst_read", "avoidance_flags", "suggested_focus"]
    }
}


def _build_intake_summary(payload: IntakePayload, growth_delta: Optional[dict] = None) -> str:
    lines = [
        "Patient pre-session conversation transcript:",
        payload.raw_transcript,
        "",
        f"Topics they mentioned: {', '.join(payload.surface_topics) if payload.surface_topics else 'None clearly identified'}",
        f"Emotional tone detected: {payload.tone_markers}",
        f"Topics they seemed to avoid or minimize: {', '.join(payload.avoidance_signals) if payload.avoidance_signals else 'None detected'}",
    ]
    if growth_delta:
        import json
        lines += [
            "",
            "Growth data from previous sessions:",
            json.dumps(growth_delta, indent=2)
        ]
    return "\n".join(lines)


def _run_patient_card(payload: IntakePayload) -> PatientPrepCard:
    summary = _build_intake_summary(payload)
    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=1024,
        system=PATIENT_SYSTEM_PROMPT,
        tools=[PATIENT_CARD_TOOL],
        tool_choice={"type": "tool", "name": "generate_patient_prep_card"},
        messages=[{"role": "user", "content": summary}],
    )
    tool_block = next(b for b in response.content if b.type == "tool_use")
    data = tool_block.input
    # Ensure exactly 3 questions
    questions = data.get("questions_to_bring", [])[:3]
    while len(questions) < 3:
        questions.append("What would you most like your therapist to understand about how you've been feeling?")
    data["questions_to_bring"] = questions
    return PatientPrepCard(**data)


def _run_therapist_brief(payload: IntakePayload, growth_delta: Optional[dict]) -> TherapistBrief:
    summary = _build_intake_summary(payload, growth_delta)
    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=1024,
        system=THERAPIST_SYSTEM_PROMPT,
        tools=[THERAPIST_BRIEF_TOOL],
        tool_choice={"type": "tool", "name": "generate_therapist_brief"},
        messages=[{"role": "user", "content": summary}],
    )
    tool_block = next(b for b in response.content if b.type == "tool_use")
    data = tool_block.input
    brief = TherapistBrief(**data)
    brief.growth_delta = growth_delta
    return brief


def _handle_urgency(patient_id: str) -> dict:
    return {
        "patient_prep_card": {
            "what_came_up": "It sounds like you may be going through something really difficult right now.",
            "real_vs_surface": "What you shared signals that you may need support beyond what this session can provide.",
            "questions_to_bring": [
                "Can we talk about what I shared in my pre-session check-in today?",
                "What resources do you think would help me most right now?",
                "What should I do if I feel this way between sessions?"
            ],
            "affirmation": "Reaching out takes real courage — the right support is available to you.",
            "urgency": True,
            "crisis_resource": "If you are in crisis, please contact the 988 Suicide & Crisis Lifeline by calling or texting 988."
        },
        "therapist_brief": {
            "session_context": "URGENT: Patient expressed a potential crisis signal during pre-session intake.",
            "analyst_read": "Immediate clinical attention warranted. Review full transcript before session.",
            "avoidance_flags": [],
            "suggested_focus": "Begin session by addressing the crisis signal directly. Do not follow standard intake flow.",
            "growth_delta": None,
            "urgency": True
        }
    }


def run_analyst(state: dict) -> dict:
    """LangGraph ANALYST_node — reads INTAKE payload, runs two Claude calls, returns patient card + therapist brief."""
    if state.get("urgency_flag"):
        return {**state, **_handle_urgency(state.get("patient_id", "unknown"))}

    payload = IntakePayload(
        patient_id=state.get("patient_id", "unknown"),
        raw_transcript=state.get("raw_transcript", ""),
        surface_topics=state.get("surface_topics", []),
        tone_markers=state.get("tone_markers", "flat"),
        avoidance_signals=state.get("avoidance_signals", []),
        urgency_flag=False,
    )
    growth_delta = state.get("growth_delta")

    prep_card = _run_patient_card(payload)
    therapist_brief = _run_therapist_brief(payload, growth_delta)

    return {
        **state,
        "patient_prep_card": prep_card.model_dump(),
        "therapist_brief": therapist_brief.model_dump(),
    }
