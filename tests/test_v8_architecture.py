#!/usr/bin/env python3
"""
OS v9.0 Architecture Verification Suite:
  - Clean-Only DB (zero banned types, zero `compliance_note` disclaimers, zero illegal hooks)
  - Fukushima 4-Stage Structure & Scriptwriting Engine in 1-URL `llms.txt` (<= 35 KB)
  - Official Meta Muse 2 Prompt Spec + Secure VM Pillow/FFmpeg Finisher + Meta OSS (`meta-oss-cookbook`) Runner
  - Browser Video Finisher + Real-Sales 48h PDCA + Hallmark 57-Gate Discipline
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content"
DIST_DIR = REPO_ROOT / "dist"
MUSE_STUDIO_CLI = CONTENT_DIR / "scripts" / "muse_studio.py"
MUSE_VM_FINISHER = CONTENT_DIR / "scripts" / "muse_vm_finisher.py"
MUSE_OSS_RUNNER = CONTENT_DIR / "scripts" / "muse_oss_runner.py"


class TestTikTokShopAiOsV90(unittest.TestCase):
    def test_01_required_dist_urls_exist(self) -> None:
        required_paths = [
            "index.html",
            "llms.txt",
            "muse/SPACE_APP.md",
            "muse/SKILL.md",
            "muse/SCRIPT_HANDBOOK.md",
            "cases/assets-index.md",
            "data/drive_assets_live.v1.json",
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
            "scripts/sync_drive_assets.py",
            "scripts/daily_publish_sync.sh",
            "scripts/muse_vm_finisher.py",
            "scripts/muse_oss_runner.py",
            "scripts/install_muse_skill.sh",
        ]
        for rel in required_paths:
            p = DIST_DIR / rel
            self.assertTrue(p.exists(), f"Missing required dist endpoint: {rel}")
            self.assertGreater(p.stat().st_size, 100, f"Empty dist endpoint: {rel}")

    def test_02_single_url_llms_txt_fukushima_engine_and_clean_digest(self) -> None:
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        size_kb = len(llms.encode("utf-8")) / 1024.0
        self.assertLessEqual(size_kb, 35.0, f"llms.txt too large for single fetch: {size_kb:.1f} KB")
        self.assertGreaterEqual(size_kb, 12.0)

        # Fukushima 4-Stage Structure & Scriptwriting Engine markers
        for marker in [
            "Stage 1",
            "MOL",
            "STOP",
            "PAYOFF",
            "CHOOSE",
            "疑問の会話順プロット",
            "アイロニー",
            "EX-005",
            "EX-007",
            "EX-011",
            "敵対的N1選抜4問",
            "Continue seamlessly from the previous video.",
            "Yui from @Image2",
        ]:
            self.assertIn(marker, llms, f"Missing Fukushima/Muse2 marker in llms.txt: {marker}")

        # Zero `模倣禁止` disclaimer clutter or banned hook pollution in Section 5 digest
        digest_section = llms.split("## 5. 本日同期の共有素材ドライブ", 1)[1]
        self.assertIn("1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW", digest_section)
        self.assertIn("uc?export=download&id=", digest_section)
        for banned in ["模倣禁止", "毛穴消しゴム", "雪降ってる人", "剃っても剃っても", "バグセール", "彼女いる人は使用禁止", "🏻"]:
            self.assertNotIn(banned, digest_section, f"Banned pattern leaked into clean digest: {banned}")

    def test_03_clean_only_database_has_4_clean_formats_and_zero_dirty_entries(self) -> None:
        live = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(live["vessels"]), 4)
        format_ids = {v["id"] for v in live["vessels"]}
        self.assertEqual(
            format_ids,
            {"T1_PAYOFF_VLOG", "T2_STOP_SWITCH", "T3_CHOOSE_VERIFY", "T4_SILENT_DEMO"},
        )
        self.assertGreaterEqual(len(live["entries"]), 25)
        self.assertGreaterEqual(len(live["same_account_ab_pairs"]), 3)

        # Every entry in both live DB and winning_videos_100 must be 100% clean (zero violations, zero BA, zero sale hype)
        banned_re = re.compile(
            r"毛穴消しゴム|毛穴の黒ずみ|日数字幕|経過を撮る|バグセール|半額|(?<![A-Za-z])before(?![A-Za-z])|(?<![A-Za-z])SALE(?![A-Za-z])|セール|[%％]\s*(?:OFF|オフ)|パーセントオフ|歯黄ばみ|ホワイトニング|脱色|期間限定|特典|ぶっかけ|生理|スクイーズ|TWICE|モテ|メロがる|1ヶ月チャレンジ|断定は避ける|商品表示に合わせる",
            re.I,
        )
        for entry in live["entries"]:
            self.assertNotIn("compliance_note", entry)
            blob = " ".join(
                [
                    entry.get("hook_text", ""),
                    entry.get("transcript_excerpt", ""),
                    entry.get("caption_excerpt", ""),
                    entry.get("why_it_worked", ""),
                    entry.get("reusable_blueprint", ""),
                ]
            )
            self.assertIsNone(
                banned_re.search(blob),
                f"Dirty pattern leaked into live entry {entry['id']}: {banned_re.findall(blob)}",
            )
            for field_name in ("caption_excerpt", "why_it_worked", "reusable_blueprint"):
                val = entry.get(field_name) or ""
                self.assertIsNone(
                    re.search(r"。\d+$", val),
                    f"Mid-number cutoff in {entry['id']} {field_name}: {val[-25:]}",
                )
            if entry["vessel_id"] == "T4_SILENT_DEMO":
                self.assertIsNone(
                    re.search(r"男性の声|女性の声|男性早口|女性声|男性声|驚き声", entry.get("why_it_worked", "")),
                    f"Spoken video misclassified as T4_SILENT_DEMO: {entry['id']}",
                )

        w100 = json.loads((DIST_DIR / "data/winning_videos_100.json").read_text(encoding="utf-8"))
        self.assertTrue(w100.get("purged_non_compliant"))
        for v in w100.get("videos", []):
            vblob = json.dumps(v, ensure_ascii=False)
            self.assertIsNone(
                banned_re.search(vblob),
                f"Dirty pattern leaked into winning_videos_100 {v.get('id')}: {banned_re.findall(vblob)}",
            )

        vspec = json.loads((DIST_DIR / "data/vessels_and_prompts.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(vspec["version"], "9.0.0")
        self.assertEqual(len(vspec["clean_formats"]), 4)
        self.assertIn("fukushima_script_engine", vspec)
        self.assertIn("official_video2_rules", vspec["muse2_multi_angle_spec"])

        # Cross-check: every @handle benchmark in vessels_and_prompts.v1.json must exist in live["entries"] under the exact same format ID
        by_format_handles: dict[str, set[str]] = {}
        for e in live["entries"]:
            by_format_handles.setdefault(e["vessel_id"], set()).add(e["handle"])
        for fmt in vspec["clean_formats"]:
            fid = fmt["id"]
            for bm in fmt["clean_benchmarks"]:
                m = re.match(r"^@([A-Za-z0-9_.\-]+)\s", bm)
                self.assertIsNotNone(m, f"Malformed benchmark string: {bm}")
                h = m.group(1)
                self.assertIn(
                    h,
                    by_format_handles.get(fid, set()),
                    f"Benchmark @{h} in {fid} not enrolled under {fid} in winning_hooks_live.v1.json",
                )

        # Cross-check: every higher/exemplar URL in script_pairs.v1.json must exist in live["entries"] with matching format_id and views_per_day
        spairs = json.loads((DIST_DIR / "data/script_pairs.v1.json").read_text(encoding="utf-8"))
        entry_by_url = {e["url"]: e for e in live["entries"]}
        for p in spairs["pairs"]:
            u = p["higher"]["url"]
            self.assertIn(u, entry_by_url, f"Pair higher URL missing from live entries: {u}")
            self.assertEqual(entry_by_url[u]["vessel_id"], p["format_id"])
            self.assertEqual(entry_by_url[u]["views_per_day"], p["higher"]["views_per_day"])
        for ex in spairs["exemplars"]:
            u = ex["url"]
            self.assertIn(u, entry_by_url, f"Exemplar URL missing from live entries: {u}")
            self.assertEqual(entry_by_url[u]["vessel_id"], ex["format_id"])
            self.assertEqual(entry_by_url[u]["views_per_day"], ex["views_per_day"])

    def test_04_outer_4_locks_and_real_sales_48h_pdca(self) -> None:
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
                "9",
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

    def test_05_secure_vm_finisher_png_rendering_and_meta_oss_runner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            plan_path = tmp_path / "plan.json"
            plan_path.write_text(
                json.dumps(
                    {
                        "product": "黒豚肉汁 羽根つき冷凍生餃子",
                        "format": "T4",
                        "speed": 1.15,
                        "trim_tail_sec": 0.45,
                        "burn_subtitles": True,
                        "cta_arrow_from_sec": 16.0,
                        "caption": "#PR 水も油もいらない冷凍生餃子",
                        "subtitles": [
                            {"start": 0.0, "end": 2.3, "text": "フライパンに餃子が\n張り付いて破れた夜", "accent": "張り付いて"},
                            {"start": 16.0, "end": 19.5, "text": "ありがとう黒豚肉汁餃子\n続きは左下のリンクから", "accent": "左下のリンク"},
                        ],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            fake_clip = tmp_path / "clip1.mp4"
            fake_clip.write_bytes(b"fake")

            fin_res = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_VM_FINISHER),
                    "--clips",
                    str(fake_clip),
                    "--plan",
                    str(plan_path),
                    "--out",
                    str(tmp_path / "out.mp4"),
                    "--dry-run",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            fin_info = json.loads(fin_res.stdout)
            self.assertEqual(len(fin_info["overlays_rendered"]), 3)  # 2 subtitle PNGs + 1 arrow PNG
            for png_str in fin_info["overlays_rendered"]:
                p = Path(png_str)
                self.assertTrue(p.exists())
                self.assertGreater(p.stat().st_size, 1000)

            oss_res = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_OSS_RUNNER),
                    "--product",
                    "黒豚肉汁 羽根つき冷凍生餃子",
                    "--spark-model",
                    "meta-models/Muse-Spark-Open",
                    "--api-base",
                    "http://localhost:8000/v1",
                    "--out-dir",
                    str(tmp_path / "oss_out"),
                    "--dry-run",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Dry-run bundle written", oss_res.stdout)
            bundle = json.loads((tmp_path / "oss_out" / "meta_oss_request_bundle.json").read_text(encoding="utf-8"))
            self.assertEqual(bundle["spark_chat_payload_preview"]["model"], "meta-models/Muse-Spark-Open")
            self.assertEqual(bundle["muse_image_2_payload_template"]["model"], "muse-image-2.0")
            self.assertEqual(bundle["muse_video_2_payload_template"]["model"], "muse-video-2.0")
            self.assertTrue(bundle["endpoints"]["video_create"].endswith("/videos"))

    def test_06_browser_finisher_and_hallmark_discipline(self) -> None:
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="finisherCanvas"', html)
        self.assertIn("MediaRecorder", html)
        self.assertNotIn("模倣禁止:", html.split('<script id="osPayload"', 1)[0])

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

        script_match = re.search(r"<script>([\s\S]*?)</script>", html)
        self.assertIsNotNone(script_match)
        js = script_match.group(1)
        self.assertIn("drawOverlays(currentSourceSec)", js)
        self.assertIn("Math.abs(Number(o.value) - parsed.speed) < 0.001", js)
        self.assertIn(r"/```(?:json)?\s*([\s\S]*?)```/i", js)
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(js)
            js_tmp = tf.name
        syntax_res = subprocess.run(["node", "--check", js_tmp], capture_output=True, text=True)
        self.assertEqual(syntax_res.returncode, 0, syntax_res.stderr)

    def test_07_shared_drive_sync_and_beginner_zero_prompt_ui(self) -> None:
        drive = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(drive["parent_folder_id"], "1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW")
        keys = {p["product_key"] for p in drive["usable_products"]}
        for expected_key in ("calm7", "senseware_whitemusk", "derma_u", "tymo_curl"):
            self.assertIn(expected_key, keys)
        for p in drive["usable_products"]:
            anchor = p["primary_anchor_asset"]
            self.assertTrue(anchor["download_url"].startswith("https://drive.google.com/uc?export=download&id="))
        for ref in drive["reference_only_folders"]:
            self.assertFalse(ref["usable_for_video"])
        drive_blob = json.dumps(drive["usable_products"], ensure_ascii=False)
        self.assertNotIn("1ZAqVpWiA1IGaNSffQuhDPHL0wKOpb7B2", drive_blob)
        self.assertNotIn("とうあや", drive_blob)
        self.assertNotIn("red_1118_A_whowants_spray", drive_blob)

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="driveProductPills"', html)
        self.assertIn('id="copySpaceSetupBtn"', html)
        self.assertIn('id="inpProductError"', html)
        self.assertIn('<details class="disclosure-box"', html)
        self.assertIn("(OS v9.1)", html)
        llms_head = (DIST_DIR / "llms.txt").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("v9.1", llms_head)


if __name__ == "__main__":
    unittest.main()
