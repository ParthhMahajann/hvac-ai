# Codex Terra local demonstration implementation plan

Goal: add an explicitly initiated, opt-in GPT-6.1 Terra analysis mode to the existing assurance workbench using the owner's signed-in Codex CLI. This is a personal synthetic-data demo only; it is not a commercial backend.

- Keep the existing local provider and fallback unchanged. Codex mode is separately enabled by a startup switch on a fresh isolated fictional demo database; only an owner may manually choose it and confirm that the case is fictional and uses plan allowance.
- Add a bounded adapter that uses the supported CLI command, verifies ChatGPT sign-in without reading tokens, excludes API-key credentials, uses an isolated temporary directory/read-only sandbox/disabled tools and structured JSON. Reject errors, tool events, unexpected fields or foreign evidence; fallback is labeled. No automatic retries, background use, external actions or credential extraction.
- Add tests first for missing confirmation, disabled demo gate, valid structured proposal, invalid evidence, timeout and tool-call fallback; then implement the route and UI. Keep the original data untouched.
- Verify regression tests, run a limited synthetic CLI test where supported, document exact results and launch command. Do not push or claim production or human parity.