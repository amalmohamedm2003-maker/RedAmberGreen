from __future__ import annotations

import os
import json

from rag_agent.models import ProjectPlan, SignalScore


class GeminiReasoner:
    def __init__(self) -> None:
        _load_dotenv_if_available()
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()
        self._enabled = bool(self.api_key)
        self.model = None
        self.json_model = None

        if self._enabled:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            self.json_model = genai.GenerativeModel(
                self.model_name,
                generation_config={"response_mime_type": "application/json"}
            )

    @property
    def enabled(self) -> bool:
        return self._enabled

    def explain(
        self,
        plan: ProjectPlan,
        overall_status: str,
        signals: list[SignalScore],
        missing_fields: list[str],
    ) -> str | None:
        if not self.enabled or not self.model:
            return None

        try:
            response = _generate_with_retry(self.model, _prompt(plan, overall_status, signals, missing_fields))
            text = getattr(response, "text", None)
            return text.strip() if text else None
        except Exception as exc:
            return f"LLM reasoning unavailable, using rule-based evidence. Error: {exc}"

    def analyze_project(
        self,
        plan: ProjectPlan,
        overall_status: str,
        signals: list[SignalScore],
        missing_fields: list[str],
    ) -> dict[str, str]:
        if not self.enabled or not self.json_model:
            return {
                "llm_confidence": "Not run",
                "risk_rating": "Not run",
                "sentiment": "Not run",
                "analysis": "Set GEMINI_API_KEY in .env and run with --use-llm to enable LLM analysis.",
            }

        try:
            response = _generate_with_retry(self.json_model, _analysis_prompt(plan, overall_status, signals, missing_fields))
            text = getattr(response, "text", "") or ""
            parsed = json.loads(text.strip())
            return {
                "llm_confidence": str(parsed.get("llm_confidence", "Medium")),
                "risk_rating": str(parsed.get("risk_rating", "Medium")),
                "sentiment": str(parsed.get("sentiment", "Mixed")),
                "analysis": str(parsed.get("analysis", "")),
            }
        except Exception as exc:
            return {
                "llm_confidence": "Unavailable",
                "risk_rating": "Unavailable",
                "sentiment": "Unavailable",
                "analysis": f"LLM analysis failed: {exc}",
            }

import time

def _generate_with_retry(model, prompt: str):
    for attempt in range(3):
        try:
            return model.generate_content(prompt)
        except Exception as exc:
            if ("429" in str(exc) or "Quota" in str(exc)) and attempt < 2:
                print(f"Rate limit hit (429). Sleeping for 45 seconds before retry {attempt + 1}/3...")
                time.sleep(45)
                continue
            raise exc


def _prompt(
    plan: ProjectPlan,
    overall_status: str,
    signals: list[SignalScore],
    missing_fields: list[str],
) -> str:
    signal_lines = "\n".join(
        f"- {signal.name}: {signal.status}; {signal.evidence}" for signal in signals
    )
    missing = ", ".join(missing_fields) if missing_fields else "None"
    risks = ", ".join(plan.risks) if plan.risks else "None provided"
    return f"""
You are a professional services project health reporting assistant.
Write a concise plain-English explanation for a weekly project health report.
Do not change the RAG status. Explain the evidence and mention missing data carefully.

Project: {plan.project_name}
Manager: {plan.manager}
Overall RAG: {overall_status}
Signals:
{signal_lines}
Risks: {risks}
Notes: {plan.notes}
Missing fields: {missing}

Return 1 short paragraph only.
""".strip()


def _analysis_prompt(
    plan: ProjectPlan,
    overall_status: str,
    signals: list[SignalScore],
    missing_fields: list[str],
) -> str:
    signal_lines = "\n".join(
        f"- {signal.name}: {signal.status}; {signal.evidence}" for signal in signals
    )
    return f"""
Analyze this project for executive reporting. Keep the deterministic RAG as reference only.

Project: {plan.project_name}
Overall local RAG: {overall_status}
Risk description: {plan.risk_description}
Stakeholder sentiment field: {plan.stakeholder_sentiment}
Risks: {', '.join(plan.risks) if plan.risks else 'None'}
Notes: {plan.notes}
Signals:
{signal_lines}
Missing fields: {', '.join(missing_fields) if missing_fields else 'None'}

Return valid JSON only with keys:
"llm_confidence": "High, Medium, or Low"
"risk_rating": "Low, Medium, High, or Critical"
"sentiment": "Positive, Neutral, Mixed, Negative, or Escalated"
"analysis": "one concise paragraph explaining risk and sentiment."
""".strip()


def _load_dotenv_if_available() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()
