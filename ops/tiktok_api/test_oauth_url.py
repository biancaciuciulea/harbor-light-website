#!/usr/bin/env python3
"""Login Kit authorize URL must stay on the live HTTPS callback."""
from __future__ import annotations

import unittest

from oauth_and_post import REDIRECT_URI, authorize_url


class TikTokAuthorizeUrlTests(unittest.TestCase):
    def test_redirect_is_live_https_callback(self) -> None:
        self.assertEqual(
            REDIRECT_URI, "https://picubiancamaria.com/tiktok-callback.html"
        )
        url = authorize_url("demo_key", "user.info.basic,video.upload", "abc")
        self.assertTrue(url.startswith("https://www.tiktok.com/v2/auth/authorize/?"))
        self.assertIn("redirect_uri=https%3A%2F%2Fpicubiancamaria.com%2Ftiktok-callback.html", url)
        self.assertNotIn("127.0.0.1", url)
        self.assertNotIn("localhost", url)


if __name__ == "__main__":
    unittest.main()
