# Protected fictional offices

Run the commands from E:\hvac-ai-demo in PowerShell. Use a fresh office name for a new contractor simulation. The separate process model keeps one SQLite file and one server-side account registry per office. Only fictional records belong here.

## Provision and start

```powershell
python -m app.office_cli create cedar-test --user parth
python -m app.office_cli account cedar-test --user harsh --role manager --branch CLT
python -m app.office_cli account cedar-test --user advisor1 --role advisor --branch RDU
python -m app.office_cli serve cedar-test --port 8101
```

Each account prompt requests a new 14–128 character passphrase twice. Choose a unique test passphrase. Creation refuses an existing folder. The first user defaults to owner in Charlotte. An account command sets the specified branch and role, replaces the old password and revokes prior sessions for that account. Supply the intended branch every time. Branch codes are CLT and RDU.

Open the printed loopback URL. The port may change if occupied. Sign in, check the office name, role and branch, then search for RA-J-balance and Q0000. On an empty Raleigh-Durham assurance queue, use the seeded branch records or staged fictional exports for that branch. Each database is seeded independently so matching source IDs can occur. The sample work-order batch is scoped to Charlotte. Use separate office names and ports to run two isolated simulations simultaneously.

The original .\start-assurance.ps1 entry point creates a role-picker demonstration. Its optional -CodexDemo flag remains restricted to personal fictional reviews. The office launcher disables that provider. For manual local inference run .\start-local-model.ps1 in a separate terminal and add --local-model to the office serve command. The project runtime listens on loopback with cloud inference disabled. Otherwise the office uses transparent rules and requires staff review.

## Review operations

1. Owner or manager opens Scheduled reviews, selects a frequency of 15, 30, 60, 240 or 1440 minutes and enables reviews. The first check becomes due immediately. Refresh results after the worker's next poll and scan. Advisors can read results and record reviews. Owner and manager control schedules, imports, assignments and the branch eligibility window.
2. Inspect run history and open a case from the prioritized list. Safety escalations come first. Disputes, failures and overdue items precede ordinary work. Suggestions come from local rules against the most recent inbound message or call. The schedule creates an internal inbox only. Case detail rechecks the current records.
3. Analyze an eligible estimate to request a single local model review. Inspect the model mode, category origin, exact evidence and uncertainty. The assistant can suggest verification steps. Check the actual source and consent before approving an exact callback draft. A policy hold requires updated evidence. Reassignment invalidates approval. Billing actions remain with staff.
4. A failed scan rolls back its work, records the exception type and retries after 1, 2, 4 and 8 minutes. Five consecutive failures pause the schedule. An alert appears when loading or refreshing a failed scan or a schedule overdue by more than two minutes. Check source integrity before enabling again. Pause stops future cycles and keeps the last results available. Each branch retains its most recent 100 run summaries. Sign out when finished.

The scheduler polls every ten seconds while the protected server runs. Missed intervals coalesce into one current review on restart. The wall clock controls polling and session expiry. The existing fictional clock controls case due dates, ledger cutoffs, eligibility and consent freshness. Leave the server running for recurring checks. Ctrl+C stops it. Restart with the same serve command. Sign in again after restart. The scheduler never advances the fictional clock or contacts any party.

## Accounts and recovery

```powershell
python -m app.office_cli disable cedar-test --user advisor1
python -m app.office_cli account cedar-test --user parth --role owner --branch CLT
```

The second command rotates or re-enables the named account. Five failed password attempts lock a username for five minutes. Sessions have an eight-hour absolute lifetime with server-side revocation on sign-out, disable or rotation. The server checks identity and role on each request. Account maintenance is local to the machine operator. The office stores salted password hashes, session references and an access audit. Treat database files and backups as private. Failed work remains visible through run history.

Owners can open **Branch access and sign-in history** to inspect enabled accounts, lock state, unexpired session records and the last 20 access events. Sign out all sessions invalidates the selected user's server-side sessions for that branch. Use disable to prevent new sign-ins. Restart can invalidate signed cookies before the corresponding session records expire.

## Encrypted recovery drill

Use the project environment with cryptography installed from requirements.txt. The runtime-only install can serve the demo without this optional backup library. The following example assumes an existing synthetic cedar-test office.

```powershell
python -m app.office_cli backup cedar-test
python -m app.office_cli restore cedar-test --archive <printed-id> --into cedar-drill
python -m app.office_cli account cedar-drill --user reviewer --branch CLT --role owner
python -m app.office_cli serve cedar-drill --port 8110
```

Replace <printed-id> with the 32 characters returned by backup. Choose an independent 18–256 character archive passphrase and keep it separately. The encrypted .hvac archive lives inside the source office folder. This local drill does not protect against losing the entire disk. Restore checks the passphrase and office binding, SQLite integrity, foreign keys and destination before publishing a new database. The source office stays available. A copied archive requires its original office name and archive ID.

Recovery retains the case history, audit, payments and invoices. It clears login accounts, sessions, staged imports, active draft approvals, pending proposals and the review inbox. Re-provision users explicitly. Inspect the signed ledger and original case notes, recheck grants and review new proposals before enabling the paused schedules. The restored database is plaintext like the original local office. Keep both the active and recovered offices restricted to fictional data.

Before any real engagement, the buyer must agree storage location, retention, deletion evidence, backup expiry, recovery targets and access ownership. A restored copy must respect intervening deletions and revocations before use. Stop the affected server on a mistaken tenant identity, unexplained ledger difference or access anomaly.

## Acceptance boundary

This release exercises local account and process separation on one Windows machine under one operating-system user. Anyone with sufficient filesystem or shell access can administer those files. Hosting requires independent access and security review, managed identity and MFA, encrypted network and storage boundaries, backup custody, retention and deletion tests, alerting and an approved operating budget. A separately authorized buyer must validate exports, prices, contact permissions, workflow times and outcomes.

Reproduce the local evidence with python -m pytest -q, python tests/browser_office.py, python tests/browser_assurance.py, python tests/assurance_operability.py and python tests/office_quality.py. The --local-model option on the last command exercises the running local Qwen model. Each harness provisions disposable data under data/. Keep the answer labels separate from tuning.

## Current release validation

Use python tests/release_quality.py --local-model for the 104-case benchmark and python tests/commercial_transfer.py --local-model for the historical ten-label check. Each creates a fresh output folder. Run python tests/verify_quality_evidence.py for the short offline audit of the archived predictions. See [quality and limits](REVENUE_ASSURANCE_QUALITY.md). Never use the held-out messages in prompts, training or tuning.

Before showing a prospect the fictional office, use the [buyer copy](../output/pdf/HVAC-office-review.pdf) to compare Q0000, RA-J-missing, RA-J-balance, RA-J-warranty and RA-J-unapproved with their sources. Select All statuses for excluded warranty records. Keep the discussion about what staff would check. Nothing needs to be sent or invoiced.
