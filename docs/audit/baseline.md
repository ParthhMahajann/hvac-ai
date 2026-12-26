# Independent baseline — 2026-12-22

Buyer verdict: I would not purchase this as an autonomous CRM replacement or authorize a real campaign today. I would consider a masked-data audit and a narrowly supervised pilot after permissions, CRM access, operator ownership and economics are agreed. Existing CRM follow-up and managed recovery competitors already address the headline problem. No contractor interview, purchase intent or paid result has been established.

The local application is substantial: Flask/Werkzeug routes, SQLite WAL transactions, deterministic seed, staged nine-entity imports, typed recovery proposals, human approvals, simulated retries, appointment lifecycle and ledger reporting. It is not merely a screenshot. Fresh Chrome completed the existing CRM flagship; 61 existing tests passed. Seven new negative tests failed, so earlier passing counts are insufficient evidence for a release.

| Criterion | Weight | Baseline /10 | Evidence and confidence |
|---|---:|---:|---|
| Competitive relevance | 15% | 5 | Native and managed overlap; no paid validation. Medium |
| Outcome/ROI | 20% | 5 | Net ledger and comparison exist; duplicate reporting definitions and no real outcomes. High for code, low for demand |
| Workflow reliability | 15% | 6 | Existing flagship/retry pass; newly reproduced suppression/import failures. High |
| Integrations/onboarding | 15% | 3 | Fictional import only, raw JSON/exact CSV headers, no CRM auth. High |
| UX | 10% | 6 | Working desktop workflows; buried evidence, technical onboarding, broad operations-first screen. Medium |
| Security/compliance readiness | 10% | 4 | Local session/branch controls; relational import holes and ungrounded intake text. Not production identity. High |
| Economics | 10% | 5 | Price assumption plausible to test; operator time/CRM fees/CAC unvalidated. Low |
| Tests/operability | 5% | 7 | Real browser + 61 pass; shared dependency conflicts, no independent operator. High |

Weighted baseline **4.95/10, report as approximately 5/10**. This is an evidence-backed reviewer judgment, not a statistically precise measure or buyer rating. Production readiness remains blocked separately.

## Code and data map

`app/main.py`: session/role/branch policy (19–54), unsafe legacy intake proposal (75–92), eligibility/send/reservation (93–173), dashboard/list/export/customer/quote (174–246), typed action dispatcher (247–503), slots/pilot/import/legacy scorecard (504–574). `app/crm.py`: source IDs/digest (28–44), transactional records (45–163), preview/commit (165 onward). `app/agents.py`: grounded read context, bounded Ollama classification, strict action/evidence validation and stale-context check. `app/outreach.py`: scoped permissions, advisor quota, persisted exact approved delivery, 3-attempt simulator. `app/reports.py`: current-state recovery and dated ledger cohort reporting. `app/db.py`: 19 core entities and connection transaction helpers; `app/migrate.py`: additive verification/acceptance/outreach tables. `app/seed.py`: fixed 2027 clock and linked fictional portfolio. `app/media.py`, `app/voice.py`: fixed OCR fixture, bounded WAV and CPU speech fallback. `web/app.js`/`media.js`/`style.css`: locally served screens, no build pipeline. Test modules cover finance, reporting, CRM, agents, media, outreach, seed and workflows; browser harnesses cover mixed UI/API journeys. No Git history, lockfile, CI workflow or deployment found.

AI calls: recovery `_generate` hardcodes qwen2.5:1.5b/loopback and executes outside write transaction. Legacy intake `proposal` invokes a different loosely validated path inside `BEGIN IMMEDIATE`; its returned text can assert unsupported commitments. Both report mode. There are no actual hosted-provider integrations; all delivery/payment effects are local records. Model evidence IDs validate ownership, not semantic entailment. Local template drafts are not model-written customer replies.

Seed limitations: repeated reserved phone identifiers intentionally do not identify households; seasonal/history text uses patterns and is not representative customer research. SQLite structure supports multiple branches, not production tenant isolation. Technician identity is role-wide rather than a named staff account. Global demo clock and branding intentionally affect both branches. Local role picker is not authentication suitable for deployment.

## Reproduced failures and broader gaps

`data/competitive-rebuild/baseline-negative.log` records all seven failures (10.08 seconds). No original DB modified. Root causes and acceptance checks are in [gap register](gap-register.csv). Additional inspection findings: `pilot-scorecard` and `pilot_report` use different cost/fee/window rules; recovery/send age checks differ at the 60-day boundary; export cells can contain spreadsheet formulas; UI always requests financial dashboard even in technician mode. These require focused regression checks. Error/empty states exist, but generic network failures and technical payloads dominate import recovery. Exports lack an owner-friendly opportunity audit.

Commercial blockers: authorized masked CRM mapping; reliable source freshness; purpose/recipient permission; staffed approval/exception hours; no duplicate native campaigns; invoiced/payment/refund matching; contractual roles and support; true provider sandbox/replay tests; independent operator and physical/offline rehearsal. Code alone cannot satisfy them.
