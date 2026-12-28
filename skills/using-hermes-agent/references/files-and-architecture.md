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
