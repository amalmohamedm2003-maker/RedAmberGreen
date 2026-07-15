# Hardcoded Phase Commands

Run these from the project root.

```bash
python phases/phase1_define_framework.py
```

```bash
python phases/phase2_run_weekly_agent.py
```

```bash
python phases/phase3_run_monthly_synthesis.py
```

Phase 2 and Phase 3 automatically use Gemini when `GEMINI_API_KEY` is present in the terminal environment. Without the key, they run in local deterministic mode.
