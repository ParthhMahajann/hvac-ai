# Paid pilot readiness plan

Parth and Harsh’s offer is a supervised 30-day estimate recovery pilot for one branch and up to 50 eligible households. The configured offer starts at $650 with $599 per month as the continuation assumption. The customer review rated readiness 3/10. Release requires passing every applicable gate and leaving zero unmitigated blockers. Checks beyond the standard paths include malformed imports, realistic customer language, cold model fallback, concurrent replay, and recovery after a restart.

| Gate | Required acceptance evidence | Scope |
|---|---|---|
| 1. Correctness | Emergency and service-area cases route correctly. Ambiguous and declined estimates cannot be accepted. Unusable imports cannot interrupt remaining records. Changes reconcile to the ledger. Renewal replay extends one term once. Each defect has a regression and a valid control case. | Local, now |
| 2. Operator controls | Rehearse CRM intake, advisor approval, first send, reminder, reply, opt-out and hold. Confirm role and branch boundaries, capacity and scheduling decisions, backlog review, bounded fallback and audit history. | Local, now |
| 3. Results and operability | Reconcile simulated payments, refunds and scorecards. Run the browser and automated suites with fresh databases, record startup and recovery, and confirm the main DB hash. A second operator runs the presentation from the runbook. | Local automation now. Independent rehearsal needs an operator. |
| 4. Contractor onboarding | Approve a masked CRM mapping and reconciliation, documented eligibility and channel permission, authorized identities and provider sandbox, support and incident ownership, recovery and rollback. Define fee, cohort, measurement and owner review in writing. | Separate authorization and contractor participation |
| 5. Controlled paid pilot | Run the authorized 30-day pilot with a human approver, confirmed ownership, hold and stop controls. Review reconciled day-30 and day-60 results, exceptions and uncertainty. | Separate authorization and real pilot evidence |

The master specification governs the application. All work in the current workspace uses fictional data, loopback and provider simulation. Re-test any failure after its fix and run the standard workflows for regressions. Record evidence and remaining gaps in [BUILD_STATUS.md](BUILD_STATUS.md) and [TEST_REPORT.md](TEST_REPORT.md). The pilot readiness rating stays open until the operating and contractor gates are evidenced.

## Supervised operating sequence

| Handoff | What the operator must be able to show |
|---|---|
| Before cohort freeze | Preview the masked CRM import, reconcile record counts and balances, and resolve missing dates, unclear consent, duplicates and unknown quote status. Assign an advisor and a second reviewer for exceptions. Confirm the customer, branch, source, purpose and channel for each eligible contact. |
| Before an outreach approval | Show the verified facts, latest reply, authorized recipient and current opportunity status. Pause for uncertain scope, safety, missing consent, a confirmed opt-out, an existing sequence, stale source data or unclear advisor capacity. Use the actual reply to confirm one named quote option. |
| Daily review | Keep the decision, actor, evidence and outcome in the branch record. Escalate safety and reply disputes to an appointed person. Hold effects when outcome or event identity is uncertain, then verify the record before retrying. |
| Weekly review and close | Compare the original and updated eligibility lists, approved contact counts, reply outcomes, appointment state, paid invoices, refunds and exceptions. Keep descriptive reporting separate from estimated incremental value. Hold the estimate for incomplete or missing comparison data. |

Before enrolling a contractor, agree who owns approvals, escalations, reporting and incident response. Carry out a recovery drill using a disposable backup. Define conditions for pausing the pilot, correcting a bad import, and ending the engagement. The local demo can rehearse these decisions while contractor-specific permissions and operating ownership remain open.

## Evidence checkpoint on 2026-12-20

Gate 1 passed the cases reproduced in the customer review. The extended suite passed 54 tests, including the normal cases, renewal replay, cross-sequence approval blocks and reschedule confirmation. For gates 2 and 3, Windows Chrome exercised A–G at two viewport sizes and specifically verified a persisted reschedule. Intake and quote opening now give staff explicit holds around unsupported actions. Demos still use a narrow fictional service-zone map and local template outreach. Channel-by-purpose permission, staff workload decisions, automatic retry processing, and independent rehearsal do not have complete evidence. Gates 4 and 5 remain open. [Test evidence](TEST_REPORT.md)

Implementation choices for this checkpoint are a standalone, exact-option reply requirement and a 30-day eligibility window for local membership renewal. Ambiguous replies stay in review. A renewed term falls outside the window, so replays return the active term without another extension. Existing workspace data has not been rewritten. Invalid previously imported estimates with missing dates are excluded from recovery.

## Evidence checkpoint on 2026-12-21

The local permission, retry and advisor-capacity checks in Gate 2 are implemented. Permissions bind an exact fictional address to email or SMS and to estimates, renewals, feedback or collections. Broad consent alone holds delivery. Retries keep the approved draft, check current permission and recipient, recheck the assigned advisor’s availability and quota, and move to staff review after three failures. The demo clock processes due retries, and staff can retry an eligible task from the command center. Capacity uses a configurable daily successful-send quota and persists usage atomically. Current default is 12 successful sends per enabled advisor per local demo day. [Operator rehearsal](DEMO_RUNBOOK.md#rehearse-outreach-controls-on-disposable-data)

Fresh Chrome and native restart checks support Gate 3. Physical audio, a disconnected laptop rehearsal and independent operator acceptance remain open. The broader production onboarding and supervised pilot gates remain open. Model-generated, evidence-grounded outreach text is also outside the current template-based workflow. See the [test evidence](TEST_REPORT.md).

The [final local rehearsal checklist](FINAL_LOCAL_REHEARSAL.md) defines the outstanding operator evidence and result format. Await actual results before updating the readiness rating.
