# HVAC Revenue Operations — persistent project instructions
Authoritative specification: HVAC_2027_Codex_Master_Prompt.md (read fully before changes).
Objective: Parth and Harsh's local-only US residential HVAC agency demonstration, flagship estimate recovery, 30-day $650 pilot and $599/month configurable assumptions. Never guarantee outcomes.
Work in E:\hvac-ai-demo only. Fictional data, loopback, no external provider actions. Integer cents; branch scoped; customer text untrusted. Explicit human approval for outreach and financial changes. Safety escalation overrides automation.
Architecture: Flask/Werkzeug modular monolith (FastAPI/Starlette installed versions incompatible), SQLite WAL, locally served JS/CSS browser UI. See docs/ARCHITECTURE.md and docs/DECISIONS.md. Keep docs/BUILD_STATUS.md and docs/TEST_REPORT.md honest after each milestone. Do not reset existing database on launch.
Project memory: Read [build status](docs/BUILD_STATUS.md) and the [client review upgrade plan](docs/RECOVERY_UPGRADE_PLAN.md) when resuming this work. The plan records proposed milestones and release evidence. The master specification governs implementation. The user confirmed $650 as the configurable 30-day pilot default.
Testing: tests/conftest.py sets HVAC_DB before application imports. Every standalone harness must also set a disposable database path before importing app.db, app.seed or app.main. Preserve incident snapshots listed in BUILD_STATUS.md. Verify final browser/model evidence before claiming readiness.
Paid pilot: Follow [paid pilot readiness](docs/PAID_PILOT_READINESS.md) and record gate evidence in the test report. Contractor onboarding and real provider checks require separate authorization.
Commands: `python -m app.seed` (initialize), `python -m app.launch` (start), `python -m pytest -q`, `python -m app.seed --reset` (disposable demo only). See README.md and docs/DEMO_RUNBOOK.md.

