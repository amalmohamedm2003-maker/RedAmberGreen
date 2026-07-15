# Project Health Reporting Agent

This project implements the assignment shown in the prompt: an AI-assisted project health reporting agent that reads project plans, determines Red/Amber/Green status, explains the reasoning, handles incomplete data, and generates a 5-7 slide monthly executive presentation.

It now has three services:

1. Developer CSV input service for entering project health factors.
2. Backend agent service for weekly/monthly processing.
3. Project manager dashboard service for interactive RAG review and trend analytics.

The app can run at zero LLM cost using deterministic local rules. Gemini is optional and only used to improve the explanation paragraph when you provide a key in `.env`.

## Deliverables Map

| Assignment deliverable | Location |
| --- | --- |
| One-page RAG methodology | `docs/rag_methodology.md` |
| Working AI agent code | `app.py` and `rag_agent/` |
| Sample weekly outputs | Generated in `outputs/weekly/` |
| Final monthly presentation | Generated in `outputs/monthly/` |
| Short README | This file |

## Setup

Use Python 3.10 or newer.

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Create the environment file:

```bash
copy .env.example .env
```

Then edit `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

You can leave `GEMINI_API_KEY` empty. The agent will still run using local rules.

## Run The Three Services

### Service 1: CSV Input Interface

This service is for developers or project coordinators to enter raw project details. Every submission is appended to:

- `data/project_csv/all_projects.csv`
- `data/project_csv/weekly/week_<YYYY-MM-DD>.csv`
- `data/project_csv/monthly/month_<YYYY-MM>.csv`

```bash
streamlit run services/input_service.py --server.port 8501
```

Open:

```text
http://localhost:8501
```

### Service 2: Backend Agent

Run against the latest weekly CSV from the input service:

```bash
python app.py --latest-week --output outputs --monthly-deck
```

Run against the latest monthly CSV:

```bash
python app.py --latest-month --output outputs --monthly-deck
```

Run with Gemini LLM risk, sentiment, confidence, and reasoning:

```bash
python app.py --latest-week --output outputs --monthly-deck --use-llm
```

Weekly automation mode:

```bash
python app.py --latest-week --output outputs --monthly-deck --schedule-weekly
```

### Service 3: Project Manager Dashboard

This service lets reviewers upload a CSV/JSON file or use the CSV created by the input service. It displays RAG cards, project detail, local-vs-LLM reasoning, a RAG pie chart, blocker-type bar chart, and CSV export.

```bash
streamlit run services/dashboard_service.py --server.port 8502
```

Open:

```text
http://localhost:8502
```

The Streamlit services can be run directly from the project root. They add the project root to Python path automatically, so `rag_agent` imports work when Streamlit executes files inside the `services/` folder.

## Three Phase Commands

For assignment review, the simplest demo is:

```bash
python phases/phase1_define_framework.py
```

```bash
python phases/phase2_run_weekly_agent.py
```

```bash
python phases/phase3_run_monthly_synthesis.py
```

These commands use hardcoded sample inputs and write into `deliverables/`.

## Simple CLI Run

Generate weekly project health reports:

```bash
python app.py --input data/sample_project_plans --output outputs
```

Generate weekly reports and monthly executive presentation:

```bash
python app.py --input data/sample_project_plans --output outputs --monthly-deck
```

Use Gemini for the reasoning paragraph:

```bash
python app.py --input data/sample_project_plans --output outputs --monthly-deck --use-llm
```

Run on a weekly loop:

```bash
python app.py --input data/sample_project_plans --output outputs --monthly-deck --schedule-weekly
```

## Input

The app accepts a JSON file, CSV file, or folder containing JSON/CSV project plans.

Main CSV columns:

```text
project_id, project_name, manager, reporting_date, week_start, month,
percent_complete, schedule_slippage_days, budget_spent_percent,
expected_budget_spent_percent, milestones_total, milestones_completed,
milestones_late, blockers_open, critical_blockers, blocker_type,
stakeholder_sentiment, risk_description, risks, notes
```

Sample input:

```json
{
  "project_id": "PRJ-002",
  "project_name": "Beta Payments Integration",
  "schedule_slippage_days": 9,
  "budget_spent_percent": 67,
  "expected_budget_spent_percent": 55,
  "milestones_total": 10,
  "milestones_late": 2,
  "blockers_open": 3,
  "critical_blockers": 0,
  "stakeholder_sentiment": "mixed"
}
```

## Output

Weekly outputs:

- `outputs/weekly/<project>.md`: human-readable report.
- `outputs/weekly/<project>.json`: structured result for downstream use.
- `outputs/weekly/portfolio_summary.md`: weekly portfolio view.
- `outputs/weekly/portfolio_summary.json`: structured portfolio result.

Monthly outputs:

- `outputs/monthly/monthly_executive_presentation.md`: editable slide content.
- `outputs/monthly/monthly_executive_presentation.pptx`: PowerPoint deck.

CSV outputs:

- `outputs/weekly/portfolio_assessments.csv`: reviewer-friendly export of final status, local confidence, LLM confidence, LLM risk rating, LLM sentiment, and reasoning.

## Local Mode Vs LLM Mode

This architecture is designed to provide **both** deterministic local rules and LLM insights side-by-side. 

Local mode (Always runs):
- Computes RAG using deterministic rules to guarantee explainability and consistency.
- Computes local confidence based on missing required fields.
- Produces a local plain-English reasoning paragraph.

LLM mode (Enhances local mode when `GEMINI_API_KEY` is provided):
- Leverages Gemini to produce a nuanced, qualitative executive summary.
- Produces separate LLM reasoning and risk ratings.
- Analyzes stakeholder sentiment from free-text contexts.
- Does not overwrite the deterministic RAG status, allowing reviewers to compare the objective baseline against the LLM's analysis.

## Test Data

Ready-to-use CSV test files are included:

- `data/project_csv/all_projects.csv`
- `data/project_csv/weekly/week_2026-07-13.csv`
- `data/project_csv/monthly/month_2026-07.csv`

Suggested test input from the form:

```text
Project ID: PRJ-104
Project Name: Delta Billing Modernization
Manager: Test User
Schedule Slippage Days: 13
Budget Spent %: 71
Expected Budget Spent %: 57
Milestones Total: 11
Milestones Completed: 5
Milestones Late: 3
Open Blockers: 4
Critical Blockers: 1
Blocker Type: Client Decision
Stakeholder Sentiment: escalated
Risk Description: Client approval for billing rules is blocked and may delay the release by two weeks.
Risks: Client approval; Scope lock; Billing rule defects
```

How to check automation:

1. Start the input service and add the test project.
2. Confirm a row appears in `data/project_csv/all_projects.csv`.
3. Confirm the same row appears in the respective `weekly/week_<date>.csv` and `monthly/month_<month>.csv`.
4. Run `python app.py --latest-week --output outputs --monthly-deck`.
5. Check `outputs/weekly/portfolio_assessments.csv` and `outputs/monthly/monthly_executive_presentation.pptx`.
6. Start the dashboard and use `data/project_csv/all_projects.csv` to view charts and project detail.

## Weekly And Monthly Updates For The Same Project

Each project has a stable `project_id`. The same project does not need a separate unique CSV file. Instead, each reporting cycle adds a new row:

- All project rows are stored in `data/project_csv/all_projects.csv`.
- All projects for one week are stored in one weekly CSV, for example `data/project_csv/weekly/week_2026-07-13.csv`.
- All projects for one month are stored in one monthly CSV, for example `data/project_csv/monthly/month_2026-07.csv`.

Example:

```text
PRJ-102 appears in week_2026-07-13.csv
PRJ-102 appears again in week_2026-07-20.csv
PRJ-102 appears again in week_2026-07-27.csv
```

That makes human review easy and keeps history available for trend analysis.

## Design Decisions

- The RAG color is computed by deterministic rules so results are explainable and repeatable.
- Missing data is treated as Amber, not Green, to avoid false confidence.
- Confidence is reported separately from project health.
- Gemini is optional and cannot override the computed RAG status.
- The presentation summarizes portfolio trends instead of only repeating project-by-project status.
