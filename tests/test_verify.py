"""Unit tests for aiapio_kit.verify and aiapio_kit.presets."""

from __future__ import annotations

import unittest
from typing import Dict, List, Optional, Tuple

from aiapio_kit.presets import normalize_base_host, resolve_host
from aiapio_kit.verify import (
    ALL_ENDPOINTS,
    diagnose_http_status,
    mask_api_key,
    run_verify,
)


class TestPresets(unittest.TestCase):
    def test_normalize_strips_v1(self) -> None:
        host, stripped = normalize_base_host("https://aiapio.com/v1/")
        self.assertEqual(host, "https://aiapio.com")
        self.assertTrue(stripped)

    def test_normalize_preserves_host(self) -> None:
        host, stripped = normalize_base_host("https://gateway.example.com/")
        self.assertEqual(host, "https://gateway.example.com")
        self.assertFalse(stripped)

    def test_normalize_rejects_missing_scheme(self) -> None:
        with self.assertRaises(ValueError):
            normalize_base_host("aiapio.com")

    def test_resolve_host_uses_preset_by_default(self) -> None:
        host, stripped, preset = resolve_host(None, "aiapio")
        self.assertEqual(host, "https://aiapio.com")
        self.assertFalse(stripped)
        self.assertEqual(preset.provider_id, "shaou")


class TestVerify(unittest.TestCase):
    def test_mask_api_key(self) -> None:
        self.assertEqual(mask_api_key(""), "<NOT_SET>")
        self.assertEqual(mask_api_key("<YOUR_API_KEY>"), "<YOUR_API_KEY>")
        self.assertEqual(mask_api_key("shortkey"), "****")
        self.assertEqual(mask_api_key("demo-key-1234567890"), "demo-k...7890")

    def test_dry_run_plans_all_four_endpoints(self) -> None:
        summary = run_verify(
            base_host="https://aiapio.com",
            api_key="",
            chat_model="gpt-5.4",
            claude_model="claude-sonnet-4-6",
            responses_model="gpt-5.4",
            endpoints=ALL_ENDPOINTS,
            dry_run=True,
        )
        self.assertTrue(summary["dry_run"])
        self.assertTrue(summary["all_ok"])
        self.assertEqual(summary["total"], 4)
        urls = [r["url"] for r in summary["results"]]
        self.assertEqual(
            urls,
            [
                "https://aiapio.com/v1/models",
                "https://aiapio.com/v1/chat/completions",
                "https://aiapio.com/v1/messages",
                "https://aiapio.com/v1/responses",
            ],
        )

    def test_live_probe_with_mock_transport_success_and_failure(self) -> None:
        seen_requests: List[Tuple[str, str]] = []

        def fake_transport(
            method: str,
            url: str,
            headers: Dict[str, str],
            body: Optional[bytes],
            timeout: float,
        ) -> Tuple[int, str]:
            seen_requests.append((method, url))
            if url.endswith("/v1/messages"):
                self.assertIn("x-api-key", headers)
                return 404, '{"error":"not_found"}'
            return 200, '{"ok":true}'

        summary = run_verify(
            base_host="https://custom.example.org",
            api_key="demo-test-1234567890",
            chat_model="gpt-test",
            claude_model="claude-test",
            responses_model="gpt-test",
            endpoints=ALL_ENDPOINTS,
            dry_run=False,
            transport=fake_transport,
        )
        self.assertFalse(summary["all_ok"])
        self.assertEqual(summary["passed"], 3)
        self.assertEqual(summary["total"], 4)
        self.assertEqual(summary["api_key_masked"], "demo-t...7890")
        self.assertEqual(len(seen_requests), 4)
        msg_result = [r for r in summary["results"] if r["name"] == "messages"][0]
        self.assertEqual(msg_result["status_code"], 404)
        self.assertIn("ANTHROPIC_BASE_URL", msg_result["hint"])

    def test_diagnose_hints(self) -> None:
        self.assertIn("401", diagnose_http_status("chat", 401))
        self.assertIn("402", diagnose_http_status("chat", 402))
        self.assertIn("429", diagnose_http_status("responses", 429))
        self.assertIn("503", diagnose_http_status("responses", 503))


if __name__ == "__main__":
    unittest.main()
