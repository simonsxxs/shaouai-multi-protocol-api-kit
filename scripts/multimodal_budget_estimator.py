#!/usr/bin/env python3
"""
多模态 AI 短片 / 视频项目成本预算估算器（零第三方依赖 · 公式口径演示版）

重要声明：
1. 本脚本内置的所有默认单价（unit_price_demo、demo_in_price_per_1m 等）
   均为【公式算术口径占位示例】，不代表任何模型厂商或聚合平台的真实实时报价。
2. 实际调用单价与渠道可用性会动态调整，上线或批量投放前请务必以：
   - 免费三模式成本计算器：https://api.shaouai.com/zh-CN/tools/api-cost-calculator/
   - 控制台实时价格页：https://aiapio.com/
   - 实时下单前估价接口：POST https://aiapio.com/v1/pricing-estimate
     （含参考视频时请务必传入 video_total_duration_sec）
   返回结果为准。

运行示例：
    python3 scripts/multimodal_budget_estimator.py
    python3 scripts/multimodal_budget_estimator.py --json
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List


@dataclass
class VideoShotBatch:
    label: str                           # 镜头分组名称，如“复杂动作镜”
    model_hint: str                      # 选型模型提示，如 kling-v4-5-preview / seedance-2-5
    billing_unit: str                    # "per_second"（按秒）或 "per_request"（按次一口价）
    unit_price_demo: float               # 公式演示占位单价（CNY），请替换为控制台实时报价
    shot_count: int                      # 最终需要交付的镜头数
    output_sec_per_shot: float           # 每镜头输出秒数
    ref_video_sec_per_shot: float = 0.0  # 参考视频附加计费秒数（部分按秒模型适用）
    retry_multiplier: float = 1.8        # 预估抽卡返工倍数（如 1.8 表示平均抽 1.8 次过 1 镜）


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
) -> Dict[str, Any]:
    text_cost = (input_tokens_k / 1000.0) * demo_in_price_per_1m + (
        output_tokens_k / 1000.0
    ) * demo_out_price_per_1m
    image_cost = image_count * image_retry * demo_image_price
    tts_cost = tts_lines * demo_tts_price_per_line

    video_base_total = 0.0
    video_effective_total = 0.0
    batch_details: List[Dict[str, Any]] = []

    for batch in video_batches:
        if batch.billing_unit == "per_second":
            billable_sec = batch.output_sec_per_shot + batch.ref_video_sec_per_shot
            one_shot_base = billable_sec * batch.unit_price_demo
        elif batch.billing_unit == "per_request":
            billable_sec = batch.output_sec_per_shot
            one_shot_base = batch.unit_price_demo
        else:
            raise ValueError(
                f"不支持的计费单位 {batch.billing_unit!r}，仅允许 'per_second' 或 'per_request'"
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
        "disclaimer": (
            "所有默认单价均为公式口径占位演示值，不代表任何平台真实实时报价；"
            "请以 aiapio.com 控制台或 POST /v1/pricing-estimate 实时返回为准。"
        ),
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


def print_report(result: Dict[str, Any]) -> None:
    print("=== 多模态视频项目成本拆解（公式口径演示示例，单价请替换为实时值）===")
    print(f"提示：{result['disclaimer']}\n")
    print(f"1. 文本剧本/分镜（按百万 Token）: ¥{result['text_cost_demo']:.2f}")
    print(
        f"2. 角色/分镜生图（按张 × 抽卡） : ¥{result['image_cost_demo']:.2f}"
        f"（{result['image_count']} 镜 × {result['image_retry']:.1f} 倍）"
    )
    print(
        f"3. 分角色配音与重刷（按句示例） : ¥{result['tts_cost_demo']:.2f}"
        f"（{result['tts_lines']} 句）"
    )
    print("4. 视频分镜明细（按模型拆单）:")

    for item in result["video_batches"]:
        ref_note = (
            f"，含参考视频 {item['ref_video_sec_per_shot']:.1f}s"
            if item["ref_video_sec_per_shot"] > 0
            else ""
        )
        print(
            f"   - {item['label']} [{item['model_hint']} | {item['billing_unit']}{ref_note}]: "
            f"无返工基准 ¥{item['base_cost_demo']:.2f} -> "
            f"含 {item['retry_multiplier']:.1f}x 抽卡有效成本 ¥{item['effective_cost_demo']:.2f}"
        )

    print("\n--- 汇总对比（示例占位口径） ---")
    print(f"视频无返工理论基准       : ¥{result['video_base_total_demo']:.2f}")
    print(f"视频含抽卡有效成本       : ¥{result['video_effective_total_demo']:.2f}")
    print(f"单账号按需全流程总计     : ¥{result['single_account_payg_total_demo']:.2f}")
    print(
        f"若叠加多平台闲置月卡示例 : ¥{result['with_sunk_subscription_total_demo']:.2f}"
        f"（其中沉没会员示例 ¥{result['sunk_subscription_demo']:.2f}）"
    )
    print(
        "\n下一步：前往 https://api.shaouai.com/zh-CN/tools/api-cost-calculator/ "
        "或调用 POST https://aiapio.com/v1/pricing-estimate 获取实时精准估价。"
    )


def build_default_demo() -> Dict[str, Any]:
    # 以下所有单价（unit_price_demo 等）均为【虚构占位演示值】，请替换为当期真实实时单价
    demo_batches = [
        VideoShotBatch(
            label="复杂动作镜（先 480P 样片验运镜后转高清，低返工）",
            model_hint="kling-v4-5-preview",
            billing_unit="per_second",
            unit_price_demo=0.50,     # 示例占位值
            shot_count=6,
            output_sec_per_shot=5.0,
            retry_multiplier=1.5,
        ),
        VideoShotBatch(
            label="多图参考长镜头（带 5s 参考视频）",
            model_hint="seedance-2-5",
            billing_unit="per_second",
            unit_price_demo=0.45,     # 示例占位值
            shot_count=4,
            output_sec_per_shot=10.0,
            ref_video_sec_per_shot=5.0,
            retry_multiplier=1.6,
        ),
        VideoShotBatch(
            label="批量过渡镜（特价按次一口价）",
            model_hint="wan-3-0-special",
            billing_unit="per_request",
            unit_price_demo=2.00,     # 示例占位值
            shot_count=8,
            output_sec_per_shot=8.0,
            retry_multiplier=2.0,
        ),
    ]

    return calculate_project_budget(
        input_tokens_k=120.0,
        output_tokens_k=30.0,
        demo_in_price_per_1m=2.0,     # 示例占位值
        demo_out_price_per_1m=8.0,    # 示例占位值
        image_count=20,
        image_retry=2.0,
        demo_image_price=0.25,        # 示例占位值
        video_batches=demo_batches,
        tts_lines=45,
        demo_tts_price_per_line=0.05, # 示例占位值
        multi_platform_monthly_sub_demo=198.0,  # 示例占位值
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="多模态 AI 视频项目成本预算估算器（零依赖 · 公式口径演示版）"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="以 JSON 格式输出结构化预算拆解结果",
    )
    args = parser.parse_args()

    result = build_default_demo()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)


if __name__ == "__main__":
    main()
