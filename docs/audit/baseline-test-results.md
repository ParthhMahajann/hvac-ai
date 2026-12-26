# Baseline commands and outcomes — 2026-12-22

| Command | Actual result |
|---|---|
| `python -m pytest -q` | 61 passed, 112.05 seconds |
| `node --check web/app.js` | Exit 0 |
| `python -m pip check` | Reported 17 shared-environment conflicts and invalid ~andas distribution warning; no repair performed |
| `python tests/browser_flagship.py --crm --retry` | Exit 0, real Chrome at 1366×768, fallback classification, simulator failure/retry, paid outcome and refund |
| `python -m pytest tests/test_rebuild.py -q` | 7 failed, 10.08 seconds; independently added negative cases before implementation |

Browser evidence: `data/flagship-acceptance-77l9yzkd/evidence.json`; log: `data/competitive-rebuild/baseline-browser.log`. Negative-case trace: `data/competitive-rebuild/baseline-negative.log`. All harnesses set disposable HVAC_DB before application import. Preserved main DB hash in `data/competitive-rebuild/main-db-before.json`. Baseline is not new live-model evidence; earlier live-model reports are historical.
