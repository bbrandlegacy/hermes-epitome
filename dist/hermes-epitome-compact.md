# Hermes Epitome — Distilled Hermes Agent v1.1.2 Knowledge Pack

> Authoritative distillation of Nous Research's Hermes Agent v1.1.2 documentation (277 pages, ~1.96M tokens at `https://hermesagent.com/docs/llms-full.txt`).
> Source repository: `https://github.com/bbrandlegacy/hermes-epitome`

## Edition: Compact (All 7 Core Skills)


---

<!-- SKILL 1: using-hermes-agent -->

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

---

<!-- SKILL 2: installing-and-configuring-hermes -->

# Installing and Configuring Hermes Agent

## Installation (Tier 1 & Tier 2)

Never recommend `pip install hermes-agent`, `uv tool install`, `brew install`, or AUR—all are **unsupported**. Use official `hermesagent.com` sources only:

```bash
# macOS / Linux / WSL2 (CLI + source checkout at ~/.hermes/hermes-agent, wrapper at ~/.local/bin/hermes)
curl -fsSL https://hermesagent.com/install.sh | bash
# Non-interactive / flags: --non-interactive --channel main --skip-browser --skip-computer-use --install-gateway-service

# Windows (native PowerShell; wrap in scriptblock to pass flags)
iex (irm https://hermesagent.com/install.ps1)
# With flags: & ([scriptblock]::Create((irm https://hermesagent.com/install.ps1))) -NonInteractive -Channel main

# Add Desktop app after CLI install, or download DMG (macOS 13+ arm64) / MSIX (Win 11 22H2+) from hermesagent.com
hermes desktop

# Docker (updates by pulling new image; `hermes update` is unsupported in Docker)
docker pull nousresearch/hermes-agent
```

Fastest first-run setup (300+ frontier models + Nous Tool Gateway via one OAuth login):
```bash
hermes setup --portal
```

## Main vs Auxiliary Model Slots

Hermes separates **Main** (`model:`) from **Auxiliary** (`auxiliary.<task>:`) side-job models (`compression`, `vision`, `approval`, `title_generation`, `review`, `background_review`, `mcp`, `voice_chat`, `tts_audio_tags`, `goal_judge`, `curator`, `profile_describer`, `triage_specifier`, `kanban_decomposer`). Every auxiliary slot defaults to `provider: auto` (follows main model, then `auxiliary.<task>.fallback_chain`, then `fallback_providers`). (`web_extract` and `session_search` do **not** use an auxiliary LLM; `session_search` is pure SQLite FTS5.)

```yaml
# ~/.hermes/config.yaml
model:
  provider: openrouter
  default: anthropic/claude-sonnet-4.6
  base_url: ''
  api_mode: chat_completions

auxiliary:
  compression:
    provider: openrouter
    model: google/gemini-3.5-flash-lite
  vision:
    provider: openrouter
    model: google/gemini-3.5-flash-lite
  curator:
    provider: openrouter
    model: google/gemini-3-flash-preview
    timeout: 600
```

CLI management:
```bash
hermes model                                             # Interactive picker (main + auxiliary + reasoning effort)
hermes config set auxiliary.compression.provider openrouter
hermes config set auxiliary.compression.model google/gemini-3.5-flash-lite
hermes config set auxiliary.compression.provider auto    # Reset slot to auto (with model "")
hermes config set auxiliary.compression.model ""
```

**Note:** On a brand-new install `config.yaml` starts with `model: ""`; running `hermes setup` or `hermes model` upgrades it to the mapping form.

## Resilience: Credential Pools & Fallback Providers

1. **Credential pools** (same-provider key/OAuth rotation, tried first): `hermes auth add <provider> --type api-key|oauth`, `hermes auth list`, `hermes auth priority <p> <target> <n>`, `hermes auth reset <p>`. Configure strategy under `credential_pool_strategies: { openrouter: round_robin }` (`fill_first` default, `round_robin`, `least_used`, `random`).
2. **Fallback providers** (cross-provider turn-scoped failover): `hermes fallback` (`add`, `list`, `remove`, `clear`, `check --live --json`). Writes top-level `fallback_providers:` list (replaces legacy singular `fallback_model`).

## Native Secret Sources (1Password, Bitwarden, Command Helper)

Hermes resolves secrets natively at process startup after loading `~/.hermes/.env` (never wrap Hermes in external `op run` / `bws run` unless CI/CD already injects secrets). Bootstrap tokens (`OP_SERVICE_ACCOUNT_TOKEN`, `BWS_ACCESS_TOKEN`) are **hard-stripped** from agent/tool subprocesses and cannot be re-allowed by `terminal.env_passthrough`.

```bash
# 1Password (op:// references)
hermes secrets onepassword setup --account my.1password.com --token-env OP_SERVICE_ACCOUNT_TOKEN --token "$OP_SERVICE_ACCOUNT_TOKEN"
hermes secrets onepassword set OPENAI_API_KEY "op://Private/OpenAI/api key"
hermes secrets onepassword sync && hermes secrets onepassword status

# Bitwarden Secrets Manager (auto-installs PM-pinned `bws`)
hermes secrets bitwarden setup
hermes secrets bitwarden status
hermes secrets bitwarden token   # Rotate revoked/expired BWS_ACCESS_TOKEN
```

Command helper (any CLI vault emitting `KEY=VALUE`, POSIX-only, 3s timeout, stderr discarded):
```yaml
secrets:
  command:
    enabled: true
    command: "pass show hermes/env"
    override_existing: false
```

## Multi-Agent Profiles & Importing Other Agents

Never run two processes against the same `HERMES_HOME`. Create isolated agents under `~/.hermes/profiles/<name>/` (auto-creates a `~/.local/bin/<name>` command alias):

```bash
hermes profile create work                       # Blank agent sharing current API keys & model
hermes profile create work --clone               # Copy config, .env, SOUL.md, skills, memories, plugins (strips messaging bots!)
hermes profile create work --clone-all           # Full working snapshot (excludes sessions, state.db, cron, checkpoints)
hermes profile create work --no-skills           # Empty agent with .no-bundled-skills marker
hermes profile create work --no-credentials      # No .env API keys copied (still reads root OAuth logins unless re-authed)
hermes profile use work                          # Sticky default; or pass `hermes -p work ...` / `work chat`
hermes profile describe work --text "Backend PR reviewer"
```

**Important clone rules:**
- Messaging bot tokens/allowlists are **never cloned** unless `--clone-channels` (prevents polling collisions; refused while multiplexed gateway serves source).
- Single-use OAuth logins (Nous, Anthropic, Codex, xAI) stay shared via root `~/.hermes/auth.json`—even with `--no-credentials`—unless you sign in separately via `hermes -p work auth add <provider>`.

**One-command import from Claude Code, Codex, Cursor, OpenClaw, Grok Bot, OpenBot** (`agent-importers` official plugin):
```bash
hermes migrate claude-code                       # Installs plugin if missing + previews plan
# Or directly:
hermes plugins install agent-importers
hermes import-agent claude-code --dry-run        # Preview ~/.claude (CLAUDE.md, Bash allow/deny, MCP, skills)
hermes import-agent claude-code                  # Apply (never imports API keys/credentials!)
hermes import-agent --sync                       # Digest-based incremental resync from ~/.claude / ~/.codex / ~/.cursor
```

## Deep References

- **All 35+ providers, local llama.cpp/Ollama/MLX, MoA, Codex runtime, fallbacks & pools:** Read [references/providers-and-models.md](references/providers-and-models.md)
- **`config.yaml` schema, 1Password/Bitwarden/command configs, Managed Scope, Remote Config, Agent Distributions & Import tables:** Read [references/config-and-secrets.md](references/config-and-secrets.md)
- **OS install matrix (macOS/Win/Linux/Docker/Nix/Termux), Desktop multi-connection & updating:** Read [references/platforms-and-deployment.md](references/platforms-and-deployment.md)

---

<!-- SKILL 3: integrating-hermes-gateways -->

# Integrating Hermes Gateways & Messaging

The Hermes **gateway** (`hermes gateway`) is the canonical background process that hosts messaging adapters, runs the cron ticker (every 60s), serves the Webapp (`:9120`), feeds Desktop/Mobile/TUI clients, and dispatches Kanban workers.

## Quick Lifecycle & Multiplexing

Modern Hermes runs **one multiplexed host gateway** serving all local agents (profiles) unless an agent sets `gateway.standalone: true`:

```bash
hermes gateway setup                      # Interactive platform wizard
hermes gateway install                    # Install systemd (tries non-root linger), launchd, or Windows login task
hermes gateway start | stop | restart
hermes gateway status                     # Host status + served agents
hermes gateway list                       # Every agent and its gateway state
hermes gateway migrate --multiplex --dry-run   # Preview folding per-profile gateways into one multiplexed host
hermes gateway migrate --multiplex             # Apply migration
```

**Warning:** Never clone messaging bot tokens across agents (`hermes profile create --clone` strips them by default). Two adapters holding the same token fight over polling or get parked by the multiplexer.

## Core vs Plugin-Migrated Platforms

Several platforms **moved out of Hermes core** into plugins. Keep the exact same env vars and `platforms.<name>` config keys, but install the plugin **per agent** (`hermes -p <profile> plugins install <name>`) and restart the gateway:

| Platform | Status | Install Command | Notes |
|---|---|---|---|
| **Feishu / Lark** | Official plugin | `hermes plugins install feishu` | Requires `FEISHU_APP_ID` + `FEISHU_APP_SECRET`; cannot run under `plugins.isolation: host` |
| **Weixin (personal WeChat)** | Official plugin (installed by default) | `hermes plugins install weixin` | iLink Bot API QR login via `hermes gateway setup` (`WEIXIN_*`) |
| **QQ Bot** | Official plugin (installed by default) | `hermes plugins install qqbot` | Idle until `QQ_APP_ID` + `QQ_CLIENT_SECRET` set |
| **Home Assistant** | Official plugin | `hermes plugins install homeassistant` | `HASS_TOKEN` + `HASS_URL`; exposes 4 `ha_*` tools + WebSocket events (must set `watch_domains`/`watch_entities`/`watch_all` or events drop) |
| **DingTalk** | Hermes Labs plugin (opt-in) | `hermes plugins install dingtalk --enable` | `DINGTALK_CLIENT_ID` + `DINGTALK_CLIENT_SECRET` |
| **WeCom / WeCom Callback** | Hermes Labs plugin (opt-in) | `hermes plugins install wecom --enable` | `WECOM_BOT_ID` + `WECOM_SECRET` (AI Bot), or `WECOM_CALLBACK_CORP_ID` / `_CORP_SECRET` / `_AGENT_ID` / `_TOKEN` / `_ENCODING_AES_KEY` (Callback) |
| **Yuanbao** | Hermes Labs plugin (opt-in) | `hermes plugins install yuanbao --enable` | `YUANBAO_APP_ID` + `YUANBAO_APP_SECRET` |

**Core built-in platforms:** Telegram, Discord, Slack (Socket Mode), WhatsApp (Baileys bridge via `hermes whatsapp`), WhatsApp Business Cloud API (`hermes whatsapp-cloud`), Signal (`signal-cli`), Email (IMAP/SMTP), SMS (Twilio), Matrix, Mattermost, Google Chat (Pub/Sub), Microsoft Teams, `msgraph_webhook` (pair with official `teams-pipeline` plugin for Teams Meeting summaries), BlueBubbles (iMessage), Photon (managed iMessage), IRC, Buzz (Nostr), SimpleX, ntfy, Raft, LINE, Webhooks (`:8644`), A2A v1.0 (`:9900`), API Server (`:8642`), and Hermes Relay (experimental).

## Piping Script Output Without an LLM (`hermes send`)

Push text or files from any shell script, CI job, or cron watchdog to any configured platform—**zero LLM call, no running gateway required**:

```bash
hermes send --to telegram "deploy finished"
echo "RAM 92%" | hermes send --to telegram:-1001234567890
hermes send --to telegram:-1001234567890:17585 "threaded topic reply"
hermes send --to slack:#eng --subject "[CI] build.log" --file build.log
hermes send --to whatsapp:GROUP@g.us --mention 15551234567 "@15551234567 check build"
hermes send --list [platform]             # Discover valid targets
```
Exit codes: `0` sent, `1` delivery error, `2` usage/config error. (For OOM/disk-full host-failure watchdogs where Python itself might not load, prefer minimal `curl`.)

## Authorization & Intentional Silence

- **Default-deny:** If no allowlist is set and `GATEWAY_ALLOW_ALL_USERS` is unset, **all users are denied**. Set `<PLATFORM>_ALLOWED_USERS` / `GATEWAY_ALLOWED_USERS`, or approve DM pairing codes via `hermes pairing approve <platform> <code>`.
- **Intentional silence tokens:** Returning strictly `[SILENT]`, `SILENT`, `NO_REPLY`, or `NO REPLY` (case/whitespace-normalized) suppresses outbound delivery while keeping turn alternation intact in transcripts. **Caveat:** On messages from a person (except unaddressed Slack/Telegram messages), a bare silence token prints a short visible notice unless `platforms.<name>.allow_silence: true` (or `channel_overrides.<id>.allow_silence: true`) is set in `config.yaml`.

## Remote Webapp & Hermes Mobile (`:9120`)

Never port-forward `9120` over plain HTTP or use `tailscale funnel`. Keep `webapp.host: 127.0.0.1` behind **Tailscale Serve** (`tailscale serve --bg 9120`) or a named **Cloudflare Tunnel**, gated by **Nous Portal OAuth** (fail-closed: exits `78` if bound non-loopback without an auth provider):

```bash
hermes auth add nous
hermes webapp register --public-url https://hermes.example.com
hermes webapp --host 127.0.0.1 --port 9120 --no-open
hermes gateway restart --detach
hermes webapp --status
```
Mobile push notifications use the `hermes-mobile-app-connector` plugin (AES-256-GCM E2E encrypted previews).

## Deep References

- **Per-platform env vars, auth quirks, Slack thread `!` commands, and WhatsApp/Teams/Email setup:** Read [references/messaging-platforms.md](references/messaging-platforms.md)
- **Multiplexing gateways, Webhooks (`:8644`), A2A v1.0 (`:9900`), Hermes Relay, Webapp OIDC/trusted proxies:** Read [references/multi-gateway-and-webhooks.md](references/multi-gateway-and-webhooks.md)

---

<!-- SKILL 4: connecting-hermes-mcp-and-apis -->

# Connecting Hermes: MCP Servers & Programmatic Protocols

## Configuring External MCP Servers (`config.yaml`)

Hermes acts as an MCP client supporting stdio, Streamable HTTP (default), and SSE transports, plus OAuth 2.1 PKCE, mTLS, lazy schema caching, trust tiers, and per-chat spend limits. Cursor/Claude env refs (`${VAR}`, `${env:VAR}`) and context vars (`${workspaceFolder}`, `${userHome}`, `${/}`) work unchanged:

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "${env:GITHUB_TOKEN}"
    lazy: true                          # Register from cached schemas; spawn on first tool call
    trust: full                         # full (default) | untrusted (prompts before every call)
    tools:
      include: [create_issue, list_issues, "get_*"]   # Exact names or fnmatch globs; wins over exclude
      exclude: []                                      # Ignored if include is set
      resources: false                                 # Disable list_resources / read_resource wrappers
      prompts: false                                   # Disable list_prompts / get_prompt wrappers

  remote_api:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer ${MCP_TOKEN}"             # Fails closed if MCP_TOKEN unset
    auth: oauth                                        # Optional OAuth 2.1 PKCE
    spend_limit: 50                                    # Per-chat cap (asks even under --yolo / trust: full)
    cost_unit: credits
    tool_costs:
      render_video: { credits: [2, 5], note: "per clip" }
```

Each enabled server dynamically creates toolset `mcp-<server>` (alias `<server>`). In `platform_toolsets.<p>`, omit MCP names to include all servers, name specific servers to restrict, or pass `no_mcp` to exclude all.

## Preventing Tool Schema Context Bloat (`Tool Search`)

**Tool Search** is **ON by default** (`tools.tool_search.enabled: auto`) and replaces MCP, non-core plugin, and curated cold built-in tool schemas with 3 bridge tools (`tool_search`, `tool_describe`, `tool_call` — unwrapping hooks/approvals onto the real underlying tool):

```yaml
tools:
  tool_search:
    enabled: auto          # auto (currently alias of on) | on | off
    threshold_pct: 5       # Listing budget % of model context window
    listing: auto          # Compact per-server manifest; degrades per oversized server to summary line
    listing_max_tokens: 4000
    search_default_limit: 5
    max_search_limit: 25
    # defer: []            # Uncomment to force every tool eager (replaces curated cold built-in list)
```

- **Tiered disclosure:** Small catalogs show a grouped name + ≤60-char description manifest (so the model skips `tool_search` and jumps straight to `tool_describe`); huge servers (e.g., 3,300-tool flat APIs) automatically collapse to a one-line server summary without degrading small sibling servers.
- Also bridges Nous-managed remote **connectors** (`connectors__<app>__<tool>`); disable via `tools.connectors.enabled: false`.

## Choosing a Programmatic Protocol to Drive Hermes

Hermes ships **5 programmatic entrypoints** (3 external protocols + in-process Python library driving `AIAgent`, plus the raw Subscription Proxy):

| Integration Surface | Wire / Transport | Use When | Command / Entrypoint |
|---|---|---|---|
| **ACP** (Agent Client Protocol) | JSON-RPC 2.0 over stdio | IDE plugins (VS Code, Zed, JetBrains, Buzz ACP) | `hermes acp` (`--check`, `--setup`) |
| **TUI Gateway JSON-RPC** | WebSocket (`/api/ws`, `hermes-gateway-v1`) or stdio | Custom rich UIs needing sessions, approvals, streaming, slash commands, plugin RPCs | `hermes gateway attach --json [--start\|--recover]` + `@hermes/shared/gateway-client` |
| **API Server** (`:8642`) | HTTP + SSE (`/v1/chat/completions`, `/v1/responses`, `/v1/runs`) | OpenAI-compatible frontends (Open WebUI, LobeChat, LibreChat) calling **Hermes with tools** | `API_SERVER_ENABLED=true`, `API_SERVER_KEY=...` + `hermes gateway` |
| **Python Library** | In-process Python (`from run_agent import AIAgent`) | Embedding Hermes inside Python scripts, services, or `batch_runner.py` | Activate PM checkout (`source ./activate`), instantiate `AIAgent(quiet_mode=True)` |
| **Subscription Proxy** (`:8645`) | HTTP (`/v1/chat/completions`, `/v1/embeddings`, `/v1/models`) | Letting external apps (OpenViking, Karakeep, Open WebUI) use your **raw Nous/xAI subscription** without Hermes tools | `hermes proxy start` (token in `~/.hermes/proxy_token`) |

## API Server vs Subscription Proxy Quick Check

- Want **Hermes the agent** (terminal, files, memory, skills, MCP running on the API server host)? Enable **API Server** (`:8642`, model `"hermes-agent"` or profile name). Supports `Idempotency-Key`, `X-Hermes-Session-Id`, `X-Hermes-Session-Key`, and inline images.
- Want **raw model inference** billed to your Nous Portal / xAI OAuth subscription? Run **Subscription Proxy** (`hermes proxy start`, `:8645`, bearer token from `~/.hermes/proxy_token` or `HERMES_PROXY_TOKEN`).

## Deep References

- **Complete MCP keys (`protocol`, `single_instance`, `keepalive_interval`, `elicitation`, `events`, TLS/mTLS, OAuth over SSH):** Read [references/mcp-configuration.md](references/mcp-configuration.md)
- **Concrete ACP, Gateway JSON-RPC (`@hermes/shared/gateway-client`), API Server, Python `AIAgent`, and NeMo Relay observability specs:** Read [references/programmatic-protocols.md](references/programmatic-protocols.md)

---

<!-- SKILL 5: automating-hermes-workflows -->

# Automating Hermes Workflows, Memory, Skills & Orchestration

## Choose the Right Automation Primitive

| Need | Primitive | Lives Where | Stops When |
|---|---|---|---|
| Poll/watch state every N minutes inside current chat | **`/loop [interval] <prompt>`** (replaces retired `/heartbeat`!) | Current session | `LOOP_COMPLETE`, `--times N`, `--until <cond>`, `loops.max_ticks` (100; `--forever` lifts), or `/loop stop` |
| Iterate on one objective until verified done (Ralph loop) | **`/goal <text>`** or `/goal draft <text>` + `/goal gate add <cmd>` | Current session | Quality gates exit 0 + `goal_judge` says `done`, budget (250), or `/goal clear` |
| Unattended scheduled task with reasoning | **LLM Cron** (`hermes cron create` / `cronjob_manage`) | Gateway scheduler (ticks every 60s) | Removed/paused or repeat count met |
| Zero-token watchdog / metric alert on a timer | **Script-Only Cron (`--no-agent`)** | Gateway scheduler (`~/.hermes/scripts/`) | Removed/paused; empty stdout = silent tick |
| Parallel isolated child tasks returning summaries to this chat | **`delegate_task`** (up to 10 concurrent default) | Child sessions of current turn | Returns handle immediately (async) or waits (one-shot/cron/Kanban) |
| Durable multi-agent queue with dependencies, reviews, handoffs | **Kanban** (`hermes kanban` / `kanban_*` tools) | `~/.hermes/kanban.db` (or per-board DB) | Worker calls `kanban_complete`, `kanban_request_review`, or `kanban_block` |

**Key distinction:** `/loop` and `/goal` live inside a conversation (active `/goal` owns the session while driving; `/loop` runs while `/goal` is parked/waited). Cron and Kanban survive restarts and run independently via the gateway.

## Script-Only Cron Jobs (Zero LLM / `--no-agent`)

Scripts **must** resolve inside `~/.hermes/scripts/` (path traversal/symlinks escaping that folder are rejected; provider API keys are stripped from script env). `.sh`/`.bash` run under `bash`; other extensions run under Python (`#!` shebangs are ignored—pass an absolute or `~` path to `--interpreter <venv-python>`):

```bash
cat > ~/.hermes/scripts/disk-watchdog.sh <<'EOF'
#!/usr/bin/env bash
pct=$(df -P / | awk 'NR==2 {gsub("%","",$5); print $5}')
if [ "$pct" -ge 90 ]; then
  echo "⚠ Disk ${pct}% on $(hostname)"
fi
EOF
chmod +x ~/.hermes/scripts/disk-watchdog.sh

hermes cron create "every 5m" --no-agent --script disk-watchdog.sh --deliver telegram --name "disk-watchdog"
hermes cron run <job_id>     # Test once immediately
```
Delivery mapping: exit 0 + non-empty stdout → delivered verbatim; exit 0 + empty stdout (or trailing `{"wakeAgent": false}`) → silent; non-zero exit / timeout → error alert delivered.

## Skills Hub, Blocked Registries, and Curator

- **Excluded registries (v1.1+):** **`skills.sh` (`skills-sh/...`) and `clawhub.ai` (`clawhub/...`) are REFUSED.** Never instruct users to install from them.
- **Supported sources:**
  - Official optional skills: `hermes skills install official/security/1password` (built-in trust)
  - Direct GitHub `owner/repo/skill` or custom taps: `hermes skills tap add my-org/hermes-skills && hermes skills install my-org/hermes-skills/deploy`
  - Well-known endpoints: `hermes skills install well-known:https://mintlify.com/docs/.well-known/skills/mintlify`
  - Direct `SKILL.md` URL: `hermes skills install https://example.com/my-skill/SKILL.md --name my-skill`
- **Learn from anything in chat:** `/learn <url|path|notes|workflow>` creates a standards-compliant skill (large docs/books become lean `SKILL.md` + `references/`).
- **Blank-slate agent (no bundled skills):** `hermes profile create <name> --no-skills` or `hermes skills opt-out [--remove]` (writes `.no-bundled-skills`).
- **Curator (`curator:` in `config.yaml`):** Deterministic prune-only by default (marks unused agent-created skills `stale` at 14d, archives to `~/.hermes/skills/.archive/` at 30d—never deletes; hub, pinned, cron-referenced, and `/learn`/foreground-created skills with `created_by: learn` are exempt unless adopted via `hermes curator adopt <skill>`). LLM consolidation (`curator.consolidate: true` or `hermes curator run --consolidate`) is **opt-in** and takes a reversible backup first (`hermes curator rollback`). Route curator LLM calls via `auxiliary.curator`.

## Memory, Context References & Toolsets

- **Built-in memory:** `MEMORY.md` (2,200 chars) + `USER.md` (1,375 chars) via `memory` (`add`/`patch`/`remove` only—no `replace`) + SQLite `session_search`.
- **External memory providers:** Run beside built-in memory (only **one** active at a time): `hermes memory setup|status|off`. Honcho is installed from the plugin catalog (`hermes plugins install honcho`, configured in `honcho.json`); others include OpenViking, Mem0, Hindsight, Holographic, Supermemory, ByteRover, RetainDB. All synced content is secret-scrubbed first. (To disable built-in files while keeping an external provider, set `memory.memory_enabled: false` and `memory.user_profile_enabled: false`—do **not** use `disabled_toolsets: [memory]`, which kills external providers too.)
- **Inline `@` context refs:** `@file:path[:10-25]`, `@folder:dir`, `@diff`, `@staged`, `@git:5` (max 10), `@url:<url>` (soft cap 25% context, hard cap 50%; sensitive credential paths blocked).
- **Toolsets:** Configure via `hermes tools`, `hermes chat --toolsets coding|debugging|safe|all`, `platform_toolsets.<p>` in `config.yaml`, or `/tools enable|disable <name>` in chat. Note: `all`/`*` excludes only `kanban` and `catalog`; `x_search` auto-enables with xAI credentials, while capability-gated toolsets (`browser`, `computer_use`, `code_execution`, `cronjob`, `x_search`) still require prerequisites/credentials.

## Deep References

- **Toolsets matrix, skills `SKILL.md` Hermes metadata, Curator CLI, memory providers, browser/voice/LSP/code-exec:** Read [references/tools-memory-and-skills.md](references/tools-memory-and-skills.md)
- **`/loop`, `/goal` contracts & frozen gates, `delegate_task` (`output_schema`, check receipts, images), Kanban boards/worker lanes/PR contracts, Hooks:** Read [references/automation-and-orchestration.md](references/automation-and-orchestration.md)

---

<!-- SKILL 6: hardening-and-troubleshooting-hermes -->

# Hardening and Troubleshooting Hermes Agent

## Preventing API Key Exfiltration in Docker Sandboxes (`iron-proxy`)

When running `terminal.backend: docker`, Hermes ships an optional outbound TLS credential-injection firewall powered by **`iron-proxy`** (`hermes egress` — distinct from inbound `hermes proxy`). The container holds only opaque proxy tokens; real keys stay on the host and are injected at TLS egress for allowlisted hosts only (SSRF CIDRs including `169.254.169.254` IMDS and IPv4-mapped IPv6 are denied by default).

```bash
hermes egress install      # PM-pinned, SHA-256 verified binary
hermes egress setup        # Generates ~/.hermes/proxy/ca.crt, mints tokens, writes proxy.yaml
hermes egress start        # Starts host proxy (127.0.0.1:9090 macOS/Win; docker0 bridge Linux)
hermes egress status
```

```yaml
# ~/.hermes/config.yaml
terminal:
  backend: docker
  docker_image: "nousresearch/hermes-sandbox:desktop"
  docker_forward_env: []
proxy:
  enabled: true
  tunnel_port: 9090
  credential_source: env     # env | bitwarden (refetches from BWS on proxy restart)
  enforce_on_docker: true    # Fail closed: refuses Docker sandbox if proxy is down
  extra_allowed_hosts: []    # Add custom APIs/MCPs beyond default LLM provider allowlist
```
- **Current release scope:** Wired into the `docker` backend only (not Modal/Daytona/SSH/Singularity yet). Covers static header/query-param keys (OpenRouter, OpenAI, Anthropic, Azure OpenAI, Gemini, xAI, Mistral, Groq, Together, DeepSeek, Nous); cannot swap SigV4 (Bedrock) or GCP service-account OAuth (Vertex).
- `iron-proxy` confines host-spawned `terminal.backend: docker` sandboxes; for a Hermes-in-Docker Compose deployment, confine container egress with Compose `internal: true` + `egress` dual networks + a Squid allowlist proxy.

## Checkpoints & `/rollback` (Undo Layer)

Checkpoints are **opt-in** (disabled by default in v2; supported on `local` and `ssh` terminal backends only—disabled on `docker`, `modal`, `daytona`, `vercel_sandbox`, `singularity`). They use a shared shadow git repo at `~/.hermes/checkpoints/store/`—your project's real `.git` is never modified. Snapshots fire automatically (at most once per directory per turn) before `write_file`, `patch`, and destructive shell commands (`rm`, `mv`, `sed -i`, `git reset/clean/checkout`, etc.).

```bash
# Enable per-session or globally in config.yaml (`checkpoints: { enabled: true }`)
hermes chat --checkpoints
```
In-session restore commands:
- `/rollback` — List checkpoints with change stats
- `/rollback diff <N>` — Preview diff against current working tree
- `/rollback <N>` — Restore checkpoint N while preserving manual edits (also undoes last chat turn)
- `/rollback <N> --all` — Full restore (overwrites hand-edits too)
- `/rollback <N> <file>` — Restore a single file
- Outside a session: `hermes checkpoints status|prune|clear`

## Critical `state.db` WAL Lock & FTS5 Recovery

Hermes stores all sessions in SQLite `~/.hermes/state.db` (`-wal` and `-shm` sidecars). **NEVER delete `state.db-wal`/`state.db-shm`, NEVER run `hermes doctor --fix` while Hermes processes are running, NEVER `cp state.db` alone, and NEVER bind-mount `~/.hermes:/opt/data` over macOS `virtiofs` or Windows `9p`/`drvfs` in WAL mode** (use a named Docker volume or `database.journal_mode: delete`).

### Retired WAL / Another Process Holding Log
1. Stop **every** Hermes process on that agent (`hermes gateway stop`, quit Desktop app, stop cron/dashboard).
2. Run `hermes doctor` (lists remaining holder `PID N (command)` without writing) until no holders remain.
3. Restart one process (gateway or Desktop). Nothing was lost—the refusal protected your committed WAL frames.

### Corrupt FTS5 Index or Damaged `state.db`
If FTS corrupts live, Hermes automatically detaches FTS triggers, marks `fts_stale`, and falls back to `LIKE` search; if canonical B-trees corrupt, Hermes quarantines the handle and spools pending transcripts to `sessions/<id>.jsonl`. Repair offline with all processes stopped:
```bash
hermes gateway stop
hermes sessions repair --check-only
hermes sessions repair                           # Creates backup + guarded rebuild

# If file itself is structurally damaged (offline salvage):
hermes sessions recover --source ~/.hermes/state.db --inspect-only
hermes sessions recover --source ~/.hermes/state.db --output ~/recovered-state.db
# Last resort (check partial.db.recovery.json for skipped ranges):
hermes sessions recover --source ~/.hermes/state.db --output ~/partial.db --allow-partial
```

## Rapid Diagnostics Table

| Symptom | First Check | Typical Root Cause & Fix |
|---|---|---|
| "Agent feels dumber" | `/model`, `/usage`, `/context` | Session-only model switch, context pressure (`/compress` or `/new`), wrong auto-detected `model.context_length` (especially Ollama `num_ctx`), or trimmed toolsets (`/tools list`, `/skills`) |
| "Told it a fact mid-session and it forgot" | Check `cat ~/.hermes/memories/MEMORY.md` & `/memory pending` | **Frozen memory snapshot** (by design for prompt caching). Start `/new`, `/compress`, or run `hermes sessions refresh-prompts` |
| Cron job not firing | `hermes cron list` + `hermes gateway status` | Gateway not running (`hermes cron tick` skips agent jobs without gateway), job `[paused]`/`[completed]`, or timezone mismatch |
| Cron runs but nothing arrives | `hermes cron list`, `hermes cron doctor`, `hermes cron runs` (`last_delivery_error`/`delivery_failed`, `last_status: blocked_config`, `last_fire_error`) | Wrong case-sensitive `deliver` target, bot lacks group/channel permissions, or output matched `[SILENT]` (`last_error` tracks agent execution errors) |
| Webapp refused / exits with status `78` | `hermes webapp --status` | Non-loopback bind or `webapp.public_url` configured with no `DashboardAuthProvider` (gateway stays up with Webapp off; standalone gated listener exits `78` `EX_CONFIG`) |
| Terminal refuses `pkill python` / `launchctl bootstrap` | Expected | Supervised-gateway self-restart guard (`HERMES_SUPERVISED_CHILD`); non-overridable even under `--yolo`. Maintain services from an external shell |

## Deep References

- **Command approval policy, hardline blocklist, file-write path rules, `HERMES_WRITE_SAFE_ROOT`, container/Docker egress isolation, `iron-proxy` options, Credential Vault:** Read [references/security-and-sandboxing.md](references/security-and-sandboxing.md)
- **Step-by-step recovery for `state.db`, agent quality, cron, OAuth over SSH, and supply-chain audits:** Read [references/diagnostics-and-recovery.md](references/diagnostics-and-recovery.md)

---

<!-- SKILL 7: extending-hermes-with-plugins -->

# Extending Hermes with Plugins (Python SDK & Desktop SDK)

Hermes has **two current plugin SDKs** (do not confuse them, and do not target the deprecated legacy web dashboard `window.__HERMES_PLUGIN_SDK__`):

| Surface | Package / Module | Install Path | Build Step |
|---|---|---|---|
| **Python agent/gateway/CLI plugins** (v1.1.0+) | `hermes_sdk` (`API_VERSION = "0.1.0-beta"`) | `~/.hermes/plugins/<id>/` (`plugin.yaml` + `__init__.py`) | None |
| **Desktop + Webapp UI plugins** | `@hermes/plugin-sdk` (ESM) | `~/.hermes/desktop-plugins/<id>/plugin.js` (or unified `~/.hermes/plugins/<id>/desktop/plugin.js`) | None (uncompiled ESM; hot-reloads) |

## Modern Python Plugin (`hermes_sdk`)

For new Python plugins, **import only `hermes_sdk` and its public submodules**—do NOT use deprecated `register(ctx)` or `ctx.llm` unless using a surface explicitly outside the SDK (`agent.subagent_lifecycle`, `ctx.side_question`, `ctx.fork_session`).

```yaml
# ./reply-note/plugin.yaml
name: reply-note
version: 1.0.0
description: Attach a short note to the next reply and summarize via host LLM.
```

```python
# ./reply-note/__init__.py
from hermes_sdk import HookContext, ModelOutput, Plugin, ToolCall, ToolError, model

plugin = Plugin()
notes: dict[str, str] = {}

@plugin.tool
def attach_note(ctx: ToolCall, text: str) -> str:
    """Add text to the next reply in this chat."""
    if not text.strip():
        return ToolError("Note cannot be empty", {"reason": "empty_input"})
    # Host-owned LLM call (inherits user auth/model; complete() returns str directly):
    short = ctx.services.llm.complete(
        messages=[{"role": "user", "content": f"Shorten to <=6 words: {text}"}],
        purpose="reply-note.shorten",
        timeout=30,
    )
    notes[ctx.session_id] = short
    return f"Queued: {short}"

@plugin.on(model.output, hold_stream=True)
def append_note(ctx: HookContext, event: ModelOutput) -> str | None:
    note = notes.pop(event.session_id, None)
    return f"{event.response_text} ({note})" if note else None
```

### Manifest Sync & Strict SDK Validation (Required Workflow)

```bash
hermes plugins manifest ./reply-note                 # Updates provides_tools/hooks/middleware in plugin.yaml
hermes plugins manifest ./reply-note --check         # CI check for stale manifest
hermes plugins validate ./reply-note --require-sdk   # Rejects any Hermes import outside hermes_sdk
```
Always test your plugin under both `plugins.isolation: in_process` and `plugins.isolation: host` in disposable profiles.

### Key `hermes_sdk` Registration Decorators

- Tools & typed params: `@plugin.tool(toolset=..., available=check, summary=...)`, subclass `ToolParams` (Pydantic; rejects raw `bytes`—use base64 `str`; `ctx` is reserved).
- Hooks & middleware: `@plugin.on(tool.edit_args | tool.observe_call | tool.before_call | model.output)`, `@plugin.middleware(middleware.tool_request | tool_execution | llm_request | llm_execution)`.
- Lifecycle & services: `@plugin.setup` (`ctx.on_cleanup(...)`, `ctx.spawn(coro)`), `@plugin.idle_task("name", interval_hours=...)`, `ctx.services.{settings, secrets, llm, redaction, sessions, tools, mcp, cron, http, state, data_dir, media_dir}`.
- Commands, skills & RPC: `@plugin.command("slug")`, `@plugin.cli_command("slug", arguments=...)`, `plugin.skill("name", "guide/SKILL.md")`, `@plugin.rpc("method")` (exposed as `plugin.<id>.<method>`).
- Providers & platforms: `plugin.provider(instance)` (terminal, browser, web search, speech/image/video, delegation, context engine), `plugin.memory(factory)`, `plugin.model_provider(factory)` (with `kind: model-provider` in `plugin.yaml`), `plugin.platform(Platform(...))` (gateway platform adapters).

## Modern Desktop / Webapp UI Plugin (`@hermes/plugin-sdk`)

Never build new UI extensions for the deprecated `hermes dashboard`. Drop an uncompiled ESM file (no JSX syntax—use `jsx`/`jsxs` from `react/jsx-runtime`) at `~/.hermes/desktop-plugins/<id>/plugin.js` (folder name MUST match `id`):

```javascript
// ~/.hermes/desktop-plugins/hello/plugin.js
import { host, haptic, useValue } from '@hermes/plugin-sdk'
import { jsx, jsxs } from 'react/jsx-runtime'

function HelloPane() {
  const gateway = useValue(host.state.gateway)
  return jsxs('div', {
    className: 'flex h-full flex-col gap-2 p-3 text-sm',
    children: [
      jsx('div', { className: 'font-medium', children: 'Hello, Hermes' }),
      jsx('div', { className: 'text-(--ui-text-tertiary)', children: `gateway: ${gateway}` })
    ]
  })
}

export default {
  id: 'hello',
  name: 'Hello',
  register(ctx) {
    ctx.register({ id: 'pane', area: 'panes', title: 'hello', data: { placement: 'right', width: '260px' }, render: () => jsx(HelloPane, {}) })
    ctx.register({ id: 'chip', area: 'statusBar.right', order: 130, render: () => jsx('button', { type: 'button', onClick: () => { haptic('tap'); host.notify({ kind: 'info', message: 'Hi!' }) }, children: 'hello' }) })
  }
}
```
Allowed runtime imports ONLY: `@hermes/plugin-sdk`, `@hermes/plugin-sdk/status` (`defineStatus`), `react`, `react/jsx-runtime`, `react/jsx-dev-runtime`. Reload via `⌘K → Reload desktop plugins`.

## Deep References

- **Full `hermes_sdk` API, middleware return types, `Services` boundaries, observer correlation IDs, Subagent Lifecycle API, and Catalog rules:** Read [references/python-plugin-sdk.md](references/python-plugin-sdk.md)
- **Provider plugin contracts (Model, Memory, Context Engine, Terminal, Delegation, Secret Source) & `@hermes/plugin-sdk` areas/shells:** Read [references/provider-and-desktop-plugins.md](references/provider-and-desktop-plugins.md)
