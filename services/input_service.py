from __future__ import annotations

from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from rag_agent.csv_store import CSV_COLUMNS, append_project_row
from rag_agent.models import ProjectPlan
from rag_agent.scoring import assess_project


st.set_page_config(page_title="Project Health Data Input", layout="wide")
st.title("Project Health Data Input")
st.caption("Developer-facing service: enter project health factors and append them to master, weekly, and monthly CSV files.")

with st.form("project_input"):
    col1, col2, col3 = st.columns(3)
    project_id = col1.text_input("Project ID", "PRJ-005")
    project_name = col2.text_input("Project Name", "Omega Mobile Rollout")
    manager = col3.text_input("Project Manager", "Test Manager")

    col1, col2, col3 = st.columns(3)
    reporting_date = col1.date_input("Reporting Date", value=date.today())
    week_start = col2.date_input("Week Start", value=date.today())
    month = col3.text_input("Month", value=date.today().strftime("%Y-%m"))

    col1, col2, col3, col4 = st.columns(4)
    percent_complete = col1.number_input("Percent Complete", 0, 100, 45)
    schedule_slippage_days = col2.number_input("Schedule Slippage Days", 0, 365, 7)
    budget_spent_percent = col3.number_input("Budget Spent %", 0, 300, 62)
    expected_budget_spent_percent = col4.number_input("Expected Budget Spent %", 0, 300, 55)

    col1, col2, col3 = st.columns(3)
    milestones_total = col1.number_input("Milestones Total", 0, 500, 10)
    milestones_completed = col2.number_input("Milestones Completed", 0, 500, 5)
    milestones_late = col3.number_input("Milestones Late", 0, 500, 2)

    col1, col2, col3 = st.columns(3)
    blockers_open = col1.number_input("Open Blockers", 0, 500, 3)
    critical_blockers = col2.number_input("Critical Blockers", 0, 500, 0)
    blocker_type = col3.selectbox(
        "Primary Blocker Type",
        ["None", "Dependency", "Vendor", "Technical", "Resource", "Scope", "Data", "Client Decision"],
    )

    stakeholder_sentiment = st.selectbox(
        "Stakeholder Sentiment",
        ["positive", "mixed", "neutral", "concerned", "negative", "escalated"],
    )
    risk_description = st.text_area("Risk Description For LLM Rating", "Vendor API delay may push integration testing into next week.")
    risks = st.text_area("Risks (; separated)", "Vendor API delay; Test environment capacity")
    notes = st.text_area("Notes", "Awaiting vendor confirmation and recovery plan.")
    submitted = st.form_submit_button("Add Project Row To CSV")

if submitted:
    row = {
        "project_id": project_id,
        "project_name": project_name,
        "manager": manager,
        "reporting_date": reporting_date.isoformat(),
        "week_start": week_start.isoformat(),
        "month": month,
        "percent_complete": percent_complete,
        "schedule_slippage_days": schedule_slippage_days,
        "budget_spent_percent": budget_spent_percent,
        "expected_budget_spent_percent": expected_budget_spent_percent,
        "milestones_total": milestones_total,
        "milestones_completed": milestones_completed,
        "milestones_late": milestones_late,
        "blockers_open": blockers_open,
        "critical_blockers": critical_blockers,
        "blocker_type": blocker_type,
        "stakeholder_sentiment": stakeholder_sentiment,
        "risk_description": risk_description,
        "risks": risks,
        "notes": notes,
    }
    paths = append_project_row(
        row,
        Path("data/project_csv"),
    )
    assessment = assess_project(ProjectPlan.from_dict(row))
    st.success("Project row added.")
    st.write(paths)
    st.subheader("Immediate Local RAG Output")
    st.metric("RAG Status", assessment.overall_status)
    st.write(f"Local confidence: {assessment.local_confidence}")
    st.info(assessment.local_reasoning)
    st.dataframe(
        [
            {"Signal": signal.name, "RAG": signal.status, "Evidence": signal.evidence}
            for signal in assessment.signals
        ],
        use_container_width=True,
    )

st.subheader("CSV Columns")
st.code(", ".join(CSV_COLUMNS))
