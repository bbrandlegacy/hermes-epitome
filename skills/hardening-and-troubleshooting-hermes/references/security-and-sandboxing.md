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
- **Preapproved-only chat (`/approvals preapproved`):** Instantly refuses any command/tool/MCP prompt in one chat without changing `config.yaml`; rejected by TUI & Desktop pickers and cannot be activated while YOLO is on.
- **Unattended & `approvals.tools` nuances:** `cron_mode`, `single_query_mode`, and `unattended_mode: deny` also block unattended remote repo writes (`gh pr merge`, `gh release create/delete/edit`, `gh api` mutations, `git push` to `main`/`master`/`--all`/`--mirror`). Human-invoked `hermes -z` auto-approves flagged commands (except hardline & `approvals.deny`), whereas agent-spawned `hermes -z`/`-q` obeys `single_query_mode: deny`. `approvals.tools` `ask` rules fire even under `--yolo`/`/yolo`/`approvals.mode: off` and fail closed headless.
- **Supervised-gateway guard (`HERMES_SUPERVISED_CHILD`):** Blocks gateway self-restarts, interpreter-wide kills (`pkill python`, `taskkill /IM python.exe`), and macOS `launchctl submit|bootstrap` from inside the terminal tool. Use `process(action="kill")` or explicit PIDs instead.

- **Container backend nuance:** Container backends (`docker`, `modal`, `daytona`, `vercel_sandbox`, `singularity`) skip `smart`/`manual` dangerous-command approval checks—only `approvals.deny` still applies. On Docker Desktop, containers can still reach host loopback unless `terminal.docker_network: false`.

## File-Write Sandbox & Sensitive Path Protection

- **Hard-blocked (read + write):** OS credential stores (`~/.ssh/*` private keys/`authorized_keys`/etc.—**except** `~/.ssh/config`, which is **approval-gated**—plus `~/.aws/`, `~/.kube/`, `/etc/sudoers`, `~/.netrc`) and Hermes secret stores (`.env`, `vault/`, `pairing/`, `mcp-tokens/`, `browser-profile/`, `.anthropic_oauth.json`, `auth/google_oauth.json`).
- **Read-denied but writable** (agent can create/edit them, cannot read values back): Hermes `auth.json`, `config.yaml`, `webhook_subscriptions.json`, and project `.env`/`.env.local`/`.env.production`/`.envrc`.
- Restrict all writes to approved directory prefixes via `HERMES_WRITE_SAFE_ROOT`:
  ```bash
  export HERMES_WRITE_SAFE_ROOT=/path/to/project:/home/you/.hermes
  ```
  **Caution:** Always include your `HERMES_HOME` alongside the project directory so cron, skills, and Hermes state remain writable. Remember: file-write guards apply to `write_file`/`patch` (not arbitrary shell commands on `terminal.backend: local`). For adversarial containment, use an isolated terminal backend.

## Terminal Backends & Docker Network Egress Isolation

Built-in `terminal.backend` values: `local`, `docker`, `ssh` (`TERMINAL_SSH_HOST`, `TERMINAL_SSH_USER`, `TERMINAL_SSH_KEY`), `modal`, `daytona`, `vercel_sandbox` (plus plugins like Singularity/Apptainer).
- Docker containers drop Linux capabilities, set `no-new-privileges`, bound PIDs, and cap tmpfs.
- **Docker Compose egress segmentation (for Hermes-in-Docker Compose deployments, distinct from host-side `iron-proxy`):** Replace `network_mode: host` with two networks—`internal` (`internal: true`, no internet) for agent + dashboard, and `egress` for a Squid allowlist proxy, with `gateway` dual-homed on both networks. Set **both** `HTTP_PROXY` and `HTTPS_PROXY` to `http://egress-proxy:3128` plus `NO_PROXY`, allowlisting only LLM API + messaging domains via `http_access allow CONNECT allowed_hosts` and `http_access deny all`.

## `iron-proxy` Egress Firewall Details

- Files under `~/.hermes/proxy/`: `ca.crt` (mounted into Docker at `/etc/ssl/certs/hermes-egress-ca.crt`), `proxy.yaml`, `mappings.json`. After editing `extra_allowed_hosts`, run `hermes egress setup` and `reload`/`restart`.
- Auto-exported inside Docker: `HTTPS_PROXY`, `HTTP_PROXY`, `REQUESTS_CA_BUNDLE`, `SSL_CERT_FILE`, `CURL_CA_BUNDLE`, `NODE_EXTRA_CA_CERTS`, `NODE_OPTIONS=--use-openssl-ca`, `--add-host=host.docker.internal:host-gateway`, plus provider env vars containing opaque tokens and `HERMES_PROXY_TOKEN_<ENV>` diagnostic aliases. (Under `enforce_on_docker: true`, `docker_env`/`docker_forward_env`/`docker_extra_args` overriding proxy/provider vars fail container start; Node.js code setting an explicit `ca` or opening raw sockets bypasses `HTTPS_PROXY`.)
- **Default SSRF deny CIDRs:** `127.0.0.0/8`, `::1/128`, `169.254.0.0/16` (cloud IMDS), `fe80::/10`, RFC1918 (`10/8`, `172.16/12`, `192.168/16`), `fc00::/7`, `::ffff:0:0/96`, `100.64.0.0/10`, `198.18.0.0/15`. Override via `proxy.upstream_deny_cidrs` (`[]` only for hermetic local tests).
- Never binds `0.0.0.0` (loopback on macOS/Win Docker Desktop; `docker0` bridge on Linux—on Linux `ufw`, allow `docker0` on both `tunnel_port` `9090` and `tunnel_port + 1` `9091`). Pins `metrics.listen: 127.0.0.1:0` so metrics never collide with `tunnel_port: 9090`.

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
