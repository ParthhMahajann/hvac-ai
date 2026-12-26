# Personal Codex Terra demo (2026-12-26)

The default personal Codex review model is GPT-6.1 Terra (gpt-6.1-terra), medium reasoning. It uses the owner's signed-in Codex CLI 0.178.0 and personal ChatGPT plan. No API key, API billing, token extraction, shared backend, public access, automated customer requests or paid-service inference. Usage is subject to the owner's subscription limits. The only external model operation is an explicitly confirmed, fictional case review or explicitly initiated synthetic evaluation. Original local Qwen and deterministic fallback remain unchanged.

## Launch

From PowerShell:
```powershell
Set-Location E:\hvac-ai-demo
.\start-assurance.ps1 -CodexDemo
```

Use the printed loopback URL with `/?view=assurance`, choose Charlotte / owner, then Start session. Search Q0000 and Review. Click Review with GPT-6.1 Terra (Codex plan), then confirm the case is fictional. Cancelling does not invoke the CLI. The resulting case proposal displays codex-demo recommendation and source evidence. If the CLI is unavailable, limited, invalid or requires human review, the validated fallback is labeled. The ordinary Analyze latest evidence locally button remains. The new mode never sends, bills, books or authorizes financial effects. Do not use it for actual customer data or as a hosted service for others; obtain appropriate authorization and production API billing before a paid deployment. Do not copy credentials or paste them into the project.

Each launch creates a unique, marked fictional DB under data/assurance-demo-codex-*/assurance.db. The service only enables this provider when HVAC_TEST=1, HVAC_CODEX_DEMO=1 and this marker is present and a selected fictional .test household passes the policy. Other users/roles, default requests and missing confirmation are excluded. The CLI call uses read-only sandbox, an isolated temporary working directory, ephemeral structured output, disabled shell/browser/plugins, no project config or API credentials, and rejects unexpected tool events. No automatic retries. Existing deterministic policy, schema validation, evidence IDs and approval guards stay active.

CLI authentication verification: codex login status reported Logged in using ChatGPT. One synthetic smoke produced validated JSON in 8.94 seconds; that minimal smoke classified ambiguous warranty as uncertain safely. Chrome acceptance used real Terra, 8.46s UI cycle, confirmed cancellation was silent, no page errors and no browser-external requests. The original demo.db SHA256 remained 9c3311b55f9a26d5a303f7a8f3dc1993f1b12a32622ff0fc2095e46f8cb8becb. A local preview returned HTTP 200 during startup but the host reclaimed the background process afterwards; use the interactive PowerShell command above for a session that stays open.

## Model quality

Personal, explicitly initiated synthetic held-out evaluation:
```powershell
python tests/codex_demo_quality.py --run-codex-demo --max-cases 19
```
This consumes the signed-in plan, stops on CLI/limit failures, and uses a fresh fixture dataset. All 19 cases were live Codex Terra results; 19/19 matched author-held-out category labels, 19/19 cited the current-message source, 19/19 evidence IDs belonged to retrieved context, 19/19 deterministic routes matched, and zero bounded draft commitments. Min/median/max 5.656/6.344/19.109 seconds (mean 7.39s). Earlier Qwen test: 10/19 category, 3/19 current-message citation; deterministic baseline 8/19. Current source-ID hint was also improved; comparison is of the complete pipeline, not a controlled model-only experiment. Diagnostic prompts may probe blocked cases; actual app refuses them. Terra still suggested callback for blocked permission cases, so never trust model suggestions over policy. No human comparison, production reliability, cost savings or buyer data validation is established by 19 synthetic examples. Evidence: data/assurance-demo-codex-j82f_ysq/codex-quality.json; browser evidence: data/assurance-demo-codex-_0dl2ms4/browser-evidence.json.

Additionally fixed the selected-channel freshness issue: a fresh SMS permission no longer lets a 100-day-old email permission authorize the email draft. New targeted regression test explicitly reproduced HTTP 200 before and expects HTTP 409 after.

Sources: https://learn.chatgpt.com/docs/non-interactive-mode ; https://openai.com/policies/sign-in-with-chatgpt-terms/
