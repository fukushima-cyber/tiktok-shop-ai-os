#!/usr/bin/env python3
"""
OS v8.0 Architecture, URL Compatibility, Outer 4-Point Lock & Hallmark Gate Verification Suite.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content"
DIST_DIR = REPO_ROOT / "dist"
MUSE_STUDIO_CLI = CONTENT_DIR / "scripts" / "muse_studio.py"


class TestTikTokShopAiOsV8(unittest.TestCase):
    def test_01_required_dist_urls_exist(self) -> None:
        """All v7 backward-compatible paths and v8 endpoints must exist in dist/."""
        required_paths = [
            "index.html",
            "llms.txt",
            "muse/SPACE_APP.md",
            "muse/SKILL.md",
            "muse/SCRIPT_HANDBOOK.md",
            "data/winning_hooks_live.v1.json",
            "data/vessels_and_prompts.v1.json",
            "data/cases_db.v1.json",
            "data/muse2_prompt_brain.v1.json",
            "data/auto_research_brain.v1.json",
            "data/ugc_structure_brain.v1.json",
            "data/script_pairs.v1.json",
            "data/winning_videos_100.json",
            "scripts/muse_studio.py",
            "scripts/sync_winning_db.py",
        ]
        for rel in required_paths:
            p = DIST_DIR / rel
            self.assertTrue(p.exists(), f"Missing required dist endpoint: {rel}")
            self.assertGreater(p.stat().st_size, 100, f"Empty dist endpoint: {rel}")

    def test_02_no_rigid_3_sentence_format_in_v8_brain(self) -> None:
        """v8 core Muse brain must not enforce rigid '3文で1本' / '1文は38字以内' rules."""
        for rel in ["llms.txt", "muse/SCRIPT_HANDBOOK.md", "muse/SKILL.md"]:
            txt = (DIST_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn("3文で1本", txt, f"Legacy rigid 3-sentence rule leaked into {rel}")
            self.assertNotIn("1文は38字以内", txt, f"Legacy 38-char rule leaked into {rel}")

    def test_03_winning_hooks_live_db_integrity(self) -> None:
        """Live Monid DB feed must contain all 5 vessels, 100+ videos, and natural A/B pairs."""
        live = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(live["vessels"]), 5)
        self.assertGreaterEqual(len(live["entries"]), 100)
        self.assertGreaterEqual(len(live["same_account_ab_pairs"]), 10)
        self.assertGreaterEqual(live["stats"]["active_30d_winners"], 500)
        vessel_ids = {v["id"] for v in live["vessels"]}
        for entry in live["entries"]:
            self.assertIn(entry["vessel_id"], vessel_ids)
            self.assertTrue(entry["url"].startswith("https://www.tiktok.com/@"))

    def test_04_outer_4_locks_allow_natural_speech_and_block_violations(self) -> None:
        """Outer lock CLI must allow natural colloquialisms while blocking unverified offers & legal bans."""
        # Natural everyday expression NOT literally in product pamphlet -> MUST PASS
        res_ok = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--text",
                "朝玄関でバタバタしてる時、乾くの待たずにそのまま下地いけるのが地味に助かるんだよね。左下から見てみて。",
                "--case-id",
                "calm7",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_ok.returncode, 0, f"Natural speech wrongly blocked: {res_ok.stdout}")

        # Unverified discount / deadline -> MUST BLOCK when --offer-verified is absent
        res_offer = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--text",
                "本日まで半額の1,480円で買えるから急いで！",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_offer.returncode, 0)

        # Yakujiho / case banned term -> MUST BLOCK even if --offer-verified is set
        res_legal = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--text",
                "これ塗るだけでニキビが治る毛穴消しゴム！",
                "--case-id",
                "calm7",
                "--offer-verified",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_legal.returncode, 0)

    def test_05_48h_1var_pdca_branches(self) -> None:
        """48h PDCA must output surgical 1-variable swap (HOOK_SWAP_3 / PROOF_CTA_SWAP / WINNER_SCALE_3)."""
        low_hook = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "pdca",
                "--product",
                "テスト商材",
                "--views",
                "480",
                "--likes",
                "6",
                "--orders",
                "0",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("HOOK_SWAP_3", low_hook.stdout)

        high_views_zero_cv = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "pdca",
                "--product",
                "テスト商材",
                "--views",
                "4200",
                "--likes",
                "30",
                "--orders",
                "0",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("PROOF_CTA_SWAP", high_views_zero_cv.stdout)

    def test_06_hallmark_css_token_and_layout_discipline(self) -> None:
        """index.html CSS must carry Hallmark stamp, overflow-x: clip, OKLCH tokens, and zero inline hex/rgb."""
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        style_match = re.search(r"<style>([\s\S]*?)</style>", html)
        self.assertIsNotNone(style_match)
        css = style_match.group(1)

        self.assertIn("/* Hallmark · pre-emit critique:", css)
        self.assertIn("macrostructure: Ecosystem Index", css)
        self.assertIn("overflow-x: clip", css)
        self.assertNotIn("transition: all", css)
        self.assertNotIn("#000", css.lower())
        self.assertNotIn("#fff", css.lower())

        # Ensure zero raw hex or oklch outside :root block
        after_root = css.split("}", 1)[1]
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b", after_root))
        self.assertIsNone(re.search(r"\boklch\(", after_root))


if __name__ == "__main__":
    unittest.main()
