---
name: installing-and-configuring-hermes
description: Use when installing, updating, or configuring Hermes Agent, setting main or auxiliary models, adding LLM providers or local models, configuring 1Password/Bitwarden/command secret sources, managing multi-agent profiles or managed/remote config, or importing setups from Claude Code, Codex, Cursor, or OpenClaw.
---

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
