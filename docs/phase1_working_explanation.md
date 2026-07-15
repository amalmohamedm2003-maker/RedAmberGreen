# Phase 1 Working Explanation

## Requirement From Assignment

Define how the RAG status is determined before coding. The methodology must consider schedule slippage, budget burn, milestone health, blockers, stakeholder sentiment, and any other relevant indicators.

## Implementation

The methodology is written in `docs/rag_methodology.md` and copied into `deliverables/phase1_methodology/one_page_rag_methodology.md` by the Phase 1 runner.

Each signal is mapped to Green, Amber, or Red:

- Schedule: number of days late.
- Budget: budget spent percentage compared with expected budget spent percentage.
- Milestones: percentage of late milestones.
- Blockers: open blockers and critical blockers.
- Stakeholder sentiment: positive, mixed, neutral, concerned, negative, or escalated.

Missing required fields are treated as Amber and reduce local confidence.

## Example Scenario

Input:

```text
Schedule slippage: 11 days
Budget spent: 68%
Expected budget spent: 54%
Milestones late: 3 of 10
Open blockers: 4
Critical blockers: 0
Stakeholder sentiment: mixed
```

Output:

```text
Schedule: Amber
Budget: Amber
Milestones: Amber
Blockers: Amber
Stakeholder sentiment: Amber
Overall: Amber
```

## Command

```bash
python phases/phase1_define_framework.py
```
