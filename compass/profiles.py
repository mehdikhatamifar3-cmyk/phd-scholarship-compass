"""Portable, validated JSON profiles. No server-side persistence."""

import json
from .content import DISCIPLINES, THEMES, QUESTIONS

SCHEMA_VERSION = 1
MAX_PROFILE_BYTES = 100_000
CONTEXT_DEFAULTS = {
    "applicant_type": "International", "discipline": "Not selected yet",
    "admission_check": "Not checked yet", "english_check": "Not checked yet",
    "advisor_check": "Not checked yet", "publication_status": "Not selected yet",
    "grade_note": "", "theme": "Not selected yet", "topic": "", "method": "",
    "beneficiary": "", "outcome": "", "alignment_note": "",
}
ENUMS = {
    "applicant_type": ("International", "Domestic", "Not sure"),
    "discipline": tuple(DISCIPLINES), "theme": tuple(THEMES),
    "admission_check": ("Not checked yet", "Discussed; review still needed", "Confirmed by JCU"),
    "english_check": ("Not checked yet", "Working towards requirement", "Requirement or exemption confirmed"),
    "advisor_check": ("Not checked yet", "Initial discussion", "Support discussed and confirmed"),
    "publication_status": ("Not selected yet", "No paper yet", "Draft in preparation", "Submitted / under review", "Accepted / published", "Not applicable to my current plan"),
}

def blank_answers():
    return {q.id: "unknown" for q in QUESTIONS}

def serialise(answers, context, completed_actions=()):
    return json.dumps({"schema_version":SCHEMA_VERSION, "answers":answers, "context":context, "completed_actions":sorted(set(completed_actions))}, indent=2, ensure_ascii=False)

def parse_profile(payload: bytes):
    if len(payload) > MAX_PROFILE_BYTES:
        raise ValueError("This profile is too large. Select a Compass JSON profile below 100 KB.")
    try:
        raw = json.loads(payload)
    except (ValueError, UnicodeError):
        raise ValueError("This is not a readable JSON profile.") from None
    if not isinstance(raw, dict) or type(raw.get("schema_version")) is not int or raw.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported profile format. Use a profile exported by this app.")
    if set(raw) - {"schema_version", "answers", "context", "completed_actions"}:
        raise ValueError("This profile includes unrecognised fields.")
    answers = raw.get("answers", {})
    context = raw.get("context", {})
    if not isinstance(answers, dict) or not isinstance(context, dict):
        raise ValueError("The profile answers and context must be objects.")
    allowed = {q.id: {o.code for o in q.options} for q in QUESTIONS}
    if any(k not in allowed or not isinstance(v, str) or v not in allowed[k] for k, v in answers.items()):
        raise ValueError("The profile contains an unrecognised question or answer.")
    if any(k not in CONTEXT_DEFAULTS or not isinstance(v, str) or len(v) > 1000 for k, v in context.items()):
        raise ValueError("The profile contains invalid context fields.")
    if any(k in ENUMS and v not in ENUMS[k] for k, v in context.items()):
        raise ValueError("The profile contains an unrecognised selection.")
    done = raw.get("completed_actions", [])
    if not isinstance(done, list) or any(not isinstance(x, str) or x not in set(allowed) | {"publication_path"} for x in done):
        raise ValueError("The profile contains invalid action progress.")
    return blank_answers() | answers, CONTEXT_DEFAULTS | context, set(done)

def example_profile():
    answers = {q.id: "2" for q in QUESTIONS}
    answers.update({"qualification":"3", "grades":"strong", "thesis":"3", "outputs":"2", "standing":"na", "recognition":"na", "thinking":"3", "writing":"2", "funding":"1", "alignment":"1", "impact":"2", "supervision":"2", "resources":"3"})
    context = CONTEXT_DEFAULTS | {"discipline":"Engineering and technology", "publication_status":"Draft in preparation", "topic":"battery cooling", "method":"CFD and experiments", "beneficiary":"regional energy-storage operators", "outcome":"safer operation in hot conditions", "theme":THEMES[3]}
    return answers, context, set()
