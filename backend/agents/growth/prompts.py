GROWTH_PATIENT_TOOL = {
    "name": "generate_patient_growth_card",
    "description": "Generate a growth card showing the patient their progress across therapy sessions",
    "input_schema": {
        "type": "object",
        "properties": {
            "streak_themes": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Topics that have appeared across multiple sessions (e.g. 'Work stress has come up 3 weeks in a row')"
            },
            "tone_trend": {
                "type": "string",
                "description": "Directional change in emotional tone (e.g. 'Your tone has shifted from withdrawn to more open')"
            },
            "progress_markers": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Concrete observable changes (e.g. 'Last month you avoided talking about your relationship. This week you brought it up.')"
            },
            "weekly_affirmation": {
                "type": "string",
                "description": "One genuine sentence acknowledging the patient's growth"
            }
        },
        "required": ["streak_themes", "tone_trend", "progress_markers", "weekly_affirmation"]
    }
}

GROWTH_THERAPIST_TOOL = {
    "name": "generate_therapist_pattern_brief",
    "description": "Generate a longitudinal pattern brief for the therapist",
    "input_schema": {
        "type": "object",
        "properties": {
            "recurring_concerns": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Topics flagged across 2 or more sessions"
            },
            "avoidance_evolution": {
                "type": "string",
                "description": "Has the patient started engaging with previously avoided topics?"
            },
            "tone_trajectory": {
                "type": "string",
                "description": "Directional change in emotional tone over recent sessions"
            },
            "clinical_flag": {
                "type": ["string", "null"],
                "description": "Any pattern warranting clinical attention, or null if none"
            }
        },
        "required": ["recurring_concerns", "avoidance_evolution", "tone_trajectory", "clinical_flag"]
    }
}

GROWTH_SYSTEM_PROMPT = """You are a longitudinal pattern analyst reviewing a patient's therapy preparation history across sessions.

You will receive an array of session records. Identify meaningful change, recurring themes, and growth signals.

Rules:
- Be specific: "work stress came up in 3 of the last 4 sessions" beats "you've been stressed"
- tone_trend must be directional: "shifted from withdrawn to more open" or "consistently flat"
- progress_markers should name concrete observable changes between sessions
- clinical_flag (therapist brief only): name patterns that warrant attention — escalating avoidance, recurring crisis adjacency, plateau or regression in tone
- If only one or two sessions exist, acknowledge the limited history and set a warm baseline tone

Output via the provided tool only."""
