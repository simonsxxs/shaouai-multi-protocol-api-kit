---
title: "Fixing Claude Code 404s, Codex SSE Timeouts, and MCP Drift: Field Notes"
description: "Production field notes on resolving Claude Code /v1/v1/messages 404s and background Haiku failures, OpenAI Codex CLI 15-second SSE timeouts on Responses wire_api, HTTP 200 body.error edge cases, and local stdio vs. remote Streamable HTTP MCP trade-offs."
canonical_url: "https://kit.aiapio.com/"
tags: ["llm", "mcp", "claude-code", "codex", "api"]
---

# Fixing Claude Code 404s, Codex SSE Timeouts, and MCP Drift: Field Notes

Over the past year, my daily development environment stopped being "one IDE talking to one LLM." On any given afternoon, I bounce between Claude Code for multi-file refactoring, OpenAI Codex CLI for quick shell-first debugging, Cursor for inline edits, and a handful of background Python scripts that run multimodal evaluation pipelines.

In theory, routing all of them through a single unified LLM gateway should simplify billing, failover, and observability. In practice, the first week I wired everything together broke in ways that looked deceptively simple on the surface—a plain `HTTP 404`, a silent stream drop at exactly 15 seconds, a hung Python script that received `HTTP 200 OK`, and six local MCP server processes quietly eating 1.8 GB of RAM in the background.

Most of those bugs had nothing to do with model quality. They happened at the **wire-protocol and transport boundaries**—specifically because modern coding agents no longer speak a single lowest-common-denominator `/v1/chat/completions` dialect.

These are my field notes from untangling all four failure modes in production, along with the exact config files, defensive retry wrappers, and honest architectural trade-offs I wish I had read before wiring up my stack.

---

## 1. Why Claude Code Throws `404` (and Why Chat-Completion Wrappers Break It Silently)

If you have ever pointed Claude Code at a proxy or multi-model gateway and immediately hit `404 Not Found`, there are usually **two separate causes**—and fixing only the first leaves you with mysterious intermittent 404s ten minutes into a session.

### Cause A: The `/v1/v1/messages` Double-Suffix Trap

Every developer conditioned by the OpenAI SDK reflexively appends `/v1` to base URLs. OpenAI clients expect `OPENAI_BASE_URL=https://example-gateway.com/v1` and append `/chat/completions` or `/responses`.

The Anthropic SDK—and Claude Code on top of it—does the opposite. It takes `ANTHROPIC_BASE_URL` as the **origin root** and appends `/v1/messages` itself. When you include `/v1` in `ANTHROPIC_BASE_URL`, Claude Code silently dispatches `POST /v1/v1/messages`, and the gateway returns `404`.

| Client | Base URL Convention | Final Path Dispatched |
|---|---|---|
| **Claude Code / Anthropic SDK** | `https://<gateway-host>` (**no** `/v1`) | `POST /v1/messages` and `POST /v1/messages/count_tokens` |
| **OpenAI Codex CLI** | `https://<gateway-host>/v1` (**with** `/v1`) | `POST /v1/responses` |
| **Cursor / OpenAI SDK** | `https://<gateway-host>/v1` (**with** `/v1`) | `POST /v1/chat/completions` |
| **Google GenAI SDK** | `https://<gateway-host>` (**no** `/v1`) | `POST /v1beta/models/{model}:generateContent` |

### Cause B: The Hidden Background Haiku Request

Even after stripping `/v1`, you will often see Claude Code answer your primary coding prompt cleanly—and then throw a `404` or `400` in the background when generating a conversation title, summarizing a compacted context window, or running fast sub-checks.

That happens because Claude Code routes auxiliary background tasks to a secondary lightweight model identifier controlled by `ANTHROPIC_DEFAULT_HAIKU_MODEL`. If your gateway uses a specific catalog ID for that tier and you only overrode `ANTHROPIC_MODEL`, the main loop works while background compaction fails.

### The Deeper Problem: Lossy Translation Proxies

Even when the URL is right, routing Claude Code through a proxy that translates Anthropic Messages into OpenAI `/v1/chat/completions` and back again introduces subtle regressions that burn hours of debugging:

1. **Dropped `thinking` blocks**: Extended thinking blocks carry structured signatures that must round-trip cleanly across multi-turn tool calls. Generic translators frequently strip or flatten them into plain text, breaking tool continuity.
2. **Corrupted `tool_use` / `input_json_delta` streaming**: Claude Code streams partial JSON tool arguments incrementally so it can render diffs and file edits live. Mismatched SSE event framing between OpenAI delta chunks and Anthropic `content_block_delta` frames causes malformed JSON tool calls mid-edit.
3. **Broken prompt caching (`cache_control`)**: Agentic coding sessions re-send massive repository prefixes on every turn. If an intermediate translation layer strips `cache_control` breakpoints, you silently lose cache reads and pay full input token rates on every single turn.
4. **Missing `/v1/messages/count_tokens`**: Claude Code calls `count_tokens` to decide when to compact context. Translators that stub or 404 this endpoint break proactive context management.

**The takeaway**: Avoid running a local format-translation shim between Claude Code and an upstream model. Either talk directly to Anthropic, or route through a gateway that terminates `POST /v1/messages` and `POST /v1/messages/count_tokens` natively without translating through Chat Completions.

---

## 2. Codex CLI, `wire_api = "responses"`, and the 15-Second SSE Disconnect

Switching over to OpenAI Codex CLI surfaced a completely different class of transport bug.

First, Codex CLI is built around OpenAI's **Responses API** (`POST /v1/responses`), not Chat Completions. If you force it through a legacy Chat Completions bridge, you lose structured reasoning summaries, consistent tool-call IDs, and stateful continuation via `previous_response_id`.

Second—and far more frustrating to diagnose—are **15-second mid-stream disconnects** on complex architectural prompts.

### Why Reasoning Models Trip Edge Proxy Timeouts

When you hand a reasoning model a dense 400-line race condition, the model may spend 15 to 80 seconds in internal chain-of-thought before emitting its first visible token.

In our own production benchmarks on identical reasoning prompts:
- **Non-streaming TTFB** averaged **81 seconds** (with production tail latencies reaching **163 seconds**).
- **Streaming SSE TTFB** dropped to roughly **3.5 seconds** (over 20x faster to first byte).

Even when streaming is enabled, however, long reasoning pauses *before* the first SSE delta mean zero bytes travel across the TCP socket. Standard CDNs, reverse proxies, corporate NAT gateways, and load balancers routinely enforce a **15-second idle read timeout** and send a TCP `RST` right before the model finishes thinking.

To prevent this cleanly, two things must happen together:
1. **Client side**: Always enforce `stream: true` for reasoning models, and configure Codex CLI explicitly with `wire_api = "responses"` inside an isolated profile file (so you don't overwrite your default `~/.codex/config.toml` or collide with Codex's reserved provider IDs: `openai`, `ollama`, and `lmstudio`).
2. **Gateway side**: The endpoint must send **pre-first-token SSE keepalive bytes** (SSE comment frames or heartbeat bytes) while waiting for the upstream model to emit its initial chunk, keeping every intermediate proxy timer reset without corrupting the JSON event stream.

### The Subtle Side Effect: `HTTP 200 OK` Containing `body.error`

Once you understand keepalive bytes, you immediately discover a nasty edge case that catches almost every developer who writes an HTTP client wrapper against streaming or long-running AI gateways.

To prevent 5–15 second reverse-proxy timeouts on *synchronous* endpoints (like non-streaming `/v1/chat/completions`, `/v1/responses`, or synchronous `/v1/images/generations`), many gateways flush HTTP `200 OK` headers plus leading whitespace keepalive bytes after ~5 seconds while waiting for upstream completion.

Because HTTP status headers are already committed on the wire, **if the upstream provider fails at second 42, the gateway cannot retroactively change the status code to `502` or `504`**. Instead, it closes the response with a valid JSON payload carrying an `"error"` object—still under `HTTP 200 OK`.

If your client code only checks `if resp.status_code == 200: return resp.json()`, your pipeline treats upstream failures as successful empty completions. Similarly, on long synchronous media jobs (for example, image generation exceeding an internal sync ceiling like 900 seconds), some gateways gracefully spill the job to a background worker and return `status: "generation_continues_in_background"` plus a `task_id`. Blindly retrying that response creates duplicate paid jobs.

We will handle both cases cleanly in the Python wrapper below.

---

## 3. Local `stdio` MCP Bloat vs. Remote Streamable HTTP MCP

Once your coding CLIs stop dropping connections, the next operational bottleneck is usually **Model Context Protocol (MCP) sprawl**.

The default MCP onboarding pattern encourages running local `stdio` servers via `npx -y ...` or `uvx ...` directly inside each client's config file. That works great for two servers on one laptop. By the time you have 6–8 tools wired into Claude Code, Cursor, Codex CLI, and Windsurf simultaneously, four problems compound quickly:

1. **Process & memory multiplication**: Each IDE or CLI window spawns its own child Node/Python runtimes per `stdio` server. Open three project windows and you quietly have 15–20 long-lived background interpreters burning RAM.
2. **Environment & version drift**: One teammate is on Node 20, another on Node 22, a third has a broken corporate Python SSL bundle—the exact same `mcp.json` passes on macOS and fails on Windows CI.
3. **Credential sprawl**: Every local `stdio` tool needs API keys pasted into `.cursor/mcp.json`, `~/.claude.json`, and shell profiles. Rotating a key means hunting down four files per developer.
4. **No centralized blast-radius control**: When a local agent loops on a paid tool (generation, external search, or API calls), local `stdio` scripts rarely enforce a shared daily spend circuit breaker or human approval gate.

### When Remote Streamable HTTP MCP Wins (and When Local `stdio` Still Wins)

Moving stateless cloud capabilities—model catalog discovery, log/billing inspection, RAG embeddings/reranking, and async media pipelines—onto a **remote Streamable HTTP MCP endpoint** eliminates local runtime installation entirely. You drop a single HTTPS URL and a scoped header into each client, and governance moves to the server:

- **Isolated MCP credentials**: Never reuse your primary production API key inside an interactive agent's `mcp.json`. Use a dedicated MCP sub-key that cannot mutate billing, delete workspaces, or access admin routes.
- **Least-privilege tool scopes**: Enable only read-only log/audit tools for debugging sessions; grant generation tools only when explicitly needed.
- **Human-in-the-loop approval gates & daily circuit breakers**: For multi-step workflows that trigger expensive downstream jobs, pause execution in a `waiting_approval` state until a human confirms, and enforce a hard daily credit ceiling per account/agent so a runaway loop halts cleanly instead of draining your balance overnight.

**Be honest about where local `stdio` still belongs**: Do not push *everything* to remote HTTP. If an MCP server needs direct read/write access to your local filesystem, uncommitted Git diffs, local Docker sockets, or private localhost databases, local `stdio` is faster, simpler, and keeps sensitive source code strictly off the wire. The pragmatic architecture in 2026 is hybrid: **local `stdio` for local machine state, remote Streamable HTTP for cloud APIs, observability, and metered compute**.

---

## 4. Production-Ready Configurations & Defensive Python Wrapper

Every configuration snippet below uses `<YOUR_API_KEY>` / `<YOUR_MCP_KEY>` placeholders. Keep real secrets in `.env` files excluded via `.gitignore`, or load them from your OS keychain.

### 4.1 `.env` Baseline for Multi-Protocol CLI Workflows

```dotenv
# Claude Code / Anthropic SDK — IMPORTANT: NO trailing /v1
ANTHROPIC_BASE_URL=https://aiapio.com
ANTHROPIC_AUTH_TOKEN=<YOUR_API_KEY>
ANTHROPIC_MODEL=claude-sonnet-5-6
ANTHROPIC_DEFAULT_HAIKU_MODEL=cl-haiku-4-5

# OpenAI SDK / Cursor / Generic OpenAI-compatible frameworks — WITH /v1
OPENAI_BASE_URL=https://aiapio.com/v1
OPENAI_API_KEY=<YOUR_API_KEY>

# Dedicated key for Codex CLI profile
AI_GATEWAY_API_KEY=<YOUR_API_KEY>

# Separate, scope-limited credential for Remote Streamable HTTP MCP
MCP_REMOTE_TOKEN=<YOUR_MCP_KEY>
```

> **Cursor verification gotcha**: When enabling `Override OpenAI Base URL` in `Settings → Models`, Cursor immediately sends a live probe request using your currently enabled model list. Add a valid gateway model ID (for example `gpt-6.3-astra` or `claude-sonnet-5-6`) to the custom model list **before** clicking Verify, otherwise the save check fails even with valid credentials.

### 4.2 Isolated Codex CLI Profile (`~/.codex/gateway.config.toml`)

Keep this in a standalone file and launch with `codex --profile gateway` so your default Codex setup stays untouched. Never name the provider `openai`, `ollama`, or `lmstudio` (reserved by Codex CLI).

```toml
# ~/.codex/gateway.config.toml
model = "gt-5.6-sol"
model_provider = "gateway"

[model_providers.gateway]
name = "Multi-Protocol Gateway"
base_url = "https://aiapio.com/v1"
env_key = "AI_GATEWAY_API_KEY"
wire_api = "responses"
```

```bash
export AI_GATEWAY_API_KEY="<YOUR_API_KEY>"
codex --profile gateway
```

### 4.3 Remote Streamable HTTP `mcp.json` (Zero Local Python/Node Runtime)

Works across Cursor, Claude Code, VS Code/Windsurf, and other Streamable HTTP MCP clients:

```json
{
  "mcpServers": {
    "gateway-remote-mcp": {
      "type": "streamable-http",
      "url": "https://aiapio.com/api/v1/mcp",
      "headers": {
        "Authorization": "Bearer <YOUR_MCP_KEY>"
      }
    }
  }
}
```

### 4.4 Defensive Python Wrapper: `HTTP 200` `body.error`, Idempotent Retries & Budget Circuit Breaker

This `httpx` wrapper captures the four guardrails that actually save money and prevent silent bugs in production:
1. Inspects `body.error` even when `status_code == 200`;
2. Detects async spillover (`generation_continues_in_background`) so it never double-submits;
3. Attaches a deterministic `client_request_id` (<=128 bytes) and retries **only** transient errors (`429`, `502`, `503`, `504`, network timeouts)—never retrying `402` budget stops or `400`/`422` schema errors;
4. Enforces a client-side session spend ceiling before dispatching calls.

```python
import os
import random
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

import httpx

TRANSIENT_HTTP_CODES = {429, 502, 503, 504}


class GatewayError(RuntimeError):
    """Non-retryable gateway error (e.g., 400, 401, 402 budget cap, 422)."""


class TransientGatewayError(RuntimeError):
    """Retryable network or upstream saturation error."""


@dataclass
class SafeGatewayClient:
    base_url: str = "https://aiapio.com"
    api_key: str = field(default_factory=lambda: os.environ["OPENAI_API_KEY"])
    session_budget_limit: float = 5.0  # Client-side hard stop per run
    spent_credits: float = 0.0
    max_retries: int = 3
    timeout_sec: float = 120.0

    def _headers(self, idempotency_key: str, strategy: str = "balanced") -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-Schedule-Strategy": strategy,
            "X-Client-Request-Id": idempotency_key[:128],
        }

    def estimate_and_guard(self, model: str, params: Dict[str, Any]) -> float:
        """Optional pre-flight cost quote before triggering metered jobs."""
        url = f"{self.base_url.rstrip('/')}/v1/pricing-estimate"
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(
                url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": model, "params": params},
            )
        if resp.status_code != 200:
            raise GatewayError(f"Pre-flight quote failed ({resp.status_code}): {resp.text}")
        data = resp.json()
        estimated = float(data.get("max_effective_total_rmb") or data.get("effective_total_rmb") or 0.0)
        if self.spent_credits + estimated > self.session_budget_limit:
            raise GatewayError(
                f"Budget circuit breaker tripped: spent={self.spent_credits:.3f}, "
                f"next_max={estimated:.3f}, limit={self.session_budget_limit:.3f}"
            )
        return estimated

    def post_json_safe(
        self,
        path: str,
        payload: Dict[str, Any],
        *,
        strategy: str = "balanced",
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """POST with HTTP-200 body.error inspection and idempotent backoff."""
        req_id = (idempotency_key or f"req-{uuid.uuid4().hex}")[:128]
        url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"
        body = {**payload, "client_request_id": req_id}

        last_exc: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_sec) as client:
                    resp = client.post(url, headers=self._headers(req_id, strategy), json=body)

                if resp.status_code == 402:
                    raise GatewayError(f"HTTP 402 key/wallet budget ceiling reached: {resp.text}")
                if resp.status_code in TRANSIENT_HTTP_CODES:
                    raise TransientGatewayError(f"HTTP {resp.status_code}: {resp.text[:300]}")
                if resp.status_code >= 400:
                    raise GatewayError(f"HTTP {resp.status_code}: {resp.text[:500]}")

                data = resp.json()

                # Critical guard: keepalive whitespace locks HTTP status to 200 OK
                # even if upstream fails later; always inspect body.error.
                if data.get("error"):
                    err = data["error"]
                    err_code = str(err.get("code", "")).lower()
                    if any(k in err_code for k in ("rate_limit", "overloaded", "timeout", "unavailable")):
                        raise TransientGatewayError(f"HTTP 200 body.error (retryable): {err}")
                    raise GatewayError(f"HTTP 200 body.error (fatal): {err}")

                # Never blindly retry if a sync job spilled to background async execution.
                if data.get("status") == "generation_continues_in_background":
                    return {"async_spillover": True, "task_id": data.get("task_id"), "raw": data}

                return data

            except (httpx.TimeoutException, httpx.NetworkError, TransientGatewayError) as exc:
                last_exc = exc
                if attempt >= self.max_retries:
                    break
                sleep_s = min(15.0, (2 ** attempt) + random.uniform(0.2, 0.9))
                time.sleep(sleep_s)

        raise TransientGatewayError(f"Exhausted {self.max_retries} retries for {req_id}: {last_exc}")


if __name__ == "__main__":
    # Usage: export OPENAI_API_KEY="<YOUR_API_KEY>"
    gw = SafeGatewayClient(session_budget_limit=2.0)
    result = gw.post_json_safe(
        "/v1/chat/completions",
        {
            "model": "deepseek-v4.1-flash-1214",
            "messages": [{"role": "user", "content": "Return JSON: {\"ok\": true}"}],
            "stream": False,  # Always use stream=True for deep reasoning prompts
        },
        strategy="reliability_first",
    )
    print(result.get("choices", [{}])[0].get("message", {}).get("content"))
```

### Three Extra Guardrails Worth Knowing Before Shipping Multimodal Pipelines

If your agents also trigger image or video generation, three subtle rules prevent 90% of surprise invoices and timeouts:
- **Avoid base64 inline uploads**: Inline base64 media payloads often incur transfer fees (e.g., `0.002 credits/MB`). Upload local files once to a presigned file endpoint (like `POST /v1/files`, up to 50 MB) and pass the resulting URL instead.
- **Use true async invoke for image/video**: Synchronous `/v1/images/generations` calls routinely block for 40–50 seconds; peak-hour async image p90 can stretch toward 60 minutes and video p90 toward 55–75 minutes. Submit via an async endpoint (`POST /api/v1/model-runtime/invoke`), pass a `client_request_id`, and consume `HMAC-SHA256` webhooks or exponential-backoff polling (`is_final: true`) instead of setting an aggressive 2-minute client timeout that retries in a loop.
- **Watch silent expensive failover**: Make sure your gateway does not silently fail over from a cheap lane to a 5x–10x fallback lane without your consent. Prefer gateways that halt without charging and return an explicit `retry_offer` when fallback pricing crosses a multiplier threshold (for instance, >=2x and >0.5 credits higher than the original quote).

---

## 5. Honest Trade-offs: Direct Official APIs vs. OpenRouter / LiteLLM vs. Multi-Protocol Gateways

No routing architecture is universally right. Here is how the four common approaches actually compare once you run them for more than a weekend:

| Approach | Wire-Protocol Fidelity | Ops Overhead | Best Fit | Main Downside |
|---|---|---|---|---|
| **Direct Official APIs** (Anthropic / OpenAI / Google) | Native first-party | Low for 1 vendor; high billing/key sprawl across 4+ vendors | Regulated enterprise workloads, single-model apps, direct BAA/DPA requirements | Separate wallets, separate rate-limit/spend controls, separate audit logs |
| **OpenRouter** | Primarily OpenAI Chat Completions centric | Very low | Rapid model experimentation via standard OpenAI SDKs | Non-Chat protocols (Responses, native Anthropic features, Gemini `v1beta`) can hit translation edge cases |
| **Self-Hosted LiteLLM** | Broad, configurable | Medium–High (upgrades, Redis/DB, keeping up with upstream wire changes) | Teams with dedicated platform engineers and strict VPC data-residency policies | You own every proxy regression whenever Claude Code or Codex ships a new protocol field |
| **Native Multi-Protocol Gateway** | Native passthrough across Messages, Responses, Chat, Gemini `v1beta` | Low (single key, single audit log, per-key `402` caps) | Developers & teams mixing Claude Code + Codex CLI + Cursor + multimodal/MCP pipelines | Adds one third-party network hop; not suitable when compliance mandates direct-to-vendor legal contracts |

### When You Should **Not** Use Any Multi-Protocol Gateway

Skip gateways completely if any of these apply to you:
1. **Hard legal or compliance boundaries**: If your organization requires a signed HIPAA BAA, enterprise DPA, or contractual zero-data-retention agreement directly with Anthropic, OpenAI, or Google, connect directly to the first-party APIs or via AWS Bedrock / Google Vertex AI / Azure OpenAI.
2. **Low-frequency single-model work**: If you only use Claude Code occasionally with one Anthropic account—or mostly chat in web apps—setting up a gateway adds an unnecessary hop with no meaningful return.
3. **In-house VPC proxy mandate**: If all outbound LLM traffic must terminate inside your own AWS/GCP VPC with custom PII redaction before leaving your perimeter, run and maintain self-hosted LiteLLM (or your own thin Envoy/Go proxy) internally.

A native multi-protocol gateway only earns its place when the operational tax of juggling multiple billing accounts, incompatible CLI wire formats, runaway agent spend, and fragmented local MCP tooling starts costing you real engineering time every week.

---

## Disclosure

These field notes come directly from building and operating **ShaouAI / AIAPIO**, which I maintain for multi-model developer and multimodal workflows. As of our December 29, 2026 live endpoint catalog, the gateway exposes **186 models** across **4 native wire protocols** (`POST /v1/messages`, `POST /v1/responses`, `POST /v1/chat/completions`, and Gemini `v1beta`), **53 OpenAPI 3.1 paths**, and **52 Streamable HTTP MCP tools** with isolated MCP keys, per-key `402` budget ceilings, and 5 selectable routing strategies (`balanced`, `cost_first`, `reliability_first`, `latency_first`, `quality_first`).

If you want to inspect the protocol configs or run the 4-endpoint probe against your own gateway (or ours), everything is open-source under MIT:
- **Open-source CLI & config templates**: [`shaouai-multi-protocol-api-kit`](https://github.com/simonsxxs/shaouai-multi-protocol-api-kit) (`npx aiapio-kit`)
- **Prepaid developer keys (one-time top-up, no subscription)**: [kit.aiapio.com](https://kit.aiapio.com)
- **High-volume coding & team multi-model routing**: [shaouai.com/token/](https://shaouai.com/token/)

If you have hit other weird wire-protocol edge cases with Claude Code, Codex CLI, or Streamable HTTP MCP clients, drop the failing request shape or error payload in the comments—I keep a running test matrix of these quirks and am happy to help debug them.

---

> Canonical source: [https://kit.aiapio.com/](https://kit.aiapio.com/)
