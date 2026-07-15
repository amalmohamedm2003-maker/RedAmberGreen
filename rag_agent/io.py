from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from rag_agent.models import ProjectPlan


def load_project_plans(input_path: Path) -> list[ProjectPlan]:
    if input_path.is_dir():
        plans: list[ProjectPlan] = []
        for path in sorted(input_path.glob("*.json")):
            plans.extend(load_project_plans(path))
        for path in sorted(input_path.glob("*.csv")):
            plans.extend(load_project_plans(path))
        return plans

    if input_path.suffix.lower() == ".json":
        raw = json.loads(input_path.read_text(encoding="utf-8"))
        rows = raw if isinstance(raw, list) else [raw]
        return [ProjectPlan.from_dict(row) for row in rows]

    if input_path.suffix.lower() == ".csv":
        with input_path.open(newline="", encoding="utf-8") as handle:
            return [ProjectPlan.from_dict(row) for row in csv.DictReader(handle)]

    raise ValueError(f"Unsupported input format: {input_path}")


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def assessment_to_dict(assessment) -> dict:
    return {
        "project_id": assessment.project_id,
        "project_name": assessment.project_name,
        "overall_status": assessment.overall_status,
        "confidence": assessment.confidence,
        "local_confidence": assessment.local_confidence or assessment.confidence,
        "llm_confidence": assessment.llm_confidence,
        "weighted_score": assessment.weighted_score,
        "reasoning": assessment.reasoning,
        "local_reasoning": assessment.local_reasoning,
        "llm_reasoning": assessment.llm_reasoning,
        "llm_risk_rating": assessment.llm_risk_rating,
        "llm_sentiment": assessment.llm_sentiment,
        "llm_analysis": assessment.llm_analysis,
        "recommendations": assessment.recommendations,
        "missing_fields": assessment.missing_fields,
        "signals": [
            {
                "name": signal.name,
                "status": signal.status,
                "score": signal.score,
                "evidence": signal.evidence,
            }
            for signal in assessment.signals
        ],
    }


def status_counts(assessments: Iterable) -> dict[str, int]:
    counts = {"Green": 0, "Amber": 0, "Red": 0}
    for assessment in assessments:
        counts[assessment.overall_status] += 1
    return counts
