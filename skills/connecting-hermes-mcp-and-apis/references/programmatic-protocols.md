# Programmatic Protocols: ACP, Gateway JSON-RPC, API Server, Python Library, NeMo Relay

## Contents
- ACP (Agent Client Protocol)
- TUI Gateway JSON-RPC (`hermes-gateway-v1`)
- OpenAI-Compatible API Server (`:8642`)
- Subscription Proxy (`:8645`)
- Python Library (`AIAgent`)
- NeMo Relay Observability & Middleware

## ACP (Agent Client Protocol)

```bash
hermes acp          # Serve ACP JSON-RPC 2.0 on stdio (VS Code, Zed, JetBrains, Buzz ACP)
hermes acp --check  # Verify ACP dependencies and adapter imports
hermes acp --setup  # Interactive provider/model setup for ACP terminal auth
```
- Uses the `hermes-acp` toolset (drops `clarify`, `cronjob`, `image_generate`, `text_to_speech`, `computer_use`, `kanban`).
- Note: ACP does not currently implement `/goal`.

## TUI Gateway JSON-RPC (`hermes-gateway-v1`)

Powers the Ink TUI, Hermes Desktop, and custom hosts over WebSocket (`/api/ws` with single-use ticket) or stdio (`tui_gateway/entry.py`). Node frontends use `@hermes/shared/gateway-client`:

```ts
import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import { GatewayClient } from '@hermes/shared/gateway-client'

const gw = new GatewayClient({
  connect: async (start, recover) => {
    const flags = start ? ['--start'] : recover ? ['--recover'] : []
    const { stdout } = await promisify(execFile)('hermes', ['gateway', 'attach', '--json', ...flags])
    const { url, protocols, endpoint } = JSON.parse(stdout)
    return { url, protocols, profile_id: endpoint.profile_id, instance_id: endpoint.instance_id }
  },
  source: 'tui',
  client: { name: 'my-client', version: '1.0.0' }
})
gw.on('event', (ev) => { /* handle AnyGatewayEvent */ })
gw.start()
const session = await gw.request('session.create', {})
```

Key gateway RPC families:
- Lifecycle: `runtime.describe`, `session.create` (validates `model`/`provider` offline; refuses mismatched pairs with `-32602`), `session.list` (`picker: true`, `scope: "stored"`, cursor pagination), `session.transcript` (cursor-paged across compactions), `session.resume`, `session.detach`, `session.mutate` (`reset` / `branch` — use instead of submitting `/new` or `/branch` inside `prompt.submit`), `session.interrupt`, `session.steer`.
- Prompts & rewind: `prompt.submit` (rewind requires explicit `confirm_truncate: true` + `truncate_before_row_id` or `truncate_before_user_ordinal`, plus `confirm_empty_truncate: true` when cutting at ordinal `0`; re-inserted kept rows get new IDs—rebind cached IDs from `survivor_user_row_ids` or subsequent rewinds fail with `4018`), `prompt.cancel`, `prompt.btw`.
- **Mandatory capability handshake:** Custom WebSocket clients MUST call `client.capabilities` with `{"server_requests": true}` after `gateway.ready`, or the gateway immediately fails all `approval`/`clarify`/`sudo`/`secret` server→client requests.
- Tools, rollback, subagents, plugins: `approval.respond`, `rollback.list|diff|restore`, `subagent.list|steer|interrupt|tail`, `plugin.<plugin_id>.<name>` (when `plugin-rpc-v1` capability is advertised).
- **Do not call refused legacy methods on shared gateway:** `session.activate`, `session.close`, `session.delete`, `session.branch`, `session.compress`, `session.undo` return `-32601` (use `session.resume`, `session.detach`, `session.mutate`, `prompt.submit`).

## OpenAI-Compatible API Server (`:8642`)

Runs full `AIAgent` (tool calls execute **on the API-server host**). Enable in `~/.hermes/.env` (or `hermes config set`) and restart `hermes gateway`:

```bash
hermes config set API_SERVER_ENABLED true
hermes config set API_SERVER_KEY your-secret-key
# Optional for direct browser callers only (not needed for Open WebUI server-to-server):
# API_SERVER_CORS_ORIGINS=http://localhost:3000
hermes gateway restart
```

- Endpoints: `GET /health`, `GET /v1/models`, `POST /v1/chat/completions` (default/stateless, or stateful via `X-Hermes-Session-Id`), `POST /v1/responses` (experimental, `previous_response_id` + `X-Hermes-Session-Key`), `POST /v1/runs` (+ `POST /v1/runs/{id}/approval` for interactive approvals).
- **Idempotency:** `Idempotency-Key` header deduplicates exact retries in canonical mode; mismatched identity returns HTTP `409 admission_conflict` on `/v1/chat/completions` and `/v1/responses` (or terminal SSE error chunk on streaming Chat Completions), and HTTP `409 idempotency_key_conflict` on `POST /v1/runs`.
- **Model override & profile auth traps:** Sending `model` without `provider` on `/v1/chat/completions` or `/v1/responses` is silently ignored (uses gateway default) unless `gateway.platforms.api_server.direct_model_requests: true`. Under `gateway.multiplex_profiles`, `/p/<profile>/v1/...` rejects the default agent's key (`401`) and fails closed unless that profile defines its own `API_SERVER_KEY`.
- **Iteration cap:** Exhausting `agent.max_turns` returns usable wrap-up text with `finish_reason: "length"` + `hermes.error_code: "iteration_budget_exhausted"` (or `status: "incomplete"` on Responses).
- **Open WebUI (Docker):** Point `OPENAI_API_BASE_URL=http://host.docker.internal:8642/v1` + `OPENAI_API_KEY=<API_SERVER_KEY>` + `--add-host=host.docker.internal:host-gateway` + `ENABLE_OLLAMA_API=false`.

## Subscription Proxy (`:8645`)

Raw LLM passthrough attaching auto-refreshed OAuth tokens (currently `nous` and `xai` via `hermes proxy providers`):
```bash
hermes proxy start              # Binds 127.0.0.1:8645/v1; mints/reuses 0600 ~/.hermes/proxy_token
hermes proxy status             # Verify bearer expiry
```
- Allowed paths only: `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/models` (others return 404).
- Override token via `HERMES_PROXY_TOKEN` in `.env`. Wildcard `--host 0.0.0.0` blocks browser requests (`Origin`/`Sec-Fetch-Site`); put behind VPN/TLS proxy if exposing beyond loopback.

## Python Library (`AIAgent`)

Hermes does **not** publish a supported PyPI wheel. Run from a PM-prepared source checkout (`git clone https://github.com/NousResearch/hermes-agent.git && cd hermes-agent && source ./activate`):

```python
from run_agent import AIAgent

agent = AIAgent(
    model="anthropic/claude-sonnet-4.6",
    enabled_toolsets=["web", "file"],     # or disabled_toolsets=["terminal"]
    ephemeral_system_prompt="Be concise.", # Not written to trajectory_samples.jsonl
    save_trajectories=False,               # True saves ShareGPT JSONL
    quiet_mode=True,                       # Always True when embedding (suppresses CLI spinners)
    max_iterations=30,                     # Always set explicitly (default is sys.maxsize!)
    # skip_context_files=True, skip_memory=True  # Recommended for stateless embeds
)

# Simple one-shot string:
reply = agent.chat("Summarize README.md")

# Multi-turn control (pass previous result["messages"] back; never mutated in place):
r1 = agent.run_conversation("My name is Alice", task_id="task-1")
r2 = agent.run_conversation("What's my name?", conversation_history=r1["messages"])
print(r2["final_response"])
```
For parallel batch jobs, create one fresh `AIAgent` per thread/worker or run `python batch_runner.py --dataset_file=data/prompts.jsonl --batch_size=10 --run_name=my_run` (writes `data/<run_name>/trajectories.jsonl`).

## NeMo Relay Observability & Middleware

Built directly into Hermes (`nemo-relay>=1.0,<2` on Python 3.14; macOS arm64, Linux x64/arm64, Windows x64/arm64—not Intel Mac or Termux). Records `hermes.session`, `hermes.turn`, `hermes.logical_llm_call`, tools, and delegated children without a separate daemon; also runs sync/async request/tool middleware.

- Formats: **ATOF** (incremental JSONL events), **ATIF** (completed JSON trajectory), **OpenTelemetry / OTLP** (e.g., Arize Phoenix OpenInference).
- Activate with `export HERMES_NEMO_RELAY_PLUGINS_TOML="$PWD/relay-plugins.toml"` (treat output files as sensitive; `OTEL_SDK_DISABLED=true` disables OTLP only).
