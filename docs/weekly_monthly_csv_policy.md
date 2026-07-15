# Weekly And Monthly CSV Policy

## Does Each Project Have A Unique CSV?

No. The intended human-review structure is:

- One master CSV for all project rows: `data/project_csv/all_projects.csv`
- One CSV per reporting week: `data/project_csv/weekly/week_<YYYY-MM-DD>.csv`
- One CSV per reporting month: `data/project_csv/monthly/month_<YYYY-MM>.csv`

Multiple projects for the same week go into the same weekly CSV. Multiple projects for the same month go into the same monthly CSV.

## How Is The Same Project Updated?

The same project keeps the same `project_id`, but each reporting cycle gets a new row.

Example:

```text
PRJ-102 in week_2026-07-13.csv
PRJ-102 in week_2026-07-20.csv
PRJ-102 in week_2026-07-27.csv
```

This gives a time series for trends while preserving human-readable weekly files.

## Why This Structure?

- Project managers can review one weekly file for all active projects.
- Monthly synthesis can read one monthly file and summarize trends.
- The same project can be tracked over time by filtering `project_id`.
- CSV export remains simple for Excel, Google Sheets, Power BI, or later database ingestion.
