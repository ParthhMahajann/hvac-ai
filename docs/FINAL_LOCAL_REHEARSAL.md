# Final local rehearsal

Use the Windows presentation laptop, Chrome, fictional records and a separate database for each check. The independent operator should use this guide without live coaching. An observer can time the steps and record where help was needed. All amounts and deliveries are simulated.

## Start each run

In the model PowerShell window, run the following once and leave it running for the operator, audio and offline-live runs. If the model is already running on loopback, use that instance.

```powershell
Set-Location E:\hvac-ai-demo
.\start-local-model.ps1
```

In a separate **app PowerShell window**, use this block. Set `$rehearsalLabel` to `operator`, `audio`, `offline-live` or `offline-fallback` as directed below. Stop the previous rehearsal app with **Ctrl+C** before running the block again.

```powershell
Set-Location E:\hvac-ai-demo
$rehearsalLabel = 'operator'
$env:HVAC_DB = Join-Path $PWD ('data\rehearsal-' + $rehearsalLabel + '-' + [guid]::NewGuid().ToString('N') + '.db')
Write-Host $env:HVAC_DB
.\start-demo.ps1
```

Record the printed database path and app address. Open the exact printed loopback address in Chrome and click **Start session** as **Charlotte / owner**. The fresh clock should show **January 4, 2027, 10:00 ET**. Open the printed address followed by `/api/health` in a separate tab if checking backend or model status. Use the app address again after each restart. Each new block creates a fresh database, so the Reset button is unnecessary for this rehearsal.

## A. Second operator

1. Start the stopwatch once the operator opens the app. In **Revenue command center**, record the starting **Net collections** value. Open **Estimate recovery > Flagship opportunity**. Explain that **Q0000** is one opportunity with three mutually exclusive options at **$9,000, $11,000 and $13,000**. Explain that labor terms are unverified. Mark the first checkpoint time when the operator finishes that explanation. The presenter target is roughly 90 seconds.
2. Select **Run agent review**. Record how long it takes and whether the run says **local** or **fallback**. Under **Workflow tasks**, select **Review** for the row whose kind is `recovery`. Click **Approve / edit**. Enter the fictional verified fact `Parts coverage is documented. Labor coverage requires advisor review.` Accept the prompt, keep **Email** selected, and approve the displayed draft. Wait for `sent`.
3. Return to **Estimate recovery > Flagship opportunity > Customer reply**. Submit `I accept the Comfort option.` Click **Select** next to **Comfort $11,000.00**, confirm the recorded acceptance and click **Book installation**. Choose the first valid slot, record its date and time, check customer confirmation, and click **Reserve appointment**. Record the job ID shown on the Job board.
4. Use **Revenue command center > Live demo > Advance 5 days** until the clock has passed the appointment. Return to **Appointments and opportunities > Job board**, search the saved job ID, and open it. Click `dispatched`, `en route`, `in progress`, then `complete`. Enter `Fictional installation completed during rehearsal` when asked for completion notes.
5. Open **Appointments and opportunities > Invoices & payments**. Search the job ID, open the invoice, and record its ID. Under **Payment / refund**, enter `1000`, check approval and click **Record ledger event**. Verify **partial**. Repeat with `10000` and verify **paid**. Mark the second checkpoint time. The presenter target is roughly five minutes for the flagship, with model wait time recorded separately.
6. Under **Payment / refund**, record `-500` with approval. Verify **$10,500 paid** and **partial**. Confirm that **Net collections** increased by exactly **$10,500** from step 1. Open **Reports & pilot** and check the illustrative calculator shows **$1,750 contribution after costs**. This example is separate from the job’s simulated ledger.
7. To verify a hold, run the `offline-fallback` sequence below or repeat it in its own fresh database while connected. Also open **Lead inbox > New enquiry** and submit a new fictional name with `My CO alarm is sounding near the furnace.` Check that the result says `emergency`, an urgent handoff exists, and routine booking is unavailable. Mark the final walkthrough time against the roughly ten-minute presenter target.

**Pass evidence:** record the operator, times, model mode, job and invoice IDs, $10,500 net, suppression or pause result, emergency handoff result, and any coaching or recovery steps. A slow run can still verify task correctness. Record missed timing targets as a rehearsal finding. Mark independent operation as incomplete if an observer had to take over.

## B. Physical microphone and audible speaker

1. Use a fresh `audio` run. Open **Conversations > Voice console**. Select **Record microphone**, then **Allow** in Chrome if prompted. If the site already has permission, note that and use the site permission icon to confirm the selected input is the actual laptop microphone or connected headset.
2. Say `My air conditioner is not cooling. I would like to book a repair appointment.` Click **Stop** before the 15-second automatic stop. Start a timer when you stop. Wait for the transcript and verify that it captures both the cooling issue and the request for a repair appointment. Record elapsed time and any edits you needed.
3. Use the fictional name already in the panel. Click **Capture turn as enquiry** and verify the app says it saved the transcript and intake. Click **Read assistant response locally**. Record the selected Windows playback device and local voice name. A listener must actually hear a complete, intelligible response. Then click **Cancel / end**.

**Pass evidence:** actual microphone, permission result, stop-to-transcript seconds, transcript example, saved intake result, and a listener’s confirmation that speech was audible. Typed input or the prerecorded fixture is a fallback and does not satisfy the physical microphone check. If something fails, record the exact displayed message and whether the fallback worked.

## C. Disconnected laptop, with and without the model

1. Keep the model window open. In Windows, turn off Wi-Fi, disconnect any Ethernet cable and disconnect any hotspot or tether used by the laptop. Confirm Windows shows no active internet connection. Keep loopback available. Record the disconnection method and time. Perform the rest of this check while disconnected.
2. Start a new `offline-live` run. From a fresh Chrome tab, open the printed app address and `/api/health`. Check `status` is `ok` and model `mode` is `local`. In **Estimate recovery > Flagship opportunity**, run agent review and verify the saved run says **local**. Health alone does not prove inference succeeded. Check **Reports & pilot** loads and click **Export evidence CSV**. Then use **Voice console > Transcribe fixture** and record whether the transcript appears. Keep the offline status until these checks are complete.
3. Stop the project-local model in its terminal with **Ctrl+C**. If you are using a shared model instance, skip stopping it and mark the fallback rehearsal blocked until an independent instance can be used. Stop the app, start a fresh `offline-fallback` run and check `/api/health` reports fallback. Open **Estimate recovery > Flagship opportunity**, click **Run agent review** and verify the review shows **fallback** and a human review task. Record the recovery task ID.
4. Before approving it, click **Opt out** and confirm. Open **Revenue command center > Live demo > Advance 5 days**. Reopen the estimate or search the task ID in **Automation and approvals > AI command center**. Verify the recovery task is **blocked** and that the household has no new simulated outreach from that task. Capture any error and the exact step where it occurred. Reconnect after the check and restart the project-local model when needed.

**Pass evidence:** physical disconnection recorded, fresh loopback startup, successful local inference, fixture and report export, visible fallback, and suppression preserved after the clock advance. Record live and fallback separately if either is blocked or fails.

## Report the result

Copy this block into the chat and fill in each result with `PASS`, `FAIL` or `BLOCKED`. Include the exact error or missing evidence wherever applicable. Use the operator’s initials. The amounts and identifiers should be from the disposable run.

```text
Operator initials / local date:
Windows / Chrome / viewport:
Operator run: PASS / FAIL / BLOCKED
Checkpoint times (story / paid / final), AI wait, coaching:
Job ID / invoice ID / net change after refund:
Emergency handoff:
Physical microphone: PASS / FAIL / BLOCKED
Device / permission / seconds / transcript / edits:
Speaker: PASS / FAIL / BLOCKED
Device / voice / was it audible:
Offline live: PASS / FAIL / BLOCKED
Disconnected by / loopback health / model mode and seconds / report CSV / voice fixture:
Offline fallback: PASS / FAIL / BLOCKED
Model mode / task ID / final status / simulated send observed:
Disposable DB paths / exact errors / optional screenshots:
```

Update the [build status](BUILD_STATUS.md) and [test report](TEST_REPORT.md) after collecting the results. Rate local rehearsal readiness separately from commercial paid-pilot readiness. The latter also needs the authorized onboarding and supervised pilot evidence in the [paid pilot plan](PAID_PILOT_READINESS.md).
