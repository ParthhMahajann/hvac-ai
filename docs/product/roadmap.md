# Ordered rebuild plan and continuation

| Priority | Files / scope | Acceptance and measurable result | Estimate |
|---|---|---|---|
| P0 | main.py, agents.py, tests/test_rebuild.py | No model-written commitments; inference outside write transaction; inquiry opt-out suppresses queued work | 3h |
| P0 | crm.py and critical regressions | Every imported parent/staff belongs to correct household/branch; future/invalid state cannot stage | 3h |
| P0 | reports.py, main.py | One report formula and eligibility age boundary; legacy API reconciles; formula-safe CSV | 2h |
| P1 | crm_mapping.py, crm.py, crm UI | Paste/upload CSV, map headers, all CSV conversion errors, exact staged confirmation, replay idempotent | 5h |
| P1 | recovery evidence API and recovery.js/style.css | Owner sees one decision per opportunity, exclusions, actual net collections, filtered evidence download and working drilldown | 4h |
| P1 | model config and evaluation harness | One named local adapter and honest unavailable status; held-out safety/quality/timing evidence | 2h |
| P1 | tests/browser_rebuild.py and existing browser harnesses | Changed buttons, 1366×768, keyboard, branch/role, persistence and browser errors checked | 3h |
| P2 | Authorized production integration | Account-scoped OAuth, provider replay, monitored worker, approved contracts and independent security review | Unknown |

Hours are planning estimates, not time logs or promises. Keep working architecture and no new dependencies. Use documented file checkpoints because no Git repository exists. Production migration is separately scoped in production-plan.md. Deferred research: representative customer interviews, vendor trial verification, systematic marketplace/ad-library sampling and contract validation. These cannot be fabricated from landing pages.
