"""Zero-dependency multimodal & multi-video-model cost estimator."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

DISCLAIMER_ZH_EN = (
    "默认单价均为公式口径占位演示值，不代表任何平台真实实时报价；"
    "上线前请以 https://api.shaouai.com/zh-CN/tools/api-cost-calculator/ "
    "或 POST https://aiapio.com/v1/pricing-estimate 实时返回为准。"
    " (Default unit prices are formula placeholders only; verify live rates before production.)"
)


@dataclass
class VideoShotBatch:
    label: str
    model_hint: str
    billing_unit: str  # "per_second" or "per_request"
    unit_price_demo: float
    shot_count: int
    output_sec_per_shot: float
    ref_video_sec_per_shot: float = 0.0
    retry_multiplier: float = 1.8


def calculate_project_budget(
    input_tokens_k: float,
    output_tokens_k: float,
    demo_in_price_per_1m: float,
    demo_out_price_per_1m: float,
    image_count: int,
    image_retry: float,
    demo_image_price: float,
    video_batches: List[VideoShotBatch],
    tts_lines: int,
    demo_tts_price_per_line: float,
    multi_platform_monthly_sub_demo: float,
    currency: str = "CNY",
) -> Dict[str, Any]:
    """Calculate full multimodal project budget including retries & reference-video seconds."""
    text_cost = (input_tokens_k / 1000.0) * demo_in_price_per_1m + (
        output_tokens_k / 1000.0
    ) * demo_out_price_per_1m
    image_cost = image_count * image_retry * demo_image_price
    tts_cost = tts_lines * demo_tts_price_per_line

    video_base_total = 0.0
    video_effective_total = 0.0
    batch_details: List[Dict[str, Any]] = []

    for batch in video_batches:
        if batch.shot_count < 0 or batch.output_sec_per_shot < 0 or batch.ref_video_sec_per_shot < 0:
            raise ValueError("Shot count and durations must be non-negative.")
        if batch.retry_multiplier <= 0:
            raise ValueError("retry_multiplier must be positive.")

        if batch.billing_unit == "per_second":
            billable_sec = batch.output_sec_per_shot + batch.ref_video_sec_per_shot
            one_shot_base = billable_sec * batch.unit_price_demo
        elif batch.billing_unit == "per_request":
            billable_sec = batch.output_sec_per_shot
            one_shot_base = batch.unit_price_demo
        else:
            raise ValueError(
                f"Unsupported billing_unit {batch.billing_unit!r}; expected 'per_second' or 'per_request'."
            )

        batch_base = one_shot_base * batch.shot_count
        batch_effective = batch_base * batch.retry_multiplier
        video_base_total += batch_base
        video_effective_total += batch_effective

        batch_details.append(
            {
                **asdict(batch),
                "billable_sec_per_shot": round(billable_sec, 2),
                "base_cost_demo": round(batch_base, 2),
                "effective_cost_demo": round(batch_effective, 2),
            }
        )

    payg_total = text_cost + image_cost + tts_cost + video_effective_total
    return {
        "currency": currency,
        "disclaimer": DISCLAIMER_ZH_EN,
        "text_cost_demo": round(text_cost, 2),
        "image_cost_demo": round(image_cost, 2),
        "image_count": image_count,
        "image_retry": image_retry,
        "tts_cost_demo": round(tts_cost, 2),
        "tts_lines": tts_lines,
        "video_batches": batch_details,
        "video_base_total_demo": round(video_base_total, 2),
        "video_effective_total_demo": round(video_effective_total, 2),
        "single_account_payg_total_demo": round(payg_total, 2),
        "sunk_subscription_demo": round(multi_platform_monthly_sub_demo, 2),
        "with_sunk_subscription_total_demo": round(
            payg_total + multi_platform_monthly_sub_demo, 2
        ),
    }


def build_default_demo() -> Dict[str, Any]:
    """Return a realistic 1-minute AI short-film multimodal budget example (placeholder rates)."""
    demo_batches = [
        VideoShotBatch(
            label="复杂动作镜（480P 样片验运镜后转高清，低返工）",
            model_hint="kling-v4-5-preview",
            billing_unit="per_second",
            unit_price_demo=0.50,
            shot_count=6,
            output_sec_per_shot=5.0,
            retry_multiplier=1.5,
        ),
        VideoShotBatch(
            label="多图参考长镜头（带 5s 参考视频）",
            model_hint="seedance-2-5",
            billing_unit="per_second",
            unit_price_demo=0.45,
            shot_count=4,
            output_sec_per_shot=10.0,
            ref_video_sec_per_shot=5.0,
            retry_multiplier=1.6,
        ),
        VideoShotBatch(
            label="批量过渡镜（按次一口价线路）",
            model_hint="wan-3-0-special",
            billing_unit="per_request",
            unit_price_demo=2.00,
            shot_count=8,
            output_sec_per_shot=8.0,
            retry_multiplier=2.0,
        ),
    ]
    return calculate_project_budget(
        input_tokens_k=120.0,
        output_tokens_k=30.0,
        demo_in_price_per_1m=2.0,
        demo_out_price_per_1m=8.0,
        image_count=20,
        image_retry=2.0,
        demo_image_price=0.25,
        video_batches=demo_batches,
        tts_lines=45,
        demo_tts_price_per_line=0.05,
        multi_platform_monthly_sub_demo=198.0,
    )


def build_single_batch_estimate(
    model: str,
    billing_unit: str,
    unit_price: float,
    shots: int,
    duration: float,
    ref_duration: float = 0.0,
    retry: float = 1.8,
    sunk_sub: float = 0.0,
    currency: str = "CNY",
) -> Dict[str, Any]:
    """Estimate a quick single-model video batch from CLI flags."""
    batch = VideoShotBatch(
        label=f"Custom Batch ({model})",
        model_hint=model,
        billing_unit=billing_unit,
        unit_price_demo=unit_price,
        shot_count=shots,
        output_sec_per_shot=duration,
        ref_video_sec_per_shot=ref_duration,
        retry_multiplier=retry,
    )
    return calculate_project_budget(
        input_tokens_k=0.0,
        output_tokens_k=0.0,
        demo_in_price_per_1m=0.0,
        demo_out_price_per_1m=0.0,
        image_count=0,
        image_retry=1.0,
        demo_image_price=0.0,
        video_batches=[batch],
        tts_lines=0,
        demo_tts_price_per_line=0.0,
        multi_platform_monthly_sub_demo=sunk_sub,
        currency=currency,
    )


def load_estimate_from_json(config_path: Path) -> Dict[str, Any]:
    """Load custom multimodal budget parameters from a JSON file."""
    data = json.loads(config_path.read_text(encoding="utf-8"))
    batches = [VideoShotBatch(**item) for item in data.get("video_batches", [])]
    return calculate_project_budget(
        input_tokens_k=float(data.get("input_tokens_k", 0.0)),
        output_tokens_k=float(data.get("output_tokens_k", 0.0)),
        demo_in_price_per_1m=float(data.get("demo_in_price_per_1m", 0.0)),
        demo_out_price_per_1m=float(data.get("demo_out_price_per_1m", 0.0)),
        image_count=int(data.get("image_count", 0)),
        image_retry=float(data.get("image_retry", 1.0)),
        demo_image_price=float(data.get("demo_image_price", 0.0)),
        video_batches=batches,
        tts_lines=int(data.get("tts_lines", 0)),
        demo_tts_price_per_line=float(data.get("demo_tts_price_per_line", 0.0)),
        multi_platform_monthly_sub_demo=float(
            data.get("multi_platform_monthly_sub_demo", 0.0)
        ),
        currency=str(data.get("currency", "CNY")),
    )


def format_estimate_text(result: Dict[str, Any]) -> str:
    """Format budget estimate as readable terminal text."""
    sym = "¥" if result.get("currency", "CNY") == "CNY" else "$"
    lines: List[str] = [
        "=== 多模态视频项目成本拆解 / Multimodal Video Cost Breakdown ===",
        f"提示 / Note: {result['disclaimer']}",
        "",
        f"1. 文本剧本/分镜 (Text Tokens)  : {sym}{result['text_cost_demo']:.2f}",
        f"2. 角色/分镜生图 (Images)       : {sym}{result['image_cost_demo']:.2f} ({result['image_count']} shots x {result['image_retry']:.1f}x)",
        f"3. 分角色配音 (TTS)             : {sym}{result['tts_cost_demo']:.2f} ({result['tts_lines']} lines)",
        "4. 视频分镜明细 (Video Batches) :",
    ]
    for item in result["video_batches"]:
        ref_note = (
            f" + ref {item['ref_video_sec_per_shot']:.1f}s"
            if item["ref_video_sec_per_shot"] > 0
            else ""
        )
        lines.append(
            f"   - {item['label']} [{item['model_hint']} | {item['billing_unit']}{ref_note}]: "
            f"base {sym}{item['base_cost_demo']:.2f} -> "
            f"{item['retry_multiplier']:.1f}x effective {sym}{item['effective_cost_demo']:.2f}"
        )

    lines.extend(
        [
            "",
            "--- 汇总对比 / Summary ---",
            f"视频无返工理论基准 (Video Base)            : {sym}{result['video_base_total_demo']:.2f}",
            f"视频含抽卡有效成本 (Video Effective)       : {sym}{result['video_effective_total_demo']:.2f}",
            f"单账号按需全流程总计 (Single-Account PAYG) : {sym}{result['single_account_payg_total_demo']:.2f}",
            f"叠加多平台月卡示例 (With Sunk Subs)        : {sym}{result['with_sunk_subscription_total_demo']:.2f} (sunk {sym}{result['sunk_subscription_demo']:.2f})",
            "",
            "Live calculator : https://api.shaouai.com/zh-CN/tools/api-cost-calculator/",
            "Live API quote  : POST https://aiapio.com/v1/pricing-estimate",
        ]
    )
    return "\n".join(lines)


def format_estimate_markdown(result: Dict[str, Any]) -> str:
    """Format budget estimate as a clean Markdown table."""
    sym = "¥" if result.get("currency", "CNY") == "CNY" else "$"
    rows = [
        "| Batch / Item | Model | Billing | Shots | Billable Sec/Shot | Retry | Base Cost | Effective Cost |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for item in result["video_batches"]:
        rows.append(
            f"| {item['label']} | `{item['model_hint']}` | `{item['billing_unit']}` | "
            f"{item['shot_count']} | {item['billable_sec_per_shot']:.1f}s | {item['retry_multiplier']:.1f}x | "
            f"{sym}{item['base_cost_demo']:.2f} | **{sym}{item['effective_cost_demo']:.2f}** |"
        )
    rows.append(
        f"| **Single-Account PAYG Total** (incl. text/image/TTS) | — | — | — | — | — | — | "
        f"**{sym}{result['single_account_payg_total_demo']:.2f}** |"
    )
    if result["sunk_subscription_demo"] > 0:
        rows.append(
            f"| **With Multi-Platform Monthly Subs** (+{sym}{result['sunk_subscription_demo']:.2f} sunk) | — | — | — | — | — | — | "
            f"**{sym}{result['with_sunk_subscription_total_demo']:.2f}** |"
        )
    rows.append("")
    rows.append(f"> {result['disclaimer']}")
    return "\n".join(rows)
