# Diagnostics, Recovery, and Troubleshooting Playbooks

## Contents
- `state.db` Sidecar Files & Post-Repair Verification
- Agent Quality Degradation Checklist
- Cron & Delivery Debugging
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

## Agent Quality Degradation Checklist

Run in order:
1. **Verify active model:** `/model` or `/status`. Remember plain `/model <name>` is session-only, while UI/config changes apply to new sessions only.
2. **Check context pressure:** `/usage` and `/context` (or `hermes prompt-size` offline). Run `/compress [here [N] | focus <topic>]` or `/new`.
3. **Check detected `context_length`:** Verify CLI startup line (`Context limit: ... tokens`). Explicitly pin `model.context_length` (or `providers.<name>.models.<m>.context_length` for Ollama `num_ctx`). Edits apply on next gateway message without restart.
4. **Frozen memory snapshot:** Mid-session `MEMORY.md`/`USER.md` saves write to disk immediately, enter the system prompt only on `/new`, `/compress`, or `hermes sessions refresh-prompts`.
5. **Bounded memory vs past chats:** Memory holds curated facts only (`hermes journey list`). Use `session_search` to retrieve past discussions or soft-archived pre-compaction turns.
6. **Skills & tools inventory:** `/skills`, `/reload skills`, `/tools list`, `/context all`.

## Cron & Delivery Debugging

1. `hermes cron list` — Check state (`[active]` vs `[paused]`/`[completed]`), `next_run` vs local `date`, and `last_error`.
2. Verify gateway running (`hermes gateway status`). `hermes cron tick` only triggers agent jobs while the gateway is live.
3. Check case-sensitive `deliver` target (`telegram`, `telegram:<chat_id>[:<topic_id>]`, `discord`, `slack`, `local`, `origin`, `homeassistant:<notify_target>`, etc.).
4. Check bot permissions (Telegram group admin, Slack `chat:write`, Discord channel send) and ensure job output is not strictly `[SILENT]`.

## Checkpoints & Maintenance Guards

- `hermes sessions optimize` and `hermes sessions optimize-storage` refuse to run while another process holds `state.db` (prevents retired-WAL incidents; `--dry-run` always allowed).
- `hermes checkpoints prune` cleans orphaned project entries (automatic background pruning skips orphan directories intentionally to avoid deleting snapshots of unmounted external volumes/VPN paths).
- Diagnostic dump for issue reports: `hermes doctor`, `hermes logs --level WARNING`, `hermes dump`.
