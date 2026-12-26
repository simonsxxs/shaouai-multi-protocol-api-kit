"""Unit tests for aiapio_kit.estimate."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from aiapio_kit.estimate import (
    VideoShotBatch,
    build_default_demo,
    build_single_batch_estimate,
    calculate_project_budget,
    format_estimate_markdown,
    load_estimate_from_json,
)


class TestEstimate(unittest.TestCase):
    def test_default_demo_calculations(self) -> None:
        res = build_default_demo()
        # Kling: 6 * 5s * 0.50 = 15.0 base -> *1.5 = 22.50
        # Seedance: 4 * (10s + 5s) * 0.45 = 27.0 base -> *1.6 = 43.20
        # Wan: 8 * 2.00 = 16.0 base -> *2.0 = 32.00
        self.assertEqual(res["video_base_total_demo"], 58.0)
        self.assertEqual(res["video_effective_total_demo"], 97.7)
        self.assertGreater(res["with_sunk_subscription_total_demo"], res["single_account_payg_total_demo"])

    def test_single_batch_per_second_with_ref_video(self) -> None:
        res = build_single_batch_estimate(
            model="seedance-2-5",
            billing_unit="per_second",
            unit_price=0.40,
            shots=5,
            duration=10.0,
            ref_duration=5.0,
            retry=2.0,
        )
        # 5 shots * (10+5)s * 0.40 = 30.0 base -> *2.0 = 60.0 effective
        self.assertEqual(res["video_base_total_demo"], 30.0)
        self.assertEqual(res["video_effective_total_demo"], 60.0)
        md = format_estimate_markdown(res)
        self.assertIn("seedance-2-5", md)
        self.assertIn("60.00", md)

    def test_load_estimate_from_json(self) -> None:
        payload = {
            "currency": "USD",
            "input_tokens_k": 100,
            "output_tokens_k": 50,
            "demo_in_price_per_1m": 1.0,
            "demo_out_price_per_1m": 4.0,
            "video_batches": [
                {
                    "label": "Test Shot",
                    "model_hint": "kling-v4",
                    "billing_unit": "per_request",
                    "unit_price_demo": 1.25,
                    "shot_count": 4,
                    "output_sec_per_shot": 5.0,
                    "retry_multiplier": 1.5,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "plan.json"
            cfg.write_text(json.dumps(payload), encoding="utf-8")
            res = load_estimate_from_json(cfg)
            self.assertEqual(res["currency"], "USD")
            self.assertEqual(res["video_base_total_demo"], 5.0)
            self.assertEqual(res["video_effective_total_demo"], 7.5)

    def test_invalid_billing_unit_raises(self) -> None:
        with self.assertRaises(ValueError):
            calculate_project_budget(
                input_tokens_k=0,
                output_tokens_k=0,
                demo_in_price_per_1m=0,
                demo_out_price_per_1m=0,
                image_count=0,
                image_retry=1.0,
                demo_image_price=0,
                video_batches=[
                    VideoShotBatch(
                        label="Bad",
                        model_hint="x",
                        billing_unit="per_frame",
                        unit_price_demo=1.0,
                        shot_count=1,
                        output_sec_per_shot=5.0,
                    )
                ],
                tts_lines=0,
                demo_tts_price_per_line=0,
                multi_platform_monthly_sub_demo=0,
            )


if __name__ == "__main__":
    unittest.main()
