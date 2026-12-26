# Customer review of the HVAC Revenue Operations demo

Review date 2026-12-20. Viewpoint is the owner of a residential HVAC business considering the $650, 30-day estimate-recovery pilot and $599 monthly continuation. Ratings are reviewer judgments based on local evidence. All customer, job and payment data in this review are fictional.

This report records conditions at review time. Subsequent fixes, retest evidence and unresolved paid-pilot gates are tracked in the [paid pilot readiness plan](PAID_PILOT_READINESS.md).

## Buying decision

**Overall local demo score is 6.5/10. Paid-pilot readiness is 3/10.** I would take a guided follow-up demo. I would hold payment and real customer data until the safety, quote acceptance and CRM integrity findings are resolved. The strongest part is the revenue story. An owner can follow a quote from import to scheduling, payment and refund, with amounts they can trace. The least convincing part is what happens when ordinary customer language or a messy handoff departs from the prepared script.

## Scorecard

The overall score is the weighted mean rounded to one decimal. Five means useful with material gaps. Eight means convincing in normal demo use. Ten requires consistent, independently repeatable behavior across the applicable acceptance checks. The paid-pilot score separately reflects the operating controls and evidence a buyer would need to entrust customer records and workflows.

| Area | Weight | Score | What the buyer sees |
|---|---:|---:|---|
| First run and daily workspace | 10% | 7/10 | Clear demo labeling, readable overview and actionable queues. Quote and audit views expose raw IDs and JSON. The estimate detail shows steps and actions before they are available, leaving staff to discover prerequisites. |
| Estimate recovery and local AI | 20% | 8/10 | Clear grouping of quote options, visible evidence, advisor approval and a credible recovery journey. Reply wording can lead to the wrong option being recorded. Drafts use templates and cold inference can take a minute to fall back. |
| Intake, safety and consent | 15% | 4/10 | Standard CO and gas-wording tests, human handoff and opt-out checks work. A hazardous paraphrase entered the routine queue. Out-of-area intake was classified as routine repair, with service-area decisions left to staff or later scheduling. |
| CRM import and data quality | 10% | 4.5/10 | Preview, confirmation, source mapping, and normal import work. A valid-looking incomplete estimate got through preview and commit and broke the dashboard. Customer onboarding would still require help mapping actual exports. |
| Scheduling, dispatch and waitlist | 10% | 8/10 | The customer can see exact-slot replacement, job progression, confirmation and overlap checks. Rescheduling exists in the API and lacks a comparable staff-facing control. |
| Invoices, payments and refunds | 10% | 5/10 | The normal payment and refund flow reconciles cent for cent, and direct payment approval is enforced. CRM import allowed an already paid invoice to be revised below collected payments. |
| Pilot reporting and offer clarity | 10% | 8/10 | The dashboard distinguishes open and eligible pipeline. Frozen cohorts, explicit costs, comparisons, report export and the calculator help an owner see how they would judge the pilot. Simulated figures do not establish recovered revenue or attribution for a real contractor. |
| Memberships and feedback | 5% | 6/10 | Renewals and neutral feedback show useful follow-on work. Repeat renewal clicks created duplicate drafts and extended the same membership a second year. |
| Voice and equipment | 5% | 6.5/10 | Local speech and OCR support a guided demo and allow human correction. Cold transcription is slow, and live microphone and audible playback still require the presentation laptop. |
| Reliability, local operation and access | 5% | 7.5/10 | Disposable restart/reset evidence, browser isolation and branch/role controls support the demo. A signed fictional session and local provider simulations leave production identity, integrations and operating support outside the verified scope. |

## Findings to resolve before a paid pilot

| Priority | Finding | Observed effect and acceptance condition |
|---|---|---|
| Blocker | Intake missed a hazardous paraphrase | A direct CO alarm report escalated. An electrical burning smell with haze was classified as routine repair. When warning signs are present, the record should show an urgent handoff and block routine booking and outreach. |
| Blocker | Exact-option acceptance can contradict the customer’s reply | A reply accepting one option and declining a second still allowed the declined option to be recorded as accepted. Only a clear affirmative acceptance of the chosen option should advance the quote. Negative and ambiguous replies should stay in review. |
| Blocker | An incomplete CRM estimate can disable the dashboard | Import preview and commit accepted an open estimate with a missing creation timestamp. The dashboard then returned HTTP 422. Required business fields should be checked during preview, and an invalid batch should leave the working dashboard intact. |
| High | CRM import can create an overpaid invoice state | An approved imported invoice revision reduced its total to $8,049 while $8,050 remained recorded as paid and the invoice retained paid status. The import should reject the change or require a separate reconciled adjustment. |
| High | Renewal actions are not repeat-safe | Preparing the same renewal twice created two task IDs. Confirming twice extended the membership twice. Repeated clicks or delivery retries for one renewal should produce one draft and one term extension. |
| High | Service area and workflow guidance require staff judgment | Intake accepted a fictional outside-area enquiry as routine. Quote review displays raw identifiers and allows users to attempt steps that will be rejected. Show a clear out-of-area disposition and the next permitted action at each step. |

All reproduced cases used a separate seeded SQLite database. Structural SQLite integrity and foreign keys still passed after those actions, so business assertions are necessary in addition to database integrity checks. [Disposable case evidence](../data/customer-review-y9ve9xsi/evidence.json)

## What would justify buying the pilot

1. Close the blockers and rerun them through the same browser or import path staff would use. Include obvious hazards, paraphrases and ambiguous responses in review cases.
2. Reconcile cancelled, changed and re-imported quotes and invoices against a masked contractor export. Walk an advisor through customer reply, evidence, approved draft and the next available action without using record IDs.
3. Use the pilot report to agree on the eligible cohort, outcome definition, staff time and review cadence before the 30-day clock starts. Verify real provider authorization and separate production acceptance before any real customer outreach or payments.

## Coverage and limits

This review covers the application as a local demo and the supplied test harnesses. The browser rehearsals exercise Windows Chrome and simulated workflows. Some scenario transitions use the API and are recorded in the scenario evidence. Real customer/provider integration, physical microphone and speaker sound, a disconnected presentation machine, formal accessibility conformance and a live contractor pilot remain outside this verification.

| Verification in this review | Result |
|---|---|
| Automated application suite | 46 passed in 150.12 seconds. Python compilation and JavaScript syntax checks passed. The suite covers seed integrity, CRM, authorization, approvals, scheduling contention, ledger replay, media validation, AI fallback and pilot calculations. |
| Chrome smoke and A–G | Passed all seven scenarios at 1366×768 and 1920×1080, with zero page errors and external browser requests. Checked the overview and estimate evidence visually. The smoke overview loaded in 2.65 seconds. [Scenario evidence](../data/browser-scenarios/evidence.json) |
| Imported estimate to simulated net collections | The full Chrome flow completed in fallback and again with live local AI after a 20.98-second warm-up. Live review took 15.844 seconds. Both flows reconciled $11,000 in payments and a $500 refund. The first cold live-model run reached its 60-second timeout and fell back. [Fallback journey](../data/flagship-acceptance-ticng766/evidence.json) · [Warmed live journey](../data/flagship-acceptance-0g8jbbk6/evidence.json) |
| Voice and equipment | Chrome captured the fixture through a synthetic audio device, transcribed it, recorded intake and invoked an installed voice. Windows OCR read the synthetic label and the staff correction persisted. Stop-to-transcript took 120.52 seconds during concurrent verification. [Media evidence](../data/media-acceptance-73cqtdex/evidence.json) |
| Ubuntu and main database isolation | WSL Ubuntu launched on a fresh test database and served loopback health and local JavaScript. Startup reported 26.35 seconds during concurrent verification. The main database hash matched before and after. [Platform evidence](../data/customer-review-platform-08dz71hx/evidence.json) |
| Windows persistence and restore | A saved enquiry survived a server restart. Reset reseeded the disposable database, and the backup retained the enquiry. Native startup and restart reported 5.40 and 3.63 seconds. An earlier test process held an SQLite connection open during reset and received HTTP 500. The normal closed-handle repeat passed. [Windows evidence](../data/customer-review-windows-tqey6ay8/evidence.json) |
