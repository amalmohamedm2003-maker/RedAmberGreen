from __future__ import annotations

import argparse
import time
from pathlib import Path

from rag_agent.deck import create_monthly_deck
from rag_agent.csv_store import latest_month_csv, latest_week_csv
from rag_agent.io import load_project_plans
from rag_agent.llm import GeminiReasoner
from rag_agent.reporting import write_weekly_outputs
from rag_agent.scoring import assess_project


def main() -> None:
    parser = argparse.ArgumentParser(description="Project Health Reporting Agent")
    parser.add_argument("--input", default="data/sample_project_plans", help="JSON/CSV file or folder")
    parser.add_argument("--latest-week", action="store_true", help="Use latest CSV from data/project_csv/weekly")
    parser.add_argument("--latest-month", action="store_true", help="Use latest CSV from data/project_csv/monthly")
    parser.add_argument("--output", default="outputs", help="Output folder")
    parser.add_argument("--use-llm", action="store_true", help="Use Gemini for narrative reasoning when GEMINI_API_KEY exists")
    parser.add_argument("--monthly-deck", action="store_true", help="Generate the monthly executive presentation")
    parser.add_argument("--schedule-weekly", action="store_true", help="Run once every 7 days after the first run")
    args = parser.parse_args()

    while True:
        input_path = Path(args.input)
        if args.latest_week:
            input_path = latest_week_csv()
        if args.latest_month:
            input_path = latest_month_csv()
        run_agent(input_path, Path(args.output), args.use_llm, args.monthly_deck)
        if not args.schedule_weekly:
            break
        print("Weekly schedule enabled. Next run in 7 days.")
        time.sleep(7 * 24 * 60 * 60)


def run_agent(input_path: Path, output_path: Path, use_llm: bool, monthly_deck: bool) -> None:
    plans = load_project_plans(input_path)
    reasoner = GeminiReasoner() if use_llm else None
    if use_llm and reasoner and reasoner.enabled:
        print("LLM mode: enabled with Gemini.")
    elif use_llm:
        print("LLM mode requested, but GEMINI_API_KEY was not found. Running local rules only.")
    else:
        print("LLM mode: off. Running local rules only.")
    assessments = []

    for plan in plans:
        initial = assess_project(plan)
        llm_reasoning = None
        llm_analysis = None
        if reasoner and reasoner.enabled:
            llm_reasoning = reasoner.explain(plan, initial.overall_status, initial.signals, initial.missing_fields)
            llm_analysis = reasoner.analyze_project(plan, initial.overall_status, initial.signals, initial.missing_fields)
        assessment = assess_project(plan, llm_reasoning=llm_reasoning)
        if llm_analysis:
            assessment.llm_confidence = llm_analysis["llm_confidence"]
            assessment.llm_risk_rating = llm_analysis["risk_rating"]
            assessment.llm_sentiment = llm_analysis["sentiment"]
            assessment.llm_analysis = llm_analysis["analysis"]
        assessments.append(assessment)

    weekly_dir = output_path / "weekly"
    write_weekly_outputs(assessments, weekly_dir)
    print(f"Wrote weekly outputs to {weekly_dir}")

    if monthly_deck:
        deck_dir = output_path / "monthly"
        markdown_path, pptx_path = create_monthly_deck(assessments, deck_dir)
        print(f"Wrote monthly presentation markdown to {markdown_path}")
        if pptx_path.exists():
            print(f"Wrote monthly presentation deck to {pptx_path}")
        else:
            print("python-pptx is not installed, so only markdown slides were generated.")
