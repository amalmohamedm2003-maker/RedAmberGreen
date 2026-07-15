# Phase 2 Working Explanation

## Requirement From Assignment

Build an AI agent that reads a project plan, determines RAG status, provides plain-English reasoning, and handles incomplete or messy data gracefully.

## Implementation

The backend reads `data/project_csv/weekly/week_2026-07-13.csv`, converts each row into a `ProjectPlan`, calculates local RAG, optionally calls Gemini, and writes weekly outputs.

Local output and LLM output are separate:

- Local RAG: deterministic score from rules.
- Local confidence: based on missing required fields.
- Local reasoning: exactly why the local rule engine selected the status.
- LLM reasoning: Gemini explanation, only when `GEMINI_API_KEY` exists.
- LLM confidence: Gemini's confidence in the narrative assessment.
- LLM risk rating: Gemini rating of risk description.
- LLM sentiment: Gemini sentiment analysis from stakeholder/risk text.

## Example Input

```csv
project_id,project_name,schedule_slippage_days,budget_spent_percent,expected_budget_spent_percent,milestones_total,milestones_late,blockers_open,critical_blockers,stakeholder_sentiment,risk_description
PRJ-102,Beacon Claims Integration,11,68,54,10,3,4,0,mixed,Vendor has not confirmed claims API fix and testing may slip
```

## Example Output

```text
Final RAG: Amber
Local confidence: High
Local rule reasoning: Beacon Claims Integration is assessed as Amber. The main drivers are Schedule: 11 days behind plan.; Budget: Budget burn is 14 percentage points above expected.
LLM confidence: Not run, unless GEMINI_API_KEY is set.
```

## Command

```bash
python phases/phase2_run_weekly_agent.py
```

## Simple UI

```bash
streamlit run services/input_service.py --server.port 8501
```

The input UI saves the row to CSV and immediately shows local RAG reasoning.
