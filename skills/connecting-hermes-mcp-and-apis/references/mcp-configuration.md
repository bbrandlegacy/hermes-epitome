# MCP Configuration, Security, and OAuth over SSH Reference

## Contents
- Full `mcp_servers.<name>` Key Reference
- Environment & Context Variable Interpolation
- Trust Tiers, Spend Limits, and Session Replay
- OAuth Over SSH & Managed Connectors

## Full `mcp_servers.<name>` Key Reference

| Key | Applies To | Default / Meaning |
|---|---|---|
| `command`, `args`, `env` | stdio | Launch executable, args list, subprocess env mapping |
| `url`, `headers` | HTTP/SSE | Remote MCP URL and headers |
| `transport` | HTTP | Streamable HTTP default; set `sse` for legacy SSE |
| `protocol` | both | `auto` (default: probes 2026-07-28 stateless `server/discover` then falls back to `initialize`), `stateless` (`modern`), or `legacy` (`handshake`) |
| `enabled` | both | `true`; `false` skips server completely |
| `timeout` / `connect_timeout` | both | Tool call timeout (`300`s) / initial connect (`60`s) |
| `lazy` | both | `false`; when `true`, registers tools from on-disk schema cache and spawns/connects only on first call (requires one initial live connect) |
| `supports_parallel_tool_calls` | both | `false`; opt-in concurrent calls per server (overlaps only on Streamable HTTP when **both** `sampling.enabled: false` and `elicitation.enabled: false`, which default to `true`; stdio/SSE always serialize) |
| `single_instance` | stdio | `false`; allows only one live child system-wide for single-writer datastores |
| `keepalive_interval` | both | Ping seconds (min 5s; HTTP default `180`, stdio off unless set) |
| `idle_timeout_seconds`, `max_lifetime_seconds` | stdio | Recycle stdio children after idle time or max age (`0` disables; also accepted under `lifecycle:`) |
| `ssl_verify`, `client_cert`, `client_key` | HTTP | `true` (system CAs), `false` (insecure), or PEM path; mTLS supports `"cert+key.pem"`, `[cert, key]`, or `[cert, key, password]` |
| `skip_preflight` | HTTP | `false`; bypasses HEAD/GET content-type preflight for valid servers returning non-MCP content types |
| `auth` | HTTP | Set `oauth` for OAuth 2.1 PKCE |
| `sampling` / `elicitation` | both | Server-initiated LLM requests / user-input forms (`elicitation.enabled: true`, `timeout: 300`; URL-mode declined) |
| `events` | both | `false`; experimental webhook-delivered MCP events (`list_event_types`, `subscribe_event`, `unsubscribe_event`; requires HTTPS `platforms.webhook.extra.public_url` + running gateway) |
| `trust` | both | `full` (default) or `untrusted` (unrecognized values fail closed to `untrusted`) |
| `tool_costs`, `spend_limit`, `cost_unit` | both | Per-tool costs (number, `[min, max]`, or `{credits, note}`), per-chat cap (`0` = unlimited), display unit (`credits`) |
| `tools` | both | `{ include: [...], exclude: [...], resources: true, prompts: true }`; `include` overrides `exclude` if both set |

## Environment & Context Variable Interpolation

- Env refs `${VAR}` and `${env:VAR}` resolve from the active agent's secret scope (`.env` + secret sources, then process env).
- **Safe optional stdio env:** A stdio `env` entry whose entire value is `"${UNSET_VAR}"` is omitted rather than passing a literal placeholder.
- **Fail-closed remote HTTP:** An unset `${VAR}` inside `url` or `headers` fails the connection with a clear diagnostic instead of sending a literal string and getting a confusing 401.
- **Context variables (case-sensitive):** `${userHome}`, `${workspaceFolder}`, `${workspaceFolderBasename}`, `${pathSeparator}` / `${/}`.

## Trust Tiers, Spend Limits, and Session Replay

- **`trust: untrusted`:** Prompts before every tool call (ignores server-declared `readOnlyHint: true`). Offers Allow Once, Session, or Always (`mcp:<server>/<tool>` in `command_allowlist`). Skipped by `--yolo`/`/yolo`/`approvals.mode: off`, **except** `spend_limit`, `elicitation`, and `events` subscriptions which ALWAYS prompt (and fail closed in headless cron/`chat -q`).
- **`trust: full`:** Only `readOnlyHint: true` tools transparently replay after an idle transport expiry; unannotated write-capable tools return `outcome_uncertain` so the agent verifies state before retrying.
- **Managing connections conversationally:** The `connections` toolset (`manage_connections`) lets the agent `display`/`status`/`connect`/`reconnect`/`rename` hosted Nous connectors (disconnects happen in the Portal) and `install`/`enable`/`disable`/`remove`/`authorize` plain `mcp_servers` (`mcp: true`) behind user approval cards.
- **Nous Portal Cloud MCP:** Connect Hermes to the Nous Portal MCP server to list, start, stop, and manage Hermes Cloud instances conversationally.

## OAuth Over SSH & Managed Connectors

When running Hermes on a remote server/container over SSH and completing browser OAuth (for MCP servers with `auth: oauth`, Spotify, etc.):
- Forward the local callback port over SSH (`ssh -L <port>:127.0.0.1:<port> user@host`) before triggering the login flow, or copy the callback URL/code back as prompted.
- **Auto-reload timeout trap:** Editing `~/.hermes/config.yaml` inside a running session triggers auto-reload with a 30s timeout (too short for interactive browser OAuth)—run `hermes mcp login <server>` from a fresh terminal instead.
- For **Nous Tool Gateway**, run `hermes setup --portal` once to replace separate search/image/TTS/browser API keys, or mix with personal backends via `hermes tools` (Modal is an optional add-on configured separately via `hermes setup terminal` or `terminal.backend: modal`).
