# One-Page RAG Methodology

## Objective

The Project Health Reporting Agent assigns a Red, Amber, or Green status using observable delivery signals from a project plan. The method is designed to be explainable, conservative with incomplete data, and consistent across weekly reporting cycles.

## Input Signals

| Signal | Green | Amber | Red | Weight |
| --- | --- | --- | --- | --- |
| Schedule slippage | 0-5 days late | 6-14 days late | More than 14 days late | 25% |
| Budget burn | Up to 5 percentage points above expected | 6-15 points above expected | More than 15 points above expected | 20% |
| Milestone health | 0-10% milestones late | 11-30% milestones late | More than 30% milestones late | 20% |
| Blockers | 0-1 open blockers and no critical blockers | 2-4 open blockers and no critical blockers | 5+ open blockers or any critical blocker | 20% |
| Stakeholder sentiment | Positive or satisfied | Mixed, neutral, watch, or concerned | Negative, poor, escalated, or unhappy | 15% |

## Status Mapping

Each signal receives a score: Green = 1, Amber = 2, Red = 3. The weighted score is calculated from the signal weights above.

- Overall Green: weighted score below 1.65, no Red signal, and fewer than two Amber signals.
- Overall Amber: weighted score from 1.65 to 2.44, one Red signal, or two or more Amber signals.
- Overall Red: weighted score 2.45 or above, or two or more Red signals.

This override logic prevents a single averaged score from hiding severe delivery problems.

## Missing Data Assumptions

Missing or messy values are treated as Amber for that signal because the project may be healthy, but the evidence is insufficient. Confidence is reported separately:

- High confidence: no required fields missing.
- Medium confidence: one to three required fields missing.
- Low confidence: four or more required fields missing.

The agent does not invent missing data. It explains what was missing and recommends improving the project plan data quality.

## Output

For every project, the agent produces:

- Overall RAG status.
- Confidence level.
- Signal-by-signal evidence.
- Plain-English reasoning.
- Recommended executive actions.
