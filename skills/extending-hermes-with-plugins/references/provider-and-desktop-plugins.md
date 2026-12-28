# Provider Plugins & Desktop Plugin SDK Reference

## Contents
- Pluggable Backend Interfaces (Python)
- Model Provider Plugins (`kind: model-provider`)
- Memory, Context Engine, Terminal, and Delegation Providers
- Desktop Plugin SDK (`@hermes/plugin-sdk`) Contract & Areas

## Pluggable Backend Interfaces (Python)

Use `hermes_sdk.providers` + `plugin.provider(instance)` (or `plugin.memory(factory)` / `plugin.model_provider(factory)` / `plugin.platform(Platform(...))`) for all new provider/platform plugins:
- **Model provider** (`ModelProvider` / `ProviderProfile`, `kind: model-provider`)
- **Memory provider** (`MemoryProvider`, selected via `memory.provider` — single active provider)
- **Context engine** (`ContextEngine`, selected via `context.engine` — single active engine, default `"compressor"`)
- **Terminal environment** (`TerminalEnvironmentProvider`, selected via `terminal.backend` — cannot shadow built-ins `local`, `docker`, `modal`, `managed_modal`, `daytona`, `vercel_sandbox`, `ssh`; `ScriptBackend` is in-process only)
- **Delegation provider** (`DelegationProvider`, selected via `delegation.backend` — routes `delegate_task` tasks; fails closed if missing/unavailable; changing `delegation.backend` does not affect active sessions—use `/delegation <name> --now` or start a new session)
- **Gateway platform adapter** (`hermes_sdk.platform.Platform` via `plugin.platform(Platform(...))`, in-process only—not `plugin.provider`)
- **Other SDK providers:** Browser (`BrowserPageBackend`, in-process only), Computer Use (`ComputerUseProvider`, in-process only), Secret source, Web search / Image gen / Video gen / TTS / Transcription providers.
- **Non-SDK native registration APIs:** Browser Vault `LoginBackend` (`ctx.register_login_backend`, in-process only, verified/official tier) and `SkillCatalogProvider` (`ctx.register_skill_catalog`, supports `host` isolation).

## Model Provider Plugins (`kind: model-provider`)

Discovery order (per-agent home; user plugins override bundled plugins last-writer-wins):
1. Bundled `<repo>/plugins/model-providers/<name>/`
2. User `$HERMES_HOME/plugins/model-providers/<name>/` (picked up dynamically without restart)
3. Installed `$HERMES_HOME/plugins/<name>/` (only when `plugin.yaml` sets `kind: model-provider`)

Typed declaration example (`ApiEndpoint` or `ExternalProcess` using ACP by default):
```python
from hermes_sdk.models import ApiEndpoint, ExternalProcess
from hermes_sdk.providers import ModelProvider

# Or legacy/in-tree providers API:
# from providers import ApiEndpoint, ExternalProcess, ModelProvider
```
`ProviderProfile` auto-wires credential resolution, `--provider`, `/model`, `hermes model`, `hermes doctor`, `hermes setup`, URL reverse-mapping, and auxiliary defaults (`api_mode`: `chat_completions` | `codex_responses` | `anthropic_messages` | `bedrock_converse`).

## Memory, Context Engine, Terminal, and Delegation Providers

- **Memory provider rules:**
  - Discovery precedence is **earlier-wins** (Bundled → User → Project opt-in `HERMES_ENABLE_PROJECT_PLUGINS=1` → Entry point `hermes_agent.memory_providers`) so untrusted repos cannot shadow shipped memory providers.
  - `is_available()` must do **zero network calls**.
  - `initialize(session_id, **kwargs)` must accept `**kwargs`; skip automatic writes when `agent_context` is `"cron"`, `"subagent"`, or `"flush"` (except `on_pre_compress(require_checkpoint=True)` for `"flush"`).
- **Context engine rules:**
  - Required: `name`, `update_from_response(usage)`, `should_compress(prompt_tokens=None)`, `compress(messages, current_tokens=None, focus_topic=None, force=False, memory_context='')`.
  - Optional per-turn retrieval without abusing `compress()`: `select_context(...)` (request-only, never mutates persisted history) and `on_turn_complete(...)` / `on_turn_snapshot(turn)`.
  - Call `host.stock_compressor()` from `bind_host(host)` to reuse built-in compression instead of subclassing `ContextCompressor`; implement `clone_for_agent()` if holding locks/DB connections.
- **Terminal environment rules:**
  - Implement `HostSandbox.prefix(launch)` (host sandbox) or `ScriptBackend.start(request)` (separate filesystem); `create_environment` must accept `**kwargs`; `is_available()`/`probe()` must be fast and offline.

## Desktop Plugin SDK (`@hermes/plugin-sdk`) Contract & Areas

- **Delivery modes (same `HermesPlugin` contract, zero build step):**
  - Disk (app-level, all agents/machines): `$HERMES_HOME/desktop-plugins/<id>/plugin.js`
  - Unified agent+UI package: `$HERMES_HOME/plugins/<id>/desktop/plugin.js`
  - **Browser Webapp nuance:** Does not auto-reload edited `plugin.js` (`⌘K → Reload desktop plugins`) and lacks `ctx.files`.
- **No JSX syntax in disk files:** Loaded uncompiled as plain ESM—use `jsx()`/`jsxs()` from `react/jsx-runtime` or `defineStatus()` from `@hermes/plugin-sdk/status`.
- **Two shells (Classic & Redesign):** Never branch on shell type—core places contributions automatically (`sidebar.nav` renders as a sidebar row in Classic and a 60px rail button in Redesign; size `routes` roots with `h-full`, not `flex-1 min-h-0`). Inspect theme tokens live via `⌘K → Design system` (`/design-system`).
- **Key `PluginContext` capabilities:**
  - `ctx.register(contribution)` / `registerMany` / `registerSettingsPage` (auto-namespaced `<id>:<localId>`, returns disposer)
  - `host.state.*` (readonly nanostore atoms via `useValue(...)`), `host.request(method, params)` (gateway JSON-RPC), `host.notify(...)`
  - `ctx.rest(path, opts)` / `ctx.socket(path, onMsg)` → scoped `/api/plugins/<id>` backend namespace (shared with optional `plugin_api.py`; `ctx.socket` is a no-op on OAuth remotes—always provide a `ctx.rest`/React Query polling fallback)
  - `ctx.onEvent(type, fn)` / `ctx.onRequest(name, fn)` (answers Python plugin's `ctx.request_client`)
  - `ctx.preview` (requires declaring `capabilities: ['preview.executeJavaScript']` + per-origin user consent)
  - `captureGatewayFileDownload()` (safe authenticated streaming download preserving host/agent scope)
- **Contribution areas:** `panes`, `routes`, `sidebar.nav`, `titleBar.left|center|right`, `statusBar.left|right` (in Redesign: shown inside rail's System popover in Advanced mode), `palette`, `keybinds`, `themes`, `composer.*`, `transcript.*`, `kanban.card.badges`, `chat.empty|overlay`.
