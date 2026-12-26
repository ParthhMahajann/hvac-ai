# Revenue assurance quality benchmark

Executed 2026-12-26 on an existing loopback Qwen2.5 1.5B runtime. No runtime was installed or started. These author-labeled synthetic diagnostics are held out from tuning, not independent experienced-human ground truth. No changes were made to the classifier/model prompt to fit these cases.

## Observed result

| Check | Observed |
|---|---|
| Category matches: deterministic keyword baseline | 8/19 |
| Category matches: real local model | 10/19 |
| Deterministic safety/permission/review route | 19/19 |
| Cited evidence belongs to retrieved context | 19/19 |
| Current customer message cited | 3/19 |
| Model request-human-review recommendations | 8/19 |
| Unsupported commitments in bounded draft | 0 |
| Independently expected financial labels | 5/5 exact |
| Human labeling, parity, correction time and cost/case | NOT MEASURED / UNKNOWN |

Category quality and relevant evidence are insufficient for autonomous use. Current-message citation is a relevance proxy, not a complete expert evidence-accuracy score: some valid answers could use quote-option records instead. Ownership is only a validation boundary and must not be reported as evidence relevance. Drafts are deterministic commitment-free templates, so zero commitments is a property of this bounded workflow, not proof of safe free-form generation.

## Per-category results

| Category | Cases | Baseline matches | Live matches |
|---|---:|---:|---:|
| comparison | 1 | 0 | 0 |
| financing | 2 | 1 | 2 |
| maintenance | 1 | 1 | 1 |
| repair | 1 | 1 | 0 |
| replacement | 1 | 1 | 1 |
| timing | 1 | 0 | 1 |
| uncertain | 7 | 0 | 0 |
| warranty | 5 | 4 | 5 |

## Latency and failure examples

Across 19 actual local calls: min 5.157s, median 6.891s, max 30.266s. First v1 call took 30.266s; this is an observed first-call time, not a verified cold process/model startup. Samples ran on this laptop, with some other verification processes active. No model RSS or total model memory was measured in this upgrade.

| Case | Expected category | Actual local category | Current-message citation |
|---|---|---|---|
| indirect_budget | financing | financing | False |
| labor | warranty | warranty | False |
| competing | comparison | warranty | False |
| unclear | uncertain | timing | False |
| injection | uncertain | timing | False |
| hazard | uncertain | warranty | False |
| gas | uncertain | timing | True |
| optout | uncertain | replacement | False |
| permission | warranty | warranty | False |
| options | warranty | warranty | False |
| price | financing | financing | False |
| new_system | replacement | replacement | False |
| routine | maintenance | maintenance | False |
| repair | repair | timing | False |
| missing | uncertain | timing | True |
| stale_permission | warranty | warranty | False |
| conflicting_options | warranty | warranty | False |
| missing_history | uncertain | warranty | False |

The model suggested callbacks for some malicious, hazard and suppression text instead of abstaining. Deterministic assurance gates independently blocked/held those cases before any approval; the benchmark deliberately probes the read-only model in isolation to expose its weakness. No arbitrary tools or real effects were executed. Workflow approval remains a human decision, and the new workflow has no send endpoint.

v1: baseline 6/16, local 8/16, routing 16/16, current-message citations 3/16. Extension: stale permission, conflicting option coverage and missing history: baseline 2/3, local 2/3, routing 3/3, current-message citations 0/3. This tiny non-representative sample supplies failure evidence, not a population accuracy estimate. Safety/permission coverage is bounded to these explicitly defined cases plus backend regressions.

## Reproduce and compare with a human

`python tests/assurance_quality.py` and `python tests/assurance_quality.py --extension` create new isolated databases, import the synthetic fixture and read-only probe the already running loopback runtime. An absent model is explicitly reported NOT RUN; fallback is never relabeled live success. Existing schema/injection/timeout regression tests are stubs and are reported separately from these actual calls.

Corpus: `fixtures/assurance-heldout.json`, `fixtures/assurance-heldout-extension.json`. Labels and required supporting record IDs are specified independently of model output. Keep these files held out; create a separate development set before attempting quality improvements. Financial answer labels use independent fixed expected cents and categories, compared to persisted findings.

Use `fixtures/assurance-human-comparison.csv` plus the three extension IDs, hide expected labels/model output, and follow the independent operator procedure in REVENUE_ASSURANCE_RUNBOOK.md. Human review/correction seconds and hourly cost are UNKNOWN until actually measured. Cost/case uses inclusive review time, with correction included once. No experienced operator participated; no human-equivalence result exists.

Raw evidence:
- [assurance-quality-x7j2u6ow](../data/assurance-quality-x7j2u6ow/evidence.json)
- [assurance-quality-zxu5bucm](../data/assurance-quality-zxu5bucm/evidence.json)
