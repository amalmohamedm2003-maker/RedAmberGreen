from __future__ import annotations

from pathlib import Path
import csv

from rag_agent.io import assessment_to_dict, status_counts, write_json, write_text


def write_weekly_outputs(assessments: list, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for assessment in assessments:
        safe_name = _safe_name(assessment.project_name)
        write_json(output_dir / f"{safe_name}.json", assessment_to_dict(assessment))
        write_text(output_dir / f"{safe_name}.md", _weekly_markdown(assessment))

    summary = {
        "portfolio_counts": status_counts(assessments),
        "projects": [assessment_to_dict(item) for item in assessments],
    }
    write_json(output_dir / "portfolio_summary.json", summary)
    write_text(output_dir / "portfolio_summary.md", _portfolio_markdown(assessments))
    _write_assessment_csv(output_dir / "portfolio_assessments.csv", assessments)


def _weekly_markdown(assessment) -> str:
    signal_rows = "\n".join(
        f"| {signal.name} | {signal.status} | {signal.evidence} |"
        for signal in assessment.signals
    )
    recs = "\n".join(f"- {item}" for item in assessment.recommendations)
    missing = ", ".join(assessment.missing_fields) if assessment.missing_fields else "None"
    return f"""# {assessment.project_name} Weekly Health

**Overall RAG:** {assessment.overall_status}
**Confidence:** {assessment.confidence}
**Local confidence:** {assessment.local_confidence or assessment.confidence}
**LLM confidence:** {assessment.llm_confidence}
**LLM risk rating:** {assessment.llm_risk_rating}
**LLM sentiment:** {assessment.llm_sentiment}
**Weighted score:** {assessment.weighted_score}

## Reasoning
{assessment.reasoning}

## Signal Breakdown
| Signal | RAG | Evidence |
| --- | --- | --- |
{signal_rows}

## Recommendations
{recs}

## LLM Risk And Sentiment Analysis
{assessment.llm_analysis or "Not run. Add GEMINI_API_KEY and pass --use-llm."}

## Missing Data
{missing}
"""


def _portfolio_markdown(assessments: list) -> str:
    counts = status_counts(assessments)
    rows = "\n".join(
        f"| {item.project_name} | {item.overall_status} | {item.confidence} | {item.reasoning} |"
        for item in assessments
    )
    return f"""# Portfolio Weekly Health Summary

Green: {counts["Green"]} | Amber: {counts["Amber"]} | Red: {counts["Red"]}

| Project | RAG | Confidence | Reasoning |
| --- | --- | --- | --- |
{rows}
"""


def _safe_name(name: str) -> str:
    return "".join(char if char.isalnum() else "_" for char in name).strip("_").lower()


def _write_assessment_csv(path: Path, assessments: list) -> None:
    fieldnames = [
        "project_id",
        "project_name",
        "overall_status",
        "local_confidence",
        "llm_confidence",
        "llm_risk_rating",
        "llm_sentiment",
        "weighted_score",
        "missing_fields",
        "local_reasoning",
        "llm_reasoning",
        "llm_analysis",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for assessment in assessments:
            row = assessment_to_dict(assessment)
            row["missing_fields"] = "; ".join(row["missing_fields"])
            writer.writerow({field: row.get(field, "") for field in fieldnames})
