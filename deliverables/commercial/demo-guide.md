# Revenue assurance operator runbook

For the named sign-in demo follow the [protected office procedure](../../docs/OFFICE_RUNBOOK.md). Sign in and open Q0000 for an estimate, then RA-J-balance to compare the ledger. The launch instructions below cover the separate role-picker simulation.

Use only newly isolated fictional data. Never select/reset `data/demo.db`, its backups or incident snapshots. Existing demos, model service and Git history must be preserved.

## Start and stop on Windows

```powershell
Set-Location E:\hvac-ai-demo
.\start-assurance.ps1 -Port 8093
```

The script creates a unique directory and database under `data/`, imports `fixtures/assurance-valid.json` through the canonical staged API, and launches loopback in deterministic fallback. Open the printed URL with `/?view=assurance`. Select **Charlotte / owner**, then **Start session**. This is fictional demo identity, not real authentication. Ctrl+C stops this instance. It does not stop any existing model/app service. Save the printed database path to resume without reinitializing:

```powershell
$env:HVAC_DB='E:\hvac-ai-demo\data\<your-created-run>\assurance.db'
$env:HVAC_TEST='1'
$env:HVAC_AI_PROVIDER='fallback'
python -m app.launch --port 8093
```

Use the actual run directory; do not literally use the placeholder. To replay cleanly, stop and run `start-assurance.ps1` again; it creates another database and preserves the old session. No reset command is needed. `app.assurance_demo` refuses an existing target, non-project path or missing test flag. To use an already authorized/available loopback Ollama runtime, set `HVAC_AI_PROVIDER=ollama` before launching the selected existing synthetic database. Do not start or install runtimes as a workaround for a denied action. Inference has a 60-second request bound; use fallback if slow. The held-out run found actual classification/evidence weaknesses: always inspect source facts.

For Ubuntu on the already configured environment, create a new `data/` directory with `mktemp -d -p data assurance-demo-XXXXXX`; export its absolute `HVAC_DB` ending `/assurance.db`, `HVAC_TEST=1`, `HVAC_AI_PROVIDER=fallback`; run `python -m app.assurance_demo`, then `python -m app.launch --port 8093`. This upgrade was validated on native Windows; new Ubuntu execution was not rerun.

## Ten-minute walkthrough

| Time | Action | Expected evidence / what to explain |
|---|---|---|
| 0–1 | Open Revenue assurance | Potential, receivables, disputed overlap and actual ledger totals are separate. All records are fictional. Unknown amounts stay UNKNOWN. |
| 1–3 | Map a CSV, choose customers and paste `fixtures/assurance-customers.csv`. Read columns, inspect mapping, validate, check exact approval and commit. Then choose billing_evidence and paste its template, validate and approve the exact financial preview. | Replaying the same source/name and revision is unchanged. Use `fictional-assurance` as source to replay the preloaded batch. For a rejected row, map jobs CSV with a malformed `start` date. Preview reports errors and disables commit. Do not change the staged input after approval. |
| 3–5 | Queue search `Q0000`, workflow Estimates, Review. Analyze latest evidence. | One decision worth $9000, with $9k/$11k/$13k alternatives. Review current interactions/calls as well as the original labor question. Inspect displayed mode and evidence. Unknown labor/financing terms go to advisor. Choose Approve callback draft, enter verified facts/unknowns, confirm recipient/channel/purpose, Record decision. Approval appears with exact recipient and revision; no message is sent. |
| 5–7 | Clear search; choose Billing. Search and open `RA-J-missing`, `RA-J-balance`, `RA-J-warranty`. | Missing invoice: $800 supported by `RA-WO-missing` and `RA-AUTH-missing`. Balance: invoice `RA-I-balance` $1000; `RA-P-600` +$600 and `RA-R-100` −$100 => $500 net/$500 balance. Warranty: $0 authorized, excluded. `RA-J-approved-extra` has $200 gap and separate $1000 invoice balance. |
| 7–8 | Open `RA-J-unapproved`, `RA-J-unknown`, `RA-J-stale`, `RA-J-disputed`, `RA-J-consolidated`. | Unknown extras/history/stale source are held, dispute counted only in disputed bucket, consolidated work excluded against same-household invoice. Assign role, record decision evidence and optionally resolve. Resolution is staff workflow, not proof of collected money. |
| 8–9 | Demonstrate replay and opt-out using existing Customer 360 / recovery workbench controls. Return and Run daily review. | Repeat scans retain case IDs. New reply or contact suppression removes old approval. Existing simulator is the only delivery path. Source-change audit remains visible. Advance controlled clock from existing AI command center to demonstrate overdue escalation and 48-hour approval expiry. |
| 9–10 | Export filtered evidence, expand Operating metrics and pricing sensitivity. | Compare source rows to cents. Staff time stays UNKNOWN unless actually measured; include AI correction in total. Day 30/60 comparison may be withheld. $3600 is illustration, not observed outcome. Set incremental jobs to 0 then −1 and uncheck reliable comparison. Explain open buyer/provider/operator gates. |

Choose exact Review button names when a source search also finds a consolidated reference. Table scrolls within the queue at phone width. Use Previous page and Next page to review all matches in groups of 100. Clear filters to return to the complete queue. Mobile navigation can scroll within the header menu.

## Shorter demonstrations

90 seconds: open dashboard; search Q0000 and explain one $9000 decision; show `RA-J-missing` $800, `RA-J-balance` $500, and warranty $0. End with the source evidence, approval boundary and UNKNOWN operating inputs.

Five minutes: dashboard; replay a mapped household CSV; Q0000 source review and safe draft approval; missing invoice/balance/warranty; export; explain $3600 illustration and open release gates. Full ten-minute script adds rejection, consolidated/disputed cases, source invalidation and timing controls. Presenter timings here are planned allocations, not measured human rehearsal results.

## Independent human quality comparison

Use `fixtures/assurance-human-comparison.csv` and the messages/source IDs in `assurance-heldout.json`. Hide expected labels and AI output while an experienced HVAC office operator independently labels each message and identifies supporting records. Record experience, actual review seconds, included correction seconds and hourly labor cost. Then reveal baseline/model suggestions, record corrections and disagreements, and have a second reviewer adjudicate labels. Cost/case = inclusive seconds × hourly cents / 3600; do not add correction time again. Compare category accuracy, relevant evidence, safe abstention, commitments and review effort by category. No parity claim until the same cases have actual independent, timed results. Keep v1 held out; use a separately labeled set for any tuning.

## Recovery and verification

No model: keep fallback visible, inspect records and use safe callback draft. Invalid proposal/evidence: system falls back; never accept invented facts. Stale preview: regenerate and reapprove. Stale case revision: reopen source detail and review again. Financial inconsistency: record NEEDS_EVIDENCE and reconcile source; never edit a guessed amount. Failed launch: read printed loopback port/log, retain database, choose another port. Backup while stopped or use SQLite backup API to a new path; verify integrity and foreign keys before resuming a restored clone. Native restart/clone evidence is recorded in the test report. Do not overwrite an existing preserved file.
Commercial console opens on Open work. Choose All statuses to inspect the warranty exclusion. Confirm the recipient shown after selecting email or SMS. Personal Terra requires the separate marked personal demo and explicit owner confirmation.
