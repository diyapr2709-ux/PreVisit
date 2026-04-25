from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional
from uuid import uuid4

from backend.schemas.growth import SessionData

STORE_PATH = Path(__file__).resolve().parent / "sessions.json"


class SessionStore:
    def __init__(self, file_path: Path | str | None = None) -> None:
        self._file_path = Path(file_path) if file_path else STORE_PATH
        self._lock = Lock()
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self._file_path.exists():
            self._write_data({})

    def save_session(self, session: SessionData) -> SessionData:
        with self._lock:
            data = self._read_data()
            data.setdefault(session.patient_id, []).append(self._session_to_dict(session))
            self._write_data(data)
        return session

    def get_patient_sessions(self, patient_id: str) -> List[SessionData]:
        data = self._read_data()
        raw_sessions = data.get(patient_id, [])
        sessions: List[SessionData] = []
        for raw in raw_sessions:
            try:
                sessions.append(SessionData(**raw))
            except Exception:
                continue
        sessions.sort(key=lambda s: (s.session_date, s.created_at))
        return sessions

    # Backward-compatible methods for existing callers that pass/expect dictionaries.
    def add_session(self, session: Dict[str, Any]) -> Dict[str, Any]:
        if self._looks_like_growth_session(session):
            session_data = SessionData(**session)
            self.save_session(session_data)
            return self._session_to_dict(session_data)

        patient_id = session.get("patient_id")
        if not patient_id:
            raise ValueError("Session must include patient_id.")
        with self._lock:
            data = self._read_data()
            data.setdefault(patient_id, []).append(session)
            self._write_data(data)
        return session

    def get_sessions(self) -> List[Dict[str, Any]]:
        data = self._read_data()
        all_sessions: List[Dict[str, Any]] = []
        for sessions in data.values():
            all_sessions.extend(sessions)
        return all_sessions

    def get_sessions_by_patient(self, patient_id: str) -> List[Dict[str, Any]]:
        data = self._read_data()
        return list(data.get(patient_id, []))

    def _read_data(self) -> Dict[str, List[dict]]:
        if not self._file_path.exists():
            return {}
        with self._file_path.open("r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return {}
            data = json.loads(content)
            if isinstance(data, dict) and isinstance(data.get("sessions"), list):
                return self._group_by_patient(data["sessions"])
            if isinstance(data, dict):
                return {k: v for k, v in data.items() if isinstance(v, list)}
            return {}

    def _write_data(self, data: Dict[str, List[dict]]) -> None:
        with self._file_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def _session_to_dict(session: SessionData) -> Dict[str, Any]:
        if hasattr(session, "model_dump"):
            return session.model_dump(mode="json")
        return session.dict()

    def _group_by_patient(self, sessions: List[dict]) -> Dict[str, List[dict]]:
        grouped: Dict[str, List[dict]] = {}
        for session in sessions:
            patient_id = session.get("patient_id")
            if not patient_id:
                continue
            grouped.setdefault(patient_id, []).append(session)
        return grouped

    @staticmethod
    def _looks_like_growth_session(session: Dict[str, Any]) -> bool:
        required_fields = {"patient_id", "tone_score", "avoidance_score"}
        return required_fields.issubset(session.keys())


def save_session(patient_id: str, session_data: dict) -> str:
    store = SessionStore(STORE_PATH)
    record = {
        "session_id": str(uuid4()),
        "session_date": datetime.utcnow().isoformat(),
        "patient_id": patient_id,
        **session_data,
    }
    store.add_session(record)
    return record["session_id"]


def get_history(patient_id: str, limit: int = 5) -> List[dict]:
    store = SessionStore(STORE_PATH)
    sessions = store.get_sessions_by_patient(patient_id)
    return sessions[-limit:]


def get_latest_growth_delta(patient_id: str) -> Optional[dict]:
    history = get_history(patient_id, limit=1)
    if history:
        return history[-1].get("growth_delta")
    return None


def delete_patient_data(patient_id: str) -> None:
    store = SessionStore(STORE_PATH)
    with store._lock:
        data = store._read_data()
        data.pop(patient_id, None)
        store._write_data(data)
