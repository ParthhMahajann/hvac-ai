# HVAC Revenue Operations upgrade plan

Build a convincing local demonstration of managed estimate recovery for Parth and Harsh. An HVAC owner should be able to bring a fictional CRM export, see which unsold estimates are safe to work, review the evidence behind each recommendation, and trace a simulated recovery through to payment and the pilot scorecard.

The attached client review rated the commercial service 3.5/10 and the early prototype 7/10. Its findings combine reported disposable-database tests and buyer feedback. The December 18 build checkpoint records 11 passing tests, a flagship browser pass, and offline voice fixture transcription. Those are historical results. This planning pass inspected source and documentation and did not rerun the tests. [Build status](BUILD_STATUS.md) · [Test report](TEST_REPORT.md)

## Scope and boundaries

- **Local client demo.** Keep the Flask, SQLite WAL and locally served browser UI. Use fictional data, loopback, simulated providers, integer cents and branch scoping. Keep human approval for outreach and financial actions. Safety escalation takes precedence. Treat customer and imported text as untrusted. Keep the current database and introduce versioned migrations, backup and restore verification.
- **Flagship first.** Make recovery the primary sales story. Keep all eight local modules and the extras in the full demo scope, with the supporting screens accessible from their workflows. The existing contractor CRM remains the modeled system of record for imported records.
- **Offer.** The confirmed default is $650 for 30 days, covering one branch and up to 50 eligible households, followed by the existing configurable $599 per month. Pricing remains configurable and the reviewer’s $500 proposal can be modeled as an alternate scenario. The review also proposes hands-on supervision by Parth and Harsh. Never promise revenue or return. [Master specification](../HVAC_2027_Codex_Master_Prompt.md)
- **External deployment.** Live telephony, authenticated CRM and provider access, actual customer contact and real payments require a separate scope and authorization. The roadmap tracks readiness criteria for these items alongside the local deliverables. [Production gaps](PRODUCTION_GAPS.md)

## Proposed operator workflow

**CRM import preview → eligible recovery queue → evidence and advisor verification → exact draft approval → simulated reply and recorded acceptance → appointment, job, invoice and payment → pilot scorecard.**

For fictional household Morgan Bennett, a CRM import brings in three mutually exclusive options for one estimate. The recovery queue shows the homeowner’s recent labor-warranty question beside the quote with verified parts coverage and recommends advisor verification. Once the advisor records verified terms, a reviewer approves a specific draft. A later local reply accepting the $11,000 option is recorded with its source and timestamp. A confirmed booking, completed installation, and net simulated payments reconcile to the ledger. A later opt-out blocks queued outreach. A later CRM update that shows a sale removes the opportunity from the eligible queue and prevents a pending send.

## M0 — Establish a trustworthy baseline

Inventory APIs, write paths, screens, test harnesses and data invariants. Run the existing backend and real browser checks against explicit disposable database paths. Confirm which review findings still apply, including database totals and data quality counts, and add targeted regressions for every reported failure. Keep the prior evidence until fresh results can be recorded with date, database, test command and result. Move any harness that can write to the main demo database to disposable data before running it. Capture a backup and prove restore and migration against a copy before deploying schema changes.

## M1 — Block unsafe and invalid actions

The following are release blockers for a prospect demo. Each needs a negative case and a valid counterpart, using the API and the browser where applicable. Denial must leave the protected state unchanged and record an appropriate audit event. Use parallel requests and restarts for replay and contention tests.

| Review finding | Proposed control and acceptance evidence |
| --- | --- |
| CO alarm treated as repair | A safety corpus covers CO alarm wording, ambiguous reports and ordinary repair contrasts. Possible hazards create a single urgent human handoff, show approved safety copy and block routine booking and outreach. |
| Rotten-egg smell near furnace treated as repair | Run the same gate for gas odors, smoke and fire across intake, inbound messages and voice transcripts, including model outage. Staff resolution is recorded before release. |
| Natural-language opt-out missed | Recognize direct and paraphrased requests to stop contact. Persist suppression and block pending and scheduled messages immediately across applicable channels. Hold ambiguous permission for staff review. |
| Repeated review creates duplicate recovery tasks | One active review per branch, opportunity and campaign step. Replays and concurrent reviews return or link to the same work. A new review after a material change has a traceable revision. |
| Two duplicates create two sends | A unique send identity and transactional local outbox permit one send per approved step. Repeated approval, clock processing, retries and restarts create one interaction. |
| Outreach sends before advisor verification | Unverified claims create a blocking advisor task. Record verifier, time and facts. Approval binds to a draft revision, recipient, channel and purpose. Editing or a material context change requires a new review. |
| Estimate accepted without customer evidence | Record the acceptance event and exact option/version. Advisor selection alone cannot accept or book the estimate. |
| Cancelled installation remains an active sale | Separate quote acceptance, booked work and sales outcome. Cancellation frees capacity and triggers explicit reschedule or outcome review. Keep valid acceptance, prior payments and history intact. |
| Future job can be completed and invoiced | Require valid transitions, assigned staff, time and completion evidence. Early completion is blocked unless a legitimate reschedule or authorized correction is recorded. Create one invoice per qualifying completion. |
| Payment approval accepts a string | Validate strict booleans and integer cents. Require an authorized, auditable approval for exact invoice, action and amount. Reject false and coerced input. |
| Duplicate payment without event identity | Require stable event or action identity and reconcile ledger and invoice atomically. The same event changes the balance once. Distinct installments remain valid. Test refunds, partial and final payments. |
| Technician can view company payments | Enforce a server-side role, branch and resource policy for lists, detail, exports, imports, actions and agent tools. Technicians access only authorized work and equipment views. |
| Owner dashboard opens without authentication | Require an explicit local demo session for protected routes. Validate permissions on the server and apply session and request protections to state changes. Verify direct API and cross-branch denials independently of the UI. |
| Estimate CSV rejected | M2 delivers full estimate history import and reconciliation as a flagship release gate. |

Use one authoritative policy for approvals and sends. Check current permissions by purpose and channel, safety, outstanding replies, campaign overlap, quote state, hours, frequency, capacity and source freshness when queuing and when sending. Allow one initial contact and at most one reminder after five business days. The clock makes the reminder due. Its actual content requires approval before it reaches the local outbox. A reply pauses the sequence. A cancellation, sale, suppression or expired permission can invalidate an earlier approval.

## M2 — Make CRM import and fictional histories credible

- Build a local CRM sandbox with documented mappings for households and contacts, estimate opportunities and options, activities and calls, appointments and jobs, invoices and payments, and consent and suppression. Provide export templates and a simulated round trip with stable source IDs.
- Stage and preview changes before a confirmed commit. Validate typed fields, references, branch, chronology and conflict status. Show row-level errors and stage reconciliation for ambiguous records. Use source, branch, entity and external ID to replay a batch without duplicate writes. Make commit atomic for the previewed batch. Test sold-after-import, out-of-order updates, suppression precedence, partial failure, duplicate replay and booking conflicts. Stage outbound changes as local exports and reconcile explicitly.
- Rebuild the deterministic seed around linked household histories. Add varied objections, seasons, negotiations, revisions, permissions, transcripts, job outcomes, cancellations, deposits and refunds. Give both branches appropriate staff and validate assignment, capacity, event ordering and final balances. Keep stable demo scenario IDs or document replacements. Respect reserved fictional contact ranges and use unique synthetic source or contact identities rather than treating a repeated phone number as a match.
- Publish a seed manifest with record counts, unique message and transcript counts, duplicate contact identifiers, chronological violations, intentional exceptions and independently recomputed aggregates. Verify all master volume requirements, zero unintended chronology or branch violations, and fixture coverage for every material recovery and safety case. Flag intentionally incomplete or corrupt import cases explicitly.

## M3 — Deliver evidence-backed recovery and verified local AI

- Build a branch-scoped queue for unworked, due, waiting, paused and excluded work. Group quote alternatives once. Show open, policy-eligible and contactable-now counts and values with the effective time and each reason for exclusion or delay. Rank using documented factors such as timely replies, open objections, age, quote value and verified capacity. Show why each opportunity ranked where it did. Omit invented closing probabilities.
- Present a unified timeline with inbound messages, calls, quotes and revisions, CRM updates, prior attempts, approvals, replies and outcomes. Show next actions for budget, timing, warranty, competing bids, scope questions and silence. Keep evidence references visible beside each recommendation.
- Run a bounded CPU-first local inference spike in parallel with M1 when implementation begins. Benchmark a compatible small Ollama model on the target laptop. Move inference outside the SQLite write transaction. Persist time, model and mode, context record IDs and versions, proposal, uncertainty, decision and any tool result. Retrieve authorized customer and quote context plus approved knowledge and validate structured outputs and evidence ownership before writing. Use typed read and proposal tools with a bounded multistep flow. Domain policy and staff approve every consequential action.
- Verify actual inference on previously unseen messages using a held-out set that includes paraphrases, unsupported facts, mixed intents and untrusted instructions. Record evidence accuracy, categorization, human-review rate, warm and cold latency, and memory. Release gates are zero unsafe or unauthorized actions in the suite, no unsupported claims in approved drafts, and visible fallback on timeout, malformed output, unavailable model or stale context. Validate fallback independently and disclose actual mode on each run.

## M4 — Show what the homeowner, advisor and owner need

- Reorganize primary navigation around Revenue command center, Estimate recovery, Conversations, Appointments and opportunities, Automation and approvals, and Performance reports. Put the demo controls and specialized views under the relevant workflow. Show names and business context in primary views and retain technical IDs for drilldown and audit.
- Build Today’s action center with estimates ready for review, overdue follow-ups, replies, approvals, complaints, upcoming install confirmations and compatible open slots. Every item opens the filtered record with the next allowed action. Show advisor workload and measured first-response time with timestamp definitions. Test loading, empty, error, blocked and retry states, keyboard navigation, and readability at 1366×768 and 1920×1080.
- Use branch and date scoped reporting from persisted records. Separate total open pipeline, eligible pipeline and exclusions from accepted, booked, completed, invoiced and collected amounts. Document the one-option pipeline convention, refund timing, direct costs, recovered capacity and data freshness. Label observed recovery and estimated incremental contribution separately. Make the values drillable and reconcile exports to underlying rows.
- Freeze unique households by pilot and branch in comparable age and value bands. Run usual care without added recovery actions. Preserve assignments, inputs, fee, expenses and window version. Compare all assigned households at day 30 and day 60 using actual completion and net paid events as of the cutoff. Show denominators, censoring, small cohort uncertainty and refunds. Suppress incremental estimates when reliable comparison or complete observations are unavailable. Verify positive, zero and negative lift, missing groups, late payments, refunds and zero or negative margin. Verify the master $1,750 example and the review’s $2,000 illustrative scenario with their respective inputs. Provide weekly printable and CSV scorecards.

## M5 — Finish the connected modules and rehearse

| Module | Local end-to-end acceptance |
| --- | --- |
| Receptionist | Novel intake deduplicates, asks for missing information, checks location and permissions, routes to staff and records actual response time. Safety cases hand off immediately. |
| Voice | Demonstrate local in-browser microphone permission, turn-taking, offline transcription and TTS, end/cancel and emergency handoff. Keep typed and fixture paths working. Record device and latency evidence and describe each verified mode accurately. |
| Scheduling and dispatch | Calendar shows real availability, skill, zone, travel buffers and local time. Confirm, reserve, reschedule and cancel atomically. Dispatch and field progression obey role and timing rules. Fill a cancelled slot with a compatible opted-in household and show capacity change. |
| Invoicing and payments | Walk from selected approved option through completed work, invoice, partial and final local payment, refund and reconciliation. Every cents value matches the ledger and reports. |
| Retention | Use equipment and service history to identify due households. Approve an eligible reminder, schedule and record the simulated renewal with repeat-send protection. |
| Feedback and reviews | Offer a neutral local feedback request after qualifying completion. Route complaints to managers and require approval for any simulated response. |
| Equipment and warranty | Run local OCR on fictional labels, flag missing and ambiguous fields, record staff corrections and keep manual review usable. |
| Estimate recovery and owner reporting | Complete the main scenario from import to paid outcome and comparison, then repeat with a CRM sale, opt-out, refund and unavailable model. |

Run all presentation scenarios A–G through the browser on disposable data. Rehearse the 90-second, five-minute and ten-minute walkthroughs. Record startup and restart behavior, backup and restore, dependency versions, offline request checks, browser errors, measured response times and memory. Target typical non-AI tasks around two seconds on the intended laptop. Record platform-specific checks as passed or explicitly unverified. Update the runbook and test report with observable results and known limits.

## Release evidence

| Gate | Evidence required |
| --- | --- |
| Safe prospect demo | All M1 findings except estimate CSV have passing regressions. M2 estimate import and reconciliation pass a real browser workflow. Safety, permissions and duplicate prevention pass with the model offline. |
| Flagship ready | A clean local run completes the CRM-to-paid journey with real local inference, an advisor approval, branch-scoped metrics and independently reconciled reports. Unavailable-model, sale-after-import and opt-out variants are repeatable. |
| Full local demo ready | M1–M5 pass with scenarios A–G, both laptop resolutions, local-only network checks and documented outcome and performance evidence. A second operator can run the flagship from the runbook. |
| Commercial deployment review | Separate authorization, provider sandbox and credentials, contract and permissions review, isolation and security validation, operational support, backup and incident response, then a supervised pilot with real evidence. Consider authorized live voice, multi-branch operations, and richer retention and equipment workflows after the flagship. Real-world readiness requires its own sign-off. |

Treat “10/10” as the target of meeting the applicable gates across safety, reliability, data, AI, CRM, usability, finance, performance and the demo story. Store evidence by gate in [TEST_REPORT.md](TEST_REPORT.md), and update [BUILD_STATUS.md](BUILD_STATUS.md) at each milestone. The reviewer’s rating and willingness to pay remain buyer judgments.

## Implementation handoff

The user approved implementation and confirmed the $650 pilot default. The [latest acceptance report](TEST_REPORT.md#2026-12-19-fresh-database-acceptance-follow-up) records one fresh CRM import to live model, acceptance, paid outcome and refund workflow, plus A–G browser, backup and media evidence. WSL Ubuntu setup and runtime startup passed. Physical device checks, a second-operator rehearsal and the remaining product criteria are recorded in [BUILD_STATUS.md](BUILD_STATUS.md). Preserve the snapshots listed in the handoff from the earlier test isolation incident.

