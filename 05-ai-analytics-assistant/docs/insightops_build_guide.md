# InsightOps AI — Agentic Marketing & Product Intelligence Copilot

**Status:** V0.1 deterministic comparison starter; LLM tool-calling agent is planned, not implemented. Independent portfolio, synthetic data only.

## 1. Run the baseline in Windows PowerShell
```powershell
git clone https://github.com/thodoan0208/applied-data-science-projects.git
cd applied-data-science-projects/05-ai-analytics-assistant
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m src.data
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m src.insightops roas_7d --previous 2026-08-01 2026-08-07 --current 2026-08-08 2026-08-14
```
On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python`. The underlying dataset has 244 synthetic day-channel rows, observation cutoff 2026-09-30, mature D7 end 2026-09-23.

**V0.1:** typed metric ID, two equal-length non-overlapping mature windows, approved channel, two read-only queries, delta and SQL evidence. Undefined metrics abstain; changes in percentage metrics are percentage points. 17 local unit tests passed (10 baseline + 7 new on 22 Dec 2026). No LLM, autonomous decisions or hosted deployment.

## 2. Build in seven 90-minute sessions

| Session | Implement | Acceptance check |
|---|---|---|
| 1 | Run existing code; inspect catalog.py, assistant.py, insightops.py | Reproduce 17 tests; explain KPI grain, ROAS, maturity |
| 2 | Extract get_metric and compare_periods tool contracts; add breakdown_by_channel, inspect_quality | Independent Python reconciliation; approved metric/channel only; undefined handled |
| 3 | Add typed planner (question -> action, metric_id, windows, channel) with deterministic fallback | Reject unknown fields, unsupported tools, ambiguous dates and writes; cap tool calls |
| 4 | Add LLM adapter using structured tool calling; only pass validated arguments; keep API keys in environment | No arbitrary SQL or executable text; no raw private data; offline fallback; tool-call budget |
| 5 | Streamlit UI: question, explicit time/channel filters, KPI, evidence, tool trace and draft report | Three workflows: period ROAS comparison, D7 retention trend, quality exception |
| 6 | Evaluate on separate 30-prompt held-out set; measure exact intent/filter routing, coverage, abstention, latency and cost | Report all failures; independently verify calculations; distinguish synthetic metrics from business results |
| 7 | GitHub release, README diagram, 2-minute demo, portfolio, LinkedIn Featured and CV | Reproducible commands, actual test count, limitations, no unsupported employment/production claims |

## 3. Architecture
```mermaid
flowchart LR
 Q[Question and filters] --> P[Typed planner]
 P --> V[Allowlist and validation]
 V --> T[Bounded read-only tools]
 T --> M[Metric catalog and SQLite]
 M --> E[Evidence and verification]
 E --> H[Human-reviewed report]
 V --> A[Abstention or clarify]
```

Keep API keys out of commits, use trusted tool schemas, reject out-of-scope tasks, and never allow the LLM to generate executable SQL. No ad-budget writes or external sends. If tool calling fails, return an explicit error/abstention. A deterministic workflow is not proof of agentic LLM ability. Do not use private employer records.

## 4. Suggested file layout
- src/insightops.py — V0.1 period comparison (implemented)
- tests/test_insightops.py — V0.1 tests (implemented)
- src/tools.py — typed tool contracts (planned)
- src/planner.py — structured LLM adapter and fallback (planned)
- app.py — Streamlit interface (planned)
- reports/agent_eval.csv — held-out benchmark (planned)

## 5. CV and interview
Current factual line: **InsightOps AI (in development) — implemented a deterministic read-only KPI comparison workflow with audited SQL evidence and seven new automated tests on synthetic cohorts.**
After LLM integration and actual testing, replace with measured results only. Explain why retrieval and KPI correctness are distinct from routing accuracy. Discuss data maturity, denominator and attribution, security boundary, and failure handling.
