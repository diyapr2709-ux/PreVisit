<<<<<<< HEAD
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
=======
"""
PreVisit — INTAKE Agent v3
Owner: Diya Pradeep
"""

import json
import os
from typing import TypedDict, Annotated, Optional
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

MOCK_PRIOR_SESSION = {
    "session_date": "2025-04-17",
    "surface_topics": ["work deadlines", "sleep issues"],
    "analyst_read": "Underlying anxiety about performance and being perceived as incompetent. Work stress is the surface — fear of failure is the real concern.",
    "avoidance_signals": ["avoided talking about relationship with manager directly", "minimized sleep deprivation"],
    "tone_marker": "flat",
    "unresolved_threads": [
        "Did not explore the manager relationship at all",
        "Sleep issues mentioned but not unpacked"
    ],
    "growth_delta": "Tone slightly more open than two weeks ago but still guardedly optimistic",
    "recurring_themes": ["work stress", "sleep", "performance anxiety"],
    "sessions_completed": 4,
    "therapy_start_date": "2025-03-06",
    "therapist_name": "Dr. Sarah Mehta",
    "patient_name": "Alex",
    "weekly_summaries": [
        {"week": 1, "tone": "withdrawn", "main_topic": "work stress", "breakthrough": False},
        {"week": 2, "tone": "flat", "main_topic": "sleep + work", "breakthrough": False},
        {"week": 3, "tone": "flat", "main_topic": "performance anxiety", "breakthrough": True},
        {"week": 4, "tone": "guarded", "main_topic": "manager relationship", "breakthrough": False},
    ]
}

class IntakeState(TypedDict):
    messages: Annotated[list, add_messages]
    turn_count: int
    done: bool
    is_first_session: bool
    prior_session: Optional[dict]
    detected_stress_points: list
    probed_stress_points: list
    urgency_assessment: dict
    urgency_surfaced: bool
    session_questions: list
    therapist_report: str
    payload: dict

URGENCY_SIGNALS = {
    "explicit": [
        "kill myself", "end it all", "don't want to be here", "not worth living",
        "self-harm", "hurt myself", "suicidal", "no point going on",
        "better off dead", "can't do this anymore", "want to disappear"
    ],
    "implicit": [
        "what's the point", "nobody would care", "exhausted of everything",
        "can't keep going", "nothing helps", "given up", "so done",
        "completely alone", "nobody understands", "feel nothing"
    ],
    "behavioral": [
        "stopped eating", "can't get out of bed", "haven't slept in days",
        "not leaving the house", "stopped talking to everyone",
        "drinking a lot more", "not taking my meds"
    ]
}

def assess_urgency(messages: list) -> dict:
    patient_msgs = [m for m in messages if m.get("role") == "user"]
    if not patient_msgs:
        return {"level": "none", "signals": [], "flag": False, "type": None}
    full_text = " ".join([m.get("content", "").lower() for m in patient_msgs])
    found_signals = []
    urgency_type = None
    for kw in URGENCY_SIGNALS["explicit"]:
        if kw in full_text:
            found_signals.append({"signal": kw, "type": "explicit"})
            urgency_type = "explicit"
    for kw in URGENCY_SIGNALS["implicit"]:
        if kw in full_text:
            found_signals.append({"signal": kw, "type": "implicit"})
            if not urgency_type:
                urgency_type = "implicit"
    for kw in URGENCY_SIGNALS["behavioral"]:
        if kw in full_text:
            found_signals.append({"signal": kw, "type": "behavioral"})
            if not urgency_type:
                urgency_type = "behavioral"
    explicit_count = sum(1 for s in found_signals if s["type"] == "explicit")
    implicit_count = sum(1 for s in found_signals if s["type"] == "implicit")
    behavioral_count = sum(1 for s in found_signals if s["type"] == "behavioral")
    if explicit_count > 0:
        level, flag = "high", True
    elif implicit_count >= 2 or (implicit_count >= 1 and behavioral_count >= 1):
        level, flag = "moderate", True
    elif implicit_count == 1 or behavioral_count >= 2:
        level, flag = "low", True
    else:
        level, flag = "none", False
    return {"level": level, "signals": found_signals, "flag": flag, "type": urgency_type,
            "explicit_count": explicit_count, "implicit_count": implicit_count, "behavioral_count": behavioral_count}


def detect_stress_points(messages: list) -> list:
    patient_msgs = [m for m in messages if m.get("role") == "user"]
    if len(patient_msgs) < 2:
        return []
    transcript = "\n".join([f"Patient: {m.get('content', '')}" for m in patient_msgs])
    detection_prompt = f"""Analyze this patient conversation and identify specific stress points.

CONVERSATION:
{transcript}

Return ONLY valid JSON:
{{
  "stress_points": [
    {{
      "topic": "specific topic",
      "category": "work|relationship|family|health|finances|identity|grief|loneliness|sleep|performance|anxiety|conflict|change|loss|fear",
      "intensity": "high|medium|low",
      "stated_directly": true,
      "patient_quote": "exact words they used",
      "probe_question": "one gentle open-ended follow-up question"
    }}
  ]
}}

Rules: only real stress points, max 4, return empty array if nothing significant."""
    try:
        result = client.messages.create(model="claude-opus-4-5", max_tokens=600,
                                        messages=[{"role": "user", "content": detection_prompt}])
        raw = result.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw.strip()).get("stress_points", [])
    except Exception:
        return []


def build_system_prompt(state: IntakeState) -> str:
    urgency = state.get("urgency_assessment", {})
    urgency_surfaced = state.get("urgency_surfaced", False)
    if urgency.get("flag") and not urgency_surfaced:
        urgency_block = """
IMPORTANT — Urgency detected. DO NOT end the session. Continue warmly.
Naturally mention: "I also want to make sure you know about the 988 Suicide and Crisis Lifeline — free, confidential, 24/7. Call or text 988 anytime."
Only mention this once, then continue normally.
"""
    elif urgency.get("flag") and urgency_surfaced:
        urgency_block = "\nIMPORTANT — 988 already mentioned. Do not repeat. Keep listening warmly.\n"
    else:
        urgency_block = ""

    base = f"""You are a warm, calm presence helping someone prepare for their therapy session tomorrow.
Your ONLY job is to listen and understand what's been on their mind.
- Never ask clinical questions. No diagnoses.
- Never give advice or reframes.
- Mirror their language. ONE gentle follow-up per turn max.
- Keep responses SHORT — 1-3 sentences max.
{urgency_block}"""

    if state["is_first_session"]:
        base += """
This is their FIRST therapy session.
Opening line: "Hey — welcome. Your first session is tomorrow. What's been bringing you in?"
Goals: understand what brought them in, what's weighing on them, build a safe baseline.
"""
    else:
        prior = state.get("prior_session") or {}
        base += f"""
Returning patient. Prior session context:
- Topics last time: {', '.join(prior.get('surface_topics', []))}
- What was really going on: {prior.get('analyst_read', '')}
- What they avoided: {', '.join(prior.get('avoidance_signals', []))}
- Unresolved: {'; '.join(prior.get('unresolved_threads', []))}
- Recurring themes: {', '.join(prior.get('recurring_themes', []))}
- Change since last time: {prior.get('growth_delta', '')}
Opening line: "Hey — your session is tomorrow. How's this week been?"
Use prior data to listen smarter. Don't mention it explicitly.
"""

    unprobed = [
        sp for sp in state.get("detected_stress_points", [])
        if sp.get("topic") not in state.get("probed_stress_points", [])
        and sp.get("intensity") in ["high", "medium"]
    ]
    if unprobed:
        sp = unprobed[0]
        base += f"""
Unprobed stress point: {sp.get('topic')}
Patient said: "{sp.get('patient_quote', '')}"
Suggested probe: {sp.get('probe_question', '')}
Explore gently if there's a natural opening.
"""
    return base


def generate_intro_report(payload: dict, prior: dict) -> str:
    intake = payload.get("intake_data", {})
    questions = intake.get("session_questions", [])
    stress_points = intake.get("stress_points", [])
    urgency = intake.get("urgency_level", "none")
    urgency_color = {"none": "#10b981", "low": "#f59e0b", "moderate": "#f97316", "high": "#ef4444"}.get(urgency, "#10b981")
    questions_html = "".join([f'<div class="question-item"><span class="q-num">{i+1}</span><div><div class="q-text">{q.get("question","")}</div><div class="q-why">{q.get("why","")}</div></div></div>' for i, q in enumerate(questions)])
    stress_html = "".join([f'<div class="stress-chip intensity-{sp.get("intensity","low")}">{sp.get("topic","")}</div>' for sp in stress_points])
    avoidance_html = "".join([f'<li>{a}</li>' for a in intake.get("avoidance_signals", [])]) or "<li>None detected</li>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>PreVisit — New Patient Intake Report</title>
<style>*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f8fafc;color:#1e293b}}.page{{max-width:820px;margin:0 auto;padding:40px 32px}}.header{{background:linear-gradient(135deg,#1e40af,#3b82f6);color:white;border-radius:16px;padding:32px 36px;margin-bottom:28px}}.badge{{background:rgba(255,255,255,0.2);border:1px solid rgba(255,255,255,0.3);border-radius:20px;padding:4px 14px;font-size:12px;font-weight:600}}.header h1{{font-size:28px;font-weight:700;margin-top:16px}}.header .sub{{font-size:14px;opacity:0.85;margin-top:6px}}.meta-row{{display:flex;gap:24px;margin-top:20px}}.meta-item{{background:rgba(255,255,255,0.15);border-radius:10px;padding:10px 16px}}.meta-label{{font-size:11px;opacity:0.75;text-transform:uppercase}}.meta-value{{font-size:14px;font-weight:600;margin-top:2px}}.urgency-bar{{display:flex;align-items:center;gap:10px;background:white;border-radius:12px;padding:14px 20px;margin-bottom:24px;border-left:4px solid {urgency_color};box-shadow:0 1px 4px rgba(0,0,0,0.06)}}.urgency-dot{{width:10px;height:10px;border-radius:50%;background:{urgency_color};flex-shrink:0}}.card{{background:white;border-radius:14px;padding:24px 28px;margin-bottom:20px;box-shadow:0 1px 4px rgba(0,0,0,0.06)}}.card-title{{font-size:13px;font-weight:700;text-transform:uppercase;color:#6b7280;margin-bottom:16px}}.summary-text{{font-size:16px;line-height:1.7;color:#374151}}.stress-chips{{display:flex;flex-wrap:wrap;gap:8px}}.stress-chip{{padding:6px 14px;border-radius:20px;font-size:13px;font-weight:500}}.intensity-high{{background:#fef2f2;color:#991b1b;border:1px solid #fecaca}}.intensity-medium{{background:#fff7ed;color:#92400e;border:1px solid #fed7aa}}.intensity-low{{background:#f0fdf4;color:#166534;border:1px solid #bbf7d0}}.question-item{{display:flex;gap:14px;margin-bottom:16px}}.q-num{{width:28px;height:28px;border-radius:50%;background:#eff6ff;color:#1d4ed8;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0}}.q-text{{font-size:15px;color:#1e293b;font-weight:500;margin-bottom:4px}}.q-why{{font-size:13px;color:#6b7280}}.avoidance-list{{list-style:none}}.avoidance-list li{{padding:8px 0;border-bottom:1px solid #f1f5f9;font-size:14px;color:#374151;padding-left:16px;position:relative}}.avoidance-list li::before{{content:'↳';position:absolute;left:0;color:#9ca3af}}.footer{{text-align:center;margin-top:32px;color:#9ca3af;font-size:12px}}</style></head>
<body><div class="page">
<div class="header"><div class="badge">NEW PATIENT — FIRST SESSION</div><h1>Patient Intake Report</h1><div class="sub">PreVisit AI-Assisted Intake · April 2026</div>
<div class="meta-row"><div class="meta-item"><div class="meta-label">Tone</div><div class="meta-value">{intake.get('tone_marker','—').title()}</div></div><div class="meta-item"><div class="meta-label">Topics</div><div class="meta-value">{len(intake.get('surface_topics',[]))}</div></div><div class="meta-item"><div class="meta-label">Stress Points</div><div class="meta-value">{len(stress_points)}</div></div><div class="meta-item"><div class="meta-label">Questions</div><div class="meta-value">{len(questions)}</div></div></div></div>
<div class="urgency-bar"><div class="urgency-dot"></div><div>Urgency: <strong>{urgency.upper()}</strong> — {"No crisis signals detected." if urgency == "none" else "Flagged — review payload."}</div></div>
<div class="card"><div class="card-title">What's on their mind</div><div class="summary-text">{intake.get('session_summary','No summary available.')}</div></div>
<div class="card"><div class="card-title">Stress points</div><div class="stress-chips">{stress_html or '<span style="color:#9ca3af">None detected</span>'}</div></div>
<div class="card"><div class="card-title">What they avoided</div><ul class="avoidance-list">{avoidance_html}</ul></div>
<div class="card"><div class="card-title">Suggested session questions</div>{questions_html or '<p style="color:#9ca3af">None generated</p>'}</div>
<div class="footer">Generated by PreVisit · For clinical use only · Not a diagnostic tool</div>
</div></body></html>"""


def generate_weekly_report(payload: dict, prior: dict) -> str:
    intake = payload.get("intake_data", {})
    patient_name = prior.get("patient_name", "Patient")
    therapist = prior.get("therapist_name", "Therapist")
    sessions = prior.get("sessions_completed", 0)
    weekly = prior.get("weekly_summaries", [])
    questions = intake.get("session_questions", [])
    urgency = intake.get("urgency_level", "none")
    urgency_color = {"none": "#10b981", "low": "#f59e0b", "moderate": "#f97316", "high": "#ef4444"}.get(urgency, "#10b981")
    tone_colors = {"withdrawn": "#94a3b8", "flat": "#64748b", "guarded": "#7c3aed", "mixed": "#f59e0b", "hopeful": "#10b981", "open": "#3b82f6"}
    timeline_html = "".join([f'<div class="week-bar"><div class="week-label">Wk {w.get("week","")}</div><div class="week-track"><div class="week-fill" style="background:{tone_colors.get(w.get("tone","flat"),"#64748b")};width:100%"></div></div><div class="week-topic">{w.get("main_topic","")} {"⚡" if w.get("breakthrough") else ""}</div><div class="week-tone" style="color:{tone_colors.get(w.get("tone","flat"),"#64748b")}">{w.get("tone","")}</div></div>' for w in weekly])
    questions_html = "".join([f'<div class="question-item"><span class="q-num">{i+1}</span><div><div class="q-text">{q.get("question","")}</div><div class="q-why">{q.get("why","")}</div></div></div>' for i, q in enumerate(questions)])
    recurring_html = "".join([f'<div class="tag">{t}</div>' for t in prior.get("recurring_themes", [])])
    unresolved_html = "".join([f'<div class="unresolved-item"><div class="unresolved-dot"></div>{t}</div>' for t in prior.get("unresolved_threads", [])])
    new_html = "".join([f'<li>{t}</li>' for t in intake.get("new_this_week", [])]) or "<li>No new topics</li>"
    avoidance_html = "".join([f'<li>{a}</li>' for a in intake.get("avoidance_signals", [])]) or "<li>None detected</li>"
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>PreVisit — Weekly Report</title>
<style>*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f8fafc;color:#1e293b}}.page{{max-width:860px;margin:0 auto;padding:40px 32px}}.header{{background:linear-gradient(135deg,#0f172a,#1e3a8a);color:white;border-radius:16px;padding:32px 36px;margin-bottom:24px}}.badge{{background:rgba(255,255,255,0.15);border:1px solid rgba(255,255,255,0.25);border-radius:20px;padding:4px 14px;font-size:12px;font-weight:600}}.header h1{{font-size:26px;font-weight:700;margin-top:16px}}.header .sub{{font-size:14px;opacity:0.8;margin-top:4px}}.meta-row{{display:flex;gap:16px;margin-top:20px;flex-wrap:wrap}}.meta-item{{background:rgba(255,255,255,0.1);border-radius:10px;padding:10px 16px}}.meta-label{{font-size:11px;opacity:0.7;text-transform:uppercase}}.meta-value{{font-size:15px;font-weight:700;margin-top:2px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px}}.grid-full{{margin-bottom:20px}}.card{{background:white;border-radius:14px;padding:24px 28px;box-shadow:0 1px 4px rgba(0,0,0,0.06)}}.card-title{{font-size:12px;font-weight:700;text-transform:uppercase;color:#6b7280;margin-bottom:16px}}.urgency-bar{{display:flex;align-items:center;gap:10px;background:white;border-radius:12px;padding:14px 20px;margin-bottom:20px;border-left:4px solid {urgency_color};box-shadow:0 1px 4px rgba(0,0,0,0.06)}}.urgency-dot{{width:10px;height:10px;border-radius:50%;background:{urgency_color};flex-shrink:0}}.week-bar{{display:grid;grid-template-columns:40px 1fr 160px 80px;gap:12px;align-items:center;margin-bottom:10px}}.week-label{{font-size:12px;font-weight:700;color:#6b7280}}.week-track{{height:8px;background:#f1f5f9;border-radius:4px;overflow:hidden}}.week-fill{{height:100%;border-radius:4px;opacity:0.85}}.week-topic{{font-size:13px;color:#374151}}.week-tone{{font-size:12px;font-weight:600;text-transform:capitalize;text-align:right}}.tags{{display:flex;flex-wrap:wrap;gap:8px}}.tag{{background:#eff6ff;color:#1d4ed8;border:1px solid #bfdbfe;border-radius:20px;padding:5px 14px;font-size:13px}}.unresolved-item{{display:flex;align-items:flex-start;gap:10px;margin-bottom:10px;font-size:14px;color:#374151}}.unresolved-dot{{width:8px;height:8px;border-radius:50%;background:#f97316;flex-shrink:0;margin-top:5px}}.delta-box{{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:14px 18px;font-size:14px;color:#166534;line-height:1.6}}.question-item{{display:flex;gap:14px;margin-bottom:14px}}.q-num{{width:26px;height:26px;border-radius:50%;background:#eff6ff;color:#1d4ed8;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;flex-shrink:0}}.q-text{{font-size:14px;color:#1e293b;font-weight:500;margin-bottom:3px}}.q-why{{font-size:12px;color:#6b7280}}.list-plain{{list-style:none}}.list-plain li{{padding:7px 0;border-bottom:1px solid #f1f5f9;font-size:14px;color:#374151;padding-left:16px;position:relative}}.list-plain li::before{{content:'→';position:absolute;left:0;color:#94a3b8}}.analyst-read{{font-size:14px;color:#475569;line-height:1.7;font-style:italic;border-left:3px solid #e2e8f0;padding-left:14px}}.footer{{text-align:center;margin-top:32px;color:#9ca3af;font-size:12px}}</style></head>
<body><div class="page">
<div class="header"><div class="badge">WEEKLY PROGRESS REPORT — SESSION {sessions + 1}</div><h1>Weekly Report: {patient_name}</h1><div class="sub">For {therapist} · PreVisit · April 2026</div>
<div class="meta-row"><div class="meta-item"><div class="meta-label">Sessions</div><div class="meta-value">{sessions} done</div></div><div class="meta-item"><div class="meta-label">Tone</div><div class="meta-value">{intake.get('tone_marker','—').title()}</div></div><div class="meta-item"><div class="meta-label">Tone shift</div><div class="meta-value">{intake.get('tone_shift_from_last','—').title()}</div></div><div class="meta-item"><div class="meta-label">New topics</div><div class="meta-value">{len(intake.get('new_this_week',[]))}</div></div></div></div>
<div class="urgency-bar"><div class="urgency-dot"></div><div>Urgency: <strong>{urgency.upper()}</strong> — {"No crisis signals." if urgency == "none" else "Flagged — review payload."}</div></div>
<div class="grid-full card"><div class="card-title">This week</div><div style="font-size:15px;line-height:1.75;color:#374151">{intake.get('session_summary','No summary.')}</div><div style="margin-top:14px"><div class="card-title" style="margin-bottom:8px">Analyst read</div><div class="analyst-read">{prior.get('analyst_read','—')}</div></div></div>
<div class="grid-full card"><div class="card-title">Session timeline</div>{timeline_html}</div>
<div class="grid"><div class="card"><div class="card-title">Growth delta</div><div class="delta-box">{prior.get('growth_delta','No data.')}</div></div><div class="card"><div class="card-title">Recurring themes</div><div class="tags">{recurring_html or '<span style="color:#9ca3af">None yet</span>'}</div></div></div>
<div class="grid"><div class="card"><div class="card-title">Unresolved threads</div>{unresolved_html or '<p style="color:#9ca3af">None</p>'}</div><div class="card"><div class="card-title">New this week</div><ul class="list-plain">{new_html}</ul></div></div>
<div class="card grid-full"><div class="card-title">What they avoided</div><ul class="list-plain">{avoidance_html}</ul></div>
<div class="card grid-full"><div class="card-title">Suggested session questions</div>{questions_html or '<p style="color:#9ca3af">None generated</p>'}</div>
<div class="footer">Generated by PreVisit · For clinical use only · Not a diagnostic tool</div>
</div></body></html>"""


def intake_node(state: IntakeState) -> IntakeState:
    system_prompt = build_system_prompt(state)
    messages = state["messages"] if state["messages"] else [{"role": "user", "content": "begin"}]
    response = client.messages.create(model="claude-opus-4-5", max_tokens=300, system=system_prompt, messages=messages)
    assistant_msg = response.content[0].text
    urgency = assess_urgency(state["messages"])
    urgency_surfaced = state.get("urgency_surfaced", False)
    if urgency.get("flag") and not urgency_surfaced:
        urgency_surfaced = True
    stress_points = list(state.get("detected_stress_points", []))
    if state["turn_count"] > 0 and state["turn_count"] % 2 == 0:
        new_sps = detect_stress_points(state["messages"])
        existing = {sp["topic"] for sp in stress_points}
        for sp in new_sps:
            if sp["topic"] not in existing:
                stress_points.append(sp)
    probed = list(state.get("probed_stress_points", []))
    unprobed = [sp for sp in stress_points if sp.get("topic") not in probed and sp.get("intensity") in ["high", "medium"]]
    if unprobed and state["turn_count"] > 1:
        probed.append(unprobed[0]["topic"])
    return {
        "messages": [{"role": "assistant", "content": assistant_msg}],
        "turn_count": state["turn_count"],
        "done": False,
        "is_first_session": state["is_first_session"],
        "prior_session": state.get("prior_session"),
        "detected_stress_points": stress_points,
        "probed_stress_points": probed,
        "urgency_assessment": urgency,
        "urgency_surfaced": urgency_surfaced,
        "session_questions": state.get("session_questions", []),
        "therapist_report": state.get("therapist_report", ""),
        "payload": state.get("payload", {})
    }


def should_continue(state: IntakeState) -> str:
    if state["turn_count"] >= 6:
        return "generate_questions"
    return "listen"


def generate_questions_node(state: IntakeState) -> IntakeState:
    transcript = _format_transcript(state["messages"])
    prior = state.get("prior_session") or {}
    stress_points = state.get("detected_stress_points", [])
    stress_summary = "\n".join([f"- {sp['topic']} (intensity: {sp['intensity']})" for sp in stress_points]) or "None"
    question_prompt = f"""Based on this therapy prep conversation, generate questions the patient should bring to their session.

TRANSCRIPT:
{transcript}

STRESS POINTS:
{stress_summary}

UNRESOLVED FROM LAST SESSION:
{chr(10).join(['- ' + t for t in prior.get('unresolved_threads', [])]) or 'None'}

RECURRING THEMES: {', '.join(prior.get('recurring_themes', [])) or 'None'}

Generate 4-5 targeted questions. Return ONLY valid JSON:
{{
  "questions": [
    {{
      "question": "question text (first person)",
      "why": "one sentence why this matters",
      "source": "stress_point|unresolved_thread|recurring_theme|new_this_week"
    }}
  ]
}}"""
    try:
        result = client.messages.create(model="claude-opus-4-5", max_tokens=700,
                                        messages=[{"role": "user", "content": question_prompt}])
        raw = result.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        questions = json.loads(raw.strip()).get("questions", [])
    except Exception:
        questions = []
    return {**state, "session_questions": questions, "messages": state["messages"]}


def extract_node(state: IntakeState) -> IntakeState:
    transcript = _format_transcript(state["messages"])
    prior = state.get("prior_session") or {}
    extraction_prompt = f"""Extract structured signal from this therapy prep conversation.

CONVERSATION:
{transcript}

IS FIRST SESSION: {state['is_first_session']}
PRIOR SESSION DATA: {json.dumps(prior, indent=2) if prior else 'None'}

Return ONLY valid JSON:
{{
  "raw_transcript": "<full conversation>",
  "surface_topics": ["topic1"],
  "tone_marker": "flat|agitated|withdrawn|hopeful|mixed|guarded|open",
  "tone_shift_from_last": "improved|declined|stable|unknown",
  "avoidance_signals": ["what they avoided"],
  "stress_points": [{{"topic": "", "intensity": "high|medium|low", "probed": true, "patient_quote": ""}}],
  "unresolved_from_prior": ["threads from last session that came up again"],
  "new_this_week": ["brand new topics"],
  "session_summary": "2-3 plain english sentences",
  "baseline_established": true,
  "urgency_flag": false,
  "urgency_level": "none|low|moderate|high",
  "urgency_signals": []
}}"""
    try:
        result = client.messages.create(model="claude-opus-4-5", max_tokens=800,
                                        messages=[{"role": "user", "content": extraction_prompt}])
        raw = result.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        intake_data = json.loads(raw.strip())
    except Exception:
        intake_data = {
            "raw_transcript": transcript, "surface_topics": [],
            "tone_marker": "unknown", "tone_shift_from_last": "unknown",
            "avoidance_signals": [], "stress_points": [],
            "unresolved_from_prior": [], "new_this_week": [],
            "session_summary": "Extraction failed.", "baseline_established": False,
            "urgency_flag": False, "urgency_level": "none", "urgency_signals": []
        }
    urgency = state.get("urgency_assessment", {})
    if urgency.get("flag"):
        intake_data["urgency_flag"] = True
        intake_data["urgency_level"] = urgency.get("level", "moderate")
        intake_data["urgency_signals"] = [s["signal"] for s in urgency.get("signals", [])]
    intake_data["session_questions"] = state.get("session_questions", [])
    intake_data["stress_points_realtime"] = state.get("detected_stress_points", [])
    final_payload = {
        "patient_id": "demo_patient_001",
        "session_mode": "first" if state["is_first_session"] else "returning",
        "intake_data": intake_data
    }

    # Save report to current directory (works on any machine)
    if state["is_first_session"]:
        report_html = generate_intro_report(final_payload, prior)
        report_filename = "therapist_intro_report.html"
    else:
        report_html = generate_weekly_report(final_payload, prior)
        report_filename = "therapist_weekly_report.html"

    report_path = os.path.join(os.path.dirname(__file__), report_filename)
    with open(report_path, "w") as f:
        f.write(report_html)

    print(f"\nReport saved: {report_path}")
    print("\n" + "="*60)
    print("INTAKE COMPLETE — Payload:")
    print(json.dumps(final_payload, indent=2))
    return {**state, "done": True, "payload": final_payload, "therapist_report": report_html, "messages": state["messages"]}


def build_intake_graph():
    graph = StateGraph(IntakeState)
    graph.add_node("intake", intake_node)
    graph.add_node("generate_questions", generate_questions_node)
    graph.add_node("extract", extract_node)
    graph.set_entry_point("intake")
    graph.add_conditional_edges("intake", should_continue, {"listen": "intake", "generate_questions": "generate_questions"})
    graph.add_edge("generate_questions", "extract")
    graph.add_edge("extract", END)
    return graph.compile()


def _format_transcript(messages: list) -> str:
    return "\n".join([f"{'Patient' if m.get('role') == 'user' else 'INTAKE'}: {m.get('content','')}" for m in messages])


def run_intake_session(is_first_session: bool = False, prior_session: dict = None):
    graph = build_intake_graph()
    state = {
        "messages": [], "turn_count": 0, "done": False,
        "is_first_session": is_first_session, "prior_session": prior_session,
        "detected_stress_points": [], "probed_stress_points": [],
        "urgency_assessment": {"level": "none", "signals": [], "flag": False, "type": None},
        "urgency_surfaced": False, "session_questions": [],
        "therapist_report": "", "payload": {}
    }
    mode = "FIRST SESSION" if is_first_session else "RETURNING PATIENT"
    print(f"\n{'='*60}\nPreVisit INTAKE v3 | {mode}\n{'='*60}\n")
    result = graph.invoke(state)
    opening = [m for m in result["messages"] if m.get("role") == "assistant"][-1]["content"]
    print(f"INTAKE: {opening}\n")
    state = result
    while not state["done"]:
        user_input = input("You: ").strip()
        if not user_input or user_input.lower() in ["quit", "exit"]:
            break
        state["messages"].append({"role": "user", "content": user_input})
        state["turn_count"] += 1
        result = graph.invoke(state)
        state = result
        if not state["done"]:
            last = [m for m in state["messages"] if m.get("role") == "assistant"][-1]
            print(f"\nINTAKE: {last['content']}\n")
    return state["payload"]


if __name__ == "__main__":
    # run_intake_session(is_first_session=True)
    run_intake_session(is_first_session=False, prior_session=MOCK_PRIOR_SESSION)
>>>>>>> 3f719217672e90277ffcf9e355d641990eb1762f
