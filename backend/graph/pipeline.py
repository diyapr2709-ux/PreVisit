from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from backend.agents.analyst.agent import run_analyst
from backend.agents.growth.agent import run_growth


class PreVisitState(TypedDict, total=False):
    patient_id: str
    session_id: str
    # From INTAKE
    raw_transcript: str
    surface_topics: list
    tone_markers: str
    avoidance_signals: list
    urgency_flag: bool
    # Pre-loaded from GROWTH store
    growth_delta: Optional[dict]
    session_history: list
    # ANALYST outputs
    patient_prep_card: Optional[dict]
    therapist_brief: Optional[dict]
    # GROWTH outputs
    patient_growth_card: Optional[dict]
    therapist_pattern_brief: Optional[dict]


def build_pipeline():
    graph = StateGraph(PreVisitState)
    graph.add_node("analyst", run_analyst)
    graph.add_node("growth", run_growth)
    graph.set_entry_point("analyst")
    graph.add_edge("analyst", "growth")
    graph.add_edge("growth", END)
    return graph.compile()


_pipeline = None


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        _pipeline = build_pipeline()
    return _pipeline
