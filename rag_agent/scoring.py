from __future__ import annotations

from rag_agent.models import ProjectAssessment, ProjectPlan, SignalScore


WEIGHTS = {
    "Schedule": 0.25,
    "Budget": 0.20,
    "Milestones": 0.20,
    "Blockers": 0.20,
    "Stakeholder Sentiment": 0.15,
}

STATUS_SCORE = {"Green": 1, "Amber": 2, "Red": 3}


def assess_project(plan: ProjectPlan, llm_reasoning: str | None = None) -> ProjectAssessment:
    signals = [
        _schedule_signal(plan),
        _budget_signal(plan),
        _milestone_signal(plan),
        _blocker_signal(plan),
        _sentiment_signal(plan),
    ]
    weighted_score = sum(STATUS_SCORE[s.status] * WEIGHTS[s.name] for s in signals)
    red_count = sum(1 for signal in signals if signal.status == "Red")
    amber_count = sum(1 for signal in signals if signal.status == "Amber")

    if red_count >= 2 or weighted_score >= 2.45:
        overall = "Red"
    elif red_count == 1 or amber_count >= 2 or weighted_score >= 1.65:
        overall = "Amber"
    else:
        overall = "Green"

    missing_fields = _missing_fields(plan)
    confidence = _confidence(missing_fields)
    local_reasoning = build_rule_based_reasoning(plan, overall, signals, missing_fields)
    reasoning = llm_reasoning or local_reasoning
    return ProjectAssessment(
        project_id=plan.project_id,
        project_name=plan.project_name,
        overall_status=overall,
        confidence=confidence,
        weighted_score=round(weighted_score, 2),
        signals=signals,
        reasoning=reasoning,
        recommendations=_recommendations(overall, signals),
        missing_fields=missing_fields,
        local_confidence=confidence,
        local_reasoning=local_reasoning,
        llm_reasoning=llm_reasoning or "",
    )


def build_rule_based_reasoning(
    plan: ProjectPlan,
    overall: str,
    signals: list[SignalScore],
    missing_fields: list[str],
) -> str:
    strongest = sorted(signals, key=lambda s: STATUS_SCORE[s.status], reverse=True)[:2]
    evidence = "; ".join(f"{item.name}: {item.evidence}" for item in strongest)
    missing_note = ""
    if missing_fields:
        missing_note = f" Confidence is reduced because these fields are missing: {', '.join(missing_fields)}."
    return (
        f"{plan.project_name} is assessed as {overall}. The main drivers are {evidence}."
        f"{missing_note}"
    )


def _schedule_signal(plan: ProjectPlan) -> SignalScore:
    value = plan.schedule_slippage_days
    if value is None:
        return SignalScore("Schedule", "Amber", 2, "Schedule slippage is missing, so the signal is treated cautiously.")
    if value > 14:
        return SignalScore("Schedule", "Red", 3, f"{value:g} days behind plan.")
    if value > 5:
        return SignalScore("Schedule", "Amber", 2, f"{value:g} days behind plan.")
    return SignalScore("Schedule", "Green", 1, f"{value:g} days behind plan.")


def _budget_signal(plan: ProjectPlan) -> SignalScore:
    spent = plan.budget_spent_percent
    expected = plan.expected_budget_spent_percent
    if spent is None or expected is None:
        return SignalScore("Budget", "Amber", 2, "Budget burn or expected burn is missing.")
    variance = spent - expected
    if variance > 15:
        return SignalScore("Budget", "Red", 3, f"Budget burn is {variance:g} percentage points above expected.")
    if variance > 5:
        return SignalScore("Budget", "Amber", 2, f"Budget burn is {variance:g} percentage points above expected.")
    return SignalScore("Budget", "Green", 1, f"Budget burn is {variance:g} percentage points against expected.")


def _milestone_signal(plan: ProjectPlan) -> SignalScore:
    total = plan.milestones_total
    late = plan.milestones_late
    if total in (None, 0) or late is None:
        return SignalScore("Milestones", "Amber", 2, "Milestone total or late milestone count is missing.")
    late_ratio = late / total
    if late_ratio > 0.30:
        return SignalScore("Milestones", "Red", 3, f"{late} of {total} milestones are late.")
    if late_ratio > 0.10:
        return SignalScore("Milestones", "Amber", 2, f"{late} of {total} milestones are late.")
    return SignalScore("Milestones", "Green", 1, f"{late} of {total} milestones are late.")


def _blocker_signal(plan: ProjectPlan) -> SignalScore:
    blockers = plan.blockers_open
    critical = plan.critical_blockers
    if blockers is None or critical is None:
        return SignalScore("Blockers", "Amber", 2, "Open blocker or critical blocker count is missing.")
    if critical > 0 or blockers >= 5:
        return SignalScore("Blockers", "Red", 3, f"{blockers} open blockers, including {critical} critical.")
    if blockers >= 2:
        return SignalScore("Blockers", "Amber", 2, f"{blockers} open blockers, including {critical} critical.")
    return SignalScore("Blockers", "Green", 1, f"{blockers} open blockers, including {critical} critical.")


def _sentiment_signal(plan: ProjectPlan) -> SignalScore:
    sentiment = (plan.stakeholder_sentiment or "").strip().lower()
    if not sentiment:
        return SignalScore("Stakeholder Sentiment", "Amber", 2, "Stakeholder sentiment is missing.")
    if sentiment in {"negative", "poor", "escalated", "unhappy"}:
        return SignalScore("Stakeholder Sentiment", "Red", 3, f"Stakeholder sentiment is {plan.stakeholder_sentiment}.")
    if sentiment in {"mixed", "neutral", "watch", "concerned"}:
        return SignalScore("Stakeholder Sentiment", "Amber", 2, f"Stakeholder sentiment is {plan.stakeholder_sentiment}.")
    return SignalScore("Stakeholder Sentiment", "Green", 1, f"Stakeholder sentiment is {plan.stakeholder_sentiment}.")


def _missing_fields(plan: ProjectPlan) -> list[str]:
    required = {
        "percent_complete": plan.percent_complete,
        "schedule_slippage_days": plan.schedule_slippage_days,
        "budget_spent_percent": plan.budget_spent_percent,
        "expected_budget_spent_percent": plan.expected_budget_spent_percent,
        "milestones_total": plan.milestones_total,
        "milestones_late": plan.milestones_late,
        "blockers_open": plan.blockers_open,
        "critical_blockers": plan.critical_blockers,
        "stakeholder_sentiment": plan.stakeholder_sentiment,
    }
    return [name for name, value in required.items() if value is None]


def _confidence(missing_fields: list[str]) -> str:
    if len(missing_fields) >= 4:
        return "Low"
    if missing_fields:
        return "Medium"
    return "High"


def _recommendations(overall: str, signals: list[SignalScore]) -> list[str]:
    red_or_amber = [signal for signal in signals if signal.status in {"Red", "Amber"}]
    if not red_or_amber and overall == "Green":
        return ["Continue normal weekly monitoring and keep risk register current."]

    actions: list[str] = []
    for signal in red_or_amber:
        if signal.name == "Schedule":
            actions.append("Re-baseline near-term delivery dates and confirm recovery owners.")
        elif signal.name == "Budget":
            actions.append("Review spend drivers and agree budget containment or change-control actions.")
        elif signal.name == "Milestones":
            actions.append("Focus the next governance meeting on late milestones and dependency removal.")
        elif signal.name == "Blockers":
            actions.append("Escalate critical blockers with named executive owners and due dates.")
        elif signal.name == "Stakeholder Sentiment":
            actions.append("Run a stakeholder reset covering expectations, decisions needed, and communication cadence.")
    return list(dict.fromkeys(actions))
