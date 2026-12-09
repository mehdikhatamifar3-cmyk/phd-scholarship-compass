"""Deterministic, transparent planning estimates. These are NOT JCU scores."""

from dataclasses import dataclass
from math import ceil, floor
from typing import Mapping

from .content import AREAS, QUESTIONS, QUESTION_BY_ID

UNCERTAINTY = 0.10  # App-only sensitivity margin, not a confidence interval.

@dataclass(frozen=True)
class AreaResult:
    id: str
    maximum: int
    answered: int
    total: int
    low: float
    high: float
    strength: float | None
    ceiling: float

@dataclass(frozen=True)
class Assessment:
    areas: tuple[AreaResult, ...]
    low: int
    high: int
    answered: int
    total: int

    @property
    def started(self) -> bool:
        return any(a.strength is not None for a in self.areas)

    @property
    def complete(self) -> bool:
        return self.answered == self.total

def option_for(question_id: str, code: str):
    q = QUESTION_BY_ID[question_id]
    return next((o for o in q.options if o.code == code), q.options[0])

def academic_ceiling(answers: Mapping[str, str]) -> float:
    """Conservative app assumption inspired by the rubric's academic bands.

    These planning ceilings are not official, mandatory JCU scoring rules.
    Unknown answers do not impose a low ceiling.
    """
    caps = [50.0]
    grade = answers.get("grades", "unknown")
    if grade == "strong":
        caps.append(42.0)
    elif grade == "low":
        caps.append(37.0)
    qualification = answers.get("qualification", "unknown")
    if qualification == "3":
        caps.append(42.0)
    elif qualification in ("0", "1", "2"):
        caps.append(37.0)
    return min(caps)

def assess(answers: Mapping[str, str]) -> Assessment:
    results = []
    for area in AREAS:
        questions = [q for q in QUESTIONS if q.area == area.id]
        selected = [(q, option_for(q.id, answers.get(q.id, "unknown"))) for q in questions]
        active = [(q, o) for q, o in selected if not o.neutral]
        denominator = sum(q.weight for q, _ in active)
        lower = upper = known_sum = known_weight = 0.0
        for q, o in active:
            if o.level is None:
                upper += q.weight
            else:
                value = o.level / 4
                lower += q.weight * max(0.0, value - UNCERTAINTY)
                upper += q.weight * min(1.0, value + UNCERTAINTY)
                known_sum += q.weight * value
                known_weight += q.weight
        ceiling = academic_ceiling(answers) if area.id == "academic" else area.maximum
        low = min(ceiling, area.maximum * lower / denominator) if denominator else 0.0
        high = min(ceiling, area.maximum * upper / denominator) if denominator else float(area.maximum)
        strength = min(ceiling / area.maximum, known_sum / known_weight) if known_weight else None
        answered = sum(o.code != "unknown" for _, o in selected)
        results.append(AreaResult(area.id, area.maximum, answered, len(questions), low, high, strength, ceiling))
    return Assessment(tuple(results), max(0, floor(sum(r.low for r in results) + 1e-9)), min(100, ceil(sum(r.high for r in results) - 1e-9)), sum(r.answered for r in results), len(QUESTIONS))

def action_plan(answers: Mapping[str, str], context: Mapping[str, str]) -> list[dict]:
    """Rank useful next actions; no promised point gains or scholarship odds."""
    actions = []
    for q in QUESTIONS:
        choice = option_for(q.id, answers.get(q.id, "unknown"))
        if choice.neutral or (choice.level is not None and choice.level >= 3):
            continue
        missing = choice.code == "unknown"
        area = next(a for a in AREAS if a.id == q.area)
        # Ordering is for coaching only and is not JCU's assessment formula.
        priority = q.weight * area.maximum * (0.7 if missing else (4 - choice.level) / 4)
        actions.append({"id": q.id, "area": q.area, "title": q.label.rstrip("?"), "reason": "Not explored yet" if missing else "Room to strengthen", "action": q.action, "prepare": q.prepare, "timing": q.timing, "priority": priority})
    if context.get("publication_status", "Not selected yet") in ("No paper yet", "Draft in preparation", "Submitted / under review"):
        status = context["publication_status"]
        actions.append({"id":"publication_path", "area":"academic", "title":"Develop a sound publication pathway", "reason":"Optional research development", "action": "Work with a research group on a genuine contribution to a rigorous journal paper. Agree your role, close analysis or validation gaps, and seek feedback before submission. A submitted paper is not an accepted publication, and more papers do not carry automatic fixed points.", "prepare":f"Current status: {status}. Prepare a question, contribution statement and realistic revision or submission plan.", "timing":"Next 1–3 months", "priority": 300})
    return sorted(actions, key=lambda a: -a["priority"])

def preparation_label(strength: float | None) -> str:
    if strength is None:
        return "Not explored"
    if strength < 0.35:
        return "Start building"
    if strength < 0.65:
        return "Developing"
    if strength < 0.85:
        return "Taking shape"
    return "Well developed"
