"""Four-endpoint multi-protocol API verifier (stdlib only)."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

ALL_ENDPOINTS: Tuple[str, ...] = ("models", "chat", "messages", "responses")


@dataclass
class EndpointSpec:
    name: str
    title: str
    method: str
    url: str
    headers: Dict[str, str]
    payload: Optional[Dict[str, Any]] = None


@dataclass
class CheckResult:
    name: str
    title: str
    method: str
    url: str
    ok: bool
    status_code: int
    latency_ms: int
    preview: str
    hint: str = ""
    dry_run: bool = False


def mask_api_key(key: str) -> str:
    """Mask an API key for safe terminal/JSON output."""
    if not key:
        return "<NOT_SET>"
    if key == "<YOUR_API_KEY>":
        return "<YOUR_API_KEY>"
    if len(key) <= 10:
        return "****"
    return f"{key[:6]}...{key[-4:]}"


def resolve_api_key(explicit_key: Optional[str] = None, env_key: str = "AIAPIO_API_KEY") -> str:
    """Resolve API key from explicit CLI flag or standard environment variables."""
    candidates = [
        explicit_key,
        os.environ.get(env_key),
        os.environ.get("AIAPIO_API_KEY"),
        os.environ.get("OPENAI_API_KEY"),
        os.environ.get("ANTHROPIC_AUTH_TOKEN"),
        os.environ.get("ANTHROPIC_API_KEY"),
    ]
    for candidate in candidates:
        if candidate and candidate.strip() and candidate.strip() != "<YOUR_API_KEY>":
            return candidate.strip()
    return ""


def diagnose_http_status(endpoint_name: str, status_code: int, preview: str = "") -> str:
    """Return an actionable diagnostic hint for common gateway HTTP status codes."""
    if status_code == 200:
        return ""
    if status_code == 401:
        return (
            "Auth rejected (401): check key formatting and whether a local proxy "
            "stripped Authorization / x-api-key headers."
        )
    if status_code == 402:
        return (
            "Insufficient funds or key quota exceeded (402): check account balance "
            "(GET /v1/skills/balance) or per-key spend limits."
        )
    if status_code == 404:
        if endpoint_name == "messages":
            return (
                "Endpoint or model not found (404): for Claude Code ensure ANTHROPIC_BASE_URL "
                "does NOT end with /v1 (otherwise clients request /v1/v1/messages), and verify model ID via GET /v1/models."
            )
        return (
            "Endpoint or model not found (404): verify the gateway supports this protocol "
            "and confirm the exact model ID via GET /v1/models."
        )
    if status_code == 429:
        return "Rate limited (429): respect Retry-After header and check per-key RPM limits."
    if status_code in (502, 503, 504):
        return (
            f"Upstream/gateway error ({status_code}): keep stream=true enabled and increase "
            "client read timeout; retry with exponential backoff."
        )
    if status_code == 0:
        return (
            "Network/connection error: verify DNS, HTTPS reachability, proxy env vars, "
            "or try increasing --timeout."
        )
    if "previous_response_not_found" in preview:
        return "Session expired (>2h on /v1/responses): start a fresh session; API key is still valid."
    return f"Unexpected HTTP {status_code}: inspect response preview and gateway error guide."


def build_endpoint_specs(
    base_host: str,
    api_key: str,
    chat_model: str,
    claude_model: str,
    responses_model: str,
    selected: Sequence[str] = ALL_ENDPOINTS,
) -> List[EndpointSpec]:
    """Build the ordered list of protocol probe specifications."""
    host = base_host.rstrip("/")
    catalog: Dict[str, EndpointSpec] = {
        "models": EndpointSpec(
            name="models",
            title="GET /v1/models (Key & Live Model Catalog)",
            method="GET",
            url=f"{host}/v1/models",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
            payload=None,
        ),
        "chat": EndpointSpec(
            name="chat",
            title="POST /v1/chat/completions (OpenAI Chat Completions SSE)",
            method="POST",
            url=f"{host}/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            payload={
                "model": chat_model,
                "messages": [{"role": "user", "content": "Reply OK only."}],
                "max_tokens": 16,
                "stream": True,
            },
        ),
        "messages": EndpointSpec(
            name="messages",
            title="POST /v1/messages (Claude Messages Native SSE)",
            method="POST",
            url=f"{host}/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            payload={
                "model": claude_model,
                "max_tokens": 32,
                "messages": [{"role": "user", "content": "Reply OK only."}],
                "stream": True,
            },
        ),
        "responses": EndpointSpec(
            name="responses",
            title="POST /v1/responses (OpenAI Responses Native SSE)",
            method="POST",
            url=f"{host}/v1/responses",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            payload={
                "model": responses_model,
                "input": "Reply OK only.",
                "stream": True,
            },
        ),
    }

    specs: List[EndpointSpec] = []
    for ep in selected:
        key = ep.strip().lower()
        if key not in catalog:
            valid = ", ".join(ALL_ENDPOINTS)
            raise ValueError(f"Unknown endpoint {ep!r}. Choose from: {valid}")
        specs.append(catalog[key])
    return specs


def _default_transport(
    method: str,
    url: str,
    headers: Dict[str, str],
    body: Optional[bytes],
    timeout: float,
) -> Tuple[int, str]:
    req = urllib.request.Request(url=url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(512)
            return int(resp.status), raw.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        try:
            raw = err.read(512)
            preview = raw.decode("utf-8", errors="replace")
        except Exception:
            preview = str(err)
        return int(err.code), preview
    except Exception as exc:  # noqa: BLE001
        return 0, f"{type(exc).__name__}: {exc}"


def run_verify(
    base_host: str,
    api_key: str,
    chat_model: str,
    claude_model: str,
    responses_model: str,
    endpoints: Iterable[str] = ALL_ENDPOINTS,
    timeout: float = 30.0,
    dry_run: bool = False,
    transport: Optional[
        Callable[[str, str, Dict[str, str], Optional[bytes], float], Tuple[int, str]]
    ] = None,
) -> Dict[str, Any]:
    """Execute protocol probes and return a structured summary dict."""
    selected = list(endpoints)
    effective_key = api_key or ("<YOUR_API_KEY>" if dry_run else "")
    specs = build_endpoint_specs(
        base_host=base_host,
        api_key=effective_key,
        chat_model=chat_model,
        claude_model=claude_model,
        responses_model=responses_model,
        selected=selected,
    )

    send = transport or _default_transport
    results: List[CheckResult] = []

    for spec in specs:
        if dry_run:
            preview_obj = {
                "headers": {
                    k: (mask_api_key(v.replace("Bearer ", "")) if k.lower() in ("authorization", "x-api-key") else v)
                    for k, v in spec.headers.items()
                },
                "payload": spec.payload,
            }
            results.append(
                CheckResult(
                    name=spec.name,
                    title=spec.title,
                    method=spec.method,
                    url=spec.url,
                    ok=True,
                    status_code=0,
                    latency_ms=0,
                    preview=json.dumps(preview_obj, ensure_ascii=False),
                    hint="Dry-run mode: no network request sent.",
                    dry_run=True,
                )
            )
            continue

        body_bytes = (
            json.dumps(spec.payload, ensure_ascii=False).encode("utf-8")
            if spec.payload is not None
            else None
        )
        t0 = time.monotonic()
        status_code, preview = send(spec.method, spec.url, spec.headers, body_bytes, timeout)
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        ok = status_code == 200
        hint = diagnose_http_status(spec.name, status_code, preview)
        results.append(
            CheckResult(
                name=spec.name,
                title=spec.title,
                method=spec.method,
                url=spec.url,
                ok=ok,
                status_code=status_code,
                latency_ms=elapsed_ms,
                preview=preview[:400],
                hint=hint,
                dry_run=False,
            )
        )

    passed = sum(1 for r in results if r.ok)
    all_ok = passed == len(results)
    return {
        "base_host": base_host,
        "api_key_masked": mask_api_key(effective_key),
        "dry_run": dry_run,
        "all_ok": all_ok,
        "passed": passed,
        "total": len(results),
        "results": [asdict(r) for r in results],
    }


def format_verify_report(summary: Dict[str, Any], had_v1_stripped: bool = False) -> str:
    """Format verification results into human-readable terminal text."""
    lines: List[str] = [
        "======================================================================",
        "aiapio-kit Multi-Protocol Gateway Verification",
        f"Host : {summary['base_host']}",
        f"Key  : {summary['api_key_masked']}",
        f"Mode : {'DRY-RUN (no network calls)' if summary['dry_run'] else 'LIVE PROBE'}",
        "======================================================================",
    ]
    if had_v1_stripped:
        lines.append(
            "[NOTE] Stripped trailing '/v1' from --base-url so /v1/messages will NOT hit /v1/v1/messages."
        )

    for idx, item in enumerate(summary["results"], 1):
        tag = "DRY " if item["dry_run"] else ("PASS" if item["ok"] else "FAIL")
        status_str = "DRY-RUN" if item["dry_run"] else f"HTTP {item['status_code']} ({item['latency_ms']}ms)"
        lines.append(f"[{tag}] {idx}/{summary['total']} {item['title']}")
        lines.append(f"       {item['method']} {item['url']} -> {status_str}")
        if item["preview"]:
            compact = item["preview"].replace("\n", " ")[:240]
            lines.append(f"       Preview: {compact}")
        if item["hint"]:
            lines.append(f"       Hint   : {item['hint']}")

    lines.append("----------------------------------------------------------------------")
    if summary["dry_run"]:
        lines.append(
            f"[OK] Planned {summary['total']} protocol check(s). Re-run without --dry-run and with AIAPIO_API_KEY set to test live."
        )
    elif summary["all_ok"]:
        lines.append(
            f"[OK] All {summary['passed']}/{summary['total']} protocol checks returned HTTP 200."
        )
    else:
        lines.append(
            f"[FAIL] {summary['passed']}/{summary['total']} checks passed. "
            "Troubleshooting guide: https://api.shaouai.com/zh-CN/guides/api-errors/"
        )
    lines.append("======================================================================")
    return "\n".join(lines)
