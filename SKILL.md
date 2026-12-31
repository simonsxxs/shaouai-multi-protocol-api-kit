---
name: shaouai-multi-protocol-api-kit
description: "Connect Claude Code, Codex CLI, Cursor, and applications to multi-protocol AI model gateways (OpenAI Chat Completions /v1/chat/completions, Anthropic Claude Messages /v1/messages, OpenAI Responses /v1/responses, Google Gemini v1beta, 52 native MCP tools, and async image/video/audio generation) with ShaouAI / AIAPIO (https://aiapio.com, official site https://shaouai.com) presets. 接入沙鸥AI · AIAPIO（186 款实时在线模型、4 大原生协议、53 个 OpenAPI 3.1 路径、52 个原生 MCP 工具）多模型对话、生图、Seedance/可灵/Vidu/Wan 生视频、配音音乐 API、查询实时定价估价以及排查多协议配置报错时使用。"
license: MIT
compatibility: "Claude Code, OpenAI Codex CLI, Cursor, Cline, Roo Code, Windsurf, and Agent Skills compatible clients; optional zero-dependency Python 3.9+ CLI (aiapio-kit)."
---

# Shaou AI / AIAPIO Multi-Protocol API Integration Skill

> This Skill tells coding agents **where to fetch live truth and which engineering rules prevent costly mistakes**. Never memorize static model IDs or prices — always fetch live endpoints first.
>
> Live canonical reference: `https://aiapio.com/SKILL.md` ｜ Official Parent Site: `https://shaouai.com/` ｜ Docs & 142+ Featured Model Snapshot (186 live models): `https://api.shaouai.com/` ｜ Cost Calculator: `https://api.shaouai.com/zh-CN/tools/api-cost-calculator/` ｜ Remote MCP Endpoint (52 tools): `https://aiapio.com/api/v1/mcp`

---

## 1. Platform, Keys & Workspace Hygiene

- **Default Platform**: Shaou AI / AIAPIO — Base Host `https://aiapio.com` (docs: `https://aiapio.com/api-docs`).
- **Authentication**: `Authorization: Bearer <YOUR_API_KEY>` (`/v1/messages` also accepts `x-api-key: <YOUR_API_KEY>`).
- **Key Resolution Order**:
  1. `AIAPIO_API_KEY` or `API_KEY` in the **current project's** `.env` or environment variables.
  2. Never store keys inside `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, or any global Skill directory.
  3. If no key exists, ask the user to create an `sk-` key in the **API Keys** console at `https://aiapio.com/` and place it in the project's `.env` (which must be gitignored).
- **Zero-Spend Guard**: Never invoke paid endpoints without a valid key. Public discovery routes (`GET /v1/skills` and `GET /v1/skills/guide`) require no key.
- **Project-Local Cache Rule**: Always write generated discovery notes (`./API_MAP.md`) into the **current working project directory** — **never pollute global Skill directories**.

---

## 2. Mandatory Startup Discovery (Run Every Fresh Session)

1. `GET https://aiapio.com/v1/skills` — Fetch the live endpoint routing table (categories, paths, methods, parameters).
2. `GET https://aiapio.com/v1/skills/guide` (set header `Accept-Language: zh-CN` or `en`) — Fetch up-to-date request templates and polling rules.
3. With an API key, inspect only what the task needs:
   - `GET https://aiapio.com/v1/skills/models?type=chat|image|video|audio`
   - `GET https://aiapio.com/v1/skills/models/{model}` — Exact parameter values are `params[].options[].value`.
   - `GET https://aiapio.com/v1/skills/pricing` — Fetch full account pricing in one call (do NOT loop per-model `/pricing`). Cache privately for at least 5 minutes and send `If-None-Match: <ETag>` (`304` when unchanged). Respect the 20 req/s per-IP catalog limit.
4. Summarize the discovered routes, active model IDs, and billing units into `./API_MAP.md` inside the **current working project directory** (skip overwrite if unchanged).
5. Begin coding or calling models.

---

## 3. Protocol & Endpoint Routing Matrix

| Task / Client | Endpoint | Key Engineering Notes |
|---|---|---|
| Chat / Code / General LLM (GPT, Claude, Gemini, DeepSeek, Qwen, GLM) | `POST https://aiapio.com/v1/chat/completions` | OpenAI Chat format; switch providers by changing `model`. Default to `stream: true` (SSE) so reasoning/long outputs do not hit proxy idle timeouts. |
| Claude Code / Anthropic SDK | `POST https://aiapio.com/v1/messages` | Native Claude Messages payload. **CRITICAL**: set `ANTHROPIC_BASE_URL="https://aiapio.com"` **without `/v1`**, otherwise clients hit `/v1/v1/messages` (HTTP 404). Free token count: `POST /v1/messages/count_tokens`. |
| OpenAI Codex CLI / Responses SDK | `POST https://aiapio.com/v1/responses` | Set `wire_api = "responses"` and `base_url = "https://aiapio.com/v1"`. Server sends keepalive frames before first token to prevent 15s edge disconnects. `previous_response_id` persists for 2 hours. |
| Google Gemini `v1beta` SDK | `POST https://aiapio.com/v1beta/models/{model}:generateContent` | Supports `x-goog-api-key`, `Authorization: Bearer`, or `?key=`; streaming via `:streamGenerateContent?alt=sse`, free token count via `:countTokens`. |
| Remote MCP Server (52 native tools) | `POST https://aiapio.com/api/v1/mcp` | Streamable HTTP endpoint using dedicated MCP keys (isolated from regular API keys) with daily credit fuse limits. |
| Video / Music / Audio (Unified Envelope) | `POST https://aiapio.com/v1/media/generate` → `GET /v1/tasks/{task_id}` | Body: `{"model", "prompt", "params": {...}}`. Returns `{code, msg, data: {task_id, status, is_final}}`. |
| Video (Flat Parameters) | `POST https://aiapio.com/v1/videos/generations` | Parameters live at top level (no `params` envelope). Supports `client_request_id` for idempotency. |
| Audio (Flat Parameters) | `POST https://aiapio.com/v1/audio/generations` | Parameters live at top level; returns top-level `task_id`. |
| Synchronous Image | `POST https://aiapio.com/v1/images/generations` | Blocks ~40–50s. If upstream timeout <60s, use async `POST /api/v1/model-runtime/invoke`. Check response for `error` even on HTTP 200; inspect `original_url` for lossless asset when present. |
| Local Media → Permanent Public URL | `POST https://aiapio.com/v1/files` (`multipart/form-data`, `file` ≤ 50 MB) | Returns permanent CDN `url` usable in `images` / `videos` / `audios` references **with zero inline base64 transfer fee**. |
| Pre-Submission Quote | `POST https://aiapio.com/v1/pricing-estimate` | Must pass identical payload including `video_total_duration_sec` when sending reference videos. |
| Account Balance & Usage Audit | `GET /v1/skills/balance`, `GET /v1/skills/usage?key_id=...`, `GET /v1/skills/usage/summary` | Check available balance before batch runs; usage amounts are signed (negative = charge, positive = refund). |

### Routing & Scheduling Strategies

Override per-request routing via header `X-Schedule-Strategy` (for media & `/v1/responses`) or body field `strategy` (for `/v1/chat/completions`):

| Strategy | Value | Behavior |
|---|---|---|
| Balanced (default) | `balanced` | Automatically optimizes cost, success rate, and latency with failover |
| Lowest Cost | `cost_first` | Prefers the lowest-priced available lane |
| Highest Reliability | `reliability_first` | Prefers highest success-rate lane |
| Lowest Latency | `latency_first` | Sorts by speed without price cap |
| Highest Quality | `quality_first` | Prefers full-precision / high-bitrate lanes |

For strict deterministic routing/pricing, pin `lane_id` / `lane_ids` (`pinned_lane_id` / `pinned_lane_ids` on `/v1/pricing-estimate`). Pinned lanes do **not** fail over to unpinned lanes. Never pass `channel_id` as a lane selector.

---

## 4. Async Task Polling & Error Handling Rules

- Poll `GET /v1/tasks/{task_id}` (or pass `callback_url` on submission when supported).
- Detect completion strictly via `is_final == true` (or `status` in `["completed", "failed"]`).
- Backoff schedule: start ≥ 5s, multiply by 1.5 up to 60s with jitter; set total polling budget to **≥ 60 minutes** (p90 video tasks can take 55–75 min under peak load). Never treat a 2–3 min client timeout as failure or resubmit with a new ID (causes duplicate billing).
- On `status == "failed"`: branch programmatically on `error_class` (not Chinese display strings in `error`). Failed tasks do not charge; frozen amounts (`required_freeze_rmb`) are released automatically.
- On `410 task_expired`: task retention elapsed; download `output_url` promptly after completion.
- HTTP status actions: `401` → verify key / proxy header stripping; `402` → top up balance or raise key quota; `429` → wait `Retry-After` seconds.

---

## 5. Five Parameter Gotchas (Prevent Silent Default Fallbacks & Extra Charges)

1. **Send `value`, not UI display labels**: Always use `param_schema` option `value`s and verify response `param_adjustments` to confirm nothing fell back to defaults.
2. **Do not mix video request schemas**: `/v1/media/generate` uses `params: {...}`, whereas `/v1/videos/generations` and `/v1/audio/generations` take flat top-level fields. Mixing them silently drops parameters while still billing.
3. **Always pass `prompt` for video**: Submitting reference media without a `prompt` is rejected.
4. **Pass `video_total_duration_sec` when estimating with reference videos**: Omitting reference duration under-estimates `effective_total_rmb`; actual billing probes real media duration.
5. **Avoid inline base64 media in API calls**: Inline base64 incurs transfer fees (documented base rate ~⚡0.002/MB). Upload local files once via `POST /v1/files` and pass the returned URL instead.

---

## 6. Using the Bundled Zero-Dependency CLI (`aiapio-kit`)

When this repository is installed (`pip install .` / `uvx aiapio-kit`), you can automate setup, probing, and budgeting:

```bash
# Generate Claude Code, Codex CLI, and Cursor configs (works with any --base-url or --preset aiapio)
aiapio-kit init --tool all --preset aiapio --output-dir ./generated-configs

# Verify all 4 endpoints (/v1/models, /v1/chat/completions, /v1/messages, /v1/responses)
aiapio-kit verify --preset aiapio --dry-run
AIAPIO_API_KEY="<YOUR_API_KEY>" aiapio-kit verify --preset aiapio

# Estimate multimodal / multi-video-model project costs before running batches
aiapio-kit estimate --format markdown
```

---

## 7. Pre-Delivery Checklist

- [ ] API keys live only in server env / project `.env` (never in client code, git, or global skill folders)
- [ ] Smoke-tested against live endpoint with cheapest/shortest settings and logged `usage` / cost
- [ ] Async jobs terminate on `is_final == true`, use `client_request_id` idempotency, and handle `failed` via `error_class`
- [ ] Project-local `./API_MAP.md` matches the live `/v1/skills` catalog

---

## 8. License & Platform Service Terms Boundary

- **Open-Source Documentation & Code License (MIT)**: This `SKILL.md`, configuration templates, scripts, and the `aiapio-kit` Python CLI in `simonsxxs/shaouai-multi-protocol-api-kit` are released under the [MIT License](LICENSE) and may be freely inspected, modified, and used with any compatible API gateway.
- **AIAPIO / Shaou AI Live API Terms of Service**: Live API calls made to `https://aiapio.com` are separately governed by the platform's Terms of Service — restricted to registered users for personal or internal organizational applications (no API key resale, unauthorized third-party repackaging, or unlawful content). Users are solely responsible for all requests and outputs sent under their keys, and the platform may rate-limit or suspend abusive keys.
