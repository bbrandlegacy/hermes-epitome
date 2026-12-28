# Hermes Epitome (Gemini CLI / Antigravity)

Use the `agentskills.io` skills in `skills/` whenever helping the user install, configure, secure, automate, troubleshoot, or extend **Nous Research's Hermes Agent (v1.1.2)**.

- Read `skills/using-hermes-agent/SKILL.md` first for the v1.1.2 retired-feature guardrails and skill routing table.
- Load only the relevant specialist `SKILL.md` and its `references/*.md` files on demand instead of fetching the ~1.96M-token upstream `llms-full.txt`.
- Validate changes to this pack with `python3 scripts/verify_pack.py` and rebuild web-UI digests with `python3 scripts/build_bundles.py`.
