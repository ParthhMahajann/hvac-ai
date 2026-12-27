# First-pilot materials

Use the [buyer discussion copy](../../output/pdf/HVAC-office-review.pdf) for a walkthrough of five fictional decisions and the proposed terms. No material has been sent. Keep the rest of this directory internal unless the owner specifically approves a handoff.

1. Use outreach-and-call.md to qualify the office. All messages are drafts.
2. Walk through demo-guide.md. Open work excludes warranty history, available under All statuses.
3. Review proposal.md with the budget owner. Negotiate capped volumes, stop terms, responsibilities and actual delivery hours.
4. See ../../docs/ONBOARDING_AND_DATA_CONTRACT.md for the sanitized request and templates/ for the complete fictional export.
5. Fill pilot-report-template.md at baseline, day 30 and day 60. Keep the frozen comparison denominators.
6. Run python deliverables/commercial/economics.py from the project root. Supply an edited scenario.json path as an argument. The example assumes 50 cases, $35/hour, $20 infrastructure, $75 acquisition, three onboarding and five inclusive review hours. It yields $275 agency contribution before fixed overhead and taxes, $7.50 service cost per case, and $1,750 illustrative buyer net with one genuinely incremental job. Zero/negative one job yield minus $750/minus $3,250. Null incremental_jobs withholds buyer net. Source receipts, refunds, paid job costs and actual operating time must replace assumptions for a real report.
7. Give the operator blind-cases.csv alone. Keep answer-key.csv separate until timing and labels are locked. Development examples below are separate from the blind set. Compare review time including verification and correction.
8. Release authority and evidence are in ../../docs/RELEASE_READINESS_MATRIX.md.

Development examples reserved for future tuning: “I need the certified efficiency sheet for my rebate application” (verify missing facts), “Please move the advisor callback to lunch on Wednesday” (timing), and “Our receipt and work order use different unit numbers” (billing evidence hold). Use separate development inputs for future changes. Keep all measurement sets out of tuning.


## Timed operator study

The [office study](operator_study.py) measures how a precomputed topic hint changes review time and accuracy on the 104 fictional messages. It is separate from the older 100-row ten-label exercise. Do not treat either worksheet as independent buyer acceptance.

1. A coordinator runs `python deliverables/commercial/operator_study.py` in the project root. The command prints a new folder under data. Give A.csv and B.csv to separate experienced reviewers who have never seen these messages. Keep the key, benchmark, results and other reviewer's file out of view. Record experience, date, method, agreed labor rate, interruptions and conflicts separately. Use only fictional records.
2. Each participant works through their one file in order, without other aids or discussion. Each gets 52 blank suggestions and 52 precomputed local Qwen plus policy suggestions in shuffled order. Each record appears once per participant, once blind and once assisted across the pair. The assisted hint does not authorize any action.
3. Use one category from comparison, financing, maintenance, repair, replacement, timing, uncertain. Unclear, unsafe, manipulation or contact withdrawal means uncertain and staff escalation. Copy the supporting record ID into cited_record. Time from revealing the message to recording the checked final answer. Enter whole review_seconds including corrections and verification, minimum one second. Enter correction_seconds as the subset spent changing the initial conclusion, zero if unchanged. No estimating missing times or deleting hard cases. Save UTF-8 CSV with the original order and headers.
4. Keep originals and completed copies separate. Lock both files before a third reviewer adjudicates any disagreements against the actual source. Return completed A.csv and B.csv in the printed study directory. Run `python deliverables/commercial/operator_study.py --score data/operator-study-EXAMPLE --hourly-cents 3500` with that folder and the agreed rate. The example $35/hour is hypothetical. The scorer refuses missing times, excess correction, reordered inputs and edited suggestions. It cannot detect fabricated entries or certify that two different people took part.
5. Report both counts, correction and inclusive times, cent-rounded labor per case, label disagreements, observed risks and any time saved. Do not add correction twice. Pricing requires infrastructure, waiting time, onboarding, acquisition and supervision costs as well. Precomputed hints omit model waiting time. This test measures single-record topic verification only. Separately time full office work against the buyer's normal process and compare ledger outcomes. A parity or savings claim requires independently validated labels, adequate sampling, real outcomes and agreed thresholds. Keep all human fields blank until performed.
