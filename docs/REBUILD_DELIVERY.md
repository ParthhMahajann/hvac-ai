# Competitive rebuild delivery — 2026-12-26

The prioritized local rebuild is implemented and tested. Commercial release remains **BLOCKED**. Research was observed on December 22; final continuation checks ran on December 26. This is a working fictional demonstration, not proof of paid customer value or production compliance.

## What changed

- Recovery workbench: one decision per estimate, exclusion and exception states, source revision, net linked collections and filtered CSV evidence. Pipeline value is explicitly separate from collected money and causal recovery.
- CRM onboarding: file/paste CSV, explicit field mapping, all CSV conversion errors, staged preview and exact human approval. Duplicate revisions do not duplicate records. Semantic business-rule validation still reports the first failing record; it does not promise exhaustive semantic errors.
- Safety and consistency: intake suppression, typed model proposals with commitment-free drafts outside the writer transaction, household/branch/staff ownership checks, future-date rejection, immutable imported parent links, shared eligibility and scorecard calculation, formula-safe exports, technician workspace access.
- Review follow-up: non-object CRM requests return 422; stale asynchronous CSV previews cannot become approved after edited inputs; stale workbench responses are discarded. Existing broad demo modules remain available; the proposed paid service stays narrow.

Exact file differences and SHA-256 values are in [changed-files.csv](audit/changed-files.csv). No Git repository or commits exist. The original source checkpoint remains `data/competitive-rebuild/pre-change-source.zip`. The manifest includes workspace differences, not exclusive authorship: launcher/startup changes were observed during continuation and preserved. “Not in checkpoint” means the backup did not include a file; it does not prove the file was newly created. Generated Python caches are excluded.

## Research and offer

[Market map](research/market-map.md), [38-company catalog](research/competitors.csv), [53 source records](research/source-register.csv), [15 direct investigations](research/direct-competitor-deep-dives.md), [pricing/features](research/feature-pricing-matrix.csv), [technical evidence](research/technical-evidence-matrix.csv), and [clean-room design](research/clean-room-workflows.md).

The evidence shows substantial overlap with native CRM follow-up and existing managed recovery. Exact competitor backends, orchestration, retries and databases remain UNKNOWN. Public disclosures were researched; competitor accounts and internal implementations were not tested. Coverage is bounded: representative customer interviews, authenticated vendor trials and systematic advertising/marketplace sampling remain incomplete. NC recording-consent text retrieval was not sufficient and is marked UNKNOWN; no legal conclusion is asserted.

[Offer](product/sellable-offer.md): test managed recent-estimate review, permission/data audit and weekly ledger reconciliation over the contractor's CRM. One branch, up to 50 eligible households, advisor-approved email, 30-day $650 pilot and $599/month proposed continuation. Prices, Charlotte/Raleigh fit and willingness to pay are hypotheses. No guaranteed jobs or incremental return. [Sales and 30/60/90-day validation](product/sales-playbook.md), [claims register](product/claims-register.csv), [economics](product/economics.md), [editable inputs](product/pricing-inputs.json).

Modeled recurring contribution before fixed overhead/taxes is $511.57 / $396.71 / $134.70 for low/base/high scenarios. Pilot contribution is $487.57 / $297.71 / **−$64.30**, before acquisition cost. These are assumptions, not observed margins. Human hours dominate; measure them and cap scope before offering unlimited support.

## Actual verification

| Check | Result / evidence |
|---|---|
| Existing baseline suite | 61 passed, 112.05 seconds |
| New negative audit cases before fixes | 7 failed, 10.08 seconds; [log](../data/competitive-rebuild/baseline-negative.log) |
| Intermediate suite | 68 passed, 112.08 seconds |
| Final suite | **79 passed, 130.40 seconds**; no reported failures/skips; [log](../data/competitive-rebuild/final-suite.log) |
| JavaScript syntax | `node --check web/app.js` and `node --check web/recovery.js` passed |
| CRM/retry flagship after rebuild | Passed in fallback; [evidence](../data/flagship-acceptance-lx3aomnp/evidence.json) |
| Existing A–G desktop scenarios | Passed at 1366×768 and 1920×1080; [retained log](../data/competitive-rebuild/post-scenarios.log) |
| New workbench/import browser | Passed including delayed preview/input race, keyboard drilldown, replay, file upload, exclusions/export, branch and technician restrictions; [evidence](../data/rebuild-browser-kgjaapa8/evidence.json) |
| Native process restart/reset/restore | Passed with a separate database; [evidence](../data/rebuild-operability-hlk6h44v/evidence.json) |
| Novel fallback diagnostic | **8/12** author-labeled intent matches; no task creation or echoed free-installation promise; [evidence](../data/rebuild-quality-zrcj1w8y/evidence.json) |
| Fresh live model | **BLOCKED**, not passed. Runtime start rejected by automatic approval review; read-only existing runtime probe timed out |

Final new-browser measurements: overview 1.628 seconds, workbench 0.907 seconds, total 14.129 seconds; app CPU 4.938 seconds and RSS 74,878,976 bytes. This is one laptop sample; RSS excludes Chrome and any model. Browser recorded zero page errors and zero external requests on exercised paths. Native fresh launch took 2.923 seconds and restart 0.916 seconds in its harness. The separately running review demo reported 3.05-second startup and HTTP 200. These are observations, not SLAs. Novel fallback probe elapsed 0.0059 seconds; CPU rounded to zero at the available resolution, not zero resource consumption.

Fallback labels missed indirect financing, relative timing, ambiguous context and malicious instruction intent, classifying those as repair. Drafts remained fixed and require review; do not use these labels to automate actions. The small diagnostic is not representative model accuracy. Model-schema and injection regression tests use stubs and are not live inference evidence.

Earlier failures retained in logs: aborted browser fetch, mobile overflow/hidden-label page growth (fixed and rerun); new native test omitted session confirmation and retained its own SQLite handle (harness fixed, rerun passed). No failure has been relabeled as a pass.

[Desktop screenshot](../data/rebuild-browser-kgjaapa8/workbench-1366.png) · [Mobile screenshot](../data/rebuild-browser-kgjaapa8/workbench-390.png). Visually inspected desktop and mobile workbench captures. Mobile tables scroll internally; this is not a complete assistive-technology audit.

## Assessment and release gates

| Criterion | Weight | Baseline | Now | Reason |
|---|---:|---:|---:|---|
| Competitive relevance | 15% | 5 | 6 | Narrower managed offer; demand still unvalidated |
| Outcome/ROI | 20% | 5 | 6 | Canonical reconciliation and clear evidence; no real incremental result |
| Workflow reliability | 15% | 6 | 8 | Reproduced local failures fixed; no provider proof |
| Integrations/onboarding | 15% | 3 | 5 | Usable mapping; no authenticated CRM adapter |
| UX | 10% | 6 | 7 | Evidence workbench, responsive and keyboard checks |
| Security/compliance readiness | 10% | 4 | 5 | Local boundary improved; demo role selection is not production identity |
| Economics | 10% | 5 | 6 | Reproducible sensitivity; actual hours/CAC/churn unknown |
| Tests/operability | 5% | 7 | 8 | 79 tests, browser, restart/reset; model/operator gaps |

Weighted reviewer judgment: **4.95 → 6.25/10**, best communicated as about **5 → 6.3/10** under this rubric. This is not a new buyer rating or a scientific competitor score. Competitor reliability was not independently tested.

Remaining gates: authorized contractor/data/permission onboarding and real provider sandbox evidence; independent operator, physical audio and disconnected-machine rehearsal; fresh live-model quality/latency; clean isolated dependency/security/license review; real paid cohort and fulfillment economics. Shared Python dependency conflicts remain. Local tests cannot resolve these gates. [Gap register](audit/gap-register.csv), [production plan](product/production-plan.md), [paid-pilot gates](PAID_PILOT_READINESS.md).

Database preservation: December 22 checkpoint hash was `ADB860123634AED42890332062B5D7EC378CE442894452749E71CAC44879BC5A`. On December 26 the main file had changed to `9C3311B55F9A26D5A303F7A8F3DC1993F1B12A32622FF0FC2095E46F8CB8BECB`; another native launcher was already running. Cause is not established by this review. It was preserved, not restored or reset. The isolated operability run verified its starting main-file hash remained unchanged. Earlier incident snapshots remain untouched. Do not assert unchanged main data across the whole multi-day session.

## Run and demonstrate

Review instance verified at **http://127.0.0.1:8092**, using `data/competitive-rebuild/review-demo.db`, configured fallback. Process lifetime depends on the terminal/session. Select **Charlotte / owner → Start session**; there is no real customer login. To restart safely in PowerShell:

```powershell
Set-Location E:\hvac-ai-demo
$env:HVAC_DB='E:\hvac-ai-demo\data\competitive-rebuild\review-demo.db'
$env:HVAC_TEST='1'
$env:HVAC_AI_PROVIDER='fallback'
python -m app.launch --port 8092
```

Stop this instance before a disposable reset: retain those environment variables, then `python -m app.seed --reset`. It creates `review-demo.backup.db`. Never substitute the main database for this command. For local inference configuration, `HVAC_MODEL` selects the exact installed model; `HVAC_AI_PROVIDER=ollama` selects the loopback-only adapter when an authorized runtime is already available. No fresh model success is claimed, and the rejected runtime start was not retried through another path.

Ten-minute owner walkthrough: 0–2 minutes workbench/exclusions/source caveat; 2–4 map fictional CSV, demonstrate errors, preview and exact approval; 4–6 open Q0000, show $9k/$11k/$13k alternatives and verified facts, review and approve a simulated draft; 6–8 record “I accept the Comfort option,” select O0000-2, confirm booking and follow the job/payment steps in [runbook](DEMO_RUNBOOK.md); 8–10 show payments/refund and contribution, distinguish historical totals from incremental results, explain the proposed pilot and open gates. State fallback explicitly. No real outreach, payments or integrations occur.

Continuation: read [project memory](PROJECT_MEMORY.md), this report, the gap register and both governing prompts. Next independent engineering task is improve ambiguous fallback labeling with a separate unseen evaluation set, then isolate and verify dependencies. Next release evidence requires an authorized local model runtime and the independent operator checklist; production/customer actions need separate authorization. Do not repeat completed baseline research or reset preserved data.
