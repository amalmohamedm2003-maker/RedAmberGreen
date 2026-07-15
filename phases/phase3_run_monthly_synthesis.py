from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rag_agent.cli import run_agent
from rag_agent.io import load_project_plans
from rag_agent.llm import GeminiReasoner
from rag_agent.scoring import assess_project


INPUT = ROOT / "data" / "project_csv" / "monthly" / "month_2026-07.csv"
OUTPUT = ROOT / "deliverables" / "phase3_monthly_synthesis_output"


def main() -> None:
    use_llm = GeminiReasoner().enabled
    run_agent(INPUT, OUTPUT, use_llm=use_llm, monthly_deck=True)
    assessments = [assess_project(plan) for plan in load_project_plans(INPUT)]
    counts = {"Green": 0, "Amber": 0, "Red": 0}
    for assessment in assessments:
        counts[assessment.overall_status] += 1

    print("Phase 3 complete: monthly executive synthesis generated.")
    print(f"Input: {INPUT}")
    print(f"Weekly detail output: {OUTPUT / 'weekly'}")
    print(f"Monthly deck: {OUTPUT / 'monthly' / 'monthly_executive_presentation.pptx'}")
    print(f"Monthly slide markdown: {OUTPUT / 'monthly' / 'monthly_executive_presentation.md'}")
    print(f"LLM used: {'Yes - GEMINI_API_KEY detected' if use_llm else 'No - local rule mode only'}")
    print(f"Portfolio RAG distribution: {counts}")
    print("Monthly synthesis focuses on trends, emerging risks, projects needing attention, recommendations, and decisions requested.")


if __name__ == "__main__":
    main()
