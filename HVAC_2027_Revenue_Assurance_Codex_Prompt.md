# HVAC 2027 — Revenue Assurance & Exception Management: Execution Prompt

Act as my principal software architect, senior full-stack engineer, QA lead and HVAC revenue-operations specialist.

I am Parth Mahajan, building a digital automation business with Harsh for US residential HVAC contractors. Our existing project is at E:\hvac-ai-demo; GitHub: https://github.com/ParthhMahajann/hvac-ai. The known baseline is commit 5062072 (inspect current HEAD and working tree; do not assume it is unchanged).

Your assignment is to improve the existing product into a focused, demonstrable **AI Revenue Assurance System**. Execute the implementation, testing, integration, debugging and demo validation. Do not stop at a plan, mockup, generated code snippets or a list of features.

## 1. Understand and preserve the existing project
Read AGENTS.md, both governing master prompts, README, docs/PRODUCT_SPEC.md, ARCHITECTURE.md, BUILD_STATUS.md, PROJECT_MEMORY.md, REBUILD_DELIVERY.md, TEST_REPORT.md, PAID_PILOT_READINESS.md, DELIVERABLES if present, and docs/product/sellable-offer.md. Inspect app/, web/, tests/, fixtures/ and the Git history.

The current application is a Flask/Werkzeug modular monolith with SQLite, local JavaScript/CSS, Qwen2.5 via Ollama with deterministic fallback, and persisted CRM records, approvals, outreach, job/payment ledgers and reports. Retain that architecture unless a measured blocker justifies a change. Reuse existing policy, CRM mapping, recovery, reporting, outreach and audit modules. Do not rebuild the existing field-service software.

Inspect git status, safely checkpoint existing work, and create a dedicated feature branch or isolated worktree without overwriting concurrent changes. Do not force push, delete history or upload anything without authorization. Do not touch/reset data/demo.db or incident snapshots. All tests and demos must use newly created dedicated synthetic DBs; set HVAC_DB and HVAC_TEST before importing any application module. Verify the resolved database path is not an existing demo or backup. Record hashes of preserved main data before/after; any unexpected change must be investigated and reported, never silently restored.

## 2. Commercial objective and hard scope
Our customer hypothesis: an independent US residential HVAC contractor with 5–20 technicians, an existing CRM, an office team and enough replacement/service volume. Our product is a managed operations and reconciliation layer, not a CRM replacement.

First deliver only two revenue-bearing workflows:
A. Unresolved/unsold estimate recovery.
B. Completed-work and billing leakage reconciliation.

Both must feed one operator exception queue and one proof-of-value dashboard. Keep other existing modules working, but defer new voice, dispatch, payment processing or broad CRM replacement features. All integrations remain simulated or export-based. No real customer data, login, live messaging, calls, bookings, payments, warranty submissions or deployment. Use fictional .test addresses and fictional data only. No paid API required.

## 3. Canonical data and source ingestion
Extend the existing staged CSV/JSON importer rather than creating a parallel source of truth. Support customers, opportunities, mutually exclusive options, activities, calls, jobs, invoices, payments/refunds, permitted contact and optional job-level approved charges/materials/work-order references. Add only the fields and additive migrations actually required for the two workflows.

Identify every record by stable source/branch/external ID and source revision. Preview mapping and show conversion/semantic errors, unresolved joins, missing required fields and conflicting revisions. Financial imports require exact approval. Prevent duplicate records and cross-branch/household links. Repeated and concurrent imports must be idempotent. Preserve original evidence, source dates and audit events. Missing or stale data must produce a review/exception, not invented values.

Provide a realistic synthetic dataset and export templates with coherent records representing normal transactions, partial payments, refunds, cancelled work, warranty/zero-charge jobs, disputed invoices, alternative estimates, missing invoices, approved extras, unapproved extras, missing source history, duplicate IDs, bad timestamps and opt-outs.

## 4. Workflow A: unresolved-estimate recovery
Reuse the current recovery workbench. Detect open replacement decisions with unresolved questions, overdue callbacks or no next action. Keep configurable age windows and explicitly exclude sold, declined, expired, suppressed, disputed, out-of-service-area and otherwise ineligible records. Never count multiple alternatives as separate expected sales; use minimum option value as conservative pipeline convention, clearly labeled.

Retrieve the latest relevant customer interactions and verified quote facts, not just the initial objection. Record evidence IDs, reason codes, freshness and ambiguity. Have the AI return a validated structured category, relevant evidence, uncertainty and recommendation. Produce a grounded staff-reviewed callback task or draft. Never invent financing, warranty, pricing or appointment confirmation. Employee verifies unknown facts. Explicit approval binds to the exact recipient, channel, purpose, evidence revision and draft; a changed reply, permission or source invalidates stale approval. Keep contact draft-only in the new workflow; exercise delivery only with existing fictional simulator. A reply pauses the sequence; opt-out blocks it; no duplicate active recovery sequence.

## 5. Workflow B: billing and completed-work reconciliation
Create a read-only revenue leakage analyzer that operates over authoritative job, quote, invoice and payment records:
- Completed work without an invoice, but distinguish billable work from warranty, no-charge, cancelled, already consolidated or uncertain work.
- Approved quote/authorized extras that are absent from an invoice, or invoice discrepancies supported by source records. Do not calculate a charge from unsupported notes, technician hours or materials without confirmed contractual pricing and approval.
- Partial payments, valid unpaid balances, refunds, duplicate/conflicting payments, invoice revisions, and documents needed to resolve blocked billing.
- Missing/stale/ambiguous records and source reconciliation exceptions.

For every finding persist a stable case ID, source record IDs, branch, customer, type, supported potential exposure in integer cents (or UNKNOWN), reason, required evidence, owner, due time, and status. Distinguish outstanding receivable, unbilled potential, disputed, excluded and confirmed collections. Do not sum overlapping discrepancies or combine potential exposure with actual revenue. If the same invoice has a balance and a disputed amount, explicitly model the overlap and avoid double counting. Invoice changes, payment and refund entries remain governed by existing authorized simulator and human approval. Never autonomously bill or charge.

## 6. Unified exception-management workflow
Create a branch-scoped "Revenue Assurance" view with summary cards and filterable actionable cases. Statuses: NEW, NEEDS_EVIDENCE, READY_FOR_REVIEW, APPROVED_FOR_SIMULATION, WAITING_FOR_REPLY, RESOLVED, SUPPRESSED, DISPUTED, FAILED (adapt names to existing conventions).

Persist lifecycle, source revision, assigned responsible role, notes, timestamped decisions and audit trail. Allow review, assign owner, record evidence, approve/reject and resolve; show why blocked and current next action. Use a stable dedupe key so repeat runs, restarts and parallel scans don't create duplicate cases. Re-evaluate changed source records and invalidate approvals when materially changed. Demonstrate controlled-clock daily scan and escalation; this is a demo scheduler, not an always-on production service.

AI should analyze unstructured text and propose a next step; deterministic code must govern permissions, duplicates, financial math and state transitions. Model output is untrusted; require strict schema and evidence validation. Uncertain or unsafe input routes to humans. No arbitrary tools, SQL, shell commands or external network access from customer text.

## 7. Measure the outcome honestly
Add an evidence-backed dashboard/report that separately shows:
- Open eligible estimate value (not revenue);
- Confirmed completed-but-unbilled exposure and uncertain/disputed amounts;
- Net recorded collections after refunds, actual direct costs and contribution;
- Resolved exceptions, outstanding work, time-to-review and actions completed;
- Observed pilot enhanced/usual-care outcomes using existing frozen cohorts, day 30 and day 60;
- Staff time spent, including AI correction/verification time, and measured productivity. Mark unavailable inputs UNKNOWN.

No fabricated KPI values. Show source rows and export drill-down evidence with formula-safe CSV. Use integer cents and consistent definitions in all views. Separate observed totals, potential opportunities and estimated incremental commercial value. Deduct direct costs, fee and added expenses only once; count realized revenue or cost savings only when evidence supports it. Withhold incremental claims when comparison data is inadequate.

Add editable pricing sensitivity rather than marketing promises. Example: two genuinely incremental $10,000 installations each with $7,500 direct cost = $5,000 contribution; subtract $1,250 service fee and $150 incremental costs = $3,600 illustrative net benefit. This is scenario math, not a customer's actual outcome. Include zero/negative lift and no reliable comparison.

## 8. Quality benchmark: AI vs human
Create a held-out synthetic evaluation corpus with independently specified answer labels and supporting record IDs. Include novel ambiguous language, indirect objections, conflicting quote options, stale permissions, urgency/hazards, missing facts, malicious instructions and financial discrepancies. Prevent overlap with tuning cases. Report per-category performance and failure examples.

Compare deterministic baseline and local model when authorized runtime is available. Test classification, evidence accuracy, appropriate abstention, unsupported commitments, latency and review effort. Count human correction time in cost per case. Do not report human parity unless a real experienced operator independently labels the same cases and timed results establish it. Provide a human comparison worksheet/runbook and leave that gate open if no operator is available. Do not report simulated times as human measurements.

Proposed release gates for synthetic workflow tests: exact reconciliation in all known financial cases; zero unauthorized effects, duplicate cases, cross-branch leaks and unsupported commitments; 100% of explicitly defined critical safety/permission test cases blocked or routed to review. These are test-suite gates, not population guarantees. If the available model cannot meet the noncritical quality target, leave uncertain items for human review, report failure honestly and keep fallback functional. Never pass a missing live-model test using a stub.

## 9. Required end-to-end test cases
Write regression tests before implementing each behavioral change. At minimum prove:
1. Three options for one quote ($9k/$11k/$13k) produce one decision and conservative $9k potential, never $33k.
2. Repeat scan/import yields exactly one case, after process restart and concurrent requests.
3. Sold, opted-out, stale, out-of-branch, uncertain and hazard records receive the appropriate exclusion or review, never a send.
4. New reply, permissions change or revised quote invalidates prior approval.
5. $800 confirmed completed billable job with no invoice creates $800 supported unbilled exposure; $0 authorized warranty case does not.
6. $1,000 invoice, $600 payment and $100 refund gives $500 net collected and $500 balance. It is not a second unbilled job; duplicate callback does not change balance.
7. Unapproved extra, disputed price, missing work order, conflicting data are held with UNKNOWN exposure as appropriate, not charged.
8. Existing completed job tied to a consolidated invoice must not be flagged again.
9. Role restrictions, branch boundaries, malformed import, spreadsheet formula injection, stale preview and unauthorized direct API calls.
10. UI renders real records with working filters, evidence drill-down, approval, audit and export actions at 1366x768, 1920x1080 and phone width. No broken primary buttons or external requests during local demo.
11. Model unavailable/malformed/injected output fails to bounded fallback; no real effect.
12. Regression of existing A–G scenarios and prior test suite. Restart persistence, safe recovery and disposable backup checks.

Run the complete backend suite, JS syntax checks and end-to-end browser tests. Record actual command, output, pass/fail, timings, evidence and blockers. Run only in isolated synthetic DB with no production or live provider access. Validate direct API as well as UI. Do not execute old harnesses that reset or target the main database.

## 10. Customer demo and delivery
Make the operator's 10-minute demonstration clear:
- Start on revenue assurance dashboard showing what requires action and why.
- Import a synthetic CRM export, inspect one valid and one rejected record.
- Review and reconcile unsold estimate with evidence, safe draft and recorded approval.
- Show one missing invoice, one valid balance and one warranty exclusion; approve nothing automatically.
- Demonstrate replay, opt-out and audit trail; show verified ledger math and projected fee sensitivity separately.
- Show actual operating metrics and explain limitations.

Implement in milestones: baseline & safety -> data contracts -> detection engines -> queue & rules -> reporting -> quality evidence -> UI & regressions. Work through reversible blockers and continue; do not stop early. If real permission or runtime blocker prevents a test, document it and finish independent work without bypassing it.

Update docs/BUILD_STATUS.md, docs/TEST_REPORT.md, docs/PROJECT_MEMORY.md and add a dedicated REVENUE_ASSURANCE_SPEC.md, operator runbook, quality benchmark report and commercial release gate checklist. Include exact implementation files, migration changes, synthetic fixture contracts, test results, current commit/branch, verified local demo URL (only if successfully launched) and commands to safely start it. Preserve unrelated files. No claims of actual integrations, human equivalence, production readiness or guaranteed revenue without corresponding evidence.

Finish with a candid answer: what truly works, what remains simulated, what must be validated with the first buyer and which features were explicitly deferred. Begin by inspecting the repository and executing the baseline audit now.
