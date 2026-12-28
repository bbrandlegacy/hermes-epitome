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
