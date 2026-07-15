# Phase 3 Working Explanation

## Requirement From Assignment

Using outputs across sample project plans, automatically generate a 5-7 slide executive presentation that identifies portfolio trends, highlights emerging risks, and provides executive recommendations.

## Implementation

The Phase 3 runner reads `data/project_csv/monthly/month_2026-07.csv`, generates weekly details for backup, and writes the monthly presentation.

Generated files:

- `deliverables/phase3_monthly_synthesis_output/weekly/portfolio_assessments.csv`
- `deliverables/phase3_monthly_synthesis_output/monthly/monthly_executive_presentation.md`
- `deliverables/phase3_monthly_synthesis_output/monthly/monthly_executive_presentation.pptx`

## Example Scenario

Input contains three projects:

- One Green project.
- One Amber project.
- One Red project.

Monthly output highlights:

- Overall portfolio distribution.
- Common pressure areas such as schedule, budget, milestones, blockers, and sentiment.
- Emerging risks.
- Projects requiring attention.
- Executive recommendations.
- Decisions requested.

## Command

```bash
python phases/phase3_run_monthly_synthesis.py
```

## Dashboard UI

```bash
streamlit run services/dashboard_service.py --server.port 8502
```

The dashboard shows RAG distribution, blocker frequency, project detail, local reasoning, LLM reasoning, and exportable CSV output.
