from __future__ import annotations

import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from rag_agent.deck import create_monthly_deck
from rag_agent.io import assessment_to_dict, load_project_plans
from rag_agent.llm import GeminiReasoner
from rag_agent.reporting import write_weekly_outputs
from rag_agent.scoring import assess_project


st.set_page_config(page_title="Project Health Dashboard", layout="wide")
st.title("Project Health Reporting Dashboard")
st.caption("Project-manager-facing service: upload plans, generate RAG status, compare local and LLM outputs, and review portfolio trends.")

source = st.radio("Input source", ["Latest CSV from input service", "Upload CSV/JSON"], horizontal=True)
use_llm = st.toggle("Use Gemini LLM analysis", value=False)
make_deck = st.toggle("Generate monthly presentation files", value=True)

input_path: Path | None = None
if source == "Latest CSV from input service":
    default = Path("data/project_csv/all_projects.csv")
    input_path = Path(st.text_input("CSV path", str(default)))
else:
    uploaded = st.file_uploader("Upload project plan CSV or JSON", type=["csv", "json"])
    if uploaded:
        suffix = Path(uploaded.name).suffix
        temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        temp.write(uploaded.getvalue())
        temp.close()
        input_path = Path(temp.name)

if st.button("Run Project Health Agent", type="primary", disabled=input_path is None):
    if input_path is None or not input_path.exists():
        st.error("Input file not found. Add rows with the input service or upload a file.")
        st.stop()

    plans = load_project_plans(input_path)
    reasoner = GeminiReasoner() if use_llm else None
    assessments = []
    for plan in plans:
        local = assess_project(plan)
        llm_reasoning = None
        llm_analysis = None
        if reasoner and reasoner.enabled:
            llm_reasoning = reasoner.explain(plan, local.overall_status, local.signals, local.missing_fields)
            llm_analysis = reasoner.analyze_project(plan, local.overall_status, local.signals, local.missing_fields)
        assessment = assess_project(plan, llm_reasoning=llm_reasoning)
        if llm_analysis:
            assessment.llm_confidence = llm_analysis["llm_confidence"]
            assessment.llm_risk_rating = llm_analysis["risk_rating"]
            assessment.llm_sentiment = llm_analysis["sentiment"]
            assessment.llm_analysis = llm_analysis["analysis"]
        assessments.append(assessment)

    write_weekly_outputs(assessments, Path("outputs/weekly"))
    if make_deck:
        create_monthly_deck(assessments, Path("outputs/monthly"))

    rows = [assessment_to_dict(item) for item in assessments]
    df = pd.DataFrame(rows)
    plan_df = pd.DataFrame([plan.__dict__ for plan in plans])
    if "blocker_type" not in plan_df.columns:
        plan_df["blocker_type"] = "Unknown"

    st.success(f"Analyzed {len(assessments)} projects.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Green", int((df["overall_status"] == "Green").sum()))
    col2.metric("Amber", int((df["overall_status"] == "Amber").sum()))
    col3.metric("Red", int((df["overall_status"] == "Red").sum()))

    chart_col1, chart_col2 = st.columns(2)
    rag_counts = df["overall_status"].value_counts().reset_index()
    rag_counts.columns = ["RAG", "Count"]
    chart_col1.plotly_chart(
        px.pie(rag_counts, names="RAG", values="Count", title="Portfolio RAG Distribution"),
        use_container_width=True,
    )

    blocker_counts = plan_df["blocker_type"].fillna("Unknown").replace("", "Unknown").value_counts().reset_index()
    blocker_counts.columns = ["Blocker Type", "Count"]
    chart_col2.plotly_chart(
        px.bar(blocker_counts, x="Blocker Type", y="Count", title="Blocker Type Frequency"),
        use_container_width=True,
    )

    st.subheader("Project Results")
    st.dataframe(
        df[
            [
                "project_id",
                "project_name",
                "overall_status",
                "local_confidence",
                "llm_confidence",
                "llm_risk_rating",
                "llm_sentiment",
                "weighted_score",
                "missing_fields",
            ]
        ],
        use_container_width=True,
    )

    selected = st.selectbox("Open project detail", df["project_name"].tolist())
    detail = df[df["project_name"] == selected].iloc[0].to_dict()
    st.markdown(f"### {selected}")
    st.write("Local reasoning")
    st.info(detail["local_reasoning"])
    st.write("LLM reasoning")
    st.warning(detail["llm_reasoning"] or "Not run. Enable Gemini and confirm GEMINI_API_KEY exists in .env.")
    st.write("LLM risk and sentiment")
    st.success(detail["llm_analysis"] or "Not run.")

    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button("Export Assessment CSV", csv_bytes, "project_health_assessments.csv", "text/csv")
