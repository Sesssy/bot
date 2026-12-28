import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import downloader


class TestValidate(unittest.TestCase):
    def test_supported(self):
        self.assertIn("youtu.be", downloader.validate_url("cek https://youtu.be/abc123"))
        self.assertIn("instagram.com",
                      downloader.validate_url("https://www.instagram.com/reel/XYZ/"))
        self.assertIn("tiktok.com",
                      downloader.validate_url("https://vt.tiktok.com/ZSabc/"))

    def test_rejected(self):
        with self.assertRaises(downloader.DownloadError):
            downloader.validate_url("https://example.com/video")
        with self.assertRaises(downloader.DownloadError):
            downloader.validate_url("nggak ada link")


if __name__ == "__main__":
    unittest.main()
