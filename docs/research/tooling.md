# Tooling preflight — 2026-12-22

Available: built-in live public web search/open, PowerShell, Git executable, rg, Python 3.12.5, Node 20.17.0/npm 10.9.0, installed Python Playwright 1.63.0, local Chrome and project-local Ollama executable/model files. No new MCP, package or model installation required. No repository `.git` exists: source checkpoint is `data/competitive-rebuild/pre-change-source.zip`; no branch or commit claimed.

Observed machine: i5-1135G7, eight logical processors, 16,948,453,376 bytes physical RAM; MX450 reported 2,147,483,648 bytes VRAM; E: free 592,446,750,720 bytes at inspection. Docker and Ollama were absent from PATH; this does not mean Docker is uninstalled. The project-local Ollama is under `.local-model`.

`python -m pip check` reports shared-environment conflicts (including FastAPI/Starlette, pydantic consumers, NumPy/Numba, pytest-asyncio). No global packages changed. Existing Flask runtime and pytest suite ran; package compatibility is not equivalent to a clean dependency audit. No vulnerability scan result is claimed. Browser automation uses installed Chrome in a fresh isolated headless context and blocks non-loopback app requests.

Exact baseline commands: `git status --short`, `git branch --show-current`, `git log -5 --oneline` (all: not a repository); `python -m pip check` (conflicts); `node --check web/app.js` (pass); `python -m pytest -q` (61 pass, 112.05 seconds); `python tests/browser_flagship.py --crm --retry` (pass, fallback; log in data/competitive-rebuild/baseline-browser.log).

External research never accessed local credentials or submitted forms. Read-only website extraction failed or returned partial content for some URLs; those limitations are retained in the source records. Public trials, authenticated API sandboxes, commercial contract terms and independent operator acceptance remain untested.
