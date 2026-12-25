"""Tests for litter-detection config and utils (no heavy deps needed)."""
from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestConfig(unittest.TestCase):
    def test_config_imports(self):
        with patch.dict(os.environ, {"ROBOFLOW_API_KEY": ""}, clear=False):
            import config
            self.assertIsInstance(config.MODEL_TYPE, str)
            self.assertGreaterEqual(config.CONFIDENCE_THRESHOLD, 0)
            self.assertLessEqual(config.CONFIDENCE_THRESHOLD, 1)

    def test_api_key_not_hardcoded(self):
        """API key must come from env, never be a literal in config.py."""
        src = open(os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "config.py"), encoding="utf-8").read()
        self.assertIn("os.getenv", src)
        self.assertNotIn("HySn7", src)

    def test_env_override(self):
        with patch.dict(os.environ, {
            "ROBOFLOW_API_KEY": "test-key",
            "CONFIDENCE_THRESHOLD": "0.5",
        }, clear=False):
            import importlib
            import config
            importlib.reload(config)
            self.assertEqual(config.ROBOFLOW_API_KEY, "test-key")
            self.assertAlmostEqual(config.CONFIDENCE_THRESHOLD, 0.5)


class TestVideoDownloaderUtils(unittest.TestCase):
    def test_download_video_creates_dir(self):
        from utils import video_downloader
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "vids")
            # Patch subprocess to simulate success without network
            with patch.object(video_downloader.subprocess, "run") as m:
                m.return_value = None
                path = video_downloader.download_video(
                    "https://example.com/v.mp4", output_dir=out)
            self.assertTrue(os.path.isdir(out))
            self.assertTrue(path.endswith("video.mp4"))


if __name__ == "__main__":
    unittest.main()
