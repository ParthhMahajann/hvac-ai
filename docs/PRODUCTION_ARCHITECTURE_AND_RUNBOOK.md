The December 27 protected office release adds named login, isolated SQLite files and processes, scheduled internal reviews and current-record triage. Use the [office runbook](OFFICE_RUNBOOK.md), [quality measurements](REVENUE_ASSURANCE_QUALITY.md) and [current release matrix](RELEASE_READINESS_MATRIX.md) for the latest evidence. The original role-picker profile and proposed hosted architecture have separate scopes.

# Operating architecture and release control

Current path: fictional export → local preview → exact approved commit → branch-scoped SQLite WAL → review queue → signed staff decision → local evidence export. Personal Terra is available only through the existing marked fictional owner-initiated CLI path. Local Qwen and bounded fallback remain available. Paid production inference requires a separately contracted provider account and approved spend cap.

Proposed staging: authorized masked export → tenant-specific encrypted intake → isolated tenant worker → dedicated database → authenticated staging reviewer. Until signoff staging exercises use synthetic fixtures. Proposed production: identity provider with MFA → server-side tenant/role lookup → tenant-scoped API and export policy → isolated job queue/database → append-only audit sink. Use per-tenant database credentials, encryption keys and storage paths. Separate signing keys and secrets per environment. Keep personal accounts out of every hosted profile.

SQLite fits a single operator and isolated staging worker. Require measured lock contention and restore targets before choosing PostgreSQL for concurrent workers. Implement and independently verify row policies or separate databases, denial across tenants on every queue/export/backup path, CSRF protection, session expiry, least privilege and secrets rotation. No hosted profile is implemented.

Operations: Harsh owns deployment and backup; Parth owns contractor approval and incident communication (proposed assignments). Before rollout snapshot source and schema, restore into a new tenant sandbox, compare counts, hashes, signed ledger and role-denial probes. Release one tenant with read-only export ingestion. Monitor failed mappings, stale permissions, queue age, review latency, costs and retry exhaustion. Cap per-tenant work and provider requests. Disable processing on identity mismatch or budget breach. Alert responsible human and log evidence references without full customer text.

Rollback: pause worker and provider credentials, preserve restricted incident evidence, revert application version, validate schema compatibility on a restored clone and reconcile intervening authorized events before switching traffic. Never overwrite a source export. Rotate compromised secrets and revoke sessions. Agree recovery time and recovery point with buyer; exercise restore and access revocation before activation. Retention owner deletes tenant exports and derived records after contractual expiry, records deletion evidence, expires backups on agreed schedule and reapplies deletion records after restore.

Budget hypothesis for one test tenant: 1 worker, 2 CPU cores, 4 GB memory, encrypted backups, $20–80/month infrastructure plus measured support time. Vendor quotes and load tests pending. Any hosted inference requires separate billing, data-processing terms, service identity, tenant isolation, rate limits, cost alerts and written activation. No live deployment has been performed.

```mermaid
flowchart LR
    A[Authorized masked export] --> B[Encrypted tenant intake]
    B --> C[Isolated worker and database]
    D[Identity provider and MFA] --> E[Tenant scoped reviewer API]
    E --> C
    C --> F[Restricted audit and backup storage]
    E --> G[Human approved evidence report]
```
This diagram describes the proposed hosted deployment. Activation requires the release matrix approvals.
