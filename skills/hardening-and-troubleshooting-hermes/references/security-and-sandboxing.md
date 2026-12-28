# Security, Sandboxing, Egress Isolation, and Credential Vault Reference

## Contents
- Command Approval Policy & Hardline Blocklist
- File-Write Sandbox & Sensitive Path Protection
- Terminal Backends & Docker Network Egress Isolation
- `iron-proxy` Egress Firewall Details
- Browser Credential Vault (`hermes vault`)

## Command Approval Policy & Hardline Blocklist

```yaml
# ~/.hermes/config.yaml — cautious work-machine baseline
approvals:
  mode: manual                     # smart (default) | manual | off
  timeout: 300                     # Fail-closed: timeout = denied
  cron_mode: deny                  # deny | approve (stacked contexts: any deny wins)
  single_query_mode: deny          # For `hermes chat -q`
  unattended_mode: deny            # For webhooks, API server, Kanban/async wakes
  approvers: ["*"]                 # Narrow to specific user IDs in shared chats
  approvers_only: false            # True = requester cannot self-approve
  shared_chat_always: false        # Prevents "Always Allow" writes from shared chats
  mcp_reload_confirm: true
  destructive_slash_confirm: true
  deny:                            # Unconditional fnmatch globs — survive even --yolo / mode: off!
    - "git push --force*"
    - "*curl*|*sh*"
    - "dd if=* of=/dev/*"
security:
  redact_secrets: true             # Default on
```

- **Hardline blocklist (always-on floor):** Blocks `rm -rf /`, fork bombs, `mkfs.*` on mounted root, `dd` to `/dev/sd*`, Windows `format C:`/`Clear-Disk`/`Restart-Computer`, and pipe-to-shell at rootfs regardless of `--yolo`, `approvals.mode: off`, or allowlists.
- **Always-prompting `osascript`:** Even in `smart` mode, destructive/opaque `osascript` always escalates to manual approval.
- **Preapproved-only chat (`/approvals preapproved`):** Instantly refuses any command/tool/MCP prompt in one chat without changing `config.yaml`; cannot be activated while YOLO is on.
- **Supervised-gateway guard (`HERMES_SUPERVISED_CHILD`):** Blocks gateway self-restarts, interpreter-wide kills (`pkill python`, `taskkill /IM python.exe`), and macOS `launchctl submit|bootstrap` from inside the terminal tool. Use `process(action="kill")` or explicit PIDs instead.

## File-Write Sandbox & Sensitive Path Protection

- `write_file` and `patch` unconditionally block OS credential stores (`~/.ssh/`, `~/.aws/`, `~/.kube/`, `/etc/sudoers`, `~/.netrc`), Hermes credential stores (`auth.json`, `.env`, pairing data), and project secret files (`.env`, `.env.local`, `.envrc`).
- Restrict all writes to approved directory prefixes via `HERMES_WRITE_SAFE_ROOT`:
  ```bash
  export HERMES_WRITE_SAFE_ROOT=/path/to/project:/home/you/.hermes
  ```
  **Caution:** Always include your `HERMES_HOME` alongside the project directory so cron, skills, and Hermes state remain writable. Remember: file-write guards apply to `write_file`/`patch` (not arbitrary shell commands on `terminal.backend: local`). For adversarial containment, use an isolated terminal backend.

## Terminal Backends & Docker Network Egress Isolation

Built-in `terminal.backend` values: `local`, `docker`, `ssh` (`TERMINAL_SSH_HOST`, `TERMINAL_SSH_USER`, `TERMINAL_SSH_KEY`), `modal`, `daytona`, `vercel_sandbox` (plus plugins like Singularity/Apptainer).
- Docker containers drop Linux capabilities, set `no-new-privileges`, bound PIDs, and cap tmpfs.
- **Docker Compose egress segmentation:** Replace `network_mode: host` with two networks—`internal` (`internal: true`, no internet) for agent + dashboard, and `egress` for gateway + a Squid allowlist proxy (`HTTP_PROXY=http://egress-proxy:3128`, allowlisting only LLM API + messaging domains via `http_access allow CONNECT allowed_hosts` and `http_access deny all`).

## `iron-proxy` Egress Firewall Details

- Files under `~/.hermes/proxy/`: `ca.crt` (mounted into Docker at `/etc/ssl/certs/hermes-egress-ca.crt`), `proxy.yaml`, `mappings.json`.
- Auto-exported inside Docker: `HTTPS_PROXY`, `HTTP_PROXY`, `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `NODE_EXTRA_CA_CERTS`, `NODE_OPTIONS=--use-openssl-ca`, `--add-host=host.docker.internal:host-gateway`, plus provider env vars containing opaque tokens and `HERMES_PROXY_TOKEN_<ENV>` diagnostic aliases.
- **Default SSRF deny CIDRs:** `127.0.0.0/8`, `::1/128`, `169.254.0.0/16` (cloud IMDS), `fe80::/10`, RFC1918 (`10/8`, `172.16/12`, `192.168/16`), `fc00::/7`, `::ffff:0:0/96`, `100.64.0.0/10`, `198.18.0.0/15`. Override via `proxy.upstream_deny_cidrs` (`[]` only for hermetic local tests).
- Never binds `0.0.0.0` (loopback on macOS/Win Docker Desktop; `docker0` bridge on Linux). Pins `metrics.listen: 127.0.0.1:0` so metrics never collide with `tunnel_port: 9090`.

## Browser Credential Vault (`hermes vault`)

Lets the agent log into sites, fill addresses, and pay without ever seeing passwords or card numbers (values inject directly into browser form fields and are scrubbed from tool output/logs).
- **Card fills always prompt** (even under `--yolo`); headless cron/webhooks/API server are refused.
- Encrypted under `~/.hermes/vault/vault.json.enc`; key defaults to `vault.key` (`0600`) or migrate to OS Keychain:
  ```bash
  hermes vault list | add | rm <handle> | sources
  hermes vault key
  hermes vault key migrate --to keychain   # or --to file
  ```
- Supply-chain audit: run `hermes security audit` to scan the Python venv, plugin requirements, and pinned MCP servers against OSV.dev.
