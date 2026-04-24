import os
from typing import Optional
import anthropic
from .schema import ConversationTurn, IntakeChatResponse, IntakePayload
from .prompts import INTAKE_SYSTEM_PROMPT, EXTRACTION_SYSTEM_PROMPT

_client: Optional[anthropic.Anthropic] = None

def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    return _client

MODEL = os.environ.get("MODEL", "claude-sonnet-4-6")
MAX_TURNS = 5

# In-memory conversation state per patient_id
_sessions: dict[str, dict] = {}

EXTRACT_TOOL = {
    "name": "extract_intake_payload",
    "description": "Extract structured intake data from the pre-session conversation transcript",
    "input_schema": {
        "type": "object",
        "properties": {
            "surface_topics": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Explicit subjects the patient mentioned"
            },
            "tone_markers": {
                "type": "string",
                "enum": ["flat", "agitated", "withdrawn", "hopeful", "anxious", "tired"],
                "description": "Dominant emotional tone of the conversation"
            },
            "avoidance_signals": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Topics the patient deflected, minimized, or conspicuously avoided"
            },
            "urgency_flag": {
                "type": "boolean",
                "description": "True if the patient expressed crisis signals"
            }
        },
        "required": ["surface_topics", "tone_markers", "avoidance_signals", "urgency_flag"]
    }
}

OPENING_MESSAGE = "Hey, your session is tomorrow — what's been on your mind this week?"


def start_session(patient_id: str) -> str:
    _sessions[patient_id] = {"turns": [], "turn_count": 0}
    return OPENING_MESSAGE


def chat(patient_id: str, patient_message: str) -> IntakeChatResponse:
    if patient_id not in _sessions:
        start_session(patient_id)

    session = _sessions[patient_id]
    session["turns"].append({"role": "patient", "content": patient_message})
    session["turn_count"] += 1

    turn_number = session["turn_count"]
    is_last_turn = turn_number >= MAX_TURNS

    messages = _build_messages(session["turns"])

    if is_last_turn:
        closing = (
            "Thanks for sharing all of this — it really helps to get this out before your session. "
            "Good luck tomorrow."
        )
        session["turns"].append({"role": "intake", "content": closing})
        return IntakeChatResponse(reply=closing, done=True, turn_number=turn_number)

    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=300,
        system=INTAKE_SYSTEM_PROMPT,
        messages=messages,
    )
    reply = response.content[0].text.strip()
    session["turns"].append({"role": "intake", "content": reply})

    return IntakeChatResponse(reply=reply, done=False, turn_number=turn_number)


def extract_payload(patient_id: str) -> IntakePayload:
    session = _sessions.get(patient_id, {"turns": []})
    transcript = _build_transcript(session["turns"])

    response = _get_client().messages.create(
        model=MODEL,
        max_tokens=512,
        system=EXTRACTION_SYSTEM_PROMPT,
        tools=[EXTRACT_TOOL],
        tool_choice={"type": "tool", "name": "extract_intake_payload"},
        messages=[{"role": "user", "content": f"Conversation transcript:\n\n{transcript}"}],
    )
    tool_block = next(b for b in response.content if b.type == "tool_use")
    data = tool_block.input

    return IntakePayload(
        patient_id=patient_id,
        raw_transcript=transcript,
        surface_topics=data.get("surface_topics", []),
        tone_markers=data.get("tone_markers", "flat"),
        avoidance_signals=data.get("avoidance_signals", []),
        urgency_flag=data.get("urgency_flag", False),
    )


def clear_session(patient_id: str) -> None:
    _sessions.pop(patient_id, None)


def _build_messages(turns: list[dict]) -> list[dict]:
    messages = []
    for turn in turns:
        role = "user" if turn["role"] == "patient" else "assistant"
        messages.append({"role": role, "content": turn["content"]})
    return messages


def _build_transcript(turns: list[dict]) -> str:
    lines = []
    for turn in turns:
        label = "Patient" if turn["role"] == "patient" else "INTAKE"
        lines.append(f"{label}: {turn['content']}")
    return "\n".join(lines)
