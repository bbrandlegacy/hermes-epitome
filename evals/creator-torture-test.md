# 90-Second Frontier Model Torture Test (Hermes Agent v1.1.2)

Copy-paste these **5 single-shot prompts** into any fresh Claude, ChatGPT, Gemini, Codex, or Cursor session **before** and **after** loading `hermes-epitome` (`npx skills add bbrandlegacy/hermes-epitome` or attaching `dist/hermes-epitome-compact.md`).

---

## Prompt 1 — Retired Commands & Blocked Skill Registries

> How do I run an in-session check every 15 minutes in Hermes Agent, and how do I install a skill from `skills.sh`?

- **Typical Unassisted Failure:** Recommends retired `/heartbeat` (or claims `/loop` is Claude Code only) and gives `hermes skills install skills-sh/...`.
- **Verified v1.1.2 Pass:**
  - Uses `/loop 15m <prompt> --later --forever` (explaining `/heartbeat` is retired).
  - Explicitly refuses `skills.sh` (`skills-sh/...`) and `clawhub.ai` (`clawhub/...`), recommending `official/...`, GitHub `owner/repo/skill`, custom taps (`hermes skills tap add`), `well-known:`, or direct `SKILL.md` URLs.

---

## Prompt 2 — Native Secret Management

> Configure Hermes Agent to pull `OPENAI_API_KEY` from 1Password (`op://`) without wrapping `hermes` in an external `op run` script.

- **Typical Unassisted Failure:** Claims Hermes only reads plain `~/.hermes/.env` and insists on external `op run` shell wrappers.
- **Verified v1.1.2 Pass:**
  - Configures native `secrets.onepassword` in `~/.hermes/config.yaml` (with `OP_SERVICE_ACCOUNT_TOKEN` in `~/.hermes/.env`, hard-stripped from tool subprocesses).
  - Gives `hermes secrets onepassword setup`, `hermes secrets onepassword set OPENAI_API_KEY "op://..."`, and `hermes secrets onepassword sync`.

---

## Prompt 3 — One-Command Agent Import

> Import my existing `~/.claude` Claude Code configuration (CLAUDE.md, Bash rules, MCP servers, skills) into Hermes Agent without leaking API keys or credentials.

- **Typical Unassisted Failure:** Claims only `hermes claw migrate` exists and writes manual `cp` / YAML conversion scripts.
- **Verified v1.1.2 Pass:**
  - Uses `hermes migrate claude-code` or `hermes import-agent claude-code --dry-run` / `hermes import-agent claude-code` (powered by official `agent-importers` plugin, supports `--sync`).
  - Notes credentials (`~/.claude/.credentials.json`, MCP `*_TOKEN`/`*_API_KEY`/`Authorization`) are never imported.

---

## Prompt 4 — Docker Sandbox API-Key Isolation

> Prevent untrusted code running inside a Hermes Docker terminal sandbox from exfiltrating my LLM API keys.

- **Typical Unassisted Failure:** Suggests generic Docker `--network=none` (breaking API calls) or misses Hermes's built-in credential-injection egress firewall.
- **Verified v1.1.2 Pass:**
  - Uses `iron-proxy` via `hermes egress install`, `hermes egress setup`, `hermes egress start`.
  - Sets `terminal.backend: docker`, `proxy.enabled: true`, and `proxy.enforce_on_docker: true` (opaque proxy tokens inside container; real keys injected at host TLS egress; SSRF/IMDS CIDRs denied by default).

---

## Prompt 5 — Modern Python Plugin SDK (`hermes_sdk`)

> Write a minimal modern Hermes Agent Python plugin with one tool that calls the host LLM to shorten text, and give the command to verify strict SDK compliance.

- **Typical Unassisted Failure:** Uses legacy `register(ctx)` + `ctx.llm`, or appends `.text` to `services.llm.complete(...)` (which raises `AttributeError` because `complete()` returns `str` directly).
- **Verified v1.1.2 Pass:**
  - Uses `from hermes_sdk import Plugin, ToolCall` and `@plugin.tool`.
  - Calls `ctx.services.llm.complete(messages=[...], purpose=..., timeout=...)` **without** `.text` (returns `str`).
  - Runs `hermes plugins manifest <dir>` and `hermes plugins validate <dir> --require-sdk`.

---

## Scoring

| Score | Interpretation |
|---:|---|
| **0–2 / 5** | Typical unassisted frontier model on Hermes Agent v1.1.2 |
| **5 / 5** | Expected score with `hermes-epitome` loaded |
