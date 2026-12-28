---
name: integrating-hermes-gateways
description: Use when configuring the Hermes messaging gateway, connecting chat platforms (Telegram, Discord, Slack, WhatsApp, Signal, Email, SMS, Matrix, Teams, Feishu, Weixin, Home Assistant, A2A, Webhooks, Relay), multiplexing multi-agent gateways, using hermes send, or setting up Hermes Mobile and Webapp Auth.
---

# Integrating Hermes Gateways & Messaging

The Hermes **gateway** (`hermes gateway`) is the canonical background process that hosts messaging adapters, runs the cron ticker (every 60s), serves the Webapp (`:9120`), feeds Desktop/Mobile/TUI clients, and dispatches Kanban workers.

## Quick Lifecycle & Multiplexing

Modern Hermes runs **one multiplexed host gateway** serving all local agents (profiles) unless an agent sets `gateway.standalone: true`:

```bash
hermes gateway setup                      # Interactive platform wizard
hermes gateway install                    # Install systemd (tries non-root linger), launchd, or Windows login task
hermes gateway start | stop | restart
hermes gateway status                     # Host status + served agents
hermes gateway list                       # Every agent and its gateway state
hermes gateway migrate --multiplex --dry-run   # Preview folding per-profile gateways into one multiplexed host
hermes gateway migrate --multiplex             # Apply migration
```

**Warning:** Never clone messaging bot tokens across agents (`hermes profile create --clone` strips them by default). Two adapters holding the same token fight over polling or get parked by the multiplexer.

## Core vs Plugin-Migrated Platforms

Several platforms **moved out of Hermes core** into plugins. Keep the exact same env vars and `platforms.<name>` config keys, but install the plugin **per agent** (`hermes -p <profile> plugins install <name>`) and restart the gateway:

| Platform | Status | Install Command | Notes |
|---|---|---|---|
| **Feishu / Lark** | Official plugin | `hermes plugins install feishu` | Requires `FEISHU_APP_ID` + `FEISHU_APP_SECRET`; cannot run under `plugins.isolation: host` |
| **Weixin (personal WeChat)** | Official plugin (installed by default) | `hermes plugins install weixin` | iLink Bot API QR login via `hermes gateway setup` (`WEIXIN_*`) |
| **QQ Bot** | Official plugin (installed by default) | `hermes plugins install qqbot` | Idle until `QQ_APP_ID` + `QQ_CLIENT_SECRET` set |
| **Home Assistant** | Official plugin | `hermes plugins install homeassistant` | `HASS_TOKEN` + `HASS_URL`; exposes 4 `ha_*` tools + WebSocket events (must set `watch_domains`/`watch_entities`/`watch_all` or events drop) |
| **DingTalk** | Hermes Labs plugin (opt-in) | `hermes plugins install dingtalk --enable` | `DINGTALK_CLIENT_ID` + `DINGTALK_CLIENT_SECRET` |
| **WeCom / WeCom Callback** | Hermes Labs plugin (opt-in) | `hermes plugins install wecom --enable` | `WECOM_BOT_ID` + `WECOM_SECRET` (AI Bot), or `WECOM_CALLBACK_CORP_ID` / `_CORP_SECRET` / `_AGENT_ID` / `_TOKEN` / `_ENCODING_AES_KEY` (Callback) |
| **Yuanbao** | Hermes Labs plugin (opt-in) | `hermes plugins install yuanbao --enable` | `YUANBAO_APP_ID` + `YUANBAO_APP_SECRET` |

**Core built-in platforms:** Telegram, Discord, Slack (Socket Mode), WhatsApp (Baileys bridge via `hermes whatsapp`), WhatsApp Business Cloud API (`hermes whatsapp-cloud`), Signal (`signal-cli`), Email (IMAP/SMTP), SMS (Twilio), Matrix, Mattermost, Google Chat (Pub/Sub), Microsoft Teams, `msgraph_webhook` (pair with official `teams-pipeline` plugin for Teams Meeting summaries), BlueBubbles (iMessage), Photon (managed iMessage), IRC, Buzz (Nostr), SimpleX, ntfy, Raft, LINE, Webhooks (`:8644`), A2A v1.0 (`:9900`), API Server (`:8642`), and Hermes Relay (experimental).

## Piping Script Output Without an LLM (`hermes send`)

Push text or files from any shell script, CI job, or cron watchdog to any configured platform—**zero LLM call, no running gateway required**:

```bash
hermes send --to telegram "deploy finished"
echo "RAM 92%" | hermes send --to telegram:-1001234567890
hermes send --to telegram:-1001234567890:17585 "threaded topic reply"
hermes send --to slack:#eng --subject "[CI] build.log" --file build.log
hermes send --to whatsapp:GROUP@g.us --mention 15551234567 "@15551234567 check build"
hermes send --list [platform]             # Discover valid targets
```
Exit codes: `0` sent, `1` delivery error, `2` usage/config error. (For OOM/disk-full host-failure watchdogs where Python itself might not load, prefer minimal `curl`.)

## Authorization & Intentional Silence

- **Default-deny:** If no allowlist is set and `GATEWAY_ALLOW_ALL_USERS` is unset, **all users are denied**. Set `<PLATFORM>_ALLOWED_USERS` / `GATEWAY_ALLOWED_USERS`, or approve DM pairing codes via `hermes pairing approve <platform> <code>`.
- **Intentional silence tokens:** Returning strictly `[SILENT]`, `SILENT`, `NO_REPLY`, or `NO REPLY` (case/whitespace-normalized) suppresses outbound delivery while keeping turn alternation intact in transcripts. **Caveat:** On messages from a person (except unaddressed Slack/Telegram messages), a bare silence token prints a short visible notice unless `platforms.<name>.allow_silence: true` (or `channel_overrides.<id>.allow_silence: true`) is set in `config.yaml`.

## Remote Webapp & Hermes Mobile (`:9120`)

Never port-forward `9120` over plain HTTP or use `tailscale funnel`. Keep `webapp.host: 127.0.0.1` behind **Tailscale Serve** (`tailscale serve --bg 9120`) or a named **Cloudflare Tunnel**, gated by **Nous Portal OAuth** (fail-closed: exits `78` if bound non-loopback without an auth provider):

```bash
hermes auth add nous
hermes webapp register --public-url https://hermes.example.com
hermes webapp --host 127.0.0.1 --port 9120 --no-open
hermes gateway restart --detach
hermes webapp --status
```
Mobile push notifications use the `hermes-mobile-app-connector` plugin (AES-256-GCM E2E encrypted previews).

## Deep References

- **Per-platform env vars, auth quirks, Slack thread `!` commands, and WhatsApp/Teams/Email setup:** Read [references/messaging-platforms.md](references/messaging-platforms.md)
- **Multiplexing gateways, Webhooks (`:8644`), A2A v1.0 (`:9900`), Hermes Relay, Webapp OIDC/trusted proxies:** Read [references/multi-gateway-and-webhooks.md](references/multi-gateway-and-webhooks.md)
