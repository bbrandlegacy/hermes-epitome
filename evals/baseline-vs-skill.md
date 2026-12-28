# Evaluation: Baseline (RED) vs. `hermes-epitome` (GREEN)

Every skill in `hermes-epitome` was validated using fresh-context subagents (Gemini Flash, zero web access) across **15 concrete Hermes Agent v1.1.2 tasks** grouped into 4 suites.

- **RED (Baseline):** Subagents answered solely from pretrained knowledge, without reading `hermes-epitome` or upstream docs.
- **GREEN (With Pack):** Fresh subagents started at `skills/using-hermes-agent/SKILL.md` and loaded only the domain skills and references needed for their tasks.

## Score Summary

| Suite | Tasks | RED (No Pack) | GREEN (`hermes-epitome`) |
|---|---:|---:|---:|
| **1. Core CLI, Memory, `state.db`, Skills Hub** | 4 | 1.5 / 4 | **4 / 4** |
| **2. Auxiliary Models, Secrets, Profiles, Importer** | 3 | 0.5 / 3 | **3 / 3** |
| **3. MCP Filtering/Tool Search, Protocols, Script Cron, Gateways** | 4 | 0.5 / 4 | **4 / 4** |
| **4. `iron-proxy` Egress, `/rollback`, `hermes_sdk`, Desktop SDK** | 4 | 0.0 / 4 | **4 / 4** |
| **Total** | **15** | **2.5 / 15 (17%)** | **15 / 15 (100%)** |

## Observed RED Failures Eliminated by `hermes-epitome`

### Suite 1 — Core CLI, Memory, `state.db`, Skills Hub
- **RED failures:**
  - Claimed *"in-session `/loop 15m` is Claude Code"* and that Hermes has no in-session loop command (missed that `/heartbeat` retired into `/loop 15m <prompt> --later --forever`).
  - Recommended searching and installing from `skills.sh` and `clawhub.ai` via `hermes skills install` (both are **excluded and refused** in Hermes v1.1+).
  - Omitted `hermes sessions refresh-prompts` for updating continuing gateway prompts and omitted `hermes sessions repair` / `hermes sessions recover` (resorted to raw `sqlite3` SQL commands).
- **GREEN result (4/4):** Exact `/loop 15m <prompt> --later --forever`, frozen snapshot + `hermes sessions refresh-prompts`, exact `hermes doctor` + `hermes sessions repair`/`recover` (plus explicit warning never to delete `-wal`/`-shm`), and exact `skills.sh`/`clawhub.ai` exclusion with supported GitHub/official/tap/URL alternatives.

### Suite 2 — Auxiliary Models, Secrets, Profiles, Importer
- **RED failures:**
  - Claimed *"Hermes loads `~/.hermes/.env` as plain key/value dotenv and does not resolve `op://` URIs by itself"* and told the user to wrap `hermes` in external `op run` / `bws run` scripts (missed native `secrets.onepassword` / `secrets.bitwarden` startup resolution).
  - Claimed *"Hermes provides `hermes claw migrate` for OpenClaw, not a dedicated one-shot importer for `~/.claude`"* and generated manual `cp` / YAML translation steps (missed `hermes migrate claude-code` / `hermes import-agent claude-code` via `agent-importers`).
  - Recommended manual `HERMES_HOME` env exports and custom service units instead of `hermes profile create work` + `gateway.standalone: true`.
- **GREEN result (3/3):** Exact `auxiliary.compression` YAML + `hermes config set` reset to `auto`, native `secrets.onepassword` (`op://`) and `secrets.bitwarden` YAML + CLI setup, `hermes profile create work` + `gateway.standalone: true`, and `hermes migrate claude-code` / `hermes import-agent claude-code --sync`. *(Note: the subsequent 7-auditor QA pass against `llms-full.txt` removed obsolete `web_extract`/`session_search` auxiliary examples in favor of `vision:` and added `tts_audio_tags` / `background_review`.)*

### Suite 3 — MCP, Programmatic Protocols, Script Cron, Gateways
- **RED failures:**
  - Could not verify MCP allowlist/denylist YAML keys (`tools.include` / `tools.exclude`) or Tool Search schema deferral (`tools.tool_search`).
  - Missed Gateway JSON-RPC (`hermes-gateway-v1`, `@hermes/shared/gateway-client`), API Server (`:8642`, `API_SERVER_ENABLED`/`API_SERVER_KEY`), and Subscription Proxy (`hermes proxy start`, `:8645`).
  - Missed native script-only cron (`hermes cron create --no-agent --script ...`) and `hermes send --to telegram`, falling back to a bespoke `curl` script to the Telegram Bot API.
  - Missed that Feishu/Lark, Weixin, and Home Assistant moved out of core into official plugins (`hermes plugins install <name>`), plus Home Assistant's mandatory `watch_domains`/`watch_entities`/`watch_all` event filter requirement.
- **GREEN result (4/4):** All four tasks answered completely with verified YAML keys, commands, ports, env vars, and plugin install steps.

### Suite 4 — `iron-proxy` Egress, `/rollback`, `hermes_sdk`, Desktop SDK
- **RED failures:**
  - Total 0/4 blind spot: could not name or configure `iron-proxy` (`hermes egress`), `/rollback` shadow-git checkpoints, `hermes_sdk` (`Plugin`, `@plugin.tool`, `@plugin.on(model.output, hold_stream=True)`, `services.llm.complete`, `hermes plugins validate --require-sdk`), or `@hermes/plugin-sdk` (and did not know legacy `hermes dashboard` is deprecated).
- **GREEN result (4/4):** Exact `hermes egress` + `proxy:` YAML, opt-in `--checkpoints` + `/rollback` commands, runnable `hermes_sdk` Python plugin + `hermes plugins validate --require-sdk`, and runnable `@hermes/plugin-sdk` uncompiled ESM plugin using `jsx`/`jsxs` with clear warning against deprecated `hermes dashboard`.

## Post-Eval Line-by-Line QA Audit (7 Parallel Subagents vs. `llms-full.txt`)

After the RED → GREEN evaluation, 7 domain-dedicated subagents audited every skill, reference, root router, and web-UI prompt line-by-line against the full 129,269-line official `llms-full.txt` (277 articles; 765+ verified PASS checks) and resolved **50 confirmed discrepancies** plus **40 high-impact operational caveats**, including:
- Removing obsolete `web_extract` / `session_search` auxiliary slots (and adding `tts_audio_tags`, `background_review`, and `auxiliary.compression` context-window sizing rules).
- Fixing `ctx.services.llm.complete(...)` returning `str` directly (removing buggy `.text` call) and replacing legacy `complete_structured` with `structured()`/`astructured()`.
- Clarifying `hermes chat -q` (stays open on TTY) vs `--oneshot`/`-Q` and root `hermes -z`, `hermes secrets` split subcommands, `hermes hooks list|test|revoke|doctor` (no `approve`), and `batch_runner.py` (`--dataset_file`/`--batch_size`/`--run_name`).
- Fixing file-write sensitivity rules (`~/.ssh/config` approval-gated; `auth.json`/`config.yaml`/project `.env` read-denied but writable), webhook default MCP exposure (`no_mcp`), Email `EMAIL_AUTHSERV_ID` silent-drop behavior, Kanban `protocol_violation` vs `crashed` thresholds, `Idempotency-Key` `409 idempotency_key_conflict` on `/v1/runs`, and Docker `virtiofs`/`9p` WAL corruption rules.
