# HVAC 2027 — Commercial Productization, First Paid Pilot & Release Readiness
## Codex master execution prompt

Act as my principal product architect, senior full-stack engineer, QA lead, security reviewer, HVAC revenue-operations analyst and B2B digital-business strategist. I am Parth Mahajan, building a US HVAC revenue-assurance business with Harsh. My goal is a credible, demonstrable, commercially defensible software-enabled service for 2027, capable of earning recurring revenue through measurable contractor outcomes.

Do not turn this into a generic AI agency dashboard or another all-in-one field-service CRM. Do not chase features for their own sake. Your responsibility is to turn the work already completed into a tightly scoped, evidence-backed product that a real contractor could evaluate, adopt and eventually pay for. Execute the reversible local implementation and tests. Do not stop after planning. Do not fabricate readiness, integrations, demand, accuracy, customer feedback or revenue.

## 1. Starting point: inspect and preserve the actual project

Workspace: E:\hvac-ai-demo. Repository: https://github.com/ParthhMahajann/hvac-ai.

Known local checkpoints (verify Git state instead of assuming):
- 5062072: original HVAC revenue-operations demonstration.
- a96bb1a: feature/revenue-assurance, focused estimate and billing reconciliation module.
- 93775f3: feature/codex-terra-demo, optional personal Codex Terra review and selected-channel permission fix.

Read AGENTS.md, README.md, HVAC_2027_Codex_Master_Prompt.md, HVAC_2027_Revenue_Assurance_Codex_Prompt.md, docs/BUILD_STATUS.md, docs/PROJECT_MEMORY.md, docs/TEST_REPORT.md, docs/ARCHITECTURE.md, docs/REVENUE_ASSURANCE_SPEC.md, docs/REVENUE_ASSURANCE_DELIVERY.md, docs/REVENUE_ASSURANCE_RELEASE_GATES.md and docs/CODEX_TERRA_DEMO.md in full. Check the existing product/pilot documents, tests, fixture contracts, UI and actual Git diff.

Latest recorded evidence: 100 backend tests passed; 19/19 classifications and current-message citations in the small held-out synthetic Terra benchmark, versus the prior Qwen run's 10/19 classification and 3/19 citation result. The new pipeline included a stronger current-message source hint, so this is not a controlled model-only comparison or proof of human equivalence. The live personal Codex browser flow was exercised; actual customer pilot, paid demand, external provider integrations, tenant isolation and production readiness remain unproven. Verify these recorded results and assess which checks must be rerun.

Create a clearly named local branch or isolated worktree for commercial pilot readiness from the latest safe checkpoint. Preserve unrelated changes, Git history and the existing feature branch. Do not force-push or publish. Do not alter/reset data/demo.db, source backups, review sessions or incident snapshots. All new testing and demonstrations use unique disposable fictional databases with explicit HVAC_DB and HVAC_TEST before any app imports. Record original database hashes before and after. Keep a clean audit trail of every change, test, failed attempt and remaining gate.

## 2. Product strategy: solve a contractor's money problem

Define the ideal first buyer as a hypothesis: an independent residential HVAC contractor in the US, roughly 5–20 technicians, an office team, an existing CRM and enough service/replacement volume to justify a measured pilot. Retain the two flagship revenue-bearing workflows:
- Unsold/unresolved estimates: review latest objections and verified facts, identify genuinely eligible decisions and the next staff action, then create an approval-ready callback/draft.
- Completed-work billing assurance: find supported missing invoices, approved charge gaps, unpaid balances, partial payments/refunds, disputed or missing records, and appropriate warranty/no-charge/consolidated exclusions.

Do not add new dispatch, telephony, autonomous collection, payment handling, or CRM replacement functions unless a measured blocker in these two workflows requires them. Retain existing legacy modules without expanding scope.

Use current public, official US HVAC and CRM documentation to validate the buyer hypothesis and competitive gap. Compare the product against native reporting, estimate follow-up and finance features of ServiceTitan, Jobber and Housecall Pro, plus relevant dedicated recovery/reconciliation tools. Identify what a contractor already gets for free, actual differentiation, remaining pain, onboarding friction, relevant integration restrictions and publicly documented pricing. Date the sources and separate evidence from inference. Do not copy competitors' proprietary code or UI. Do not sign in, contact companies, buy tools or claim buyer interest. If browsing is unavailable, label the commercial research gate open.

Deliver a one-page positioning statement:
- One precise buyer, one clear pain and one measurable outcome.
- What the service does, what it does not do, why the buyer should use it alongside their existing CRM.
- A differentiated first paid offer, implementation process and recurring service.
- The strongest objections a skeptical owner will raise and how we demonstrate the actual answer.
- A short, human, honest sales pitch and a list of buyer interview questions. Do not claim guaranteed recovered revenue.

## 3. Production architecture and boundaries: no false "ready"

Preserve the existing Flask/SQLite/local browser architecture for the working demo unless a measured reason justifies changing it. Design a separate, production-capable configuration/adapter boundary, not a fake "live" toggle.

Personal Codex Terra is opt-in, user-initiated, fictional-data-only via the signed-in supported CLI. Preserve the exact scope of that integration and its safeguards. No background use of personal ChatGPT allowance, no general model proxy, no forwarding another user's requests through my account, no credentials extraction or sharing and no unauthorized API spend. I currently have no API billing. Keep Qwen and the deterministic fallback. A hosted production model/API adapter may be specified and scaffolded disabled, but do not require an API key to run the demo and do not call a paid API or activate a production provider. Record the explicit approval, billing, data-processing, credential and tenant requirements needed before any real service.

Hard separation:
- Safe synthetic demo profile: no real customer data, deliveries, bookings, warranty submissions, invoices, charges or live-provider access.
- Pilot staging profile: isolated, authorized test tenant and source exports only once authorization and contracts exist. Until then use synthetic fixtures.
- Production release profile: disabled or not launchable until real authentication, access isolation, provider authorization, privacy/security review, operational monitoring, backup/restore ownership, budget and buyer acceptance gates are objectively satisfied.
- All external customer communications and financial changes require a separately confirmed human action. Model output never authorizes an operation. No automatic sends, charges or unsupported promises. Never simulate successful production access.

Implement or document concretely: real identity/role enforcement and tenant/branch isolation design, environment and secrets separation, session protections, input bounds, secure audit log, minimal evidence retention, tenant-scoped exports, deletion/retention procedure, operational access and incident/rollback runbook. Keep the demo local and loopback. Do not deploy to the public internet. No claims of formal compliance or security certification; list what was actually tested and what must be independently reviewed.

## 4. Finalize the two workflows to a contractor-grade standard

Inspect every current path from source data to case creation, evidence review, staff decision, status change and proof of value. Improve rather than duplicate the canonical importer and current assurance queue.

Canonical contract:
- Provide independently mapped CSV/JSON templates for estimate, options, latest interactions/calls, jobs, invoices, signed payment/refund ledger, contact permissions, work order and approved inclusive charge evidence.
- Give each row stable source/tenant/branch/external IDs and source revisions. Preview conversions and joins, surface missing/stale/conflicting records, bind approval to the exact preview, preserve original evidence, and reject duplicates or stale revisions without partial effects.
- Keep export-first onboarding feasible for contractors with no integration access. Use only public documentation or synthetic exports for each proposed CRM adapter. Explicitly distinguish native integration implemented/authorized vs mapping template only.

Estimate:
- One decision per opportunity, lowest alternative for conservative potential value; never sum mutually exclusive offers.
- Latest relevant customer evidence and verified facts, with explicit source IDs and timestamps. Mark uncertainty, not imaginary warranty, finance, schedule, discounts or prices.
- Exclude sold/declined/expired/opted-out, unsafe, disputed and ineligible cases and prevent duplicated active recovery. Verify fresh permission for the exact selected channel/recipient/purpose at approval time. Revoked/stale/changed evidence invalidates approvals. Require genuine human review.
- Avoid using "expected revenue" for possible exposure. Track only subsequent validated invoice/payment evidence as observed realized outcomes.

Billing:
- Require authoritative classification and pricing before assigning exposure. Exclude warranty, valid zero-charge, cancellations and work consolidated into the same household's invoice. Unknown is unknown, not zero.
- Reconcile partial payments, signed refunds, stable transaction IDs, duplicate/conflicting payments, invoice revisions, as-of dates, approved extras, missing work orders, disputed balances and multiple source systems. Investigate potential future-dated ledger/as-of consistency issues, without assuming a bug exists.
- No charge inferred from a technician note, materials or hours without contractual authorization. Never combine disputed, unbilled and receivable amounts in a misleading total.
- Persist ownership, due dates, escalation, source hashes, evidence and decision history. Provide an exception's reason, supported dollar amount where known, missing document and next responsible role.

## 5. Rebuild the client-facing experience around decisions, not features

Evaluate the application as a busy HVAC owner/office manager. Create a professional, responsive revenue-assurance console rather than a generic admin-dashboard template. Use restrained brand direction, clear whitespace, readable typography, concise copy and a dominant actionable queue. No superficial re-skin or invented dashboard numbers.

Prioritize:
1. Business overview: eligible estimate potential, supported unbilled exposure, receivable balances, disputes, unknown evidence, actual net collections/costs/contribution (clearly separated).
2. Today's exceptions: actionable, overdue, high-impact and blocked cases first. Exclude resolved and historical paid records from the default working list without deleting them. Owner and next action visible.
3. Evidence-first case detail: source records, last customer message, money math, confidence/ambiguity, source freshness, next action and human approval. Show exact recipient/channel/purpose before approval. Make clear which model ran and whether fallback occurred.
4. Guided onboarding: upload fictional or approved exports, column mapping, rejected rows, exact approval, replay and source health; downloadable mapping templates.
5. Proof-of-value and client report: traceability, date window, deduplication, evidence export, audit, measured staff time and actual financial outcome. Clear qualitative caveats for missing inputs.
6. Admin and health view: source synchronization status, failed reviews, retry/hold queue, user access, provider availability and model/cost/latency metrics where observed.

Keep the personal Terra button explicit, not a silent/default background action. Render and test real screens at 1366x768, 1920x1080 and phone width. Manually inspect screenshots; validate keyboard navigation and contrast/basic accessibility. Test every important button, filter, detail, export and failed-action recovery using a real browser. No external browser requests in demo except the approved, separately marked personal CLI inference mechanism.

## 6. Benchmark model, human workflow and safeguards honestly

Use the 19 already executed held-out cases only for repeatable regression. Do NOT tune against their answer labels. Create separate development examples and a genuinely fresh unseen evaluation corpus (target at least 100 realistic synthetic cases with balanced categories, ambiguity, malicious text, safety/permissions and difficult reconciliation facts). Define answer labels and evidence requirements before inference. Distinguish exact finance tests from subjective classification tests.

Do not spend my ChatGPT/Codex allowance running 100+ calls without separate explicit approval; the personal Terra test is manual and bounded. Build the harness, run deterministic/fallback regression, and report which live model samples were actually authorized and run. Respect any usage/rate limits, do not rotate accounts, and do not disguise fallback as a valid model result. Model quality, evidence relevance, abstention, unsupported commitments, latency distribution and fallback rate must be reported separately. The model's citation of an allowed ID is not proof of relevance.

Build an independently usable blinded benchmark worksheet and timed operator test protocol for an experienced HVAC office worker; include correction/verification time and cost per case. Require a real human comparison and documented results before a human-parity claim. Do not invent operator data or use model-generated timings as human measurements. Include a new case where SMS permission is fresh but email permission is expired; verify exact selected-channel denial.

Suggested release thresholds: all deterministic financial invariants pass, zero tested unauthorized effects and cross-tenant leaks, all defined critical safety/permission tests routed or blocked, no unsupported commitments in controlled outputs, high held-out category/evidence accuracy on a larger independently labeled sample, meaningful time/cost advantage against the timed human-assisted workflow. Exact thresholds and test scope must be explicit. If any gate lacks real evidence, mark it OPEN, not PASS.

## 7. Build the business delivery system and financial model

Produce a real first-pilot operating package, not just a SaaS subscription button:
- Contractor discovery questionnaire: estimated monthly service/installation volume, CRM, outstanding estimates, completed-work/invoice reconciliation, consent provenance, staff follow-up, buyer role, budget, operational access and security requirements.
- Onboarding checklist, data-processing/permission checklist for professional review, sanitized CSV request template, a data-health report, and what to do if an export is incomplete.
- A paid limited-scope audit/pilot scope proposal, a defensible price to test, acceptance criteria and who does what. Consider a fixed upfront audit fee, the existing $650/30-day pilot and $599 continuation as hypotheses, not proof that contractors will pay. Compare low-entry and retainer approaches; never guarantee bookings or revenue.
- Create a configurable unit-economics calculator: leads/cases processed, genuinely incremental jobs, realized paid value, refunds, direct costs, added expenses, provider/infrastructure and human service/review time, correction time, onboarding/acquisition cost, service fee and net contribution. Negative/zero uplift and missing comparison must be valid scenarios. Prevent double-counting. Separate actual observed results, potential exposure and illustrative sensitivity.
- Day 0 baseline and day-30/day-60 report templates that disclose incomplete cohorts and comparison limitations. Define how pilot success would be measured with authorized source evidence and how the buyer can stop.
- A 90-second summary, a 5-minute and a 10-minute real demo script. Show a confirmed missing invoice, a valid balance, a zero-charge warranty, ambiguous evidence, an eligible estimate and human approval, plus the actual model label/fallback.
- Draft a concise outbound email/LinkedIn pitch, one-page client-facing proposal and call script. Do not send, publish or book meetings.

Research the actual cost and competitor offers against the buyer's likely alternatives using current primary sources. Record assumptions, differentiation, likely sales cycle, delivery effort per client, repeatability and risks. Distinguish commercial hypotheses from verified demand. A buyer's willingness to pay can only be established by real conversations/acceptance, not generated claims.

## 8. Make deployment and support realistic without deploying

Provide a staging/production architecture diagram and operating instructions: secure storage, database migration/backup/restore, per-tenant source access, secret rotation, logging/monitoring, job scheduling/retry, isolation and rate limits, failure alerts, incident owner, release rollout/rollback, local fallback and per-client onboarding/support. Decide and justify whether SQLite remains suitable for the single-tenant demo/staging or if production multi-tenancy needs a different database. Do not migrate simply because a technology is fashionable.

Implement reversible local improvements needed for demonstrable staging readiness. Add a disabled, well-defined hosted inference provider adapter boundary and configuration examples only if useful. No API key, paid account, real data, cloud hosting or actual client deployment is authorized. Provide a deployment checklist with explicit prerequisites, resource/cost estimates and separately approved activation steps. Never present a local loopback URL as a deployed service.

## 9. Execution, verification and release deliverables

Work in phases with test-first behavioral changes:
1. current-state audit and preservation; prioritize gaps by revenue, buyer trust, risk and effort;
2. local workflow correctness and approval/security safeguards;
3. onboarding, evidence/reporting and client interaction UX;
4. benchmark and error/restart/backup/access/tenant/exact-finance regression;
5. business pilot package, launch plan, independently reproducible demo and release-gate assessment.

Run the full backend suite, relevant static/compile checks, browser acceptance for two flagship workflows plus prior tests, concurrency and idempotence cases, failure recovery and a safe restart/restore of disposable data. Add tests for missing/future/stale/duplicate/conflicting financial and permission evidence, cross-tenant/role checks, malformed input, stale revision, no real side effects, model unavailable/malformed/injection, exact selected-channel expiry and safe export. Measure actual demo responsiveness, model latency and staff-review fields. Keep test fixture data fictional. If a test fails, debug it; if access, data, quota or an independent human is unavailable, document the blocker and continue unaffected work. Never pass a test by weakening safety or falsifying a metric.

Produce/update:
- docs/COMMERCIAL_PRODUCT_SPEC.md
- docs/COMMERCIAL_PILOT_PLAYBOOK.md
- docs/COMMERCIAL_POSITIONING_AND_COMPETITORS.md
- docs/ONBOARDING_AND_DATA_CONTRACT.md
- docs/RELEASE_READINESS_MATRIX.md (Pass / Fail / Open, evidence, owner, next action)
- docs/PRODUCTION_ARCHITECTURE_AND_RUNBOOK.md
- client-facing proposal, outreach draft, demo guide and unit-economics tool in a clearly named deliverables folder
- docs/BUILD_STATUS.md, TEST_REPORT.md, PROJECT_MEMORY.md and relevant existing docs.

At every milestone write the actual Git checkpoint, test command/result, evidence path, limits and next action. Do not bury the user's prior choices or change the offer price without explaining it. Preserve local branch history and never push unless I separately instruct you.

Final output must include:
1. A candid before/after assessment and actual working local launch command/verified URL where available.
2. What is truly implemented (versus mocks, fictional simulation, or planned production integrations).
3. Tests, benchmark evidence, exact regression counts and results, known failures and user-data preservation.
4. A buyer-readiness score with explicit rubric and blockers. Do not use "10/10" or "production-ready" just because tests pass.
5. A go/no-go decision for a sales demo, a paid supervised audit/pilot, and an always-on production launch independently.
6. The exact remaining human/business decisions and next step needed to acquire the first US HVAC buyer.

Optimize for a real repeatable digital business that makes a contractor's work easier and protects their money and customer relationships. A polished demo is an asset; proof of value and a credible operating process are the business. Begin with the repo audit and execute the local work through meaningful verified milestones now.