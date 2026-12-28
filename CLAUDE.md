# Hermes Epitome (Claude Code)

Follow `AGENTS.md` and use the progressive-disclosure skills in `skills/` whenever answering questions, writing configs, debugging, or building plugins for **Nous Research's Hermes Agent (v1.1.2)**.

- Start with `skills/using-hermes-agent/SKILL.md` to verify v1.1.2 breaking changes (e.g., `/loop` replaced `/heartbeat`, `skills.sh` and `clawhub.ai` are excluded, `hermes webapp`/`@hermes/plugin-sdk` replaced deprecated `hermes dashboard`, `hermes_sdk` replaced legacy `register(ctx)`/`ctx.llm`) and route to the right domain skill.
- Never guess Hermes CLI flags, YAML keys, or plugin APIs when a matching reference file under `skills/<skill>/references/` holds the verified spec.
