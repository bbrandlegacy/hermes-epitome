---
name: connecting-hermes-mcp-and-apis
description: Use when connecting external MCP servers to Hermes Agent, filtering MCP tools or reducing context bloat via Tool Search, or driving Hermes programmatically via ACP, the OpenAI-compatible API server, Subscription Proxy, Gateway JSON-RPC, Python AIAgent library, or NeMo Relay tracing.
---

# Connecting Hermes: MCP Servers & Programmatic Protocols

## Configuring External MCP Servers (`config.yaml`)

Hermes acts as an MCP client supporting stdio, Streamable HTTP (default), and SSE transports, plus OAuth 2.1 PKCE, mTLS, lazy schema caching, trust tiers, and per-chat spend limits. Cursor/Claude env refs (`${VAR}`, `${env:VAR}`) and context vars (`${workspaceFolder}`, `${userHome}`, `${/}`) work unchanged:

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "${env:GITHUB_TOKEN}"
    lazy: true                          # Register from cached schemas; spawn on first tool call
    trust: full                         # full (default) | untrusted (prompts before every call)
    tools:
      include: [create_issue, list_issues, "get_*"]   # Exact names or fnmatch globs; wins over exclude
      exclude: []                                      # Ignored if include is set
      resources: false                                 # Disable list_resources / read_resource wrappers
      prompts: false                                   # Disable list_prompts / get_prompt wrappers

  remote_api:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer ${MCP_TOKEN}"             # Fails closed if MCP_TOKEN unset
    auth: oauth                                        # Optional OAuth 2.1 PKCE
    spend_limit: 50                                    # Per-chat cap (asks even under --yolo / trust: full)
    cost_unit: credits
    tool_costs:
      render_video: { credits: [2, 5], note: "per clip" }
```

Each enabled server dynamically creates toolset `mcp-<server>` (alias `<server>`). In `platform_toolsets.<p>`, omit MCP names to include all servers, name specific servers to restrict, or pass `no_mcp` to exclude all.

## Preventing Tool Schema Context Bloat (`Tool Search`)

**Tool Search** is **ON by default** (`tools.tool_search.enabled: auto`) and replaces MCP, non-core plugin, and curated cold built-in tool schemas with 3 bridge tools (`tool_search`, `tool_describe`, `tool_call` — unwrapping hooks/approvals onto the real underlying tool):

```yaml
tools:
  tool_search:
    enabled: auto          # auto (currently alias of on) | on | off
    threshold_pct: 5       # Listing budget % of model context window
    listing: auto          # Compact per-server manifest; degrades per oversized server to summary line
    listing_max_tokens: 4000
    search_default_limit: 5
    max_search_limit: 25
    # defer: []            # Uncomment to force every tool eager (replaces curated cold built-in list)
```

- **Tiered disclosure:** Small catalogs show a grouped name + ≤60-char description manifest (so the model skips `tool_search` and jumps straight to `tool_describe`); huge servers (e.g., 3,300-tool flat APIs) automatically collapse to a one-line server summary without degrading small sibling servers.
- Also bridges Nous-managed remote **connectors** (`connectors__<app>__<tool>`); disable via `tools.connectors.enabled: false`.

## Choosing a Programmatic Protocol to Drive Hermes

Hermes ships **5 programmatic entrypoints** (3 external protocols + in-process Python library driving `AIAgent`, plus the raw Subscription Proxy):

| Integration Surface | Wire / Transport | Use When | Command / Entrypoint |
|---|---|---|---|
| **ACP** (Agent Client Protocol) | JSON-RPC 2.0 over stdio | IDE plugins (VS Code, Zed, JetBrains, Buzz ACP) | `hermes acp` (`--check`, `--setup`) |
| **TUI Gateway JSON-RPC** | WebSocket (`/api/ws`, `hermes-gateway-v1`) or stdio | Custom rich UIs needing sessions, approvals, streaming, slash commands, plugin RPCs | `hermes gateway attach --json [--start\|--recover]` + `@hermes/shared/gateway-client` |
| **API Server** (`:8642`) | HTTP + SSE (`/v1/chat/completions`, `/v1/responses`, `/v1/runs`) | OpenAI-compatible frontends (Open WebUI, LobeChat, LibreChat) calling **Hermes with tools** | `API_SERVER_ENABLED=true`, `API_SERVER_KEY=...` + `hermes gateway` |
| **Python Library** | In-process Python (`from run_agent import AIAgent`) | Embedding Hermes inside Python scripts, services, or `batch_runner.py` | Activate PM checkout (`source ./activate`), instantiate `AIAgent(quiet_mode=True)` |
| **Subscription Proxy** (`:8645`) | HTTP (`/v1/chat/completions`, `/v1/embeddings`, `/v1/models`) | Letting external apps (OpenViking, Karakeep, Open WebUI) use your **raw Nous/xAI subscription** without Hermes tools | `hermes proxy start` (token in `~/.hermes/proxy_token`) |

## API Server vs Subscription Proxy Quick Check

- Want **Hermes the agent** (terminal, files, memory, skills, MCP running on the API server host)? Enable **API Server** (`:8642`, model `"hermes-agent"` or profile name). Supports `Idempotency-Key`, `X-Hermes-Session-Id`, `X-Hermes-Session-Key`, and inline images.
- Want **raw model inference** billed to your Nous Portal / xAI OAuth subscription? Run **Subscription Proxy** (`hermes proxy start`, `:8645`, bearer token from `~/.hermes/proxy_token` or `HERMES_PROXY_TOKEN`).

## Deep References

- **Complete MCP keys (`protocol`, `single_instance`, `keepalive_interval`, `elicitation`, `events`, TLS/mTLS, OAuth over SSH):** Read [references/mcp-configuration.md](references/mcp-configuration.md)
- **Concrete ACP, Gateway JSON-RPC (`@hermes/shared/gateway-client`), API Server, Python `AIAgent`, and NeMo Relay observability specs:** Read [references/programmatic-protocols.md](references/programmatic-protocols.md)
