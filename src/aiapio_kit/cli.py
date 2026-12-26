"""Unified CLI entrypoint for `aiapio-kit`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from . import __version__
from .estimate import (
    build_default_demo,
    build_single_batch_estimate,
    format_estimate_markdown,
    format_estimate_text,
    load_estimate_from_json,
)
from .init_config import SUPPORTED_TOOLS, generate_configs, write_configs
from .presets import DEFAULT_PRESET, PRESETS, resolve_host
from .verify import ALL_ENDPOINTS, format_verify_report, resolve_api_key, run_verify


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aiapio-kit",
        description=(
            "Multi-protocol LLM gateway verifier (Chat / Claude Messages / OpenAI Responses), "
            "Claude Code / Codex CLI / Cursor config generator, and multimodal AI video cost estimator."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- verify ---
    p_verify = subparsers.add_parser(
        "verify",
        help="Probe /v1/models, /v1/chat/completions, /v1/messages, and /v1/responses.",
    )
    p_verify.add_argument(
        "--preset",
        default=DEFAULT_PRESET,
        choices=sorted(PRESETS.keys()),
        help=f"Gateway preset (default: {DEFAULT_PRESET}).",
    )
    p_verify.add_argument(
        "--base-url",
        default=None,
        help="Custom gateway base URL (gateway-neutral; trailing /v1 is normalized automatically).",
    )
    p_verify.add_argument(
        "--api-key",
        default=None,
        help="API key (defaults to AIAPIO_API_KEY / OPENAI_API_KEY / ANTHROPIC_AUTH_TOKEN env vars).",
    )
    p_verify.add_argument("--chat-model", default=None, help="Model ID for /v1/chat/completions.")
    p_verify.add_argument("--claude-model", default=None, help="Model ID for /v1/messages.")
    p_verify.add_argument("--responses-model", default=None, help="Model ID for /v1/responses.")
    p_verify.add_argument(
        "--endpoints",
        default=",".join(ALL_ENDPOINTS),
        help="Comma-separated endpoints to probe (models,chat,messages,responses).",
    )
    p_verify.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="Per-request HTTP timeout in seconds (default: 30).",
    )
    p_verify.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned endpoints & sanitized payloads without making network requests.",
    )
    p_verify.add_argument("--json", action="store_true", help="Output structured JSON.")

    # --- init ---
    p_init = subparsers.add_parser(
        "init",
        help="Export ready-to-use configs for Claude Code, Codex CLI, and Cursor.",
    )
    p_init.add_argument(
        "--tool",
        default="all",
        choices=list(SUPPORTED_TOOLS),
        help="Target tool config to generate (default: all).",
    )
    p_init.add_argument(
        "--preset",
        default=DEFAULT_PRESET,
        choices=sorted(PRESETS.keys()),
        help=f"Gateway preset (default: {DEFAULT_PRESET}).",
    )
    p_init.add_argument(
        "--base-url",
        default=None,
        help="Custom gateway base URL (trailing /v1 is automatically stripped for Claude Code and added for Codex/Cursor).",
    )
    p_init.add_argument("--provider-id", default=None, help="Codex model_provider key.")
    p_init.add_argument("--provider-name", default=None, help="Codex provider display name.")
    p_init.add_argument("--env-key", default=None, help="Environment variable name for Codex key.")
    p_init.add_argument("--chat-model", default=None, help="Default Chat/Cursor model ID.")
    p_init.add_argument("--claude-model", default=None, help="Default Claude Sonnet model ID.")
    p_init.add_argument("--responses-model", default=None, help="Default Codex Responses model ID.")
    p_init.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Write generated config files into this directory instead of printing to stdout.",
    )
    p_init.add_argument("--json", action="store_true", help="Output generated files as JSON.")

    # --- estimate ---
    p_est = subparsers.add_parser(
        "estimate",
        help="Estimate multimodal AI video project cost (per-sec / per-req / ref video / retries).",
    )
    p_est.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to a custom JSON budget plan file.",
    )
    p_est.add_argument("--model", default=None, help="Quick single-batch mode: model hint (e.g. seedance-2-5).")
    p_est.add_argument(
        "--billing-unit",
        default="per_second",
        choices=["per_second", "per_request"],
        help="Quick single-batch mode: billing unit (default: per_second).",
    )
    p_est.add_argument("--unit-price", type=float, default=0.50, help="Quick mode: unit price placeholder.")
    p_est.add_argument("--shots", type=int, default=10, help="Quick mode: target shot count.")
    p_est.add_argument("--duration", type=float, default=5.0, help="Quick mode: output seconds per shot.")
    p_est.add_argument(
        "--ref-duration",
        type=float,
        default=0.0,
        help="Quick mode: reference video seconds per shot (added to billable seconds for per_second models).",
    )
    p_est.add_argument("--retry", type=float, default=1.8, help="Quick mode: average retry multiplier.")
    p_est.add_argument("--sunk-sub", type=float, default=0.0, help="Quick mode: monthly sunk subscriptions.")
    p_est.add_argument("--currency", default="CNY", choices=["CNY", "USD"], help="Display currency.")
    p_est.add_argument(
        "--format",
        default="text",
        choices=["text", "markdown", "json"],
        help="Output format (default: text).",
    )
    p_est.add_argument("--json", action="store_true", help="Shortcut for --format json.")

    return parser


def _handle_verify(args: argparse.Namespace) -> int:
    host, had_v1, preset = resolve_host(args.base_url, args.preset)
    endpoints = [ep.strip() for ep in args.endpoints.split(",") if ep.strip()]
    api_key = resolve_api_key(args.api_key, preset.env_key)

    if not args.dry_run and not api_key:
        print(
            "[ERROR] No API key detected. Set AIAPIO_API_KEY (or pass --api-key) "
            "or run with --dry-run to preview endpoints.",
            file=sys.stderr,
        )
        return 2

    summary = run_verify(
        base_host=host,
        api_key=api_key,
        chat_model=args.chat_model or preset.chat_model,
        claude_model=args.claude_model or preset.claude_model,
        responses_model=args.responses_model or preset.responses_model,
        endpoints=endpoints,
        timeout=args.timeout,
        dry_run=args.dry_run,
    )
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(format_verify_report(summary, had_v1_stripped=had_v1))
    return 0 if summary["all_ok"] else 1


def _handle_init(args: argparse.Namespace) -> int:
    host, had_v1, preset = resolve_host(args.base_url, args.preset)
    is_custom_url = bool(args.base_url and host != preset.base_host)
    provider_id = args.provider_id or ("custom" if is_custom_url else preset.provider_id)
    provider_name = args.provider_name or ("Custom Gateway" if is_custom_url else preset.display_name)
    env_key = args.env_key or ("LLM_API_KEY" if is_custom_url else preset.env_key)

    files = generate_configs(
        tool=args.tool,
        base_host=host,
        provider_id=provider_id,
        provider_name=provider_name,
        env_key=env_key,
        chat_model=args.chat_model or preset.chat_model,
        claude_model=args.claude_model or preset.claude_model,
        opus_model=preset.claude_opus_model,
        haiku_model=preset.claude_haiku_model,
        responses_model=args.responses_model or preset.responses_model,
    )

    if args.output_dir is not None:
        written = write_configs(files, args.output_dir)
        if args.json:
            print(
                json.dumps(
                    {
                        "base_host": host,
                        "had_v1_stripped": had_v1,
                        "written_files": [str(p) for p in written],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            if had_v1:
                print(
                    "[NOTE] Normalized trailing '/v1': Claude Code uses host root, Codex/Cursor use /v1.",
                    file=sys.stderr,
                )
            for path in written:
                print(f"[WROTE] {path}")
        return 0

    if args.json:
        print(
            json.dumps(
                {
                    "base_host": host,
                    "had_v1_stripped": had_v1,
                    "files": files,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if had_v1:
        print(
            "[NOTE] Normalized trailing '/v1': Claude Code uses host root, Codex/Cursor use /v1.\n",
            file=sys.stderr,
        )
    parts: List[str] = []
    for filename, content in files.items():
        parts.append(f"===== {filename} =====\n{content.rstrip()}\n")
    print("\n".join(parts))
    return 0


def _handle_estimate(args: argparse.Namespace) -> int:
    if args.config is not None:
        result = load_estimate_from_json(args.config)
    elif args.model:
        result = build_single_batch_estimate(
            model=args.model,
            billing_unit=args.billing_unit,
            unit_price=args.unit_price,
            shots=args.shots,
            duration=args.duration,
            ref_duration=args.ref_duration,
            retry=args.retry,
            sunk_sub=args.sunk_sub,
            currency=args.currency,
        )
    else:
        result = build_default_demo()

    fmt = "json" if args.json else args.format
    if fmt == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif fmt == "markdown":
        print(format_estimate_markdown(result))
    else:
        print(format_estimate_text(result))
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "verify":
            return _handle_verify(args)
        if args.command == "init":
            return _handle_init(args)
        if args.command == "estimate":
            return _handle_estimate(args)
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2
    return 0
