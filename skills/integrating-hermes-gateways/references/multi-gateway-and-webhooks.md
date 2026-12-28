# Multiplexing Gateways, Webhooks, A2A, Hermes Relay, and Webapp Auth

## Contents
- Multiplexing vs Standalone Multi-Agent Gateways
- Inbound Webhooks (`:8644`)
- Agent-to-Agent Protocol (`A2A` v1.0, `:9900`)
- Hermes Relay (External Platform Connectors)
- Webapp Authentication & Trusted Proxies (`:9120`)

## Multiplexing vs Standalone Multi-Agent Gateways

- **Default (multiplexed):** One host gateway started from the default agent (`hermes gateway start`) serves all non-standalone local profiles and ticks every local agent's cron store. (`gateway.multiplex_profiles: false` is retired and auto-rewritten to `true`; secondary `gateway start`/`install` refuses unless `--force` or per-agent `gateway.standalone: true`.) Gateway sessions never load repo-local `./.hermes/plugins/` even with `HERMES_ENABLE_PROJECT_PLUGINS=true`.
- **Migrate legacy per-profile gateways:** Run `hermes gateway migrate --multiplex --dry-run` (surfaces duplicate bot-token blockers before touching units), then `hermes gateway migrate --multiplex`.
- **Opt an agent out to its own gateway/port/sign-in:** Set `gateway.standalone: true` in that agent's `config.yaml`, then manage it with `hermes -p <name> gateway install|start|stop|status`.
- **Take over or force:** `hermes gateway run --replace` replaces the active owner; `hermes gateway stop --all` stops host plus leftover per-agent gateways.
- **Cross-machine agent DMs:** `hermes peer dm <peer>[/<agent>] "<message>"` connects registered peer Hermes gateways across machines.

## Inbound Webhooks (`:8644`)

Triggers agent runs from GitHub, GitLab, JIRA, Stripe, etc. with HMAC verification.

```bash
# ~/.hermes/.env
WEBHOOK_ENABLED=true
WEBHOOK_PORT=8644
WEBHOOK_SECRET=your-global-hmac-secret
```

- Health check: `curl http://localhost:8644/health` → `{"status": "ok", "platform": "webhook"}`.
- Endpoint format: `POST http://<host>:8644/webhooks/<route-name>`.
- Define routes statically under `platforms.webhook.extra.routes` in `config.yaml` or dynamically via `hermes webhook subscribe`.
- **Security default:** The `hermes-webhook` platform toolset restricts built-in tools to read-only safe tools (`web_search`, `web_extract`, `vision_analyze`, `clarify`) with no terminal/file/browser access unless explicitly widened, and `approvals.unattended_mode` defaults to `deny`. **Critical MCP caveat:** Every enabled MCP server IS still exposed to webhook runs by default unless explicitly excluded with `platform_toolsets: { webhook: [hermes-webhook, no_mcp] }` in `config.yaml` (and running `hermes tools enable/disable --platform webhook` silently strips `no_mcp`).

## Agent-to-Agent Protocol (`A2A` v1.0, `:9900`)

Bidirectional Linux Foundation A2A v1.0 support for cross-machine/cross-framework interop (other Hermes instances, LangChain, CrewAI, Google ADK, `a2a-sdk`). For same-machine multi-agent work, use `delegate_task` or Kanban instead.

```yaml
# ~/.hermes/config.yaml
gateway:
  platforms:
    a2a:
      enabled: true
      extra:
        port: 9900

a2a_agents:
  researcher:
    url: "http://research-box.local:9900"
    auth: { type: bearer, token: "..." }
    timeout: 120
    capabilities: [web_search, research]
```

- **Enable outbound client tools** (`a2a_discover`, `a2a_call`, `a2a_list`, `a2a_history`, `a2a_orchestrate` — off by default):
  `hermes tools enable a2a --platform cli` (or `telegram`, `a2a`).
- **Inbound endpoints:** `GET /.well-known/agent-card.json`, `POST /` (JSON-RPC 2.0: `SendMessage`, `SendStreamingMessage`, `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask`, push notifications).
- **Security invariants:**
  - Without a token, binds `127.0.0.1` only (and enforces same-OS-user on Linux; refuses browser-origin POSTs).
  - Remote access requires `A2A_HOST` + `A2A_PEER_TOKENS="alice:tok1,bob:tok2"` (preferred—isolates per-peer tasks/contexts) or `A2A_BEARER_TOKEN`.
  - **`A2A_ALLOWED_USERS` authorizes nobody**—use `A2A_TRUSTED_PEERS` (or `platforms.a2a.extra.allow_from` for plugin turns).
  - Verify peer Agent Card signatures via `A2A_TRUSTED_SIGNERS` (JWKS) + `A2A_REQUIRE_CARD_SIGNATURE=true`.
  - Anti-loop cap: `A2A_MAX_PINGPONG_TURNS` (default 5, max 20). Audit log: `~/.hermes/a2a_audit.jsonl`.

## Hermes Relay (External Platform Connectors)

Experimental connector architecture where an external service holds platform bot tokens (e.g., multi-tenant hosting) and connects to Hermes over authenticated `wss://` (loopback `ws://` only for local dev). Distinct from **NeMo Relay** (observability/middleware).

```bash
hermes gateway enroll --token <single-use-token> --connector-url wss://connector.example.com/relay
```
- Writes `GATEWAY_RELAY_ID`, `GATEWAY_RELAY_SECRET`, `GATEWAY_RELAY_DELIVERY_KEY` into `.env`.
- Disable even if deployment injects `GATEWAY_RELAY_URL`: set `platforms.relay.enabled: false` in `config.yaml`.

## Webapp Authentication & Trusted Proxies (`:9120`)

Loopback (`127.0.0.1` without `webapp.public_url`) uses a private one-use link. Any non-loopback `webapp.host` or non-loopback `webapp.public_url` **engages the fail-closed sign-in gate** (no `--insecure` flag exists; missing auth exits `78`):

1. **Nous Portal OAuth (recommended):** `hermes auth add nous && hermes webapp register --public-url https://hermes.example.com`.
2. **Self-hosted OIDC (PKCE S256):** Redirect URI `https://hermes.example.com/auth/callback`:
   ```yaml
   webapp: { enabled: true, host: 127.0.0.1, port: 9120, public_url: "https://hermes.example.com" }
   dashboard:
     oauth:
       provider: self-hosted
       self_hosted:
         issuer: "https://auth.example.com/application/o/hermes/"
         client_id: "hermes-webapp"
   ```
3. **Deployment session token:** Set `HERMES_DASHBOARD_SESSION_TOKEN` behind HTTPS (for Nix/headless remote Desktop).
4. **Basic username/password:** Isolated offline LAN last resort only—never internet-facing.

When your reverse proxy / `cloudflared` runs in another container or host, bind `--host 0.0.0.0` and declare `dashboard.trusted_proxies: ["172.20.0.5"]` (exact IP or bounded CIDR) so `X-Forwarded-Proto: https` is honored. Never place Cloudflare Access in front of Hermes Mobile/Desktop OAuth routes, and never use ephemeral `trycloudflare.com` quick tunnels (breaks OAuth callback registration).
