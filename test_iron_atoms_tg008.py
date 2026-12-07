#!/usr/bin/env python3
"""Permanent CI visual & hygiene regression guard for /iron-atoms/ (TG-008 & SPEC-003).

Enforces:
  1. Public homepage `iron-atoms/index.html` strictly < 50,000 bytes (decoupled from heavy WASM playground).
  2. Heavy interactive WASM playground preserved cleanly at `iron-atoms/playground.html` and linked from index.
  3. Unified SPEC-003 light design tokens (#FBFBF8, #F3F3EF, #10110F, #118453) present.
  4. English-first default with zero CJK leaks, zero raw Emojis, zero external CDNs.
  5. Zero internal fleet jargon leaked onto the public developer landing page.
"""
from __future__ import annotations

from pathlib import Path
import re
import unittest

HUB_DIR = Path(__file__).resolve().parent
IRON_INDEX = HUB_DIR / "iron-atoms" / "index.html"
IRON_PLAYGROUND = HUB_DIR / "iron-atoms" / "playground.html"
IRON_WASM = HUB_DIR / "iron-atoms" / "iron_atoms_core.wasm"

_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]"
)
_CJK_RE = re.compile(r"[\u4E00-\u9FFF\u3400-\u4DBF\u3000-\u303F\uFF00-\uFFEF]")
_FORBIDDEN_JARGON = (
    "foreman",
    "wish-machine",
    "wish machine",
    "wish90",
    "stall_singularity",
    "traffic throat",
    "s2 detonation",
    "e21 ",
    "e20 ",
    "atom 1",
    "atom 4",
    "8/8 atoms",
    "omega-cp",
)


class IronAtomsTG008GuardTests(unittest.TestCase):
    def test_homepage_under_50kb_and_playground_decoupled(self) -> None:
        self.assertTrue(IRON_INDEX.is_file(), "iron-atoms/index.html missing")
        self.assertTrue(IRON_PLAYGROUND.is_file(), "iron-atoms/playground.html missing")
        self.assertTrue(IRON_WASM.is_file(), "iron-atoms/iron_atoms_core.wasm missing")

        size_bytes = IRON_INDEX.stat().st_size
        self.assertLess(
            size_bytes,
            50_000,
            f"TG-008 violation: iron-atoms/index.html is {size_bytes} bytes (>= 50,000 B cap)",
        )
        self.assertGreater(size_bytes, 3_000, "iron-atoms/index.html unexpectedly empty")
        self.assertLess(IRON_WASM.stat().st_size, 65_536, "WASM binary must remain < 64 KiB")

        html = IRON_INDEX.read_text(encoding="utf-8")
        self.assertIn("./playground.html", html, "Homepage must link to decoupled ./playground.html")
        self.assertIn("OPENAI_BASE_URL", html, "Homepage must showcase 1-line OPENAI_BASE_URL quickstart")

    def test_spec003_design_tokens_and_zero_cdn(self) -> None:
        html = IRON_INDEX.read_text(encoding="utf-8")
        for token in ("#FBFBF8", "#F3F3EF", "#10110F", "#118453"):
            self.assertIn(token, html, f"Missing SPEC-003 design token: {token}")
        self.assertNotRegex(html, re.compile(r"<script[^>]+src=", re.I))
        self.assertNotRegex(html, re.compile(r"<link[^>]+href=['\"]https?://", re.I))
        self.assertNotRegex(html, re.compile(r"@import\s+url\(['\"]?https?://", re.I))

    def test_english_first_zero_emoji_zero_internal_jargon(self) -> None:
        html = IRON_INDEX.read_text(encoding="utf-8")
        self.assertIsNone(_EMOJI_RE.search(html), "TG-008 violation: raw Emoji found in iron-atoms/index.html")
        self.assertIsNone(_CJK_RE.search(html), "TG-008 violation: non-English CJK character found in iron-atoms/index.html")
        low = html.lower()
        for banned in _FORBIDDEN_JARGON:
            self.assertNotIn(banned, low, f"TG-008 violation: internal jargon {banned!r} leaked onto public homepage")


if __name__ == "__main__":
    unittest.main()
