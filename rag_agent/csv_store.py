from __future__ import annotations

import csv
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any


CSV_COLUMNS = [
    "project_id",
    "project_name",
    "manager",
    "reporting_date",
    "week_start",
    "month",
    "percent_complete",
    "schedule_slippage_days",
    "budget_spent_percent",
    "expected_budget_spent_percent",
    "milestones_total",
    "milestones_completed",
    "milestones_late",
    "blockers_open",
    "critical_blockers",
    "blocker_type",
    "stakeholder_sentiment",
    "risk_description",
    "risks",
    "notes",
]


def normalize_project_row(raw: dict[str, Any]) -> dict[str, str]:
    reporting_date = _parse_date(raw.get("reporting_date")) or date.today()
    week_start = _parse_date(raw.get("week_start")) or _week_start(reporting_date)
    month = str(raw.get("month") or reporting_date.strftime("%Y-%m"))
    row = {
        "project_id": str(raw.get("project_id", "")).strip(),
        "project_name": str(raw.get("project_name", "")).strip(),
        "manager": str(raw.get("manager", "")).strip(),
        "reporting_date": reporting_date.isoformat(),
        "week_start": week_start.isoformat(),
        "month": month,
        "percent_complete": _num(raw.get("percent_complete")),
        "schedule_slippage_days": _num(raw.get("schedule_slippage_days")),
        "budget_spent_percent": _num(raw.get("budget_spent_percent")),
        "expected_budget_spent_percent": _num(raw.get("expected_budget_spent_percent")),
        "milestones_total": _num(raw.get("milestones_total")),
        "milestones_completed": _num(raw.get("milestones_completed")),
        "milestones_late": _num(raw.get("milestones_late")),
        "blockers_open": _num(raw.get("blockers_open")),
        "critical_blockers": _num(raw.get("critical_blockers")),
        "blocker_type": str(raw.get("blocker_type", "")).strip(),
        "stakeholder_sentiment": str(raw.get("stakeholder_sentiment", "")).strip(),
        "risk_description": str(raw.get("risk_description", "")).strip(),
        "risks": str(raw.get("risks", "")).strip(),
        "notes": str(raw.get("notes", "")).strip(),
    }
    return {column: row.get(column, "") for column in CSV_COLUMNS}


def append_project_row(raw: dict[str, Any], base_dir: Path = Path("data/project_csv")) -> dict[str, Path]:
    row = normalize_project_row(raw)
    master_path = base_dir / "all_projects.csv"
    week_path = base_dir / "weekly" / f"week_{row['week_start']}.csv"
    month_path = base_dir / "monthly" / f"month_{row['month']}.csv"
    for path in (master_path, week_path, month_path):
        _append_row(path, row)
    return {"master": master_path, "week": week_path, "month": month_path}


def latest_week_csv(base_dir: Path = Path("data/project_csv")) -> Path:
    weekly_dir = base_dir / "weekly"
    files = sorted(weekly_dir.glob("week_*.csv"))
    if not files:
        raise FileNotFoundError("No weekly CSV files found. Add data with the input service first.")
    return files[-1]


def latest_month_csv(base_dir: Path = Path("data/project_csv")) -> Path:
    monthly_dir = base_dir / "monthly"
    files = sorted(monthly_dir.glob("month_*.csv"))
    if not files:
        raise FileNotFoundError("No monthly CSV files found. Add data with the input service first.")
    return files[-1]


def _append_row(path: Path, row: dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def _parse_date(value: Any) -> date | None:
    if isinstance(value, date):
        return value
    if not value:
        return None
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        return None


def _week_start(value: date) -> date:
    return value - timedelta(days=value.weekday())


def _num(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if text in {"", "None"}:
        return ""
    return text
