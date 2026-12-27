# Protected local office

Use the [office runbook](docs/OFFICE_RUNBOOK.md) to provision a fresh fictional office, assign named users and run the review scheduler. Each office uses its own server process and database. The commercial package and role-picker demonstration remain available below. See the [current release decision](docs/RELEASE_READINESS_MATRIX.md).

# Commercial pilot review

See [pilot package](deliverables/commercial/README.md), [operator guide](deliverables/commercial/demo-guide.md), [current test evidence](docs/TEST_REPORT.md) and [release decisions](docs/RELEASE_READINESS_MATRIX.md).

# HVAC Revenue Operations

[Revenue assurance upgrade](docs/REVENUE_ASSURANCE_SPEC.md): unified estimate/billing exception queue, source-backed financial reconciliation, draft-only decisions and honest outcome reporting. Start a **new isolated** session with `.\start-assurance.ps1`; open the printed loopback URL with `/?view=assurance`, choose Charlotte / owner, then Start session. [Operator runbook](docs/REVENUE_ASSURANCE_RUNBOOK.md), [quality benchmark](docs/REVENUE_ASSURANCE_QUALITY.md), [commercial gates](docs/REVENUE_ASSURANCE_RELEASE_GATES.md). Original data/history are preserved; no external integrations are activated.

[Competitive rebuild delivery](docs/REBUILD_DELIVERY.md): current results, workbench/CSV mapping, safe isolated launch, pilot economics and release blockers. Final suite: 79 passed; fresh model and commercial acceptance remain open.
Local-only fictional demonstration for independent residential HVAC contractors. No real provider connections.

## Current upgrade

Read [build status](docs/BUILD_STATUS.md) for current verification and the database incident. A test collection error reset the main demo database during this session. Incident snapshots were preserved. Its pre-session state remains unverified.

Choose a branch and role, then click Start session. This creates an explicit local demo session. The server checks its role and branch. For the local model, run `./start-local-model.ps1` in a separate PowerShell terminal. The project-local Ollama runtime and model use `.local-model`. Normal demo use needs loopback only. See the [official standalone runtime documentation](https://github.com/ollama/ollama/blob/main/docs/windows.mdx) and [model information](https://ollama.com/library/qwen2.5).

Estimate recovery includes staged CRM history import. Paste a batch with source and records, or source and CSV files per entity. Preview and inspect the results before committing. Financial batches require explicit approval. Supported entities include customers, opportunities, options, activities, calls, jobs, invoices, payments and permissions.

Before recovery approval, record advisor-verified facts. Record a customer reply explicitly accepting the chosen option by label before selecting it. Advance the demo clock to the appointment before field progression. Completion requires notes. Approvals, permissions and lifecycle rules apply to direct API requests.
## Windows
Open PowerShell in E:\hvac-ai-demo. Run:
```powershell
.\setup.ps1
.\start-demo.ps1
```
Open the printed loopback URL (normally http://127.0.0.1:8090). If the preferred port is occupied, the launcher prints the available port assigned by the OS. On Windows, use `.\start-demo.ps1 -Port 8091` to choose a different preferred port. Start a demo session as Charlotte owner. Ctrl+C stops the server. `/api/health` reports startup and model availability. The reset command is for disposable demo databases. It backs up the previous database beside the original.
## Ubuntu
```bash
bash setup.sh
bash start-demo.sh
```
Verified under WSL Ubuntu with Python 3.12.3 and a fresh workspace database. Linux uses `.venv-linux`. The retained x86-64 wheel cache also supports an install with package indexes disabled. Set `PIP_NO_INDEX=1 PIP_FIND_LINKS="$PWD/data/ubuntu-wheels"` for `bash setup.sh` when using it. Windows voice and OCR checks are documented separately in the test report.
## Local optional model
Start the project-local model as described above. The recovery workflow validates bounded structured proposals and shows the mode used. The voice console supports fixture transcription, typed input and local microphone recording. Physical microphone capture and speaker playback remain unverified. Windows OCR can scan the supplied synthetic label, and staff verify ambiguous fields.
## Data
SQLite uses `data/demo.db` by default with WAL and foreign keys. Fresh seeds write a manifest beside the database. The older lead importer has a sample in [fixtures/crm-leads.csv](fixtures/crm-leads.csv). Use fictional records in both import paths.
## Tests
Run `python -m pytest -q` and `node --check web/app.js`. The Windows Chrome harnesses `tests/browser_smoke.py`, `tests/browser_flagship.py` and `tests/browser_scenarios.py` each select a disposable database before importing the app. See [test report](docs/TEST_REPORT.md) and [demo runbook](docs/DEMO_RUNBOOK.md).



## Personal Codex Terra demonstration (no API billing)

Use `./start-assurance.ps1 -CodexDemo` for the owner's explicitly initiated, fictional-only Codex review. Select Charlotte / owner and Review with GPT-6.1 Terra. Existing local fallback remains; for production this is NOT an authorized shared subscription backend. See [Codex Terra demo](docs/CODEX_TERRA_DEMO.md).
