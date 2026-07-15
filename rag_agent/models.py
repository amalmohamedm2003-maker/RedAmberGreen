from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


RAG_LEVELS = ("Green", "Amber", "Red")


@dataclass
class ProjectPlan:
    project_id: str
    project_name: str
    manager: str = "Unknown"
    reporting_date: str = ""
    week_start: str = ""
    month: str = ""
    percent_complete: float | None = None
    schedule_slippage_days: float | None = None
    budget_spent_percent: float | None = None
    expected_budget_spent_percent: float | None = None
    milestones_total: int | None = None
    milestones_completed: int | None = None
    milestones_late: int | None = None
    blockers_open: int | None = None
    critical_blockers: int | None = None
    blocker_type: str | None = None
    stakeholder_sentiment: str | None = None
    risk_description: str = ""
    risks: list[str] = field(default_factory=list)
    notes: str = ""

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ProjectPlan":
        return cls(
            project_id=str(raw.get("project_id", "UNKNOWN")),
            project_name=str(raw.get("project_name", "Untitled Project")),
            manager=str(raw.get("manager", "Unknown")),
            reporting_date=str(raw.get("reporting_date", "")),
            week_start=str(raw.get("week_start", "")),
            month=str(raw.get("month", "")),
            percent_complete=_as_float(raw.get("percent_complete")),
            schedule_slippage_days=_as_float(raw.get("schedule_slippage_days")),
            budget_spent_percent=_as_float(raw.get("budget_spent_percent")),
            expected_budget_spent_percent=_as_float(raw.get("expected_budget_spent_percent")),
            milestones_total=_as_int(raw.get("milestones_total")),
            milestones_completed=_as_int(raw.get("milestones_completed")),
            milestones_late=_as_int(raw.get("milestones_late")),
            blockers_open=_as_int(raw.get("blockers_open")),
            critical_blockers=_as_int(raw.get("critical_blockers")),
            blocker_type=_clean_optional(raw.get("blocker_type")),
            stakeholder_sentiment=_clean_optional(raw.get("stakeholder_sentiment")),
            risk_description=str(raw.get("risk_description", "")),
            risks=_parse_risks(raw.get("risks", [])),
            notes=str(raw.get("notes", "")),
        )


@dataclass
class SignalScore:
    name: str
    status: str
    score: int
    evidence: str


@dataclass
class ProjectAssessment:
    project_id: str
    project_name: str
    overall_status: str
    confidence: str
    weighted_score: float
    signals: list[SignalScore]
    reasoning: str
    recommendations: list[str]
    missing_fields: list[str]
    local_confidence: str = ""
    local_reasoning: str = ""
    llm_reasoning: str = ""
    llm_confidence: str = "Not run"
    llm_risk_rating: str = "Not run"
    llm_sentiment: str = "Not run"
    llm_analysis: str = ""


def _clean_optional(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _as_float(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _parse_risks(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if value is None:
        return []
    text = str(value).strip()
    if not text:
        return []
    return [item.strip() for item in text.replace("|", ";").split(";") if item.strip()]
