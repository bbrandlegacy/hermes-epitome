---
name: extending-hermes-with-plugins
description: Use when building Hermes Agent Python plugins (hermes_sdk, plugin.yaml, tools, hooks, middleware, services.llm, provider plugins for models/memory/context-engine/terminal/delegation/secrets), using the Public Subagent Lifecycle API, creating Hermes Desktop UI plugins (@hermes/plugin-sdk), or submitting to the Plugin Catalog.
---

# Extending Hermes with Plugins (Python SDK & Desktop SDK)

Hermes has **two current plugin SDKs** (do not confuse them, and do not target the deprecated legacy web dashboard `window.__HERMES_PLUGIN_SDK__`):

| Surface | Package / Module | Install Path | Build Step |
|---|---|---|---|
| **Python agent/gateway/CLI plugins** (v1.1.0+) | `hermes_sdk` (`API_VERSION = "0.1.0-beta"`) | `~/.hermes/plugins/<id>/` (`plugin.yaml` + `__init__.py`) | None |
| **Desktop + Webapp UI plugins** | `@hermes/plugin-sdk` (ESM) | `~/.hermes/desktop-plugins/<id>/plugin.js` (or unified `~/.hermes/plugins/<id>/desktop/plugin.js`) | None (uncompiled ESM; hot-reloads) |

## Modern Python Plugin (`hermes_sdk`)

For new Python plugins, **import only `hermes_sdk` and its public submodules**—do NOT use deprecated `register(ctx)` or `ctx.llm` unless using a surface explicitly outside the SDK (`agent.subagent_lifecycle`, `ctx.side_question`, `ctx.fork_session`).

```yaml
# ./reply-note/plugin.yaml
name: reply-note
version: 1.0.0
description: Attach a short note to the next reply and summarize via host LLM.
```

```python
# ./reply-note/__init__.py
from hermes_sdk import HookContext, ModelOutput, Plugin, ToolCall, ToolError, model

plugin = Plugin()
notes: dict[str, str] = {}

@plugin.tool
def attach_note(ctx: ToolCall, text: str) -> str:
    """Add text to the next reply in this chat."""
    if not text.strip():
        return ToolError("Note cannot be empty", {"reason": "empty_input"})
    # Host-owned LLM call (inherits user auth/model; complete() returns str directly):
    short = ctx.services.llm.complete(
        messages=[{"role": "user", "content": f"Shorten to <=6 words: {text}"}],
        purpose="reply-note.shorten",
        timeout=30,
    )
    notes[ctx.session_id] = short
    return f"Queued: {short}"

@plugin.on(model.output, hold_stream=True)
def append_note(ctx: HookContext, event: ModelOutput) -> str | None:
    note = notes.pop(event.session_id, None)
    return f"{event.response_text} ({note})" if note else None
```

### Manifest Sync & Strict SDK Validation (Required Workflow)

```bash
hermes plugins manifest ./reply-note                 # Updates provides_tools/hooks/middleware in plugin.yaml
hermes plugins manifest ./reply-note --check         # CI check for stale manifest
hermes plugins validate ./reply-note --require-sdk   # Rejects any Hermes import outside hermes_sdk
```
Always test your plugin under both `plugins.isolation: in_process` and `plugins.isolation: host` in disposable profiles.

### Key `hermes_sdk` Registration Decorators

- Tools & typed params: `@plugin.tool(toolset=..., available=check, summary=...)`, subclass `ToolParams` (Pydantic; rejects raw `bytes`—use base64 `str`; `ctx` is reserved).
- Hooks & middleware: `@plugin.on(tool.edit_args | tool.observe_call | tool.before_call | model.output)`, `@plugin.middleware(middleware.tool_request | tool_execution | llm_request | llm_execution)`.
- Lifecycle & services: `@plugin.setup` (`ctx.on_cleanup(...)`, `ctx.spawn(coro)`), `@plugin.idle_task("name", interval_hours=...)`, `ctx.services.{settings, secrets, llm, redaction, sessions, tools, mcp, cron, http, state, data_dir, media_dir}`.
- Commands, skills & RPC: `@plugin.command("slug")`, `@plugin.cli_command("slug", arguments=...)`, `plugin.skill("name", "guide/SKILL.md")`, `@plugin.rpc("method")` (exposed as `plugin.<id>.<method>`).
- Providers & platforms: `plugin.provider(instance)` (terminal, browser, web search, speech/image/video, delegation, context engine), `plugin.memory(factory)`, `plugin.model_provider(factory)` (with `kind: model-provider` in `plugin.yaml`), `plugin.platform(Platform(...))` (gateway platform adapters).

## Modern Desktop / Webapp UI Plugin (`@hermes/plugin-sdk`)

Never build new UI extensions for the deprecated `hermes dashboard`. Drop an uncompiled ESM file (no JSX syntax—use `jsx`/`jsxs` from `react/jsx-runtime`) at `~/.hermes/desktop-plugins/<id>/plugin.js` (folder name MUST match `id`):

```javascript
// ~/.hermes/desktop-plugins/hello/plugin.js
import { host, haptic, useValue } from '@hermes/plugin-sdk'
import { jsx, jsxs } from 'react/jsx-runtime'

function HelloPane() {
  const gateway = useValue(host.state.gateway)
  return jsxs('div', {
    className: 'flex h-full flex-col gap-2 p-3 text-sm',
    children: [
      jsx('div', { className: 'font-medium', children: 'Hello, Hermes' }),
      jsx('div', { className: 'text-(--ui-text-tertiary)', children: `gateway: ${gateway}` })
    ]
  })
}

export default {
  id: 'hello',
  name: 'Hello',
  register(ctx) {
    ctx.register({ id: 'pane', area: 'panes', title: 'hello', data: { placement: 'right', width: '260px' }, render: () => jsx(HelloPane, {}) })
    ctx.register({ id: 'chip', area: 'statusBar.right', order: 130, render: () => jsx('button', { type: 'button', onClick: () => { haptic('tap'); host.notify({ kind: 'info', message: 'Hi!' }) }, children: 'hello' }) })
  }
}
```
Allowed runtime imports ONLY: `@hermes/plugin-sdk`, `@hermes/plugin-sdk/status` (`defineStatus`), `react`, `react/jsx-runtime`, `react/jsx-dev-runtime`. Reload via `⌘K → Reload desktop plugins`.

## Deep References

- **Full `hermes_sdk` API, middleware return types, `Services` boundaries, observer correlation IDs, Subagent Lifecycle API, and Catalog rules:** Read [references/python-plugin-sdk.md](references/python-plugin-sdk.md)
- **Provider plugin contracts (Model, Memory, Context Engine, Terminal, Delegation, Secret Source) & `@hermes/plugin-sdk` areas/shells:** Read [references/provider-and-desktop-plugins.md](references/provider-and-desktop-plugins.md)
