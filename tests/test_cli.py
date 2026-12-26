"""End-to-end CLI invocation tests for `aiapio-kit`."""

from __future__ import annotations

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from aiapio_kit.cli import main


class TestCLI(unittest.TestCase):
    def _run(self, argv: list[str]) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_verify_dry_run_json_normalizes_v1(self) -> None:
        code, out, _ = self._run(
            ["verify", "--base-url", "https://example-gw.dev/v1", "--dry-run", "--json"]
        )
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["base_host"], "https://example-gw.dev")
        self.assertEqual(data["total"], 4)
        self.assertTrue(data["all_ok"])

    def test_verify_missing_key_returns_2(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            code, _, err = self._run(["verify", "--base-url", "https://example-gw.dev"])
        self.assertEqual(code, 2)
        self.assertIn("No API key detected", err)

    def test_init_writes_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _ = self._run(
                [
                    "init",
                    "--tool",
                    "all",
                    "--base-url",
                    "https://aiapio.com/v1",
                    "--output-dir",
                    tmp,
                    "--json",
                ]
            )
            self.assertEqual(code, 0)
            data = json.loads(out)
            self.assertEqual(data["base_host"], "https://aiapio.com")
            self.assertTrue(data["had_v1_stripped"])
            self.assertEqual(len(data["written_files"]), 3)
            for p in data["written_files"]:
                self.assertTrue(Path(p).exists())

    def test_estimate_default_and_custom_json(self) -> None:
        code, out, _ = self._run(["estimate", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(len(data["video_batches"]), 3)

        code2, out2, _ = self._run(
            [
                "estimate",
                "--model",
                "kling-v4-5-preview",
                "--shots",
                "10",
                "--duration",
                "5",
                "--unit-price",
                "0.5",
                "--retry",
                "1.5",
                "--format",
                "markdown",
            ]
        )
        self.assertEqual(code2, 0)
        self.assertIn("kling-v4-5-preview", out2)
        self.assertIn("37.50", out2)


if __name__ == "__main__":
    unittest.main()
