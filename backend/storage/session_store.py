import json
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from typing import Optional

STORE_PATH = Path(__file__).parent.parent / "data" / "sessions.json"


def _load() -> dict:
    if not STORE_PATH.exists():
        return {}
    with open(STORE_PATH, encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def save_session(patient_id: str, session_data: dict) -> str:
    store = _load()
    if patient_id not in store:
        store[patient_id] = []
    record = {
        "session_id": str(uuid4()),
        "session_date": datetime.now().isoformat(),
        **session_data,
    }
    store[patient_id].append(record)
    _save(store)
    return record["session_id"]


def get_history(patient_id: str, limit: int = 5) -> list[dict]:
    store = _load()
    return store.get(patient_id, [])[-limit:]


def get_latest_growth_delta(patient_id: str) -> Optional[dict]:
    history = get_history(patient_id, limit=1)
    if history:
        return history[-1].get("growth_delta")
    return None


def delete_patient_data(patient_id: str) -> None:
    store = _load()
    store.pop(patient_id, None)
    _save(store)
