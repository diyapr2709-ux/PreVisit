from collections import Counter
from typing import List, Optional

from backend.storage.session_store import SessionStore
from .schema import (
    GrowthDelta,
    GrowthSessionData,
    PatientGrowthCard,
    TherapistPatternBrief,
)


class GrowthAgent:
    def __init__(self, store: SessionStore = None):
        self.store = store or SessionStore()

    def save_session(self, session: GrowthSessionData) -> GrowthSessionData:
        saved = self.store.add_session(session.dict())
        return GrowthSessionData.parse_obj(saved)

    def _load_sessions(self, patient_id: str) -> List[GrowthSessionData]:
        raw_sessions = self.store.get_sessions_by_patient(patient_id)
        sessions = [GrowthSessionData.parse_obj(item) for item in raw_sessions]
        return sorted(sessions, key=lambda s: s.date)

    def _recurring_topics(self, sessions: List[GrowthSessionData]) -> List[str]:
        normalized_topics = [topic.strip().lower() for session in sessions for topic in session.topics if topic]
        counts = Counter(normalized_topics)
        recurring = []
        seen = set()
        for topic in normalized_topics:
            if counts[topic] >= 2 and topic not in seen:
                seen.add(topic)
                recurring.append(topic.title())
        return recurring

    def _tone_trend(self, sessions: List[GrowthSessionData]) -> str:
        latest = sessions[-1]
        if len(sessions) < 2:
            return f"Tone recorded as {latest.tone} in the latest session."
        previous = sessions[-2]
        if previous.tone.strip().lower() == latest.tone.strip().lower():
            return f"Tone remains {latest.tone} compared with the previous session."
        return f"Tone shifted from {previous.tone} to {latest.tone} since the previous session."

    def _avoidance_evolution(self, sessions: List[GrowthSessionData]) -> str:
        latest = sessions[-1]
        if len(sessions) < 2:
            return f"Avoidance noted as {latest.avoidance} in the latest session."
        previous = sessions[-2]
        if previous.avoidance.strip().lower() == latest.avoidance.strip().lower():
            return f"Avoidance remains {latest.avoidance} compared with the previous session."
        return f"Avoidance evolved from {previous.avoidance} to {latest.avoidance}."

    def _progress_markers(self, sessions: List[GrowthSessionData]) -> List[str]:
        seen = []
        for session in sessions:
            for marker in session.progress_markers:
                normalized = marker.strip()
                if normalized and normalized not in seen:
                    seen.append(normalized)
        return seen

    def build_patient_card(self, patient_id: str) -> PatientGrowthCard:
        sessions = self._load_sessions(patient_id)
        if not sessions:
            raise ValueError("No sessions found for patient_id")

        recurring_topics = self._recurring_topics(sessions)
        tone_trend = self._tone_trend(sessions)
        avoidance_evolution = self._avoidance_evolution(sessions)
        progress_markers = self._progress_markers(sessions)
        summary = (
            f"Patient has {len(sessions)} session(s). "
            f"Recurring topics: {', '.join(recurring_topics) if recurring_topics else 'none identified yet'}. "
            f"{tone_trend} {avoidance_evolution}"
        )

        return PatientGrowthCard(
            patient_id=patient_id,
            session_count=len(sessions),
            recurring_topics=recurring_topics,
            tone_trend=tone_trend,
            avoidance_evolution=avoidance_evolution,
            progress_markers=progress_markers,
            summary=summary,
        )

    def build_therapist_brief(self, patient_id: str) -> TherapistPatternBrief:
        sessions = self._load_sessions(patient_id)
        if not sessions:
            raise ValueError("No sessions found for patient_id")

        latest = sessions[-1]
        recurring_topics = self._recurring_topics(sessions)
        top_patterns = recurring_topics or ["No strong recurring patterns yet"]
        suggestions = []

        if any("avoid" in topic.lower() for topic in latest.topics) or "avoid" in latest.avoidance.lower():
            suggestions.append("Explore avoidance behavior and barriers to engagement.")
        if latest.tone.strip().lower() in {"anxious", "frustrated", "sad", "angry", "worried"}:
            suggestions.append("Check for emotional triggers and use reflective validation.")
        if not suggestions:
            suggestions.append("Review progress markers and celebrate small gains.")

        brief = (
            f"Latest session tone: {latest.tone}. Avoidance: {latest.avoidance}. "
            f"Recurring topics: {', '.join(top_patterns)}. "
            f"Suggested focus: {suggestions[0]}"
        )

        return TherapistPatternBrief(
            patient_id=patient_id,
            top_patterns=top_patterns,
            suggestions=suggestions,
            brief=brief,
        )

    def build_delta(self, patient_id: str) -> GrowthDelta:
        sessions = self._load_sessions(patient_id)
        if not sessions:
            raise ValueError("No sessions found for patient_id")

        latest = sessions[-1]
        previous = sessions[-2] if len(sessions) > 1 else None
        previous_topics = {topic.strip().lower() for topic in previous.topics} if previous else set()
        previous_markers = {marker.strip().lower() for marker in previous.progress_markers} if previous else set()

        new_topics = [topic for topic in latest.topics if topic.strip().lower() not in previous_topics]
        progress_markers_added = [
            marker
            for marker in latest.progress_markers
            if marker.strip().lower() not in previous_markers
        ]

        if previous is None:
            tone_change = "Only one session is available, so there is no tone comparison."
            avoidance_change = "Only one session is available, so there is no avoidance comparison."
            delta_summary = "Delta is based on the initial session."
        else:
            tone_change = (
                f"Tone changed from {previous.tone} to {latest.tone}."
                if previous.tone.strip().lower() != latest.tone.strip().lower()
                else f"Tone remains {latest.tone}."
            )
            avoidance_change = (
                f"Avoidance changed from {previous.avoidance} to {latest.avoidance}."
                if previous.avoidance.strip().lower() != latest.avoidance.strip().lower()
                else f"Avoidance remains {latest.avoidance}."
            )
            delta_summary = (
                f"Latest session has {len(new_topics)} new topic(s) and {len(progress_markers_added)} new progress marker(s)."
            )

        return GrowthDelta(
            patient_id=patient_id,
            from_date=previous.date if previous else None,
            to_date=latest.date,
            tone_change=tone_change,
            avoidance_change=avoidance_change,
            new_topics=new_topics,
            progress_markers_added=progress_markers_added,
            delta_summary=delta_summary,
        )
