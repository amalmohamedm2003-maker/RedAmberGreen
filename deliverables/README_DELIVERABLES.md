# Project Health Reporting Agent Deliverables

This folder is the submission-ready package for the assignment.

## Phase 1: RAG Methodology

Folder:

- `deliverables/phase1_methodology/`

Main file:

- `one_page_rag_methodology.md`

Requirement covered:

- Defines the framework before coding.
- Maps schedule, budget, milestones, blockers, and stakeholder sentiment to Red/Amber/Green.
- Explains assumptions for missing or messy data.

## Phase 2: Weekly Agent

Folder:

- `deliverables/phase2_weekly_agent_output/`

Main files:

- `weekly/portfolio_assessments.csv`
- `weekly/portfolio_summary.md`
- `weekly/<project>.md`
- `weekly/<project>.json`

Requirement covered:

- Reads project plan CSV.
- Determines RAG status.
- Provides plain-English local rule reasoning.
- Handles incomplete data through local confidence.
- Separately supports Gemini LLM reasoning, LLM confidence, risk rating, and sentiment analysis when an API key exists.

## Phase 3: Monthly Synthesis

Folder:

- `deliverables/phase3_monthly_synthesis_output/`

Main files:

- `monthly/monthly_executive_presentation.md`
- `monthly/monthly_executive_presentation.pptx`
- `weekly/portfolio_assessments.csv`

Requirement covered:

- Generates a 6-slide executive presentation.
- Identifies trends across projects.
- Highlights emerging risks.
- Provides executive recommendations and decisions requested.

## Documentation

See:

- `docs/three_command_runbook.md`
- `docs/file_explanations.md`
- `docs/phase1_working_explanation.md`
- `docs/phase2_working_explanation.md`
- `docs/phase3_working_explanation.md`
- `docs/weekly_monthly_csv_policy.md`

## Three Commands

```bash
python phases/phase1_define_framework.py
```

```bash
python phases/phase2_run_weekly_agent.py
```

```bash
python phases/phase3_run_monthly_synthesis.py
```

## UI Commands

Developer input UI:

```bash
streamlit run services/input_service.py --server.port 8501
```

Project manager dashboard:

```bash
streamlit run services/dashboard_service.py --server.port 8502
```
