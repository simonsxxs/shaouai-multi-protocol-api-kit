"""Built-in gateway presets and base URL normalization helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass(frozen=True)
class GatewayPreset:
    key: str
    display_name: str
    provider_id: str
    base_host: str
    env_key: str
    chat_model: str
    claude_model: str
    claude_opus_model: str
    claude_haiku_model: str
    responses_model: str
    docs_url: str
    skill_url: str
    calculator_url: str


PRESETS: Dict[str, GatewayPreset] = {
    "aiapio": GatewayPreset(
        key="aiapio",
        display_name="Shaou AI (AIAPIO)",
        provider_id="shaou",
        base_host="https://aiapio.com",
        env_key="AIAPIO_API_KEY",
        chat_model="gpt-5.4",
        claude_model="claude-sonnet-4-6",
        claude_opus_model="claude-opus-4-6",
        claude_haiku_model="claude-haiku-4-5",
        responses_model="gpt-5.4",
        docs_url="https://api.shaouai.com/zh-CN/developers/",
        skill_url="https://aiapio.com/SKILL.md",
        calculator_url="https://api.shaouai.com/zh-CN/tools/api-cost-calculator/",
    ),
}

DEFAULT_PRESET = "aiapio"


def normalize_base_host(url: str) -> Tuple[str, bool]:
    """Normalize a gateway base URL to host-only form without a trailing `/v1`.

    Returns:
        A tuple of `(normalized_host, had_v1_suffix)`.

    Raises:
        ValueError: If the URL is empty or lacks an `http://` or `https://` scheme.
    """
    cleaned = (url or "").strip()
    if not cleaned:
        raise ValueError("Base URL cannot be empty.")
    if not (cleaned.startswith("http://") or cleaned.startswith("https://")):
        raise ValueError(
            f"Base URL must start with http:// or https://, got: {cleaned!r}"
        )

    cleaned = cleaned.rstrip("/")
    had_v1 = False
    if cleaned.endswith("/v1"):
        cleaned = cleaned[:-3].rstrip("/")
        had_v1 = True

    return cleaned, had_v1


def get_preset(name: str) -> GatewayPreset:
    """Return a built-in GatewayPreset by key."""
    key = (name or DEFAULT_PRESET).strip().lower()
    if key not in PRESETS:
        supported = ", ".join(sorted(PRESETS.keys()))
        raise ValueError(f"Unknown preset {name!r}. Supported presets: {supported}")
    return PRESETS[key]


def resolve_host(base_url: str | None, preset_name: str = DEFAULT_PRESET) -> Tuple[str, bool, GatewayPreset]:
    """Resolve base host from explicit `--base-url` or preset."""
    preset = get_preset(preset_name)
    raw = base_url if base_url else preset.base_host
    host, had_v1 = normalize_base_host(raw)
    return host, had_v1, preset
