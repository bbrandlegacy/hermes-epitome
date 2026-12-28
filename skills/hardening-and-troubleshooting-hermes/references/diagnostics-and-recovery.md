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
