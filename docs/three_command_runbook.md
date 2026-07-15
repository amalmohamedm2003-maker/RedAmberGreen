# Three Command Runbook

Run these from `D:\projects\REDAMBERGREEN`.

## Phase 1

```bash
python phases/phase1_define_framework.py
```

Output:

- `deliverables/phase1_methodology/one_page_rag_methodology.md`

## Phase 2

```bash
python phases/phase2_run_weekly_agent.py
```

Output:

- `deliverables/phase2_weekly_agent_output/weekly/portfolio_assessments.csv`
- `deliverables/phase2_weekly_agent_output/weekly/<project>.md`
- Terminal output showing local rule reasoning and whether Gemini LLM was used.

## Phase 3

```bash
python phases/phase3_run_monthly_synthesis.py
```

Output:

- `deliverables/phase3_monthly_synthesis_output/monthly/monthly_executive_presentation.md`
- `deliverables/phase3_monthly_synthesis_output/monthly/monthly_executive_presentation.pptx`

## Optional UI Commands

Developer input form:

```bash
streamlit run services/input_service.py --server.port 8501
```

Project manager dashboard:

```bash
streamlit run services/dashboard_service.py --server.port 8502
```
