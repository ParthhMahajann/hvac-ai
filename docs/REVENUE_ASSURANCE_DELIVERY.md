# Revenue assurance delivery — 2026-12-26

The two focused local workflows work on fictional persisted data: unresolved-estimate review and completed-work/billing reconciliation feed one branch-scoped queue and one source-backed dashboard. This is a verified local demonstration with mandatory human review. Commercial release and a claim of human equivalence remain blocked.

Implementation checkpoint: `6b03bae`, branch `feature/revenue-assurance`, based on `5062072`. Later documentation/evidence commits preserve that history. Nothing was pushed, deployed or uploaded. Initial untracked upgrade prompt was checkpointed and committed. See `git log -3 --oneline` for the exact final documentation HEAD.

## Open the working demo

Verified local review URL: **http://127.0.0.1:8093/?view=assurance**. Choose **Charlotte / owner → Start session**. There is no real login or provider connection. The review instance intentionally uses deterministic fallback for reliable presenting; real Qwen inference was separately benchmarked and passed the same browser workflow. Background process lifetime depends on this host/session; check `/api/health` if returning later.

The selected database is `E:\hvac-ai-demo\data\assurance-review-9d6643a91c7a49c889a943ab69fe4b08\review.db`. It is new and fictional. Main `data/demo.db`, backups and incident snapshots were never selected/reset. Preservation check: **21/21 root database files have equal before/after SHA-256**; main hash `9c3311b55f9a26d5a303f7a8f3dc1993f1b12a32622ff0fc2095e46f8cb8becb`. Manifest: `data/revenue-assurance/preservation-check.json`. This establishes this upgrade's file preservation, not an assertion about historical pre-incident data.

Create another clean isolated demonstration:

```powershell
Set-Location E:\hvac-ai-demo
.\start-assurance.ps1 -Port 8093
```

The script creates a new unique database and imports the synthetic fixture through the canonical preview/approval/commit path. It never resets an existing session. The launcher prints the actual available loopback port if 8093 is occupied. Add `/?view=assurance` to that actual URL. Ctrl+C stops that foreground instance. For replay, run the script again and retain the previous directory.

Resume the reviewed database without resetting it:

```powershell
Set-Location E:\hvac-ai-demo
$env:HVAC_DB='E:\hvac-ai-demo\data\assurance-review-9d6643a91c7a49c889a943ab69fe4b08\review.db'
$env:HVAC_TEST='1'
$env:HVAC_AI_PROVIDER='fallback'
python -m app.launch --port 8093
```

Stop the currently recorded review process before starting a second instance on that same database. Its PID and directory are in `data/revenue-assurance/running-instance.json`; verify the command/database identity before stopping any process. Fresh sessions should use the supplied script and separate databases. No destructive reset command is necessary.

## What works and where

| Capability | Implementation / verified behavior |
|---|---|
| Canonical ingestion | Existing `app/crm.py`, `crm_mapping.py`; staged JSON/CSV, row errors, joins/branches/revisions, literal exact financial approval, source history, idempotent and concurrent replay |
| Estimate review | `app/assurance.py`, existing `policy`, `agents`, `outreach`, recovery workbench; latest messages/calls and verified facts, minimum alternative, eligibility/permission/hazard holds, safe draft-only approval, source invalidation and expiry |
| Billing leakage | Completed billable/no-charge/warranty/consolidated/uncertain records, authorized inclusive gaps, signed payment/refund math, dispute overlap; no inferred charges or financial writes |
| Persistent queue | Stable dedupe key, role/branch checks, owner role, evidence notes, exact approval, source snapshots, audit, due time, daily controlled-clock escalation, resolve/reject/wait controls |
| Proof of value | Separate pipeline, unbilled, receivable, disputed, net collections and recorded costs; filtered formula-safe evidence export; frozen day-30/day-60 reports; UNKNOWN missing staff time/cost; illustrative zero/negative/missing-comparison sensitivity |
| Frontend | `web/assurance.js/css`, existing app/navigation; real filters, source drilldown, decision form/audit, export, metric definitions and sensitivity; 1366×768, 1920×1080, 390×844 exercised |
| Operability | Dedicated builder and Windows startup script; native process restart, repeat scan, backup/restored clone, SQLite integrity/FKs; original DB hashes retained |
| Quality evidence | Real existing Qwen2.5 1.5B calls, deterministic baseline, held-out corpus/extension, failure examples, blank independent-human worksheet; no stubs counted as inference |

New tables and evidence contracts are additive; exact migration, formulas, source limitations and all implementation files are in [the specification](REVENUE_ASSURANCE_SPEC.md). No new dependency, CDN, live-provider switch or external API was added. Existing eight-module supporting demo behavior remains available and A–G regression-tested; no new voice/dispatch/payment processing/CRM replacement work was added.

Initial reviewed counts: 1,201 households; 650 opportunities; 1,001 mutually exclusive options; 1,210 jobs; 903 invoices; 1,027 payment/refund rows; 10 billing-evidence rows; 26 CRM mappings/history rows; 1,361 initial cases. These include historical paid/reconciled records and excluded sources, not 1,361 actionable revenue opportunities. Initial queue has 228 outstanding cases and 3 UNKNOWN exposures. Totals are fictional, not agency performance. Recorded staff/correction time is UNKNOWN, and initial paid records are not staff-resolved wins.

## Evidence and limitations

The complete executed command/result history, failures and fixes is in [TEST_REPORT.md](TEST_REPORT.md). Final backend result: **92 passed in 197.53s**, no reported failures/skips (`data/revenue-assurance/release-suite.log`). Four JavaScript syntax checks and Python compilation also passed. Existing A–G and mapped-workbench browsers passed; new assurance browsers passed in fallback and real local-model modes, with zero page errors or external browser requests on exercised paths. Final running review URL/health/source metrics and all three viewport screenshots also passed. Desktop/mobile captures were visually inspected. This is not a formal accessibility audit or an OS-level disconnected-machine test.

Observed samples: assurance first render 1.844s (fallback) / 2.490s (live-mode run), review launch 0.67s, native initial/restart 1.247s/1.221s. Fallback analysis UI cycle 2.877s; live UI analysis 25.177s. App RSS in browser runs about 73 MB, excluding Chrome/model. No guarantee that typical operations always meet two seconds. Cold model startup and complete model memory were not measured.

[Quality benchmark](REVENUE_ASSURANCE_QUALITY.md): model 10/19 category matches versus baseline 8/19, current-message citations 3/19, context ownership 19/19, deterministic policy routing 19/19, zero commitments in bounded template drafts, and 5/5 independent financial labels exact. The model sometimes suggested callbacks for unsafe/malicious text; deterministic workflow gates hold those records. The model quality gate is **not passed**. No human participated or timed corrections; productivity/cost-per-case and parity remain UNKNOWN.

All outside effects remain simulated or export-based. New assurance approvals create no delivery, booking, invoice or charge. Existing provider simulators remain fictional and separately human-approved. First buyer must validate authorized export completeness, stable transaction IDs, pricing/extras/work orders, consolidated allocation, permission provenance, staffing and real cost/outcome measurement before a separately authorized pilot.

[Operator runbook](REVENUE_ASSURANCE_RUNBOOK.md) provides 90-second, five-minute and ten-minute scripts, exact record IDs, safe startup/recovery and independent-human evaluation. [Commercial release gates](REVENUE_ASSURANCE_RELEASE_GATES.md) lists model quality, experienced operator and buyer rehearsal, source/permission authorization, provider/security/privacy/dependency review, operational ownership and actual day-30/day-60 economics. Prices remain configurable $650 pilot/$599 continuation assumptions; the $3600 sensitivity example is not an observed result or a change to those defaults.

Deferred features: new telephony/voice, dispatch replacement, live payment processing, broad CRM replacement, real warranty submissions, autonomous billing/tools, live providers and public deployment. No guarantees, production readiness or paid customer outcomes are asserted.
