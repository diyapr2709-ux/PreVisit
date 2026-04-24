# Growth API Contract (Frontend Integration)

Base URL (local demo): `http://localhost:8000`

## 1) Save Session
- Method: `POST`
- Path: `/growth/session`
- Body:
```json
{
  "patient_id": "p1",
  "session_date": "2026-04-24",
  "topics": ["work stress", "sleep"],
  "tone_score": 0.1,
  "avoidance_score": 4.2,
  "progress_markers": ["identified trigger"],
  "notes": "optional"
}
```
- Response:
```json
{
  "patient_id": "p1",
  "session_id": "uuid",
  "total_sessions": 2,
  "saved": true
}
```

## 2) Patient Growth Card
- Method: `GET`
- Path: `/growth/patient-card/{patient_id}`
- Response:
```json
{
  "patient_id": "p1",
  "total_sessions": 2,
  "last_session_date": "2026-04-24",
  "recurring_topics": ["sleep"],
  "tone_trend": "improving: Tone shifted from -0.20 to 0.30 (+0.50) between the previous and latest session.",
  "avoidance_evolution": "Avoidance is decreasing; latest change -1.50, overall change since first session -1.50.",
  "progress_markers": ["identified trigger"]
}
```

## 3) Therapist Pattern Brief
- Method: `GET`
- Path: `/growth/therapist-brief/{patient_id}`
- Response:
```json
{
  "patient_id": "p1",
  "recurring_topics": ["sleep"],
  "tone_observation": "Tone shifted from -0.20 to 0.30 (+0.50) between the previous and latest session.",
  "avoidance_observation": "Avoidance is decreasing; latest change -1.50, overall change since first session -1.50.",
  "progress_highlights": ["identified trigger"],
  "recommended_focus": ["Deepen exploration around recurring themes: sleep."]
}
```

## 4) Growth Delta
- Method: `GET`
- Path: `/growth/delta/{patient_id}`
- Response:
```json
{
  "patient_id": "p1",
  "previous_session_id": "uuid-prev",
  "latest_session_id": "uuid-latest",
  "tone_delta": 0.5,
  "tone_trend": "improving",
  "avoidance_delta": -1.5,
  "avoidance_trend": "Avoidance is decreasing; latest change -1.50, overall change since first session -1.50.",
  "new_topics": ["work stress"],
  "repeated_topics": ["sleep"],
  "new_progress_markers": ["identified trigger"]
}
```

## Error shape
- Missing patient data returns HTTP `404`:
```json
{
  "detail": "No sessions found for patient_id 'p1'."
}
```
