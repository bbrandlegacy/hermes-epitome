# Messaging Platforms Reference

## Contents
- Platform Capabilities & Key Environment Variables
- Platform-Specific Quirks & Setup Tips
- Authorization & Pairing Rules

## Platform Capabilities & Key Environment Variables

All credentials belong in `~/.hermes/.env` (or an external secret source). Platform blocks live under `platforms.<name>` in `config.yaml` (an explicit `enabled: false` disables a platform even if credentials exist).

| Platform | Required / Primary Env Vars | Capabilities & Transport |
|---|---|---|
| **Telegram** | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_USERS`, `TELEGRAM_ALLOWED_CHATS`, `TELEGRAM_ALLOWED_TOPICS`, `TELEGRAM_HOME_CHANNEL` | Full (voice, images, files, threads/topics, reactions, typing, streaming); supports `/topic` multi-session DM mode |
| **Discord** | `DISCORD_BOT_TOKEN`, `DISCORD_ALLOWED_USERS`, `DISCORD_ALLOWED_CHANNELS`, `DISCORD_ALLOWED_ROLES` | Full + voice channels (`/voice join`), `discord` & `discord_admin` toolsets, interactive buttons (`approvals.discord_prompt_timeout`) |
| **Slack** | `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN`, `SLACK_ALLOWED_USERS`, `SLACK_ALLOWED_CHANNELS`, `SLACK_HOME_CHANNEL` | Full via Socket Mode; generate app manifest via `hermes slack manifest` |
| **WhatsApp (Baileys)** | `WHATSAPP_ENABLED=true`, `WHATSAPP_ALLOWED_USERS`, `WHATSAPP_DM_POLICY`, `HERMES_WHATSAPP_BRIDGE_TOKEN` | Personal account QR pairing via `hermes whatsapp`; images, files, typing, streaming; `--mention` in `hermes send` |
| **WhatsApp Business Cloud** | `WHATSAPP_CLOUD_ACCESS_TOKEN`, `WHATSAPP_CLOUD_PHONE_NUMBER_ID`, `WHATSAPP_CLOUD_VERIFY_TOKEN`, `WHATSAPP_CLOUD_APP_SECRET` | Official Meta Cloud API + public webhook via `hermes whatsapp-cloud`; voice, images, files, typing (leaving `WHATSAPP_CLOUD_APP_SECRET` unset rejects all inbound POSTs with HTTP `503`) |
| **Signal** | `SIGNAL_ACCOUNT`, `SIGNAL_HTTP_URL`, `SIGNAL_ALLOWED_USERS`, `SIGNAL_GROUP_ALLOWED_USERS`, `SIGNAL_HOME_CHANNEL` | Via `signal-cli` daemon; phone addressed (`signal:+15551234567`) |
| **Email** | `EMAIL_ADDRESS`, `EMAIL_PASSWORD`, `EMAIL_IMAP_HOST`, `EMAIL_IMAP_PORT`, `EMAIL_SMTP_HOST`, `EMAIL_ALLOWED_USERS`, `EMAIL_AUTHSERV_ID`, `EMAIL_HOME_ADDRESS` | IMAP polling + SMTP send; images, files, threads |
| **SMS (Twilio)** | `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `SMS_WEBHOOK_URL`, `SMS_ALLOWED_USERS` | Text-only webhook (`SMS_WEBHOOK_PORT`); phone addressed |
| **Matrix** | `MATRIX_HOMESERVER`, `MATRIX_ACCESS_TOKEN`, `MATRIX_ALLOWED_USERS`, `MATRIX_ALLOWED_ROOMS` | Full (voice, images, files, threads, reactions, typing, streaming) |
| **Mattermost** | `MATTERMOST_URL`, `MATTERMOST_TOKEN`, `MATTERMOST_ALLOWED_USERS`, `MATTERMOST_ALLOWED_CHANNELS` | Full except reactions |
| **Google Chat** | `GOOGLE_CHAT_PROJECT_ID`, `GOOGLE_CHAT_SUBSCRIPTION_NAME`, `GOOGLE_CHAT_SERVICE_ACCOUNT_JSON`, `GOOGLE_CHAT_ALLOWED_USERS` | Cloud Pub/Sub; images, files, threads, typing, streaming |
| **Microsoft Teams** | `TEAMS_CLIENT_ID`, `TEAMS_CLIENT_SECRET`, `TEAMS_TENANT_ID`, `TEAMS_ALLOWED_USERS`, `TEAMS_HOME_CHANNEL` | Images, threads, typing, streaming; pair core `msgraph_webhook` with official `teams-pipeline` plugin (`hermes plugins install teams-pipeline --enable`) for Teams Meeting summaries |
| **BlueBubbles / Photon (iMessage)** | `BLUEBUBBLES_SERVER_URL`, `BLUEBUBBLES_PASSWORD` / `PHOTON_PROJECT_ID`, `PHOTON_PROJECT_SECRET` | BlueBubbles = self-hosted macOS server; Photon = managed iMessage relay (adds voice) |
| **IRC / Buzz / SimpleX / ntfy / LINE / Raft** | `IRC_SERVER`/`IRC_NICKNAME`/`IRC_CHANNEL`; `BUZZ_RELAY_URL`/`BUZZ_PRIVATE_KEY` (opt. `BUZZ_CHANNELS`); `SIMPLEX_WS_URL`; `NTFY_SERVER_URL`/`NTFY_TOPIC`; `LINE_CHANNEL_ACCESS_TOKEN`/`LINE_CHANNEL_SECRET`; `RAFT_PROFILE` | Specialized transports: stdlib asyncio IRC, Nostr Buzz CLI/WS, private SimpleX, HTTP pub-sub ntfy, LINE webhook, Raft wake-channel |

## Platform-Specific Quirks & Setup Tips

- **Slack threads:** Slack rejects `/` slash commands inside threads. Use `!` prefix (`!stop`, `!new`, `!status`, or `@Hermes !stop`)—only the first token is checked so `!nice work` passes through normally. Use `/hermes login`, `/hermes billing`, `/hermes discard` where Slack reserves `/login` etc.
- **Home Assistant plugin:** Installing `hermes plugins install homeassistant` replaces the removed `hermes-agent[homeassistant]` pip extra (`aiohttp` installs automatically). Setting `HASS_TOKEN` activates both the WebSocket gateway and the 4 `ha_*` tools (`ha_list_entities`, `ha_get_state`, `ha_list_services`, `ha_call_service`, behind `tool_search` when enabled). **Critical:** By default NO WebSocket state-change events forward—you MUST set `watch_domains`, `watch_entities`, or `watch_all` under `platforms.homeassistant.extra`.
- **Telegram groups:** Disable BotFather privacy mode or make the bot a group admin to see all messages (admin is required for channels or when privacy mode remains enabled); cron delivery to a specific forum topic uses `telegram:<chat_id>:<topic_id>`.
- **Email authentication trap:** `Authentication-Results` verification is ON by default—without `EMAIL_AUTHSERV_ID` (`platforms.email.authserv_id`) pinned to your receiving MTA's topmost header (or explicit opt-out `EMAIL_TRUST_FROM_HEADER=true`), **every inbound email is silently dropped**, even from `EMAIL_ALLOWED_USERS`. Home target uses `EMAIL_HOME_ADDRESS` (not `EMAIL_HOME_CHANNEL`), and DM pairing stays off unless `platforms.email.unauthorized_dm_behavior: pair`.
- **One owner per Hermes:** Webapp sign-in never creates separate user profiles/permissions inside one agent. For multi-user isolation, run separate OS users or containers (profiles under one OS user are convenience boundaries, not security sandboxes).

## Authorization & Pairing Rules

- Never set `GATEWAY_ALLOW_ALL_USERS=true` on a host you care about.
- Unknown DM senders receive a one-time pairing code; approve via `hermes pairing approve <platform> <code>` or revoke via `hermes pairing revoke <platform> <user-id>`.
- Shared-chat approval hardening: narrow `approvals.approvers` (list of user IDs), set `approvals.approvers_only: true` (requester cannot self-approve), and set `approvals.shared_chat_always: false` (prevents `Always Allow` writes to `command_allowlist` from shared chats).
- `/yolo` is refused in shared chats/threads and requires gateway admin privileges (`allow_admin_from` / `group_allow_admin_from`).
