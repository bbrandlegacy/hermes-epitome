---
name: using-hermes-agent
description: Use when working with Nous Research's Hermes Agent (hermes CLI, TUI, Desktop, Webapp, gateway, SOUL.md, USER.md, MEMORY.md, AGENTS.md, state.db) or unsure which Hermes subsystem or skill applies.
---

# Using Hermes Agent

Distilled entrypoint for **Hermes Agent v1.1.2** (`NousResearch/hermes-agent`, canonical docs at `https://hermesagent.com/docs`). Replaces traversing ~277 pages (~1.96M tokens) of `llms-full.txt` with targeted, verified references.

## Critical v1.1.2 Corrections (Do Not Hallucinate Retired Patterns)

Frontier models frequently give outdated pre-v1.1 advice. Verify every answer against these current truths:

| Common Hallucination | Verified Hermes Agent v1.1.2 Reality |
|---|---|
| "`/heartbeat` runs recurring session checks" | **Retired.** Use `/loop 10m <prompt> --later --forever` (and `/loop status\|pause\|resume\|stop`). |
| "Install from `skills.sh` or `clawhub.ai`" | **Excluded / refused.** Use `official/...`, GitHub `owner/repo/skill`, `well-known:<url>`, taps, or direct `SKILL.md` URLs. |
| "Use `hermes dashboard` or `window.__HERMES_PLUGIN_SDK__`" | **Deprecated / slated for removal.** Use `hermes webapp` or Hermes Desktop (`hermes desktop`) + `@hermes/plugin-sdk`. `hermes serve` is also deprecated for chats. |
| "Sessions are JSONL files" | **Replaced.** Sessions live in SQLite `~/.hermes/state.db` (+ `-wal`/`-shm` sidecars) with FTS5 search. |
| "Hermes cannot resolve `op://` or Bitwarden natively" | **Wrong.** Native startup secret orchestrator supports 1Password (`op://`), Bitwarden (`bws`), and command helpers under `secrets:` in `config.yaml`. |
| "No one-command importer for `~/.claude`" | **Wrong.** `hermes import-agent claude-code` (or `hermes migrate claude-code` / `hermes setup`) imports Claude Code, Codex, Cursor, OpenClaw, Grok Bot, and OpenBot via the official `agent-importers` plugin. |
| "Write Python plugins with `register(ctx)` + `ctx.llm`" | **Legacy.** New Python plugins use `hermes_sdk` (`Plugin`, `@plugin.tool`, `@plugin.on(...)`, `services.llm.complete(...)`) and `hermes plugins validate --require-sdk`. |
| "Feishu, Weixin, QQ, DingTalk, WeCom, Yuanbao, Home Assistant are core gateways" | **Moved to plugins.** Install via `hermes plugins install <name>` (Official: `feishu`, `homeassistant`, plus `weixin` and `qqbot` pre-installed by default; Labs: `dingtalk`, `wecom`, `yuanbao`). |
| "`hermes-agent.org` / `.ai` / `.icu` are official" | **Unofficial.** Only `hermesagent.com`, `nousresearch.com` (and its subdomains), `github.com/NousResearch`, and Docker Hub `nousresearch/hermes-agent` are official. |

## Route to the Right Specialist Skill

| If the task involves... | Load skill |
|---|---|
| Installing (Desktop/CLI/Docker/Nix/Windows/Termux), `config.yaml`, main & `auxiliary:` models, providers, Nous Portal, local LLMs, credential pools, fallbacks, 1Password/Bitwarden/command secrets, managed scope, remote config, `hermes profile`, `hermes import-agent` | `installing-and-configuring-hermes` |
| Messaging gateway, Telegram/Discord/Slack/WhatsApp/Signal/Email/SMS/Matrix/Teams/iMessage/IRC/A2A/Webhooks/Relay, multiplexing gateways, `hermes send`, Hermes Mobile, Webapp Auth | `integrating-hermes-gateways` |
| External MCP servers (`mcp_servers`), tool filtering (`include`/`exclude`), Tool Search (`tool_search`), ACP (`hermes acp`), OpenAI API Server (`:8642`), Subscription Proxy (`:8645`), Gateway JSON-RPC (`@hermes/shared/gateway-client`), Python `AIAgent`, NeMo Relay | `connecting-hermes-mcp-and-apis` |
| Toolsets, browser/computer-use/voice/LSP/code-exec, `MEMORY.md`/`USER.md`, external memory providers (Honcho, etc.), skills & Curator, Cron & script-only (`--no-agent`) watchdogs, `/loop`, `/goal`, `delegate_task`, Kanban boards/worker lanes, hooks | `automating-hermes-workflows` |
| Approval modes, YOLO, hardline blocklist, `approvals.deny`, `HERMES_WRITE_SAFE_ROOT`, Docker/SSH sandboxes, `iron-proxy` egress firewall, Docker network isolation, Credential Vault, Checkpoints & `/rollback`, agent quality debugging, `state.db` WAL/FTS recovery, cron debugging | `hardening-and-troubleshooting-hermes` |
| Building Python plugins (`hermes_sdk`), hooks/middleware, `services.llm`, subagent lifecycle API, provider plugins (model, memory, context engine, terminal, delegation, browser, vault, secret source), Desktop plugins (`@hermes/plugin-sdk`), catalog submission | `extending-hermes-with-plugins` |

## Which File Does What (Fast Map)

| File | Location | Owner | Injection Rule |
|---|---|---|---|
| `SOUL.md` | `~/.hermes/SOUL.md` (never CWD) | User | Slot #1 of system prompt (agent persona/voice) |
| `USER.md` | `~/.hermes/memories/USER.md` (1,375 chars) | Agent (`memory` tool) | **Frozen snapshot** at session start |
| `MEMORY.md` | `~/.hermes/memories/MEMORY.md` (2,200 chars) | Agent (`memory` tool) | **Frozen snapshot** at session start |
| `.hermes.md` / `AGENTS.override.md` / `AGENTS.md` / `CLAUDE.md` / `.cursorrules` | `.hermes.md` (CWD→git root); `AGENTS.md` (git root→CWD); `CLAUDE.md`/`.cursorrules` (CWD at startup) | Repo/User | **One type wins** per session (in that priority order); `AGENTS.md`/`CLAUDE.md`/`.cursorrules` subdirs load progressively on file access |
| `config.yaml` | `~/.hermes/config.yaml` (or `/etc/hermes/config.yaml` managed) | User / CLI | Non-secret settings; per-agent under `~/.hermes/profiles/<name>/` |
| `.env` | `~/.hermes/.env` (0600) | User / CLI | Secrets & bootstrap tokens (`BWS_ACCESS_TOKEN`, `OP_SERVICE_ACCOUNT_TOKEN`, bot tokens) |
| `auth.json` | `~/.hermes/auth.json` | OAuth flows | Single-use OAuth refresh tokens (shared across profiles unless `hermes -p <name> auth add`) |
| `state.db` | `~/.hermes/state.db` (+ `-wal`, `-shm`) | SQLite WAL | Canonical sessions, messages, and derived FTS5 index |

**Frozen snapshot rule:** Mid-session edits to `MEMORY.md`, `USER.md`, `SOUL.md`, or `AGENTS.md` persist immediately on disk, but the active system prompt keeps its session-start snapshot to preserve LLM prefix caching. Start `/new`, trigger `/compress`, or run `hermes sessions refresh-prompts` to adopt updates on continuing gateway conversations without resetting history.

## Essential Surface Commands

```bash
hermes                     # Interactive classic CLI (or TUI if display.interface: tui)
hermes --tui               # Modern Ink TUI (--native keeps terminal scrollback)
hermes chat --oneshot -q "<prompt>"  # Single query & exit (-q alone on TTY stays open); or `hermes -z "<prompt>"`
hermes -p <agent> <cmd>    # Target a named agent/profile
hermes doctor              # Full health, auth, managed scope, WAL holder & config check
hermes status              # Agent, auth, and gateway platform status
hermes prompt-size         # Offline byte breakdown of system prompt + tool schemas
hermes pause / resume      # Global emergency stop for cron, kanban, and gateway turns
```

## Deep References

- **Files, directory layout, prompt assembly, official domains:** Read [references/files-and-architecture.md](references/files-and-architecture.md)
- **Full CLI command families & in-chat slash commands:** Read [references/cli-and-slash-commands.md](references/cli-and-slash-commands.md)
