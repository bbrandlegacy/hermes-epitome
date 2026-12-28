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
