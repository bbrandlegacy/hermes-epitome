---
name: automating-hermes-workflows
description: Use when configuring Hermes toolsets, persistent memory or external memory providers, managing or authoring skills and Curator, scheduling LLM or script-only (--no-agent) cron jobs, running /loop or /goal sessions, delegating subagents via delegate_task, coordinating multi-agent Kanban boards, or configuring event hooks and media tools.
---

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
