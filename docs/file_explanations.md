# File And Directory Explanation

## Root Files

| Path | Purpose |
| --- | --- |
| `app.py` | Main backend CLI entrypoint. It calls the agent runner in `rag_agent/cli.py`. |
| `requirements.txt` | Python dependencies for backend, Gemini, PowerPoint generation, Streamlit UI, Pandas, and Plotly. |
| `.env.example` | Safe template for `GEMINI_API_KEY` and `GEMINI_MODEL`. The real `.env` is ignored by git. |
| `.gitignore` | Prevents committing `.env`, virtual environments, cache files, and test caches. |

## Agent Package

| Path | Purpose |
| --- | --- |
| `rag_agent/models.py` | Shared dataclasses for project input, signal scores, and assessment output. |
| `rag_agent/scoring.py` | Local deterministic RAG rules for schedule, budget, milestones, blockers, and stakeholder sentiment. |
| `rag_agent/llm.py` | Optional Gemini integration for separate LLM reasoning, confidence, risk rating, and sentiment analysis. |
| `rag_agent/io.py` | Loads JSON/CSV inputs and serializes assessment output. |
| `rag_agent/csv_store.py` | Appends project rows into master, weekly, and monthly CSV files. |
| `rag_agent/reporting.py` | Writes weekly Markdown, JSON, portfolio summary, and CSV exports. |
| `rag_agent/deck.py` | Generates monthly executive presentation content and `.pptx` file. |
| `rag_agent/cli.py` | Backend orchestration: load plans, run local/LLM analysis, write outputs, generate deck. |

## Services

| Path | Purpose |
| --- | --- |
| `services/input_service.py` | Streamlit developer input form. Saves one row to master, weekly, and monthly CSVs and shows immediate local RAG output. |
| `services/dashboard_service.py` | Streamlit project-manager dashboard. Uploads or selects CSV, runs analysis, shows charts, reasoning, and CSV export. |

## Phase Runners

| Path | Purpose |
| --- | --- |
| `phases/phase1_define_framework.py` | Hardcoded Phase 1 command. Copies and prints the one-page RAG methodology. |
| `phases/phase2_run_weekly_agent.py` | Hardcoded Phase 2 command. Runs weekly agent against sample weekly CSV and prints local/LLM reasoning. |
| `phases/phase3_run_monthly_synthesis.py` | Hardcoded Phase 3 command. Runs monthly synthesis and creates the executive deck. |

## Data

| Path | Purpose |
| --- | --- |
| `data/sample_project_plans/` | Original JSON sample project plans. |
| `data/project_csv/all_projects.csv` | Master human-reviewable CSV containing all entered project rows. |
| `data/project_csv/weekly/week_2026-07-13.csv` | Sample weekly CSV for Phase 2. Multiple projects for the same week live in this same file. |
| `data/project_csv/monthly/month_2026-07.csv` | Sample monthly CSV for Phase 3. Multiple projects for the same month live in this same file. |

## Outputs

| Path | Purpose |
| --- | --- |
| `outputs/weekly/` | Generated project-level weekly JSON/Markdown outputs plus portfolio CSV. |
| `outputs/monthly/` | Generated monthly executive presentation in Markdown and PowerPoint. |
| `deliverables/` | Submission-ready folder created by phase commands and populated with documentation and outputs. |
