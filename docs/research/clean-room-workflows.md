# Public workflows and original design

Evidence basis: source IDs C01–C15 and S01–S15 in source-register.csv. No proprietary assets, code, copy, prompts or account data were copied. Public pages expose workflow claims and illustrative interfaces, not transactional implementation. No dependency was added from competitor repositories.

| Workflow | Public pattern | Independent local specification | Acceptance |
|---|---|---|---|
| Inquiry | C06–C11: call/form -> qualify -> book/handoff | Persist novel input; deterministic safety/suppression; validated classification outside write lock; staff task | Hazard overrides model; no unsupported draft; duplicate event once |
| Estimate | C01–C05/C13–C15: open estimate -> follow-up -> response | Map source headers; preview CSV conversion errors; commit exact batch; group alternatives; verify facts; approve exact recipient/channel | Reject ambiguous/malformed records; replay once; opt-out/sale blocks queued send |
| Capacity/job | C09/C11: booking -> field work -> payment | Existing transactional reservation and permitted job transitions; retain CRM as intended system of record | Concurrent reservation, no capacity and invoice consistency tests |
| Cancellation/renewal | C10/C14: re-engage existing demand | Existing waitlist and renewal simulator; keep secondary to flagship | No automatic reschedule; customer confirmation; renewal replay once |
| Reporting | C04/C12/C15: attribution and outcomes | Opportunity evidence export; one-option values; recorded collections after refunds; frozen comparison with incomplete data withheld | Independently recompute cents; never label bookings revenue or causal lift |
| Exceptions | C06/C13/C15: human routing | Visible blocked/paused/failed work with an accountable advisor and current reason | Persist task state and audit; bounded retry, no hidden autonomous escalation |

Architecture hypothesis shared by connected offerings: some authorized API or scheduled data exchange must carry CRM state. Its cadence, isolation, transaction boundaries, queue, database and providers remain UNKNOWN. Website assets are marketing-surface evidence only. A feature being undocumented is not evidence of absence.
