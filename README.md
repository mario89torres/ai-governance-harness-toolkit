# AI Governance Harness Toolkit

**Deterministic Guardrails, Multi-Agent Constitutional Contracts & Out-of-Sample Calibration Auditors for Production AI Systems**

[![CI](https://img.shields.io/badge/Tests-Python%20%2B%20Node.js-4F46E5?style=flat-square)](#running-the-test-suite)
[![Zero Dependencies](https://img.shields.io/badge/Python%20Core-Zero%20External%20Deps-0EA5E9?style=flat-square)](#quantitative-evaluation-suite)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](./LICENSE)

> **Core Governance Rule:** *AI builds, tests, and diagnoses; humans govern and decide.*

Companion open-source engineering toolkit to ***La IA Construye, el Humano Decide*** (*AI Builds, The Human Decides*, Vol. I — Amazon KDP, 2026) by **Mario Alberto Torres Cruz**.

---

## Why This Toolkit Exists

Coding agents and ML models fail in production in two predictable ways:
1. **Silent operational drift or unauthorized risk changes:** An autonomous coding agent modifies a production configuration flag (e.g., enabling unverified autonomous execution or aggressive Kelly sizing) or inserts silent fallback constants so a failing pipeline compiles.
2. **Illusory backtest gains:** Evaluating models only on approved rows (selection bias), ignoring correlated cluster outcomes (same underlying event), or missing local segment degradation hidden behind a healthy global average.

This repository provides a **lightweight, zero-bloat governance harness** combining deterministic tool-use hooks (Node.js) with zero-dependency statistical auditing tools (Python 3 stdlib).

```mermaid
flowchart LR
    A["Coding Agent - Claude, Gemini, Cursor"] --> H1["PreToolUse Hook - guard-env-modes.js"]
    H1 -->|"Blocks forbidden risk flags - Exit 2"| A
    H1 -->|"Allowed edit"| C["Source Code & Config"]
    C --> H2["PostToolUse Hook - tsc-on-edit.js"]
    H2 -->|"Compiler errors fed back"| A
    C --> E["Out-of-Sample Auditors - Python Stdlib"]
    E --> M1["Shannon Log-Loss + Block Bootstrap"]
    E --> M2["Concurrent Exposure Ruin Simulator"]
    E --> M3["Multi-Segment CUSUM Drift Radar"]
```

---

## Repository Structure

```text
ai-governance-harness-toolkit/
├── governance/
│   ├── AGENTS.md                        # English constitutional contract for coding agents
│   ├── AGENTS.es.md                     # Spanish constitutional contract (book edition)
│   └── hooks/
│       ├── guard-env-modes.js           # Deterministic PreToolUse safety gate (blocks risky .env flags)
│       ├── tsc-on-edit.js               # Deterministic PostToolUse TypeScript build-feedback hook
│       └── settings.example.json        # Ready-to-use hook + read-only MCP wiring template
├── quant_eval/
│   ├── shannon_devig_eval.py            # Margin-free probability extraction, Delta Log-Loss, BSS & block bootstrap
│   ├── concurrency_ruin_sim.py          # 1,000-universe Monte Carlo simulator for concurrent exposure risk
│   ├── cusum_drift_radar.py             # Event-grouped multi-segment sequential CUSUM drift detector
│   └── data/
│       └── synthetic_lab_dataset.csv    # 1,000-row fully synthetic evaluation dataset (zero real/PII data)
├── tests/
│   ├── test_quant_eval.py               # Automated Python unit tests (unittest / pytest)
│   └── guard-env-modes.test.js          # Automated Node.js tests verifying hook blocking & allow paths
└── .github/workflows/ci.yml             # Cross-runtime CI (Python + Node.js)
```

---

## Quickstart

### 1. Quantitative Evaluation Suite (Python 3 — Zero External Dependencies)

```bash
# 1. Shannon information gain (Delta Log-Loss), Brier Skill Score & 95% event-cluster block bootstrap CI
python quant_eval/shannon_devig_eval.py quant_eval/data/synthetic_lab_dataset.csv

# 2. Monte Carlo ruin risk under high concurrent open positions (1,000 simulated universes)
python quant_eval/concurrency_ruin_sim.py

# 3. Sequential multi-segment CUSUM drift radar (grouped by event_id)
python quant_eval/cusum_drift_radar.py quant_eval/data/synthetic_lab_dataset.csv
```

### 2. Deterministic Agent Guardrail Hooks (Node.js 20+)

Copy `governance/AGENTS.md` to your repository root and wire `governance/hooks/settings.example.json` into your agent harness (`.claude/settings.json` or equivalent):

- **`guard-env-modes.js` (`PreToolUse`):** Intercepts `Edit`, `Write`, `Bash`, and `PowerShell` tool calls targeting `.env*` (ignoring `.env.example` documentation) and blocks forbidden autonomous production switches (`MODEL_MODE=learned`, `STAKE_MODE=kelly|half_kelly`) with exit code `2`.
- **`tsc-on-edit.js` (`PostToolUse`):** Automatically runs the local TypeScript compiler whenever `src/**/*.ts` is edited and feeds any compilation errors straight back into the agent loop.

---

## Running the Test Suite

```bash
# Run Python unit tests
python -m unittest discover -s tests -p "test_*.py" -v

# Run Node.js hook safety tests
node --test tests/guard-env-modes.test.js
```

---

## Author & Related Works

**Mario Alberto Torres Cruz** — AI Systems Engineer & AI Agent Orchestrator
[LinkedIn](https://linkedin.com/in/mario-torres-toiram) · [GitHub](https://github.com/mario89torres)

- [**_La IA Construye, el Humano Decide_**](https://www.amazon.com.mx/dp/B0HDY9NYZ5) *(Vol. I, Amazon KDP — 2026)*
- [**_El Partido que No Ves_**](https://www.amazon.com.mx/dp/B0HLJZFYX1) *(Vol. II, Amazon KDP — 2026)*

Licensed under the [MIT License](./LICENSE).
