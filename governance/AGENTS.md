# Constitutional Agent Contract (`AGENTS.md`) — Human-in-the-Loop Production Governance

> **Based on Chapters 4 and 10 of *La IA Construye, el Humano Decide* (AI Builds, The Human Decides) by Mario A. Torres Cruz.**
> Place this contract at the root of your repository (`AGENTS.md` or `CLAUDE.md`) to govern coding agents (Claude Code, Gemini / Antigravity, Cursor, Copilot).

## 1. Separation of Powers (Non-Negotiable)

> **AI builds, tests, and diagnoses; humans govern and decide.**

- **No Autonomous Risk Activation:** No AI agent may flip runtime environment flags from observation/shadow mode (`MODEL_MODE=shadow`) to autonomous production execution (`MODEL_MODE=learned`), nor alter exposure sizing policies (`STAKE_MODE=kelly|half_kelly`) without explicit human sign-off and a logged rollback command.
- **Zero Silent Feature Fabrication:** If a field, column, or API endpoint is missing or returns `NULL`, agents are strictly prohibited from substituting plausible hardcoded fallback constants so a script compiles. Fail loudly and report the missing data.
- **Admin Surface Protection:** Any command that spawns processes, writes to disk, or consumes paid API quota must pass strict owner authentication (`isOwner()`).

## 2. Forensic Standard for Statistical Evaluations & Backtests

Every evaluation or backtest report must include:
1. Sample size (`N` total decisions and `M` independent `event_id` clusters).
2. Exact time window and operational regime (`model_mode` / `stake_mode`).
3. **95% Confidence Interval via event-cluster block bootstrap** (never assuming i.i.d. rows within the same event).
4. **Shannon Information Gain** (`Delta Log-Loss`) and **Brier Skill Score** against the margin-free market probability (`p_devig`).
5. **Counterfactual Control Group:** Never promote a rule or model using only approved rows; always evaluate against rejected candidates (`rejected_candidates`) and out-of-sample walk-forward splits.

## 3. Live Database & Runtime Hygiene

- **Read-Only Audits (`mode=ro`):** Offline analytics and audit scripts against live SQLite databases must connect via read-only URI (`file:database.db?mode=ro`, `timeout=5`) so they never block the live collector.
- **No Interactive Full-Table Scans:** Query indexed summary tables rather than scanning multi-gigabyte raw tick history interactively.
- **Timeouts & Watchdogs:** Every network fetch inside a daemon loop requires an explicit timeout and an upper-bound stuck-task watchdog.
