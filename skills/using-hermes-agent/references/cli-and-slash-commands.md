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
