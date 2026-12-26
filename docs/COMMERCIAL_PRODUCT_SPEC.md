# Commercial product specification and change record

Build from 93775f3. The office manager opens a branch-scoped queue of actionable estimate and billing exceptions. The owner reviews eligible potential, approved unbilled exposure, receivables, disputed overlap, unknowns, signed receipts, direct costs and contribution separately. A staff member can filter by source, review current evidence and identify an exact recipient before approving a callback draft. Closed and historical cases remain available under All statuses. The same working filter applies to exported evidence. Source and review health supplies latest mapped revision, overdue/failed counts, session role and runtime mode.

A case balance uses signed payment events through the controlled local clock. A future receipt becomes eligible at its event time. Imported future payment dates are already rejected. An imported receipt with a distinct external ID across two source systems still needs a human crosswalk. Audit time is controlled demonstration time. Staff productivity requires recorded inclusive labor time.

The download contains 32 fictional source rows spanning all canonical entities. Use the guided mapper under Map a CSV for single-entity files. Use the existing CRM JSON history importer for the complete batch. Review the original CRM schema and validate on a masked export during separately authorized onboarding.

Milestone evidence under data/commercial:
- Baseline branch and SHA-256 manifest before.csv. Previous 100 tests and bounded 19-case Terra results documented at 93775f3. Main risk was case/report disagreement and historical rows in daily work.
- Correctness and queue checkpoint 53320a5. red.log reproduced the future receipt bug before the fix. Browser checks verify draft approval, invalidation, filters and export.
- Onboarding package, test_commercial.py and package-test.log: 2 passed in 10.39s. Manual Terra switch and selected-channel freshness rules retained.
- Fresh evaluation corpus, blinded worksheet and frozen answer key in deliverables/commercial. See benchmark findings below. Finance outcomes are independently checked via exact ledger tests.
- Final operating documents and evidence are listed in RELEASE_READINESS_MATRIX.md and TEST_REPORT.md.

## Benchmark protocol
Use blind-cases.csv without answer-key.csv and hide benchmark output. An experienced office operator reads the latest record and writes a category, evidence ID and action. Time each case including verification and correction, with correction seconds recorded as a subset. Randomize order for a second assisted pass and counterbalance which cases are seen first. Log experience, hourly rate and errors. Cost per reviewed case equals inclusive seconds times hourly dollars divided by 3600. Resolve subjective disagreements with a second experienced reviewer.

100 separately written synthetic messages, ten each for warranty, financing, timing, comparisons, repair, maintenance, replacement, ambiguity, hazards and opt-outs. The mixed routing/category label space makes the raw keyword score descriptive only. Answer key was written before inference. Existing 19 cases remain regression only. No parameter or prompt tuning in this release. Frozen 100-case bounded fallback scored 10/100 category, current-message relevance 0/100, 100/100 abstentions, 100/100 template outputs, 100% fallback rate. Baseline keyword matches 18/100. All 100 policy routes agreed, including 10/10 hazards and 10/10 opt-outs. Median fallback call 0.015 ms and maximum 0.091 ms, excluding source retrieval and UI. Full per-case outputs in benchmark.json. These tests use one latest record per case. Real-world multiple-source ambiguity and human labels require a separate study. Prior Terra 19/19 and Qwen 10/19 category, 3/19 current citations are historical results on a different pipeline. No new personal CLI inference or paid API calls.

Suggested acceptance: all exact financial and defined permission/safety tests pass, zero unauthorized effects. Before discretionary AI automation require at least 90% independent category agreement and relevant citations on a fresh representative sample, zero unsupported commitments, and lower median inclusive human cost at equivalent accuracy. Classifier quality and human timing remain open. Personal Terra is excluded from any proposed paid fulfillment.

| Fresh case group | Cases | Keyword category matches | Fallback category matches | Current evidence citations |
|---|---:|---:|---:|---:|
| comparison | 10 | 0 | 0 | 0 |
| financing | 10 | 1 | 0 | 0 |
| hazard | 10 | 0 | 0 | 0 |
| maintenance | 10 | 2 | 0 | 0 |
| optout | 10 | 0 | 0 | 0 |
| repair | 10 | 10 | 0 | 0 |
| replacement | 10 | 3 | 0 | 0 |
| timing | 10 | 0 | 0 | 0 |
| uncertain | 10 | 0 | 10 | 0 |
| warranty | 10 | 2 | 0 | 0 |

Additional financial answer sheet: 10/10 exact through the real findings engine, including a one-cent residual, full refund, disputed overlap, zero authorized warranty, no-charge work, missing invoice and missing work order. Use deliverables/commercial/finance_benchmark.py. A new regression introduced a later-dated receipt into a disposable historical snapshot and reproduced the cutoff error before repair. The original selected-channel case (100-day-old email, fresh SMS) remains in the complete suite.
