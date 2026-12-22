#!/usr/bin/env python3
"""
OS v8.2 Architecture, 1-URL Self-Contained Muse Brain, Browser Video Finisher,
Real-Sales 48h PDCA & Hallmark Gate Verification Suite.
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


class TestTikTokShopAiOsV82(unittest.TestCase):
    def test_01_required_dist_urls_exist(self) -> None:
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
            "scripts/daily_publish_sync.sh",
        ]
        for rel in required_paths:
            p = DIST_DIR / rel
            self.assertTrue(p.exists(), f"Missing required dist endpoint: {rel}")
            self.assertGreater(p.stat().st_size, 100, f"Empty dist endpoint: {rel}")

    def test_02_single_url_llms_txt_self_contained_and_compact(self) -> None:
        """dist/llms.txt must embed live Monid hooks + 10->3 kill loop + finisher JSON spec in <= 35 KB."""
        llms_path = DIST_DIR / "llms.txt"
        llms = llms_path.read_text(encoding="utf-8")
        size_kb = len(llms.encode("utf-8")) / 1024.0
        self.assertLessEqual(size_kb, 35.0, f"llms.txt too large for single fetch: {size_kb:.1f} KB")
        self.assertGreaterEqual(size_kb, 12.0)

        self.assertNotIn("3文で1本", llms)
        self.assertNotIn("1文は38字以内", llms)
        self.assertNotIn("LIVE_MONID_DIGEST_START", llms)
        self.assertIn("内部10案発散", llms)
        self.assertIn("器V0：無発話", llms)
        self.assertIn("ありがとう", llms)
        self.assertIn("burn_subtitles", llms)
        self.assertIn("いいね率0.5%未満＝失敗」と判定してはならない", llms)
        self.assertNotIn("🏻", llms)
        # Ensure risky live benchmarks (@jun_styleup, @room01rara) carry explicit non-imitation notes
        for line in llms.splitlines():
            if "@jun_styleup" in line or "@room01rara" in line:
                self.assertIn("模倣禁止", line, f"Missing compliance_note on risky hook: {line}")

    def test_03_winning_hooks_live_db_has_6_vessels(self) -> None:
        live = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(live["vessels"]), 6)
        vessel_ids = {v["id"] for v in live["vessels"]}
        self.assertIn("V0_SILENT_DEMO", vessel_ids)
        self.assertGreaterEqual(len(live["entries"]), 100)
        self.assertGreaterEqual(len(live["same_account_ab_pairs"]), 10)

        vspec = json.loads((DIST_DIR / "data/vessels_and_prompts.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(vspec["version"], "8.2.0")
        self.assertEqual(len(vspec["six_vessels"]), 6)
        self.assertIn("mode_c_silent_beat_v0", vspec["muse2_multi_angle_spec"]["audio_modes"])
        self.assertIn("finisher_json_spec", vspec)

    def test_04_outer_4_locks_allow_natural_speech_and_block_violations(self) -> None:
        res_ok = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--text",
                "駅の改札前で充電2%になってコード忘れた時のあの絶望、これで一生終わった。ありがとうAnker。",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout)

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

    def test_05_real_sales_48h_pdca_branches_without_like_rate_trap(self) -> None:
        # High views + high CTR + 0 orders -> PAGE_MISMATCH_STOP (do NOT rewrite video!)
        page_issue = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "pdca",
                "--product",
                "テスト商材",
                "--views",
                "8500",
                "--likes",
                "9",  # 0.10% ER (typical winning Shop ER!)
                "--product-ctr",
                "2.4",
                "--orders",
                "0",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("PAGE_MISMATCH_STOP", page_issue.stdout)

        # High views + low CTR -> CLOSING_SWAP (gratitude close / why buy here)
        closing_issue = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "pdca",
                "--product",
                "テスト商材",
                "--views",
                "5200",
                "--likes",
                "6",
                "--product-ctr",
                "0.4",
                "--orders",
                "0",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("CLOSING_SWAP", closing_issue.stdout)

    def test_06_browser_finisher_and_hallmark_discipline(self) -> None:
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="finisherCanvas"', html)
        self.assertIn("MediaRecorder", html)
        self.assertIn("createMediaStreamDestination", html)

        # Verify every <input>, <select>, <textarea> has an accessible <label for="...">
        fors = set(re.findall(r'<label[^>]*for="([^"]+)"', html))
        controls = set(re.findall(r'<(?:input|select|textarea)[^>]*\bid="([^"]+)"', html))
        self.assertEqual(controls - fors, set(), f"Unlabeled controls: {controls - fors}")

        style_match = re.search(r"<style>([\s\S]*?)</style>", html)
        self.assertIsNotNone(style_match)
        css = style_match.group(1)
        self.assertIn("/* Hallmark · pre-emit critique:", css)
        self.assertIn("overflow-x: clip", css)
        after_root = css.split("}", 1)[1]
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b", after_root))
        self.assertIsNone(re.search(r"\boklch\(", after_root))

        # Verify Finisher JS parses fenced ```json ... ``` blocks and locks overlays to source timeline
        script_match = re.search(r"<script>([\s\S]*?)</script>", html)
        self.assertIsNotNone(script_match)
        js = script_match.group(1)
        self.assertIn("drawOverlays(currentSourceSec)", js)
        self.assertIn("Math.abs(Number(o.value) - parsed.speed) < 0.001", js)
        self.assertIn(r"/```(?:json)?\s*([\s\S]*?)```/i", js)

        node_check = subprocess.run(
            [
                "node",
                "-e",
                (
                    "const fnSrc = "
                    + json.dumps(
                        re.search(r"function extractJsonObject\(raw\)\s*\{[\s\S]*?\n      \}", js).group(0)
                    )
                    + ";\n"
                    "const extract = new Function(fnSrc + '; return extractJsonObject;')();\n"
                    "const res = extract('Here is JSON:\\n```json\\n{\"product\":\"Gyoza\",\"speed\":1.15,\"subtitles\":[{\"start\":0,\"end\":2,\"text\":\"A\\\\nB\"}]}\\n```');\n"
                    "if (res.product !== 'Gyoza' || res.subtitles.length !== 1) process.exit(1);"
                ),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(node_check.returncode, 0, node_check.stderr)


if __name__ == "__main__":
    unittest.main()
