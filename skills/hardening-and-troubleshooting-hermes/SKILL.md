---
name: hardening-and-troubleshooting-hermes
description: Use when hardening Hermes Agent security (approvals, YOLO, deny globs, HERMES_WRITE_SAFE_ROOT, Docker/SSH sandboxes, iron-proxy egress firewall, Docker network isolation, Credential Vault, /rollback checkpoints) or diagnosing failures (agent feels dumber, state.db WAL lock or corrupt FTS5, cron not firing, gateway/OAuth issues).
---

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
