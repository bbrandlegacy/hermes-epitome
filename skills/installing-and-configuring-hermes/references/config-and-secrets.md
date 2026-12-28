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
