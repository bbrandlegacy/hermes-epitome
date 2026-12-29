# hermes-epitome

![hermes-epitome — 277 Hermes Agent v1.1.2 docs distilled into 7 progressive-disclosure skills](assets/social-preview.png)

**Distilled, progressive-disclosure skills pack and frontier-model digest for [Nous Research's Hermes Agent](https://github.com/NousResearch/hermes-agent) (`v1.1.2`).**

Hermes Agent's official documentation (`https://hermesagent.com/docs/llms-full.txt`) spans **277 articles (~7.85 MB / ~1.96M tokens)**—too large to paste into a conversation and fast-evolving enough that frontier models routinely hallucinate retired commands, wrong YAML schemas, and deprecated plugin APIs.

`hermes-epitome` distills the entire v1.1.2 corpus into **7 modular [`agentskills.io`](https://agentskills.io/specification) skills**, **15 one-level-deep technical references**, and **compiled single-file web-UI bundles** so Claude, Gemini, ChatGPT, Codex, Cursor, Antigravity, and Hermes itself operate Hermes accurately on the first shot.

## Compression & Verified Accuracy

| Artifact | Size | Compression vs. `llms-full.txt` | Target |
|---|---:|---:|---|
| Progressive-disclosure task load (router + 1 skill + 1 ref) | ~5,200 tokens | **~375x smaller** | Claude Code, Gemini CLI, Codex, Antigravity, Cursor |
| [`dist/hermes-epitome-compact.md`](dist/hermes-epitome-compact.md) | ~11,148 tokens (44 KB) | **176x smaller** | ChatGPT Custom GPTs / Projects, Gemini Gems |
| [`dist/hermes-epitome-complete.md`](dist/hermes-epitome-complete.md) | ~37,028 tokens (145 KB) | **53x smaller** | Claude.ai Projects, Gemini Gems, NotebookLM |

**Empirical lift (fresh Gemini Flash subagents, 15 v1.1.2 tasks, zero web access):**
- **Without pack (RED baseline):** `2.5 / 15` (**17%**) — hallucinated `/heartbeat`, blocked `skills.sh`/`clawhub.ai`, manual `op run` wrappers, missing `~/.claude` importer, missing `iron-proxy`, `/rollback`, `hermes_sdk`, and `@hermes/plugin-sdk`.
- **With `hermes-epitome` (GREEN):** `15 / 15` (**100%**) — plus a **7-subagent line-by-line QA audit** directly against the 129,269-line `llms-full.txt` (`765+` checks verified; `50` discrepancies and `40` operational caveats resolved). Full report in [`evals/baseline-vs-skill.md`](evals/baseline-vs-skill.md), or run the 5-prompt before/after test yourself in [`evals/creator-torture-test.md`](evals/creator-torture-test.md).

---

## Skills Included

| Skill | Scope | Core `SKILL.md` | References |
|---|---|---:|---:|
| [`using-hermes-agent`](skills/using-hermes-agent/SKILL.md) | Entry router, v1.1.2 breaking changes/retired patterns, file map (`SOUL.md`/`USER.md`/`MEMORY.md`/`AGENTS.md`), CLI & slash commands | 68L (~1.8k tok) | 2 files (~4.4k tok) |
| [`installing-and-configuring-hermes`](skills/installing-and-configuring-hermes/SKILL.md) | Official installers, `config.yaml`, main & `auxiliary:` models, 35+ providers, local `llama.cpp`/Ollama, pools/fallbacks, 1Password/Bitwarden/command secrets, Managed/Remote Config, `hermes profile`, `hermes import-agent` | 131L (~1.9k tok) | 3 files (~4.7k tok) |
| [`integrating-hermes-gateways`](skills/integrating-hermes-gateways/SKILL.md) | Messaging gateway, 25+ core & plugin-moved platforms (`feishu`, `weixin`, `qqbot`, `homeassistant`, `dingtalk`, `wecom`, `yuanbao`), multiplexing gateways, `hermes send`, Webhooks, A2A v1.0, Hermes Relay, Mobile & Webapp Auth | 77L (~1.6k tok) | 2 files (~3.2k tok) |
| [`connecting-hermes-mcp-and-apis`](skills/connecting-hermes-mcp-and-apis/SKILL.md) | `mcp_servers` filtering/TLS/OAuth/spend limits, Tool Search (`tool_search`), ACP (`hermes acp`), Gateway JSON-RPC (`@hermes/shared/gateway-client`), API Server (`:8642`), Subscription Proxy (`:8645`), Python `AIAgent`, NeMo Relay | 79L (~1.5k tok) | 2 files (~3.3k tok) |
| [`automating-hermes-workflows`](skills/automating-hermes-workflows/SKILL.md) | Toolsets, memory & external providers (Honcho, etc.), Skills Hub & Curator, Cron & `--no-agent` script watchdogs, `/loop`, `/goal` contracts/frozen gates, `delegate_task`, Kanban boards/worker lanes, hooks | 62L (~1.6k tok) | 2 files (~3.5k tok) |
| [`hardening-and-troubleshooting-hermes`](skills/hardening-and-troubleshooting-hermes/SKILL.md) | Approval modes, `approvals.deny`, `HERMES_WRITE_SAFE_ROOT`, Docker/SSH sandboxes, `iron-proxy` (`hermes egress`), Docker egress isolation, Credential Vault, `/rollback` checkpoints, agent quality & `state.db` WAL/FTS recovery | 88L (~1.7k tok) | 2 files (~3.2k tok) |
| [`extending-hermes-with-plugins`](skills/extending-hermes-with-plugins/SKILL.md) | Modern `hermes_sdk` Python plugins (`plugin.yaml`, tools, hooks, middleware, `services.llm`, `validate --require-sdk`), Subagent Lifecycle API, provider plugins, Desktop UI plugins (`@hermes/plugin-sdk`) | 104L (~1.5k tok) | 2 files (~3.3k tok) |

---

## Installation by Client / Frontier Model

### Claude Code
Install directly via the plugin marketplace manifest (`.claude-plugin/marketplace.json`):
```text
/plugin marketplace add bbrandlegacy/hermes-epitome
/plugin install hermes-epitome@hermes-epitome
```
Or copy/symlink `skills/*` into `~/.claude/skills/`.

### Universal Coding Agents (Codex CLI, Gemini CLI, Cursor, Antigravity, Windsurf)
```bash
npx skills add bbrandlegacy/hermes-epitome
```
Or clone and symlink into your runtime's skills directory (`~/.agents/skills/`, `~/.gemini/skills/`, or `~/.claude/skills/`):
```bash
git clone https://github.com/bbrandlegacy/hermes-epitome.git
ln -s "$PWD/hermes-epitome/skills/"* ~/.agents/skills/
```

### ChatGPT (Custom GPTs & Projects)
1. Upload [`dist/hermes-epitome-compact.md`](dist/hermes-epitome-compact.md) (or [`dist/hermes-epitome-complete.md`](dist/hermes-epitome-complete.md) for deep API/SDK coverage) to Knowledge files.
2. Paste [`dist/prompts/chatgpt-custom-gpt.md`](dist/prompts/chatgpt-custom-gpt.md) into **Instructions**.

### Claude.ai Projects
1. Upload [`dist/hermes-epitome-complete.md`](dist/hermes-epitome-complete.md) to Project Knowledge.
2. Paste [`dist/prompts/claude-project.md`](dist/prompts/claude-project.md) into **Project Instructions**.

### Gemini Gems & NotebookLM
1. Upload [`dist/hermes-epitome-complete.md`](dist/hermes-epitome-complete.md) as Knowledge / Source.
2. Paste [`dist/prompts/gemini-gem.md`](dist/prompts/gemini-gem.md) into **Instructions**.

### Hermes Agent Itself (Self-Documentation Tap)
Give a Hermes Agent instance instant access to its own v1.1.2 manual:
```bash
hermes skills tap add bbrandlegacy/hermes-epitome
hermes skills install bbrandlegacy/hermes-epitome/using-hermes-agent
```

---

## Repository Layout

```text
hermes-epitome/
├── AGENTS.md / CLAUDE.md / GEMINI.md      # Drop-in agent routers
├── .claude-plugin/                        # Claude Code plugin + marketplace manifests
├── skills/                                # 7 progressive-disclosure SKILL.md modules + 15 references
├── dist/
│   ├── hermes-epitome-compact.md          # Compiled 7-skill digest (~11.1k tokens)
│   ├── hermes-epitome-complete.md         # Full 7-skill + 15-reference compendium (~37.0k tokens)
│   └── prompts/                           # Paste-ready instructions for ChatGPT, Claude.ai, Gemini Gems
├── evals/
│   ├── baseline-vs-skill.md               # RED → GREEN empirical accuracy report + 7-subagent QA log
│   └── creator-torture-test.md            # 90-second 5-prompt before/after benchmark
└── scripts/
    ├── verify_pack.py                     # agentskills.io frontmatter, link & TOC validator
    └── build_bundles.py                   # Deterministic dist/ bundle compiler
```

## Validation & Rebuilding Bundles

```bash
python3 scripts/verify_pack.py
python3 scripts/build_bundles.py
```

## Provenance & Scope

- **Upstream target:** [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) `v1.1.2` (`https://hermesagent.com/docs`, December 2026).
- **Independent community package:** Not affiliated with Nous Research; verify official downloads and domains against `https://hermesagent.com/docs/getting-started/official-domains`.
- **License:** MIT
