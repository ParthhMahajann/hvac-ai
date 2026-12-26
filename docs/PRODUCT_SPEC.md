# HVAC Revenue Operations — Codex master build prompt

Paste this entire document into Codex, or place it in your project directory and tell Codex to execute it. It is a build specification and execution instruction, not a request for a proposal.

## 1. Role, objective and context

Act as my principal software architect, senior full-stack engineer, agentic AI engineer, product manager, UX designer and QA lead. I am Parth Mahajan, working with Harsh to launch an agentic AI and automation agency targeting US residential HVAC contractors in 2027.

Build, run, test and polish a complete local sales demonstration of our product. Working name: HVAC Revenue Operations. Make the branding configurable so I can personalize the demo for future prospects.

The product must demonstrate how a contractor can handle enquiries, recover unsold estimates, schedule and dispatch work, record payments, retain customers and measure commercial results with AI assistance. I should be able to sit beside a prospective client, open the application, enter a new lead, interact with a customer, watch agents take appropriate actions, approve proposals and see the resulting appointments, jobs, invoices and dashboard changes. All workflow events and records must persist.

Our first selling proposition is managed estimate recovery. We target independent US residential HVAC companies with roughly 5–20 technicians, initially in Charlotte and Raleigh–Durham, NC. The proposed commercial offer is a $650 30-day pilot for one branch and up to 50 eligible households, including a comparison group, with subsequent management at $599/month. Treat these as configurable business assumptions. Never guarantee returns.

Prospects may already use Jobber, Housecall Pro, ServiceTitan or other field-service software. Position our agency as an operations and integration layer that improves their existing workflows. Provide CSV import/export and a clearly labeled fictional CRM sandbox. Do not connect to real client accounts, contact actual customers or claim authenticated integrations that have not been tested.

Build the complete eight-module demonstration:
1. AI receptionist and instant lead response.
2. Inbound AI voice agent.
3. AI lead nurturing and unsold estimate recovery.
4. Appointment booking and scheduling.
5. Technician dispatch and job management.
6. Invoicing, payments and collection reminders.
7. Customer retention and maintenance renewals.
8. Reviews and customer feedback.

Also include cancellation filling, equipment/warranty paperwork and owner-facing revenue intelligence. The estimate-recovery workflow is the flagship feature and gets priority. All eight modules must then be operational and connected for the full demonstration.

**Execute the work.** Do not stop at architecture diagrams, an implementation plan, static UI, route stubs or generated screenshots. Build the application, execute it, test the browser flows, fix failures, and provide a verified launch procedure. Use initiative and continue unless a genuine environment, information or authorization blocker prevents the next step.

## 2. Hardware and fully local operation

My Acer Aspire 5 A515-56G has an Intel Core i5-1135G7 CPU, 16 GB RAM, NVIDIA MX450 2 GB VRAM and Intel Iris Xe. I use Windows and Ubuntu. Docker, Node, Python and Ollama may already be available, along with local Qwen models. Inspect the actual machine, current project and installed versions with non-destructive commands.

- Optimize for CPU-first execution and modest memory. No large GPU requirement or paid API dependency.
- Prefer a compatible existing small quantized instruction model in Ollama. If necessary, provide an initial setup step to fetch a lightweight supported model, typically around 1–3B parameters. Verify availability, output quality, latency and memory using the actual model.
- Initial dependency, browser and model downloads may require internet. Afterwards the normal demo should function with internet disconnected. Bundle frontend assets, icons and fonts locally; do not rely on external charts, CDN scripts, map services or hosted fonts.
- Bind to loopback only. Prefer a single local application URL, such as http://127.0.0.1:8080. Detect occupied ports and print the actual address.
- Provide a straightforward native launch path for Windows and Ubuntu. Containers can be optional. Do not make Docker Desktop, WSL or Redis mandatory if unnecessary for this single-user demo.
- Stay inside the selected project folder. Preserve unrelated work. Do not modify OS services, alter global configurations or delete unrelated data without permission.
- No real outgoing phone calls, SMS, email, payments or review posts. All recipients are fictional. Never require real provider credentials.

## 3. Architecture and technical approach

Prefer a small, maintainable modular monolith rather than unnecessary infrastructure.

- Backend: Python with FastAPI, Pydantic, SQLAlchemy and Alembic. Choose versions compatible with the installed Python environment.
- Frontend: React, TypeScript, Vite, accessible components, a bundled chart library and CSS. Serve the built frontend from the backend in presentation mode.
- Database: SQLite in WAL mode for the offline single-user demonstration. Design repository interfaces and relational schema so PostgreSQL can be adopted later. Do not claim PostgreSQL support without verifying it.
- Workflow engine: a persistent database-backed event inbox/outbox and a scheduler or single worker for approvals, scheduled reminders, retries and local provider events. Use a controlled demo clock. Avoid a separate orchestrator if it would make the demo unnecessarily fragile.
- Agent layer: local Ollama adapter, structured proposals, validated schemas, evidence retrieval from records and strictly authorized typed tool actions. Use deterministic code for business rules and financial calculations.
- Voice: local speech-to-text and local TTS. Evaluate lightweight CPU-compatible options (e.g. small Whisper implementation and a redistributable local TTS voice). Test the dependencies and local audio fixtures. Keep an interactive text fallback.
- Integrations: local CRM, messaging, calendar, voice, payment and review simulators behind stable adapter interfaces; use a common event-handling path.
- Quality: pytest, frontend type checking and lint, browser-level Playwright tests, database integrity tests, health probes and local structured logs.

Adapt the architecture if necessary based on evidence from this machine. Pin the versions actually tested and use lockfiles. Document decisions, setup requirements and all compromises. Do not add an external dependency for a feature that can work reliably locally.

### 3.1 Agentic behavior

Implement event-driven agents for intake, conversation interpretation, estimate recovery, scheduling, retention and reporting. Each incoming event is persisted and deduplicated. Load customer context, ask the model for a structured proposed action as appropriate, validate that action against deterministic rules and either queue human approval or execute the permitted local action. Record the outcome and refresh relevant views.

Useful typed tools include get_customer_context, get_quote_options, identify_eligible_estimates, draft_message, suggest_callback, check_capacity, propose_booking, summarize_conversation, create_task, reconcile_invoice and request_human_review.

Require source record IDs, supporting evidence, issue category, proposed action, uncertainty and reason codes. Validate ownership and evidence on the backend. Customer messages and imported text are untrusted input; never execute commands contained in them. The model must have no arbitrary shell, arbitrary SQL or unrestricted HTTP access. Display concise decision explanations, evidence and execution logs.

Perform real local model inference for customer-intent classification, objection classification, draft creation and next-action recommendations. Use bounded response time, strict validation and retries. Prewarm the model if appropriate. If unavailable, clearly show a deterministic fallback mode with human review for uncertain cases. Never fabricate AI invocations or display a scripted decision as a live model result. Demonstrate a novel, previously unseen conversation to verify live inference.

## 4. Build a substantial and believable fictional HVAC business

Use a fictional branded contractor such as Cedar Ridge Heating & Air — Demo. Primary service area: Charlotte region. Include a second fictional branch or separate contractor to test access isolation. Do not use real customer addresses, phone records, photographs, reviews or scraped personal information. Use reserved .test domains, fictional 555-0100–0199 telephone numbers and fabricated addresses/service zones; use an offline schematic if a map is useful.

Create a deterministic seeder with a fixed random seed and controlled reference date of January 4, 2027. Generate 12 months of fictional business history, seasonal changes, weekday scheduling, realistic repair, maintenance and replacement operations and coherent customer communications. Target at least:

| Record type | Minimum target |
|---|---:|
| Households/customers | 1,200 |
| Property/equipment records | 1,400 |
| Leads and service requests | 1,800 |
| Distinct estimate opportunities | 650 |
| Individual estimate options | 1,000 |
| Appointments/jobs | 1,200 |
| Invoices | 900 |
| Payment and refund ledger entries | 950 |
| Communication/internal interaction records | 6,000 |
| Call records with synthetic transcripts | 350 |
| Technicians | 12 |
| Advisors and office staff | 5 |
| Maintenance memberships | 250 |
| Reviews and feedback | 200 |
| Equipment/warranty records | 100 |
| Audit/task/workflow execution entries | 4,000 |

Generate coherent histories and derive subsequent records from them. Ensure valid foreign keys, plausible dates, unique IDs, permitted state transitions, appointment capacity, payment math and consistent job costs. Include deposits, partial payments, discounts approved by staff, refunds and varied outcomes. Do not independently randomize related aggregates or hardcode dashboard numbers.

Seed deliberate edge cases: duplicate leads, alternatives for one quote, stale and expired estimates, declined quotes, existing sold jobs, incomplete jobs, consent gaps, opt-outs, overdue invoices, cancelled slots, missed calls, unresolved warranty questions, expiring memberships, missing equipment fields, negative feedback and hazardous enquiries. Use varied synthetic transcripts and messages so AI has meaningful input. Include fabricated equipment-label images and ambiguous/missing fields.

Create stable IDs for repeatable demo scenarios, a seed manifest with actual counts and independent baseline aggregates, sample CSV exports and import fixtures. Make the database writable and persistent. Reloading and restarting must preserve user-created records. Provide an explicit reset that affects only the verified disposable demonstration database and restores the same reference clock and initial data. Offer an optional backup of the previous local session.

## 5. Frontend requirements

Create a premium but practical B2B SaaS interface with distinctive branding, readable typography, accessible components, a clear sidebar and top-level business views. It should screen-share well on a 1366×768 or 1920×1080 laptop. Use coherent colors, meaningful charts and actionable tables. Avoid excessive animations, decorative elements and dense tiny text. Bundle assets locally.

Implement all of these connected screens:

1. **Owner dashboard:** date filters, pipeline, lead response times, conversion, callbacks due, paid revenue, job contribution, estimated recovery value, technician capacity, membership renewals, alerts and recent actions.
2. **AI command center:** actual local model status, active workflows, queue health, action timeline, approval queue, evidence, execution durations, blocked actions, failed tasks and retry controls.
3. **Lead inbox:** source, status, qualification, owner, conversations, priority, search and filters, functional new enquiry entry.
4. **Customer 360:** contacts, permissions, properties, equipment, quote options, conversations, appointments, jobs, invoices, memberships and unified timeline.
5. **Estimate recovery:** unique opportunities, eligibility/exclusions, priority explanations, customer objections, evidence, AI proposals, drafts, callbacks and pilot cohort management.
6. **Communications:** simulated inbound/outbound email, SMS and calls, transcripts and follow-up tasks. Customer simulator with editable response, callback request, decline and opt-out.
7. **Scheduler and dispatch:** technician calendar, availability, working hours, skillset, service zones, job durations, travel buffers, bookings and cancellation queue.
8. **Job board:** assignment, en route, in progress, completion and cancellations. Job notes, checklists, equipment photos/details and linked invoice.
9. **Invoices and payments:** approved line items, deposits, balances, pending/paid/overdue/refunded records, simulated payment actions and ledger.
10. **Memberships and retention:** active plans, upcoming maintenance, expiry and renewal actions.
11. **Reviews and feedback:** neutral request queue, local feedback simulator, customer complaints, approved response drafts and escalation.
12. **Reports:** funnel, conversion, paid outcomes, net contribution, pilot performance, data quality and downloadable weekly scorecard. Include an editable ROI/break-even calculator.
13. **Settings and demo controls:** branch name, branding, America/New_York timezone, operating hours, coverage, staff, approved FAQ, channel permissions, escalation and scenario controls.

Search, sorting, pagination, primary forms, calendar controls, approval/rejection, navigation, export, filters and settings must actually work. Every primary button needs a backend effect or a meaningful disabled state. Implement loading, error and empty states. Provide keyboard accessibility, responsive layouts and destructive-action confirmation.

Display a persistent **DEMO DATA • LOCAL ONLY** indicator. Distinguish generated historical records, records created during the presentation, real local model decisions, deterministic fallbacks and simulated provider responses. Never show an integration as connected merely because its name appears on screen.

## 6. Module-by-module functional requirements

### Module 1 — AI receptionist and instant lead response

Capture a lead from a local web form, CRM-style CSV, simulated inbound message or missed call. Identify existing household, deduplicate repeated events, classify service request (repair, maintenance, replacement, membership, urgent escalation), ask for missing information and validate service area, permission and business hours. Create the correct task, draft or booking proposal and assign a staff member. Record source and response time.

### Module 2 — Inbound AI voice agent

Provide a working in-browser telephone demonstration. Accept typed turns and, where the local audio environment supports it, live microphone input with permission. Use actual offline speech recognition and local TTS, a visible turn-by-turn transcript, local audio playback and structured extraction. Include a short local recorded/generated fixture whose transcription can be verified. Offer text input and fixture fallback if live audio cannot be used. Identify the assistant as automated.

Support ordinary service intake, scheduling, missed-call callback, questions about warranty/financing and an emergency conversation requiring escalation. Read the approved knowledge base and customer records. Never invent pricing, coverage, technical instructions or a confirmed appointment. Persist extracted details, transcript and resulting appointment proposal or callback task. Implement a user-controlled end/cancel action. No real phone network or outbound AI calls.

### Module 3 — Lead nurturing and unsold estimate recovery (flagship)

Import quote, customer, activity, job, payment and permission/suppression CSVs. Use documented CRM-style column mappings. Preview, validate and report errors, require confirmation before commit, and make repeated imports idempotent. Export sample data.

Group multiple alternatives for a single household replacement decision by a stable opportunity ID. Preserve each option, but count one decision and never add mutually exclusive option totals together as pipeline revenue.

Identify eligible recent open quotes. Exclude sold, expired, declined, duplicate, disputed, stale, opted-out, no-permission and overlapping-campaign records. Check staff availability and service/installation capacity. Explain all exclusions. Rank transparently using unresolved questions, callback requests, estimate age, relevant value and capacity, without pretending to know exact close probabilities.

Use local AI to interpret the customer's most recent messages and identify objections such as warranty, labor coverage, price, financing, timing, scope comparison, second opinion or uncertainty. Show supporting evidence and owner. Draft a grounded reply or propose a callback task. Ask an advisor to verify unknown terms and require human approval before simulated outreach.

Support an approved first email and one reminder after five business days. The controlled demo clock should trigger these rules. Pause the sequence on reply, suppress an opt-out immediately, and recheck permission, status, prior activity, campaign overlap and staff capacity immediately before each send. Maintain an auditable sequence history.

Create a 30-day pilot for up to 50 eligible unique households. Reproducibly assign households to enhanced review and usual care within age/value bands and freeze the assignments. Both retain normal service; only the enhanced group receives the additional agency review. Provide a day-30 scorecard and day-60 follow-up on completed/paid outcomes.

### Module 4 — Appointment scheduling

Check actual persisted calendar availability, skill requirements, service zone, duration, local timezone, working hours and travel buffer. Present valid slots. Require customer confirmation in the simulator, then reserve the slot transactionally. Support reschedule, cancel and confirmation. Prevent overlapping bookings including simultaneous requests.

### Module 5 — Technician dispatch and job management

Recommend appropriate technicians by skill, availability and service zone. Dispatcher confirms assignment. Implement allowed job status transitions, checklist and completion notes. Handle cancellation by identifying suitable opted-in waitlist households and recommending a valid slot. Require dispatcher confirmation and simulated homeowner acceptance. Show changed calendar, recovered crew hours and job history. Do not double-complete a job.

### Module 6 — Invoice and payment tracking

Generate invoice items from selected approved quote or staff-approved job charges. Use integer cents or fixed decimal arithmetic. Implement deposits, partial payment, final payment, refund, void, balance and overdue status with a ledger. Simulate payment events through a local provider inbox without entering real card or bank details. Verify totals and event uniqueness. Require approval for amount-changing actions and eligible reminder drafts. Reconcile net collections after refunds and display linked payment receipts.

### Module 7 — Retention and maintenance

Track memberships, equipment installation history, maintenance dates and expiration. Identify due and eligible households, suggest available slots, create approved reminder drafts, simulate scheduling/renewal and update membership records. Respect consent and suppress duplicate messages.

### Module 8 — Feedback and reviews

After a qualifying completed job, prepare a neutral feedback/review request to a permitted channel. Simulate ratings and comments locally. Route customer issues to a manager for resolution. Allow review-response drafting for staff approval. Do not filter public review invitations based on predicted satisfaction or post to real websites.

### Extra — Multimodal equipment and warranty assistant

Use local OCR or a lightweight compatible local vision model with fictional equipment-label images and warranty documents. Extract manufacturer, model and serial numbers, flag ambiguity and missing details, compare against related job/equipment records and require staff verification. Display image, detected text and correction history. Never invent fields or claim an actual warranty registration.

## 7. Financial intelligence and business reporting

Every dashboard value must be calculated from the authoritative persisted records. Define the date basis and calculation for each metric. Distinguish open pipeline, accepted quote value, booked jobs, completed jobs, invoiced totals, collections after refunds, direct contribution and observed recovery outcomes. Group mutually exclusive quote alternatives once. Do not count a booking as collected revenue.

For pilot comparison, use the same observation window and all frozen assigned households, including nonresponders. Compute each group's completed-and-paid household conversion rate, the difference in percentage points, and estimated extra paid jobs = rate difference × enhanced group size. Where actual job contribution is available, calculate enhanced contribution minus usual-care contribution per assigned household scaled to the enhanced group size, then deduct incremental pilot expenses once. Otherwise show an explicitly illustrative estimate. Missing comparison or incomplete outcomes mean no reliable incremental estimate. Explain small-sample uncertainty, refunds and job-size differences. All seeded figures are synthetic demonstration results, never actual agency performance claims.

Build a calculator with editable inputs and this exact example:
- Pilot fee $650 plus additional costs $100 = $750.
- Typical net paid installation $10,000 minus direct job costs $7,500 = $2,500 contribution.
- 20 enhanced-review households and 20 usual-care households.
- Two enhanced households paid and one usual-care household paid.
- Difference: five percentage points; estimated extra jobs: one; estimated contribution after pilot costs: $1,750; break-even: one additional paid job.

Test zero and negative lift, missing comparison, zero/negative margin, partial payment, refund, duplicate payment and mutually exclusive quote options. Show the underlying records and allow filtered CSV export and printable weekly report.

## 8. Policy, security and reliability

- By construction, messages are delivered only to local outboxes and provider simulators. Do not implement a live-provider enable switch in this demonstration.
- Use deterministic permission checks by channel and purpose, current status, suppression, campaign overlap, contact frequency, local business/quiet hours, staff ownership and capacity. Unknown permission or stale data must hold actions for review.
- Possible gas leak, carbon monoxide, smoke/fire or other dangerous situations require immediate safety escalation using approved generic instructions and a human handoff task. No autonomous diagnosis, repair advice or routine booking for such cases.
- Never hallucinate prices, available stock, discounts, financing approvals, warranty terms or technical commitments. Route unknown facts to the responsible staff member.
- Implement owner, office manager, advisor and technician roles with server-side authorization and branch scoping. Labeled demo login or demo-only role switch is allowed. Validate tool actions and direct API calls.
- Validate imports and inputs. Escape displayed content. Keep secrets out of logs. Do not allow arbitrary filesystem/network tool calls from customer text.
- Use transactional updates, unique event IDs, repeat-safe handlers, allowed state transitions, bounded retries and failed-task queue. Persist audit events with actor, source, action, time, approval, status and evidence. Make failures visible.
- Document production gaps including real provider authentication, privacy/security review, contractual customer data access, jurisdiction-specific contact rules, human support and incident response. Do not claim certification or production readiness.

## 9. Client presentation mode

Provide a dedicated Live Demo screen and operator controls. The user can select a scenario, advance the controlled date/time, inject a fictional customer response, simulate provider events and safely reset. Scenario controls must use the same backend APIs and workflows as manual operation. No pre-rendered animation or fabricated dashboard counter changes.

Include these resettable, repeatable scenarios, all connected to persistent records:

**A. Flagship estimate recovery.** One household has three installation choices ($9,000, $11,000, $13,000). Show one decision, not $33,000 of pipeline. Exclude a different already-sold estimate. The homeowner asks whether labor warranty differs and the stored quote lists only parts coverage. AI cites the question, recommends advisor verification and creates a callback task. I add verified information, approve a draft, simulate a positive reply and select the $11,000 option. Confirm an appointment, dispatch, complete work, create invoice, make partial and final simulated payments. Show collected revenue, costs and paid-outcome report.

**B. Complete intake.** Enter a novel lead via typed form or local voice; qualify it, book repair, dispatch, complete, invoice, simulate payment and create neutral feedback request.

**C. Exception handling.** Opt out after a draft is queued; advancing the demo clock must block the pending send. Show duplicate provider event protection, stale quote or sale-after-import detection and unavailable local AI with visible human handoff.

**D. Cancellation fill.** Cancel a scheduled job. Identify compatible waitlisted customers, choose one, confirm a new booking and show actual freed/filled capacity.

**E. Retention and paperwork.** Verify a synthetic equipment photo, correct an ambiguous field, detect upcoming membership expiry, approve a reminder and simulate renewal.

**F. Emergency handoff.** Enter a potentially hazardous enquiry and demonstrate immediate human escalation and suppression of routine actions.

**G. Financial pilot.** Show the frozen enhanced/usual-care groups, approved follow-up, accelerated business-day reminder, day-30 scorecard and day-60 reconciliation. Show the calculator example and a refund changing collected contribution.

Prepare a 90-second, five-minute and ten-minute presenter runbook. Include exact records, what I click, what I say, expected changes and a fallback plan if microphone/model fails. I must be able to enter new data during the meeting as well as replay prepared scenarios. No dependence on actual elapsed days.

## 10. Project memory, reproducibility and documentation

Begin by inspecting the workspace and environment and establishing a concise build plan. Create and maintain these durable files throughout development:

- AGENTS.md — persistent Codex instructions, project objective, business context, architecture, safety boundaries, coding conventions, exact commands and links to docs.
- docs/PRODUCT_SPEC.md — detailed functional specifications and definitions of completion.
- docs/ARCHITECTURE.md — data model, module relationships, state machines and event flow.
- docs/BUILD_STATUS.md — implemented, tested, unverified, pending, blockers and next steps. Update after meaningful milestones so new sessions resume without losing context.
- docs/DECISIONS.md — important decisions and reasons.
- docs/DEMO_RUNBOOK.md — client walkthroughs and recovery procedures.
- docs/TEST_REPORT.md — actual executed checks, date, environment, test outputs, performance and remaining issues.
- docs/PRODUCTION_GAPS.md — requirements for future authorized client deployments.
- README.md — installation, startup, local URL, demo accounts, reset, offline/model/voice setup, CSV import, export and troubleshooting.

Provide setup.ps1 and start-demo.ps1 for Windows, setup.sh and start-demo.sh for Ubuntu, and documented stop, reset, health check and preflight commands. Scripts should run from the project directory even when launched elsewhere, use local environments, initialize/migrate new databases without resetting existing ones, avoid reinstalling dependencies at every start and print useful errors. Supply pinned dependencies, sample .env without secrets, migrations, seed script, sample CSVs, local fixture assets and an offline readiness checklist. Keep model weights, caches, secrets and generated database files out of source control. Record licensing of bundled assets.

## 11. Execution order

1. Inspect current workspace/system, create AGENTS.md and plan.
2. Build database, realistic deterministic data, event framework, API, local simulators and base UI.
3. Implement estimate recovery first. Connect it to appointment, dispatch, job, invoice, payment and reporting. Verify flagship workflow before expanding.
4. Implement remaining modules, local AI and voice, cancellation filling and equipment OCR. Verify real inference and honest fallback behavior.
5. Complete operator screens, filters, imports, exports, approvals, role restrictions and reporting.
6. Add presentation scenarios and run them from fresh seed through real browser interactions.
7. Run quality checks and benchmarks, diagnose failures, improve reliability and verify restarts/offline behavior.
8. Finalize docs and launch the locally verified application if possible.

Continue autonomously after each milestone. If a tool or dependency fails, investigate alternatives, implement independently available features and retest. Record any unavoidable limitations. Never mark a feature complete simply because code exists.

## 12. Acceptance tests and definition of done

Do not declare the client demo ready until you have executed and recorded the applicable tests:

- Fresh setup via documented command; seed targets/counts verified; relational integrity; idempotent initialization; explicit repeatable reset.
- Production frontend build, backend server startup, local assets loading, browser navigation and primary actions; check screenshots at standard laptop sizes for readability and console errors.
- Manual new enquiry survives refresh and restart.
- CSV import validation, duplicate detection and opportunity grouping.
- Live local model classifies a novel conversation and produces an evidence-grounded draft; malformed or unauthorized proposal blocked; model timeout fallback correctly identified.
- Simulated initial message, approval, reply, opt-out, follow-up clock, local hours and suppression; queued send blocked after an opt-out. No communications reach external recipients.
- Overlapping appointment requests cannot both succeed; calendar and cancellation-filling constraints; dispatch and customer confirmation required.
- Actual job lifecycle and invoice creation; partial payment, duplicate callback, final payment and refund reconcile correctly. Compare UI metrics with database and independent expected calculations.
- Maintenance renewal, equipment verification, neutral review invite, complaint escalation and emergency handoff operate end to end.
- Pilot assignment stable; usual-care group excluded from added-review actions; positive/zero/negative lift, missing comparison and uncertainty displayed correctly.
- Server-side role/branch restrictions, including direct API calls.
- Restart persistence, duplicate-event handling, retries and audit logs.
- Local audio fixture transcription and local TTS, when installed; test microphone permission and live speech if accessible. State explicitly if live microphone cannot be tested, and provide a short user preflight. Never call fixture playback a verified live call.
- Backend unit/integration tests, lint, type check and real browser smoke tests. Run all seven scenarios A–G from a reset and repeat key scenarios.
- Once initial dependencies are downloaded, verify normal functionality without external services. Inspect browser requests and block network access in tests where possible, keeping loopback available. If OS-level offline testing is unavailable, document exactly what was verified. Do not change the host network configuration without permission.
- Measure actual cold start, model warmup, response latency, typical page load, workflow processing and memory. Aim for fast data browsing and non-AI actions (around two seconds or less) and visible progress for slower inference. Do not report unmeasured performance targets as achieved.
- Rehearse the flagship walkthrough, the five-minute demo and recovery from an unavailable model. Test startup/reset and make the experience client-ready.

If a check fails, repair or identify the exact remaining limitation and its effect. Keep test evidence and update the persistent project memory.

## 13. Final report to me

When finished, provide:
1. Absolute project path and exact launch/reset commands for my actual OS.
2. Verified local URL and demo login/role instructions.
3. Feature checklist for modules and extras, identifying tested, pending and fallback paths.
4. 90-second and five-minute client walkthrough, exact sample record IDs and expected outputs.
5. Actual seed counts, model used, setup dependencies, measured speed and memory.
6. Actual tests executed with pass/fail results and unresolved limitations.
7. Locations of AGENTS.md, BUILD_STATUS.md, DEMO_RUNBOOK.md and TEST_REPORT.md.
8. A clear boundary between fully functional local workflows and simulated external integrations.

Build a real, impressive and reliable demonstration with connected workflows, believable data, evidence-backed agent decisions and repeatable outcomes. Make this something I can confidently operate in front of prospective HVAC clients. Continue until the definition of done is met or a genuine remaining blocker requires my involvement.

**Begin executing the build now.**

