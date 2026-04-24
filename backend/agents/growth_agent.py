from __future__ import annotations

from collections import Counter
from typing import Dict, List, Tuple

from backend.schemas.growth import (
    GrowthDelta,
    GrowthSessionSaved,
    PatientGrowthCard,
    SessionData,
    TherapistPatternBrief,
)
from backend.storage.session_store import SessionStore


class GrowthAgent:
    def __init__(self, session_store: SessionStore | None = None) -> None:
        self.store = session_store or SessionStore()

    def save_session(self, session: SessionData) -> GrowthSessionSaved:
        saved = self.store.save_session(session)
        total_sessions = len(self.store.get_patient_sessions(saved.patient_id))
        return GrowthSessionSaved(
            patient_id=saved.patient_id,
            session_id=saved.session_id,
            total_sessions=total_sessions,
        )

    def get_patient_growth_card(self, patient_id: str) -> PatientGrowthCard:
        sessions = self._get_sessions_or_raise(patient_id)
        tone_trend, _, tone_msg = self._tone_trend(sessions)
        avoidance_trend, _ = self._avoidance_evolution(sessions)
        progress_markers = self._top_markers(sessions)

        return PatientGrowthCard(
            patient_id=patient_id,
            total_sessions=len(sessions),
            last_session_date=sessions[-1].session_date,
            recurring_topics=self._recurring_topics(sessions),
            tone_trend=f"{tone_trend}: {tone_msg}",
            avoidance_evolution=avoidance_trend,
            progress_markers=progress_markers,
        )

    def get_therapist_pattern_brief(self, patient_id: str) -> TherapistPatternBrief:
        sessions = self._get_sessions_or_raise(patient_id)
        tone_trend, _, tone_msg = self._tone_trend(sessions)
        avoidance_trend, avoidance_delta = self._avoidance_evolution(sessions)
        recurring_topics = self._recurring_topics(sessions)
        progress_highlights = self._top_markers(sessions)

        recommended_focus: List[str] = []
        if not recurring_topics:
            recommended_focus.append("Invite the patient to name themes they revisit often.")
        else:
            recommended_focus.append(
                f"Deepen exploration around recurring themes: {', '.join(recurring_topics[:3])}."
            )
        if tone_trend == "declining":
            recommended_focus.append("Review what changed between the last two sessions.")
        if avoidance_delta > 0.3:
            recommended_focus.append("Use gradual exposure framing to address rising avoidance.")
        if not progress_highlights:
            recommended_focus.append("Define one concrete progress marker for the next session.")

        return TherapistPatternBrief(
            patient_id=patient_id,
            recurring_topics=recurring_topics,
            tone_observation=tone_msg,
            avoidance_observation=avoidance_trend,
            progress_highlights=progress_highlights,
            recommended_focus=recommended_focus,
        )

    def get_growth_delta(self, patient_id: str) -> GrowthDelta:
        sessions = self._get_sessions_or_raise(patient_id)
        latest = sessions[-1]
        previous = sessions[-2] if len(sessions) > 1 else None

        tone_trend, tone_delta, tone_msg = self._tone_trend(sessions)
        avoidance_trend, avoidance_delta = self._avoidance_evolution(sessions)

        if previous is None:
            return GrowthDelta(
                patient_id=patient_id,
                latest_session_id=latest.session_id,
                tone_trend=tone_msg,
                avoidance_trend=avoidance_trend,
            )

        previous_topics = {self._norm(t) for t in previous.topics if self._norm(t)}
        latest_topics = {self._norm(t) for t in latest.topics if self._norm(t)}

        previous_markers = {self._norm(m) for m in previous.progress_markers if self._norm(m)}
        latest_markers = {self._norm(m) for m in latest.progress_markers if self._norm(m)}

        return GrowthDelta(
            patient_id=patient_id,
            previous_session_id=previous.session_id,
            latest_session_id=latest.session_id,
            tone_delta=round(tone_delta, 3),
            tone_trend=tone_trend,
            avoidance_delta=round(avoidance_delta, 3),
            avoidance_trend=avoidance_trend,
            new_topics=sorted(latest_topics - previous_topics),
            repeated_topics=sorted(latest_topics & previous_topics),
            new_progress_markers=sorted(latest_markers - previous_markers),
        )

    def _get_sessions_or_raise(self, patient_id: str) -> List[SessionData]:
        sessions = self.store.get_patient_sessions(patient_id)
        if not sessions:
            raise ValueError(f"No sessions found for patient_id '{patient_id}'.")
        return sessions

    def _recurring_topics(self, sessions: List[SessionData]) -> List[str]:
        counter: Counter[str] = Counter()
        display: Dict[str, str] = {}

        for session in sessions:
            for topic in session.topics:
                key = self._norm(topic)
                if not key:
                    continue
                counter[key] += 1
                display.setdefault(key, topic.strip())

        recurring = [k for k, c in counter.items() if c >= 2]
        recurring.sort(key=lambda k: (-counter[k], k))
        return [display[k] for k in recurring]

    def _top_markers(self, sessions: List[SessionData], limit: int = 5) -> List[str]:
        counter: Counter[str] = Counter()
        display: Dict[str, str] = {}

        for session in sessions:
            for marker in session.progress_markers:
                key = self._norm(marker)
                if not key:
                    continue
                counter[key] += 1
                display.setdefault(key, marker.strip())

        ordered = sorted(counter.keys(), key=lambda k: (-counter[k], k))
        return [display[k] for k in ordered[:limit]]

    def _tone_trend(self, sessions: List[SessionData]) -> Tuple[str, float, str]:
        if len(sessions) < 2:
            return ("insufficient_data", 0.0, "Need at least 2 sessions to compare tone.")

        previous = sessions[-2].tone_score
        latest = sessions[-1].tone_score
        delta = latest - previous
        if delta > 0.1:
            status = "improving"
        elif delta < -0.1:
            status = "declining"
        else:
            status = "stable"

        message = (
            f"Tone shifted from {previous:.2f} to {latest:.2f} "
            f"({delta:+.2f}) between the previous and latest session."
        )
        return status, delta, message

    def _avoidance_evolution(self, sessions: List[SessionData]) -> Tuple[str, float]:
        if len(sessions) < 2:
            return ("Need at least 2 sessions to compare avoidance.", 0.0)

        first = sessions[0].avoidance_score
        previous = sessions[-2].avoidance_score
        latest = sessions[-1].avoidance_score
        recent_delta = latest - previous
        overall_delta = latest - first

        if recent_delta < -0.3:
            direction = "decreasing"
        elif recent_delta > 0.3:
            direction = "increasing"
        else:
            direction = "stable"

        message = (
            f"Avoidance is {direction}; latest change {recent_delta:+.2f}, "
            f"overall change since first session {overall_delta:+.2f}."
        )
        return message, recent_delta

    @staticmethod
    def _norm(value: str) -> str:
        return value.strip().lower()
