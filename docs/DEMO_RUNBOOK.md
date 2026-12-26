# Client demonstration runbook

## Before a meeting (2 minutes)
1. Open PowerShell in E:\hvac-ai-demo. Run `.\start-local-model.ps1` in one terminal and `.\start-demo.ps1` in another. Open the printed address and start a Charlotte owner session.
2. Use a fresh disposable database for a rehearsal that needs seeded state. Set `HVAC_DB` to a new workspace path such as `E:\hvac-ai-demo\data\rehearsal.db` before starting the app. The seed clock starts at Jan 4, 2027 10:00 ET. Preserve the incident snapshots listed in BUILD_STATUS.md.
3. Check dashboard, AI mode and local voice fixture. If Ollama is unavailable, explicitly say "rules-based human-review fallback, not live generative AI." Voice fixture is synthetic; mic not verified.
4. Keep the master prompt and this runbook accessible. No actual calls, outbound messages or external payments.

## 90 seconds: estimate recovery
- Live demo > A or Estimate recovery > Flagship opportunity. Q0000, customer C0000 Morgan Bennett. Show one decision and options $9k/$11k/$13k, not $33k.
- Read the homeowner's stored question: labor warranty differs? Quote records specify parts coverage; no verified labor terms.
- Run agent review -> callback and recovery tasks. Open recovery task > Approve / edit. Say: "The system cannot invent labor terms; an advisor verifies them." Edit only fictional verified text.
- Record the verified facts, then approve the local email. In Estimate recovery > Q0000 > Customer reply, enter “I accept the Comfort option.” Select O0000-2 ($11k) and confirm the recorded acceptance. Book installation if time.
- Show dashboard/booked job, then AI command center. No revenue is counted until a simulated payment is recorded.

## Five-minute walkthrough: flagship end to end
1. Complete the 90-second steps; use Q0000/O0000-2, choose any valid replacement slot, check customer confirmation, Reserve appointment. Note generated J-... ID on Job board (search field).
2. Advance the demo clock to the appointment using Live demo. Click dispatched, en route, in progress and complete. Enter completion notes. The app creates an invoice and neutral feedback task.
3. Invoices & payments > search the J-... ID; click invoice. Payment / refund > USD 1,000 > approve amount > Record ledger event. Invoice partial, balance $10,000.
4. Payment / refund > USD 10,000 > approve > Record ledger event. Paid total $11,000. Overview: net collections increased $11,000, direct costs $8,250; direct contribution for this installation $2,750 when fully paid. (Cost is booked on completion/invoice; contribution changes as payment arrives.)
5. Reports & pilot: illustrative calculator default shows 5 percentage points, 1 extra job, $1,750 after pilot costs and break-even 1. Distinguish illustrative maths from measured real outcomes.
6. Optional refund of $500 (negative amount) reduces collections by $500, sets invoice partial.

## Ten-minute walkthrough: other modules
- B: Lead inbox > New enquiry; fictional name, .test email, North, "AC not cooling", permission checked. Capture and qualify; Open lead > Book service; confirm slot, job transition, invoice, simulated payment and feedback.
- Voice: Open Conversations > Voice console. Use Record microphone or Transcribe fixture. Review the transcript before capturing the fictional enquiry. If the microphone or model is unavailable, type the turn and read the assistant response on screen.
- C: Reset as needed; Q0000 > Run agent review, approve recovery draft to schedule reminder; opt out C0000; live demo Advance 5 days (or advance another 5 if weekend). Command center search reminder; blocked, not sent. Use test report to show duplicate payment protection.
- D: On the job board, open a future repair job and cancel it. Choose Find waitlist match, select a compatible fictional household, and confirm the original technician and time. Verify the new booking on the calendar.
- E: In Equipment & warranty, scan the synthetic label, verify the ambiguous serial and save the correction. In Memberships, open MEM0000, prepare and approve the reminder, then confirm renewal.
- F: Lead inbox > new enquiry "I smell gas near furnace." Escalation task and dangerous enquiry priority. Booking is prohibited. No diagnosis or repair instructions.
- G: Reports & pilot > Freeze pilot cohort; two groups, total 50. No performance claims. Calculator uses synthetic editable example. Clock advances scheduled reminders; time-windowed day-30/60 scorecard shows incomplete until clock closes each window; small-sample uncertainty and expenses remain simplified.

## Recovery and guardrails
- Existing database persists across restarts. Ctrl+C and rerun .\start-demo.ps1 if unavailable. Use actual printed port. /api/health indicates model status.
- If model unavailable, do not imply live AI. If microphone unavailable, typed fallback or fixture. Use local .test names only.
- If a task is blocked, inspect customer consent and opportunity status. Do not override suppression.
- If slot rejected, select a different valid slot. If payment rejected, inspect remaining balance. Duplicate event IDs ignored.
- Reset only the disposable demo database; backup data/demo.backup.db. Real provider credentials are neither supported nor needed.

## Operator checks on the presentation laptop

Use the [final local rehearsal checklist](FINAL_LOCAL_REHEARSAL.md) for exact setup, independent walkthrough, physical audio and offline steps, plus the evidence to return.

- Use a fresh database in the Windows application terminal. Run `$env:HVAC_DB = Join-Path $PWD ('data\rehearsal-' + [guid]::NewGuid().ToString('N') + '.db')` from `E:\hvac-ai-demo`, then `./start-demo.ps1`. Keep the model in a second terminal.
- In Voice console, choose Record microphone and allow Chrome microphone access. Say “My air conditioner is not cooling. I would like to book a repair appointment.” Stop, check the transcript, and click Capture turn as enquiry. Click Read assistant response locally and confirm the speakers play the response. End the session. Record browser and device, permission result, transcript quality and whether the response was audible.
- Have a second operator follow the 90-second, five-minute and ten-minute walkthroughs with the runbook alone. Record completed steps, timing, recovery from unavailable AI and any places that needed coaching. Use a different disposable database for each rehearsal that needs the initial seed state.
- For a physical offline rehearsal, use the presentation machine with networking already disconnected. Leave the local model running and test the flagship, voice fixture and report. The automated browser check blocked external requests while allowing loopback.

## Rehearse outreach controls on disposable data

1. Open Customer 360 for the fictional household. Review the recorded permission and use **Record contact permission** to select email or SMS and its exact purpose. Estimate, renewal, feedback and collections are separate permissions. A customer-wide opt-out or missing general consent takes precedence. The seeded permissions cover fictional email only. CRM batches can include scoped `permissions` rows with `customer`, `channel`, `purpose` and boolean `allowed`.
2. In **AI command center > Advisor capacity**, use an owner or manager session to set an advisor’s availability and daily successful-send limit. Limits apply on the demo’s local calendar date. An estimate assigned to an unavailable or full advisor waits for staff review. A failed attempt does not consume a slot.
3. Open a pending outreach task and select **Simulate delivery failure**. Choose one attempt, verify the facts, select the permitted channel, then approve the exact draft. The task should show `retry_pending`, its next attempt time, and the reason. Select **Advance 5 minutes** to process the first due retry and verify one simulated send. The second retry is due ten minutes after the second failure. Three failed attempts leave the task in `failed` for staff disposition.
4. Repeat on a separate disposable database and revoke channel permission or record a customer reply before the retry. Advance the clock and confirm the delivery stays blocked or paused. Verify the task on the command center and the household interactions in Customer 360. All simulated outreach remains inside SQLite.

