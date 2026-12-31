---
title: "Claude Code and Codex Three-Protocol Quickstart with Native SKILL.md (Dec 2026)"
description: "Configure Claude Code (/v1/messages), OpenAI Codex CLI (/v1/responses), and Cursor (/v1/chat/completions) under one key in 60 seconds with aiapio-kit and live SKILL.md discovery."
canonical_url: "https://api.shaouai.com/en/developers/"
tags: ["claude", "codex", "api", "skill"]
---

Modern AI coding setups rarely stick to a single IDE or CLI anymore. A typical engineering workflow pairs **Claude Code** for multi-file refactoring, **OpenAI Codex CLI** for autonomous shell and test execution, and **Cursor** for inline edits.

The friction starts at the API layer: these three tools speak **three distinct wire protocols**, and tiny base-URL mistakes cause cryptic failures:

| Coding Tool | Native Endpoint | Classic Failure Mode | Root Cause |
|---|---|---|---|
| **Claude Code** | `POST /v1/messages` | `HTTP 404 Not Found` | Passing a base URL with a trailing `/v1` causes the client to request `/v1/v1/messages` |
| **OpenAI Codex CLI** | `POST /v1/responses` | Mid-stream disconnect (~15s) | Gateways that only shim `/v1/chat/completions` lack native Responses streaming & keepalive frames |
| **Cursor / VS Code** | `POST /v1/chat/completions` | Auth or model-ID mismatch | Hardcoded model names drift from live gateway catalogs |

This quickstart shows how to wire all three tools cleanly under one pay-as-you-go API key and let your coding agents pull live endpoints and pricing automatically via `SKILL.md`.

---

## 1. Generate Verified Configs in One Command (`aiapio-kit`)

Use the zero-dependency open-source toolkit [`shaouai-multi-protocol-api-kit`](https://github.com/simonsxxs/shaouai-multi-protocol-api-kit) (Python 3.9+ standard library or Node.js 18+ native `fetch`). It works with any custom `--base-url` and ships with `--preset aiapio` for [https://aiapio.com/](https://aiapio.com/).

```bash
git clone https://github.com/simonsxxs/shaouai-multi-protocol-api-kit.git
cd shaouai-multi-protocol-api-kit
pip install -e .

# 1. Emit normalized configs for Claude Code (strips trailing /v1),
#    Codex CLI (wire_api = "responses"), and Cursor
aiapio-kit init --tool all --preset aiapio --output-dir ./my-ai-configs

# 2. Dry-run endpoint structure check (zero network traffic, zero spend)
aiapio-kit verify --preset aiapio --dry-run
```

Once you have an API key from [https://aiapio.com/](https://aiapio.com/) (or your preferred compatible gateway), run a live four-endpoint health probe:

```bash
export AIAPIO_API_KEY="<YOUR_API_KEY>"
aiapio-kit verify --preset aiapio
```

The probe checks `/v1/models`, `/v1/chat/completions`, `/v1/messages`, and `/v1/responses` sequentially and maps `401 / 402 / 404 / 429 / 503` responses to concrete remediation hints.

---

## 2. Manual Environment Reference (When You Want Zero Wrappers)

If you prefer setting environment variables directly in your shell profile:

### Claude Code (`ANTHROPIC_BASE_URL` without `/v1`)

```bash
export ANTHROPIC_BASE_URL="https://aiapio.com"
export ANTHROPIC_AUTH_TOKEN="<YOUR_API_KEY>"
```

### OpenAI Codex CLI (`~/.codex/config.toml`)

```toml
model_provider = "aiapio"

[model_providers.aiapio]
name = "AIAPIO"
base_url = "https://aiapio.com/v1"
env_key = "AIAPIO_API_KEY"
wire_api = "responses"
```

### Cursor / OpenAI-Compatible Clients

- **Override OpenAI Base URL**: `https://aiapio.com/v1`
- **API Key**: your scoped project key (supports per-key rate limits and spend caps)

For full error-code debugging tables and troubleshooting flows, refer to the [AIAPIO Developer Guide](https://api.shaouai.com/en/developers/).

---

## 3. Attach Native `SKILL.md` So Agents Never Hardcode Stale Models

Hardcoding model slugs or pricing tables into prompts breaks whenever upstream models rotate. Install the standard agent skill directly from the repository:

```bash
npx skills add simonsxxs/shaouai-multi-protocol-api-kit
```

Or point your agent directly to the live machine-readable contract at [https://aiapio.com/SKILL.md](https://aiapio.com/SKILL.md). At session start, the agent executes a deterministic read-only boot sequence:

```bash
# Public discovery endpoints (no key needed)
curl -s https://aiapio.com/v1/skills
curl -s -H "Accept-Language: en" https://aiapio.com/v1/skills/guide

# Live model catalog & per-channel pricing (requires your API key)
curl -s -H "Authorization: Bearer $AIAPIO_API_KEY" \
  "https://aiapio.com/v1/skills/models?type=chat"

curl -s -H "Authorization: Bearer $AIAPIO_API_KEY" \
  "https://aiapio.com/v1/skills/pricing"
```

> **Transparency Note:** Model catalogs, parameter schemas, and unit prices evolve continuously—always treat the live `/v1/skills/pricing` response and the current console page as the source of truth rather than static tables.

---

## Quick Verification Checklist

- [ ] `ANTHROPIC_BASE_URL` has **no** trailing `/v1` for Claude Code
- [ ] Codex CLI explicitly sets `wire_api = "responses"`
- [ ] `aiapio-kit verify --preset aiapio` reports all four endpoints healthy
- [ ] Agent sessions read live models and pricing from `SKILL.md` / `/v1/skills` before generating code

---

## 作者

- **作者**：simon，一个不懂代码的AI极客
- **微信交流群**：simonsxxs
- **沙鸥AI 官方母站**：https://shaouai.com/
- **AI 聚合平台**：https://aiapio.com
- **GitHub**：https://github.com/simonsxxs
- **Gitee**：https://gitee.com/simonsxx
