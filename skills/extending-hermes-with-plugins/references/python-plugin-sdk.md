# Python Plugin SDK (`hermes_sdk`), Middleware, Services, and Subagent Lifecycle Reference

## Contents
- `hermes_sdk` Submodules & Validation
- Hooks vs Middleware Decision Matrix
- `Services` Boundaries & Host Isolation Rules
- Public Subagent Lifecycle API (`agent.subagent_lifecycle`)
- Observer Hooks & Correlation IDs
- Legacy `register(ctx)` Migration & Catalog Submission

## `hermes_sdk` Submodules & Validation

Requires Hermes Agent `>= 1.1.0` (`hermes_sdk.API_VERSION == "0.1.0-beta"`). Public submodules:
`hermes_sdk`, `hermes_sdk.commands`, `hermes_sdk.context`, `hermes_sdk.gemini`, `hermes_sdk.hooks`, `hermes_sdk.memory`, `hermes_sdk.middleware`, `hermes_sdk.models`, `hermes_sdk.platform`, `hermes_sdk.providers`, `hermes_sdk.services`, `hermes_sdk.surface`, `hermes_sdk.terminal`, `hermes_sdk.testing`.

- `hermes plugins manifest <dir>` syncs `provides_tools`, `provides_hooks`, `provides_middleware` into `plugin.yaml`.
- `hermes plugins validate <dir> --require-sdk` fails on any non-`hermes_sdk` Hermes import (including helpers, fallback branches, and `TYPE_CHECKING` imports in SDK mode). Ordinary `hermes plugins validate <dir>` checks against `hermes_cli/data/plugin_api.json` for legacy `register(ctx)` plugins.

## Hooks vs Middleware Decision Matrix

| Goal | Declaration | Return Type |
|---|---|---|
| Replace full tool args before schema validation | `@plugin.middleware(middleware.tool_request)` | `middleware.ReplaceArgs(...)` or `None` |
| Patch specific tool arguments | `@plugin.on(tool.edit_args)` | `ModifyArgs({...})` (from `hermes_sdk.hooks`) |
| Read-only tool observation (never vetoes) | `@plugin.on(tool.observe_call)` | `None` |
| Block or require approval after validation | `@plugin.on(tool.before_call)` | `ToolBlock(...)`, `RequestApproval(...)` (from `hermes_sdk.hooks`), or `None` (block beats approval) |
| Wrap checked tool execution | `@plugin.middleware(middleware.tool_execution)` | Forward `next_call()` once or `middleware.Return(...)` |
| Edit/block outbound LLM request or effort | `@plugin.middleware(middleware.llm_request)` | `middleware.ReplaceRequest(event.request, reasoning=middleware.EffortEdit("high"))` or `middleware.BlockRequest(message=...)` |
| Observe LLM attempt | `@plugin.middleware(middleware.llm_execution)` | Must return exact `Forward` from `next_call()` |
| Rewrite final assistant text | `@plugin.on(model.output, hold_stream=True)` | Replacement `str` or `None` |

- Event payloads must be finite JSON (<=64 nesting depth, <=1M values).
- Under `hold_stream=True`, SDK transforms chain sequentially; failure withholds the reply rather than leaking an unredacted response.

## `Services` Boundaries & Host Isolation Rules

Keep per-activation state inside `@plugin.setup` (never module globals) and pass JSON-serializable defaults (`None`, not `object()` sentinels) to `services.state.get()` / `services.settings.get()` so `plugins.isolation: host` works cleanly:

- `services.settings`: reads `plugins.entries.<id>.settings` → `config` → `plugins.<id>`; writes to first location only.
- `services.secrets.get(name)` / `set(name, val)`: restricted to declared `requires_env` and `optional_env` names; respects admin pins.
- `services.llm.complete(messages, task=..., purpose=..., temperature=..., timeout=...)` / `acomplete(...)` return `str` directly (do NOT access `.text`); use `structured(...)` / `astructured(...)` for `Completion` (`complete_structured` is legacy `ctx.llm` only). Host-owned credentials, fail-closed trust gate (cannot override user's provider/model unless operator opted in).
- `services.sessions`: list/search/read messages in serving profile; deletion refuses busy sessions.
- `services.tools.call(name, args)` / `services.mcp.call(server, tool, args)` (requires server in plugin's `mcp_allowlist`).
- `services.cron.create(schedule, prompt)`: scoped strictly to this plugin's own cron jobs.
- `services.http.request`: host-validated destinations + declared auth (non-OAuth requests never follow redirects and refuse responses `>10 MiB`).
- `services.data_dir` / `services.media_dir("audio")` (emit `MEDIA:<path>` to deliver files) / `services.state` (JSON KV store).

## Public Subagent Lifecycle API (`agent.subagent_lifecycle`)

Outside `hermes_sdk` (not deprecated; works under `plugins.isolation: host`). Launches child sessions inside an active agent turn (fails closed outside an active turn with `No active Hermes parent session`):

```python
from agent.subagent_lifecycle import SubagentLaunchRequest

def launch_review(ctx):
    service = ctx.subagent_lifecycle
    handle = service.launch(SubagentLaunchRequest(
        goal="Review change for regressions.",
        context="Inspect current repo only.",
        role="leaf",
        correlation_id="review-42",
        allowed_toolsets=("file",),
    ))
    if service.wait(handle, timeout_seconds=2).timed_out:
        return handle.to_dict()
    return service.result(handle)
```
- Handle operations: `status`, `wait`, `cancel` (cooperative), `steer`, `result` (immutable, <=32k chars), `reconnect` (returns `RECONNECT_UNAVAILABLE` across restarts).
- Fail-closed: cannot broaden parent toolsets; unknown/forged handles return `UNKNOWN`/`UNKNOWN_HANDLE`.

## Observer Hooks & Correlation IDs

Every observer hook payload carries `telemetry_schema_version = "hermes.observer.v1"` and stable correlation IDs (`session_id`, `task_id`, `turn_id`, `api_request_id`, `api_call_count`, `tool_call_id`, `parent_session_id`/`child_session_id`).
- Session lifecycle: `on_session_start`, `on_session_end` (turn-scoped; always carries `failure_class`, `failure_retryable`, `failure_resets_at`, `failure_attempts`), `on_session_finalize`, `on_session_reset`, `on_session_delete`.
- Accept `**kwargs` in callbacks for forward compatibility; observer callbacks are fail-open.

## Legacy `register(ctx)` Migration & Catalog Submission

- Legacy `ctx.llm`, `ctx.register_memory_provider`, `ctx.register_context_engine`, `ctx.register_terminal_environment_provider`, `ctx.register_delegation_provider`, and `hermes_state.SessionDB` (removed no earlier than `v1.3.0`; use `persistence_assembly.Persistence` or `services.sessions`) are deprecated for new plugins.
- Plugin Catalog admission **enforces**: valid `plugin.yaml`, `hermes plugins validate --install-deps` (`--require-sdk` after grace period), 40-char git SHA pins, no self-updaters or unscannable binaries, and declared Python deps in `pyproject.toml` (installed by PM—never invoke `pip` at runtime). **Recommended authoring checks:** offline unit tests (`hermes_sdk.testing`) and clean behavior under both `in_process` and `host` isolation. (Note: `application-declarations` loader integration is not auto-read yet.)
