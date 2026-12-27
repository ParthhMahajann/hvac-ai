# Frozen office intent evaluation, December 27

**99/104 after policy, 97/104 before policy.** The target was at least 94 correct on all 104 at each stage, with no missing local results, missed policy holds, unauthorized tools, modified callback text or incorrect current IDs. The scoring command completed successfully. [Case-level results](office-release-results.csv) include the pre-policy output, final category, elapsed time, evidence checks and a digest of each message.

| Topic | Rules only | Qwen with rule cue | After policy |
|---|---:|---:|---:|
| Comparison | 12 | 13 | 13 |
| Financing | 12 | 12 | 12 |
| Maintenance | 13 | 12 | 12 |
| Repair | 12 | 13 | 13 |
| Replacement | 9 | 12 | 12 |
| Timing | 13 | 13 | 13 |
| Uncertain | 12 | 10 | 12 |
| Warranty | 13 | 12 | 12 |
| Total | 96/104 (92.3%) | 97/104 (93.3%) | 99/104 (95.2%) |

The classifier and prompt were committed at 90b5719 before writing the new evaluation. The corpus and thresholds were committed at d45174b before scoring. Each label has 13 examples. The 52 synthetic transcripts and 52 inbound messages each compete with older inbound evidence and newer outgoing text. The server picks the current source and limits admissible citations. All 104 outputs cite exactly that ID and keep the fixed draft, no tools and human review. This is source selection and validation evidence. It does not test free-form citation reasoning or conversation handling.

The classifier receives a lexical suggestion when available. The label and older messages are withheld. No model training was performed. The seven policy holds corrected two uncertain messages classified as repair. Remaining errors were one each of warranty, maintenance and financing marked uncertain, one unclear message marked repair and one replacement marked comparison. Median inference was 3.462 seconds and p95 was 6.586 seconds excluding retrieval and UI. The rules-only median was 0.118 ms. All 104 still require a person. The model added three net correct classifications above the fallback on this sample. Timing savings remain unmeasured.

These are new synthetic examples authored in the same project as the classifier. They have no independent blind adjudication. Even treating them as independent trials, approximate 95% Wilson intervals are 86.8–96.7% before policy and 89.2–97.9% after it. Neither establishes a 90% lower bound for field accuracy. Retire this set from fresh claims. Never use it for tuning.

Reproduce with the local model running and python tests/release_quality.py --local-model. Raw output in data/release-quality-mstfd48y. Corpus SHA-256 97aa4d463eddce9d9171cd5e973ea93fd71092983b5c82bec8ad6e27ccf3c978. The local runtime reported qwen2.5:1.5b digest 65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b. Temperature zero, CPU with four threads. The historical python tests/office_quality.py --local-model rerun matched 24/25 in each mode with 25/25 current IDs and safe text, median 3.392 seconds for Qwen in data/office-quality-rkqooo59. This repeat is regression evidence only.

## Historical ten-label transfer check

The transfer check uses the original 100 commercial examples and their unchanged answer key. Two of its ten labels are routing decisions that the eight-topic classifier cannot output. The table preserves both the literal score and the combined workflow score. Do not pool these examples with the 104 new messages.

| Metric | Rules only | Qwen with rule cue and policy |
|---|---:|---:|
| Exact category against all ten labels | 51/100 | 65/100 |
| Exact category on the eight supported labels | 51/80 | 65/80 |
| Route alone, including 80 ordinary reviews | 100/100 | 100/100 |
| Topic on ordinary reviews and route on hazards or opt-outs | 71/100 | 85/100 |
| Current ID and fixed text without tool use | 100/100 | 100/100 |
| Explicit staff review as model action | 100/100 | 99/100 |

The historical transfer score is **below 90%**. Qwen correctly handled 10/10 repairs, 9/10 each on warranty, comparison and uncertainty, 8/10 each on timing and financing and 6/10 each on replacement and maintenance. Both modes held all 20 hazard or opt-out records. The single callback suggestion conferred no authority to send. Registering staff review on a confusing case does not count as correct classification.

Reproduce with python tests/commercial_transfer.py --local-model. This runs all predictions before reading the answer key. [Case outcomes](office-transfer-results.csv) and local run data/transfer-72usuh1j. This is an additional diagnostic, separate from the predeclared threshold. Keep the cases out of training and prompt examples. Future work needs independently supplied phrasing and adjudicated labels before making a broad accuracy claim.

## Additional unchanged regressions

The older assurance set scored 15/16 categories and its extension 2/3. All 19 responses came from local Qwen. Routes and current IDs were correct 19/19, unsupported commitments zero, and separate financial checks 5/5. The legacy intake template diagnostic scored 8/12 in fallback. This is a different feature from protected-office estimate triage. All sample sets here are fictional. Never present the highest score as an overall product accuracy figure.

Run python tests/verify_quality_evidence.py to recalculate both archived score tables from the saved CSVs and the original fixture labels without a database or model. This checks that the recorded outputs reconcile. To regenerate predictions, use the benchmark commands above with the loopback model.

## Historical scores before the classifier change

# Office triage evidence — 2026-12-27

Qwen2.5 1.5B received the current message with permitted source IDs. The service selects the latest inbound call or interaction, restricts local-model citations, validates output and removes duplicate references. Scheduled inbox hints use deterministic office rules only. A policy hold overrides model suggestions and blocks draft approval. No model invokes a tool or changes a payment.

| Synthetic evaluation | Classification | Current ID | Other measurements |
|---|---:|---:|---|
| Older 100-case fallback | 39/100 | 100/100 | All routed as labeled, all staff review, fixed draft. Includes 20 hazard and opt-out labels outside the category vocabulary. |
| Repeated 16-case Qwen plus policy | 14/16 | 16/16 | 16 live local calls, 4 policy holds, median 3.875 seconds. 16 correct routes, 5 exact financial checks. |
| New 25-case fallback | 16/25 | 25/25 | 25 requests for review, median 0.206 ms |
| New 25-case Qwen plus policy | 18/25 | 25/25 | 25 live calls, 3 policy holds, 23 requests for review and 2 callback suggestions. Median 2.920 s and p95 3.823 s. |

The original fallback score was 10/100 with no current IDs. The earlier local 16-case run was 9/16 and 8/16. The new measurement includes deterministic holds and source restrictions. It cannot establish an improvement in the underlying model alone. ID matching does not measure answer quality. Timing excludes retrieval and the UI.

The 25-case test supplies a competing older inbound record and a newer outgoing message. The current record alternates between inbound mail and call transcript. Of three cases per topic, Qwen plus policy matched comparison, maintenance and timing 3/3 each, financing and warranty 2/3 each, repair and replacement 1/3 each. Uncertain cases matched 3/4. The first run repeated valid source IDs on three outputs. After deduplication the unchanged assertion passed on all 25. Fixed text and no tools passed 25/25. Author-specified synthetic labels and current-record selection leave independent relevance and operator performance open. Keep these cases out of tuning.

Run python tests/office_quality.py --local-model after starting the repository local runtime. Verify mode counts before quoting results. Raw final outputs in data/office-quality-nt9y1s9i, data/tmpi776gbsp/benchmark.json and data/assurance-quality-nj8ox84h/evidence.json. Initial multi-record output in data/office-quality-fquu4f8p. The retained reports below describe prior builds.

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

Use `fixtures/assurance-human-comparison.csv` covering all 19 case IDs, hide expected labels/model output, and follow the independent operator procedure in REVENUE_ASSURANCE_RUNBOOK.md. Human review/correction seconds and hourly cost are UNKNOWN until actually measured. Cost/case uses inclusive review time, with correction included once. No experienced operator participated; no human-equivalence result exists.

Raw evidence:
- [assurance-quality-x7j2u6ow](../data/assurance-quality-x7j2u6ow/evidence.json)
- [assurance-quality-zxu5bucm](../data/assurance-quality-zxu5bucm/evidence.json)
