"""Unit tests for aiapio_kit.init_config."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from aiapio_kit.init_config import generate_configs, write_configs


class TestInitConfig(unittest.TestCase):
    def test_generate_all_tools_aiapio(self) -> None:
        files = generate_configs(tool="all", base_host="https://aiapio.com")
        self.assertEqual(
            set(files.keys()),
            {"claude-code.env", "codex-config.toml", "cursor-setup.md"},
        )
        self.assertIn('ANTHROPIC_BASE_URL="https://aiapio.com"', files["claude-code.env"])
        self.assertNotIn('ANTHROPIC_BASE_URL="https://aiapio.com/v1"', files["claude-code.env"])
        self.assertIn('wire_api = "responses"', files["codex-config.toml"])
        self.assertIn('base_url = "https://aiapio.com/v1"', files["codex-config.toml"])
        self.assertIn("<YOUR_API_KEY>", files["claude-code.env"])
        self.assertIn("https://aiapio.com/v1", files["cursor-setup.md"])

    def test_generate_custom_gateway_single_tool(self) -> None:
        files = generate_configs(
            tool="codex",
            base_host="https://my-gateway.internal",
            provider_id="mygw",
            provider_name="My Gateway",
            env_key="MYGW_KEY",
            responses_model="gpt-custom",
        )
        self.assertEqual(list(files.keys()), ["codex-config.toml"])
        toml = files["codex-config.toml"]
        self.assertIn('model_provider = "mygw"', toml)
        self.assertIn('base_url = "https://my-gateway.internal/v1"', toml)
        self.assertIn('env_key = "MYGW_KEY"', toml)

    def test_write_configs_to_disk(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            files = generate_configs(tool="claude-code", base_host="https://aiapio.com")
            written = write_configs(files, out_dir)
            self.assertEqual(len(written), 1)
            self.assertTrue(written[0].exists())
            self.assertIn("ANTHROPIC_BASE_URL", written[0].read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
