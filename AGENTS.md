# Hermes Epitome — Agent Instructions

This repository packages distilled, verified knowledge for **Nous Research's Hermes Agent (v1.1.2)** across 7 progressive-disclosure skills under `skills/`.

## How to Use These Skills

1. Start with `skills/using-hermes-agent/SKILL.md` for the canonical file map, retired v1.1.2 patterns, and routing table.
2. Load only the domain skill(s) matching the task:
   - `skills/installing-and-configuring-hermes/SKILL.md` — Installers, `config.yaml`, main & `auxiliary:` models, providers, local LLMs, 1Password/Bitwarden/command secrets, managed/remote config, `hermes profile`, `hermes import-agent`.
   - `skills/integrating-hermes-gateways/SKILL.md` — Messaging gateways, plugin-migrated platforms (`feishu`, `weixin`, `qqbot`, `homeassistant`, `dingtalk`, `wecom`, `yuanbao`), multiplexing gateways, Webhooks, A2A v1.0, Hermes Relay, `hermes send`, Mobile/Webapp Auth.
   - `skills/connecting-hermes-mcp-and-apis/SKILL.md` — `mcp_servers`, Tool Search (`tool_search`), ACP (`hermes acp`), Gateway JSON-RPC (`@hermes/shared/gateway-client`), API Server (`:8642`), Subscription Proxy (`:8645`), Python `AIAgent`, NeMo Relay.
   - `skills/automating-hermes-workflows/SKILL.md` — Toolsets, `MEMORY.md`/`USER.md`, external memory providers, Skills Hub & Curator, Cron & `--no-agent` script watchdogs, `/loop`, `/goal`, `delegate_task`, Kanban boards, hooks.
   - `skills/hardening-and-troubleshooting-hermes/SKILL.md` — Approvals, `approvals.deny`, `HERMES_WRITE_SAFE_ROOT`, Docker sandboxes, `iron-proxy` (`hermes egress`), Docker network isolation, Credential Vault, `/rollback` checkpoints, agent quality & `state.db` WAL/FTS recovery.
   - `skills/extending-hermes-with-plugins/SKILL.md` — Modern `hermes_sdk` Python plugins, `plugin.yaml`, `services.llm`, hooks/middleware, provider plugins, `agent.subagent_lifecycle`, Desktop UI plugins (`@hermes/plugin-sdk`).
3. Open a skill's `references/*.md` files only when exact syntax, full option tables, or SDK code contracts are needed.

## Verification Scripts

```bash
python3 scripts/verify_pack.py
python3 scripts/build_bundles.py
```
