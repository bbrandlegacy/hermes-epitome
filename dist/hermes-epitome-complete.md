# Hermes Epitome — Distilled Hermes Agent v1.1.2 Knowledge Pack

> Authoritative distillation of Nous Research's Hermes Agent v1.1.2 documentation (277 pages, ~1.96M tokens at `https://hermesagent.com/docs/llms-full.txt`).
> Source repository: `https://github.com/bbrandlegacy/hermes-epitome`

## Edition: Complete (All 7 Core Skills + All 15 Deep References)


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


<!-- REFERENCE: using-hermes-agent/references/cli-and-slash-commands.md -->

# CLI Commands and Slash Commands Reference

## Contents
- Global CLI Flags
- Top-Level CLI Command Families
- Interactive & Messaging Slash Commands
- Quick Commands & Custom Model Aliases

## Global CLI Flags

Syntax: `hermes [global-options] <command> [subcommand/options]`

| Flag | Effect |
|---|---|
| `-V`, `--version` | Show version and exit |
| `-p <name>`, `--profile <name>` | Target a named agent/profile for this invocation |
| `-r <id\|title\|latest>`, `--resume` | Resume a session (`latest` is workspace-scoped) |
| `-c [title]`, `--continue [title]` | Resume most recent session (or latest matching title/lineage) |
| `--in <dir>` | Change directory before starting/resuming and scope `-c`/`-r latest` there |
| `-w`, `--worktree` | Launch inside an isolated git worktree |
| `--tui` / `--cli` | Force Ink TUI (`HERMES_TUI=1`) or classic prompt_toolkit REPL |
| `--native`, `--tui-native` | Keep TUI output in native terminal scrollback (disables mouse tracking) |
| `--yolo` | Bypass dangerous-command approval prompts for this process (hardline blocklist still enforced) |
| `--ignore-user-config` | Ignore `config.yaml` defaults (still loads `.env` credentials) |
| `--ignore-rules` | Skip auto-injection of `AGENTS.md`, `SOUL.md`, `.cursorrules`, memory, and preloaded skills |
| `--pass-session-id` | Include session ID in system prompt |

## Top-Level CLI Command Families

| Family | Key Subcommands / Purpose |
|---|---|
| `hermes chat` | Interactive chat (gateway client); `-q "<prompt>"` seeds interactive TTY chat (add `--oneshot`/`-Q` to exit, or use root `hermes -z "<prompt>"`); `-t <toolsets>`; `--model`; `--provider`; `--checkpoints` |
| `hermes setup` | Full wizard; `hermes setup --portal` wires Nous Portal OAuth + models + Tool Gateway in one shot |
| `hermes model` | Interactive main + auxiliary model & reasoning effort picker |
| `hermes config` | `show`, `edit`, `set <key> <val>` (accepts JSON/YAML inline lists/maps), `unset`, `migrate` |
| `hermes auth` | Credential pool manager: `list`, `add <provider>`, `priority`, `remove`, `reset`, `refresh`, `status`, `logout` (`hermes login` removed; `hermes logout` deprecated) |
| `hermes fallback` | Manage `fallback_providers`: `add`, `list`, `remove`, `clear`, `check [--live] [--json]` |
| `hermes moa` | Configure Mixture of Agents presets (`hermes moa configure [name]`, `list`) |
| `hermes profile` | Multi-agent management: `list`, `use`, `create`, `describe`, `show`, `rename`, `delete`, `alias`, `export`, `import`, `install`, `update`, `info` |
| `hermes gateway` | `setup`, `install`, `start`, `stop`, `restart`, `status`, `list`, `run`, `ensure`, `attach --json`, `enroll`, `migrate --multiplex`, `migrate --backends` |
| `hermes webapp` | Gateway browser UI (`:9120`): `hermes webapp`, `register --public-url <url>`, `register --lan`, `--status` |
| `hermes desktop` | Build (from source checkout) and launch native Electron Desktop app |
| `hermes send` | One-shot LLM-free delivery to configured platforms (`--to <target>`, `--file`, `--subject`, `--list`, `--json`) |
| `hermes peer` | Cross-machine agent-to-agent gateway DMs (`hermes peer dm <peer>[/<agent>] "..."`) |
| `hermes secrets` | External secret sources: `onepassword` (`op`/`1password`: `setup`, `status`, `token`, `set`, `remove`, `sync`, `disable`) and `bitwarden` (`bw`: `setup`, `status`, `token`, `sync`, `install`, `disable`); YAML-only `secrets.command` helper |
| `hermes migrate` / `import-agent` | Import Claude Code, Codex, Cursor, OpenClaw, Grok Bot, OpenBot (`agent-importers` plugin); `migrate xai` rewrites retired models |
| `hermes skills` | `browse`, `search`, `inspect`, `install`, `uninstall`, `list`, `check`, `update`, `tap add/list/remove`, `diff`, `reset`, `opt-out`, `opt-in`, `repair-official` |
| `hermes bundles` | Group multiple skills under one `/<name>` slash command |
| `hermes curator` | Background skill maintenance: `status`, `usage`, `run [--dry-run\|--consolidate]`, `backup`, `rollback`, `pin/unpin`, `lock/unlock`, `restore`, `list-archived`, `ledger`, `prune`, `purge` |
| `hermes plugins` | `list`, `install`, `enable`, `disable`, `remove`, `update`, `manifest [--check]`, `validate [--require-sdk]` |
| `hermes tools` | Interactive curses UI or `hermes tools enable/disable <toolset> --platform <p>` |
| `hermes mcp` | Manage external MCP server configs |
| `hermes acp` | Serve Agent Client Protocol over stdio (`--check`, `--setup`) |
| `hermes proxy` | Local OpenAI-compatible subscription proxy (`:8645`): `start`, `status`, `providers` |
| `hermes egress` | Outbound `iron-proxy` credential firewall for Docker sandboxes (`install`, `setup`, `start`, `restart`, `status`) |
| `hermes cron` | `list`, `create`, `edit`, `pause`, `resume`, `remove`, `run <id>`, `tick` |
| `hermes kanban` | Multi-agent SQLite board (`create`, `show`, `list`, `specify`, `unlink`, `gc`) |
| `hermes sessions` | `list`, `refresh-prompts`, `optimize`, `optimize-storage`, `prune`, `repair [--check-only]`, `recover --source <db> [--inspect-only\|--output <path> [--allow-partial]]` |
| `hermes checkpoints` | Shadow git store manager: `status`, `list`, `prune`, `clear`, `clear-legacy` |
| `hermes vault` | Browser credential vault: `list`, `add`, `rm`, `sources`, `key [migrate --to keychain\|file]` |
| `hermes memory` | External memory provider: `setup`, `status`, `off` (plugin subcommands like `hermes honcho` auto-register) |
| `hermes journey` | Timeline of learned skills + memory entries (`list`, `edit`; aliases `learning`, `memory-graph`) |
| `hermes lsp` | Language server semantic diagnostics for `write_file`/`patch` |
| `hermes hooks` / `webhook` | `hermes hooks list\|test\|revoke\|doctor` (approve hooks on foreground start or via `--accept-hooks` / `HERMES_ACCEPT_HOOKS=1` / `hooks_auto_accept: true`); manage dynamic webhook subscriptions |
| `hermes pairing` | Approve/revoke messaging DM pairing codes (`hermes pairing approve <platform> <code>`) |
| `hermes doctor` / `logs` / `dump` / `security audit` | Diagnostics, log tailing, support dump, OSV.dev supply-chain audit |
| `hermes backup` / `import` / `cloud` | Home zip backup/restore; copy agents to Hermes Cloud (`--replace`) |
| `hermes update` / `uninstall` / `pm` | Transactional updater (git/ZIP/bundle), uninstaller, package manager (`hermes pm install chromium\|cua-driver`, `hermes pm repair`) |

## Interactive & Messaging Slash Commands

**Gateway-owned CLI & Slack thread notes:**
- `hermes chat` and bare `hermes` attach as clients of the background gateway: startup flags (`--model`, `--toolsets`, `--checkpoints`, `--yolo`, `--ignore-rules`) freeze at session creation (`--resume` cannot change them), Ctrl+C/disconnect detaches while accepted work keeps running (`/exit`, `/quit`, `/new`, or Ctrl+D stops background subagents), gateway CLI refuses `--image`, `-w`/`--worktree`, `--no-restore-cwd`, `--run-budget`, `-v`/`--verbose`, `--compact` (exit `2`), and limits slash commands to a 10-command subset (`/stop`, `/approve`, `/answer`, `/discard`, `/branch`, `/model`, `/compress`, `/yolo`, `/help`, `/quit`—use `hermes --tui` for the full slash registry).
- Slack blocks `/` commands inside threads. Use `!` prefix (`!stop`, `!new`, `!status`, or `@Hermes !stop`) inside Slack threads. Prefix matching works in CLI (`/h` → `/help`, `/mod` → `/model`).

| Command | Effect |
|---|---|
| `/new [title] [now\|-y]` (alias `/reset`) | Start fresh session (`now`/`-y` skips confirmation modal) |
| `/resume [name\|id\|number]` | List or switch stored sessions (TUI adds `/resume new`; messaging adds `all`, `full`, `search <q>`) |
| `/branch` (alias `/fork`) | Branch conversation into a new session |
| `/model [provider:model\|alias] [--global\|--once\|reset]` | Switch model (session-only default; `--global` saves; `--once` single turn; `--runtime [auto\|codex_app_server\|on\|off]`) |
| `/moa <prompt>` | One-shot run through default Mixture of Agents preset, then restore previous model |
| `/reasoning [level\|show\|hide\|full\|clamp] [--global]` | Set reasoning effort (`none`..`max`/`ultra`/`persistent`) or display mode |
| `/fast [normal\|fast\|auto\|cold\|ultrafast\|status] [--global]` | Control Priority / Fast / Ultrafast tiers |
| `/loop [interval] <prompt> [--times N] [--forever] [--later] [--until <cond>]` | In-session recurring loop (replaces retired `/heartbeat` and `/proactive`); `status\|pause\|resume\|stop` |
| `/goal <text\|draft <text>>` | Ralph-style persistent objective with judge loop (`show`, `status`, `pause`, `resume`, `clear`, `add`, `wait <pid>`, `gate add [--freeze <path>] <cmd>`) |
| `/plan [request]` | Write implementation plan under `.hermes/plans/` without executing |
| `/learn <source\|notes>` | Distill a URL, local repo, book, or conversation workflow into a new `SKILL.md` |
| `/<skill-name> [args]` | Load up to 5 stacked skills (`/github /tdd fix #123`) |
| `/skills ...` | Search, browse, inspect, install, audit skills |
| `/reload skills` / `/reload mcp` | Rescan skills dir or rebuild MCP tools (invalidates prompt cache) |
| `/tools list\|enable\|disable <name>` | Inspect or toggle tools/toolsets mid-session |
| `/memory pending\|approve <id>\|reject <id>\|approval on\|off` | Manage `memory.write_approval` staged writes |
| `/personality [name\|none]` | Temporary session persona overlay |
| `/compress [here [N]\|focus <topic>\|--preview]` | Summarize older context (archives turns non-destructively) |
| `/usage` / `/context [all]` / `/status` | Token usage + live account limits; prompt/skill/toolset byte breakdown; session recap |
| `/rollback [N [--all]\|diff N\|N <file>]` | Inspect or restore shadow-git filesystem checkpoints |
| `/diff [staged\|all\|session] [--stat]` | Show git changes (`session` = cumulative changes Hermes made) |
| `/undo` / `/retry` / `/stop` / `/discard` | Remove last exchange; retry last prompt; kill running turn + subagents + session background procs; drop lost turn |
| `/approvals [smart\|manual\|off\|preapproved]` / `/yolo` | Switch approval mode (`preapproved` refuses unapproved prompts in one chat without editing config); toggle session YOLO |
| `/pause [reason\|off]` | Global emergency stop (also usable remotely via chat) |
| `/save <json\|md\|html> [file] [redact]` | Export session (`redact` scrubs secrets) |
| `/voice [on\|off\|tts\|join\|channel\|leave\|status]` | Control voice replies and Discord voice channels |
| `/sethome` / `/topic` / `/whoami` / `/billing` / `/login` | Set delivery home channel; Telegram DM multi-session topics; access level; Nous balance; Nous login (CLI or paired messaging DMs) |

## Quick Commands & Custom Model Aliases

```yaml
# ~/.hermes/config.yaml
quick_commands:
  deploy: { type: exec, command: scripts/deploy.sh }
  inbox:  { type: alias, target: /gmail unread }

model_aliases:
  fav:    { model: claude-sonnet-4.6, provider: anthropic }
  local:  { model: qwen3-coder:30b, provider: custom, base_url: "http://localhost:11434/v1" }
  theta:  { model: theta-1, provider: custom, base_url: "https://theta.example.com/v1", key_env: THETA_API_KEY }
```
Short shell form (no custom `base_url`): `hermes config set model.aliases.fav anthropic/claude-opus-4.6`. User aliases shadow built-ins (`sonnet`, `opus`, `kimi`).


<!-- REFERENCE: using-hermes-agent/references/files-and-architecture.md -->

# Files, Architecture, and Official Sources

## Contents
- Directory Layout (`HERMES_HOME` and Profiles)
- Context & Memory File Semantics
- Prompt Assembly & Prefix Cache Stability
- Official Domains & Phishing Verification

## Directory Layout (`HERMES_HOME` and Profiles)

Default user home: `~/.hermes/` (POSIX), `%LOCALAPPDATA%\hermes\` (Windows native), `/opt/data/` (Docker). Override via `HERMES_HOME`.

```text
~/.hermes/
├── config.yaml              # Non-secret config (or remote plane if HERMES_CONFIG_BACKEND=remote)
├── .env                     # Plaintext secrets & secret-manager bootstrap tokens (mode 0600)
├── auth.json                # OAuth refresh tokens (Nous Portal, Anthropic, Codex, xAI, MiniMax)
├── SOUL.md                  # Global agent identity (slot #1 of system prompt; never read from CWD)
├── state.db                 # SQLite WAL session store (+ state.db-wal, state.db-shm)
├── kanban.db                # Default multi-agent Kanban board SQLite DB
├── memories/
│   ├── MEMORY.md            # Agent curated notes (default cap: 2,200 chars / ~800 tokens)
│   └── USER.md              # User profile & preferences (default cap: 1,375 chars / ~500 tokens)
├── skills/                  # Bundled, hub-installed, and agent-created SKILL.md folders
│   ├── .archive/            # Curator-archived unused skills (recoverable via `hermes curator restore`)
│   └── .curator_backups/    # Pre-consolidation tar.gz snapshots
├── plugins/                 # Per-agent Python plugins (and unified desktop/plugin.js)
├── desktop-plugins/         # App-level Desktop SDK ESM plugins (`<id>/plugin.js`)
├── scripts/                 # Allowed root for script-only (`--no-agent`) cron scripts
├── checkpoints/store/       # Shared shadow git store powering `/rollback` (never touches repo `.git`)
├── vault/                   # Encrypted browser credential vault (`vault.json.enc` + `vault.key` or keychain)
├── proxy/                   # `iron-proxy` egress firewall config (`ca.crt`, `proxy.yaml`, `mappings.json`)
├── cron/                    # Durable scheduled jobs (`jobs.json`, `output/`)
├── state-snapshots/         # Pre-update and backup SQLite snapshots
└── profiles/<name>/         # Named agents (same isolated tree per agent)
```

**Critical concurrency invariant:** Never point two independent agent processes at the same `HERMES_HOME`. Both auto-write memory and load each other's writes into their system prompts. Give each assistant its own profile (`hermes profile create <name>`); share knowledge across agents only via an external memory provider (`hermes memory setup`).

## Context & Memory File Semantics

### Project Context Priority (First Match Wins)
Only **one** project context type loads per session:
1. `.hermes.md` / `HERMES.md` (walks up to git root)
2. `AGENTS.override.md` (personal gitignored override; replaces sibling `AGENTS.md`)
3. `AGENTS.md` (git root → CWD merged chain, deeper files last)
4. `CLAUDE.md` (CWD at startup; progressive subdirs via `SubdirectoryHintTracker`)
5. `.cursorrules` and `.cursor/rules/*.mdc` (CWD only)

- **Outside a git repo**, only CWD is inspected—parent directories like `$HOME` or `/tmp` never leak in.
- **Progressive subdirectory discovery** (`SubdirectoryHintTracker`): when tools access files in subdirectories, Hermes walks up to 5 ancestors and appends newly discovered `AGENTS.md`/`CLAUDE.md`/`.cursorrules` (not `.hermes.md` or `AGENTS.override.md`) to the tool result (capped at 32,000 chars per hint) without mutating the startup system prompt.
- All context files and `SOUL.md` pass through a prompt-injection scanner and symlink boundary checks (targets outside git root/CWD or on the credential deny-list are skipped).

### `SOUL.md` vs `USER.md` vs `MEMORY.md`
- **`SOUL.md`** is edited by you and defines voice, posture, and stylistic guardrails. It never feeds `USER.md`.
- **`USER.md`** and **`MEMORY.md`** are maintained by the agent via the `memory` tool. If a write would exceed `memory.memory_char_limit` (2,200) or `memory.user_char_limit` (1,375), the tool returns an overflow error without dropping entries so the agent consolidates and retries.
- Gate writes with `hermes config set memory.write_approval true` and manage staged writes via `/memory pending`, `/memory approve <id>`, `/memory reject <id>`.

## Prompt Assembly & Prefix Cache Stability

Hermes keeps the startup system prompt byte-identical across turns to preserve ~75–90% prompt-cache discounts:
- `SOUL.md`, startup context files, skills index, and `MEMORY.md`/`USER.md` snapshots are frozen at session start.
- Rebuilds occur only on `/new`, `/compress` (auto or manual), or `hermes sessions refresh-prompts` (for continuing gateway chats).
- Mid-session `/model` switches (`/model --once` invalidates cache **twice**—switch out and switch back), automatic provider fallbacks, `/reload mcp`, and moving between Desktop HUD and main window change the cache key or tool array and cause a one-time full-context re-read (`model.switch_context_confirm_tokens: 100000` guards accidental switches on large sessions).

## Official Domains & Phishing Verification

Only these origins belong to Nous Research / Hermes Agent:

| Origin | Role |
|---|---|
| `https://hermesagent.com` | Canonical docs, Desktop downloads, `install.sh` / `install.ps1` (moved from `hermes-agent.nousresearch.com` in Dec 2026) |
| `https://hermes-agent.nousresearch.com` | Legacy domain (redirects to `hermesagent.com`; still serves installers) |
| `https://hermes-assets.nousresearch.com` | Signed release artifacts, Desktop updates, Termux APT repo |
| `https://portal.nousresearch.com` | Nous Portal sign-in, subscriptions, billing, Hermes Cloud |
| `inference-api.nousresearch.com` | Nous inference API endpoint |
| `https://github.com/NousResearch/hermes-agent` | Official source, releases, Nix flake (plus `hermes-official-plugins`, `hermes-labs-plugins`, `hermes-example-plugins`) |
| `nousresearch/hermes-agent` (Docker Hub) | Official container images (tags with `-pr<N>-` are PR previews, not releases) |

Domains ending in `.org`, `.ai`, `.icu`, or hyphenated lookalikes are **not official**. There is no Hermes Agent or Nous Research cryptocurrency token.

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


<!-- REFERENCE: installing-and-configuring-hermes/references/config-and-secrets.md -->

# Configuration, Secret Sources, Managed Scope, Remote Config, and Importers

## Contents
- External Secret Sources (`secrets:` YAML)
- Managed Scope (`/etc/hermes`)
- Remote Config (`HERMES_CONFIG_BACKEND=remote`)
- Agent Distributions & Backup/Transfer
- Agent Importer Mapping (`hermes import-agent`)

## External Secret Sources (`secrets:` YAML)

Sources run at process startup after `~/.hermes/.env` loads. Multiple sources can run together (mapped sources beat bulk sources on contested vars; startup never blocks—failures emit a one-line stderr warning with a `→` remediation command).

### 1Password (`op://`)
```yaml
secrets:
  onepassword:
    enabled: true
    env:
      OPENAI_API_KEY: "op://Private/OpenAI/api key"
      ANTHROPIC_API_KEY: "op://Private/Anthropic/credential"
    account: ""                                   # Optional `op read --account` shorthand
    service_account_token_env: OP_SERVICE_ACCOUNT_TOKEN
    binary_path: ""                               # Pin absolute path to `op` instead of PATH
    cache_ttl_seconds: 300                        # 0 disables both memory & disk (<home>/op_cache.json)
    override_existing: true                       # Overwrites .env so rotations take effect
```
- Store `OP_SERVICE_ACCOUNT_TOKEN` in `~/.hermes/.env` (never `config.yaml`). Rotate via `hermes secrets onepassword token`.
- In containers where `~/.config` is read-only, set `OP_CONFIG_DIR`.

### Bitwarden Secrets Manager (`bws`)
```yaml
secrets:
  bitwarden:
    enabled: true
    access_token_env: BWS_ACCESS_TOKEN            # Bootstrap token stored in ~/.hermes/.env
    project_id: "<uuid>"                          # Bitwarden SM project UUID (secret names = env var names)
    server_url: ""                                # Empty = US cloud; https://vault.bitwarden.eu for EU; HTTPS required
    cache_ttl_seconds: 300
    encrypted_cache:
      enabled: false                              # AES-GCM cache at ~/.hermes/bws_cache.enc.json
      max_stale_seconds: 0                        # Stale fallback on network/5xx errors only (never auth errors)
    override_existing: true
    auto_install: true                            # Lazy-installs PM-pinned, SHA-256 verified `bws`
```

### Command Helper (POSIX-only)
```yaml
secrets:
  command:
    enabled: true
    command: "cat /run/user/1000/hermes-secrets.env"  # Prints dotenv KEY=VALUE lines on stdout
    helper_timeout_seconds: 3                          # Must be non-interactive
    override_existing: false                           # Off by default
```
- Stdout capped at 1 MiB; stderr is always discarded so vault errors cannot leak secrets.

## Managed Scope (`/etc/hermes`)

Administrator-pinned, leaf-merged config and env layers that non-root users cannot override.

- Default path: `/etc/hermes/config.yaml` and `/etc/hermes/.env` (owned by `root`, dir `0755`, files `0644`).
- Relocate via `HERMES_MANAGED_DIR` in the **service/container launch environment only** (ignored if placed in `.env`, secret sources, or `config.yaml`). On native Windows, there is no default path—set `HERMES_MANAGED_DIR` explicitly to an admin-only directory.
- Precedence (highest wins): Managed file → User `~/.hermes/*` → Built-in defaults / shell env.
- Inspect pinned keys via `hermes config` and `hermes doctor`. Do not put high-sensitivity secrets in `/etc/hermes/.env` because it is world-readable (`0644`).

## Remote Config (`HERMES_CONFIG_BACKEND=remote`)

Replaces local `config.yaml` with a layered config plane (Hermes Cloud or on-prem). Set in process env, `~/.hermes/.env`, or `/etc/hermes/.env` (never via `secrets:` sources—Hermes fails closed if a secret source supplies `HERMES_CONFIG_*`):

| Env Var | Meaning |
|---|---|
| `HERMES_CONFIG_BACKEND=remote` | Enable remote config plane (default `file`) |
| `HERMES_CONFIG_INSTANCE_ID` | Required instance ID in the plane |
| `HERMES_CONFIG_REMOTE_URL` | Plane base URL (default `https://config-config.nousresearch.com`) |
| `GATEWAY_RELAY_IDP_TOKEN_URL`, `GATEWAY_RELAY_IDP_CLIENT_ID`, `GATEWAY_RELAY_IDP_CLIENT_SECRET` (optional `GATEWAY_RELAY_IDP_SCOPE`) | On-prem OAuth2 client-credentials auth (Hermes Cloud uses `auth.json` Nous token) |

- Fails closed on startup after ~30s of retries (never falls back to local `config.yaml`); polls every 5 minutes; secrets must be written as `${VAR}` references; ignores `/etc/hermes/config.yaml` (keeps `/etc/hermes/.env`).
- File-editing commands (`hermes config edit`, `profile clone/rename/install`, `backup`, `import`) are refused in remote mode; use `hermes config set`.

## Agent Distributions & Backup/Transfer

- **Share a complete agent as a git repo:** `hermes profile install <git-url-or-dir>`, `hermes profile update <name>`, `hermes profile info <name>`. Updates personality, skills, cron, MCP, and config while preserving each user's local memories, sessions, and API keys.
- **Archive/transfer:** `hermes profile export <name>` / `import <tar.gz>`; `hermes backup` / `hermes import <zip>`; `hermes cloud` (defaults to `list`) and `hermes cloud transfer [--replace]` copy local agents to Hermes Cloud.

## Agent Importer Mapping (`hermes import-agent`)

Powered by the official `agent-importers` plugin (`hermes plugins install agent-importers`, or auto-installed by `hermes setup` / `hermes migrate <agent>`). Previews every change first; pass `--dry-run`, `--overwrite`, `--yes`, `--source <path>`, or `--sync`.

| Source Agent | Imported Into Hermes |
|---|---|
| **Claude Code** (`~/.claude`) | `CLAUDE.md` → `MEMORY.md`; `Bash(...)` allow/deny → `command_allowlist` / `approvals.deny`; `mcpServers` → `mcp_servers`; `skills/` → `skills/claude-code-imports/` (`commands/*.md` skipped with note) |
| **Codex CLI** (`~/.codex`) | Global `AGENTS.md` + `memories/*.md` → `MEMORY.md`; `[mcp_servers.*]` → `mcp_servers`; `skills/` → `skills/codex-imports/` |
| **Cursor** (`~/.cursor`) | Global `AGENTS.md` + `rules/*.md,*.mdc` (frontmatter stripped) → `MEMORY.md`; `mcp.json` → `mcp_servers`; `skills/` → `skills/cursor-imports/` |
| **OpenClaw** (`~/.openclaw`) | Full mapping (persona, memory, skills, providers, messaging, MCP); optional `--migrate-secrets`; alias `hermes claw migrate` |
| **Grok Bot** / **OpenBot** | Scheduled routines → **paused** cron jobs (`--activate-routines` or `hermes cron resume <id>`); role → `SOUL.md`; skills, memories, remote MCPs |

**Security rule:** Credentials (`~/.claude/.credentials.json`, `~/.codex/auth.json`, MCP `*_TOKEN`/`*_API_KEY`/`Authorization`) are **never imported** (only OpenClaw supports explicit `--migrate-secrets`). Carry sync registration to cloned profiles with `hermes profile create <name> --clone --sync-imports`.


<!-- REFERENCE: installing-and-configuring-hermes/references/platforms-and-deployment.md -->

# Platforms, Deployment, Desktop Multi-Connection, and Updating

## Contents
- OS Support Matrix & Distribution Paths
- Install Layouts & Package Management (PM)
- Desktop Multi-Connection & Updating

## OS Support Matrix & Distribution Paths

| Platform | Tier | Supported Installers | Notes & Constraints |
|---|---|---|---|
| **macOS (Apple Silicon `arm64`)** | Tier 1 | Desktop DMG (`Hermes Agent.app`, macOS 13+) or `install.sh` | Intel Macs (`x86_64`) and macOS <=12 have NO Desktop bundle—use `install.sh` |
| **Windows 10 / 11 (`x64`, `arm64`)** | Tier 1 | Microsoft Store / `.appinstaller` MSIX (Win 11 22H2+ only), `install.ps1`, or WSL2 | Win 10 & pre-22H2 Win 11 must use `install.ps1` or WSL2; gateway installs as login Scheduled Task |
| **Linux / WSL2 (`x64`, `arm64`)** | Tier 1 | `install.sh` (Ubuntu/Debian/glibc+systemd) | AppImages require Ubuntu 22.04/Debian 12 (`glibc 2.35+`, CUDA/ROCm `2.38+`) on x64 or Ubuntu 24.04/Debian 13 (`glibc 2.39+`) on arm64 (not on download pages yet—use `install.sh` or `scripts/build-bundle.sh`; use `install.sh` on headless/musl) |
| **Docker (`x64`, `arm64`)** | Tier 1 | `docker pull nousresearch/hermes-agent` | Data mounted at `/opt/data/`; update by replacing container image (`hermes update` unsupported) |
| **Nix / NixOS** | Tier 2 | Official flake (`github:NousResearch/hermes-agent`) + NixOS / Home Manager modules | Native or container mode; Nix owns runtime & updates |
| **Android / Termux (`aarch64`)** | Tier 2 | Signed APT repo on `hermes-assets.nousresearch.com` → `pkg install hermes-agent` | Currently broken and stable release URLs 404 (canary only); do NOT use `install.sh`; only updated on releases cut with `--with termux` |

**Unsupported (never suggest):** `pip install hermes-agent`, `uv tool install`, `brew install`, AUR, 32-bit x86 (including 32-bit macOS), Intel macOS or macOS `<=12` Desktop bundles, non-aarch64 Termux.

## Install Layouts & Package Management (PM)

The source installer bootstraps `uv` and Hermes's **PM** (Package Manager), which pins Python (3.14), Node.js, npm, pnpm, ripgrep, FFmpeg, Chromium (Chrome for Testing), and `cua-driver` via SHA-256 locks (`pm/lock.json`).
- Skip optional heavy tools at install time: `--skip-browser` / `--skip-computer-use` (remembered across updates; restore via `hermes pm install chromium` / `hermes pm install cua-driver`).
- Repair damaged environments without deleting user data: `hermes pm repair` (never delete `~/.hermes` to fix an app install).
- Custom locations: `--dir <checkout>` (POSIX) / `-InstallDir` & `-HermesHome` (Windows); `HERMES_HOME` sets data directory independently.
- Switch a packaged/Desktop install to a separate source checkout without overwriting user data: follow the `switching-to-source` workflow by **sourcing** the activation script in the cloned repo: `source ./activate` (Bash/Zsh), `source ./activate.fish` (fish), or `. .\activate.ps1` (PowerShell — dot-sourcing required).

## Desktop Multi-Connection & Updating

- **Hermes Desktop multi-connection:** One Desktop app connects simultaneously to the local runtime, LAN/VPS hosts (`hermes webapp` behind HTTPS), SSH hosts (`hermes gateway attach` over SSH tunnel), and Hermes Cloud instances via **Settings → Machines**. Connections stay open in parallel with automatic reconnect.
- **Execution on This Computer:** Allows a remote or Hermes Cloud agent to execute commands and edit files locally on the machine running Hermes Desktop.
- **Updating:**
  - Source installs: `hermes update` (tracks stable releases by default; `hermes update --set-channel main` persists tracking `main`, whereas `--channel main` is one-shot without saving). Takes automatic pre-update SQLite snapshots (`state-snapshots/`), but skips DBs >1 GiB (pass `hermes update --backup` for large DBs). Gateway `state.db` schema upgrades forbid rollback (`incompatible_saved_state`).
  - Desktop bundles: in-app updater (stable and canary are separate application identities).
  - Docker / Nix: pull new image / update flake input and rebuild.


<!-- REFERENCE: installing-and-configuring-hermes/references/providers-and-models.md -->

# Providers, Models, Fallbacks, Local LLMs, and Special Runtimes

## Contents
- Supported Provider Slugs & Auth Requirements
- Nous Portal & Tool Gateway
- Auxiliary Model Slots
- Fallback Providers & Credential Pools
- Local Models (Managed `llama.cpp`, Ollama, MLX)
- Mixture of Agents (MoA) & Codex App-Server Runtime

## Supported Provider Slugs & Auth Requirements

| Provider | `model.provider` Slug | Auth / Env Vars |
|---|---|---|
| Nous Portal (recommended) | `nous` | `hermes setup --portal` or `hermes auth add nous` (OAuth, 300+ models + Tool Gateway) |
| OpenRouter | `openrouter` | `OPENROUTER_API_KEY` (or `hermes auth add openrouter --type oauth`) |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY` or `hermes auth add anthropic --type oauth` (requires Claude Max + purchased extra/overage credits—not Pro, never base Max) |
| OpenAI Codex (ChatGPT sub) | `openai-codex` | `hermes auth add openai-codex` (`--browser` for PKCE on `:1455` instead of device code) |
| Google AI Studio / Gemini | `gemini` (aliases `google`, `google-gemini`, `google-ai-studio`) | `GOOGLE_API_KEY` or `GEMINI_API_KEY` (official `google` plugin, installed by default) |
| AWS Bedrock | `bedrock` | Standard boto3 IAM chain (`AWS_REGION` + `AWS_PROFILE` or `AWS_ACCESS_KEY_ID`) |
| Microsoft Foundry | `azure-foundry` | `AZURE_FOUNDRY_API_KEY` + `AZURE_FOUNDRY_BASE_URL` (or keyless Entra ID via `model.auth_mode: entra_id`) |
| xAI (Grok API / SuperGrok) | `xai` / `xai-oauth` | `XAI_API_KEY` or browser OAuth (`hermes model` → xAI Grok OAuth) |
| DeepSeek | `deepseek` | `DEEPSEEK_API_KEY` |
| MiniMax / MiniMax OAuth | `minimax`, `minimax-cn`, `minimax-oauth` | `MINIMAX_API_KEY`, `MINIMAX_CN_API_KEY`, or browser OAuth |
| Kimi / Moonshot | `kimi-coding`, `kimi-coding-cn` | `KIMI_API_KEY`, `KIMI_CN_API_KEY` |
| z.ai / GLM | `zai` | `GLM_API_KEY` |
| NVIDIA NIM | `nvidia` | `NVIDIA_API_KEY` (optional `NVIDIA_BASE_URL`) |
| Alibaba / DashScope | `alibaba`, `alibaba-coding-plan` | `DASHSCOPE_API_KEY`, `ALIBABA_CODING_PLAN_API_KEY` |
| Hugging Face / AI Gateway | `huggingface`, `ai-gateway` | `HF_TOKEN`, `AI_GATEWAY_API_KEY` |
| Ollama Cloud / LM Studio / Managed llama.cpp | `ollama-cloud`, `lmstudio`, `llamacpp` | `OLLAMA_API_KEY`; `LM_BASE_URL` (+ optional `LM_API_KEY`); managed server (no key) |
| Custom OpenAI-compatible | `custom` | `base_url` + `key_env` (or `api_key: "${VAR}"`) |
| Mixture of Agents | `moa` | `model: <preset-name>` (billed to preset's aggregator provider) |

Other supported slugs: `openai-api`, `vertex`, `google-ai-ultra`, `fireworks`, `novita`, `deepinfra`, `actual`, `gmi`, `upstage`/`solar`, `stepfun`/`stepfun-cn`, `opencode-zen`, `opencode-go`, `commandcode`/`commandcode-anthropic`, `kilocode`, `router`, `xiaomi`/`xiaomi-cn`, `arcee`, `nebius-token-factory`, `alibaba-token-plan`/`-cn`, `alibaba-coding-plan-cn`, `zai-cn`, `tencent-tokenhub`/`-cn`, `tencent-tokenplan`/`-cn`.

## Nous Portal & Tool Gateway

`hermes setup --portal` authenticates via browser OAuth (`~/.hermes/auth.json`), sets `model.provider: nous`, and activates the **Nous Tool Gateway** (web search/extract, FAL image gen, OpenAI TTS, Browser Use cloud browsers, optional Modal sandboxes) with zero extra API keys. Inspect with `hermes portal info`; override individual tool backends via `hermes tools`. Note: OpenRouter-specific extensions (`provider` routing prefs, `session_id` sticky routing) are not part of the Portal API contract.

## Auxiliary Model Slots

Every slot lives under `auxiliary.<task>` with `provider`, `model`, `base_url`, `api_key`, `timeout`, `extra_body`, optional `reasoning_effort`, and optional `fallback_chain`:

- `compression` — Context summarization (use a fast/cheap model to avoid burning reasoning tokens; **must** have a context window `>=` main model's or summarization fails and middle turns drop silently without a summary)
- `vision` — Image analysis when main model lacks native vision
- `approval` — Risk scoring for `approvals.mode: smart`
- `title_generation` — Session titles (supports `prefer_fast_model: true`)
- `mcp` / `review` (`/review` subagent) / `background_review` / `voice_chat` / `tts_audio_tags` (`web_extract` and `session_search` no longer use an auxiliary LLM; `AUXILIARY_WEB_EXTRACT_*` is obsolete and `session_search` is pure SQLite FTS5)
- `goal_judge` — Judges `/goal` completion and `/loop --until` conditions
- `curator` — Skill review/consolidation pass (set `timeout: 600`)
- `profile_describer` (`hermes profile describe --auto`), `triage_specifier`, `kanban_decomposer`

**Unattended data-training tiers:** Models with a `-contributor` suffix fail closed in cron/Kanban unless explicitly acknowledged with `hermes config set security.allow_data_training_tiers_noninteractive true`.

## Fallback Providers & Credential Pools

```yaml
# Same-provider pool rotation (tried first)
credential_pool_strategies:
  openrouter: round_robin     # fill_first (default) | round_robin | least_used | random

# Cross-provider turn-scoped failover (tried if pool exhausted)
fallback_providers:
  - provider: openrouter
    model: anthropic/claude-sonnet-4.6
  - provider: custom
    model: local-qwen
    base_url: http://localhost:8000/v1
    key_env: MY_LOCAL_KEY

fallback:
  min_switch_reset_seconds: 120   # Wait out short rate-limit resets instead of invalidating prompt cache
  on_usage_window: true           # Walk fallbacks on Nous 402 usage-window exhaustion (useful for cron/gateways)
```

Verify fallbacks offline or live (exits 1 if any entry is unready):
```bash
hermes fallback check
hermes fallback check --live --json
```
- Fallbacks are **turn-scoped** and **reset-aware** (stays on fallback until a reported subscription window reset passes, avoiding double prompt-cache invalidation per turn).
- Pool demotion: `hermes auth priority <provider> <target> 99` pushes a credential to the back of `fill_first` order without removing it.

## Local Models (Managed `llama.cpp`, Ollama, MLX)

Hermes manages a hardware-pinned `llama.cpp` runtime automatically via `hermes model` → **Local models** or Desktop **Settings → Providers → Local Models** (auto-prices GPU vs RAM fit, starts at GPU-fit context >=64K and grows dynamically, unloads after 15m idle):

```yaml
local_runtime:
  enabled: true
  backend: auto         # auto | cuda | metal | vulkan | hip | cpu
  detect_ports: [8081]  # Extra ports probed in addition to :8080 for user-managed llama-server
```

For manual Ollama/MLX servers, configure a custom provider and set explicit `context_length` (Ollama defaults to a 4K context window and Hermes rejects `<64K` at startup—configure server-side via `OLLAMA_CONTEXT_LENGTH=64000`, Modelfile `PARAMETER num_ctx 64000`, or `model.ollama_num_ctx`, since `/api/show` reports model max rather than effective `num_ctx`):
```yaml
providers:
  ollama-local:
    api: "http://localhost:11434/v1"
    models:
      qwen3.5:27b:
        context_length: 64000
```

## Mixture of Agents (MoA) & Codex App-Server Runtime

- **Mixture of Agents (`provider: moa`):** Reference models advise once per turn (no tool schemas); the **aggregator** runs the full tool loop and is billed for the whole run. Configure via `hermes moa configure [name]` or `moa.presets.<name>` in `config.yaml`. Use `/moa <prompt>` for one-shot runs or `/model <preset> --provider moa` for session-wide selection.
- **Codex App-Server Runtime:** Optional execution mode handing `openai/*`, `openai-codex/*`, and named custom provider turns to Codex CLI's app-server (shell/file/MCP run inside Codex; Hermes wraps sessions, slash commands, gateway, memory). Toggle with `/model --runtime [auto|codex_app_server|on|off]` or regenerate `~/.codex/config.toml` via `hermes codex-runtime migrate [--dry-run] [--json]`. Requires separate `codex login` (`~/.codex/auth.json`); named custom providers need a matching `[model_providers.<name>]` in `~/.codex/config.toml`; `delegate_task`, `memory`, `session_search`, `todo`, and `browser_*` are unavailable on `codex_app_server`, and chats do not receive mid-session external `MEMORY.md`/`USER.md` change notifications.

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


<!-- REFERENCE: integrating-hermes-gateways/references/messaging-platforms.md -->

# Messaging Platforms Reference

## Contents
- Platform Capabilities & Key Environment Variables
- Platform-Specific Quirks & Setup Tips
- Authorization & Pairing Rules

## Platform Capabilities & Key Environment Variables

All credentials belong in `~/.hermes/.env` (or an external secret source). Platform blocks live under `platforms.<name>` in `config.yaml` (an explicit `enabled: false` disables a platform even if credentials exist).

| Platform | Required / Primary Env Vars | Capabilities & Transport |
|---|---|---|
| **Telegram** | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_USERS`, `TELEGRAM_ALLOWED_CHATS`, `TELEGRAM_ALLOWED_TOPICS`, `TELEGRAM_HOME_CHANNEL` | Full (voice, images, files, threads/topics, reactions, typing, streaming); supports `/topic` multi-session DM mode |
| **Discord** | `DISCORD_BOT_TOKEN`, `DISCORD_ALLOWED_USERS`, `DISCORD_ALLOWED_CHANNELS`, `DISCORD_ALLOWED_ROLES` | Full + voice channels (`/voice join`), `discord` & `discord_admin` toolsets, interactive buttons (`approvals.discord_prompt_timeout`) |
| **Slack** | `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN`, `SLACK_ALLOWED_USERS`, `SLACK_ALLOWED_CHANNELS`, `SLACK_HOME_CHANNEL` | Full via Socket Mode; generate app manifest via `hermes slack manifest` |
| **WhatsApp (Baileys)** | `WHATSAPP_ENABLED=true`, `WHATSAPP_ALLOWED_USERS`, `WHATSAPP_DM_POLICY`, `HERMES_WHATSAPP_BRIDGE_TOKEN` | Personal account QR pairing via `hermes whatsapp`; images, files, typing, streaming; `--mention` in `hermes send` |
| **WhatsApp Business Cloud** | `WHATSAPP_CLOUD_ACCESS_TOKEN`, `WHATSAPP_CLOUD_PHONE_NUMBER_ID`, `WHATSAPP_CLOUD_VERIFY_TOKEN`, `WHATSAPP_CLOUD_APP_SECRET` | Official Meta Cloud API + public webhook via `hermes whatsapp-cloud`; voice, images, files, typing (leaving `WHATSAPP_CLOUD_APP_SECRET` unset rejects all inbound POSTs with HTTP `503`) |
| **Signal** | `SIGNAL_ACCOUNT`, `SIGNAL_HTTP_URL`, `SIGNAL_ALLOWED_USERS`, `SIGNAL_GROUP_ALLOWED_USERS`, `SIGNAL_HOME_CHANNEL` | Via `signal-cli` daemon; phone addressed (`signal:+15551234567`) |
| **Email** | `EMAIL_ADDRESS`, `EMAIL_PASSWORD`, `EMAIL_IMAP_HOST`, `EMAIL_IMAP_PORT`, `EMAIL_SMTP_HOST`, `EMAIL_ALLOWED_USERS`, `EMAIL_AUTHSERV_ID`, `EMAIL_HOME_ADDRESS` | IMAP polling + SMTP send; images, files, threads |
| **SMS (Twilio)** | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `SMS_WEBHOOK_URL`, `SMS_ALLOWED_USERS` | Text-only webhook (`SMS_WEBHOOK_PORT`); phone addressed |
| **Matrix** | `MATRIX_HOMESERVER`, `MATRIX_ACCESS_TOKEN`, `MATRIX_ALLOWED_USERS`, `MATRIX_ALLOWED_ROOMS` | Full (voice, images, files, threads, reactions, typing, streaming) |
| **Mattermost** | `MATTERMOST_URL`, `MATTERMOST_TOKEN`, `MATTERMOST_ALLOWED_USERS`, `MATTERMOST_ALLOWED_CHANNELS` | Full except reactions |
| **Google Chat** | `GOOGLE_CHAT_PROJECT_ID`, `GOOGLE_CHAT_SUBSCRIPTION_NAME`, `GOOGLE_CHAT_SERVICE_ACCOUNT_JSON`, `GOOGLE_CHAT_ALLOWED_USERS` | Cloud Pub/Sub; images, files, threads, typing, streaming |
| **Microsoft Teams** | `TEAMS_CLIENT_ID`, `TEAMS_CLIENT_SECRET`, `TEAMS_TENANT_ID`, `TEAMS_ALLOWED_USERS`, `TEAMS_HOME_CHANNEL` | Images, threads, typing, streaming; pair core `msgraph_webhook` with official `teams-pipeline` plugin (`hermes plugins install teams-pipeline --enable`) for Teams Meeting summaries |
| **BlueBubbles / Photon (iMessage)** | `BLUEBUBBLES_SERVER_URL`, `BLUEBUBBLES_PASSWORD` / `PHOTON_PROJECT_ID`, `PHOTON_PROJECT_SECRET` | BlueBubbles = self-hosted macOS server; Photon = managed iMessage relay (adds voice) |
| **IRC / Buzz / SimpleX / ntfy / LINE / Raft** | `IRC_SERVER`/`IRC_NICKNAME`/`IRC_CHANNEL`; `BUZZ_RELAY_URL`/`BUZZ_PRIVATE_KEY` (opt. `BUZZ_CHANNELS`); `SIMPLEX_WS_URL`; `NTFY_SERVER_URL`/`NTFY_TOPIC`; `LINE_CHANNEL_ACCESS_TOKEN`/`LINE_CHANNEL_SECRET`; `RAFT_PROFILE` | Specialized transports: stdlib asyncio IRC, Nostr Buzz CLI/WS, private SimpleX, HTTP pub-sub ntfy, LINE webhook, Raft wake-channel |

## Platform-Specific Quirks & Setup Tips

- **Slack threads:** Slack rejects `/` slash commands inside threads. Use `!` prefix (`!stop`, `!new`, `!status`, or `@Hermes !stop`)—only the first token is checked so `!nice work` passes through normally. Use `/hermes login`, `/hermes billing`, `/hermes discard` where Slack reserves `/login` etc.
- **Home Assistant plugin:** Installing `hermes plugins install homeassistant` replaces the removed `hermes-agent[homeassistant]` pip extra (`aiohttp` installs automatically). Setting `HASS_TOKEN` activates both the WebSocket gateway and the 4 `ha_*` tools (`ha_list_entities`, `ha_get_state`, `ha_list_services`, `ha_call_service`, behind `tool_search` when enabled). **Critical:** By default NO WebSocket state-change events forward—you MUST set `watch_domains`, `watch_entities`, or `watch_all` under `platforms.homeassistant.extra`.
- **Telegram groups:** Disable BotFather privacy mode or make the bot a group admin to see all messages (admin is required for channels or when privacy mode remains enabled); cron delivery to a specific forum topic uses `telegram:<chat_id>:<topic_id>`.
- **Email authentication trap:** `Authentication-Results` verification is ON by default—without `EMAIL_AUTHSERV_ID` (`platforms.email.authserv_id`) pinned to your receiving MTA's topmost header (or explicit opt-out `EMAIL_TRUST_FROM_HEADER=true`), **every inbound email is silently dropped**, even from `EMAIL_ALLOWED_USERS`. Home target uses `EMAIL_HOME_ADDRESS` (not `EMAIL_HOME_CHANNEL`), and DM pairing stays off unless `platforms.email.unauthorized_dm_behavior: pair`.
- **One owner per Hermes:** Webapp sign-in never creates separate user profiles/permissions inside one agent. For multi-user isolation, run separate OS users or containers (profiles under one OS user are convenience boundaries, not security sandboxes).

## Authorization & Pairing Rules

- Never set `GATEWAY_ALLOW_ALL_USERS=true` on a host you care about.
- Unknown DM senders receive a one-time pairing code; approve via `hermes pairing approve <platform> <code>` or revoke via `hermes pairing revoke <platform> <user-id>`.
- Shared-chat approval hardening: narrow `approvals.approvers` (list of user IDs), set `approvals.approvers_only: true` (requester cannot self-approve), and set `approvals.shared_chat_always: false` (prevents `Always Allow` writes to `command_allowlist` from shared chats).
- `/yolo` is refused in shared chats/threads and requires gateway admin privileges (`allow_admin_from` / `group_allow_admin_from`).


<!-- REFERENCE: integrating-hermes-gateways/references/multi-gateway-and-webhooks.md -->

# Multiplexing Gateways, Webhooks, A2A, Hermes Relay, and Webapp Auth

## Contents
- Multiplexing vs Standalone Multi-Agent Gateways
- Inbound Webhooks (`:8644`)
- Agent-to-Agent Protocol (`A2A` v1.0, `:9900`)
- Hermes Relay (External Platform Connectors)
- Webapp Authentication & Trusted Proxies (`:9120`)

## Multiplexing vs Standalone Multi-Agent Gateways

- **Default (multiplexed):** One host gateway started from the default agent (`hermes gateway start`) serves all non-standalone local profiles and ticks every local agent's cron store. (`gateway.multiplex_profiles: false` is retired and auto-rewritten to `true`; secondary `gateway start`/`install` refuses unless `--force` or per-agent `gateway.standalone: true`.) Gateway sessions never load repo-local `./.hermes/plugins/` even with `HERMES_ENABLE_PROJECT_PLUGINS=true`.
- **Migrate legacy per-profile gateways:** Run `hermes gateway migrate --multiplex --dry-run` (surfaces duplicate bot-token blockers before touching units), then `hermes gateway migrate --multiplex`.
- **Opt an agent out to its own gateway/port/sign-in:** Set `gateway.standalone: true` in that agent's `config.yaml`, then manage it with `hermes -p <name> gateway install|start|stop|status`.
- **Take over or force:** `hermes gateway run --replace` replaces the active owner; `hermes gateway stop --all` stops host plus leftover per-agent gateways.
- **Cross-machine agent DMs:** `hermes peer dm <peer>[/<agent>] "<message>"` connects registered peer Hermes gateways across machines.

## Inbound Webhooks (`:8644`)

Triggers agent runs from GitHub, GitLab, JIRA, Stripe, etc. with HMAC verification.

```bash
# ~/.hermes/.env
WEBHOOK_ENABLED=true
WEBHOOK_PORT=8644
WEBHOOK_SECRET=your-global-hmac-secret
```

- Health check: `curl http://localhost:8644/health` → `{"status": "ok", "platform": "webhook"}`.
- Endpoint format: `POST http://<host>:8644/webhooks/<route-name>`.
- Define routes statically under `platforms.webhook.extra.routes` in `config.yaml` or dynamically via `hermes webhook subscribe`.
- **Security default:** The `hermes-webhook` platform toolset restricts built-in tools to read-only safe tools (`web_search`, `web_extract`, `vision_analyze`, `clarify`) with no terminal/file/browser access unless explicitly widened, and `approvals.unattended_mode` defaults to `deny`. **Critical MCP caveat:** Every enabled MCP server IS still exposed to webhook runs by default unless explicitly excluded with `platform_toolsets: { webhook: [hermes-webhook, no_mcp] }` in `config.yaml` (and running `hermes tools enable/disable --platform webhook` silently strips `no_mcp`).

## Agent-to-Agent Protocol (`A2A` v1.0, `:9900`)

Bidirectional Linux Foundation A2A v1.0 support for cross-machine/cross-framework interop (other Hermes instances, LangChain, CrewAI, Google ADK, `a2a-sdk`). For same-machine multi-agent work, use `delegate_task` or Kanban instead.

```yaml
# ~/.hermes/config.yaml
gateway:
  platforms:
    a2a:
      enabled: true
      extra:
        port: 9900

a2a_agents:
  researcher:
    url: "http://research-box.local:9900"
    auth: { type: bearer, token: "..." }
    timeout: 120
    capabilities: [web_search, research]
```

- **Enable outbound client tools** (`a2a_discover`, `a2a_call`, `a2a_list`, `a2a_history`, `a2a_orchestrate` — off by default):
  `hermes tools enable a2a --platform cli` (or `telegram`, `a2a`).
- **Inbound endpoints:** `GET /.well-known/agent-card.json`, `POST /` (JSON-RPC 2.0: `SendMessage`, `SendStreamingMessage`, `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask`, push notifications).
- **Security invariants:**
  - Without a token, binds `127.0.0.1` only (and enforces same-OS-user on Linux; refuses browser-origin POSTs).
  - Remote access requires `A2A_HOST` + `A2A_PEER_TOKENS="alice:tok1,bob:tok2"` (preferred—isolates per-peer tasks/contexts) or `A2A_BEARER_TOKEN`.
  - **`A2A_ALLOWED_USERS` authorizes nobody**—use `A2A_TRUSTED_PEERS` (or `platforms.a2a.extra.allow_from` for plugin turns).
  - Verify peer Agent Card signatures via `A2A_TRUSTED_SIGNERS` (JWKS) + `A2A_REQUIRE_CARD_SIGNATURE=true`.
  - Anti-loop cap: `A2A_MAX_PINGPONG_TURNS` (default 5, max 20). Audit log: `~/.hermes/a2a_audit.jsonl`.

## Hermes Relay (External Platform Connectors)

Experimental connector architecture where an external service holds platform bot tokens (e.g., multi-tenant hosting) and connects to Hermes over authenticated `wss://` (loopback `ws://` only for local dev). Distinct from **NeMo Relay** (observability/middleware).

```bash
hermes gateway enroll --token <single-use-token> --connector-url wss://connector.example.com/relay
```
- Writes `GATEWAY_RELAY_ID`, `GATEWAY_RELAY_SECRET`, `GATEWAY_RELAY_DELIVERY_KEY` into `.env`.
- Disable even if deployment injects `GATEWAY_RELAY_URL`: set `platforms.relay.enabled: false` in `config.yaml`.

## Webapp Authentication & Trusted Proxies (`:9120`)

Loopback (`127.0.0.1` without `webapp.public_url`) uses a private one-use link. Any non-loopback `webapp.host` or non-loopback `webapp.public_url` **engages the fail-closed sign-in gate** (no `--insecure` flag exists; missing auth exits `78`):

1. **Nous Portal OAuth (recommended):** `hermes auth add nous && hermes webapp register --public-url https://hermes.example.com`.
2. **Self-hosted OIDC (PKCE S256):** Redirect URI `https://hermes.example.com/auth/callback`:
   ```yaml
   webapp: { enabled: true, host: 127.0.0.1, port: 9120, public_url: "https://hermes.example.com" }
   dashboard:
     oauth:
       provider: self-hosted
       self_hosted:
         issuer: "https://auth.example.com/application/o/hermes/"
         client_id: "hermes-webapp"
   ```
3. **Deployment session token:** Set `HERMES_DASHBOARD_SESSION_TOKEN` behind HTTPS (for Nix/headless remote Desktop).
4. **Basic username/password:** Isolated offline LAN last resort only—never internet-facing.

When your reverse proxy / `cloudflared` runs in another container or host, bind `--host 0.0.0.0` and declare `dashboard.trusted_proxies: ["172.20.0.5"]` (exact IP or bounded CIDR) so `X-Forwarded-Proto: https` is honored. Never place Cloudflare Access in front of Hermes Mobile/Desktop OAuth routes, and never use ephemeral `trycloudflare.com` quick tunnels (breaks OAuth callback registration).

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


<!-- REFERENCE: connecting-hermes-mcp-and-apis/references/mcp-configuration.md -->

# MCP Configuration, Security, and OAuth over SSH Reference

## Contents
- Full `mcp_servers.<name>` Key Reference
- Environment & Context Variable Interpolation
- Trust Tiers, Spend Limits, and Session Replay
- OAuth Over SSH & Managed Connectors

## Full `mcp_servers.<name>` Key Reference

| Key | Applies To | Default / Meaning |
|---|---|---|
| `command`, `args`, `env` | stdio | Launch executable, args list, subprocess env mapping |
| `url`, `headers` | HTTP/SSE | Remote MCP URL and headers |
| `transport` | HTTP | Streamable HTTP default; set `sse` for legacy SSE |
| `protocol` | both | `auto` (default: probes 2026-07-28 stateless `server/discover` then falls back to `initialize`), `stateless` (`modern`), or `legacy` (`handshake`) |
| `enabled` | both | `true`; `false` skips server completely |
| `timeout` / `connect_timeout` | both | Tool call timeout (`300`s) / initial connect (`60`s) |
| `lazy` | both | `false`; when `true`, registers tools from on-disk schema cache and spawns/connects only on first call (requires one initial live connect) |
| `supports_parallel_tool_calls` | both | `false`; opt-in concurrent calls per server (overlaps only on Streamable HTTP when **both** `sampling.enabled: false` and `elicitation.enabled: false`, which default to `true`; stdio/SSE always serialize) |
| `single_instance` | stdio | `false`; allows only one live child system-wide for single-writer datastores |
| `keepalive_interval` | both | Ping seconds (min 5s; HTTP default `180`, stdio off unless set) |
| `idle_timeout_seconds`, `max_lifetime_seconds` | stdio | Recycle stdio children after idle time or max age (`0` disables; also accepted under `lifecycle:`) |
| `ssl_verify`, `client_cert`, `client_key` | HTTP | `true` (system CAs), `false` (insecure), or PEM path; mTLS supports `"cert+key.pem"`, `[cert, key]`, or `[cert, key, password]` |
| `skip_preflight` | HTTP | `false`; bypasses HEAD/GET content-type preflight for valid servers returning non-MCP content types |
| `auth` | HTTP | Set `oauth` for OAuth 2.1 PKCE |
| `sampling` / `elicitation` | both | Server-initiated LLM requests / user-input forms (`elicitation.enabled: true`, `timeout: 300`; URL-mode declined) |
| `events` | both | `false`; experimental webhook-delivered MCP events (`list_event_types`, `subscribe_event`, `unsubscribe_event`; requires HTTPS `platforms.webhook.extra.public_url` + running gateway) |
| `trust` | both | `full` (default) or `untrusted` (unrecognized values fail closed to `untrusted`) |
| `tool_costs`, `spend_limit`, `cost_unit` | both | Per-tool costs (number, `[min, max]`, or `{credits, note}`), per-chat cap (`0` = unlimited), display unit (`credits`) |
| `tools` | both | `{ include: [...], exclude: [...], resources: true, prompts: true }`; `include` overrides `exclude` if both set |

## Environment & Context Variable Interpolation

- Env refs `${VAR}` and `${env:VAR}` resolve from the active agent's secret scope (`.env` + secret sources, then process env).
- **Safe optional stdio env:** A stdio `env` entry whose entire value is `"${UNSET_VAR}"` is omitted rather than passing a literal placeholder.
- **Fail-closed remote HTTP:** An unset `${VAR}` inside `url` or `headers` fails the connection with a clear diagnostic instead of sending a literal string and getting a confusing 401.
- **Context variables (case-sensitive):** `${userHome}`, `${workspaceFolder}`, `${workspaceFolderBasename}`, `${pathSeparator}` / `${/}`.

## Trust Tiers, Spend Limits, and Session Replay

- **`trust: untrusted`:** Prompts before every tool call (ignores server-declared `readOnlyHint: true`). Offers Allow Once, Session, or Always (`mcp:<server>/<tool>` in `command_allowlist`). Skipped by `--yolo`/`/yolo`/`approvals.mode: off`, **except** `spend_limit`, `elicitation`, and `events` subscriptions which ALWAYS prompt (and fail closed in headless cron/`chat -q`).
- **`trust: full`:** Only `readOnlyHint: true` tools transparently replay after an idle transport expiry; unannotated write-capable tools return `outcome_uncertain` so the agent verifies state before retrying.
- **Managing connections conversationally:** The `connections` toolset (`manage_connections`) lets the agent `display`/`status`/`connect`/`reconnect`/`rename` hosted Nous connectors (disconnects happen in the Portal) and `install`/`enable`/`disable`/`remove`/`authorize` plain `mcp_servers` (`mcp: true`) behind user approval cards.
- **Nous Portal Cloud MCP:** Connect Hermes to the Nous Portal MCP server to list, start, stop, and manage Hermes Cloud instances conversationally.

## OAuth Over SSH & Managed Connectors

When running Hermes on a remote server/container over SSH and completing browser OAuth (for MCP servers with `auth: oauth`, Spotify, etc.):
- Forward the local callback port over SSH (`ssh -L <port>:127.0.0.1:<port> user@host`) before triggering the login flow, or copy the callback URL/code back as prompted.
- **Auto-reload timeout trap:** Editing `~/.hermes/config.yaml` inside a running session triggers auto-reload with a 30s timeout (too short for interactive browser OAuth)—run `hermes mcp login <server>` from a fresh terminal instead.
- For **Nous Tool Gateway**, run `hermes setup --portal` once to replace separate search/image/TTS/browser API keys, or mix with personal backends via `hermes tools` (Modal is an optional add-on configured separately via `hermes setup terminal` or `terminal.backend: modal`).


<!-- REFERENCE: connecting-hermes-mcp-and-apis/references/programmatic-protocols.md -->

# Programmatic Protocols: ACP, Gateway JSON-RPC, API Server, Python Library, NeMo Relay

## Contents
- ACP (Agent Client Protocol)
- TUI Gateway JSON-RPC (`hermes-gateway-v1`)
- OpenAI-Compatible API Server (`:8642`)
- Subscription Proxy (`:8645`)
- Python Library (`AIAgent`)
- NeMo Relay Observability & Middleware

## ACP (Agent Client Protocol)

```bash
hermes acp          # Serve ACP JSON-RPC 2.0 on stdio (VS Code, Zed, JetBrains, Buzz ACP)
hermes acp --check  # Verify ACP dependencies and adapter imports
hermes acp --setup  # Interactive provider/model setup for ACP terminal auth
```
- Uses the `hermes-acp` toolset (drops `clarify`, `cronjob`, `image_generate`, `text_to_speech`, `computer_use`, `kanban`).
- Note: ACP does not currently implement `/goal`.

## TUI Gateway JSON-RPC (`hermes-gateway-v1`)

Powers the Ink TUI, Hermes Desktop, and custom hosts over WebSocket (`/api/ws` with single-use ticket) or stdio (`tui_gateway/entry.py`). Node frontends use `@hermes/shared/gateway-client`:

```ts
import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import { GatewayClient } from '@hermes/shared/gateway-client'

const gw = new GatewayClient({
  connect: async (start, recover) => {
    const flags = start ? ['--start'] : recover ? ['--recover'] : []
    const { stdout } = await promisify(execFile)('hermes', ['gateway', 'attach', '--json', ...flags])
    const { url, protocols, endpoint } = JSON.parse(stdout)
    return { url, protocols, profile_id: endpoint.profile_id, instance_id: endpoint.instance_id }
  },
  source: 'tui',
  client: { name: 'my-client', version: '1.0.0' }
})
gw.on('event', (ev) => { /* handle AnyGatewayEvent */ })
gw.start()
const session = await gw.request('session.create', {})
```

Key gateway RPC families:
- Lifecycle: `runtime.describe`, `session.create` (validates `model`/`provider` offline; refuses mismatched pairs with `-32602`), `session.list` (`picker: true`, `scope: "stored"`, cursor pagination), `session.transcript` (cursor-paged across compactions), `session.resume`, `session.detach`, `session.mutate` (`reset` / `branch` — use instead of submitting `/new` or `/branch` inside `prompt.submit`), `session.interrupt`, `session.steer`.
- Prompts & rewind: `prompt.submit` (rewind requires explicit `confirm_truncate: true` + `truncate_before_row_id` or `truncate_before_user_ordinal`, plus `confirm_empty_truncate: true` when cutting at ordinal `0`; re-inserted kept rows get new IDs—rebind cached IDs from `survivor_user_row_ids` or subsequent rewinds fail with `4018`), `prompt.cancel`, `prompt.btw`.
- **Mandatory capability handshake:** Custom WebSocket clients MUST call `client.capabilities` with `{"server_requests": true}` after `gateway.ready`, or the gateway immediately fails all `approval`/`clarify`/`sudo`/`secret` server→client requests.
- Tools, rollback, subagents, plugins: `approval.respond`, `rollback.list|diff|restore`, `subagent.list|steer|interrupt|tail`, `plugin.<plugin_id>.<name>` (when `plugin-rpc-v1` capability is advertised).
- **Do not call refused legacy methods on shared gateway:** `session.activate`, `session.close`, `session.delete`, `session.branch`, `session.compress`, `session.undo` return `-32601` (use `session.resume`, `session.detach`, `session.mutate`, `prompt.submit`).

## OpenAI-Compatible API Server (`:8642`)

Runs full `AIAgent` (tool calls execute **on the API-server host**). Enable in `~/.hermes/.env` (or `hermes config set`) and restart `hermes gateway`:

```bash
hermes config set API_SERVER_ENABLED true
hermes config set API_SERVER_KEY your-secret-key
# Optional for direct browser callers only (not needed for Open WebUI server-to-server):
# API_SERVER_CORS_ORIGINS=http://localhost:3000
hermes gateway restart
```

- Endpoints: `GET /health`, `GET /v1/models`, `POST /v1/chat/completions` (default/stateless, or stateful via `X-Hermes-Session-Id`), `POST /v1/responses` (experimental, `previous_response_id` + `X-Hermes-Session-Key`), `POST /v1/runs` (+ `POST /v1/runs/{id}/approval` for interactive approvals).
- **Idempotency:** `Idempotency-Key` header deduplicates exact retries in canonical mode; mismatched identity returns HTTP `409 admission_conflict` on `/v1/chat/completions` and `/v1/responses` (or terminal SSE error chunk on streaming Chat Completions), and HTTP `409 idempotency_key_conflict` on `POST /v1/runs`.
- **Model override & profile auth traps:** Sending `model` without `provider` on `/v1/chat/completions` or `/v1/responses` is silently ignored (uses gateway default) unless `gateway.platforms.api_server.direct_model_requests: true`. Under `gateway.multiplex_profiles`, `/p/<profile>/v1/...` rejects the default agent's key (`401`) and fails closed unless that profile defines its own `API_SERVER_KEY`.
- **Iteration cap:** Exhausting `agent.max_turns` returns usable wrap-up text with `finish_reason: "length"` + `hermes.error_code: "iteration_budget_exhausted"` (or `status: "incomplete"` on Responses).
- **Open WebUI (Docker):** Point `OPENAI_API_BASE_URL=http://host.docker.internal:8642/v1` + `OPENAI_API_KEY=<API_SERVER_KEY>` + `--add-host=host.docker.internal:host-gateway` + `ENABLE_OLLAMA_API=false`.

## Subscription Proxy (`:8645`)

Raw LLM passthrough attaching auto-refreshed OAuth tokens (currently `nous` and `xai` via `hermes proxy providers`):
```bash
hermes proxy start              # Binds 127.0.0.1:8645/v1; mints/reuses 0600 ~/.hermes/proxy_token
hermes proxy status             # Verify bearer expiry
```
- Allowed paths only: `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/models` (others return 404).
- Override token via `HERMES_PROXY_TOKEN` in `.env`. Wildcard `--host 0.0.0.0` blocks browser requests (`Origin`/`Sec-Fetch-Site`); put behind VPN/TLS proxy if exposing beyond loopback.

## Python Library (`AIAgent`)

Hermes does **not** publish a supported PyPI wheel. Run from a PM-prepared source checkout (`git clone https://github.com/NousResearch/hermes-agent.git && cd hermes-agent && source ./activate`):

```python
from run_agent import AIAgent

agent = AIAgent(
    model="anthropic/claude-sonnet-4.6",
    enabled_toolsets=["web", "file"],     # or disabled_toolsets=["terminal"]
    ephemeral_system_prompt="Be concise.", # Not written to trajectory_samples.jsonl
    save_trajectories=False,               # True saves ShareGPT JSONL
    quiet_mode=True,                       # Always True when embedding (suppresses CLI spinners)
    max_iterations=30,                     # Always set explicitly (default is sys.maxsize!)
    # skip_context_files=True, skip_memory=True  # Recommended for stateless embeds
)

# Simple one-shot string:
reply = agent.chat("Summarize README.md")

# Multi-turn control (pass previous result["messages"] back; never mutated in place):
r1 = agent.run_conversation("My name is Alice", task_id="task-1")
r2 = agent.run_conversation("What's my name?", conversation_history=r1["messages"])
print(r2["final_response"])
```
For parallel batch jobs, create one fresh `AIAgent` per thread/worker or run `python batch_runner.py --dataset_file=data/prompts.jsonl --batch_size=10 --run_name=my_run` (writes `data/<run_name>/trajectories.jsonl`).

## NeMo Relay Observability & Middleware

Built directly into Hermes (`nemo-relay>=1.0,<2` on Python 3.14; macOS arm64, Linux x64/arm64, Windows x64/arm64—not Intel Mac or Termux). Records `hermes.session`, `hermes.turn`, `hermes.logical_llm_call`, tools, and delegated children without a separate daemon; also runs sync/async request/tool middleware.

- Formats: **ATOF** (incremental JSONL events), **ATIF** (completed JSON trajectory), **OpenTelemetry / OTLP** (e.g., Arize Phoenix OpenInference).
- Activate with `export HERMES_NEMO_RELAY_PLUGINS_TOML="$PWD/relay-plugins.toml"` (treat output files as sensitive; `OTEL_SDK_DISABLED=true` disables OTLP only).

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


<!-- REFERENCE: automating-hermes-workflows/references/automation-and-orchestration.md -->

# Automation & Multi-Agent Orchestration Reference

## Contents
- Recurring Loops (`/loop`)
- Persistent Goals (`/goal`), Completion Contracts & Frozen Quality Gates
- Subagent Delegation (`delegate_task`)
- Multi-Agent Kanban Boards & Worker Lanes
- Event Hooks & Batch Processing

## Recurring Loops (`/loop`)

Replaces retired `/heartbeat` (`/hb`) and `/proactive`. Every wakeup is a normal user-role turn (preserves prompt cache; survives `/resume` and compression; `Ctrl+C` pauses).

```text
/loop 5m check deploy status and report when live          # Immediate first run, then every 5m
/loop 10m Check the deployment --later --forever           # Exact replacement for old `/heartbeat every 10m`
/loop watch migration progress                             # Self-paced: starts at 1m, backs off 2m→4m→8m→15m if replies unchanged
/loop 5m watch queue --until queue depth reaches zero      # Uses auxiliary.goal_judge
/loop 2m poll CI --times 30
/loop 10m /recap                                           # Can loop a slash command
/loop status | pause | resume | stop
```

Config defaults (`~/.hermes/config.yaml`):
```yaml
loops:
  min_interval_seconds: 30
  max_ticks: 100                 # 0 = unlimited
  self_paced_floor_seconds: 60
  self_paced_ceiling_seconds: 900
```

## Persistent Goals (`/goal`), Completion Contracts & Frozen Quality Gates

```text
/goal draft Migrate auth from cookies to JWT               # Drafts 5-field contract via auxiliary.goal_judge
/goal Fix flaky tests                                      # Inline fields: verify:, constraints:, boundaries:, stop when:
/goal add Add regression test for empty payload            # Append acceptance criterion mid-loop
/goal gate add pytest tests/auth                           # Deterministic exit-0 gate checked BEFORE LLM judge
/goal gate add --freeze tests/auth pytest tests/auth       # Freezes test files so agent cannot weaken tests (refuses .git, symlinks, >10k files)
/goal wait <pid> waiting for build                         # Parks loop until background process exits
/goal status | show | pause | resume [N] | clear
```
- Judge verdicts: `done`, `continue`, `wait`, `needs_user`, `needs_external`, `blocked`.
- Use `/goal -- <text>` if your objective starts with a control word (`pause`, `resume`, `status`, `show`, `unwait`).
- A Kanban card created with `--goal` runs this engine inside that single card's worker session.

## Subagent Delegation (`delegate_task`)

Spawns isolated child `AIAgent` instances (up to 10 concurrent by default; `-q`/`--oneshot` caps spawns at `delegation.oneshot_max_children`, default `2`; children carry `HERMES_DELEGATED_CHILD_CONTEXT`). Default `delegate_task` refuses per-task `model`/`provider`/`toolsets` overrides.
- **Zero history inheritance:** Children start fresh and ONLY see `goal`, `context`, and workspace project context files (`AGENTS.md` chain, excluding `SOUL.md`). Always pass file paths, exact errors, and constraints in `context`.
- **Structured output:** Pass `output_schema` (JSON Schema) per task—parent validates and grants 1 bounded retry; result includes `schema_valid`, `schema_errors`, and keeps raw `summary` even on schema miss.
- **Multimodal forwarding:** Pass `images: [path_or_url, ...]` (up to 8); vision-capable children receive pixels directly, non-vision children get `vision_analyze` hints.
- **Check receipts (`checks`):** Hermes automatically audits foreground test/lint/build commands joined only by `&&` (no pipes/`|| true`/`;`) and reports `passed` + `current` (stale if files changed afterward or multiple sibling subagents touched the same workspace without `delegation.worktree_isolation`).
- **Process ownership:** Teardown kills child-spawned background processes unless started with `persist_on_release=true`.
- **Continue:** Resume a finished/stopped child via `action="continue"` (`delegation.auto_resume` opts into automatic resume).

## Multi-Agent Kanban Boards & Worker Lanes

Durable SQLite task queue (`~/.hermes/kanban.db`, or `~/.hermes/kanban/boards/<slug>/kanban.db` for multi-project boards). Dispatcher runs inside the gateway by default (`kanban.dispatch_in_gateway: true`, 60s tick).

- **Surfaces:** Humans/scripts/cron use `hermes kanban ...` or `/kanban ...`; models use the 15 `kanban_*` tools (never shell out to `hermes kanban`).
- **Task states:** `triage → todo → ready → running → review | blocked | scheduled | done → archived`.
- **Workspaces:**
  - `scratch` (default, ephemeral—deleted on completion; declare outputs via `artifacts=[...]` in `kanban_complete`/`kanban_request_review` to preserve)
  - `dir:<absolute-path>` (preserved; relative paths rejected)
  - `worktree` / `worktree:<path>` (git worktree under `.worktrees/<id>/`, preserved)
- **Dependency deadlock rule:** Never `kanban_link(t_parent, t_support)` from a blocked worker to a support card meant to unblock it—that gates the support card behind the blocked parent! Fix accidental deadlocks with `hermes kanban unlink <parent> <child>`.
- **Worker lifecycle contract:** Every worker run MUST terminate via `kanban_complete`, `kanban_request_review` (enters `review` with bundled `sdlc-review` skill unless `kanban.review_dispatch: false`; reviewers can return work via `kanban_request_changes`), `kanban_schedule`, or `kanban_block` (`BLOCK_RECURRENCE_LIMIT=2` escalates repeated blocks to `triage`). Exiting cleanly (code 0) without a lifecycle call emits `protocol_violation` (auto-blocks after **3** consecutive violations), NOT `crashed`; dead-PID/non-zero crashes and spawn failures auto-block after `kanban.failure_limit` (default **2**; exit `78` `terminal_provider` blocks after **1**).
- **PR completion contracts:** Create with `--completion-contract OWNER/REPO` (or exact PR URL; use `local-only` for local work or repos with 0 required checks, which fail PR contracts). Completion validates GitHub branch protection/ruleset required checks using the assignee agent's own `GH_TOKEN`/`GH_CONFIG_DIR` from its `.env` (ambient shell `GH_TOKEN` is scrubbed).
- **Descendant process fence:** Shell/script descendants spawned by a Kanban worker cannot mutate board state even if they unset `HERMES_KANBAN_TASK`.

## Event Hooks & Batch Processing

- **Config shell hooks:** Declare shell scripts at lifecycle hooks in `config.yaml`; manage via `hermes hooks list|test|revoke|doctor` (no `approve` subcommand—approve interactively in foreground chat or via `--accept-hooks` / `HERMES_ACCEPT_HOOKS=1` / `hooks_auto_accept: true`). Unapproved or SHA-changed hooks are silently skipped on non-interactive surfaces (or fail-closed block if `fail_closed: true`).
- **Batch trajectory processing:** Run `python batch_runner.py --dataset_file=data/prompts.jsonl --batch_size=10 --run_name=my_run` (writes `data/<run_name>/trajectories.jsonl`) for parallel checkpointed ShareGPT trajectory generation.


<!-- REFERENCE: automating-hermes-workflows/references/tools-memory-and-skills.md -->

# Toolsets, Skills, Curator, Memory Providers, and Media Tools Reference

## Contents
- Core, Composite, and Platform Toolsets
- Authoring Hermes Skills (`SKILL.md` Extensions)
- Curator Maintenance CLI
- External Memory Providers
- Browser, Computer Use, Agent Screen, LSP, and Code Execution

## Core, Composite, and Platform Toolsets

| Kind | Name | Tools / Notes |
|---|---|---|
| Core | `file` | `read_file` (converts PDFs/Office/notebooks), `write_file`, `patch`, `search_files` |
| Core | `terminal` | `terminal`, `process_manage` |
| Core | `web` / `search` | `web_search`, `web_extract` (separate from `browser` so disabling `browser` keeps web search) |
| Core | `browser` | `browser_exec` (Python browser-harness; requires `terminal`), `browser_cdp`, `browser_dialog`, `browser_vault` (deferred) |
| Core | `computer_use` | `computer_use` (background-first OS control via `cua-driver`) |
| Core | `code_execution` | `execute_code` (programmatic Python with RPC tool access—collapses multi-step loops into 1 turn) |
| Core | `memory` / `session_search` | `memory` (`MEMORY.md`/`USER.md`: `add`/`patch`/`remove` only—no `replace`); `session_search` (SQLite FTS5) |
| Core | `skills` / `todo` / `clarify` | `skills_list`/`skill_view`/`skill_manage`; `todo_list`; `clarify` |
| Core | `cronjob` / `delegation` / `kanban` | `cronjob_manage`; `delegate_task`; 15 `kanban_*` tools (opt-in; NOT enabled by `all`) |
| Core | `vision` / `image_gen` / `video_gen` / `video` / `tts` | `vision_analyze`, `image_generate` (FAL/OpenAI/Codex/xAI/Krea), `video_gen` (`video_generate`, `xai_video_edit`, `xai_video_extend` — opt-in, not in default `hermes-cli`), `video_analyze` (opt-in), `text_to_speech` |
| Core | `connections` / `x_search` | `manage_connections` (Nous connectors + MCP); `x_search` (xAI Responses tool; auto-enables with xAI credentials) |
| Desktop-only | `desktop_ui`, `project`, `catalog` | Active only on Desktop sessions (`desktop_preview`, `focus_pane`, `desktop_project`, `manage_catalog`) |
| Composite | `coding`, `debugging`, `safe` | `safe` = read-only research + vision/image gen (no file writes, terminal, or code execution) |
| Platform | `hermes-cli`, `hermes-acp`, `hermes-api-server`, `hermes-discord` (+ `discord`/`discord_admin`), `hermes-webhook` (safe subset only) | Plugin platforms (`feishu`, `homeassistant`, `weixin`, etc.) register `hermes-<platform>` when installed |

Define custom per-platform lists directly under `platform_toolsets:` in `config.yaml` (there is no custom named toolset macro key).

## Authoring Hermes Skills (`SKILL.md` Extensions)

Bundled skills live in `skills/<category>/<name>/`, user/hub/agent skills in `~/.hermes/skills/`. Standard `agentskills.io` frontmatter plus optional Hermes extensions:

```yaml
---
name: my-skill
description: Short trigger description (default index cap 60 chars via skills.index_desc_limit)
version: 1.0.0
platforms: [macos, linux]            # Optional OS gate: macos | linux | windows
metadata:
  hermes:
    tags: [DevOps, Deploy]
    related_skills: [github]
    requires_toolsets: [web]         # Hidden if ANY listed toolset unavailable
    requires_tools: [web_search]
    fallback_for_toolsets: [browser] # Hidden if primary toolset IS available
    fallback_for_tools: [browser_exec]
    blueprint:                       # Marks skill as a runnable automation blueprint
      schedule: "0 9 * * *"
      deliver: origin
      prompt: "Run daily report"
      no_agent: false
required_environment_variables:      # Auto-passed into terminal/execute_code when loaded
  - name: MY_API_KEY
    prompt: "Enter API key"
    help: "https://example.com/keys"
---
```

- **Skill vs Tool rule:** Use a **Skill** for CLI/API procedures and prompt workflows; build a **Tool** (plugin) for strict schemas, OAuth/secrets, streaming, or binary events.
- **Bundles & Maintenance:** `hermes bundles` groups skills under one `/<bundle>` command; `hermes skills diff <name>` / `reset <name> [--restore]` manages edits to bundled skills; `hermes skills check` / `update` updates hub skills (skips locally edited skills unless `--force`); `hermes skills repair-official all` restores missing official hub metadata.

## Curator Maintenance CLI

Runs on inactivity (default: every `168`h after `2`h idle; first run deferred one full interval).

```bash
hermes curator status | usage [--provenance agent|bundled|hub|external|plugin]
hermes curator run [--dry-run | --consolidate | --background]
hermes curator adopt <skill>                    # Opt a /learn or foreground skill (`created_by: learn`) into Curator management
hermes curator pin <skill> | unpin <skill>      # Skip auto-archival; refuses agent delete
hermes curator lock <skill> | unlock <skill>    # Agent cannot edit or delete at all
hermes curator restore <skill> | list-archived
hermes curator backup | rollback [--list | --id <ts> | <ledger-entry-id>]
hermes curator ledger [--skill <name>]
```

## External Memory Providers

Configure with `hermes memory setup` (`memory.provider` in `config.yaml`). Supported providers include **Honcho** (install via `hermes plugins install honcho`; config at `$HERMES_HOME/honcho.json` with `contextCadence`, `dialecticCadence`, `dialecticDepth`, `recallMode: hybrid|context|tools`, `sessionStrategy`; supports headless device auth and per-agent AI peers), OpenViking, Mem0, Hindsight, Holographic, Supermemory, ByteRover, and RetainDB. Secret scrubbing (including URL query secrets and userinfo) runs automatically before syncing to any provider, even if `security.redact_secrets: false`. To turn off built-in `MEMORY.md`/`USER.md` without disabling an external provider, set `memory.memory_enabled: false` + `memory.user_profile_enabled: false` (do not put `memory` in `disabled_toolsets`).

## Browser, Computer Use, Agent Screen, LSP, and Code Execution

- **Browser (`browser_exec`):** Drives PM-installed Chromium, cloud browsers (Nous Tool Gateway / Browser Use / Browserbase), Lightpanda, or local Chrome via CDP.
- **Agent Screen (`bot-screen`):** On headless Linux / VMs / Hermes Cloud, gives each agent a dedicated Xfce desktop streamed live into Hermes Desktop so users can observe or take over for logins/2FA/CAPTCHAs/payments. When `terminal.backend` is `docker`, `ssh`, or a streaming plugin sandbox, the screen lives inside that sandbox.
- **LSP (`hermes lsp`):** Wires real language servers (`ty`, `tsrs`, `gopls`, `rust-analyzer`, etc.) into post-write diagnostics for `write_file` and `patch`. **Off by default** (`lsp.enabled: false`), active in git repos only; cron/Kanban require `lsp.trusted_workspaces`.
- **Deliverable Mode:** Mentioning any bare absolute or `~/...` path with a supported extension outside code blocks/backticks auto-extracts and uploads it as a native attachment on messaging platforms (does not require `MEDIA:<path>` or `media_dir`, though `MEDIA:<path>` also works).
- **Voice Mode & Wake Word:** Real-time voice across CLI, Telegram, and Discord (DMs, text, voice channels); optional `"Hey Hermes"` wake word; route spoken replies to a fast model via `auxiliary.voice_chat`.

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


<!-- REFERENCE: hardening-and-troubleshooting-hermes/references/diagnostics-and-recovery.md -->

# Diagnostics, Recovery, and Troubleshooting Playbooks

## Contents
- `state.db` Sidecar Files & Post-Repair Verification
- Agent Quality Degradation Checklist
- Cron & Delivery Debugging
- OAuth Over SSH
- Supply-Chain Audits
- Checkpoints & Maintenance Guards

## `state.db` Sidecar Files & Post-Repair Verification

| File / Directory Beside `state.db` | Meaning | Action |
|---|---|---|
| `state.db-wal`, `state.db-shm` | Live SQLite WAL + shared memory index | **Never delete or copy separately.** Shrinks automatically at checkpoint. |
| `state.db.retired-wal-<ts>-<pid>/` | Forensic capture + `manifest.json` from a retired-log refusal | Keep for bug reports if recent turns went missing; do not overwrite `state.db` blindly. |
| `state.db.pre-update-emergency-<ts>.bak` | Desktop updater emergency snapshot | Inspect offline (`hermes sessions recover --source <file> --inspect-only`) before restoring. |
| `state.db.corrupt.<ts>.bak`, `*.malformed-backup` | Quarantined damaged copies | Never restore over `state.db`; delete once healthy. |
| `state-snapshots/` | Automatic snapshots from `hermes update` / `hermes backup` | Restore only while every Hermes process is stopped. |

**Verify after `hermes sessions repair` (before restarting gateway):**
```bash
hermes sessions repair --check-only
sqlite3 ~/.hermes/state.db "SELECT key, value FROM state_meta WHERE key = 'fts_stale';"   # Expect 0 rows
sqlite3 ~/.hermes/state.db "SELECT type, name FROM sqlite_master WHERE name IN ('messages_fts_insert','messages_fts_update','messages_fts_delete') ORDER BY name;"
sqlite3 ~/.hermes/state.db "SELECT 'sessions', COUNT(*) FROM sessions UNION ALL SELECT 'messages', COUNT(*) FROM messages;"
```
Note: If table schemas themselves are unreadable, `hermes sessions recover --allow-partial` falls back to `sqlite3` page-level salvage (`sqlite3 >= 3.55.0` with `sqlite_dbpage`).
- `hermes sessions recover --output` never overwrites active `state.db`, and `--allow-partial` cannot combine with `--inspect-only`.
- Python 3.11 lacks `SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE`—always copy `state.db`, `state.db-wal`, and `state.db-shm` together.
- **Docker volume rule:** Never bind-mount `~/.hermes:/opt/data` over macOS `virtiofs` or Windows `9p`/`drvfs` in WAL mode (corrupts `state.db`). Use a named Docker volume, or switch with `hermes sessions set-journal-mode delete` and set `database.journal_mode: delete`.

## Agent Quality Degradation Checklist

Run in order:
1. **Verify active model:** `/model` or `/status`. Remember plain `/model <name>` is session-only, while UI/config changes apply to new sessions only.
2. **Check context pressure:** `/usage` and `/context` (or `hermes prompt-size` offline). Run `/compress [here [N] | focus <topic>]` or `/new`.
3. **Check detected `context_length`:** Verify CLI startup line (`Context limit: ... tokens`). Explicitly pin `model.context_length` (or `providers.<name>.models.<m>.context_length` for Ollama `num_ctx`). Edits apply on next gateway message without restart.
4. **Frozen memory snapshot:** Mid-session `MEMORY.md`/`USER.md` saves write to disk immediately, enter the system prompt only on `/new`, `/compress`, or `hermes sessions refresh-prompts`.
5. **Bounded memory vs past chats:** Memory holds curated facts only (`hermes journey list`). Use `session_search` to retrieve past discussions or soft-archived pre-compaction turns.
6. **Skills & tools inventory:** `/skills`, `/reload skills`, `/tools list`, `/context all`.

## Cron & Delivery Debugging

1. `hermes cron list`, `hermes cron doctor`, and `hermes cron runs` — Check state (`[active]` vs `[paused]`/`[completed]`), `next_run` vs local `date`, `last_delivery_error`/`delivery_failed`, `last_status: blocked_config`, `last_fire_error`, and `last_error` (agent execution errors). Never directly `patch` `~/.hermes/cron/jobs.json`—use `hermes cron edit` or `cronjob_manage`.
2. Verify gateway running (`hermes gateway status`). `hermes cron tick` only triggers agent jobs while the gateway is live.
3. Check case-sensitive `deliver` target (`telegram`, `telegram:<chat_id>[:<topic_id>]`, `discord`, `slack`, `local`, `origin`, `homeassistant:<notify_target>`, etc.).
4. Check bot permissions (Telegram group admin, Slack `chat:write`, Discord channel send) and ensure job output is not strictly `[SILENT]`.

## OAuth Over SSH

When running Hermes on a remote host over SSH and authenticating browser OAuth flows:
- Forward the local callback port before starting login: `ssh -N -L 43827:127.0.0.1:43827 user@host` (or the callback port shown by the flow).
- Use `hermes spotify login --no-browser` for Spotify OAuth and `hermes mcp login <server>` from a fresh terminal for OAuth MCP servers (avoid triggering OAuth via mid-session `config.yaml` auto-reload's 30s timeout).

## Supply-Chain Audits

- Run `hermes security audit` to scan the Python venv, plugin requirements, and pinned MCP servers against OSV.dev.
- Acknowledge reviewed advisories in `hermes doctor` via `hermes doctor --ack <advisory-id>`.

## Checkpoints & Maintenance Guards

- `hermes sessions optimize` and `hermes sessions optimize-storage` refuse to run while another process holds `state.db` (prevents retired-WAL incidents; `--dry-run` always allowed).
- `hermes checkpoints prune` cleans orphaned project entries (automatic background pruning skips orphan directories intentionally to avoid deleting snapshots of unmounted external volumes/VPN paths).
- Diagnostic dump for issue reports: `hermes doctor`, `hermes logs --level WARNING`, `hermes dump`.


<!-- REFERENCE: hardening-and-troubleshooting-hermes/references/security-and-sandboxing.md -->

# Security, Sandboxing, Egress Isolation, and Credential Vault Reference

## Contents
- Command Approval Policy & Hardline Blocklist
- File-Write Sandbox & Sensitive Path Protection
- Terminal Backends & Docker Network Egress Isolation
- `iron-proxy` Egress Firewall Details
- Browser Credential Vault (`hermes vault`)

## Command Approval Policy & Hardline Blocklist

```yaml
# ~/.hermes/config.yaml — cautious work-machine baseline
approvals:
  mode: manual                     # smart (default) | manual | off
  timeout: 300                     # Fail-closed: timeout = denied
  cron_mode: deny                  # deny | approve (stacked contexts: any deny wins)
  single_query_mode: deny          # For `hermes chat -q`
  unattended_mode: deny            # For webhooks, API server, Kanban/async wakes
  approvers: ["*"]                 # Narrow to specific user IDs in shared chats
  approvers_only: false            # True = requester cannot self-approve
  shared_chat_always: false        # Prevents "Always Allow" writes from shared chats
  mcp_reload_confirm: true
  destructive_slash_confirm: true
  deny:                            # Unconditional fnmatch globs — survive even --yolo / mode: off!
    - "git push --force*"
    - "*curl*|*sh*"
    - "dd if=* of=/dev/*"
security:
  redact_secrets: true             # Default on
```

- **Hardline blocklist (always-on floor):** Blocks `rm -rf /`, fork bombs, `mkfs.*` on mounted root, `dd` to `/dev/sd*`, Windows `format C:`/`Clear-Disk`/`Restart-Computer`, and pipe-to-shell at rootfs regardless of `--yolo`, `approvals.mode: off`, or allowlists.
- **Always-prompting `osascript`:** Even in `smart` mode, destructive/opaque `osascript` always escalates to manual approval.
- **Preapproved-only chat (`/approvals preapproved`):** Instantly refuses any command/tool/MCP prompt in one chat without changing `config.yaml`; rejected by TUI & Desktop pickers and cannot be activated while YOLO is on.
- **Unattended & `approvals.tools` nuances:** `cron_mode`, `single_query_mode`, and `unattended_mode: deny` also block unattended remote repo writes (`gh pr merge`, `gh release create/delete/edit`, `gh api` mutations, `git push` to `main`/`master`/`--all`/`--mirror`). Human-invoked `hermes -z` auto-approves flagged commands (except hardline & `approvals.deny`), whereas agent-spawned `hermes -z`/`-q` obeys `single_query_mode: deny`. `approvals.tools` `ask` rules fire even under `--yolo`/`/yolo`/`approvals.mode: off` and fail closed headless.
- **Supervised-gateway guard (`HERMES_SUPERVISED_CHILD`):** Blocks gateway self-restarts, interpreter-wide kills (`pkill python`, `taskkill /IM python.exe`), and macOS `launchctl submit|bootstrap` from inside the terminal tool. Use `process(action="kill")` or explicit PIDs instead.

- **Container backend nuance:** Container backends (`docker`, `modal`, `daytona`, `vercel_sandbox`, `singularity`) skip `smart`/`manual` dangerous-command approval checks—only `approvals.deny` still applies. On Docker Desktop, containers can still reach host loopback unless `terminal.docker_network: false`.

## File-Write Sandbox & Sensitive Path Protection

- **Hard-blocked (read + write):** OS credential stores (`~/.ssh/*` private keys/`authorized_keys`/etc.—**except** `~/.ssh/config`, which is **approval-gated**—plus `~/.aws/`, `~/.kube/`, `/etc/sudoers`, `~/.netrc`) and Hermes secret stores (`.env`, `vault/`, `pairing/`, `mcp-tokens/`, `browser-profile/`, `.anthropic_oauth.json`, `auth/google_oauth.json`).
- **Read-denied but writable** (agent can create/edit them, cannot read values back): Hermes `auth.json`, `config.yaml`, `webhook_subscriptions.json`, and project `.env`/`.env.local`/`.env.production`/`.envrc`.
- Restrict all writes to approved directory prefixes via `HERMES_WRITE_SAFE_ROOT`:
  ```bash
  export HERMES_WRITE_SAFE_ROOT=/path/to/project:/home/you/.hermes
  ```
  **Caution:** Always include your `HERMES_HOME` alongside the project directory so cron, skills, and Hermes state remain writable. Remember: file-write guards apply to `write_file`/`patch` (not arbitrary shell commands on `terminal.backend: local`). For adversarial containment, use an isolated terminal backend.

## Terminal Backends & Docker Network Egress Isolation

Built-in `terminal.backend` values: `local`, `docker`, `ssh` (`TERMINAL_SSH_HOST`, `TERMINAL_SSH_USER`, `TERMINAL_SSH_KEY`), `modal`, `daytona`, `vercel_sandbox` (plus plugins like Singularity/Apptainer).
- Docker containers drop Linux capabilities, set `no-new-privileges`, bound PIDs, and cap tmpfs.
- **Docker Compose egress segmentation (for Hermes-in-Docker Compose deployments, distinct from host-side `iron-proxy`):** Replace `network_mode: host` with two networks—`internal` (`internal: true`, no internet) for agent + dashboard, and `egress` for a Squid allowlist proxy, with `gateway` dual-homed on both networks. Set **both** `HTTP_PROXY` and `HTTPS_PROXY` to `http://egress-proxy:3128` plus `NO_PROXY`, allowlisting only LLM API + messaging domains via `http_access allow CONNECT allowed_hosts` and `http_access deny all`.

## `iron-proxy` Egress Firewall Details

- Files under `~/.hermes/proxy/`: `ca.crt` (mounted into Docker at `/etc/ssl/certs/hermes-egress-ca.crt`), `proxy.yaml`, `mappings.json`. After editing `extra_allowed_hosts`, run `hermes egress setup` and `reload`/`restart`.
- Auto-exported inside Docker: `HTTPS_PROXY`, `HTTP_PROXY`, `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `NODE_EXTRA_CA_CERTS`, `NODE_OPTIONS=--use-openssl-ca`, `--add-host=host.docker.internal:host-gateway`, plus provider env vars containing opaque tokens and `HERMES_PROXY_TOKEN_<ENV>` diagnostic aliases. (Under `enforce_on_docker: true`, `docker_env`/`docker_forward_env`/`docker_extra_args` overriding proxy/provider vars fail container start; Node.js code setting an explicit `ca` or opening raw sockets bypasses `HTTPS_PROXY`.)
- **Default SSRF deny CIDRs:** `127.0.0.0/8`, `::1/128`, `169.254.0.0/16` (cloud IMDS), `fe80::/10`, RFC1918 (`10/8`, `172.16/12`, `192.168/16`), `fc00::/7`, `::ffff:0:0/96`, `100.64.0.0/10`, `198.18.0.0/15`. Override via `proxy.upstream_deny_cidrs` (`[]` only for hermetic local tests).
- Never binds `0.0.0.0` (loopback on macOS/Win Docker Desktop; `docker0` bridge on Linux—on Linux `ufw`, allow `docker0` on both `tunnel_port` `9090` and `tunnel_port + 1` `9091`). Pins `metrics.listen: 127.0.0.1:0` so metrics never collide with `tunnel_port: 9090`.

## Browser Credential Vault (`hermes vault`)

Lets the agent log into sites, fill addresses, and pay without ever seeing passwords or card numbers (values inject directly into browser form fields and are scrubbed from tool output/logs).
- **Card fills always prompt** (even under `--yolo`); headless cron/webhooks/API server are refused.
- Encrypted under `~/.hermes/vault/vault.json.enc`; key defaults to `vault.key` (`0600`) or migrate to OS Keychain:
  ```bash
  hermes vault list | add | rm <handle> | sources
  hermes vault key
  hermes vault key migrate --to keychain   # or --to file
  ```
- Supply-chain audit: run `hermes security audit` to scan the Python venv, plugin requirements, and pinned MCP servers against OSV.dev.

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


<!-- REFERENCE: extending-hermes-with-plugins/references/provider-and-desktop-plugins.md -->

# Provider Plugins & Desktop Plugin SDK Reference

## Contents
- Pluggable Backend Interfaces (Python)
- Model Provider Plugins (`kind: model-provider`)
- Memory, Context Engine, Terminal, and Delegation Providers
- Desktop Plugin SDK (`@hermes/plugin-sdk`) Contract & Areas

## Pluggable Backend Interfaces (Python)

Use `hermes_sdk.providers` + `plugin.provider(instance)` (or `plugin.memory(factory)` / `plugin.model_provider(factory)` / `plugin.platform(Platform(...))`) for all new provider/platform plugins:
- **Model provider** (`ModelProvider` / `ProviderProfile`, `kind: model-provider`)
- **Memory provider** (`MemoryProvider`, selected via `memory.provider` — single active provider)
- **Context engine** (`ContextEngine`, selected via `context.engine` — single active engine, default `"compressor"`)
- **Terminal environment** (`TerminalEnvironmentProvider`, selected via `terminal.backend` — cannot shadow built-ins `local`, `docker`, `modal`, `managed_modal`, `daytona`, `vercel_sandbox`, `ssh`; `ScriptBackend` is in-process only)
- **Delegation provider** (`DelegationProvider`, selected via `delegation.backend` — routes `delegate_task` tasks; fails closed if missing/unavailable; changing `delegation.backend` does not affect active sessions—use `/delegation <name> --now` or start a new session)
- **Gateway platform adapter** (`hermes_sdk.platform.Platform` via `plugin.platform(Platform(...))`, in-process only—not `plugin.provider`)
- **Other SDK providers:** Browser (`BrowserPageBackend`, in-process only), Computer Use (`ComputerUseProvider`, in-process only), Secret source, Web search / Image gen / Video gen / TTS / Transcription providers.
- **Non-SDK native registration APIs:** Browser Vault `LoginBackend` (`ctx.register_login_backend`, in-process only, verified/official tier) and `SkillCatalogProvider` (`ctx.register_skill_catalog`, supports `host` isolation).

## Model Provider Plugins (`kind: model-provider`)

Discovery order (per-agent home; user plugins override bundled plugins last-writer-wins):
1. Bundled `<repo>/plugins/model-providers/<name>/`
2. User `$HERMES_HOME/plugins/model-providers/<name>/` (picked up dynamically without restart)
3. Installed `$HERMES_HOME/plugins/<name>/` (only when `plugin.yaml` sets `kind: model-provider`)

Typed declaration example (`ApiEndpoint` or `ExternalProcess` using ACP by default):
```python
from hermes_sdk.models import ApiEndpoint, ExternalProcess
from hermes_sdk.providers import ModelProvider

# Or legacy/in-tree providers API:
# from providers import ApiEndpoint, ExternalProcess, ModelProvider
```
`ProviderProfile` auto-wires credential resolution, `--provider`, `/model`, `hermes model`, `hermes doctor`, `hermes setup`, URL reverse-mapping, and auxiliary defaults (`api_mode`: `chat_completions` | `codex_responses` | `anthropic_messages` | `bedrock_converse`).

## Memory, Context Engine, Terminal, and Delegation Providers

- **Memory provider rules:**
  - Discovery precedence is **earlier-wins** (Bundled → User → Project opt-in `HERMES_ENABLE_PROJECT_PLUGINS=1` → Entry point `hermes_agent.memory_providers`) so untrusted repos cannot shadow shipped memory providers.
  - `is_available()` must do **zero network calls**.
  - `initialize(session_id, **kwargs)` must accept `**kwargs`; skip automatic writes when `agent_context` is `"cron"`, `"subagent"`, or `"flush"` (except `on_pre_compress(require_checkpoint=True)` for `"flush"`).
- **Context engine rules:**
  - Required: `name`, `update_from_response(usage)`, `should_compress(prompt_tokens=None)`, `compress(messages, current_tokens=None, focus_topic=None, force=False, memory_context='')`.
  - Optional per-turn retrieval without abusing `compress()`: `select_context(...)` (request-only, never mutates persisted history) and `on_turn_complete(...)` / `on_turn_snapshot(turn)`.
  - Call `host.stock_compressor()` from `bind_host(host)` to reuse built-in compression instead of subclassing `ContextCompressor`; implement `clone_for_agent()` if holding locks/DB connections.
- **Terminal environment rules:**
  - Implement `HostSandbox.prefix(launch)` (host sandbox) or `ScriptBackend.start(request)` (separate filesystem); `create_environment` must accept `**kwargs`; `is_available()`/`probe()` must be fast and offline.

## Desktop Plugin SDK (`@hermes/plugin-sdk`) Contract & Areas

- **Delivery modes (same `HermesPlugin` contract, zero build step):**
  - Disk (app-level, all agents/machines): `$HERMES_HOME/desktop-plugins/<id>/plugin.js`
  - Unified agent+UI package: `$HERMES_HOME/plugins/<id>/desktop/plugin.js`
  - **Browser Webapp nuance:** Does not auto-reload edited `plugin.js` (`⌘K → Reload desktop plugins`) and lacks `ctx.files`.
- **No JSX syntax in disk files:** Loaded uncompiled as plain ESM—use `jsx()`/`jsxs()` from `react/jsx-runtime` or `defineStatus()` from `@hermes/plugin-sdk/status`.
- **Two shells (Classic & Redesign):** Never branch on shell type—core places contributions automatically (`sidebar.nav` renders as a sidebar row in Classic and a 60px rail button in Redesign; size `routes` roots with `h-full`, not `flex-1 min-h-0`). Inspect theme tokens live via `⌘K → Design system` (`/design-system`).
- **Key `PluginContext` capabilities:**
  - `ctx.register(contribution)` / `registerMany` / `registerSettingsPage` (auto-namespaced `<id>:<localId>`, returns disposer)
  - `host.state.*` (readonly nanostore atoms via `useValue(...)`), `host.request(method, params)` (gateway JSON-RPC), `host.notify(...)`
  - `ctx.rest(path, opts)` / `ctx.socket(path, onMsg)` → scoped `/api/plugins/<id>` backend namespace (shared with optional `plugin_api.py`; `ctx.socket` is a no-op on OAuth remotes—always provide a `ctx.rest`/React Query polling fallback)
  - `ctx.onEvent(type, fn)` / `ctx.onRequest(name, fn)` (answers Python plugin's `ctx.request_client`)
  - `ctx.preview` (requires declaring `capabilities: ['preview.executeJavaScript']` + per-origin user consent)
  - `captureGatewayFileDownload()` (safe authenticated streaming download preserving host/agent scope)
- **Contribution areas:** `panes`, `routes`, `sidebar.nav`, `titleBar.left|center|right`, `statusBar.left|right` (in Redesign: shown inside rail's System popover in Advanced mode), `palette`, `keybinds`, `themes`, `composer.*`, `transcript.*`, `kanban.card.badges`, `chat.empty|overlay`.


<!-- REFERENCE: extending-hermes-with-plugins/references/python-plugin-sdk.md -->

# Python Plugin SDK (`hermes_sdk`), Middleware, Services, and Subagent Lifecycle Reference

## Contents
- `hermes_sdk` Submodules & Validation
- Hooks vs Middleware Decision Matrix
- `Services` Boundaries & Host Isolation Rules
- Public Subagent Lifecycle API (`agent.subagent_lifecycle`)
- Observer Hooks & Correlation IDs
- Legacy `register(ctx)` Migration & Catalog Submission

## `hermes_sdk` Submodules & Validation

Requires Hermes Agent `>= 1.1.0` (`hermes_sdk.API_VERSION == "0.1.0-beta"`). Public submodules:
`hermes_sdk`, `hermes_sdk.commands`, `hermes_sdk.context`, `hermes_sdk.gemini`, `hermes_sdk.hooks`, `hermes_sdk.memory`, `hermes_sdk.middleware`, `hermes_sdk.models`, `hermes_sdk.platform`, `hermes_sdk.providers`, `hermes_sdk.services`, `hermes_sdk.surface`, `hermes_sdk.terminal`, `hermes_sdk.testing`.

- `hermes plugins manifest <dir>` syncs `provides_tools`, `provides_hooks`, `provides_middleware` into `plugin.yaml`.
- `hermes plugins validate <dir> --require-sdk` fails on any non-`hermes_sdk` Hermes import (including helpers, fallback branches, and `TYPE_CHECKING` imports in SDK mode). Ordinary `hermes plugins validate <dir>` checks against `hermes_cli/data/plugin_api.json` for legacy `register(ctx)` plugins.

## Hooks vs Middleware Decision Matrix

| Goal | Declaration | Return Type |
|---|---|---|
| Replace full tool args before schema validation | `@plugin.middleware(middleware.tool_request)` | `middleware.ReplaceArgs(...)` or `None` |
| Patch specific tool arguments | `@plugin.on(tool.edit_args)` | `ModifyArgs({...})` (from `hermes_sdk.hooks`) |
| Read-only tool observation (never vetoes) | `@plugin.on(tool.observe_call)` | `None` |
| Block or require approval after validation | `@plugin.on(tool.before_call)` | `ToolBlock(...)`, `RequestApproval(...)` (from `hermes_sdk.hooks`), or `None` (block beats approval) |
| Wrap checked tool execution | `@plugin.middleware(middleware.tool_execution)` | Forward `next_call()` once or `middleware.Return(...)` |
| Edit/block outbound LLM request or effort | `@plugin.middleware(middleware.llm_request)` | `middleware.ReplaceRequest(event.request, reasoning=middleware.EffortEdit("high"))` or `middleware.BlockRequest(message=...)` |
| Observe LLM attempt | `@plugin.middleware(middleware.llm_execution)` | Must return exact `Forward` from `next_call()` |
| Rewrite final assistant text | `@plugin.on(model.output, hold_stream=True)` | Replacement `str` or `None` |

- Event payloads must be finite JSON (<=64 nesting depth, <=1M values).
- Under `hold_stream=True`, SDK transforms chain sequentially; failure withholds the reply rather than leaking an unredacted response.

## `Services` Boundaries & Host Isolation Rules

Keep per-activation state inside `@plugin.setup` (never module globals) and pass JSON-serializable defaults (`None`, not `object()` sentinels) to `services.state.get()` / `services.settings.get()` so `plugins.isolation: host` works cleanly:

- `services.settings`: reads `plugins.entries.<id>.settings` → `config` → `plugins.<id>`; writes to first location only.
- `services.secrets.get(name)` / `set(name, val)`: restricted to declared `requires_env` and `optional_env` names; respects admin pins.
- `services.llm.complete(messages, task=..., purpose=..., temperature=..., timeout=...)` / `acomplete(...)` return `str` directly (do NOT access `.text`); use `structured(...)` / `astructured(...)` for `Completion` (`complete_structured` is legacy `ctx.llm` only). Host-owned credentials, fail-closed trust gate (cannot override user's provider/model unless operator opted in).
- `services.sessions`: list/search/read messages in serving profile; deletion refuses busy sessions.
- `services.tools.call(name, args)` / `services.mcp.call(server, tool, args)` (requires server in plugin's `mcp_allowlist`).
- `services.cron.create(schedule, prompt)`: scoped strictly to this plugin's own cron jobs.
- `services.http.request`: host-validated destinations + declared auth (non-OAuth requests never follow redirects and refuse responses `>10 MiB`).
- `services.data_dir` / `services.media_dir("audio")` (emit `MEDIA:<path>` to deliver files) / `services.state` (JSON KV store).

## Public Subagent Lifecycle API (`agent.subagent_lifecycle`)

Outside `hermes_sdk` (not deprecated; works under `plugins.isolation: host`). Launches child sessions inside an active agent turn (fails closed outside an active turn with `No active Hermes parent session`):

```python
from agent.subagent_lifecycle import SubagentLaunchRequest

def launch_review(ctx):
    service = ctx.subagent_lifecycle
    handle = service.launch(SubagentLaunchRequest(
        goal="Review change for regressions.",
        context="Inspect current repo only.",
        role="leaf",
        correlation_id="review-42",
        allowed_toolsets=("file",),
    ))
    if service.wait(handle, timeout_seconds=2).timed_out:
        return handle.to_dict()
    return service.result(handle)
```
- Handle operations: `status`, `wait`, `cancel` (cooperative), `steer`, `result` (immutable, <=32k chars), `reconnect` (returns `RECONNECT_UNAVAILABLE` across restarts).
- Fail-closed: cannot broaden parent toolsets; unknown/forged handles return `UNKNOWN`/`UNKNOWN_HANDLE`.

## Observer Hooks & Correlation IDs

Every observer hook payload carries `telemetry_schema_version = "hermes.observer.v1"` and stable correlation IDs (`session_id`, `task_id`, `turn_id`, `api_request_id`, `api_call_count`, `tool_call_id`, `parent_session_id`/`child_session_id`).
- Session lifecycle: `on_session_start`, `on_session_end` (turn-scoped; always carries `failure_class`, `failure_retryable`, `failure_resets_at`, `failure_attempts`), `on_session_finalize`, `on_session_reset`, `on_session_delete`.
- Accept `**kwargs` in callbacks for forward compatibility; observer callbacks are fail-open.

## Legacy `register(ctx)` Migration & Catalog Submission

- Legacy `ctx.llm`, `ctx.register_memory_provider`, `ctx.register_context_engine`, `ctx.register_terminal_environment_provider`, `ctx.register_delegation_provider`, and `hermes_state.SessionDB` (removed no earlier than `v1.3.0`; use `persistence_assembly.Persistence` or `services.sessions`) are deprecated for new plugins.
- Plugin Catalog admission **enforces**: valid `plugin.yaml`, `hermes plugins validate --install-deps` (`--require-sdk` after grace period), 40-char git SHA pins, no self-updaters or unscannable binaries, and declared Python deps in `pyproject.toml` (installed by PM—never invoke `pip` at runtime). **Recommended authoring checks:** offline unit tests (`hermes_sdk.testing`) and clean behavior under both `in_process` and `host` isolation. (Note: `application-declarations` loader integration is not auto-read yet.)
