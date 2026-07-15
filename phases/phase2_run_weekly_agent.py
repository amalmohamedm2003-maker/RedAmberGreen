from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rag_agent.cli import run_agent
from rag_agent.io import assessment_to_dict, load_project_plans
from rag_agent.llm import GeminiReasoner
from rag_agent.scoring import assess_project


INPUT = ROOT / "data" / "project_csv" / "weekly" / "week_2026-07-13.csv"
OUTPUT = ROOT / "deliverables" / "phase2_weekly_agent_output"


def main() -> None:
    reasoner = GeminiReasoner()
    use_llm = reasoner.enabled
    run_agent(INPUT, OUTPUT, use_llm=use_llm, monthly_deck=False)
    print("Phase 2 complete: weekly project health reports generated.")
    print(f"Input: {INPUT}")
    print(f"Output folder: {OUTPUT / 'weekly'}")
    print(f"LLM used: {'Yes - GEMINI_API_KEY detected' if use_llm else 'No - local rule mode only'}")
    print()

    for plan in load_project_plans(INPUT):
        local = assess_project(plan)
        llm_reasoning = ""
        llm_analysis = {}
        if use_llm:
            llm_reasoning = reasoner.explain(plan, local.overall_status, local.signals, local.missing_fields) or ""
            llm_analysis = reasoner.analyze_project(plan, local.overall_status, local.signals, local.missing_fields)
        assessment = assess_project(plan, llm_reasoning=llm_reasoning or None)
        if llm_analysis:
            assessment.llm_confidence = llm_analysis["llm_confidence"]
            assessment.llm_risk_rating = llm_analysis["risk_rating"]
            assessment.llm_sentiment = llm_analysis["sentiment"]
            assessment.llm_analysis = llm_analysis["analysis"]
        print("=" * 72)
        print(f"{assessment.project_id} - {assessment.project_name}")
        print(f"Final RAG: {assessment.overall_status}")
        print(f"Local confidence: {assessment.local_confidence}")
        print(f"LLM confidence: {assessment.llm_confidence}")
        print(f"LLM risk rating: {assessment.llm_risk_rating}")
        print(f"LLM sentiment: {assessment.llm_sentiment}")
        print(f"Weighted score: {assessment.weighted_score}")
        print("Local rule reasoning:")
        print(assessment.local_reasoning)
        if assessment.llm_reasoning:
            print("LLM reasoning:")
            print(assessment.llm_reasoning)
        if assessment.llm_analysis:
            print("LLM risk/sentiment analysis:")
            print(assessment.llm_analysis)
        print("Signal evidence:")
        for signal in assessment.signals:
            print(f"- {signal.name}: {signal.status} | {signal.evidence}")
        print("Structured output:")
        import json
        print(json.dumps(assessment_to_dict(assessment), indent=2))


if __name__ == "__main__":
    main()
