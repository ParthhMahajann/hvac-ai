# First-pilot materials

1. Use outreach-and-call.md to qualify the office. All messages are drafts.
2. Walk through demo-guide.md. Open work excludes warranty history, available under All statuses.
3. Review proposal.md with the budget owner. Negotiate capped volumes, stop terms, responsibilities and actual delivery hours.
4. See ../../docs/ONBOARDING_AND_DATA_CONTRACT.md for the sanitized request and templates/ for the complete fictional export.
5. Fill pilot-report-template.md at baseline, day 30 and day 60. Keep the frozen comparison denominators.
6. Run python deliverables/commercial/economics.py from the project root. Supply an edited scenario.json path as an argument. The example assumes 50 cases, $35/hour, $20 infrastructure, $75 acquisition, three onboarding and five inclusive review hours. It yields $275 agency contribution before fixed overhead and taxes, $7.50 service cost per case, and $1,750 illustrative buyer net with one genuinely incremental job. Zero/negative one job yield minus $750/minus $3,250. Null incremental_jobs withholds buyer net. Source receipts, refunds, paid job costs and actual operating time must replace assumptions for a real report.
7. Give the operator blind-cases.csv alone. Keep answer-key.csv separate until timing and labels are locked. Development examples below are separate from the blind set. Compare review time including verification and correction.
8. Release authority and evidence are in ../../docs/RELEASE_READINESS_MATRIX.md.

Development examples reserved for future tuning: “I need the certified efficiency sheet for my rebate application” (verify missing facts), “Please move the advisor callback to lunch on Wednesday” (timing), and “Our receipt and work order use different unit numbers” (billing evidence hold). The new release made no classifier changes.
