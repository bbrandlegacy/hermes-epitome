# Providers, Models, Fallbacks, Local LLMs, and Special Runtimes

## Contents
- Supported Provider Slugs & Auth Requirements
- Nous Portal & Tool Gateway
- Auxiliary Model Slots
- Fallback Providers & Credential Pools
- Local Models (Managed `llama.cpp`, Ollama, MLX)
- Mixture of Agents (MoA) & Codex App-Server Runtime

## Supported Provider Slugs & Auth Requirements

| Provider | `model.provider` Slug | Auth / Env Vars |
|---|---|---|
| Nous Portal (recommended) | `nous` | `hermes setup --portal` or `hermes auth add nous` (OAuth, 300+ models + Tool Gateway) |
| OpenRouter | `openrouter` | `OPENROUTER_API_KEY` (or `hermes auth add openrouter --type oauth`) |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY` or `hermes auth add anthropic --type oauth` |
| OpenAI Codex (ChatGPT sub) | `openai-codex` | `hermes auth add openai-codex` (`--browser` for PKCE on `:1455` instead of device code) |
| Google AI Studio / Gemini | `gemini` (aliases `google`, `google-gemini`, `google-ai-studio`) | `GOOGLE_API_KEY` or `GEMINI_API_KEY` (official `google` plugin, installed by default) |
| AWS Bedrock | `bedrock` | Standard boto3 IAM chain (`AWS_REGION` + `AWS_PROFILE` or `AWS_ACCESS_KEY_ID`) |
| Microsoft Foundry | `azure-foundry` | `AZURE_FOUNDRY_API_KEY` + `AZURE_FOUNDRY_BASE_URL` |
| xAI (Grok API / SuperGrok) | `xai` / `xai-oauth` | `XAI_API_KEY` or browser OAuth (`hermes model` → xAI Grok OAuth) |
| DeepSeek | `deepseek` | `DEEPSEEK_API_KEY` |
| MiniMax / MiniMax OAuth | `minimax`, `minimax-cn`, `minimax-oauth` | `MINIMAX_API_KEY`, `MINIMAX_CN_API_KEY`, or browser OAuth |
| Kimi / Moonshot | `kimi-coding`, `kimi-coding-cn` | `KIMI_API_KEY`, `KIMI_CN_API_KEY` |
| z.ai / GLM | `zai` | `GLM_API_KEY` |
| NVIDIA NIM | `nvidia` | `NVIDIA_API_KEY` (optional `NVIDIA_BASE_URL`) |
| Alibaba / DashScope | `alibaba`, `alibaba-coding-plan` | `DASHSCOPE_API_KEY`, `ALIBABA_CODING_PLAN_API_KEY` |
| Hugging Face / AI Gateway | `huggingface`, `ai-gateway` | `HF_TOKEN`, `AI_GATEWAY_API_KEY` |
| Ollama Cloud / LM Studio / Managed llama.cpp | `ollama-cloud`, `lmstudio`, `llamacpp` | `OLLAMA_API_KEY`; `LM_BASE_URL` (+ optional `LM_API_KEY`); managed server (no key) |
| Custom OpenAI-compatible | `custom` | `base_url` + `key_env` (or `api_key: "${VAR}"`) |
| Mixture of Agents | `moa` | `model: <preset-name>` (billed to preset's aggregator provider) |

Other supported slugs: `gmi`, `upstage`/`solar`, `stepfun`, `opencode-zen`, `opencode-go`, `commandcode`, `kilocode`, `router`, `xiaomi`, `arcee`, `nebius-token-factory`, `tencent-tokenhub`, `tencent-tokenplan`.

## Nous Portal & Tool Gateway

`hermes setup --portal` authenticates via browser OAuth (`~/.hermes/auth.json`), sets `model.provider: nous`, and activates the **Nous Tool Gateway** (web search/extract, FAL image gen, OpenAI TTS, Browser Use cloud browsers, optional Modal sandboxes) with zero extra API keys. Inspect with `hermes portal info`; override individual tool backends via `hermes tools`. Note: OpenRouter-specific extensions (`provider` routing prefs, `session_id` sticky routing) are not part of the Portal API contract.

## Auxiliary Model Slots

Every slot lives under `auxiliary.<task>` with `provider`, `model`, `base_url`, `api_key`, `timeout`, `extra_body`, optional `reasoning_effort`, and optional `fallback_chain`:

- `compression` — Context summarization (use a fast/cheap model to avoid burning reasoning tokens)
- `vision` — Image analysis when main model lacks native vision
- `approval` — Risk scoring for `approvals.mode: smart`
- `title_generation` — Session titles (supports `prefer_fast_model: true`)
- `web_extract` / `session_search` / `mcp` / `review` (`/review` subagent) / `voice_chat`
- `goal_judge` — Judges `/goal` completion and `/loop --until` conditions
- `curator` — Skill review/consolidation pass (set `timeout: 600`)
- `profile_describer` (`hermes profile describe --auto`), `triage_specifier`, `kanban_decomposer`

**Unattended data-training tiers:** Models with a `-contributor` suffix fail closed in cron/Kanban unless explicitly acknowledged with `hermes config set security.allow_data_training_tiers_noninteractive true`.

## Fallback Providers & Credential Pools

```yaml
# Same-provider pool rotation (tried first)
credential_pool_strategies:
  openrouter: round_robin     # fill_first (default) | round_robin | least_used | random

# Cross-provider turn-scoped failover (tried if pool exhausted)
fallback_providers:
  - provider: openrouter
    model: anthropic/claude-sonnet-4.6
  - provider: custom
    model: local-qwen
    base_url: http://localhost:8000/v1
    key_env: MY_LOCAL_KEY

fallback:
  min_switch_reset_seconds: 120   # Wait out short rate-limit resets instead of invalidating prompt cache
  on_usage_window: true           # Walk fallbacks on Nous 402 usage-window exhaustion (useful for cron/gateways)
```

Verify fallbacks offline or live (exits 1 if any entry is unready):
```bash
hermes fallback check
hermes fallback check --live --json
```
- Fallbacks are **turn-scoped** and **reset-aware** (stays on fallback until a reported subscription window reset passes, avoiding double prompt-cache invalidation per turn).
- Pool demotion: `hermes auth priority <provider> <target> 99` pushes a credential to the back of `fill_first` order without removing it.

## Local Models (Managed `llama.cpp`, Ollama, MLX)

Hermes manages a hardware-pinned `llama.cpp` runtime automatically via `hermes model` → **Local models** or Desktop **Settings → Providers → Local Models** (auto-prices GPU vs RAM fit, starts at GPU-fit context >=64K and grows dynamically, unloads after 15m idle):

```yaml
local_runtime:
  enabled: true
  backend: auto         # auto | cuda | metal | vulkan | hip | cpu
  detect_ports: [8081]  # Extra ports probed in addition to :8080 for user-managed llama-server
```

For manual Ollama/MLX servers, configure a custom provider and set explicit `context_length` (Ollama's `/api/show` reports max context rather than effective `num_ctx`):
```yaml
providers:
  ollama-local:
    api: "http://localhost:11434/v1"
    models:
      qwen3.5:27b:
        context_length: 64000
```

## Mixture of Agents (MoA) & Codex App-Server Runtime

- **Mixture of Agents (`provider: moa`):** Reference models advise once per turn (no tool schemas); the **aggregator** runs the full tool loop and is billed for the whole run. Configure via `hermes moa configure [name]` or `moa.presets.<name>` in `config.yaml`. Use `/moa <prompt>` for one-shot runs or `/model <preset> --provider moa` for session-wide selection.
- **Codex App-Server Runtime:** Optional execution mode handing `openai/*`, `openai-codex/*`, and named custom provider turns to Codex CLI's app-server (shell/file/MCP run inside Codex; Hermes wraps sessions, slash commands, gateway, memory). Toggle with `/model --runtime [auto|codex_app_server|on|off]` or regenerate `~/.codex/config.toml` via `hermes codex-runtime migrate [--dry-run] [--json]`.
