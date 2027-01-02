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
import shutil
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
            "muse/PRODUCTION_FLOW.md",
            "cases/assets-index.md",
            "data/drive_assets_live.v1.json",
            "data/winning_hooks_live.v1.json",
            "data/win_loss_benchmarks.v1.json",
            "data/vessels_and_prompts.v1.json",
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
        for private_rel in (
            "cases/calm7.md",
            "cases/senseware.md",
            "cases/golden-plan-example.md",
            "data/cases_db.v1.json",
            "data/legacy_pre_v16_fixtures.v1.json",
        ):
            self.assertFalse((DIST_DIR / private_rel).exists(), f"Private case fixture must NOT be published in dist/: {private_rel}")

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
        digest_section = llms.split("## 5. マイ素材ドライブ自動連携", 1)[1]
        self.assertNotIn("1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW", llms)
        self.assertNotIn("1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI", llms)
        self.assertIn("starter-kit/manifest.json", digest_section)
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
                "駅の改札前で充電2%になってコード忘れた時のあの絶望、これで一生終わった。朝のコード忘れをなくしたいなら、左下の公式リンクからカートに追加してみて。",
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
                            {"start": 16.0, "end": 19.5, "text": "左下の公式ショップから\nチェック", "accent": "公式ショップ"},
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
        self.assertEqual(drive.get("mode"), "oss_per_user")
        self.assertEqual(drive["parent_folder_id"], "")
        self.assertEqual(drive["usable_products"], [])
        self.assertEqual(drive["reference_only_folders"], [])
        ca = drive.get("common_assets") or {}
        self.assertEqual(len(ca.get("fonts") or []), 5)
        self.assertEqual(len(ca.get("arrows") or []), 4)
        self.assertEqual(len(ca.get("sfx") or []), 6)
        self.assertEqual(len(ca.get("sample_files") or []), 2)

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="driveProductPills"', html)
        self.assertIn('id="openAddCaseBtn"', html)
        self.assertIn('id="openDriveSetupBtn"', html)
        self.assertIn('id="copySpaceSetupBtn"', html)
        self.assertIn('id="inpProductError"', html)
        self.assertIn('<details class="disclosure-box"', html)
        self.assertIn("TikTok Shop 動画スタジオ", html)
        llms_head = (DIST_DIR / "llms.txt").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("v20.0", llms_head)

    def test_08_self_explanatory_3step_ux_and_whole_reply_parser(self) -> None:
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        for required_id in (
            "stepperItem1",
            "stepperItem2",
            "stepperItem3",
            "step1",
            "step2",
            "finisher",
            "openMuseWebLink",
            "chkFaceless",
            "chkSilent",
            "pasteFinisherBtn",
            "loadSampleFinisherBtn",
            "outCaptionPreview",
            "faqHeading",
        ):
            self.assertIn(f'id="{required_id}"', html, f"Missing UX element: {required_id}")

        self.assertIn('href="https://www.meta.ai/"', html)

        # Beginner-facing HTML before #adminDisclosure must have zero leaked internal jargon
        beginner_html = html.split('id="adminDisclosure"', 1)[0]
        beginner_jargon = ("MOL", "MOA", "EX-005", "EX-007", "EX-011", "PAYOFF", "CHOOSE", "Foley", "POV", "Monid", "JSON", "CTA", "CTR", "オーガニック", "AI肌変化BA", "商材")
        for jargon in beginner_jargon:
            self.assertNotIn(jargon, beginner_html, f"Internal jargon leaked into beginner UI: {jargon}")
        self.assertIsNone(
            re.search(r"\bBA\b|肌変化BA", beginner_html),
            "Abbreviation 'BA' leaked into beginner UI",
        )
        drive_for_beginner = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        for prod in drive_for_beginner.get("usable_products", []):
            ng_sum = str(prod.get("ng_summary") or "")
            self.assertNotIn("AI肌変化BA", ng_sum, f"Jargon 'AI肌変化BA' leaked into Step 1 ng_summary: {prod.get('product_key')}")
            self.assertIsNone(
                re.search(r"\bBA\b|肌変化BA", ng_sum),
                f"Abbreviation 'BA' leaked into Step 1 ng_summary ({prod.get('product_key')}): {ng_sum}",
            )

        # Also verify clean catalog entries and #pairsDisclosure A/B pairs contain zero jargon or broken ASR typos
        live = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        for pair in live.get("same_account_ab_pairs", []):
            pair_blob = " ".join(
                [
                    str((pair.get("win") or {}).get("hook") or ""),
                    str((pair.get("lose") or {}).get("hook") or ""),
                    str(pair.get("key_diff") or ""),
                ]
            )
            for jargon in beginner_jargon:
                self.assertNotIn(jargon, pair_blob, f"Internal jargon leaked into #pairsDisclosure A/B pair @{pair.get('handle')}: {jargon}")
            self.assertIsNone(
                re.search(r"\bBA\b|肌変化BA", pair_blob),
                f"Abbreviation 'BA' leaked into #pairsDisclosure A/B pair @{pair.get('handle')}",
            )
        for entry in live["entries"]:
            card_blob = " ".join(
                [
                    entry.get("hook_text", ""),
                    entry.get("why_it_worked", ""),
                    entry.get("reusable_blueprint", ""),
                ]
            )
            for jargon in beginner_jargon:
                self.assertNotIn(
                    jargon,
                    card_blob,
                    f"Internal jargon leaked into #catalog entry {entry['id']} (@{entry.get('handle')}): {jargon}",
                )
            self.assertIsNone(
                re.search(r"\bBA\b|肌変化BA", card_blob),
                f"Abbreviation 'BA' leaked into #catalog entry {entry['id']} (@{entry.get('handle')})",
            )
            entry_blob = " ".join(
                [
                    entry.get("hook_text", ""),
                    entry.get("transcript_excerpt", ""),
                    entry.get("caption_excerpt", ""),
                    entry.get("why_it_worked", ""),
                    entry.get("reusable_blueprint", ""),
                ]
            )
            for bad_token in ("CTA", "ピンフォメラレハンド", "タイヤー前", "鼻線用", "AVファンデ", "干渉小島", "ケア穴"):
                self.assertNotIn(bad_token, entry_blob, f"Corrupted ASR or jargon in {entry['id']}: {bad_token}")

        # Verify forgiving extractJsonObject handles raw JSON, fenced JSON, and whole Muse prose reply without fences
        script_js = re.search(r"<script>([\s\S]*?)</script>", html).group(1)
        fn_match = re.search(
            r"(function isFinisherObject\([\s\S]*?function extractJsonObject\([\s\S]*?\n      \})",
            script_js,
        )
        self.assertIsNotNone(fn_match, "Could not locate extractJsonObject in inline script")
        node_test = (
            fn_match.group(1)
            + """
const assert = require('node:assert');
assert.strictEqual(extractJsonObject('   '), null);
const wholeReply = [
  '動画を2本生成しました！保存してから仕上げてください。',
  '参考メモ: {"note": "ignore this helper"}',
  '{"product":"マーナ 冷凍ごはん容器","speed":1.15,"caption":"#PR 冷凍ご飯が変わった","subtitles":[{"start":0,"end":2.4,"text":"ラップの冷凍ご飯が\\\\nベチャッとなる夜 {実験}"}]}',
  '上の動画を保存したら、この返事をそのままコピーして元のページの【手順3】に貼るだけでテロップ入りの完成動画になります。'
].join('\\n');
const res = extractJsonObject(wholeReply);
assert.strictEqual(res.product, 'マーナ 冷凍ごはん容器');
assert.strictEqual(res.subtitles.length, 1);
"""
        )
        proc = subprocess.run(["node", "-e", node_test], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_09_v93_finisher_silent_hdr_bounce_tts_and_no_double_cta(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        self.assertIsNotNone(spec)
        fin = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(fin)

        # 1. TTS pronunciation guard (built-in official brand readings + plan override + tts_text)
        self.assertEqual(
            fin.apply_tts_pronunciations("ありがとうカームセブン、KINUIの美容液"),
            "ありがとうカーム セブン、きぬゆいの美容液",
        )
        self.assertEqual(
            fin.apply_tts_pronunciations("KINUI・MAGINA・Derma:U・TYMO"),
            "きぬゆい・マギナ・ダーマユー・タイモ",
        )
        custom_plan = {"tts_pronunciations": {"カームセブン": "カーム・セブン", "Anker": "アンカー"}}
        self.assertEqual(
            fin.apply_tts_pronunciations("カームセブンとAnker", custom_plan),
            "カーム・セブンとアンカー",
        )
        self.assertEqual(
            fin.resolve_subtitle_tts_text({"text": "ありがとうカームセブン", "tts_text": "ありがとう カーム セブン"}, {}),
            "ありがとう カーム セブン",
        )

        # 2. Audio-less clip fallback (anullsrc), HDR HLG->SDR bt709, clip_trims, bouncing arrow, voice track & room tone
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            c1 = tmp_path / "silent_sdr.mov"
            c2 = tmp_path / "audio_hdr.mov"
            vtrack = tmp_path / "voice.wav"
            c1.write_bytes(b"fake1")
            c2.write_bytes(b"fake2")
            vtrack.write_bytes(b"fakewav")

            plan = {
                "product": "カームセブン",
                "format": "T3",
                "speed": 1.0,
                "burn_subtitles": True,
                "cta_arrow_from_sec": 3.5,
                "clip_trims": [
                    {"start": 0.5, "end": 2.8},
                    {"start": 1.0, "end": 4.0},
                ],
                "subtitles": [
                    {"start": 0.0, "end": 2.0, "text": "正直とろみ強いと\n朝ヨレると思ってた", "accent": "ヨレる"},
                    {"start": 3.5, "end": 5.2, "text": "左下の公式リンクから\nカートに追加してみて", "accent": "公式リンク"},
                ],
            }
            clip_infos = [
                {"duration": 10.0, "has_audio": False, "is_hdr_hlg": False, "probed": True},
                {"duration": 10.0, "has_audio": True, "is_hdr_hlg": True, "probed": True},
            ]
            cmd, overlays = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c1, c2],
                plan=plan,
                work_dir=tmp_path,
                out_video=tmp_path / "out.mp4",
                clip_infos=clip_infos,
                voice_track=vtrack,
                enable_room_tone=True,
            )
            fc = cmd[cmd.index("-filter_complex") + 1]
            self.assertIn("anullsrc=channel_layout=stereo:sample_rate=48000", fc)
            self.assertIn("trim=start=0.500:end=2.800", fc)
            self.assertIn("trim=start=1.000:end=4.000", fc)
            self.assertIn("bt709", fc)
            self.assertIn(f"x='{fin.ARROW_BOUNCE_X_EXPR}':y='{fin.ARROW_BOUNCE_Y_EXPR}'", fc)
            self.assertIn("eval=frame:shortest=1", fc)
            self.assertIn("anoisesrc=color=pink", fc)
            self.assertIn("[aclip_bed][avoice]amix=inputs=2", fc)
            self.assertEqual(len(overlays), 3)

            # Verify `-loop 1 -framerate 30 -t <dur>` precedes the arrow PNG input so bounce animates every frame
            arrow_png_str = str(tmp_path / "cta_arrow.png")
            arrow_idx = cmd.index(arrow_png_str)
            self.assertGreaterEqual(arrow_idx, 7)
            self.assertEqual(cmd[arrow_idx - 7 : arrow_idx - 1], ["-loop", "1", "-framerate", "30", "-t", cmd[arrow_idx - 2]])
            self.assertEqual(cmd[arrow_idx - 1], "-i")
            self.assertGreater(float(cmd[arrow_idx - 2]), 5.0)

            cmd_no_rt, _ = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c1],
                plan=plan,
                work_dir=tmp_path,
                out_video=tmp_path / "out2.mp4",
                clip_infos=[clip_infos[0]],
                enable_room_tone=False,
            )
            fc_no_rt = cmd_no_rt[cmd_no_rt.index("-filter_complex") + 1]
            self.assertNotIn("anoisesrc", fc_no_rt)

        # 3. No double-CTA (ありがとう + 左下) and official readings + natural Japanese in cases_db.v1.json and dist/llms.txt
        cases_db = json.loads((CONTENT_DIR / "data/cases_db.v1.json").read_text(encoding="utf-8"))
        cases_by_id = {c["case_id"]: c for c in cases_db["cases"]}
        self.assertEqual(cases_by_id["calm7"]["tts_pronunciations"]["KINUI"], "きぬゆい")
        self.assertEqual(cases_by_id["senseware_whitemusk"]["tts_pronunciations"]["MAGINA"], "マギナ")
        cases_blob = json.dumps(cases_db, ensure_ascii=False)
        self.assertIn("朝も美容液を抜かなくなった", cases_blob)
        self.assertNotIn("朝に美容液を抜かなくなった", cases_blob)
        for case in cases_db["cases"]:
            self.assertIn("tts_pronunciations", case)
            for ex in case["clean_format_exemplars"]:
                for beat in ex["spoken_beats"] + ex["conversation_plot"]:
                    self.assertFalse(
                        ("ありがとう" in beat and "左下" in beat),
                        f"Double CTA leaked in cases_db {case['case_id']} {ex['format_id']}: {beat}",
                    )

        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        self.assertNotIn("正直この白いとろみ見て、朝塗ったらファンデがヨレると思ってた", llms)
        for required_rule in (
            "例文フレーズの流用・言い換えは厳禁",
            "広報パンフレット締め禁止",
            "二重CTA禁止",
            "Visual-First Sync",
            "tts_pronunciations",
            "muse_vm_finisher.py",
        ):
            self.assertIn(required_rule, llms, f"Missing v9.3 rule in llms.txt: {required_rule}")

        json_block_match = re.search(r"```json\s*([\s\S]*?)```", llms)
        self.assertIsNotNone(json_block_match)
        llms_fin_sample = json.loads(json_block_match.group(1))
        for sub in llms_fin_sample.get("subtitles", []):
            txt = sub.get("text", "")
            self.assertFalse("ありがとう" in txt and "左下" in txt, f"Double CTA in llms.txt JSON sample: {txt}")

        # 4. Verify browser finisher v9.9 reference telop + 2-tier line_scales + hook_tag + camera_motion + enlarged UGC stamp bounce
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("let fontSize = requestedFs;", html)
        self.assertIn("const SUBTITLE_POS_Y = { center: 980, lower: 1310, upper: 360 };", html)
        self.assertIn("const ACCENT_SCALE = 1.12;", html)
        self.assertIn("activeSub.line_scales", html)
        self.assertIn("finisherPlan.hook_tag", html)
        self.assertIn("animMode === 'impact'", html)
        self.assertIn("shotMotion === 'punch_in'", html)
        self.assertIn("shotMotion === 'push_in'", html)
        self.assertNotIn("const PILL_GAP = 22;", html)
        self.assertNotIn("drawRoundedPill(", html)
        self.assertIn("parseTelopSegments(", html)
        self.assertIn("function splitEmojiRuns(", html)
        self.assertIn("function drawColorEmojiRun(", html)
        self.assertIn("Math.round(16 * (0.5 + 0.5 * Math.sin(8.8 * timelineSec)))", html)
        self.assertIn("const arrowCx = 154;", html)
        self.assertIn("ctx.fillStyle = '#F42434';", html)
        self.assertIn("finisherPlan.legal_note", html)
        self.assertIn("shotTransition === 'rgb_flash'", html)
        self.assertIn("posKey === 'upper_mid' ? 520 : (SUBTITLE_POS_Y[posKey] || 980)", html)
        self.assertNotIn("ctx.rotate((-8 * Math.PI) / 180);", html)
        self.assertNotIn("tracePill(", html)
        self.assertNotIn("traceArrowPoly(", html)
        self.assertIn("finisherPlan.cta_badge_text", html)
        self.assertIn("finisherPlan.clip_trims", html)
        self.assertIn("videoEl.currentTime = cStart;", html)
        self.assertIn("videoEl.currentTime >= cEnd", html)
        self.assertIn("trimmedOffset += (cEnd - cStart);", html)

    def test_10_v94_sticker_exclusion_dropper_copy_pill_gap_and_position_support(self) -> None:
        import importlib.util
        from PIL import Image, ImageDraw

        # 1. Verify sync_drive_assets.py runs in clean OSS per-user mode (zero hardcoded private Drive IDs or unregistered products)
        sync_spec = importlib.util.spec_from_file_location("sync_drive_assets", CONTENT_DIR / "scripts" / "sync_drive_assets.py")
        assert sync_spec is not None and sync_spec.loader is not None
        sync_mod = importlib.util.module_from_spec(sync_spec)
        sync_spec.loader.exec_module(sync_mod)

        self.assertFalse(hasattr(sync_mod, "KNOWN_PRODUCT_META"))
        oss_payload = sync_mod.build_drive_payload()
        self.assertEqual(oss_payload.get("mode"), "oss_per_user")
        self.assertEqual(oss_payload.get("usable_products"), [])
        self.assertEqual(oss_payload.get("parent_folder_id"), "")
        drive = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(drive.get("usable_products"), [])

        # 2. Verify dropper-bottle accuracy (zero "2プッシュ" in llms.txt, SCRIPT_HANDBOOK.md, cases_db.v1.json)
        for base_dir, rel in (
            (DIST_DIR, "llms.txt"),
            (DIST_DIR, "muse/SCRIPT_HANDBOOK.md"),
            (CONTENT_DIR, "data/cases_db.v1.json"),
        ):
            txt = (base_dir / rel).read_text(encoding="utf-8")
            self.assertNotIn("2プッシュ", txt, f"Dropper bottle physical mismatch ('2プッシュ') still in {rel}")
        self.assertIn("ドバっと出しすぎると重いけど", (DIST_DIR / "llms.txt").read_text(encoding="utf-8"))
        self.assertIn("ドバっと出しすぎると重いけど", (DIST_DIR / "muse/SCRIPT_HANDBOOK.md").read_text(encoding="utf-8"))

        # 3. Verify v9.5 zero-gap inline emphasis, compact 56px sizing & position ("center" | "lower" | "upper")
        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        self.assertEqual(fin.SUBTITLE_FONT_SIZE, 62)
        self.assertEqual(fin.SUBTITLE_MAX_WIDTH, 820)
        self.assertFalse(hasattr(fin, "PILL_GAP"))
        self.assertFalse(hasattr(fin, "ACCENT_RGBA"))
        self.assertEqual(fin.resolve_subtitle_base_y("center"), 980)
        self.assertEqual(fin.resolve_subtitle_base_y("lower"), 1310)
        self.assertEqual(fin.resolve_subtitle_base_y("upper"), 360)
        self.assertEqual(fin.resolve_subtitle_base_y("upper_mid"), 520)
        self.assertEqual(fin.DEFAULT_CTA_BADGE_TEXT, "ここから買えるよ")
        self.assertEqual((fin.CTA_STAMP_X_MIN, fin.CTA_STAMP_X_MAX), (22, 288))
        self.assertEqual(fin.CTA_STAMP_Y_MIN, 1168)
        self.assertFalse(hasattr(fin, "ARROW_RED_RGBA"))
        self.assertEqual(fin.ARROW_BOUNCE_X_EXPR, "0")
        self.assertIn("16*", fin.ARROW_BOUNCE_Y_EXPR)

        dummy_img = Image.new("RGBA", (fin.CANVAS_W, fin.CANVAS_H), (0, 0, 0, 0))
        dummy_draw = ImageDraw.Draw(dummy_img)
        fpath = fin.detect_japanese_font()
        for sample_ln, sample_acc in [
            ("左下の公式ショップから", "公式ショップ"),
            ("カームセブンに変えてから", "カームセブン"),
            ("朝は1滴なら", "1滴"),
            ("見た目は{{cyan:濃厚}}なのに", ""),
        ]:
            segs = fin.parse_styled_line(sample_ln, accent=sample_acc, accent_color="yellow")
            fn, fa, _ = fin._load_fitted_fonts(fpath, 0, [segs], dummy_draw)
            lay = fin._measure_styled_line(segs, fn, fa, dummy_draw)
            self.assertAlmostEqual(lay["total_w"], sum(lay["widths"]), places=3)
            self.assertLessEqual(lay["total_w"], fin.SUBTITLE_MAX_WIDTH)

        # Render upper / center / lower subtitle cards and verify vertical centroid ordering
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            centroids: dict[str, float] = {}
            for pos in ("upper", "center", "lower"):
                out_png = fin.render_subtitle_card_png(
                    text="カートに\n追加してみて",
                    accent="カートに",
                    out_path=tmp_path / f"sub_{pos}.png",
                    position=pos,
                )
                im = Image.open(out_png)
                alpha = im.getchannel("A")
                bbox = alpha.getbbox()
                self.assertIsNotNone(bbox)
                assert bbox is not None
                centroids[pos] = (bbox[1] + bbox[3]) / 2.0
            self.assertLess(abs(centroids["upper"] - 360), 40)
            self.assertLess(abs(centroids["center"] - 980), 40)
            self.assertLess(abs(centroids["lower"] - 1310), 40)

    def test_11_v94_documentary_realism_muse2_rules_and_review_sheet(self) -> None:
        import importlib.util
        from PIL import Image

        # 1. Upgraded Muse 2 prompt brain (14 principles, 16 repair operators, 10-block skeleton, 2 contrastive exemplars)
        brain = json.loads((DIST_DIR / "data/muse2_prompt_brain.v1.json").read_text(encoding="utf-8"))
        principle_ids = {p["id"] for p in brain["empirical_principles"]}
        for pid in (
            "R11_DOCUMENTARY_ANTI_AD_REALISM",
            "R12_CHARACTER_SHEET_NEUTRAL_AND_DETAIL_CLOSEUP",
            "R13_LIVE_ROOM_SOUND_AND_QUOTED_SPEECH_LOCK",
            "R14_MUSE2_LATEST_DURATION_TAGS_AND_EMOTION_GUARD",
        ):
            self.assertIn(pid, principle_ids, f"Missing upgraded Muse 2 principle: {pid}")
        self.assertEqual(len(brain["realism_10_block_skeleton"]), 10)
        for rep_id in (
            "grey_backdrop_or_clone_leak",
            "overacted_emotion_or_ad_look",
            "spoken_stage_directions",
            "unintended_jump_cut_or_physics_swap",
        ):
            self.assertIn(rep_id, brain["repair_operators"], f"Missing upgraded repair operator: {rep_id}")
        self.assertGreaterEqual(len(brain["contrastive_exemplars"]), 2)

        # 2. llms.txt & install_muse_skill.sh wiring while staying under 35.0 KB
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        for marker in (
            "No poses, no presenting to camera, no theatrical acting",
            "framing responds a fraction late",
            "Say only the quoted lines once each",
            "They carry on with what they are doing as recording stops",
            "one continuous shot, no cuts",
            "ignore the grey studio backdrop and the several views",
            "frame_sheet.py --review",
        ):
            self.assertIn(marker, llms, f"Missing realism/Muse2 marker in llms.txt: {marker}")

        installer = (DIST_DIR / "scripts/install_muse_skill.sh").read_text(encoding="utf-8")
        self.assertIn("muse2_prompt_brain.v1.json", installer)
        self.assertIn("frame_sheet.py", installer)

        # 3. frame_sheet.py side-by-side master/product review sheet rendering
        fs_spec = importlib.util.spec_from_file_location("frame_sheet", CONTENT_DIR / "scripts" / "frame_sheet.py")
        assert fs_spec is not None and fs_spec.loader is not None
        fs_mod = importlib.util.module_from_spec(fs_spec)
        fs_spec.loader.exec_module(fs_mod)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            master_im = Image.new("RGB", (360, 640), (140, 140, 145))
            prod_im = Image.new("RGB", (360, 360), (180, 40, 50))
            f1 = Image.new("RGB", (360, 640), (70, 90, 110))
            f2 = Image.new("RGB", (360, 640), (90, 110, 130))
            f3 = Image.new("RGB", (360, 640), (110, 130, 150))
            out_png = tmp_path / "qc_review.png"
            meta = fs_mod.render_review_sheet_from_images(
                clip_rows=[("C1", [(0.0, f1), (4.5, f2), (9.5, f3)])],
                out_png=str(out_png),
                ref_images=[("MASTER KF1", master_im), ("PRODUCT @Image1", prod_im)],
                thumb_w=180,
                thumb_h=320,
            )
            self.assertEqual(meta["mode"], "review_sheet")
            self.assertEqual(meta["clips_checked"], 1)
            self.assertEqual(meta["samples_per_clip"], 3)
            self.assertEqual(meta["references_attached"], ["MASTER KF1", "PRODUCT @Image1"])
            self.assertTrue(out_png.exists())
            with Image.open(out_png) as sheet_im:
                self.assertGreater(sheet_im.width, 180 * 5)
                self.assertGreater(sheet_im.height, 320)

    def test_12_v95_reference_telop_and_jetcut_engine(self) -> None:
        import importlib.util
        from PIL import Image

        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # 1. Zero red-pill cushion; verify yellow/pink/cyan inline gradient fills + dark outlines at gap=0
            def sample_pixels(img_path: Path) -> list[tuple[int, int, int, int]]:
                im = Image.open(img_path).convert("RGBA")
                bbox = im.getchannel("A").getbbox()
                self.assertIsNotNone(bbox)
                assert bbox is not None
                cropped = im.crop(bbox)
                return list(cropped.getdata())

            yellow_png = fin.render_subtitle_card_png(
                text="朝のとろみ美容液",
                accent="とろみ美容液",
                accent_color="yellow",
                out_path=tmp_path / "t_yellow.png",
            )
            ypix = sample_pixels(yellow_png)
            # No legacy coral-red pill pixels (204, 46, 40)
            self.assertEqual(
                sum(1 for r, g, b, a in ypix if a > 200 and 190 <= r <= 220 and 35 <= g <= 60 and 30 <= b <= 55),
                0,
            )
            # Glossy yellow-to-gold gradient pixels + deep dark outline pixels present
            self.assertGreater(sum(1 for r, g, b, a in ypix if a > 220 and r > 240 and g > 220 and b > 120), 200)
            self.assertGreater(sum(1 for r, g, b, a in ypix if a > 220 and r > 240 and 180 <= g <= 220 and b < 90), 200)
            self.assertGreater(sum(1 for r, g, b, a in ypix if a > 220 and r < 30 and g < 30 and b < 35), 1000)

            pink_png = fin.render_subtitle_card_png(
                text="{{pink:カームセブン}}に変えてから",
                accent="",
                out_path=tmp_path / "t_pink.png",
            )
            ppix = sample_pixels(pink_png)
            # Native TikTok pink: pure white core (#FFFFFF) + thick coral-rose outline (#E42C6A = 228,44,106)
            self.assertGreater(sum(1 for r, g, b, a in ppix if a > 220 and 205 <= r <= 245 and g < 85 and 80 <= b <= 135), 400)
            self.assertGreater(sum(1 for r, g, b, a in ppix if a > 240 and r > 245 and g > 245 and b > 245), 800)

            cyan_png = fin.render_subtitle_card_png(
                text="見た目は{{cyan:濃厚}}なのに",
                accent="",
                out_path=tmp_path / "t_cyan.png",
            )
            cpix = sample_pixels(cyan_png)
            self.assertGreater(sum(1 for r, g, b, a in cpix if a > 220 and r < 140 and g > 175 and b > 220), 200)
            self.assertGreater(sum(1 for r, g, b, a in cpix if a > 240 and r > 245 and g > 245 and b > 245), 350)

            # 2. mincho_editorial + tilt + champagne-gold accent
            mincho_png = fin.render_subtitle_card_png(
                text="ドバっと出すと\n正直重いけど",
                accent="正直重い",
                style="mincho_editorial",
                angle=-3.5,
                out_path=tmp_path / "t_mincho.png",
            )
            mpix = sample_pixels(mincho_png)
            self.assertGreater(sum(1 for r, g, b, a in mpix if a > 220 and r > 240 and g > 215 and 95 <= b <= 190), 120)

            # 3. Horizontal 0deg CTA badge (公式ここ‼️) + straight downward vivid red arrow (#F42434), ZERO diagonal tilt / pill box
            arrow_png = fin.render_arrow_overlay_png(tmp_path / "t_arrow.png")
            apix = sample_pixels(arrow_png)
            # Vivid red straight arrow (#F42434 = 244,36,52)
            self.assertGreater(sum(1 for r, g, b, a in apix if a > 220 and r >= 230 and 20 <= g <= 55 and 35 <= b <= 70), 2000)
            # Coral-rose badge stroke (#E42C6A = 228,44,106) + pure white fill
            self.assertGreater(sum(1 for r, g, b, a in apix if a > 200 and 205 <= r <= 245 and g < 85 and 80 <= b <= 135), 1000)
            self.assertGreater(sum(1 for r, g, b, a in apix if a > 230 and r > 245 and g > 245 and b > 245), 800)

            # 4. Multi-cut clip_trims (reusing clip 0 + zoom/pan), stagger 2-layer pop & pop-in expr
            c0 = tmp_path / "c0.mov"
            c1 = tmp_path / "c1.mov"
            c0.write_bytes(b"c0")
            c1.write_bytes(b"c1")
            jet_plan = {
                "product": "カームセブン",
                "speed": 1.0,
                "jet_cut": True,
                "burn_subtitles": True,
                "cta_arrow_from_sec": 3.0,
                "clip_trims": [
                    {"clip": 0, "start": 1.0, "end": 2.2, "zoom": 1.15, "pan_x": 0.1},
                    {"clip": 1, "start": 0.5, "end": 1.7, "zoom": 1.04},
                    {"clip": 0, "start": 4.0, "end": 5.3, "zoom": 1.24},
                ],
                "subtitles": [
                    {"start": 0.0, "end": 1.2, "text": "乾かなくて\nティッシュで押さえてた", "accent": "ティッシュ", "anim": "stagger"},
                    {"start": 1.2, "end": 2.4, "text": "ドバっと出すと\n正直重いけど", "style": "mincho_editorial", "accent": "正直重い", "angle": -3.5},
                    {"start": 2.4, "end": 3.7, "text": "左下の公式ショップから", "accent": "公式ショップ", "position": "upper"},
                ],
            }
            infos = [
                {"duration": 10.0, "has_audio": True, "is_hdr_hlg": False, "probed": True},
                {"duration": 8.0, "has_audio": True, "is_hdr_hlg": False, "probed": True},
            ]
            cmd, overlays = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c0, c1],
                plan=jet_plan,
                work_dir=tmp_path / "work",
                out_video=tmp_path / "jet.mp4",
                clip_infos=infos,
            )
            fc = cmd[cmd.index("-filter_complex") + 1]
            # Stagger beat emits 2 separate PNGs + 2 normal beats + 1 arrow = 5 overlays
            self.assertEqual(len(overlays), 5)
            self.assertIn("[0:v]split=2[src0_v0][src0_v1]", fc)
            self.assertIn("crop=1080:1920:", fc)
            self.assertIn("pow(max(0,1-(t-", fc)
            self.assertIn("eval=frame:eof_action=pass", fc)
            self.assertIn("sin(8.8*t)", fc)

        # 5. Python normalize_jet_subtitles splits long multi-line subtitles unless lock_chunk=True
        split_out = fin.normalize_jet_subtitles(
            [
                {"start": 0.0, "end": 3.6, "text": "朝の美容液って\n乾くまで待つの\nほんと面倒だよね", "accent": "面倒"},
                {"start": 3.6, "end": 6.2, "text": "ここは固定\n分割しない", "lock_chunk": True},
            ]
        )
        self.assertGreaterEqual(len(split_out), 3)
        self.assertEqual(split_out[-1]["text"], "ここは固定\n分割しない")

        # 6. Browser JS parity check: parseTelopSegments, normalizeJetSubtitles, clip index & zoom
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        script_js = re.search(r"<script>([\s\S]*?)</script>", html).group(1)
        self.assertIn("drawCoverVideo(videoEl, liveZoom, shotPanX, shotPanY)", script_js)
        self.assertIn("mincho_editorial", script_js)
        self.assertIn("animMode === 'stagger'", script_js)
        self.assertIn("ct && ct.clip !== undefined ? ct.clip : idx", script_js)

        fn_match = re.search(
            r"(const TELOP_ACCENT_STYLES = \{[\s\S]*?function normalizeJetSubtitles\([\s\S]*?\n      \})",
            script_js,
        )
        self.assertIsNotNone(fn_match, "Could not locate v9.5 telop/jetcut helpers in index.html")
        node_check = (
            fn_match.group(1)
            + """
const assert = require('node:assert');
const segs = parseTelopSegments('見た目は{{cyan:濃厚}}なのに', '', 'yellow');
assert.strictEqual(segs.length, 3);
assert.strictEqual(segs[1].text, '濃厚');
assert.strictEqual(segs[1].color, 'cyan');
const segs2 = parseTelopSegments('朝のとろみ美容液', 'とろみ美容液', 'yellow');
assert.strictEqual(segs2.length, 2);
assert.strictEqual(segs2[1].color, 'yellow');
const jet = normalizeJetSubtitles([
  { start: 0.0, end: 3.6, text: '朝の美容液って\\n乾くまで待つの\\nほんと面倒だよね', accent: '面倒' },
  { start: 3.6, end: 6.2, text: '固定ブロック\\nそのまま', lock_chunk: true }
]);
assert.ok(jet.length >= 3, 'Expected auto split into >=3 chunks, got ' + jet.length);
assert.strictEqual(jet[jet.length - 1].text, '固定ブロック\\nそのまま');
"""
        )
        proc = subprocess.run(["node", "-e", node_check], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_13_v96_empirical_winning_hook_body_cta_fidelity(self) -> None:
        import importlib.util
        from unittest import mock
        from PIL import Image

        # 1. dist/llms.txt <= 35.0 KB, empirical high-CVR CTA rules present, and JSON sample uses bridge -> official link -> add-to-cart CTA
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        for marker in (
            "開始3.5秒以内",
            "定番CTA忠実ロック",
            "カートに追加してみて",
            "ここから買えるよ",
            "無言矢印ホールド",
        ):
            self.assertIn(marker, llms, f"Missing v9.8 empirical rule in llms.txt: {marker}")

        json_block_match = re.search(r"```json\s*([\s\S]*?)```", llms)
        self.assertIsNotNone(json_block_match)
        llms_fin_sample = json.loads(json_block_match.group(1))
        for sub in llms_fin_sample.get("subtitles", []):
            txt = sub.get("text", "")
            self.assertNotIn("ありがとう", txt, f"Invented CTA leaked into llms.txt sample: {sub}")
            self.assertNotIn("今の価格", txt, f"Weak disconnected price-check CTA leaked into llms.txt sample: {sub}")
        self.assertTrue(
            any("左下の公式リンクから" in s.get("text", "") for s in llms_fin_sample.get("subtitles", [])),
            "llms.txt JSON sample must use official-link CTA",
        )
        self.assertTrue(
            any("カートに追加してみて" in s.get("text", "") for s in llms_fin_sample.get("subtitles", [])),
            "llms.txt JSON sample must use concrete add-to-cart CTA",
        )

        # 2. Zero "ありがとう" and zero weak disconnected "今の価格チェックしてみて" in cases_db, vessels, SAMPLE_FINISHER_JSON, and calm7 plan
        cases_text = (CONTENT_DIR / "data/cases_db.v1.json").read_text(encoding="utf-8")
        self.assertNotIn("ありがとう", cases_text)
        self.assertNotIn("今の価格チェックしてみて", cases_text)
        self.assertIn("カートに追加してみて", cases_text)

        vessels_text = (DIST_DIR / "data/vessels_and_prompts.v1.json").read_text(encoding="utf-8")
        self.assertNotIn("ありがとう", vessels_text)

        live_db = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        vessels_blob = json.dumps(live_db.get("vessels", []), ensure_ascii=False)
        self.assertNotIn("ありがとう", vessels_blob)
        self.assertNotIn("今の価格チェックしてみて", vessels_blob)

        handbook_text = (DIST_DIR / "muse/SCRIPT_HANDBOOK.md").read_text(encoding="utf-8")
        self.assertIn("カートに追加してみて", handbook_text)

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        payload_match = re.search(r'<script id="osPayload" type="application/json">([\s\S]*?)</script>', html)
        self.assertIsNotNone(payload_match)
        os_payload = json.loads(payload_match.group(1))
        sample_fin_str = os_payload.get("sampleFinisherJson", "")
        self.assertNotIn("ありがとう", sample_fin_str)
        self.assertNotIn("今の価格チェックしてみて", sample_fin_str)
        self.assertNotIn("今の価格", sample_fin_str)
        sample_fin = json.loads(sample_fin_str)
        self.assertEqual(sample_fin["cta_arrow_from_sec"], 10.8)
        self.assertEqual(sample_fin["cta_badge_text"], "ここから買えるよ")
        self.assertTrue(any("左下の公式リンクから" in s["text"] for s in sample_fin["subtitles"]))
        self.assertTrue(any("カートに追加してみて" in s["text"] for s in sample_fin["subtitles"]))

        calm7_plan_path = REPO_ROOT / "workspace" / "work" / "calm7_v95_jetcut_plan.json"
        calm7_text = calm7_plan_path.read_text(encoding="utf-8")
        self.assertNotIn("ありがとう", calm7_text)
        self.assertNotIn("今の価格チェックしてみて", calm7_text)
        self.assertNotIn("今の価格", calm7_text)
        calm7_plan = json.loads(calm7_text)
        self.assertEqual(calm7_plan["format"], "T3")
        self.assertEqual(calm7_plan["cta_badge_text"], "公式ここ‼️")
        self.assertTrue(any("左下の公式リンクから" in s["text"] for s in calm7_plan["subtitles"]))
        self.assertTrue(any("カートに追加してみて" in s["text"] for s in calm7_plan["subtitles"]))

        # 3. muse_studio.py audit passes on all cases_db spoken_beats AND full calm7 plan script + caption
        cases_db = json.loads(cases_text)
        for case in cases_db.get("cases", []):
            cid = case["case_id"]
            for ex in case.get("clean_format_exemplars", []):
                joined_beats = "\n".join(ex.get("spoken_beats", []))
                self.assertIn("カートに追加してみて", joined_beats, f"Missing add-to-cart CTA in {cid}/{ex['format_id']}")
                res = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--text", joined_beats, "--case-id", cid],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, f"Audit failed for {cid}/{ex['format_id']}: {res.stdout}")

        calm7_full_text = "\n".join(s["text"] for s in calm7_plan["subtitles"]) + "\n" + calm7_plan.get("caption", "")
        res_calm7 = subprocess.run(
            [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--text", calm7_full_text, "--case-id", "calm7"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_calm7.returncode, 0, f"Calm-7 plan audit failed: {res_calm7.stdout}")

        # 4. Safe-zone arrow + badge alpha bbox strictly above TikTok Shop orange bar (y=1440..1520) even at +14px max bounce
        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        with tempfile.TemporaryDirectory() as tmp_arrow:
            tp = Path(tmp_arrow)
            arrow_with_badge = fin.render_arrow_overlay_png(tp / "arrow_badge.png", badge_text="公式ここ‼️")
            im_badge = Image.open(arrow_with_badge)
            bbox_badge = im_badge.getchannel("A").getbbox()
            self.assertIsNotNone(bbox_badge)
            assert bbox_badge is not None
            self.assertGreaterEqual(bbox_badge[0], 22, f"UGC stamp intrudes left of x=22: bbox={bbox_badge}")
            self.assertLess(bbox_badge[2], 300, f"UGC stamp intrudes right of x=300 (bottle risk): bbox={bbox_badge}")
            self.assertGreaterEqual(bbox_badge[1], 1168, f"UGC stamp intrudes above y=1168: bbox={bbox_badge}")
            self.assertLess(
                bbox_badge[3] + 18,
                1440,
                f"UGC stamp bottom at max +18px bounce ({bbox_badge[3] + 18}) intrudes into TikTok Shop bar y>=1440",
            )

            arrow_no_badge = fin.render_arrow_overlay_png(tp / "arrow_plain.png", badge_text="")
            im_plain = Image.open(arrow_no_badge)
            bbox_plain = im_plain.getchannel("A").getbbox()
            self.assertIsNotNone(bbox_plain)
            assert bbox_plain is not None
            self.assertGreater(bbox_plain[1], bbox_badge[1] + 40, f"Empty badge_text should omit top text line: badge={bbox_badge}, plain={bbox_plain}")
            self.assertLess(bbox_plain[3] + 18, 1440)

        # 5. build_jetcut_voice_track / cta_arrow_from_sec locks to the start of "左下の公式リンクから" for 3-beat CTAs
        three_beat_cta_entries = [
            (0, {"text": "こんなにとろみ強いと\n朝はベタつくと思ってた", "position": "center"}, "こんなにとろみ強いと朝はベタつくと思ってた"),
            (1, {"text": "朝の乾き待ちを\nなくしたいなら", "position": "center"}, "朝の乾き待ちをなくしたいなら"),
            (2, {"text": "左下の公式リンクから", "position": "upper"}, "左下の公式リンクから"),
            (3, {"text": "カートに追加してみて", "position": "upper"}, "カートに追加してみて"),
        ]
        bounds = [(0.0, 1.5), (1.5, 2.8), (2.8, 3.9), (3.9, 5.2)]
        self.assertEqual(fin.resolve_cta_arrow_start_sec(three_beat_cta_entries, bounds, speed=1.0), 2.8)
        self.assertEqual(fin.resolve_cta_arrow_start_sec(three_beat_cta_entries, bounds, speed=1.15), round(2.8 * 1.15, 4))

        # End-to-end mocked build_jetcut_voice_track check
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            mock_plan = {
                "product": "カームセブン",
                "format": "T3",
                "speed": 1.0,
                "cta_arrow_from_sec": 99.0,
                "subtitles": [
                    {"start": 0.0, "end": 1.2, "text": "朝の乾き待ちを\nなくしたいなら", "position": "center"},
                    {"start": 1.2, "end": 2.4, "text": "左下の公式リンクから", "position": "upper"},
                    {"start": 2.4, "end": 3.8, "text": "カートに追加してみて", "position": "upper"},
                ],
            }

            def fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                out_path = Path(cmd[-1])
                out_path.write_bytes(b"RIFFfake")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            with (
                mock.patch.object(fin, "find_edge_tts_binary", return_value="edge-tts"),
                mock.patch.object(fin, "find_ffmpeg_binary", return_value="ffmpeg"),
                mock.patch.object(fin.subprocess, "run", side_effect=fake_run),
                mock.patch.object(fin, "probe_duration_sec", side_effect=[1.2, 1.1, 1.3, 4.0]),
            ):
                _, updated = fin.build_jetcut_voice_track(
                    plan=mock_plan,
                    work_dir=tmp_path,
                    inter_gap_sec=0.025,
                )
            # Beat 0: 0.0 -> 1.2 (+0.025 gap => Beat 1 starts at 1.225), Beat 2 starts at 2.35
            self.assertAlmostEqual(updated["cta_arrow_from_sec"], 1.225, places=3)

    def test_14_v98_ugc_color_emoji_tts_strip_and_rich_sfx(self) -> None:
        import importlib.util
        from PIL import Image

        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        # 1. Color emoji rendering at non-strike sizes (56, 70) produces non-empty colorful pixels without invalid pixel size error
        for em_char, px_sz in [("🥹", 56), ("👇", 70), ("‼️", 56)]:
            em_img = fin.render_emoji_cluster_rgba(em_char, px_sz)
            bb = em_img.getchannel("A").getbbox()
            self.assertIsNotNone(bb, f"Emoji {em_char} rendered empty at {px_sz}px")
            pix = list(em_img.crop(bb).getdata())
            colorful = sum(1 for r, g, b, a in pix if a > 180 and (max(r, g, b) - min(r, g, b)) > 35)
            self.assertGreater(colorful, 150, f"Emoji {em_char} missing colorful pixels at {px_sz}px")

        # Full-width Japanese `！！！！！！` stays inside Japanese text runs (not split as emoji)
        self.assertEqual(fin.split_emoji_runs("残らない！！！！！！"), [("残らない！！！！！！", False)])
        self.assertEqual(
            fin.split_emoji_runs("抜かなくなった🥹🫶"),
            [("抜かなくなった", False), ("🥹", True), ("🫶", True)],
        )

        # Subtitle PNG with both `！！！！！！` and color emojis renders cleanly with pink outline & emoji color
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            sub_bang = fin.render_subtitle_card_png(
                text="全然ペタペタ\n残らない！！！！！！",
                accent="残らない！！！！！！",
                accent_color="pink",
                out_path=tp / "sub_bang.png",
            )
            im_bang = Image.open(sub_bang).convert("RGBA")
            self.assertIsNotNone(im_bang.getchannel("A").getbbox())

            sub_em = fin.render_subtitle_card_png(
                text="朝も美容液を\n抜かなくなった🥹🫶",
                accent="抜かなくなった",
                accent_color="yellow",
                out_path=tp / "sub_em.png",
            )
            im_em = Image.open(sub_em).convert("RGBA")
            self.assertIsNotNone(im_em.getchannel("A").getbbox())

        # 2. TTS emoji & repeated-exclamation stripper protects edge-tts from speaking emoji names aloud
        self.assertEqual(
            fin.resolve_edge_tts_text({"text": "朝ベタつくと思ってた💦🥹🫶‼️⁉️👇"}),
            "朝ベタつくと思ってた",
        )
        self.assertEqual(
            fin.resolve_edge_tts_text({"text": "全然ペタペタ\n残らない！！！！！！"}),
            "全然ペタペタ残らない！",
        )
        self.assertEqual(
            fin.resolve_edge_tts_text({"text": "メイク前に使ってみたら…"}),
            "メイク前に使ってみたら、",
        )
        self.assertEqual(
            fin.resolve_subtitle_tts_text({"text": "左下の公式リンクから🛒✨"}),
            "左下の公式リンクから",
        )
        self.assertEqual(
            fin.apply_tts_pronunciations("下地にいけるの助かりすぎる"),
            "したじにいけるのたすかりすぎる",
        )

        # 3. Purge 6 unfamiliar/rejected SFX, verify 100% classic 効果音ラボ SFX, Voice-Pocket EQ, 2-tier line_scales, punch_in motion & hook_tag
        sfx_dir = REPO_ROOT / "workspace" / "sfx"
        rejected_sfx_files = [
            "bubble-pop.wav",
            "boyon.wav",
            "shutter.wav",
            "tap.mp3",
            "teardrop.mp3",
            "cute-pop.wav",
        ]
        for fname in rejected_sfx_files:
            self.assertFalse((sfx_dir / fname).exists(), f"Rejected/unfamiliar SFX must be purged: {fname}")
            stem = Path(fname).stem
            self.assertNotIn(stem, fin.AUTO_UGC_SFX_CYCLE, f"Rejected SFX stem leaked into AUTO_UGC_SFX_CYCLE: {stem}")

        expected_classic_sfx = [
            "drum-japanese2.mp3",
            "drum-japanese-kaka1.mp3",
            "whip-gesture1.mp3",
            "punch-swing1.mp3",
            "sceneswitch1.mp3",
            "pa.mp3",
            "kotsudumi.mp3",
            "cork-pop.wav",
            "hyoushigi1.mp3",
            "pikon.mp3",
            "kira1.mp3",
            "kiran.mp3",
            "shakin1.mp3",
            "bishi.mp3",
            "shock.mp3",
            "tin1_short.mp3",
            "jajan.mp3",
        ]
        for fname in expected_classic_sfx:
            fp = sfx_dir / fname
            self.assertTrue(fp.is_file(), f"Missing classic 効果音ラボ SFX file: {fp}")
            self.assertGreater(fp.stat().st_size, 1000, f"Empty classic SFX file: {fp}")

        self.assertGreaterEqual(fin.DEFAULT_SFX_VOLUME, 0.40)

        calm7_plan = json.loads((REPO_ROOT / "workspace" / "work" / "calm7_v95_jetcut_plan.json").read_text(encoding="utf-8"))
        sfx_shot_count = sum(1 for ct in calm7_plan.get("clip_trims", []) if str(ct.get("sfx") or "").strip())
        self.assertGreaterEqual(sfx_shot_count, 12, f"Expected >= 12 SFX shots in Calm-7 plan, got {sfx_shot_count}")
        rejected_stems = {Path(f).stem for f in rejected_sfx_files}
        for ct in calm7_plan.get("clip_trims", []):
            self.assertNotIn(str(ct.get("sfx") or ""), rejected_stems)

        # 2-tier line_scales=[0.86, 1.30] renders Line 2 visibly taller & wider than Line 1 (never shrinking climax below normal 56px)
        with tempfile.TemporaryDirectory() as tmp_v99:
            tp = Path(tmp_v99)
            l0_png = fin.render_subtitle_card_png(
                text="全然ペタペタ\n残らない！！！！",
                accent="残らない！！！！",
                accent_color="pink",
                line_scales=[0.86, 1.30],
                line_indices=[0],
                out_path=tp / "climax_l0.png",
            )
            l1_png = fin.render_subtitle_card_png(
                text="全然ペタペタ\n残らない！！！！",
                accent="残らない！！！！",
                accent_color="pink",
                line_scales=[0.86, 1.30],
                line_indices=[1],
                out_path=tp / "climax_l1.png",
            )
            norm_png = fin.render_subtitle_card_png(
                text="前の美容液は",
                accent="",
                out_path=tp / "normal_56.png",
            )
            bb0 = Image.open(l0_png).getchannel("A").getbbox()
            bb1 = Image.open(l1_png).getchannel("A").getbbox()
            bbn = Image.open(norm_png).getchannel("A").getbbox()
            self.assertIsNotNone(bb0)
            self.assertIsNotNone(bb1)
            self.assertIsNotNone(bbn)
            assert bb0 is not None and bb1 is not None and bbn is not None
            h0 = bb0[3] - bb0[1]
            h1 = bb1[3] - bb1[1]
            hn = bbn[3] - bbn[1]
            self.assertGreater(h1, h0 * 1.25, f"Line 2 climax must be visibly taller than Line 1: h1={h1}, h0={h0}")
            self.assertGreater(h1, hn * 1.15, f"Climax line must never shrink smaller than normal 56px card: h1={h1}, hn={hn}")

            # Top hook_tag renders cleanly centered around Y=265
            ht_png = fin.render_hook_tag_png("朝のメイク前ガチ検証💄", tp / "hook_tag.png")
            ht_bb = Image.open(ht_png).getchannel("A").getbbox()
            self.assertIsNotNone(ht_bb)
            assert ht_bb is not None
            ht_cy = (ht_bb[1] + ht_bb[3]) / 2.0
            self.assertLess(abs(ht_cy - 265), 25, f"hook_tag centroid should be near Y=265, got {ht_cy}")

            # Enlarged bottom-left UGC stamp satisfies bbox[3] + 18 < 1440 and bbox[2] < 300
            st_png = fin.render_arrow_overlay_png(tp / "stamp_v99.png", badge_text="公式ここ‼️")
            st_bb = Image.open(st_png).getchannel("A").getbbox()
            self.assertIsNotNone(st_bb)
            assert st_bb is not None
            self.assertLess(st_bb[3] + 18, 1440, f"Enlarged stamp bounce exceeds y=1440: bbox={st_bb}")
            self.assertLess(st_bb[2], 300, f"Enlarged stamp exceeds x=300: bbox={st_bb}")

        # Dynamic camera_motion="punch_in" builds eval=frame zoom filter, auto-SFX + stagger_sfx + hook_tag + Voice-Pocket EQ
        punch_filter = fin._build_scale_crop_filter(1.18, 0.0, 0.0, camera_motion="punch_in", dur_sec=1.45)
        self.assertIn("eval=frame", punch_filter)
        self.assertIn("scale=w='max(1080,trunc(1080*(", punch_filter)
        self.assertIn("crop=1080:1920:", punch_filter)

        with tempfile.TemporaryDirectory() as tmp_sfx:
            tp = Path(tmp_sfx)
            c0 = tp / "c0.mov"
            c0.write_bytes(b"fake")
            auto_plan = {
                "product": "テスト",
                "speed": 1.0,
                "jet_cut": True,
                "burn_subtitles": True,
                "cta_arrow_from_sec": 3.0,
                "hook_tag": {"text": "朝のメイク前ガチ検証💄", "start": 0.0, "end_beat": 2},
                "clip_trims": [
                    {"clip": 0, "start": 0.0, "end": 1.0, "zoom": 1.18, "camera_motion": "punch_in"},
                    {"clip": 0, "start": 1.0, "end": 2.0, "zoom": 1.14, "camera_motion": "push_in"},
                    {"clip": 0, "start": 2.0, "end": 3.0},
                    {"clip": 0, "start": 3.0, "end": 4.0},
                    {"clip": 0, "start": 4.0, "end": 5.0},
                ],
                "subtitles": [
                    {"start": 0.0, "end": 1.4, "text": "1行目\n2行目", "anim": "stagger", "stagger_sfx": "drum-japanese-kaka1", "stagger_sfx_gain": 0.46},
                    {"start": 1.4, "end": 2.8, "text": "全然ペタペタ\n残らない！！！！", "accent": "残らない！！！！", "accent_color": "pink", "anim": "impact", "line_scales": [0.86, 1.30]},
                ],
            }
            cmd, overlays = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c0],
                plan=auto_plan,
                work_dir=tp / "work",
                out_video=tp / "out.mp4",
                clip_infos=[{"duration": 10.0, "has_audio": False, "is_hdr_hlg": False, "probed": True}],
                sfx_dir=sfx_dir,
            )
            fc = cmd[cmd.index("-filter_complex") + 1]
            self.assertIn(f"volume={fin.DEFAULT_SFX_VOLUME:.3f}", fc)
            self.assertGreaterEqual(fc.count("[sfx"), 5, "Auto-SFX (4/5 shots) + stagger_sfx should yield >=5 SFX tracks")
            self.assertIn("eval=frame", fc)
            self.assertIn("sin(3.14159*(t-", fc)
            self.assertTrue(any(p.name == "hook_tag.png" for p in overlays), "hook_tag.png should be rendered")
            if fin.find_ffmpeg_binary():
                self.assertIn("equalizer=f=2800:t=q:w=1.2:g=-2.0", fc)

        # 4. dist/llms.txt size <= 35.0 KB with v9.9 classic 効果音ラボ & impact guidelines
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        for marker in ("素人UGC感テロップ", "非業者スタンプ誘導", "高密度UGC効果音", "効果音ラボ", "line_scales", "camera_motion"):
            self.assertIn(marker, llms, f"Missing v9.9 guideline in llms.txt: {marker}")

    def test_15_v100_hybrid_real_plus_ai_gapfill(self) -> None:
        import importlib.util
        from PIL import Image

        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)
        ffmpeg_bin = fin.find_ffmpeg_binary() or "ffmpeg"
        frame_sheet_cli = CONTENT_DIR / "scripts" / "frame_sheet.py"

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)

            # 1. frame_sheet.py --extract-ref SDR keyframe extraction
            test_mp4 = tp / "real_sample.mp4"
            subprocess.run(
                [
                    ffmpeg_bin, "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc=duration=1.5:size=360x640:rate=15",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    str(test_mp4),
                ],
                check=True,
            )
            ref_png = tp / "real_ref_sdr.png"
            ext_res = subprocess.run(
                [
                    sys.executable,
                    str(frame_sheet_cli),
                    "--extract-ref",
                    str(test_mp4),
                    "--at",
                    "0.6",
                    "--out",
                    str(ref_png),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            ext_meta = json.loads(ext_res.stdout)
            self.assertTrue(ref_png.exists(), "frame_sheet --extract-ref did not create output PNG")
            self.assertEqual(ext_meta["size"], [360, 640])
            self.assertAlmostEqual(ext_meta["at_sec"], 0.6, places=2)
            with Image.open(ref_png) as im:
                self.assertEqual(im.size, (360, 640))

            # 2. muse_vm_finisher.py clip_sources hybrid interleaving (without --drive-ids CLI flag)
            gap0 = tp / "gap0.mp4"
            gap2 = tp / "gap2.mp4"
            local_drive = tp / "01_1HybridDriveRealA.mov"
            gap0.write_bytes(b"gap0")
            gap2.write_bytes(b"gap2")
            local_drive.write_bytes(b"real_drive_local")

            hybrid_plan = {
                "product": "カームセブン",
                "format": "T2",
                "speed": 1.0,
                "jet_cut": True,
                "burn_subtitles": True,
                "cta_arrow_from_sec": 3.5,
                "clip_sources": [
                    {"clip": 0, "kind": "muse_video", "label": "AI補完：朝の失敗場面"},
                    {"clip": 1, "kind": "drive", "drive_id": "1HybridDriveRealA", "label": "実写：スポイト1滴"},
                    {"clip": 2, "kind": "muse_video", "label": "AI補完：お出かけ前"},
                ],
                "clip_trims": [
                    {"clip": 0, "start": 0.0, "end": 1.2},
                    {"clip": 1, "start": 0.4, "end": 1.8},
                    {"clip": 2, "start": 0.0, "end": 1.1},
                    {"clip": 1, "start": 2.0, "end": 3.2},
                ],
                "subtitles": [
                    {"start": 0.0, "end": 1.2, "text": "朝の失敗場面💦", "accent": "失敗"},
                    {"start": 1.2, "end": 2.6, "text": "実写の1滴で✨", "accent": "1滴"},
                    {"start": 2.6, "end": 4.9, "text": "左下の公式リンクから\nカートに追加してみて‼️", "accent": "カートに追加", "position": "upper"},
                ],
            }
            plan_path = tp / "hybrid_plan.json"
            plan_path.write_text(json.dumps(hybrid_plan, ensure_ascii=False), encoding="utf-8")

            # 2a. --clips gap0.mp4 gap2.mp4 with ZERO --drive-ids -> interleaves drive placeholder at slot 1
            res_hybrid = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_VM_FINISHER),
                    "--clips",
                    str(gap0),
                    str(gap2),
                    "--plan",
                    str(plan_path),
                    "--out",
                    str(tp / "out_hybrid.mp4"),
                    "--dry-run",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            info_hybrid = json.loads(res_hybrid.stdout)
            resolved_a = info_hybrid["resolved_clips"]
            self.assertEqual(len(resolved_a), 3)
            self.assertEqual(Path(resolved_a[0]).resolve(), gap0.resolve())
            self.assertIn("1HybridDriveRealA", Path(resolved_a[1]).name)
            self.assertEqual(Path(resolved_a[2]).resolve(), gap2.resolve())

            ffmpeg_cmd = info_hybrid["ffmpeg_cmd"]
            i_args = [ffmpeg_cmd[i + 1] for i in range(len(ffmpeg_cmd) - 1) if ffmpeg_cmd[i] == "-i"]
            self.assertEqual(i_args[:3], resolved_a)

            # 2b. Smart dedup when local file contains drive_id in filename
            res_dedup = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_VM_FINISHER),
                    "--clips",
                    str(gap0),
                    str(local_drive),
                    str(gap2),
                    "--plan",
                    str(plan_path),
                    "--out",
                    str(tp / "out_dedup.mp4"),
                    "--dry-run",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            info_dedup = json.loads(res_dedup.stdout)
            resolved_b = info_dedup["resolved_clips"]
            self.assertEqual(len(resolved_b), 3)
            self.assertEqual(Path(resolved_b[0]).resolve(), gap0.resolve())
            self.assertEqual(Path(resolved_b[1]).resolve(), local_drive.resolve())
            self.assertEqual(Path(resolved_b[2]).resolve(), gap2.resolve())

        # 3. Prompt Brain R15 + hybrid_continuity_mismatch & dist/llms.txt <= 35.0 KB
        brain = json.loads((DIST_DIR / "data/muse2_prompt_brain.v1.json").read_text(encoding="utf-8"))
        principle_ids = {p["id"] for p in brain["empirical_principles"]}
        self.assertIn("R15_HYBRID_REAL_AI_CONTINUITY_LOCK", principle_ids)
        self.assertIn("hybrid_continuity_mismatch", brain["repair_operators"])

        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        for marker in ("clip_sources", "--extract-ref", "ハイブリッド"):
            self.assertIn(marker, llms, f"Missing v10.0 hybrid marker in llms.txt: {marker}")
        self.assertNotIn("次首フレーム", llms, "Unnatural loanword '次首フレーム' still in llms.txt")
        digest_section5 = llms.split("## 5. マイ素材ドライブ自動連携", 1)[1]
        self.assertNotIn("(…", digest_section5, "Dangling '(…' truncation in dist/llms.txt Section 5")
        self.assertNotIn("（…", digest_section5, "Dangling '（…' truncation in dist/llms.txt Section 5")
        self.assertIsNone(
            re.search(r"→\s*【[^】]*】?\s*…", digest_section5),
            "Dangling '→【...】…' truncation in dist/llms.txt Section 5",
        )

        live_hooks_txt = (DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8")
        self.assertNotIn(
            "『公式はここ』付き赤白バウンス矢印",
            live_hooks_txt,
            "Legacy arrow copy still present in winning_hooks_live.v1.json",
        )

        # 4. Web UI Hybrid Checklist & Node unit test for DRIVE_FILE_INDEX + matchClipsToSourceSlots + autoAlignClipsToSources
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="hybridClipChecklist"', html)
        self.assertIn('id="selectedClipsOrder"', html)
        self.assertLess(
            html.index('for="inpFinisherJson"'),
            html.index('id="clipFilesHeading"'),
            "Step 3 should put Muse reply paste (1) before video file picker (2)",
        )

        script_js = re.search(r"<script>([\s\S]*?)</script>", html).group(1)
        fn_match = re.search(
            r"(function sanitizeBeginnerText\([\s\S]*?function autoAlignClipsToSources\([\s\S]*?\n      \})",
            script_js,
        )
        self.assertIsNotNone(fn_match, "Could not locate hybrid clip helpers in dist/index.html")
        drive_fixture = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        drive_fixture["usable_products"] = [
            {
                "product_key": "user_sample_hair",
                "videos": [
                    {
                        "id": "1LmjqseWpnB3RG1WdVdkFGLuAIjEpaoFP",
                        "name": "v01.mp4",
                        "kind": "video",
                        "download_url": "https://drive.google.com/uc?export=download&id=1LmjqseWpnB3RG1WdVdkFGLuAIjEpaoFP",
                    }
                ],
                "images": [],
            }
        ]
        drive_json_str = json.dumps(drive_fixture, ensure_ascii=False)
        node_test = (
            "function getAllUserCases() { return (DATA.driveAssets && DATA.driveAssets.usable_products) || []; }\n"
            "const DATA = { driveAssets: "
            + drive_json_str
            + " };\n"
            + fn_match.group(1)
            + """
const assert = require('node:assert');
// Sanitizer strips all banned/internal jargon cleanly
const cleaned = sanitizeBeginnerText('実写POV CTA CTR Foley JSON MOL MOA PAYOFF CHOOSE STOP Monid オーガニック AI肌変化BA BA R15 EX-011 商材');
for (const tok of ['POV', 'CTA', 'CTR', 'Foley', 'JSON', 'MOL', 'MOA', 'PAYOFF', 'CHOOSE', 'STOP', 'Monid', 'オーガニック', 'R15', 'EX-011', '商材']) {
  assert.ok(!cleaned.includes(tok), 'Token leaked after sanitizeBeginnerText: ' + tok + ' in ' + cleaned);
}
assert.ok(!/\\bBA\\b/.test(cleaned), 'BA leaked in ' + cleaned);

// 4a. Real .mp4 Drive clip (derma_u v01.mp4 via DRIVE_FILE_INDEX) + muse_hook.mp4 reordering
const dermaDriveId = '1LmjqseWpnB3RG1WdVdkFGLuAIjEpaoFP';
assert.strictEqual(DRIVE_FILE_INDEX[dermaDriveId].name, 'v01.mp4');
const sourcesDerma = normalizeClipSources({
  clip_sources: [
    { clip: 1, kind: 'drive', drive_id: dermaDriveId, label: '実写POV：手元' },
    { clip: 0, kind: 'muse_video', label: 'AI補完：朝の失敗' }
  ]
});
assert.strictEqual(sourcesDerma.length, 2);
assert.strictEqual(sourcesDerma[0].clip, 0);
assert.strictEqual(sourcesDerma[0].kind, 'muse_video');
assert.strictEqual(sourcesDerma[1].clip, 1);
assert.strictEqual(sourcesDerma[1].driveId, dermaDriveId);
assert.strictEqual(sourcesDerma[1].driveFileName, 'v01.mp4');
assert.ok(sourcesDerma[1].downloadUrl.includes('id=' + dermaDriveId));
assert.ok(!sourcesDerma[1].label.includes('POV'), 'Expected beginner label sanitization, got ' + sourcesDerma[1].label);

const resMp4 = autoAlignClipsToSources(
  [{ name: 'v01.mp4' }, { name: 'muse_hook.mp4' }],
  sourcesDerma
);
assert.strictEqual(resMp4.reordered, true);
assert.deepStrictEqual(resMp4.files.map((f) => f.name), ['muse_hook.mp4', 'v01.mp4']);

// Duplicate download suffix "v01 (1).mp4" also matches v01.mp4 cleanly
const resDup = autoAlignClipsToSources(
  [{ name: 'v01 (1).mp4' }, { name: 'muse_hook.mp4' }],
  sourcesDerma
);
assert.strictEqual(resDup.reordered, true);
assert.deepStrictEqual(resDup.files.map((f) => f.name), ['muse_hook.mp4', 'v01 (1).mp4']);

// 4b. Partial selection: Slot 0 = drive, Slot 1 = muse_video, user selected ONLY muse_hook.mp4
const sourcesDriveFirst = normalizeClipSources({
  clip_sources: [
    { clip: 0, kind: 'drive', drive_id: dermaDriveId, label: '実写：手元' },
    { clip: 1, kind: 'muse_video', label: 'AI補完：朝の失敗' }
  ]
});
const partialMatch = matchClipsToSourceSlots([{ name: 'muse_hook.mp4' }], sourcesDriveFirst);
assert.strictEqual(partialMatch.slotFiles[0], null, 'Slot 0 Drive must NOT be falsely matched to muse_hook.mp4');
assert.ok(partialMatch.slotFiles[1] && partialMatch.slotFiles[1].name === 'muse_hook.mp4');
"""
        )
        proc = subprocess.run(["node", "-e", node_test], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_16_v110_saleswriting_horizontal_and_ba_drop(self) -> None:
        import importlib.util
        from PIL import Image

        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        # 1. Horizontal 0deg lock, upper_mid=520, giant 112px emoji BA cards, and zero "angle" in sample JSONs
        self.assertEqual(fin.SUBTITLE_DEFAULT_FONT_SIZE, 62)
        self.assertEqual(fin.HOOK_TAG_TILT_DEG, 0.0)
        self.assertEqual(fin.CTA_STAMP_TILT_DEG, 0.0)
        self.assertEqual(fin.ARROW_BOUNCE_X_EXPR, "0")
        self.assertEqual(fin.resolve_subtitle_base_y("upper_mid"), 520)

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        payload_match = re.search(r'<script id="osPayload" type="application/json">([\s\S]*?)</script>', html)
        self.assertIsNotNone(payload_match)
        sample_fin_str = json.loads(payload_match.group(1)).get("sampleFinisherJson", "")
        self.assertNotIn('"angle"', sample_fin_str, 'SAMPLE_FINISHER_JSON must not contain "angle"')

        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        json_block_match = re.search(r"```json\s*([\s\S]*?)```", llms)
        self.assertIsNotNone(json_block_match)
        self.assertNotIn('"angle"', json_block_match.group(1), 'llms.txt JSON sample must not contain "angle"')

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)

            # Giant 112px single-emoji BA cards (😢 / 😎)
            for idx, em in enumerate(("😢", "😎")):
                em_png = fin.render_subtitle_card_png(
                    text=em,
                    accent="",
                    font_size=112,
                    position="center",
                    out_path=tp / f"ba_emoji_{idx}.png",
                )
                bb = Image.open(em_png).getchannel("A").getbbox()
                self.assertIsNotNone(bb)
                assert bb is not None
                self.assertGreaterEqual(bb[3] - bb[1], 95, f"Giant emoji {em} at 112px rendered too small: {bb}")

            # Clean straight red arrow safe-zone invariants
            arr_png = fin.render_arrow_overlay_png(tp / "arrow_v11.png", badge_text="公式ここ‼️")
            arr_bb = Image.open(arr_png).getchannel("A").getbbox()
            self.assertIsNotNone(arr_bb)
            assert arr_bb is not None
            self.assertLess(arr_bb[3] + 18, 1440)
            self.assertLess(arr_bb[2], 300)

            # Top-left legal_note overlay PNG
            ln_png = fin.render_legal_note_png(
                "※あくまで個人の感想です。\n※個人差があり効果効能を保証するものではありません。",
                tp / "legal_note.png",
            )
            ln_bb = Image.open(ln_png).getchannel("A").getbbox()
            self.assertIsNotNone(ln_bb)
            assert ln_bb is not None
            self.assertGreaterEqual(ln_bb[0], 25)
            self.assertLess(ln_bb[0], 50)
            self.assertGreaterEqual(ln_bb[1], 115)
            self.assertLess(ln_bb[3], 220)

            # 2. transition="rgb_flash", legal_note, --bgm-track mixing, and sfx_density="selective"
            c0 = tp / "c0.mp4"
            bgm = tp / "bgm.mp3"
            voice = tp / "voice.wav"
            c0.write_bytes(b"clip")
            bgm.write_bytes(b"bgm")
            voice.write_bytes(b"voice")

            sel_plan = {
                "product": "カームセブン",
                "format": "T3",
                "speed": 1.0,
                "jet_cut": True,
                "burn_subtitles": True,
                "sfx_density": "selective",
                "legal_note": "※あくまで個人の感想です。",
                "cta_arrow_from_sec": 3.0,
                "clip_trims": [
                    {"clip": 0, "start": 0.0, "end": 1.5, "sfx": "pikon"},
                    {"clip": 0, "start": 1.5, "end": 3.0, "transition": "rgb_flash"},
                    {"clip": 0, "start": 3.0, "end": 4.5},
                    {"clip": 0, "start": 4.5, "end": 6.0},
                ],
                "subtitles": [
                    {"start": 0.0, "end": 2.0, "text": "テスト字幕", "position": "upper_mid"},
                ],
            }
            sfx_dir = REPO_ROOT / "workspace" / "sfx"
            cmd_voice, overlays_v = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c0],
                plan=sel_plan,
                work_dir=tp / "w_voice",
                out_video=tp / "out_voice.mp4",
                clip_infos=[{"duration": 10.0, "has_audio": False, "is_hdr_hlg": False, "probed": True}],
                voice_track=voice,
                sfx_dir=sfx_dir,
                bgm_track=bgm,
                bgm_volume=-1.0,
            )
            fc_v = cmd_voice[cmd_voice.index("-filter_complex") + 1]
            self.assertIn("[abgm]", fc_v)
            self.assertIn("volume=0.0950", fc_v)
            self.assertIn("afade=t=out", fc_v)
            self.assertIn("-stream_loop", cmd_voice)
            # Only 1 explicit SFX shot in selective mode -> exactly 1 [sfx0] node (2 occurrences: define + amix)
            self.assertEqual(fc_v.count("[sfx0]"), 2)
            self.assertEqual(fc_v.count("[sfx1]"), 0)
            self.assertTrue(any(p.name == "legal_note.png" for p in overlays_v))
            self.assertTrue(("rgbashift" in fc_v) or ("eq=brightness=0.11" in fc_v))

            # Voice-less T4 BA drop auto-resolves BGM volume to 0.80 and mutes raw clip audio by default
            cmd_t4, _ = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c0],
                plan=sel_plan,
                work_dir=tp / "w_t4",
                out_video=tp / "out_t4.mp4",
                clip_infos=[{"duration": 10.0, "has_audio": True, "is_hdr_hlg": False, "probed": True}],
                voice_track=None,
                sfx_dir=sfx_dir,
                bgm_track=bgm,
                bgm_volume=-1.0,
            )
            fc_t4 = cmd_t4[cmd_t4.index("-filter_complex") + 1]
            self.assertIn("volume=0.8000", fc_t4)
            self.assertIn("[aclip]volume=0.0[amain_raw]", fc_t4)
            self.assertNotIn("[0:a]asplit=", fc_t4)

            # keep_clip_audio=True preserves raw clip audio even when bgm_track is active
            cmd_t4_keep, _ = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c0],
                plan=sel_plan,
                work_dir=tp / "w_t4_keep",
                out_video=tp / "out_t4_keep.mp4",
                clip_infos=[{"duration": 10.0, "has_audio": True, "is_hdr_hlg": False, "probed": True}],
                voice_track=None,
                sfx_dir=sfx_dir,
                bgm_track=bgm,
                bgm_volume=-1.0,
                keep_clip_audio=True,
            )
            fc_t4_keep = cmd_t4_keep[cmd_t4_keep.index("-filter_complex") + 1]
            self.assertIn("[aclip]anull[amain_raw]", fc_t4_keep)
            self.assertIn("[0:a]asplit=", fc_t4_keep)

            # plan["mute_clip_audio"] silences raw clip mic hiss even when voice_track is active
            muted_voice_plan = dict(sel_plan, mute_clip_audio=True)
            cmd_voice_muted, _ = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[c0],
                plan=muted_voice_plan,
                work_dir=tp / "w_voice_muted",
                out_video=tp / "out_voice_muted.mp4",
                clip_infos=[{"duration": 10.0, "has_audio": True, "is_hdr_hlg": False, "probed": True}],
                voice_track=voice,
                sfx_dir=sfx_dir,
                bgm_track=bgm,
                bgm_volume=-1.0,
            )
            fc_vm = cmd_voice_muted[cmd_voice_muted.index("-filter_complex") + 1]
            self.assertIn("[aclip]volume=0.0[aclip_bed]", fc_vm)
            self.assertNotIn("[0:a]asplit=", fc_vm)

        # 3. Sales-writing 4 pillars + T4-B + horizontal 0deg + R16 1-sec visual hooks in dist/llms.txt & brain
        for marker in ("衝撃", "目新しさ", "飽きない", "ディール", "買う言い訳", "T4-B", "rgb_flash", "legal_note", "水平", "R16", "split_v"):
            self.assertIn(marker, llms, f"Missing v11.0/v11.1 sales-writing/R16 marker in llms.txt: {marker}")

        brain = json.loads((DIST_DIR / "data/muse2_prompt_brain.v1.json").read_text(encoding="utf-8"))
        brain_ids = {p["id"] for p in brain["empirical_principles"]}
        self.assertIn("R16_FIRST_1SEC_VISUAL_HOOK_14", brain_ids)

        # 4. v11.1 zoom=2.12 + pan_x trunc(...) expression (no round()) & 2-split layout (split_v / split_h)
        macro_filter = fin._build_scale_crop_filter(2.12, -0.14, 0.22, camera_motion="push_in", dur_sec=2.8)
        self.assertIn("trunc((iw-1080)*", macro_filter)
        self.assertIn("trunc((ih-1920)*", macro_filter)
        self.assertNotIn("round(", macro_filter)
        self.assertIn("scale=2290:4072:", macro_filter)

        with tempfile.TemporaryDirectory() as tmp_split:
            tp_s = Path(tmp_split)
            sa = tp_s / "sa.mp4"
            sb = tp_s / "sb.mp4"
            sa.write_bytes(b"a")
            sb.write_bytes(b"b")
            split_plan = {
                "product": "テスト",
                "format": "T3",
                "speed": 1.0,
                "jet_cut": False,
                "burn_subtitles": False,
                "cta_arrow_from_sec": 2.0,
                "clip_trims": [
                    {"clip": 0, "start": 0.0, "end": 1.5, "layout": "split_v", "secondary_clip": 1, "secondary_start": 0.2},
                    {"clip": 0, "start": 1.5, "end": 3.0, "layout": "split_h", "secondary_clip": 1, "secondary_start": 0.4},
                ],
                "subtitles": [],
            }
            cmd_split, _ = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[sa, sb],
                plan=split_plan,
                work_dir=tp_s / "w_split",
                out_video=tp_s / "out_split.mp4",
                clip_infos=[
                    {"duration": 6.0, "has_audio": False, "is_hdr_hlg": False, "probed": True},
                    {"duration": 6.0, "has_audio": False, "is_hdr_hlg": False, "probed": True},
                ],
            )
            fc_split = cmd_split[cmd_split.index("-filter_complex") + 1]
            self.assertIn("vstack=inputs=2", fc_split)
            self.assertIn("drawbox=x=0:y=957:w=1080:h=6:color=white:t=fill", fc_split)
            self.assertIn("hstack=inputs=2", fc_split)
            self.assertIn("drawbox=x=537:y=0:w=6:h=1920:color=white:t=fill", fc_split)

        cases_db = json.loads((CONTENT_DIR / "data/cases_db.v1.json").read_text(encoding="utf-8"))
        for cid in ("calm7", "senseware_whitemusk"):
            case = next(c for c in cases_db["cases"] if c["case_id"] == cid)
            for ex in case["clean_format_exemplars"]:
                joined = "\n".join(ex["spoken_beats"])
                res = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--text", joined, "--case-id", cid],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, f"v11.0 audit failed for {cid}/{ex['format_id']}: {res.stdout}")

    def test_17_v120_amateur_ugc_zero_emoji_spam_and_visceral_ba(self) -> None:
        import importlib.util
        from PIL import Image

        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        # 1. SAMPLE_FINISHER_JSON, llms.txt JSON sample, and calm7_v11_saleswriting_plan.json:
        #    0 emojis across all subtitles, <=3 accented beats (majority plain white), cta_badge_text == "ここから買えるよ"
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        payload_match = re.search(r'<script id="osPayload" type="application/json">([\s\S]*?)</script>', html)
        self.assertIsNotNone(payload_match)
        sample_fin = json.loads(json.loads(payload_match.group(1))["sampleFinisherJson"])

        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        self.assertIn("マーケター構文4禁", llms)
        self.assertIn("絵文字ベタ貼り厳禁", llms)
        self.assertIn("弱いビフォー禁止", llms)
        json_block_match = re.search(r"```json\s*([\s\S]*?)```", llms)
        self.assertIsNotNone(json_block_match)
        llms_fin = json.loads(json_block_match.group(1))

        calm7_v11_path = REPO_ROOT / "workspace" / "work" / "calm7_v11_saleswriting_plan.json"
        calm7_v11_raw = calm7_v11_path.read_text(encoding="utf-8")
        calm7_v11 = json.loads(calm7_v11_raw)

        for label, plan_obj in (
            ("SAMPLE_FINISHER_JSON", sample_fin),
            ("llms.txt JSON sample", llms_fin),
            ("calm7_v11_saleswriting_plan.json", calm7_v11),
        ):
            self.assertEqual(
                plan_obj.get("cta_badge_text"),
                "ここから買えるよ",
                f"{label} must use zero-emoji cta_badge_text='ここから買えるよ'",
            )
            for sub in plan_obj.get("subtitles", []):
                em_hits = fin.EMOJI_CLUSTER_RE.findall(str(sub.get("text") or ""))
                self.assertEqual(em_hits, [], f"Emoji spam leaked into {label} subtitle: {sub}")

        calm7_subs = calm7_v11.get("subtitles", [])
        self.assertEqual(len(calm7_subs), 11)
        accented_beats = [s for s in calm7_subs if str(s.get("accent") or "").strip()]
        plain_beats = [s for s in calm7_subs if not str(s.get("accent") or "").strip()]
        self.assertLessEqual(len(accented_beats), 3, f"Expected <=3 accented beats in calm7_v11, got {len(accented_beats)}")
        self.assertGreater(len(plain_beats), len(accented_beats), "Majority of calm7_v11 beats must be plain white")

        # Verify calm7_v11 passes muse_studio.py audit
        calm7_full_txt = "\n".join(s["text"] for s in calm7_subs) + "\n" + calm7_v11.get("caption", "")
        res_c7 = subprocess.run(
            [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--text", calm7_full_txt, "--case-id", "calm7"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_c7.returncode, 0, f"calm7_v11 audit failed: {res_c7.stdout}")

        # 2. Zero banned copywriter phrases in cases_db.v1.json and calm7_v11_saleswriting_plan.json
        cases_raw = (CONTENT_DIR / "data/cases_db.v1.json").read_text(encoding="utf-8")
        banned_copywriter_phrases = ("買わないで", "白い練乳", "ノンシリコン", "11万本売れのこれ1本")
        for phrase in banned_copywriter_phrases:
            self.assertNotIn(phrase, cases_raw, f"Banned copywriter phrase '{phrase}' in cases_db.v1.json")
            self.assertNotIn(phrase, calm7_v11_raw, f"Banned copywriter phrase '{phrase}' in calm7_v11_saleswriting_plan.json")

        # 3. Derma:U v12.0 2-cut visceral Before (0-2.1s & 2.1-4.2s) -> 4.2s rgb_flash -> 😎 -> 9.4-11.4s upper plain white + 3-line legal_note
        dermau_path = REPO_ROOT / "workspace" / "work" / "dermau_v11_ba_drop_plan.json"
        dermau = json.loads(dermau_path.read_text(encoding="utf-8"))
        trims = dermau.get("clip_trims", [])
        self.assertGreaterEqual(len(trims), 5)
        self.assertAlmostEqual(trims[0]["end"] - trims[0]["start"], 2.1, places=2)
        self.assertAlmostEqual(trims[1]["end"] - trims[1]["start"], 2.1, places=2)
        self.assertEqual(trims[2].get("transition"), "rgb_flash")
        self.assertEqual(dermau.get("cta_badge_text"), "")

        d_subs = dermau.get("subtitles", [])
        self.assertEqual(len(d_subs), 3)
        self.assertEqual((d_subs[0]["start"], d_subs[0]["end"], d_subs[0]["text"]), (0.0, 4.2, "😢"))
        self.assertEqual((d_subs[1]["start"], d_subs[1]["end"], d_subs[1]["text"]), (4.2, 9.4, "😎"))
        self.assertEqual((d_subs[2]["start"], d_subs[2]["end"], d_subs[2]["position"]), (9.4, 11.4, "upper"))
        self.assertEqual(str(d_subs[2].get("accent") or ""), "")
        self.assertEqual(fin.EMOJI_CLUSTER_RE.findall(str(d_subs[2].get("text") or "")), [])

        legal_lines = [ln.strip() for ln in str(dermau.get("legal_note") or "").split("\n") if ln.strip()]
        self.assertEqual(len(legal_lines), 3, f"Expected 3-line legal_note in Derma:U plan, got {legal_lines}")
        self.assertIn("ブロー・ブラッシング併用時", legal_lines[0])

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            ln3_png = fin.render_legal_note_png(dermau["legal_note"], tp / "legal_3line.png")
            ln3_bb = Image.open(ln3_png).getchannel("A").getbbox()
            self.assertIsNotNone(ln3_bb)
            assert ln3_bb is not None
            self.assertLess(ln3_bb[3], 235, f"3-line legal_note rendered too low: {ln3_bb}")

            arr_v12 = fin.render_arrow_overlay_png(tp / "arrow_v12.png", badge_text="ここから買えるよ")
            arr_bb = Image.open(arr_v12).getchannel("A").getbbox()
            self.assertIsNotNone(arr_bb)
            assert arr_bb is not None
            self.assertGreaterEqual(arr_bb[0], 22)
            self.assertLess(arr_bb[2], 300)
            self.assertLess(arr_bb[3] + 18, 1440)

    def test_18_universal_product_quality_normalizer(self) -> None:
        import importlib.util

        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        gyoza_messy_plan = {
            "product": "黒豚冷凍餃子",
            "format": "T2",
            "cta_badge_text": "公式ここ‼️",
            "hook_tag": {"text": "冷凍庫革命🥟", "start": 0.0, "end": 2.0, "angle": -6},
            "subtitles": [
                {"start": 0.0, "end": 1.6, "text": "フライパンに皮が\n張り付いて破れた夜😭💦", "accent": "破れた夜😭", "angle": -5},
                {"start": 1.6, "end": 3.2, "text": "水も油もいらない\n黒豚冷凍餃子に変えた🥟", "accent": "黒豚冷凍餃子", "angle": -5},
                {"start": 3.2, "end": 4.8, "text": "フタして5分焼くだけで\nパリッと羽根が出る✨", "accent": "パリッと羽根", "angle": -5},
                {"start": 4.8, "end": 6.4, "text": "お皿にひっくり返したら\nつるんと剥がれるのが快感‼️", "accent": "つるんと剥がれる", "angle": -5},
                {"start": 6.4, "end": 8.0, "text": "噛んだ瞬間に肉汁が\nじゅわっと溢れる✨🥟", "accent": "肉汁が", "angle": -5},
                {"start": 8.0, "end": 9.6, "text": "正直冷凍庫の場所は\nちょっと取るけど💦", "accent": "冷凍庫の場所", "angle": -5},
                {"start": 9.6, "end": 11.2, "text": "夕飯作りたくない日の\n救世主になった", "accent": "救世主", "angle": -5},
                {"start": 11.2, "end": 13.0, "text": "左下の公式リンクから\nカートに追加してみて‼️", "accent": "カートに追加", "angle": -5},
            ],
        }

        ba_iron_plan = {
            "product": "カールアイロン",
            "format": "T4-B",
            "cta_badge_text": "",
            "subtitles": [
                {"start": 0.0, "end": 4.2, "text": "😢", "accent": "", "angle": -4},
                {"start": 4.2, "end": 9.4, "text": "😎", "accent": "", "angle": 3},
                {"start": 9.4, "end": 11.4, "text": "左下の公式ショップから見てみて😍", "accent": "公式ショップ", "angle": -2},
            ],
        }

        # 1. Python normalize_amateur_ugc_plan verification
        py_gyoza = fin.normalize_amateur_ugc_plan(gyoza_messy_plan)
        self.assertEqual(py_gyoza["cta_badge_text"], "ここから買えるよ")
        self.assertEqual(py_gyoza["hook_tag"]["angle"], 0.0)
        py_gyoza_subs = py_gyoza["subtitles"]
        self.assertEqual(len(py_gyoza_subs), 8)
        for sub in py_gyoza_subs:
            self.assertEqual(sub["angle"], 0.0)
            self.assertEqual(fin.EMOJI_CLUSTER_RE.findall(sub["text"]), [], f"Emoji remained in {sub}")
        self.assertEqual(py_gyoza_subs[-1]["accent"], "")
        py_accented_indices = [i for i, s in enumerate(py_gyoza_subs) if str(s.get("accent") or "").strip()]
        self.assertLessEqual(len(py_accented_indices), 3)
        self.assertEqual(len(py_accented_indices), 3)

        py_ba = fin.normalize_amateur_ugc_plan(ba_iron_plan)
        self.assertEqual(py_ba["cta_badge_text"], "")
        self.assertEqual(py_ba["subtitles"][0]["text"], "😢")
        self.assertEqual(py_ba["subtitles"][1]["text"], "😎")
        self.assertEqual(py_ba["subtitles"][2]["accent"], "")
        for sub in py_ba["subtitles"]:
            self.assertEqual(sub["angle"], 0.0)

        # Preserve raw decorations escape hatch
        raw_bypass = fin.normalize_amateur_ugc_plan({**gyoza_messy_plan, "preserve_raw_decorations": True})
        self.assertEqual(raw_bypass["cta_badge_text"], "公式ここ‼️")
        self.assertEqual(raw_bypass["subtitles"][0]["angle"], -5)

        # Skin-tone modifier (😭☝🏻) + empty inline tag ({{yellow: }}) parity
        skin_tone_plan = {
            "product": "テスト美容液",
            "format": "T3",
            "subtitles": [
                {"start": 0.0, "end": 1.6, "text": "これ知らずに損してた😭☝🏻{{yellow: }}", "accent": "損してた☝🏻"},
                {"start": 1.6, "end": 3.2, "text": "今すぐ変えて正解だった{{yellow: 😭☝🏻}}", "accent": ""},
            ],
        }
        py_skin = fin.normalize_amateur_ugc_plan(skin_tone_plan)
        for sub in py_skin["subtitles"]:
            self.assertNotIn("🏻", sub["text"])
            self.assertNotIn("🏻", str(sub.get("accent") or ""))
            self.assertNotIn("{{yellow:", sub["text"])
        self.assertEqual(py_skin["subtitles"][0]["text"], "これ知らずに損してた")
        self.assertEqual(py_skin["subtitles"][0]["accent"], "損してた")
        self.assertEqual(py_skin["subtitles"][1]["text"], "今すぐ変えて正解だった")

        # 2. Browser JS normalizeAmateurUgcPlan parity (extracted from dist/index.html & run via node -e)
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        script_js = re.search(r"<script>([\s\S]*?)</script>", html).group(1)
        norm_fn_match = re.search(
            r"(function normalizeAmateurUgcPlan\([\s\S]*?\n      \})",
            script_js,
        )
        self.assertIsNotNone(norm_fn_match, "Could not locate normalizeAmateurUgcPlan in dist/index.html")
        self.assertIn("const emptyTagRe = /\\{\\{(?:yellow|gold|pink|cyan):\\s*\\}\\}/g;", norm_fn_match.group(1))
        self.assertIn("function parseFinisherInput(", script_js)

        node_script = (
            norm_fn_match.group(1)
            + f"""
const assert = require('node:assert');
const emojiRe = /(?:\\p{{Extended_Pictographic}}(?:\\p{{Emoji_Modifier}}|\\uFE0F|\\u20E3)*(?:\\u200D\\p{{Extended_Pictographic}}(?:\\p{{Emoji_Modifier}}|\\uFE0F|\\u20E3)*)*|[#*0-9]\\uFE0F?\\u20E3|[\\u203C\\u2049\\u2139\\u26A0\\u2728\\u2757\\u2764]\\uFE0F?)/gu;

const gyozaIn = {json.dumps(gyoza_messy_plan, ensure_ascii=False)};
const gyozaOut = normalizeAmateurUgcPlan(gyozaIn);
assert.strictEqual(gyozaOut.cta_badge_text, 'ここから買えるよ');
assert.strictEqual(gyozaOut.hook_tag.angle, 0);
assert.strictEqual(gyozaOut.subtitles.length, 8);
for (const sub of gyozaOut.subtitles) {{
  assert.strictEqual(sub.angle, 0);
  assert.strictEqual(sub.text.match(emojiRe), null, 'Emoji leaked: ' + sub.text);
}}
assert.strictEqual(gyozaOut.subtitles[7].accent, '');
const jsAccentedIdx = gyozaOut.subtitles
  .map((s, i) => (String(s.accent || '').trim() ? i : -1))
  .filter((i) => i >= 0);
assert.strictEqual(jsAccentedIdx.length, 3);
assert.deepStrictEqual(jsAccentedIdx, {json.dumps(py_accented_indices)});

const baIn = {json.dumps(ba_iron_plan, ensure_ascii=False)};
const baOut = normalizeAmateurUgcPlan(baIn);
assert.strictEqual(baOut.cta_badge_text, '');
assert.strictEqual(baOut.subtitles[0].text, '😢');
assert.strictEqual(baOut.subtitles[1].text, '😎');
assert.strictEqual(baOut.subtitles[2].accent, '');
for (const sub of baOut.subtitles) {{
  assert.strictEqual(sub.angle, 0);
}}

const skinIn = {json.dumps(skin_tone_plan, ensure_ascii=False)};
const skinOut = normalizeAmateurUgcPlan(skinIn);
for (const sub of skinOut.subtitles) {{
  assert.strictEqual(sub.text.includes('🏻'), false, 'Skin-tone modifier leaked: ' + sub.text);
  assert.strictEqual(String(sub.accent || '').includes('🏻'), false, 'Skin-tone modifier leaked in accent: ' + sub.accent);
  assert.strictEqual(sub.text.includes('{{{{yellow:'), false, 'Empty tag leaked: ' + sub.text);
}}
assert.strictEqual(skinOut.subtitles[0].text, 'これ知らずに損してた');
assert.strictEqual(skinOut.subtitles[0].accent, '損してた');
assert.strictEqual(skinOut.subtitles[1].text, '今すぐ変えて正解だった');

const bypassOut = normalizeAmateurUgcPlan(Object.assign({{}}, gyozaIn, {{ preserve_raw_decorations: true }}));
assert.strictEqual(bypassOut.cta_badge_text, '公式ここ‼️');
assert.strictEqual(bypassOut.subtitles[0].angle, -5);
"""
        )
        proc = subprocess.run(["node", "-e", node_script], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

        # 3. Universal 5-category routing in dist/llms.txt (<=35.0 KiB) & SCRIPT_HANDBOOK.md
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")) / 1024.0, 35.0)
        handbook = (DIST_DIR / "muse/SCRIPT_HANDBOOK.md").read_text(encoding="utf-8")
        for marker in ("全商材ジャンル別オート設計", "美容・コスメ", "ヘアケア", "ガジェット・日用品", "食品・キッチン", "アパレル・バッグ・ペット"):
            self.assertIn(marker, llms, f"Missing 5-category routing marker in dist/llms.txt: {marker}")
            self.assertIn(marker, handbook, f"Missing 5-category routing marker in SCRIPT_HANDBOOK.md: {marker}")

        # 4. muse_studio.py audit --ugc-strict catches stiff written copywriter/AI prose & emoji spam (while allowing strong spoken consumer hooks)
        res_cliche = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--ugc-strict",
                "--offer-verified",
                "--text",
                "白い練乳みたいでノンシリコン無臭、11万本売れのこれ1本、最適なアプローチです😭💦✨",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res_cliche.returncode, 0)
        cliche_data = json.loads(res_cliche.stdout)
        joined_v = "\n".join(cliche_data["violations"])
        for tok in ("白い練乳", "ノンシリコン無臭", "11万本売れのこれ1本", "最適なアプローチ", "絵文字連打"):
            self.assertIn(tok, joined_v, f"Expected --ugc-strict to flag '{tok}': {joined_v}")

        res_spoken_ok = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--ugc-strict",
                "--text",
                "単品で買うのちょっと待って！これ知らないと普通に損する。正直もっと早く買っとけばよかった。買わないで後悔するより先にチェック。",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_spoken_ok.returncode, 0, f"Spoken consumer hooks must pass --ugc-strict: {res_spoken_ok.stdout}")

        # 5. Calm-7 v12.1 real footage starts at Beat 2 (<= 2.5s) and passes --ugc-strict
        calm7_plan = json.loads((REPO_ROOT / "workspace/work/calm7_v11_saleswriting_plan.json").read_text(encoding="utf-8"))
        self.assertEqual(calm7_plan["clip_trims"][0]["clip"], 5)
        self.assertEqual(calm7_plan["clip_trims"][1]["clip"], 2)
        self.assertLessEqual(calm7_plan["subtitles"][1]["start"], 2.5)
        calm7_spoken = "\n".join(s["text"] for s in calm7_plan["subtitles"])
        res_clean = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "audit",
                "--ugc-strict",
                "--case-id",
                "calm7",
                "--text",
                calm7_spoken,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout)

    def test_19_product_dependent_ba_vs_format_switcher(self) -> None:
        import importlib.util

        # 1. OSS default drive_assets_live.v1.json has 0 pre-registered products, while custom user cases preserve before_after_eligible
        drive = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(drive.get("mode"), "oss_per_user")
        self.assertEqual(drive.get("usable_products"), [])

        cat_spec = importlib.util.spec_from_file_location("build_selector_catalog", CONTENT_DIR / "scripts" / "build_selector_catalog.py")
        assert cat_spec is not None and cat_spec.loader is not None
        cat_mod = importlib.util.module_from_spec(cat_spec)
        cat_spec.loader.exec_module(cat_mod)
        synth_cases = cat_mod.build_cases(
            {
                "usable_products": [
                    {
                        "product_key": "user_serum",
                        "display_name": "マイ美容液",
                        "short_label": "マイ美容液",
                        "category": "スキンケア・美容液",
                        "before_after_eligible": False,
                        "folder_url": "",
                        "primary_anchor_asset": {},
                        "color_note": "",
                        "ng_summary": "薬機法断定禁止",
                        "image_count": 1,
                        "first_party_video_count": 0,
                        "total_usable_count": 1,
                        "images": [],
                        "videos": [],
                    },
                    {
                        "product_key": "user_hair",
                        "display_name": "マイヘアケア",
                        "short_label": "マイヘアケア",
                        "category": "ヘアケア",
                        "before_after_eligible": True,
                        "folder_url": "",
                        "primary_anchor_asset": {},
                        "color_note": "",
                        "ng_summary": "効能断定禁止",
                        "image_count": 1,
                        "first_party_video_count": 0,
                        "total_usable_count": 1,
                        "images": [],
                        "videos": [],
                    },
                ],
                "reference_only_folders": [],
            },
            {"cases": []},
            None,
        )
        by_key = {c["product_key"]: c for c in synth_cases}
        self.assertIs(by_key["user_serum"]["before_after_eligible"], False)
        self.assertIs(by_key["user_hair"]["before_after_eligible"], True)
        self.assertNotIn("絶対に火傷しない", by_key["user_serum"]["ng_rules"]["banned_terms"])

        # 2. dist/index.html contains #selVideoStyle with all 4 options & zero leaked jargon before #adminDisclosure
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        beginner_html = html.split('id="adminDisclosure"', 1)[0]
        self.assertIn('for="selVideoStyle"', beginner_html)
        self.assertIn('id="selVideoStyle"', beginner_html)
        for opt_val in ("auto_mix", "spoken_ugc", "before_after_drop", "silent_macro"):
            self.assertIn(f'value="{opt_val}"', beginner_html, f"Missing selVideoStyle option: {opt_val}")

        beginner_jargon = (
            "MOL", "MOA", "EX-005", "EX-007", "EX-011", "PAYOFF", "CHOOSE",
            "Foley", "POV", "Monid", "JSON", "CTA", "CTR", "オーガニック", "AI肌変化BA", "商材",
        )
        for jargon in beginner_jargon:
            self.assertNotIn(jargon, beginner_html, f"Jargon leaked into beginner HTML: {jargon}")
        self.assertIsNone(re.search(r"\bBA\b|肌変化BA", beginner_html), "Abbreviation 'BA' leaked into beginner HTML")

        # Verify safety auto-switch banner & recommended style lines exist in inline script
        self.assertIn("使用前後の比較」が使えないため", html)
        self.assertIn("おすすめの使い分け：話し言葉の本音レビュー ／ 台本なし・使用前後の比較（両方作れます）", html)
        self.assertIn("おすすめの使い分け：話し言葉の本音レビュー ／ 台本なし・手元の実演", html)

        # 3. dist/llms.txt <= 35.00 KiB (35,840 bytes) and locks the T1〜T3 + T4-B mixed vs T4-A fallback rule
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        llms_bytes = len(llms.encode("utf-8"))
        self.assertLessEqual(llms_bytes, 35840, f"dist/llms.txt exceeded 35,840 bytes: {llms_bytes}")
        for marker in ("商品適性別の型使い分け則", "前後比較が使える商品", "T1〜T3", "T4-B", "前後比較が不適・禁止の商品", "T4-A"):
            self.assertIn(marker, llms, f"Missing product-dependent switcher rule in dist/llms.txt: {marker}")

        handbook = (DIST_DIR / "muse/SCRIPT_HANDBOOK.md").read_text(encoding="utf-8")
        self.assertIn("商品適性別の型使い分け則", handbook)
        self.assertIn("T4-B", handbook)
        self.assertIn("T4-A", handbook)

        vessels = json.loads((DIST_DIR / "data/vessels_and_prompts.v1.json").read_text(encoding="utf-8"))
        ab_contract = vessels["fukushima_script_engine"]["stage_4_adversarial_n1_selection"]["ab_variable_contract"]
        self.assertIn("T1〜T3", ab_contract)
        self.assertIn("T4-B", ab_contract)
        self.assertIn("T4-A", ab_contract)

    def test_20_v130_self_correcting_production_flow_and_preflight_gate(self) -> None:
        # 1. Empirical win/loss benchmark DB, PRODUCTION_FLOW.md, repo AGENTS.md exist and llms.txt <= 35.00 KiB
        bm_path = DIST_DIR / "data/win_loss_benchmarks.v1.json"
        flow_path = DIST_DIR / "muse/PRODUCTION_FLOW.md"
        agents_path = REPO_ROOT / "AGENTS.md"
        for req in (bm_path, flow_path, agents_path):
            self.assertTrue(req.exists(), f"Missing v13.0 file: {req}")
            self.assertGreater(req.stat().st_size, 300, f"Too small v13.0 file: {req}")

        bm = json.loads(bm_path.read_text(encoding="utf-8"))
        self.assertEqual(len(bm.get("four_winning_engines") or []), 4)
        self.assertEqual(len(bm.get("dead_flop_traps") or []), 4)
        for eng_id in (
            "E1_OFFER_SHOCK",
            "E2_RIVAL_RANKING_1ST",
            "E3_HUMAN_STORY_GAP",
            "E4_VISCERAL_PHYSICAL_DROP",
        ):
            self.assertIn(eng_id, {e["id"] for e in bm["four_winning_engines"]})
        for flop_id in (
            "FLOP_01_MINUS_ZERO_PASSIVE",
            "FLOP_02_PARTS_ONLY_MONOTONY_OVER_16S",
            "FLOP_03_PHOTO_POEM_ON_VIDEO",
            "FLOP_04_GENERIC_LECTURE_OPENING",
        ):
            self.assertIn(flop_id, {t["id"] for t in bm["dead_flop_traps"]})

        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        llms_bytes = len(llms.encode("utf-8"))
        self.assertLessEqual(llms_bytes, 35840, f"dist/llms.txt exceeded 35.00 KiB: {llms_bytes}")
        for marker in ("即死3トラップ", "4大勝ちエンジン", "win_loss_benchmarks.v1.json", "PRODUCTION_FLOW.md"):
            self.assertIn(marker, llms, f"Missing v13.0 marker in dist/llms.txt: {marker}")

        # 2. muse_studio.py benchmark --query "センスウェア" --json returns >=100k video winners, separated photo carousels, and <=300 dead flops
        bm_res = subprocess.run(
            [sys.executable, str(MUSE_STUDIO_CLI), "benchmark", "--query", "センスウェア", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        bm_out = json.loads(bm_res.stdout)
        winners = bm_out.get("top_winners") or []
        photos = bm_out.get("photo_carousels_excluded") or []
        flops = bm_out.get("dead_flops") or []
        self.assertTrue(
            any(w.get("media_type") == "video" and int(w.get("views") or 0) >= 100000 for w in winners),
            f"Expected >=100k video winner for センスウェア: {winners}",
        )
        self.assertTrue(
            any(w.get("handle") == "kai_mensbeauty" and w.get("media_type") == "video" for w in winners),
            f"Expected @kai_mensbeauty video winner: {winners}",
        )
        self.assertTrue(
            any(p.get("media_type") == "photo" for p in photos),
            f"Expected separated /photo/ carousel warning: {photos}",
        )
        self.assertTrue(
            any(int(f.get("views") or 0) <= 300 and f.get("handle") == "shiba_sele" for f in flops),
            f"Expected <=300 dead flop (@shiba_sele): {flops}",
        )

        # 3. muse_studio.py preflight PASSES on calm7 v14 traced, dermau v11, and senseware v14 traced 15s
        passing_cases = [
            (
                REPO_ROOT / "workspace/work/calm7_v14_traced_plan.json",
                REPO_ROOT / "workspace/output/09_calm7_v14_traced_20s.mp4",
                "calm7",
            ),
            (
                REPO_ROOT / "workspace/work/dermau_v11_ba_drop_plan.json",
                REPO_ROOT / "workspace/output/05_dermau_ba_drop_v11.mp4",
                "",
            ),
            (
                REPO_ROOT / "workspace/work/senseware_v15_crossreviewed_plan.json",
                REPO_ROOT / "workspace/output/10_senseware_v15_crossreviewed.mp4",
                "senseware_whitemusk",
            ),
        ]
        for plan_p, video_p, cid in passing_cases:
            self.assertTrue(plan_p.exists(), f"Missing plan: {plan_p}")
            cmd = [sys.executable, str(MUSE_STUDIO_CLI), "preflight", "--plan", str(plan_p), "--json"]
            if video_p.exists():
                cmd.extend(["--video", str(video_p)])
            if cid:
                cmd.extend(["--case-id", cid])
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"Expected preflight PASS for {plan_p.name}: {res.stdout}\n{res.stderr}")
            data = json.loads(res.stdout)
            self.assertEqual(data["status"], "PASS")
            self.assertEqual(data["failures"], [])

        # 4. muse_studio.py preflight FAILS automatically on weak senseware_v12_ugc_plan.json
        neg_plan = REPO_ROOT / "workspace/work/senseware_v12_ugc_plan.json"
        self.assertTrue(neg_plan.exists(), "Negative regression fixture senseware_v12_ugc_plan.json must be preserved")
        neg_cmd = [
            sys.executable,
            str(MUSE_STUDIO_CLI),
            "preflight",
            "--plan",
            str(neg_plan),
            "--case-id",
            "senseware_whitemusk",
            "--json",
        ]
        neg_video = REPO_ROOT / "workspace/output/06_senseware_ugc_v12.mp4"
        if neg_video.exists():
            neg_cmd.extend(["--video", str(neg_video)])
        neg_res = subprocess.run(neg_cmd, capture_output=True, text=True, check=False)
        self.assertNotEqual(neg_res.returncode, 0, "Preflight MUST reject senseware_v12_ugc_plan.json automatically!")
        neg_data = json.loads(neg_res.stdout)
        self.assertEqual(neg_data["status"], "REJECTED")
        joined_fail = "\n".join(neg_data.get("failures") or [])
        self.assertIn("FLOP_01_MINUS_ZERO_PASSIVE", joined_fail)
        self.assertIn("FLOP_02_MONOTONOUS_CLOSEUP_OVER_16S", joined_fail)

        # 5. Zero /photo/ carousel posts in winning_hooks_live.v1.json & dist/llms.txt Section 5 (FLOP_03 consistency)
        live_raw = (DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8")
        self.assertNotIn("/photo/", live_raw, "/photo/ static carousel leaked into winning_hooks_live.v1.json")
        live_json = json.loads(live_raw)
        self.assertGreaterEqual(len(live_json.get("entries") or []), 25)
        self.assertGreaterEqual(len(live_json.get("same_account_ab_pairs") or []), 3)
        for entry in live_json.get("entries") or []:
            self.assertGreater(float(entry.get("duration_sec") or 0), 0, f"Zero-duration entry: {entry.get('id')}")
        llms_sec5 = llms.split("## 5. マイ素材ドライブ自動連携", 1)[1]
        self.assertNotIn("/photo/", llms_sec5, "/photo/ static carousel leaked into dist/llms.txt Section 5")
        self.assertNotIn("香水って、隣でふわっと香るくらいがちょうどいい", llms_sec5)

        # 6. Zero trailing unclosed quotes in win_loss_benchmarks.v1.json ai_watched_observation
        def _assert_no_unclosed_obs(obj: object) -> None:
            if isinstance(obj, dict):
                obs = obj.get("ai_watched_observation")
                if isinstance(obs, str):
                    for op, cl in (("「", "」"), ("『", "』"), ("（", "）")):
                        self.assertLessEqual(
                            obs.rfind(op),
                            obs.rfind(cl),
                            f"Unclosed quote {op} in ai_watched_observation ({obj.get('id')}): {obs}",
                        )
                for val in obj.values():
                    _assert_no_unclosed_obs(val)
            elif isinstance(obj, list):
                for item in obj:
                    _assert_no_unclosed_obs(item)

        _assert_no_unclosed_obs(bm)

        # 7. Gate 1 hardening: preflight STILL blocks '今日まで', '第1位', and case banned 'お得' even when offer_verified=True
        sw_plan_path = REPO_ROOT / "workspace/work/senseware_v13_offer_plan.json"
        sw_plan_obj = json.loads(sw_plan_path.read_text(encoding="utf-8"))
        self.assertFalse(sw_plan_obj.get("offer_verified"), "senseware_v13_offer_plan.json must have offer_verified=False")
        self.assertTrue(sw_plan_obj.get("pre_publish_check"), "senseware_v13_offer_plan.json must include pre_publish_check")

        with tempfile.TemporaryDirectory() as tmp:
            for label, bad_line, expected_tok in (
                ("deadline", "今日まで期間限定で2個ついてくる", "今日まで"),
                ("ranking", "ランキング1位の練り香水が今だけ", "ランキング1位"),
                ("case_banned_otoku", "1個の値段でお得にもう1個ついてくる", "お得"),
            ):
                bad_plan = json.loads(json.dumps(sw_plan_obj, ensure_ascii=False))
                bad_plan["offer_verified"] = True
                bad_plan["subtitles"][1]["text"] = bad_line
                bad_p = Path(tmp) / f"bad_{label}.json"
                bad_p.write_text(json.dumps(bad_plan, ensure_ascii=False), encoding="utf-8")
                bad_res = subprocess.run(
                    [
                        sys.executable,
                        str(MUSE_STUDIO_CLI),
                        "preflight",
                        "--plan",
                        str(bad_p),
                        "--case-id",
                        "senseware_whitemusk",
                        "--offer-verified",
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(
                    bad_res.returncode,
                    0,
                    f"Preflight MUST reject {label} ('{expected_tok}') even with offer_verified=True: {bad_res.stdout}",
                )
                bad_out = json.loads(bad_res.stdout)
                self.assertFalse(bad_out["gates"]["gate_1_compliance"]["passed"])
                self.assertIn(expected_tok, "\n".join(bad_out["gates"]["gate_1_compliance"]["errors"]))

    def test_21_v140_timeline_trace_unneutered_hooks_and_muse_3_rules(self) -> None:
        # 1. Un-neutered spoken consumer hooks PASS audit --ugc-strict; stiff AI/copywriter jargon FAILS
        for hook in (
            "正直もっと早く買っとけばよかった",
            "これ知らないと普通に損する",
            "単品で買うのちょっと待って",
            "バズり散らかしてるこれ気になってた人",
        ):
            res_ok = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--ugc-strict", "--text", hook],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_ok.returncode, 0, f"Consumer hook must pass --ugc-strict: {hook} -> {res_ok.stdout}")

        for stiff in (
            "白い練乳みたいなテクスチャ",
            "ノンシリコン無臭で使いやすい",
            "これが最適なアプローチです",
            "お悩みの方も多いのではないでしょうか",
        ):
            res_ng = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--ugc-strict", "--text", stiff],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res_ng.returncode, 0, f"Stiff prose must fail --ugc-strict: {stiff}")

        # 2. win_loss_benchmarks.v1.json & muse_studio.py benchmark --json expose TRACE_BP_01..04 with real TikTok URLs
        bm = json.loads((DIST_DIR / "data/win_loss_benchmarks.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(bm.get("version"), "14.0.0")
        bps = bm.get("timeline_trace_blueprints") or []
        expected_bp_ids = {
            "TRACE_BP_01_FAST_OFFER_15S",
            "TRACE_BP_02_SWITCH_REGRET_20S",
            "TRACE_BP_03_TWO_PERSON_BANTER_22S",
            "TRACE_BP_04_BEAT_DROP_BA_12S",
        }
        self.assertEqual({b["id"] for b in bps}, expected_bp_ids)
        for bp in bps:
            refs = bp.get("watched_references") or []
            self.assertGreaterEqual(len(refs), 1, f"Missing watched_references in {bp['id']}")
            for r in refs:
                self.assertTrue(
                    str(r.get("url") or "").startswith("https://www.tiktok.com/@"),
                    f"Expected real TikTok URL in {bp['id']}: {r}",
                )

        bm_cli = subprocess.run(
            [sys.executable, str(MUSE_STUDIO_CLI), "benchmark", "--query", "センスウェア", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        bm_cli_data = json.loads(bm_cli.stdout)
        self.assertEqual({b["id"] for b in (bm_cli_data.get("timeline_trace_blueprints") or [])}, expected_bp_ids)

        # 3. preflight REJECTS BOTH senseware_v12_ugc_plan.json AND senseware_v13_offer_plan.json,
        #    while PASSING 08_senseware_v14_traced_15s.mp4 and 09_calm7_v14_traced_20s.mp4
        for old_plan_name, expect_tokens in (
            ("senseware_v12_ugc_plan.json", ("FLOP_01_MINUS_ZERO_PASSIVE", "FLOP_02_MONOTONOUS_CLOSEUP_OVER_16S")),
            ("senseware_v13_offer_plan.json", ("FLOP_04_HANDLESS_STATIC_OPENING", "Gate4:冒頭5秒カット密度不足", "Gate4:平均カット尺超過")),
        ):
            old_p = REPO_ROOT / "workspace/work" / old_plan_name
            self.assertTrue(old_p.exists(), f"Preserved regression fixture missing: {old_p}")
            res_old = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "preflight",
                    "--plan",
                    str(old_p),
                    "--case-id",
                    "senseware_whitemusk",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res_old.returncode, 0, f"Preflight MUST reject {old_plan_name}: {res_old.stdout}")
            old_out = json.loads(res_old.stdout)
            self.assertEqual(old_out["status"], "REJECTED")
            joined_errs = "\n".join(old_out.get("failures") or [])
            for tok in expect_tokens:
                self.assertIn(tok, joined_errs, f"Expected '{tok}' in {old_plan_name} failures: {joined_errs}")

        for plan_rel, video_rel, cid in (
            ("workspace/work/senseware_v15_crossreviewed_plan.json", "workspace/output/10_senseware_v15_crossreviewed.mp4", "senseware_whitemusk"),
            ("workspace/work/calm7_v14_traced_plan.json", "workspace/output/09_calm7_v14_traced_20s.mp4", "calm7"),
        ):
            pp = REPO_ROOT / plan_rel
            vp = REPO_ROOT / video_rel
            self.assertTrue(pp.exists(), f"Missing v14 plan: {pp}")
            self.assertTrue(vp.exists(), f"Missing v14 rendered MP4: {vp}")
            res_v14 = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "preflight",
                    "--plan",
                    str(pp),
                    "--video",
                    str(vp),
                    "--case-id",
                    cid,
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_v14.returncode, 0, f"Expected v14 preflight PASS for {pp.name}: {res_v14.stdout}")
            v14_out = json.loads(res_v14.stdout)
            self.assertEqual(v14_out["status"], "PASS")
            g4 = v14_out["gates"]["gate_4_shot_pacing"]
            self.assertLessEqual(float(g4["avg_shot_sec"]), 1.85)
            self.assertLessEqual(float(g4["rendered_avg_shot_sec"]), 1.85)
            self.assertGreaterEqual(int(g4["opening_5s_cuts"]), 3)

        # 4. muse2_prompt_brain.v1.json v14.0 contains all 3 @lucky_note_lab realism rules + 2 EC boundaries
        brain_path = DIST_DIR / "data/muse2_prompt_brain.v1.json"
        brain = json.loads(brain_path.read_text(encoding="utf-8"))
        self.assertEqual(brain.get("version"), "14.0.0")
        brain_raw = brain_path.read_text(encoding="utf-8")
        for marker in (
            "NEVER let characters vocalize onomatopoeia",
            "擬音語",
            "先回り",
            "物理的理由",
            "冒頭4秒無為な間",
            "最終動作からの髪型・袖口",
            "容器開閉構造",
        ):
            self.assertIn(marker, brain_raw, f"Missing @lucky_note_lab Muse 2 rule marker: {marker}")

        # 5. dist/llms.txt <= 35,840 bytes with zero unclosed quotes/truncation in Section 5
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")), 35840, "dist/llms.txt exceeded 35,840 bytes")
        sec5 = llms.split("## 5. マイ素材ドライブ自動連携", 1)[1]
        for line in sec5.splitlines():
            for op, cl in (("「", "」"), ("『", "』"), ("（", "）")):
                self.assertLessEqual(
                    line.rfind(op),
                    line.rfind(cl),
                    f"Unclosed quote {op} in dist/llms.txt Section 5: {line}",
                )

    def test_22_v150_carbon_fable_astra_cross_review_harness(self) -> None:
        # 1. muse_studio.py cross-review --mode packet --case-id calm7 --json exposes full 4-model roster & Round1/2/3 protocol
        pkt_res = subprocess.run(
            [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "packet", "--case-id", "calm7", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        pkt = json.loads(pkt_res.stdout)
        roster = pkt.get("roster") or {}
        self.assertEqual(roster.get("orchestrator", {}).get("model"), "gemini-4-carbon")
        self.assertEqual(roster.get("orchestrator", {}).get("providerInstanceId"), "antigravity")
        self.assertEqual(roster.get("fable", {}).get("model"), "claude-fable-5-2")
        self.assertEqual(roster.get("fable", {}).get("providerInstanceId"), "claudeAgent")
        self.assertEqual(roster.get("astra", {}).get("model"), "gpt-6.3-astra")
        self.assertEqual(roster.get("astra", {}).get("providerInstanceId"), "codex")
        self.assertEqual(roster.get("neon", {}).get("model"), "gemini-4-neon")
        self.assertEqual(roster.get("neon", {}).get("providerInstanceId"), "antigravity")

        self.assertTrue(pkt.get("confirmed_facts"))
        self.assertTrue(pkt.get("ng_boundaries"))
        self.assertEqual((pkt.get("usable_drive_assets") or {}).get("product_key"), "calm7")
        self.assertGreaterEqual(len((pkt.get("empirical_benchmarks") or {}).get("timeline_trace_blueprints") or []), 4)

        for key in (
            "round1_fable_brief",
            "round1_astra_brief",
            "round2_fable_reviews_astra_template",
            "round2_astra_reviews_fable_template",
        ):
            self.assertGreater(len(str(pkt.get(key) or "")), 50, f"Missing or empty packet prompt: {key}")

        graft = pkt.get("carbon_graft_rules") or {}
        self.assertEqual(graft.get("policy"), "no_compromise_graft")
        self.assertIn("折衷禁止", str(graft.get("japanese_rule") or ""))

        # 2. cross-review --mode verify & preflight --require-cross-review reject missing/same-vendor/incomplete receipts and pass valid ones
        base_plan = json.loads((REPO_ROOT / "workspace/work/calm7_v14_traced_plan.json").read_text(encoding="utf-8"))
        valid_receipt = {
            "orchestrator": "gemini-4-carbon",
            "fable_model": "claude-fable-5-2",
            "astra_model": "gpt-6.3-astra",
            "fable_thread_or_id": "thread:delegated-task:test-fable-r1-0001",
            "astra_thread_or_id": "thread:delegated-task:test-astra-r1-0002",
            "fable_draft_sha256": "a" * 64,
            "astra_draft_sha256": "b" * 64,
            "round1_fable_summary": "消費者本音の怪しみ告白から重ね塗り卒業を強口語フックで設計",
            "round1_astra_summary": "TRACE_BP_02準拠13カット・平均1.58s・13.4moras/s・Tier1準拠を検証",
            "fable_reviews_astra": [
                {
                    "id": "F-A-01",
                    "beat": 1,
                    "class": "TASTE",
                    "quoted_text": "見て、こんなに糸を引いてる",
                    "observed": "冒頭2ビートが説明寄りだったため消費者本音の後悔フックへ温度を引き上げる必要がある。",
                    "replacement": "正直もっと早く\n買っとけばよかった",
                }
            ],
            "astra_reviews_fable": [
                {
                    "id": "A-F-01",
                    "beat": 8,
                    "class": "HARD",
                    "quoted_text": "PDRNもナイアシンアミドもシカも入ってるし",
                    "observed": "Beat8〜9で発話モーラが16.2moras/sへ超過リスクがあったため助詞と冗長語を削り13.4moras/sへ収める。",
                    "replacement": "PDRNもシカも\n入ってるし",
                }
            ],
            "base_selected": "fable",
            "layer_bases": {"text": "fable", "visual": "astra", "tempo": "astra"},
            "grafts": [
                {
                    "from": "astra",
                    "target_beat": 8,
                    "finding_id": "A-F-01",
                    "before": "過密モーラ16.2moras/s",
                    "after": "圧縮13.4moras/s＆実写クリップ1:1同期",
                    "reason": "Fableの強口語フックを無傷で残しつつ二重倍速リスクを解消",
                }
            ],
            "preserved_spikes": [
                {
                    "author": "fable",
                    "beat": 1,
                    "text": "正直もっと早く買っとけばよかった",
                }
            ],
        }

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)

            # (a) Missing cross_review -> REJECTED by both verify and preflight --require-cross-review
            p_missing = tp / "missing_cr.json"
            p_missing.write_text(json.dumps(base_plan, ensure_ascii=False), encoding="utf-8")
            for subcmd in (
                ["cross-review", "--mode", "verify", "--plan", str(p_missing), "--case-id", "calm7", "--json"],
                ["preflight", "--plan", str(p_missing), "--case-id", "calm7", "--require-cross-review", "--json"],
            ):
                r = subprocess.run([sys.executable, str(MUSE_STUDIO_CLI), *subcmd], capture_output=True, text=True, check=False)
                self.assertNotEqual(r.returncode, 0, f"Expected REJECTED when cross_review missing: {r.stdout}")
                out = json.loads(r.stdout)
                self.assertFalse(out["gates"]["gate_6_cross_review"]["passed"])

            # (b) Same-vendor self-review (both Claude / missing Astra) -> REJECTED
            same_vendor_plan = json.loads(json.dumps(base_plan, ensure_ascii=False))
            same_vendor_plan["cross_review"] = {**valid_receipt, "astra_model": "claude-opus-5-5"}
            p_same = tp / "same_vendor.json"
            p_same.write_text(json.dumps(same_vendor_plan, ensure_ascii=False), encoding="utf-8")
            r_same = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "verify", "--plan", str(p_same), "--case-id", "calm7", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(r_same.returncode, 0, f"Expected REJECTED on same-vendor self-review: {r_same.stdout}")
            self.assertFalse(json.loads(r_same.stdout)["gates"]["gate_6_cross_review"]["passed"])

            # (c) Empty mutual reviews / empty grafts -> REJECTED
            for bad_field, bad_val in (
                ("fable_reviews_astra", []),
                ("astra_reviews_fable", "短い"),
                ("grafts", []),
            ):
                bad_cr_plan = json.loads(json.dumps(base_plan, ensure_ascii=False))
                bad_cr_plan["cross_review"] = {**valid_receipt, bad_field: bad_val}
                p_bad = tp / f"bad_{bad_field}.json"
                p_bad.write_text(json.dumps(bad_cr_plan, ensure_ascii=False), encoding="utf-8")
                r_bad = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "verify", "--plan", str(p_bad), "--case-id", "calm7", "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(r_bad.returncode, 0, f"Expected REJECTED for empty {bad_field}: {r_bad.stdout}")
                self.assertFalse(json.loads(r_bad.stdout)["gates"]["gate_6_cross_review"]["passed"])

            # (d) Valid cross-reviewed plan -> PASSES all 6 gates + exposes moras_per_sec <= 15.5
            ok_plan = json.loads(json.dumps(base_plan, ensure_ascii=False))
            ok_plan["cross_review"] = valid_receipt
            p_ok = tp / "valid_cr.json"
            p_ok.write_text(json.dumps(ok_plan, ensure_ascii=False), encoding="utf-8")
            r_ok = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "verify", "--plan", str(p_ok), "--case-id", "calm7", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_ok.returncode, 0, f"Expected valid cross-reviewed plan PASS: {r_ok.stdout}")
            ok_out = json.loads(r_ok.stdout)
            self.assertEqual(ok_out["status"], "PASS")
            self.assertEqual(ok_out["publish_readiness"], "CROSS_REVIEW_VERIFIED_NO_VIDEO")
            self.assertTrue(ok_out["gates"]["gate_6_cross_review"]["passed"])
            g4 = ok_out["gates"]["gate_4_shot_pacing"]
            self.assertGreater(int(g4.get("estimated_total_moras") or 0), 100)
            self.assertLessEqual(float(g4.get("moras_per_sec") or 99.0), 15.5)

            # (e) Over-dense mora rate (>15.5 moras/s double-speed chipmunk risk) -> REJECTED by Gate 4
            fast_plan = json.loads(json.dumps(ok_plan, ensure_ascii=False))
            for sub in fast_plan["subtitles"]:
                sub["tts_text"] = str(sub.get("tts_text") or sub["text"]) * 2
            p_fast = tp / "fast_mora.json"
            p_fast.write_text(json.dumps(fast_plan, ensure_ascii=False), encoding="utf-8")
            r_fast = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "preflight", "--plan", str(p_fast), "--case-id", "calm7", "--require-cross-review", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(r_fast.returncode, 0, f"Expected Gate 4 rejection for >15.5 moras/s: {r_fast.stdout}")
            fast_out = json.loads(r_fast.stdout)
            self.assertFalse(fast_out["gates"]["gate_4_shot_pacing"]["passed"])
            self.assertIn("発話モーラ過密", "\n".join(fast_out["gates"]["gate_4_shot_pacing"]["errors"]))

    def test_23_v150_anti_rubber_stamp_anti_sanding_and_rendered_v15_videos(self) -> None:
        sw_plan_path = REPO_ROOT / "workspace/work/senseware_v15_crossreviewed_plan.json"
        sw_video_path = REPO_ROOT / "workspace/output/10_senseware_v15_crossreviewed.mp4"
        c7_plan_path = REPO_ROOT / "workspace/work/calm7_v15_crossreviewed_plan.json"
        c7_video_path = REPO_ROOT / "workspace/output/11_calm7_v15_crossreviewed.mp4"
        for p in (sw_plan_path, sw_video_path, c7_plan_path, c7_video_path):
            self.assertTrue(p.exists(), f"Missing v15 deliverable: {p}")
        self.assertTrue(Path(f"{sw_video_path}.render_receipt.json").exists())
        self.assertTrue(Path(f"{c7_video_path}.render_receipt.json").exists())

        sw_plan = json.loads(sw_plan_path.read_text(encoding="utf-8"))
        c7_plan = json.loads(c7_plan_path.read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)

            # 1. Rubber-stamp spoof receipt (same ID + ["OK"] + base_selected="hybrid_graft") MUST FAIL Gate 6 with multiple errors
            spoof_plan = json.loads(json.dumps(c7_plan, ensure_ascii=False))
            spoof_plan["cross_review"] = {
                "orchestrator": "gemini-4-carbon",
                "fable_model": "claude-fable-5-2",
                "astra_model": "gpt-6.3-astra",
                "fable_thread_or_id": "same",
                "astra_thread_or_id": "same",
                "fable_reviews_astra": ["OK"],
                "astra_reviews_fable": ["OK"],
                "base_selected": "hybrid_graft",
                "grafted_improvements": ["OK"],
            }
            p_spoof = tp / "spoof_cr.json"
            p_spoof.write_text(json.dumps(spoof_plan, ensure_ascii=False), encoding="utf-8")
            r_spoof = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "verify", "--plan", str(p_spoof), "--case-id", "calm7", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(r_spoof.returncode, 0, f"Rubber-stamp spoof MUST FAIL Gate 6: {r_spoof.stdout}")
            spoof_out = json.loads(r_spoof.stdout)
            g6_errs = spoof_out["gates"]["gate_6_cross_review"]["errors"]
            self.assertGreaterEqual(len(g6_errs), 5, f"Expected multiple Gate 6 errors on spoof receipt: {g6_errs}")
            g6_blob = "\n".join(g6_errs)
            for tok in ("同一実行ID禁止", "形骸化レビュー禁止", "ベース選定不正", "構造化接ぎ木ログ不在", "尖りフック保護不在"):
                self.assertIn(tok, g6_blob, f"Missing expected spoof rejection '{tok}': {g6_blob}")

            # 2. Removing a declared preserved_spikes phrase from subtitles MUST FAIL with SANDED_HARD
            sanded_plan = json.loads(json.dumps(sw_plan, ensure_ascii=False))
            sanded_plan["subtitles"][10]["text"] = "香りは試さないと\n分からないから"
            p_sanded = tp / "sanded_spike.json"
            p_sanded.write_text(json.dumps(sanded_plan, ensure_ascii=False), encoding="utf-8")
            r_sanded = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "verify", "--plan", str(p_sanded), "--case-id", "senseware_whitemusk", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(r_sanded.returncode, 0, f"Deleted spike MUST FAIL Gate 6: {r_sanded.stdout}")
            sanded_out = json.loads(r_sanded.stdout)
            self.assertIn("Gate6:SANDED_HARD", "\n".join(sanded_out["gates"]["gate_6_cross_review"]["errors"]))

            # 3. Senseware 4 Tier-1 violations individually FAIL Gate 1
            # (3a) Missing offer comma '、'
            sw_no_comma = json.loads(json.dumps(sw_plan, ensure_ascii=False))
            sw_no_comma["subtitles"][2]["text"] = "今期間限定で\n1個の値段で"
            # (3b) Missing ホワイトムスク before offer
            sw_no_wm = json.loads(json.dumps(sw_plan, ensure_ascii=False))
            sw_no_wm["subtitles"][1]["text"] = "センスウェアの\n練り香水"
            # (3c) Scent ceiling exceeded ('石けんみたいに')
            sw_scent = json.loads(json.dumps(sw_plan, ensure_ascii=False))
            sw_scent["subtitles"][6]["text"] = "近くにいるときだけ\n石けんみたいにふわっと"
            # (3d) First-half forbidden sequence 04 -> 06 -> 01
            sw_seq = json.loads(json.dumps(sw_plan, ensure_ascii=False))
            sw_seq["clip_trims"][4]["clip"] = 4  # 04
            sw_seq["clip_trims"][5]["clip"] = 8  # 06
            sw_seq["clip_trims"][6]["clip"] = 5  # 01

            for label, mutated, expected_code in (
                ("missing_comma", sw_no_comma, "SW_SEC3_OFFER_EXACT"),
                ("missing_whitemusk", sw_no_wm, "SW_SEC4_PRODUCT_BEFORE_OFFER"),
                ("scent_ceiling", sw_scent, "SW_SEC3_SCENT_CEILING"),
                ("forbidden_seq", sw_seq, "SW_SEC5_FORBIDDEN_SEQUENCE"),
            ):
                mp = tp / f"sw_{label}.json"
                mp.write_text(json.dumps(mutated, ensure_ascii=False), encoding="utf-8")
                mr = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "preflight", "--plan", str(mp), "--case-id", "senseware_whitemusk", "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(mr.returncode, 0, f"Senseware violation '{label}' MUST FAIL Gate 1: {mr.stdout}")
                mout = json.loads(mr.stdout)
                self.assertFalse(mout["gates"]["gate_1_compliance"]["passed"])
                self.assertIn(expected_code, "\n".join(mout["gates"]["gate_1_compliance"]["errors"]))

            # 4. render_receipt.json double-speed (>1.45) -> Gate 4 FAIL; video_sha256 mismatch -> Gate 5 FAIL
            orig_receipt = json.loads(Path(f"{c7_video_path}.render_receipt.json").read_text(encoding="utf-8"))
            for label, patch_dict, gate_key, expected_tok in (
                ("double_speed", {"effective_voice_speed": 1.792}, "gate_4_shot_pacing", "Gate4:二重倍速TTS禁止"),
                ("sha_mismatch", {"video_sha256": "0" * 64}, "gate_5_rendered_mp4", "Gate5:レンダー証跡ハッシュ不一致"),
            ):
                v_copy = tp / f"c7_{label}.mp4"
                shutil.copy2(c7_video_path, v_copy)
                r_copy = Path(f"{v_copy}.render_receipt.json")
                r_copy.write_text(json.dumps({**orig_receipt, **patch_dict}, ensure_ascii=False), encoding="utf-8")
                res_r = subprocess.run(
                    [
                        sys.executable,
                        str(MUSE_STUDIO_CLI),
                        "cross-review",
                        "--mode",
                        "verify",
                        "--plan",
                        str(c7_plan_path),
                        "--video",
                        str(v_copy),
                        "--case-id",
                        "calm7",
                        "--json",
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(res_r.returncode, 0, f"Receipt violation '{label}' MUST FAIL: {res_r.stdout}")
                rout = json.loads(res_r.stdout)
                self.assertFalse(rout["gates"][gate_key]["passed"])
                self.assertIn(expected_tok, "\n".join(rout["gates"][gate_key]["errors"]))

        # 5. Real rendered v15.0 videos PASS all 6 gates with exact publish_readiness states
        for pp, vp, cid, expected_pr in (
            (sw_plan_path, sw_video_path, "senseware_whitemusk", "RENDER_VERIFIED_PENDING_OFFER_CONFIRMATION"),
            (c7_plan_path, c7_video_path, "calm7", "RENDER_VERIFIED"),
        ):
            r_real = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "cross-review",
                    "--mode",
                    "verify",
                    "--plan",
                    str(pp),
                    "--video",
                    str(vp),
                    "--case-id",
                    cid,
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_real.returncode, 0, f"v15 video MUST PASS all 6 gates ({pp.name}): {r_real.stdout}")
            out_real = json.loads(r_real.stdout)
            self.assertEqual(out_real["status"], "PASS")
            self.assertEqual(out_real["publish_readiness"], expected_pr)
            self.assertEqual(out_real["failures"], [])
            self.assertLessEqual(float(out_real["gates"]["gate_4_shot_pacing"]["effective_voice_speed"]), 1.45)
            self.assertEqual(int(out_real["gates"]["gate_5_rendered_mp4"]["video_info"]["freeze_intervals"]), 0)

    def test_24_v152_three_new_patterns_banter_dermau_and_silent_t4a(self) -> None:
        # 0. Sync pronunciation dictionary additions across finisher and studio
        import importlib.util

        def _load_py(mod_name: str, path: Path):
            spec = importlib.util.spec_from_file_location(mod_name, str(path))
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod

        fin_mod = _load_py("muse_vm_finisher_v152", MUSE_VM_FINISHER)
        studio_mod = _load_py("muse_studio_v152", MUSE_STUDIO_CLI)
        for key in ("95%", "95％", "3種", "3種類", "肌管理発想"):
            self.assertIn(key, fin_mod.DEFAULT_TTS_PRONUNCIATIONS)
            self.assertIn(key, studio_mod.FALLBACK_DEFAULT_TTS_PRONUNCIATIONS)

        p1_plan = REPO_ROOT / "workspace/work/calm7_v15_banter_t3_plan.json"
        p1_video = REPO_ROOT / "workspace/output/12_calm7_v15_banter_t3.mp4"
        p2_plan = REPO_ROOT / "workspace/work/dermau_v15_spoken_t2_plan.json"
        p2_video = REPO_ROOT / "workspace/output/13_dermau_v15_spoken_t2.mp4"
        p3_plan = REPO_ROOT / "workspace/work/senseware_v15_silent_t4a_plan.json"
        p3_video = REPO_ROOT / "workspace/output/14_senseware_v15_silent_t4a.mp4"

        for p in (p1_plan, p1_video, p2_plan, p2_video, p3_plan, p3_video):
            self.assertTrue(p.exists(), f"Missing Batch 2 deliverable: {p}")
        for vp in (p1_video, p2_video, p3_video):
            self.assertTrue(Path(f"{vp}.render_receipt.json").exists(), f"Missing receipt for {vp}")

        # 1. Pattern P1: Calm-7 T3 two-voice banter with Keita + Nanami & tail_pad_sec=1.35
        r1_receipt = json.loads(Path(f"{p1_video}.render_receipt.json").read_text(encoding="utf-8"))
        self.assertIn("ja-JP-KeitaNeural", r1_receipt.get("voices_used") or [])
        self.assertIn("ja-JP-NanamiNeural", r1_receipt.get("voices_used") or [])
        self.assertAlmostEqual(float(r1_receipt.get("tail_pad_sec") or 0.0), 1.35, places=2)

        res_p1 = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "cross-review",
                "--mode",
                "verify",
                "--plan",
                str(p1_plan),
                "--video",
                str(p1_video),
                "--case-id",
                "calm7",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_p1.returncode, 0, f"P1 MUST PASS all 6 gates: {res_p1.stdout}")
        out_p1 = json.loads(res_p1.stdout)
        self.assertEqual(out_p1["status"], "PASS")
        self.assertEqual(out_p1["publish_readiness"], "RENDER_VERIFIED")
        self.assertEqual(out_p1["failures"], [])
        self.assertLessEqual(float(out_p1["gates"]["gate_4_shot_pacing"]["effective_voice_speed"]), 1.45)
        self.assertGreaterEqual(float(out_p1["gates"]["gate_4_shot_pacing"]["median_shot_sec"]), 1.2)
        self.assertEqual(int(out_p1["gates"]["gate_5_rendered_mp4"]["video_info"]["freeze_intervals"]), 0)

        # 2. Pattern P2: Derma:U T2 spoken switch (real v18 + bottles_clean only, no AI before/v12)
        p2_data = json.loads(p2_plan.read_text(encoding="utf-8"))
        for src in p2_data.get("clip_sources") or []:
            fstr = str(src.get("file") or "")
            self.assertNotIn("dermau_before", fstr)
            self.assertNotIn("v12.mp4", fstr)
        high_zoom_p2 = sum(1 for t in (p2_data.get("clip_trims") or []) if float(t.get("zoom") or 1.0) >= 1.8)
        self.assertLessEqual(high_zoom_p2, 2)
        r2_receipt = json.loads(Path(f"{p2_video}.render_receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(r2_receipt.get("voices_used"), ["ja-JP-NanamiNeural"])

        res_p2 = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "cross-review",
                "--mode",
                "verify",
                "--plan",
                str(p2_plan),
                "--video",
                str(p2_video),
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_p2.returncode, 0, f"P2 MUST PASS all 6 gates: {res_p2.stdout}")
        out_p2 = json.loads(res_p2.stdout)
        self.assertEqual(out_p2["status"], "PASS")
        self.assertEqual(out_p2["publish_readiness"], "RENDER_VERIFIED_PENDING_OFFER_CONFIRMATION")
        self.assertEqual(out_p2["failures"], [])
        self.assertLessEqual(float(out_p2["gates"]["gate_4_shot_pacing"]["effective_voice_speed"]), 1.45)
        self.assertEqual(int(out_p2["gates"]["gate_5_rendered_mp4"]["video_info"]["freeze_intervals"]), 0)

        # 3. Pattern P3: Senseware T4-A silent macro (voices_used == []) + non-jet_cut SW_SEC5 overlap guard
        r3_receipt = json.loads(Path(f"{p3_video}.render_receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(r3_receipt.get("voices_used"), [])
        self.assertIsNone(r3_receipt.get("voice_name"))
        self.assertEqual(float(r3_receipt.get("effective_voice_speed") or 0.0), 1.0)

        res_p3 = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "cross-review",
                "--mode",
                "verify",
                "--plan",
                str(p3_plan),
                "--video",
                str(p3_video),
                "--case-id",
                "senseware_whitemusk",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_p3.returncode, 0, f"P3 MUST PASS all 6 gates: {res_p3.stdout}")
        out_p3 = json.loads(res_p3.stdout)
        self.assertEqual(out_p3["status"], "PASS")
        self.assertEqual(out_p3["publish_readiness"], "RENDER_VERIFIED_PENDING_OFFER_CONFIRMATION")
        self.assertEqual(out_p3["failures"], [])
        self.assertEqual(out_p3["gates"]["gate_5_rendered_mp4"]["video_info"]["color_space"], "bt709")
        self.assertEqual(int(out_p3["gates"]["gate_5_rendered_mp4"]["video_info"]["freeze_intervals"]), 0)

        # Verify time-interval overlap guard catches asset '14' on a jet_cut=false (8 subtitles x 11 cuts) plan
        p3_data = json.loads(p3_plan.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            bad_p3 = json.loads(json.dumps(p3_data, ensure_ascii=False))
            # Cut 5 (idx=4, 3.4-5.2s) overlaps subtitle 3 ("センスウェアのホワイトムスク")
            bad_p3["clip_sources"][4]["file"] = "/tmp/senseware_drive_clips/senseware_add20261031_14_single_can_gray_raw.mp4"
            bad_path = Path(tmp) / "p3_bad14.json"
            bad_path.write_text(json.dumps(bad_p3, ensure_ascii=False), encoding="utf-8")
            res_bad = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "preflight",
                    "--plan",
                    str(bad_path),
                    "--case-id",
                    "senseware_whitemusk",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res_bad.returncode, 0, f"Expected SW_SEC5_SCENT_ASSET_GUARD rejection on jet_cut=false: {res_bad.stdout}")
            bad_out = json.loads(res_bad.stdout)
            self.assertIn("SW_SEC5_SCENT_ASSET_GUARD", "\n".join(bad_out["gates"]["gate_1_compliance"]["errors"]))

    def test_25_v160_drive_fonts_center_lock_and_low_cognitive_load(self) -> None:
        import hashlib
        import importlib.util

        expected_black_sha = "d5981a59ccc5f00da1bd3ae46750fa95cd165b0e6b3a5fc7a1945f94c59449e3"
        required_font_files = (
            "MPLUSRounded1c-Black.ttf",
            "MPLUSRounded1c-ExtraBold.ttf",
            "MPLUSRounded1c-Bold.ttf",
            "ZenMaruGothic-Black.ttf",
            "KleeOne-SemiBold.ttf",
            "OFL_MPLUSRounded1c.txt",
            "OFL_ZenMaruGothic.txt",
            "OFL_KleeOne.txt",
            "ライセンス.md",
            "manifest.json",
        )

        # 1. Bundled Drive fonts, OFL licenses, manifest.json, drive_assets_live, and @font-face in dist/index.html
        for root_dir in (CONTENT_DIR / "fonts", DIST_DIR / "fonts"):
            self.assertTrue(root_dir.is_dir(), f"Missing fonts dir: {root_dir}")
            for fname in required_font_files:
                fp = root_dir / fname
                self.assertTrue(fp.is_file(), f"Missing bundled font/license file: {fp}")
            actual_sha = hashlib.sha256((root_dir / "MPLUSRounded1c-Black.ttf").read_bytes()).hexdigest()
            self.assertEqual(actual_sha, expected_black_sha)
            manifest = json.loads((root_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["fonts"]["rounded_black"]["sha256"], expected_black_sha)

        drive_live = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        ca = drive_live.get("common_assets") or {}
        self.assertEqual(str(ca.get("fonts_folder_url") or ""), "fonts/manifest.json")
        font_names = {f.get("name") for f in (ca.get("fonts") or [])}
        self.assertIn("MPLUSRounded1c-Black.ttf", font_names)
        self.assertIn("MPLUSRounded1c-Bold.ttf", font_names)
        self.assertGreaterEqual(len(ca.get("arrows") or []), 4)

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("font-family: 'MPLUSRounded1c';", html)
        self.assertIn("./fonts/MPLUSRounded1c-Black.ttf", html)
        self.assertIn('document.fonts.load(\'900 66px "MPLUSRounded1c"\')', html)

        # Legacy pre-v16 fixtures ledger exists and stays frozen at 8 items
        legacy_ledger = json.loads((CONTENT_DIR / "data/legacy_pre_v16_fixtures.v1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(legacy_ledger.get("fixtures") or []), 8)

        # 2. Python apply_v16_layout & browser JS applyV16Layout parity
        spec = importlib.util.spec_from_file_location("muse_vm_finisher_v16", str(MUSE_VM_FINISHER))
        assert spec is not None and spec.loader is not None
        fin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fin)

        sample_t3_raw = {
            "product": "テスト美容液",
            "format": "T3",
            "hook_tag": {"text": "上見出しテスト", "start": 0.0, "end": 3.0, "angle": -2},
            "subtitles": [
                {"start": 0.0, "end": 1.4, "text": "それまた\n拭くの？", "position": "upper", "mic_profile": "camera", "anim": "pop"},
                {"start": 1.4, "end": 2.8, "text": "拭かないよ\nこれでいいの", "position": "upper_mid", "mic_profile": "subject", "anim": "impact"},
            ],
        }
        py_v16 = fin.apply_v16_layout(fin.normalize_amateur_ugc_plan(sample_t3_raw))
        self.assertEqual(py_v16["layout_version"], 16)
        self.assertEqual(py_v16["subtitle_anchor_y"], 960)
        self.assertIs(py_v16["hook_tag"]["enabled"], False)
        self.assertEqual(py_v16["subtitles"][0]["position"], "center")
        self.assertEqual(py_v16["subtitles"][1]["position"], "center")
        self.assertEqual(py_v16["subtitles"][0]["speaker_tint"], "ice_cyan")
        self.assertEqual(py_v16["subtitles"][1]["speaker_tint"], "white")
        self.assertEqual(py_v16["subtitles"][0]["anim"], "none")
        self.assertEqual(py_v16["subtitles"][1]["anim"], "impact")

        # Pure-emoji T4-B & preserve_raw_decorations bypass check
        t4b_plan = {
            "product": "テストヘアケア",
            "format": "T4-B",
            "subtitles": [
                {"start": 0.0, "end": 4.2, "text": "😢", "position": "center"},
                {"start": 4.2, "end": 9.0, "text": "😎", "position": "center"},
                {"start": 9.0, "end": 11.0, "text": "左下から見てね", "position": "upper"},
            ],
        }
        py_t4b = fin.apply_v16_layout(t4b_plan)
        self.assertEqual(py_t4b["subtitles"][2]["position"], "upper")
        py_raw = fin.apply_v16_layout({**sample_t3_raw, "preserve_raw_decorations": True})
        self.assertEqual(py_raw["subtitles"][0]["position"], "upper")
        self.assertNotIn("enabled", py_raw["hook_tag"])

        # Browser JS applyV16Layout parity via node -e
        script_js = re.search(r"<script>([\s\S]*?)</script>", html).group(1)
        v16_fn_match = re.search(r"(function applyV16Layout\([\s\S]*?\n      \})", script_js)
        self.assertIsNotNone(v16_fn_match, "Could not locate applyV16Layout in dist/index.html")
        node_v16_test = (
            v16_fn_match.group(1)
            + f"""
const assert = require('node:assert');
const t3In = {json.dumps(sample_t3_raw, ensure_ascii=False)};
const t3Out = applyV16Layout(t3In);
assert.strictEqual(t3Out.layout_version, 16);
assert.strictEqual(t3Out.subtitle_anchor_y, 960);
assert.strictEqual(t3Out.hook_tag.enabled, false);
assert.strictEqual(t3Out.subtitles[0].position, 'center');
assert.strictEqual(t3Out.subtitles[1].position, 'center');
assert.strictEqual(t3Out.subtitles[0].speaker_tint, 'ice_cyan');
assert.strictEqual(t3Out.subtitles[1].speaker_tint, 'white');
assert.strictEqual(t3Out.subtitles[0].anim, 'none');
assert.strictEqual(t3Out.subtitles[1].anim, 'impact');

const t4bIn = {json.dumps(t4b_plan, ensure_ascii=False)};
const t4bOut = applyV16Layout(t4bIn);
assert.strictEqual(t4bOut.subtitles[2].position, 'upper');

const rawOut = applyV16Layout(Object.assign({{}}, t3In, {{ preserve_raw_decorations: true }}));
assert.strictEqual(rawOut.subtitles[0].position, 'upper');
"""
        )
        js_proc = subprocess.run(["node", "-e", node_v16_test], capture_output=True, text=True)
        self.assertEqual(js_proc.returncode, 0, js_proc.stderr)

        # 3. muse_studio.py preflight REJECTS all 5 v16 violations on a non-legacy plan
        v16_base_plan = json.loads((REPO_ROOT / "workspace/work/calm7_v16_center_t2_plan.json").read_text(encoding="utf-8"))
        v16_base_video = REPO_ROOT / "workspace/output/16_calm7_v16_center_t2.mp4"
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            # (i) non-center position
            m_pos = json.loads(json.dumps(v16_base_plan, ensure_ascii=False))
            m_pos["subtitles"][0]["position"] = "upper"
            # (ii) active hook_tag
            m_ht = json.loads(json.dumps(v16_base_plan, ensure_ascii=False))
            m_ht["hook_tag"] = {"text": "上見出し復活", "start": 0.0, "end": 3.0, "angle": 0}
            # (iii) line > 10 chars
            m_len = json.loads(json.dumps(v16_base_plan, ensure_ascii=False))
            m_len["subtitles"][0]["text"] = "十一文字以上ある長い一行目\n二行目"
            # (iv) split_v layout
            m_split = json.loads(json.dumps(v16_base_plan, ensure_ascii=False))
            m_split["clip_trims"][0]["layout"] = "split_v"

            for label, mutated, expected_tok in (
                ("non_center", m_pos, "Gate2:中央固定違反"),
                ("active_hook_tag", m_ht, "Gate2:二重見出し禁止"),
                ("line_too_long", m_len, "Gate2:1行文字数超過"),
                ("split_v", m_split, "Gate2:上下2画面分割禁止"),
            ):
                mp = tp / f"v16_bad_{label}.json"
                mp.write_text(json.dumps(mutated, ensure_ascii=False), encoding="utf-8")
                mr = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "preflight", "--plan", str(mp), "--case-id", "calm7", "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(mr.returncode, 0, f"v16 preflight MUST reject {label}: {mr.stdout}")
                mout = json.loads(mr.stdout)
                self.assertFalse(mout["gates"]["gate_2_ugc_and_tts"]["passed"])
                self.assertIn(expected_tok, "\n".join(mout["gates"]["gate_2_ugc_and_tts"]["errors"]))

            # (v) fallback system font receipt -> Gate 5 REJECT
            v_copy = tp / "c7_v16_badfont.mp4"
            shutil.copy2(v16_base_video, v_copy)
            orig_rec = json.loads(Path(f"{v16_base_video}.render_receipt.json").read_text(encoding="utf-8"))
            Path(f"{v_copy}.render_receipt.json").write_text(
                json.dumps({**orig_rec, "font_file": "ヒラギノ角ゴシック W8.ttc", "font_sha256": "f" * 64}, ensure_ascii=False),
                encoding="utf-8",
            )
            r_bf = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "preflight",
                    "--plan",
                    str(REPO_ROOT / "workspace/work/calm7_v16_center_t2_plan.json"),
                    "--video",
                    str(v_copy),
                    "--case-id",
                    "calm7",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(r_bf.returncode, 0, f"Fallback system font receipt MUST FAIL Gate 5: {r_bf.stdout}")
            bf_out = json.loads(r_bf.stdout)
            self.assertFalse(bf_out["gates"]["gate_5_rendered_mp4"]["passed"])
            self.assertIn("Gate5:同梱Driveフォント不一致", "\n".join(bf_out["gates"]["gate_5_rendered_mp4"]["errors"]))

        # 4. All 5 newly rendered v16 videos (15..19) PASS all 6 gates & v16 low-cognitive-load metrics
        v16_deliverables = (
            ("workspace/work/senseware_v16_center_t1_plan.json", "workspace/output/15_senseware_v16_center_t1.mp4", "senseware_whitemusk"),
            ("workspace/work/calm7_v16_center_t2_plan.json", "workspace/output/16_calm7_v16_center_t2.mp4", "calm7"),
            ("workspace/work/calm7_v16_center_banter_t3_plan.json", "workspace/output/17_calm7_v16_center_banter_t3.mp4", "calm7"),
            ("workspace/work/dermau_v16_center_spoken_t2_plan.json", "workspace/output/18_dermau_v16_center_spoken_t2.mp4", ""),
            ("workspace/work/senseware_v16_center_silent_t4a_plan.json", "workspace/output/19_senseware_v16_center_silent_t4a.mp4", "senseware_whitemusk"),
        )
        for plan_rel, vid_rel, cid in v16_deliverables:
            pp = REPO_ROOT / plan_rel
            vp = REPO_ROOT / vid_rel
            self.assertTrue(pp.exists(), f"Missing v16 plan: {pp}")
            self.assertTrue(vp.exists(), f"Missing v16 video: {vp}")
            self.assertTrue(Path(f"{vp}.render_receipt.json").exists(), f"Missing v16 receipt: {vp}")
            cmd = [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "cross-review",
                "--mode",
                "verify",
                "--plan",
                str(pp),
                "--video",
                str(vp),
                "--json",
            ]
            if cid:
                cmd.extend(["--case-id", cid])
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"v16 deliverable MUST PASS all 6 gates ({vp.name}): {res.stdout}")
            out = json.loads(res.stdout)
            self.assertEqual(out["status"], "PASS")
            self.assertEqual(out["failures"], [])
            vi = out["gates"]["gate_5_rendered_mp4"]["video_info"]
            g4 = out["gates"]["gate_4_shot_pacing"]
            self.assertEqual(vi["layout_version"], 16)
            self.assertEqual(vi["font_file"], "MPLUSRounded1c-Black.ttf")
            self.assertEqual(vi["font_sha256"], expected_black_sha)
            self.assertEqual(vi["subtitle_anchor_y"], 960)
            self.assertIs(vi["hook_tag_rendered"], False)
            self.assertEqual(vi["position_jump_count"], 0)
            self.assertGreater(int(vi["max_rendered_card_width_px"]), 0)
            self.assertLessEqual(int(vi["max_rendered_card_width_px"]), 720)
            self.assertLess(int(vi["max_card_right_x"]), 920)
            self.assertEqual(vi["blank_transition_frames"], 0)
            self.assertEqual(int(vi["freeze_intervals"]), 0)
            self.assertLessEqual(float(g4["effective_voice_speed"]), 1.45)

        # 5. dist/llms.txt <= 35,840 bytes with v16 center-lock rules documented
        llms_bytes = len((DIST_DIR / "llms.txt").read_bytes())
        self.assertLessEqual(llms_bytes, 35840, f"dist/llms.txt exceeded 35,840 bytes: {llms_bytes}")

    def test_26_v161_non_beauty_cross_category_videos(self) -> None:
        import importlib.util
        from PIL import Image

        expected_black_sha = "d5981a59ccc5f00da1bd3ae46750fa95cd165b0e6b3a5fc7a1945f94c59449e3"

        spec_fin = importlib.util.spec_from_file_location("muse_vm_finisher_v161", str(MUSE_VM_FINISHER))
        assert spec_fin is not None and spec_fin.loader is not None
        fin = importlib.util.module_from_spec(spec_fin)
        spec_fin.loader.exec_module(fin)

        spec_st = importlib.util.spec_from_file_location("muse_studio_v161", str(MUSE_STUDIO_CLI))
        assert spec_st is not None and spec_st.loader is not None
        st = importlib.util.module_from_spec(spec_st)
        spec_st.loader.exec_module(st)

        # 1. Backward-compatible _build_scale_crop_filter (aspect_pan_x=None unchanged) & full-width 16:9 aspect_pan_x
        self.assertEqual(
            fin._build_scale_crop_filter(1.0, 0.0, 0.0),
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        )
        self.assertEqual(
            fin._build_scale_crop_filter(1.24, -0.5, 0.5),
            "scale=1340:2382:force_original_aspect_ratio=increase,crop=1340:2382,crop=1080:1920:65:346",
        )
        apx_left = fin._build_scale_crop_filter(1.06, 0.0, -1.0, aspect_pan_x=-0.40)
        self.assertIn("scale=w=1146:h=2036:force_original_aspect_ratio=increase,crop=1080:1920:", apx_left)
        self.assertIn("trunc((iw-1080)*0.3000)", apx_left)
        self.assertIn("trunc((ih-1920)*0.0000)", apx_left)
        self.assertNotIn("crop=1146:2036", apx_left)

        apx_dyn = fin._build_scale_crop_filter(1.15, 0.0, 0.0, camera_motion="push_in", dur_sec=1.2, aspect_pan_x=0.38)
        self.assertIn("force_original_aspect_ratio=increase:eval=frame", apx_dyn)
        self.assertIn("trunc((iw-1080)*0.6900)", apx_dyn)

        # Verify actual FFmpeg 16:9 full-width horizontal pan reaches far-left (red) and far-right (blue)
        ffmpeg_bin = fin.find_ffmpeg_binary()
        if ffmpeg_bin:
            with tempfile.TemporaryDirectory() as tmp:
                tp = Path(tmp)
                src_png = tp / "tri_16x9.png"
                im = Image.new("RGB", (1280, 720), (0, 220, 0))
                im.paste(Image.new("RGB", (400, 720), (230, 20, 20)), (0, 0))
                im.paste(Image.new("RGB", (400, 720), (20, 40, 230)), (880, 0))
                im.save(src_png)

                for tag, apx, expected_dom in (("left", -1.0, 0), ("center", 0.0, 1), ("right", 1.0, 2)):
                    out_png = tp / f"crop_{tag}.png"
                    vf = fin._build_scale_crop_filter(1.0, 0.0, 0.0, aspect_pan_x=apx)
                    res_ff = subprocess.run(
                        [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src_png), "-vf", vf, "-frames:v", "1", str(out_png)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(res_ff.returncode, 0, res_ff.stderr)
                    cropped = Image.open(out_png).convert("RGB")
                    self.assertEqual(cropped.size, (1080, 1920))
                    px = cropped.getpixel((540, 960))
                    self.assertGreater(px[expected_dom], 180, f"aspect_pan_x={apx} failed to reach {tag} region: rgb={px}")

        # 2. Non-beauty TTS pronunciation dictionary synced in finisher, studio, and dist/index.html
        expected_nonbeauty_prons = {
            "強火": "つよび",
            "中火": "ちゅうび",
            "空焚き": "からだき",
            "薄焼き卵": "うすやきたまご",
            "炒り卵": "いりたまご",
            "溶き卵": "ときたまご",
            "1枚": "いちまい",
            "粉派": "コナハ",
            "焙煎": "ばいせん",
            "珈琲豆": "コーヒーまめ",
            "珈琲": "コーヒー",
        }
        for k, v in expected_nonbeauty_prons.items():
            self.assertEqual(fin.DEFAULT_TTS_PRONUNCIATIONS.get(k), v)
            self.assertEqual(st.FALLBACK_DEFAULT_TTS_PRONUNCIATIONS.get(k), v)

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("shotAspectPanX", html)
        self.assertIn("aspectPanX = null", html)

        # 3. All 3 non-beauty v16 deliverables (20, 21, 22) PASS all 6 gates & v16 metrics
        nonbeauty_deliverables = (
            ("workspace/work/fryingpan_v16_center_kitchen_t2_plan.json", "workspace/output/20_fryingpan_v16_center_kitchen_t2.mp4", "T2"),
            ("workspace/work/coffee_v16_center_banter_t3_plan.json", "workspace/output/21_coffee_v16_center_banter_t3.mp4", "T3"),
            ("workspace/work/fryingpan_v16_center_silent_t4a_plan.json", "workspace/output/22_fryingpan_v16_center_silent_t4a.mp4", "T4"),
        )
        for plan_rel, vid_rel, expected_fmt in nonbeauty_deliverables:
            pp = REPO_ROOT / plan_rel
            vp = REPO_ROOT / vid_rel
            self.assertTrue(pp.exists(), f"Missing non-beauty v16 plan: {pp}")
            self.assertTrue(vp.exists(), f"Missing non-beauty v16 video: {vp}")
            rec_path = Path(f"{vp}.render_receipt.json")
            self.assertTrue(rec_path.exists(), f"Missing non-beauty v16 receipt: {rec_path}")

            plan_data = json.loads(pp.read_text(encoding="utf-8"))
            self.assertEqual(plan_data.get("format"), expected_fmt)
            self.assertEqual(plan_data.get("speed"), 1.0)

            res = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "cross-review",
                    "--mode",
                    "verify",
                    "--plan",
                    str(pp),
                    "--video",
                    str(vp),
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, f"Non-beauty v16 MUST PASS all 6 gates ({vp.name}): {res.stdout}")
            out = json.loads(res.stdout)
            self.assertEqual(out["status"], "PASS")
            self.assertEqual(out["failures"], [])
            vi = out["gates"]["gate_5_rendered_mp4"]["video_info"]
            g4 = out["gates"]["gate_4_shot_pacing"]
            rec = json.loads(rec_path.read_text(encoding="utf-8"))

            self.assertEqual(vi["layout_version"], 16)
            self.assertEqual(vi["font_file"], "MPLUSRounded1c-Black.ttf")
            self.assertEqual(vi["font_sha256"], expected_black_sha)
            self.assertEqual(vi["subtitle_anchor_y"], 960)
            self.assertIs(vi["hook_tag_rendered"], False)
            self.assertEqual(vi["position_jump_count"], 0)
            self.assertGreater(int(vi["max_rendered_card_width_px"]), 0)
            self.assertLessEqual(int(vi["max_rendered_card_width_px"]), 720)
            self.assertLess(int(vi["max_card_right_x"]), 920)
            self.assertEqual(vi["blank_transition_frames"], 0)
            self.assertEqual(int(vi["freeze_intervals"]), 0)
            self.assertLessEqual(float(g4["effective_voice_speed"]), 1.45)

            if expected_fmt == "T3":
                self.assertEqual(set(rec.get("voices_used") or []), {"ja-JP-KeitaNeural", "ja-JP-NanamiNeural"})
            elif expected_fmt == "T4":
                self.assertEqual(rec.get("voices_used"), [])
                self.assertAlmostEqual(float(rec.get("total_duration_sec") or 0.0), 15.5, delta=0.05)

            # Egg-flip landing frame protection via declarative `protected_source` (7.83..9.00s, >= 39 frames)
            if "fryingpan" in vp.name:
                expected_prot = [9, 12] if expected_fmt == "T2" else [7, 10]
                actual_prot = [
                    idx
                    for idx, ct in enumerate(plan_data.get("clip_trims") or [])
                    if isinstance(ct.get("protected_source"), dict)
                ]
                self.assertEqual(actual_prot, expected_prot, f"{vp.name} protected_source indices mismatch: {actual_prot}")
                shot_durs = rec.get("shot_durations_sec") or []
                for idx in actual_prot:
                    ct = plan_data["clip_trims"][idx]
                    st_sec = float(ct["start"])
                    dur_sec = float(shot_durs[idx])
                    end_sec = min(9.98, st_sec + dur_sec)
                    actual_st = max(0.0, end_sec - dur_sec)
                    self.assertLessEqual(actual_st, 7.83, f"{vp.name} cut {idx + 1} start too late: {actual_st}")
                    self.assertGreaterEqual(end_sec, 9.00, f"{vp.name} cut {idx + 1} end before landing: {end_sec}")
                    self.assertGreaterEqual(round(dur_sec * 30), 39, f"{vp.name} cut {idx + 1} frames < 39")
                if expected_fmt == "T4":
                    # Opening 2 cliffhanger cuts (index 0, 1) must stop before landing (<= 8.75s)
                    for idx in (0, 1):
                        end_cliff = float(plan_data["clip_trims"][idx]["end"])
                        self.assertLessEqual(end_cliff, 8.75, f"{vp.name} cliffhanger cut {idx + 1} end > 8.75s: {end_cliff}")

    def test_27_v170_climax_flash_forward_whip_transition_and_saleswriting_gates(self) -> None:
        import importlib.util
        from PIL import Image, ImageChops, ImageStat

        spec_fin = importlib.util.spec_from_file_location("muse_vm_finisher_v170", str(MUSE_VM_FINISHER))
        assert spec_fin is not None and spec_fin.loader is not None
        fin = importlib.util.module_from_spec(spec_fin)
        spec_fin.loader.exec_module(fin)

        spec_st = importlib.util.spec_from_file_location("muse_studio_v170", str(MUSE_STUDIO_CLI))
        assert spec_st is not None and spec_st.loader is not None
        st = importlib.util.module_from_spec(spec_st)
        spec_st.loader.exec_module(st)

        # 1. TTS pronunciation sync for v17.0 additions
        for k, v in (
            ("料理下手", "りょうりべた"),
            ("挽いた", "ひいた"),
            ("挽く", "ひく"),
            ("空振り", "からぶり"),
        ):
            self.assertEqual(fin.DEFAULT_TTS_PRONUNCIATIONS.get(k), v)
            self.assertEqual(st.FALLBACK_DEFAULT_TTS_PRONUNCIATIONS.get(k), v)

        # 2. Browser finisher parity in dist/index.html + llms.txt <= 35,840 bytes with v17.0 markers
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("shotTransition === 'whip_flash'", html)
        self.assertIn("shotTransition === 'flash_white'", html)
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        self.assertLessEqual(len(llms.encode("utf-8")), 35840)
        for tok in ("whip_flash", "どういうこと！？", "split_v", "R16", "衝撃", "目新しさ", "飽きない", "ディール", "買う言い訳"):
            self.assertIn(tok, llms, f"Missing v17.0/core marker in dist/llms.txt: {tok}")

        # 3. Real FFmpeg test of whip_flash & flash_white: exact 30fps frame count, localized start-frame change, 0 solid white frames
        ffmpeg_bin = fin.find_ffmpeg_binary()
        ffprobe_bin = fin.find_ffprobe_binary()
        if ffmpeg_bin and ffprobe_bin:
            with tempfile.TemporaryDirectory() as tmp:
                tp = Path(tmp)
                src_mp4 = tp / "pattern.mp4"
                # 1.0s (30 frames) textured test pattern so horizontal whip & flash are clearly measurable
                subprocess.run(
                    [
                        ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error",
                        "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=1.0",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(src_mp4),
                    ],
                    check=True,
                )

                def _render_tr(tag: str, tr_val: str) -> list[Image.Image]:
                    wdir = tp / f"work_{tag}"
                    wdir.mkdir(exist_ok=True)
                    out_mp4 = tp / f"out_{tag}.mp4"
                    p = {
                        "product": "テスト",
                        "format": "T4",
                        "layout_version": 16,
                        "speed": 1.0,
                        "jet_cut": False,
                        "auto_sfx": False,
                        "mute_clip_audio": True,
                        "room_tone": False,
                        "burn_subtitles": False,
                        "cta_arrow_from_sec": 99.0,
                        "clip_trims": [
                            {"clip": 0, "start": 0.0, "end": 0.6, "zoom": 1.0, "transition": tr_val}
                        ],
                        "subtitles": [],
                    }
                    cmd, _ = fin.generate_overlays_and_ffmpeg_cmd(
                        clips=[src_mp4],
                        plan=p,
                        work_dir=wdir,
                        out_video=out_mp4,
                        ffmpeg_bin=ffmpeg_bin,
                        enable_room_tone=False,
                    )
                    subprocess.run(cmd, capture_output=True, text=True, check=True)
                    fdir = tp / f"frames_{tag}"
                    fdir.mkdir(exist_ok=True)
                    subprocess.run(
                        [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-i", str(out_mp4), str(fdir / "f_%03d.png")],
                        check=True,
                    )
                    return [Image.open(fp).convert("RGB") for fp in sorted(fdir.glob("f_*.png"))]

                base_frames = _render_tr("base", "")
                fw_frames = _render_tr("fw", "flash_white")
                wf_frames = _render_tr("wf", "whip_flash")

                self.assertEqual(len(fw_frames), len(base_frames), "flash_white must preserve exact frame count")
                self.assertEqual(len(wf_frames), len(base_frames), "whip_flash must preserve exact frame count")
                self.assertEqual(len(base_frames), 18)

                for name, frames, active_end in (("flash_white", fw_frames, 3), ("whip_flash", wf_frames, 5)):
                    # Frame 0 must visibly differ from baseline and must NOT be solid white
                    d0 = sum(ImageStat.Stat(ImageChops.difference(frames[0], base_frames[0])).mean) / 3.0
                    self.assertGreater(d0, 8.0, f"{name} frame 0 had no visible effect: diff={d0}")
                    for f_i, im in enumerate(frames):
                        lum = sum(ImageStat.Stat(im).mean) / 3.0
                        self.assertLess(lum, 240.0, f"{name} frame {f_i} washed out to solid white: lum={lum}")
                    # Tail frames after transition window must match baseline
                    d_tail = sum(ImageStat.Stat(ImageChops.difference(frames[active_end + 2], base_frames[active_end + 2])).mean) / 3.0
                    self.assertLess(d_tail, 2.0, f"{name} leaked beyond frame {active_end}: diff={d_tail}")

                # 4. sfx_offset_sec shifts FFmpeg adelay accurately
                wdir_sfx = tp / "work_sfx"
                wdir_sfx.mkdir(exist_ok=True)
                plan_sfx = {
                    "product": "テスト",
                    "format": "T4",
                    "layout_version": 16,
                    "speed": 1.0,
                    "jet_cut": False,
                    "auto_sfx": False,
                    "mute_clip_audio": True,
                    "room_tone": False,
                    "burn_subtitles": False,
                    "cta_arrow_from_sec": 99.0,
                    "clip_trims": [
                        {"clip": 0, "start": 0.0, "end": 0.5, "zoom": 1.0},
                        {"clip": 0, "start": 0.0, "end": 0.5, "zoom": 1.0, "transition": "whip_flash", "sfx": "whip-gesture1", "sfx_offset_sec": -0.11},
                    ],
                    "subtitles": [],
                }
                meta_sfx: dict = {}
                cmd_sfx, _ = fin.generate_overlays_and_ffmpeg_cmd(
                    clips=[src_mp4],
                    plan=plan_sfx,
                    work_dir=wdir_sfx,
                    out_video=tp / "out_sfx.mp4",
                    ffmpeg_bin=ffmpeg_bin,
                    sfx_dir=REPO_ROOT / "workspace/sfx",
                    enable_room_tone=False,
                    meta_out=meta_sfx,
                )
                fc_str = cmd_sfx[cmd_sfx.index("-filter_complex") + 1]
                self.assertIn("adelay=390|390", fc_str, f"Expected sfx_offset_sec=-0.11 to shift 500ms -> 390ms: {fc_str}")
                self.assertEqual(meta_sfx.get("transitions_used"), ["whip_flash"])

        # 5. Gate 2 rejects empty bridge cards & unverified manual warnings, while passing all existing 08..19 plans
        plan_20 = json.loads((REPO_ROOT / "workspace/work/fryingpan_v16_center_kitchen_t2_plan.json").read_text(encoding="utf-8"))
        plan_23 = json.loads((REPO_ROOT / "workspace/work/calm7_v17_climax_t2_plan.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            for label, bad_text, expected_err in (
                ("empty_bridge_1", "何枚も比べたけど", "Gate2:空虚な繋ぎカード禁止"),
                ("empty_bridge_2", "いいから見てて", "Gate2:空虚な繋ぎカード禁止"),
                ("manual_warn_1", "強火の空焚きは\nやめてる", "Gate2:無根拠な取説注意コピー禁止"),
                ("manual_warn_2", "コートが傷むから\n弱火で焼く", "Gate2:無根拠な取説注意コピー禁止"),
            ):
                mut = json.loads(json.dumps(plan_20, ensure_ascii=False))
                mut["subtitles"][2]["text"] = bad_text
                mp = tp / f"g2_{label}.json"
                mp.write_text(json.dumps(mut, ensure_ascii=False), encoding="utf-8")
                r = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "preflight", "--plan", str(mp), "--json"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(r.returncode, 0, f"Gate 2 MUST reject {label}: {r.stdout}")
                out = json.loads(r.stdout)
                self.assertFalse(out["gates"]["gate_2_ugc_and_tts"]["passed"])
                self.assertIn(expected_err, "\n".join(out["gates"]["gate_2_ugc_and_tts"]["errors"]))

            # 6. Gate 6 strict_beat & layout_version>=17 reject moving an opening spike hook to a later beat
            for label, src_plan, cid, beat_a, beat_b in (
                ("strict_beat_20", plan_20, "", 0, 10),
                ("lv17_23", plan_23, "calm7", 1, 11),
            ):
                moved = json.loads(json.dumps(src_plan, ensure_ascii=False))
                moved["subtitles"][beat_a]["text"], moved["subtitles"][beat_b]["text"] = (
                    moved["subtitles"][beat_b]["text"],
                    moved["subtitles"][beat_a]["text"],
                )
                mp = tp / f"g6_{label}.json"
                mp.write_text(json.dumps(moved, ensure_ascii=False), encoding="utf-8")
                cmd = [sys.executable, str(MUSE_STUDIO_CLI), "cross-review", "--mode", "verify", "--plan", str(mp), "--json"]
                if cid:
                    cmd.extend(["--case-id", cid])
                r = subprocess.run(cmd, capture_output=True, text=True, check=False)
                self.assertNotEqual(r.returncode, 0, f"Gate 6 MUST reject moved spike ({label}): {r.stdout}")
                out = json.loads(r.stdout)
                self.assertFalse(out["gates"]["gate_6_cross_review"]["passed"])
                self.assertIn("Gate6:SANDED_HARD(尖りフック位置移動)", "\n".join(out["gates"]["gate_6_cross_review"]["errors"]))

        # Verify all existing 08..19 plans still pass Gate 2 with zero regressions
        existing_08_19 = (
            ("workspace/work/senseware_v14_traced_plan.json", "senseware_whitemusk"),
            ("workspace/work/calm7_v14_traced_plan.json", "calm7"),
            ("workspace/work/senseware_v15_crossreviewed_plan.json", "senseware_whitemusk"),
            ("workspace/work/calm7_v15_crossreviewed_plan.json", "calm7"),
            ("workspace/work/calm7_v15_banter_t3_plan.json", "calm7"),
            ("workspace/work/dermau_v15_spoken_t2_plan.json", ""),
            ("workspace/work/senseware_v15_silent_t4a_plan.json", "senseware_whitemusk"),
            ("workspace/work/senseware_v16_center_t1_plan.json", "senseware_whitemusk"),
            ("workspace/work/calm7_v16_center_t2_plan.json", "calm7"),
            ("workspace/work/calm7_v16_center_banter_t3_plan.json", "calm7"),
            ("workspace/work/dermau_v16_center_spoken_t2_plan.json", ""),
            ("workspace/work/senseware_v16_center_silent_t4a_plan.json", "senseware_whitemusk"),
        )
        for plan_rel, cid in existing_08_19:
            cmd = [sys.executable, str(MUSE_STUDIO_CLI), "preflight", "--plan", str(REPO_ROOT / plan_rel), "--json"]
            if cid:
                cmd.extend(["--case-id", cid])
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            out_ex = json.loads(res.stdout)
            self.assertTrue(
                out_ex["gates"]["gate_2_ugc_and_tts"]["passed"],
                f"Existing plan {plan_rel} regressed under v17 Gate 2: {out_ex['gates']['gate_2_ugc_and_tts']}",
            )
            if "v14" not in plan_rel:
                self.assertEqual(res.returncode, 0, f"Existing v15/v16 plan {plan_rel} regressed: {res.stdout}")

        # 7. All 4 v17.0 showcase videos (20, 21, 22, 23) PASS all 6 gates + whip_flash + protected_shots_verified
        v17_deliverables = (
            ("workspace/work/fryingpan_v16_center_kitchen_t2_plan.json", "workspace/output/20_fryingpan_v16_center_kitchen_t2.mp4", ""),
            ("workspace/work/coffee_v16_center_banter_t3_plan.json", "workspace/output/21_coffee_v16_center_banter_t3.mp4", ""),
            ("workspace/work/fryingpan_v16_center_silent_t4a_plan.json", "workspace/output/22_fryingpan_v16_center_silent_t4a.mp4", ""),
            ("workspace/work/calm7_v17_climax_t2_plan.json", "workspace/output/23_calm7_v17_climax_t2.mp4", "calm7"),
        )
        for plan_rel, vid_rel, cid in v17_deliverables:
            pp = REPO_ROOT / plan_rel
            vp = REPO_ROOT / vid_rel
            rec_path = Path(f"{vp}.render_receipt.json")
            self.assertTrue(pp.exists(), f"Missing v17 plan: {pp}")
            self.assertTrue(vp.exists(), f"Missing v17 video: {vp}")
            self.assertTrue(rec_path.exists(), f"Missing v17 receipt: {rec_path}")
            cmd = [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "cross-review",
                "--mode",
                "verify",
                "--plan",
                str(pp),
                "--video",
                str(vp),
                "--json",
            ]
            if cid:
                cmd.extend(["--case-id", cid])
            res = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"v17 deliverable MUST PASS all 6 gates ({vp.name}): {res.stdout}")
            out = json.loads(res.stdout)
            self.assertEqual(out["status"], "PASS")
            self.assertEqual(out["failures"], [])
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            self.assertIn("whip_flash", rec.get("transitions_used") or [], f"Missing whip_flash in receipt: {vp.name}")
            self.assertEqual(int(rec.get("blank_transition_frames") or 0), 0)
            self.assertEqual(int(out["gates"]["gate_5_rendered_mp4"]["video_info"]["freeze_intervals"]), 0)
            if "fryingpan" in vp.name:
                pvs = rec.get("protected_shots_verified") or []
                self.assertEqual(len(pvs), 2, f"Expected 2 protected_shots_verified entries in {vp.name}")
                for pv in pvs:
                    self.assertTrue(pv.get("covered"), f"Protected shot not covered in {vp.name}: {pv}")
                    self.assertGreaterEqual(int(pv.get("actual_frames") or 0), 39)
            if cid == "calm7":
                self.assertEqual(out["publish_readiness"], "RENDER_VERIFIED")
                self.assertEqual(int(rec.get("layout_version") or 0), 17)

    def test_28_v180_three_axis_selector_and_anatomized_muse_prompt_compiler(self) -> None:
        # 1. dist/data/prompt_selector_catalog.v1.json exists and satisfies complete 3-axis schema & zero UI jargon
        cat_path = DIST_DIR / "data/prompt_selector_catalog.v1.json"
        self.assertTrue(cat_path.exists(), f"Missing generated catalog: {cat_path}")
        catalog = json.loads(cat_path.read_text(encoding="utf-8"))

        case_keys = {c["product_key"] for c in catalog.get("cases", [])}
        self.assertEqual(case_keys, set(), f"OSS default catalog must have 0 pre-registered cases, got: {case_keys}")

        fmt_codes = [f["code"] for f in catalog.get("formats", [])]
        self.assertEqual(fmt_codes, ["AUTO", "T1", "T2", "T3", "T4-A", "T4-B"])

        refs = catalog.get("reference_videos", [])
        self.assertGreaterEqual(len(refs), 20, f"Expected >=20 anatomized reference videos, got {len(refs)}")
        covered_formats = {r["format_code"] for r in refs}
        for req_fmt in ("T1", "T2", "T3", "T4-A", "T4-B"):
            self.assertIn(req_fmt, covered_formats, f"Missing reference video coverage for format: {req_fmt}")

        beginner_jargon = (
            "MOL", "MOA", "EX-005", "EX-007", "EX-011", "PAYOFF", "CHOOSE",
            "Foley", "POV", "Monid", "JSON", "CTA", "CTR", "オーガニック", "AI肌変化BA", "商材",
        )
        for r in refs:
            self.assertNotIn("/photo/", str(r.get("url") or ""), f"Photo carousel leaked into selector catalog: {r['id']}")
            self.assertGreater(float(r.get("duration_sec") or 0), 0, f"Invalid duration_sec in {r['id']}")
            dna = r.get("prompt_dna") or {}
            self.assertTrue(dna.get("second_by_second_phases"), f"Empty second_by_second_phases in {r['id']}")
            ui_blob = " ".join(
                [
                    str(r.get("views_label") or ""),
                    str(r.get("cut_tempo_label") or ""),
                    str(r.get("ui_hook_headline") or ""),
                    str(r.get("ui_flow_summary") or ""),
                    " ".join(r.get("category_tags") or []),
                ]
            )
            for j in beginner_jargon:
                self.assertNotIn(j, ui_blob, f"Beginner jargon '{j}' leaked into reference UI fields ({r['id']})")
            self.assertIsNone(re.search(r"\bBA\b|肌変化BA", ui_blob), f"BA leaked into reference UI fields ({r['id']})")

        for f in catalog.get("formats", []):
            ui_f_blob = " ".join(
                str(f.get(k) or "") for k in ("ui_code", "ui_short_desc", "ui_fit_note", "ui_duration_badge", "ui_badge")
            )
            for j in beginner_jargon:
                self.assertNotIn(j, ui_f_blob, f"Beginner jargon '{j}' leaked into format UI fields ({f['code']})")
            self.assertIsNone(re.search(r"\bBA\b|肌変化BA", ui_f_blob), f"BA leaked into format UI fields ({f['code']})")

        # 2. dist/index.html #step1 contains all 3-axis selector elements & zero leaked jargon before #adminDisclosure
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        beginner_html = html.split('id="adminDisclosure"', 1)[0]
        for req_id in (
            "driveProductPills",
            "inpProductMemo",
            "formatRadioCards",
            "chkClimaxFirst",
            "refFilterTabs",
            "step1RefVideoList",
            "inpCustomRefUrl",
            "selectionSummaryBar",
            "step1PromptPreview",
        ):
            self.assertIn(f'id="{req_id}"', beginner_html, f"Missing Step 1 3-axis UI element: {req_id}")

        for j in beginner_jargon:
            self.assertNotIn(j, beginner_html, f"Beginner jargon '{j}' leaked before #adminDisclosure")
        self.assertIsNone(re.search(r"\bBA\b|肌変化BA", beginner_html), "BA leaked before #adminDisclosure")

        # 3. CLI muse_studio.py prompt 3-axis compilation tests
        # (i) calm7 x T2 x sana_bihada x --climax-first
        r_calm = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--case-id",
                "calm7",
                "--vessel",
                "T2",
                "--ref-id",
                "sana_bihada",
                "--climax-first",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r_calm.returncode, 0, r_calm.stderr)
        p_calm = r_calm.stdout
        for needle in (
            "11.4万個",
            "PDRN",
            "CICA",
            "ティッシュ",
            "朝1滴",
            "単一型集中ロック",
            "T2",
            "whip_flash",
            "@sana_bihada",
            "0.93",
            "スポイト",
            "滴下",
            "塗り広げ",
        ):
            self.assertIn(needle, p_calm, f"Missing expected calm7+T2+sana_bihada prompt token: {needle}")
        for forbidden_other_case in ("センスウェア", "MAGINA", "ダーマユー", "Derma:U", "TYMO"):
            self.assertNotIn(
                forbidden_other_case,
                p_calm,
                f"Cross-case noise leaked into calm7 prompt: {forbidden_other_case}",
            )

        # (ii) derma_u x T4-B x chi_pu_pu
        r_derma = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--case-id",
                "derma_u",
                "--vessel",
                "T4-B",
                "--ref-id",
                "chi_pu_pu",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r_derma.returncode, 0, r_derma.stderr)
        p_derma = r_derma.stdout
        for needle in (
            "肌管理発想",
            "美容液成分95%以上",
            "PDRN3種",
            "ブロー・ブラッシング併用時のイメージを含みます",
            "個人の感想であり効果効能を保証するものではありません",
            "T4-B",
            "rgb_flash",
            "@chi_pu_pu",
            "12秒",
        ):
            self.assertIn(needle, p_derma, f"Missing expected derma_u+T4-B+chi_pu_pu prompt token: {needle}")

        # (iii) calm7 x T4-B triggers Pharmaceutical Affairs safety fallback
        r_fb = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--case-id",
                "calm7",
                "--vessel",
                "T4-B",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r_fb.returncode, 0, r_fb.stderr)
        p_fb = r_fb.stdout
        self.assertIn("安全自動フォールバック", p_fb)
        self.assertIn("T4-A", p_fb)
        self.assertIn("話し言葉", p_fb)

        # (iv) --list-options --case-id senseware_whitemusk --vessel T1 --json
        r_list = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--list-options",
                "--case-id",
                "senseware_whitemusk",
                "--vessel",
                "T1",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r_list.returncode, 0, r_list.stderr)
        opts = json.loads(r_list.stdout)
        self.assertEqual(len(opts.get("cases", [])), 0)
        self.assertEqual(len(opts.get("formats", [])), 6)
        matched_refs = opts.get("reference_videos", [])
        self.assertGreaterEqual(len(matched_refs), 5)
        self.assertEqual(matched_refs[0]["format_code"], "T1")
        top3_ids = {x["id"] for x in matched_refs[:3]}
        self.assertTrue(
            top3_ids.intersection({"kai_mensbeauty", "asu_kurashi", "gadget_king01"}),
            f"Expected senseware T1 winners in top 3, got: {top3_ids}",
        )

        # (v) Legacy --ref-video URL auto-resolves catalog DNA & llms.txt stays <= 35,840 bytes
        r_url = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--product",
                "カームセブン",
                "--vessel",
                "T2",
                "--ref-video",
                "https://www.tiktok.com/@sana_bihada/video/7717223270948277511",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r_url.returncode, 0, r_url.stderr)
        self.assertIn("0.93", r_url.stdout)
        self.assertIn("スポイト", r_url.stdout)

        llms_bytes = len((DIST_DIR / "llms.txt").read_bytes())
        self.assertLessEqual(llms_bytes, 35840, f"dist/llms.txt exceeded 35,840 bytes: {llms_bytes}")

    def test_29_v181_strict_format_first_reference_video_selection(self) -> None:
        # 1. Per-format catalog richness & 100%-verified canonical additions
        cat_path = DIST_DIR / "data/prompt_selector_catalog.v1.json"
        self.assertTrue(cat_path.exists(), f"Missing generated catalog: {cat_path}")
        catalog = json.loads(cat_path.read_text(encoding="utf-8"))
        refs = catalog.get("reference_videos", [])
        self.assertGreaterEqual(len(refs), 42, f"Expected >=42 reference videos, got {len(refs)}")

        by_fmt: dict[str, list[dict]] = {}
        by_id: dict[str, dict] = {}
        for r in refs:
            by_fmt.setdefault(r["format_code"], []).append(r)
            by_id[r["id"]] = r
            self.assertNotIn("/photo/", str(r.get("url") or ""))

        for fmt in ("T1", "T2", "T3", "T4-A", "T4-B"):
            self.assertGreaterEqual(
                len(by_fmt.get(fmt, [])),
                5,
                f"Expected >=5 reference videos in format {fmt}, got {len(by_fmt.get(fmt, []))}",
            )

        self.assertIn("remi_chan_dermau", by_id)
        self.assertEqual(by_id["remi_chan_dermau"]["format_code"], "T4-B")
        self.assertEqual(by_id["remi_chan_dermau"]["video_id"], "7707562353516088583")
        self.assertEqual(int(by_id["remi_chan_dermau"]["views"]), 3089712)

        self.assertIn("m_kyna_silent", by_id)
        self.assertEqual(by_id["m_kyna_silent"]["format_code"], "T4-A")
        self.assertEqual(by_id["m_kyna_silent"]["video_id"], "7716558682258951444")

        self.assertIn("ai_kira0_kinui", by_id)
        self.assertEqual(by_id["ai_kira0_kinui"]["format_code"], "T4-A")
        self.assertEqual(by_id["ai_kira0_kinui"]["video_id"], "7718290396148665607")

        # 2. CLI --list-options --vessel <FMT> --json strictly returns ONLY videos of that format
        for fmt in ("T1", "T2", "T3", "T4-A", "T4-B"):
            res = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "prompt",
                    "--list-options",
                    "--vessel",
                    fmt,
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            out = json.loads(res.stdout)
            rv = out.get("reference_videos", [])
            self.assertGreaterEqual(len(rv), 5, f"CLI --list-options --vessel {fmt} returned <5 videos")
            wrong = [x for x in rv if x.get("format_code") != fmt]
            self.assertEqual(wrong, [], f"Cross-format leakage in CLI --vessel {fmt}: {wrong}")

        # 3. CLI calm7 x T4-B x --ref-id chi_pu_pu triggers safety fallback & replaces T4-B ref with safe T4-A ref
        r_fb = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--case-id",
                "calm7",
                "--vessel",
                "T4-B",
                "--ref-id",
                "chi_pu_pu",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(r_fb.returncode, 0, r_fb.stderr)
        self.assertIn("安全自動フォールバック", r_fb.stdout)
        self.assertIn("T4-A", r_fb.stdout)
        self.assertNotIn("@chi_pu_pu", r_fb.stdout, "T4-B ref @chi_pu_pu leaked into calm7 safety fallback prompt")
        t4a_handles = {f"@{r['handle']}" for r in by_fmt["T4-A"]}
        self.assertTrue(
            any(h in r_fb.stdout for h in t4a_handles),
            f"Expected a safe T4-A reference handle in fallback prompt, got:\n{r_fb.stdout}",
        )
        self.assertIn("[fallback]", r_fb.stderr)

        # 4. End-to-end Node vm DOM behavioral verification of real dist/index.html inline script
        node_e2e = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert');

const html = fs.readFileSync(process.argv[1], 'utf8');
const payloadMatch = html.match(/<script id="osPayload" type="application\/json">([\s\S]*?)<\/script>/);
assert.ok(payloadMatch, 'Missing #osPayload script tag');
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(scriptMatch, 'Missing main inline <script>');

function parseAttrs(raw) {
  const attrs = {};
  const re = /([a-zA-Z0-9_-]+)(?:="([^"]*)")?/g;
  let m;
  while ((m = re.exec(raw))) {
    attrs[m[1]] = m[2] !== undefined ? m[2] : '';
  }
  return attrs;
}

class MiniElement {
  constructor(tag, attrs = {}) {
    this.tagName = String(tag || 'div').toUpperCase();
    this.attrs = { ...attrs };
    this.id = attrs.id || '';
    this.value = attrs.value || '';
    this.checked = Object.prototype.hasOwnProperty.call(attrs, 'checked');
    this.hidden = Object.prototype.hasOwnProperty.call(attrs, 'hidden');
    this.open = false;
    this.textContent = '';
    this._innerHTML = '';
    this.style = {};
    this.options = [];
    this.files = [];
    this.children = [];
    this.listeners = {};
    this.width = 1080;
    this.height = 1920;
    this.classList = {
      _set: new Set(String(attrs.class || '').split(/\s+/).filter(Boolean)),
      add: (c) => this.classList._set.add(c),
      remove: (c) => this.classList._set.delete(c),
      contains: (c) => this.classList._set.has(c),
    };
  }
  getAttribute(k) {
    if (k === 'id') return this.id || null;
    if (k === 'value') return this.value;
    return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null;
  }
  setAttribute(k, v) {
    this.attrs[k] = String(v);
    if (k === 'id') this.id = String(v);
    if (k === 'value') this.value = String(v);
  }
  removeAttribute(k) {
    delete this.attrs[k];
  }
  addEventListener(type, fn) {
    (this.listeners[type] = this.listeners[type] || []).push(fn);
  }
  dispatch(type, ev = {}) {
    const evt = { target: this, preventDefault() {}, stopPropagation() {}, ...ev };
    for (const fn of (this.listeners[type] || []).slice()) fn(evt);
  }
  click() { this.dispatch('click'); }
  focus() {}
  scrollIntoView() {}
  appendChild(ch) { this.children.push(ch); return ch; }
  getContext() {
    return new Proxy({}, {
      get: (_t, prop) => {
        if (prop === 'measureText') return (s) => ({ width: String(s || '').length * 36 });
        if (prop === 'createLinearGradient') return () => ({ addColorStop() {} });
        return () => {};
      }
    });
  }
  set innerHTML(val) {
    this._innerHTML = String(val || '');
    this.children = [];
    const tagRe = /<(input|button|a|option)\b([^>]*)>/gi;
    let m;
    while ((m = tagRe.exec(this._innerHTML))) {
      const el = new MiniElement(m[1], parseAttrs(m[2]));
      this.children.push(el);
      if (el.id) elementsById.set(el.id, el);
    }
  }
  get innerHTML() { return this._innerHTML; }
  querySelectorAll(sel) {
    const out = [];
    for (const ch of this.children) {
      if (matchesSelector(ch, sel)) out.push(ch);
    }
    return out;
  }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}

function matchesSelector(el, sel) {
  let m;
  if ((m = sel.match(/^input\[name="([^"]+)"\]$/))) {
    return el.tagName === 'INPUT' && el.getAttribute('name') === m[1];
  }
  if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)\]$/))) {
    return el.getAttribute(m[1]) !== null;
  }
  if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)="([^"]+)"\]$/))) {
    return el.getAttribute(m[1]) === m[2];
  }
  if ((m = sel.match(/^\.([a-zA-Z0-9_-]+)\[([a-zA-Z0-9_-]+)\]$/))) {
    return el.classList.contains(m[1]) && el.getAttribute(m[2]) !== null;
  }
  return false;
}

const elementsById = new Map();
const docElements = [];
// Pre-populate static elements with IDs and key tab buttons from HTML
const staticTagRe = /<([a-zA-Z0-9]+)\b([^>]*?)\bid="([^"]+)"([^>]*)>/g;
let sm;
while ((sm = staticTagRe.exec(html))) {
  const attrs = parseAttrs(sm[2] + ' id="' + sm[3] + '" ' + sm[4]);
  const el = new MiniElement(sm[1], attrs);
  elementsById.set(el.id, el);
  docElements.push(el);
}
// Populate #osPayload textContent
const payloadEl = elementsById.get('osPayload') || new MiniElement('script', { id: 'osPayload' });
payloadEl.textContent = payloadMatch[1];
elementsById.set('osPayload', payloadEl);

// Populate static data-ref-tab & data-mode buttons
for (const re of [/<button\b([^>]*data-ref-tab=[^>]*)>/g, /<button\b([^>]*data-mode=[^>]*)>/g]) {
  let bm;
  while ((bm = re.exec(html))) {
    const attrs = parseAttrs(bm[1]);
    const el = (attrs.id && elementsById.get(attrs.id)) || new MiniElement('button', attrs);
    if (!docElements.includes(el)) docElements.push(el);
  }
}

function getOrCreateById(id) {
  if (!elementsById.has(id)) {
    const el = new MiniElement('div', { id });
    elementsById.set(id, el);
    docElements.push(el);
  }
  return elementsById.get(id);
}

// Seed default values matching HTML defaults
getOrCreateById('selPdcaChannel').value = 'screenshot_auto';
getOrCreateById('selPersona').value = 'auto_persona';
getOrCreateById('selAudio').value = 'auto_best';
getOrCreateById('selVideoStyle').value = 'auto_mix';
getOrCreateById('chkClimaxFirst').checked = true;
getOrCreateById('finisherSpeed').value = '1.0';
getOrCreateById('finisherFontPreset').value = 'rounded_black';

const documentMock = {
  documentElement: new MiniElement('html'),
  body: new MiniElement('body'),
  getElementById: (id) => getOrCreateById(id),
  querySelectorAll: (sel) => {
    const out = [];
    for (const el of docElements) {
      if (matchesSelector(el, sel)) out.push(el);
    }
    for (const el of elementsById.values()) {
      for (const ch of el.children) {
        if (matchesSelector(ch, sel) && !out.includes(ch)) out.push(ch);
      }
    }
    return out;
  },
  querySelector: (sel) => documentMock.querySelectorAll(sel)[0] || null,
  createElement: (tag) => new MiniElement(tag),
  createRange: () => ({ selectNodeContents() {} }),
  fonts: { ready: Promise.resolve(), load: () => Promise.resolve() },
};

const windowMock = {
  location: { search: '', hash: '', href: 'https://example.test/' },
  addEventListener() {},
  getSelection: () => ({ removeAllRanges() {}, addRange() {} }),
  getComputedStyle: () => ({ getPropertyValue: () => '' }),
};

const sandbox = {
  document: documentMock,
  window: windowMock,
  getComputedStyle: windowMock.getComputedStyle,
  navigator: { clipboard: { writeText: () => Promise.resolve() } },
  history: { replaceState() {} },
  URL,
  URLSearchParams,
  console,
  Math,
  Date,
  JSON,
  Set,
  Map,
  RegExp,
  Number,
  String,
  Boolean,
  Array,
  Object,
  Promise,
  setTimeout: () => 0,
  clearTimeout: () => {},
  requestAnimationFrame: () => 0,
  cancelAnimationFrame: () => {},
  Image: class { set src(_v) {} },
};

vm.runInNewContext(scriptMatch[1], sandbox);

const catalog = JSON.parse(payloadMatch[1]).selectorCatalog;
const refById = new Map(catalog.reference_videos.map((r) => [r.id, r]));
const fmtByCode = new Map(catalog.formats.map((f) => [f.code, f]));

function getCheckedFormatRadio() {
  const radios = getOrCreateById('formatRadioCards').querySelectorAll('input[name="videoFormatChoice"]');
  return radios.find((r) => r.checked) || null;
}

function getRenderedVideoIds() {
  const radios = getOrCreateById('step1RefVideoList').querySelectorAll('input[name="step1RefChoice"]');
  return radios.map((r) => r.value).filter((v) => v !== '__AUTO__' && v !== '__NONE__');
}

function selectFormat(code) {
  const radios = getOrCreateById('formatRadioCards').querySelectorAll('input[name="videoFormatChoice"]');
  const target = radios.find((r) => r.value === code);
  assert.ok(target, `Format radio ${code} not found`);
  radios.forEach((r) => { r.checked = (r === target); });
  target.dispatch('change');
}

function selectRefVideo(refId) {
  const radios = getOrCreateById('step1RefVideoList').querySelectorAll('input[name="step1RefChoice"]');
  const target = radios.find((r) => r.value === refId);
  assert.ok(target, `Ref radio ${refId} not found`);
  radios.forEach((r) => { r.checked = (r === target); });
  target.dispatch('change');
}

// Check 1: Initial #formatRadioCards has T2 checked and #step1RefVideoList contains ONLY T2 videos
const initFmt = getCheckedFormatRadio();
assert.ok(initFmt, 'No initial format radio checked');
assert.strictEqual(initFmt.value, 'T2', `Expected initial format T2, got ${initFmt.value}`);
const initRefIds = getRenderedVideoIds();
assert.ok(initRefIds.length >= 5, `Expected >=5 initial T2 videos, got ${initRefIds.length}`);
for (const rid of initRefIds) {
  assert.strictEqual(refById.get(rid).format_code, 'T2', `Non-T2 video leaked on initial render: ${rid}`);
}

// Check 0 (OSS v20.0): Initial #driveProductPills MUST have 0 unregistered [data-drive-key] product buttons
assert.strictEqual(
  getOrCreateById('driveProductPills').querySelectorAll('[data-drive-key]').length,
  0,
  'Initial load must have 0 unregistered product pills'
);

// Check 4 first (before pinning format!): register user haircare case via UI, then clicking its pill auto-selects T4-B & shows @remi...chan (309万再生)
getOrCreateById('openAddCaseBtn').click();
getOrCreateById('inpCaseName').value = 'マイヘアケアA';
getOrCreateById('selCaseCategory').value = 'ヘアケア';
getOrCreateById('selCaseBeforeAfter').value = 'yes';
getOrCreateById('inpCaseFacts').value = 'ドライヤー後に毛先までまとまる';
getOrCreateById('inpCaseNg').value = '髪質改善, うねりが治る';
getOrCreateById('inpCaseDriveUrl').value = 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWx/view';
getOrCreateById('saveCaseBtn').click();

const userHairBtn = getOrCreateById('driveProductPills').querySelectorAll('[data-drive-key]')[0];
assert.ok(userHairBtn, 'Missing newly registered user haircare pill');
// Re-select via clear + pill click before pinning format
getOrCreateById('clearRefBtn').click();
userHairBtn.click();
assert.strictEqual(getCheckedFormatRadio().value, 'T4-B', 'Clicking before_after=yes haircare case before pinning format must auto-select T4-B');
const dermaRefIds = getRenderedVideoIds();
assert.ok(dermaRefIds.includes('remi_chan_dermau'), 'T4-B list must include remi_chan_dermau (@remi...chan)');
assert.ok(getOrCreateById('step1RefVideoList').innerHTML.includes('309.0万再生'), 'T4-B list must display 309万再生 badge for @remi...chan');
for (const rid of dermaRefIds) {
  assert.strictEqual(refById.get(rid).format_code, 'T4-B', `Non-T4-B video leaked after user haircare click: ${rid}`);
}

// Reset back to clean state for Checks 2 & 3
getOrCreateById('clearRefBtn').click();
assert.strictEqual(getCheckedFormatRadio().value, 'T2', 'clearRefBtn must reset format to T2');

// Check 2: Clicking each concrete format radio updates #axis3Heading & renders 100% same-format cards
for (const code of ['T1', 'T2', 'T3', 'T4-A', 'T4-B']) {
  selectFormat(code);
  const expectedCount = catalog.reference_videos.filter((r) => r.format_code === code).length;
  const heading = getOrCreateById('axis3Heading').textContent;
  assert.ok(heading.includes(fmtByCode.get(code).ui_code), `Heading missing format ui_code for ${code}: ${heading}`);
  assert.ok(heading.includes(`${expectedCount}本`), `Heading missing count ${expectedCount}本 for ${code}: ${heading}`);
  const ids = getRenderedVideoIds();
  assert.ok(ids.length >= 5, `Expected >=5 rendered cards for ${code}, got ${ids.length}`);
  for (const rid of ids) {
    assert.strictEqual(refById.get(rid).format_code, code, `Cross-format leak in ${code}: ${rid}`);
  }
}

// Check 3: Selecting T1 video asu_kurashi then switching to T3 resets selection to T3 __AUTO__ & purges @asu_kurashi from prompt
selectFormat('T1');
selectRefVideo('asu_kurashi');
assert.ok(getOrCreateById('step1PromptPreview').textContent.includes('@asu_kurashi'), 'Prompt should contain @asu_kurashi when selected in T1');
selectFormat('T3');
const t3CheckedRef = getOrCreateById('step1RefVideoList').querySelectorAll('input[name="step1RefChoice"]').find((r) => r.checked);
assert.ok(t3CheckedRef && t3CheckedRef.value === '__AUTO__', `Expected T3 ref to reset to __AUTO__, got ${t3CheckedRef && t3CheckedRef.value}`);
const t3Prompt = getOrCreateById('step1PromptPreview').textContent;
assert.ok(!t3Prompt.includes('@asu_kurashi'), 'Stale T1 ref @asu_kurashi leaked into T3 prompt');
assert.ok(t3Prompt.includes('@hachimichi59') || t3Prompt.includes('@kotorin___'), 'T3 prompt should reference a T3 winner (@hachimichi59 or @kotorin___)');

// Check 5: AUTO mode shows quick-pick buttons and zero mixed video radio cards; clicking T4-A opens T4-A list
selectFormat('AUTO');
assert.strictEqual(getRenderedVideoIds().length, 0, 'AUTO mode must not render mixed cross-format reference radio cards');
const pickT4aBtn = getOrCreateById('step1RefVideoList').querySelectorAll('[data-pick-format]').find((b) => b.getAttribute('data-pick-format') === 'T4-A');
assert.ok(pickT4aBtn, 'AUTO mode must provide quick format pick button for T4-A');
pickT4aBtn.click();
assert.strictEqual(getCheckedFormatRadio().value, 'T4-A', 'Quick-pick button must switch 1-2 to T4-A');
for (const rid of getRenderedVideoIds()) {
  assert.strictEqual(refById.get(rid).format_code, 'T4-A', `Non-T4-A video after quick-pick: ${rid}`);
}

console.log('E2E_STRICT_FORMAT_FIRST_OK');
"""
        proc = subprocess.run(
            ["node", "-e", node_e2e, str(DIST_DIR / "index.html")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Node E2E failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("E2E_STRICT_FORMAT_FIRST_OK", proc.stdout)

        # 5. Zero banned beginner jargon before #adminDisclosure & dist/llms.txt <= 35,840 bytes
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        beginner_html = html.split('id="adminDisclosure"', 1)[0]
        beginner_jargon = (
            "MOL", "MOA", "EX-005", "EX-007", "EX-011", "PAYOFF", "CHOOSE",
            "Foley", "POV", "Monid", "JSON", "CTA", "CTR", "オーガニック", "AI肌変化BA", "商材",
        )
        for j in beginner_jargon:
            self.assertNotIn(j, beginner_html, f"Beginner jargon '{j}' leaked before #adminDisclosure")
        self.assertIsNone(re.search(r"\bBA\b|肌変化BA", beginner_html), "BA leaked before #adminDisclosure")

        llms_bytes = len((DIST_DIR / "llms.txt").read_bytes())
        self.assertLessEqual(llms_bytes, 35840, f"dist/llms.txt exceeded 35,840 bytes: {llms_bytes}")

    def test_30_v182_interrogate_bugfix_regressions(self) -> None:
        import importlib.util
        import io
        import os
        import shutil
        from unittest import mock
        from PIL import Image

        def _load_mod(name: str, path: Path):
            spec = importlib.util.spec_from_file_location(name, path)
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod

        studio = _load_mod("muse_studio_v182", MUSE_STUDIO_CLI)
        fin = _load_mod("muse_vm_finisher_v182", MUSE_VM_FINISHER)
        sync_drive = _load_mod("sync_drive_assets_v182", REPO_ROOT / "content/scripts/sync_drive_assets.py")
        build_cat = _load_mod("build_selector_catalog_v182", REPO_ROOT / "content/scripts/build_selector_catalog.py")

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)

            def _preflight(plan_dict: dict, video_path: Path | None = None, require_cr: bool = False) -> dict:
                p = td / "plan_v182.json"
                p.write_text(json.dumps(plan_dict, ensure_ascii=False), encoding="utf-8")
                return studio.run_preflight(p, video_path=video_path, require_cross_review=require_cr)

            # 1. Unified case rules for derma_u & tymo_curl (audit, preflight, cross-review packet, required legal_note)
            for cid, bad_term in (("derma_u", "髪質改善"), ("tymo_curl", "絶対に火傷しない")):
                r_aud = subprocess.run(
                    [sys.executable, str(MUSE_STUDIO_CLI), "audit", "--case-id", cid, "--text", bad_term],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(r_aud.returncode, 2, f"audit must reject {cid}/{bad_term}: {r_aud.stdout}")
                self.assertEqual(json.loads(r_aud.stdout)["status"], "BLOCKED_OUTER_LOCK")

                pf_bad = _preflight(
                    {
                        "case_id": cid,
                        "format": "T2",
                        "cta_arrow_from_beat": 1,
                        "subtitles": [{"text": bad_term, "start": 0.0, "end": 1.0}],
                        "clip_trims": [{"clip": 0, "start": 0.0, "end": 1.0}],
                    }
                )
                self.assertEqual(pf_bad["status"], "REJECTED")
                g1_blob = "\n".join(pf_bad["gates"]["gate_1_compliance"]["errors"])
                self.assertIn(bad_term, g1_blob)
                self.assertIn("必須注記欠落", g1_blob)

                pkt = studio.build_cross_review_packet(case_id=cid)
                self.assertIn(bad_term, pkt["ng_boundaries"]["banned_terms"])

            # 2. Strict boolean offer_verified, newline-split, legal_note, and resolved TTS compliance bypasses
            base_plan = {
                "format": "T2",
                "cta_arrow_from_beat": 1,
                "subtitles": [{"text": "きょう", "start": 0.0, "end": 1.0}],
                "clip_trims": [{"clip": 0, "start": 0.0, "end": 1.0}],
            }
            for override in (
                {"caption": "半額", "offer_verified": "false"},
                {"subtitles": [{"text": "治\nる", "start": 0.0, "end": 1.0}]},
                {"legal_note": "治る"},
                {"tts_pronunciations": {"きょう": "治る"}},
            ):
                pf_res = _preflight({**base_plan, **override})
                self.assertEqual(pf_res["status"], "REJECTED", f"Gate 1 must reject {override}")
                self.assertFalse(pf_res["gates"]["gate_1_compliance"]["passed"])

            # 3. Half-width katakana mora normalization -> 32 moras in 1.0s -> REJECTED by Gate 4
            self.assertEqual(studio.estimate_japanese_mora_count("ｶﾀｶﾅ" * 8), 32)
            pf_hw = _preflight(
                {
                    **base_plan,
                    "subtitles": [{"text": "テスト", "tts_text": "ｶﾀｶﾅ" * 8, "start": 0.0, "end": 1.0}],
                }
            )
            self.assertEqual(pf_hw["status"], "REJECTED")
            self.assertEqual(pf_hw["gates"]["gate_4_shot_pacing"]["estimated_total_moras"], 32)
            self.assertFalse(pf_hw["gates"]["gate_4_shot_pacing"]["passed"])

            # 4. _find_catalog_ref 44/44 with ?lang=ja-JP, exact id m_kyna, and calm7 BA ref blocking on AUTO/T2/T4-B
            cat = studio._load_selector_catalog()
            all_refs = cat["reference_videos"]
            self.assertGreaterEqual(len(all_refs), 44)
            mismatches = [
                r["id"]
                for r in all_refs
                if (studio._find_catalog_ref(cat, r["url"] + "?lang=ja-JP") or {}).get("video_id") != r["video_id"]
            ]
            self.assertEqual(mismatches, [], f"?lang=ja-JP mismatches: {mismatches}")
            mk = studio._find_catalog_ref(cat, "m_kyna")
            self.assertIsNotNone(mk)
            self.assertEqual(mk["video_id"], "7711908340363758868")

            for vessel in ("AUTO", "T2", "T4-B"):
                r_ba = subprocess.run(
                    [
                        sys.executable,
                        str(MUSE_STUDIO_CLI),
                        "prompt",
                        "--case-id",
                        "calm7",
                        "--vessel",
                        vessel,
                        "--ref-id",
                        "chi_pu_pu",
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertNotIn("@chi_pu_pu", r_ba.stdout, f"T4-B ref leaked for calm7+{vessel}")
                self.assertNotIn("Before超接写＋中央😢", r_ba.stdout)
                self.assertIn("[fallback]", r_ba.stderr)

            # Prompt contract consistency (--no-climax-first & T4-B) & PDCA early-cliff
            r_nocx = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "prompt", "--case-id", "tymo_curl", "--vessel", "T2", "--no-climax-first"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("whip_flash は不要", r_nocx.stdout)
            self.assertIn("各ビートに start / end", r_nocx.stdout)
            r_t4b = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "prompt", "--case-id", "tymo_curl", "--vessel", "T4-B"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("2.0〜2.5秒刻み", r_t4b.stdout)
            self.assertNotIn("0.9〜1.5秒刻み", r_t4b.stdout)
            pdca_code, _, _ = studio.diagnose_48h(10000, 0, None, 1.0, None, "organic", "unknown")
            self.assertEqual(pdca_code, "HOOK_SWAP_3")

            # 5. Gate 6 beat validation, empty skeleton rejection, non-BA calm7 T4-B rejection, Gate 5 protected_shots_verified & stripped receipt
            self.assertEqual(_preflight({"format": "T4-B"})["status"], "REJECTED")
            self.assertEqual(_preflight({"cta_arrow_from_beat": 1})["status"], "REJECTED")
            self.assertEqual(
                _preflight(
                    {
                        "format": "T4-B",
                        "case_id": "calm7",
                        "clip_trims": [{"clip": 0, "start": i * 2, "end": i * 2 + 2, "transition": "rgb_flash" if i == 2 else ""} for i in range(6)],
                    }
                )["status"],
                "REJECTED",
            )
            ok_no_vid = _preflight(base_plan)
            self.assertEqual(ok_no_vid["status"], "PASS")
            self.assertEqual(ok_no_vid["publish_readiness"], "PLAN_PREFLIGHT_ONLY_NO_VIDEO")

            # Untimed subtitles in preflight synthesize timings from clip_trims (no 0.0s bypass)
            pf_untimed = _preflight(
                {
                    "format": "T2",
                    "cta_arrow_from_beat": 1,
                    "jet_cut": True,
                    "subtitles": [{"text": "ここ"}, {"text": "そこ"}],
                    "clip_sources": [{"clip": 0, "label": "手なし 静止物撮り"}],
                    "clip_trims": [{"clip": 0, "start": 0, "end": 4}, {"clip": 0, "start": 0, "end": 4}],
                }
            )
            self.assertEqual(pf_untimed["status"], "REJECTED")
            self.assertFalse(pf_untimed["gates"]["gate_3_virality_and_antiflop"]["passed"])
            self.assertEqual(pf_untimed["gates"]["gate_4_shot_pacing"]["max_shot_sec"], 4.0)

            c7_plan = json.loads((REPO_ROOT / "workspace/work/calm7_v16_center_t2_plan.json").read_text(encoding="utf-8"))
            c7_plan["layout_version"] = 17
            for bad_beat in ("999", 0, -1, True):
                p_copy = json.loads(json.dumps(c7_plan, ensure_ascii=False))
                p_copy["cross_review"]["preserved_spikes"][0]["beat"] = bad_beat
                pf_cr = _preflight(p_copy, require_cr=True)
                self.assertEqual(pf_cr["status"], "REJECTED", f"Gate 6 must reject beat={bad_beat!r}")
                self.assertFalse(pf_cr["gates"]["gate_6_cross_review"]["passed"])

            # 6. Finisher untimed subtitles, pre-split cta_arrow_from_beat, Gate 5 protected_shots_verified + incomplete receipt, hybrid reserved guard, frame_sheet stale PNG
            ffmpeg_bin = fin.find_ffmpeg_binary()
            self.assertTrue(bool(ffmpeg_bin), "ffmpeg required for v18.2 regression test")
            tiny_mp4 = td / "tiny.mp4"
            subprocess.run(
                [ffmpeg_bin, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=5", "-c:v", "libx264", str(tiny_mp4)],
                check=True,
            )
            tiny_info = [fin.probe_clip_info(tiny_mp4)]

            # 6a. Untimed subtitles synthesize timings and emit sub_00..02 PNGs
            untimed_plan = fin.apply_v16_layout(
                {
                    "format": "T4-A",
                    "layout_version": 17,
                    "clip_trims": [{"clip": 0, "start": i, "end": i + 1} for i in range(3)],
                    "subtitles": [{"text": t, "position": "center"} for t in ("ここ", "そこ", "あそこ")],
                    "cta_arrow_from_beat": 3,
                }
            )
            cmd_u, ovs_u = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[tiny_mp4],
                plan=untimed_plan,
                work_dir=td / "untimed_w",
                out_video=td / "untimed.mp4",
                clip_infos=tiny_info,
                ffmpeg_bin=ffmpeg_bin,
            )
            ov_names = [p.name for p in ovs_u]
            self.assertEqual(ov_names, ["sub_00.png", "sub_01.png", "sub_02.png", "cta_arrow.png"])
            self.assertIn("between(t,2.000,3.500)", cmd_u[cmd_u.index("-filter_complex") + 1])

            # 6b. Pre-split cta_arrow_from_beat stays at Beat 2 (2.2s) even when Beat 1 splits
            split_plan = fin.apply_v16_layout(
                {
                    "format": "T2",
                    "speed": 1.0,
                    "jet_cut": True,
                    "cta_arrow_from_beat": 2,
                    "clip_trims": [{"clip": 0, "start": 0, "end": 4}],
                    "subtitles": [
                        {"text": "試したら\nよかった", "start": 0.0, "end": 2.2},
                        {"text": "左下から", "start": 2.2, "end": 4.0},
                    ],
                }
            )
            cmd_sp, ovs_sp = fin.generate_overlays_and_ffmpeg_cmd(
                clips=[tiny_mp4],
                plan=split_plan,
                work_dir=td / "split_w",
                out_video=td / "split.mp4",
                clip_infos=tiny_info,
                ffmpeg_bin=ffmpeg_bin,
            )
            self.assertEqual(len(ovs_sp), 4)
            self.assertIn("between(t,2.200,4.500)", cmd_sp[cmd_sp.index("-filter_complex") + 1])

            # 6c. Gate 5 rejects covered=False protected_shots_verified & stripped receipt
            prot_plan = {
                "format": "T2",
                "speed": 1.0,
                "layout_version": 17,
                "cta_arrow_from_beat": 1,
                "clip_trims": [{"clip": 0, "start": 0, "end": 1, "protected_source": {"start": 2, "end": 3, "min_frames": 45}}],
                "subtitles": [{"text": "これ", "start": 0.0, "end": 1.0}],
            }
            prot_plan_path = td / "prot_plan.json"
            prot_plan_path.write_text(json.dumps(prot_plan, ensure_ascii=False), encoding="utf-8")
            prot_mp4 = td / "prot.mp4"
            r_prot = subprocess.run(
                [sys.executable, str(MUSE_VM_FINISHER), "--plan", str(prot_plan_path), "--clips", str(tiny_mp4), "--out", str(prot_mp4)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_prot.returncode, 0, r_prot.stderr)
            pf_prot = studio.run_preflight(prot_plan_path, video_path=prot_mp4)
            self.assertEqual(pf_prot["status"], "REJECTED")
            self.assertIn("ピーク着地保護欠落", "\n".join(pf_prot["failures"]))

            rec_path = Path(f"{prot_mp4}.render_receipt.json")
            rec_data = json.loads(rec_path.read_text(encoding="utf-8"))
            rec_data["protected_shots_verified"][0]["covered"] = True
            for k in ("shot_durations_sec", "effective_voice_speed", "position_jump_count", "blank_transition_frames"):
                rec_data.pop(k, None)
            rec_path.write_text(json.dumps(rec_data, ensure_ascii=False), encoding="utf-8")
            pf_inc = studio.run_preflight(prot_plan_path, video_path=prot_mp4)
            self.assertEqual(pf_inc["status"], "REJECTED")
            self.assertIn("レンダー証跡欠損", "\n".join(pf_inc["failures"]))

            # 6d. Hybrid clip resolver reserves Drive files and refuses to put real.mp4 into muse_video slot
            real_mp4 = td / "real.mp4"
            shutil.copyfile(tiny_mp4, real_mp4)
            hyb_plan = {
                "clip_sources": [
                    {"clip": 0, "kind": "muse_video"},
                    {"clip": 1, "kind": "drive", "drive_id": "example_id_123456", "file": "real.mp4"},
                ]
            }
            with self.assertRaises(FileNotFoundError):
                fin.resolve_hybrid_clip_inputs(hyb_plan, [str(real_mp4)], [], td, True)

            # 6e. frame_sheet --extract-ref retries cleanly on 1fps video & never returns stale pre-existing PNG
            slow_mp4 = td / "slow.mp4"
            subprocess.run(
                [ffmpeg_bin, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=1:d=2", str(slow_mp4)],
                check=True,
            )
            stale_png = td / "reuse.png"
            Image.new("RGB", (20, 10), "red").save(stale_png)
            r_ref = subprocess.run(
                [sys.executable, str(REPO_ROOT / "content/scripts/frame_sheet.py"), "--extract-ref", str(slow_mp4), "--at", "1.5", "--out", str(stale_png)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(r_ref.returncode, 0, r_ref.stderr)
            self.assertEqual(json.loads(r_ref.stdout)["size"], [320, 180])

            # 7. Sync resilience & catalog determinism
            sync_root = td / "sync_test"
            sync_script = sync_root / "content/scripts/sync_winning_db.py"
            sync_script.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO_ROOT / "content/scripts/sync_winning_db.py", sync_script)
            bm_dst = sync_root / "content/data/win_loss_benchmarks.v1.json"
            bm_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO_ROOT / "content/data/win_loss_benchmarks.v1.json", bm_dst)
            before_mined = json.loads(bm_dst.read_text(encoding="utf-8"))["dataset_stats"]["total_records_mined"]
            empty_home = td / "empty_home"
            empty_home.mkdir(exist_ok=True)
            subprocess.run(
                [sys.executable, str(sync_script), "--if-source-exists", "--benchmarks-only"],
                env={**os.environ, "HOME": str(empty_home)},
                check=True,
            )
            self.assertEqual(json.loads(bm_dst.read_text(encoding="utf-8"))["dataset_stats"]["total_records_mined"], before_mined)

            bm_hair = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "benchmark", "--category", "haircare_appliance", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            hair_winners = json.loads(bm_hair.stdout)["top_winners"]
            self.assertGreaterEqual(len(hair_winners), 2)
            self.assertTrue(all(int(w["views"]) >= 100000 for w in hair_winners), f"<100k winner leaked: {hair_winners}")

            drive_dst = td / "drive.json"
            drive_dst.write_text(
                json.dumps(
                    {
                        "schema": "tiktok_shop_ai_os.drive_assets_live.v1",
                        "usable_products": [{"product_key": "existing_user_case", "display_name": "既存案件"}],
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            root_html = '<div class="flip-entry" id="entry-item"><a href="/folders/item"><div class="flip-entry-title">商品</div>'
            with (
                mock.patch.object(sync_drive, "ASSETS_INDEX_MD_PATH", td / "assets.md"),
                mock.patch.object(
                    sync_drive.urllib.request,
                    "urlopen",
                    side_effect=[io.BytesIO(root_html.encode()), io.BytesIO(b"<html>Sign in</html>")],
                ),
                mock.patch.object(
                    sys,
                    "argv",
                    ["sync_drive_assets.py", "--folder-id", "dummy_public_folder", "--out", str(drive_dst), "--if-offline-keep"],
                ),
            ):
                self.assertEqual(sync_drive.main(), 0)
            self.assertEqual(len(json.loads(drive_dst.read_text(encoding="utf-8"))["usable_products"]), 1)

            # build_selector_catalog determinism without workspace/ (OSS default: 0 pre-registered cases, >=44 refs)
            with mock.patch.object(build_cat, "DERMAU_PLAN_PATH", td / "absent.json"):
                ci_cat = build_cat.build_catalog(ai_watched_path=td / "absent.jsonl")
            self.assertEqual(ci_cat["cases"], [])
            self.assertGreaterEqual(len(ci_cat["reference_videos"]), 44)

        # 8. Browser JS (dist/index.html) Node vm security & finisher state hygiene verification
        node_v182 = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert');

const html = fs.readFileSync(process.argv[1], 'utf8');
const payloadMatch = html.match(/<script id="osPayload" type="application\/json">([\s\S]*?)<\/script>/);
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(payloadMatch && scriptMatch);

function parseAttrs(raw) {
  const attrs = {};
  const re = /([a-zA-Z0-9_-]+)(?:="([^"]*)")?/g;
  let m;
  while ((m = re.exec(raw))) attrs[m[1]] = m[2] !== undefined ? m[2] : '';
  return attrs;
}

function runWithSearch(searchStr) {
  const elementsById = new Map();
  const docElements = [];
  class El {
    constructor(tag, attrs = {}) {
      this.tagName = String(tag || 'div').toUpperCase();
      this.attrs = { ...attrs };
      this.id = attrs.id || '';
      this.value = attrs.value || '';
      this.href = attrs.href || '';
      this.checked = Object.prototype.hasOwnProperty.call(attrs, 'checked');
      this.hidden = Object.prototype.hasOwnProperty.call(attrs, 'hidden');
      this.open = false;
      this.textContent = '';
      this._innerHTML = '';
      this.style = {};
      this.options = [];
      this.files = [];
      this.children = [];
      this.listeners = {};
      this.width = 1080;
      this.height = 1920;
      this.classList = {
        _set: new Set(String(attrs.class || '').split(/\s+/).filter(Boolean)),
        add: (c) => this.classList._set.add(c),
        remove: (c) => this.classList._set.delete(c),
        contains: (c) => this.classList._set.has(c),
      };
    }
    getAttribute(k) {
      if (k === 'id') return this.id || null;
      if (k === 'value') return this.value;
      return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null;
    }
    setAttribute(k, v) { this.attrs[k] = String(v); if (k === 'id') this.id = String(v); if (k === 'value') this.value = String(v); }
    removeAttribute(k) { delete this.attrs[k]; }
    addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
    dispatch(type, ev = {}) {
      const evt = { target: this, preventDefault() {}, stopPropagation() {}, ...ev };
      for (const fn of (this.listeners[type] || []).slice()) fn(evt);
    }
    click() { this.dispatch('click'); }
    focus() {}
    scrollIntoView() {}
    appendChild(ch) { this.children.push(ch); return ch; }
    getContext() {
      return new Proxy({}, {
        get: (_t, prop) => {
          if (prop === 'measureText') return (s) => ({ width: String(s || '').length * 36 });
          if (prop === 'createLinearGradient') return () => ({ addColorStop() {} });
          return () => {};
        }
      });
    }
    set innerHTML(val) {
      this._innerHTML = String(val || '');
      this.children = [];
      const tagRe = /<(input|button|a|option)\b([^>]*)>/gi;
      let m;
      while ((m = tagRe.exec(this._innerHTML))) {
        const el = new El(m[1], parseAttrs(m[2]));
        this.children.push(el);
        if (el.id) elementsById.set(el.id, el);
      }
    }
    get innerHTML() { return this._innerHTML; }
    querySelectorAll(sel) {
      const out = [];
      for (const ch of this.children) if (matchSel(ch, sel)) out.push(ch);
      return out;
    }
    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  }
  function matchSel(el, sel) {
    let m;
    if ((m = sel.match(/^input\[name="([^"]+)"\]$/))) return el.tagName === 'INPUT' && el.getAttribute('name') === m[1];
    if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)\]$/))) return el.getAttribute(m[1]) !== null;
    if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)="([^"]+)"\]$/))) return el.getAttribute(m[1]) === m[2];
    if ((m = sel.match(/^\.([a-zA-Z0-9_-]+)\[([a-zA-Z0-9_-]+)\]$/))) return el.classList.contains(m[1]) && el.getAttribute(m[2]) !== null;
    return false;
  }
  const staticTagRe = /<([a-zA-Z0-9]+)\b([^>]*?)\bid="([^"]+)"([^>]*)>/g;
  let sm;
  while ((sm = staticTagRe.exec(html))) {
    const attrs = parseAttrs(sm[2] + ' id="' + sm[3] + '" ' + sm[4]);
    const el = new El(sm[1], attrs);
    elementsById.set(el.id, el);
    docElements.push(el);
  }
  const getEl = (id) => {
    if (!elementsById.has(id)) { const el = new El('div', { id }); elementsById.set(id, el); docElements.push(el); }
    return elementsById.get(id);
  };
  getEl('osPayload').textContent = payloadMatch[1];
  for (const re of [/<button\b([^>]*data-ref-tab=[^>]*)>/g, /<button\b([^>]*data-mode=[^>]*)>/g]) {
    let bm;
    while ((bm = re.exec(html))) {
      const attrs = parseAttrs(bm[1]);
      const el = (attrs.id && elementsById.get(attrs.id)) || new El('button', attrs);
      if (!docElements.includes(el)) docElements.push(el);
    }
  }
  getEl('selPdcaChannel').value = 'screenshot_auto';
  getEl('selPersona').value = 'auto_persona';
  getEl('selAudio').value = 'auto_best';
  getEl('selVideoStyle').value = 'auto_mix';
  getEl('chkClimaxFirst').checked = true;
  const spEl = getEl('inpSpeed');
  spEl.options = [{ value: '1.0' }, { value: '1.15' }, { value: '1.2' }];
  spEl.value = '1.15';
  getEl('inpTrimTail').value = '0.45';
  getEl('selBurnSubs').value = 'yes';
  getEl('inpArrowSec').value = '14.5';

  const documentMock = {
    documentElement: new El('html'),
    body: new El('body'),
    getElementById: getEl,
    querySelectorAll: (sel) => {
      const out = [];
      for (const el of docElements) if (matchSel(el, sel)) out.push(el);
      for (const el of elementsById.values()) for (const ch of el.children) if (matchSel(ch, sel) && !out.includes(ch)) out.push(ch);
      return out;
    },
    querySelector: (sel) => documentMock.querySelectorAll(sel)[0] || null,
    createElement: (tag) => new El(tag),
    createRange: () => ({ selectNodeContents() {} }),
    fonts: { ready: Promise.resolve(), load: () => Promise.resolve() },
  };
  const windowMock = {
    location: { search: searchStr, hash: '', href: 'https://example.test/' + searchStr },
    addEventListener() {},
    getSelection: () => ({ removeAllRanges() {}, addRange() {} }),
    getComputedStyle: () => ({ getPropertyValue: () => '' }),
  };
  const sandbox = {
    document: documentMock,
    window: windowMock,
    getComputedStyle: windowMock.getComputedStyle,
    navigator: { clipboard: { writeText: () => Promise.resolve() } },
    history: { replaceState() {} },
    URL, URLSearchParams, console, Math, Date, JSON, Set, Map, RegExp, Number, String, Boolean, Array, Object, Promise,
    setTimeout: () => 0, clearTimeout: () => {}, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {},
    Image: class { set src(_v) {} },
  };
  vm.runInNewContext(scriptMatch[1], sandbox);
  return { getEl, sandbox };
}

// 1. ?space= hostname spoofing blocked; genuine meta.ai accepted
for (const badSpace of ['https://evilmeta.ai/login', 'https://notmeta.com/x']) {
  const { getEl } = runWithSearch('?space=' + encodeURIComponent(badSpace));
  assert.strictEqual(getEl('openSharedSpaceLink').hidden, true, `Must reject spoofed space: ${badSpace}`);
}
{
  const { getEl } = runWithSearch('?space=' + encodeURIComponent('https://www.meta.ai/space/123'));
  assert.strictEqual(getEl('openSharedSpaceLink').hidden, false, 'Must accept genuine www.meta.ai space');
  assert.strictEqual(getEl('openSharedSpaceLink').href, 'https://www.meta.ai/space/123');
}

const { getEl } = runWithSearch('');

// 2. Register a user case first; matchDriveProductByInput must NOT hijack generic nouns, 1-char inputs, or Amazon ASIN URLs
getEl('openAddCaseBtn').click();
getEl('inpCaseName').value = 'マイ独自セラム';
getEl('selCaseCategory').value = 'スキンケア・美容液';
getEl('selCaseBeforeAfter').value = 'no';
getEl('saveCaseBtn').click();
getEl('clearRefBtn').click();

for (const customInput of ['香水', 'シャンプー', '7', 'c', 'https://www.amazon.co.jp/dp/B0SAMPLE123']) {
  getEl('inpProduct').value = customInput;
  getEl('inpProduct').dispatch('input');
  assert.strictEqual(getEl('driveSelectedCard').hidden, true, `False Drive hijack for input: ${customInput}`);
}
for (const realInput of ['マイ独自セラム']) {
  getEl('inpProduct').value = realInput;
  getEl('inpProduct').dispatch('input');
  assert.strictEqual(getEl('driveSelectedCard').hidden, false, `Failed to match user-registered case: ${realInput}`);
}

// Reset via clearRefBtn also clears inpOffer & chkFaceless
getEl('inpOffer').value = '1000円OFF';
getEl('chkFaceless').checked = true;
getEl('chkFaceless').dispatch('change');
getEl('clearRefBtn').click();
assert.strictEqual(getEl('inpOffer').value, '');
assert.strictEqual(getEl('chkFaceless').checked, false);
assert.strictEqual(getEl('selPersona').value, 'auto_persona');

// Switching format clears inpStep1RefSearch
getEl('inpStep1RefSearch').value = 'sana';
const t1Radio = getEl('formatRadioCards').querySelectorAll('input[name="videoFormatChoice"]').find((r) => r.value === 'T1');
t1Radio.checked = true;
t1Radio.dispatch('change');
assert.strictEqual(getEl('inpStep1RefSearch').value, '', 'Format switch must clear ref search');

// 3. javascript: download_url renders zero <a href="javascript:..."> links
const xssPlan = {
  product: 'テスト商品',
  clip_sources: [{ clip: 0, kind: 'drive', download_url: 'javascript:alert(1)', label: 'テスト' }],
  subtitles: [{ text: 'テスト', start: 0, end: 1 }],
};
getEl('inpFinisherJson').value = JSON.stringify(xssPlan);
getEl('inpFinisherJson').dispatch('input');
assert.ok(!getEl('hybridClipChecklist').innerHTML.toLowerCase().includes('javascript:'), 'javascript: link leaked into checklist');

// 4. Block-4 plan with cta_arrow_from_beat sets #inpArrowSec; Plan B resets stale Plan A controls; broken JSON resets controls; multi-fence picks LAST
const planA = {
  product: 'PlanA',
  layout_version: 17,
  speed: 1.2,
  burn_subtitles: false,
  caption: '#PR PlanA caption',
  subtitles: [{ text: 'B1', start: 0, end: 2 }, { text: 'B2', start: 2, end: 4 }, { text: 'B3', start: 4, end: 6 }],
  cta_arrow_from_beat: 3,
};
getEl('inpFinisherJson').value = JSON.stringify(planA);
getEl('inpFinisherJson').dispatch('input');
assert.strictEqual(getEl('inpArrowSec').value, '4', 'cta_arrow_from_beat=3 must set inpArrowSec to Beat 3 start (4)');
assert.strictEqual(getEl('inpSpeed').value, '1.2');
assert.strictEqual(getEl('selBurnSubs').value, 'no');
assert.strictEqual(getEl('outCaptionPreview').value, '#PR PlanA caption');

const planB = {
  product: 'PlanB',
  layout_version: 17,
  subtitles: [{ text: 'X1' }, { text: 'X2' }],
  clip_trims: [{ clip: 0, start: 0, end: 1.5 }, { clip: 0, start: 1.5, end: 3.0 }],
  cta_arrow_from_beat: 2,
};
getEl('inpFinisherJson').value = JSON.stringify(planB);
getEl('inpFinisherJson').dispatch('input');
assert.strictEqual(getEl('inpSpeed').value, '1.0', 'Plan B must reset stale speed to 1.0');
assert.strictEqual(getEl('selBurnSubs').value, 'yes', 'Plan B must reset stale burn_subtitles to yes');
assert.ok(!getEl('outCaptionPreview').value.includes('PlanA'), 'Plan B must clear stale PlanA caption');
assert.strictEqual(getEl('inpArrowSec').value, '1.5', 'Untimed Plan B must synthesize timings and resolve cta_arrow_from_beat=2 to 1.5');

// Multi-fence Muse output picks LAST finisher JSON
const multiFence = '案1:\n```json\n' + JSON.stringify({ product: 'Draft1', subtitles: [{ text: 'A', start: 0, end: 1 }] }) + '\n```\n最終推奨:\n```json\n' + JSON.stringify({ product: 'FinalRecommended', subtitles: [{ text: 'B', start: 0, end: 1 }] }) + '\n```';
getEl('inpFinisherJson').value = multiFence;
getEl('inpFinisherJson').dispatch('input');
assert.ok(getEl('jsonParseHint').textContent.includes('FinalRecommended'), 'Multi-fence must pick LAST JSON block');

// Broken JSON resets finisherPlan & controls cleanly
getEl('inpFinisherJson').value = '{broken json';
getEl('inpFinisherJson').dispatch('input');
assert.strictEqual(getEl('inpSpeed').value, '1.15', 'Broken JSON must reset speed to default');
assert.ok(!getEl('outCaptionPreview').value.includes('PlanA'));

console.log('V182_BROWSER_SECURITY_AND_HYGIENE_OK');
"""
        proc_js = subprocess.run(
            ["node", "-e", node_v182, str(DIST_DIR / "index.html")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_js.returncode, 0, f"v18.2 Browser E2E failed:\nSTDOUT:\n{proc_js.stdout}\nSTDERR:\n{proc_js.stderr}")
        self.assertIn("V182_BROWSER_SECURITY_AND_HYGIENE_OK", proc_js.stdout)

    def test_31_v190_calm7_feedback_6fixes_and_clean_light_workbench_ui(self) -> None:
        import importlib.util
        from unittest import mock

        def _load_mod(name: str, path: Path):
            spec = importlib.util.spec_from_file_location(name, path)
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod

        studio = _load_mod("muse_studio_v190", MUSE_STUDIO_CLI)
        fin = _load_mod("muse_vm_finisher_v190", MUSE_VM_FINISHER)

        # 1. Verify all 6 prompt fixes in CLI (`muse_studio.py prompt --case-id calm7 --vessel T2 --climax-first`)
        r_cli = subprocess.run(
            [
                sys.executable,
                str(MUSE_STUDIO_CLI),
                "prompt",
                "--case-id",
                "calm7",
                "--vessel",
                "T2",
                "--climax-first",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        p_cli = r_cli.stdout
        expected_v19_markers = (
            "0.0〜2.4秒には参考動画の元の0秒セリフ",
            "0秒先出しON時の冒頭上書き規則（最優先）",
            "終盤静止＆印字被り防止ルール",
            "最終誘導ビート（ラスト1〜2ビート・動画終了の2.2〜3.0秒前）",
            "終盤セールスライティング鉄則（実績連呼禁止＆買う言い訳必須）",
            "最大1ビート・1フレーズ以内に絞ること",
            "実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）",
            "11〜13発話ビート",
            "0.0秒ピーク先出し時は『15 糸引き超接写",
        )
        for marker in expected_v19_markers:
            self.assertIn(marker, p_cli, f"Missing v19.0 marker in CLI prompt: {marker}")

        # 2. Gate 4 rejects 3-cut static bottle stall (>3.2s) for layout_version>=17, allows framing shift, and passes all existing v15..v17 plans
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)

            def _pf(plan_dict: dict) -> dict:
                pp = td / "plan_v190.json"
                pp.write_text(json.dumps(plan_dict, ensure_ascii=False), encoding="utf-8")
                return studio.run_preflight(pp)

            stall_plan = {
                "format": "T2",
                "layout_version": 17,
                "cta_arrow_from_beat": 3,
                "subtitles": [
                    {"text": "朝の一滴で\nまとまるよ", "start": 0.0, "end": 1.2},
                    {"text": "公式リンクから", "start": 1.2, "end": 2.4},
                    {"text": "カートに追加してみて", "start": 2.4, "end": 3.8},
                ],
                "clip_trims": [
                    {"clip": 2, "start": 0.0, "end": 1.2, "zoom": 1.0, "pan_y": 0.0},
                    {"clip": 2, "start": 1.2, "end": 2.4, "zoom": 1.05, "pan_y": 0.0},
                    {"clip": 2, "start": 2.4, "end": 3.8, "zoom": 1.05, "pan_y": 0.05},
                ],
            }
            pf_stall = _pf(stall_plan)
            self.assertEqual(pf_stall["status"], "REJECTED")
            self.assertIn(
                "[Gate4:同一クリップ3連続静止]",
                "\n".join(pf_stall["gates"]["gate_4_shot_pacing"]["errors"]),
            )

            # Framing shift >= 0.25 breaks the static stall
            shifted_plan = json.loads(json.dumps(stall_plan, ensure_ascii=False))
            shifted_plan["clip_trims"][1]["zoom"] = 1.35
            pf_shifted = _pf(shifted_plan)
            self.assertNotIn(
                "[Gate4:同一クリップ3連続静止]",
                "\n".join(pf_shifted["gates"]["gate_4_shot_pacing"]["errors"]),
            )

        work_dir = REPO_ROOT / "workspace" / "work"
        existing_v15_v17 = sorted(work_dir.glob("*v1[567]*.json"))
        self.assertGreaterEqual(len(existing_v15_v17), 10)
        for plan_p in existing_v15_v17:
            res_pf = studio.run_preflight(plan_p)
            self.assertEqual(
                res_pf["status"],
                "PASS",
                f"Existing plan {plan_p.name} regressed on preflight: {res_pf.get('failures')}",
            )

        # 3. Finisher cadence defaults: DEFAULT_INTER_GAP_SEC == 0.065, DEFAULT_TAIL_PAD_SEC == 0.90, silent unobstructed tail
        self.assertAlmostEqual(fin.DEFAULT_INTER_GAP_SEC, 0.065, places=4)
        self.assertAlmostEqual(fin.DEFAULT_TAIL_PAD_SEC, 0.90, places=4)
        with tempfile.TemporaryDirectory() as tmp:
            tp = Path(tmp)
            mock_plan = {
                "product": "カームセブン",
                "format": "T2",
                "speed": 1.0,
                "layout_version": 17,
                "subtitles": [
                    {"text": "朝の乾き待ちを\nなくしたいなら"},
                    {"text": "左下の公式リンクから"},
                    {"text": "カートに追加してみて"},
                ],
                "clip_trims": [
                    {"clip": 0, "start": 0.0, "end": 1.2},
                    {"clip": 0, "start": 1.2, "end": 2.4},
                    {"clip": 0, "start": 2.4, "end": 4.2},
                ],
            }

            def _fake_run(cmd: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
                Path(cmd[-1]).write_bytes(b"RIFFfake")
                return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

            meta_out: dict = {}
            with (
                mock.patch.object(fin, "find_edge_tts_binary", return_value="edge-tts"),
                mock.patch.object(fin, "find_ffmpeg_binary", return_value="ffmpeg"),
                mock.patch.object(fin.subprocess, "run", side_effect=_fake_run),
                mock.patch.object(fin, "probe_duration_sec", side_effect=[1.1, 1.0, 1.2, 4.33]),
            ):
                _, upd = fin.build_jetcut_voice_track(
                    plan=mock_plan,
                    work_dir=tp,
                    clip_infos=[{"duration": 10.0, "probed": True}],
                    meta_out=meta_out,
                )
            # speech_end = 1.1 + 0.065 + 1.0 + 0.065 + 1.2 = 3.43; tail_pad = 0.90 -> total_voice_dur = 4.3333
            self.assertAlmostEqual(meta_out["tail_pad_sec"], 0.90, places=3)
            self.assertAlmostEqual(meta_out["speech_end_sec"], 3.43, places=3)
            self.assertAlmostEqual(upd["subtitles"][-1]["end"], round(3.43 + 0.18, 3), places=3)
            self.assertGreater(
                meta_out["total_voice_dur_sec"] - upd["subtitles"][-1]["end"],
                0.65,
                "Final silent hold after last subtitle should be >=0.65s unobstructed",
            )

        # 4. Hallmark Clean-Light Graphite tokens & log rotation + 3-font ceiling
        tokens_css = (REPO_ROOT / ".hallmark/tokens.css").read_text(encoding="utf-8")
        self.assertIn("macrostructure: Component Playground", tokens_css)
        self.assertIn("theme: Graphite", tokens_css)
        self.assertIn("nav: N9", tokens_css)
        self.assertIn("footer: Ft5", tokens_css)
        for token_name in ("--color-paper:", "--color-paper-2:", "--color-paper-3:", "--color-surface:", "--color-ink:"):
            line = next((ln for ln in tokens_css.splitlines() if token_name in ln), "")
            self.assertIn("250)", line, f"Expected cool-neutral hue 250 on {token_name}: {line}")
            self.assertNotIn("65)", line, f"Warm hue 65 leaked into {token_name}: {line}")
        for font_name in ("Space Grotesk", "Geist", "Geist Mono"):
            self.assertIn(font_name, tokens_css)
        self.assertNotIn("Fraunces", tokens_css)

        hallmark_log = json.loads((REPO_ROOT / ".hallmark/log.json").read_text(encoding="utf-8"))
        latest_log = hallmark_log[-1]
        self.assertEqual(latest_log["macrostructure"], "Component Playground")
        self.assertEqual(latest_log["theme"], "Graphite")
        self.assertEqual(latest_log["nav"], "N9")
        self.assertEqual(latest_log["footer"], "Ft5")

        # 5. Browser dist/index.html: 6 fixes parity, 4-tab switching, #goToStep3Btn, #catalog clone, #mobileCopyPromptBtn, zero jargon, llms.txt <= 35,840 bytes
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        beginner_html = html.split('id="adminDisclosure"', 1)[0]
        beginner_jargon = (
            "MOL", "MOA", "EX-005", "EX-007", "EX-011", "PAYOFF", "CHOOSE",
            "Foley", "POV", "Monid", "JSON", "CTA", "CTR", "オーガニック", "AI肌変化BA", "商材",
        )
        for j in beginner_jargon:
            self.assertNotIn(j, beginner_html, f"Beginner jargon '{j}' leaked before #adminDisclosure")
        self.assertIsNone(re.search(r"\bBA\b|肌変化BA", beginner_html), "BA leaked before #adminDisclosure")
        self.assertLessEqual(len((DIST_DIR / "llms.txt").read_bytes()), 35840)

        node_v190 = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert');

const html = fs.readFileSync(process.argv[1], 'utf8');
const payloadMatch = html.match(/<script id="osPayload" type="application\/json">([\s\S]*?)<\/script>/);
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(payloadMatch && scriptMatch);

function parseAttrs(raw) {
  const attrs = {};
  const re = /([a-zA-Z0-9_-]+)(?:="([^"]*)")?/g;
  let m;
  while ((m = re.exec(raw))) attrs[m[1]] = m[2] !== undefined ? m[2] : '';
  return attrs;
}

const elementsById = new Map();
const docElements = [];
let copiedTexts = [];

class El {
  constructor(tag, attrs = {}) {
    this.tagName = String(tag || 'div').toUpperCase();
    this.attrs = { ...attrs };
    this.id = attrs.id || '';
    this.value = attrs.value || '';
    this.href = attrs.href || '';
    this.checked = Object.prototype.hasOwnProperty.call(attrs, 'checked');
    this.hidden = Object.prototype.hasOwnProperty.call(attrs, 'hidden');
    this.open = Object.prototype.hasOwnProperty.call(attrs, 'open');
    this.textContent = '';
    this._innerHTML = '';
    this.style = {};
    this.options = [];
    this.files = [];
    this.children = [];
    this.listeners = {};
    this.width = 1080;
    this.height = 1920;
    this.classList = {
      _set: new Set(String(attrs.class || '').split(/\s+/).filter(Boolean)),
      add: (c) => this.classList._set.add(c),
      remove: (c) => this.classList._set.delete(c),
      contains: (c) => this.classList._set.has(c),
    };
  }
  hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k); }
  getAttribute(k) {
    if (k === 'id') return this.id || null;
    if (k === 'value') return this.value;
    return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null;
  }
  setAttribute(k, v) { this.attrs[k] = String(v); if (k === 'id') this.id = String(v); if (k === 'value') this.value = String(v); }
  removeAttribute(k) { delete this.attrs[k]; }
  addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
  dispatch(type, ev = {}) {
    const evt = { target: this, preventDefault() {}, stopPropagation() {}, ...ev };
    for (const fn of (this.listeners[type] || []).slice()) fn(evt);
  }
  click() { this.dispatch('click'); }
  focus() {}
  scrollIntoView() {}
  appendChild(ch) { this.children.push(ch); return ch; }
  getContext() {
    return new Proxy({}, {
      get: (_t, prop) => {
        if (prop === 'measureText') return (s) => ({ width: String(s || '').length * 36 });
        if (prop === 'createLinearGradient') return () => ({ addColorStop() {} });
        return () => {};
      }
    });
  }
  set innerHTML(val) {
    this._innerHTML = String(val || '');
    this.children = [];
    const tagRe = /<(input|button|a|option)\b([^>]*)>/gi;
    let m;
    while ((m = tagRe.exec(this._innerHTML))) {
      const el = new El(m[1], parseAttrs(m[2]));
      this.children.push(el);
      if (el.id) elementsById.set(el.id, el);
    }
  }
  get innerHTML() { return this._innerHTML; }
  querySelectorAll(sel) {
    const out = [];
    for (const ch of this.children) if (matchSel(ch, sel)) out.push(ch);
    return out;
  }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}

function matchSel(el, sel) {
  let m;
  if ((m = sel.match(/^input\[name="([^"]+)"\]$/))) return el.tagName === 'INPUT' && el.getAttribute('name') === m[1];
  if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)\]$/))) return el.getAttribute(m[1]) !== null;
  if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)="([^"]+)"\]$/))) return el.getAttribute(m[1]) === m[2];
  if ((m = sel.match(/^\.([a-zA-Z0-9_-]+)\[([a-zA-Z0-9_-]+)\]$/))) return el.classList.contains(m[1]) && el.getAttribute(m[2]) !== null;
  if (sel === 'a[href^="#"]') return el.tagName === 'A' && String(el.getAttribute('href') || '').startsWith('#');
  return false;
}

const staticTagRe = /<([a-zA-Z0-9]+)\b([^>]*?)\bid="([^"]+)"([^>]*)>/g;
let sm;
while ((sm = staticTagRe.exec(html))) {
  const attrs = parseAttrs(sm[2] + ' id="' + sm[3] + '" ' + sm[4]);
  const el = new El(sm[1], attrs);
  elementsById.set(el.id, el);
  docElements.push(el);
}
const getEl = (id) => {
  if (!elementsById.has(id)) { const el = new El('div', { id }); elementsById.set(id, el); docElements.push(el); }
  return elementsById.get(id);
};
getEl('osPayload').textContent = payloadMatch[1];
for (const re of [/<button\b([^>]*data-ref-tab=[^>]*)>/g, /<button\b([^>]*data-mode=[^>]*)>/g, /<a\b([^>]*data-step-mode=[^>]*)>/g, /<a\b([^>]*data-foot-mode=[^>]*)>/g]) {
  let bm;
  while ((bm = re.exec(html))) {
    const attrs = parseAttrs(bm[1]);
    const el = (attrs.id && elementsById.get(attrs.id)) || new El('button', attrs);
    if (!docElements.includes(el)) docElements.push(el);
  }
}
getEl('selPdcaChannel').value = 'screenshot_auto';
getEl('selPersona').value = 'auto_persona';
getEl('selAudio').value = 'auto_best';
getEl('selVideoStyle').value = 'auto_mix';
getEl('chkClimaxFirst').checked = true;
getEl('inpSpeed').options = [{ value: '1.0' }, { value: '1.15' }, { value: '1.25' }];
getEl('inpSpeed').value = '1.15';
getEl('inpTrimTail').value = '0.45';
getEl('selBurnSubs').value = 'yes';
getEl('inpArrowSec').value = '14.5';

const documentMock = {
  documentElement: new El('html'),
  body: new El('body'),
  getElementById: getEl,
  querySelectorAll: (sel) => {
    const out = [];
    for (const el of docElements) if (matchSel(el, sel)) out.push(el);
    for (const el of elementsById.values()) for (const ch of el.children) if (matchSel(ch, sel) && !out.includes(ch)) out.push(ch);
    return out;
  },
  querySelector: (sel) => documentMock.querySelectorAll(sel)[0] || null,
  createElement: (tag) => new El(tag),
  createRange: () => ({ selectNodeContents() {} }),
  fonts: { ready: Promise.resolve(), load: () => Promise.resolve() },
};
const windowMock = {
  location: { search: '', hash: '', href: 'https://example.test/' },
  addEventListener() {},
  scrollTo() {},
  getSelection: () => ({ removeAllRanges() {}, addRange() {} }),
  getComputedStyle: () => ({ getPropertyValue: () => '' }),
};
const sandbox = {
  document: documentMock,
  window: windowMock,
  getComputedStyle: windowMock.getComputedStyle,
  navigator: { clipboard: { writeText: (t) => { copiedTexts.push(t); return Promise.resolve(); } } },
  history: { replaceState() {} },
  URL, URLSearchParams, console, Math, Date, JSON, Set, Map, RegExp, Number, String, Boolean, Array, Object, Promise,
  setTimeout: () => 0, clearTimeout: () => {}, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {},
  Image: class { set src(_v) {} },
};
vm.runInNewContext(scriptMatch[1], sandbox);

// 1. Initial tab state: quick visible, finisher/pdca/reference hidden
assert.strictEqual(getEl('quickWorkflowWrap').hidden, false);
assert.strictEqual(getEl('finisher').hidden, true);
assert.strictEqual(getEl('pdcaFields').hidden, true);
assert.strictEqual(getEl('referenceWrap').hidden, true);
assert.strictEqual(getEl('mobileActionDock').hidden, false);

// 2. Initial #driveProductPills has 0 unregistered product pills; register user skincare case via UI and verify all v19.0 6-point prompt markers
assert.strictEqual(
  getEl('driveProductPills').querySelectorAll('[data-drive-key]').length,
  0,
  'Initial load must have 0 unregistered product pills'
);
getEl('openAddCaseBtn').click();
getEl('inpCaseName').value = 'マイ独自セラムA';
getEl('selCaseCategory').value = 'スキンケア・美容液';
getEl('selCaseBeforeAfter').value = 'no';
getEl('inpCaseFacts').value = '1本30mlの濃密とろみ液\n朝は1滴でベタつきにくい';
getEl('inpCaseNg').value = '治る、消える、ランキング1位';
getEl('inpCaseDriveUrl').value = 'https://drive.google.com/file/d/1UserClipAbCdEfGhIj/view?video=clip.mp4';
getEl('saveCaseBtn').click();

const userCaseBtn = getEl('driveProductPills').querySelectorAll('[data-drive-key]')[0];
assert.ok(userCaseBtn, 'Missing newly registered user case pill');
const preview = getEl('step1PromptPreview').textContent;
for (const marker of [
  '0.0〜2.4秒には参考動画の元の0秒セリフ',
  '0秒先出しON時の冒頭上書き規則（最優先）',
  '終盤静止＆印字被り防止ルール',
  '最終誘導ビート（ラスト1〜2ビート・動画終了の2.2〜3.0秒前）',
  '終盤セールスライティング鉄則（実績連呼禁止＆買う言い訳必須）',
  '最大1ビート・1フレーズ以内に絞ること',
  '実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）',
  '11〜13発話ビート',
]) {
  assert.ok(preview.includes(marker), 'Missing v19.0 marker in Browser prompt: ' + marker);
}

// 3. #mobileCopyPromptBtn parity with #copyPromptBtn
copiedTexts = [];
getEl('copyPromptBtn').click();
getEl('mobileCopyPromptBtn').click();
assert.strictEqual(copiedTexts.length, 2, 'Both copy buttons must invoke clipboard write');
assert.strictEqual(copiedTexts[0], copiedTexts[1], 'Mobile copy button must copy exact same prompt as desktop button');

// 4. 4-tab workspace switching & #goToStep3Btn -> finisher
getEl('goToStep3Btn').click();
assert.strictEqual(getEl('tabFinisher').getAttribute('aria-selected'), 'true');
assert.strictEqual(getEl('finisher').hidden, false);
assert.strictEqual(getEl('quickWorkflowWrap').hidden, true);
assert.strictEqual(getEl('mobileActionDock').hidden, true);

getEl('tabPdca').click();
assert.strictEqual(getEl('pdcaFields').hidden, false);
assert.strictEqual(getEl('finisher').hidden, true);

getEl('tabRef').click();
assert.strictEqual(getEl('referenceWrap').hidden, false);
assert.strictEqual(getEl('pdcaFields').hidden, true);

// 5. Clicking #catalog [data-clone-id] switches back to quick tab
const cloneBtn = getEl('catalogGrid').querySelectorAll('[data-clone-id]')[0];
assert.ok(cloneBtn, 'Missing catalog [data-clone-id] button');
cloneBtn.click();
assert.strictEqual(getEl('tabQuick').getAttribute('aria-selected'), 'true');
assert.strictEqual(getEl('quickWorkflowWrap').hidden, false);
assert.strictEqual(getEl('referenceWrap').hidden, true);

console.log('V190_WORKBENCH_AND_6FIXES_OK');
"""
        proc_v19 = subprocess.run(
            ["node", "-e", node_v190, str(DIST_DIR / "index.html")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_v19.returncode, 0, f"v19.0 Browser E2E failed:\n{proc_v19.stdout}\n{proc_v19.stderr}")
        self.assertIn("V190_WORKBENCH_AND_6FIXES_OK", proc_v19.stdout)

    def test_32_v200_oss_self_service_drive_bootstrap_and_strict_case_isolation(self) -> None:
        import hashlib
        import importlib.util
        import wave

        # 1. Complete absence of private Drive IDs across dist/, content/, README.md, build.mjs
        private_drive_ids = (
            "1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW",
            "1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI",
        )
        check_targets = [
            DIST_DIR / "index.html",
            DIST_DIR / "llms.txt",
            DIST_DIR / "data/drive_assets_live.v1.json",
            DIST_DIR / "data/prompt_selector_catalog.v1.json",
            DIST_DIR / "cases/assets-index.md",
            CONTENT_DIR / "llms.txt",
            CONTENT_DIR / "data/drive_assets_live.v1.json",
            CONTENT_DIR / "data/prompt_selector_catalog.v1.json",
            CONTENT_DIR / "cases/assets-index.md",
            REPO_ROOT / "README.md",
            REPO_ROOT / "build.mjs",
        ]
        for target in check_targets:
            txt = target.read_text(encoding="utf-8")
            for pid in private_drive_ids:
                self.assertNotIn(pid, txt, f"Private Drive ID '{pid}' leaked into {target}")

        # 2. Complete absence of unregistered internal cases in OSS public outputs & initial UI
        unregistered_names = ("カームセブン", "センスウェア", "ダーマユー", "TYMO")
        for target in (
            DIST_DIR / "index.html",
            DIST_DIR / "llms.txt",
            DIST_DIR / "data/drive_assets_live.v1.json",
            DIST_DIR / "data/prompt_selector_catalog.v1.json",
            CONTENT_DIR / "cases/assets-index.md",
            REPO_ROOT / "README.md",
        ):
            txt = target.read_text(encoding="utf-8")
            for name in unregistered_names:
                self.assertNotIn(name, txt, f"Unregistered case '{name}' leaked into {target}")

        # OSS packaging files exist & dist/llms.txt <= 35,840 bytes
        self.assertTrue((REPO_ROOT / "LICENSE").is_file())
        self.assertIn("MIT License", (REPO_ROOT / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn("SIL Open Font License", (REPO_ROOT / "LICENSE").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / ".env.example").is_file())
        self.assertLessEqual(len((DIST_DIR / "llms.txt").read_bytes()), 35840)

        # 3. dist/starter-kit/manifest.json & all 23 starter assets match SHA-256 and pass wave/ffprobe validation
        manifest_path = DIST_DIR / "starter-kit/manifest.json"
        self.assertTrue(manifest_path.is_file(), "Missing dist/starter-kit/manifest.json")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest.get("schema"), "tiktok_shop_ai_os.starter_kit.v1")
        assets = manifest.get("assets") or []
        self.assertEqual(len(assets), 23, f"Expected 23 starter assets, got {len(assets)}")

        counts_by_cat: dict[str, int] = {}
        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher_v200", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin_mod = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin_mod)
        ffprobe_bin = fin_mod.find_ffprobe_binary()

        for asset in assets:
            for req_k in ("id", "name", "category", "source_rel_url", "drive_subfolder", "mime_type", "size_bytes", "sha256", "description"):
                self.assertIn(req_k, asset, f"Missing key {req_k} in starter manifest entry {asset}")
            fp = DIST_DIR / asset["source_rel_url"]
            self.assertTrue(fp.is_file(), f"Missing dist starter asset: {fp}")
            raw_bytes = fp.read_bytes()
            self.assertEqual(len(raw_bytes), int(asset["size_bytes"]), f"Size mismatch for {fp}")
            self.assertEqual(hashlib.sha256(raw_bytes).hexdigest(), asset["sha256"], f"SHA-256 mismatch for {fp}")
            counts_by_cat[asset["category"]] = counts_by_cat.get(asset["category"], 0) + 1

            if asset["category"] == "sfx":
                with wave.open(str(fp), "rb") as wf:
                    self.assertEqual(wf.getnchannels(), 1)
                    self.assertEqual(wf.getsampwidth(), 2)
                    self.assertEqual(wf.getframerate(), 48000)
                    self.assertGreater(wf.getnframes(), 2000)
            elif asset["category"] == "broll" and ffprobe_bin:
                pr = subprocess.run(
                    [
                        ffprobe_bin,
                        "-v",
                        "error",
                        "-select_streams",
                        "v:0",
                        "-show_entries",
                        "stream=codec_name,width,height,r_frame_rate,pix_fmt,color_space",
                        "-of",
                        "json",
                        str(fp),
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                st = (json.loads(pr.stdout).get("streams") or [{}])[0]
                self.assertEqual(st.get("codec_name"), "h264")
                self.assertEqual(int(st.get("width") or 0), 1080)
                self.assertEqual(int(st.get("height") or 0), 1920)
                self.assertEqual(st.get("pix_fmt"), "yuv420p")
                self.assertEqual(st.get("color_space"), "bt709")
                self.assertEqual(st.get("r_frame_rate"), "30/1")

        self.assertEqual(counts_by_cat, {"font": 5, "font_license": 4, "arrow": 4, "sfx": 6, "broll": 2, "template": 2})

        # 4. setup_my_drive.py --target-dir <tmp> provisions all 23 assets & discovers ONLY user's custom case + CLI --case-json works
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            r_init = subprocess.run(
                [sys.executable, str(CONTENT_DIR / "scripts/setup_my_drive.py"), "--target-dir", str(td), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            info1 = json.loads(r_init.stdout)
            self.assertEqual(info1["copied_assets"], 23)
            self.assertEqual(info1["cases_discovered"], 0)
            root_dir = Path(info1["root_dir"])
            self.assertTrue((root_dir / "02_動画素材共通/フォント/MPLUSRounded1c-Black.ttf").is_file())
            self.assertTrue((root_dir / "02_動画素材共通/矢印・ガイドパーツ/arrow_red_straight_down.png").is_file())
            self.assertTrue((root_dir / "02_動画素材共通/効果音（CC0汎用SE）/whip_flash.wav").is_file())
            self.assertTrue((root_dir / "02_動画素材共通/汎用背景クリップ/studio_clean_light_9x16.mp4").is_file())
            self.assertTrue((root_dir / "01_案件素材/_案件メモ_テンプレート.txt").is_file())

            # Add user's own case + ignored 参考 subfolder
            my_case_dir = root_dir / "01_案件素材" / "マイ独自セラム"
            my_case_dir.mkdir(parents=True, exist_ok=True)
            (my_case_dir / "案件メモ.txt").write_text(
                "商品名: マイ独自セラムEX\nカテゴリ: スキンケア・美容液\n前後比較: NG\n確定事実: 30ml / とろみ高密着\nNGワード: シワが消える, 治る\n",
                encoding="utf-8",
            )
            (my_case_dir / "bottle.jpg").write_bytes(b"\xff\xd8\xff\xe0fakejpg")
            (my_case_dir / "hand_demo.mp4").write_bytes(b"fakemp4")
            ref_sub = my_case_dir / "参考動画"
            ref_sub.mkdir(exist_ok=True)
            (ref_sub / "competitor.mp4").write_bytes(b"ignoreme")

            r_scan = subprocess.run(
                [sys.executable, str(CONTENT_DIR / "scripts/setup_my_drive.py"), "--target-dir", str(td), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            info2 = json.loads(r_scan.stdout)
            self.assertEqual(info2["copied_assets"], 0)
            self.assertEqual(info2["skipped_assets"], 23)
            self.assertEqual(info2["cases_discovered"], 1)
            cfg_path = Path(info2["config_path"])
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            self.assertEqual(cfg["schema"], "tiktok_shop_ai_os.user_workspace.v1")
            self.assertEqual(len(cfg["cases"]), 1)
            c0 = cfg["cases"][0]
            self.assertEqual(c0["display_name"], "マイ独自セラムEX")
            self.assertIs(c0["before_after_eligible"], False)
            self.assertEqual(c0["image_count"], 1)
            self.assertEqual(c0["first_party_video_count"], 1)
            self.assertNotIn("competitor.mp4", json.dumps(c0, ensure_ascii=False))

            # Verify CLI muse_studio.py prompt --case-json <workspace_config.v1.json>
            r_cli_custom = subprocess.run(
                [
                    sys.executable,
                    str(MUSE_STUDIO_CLI),
                    "prompt",
                    "--case-json",
                    str(cfg_path),
                    "--vessel",
                    "T2",
                    "--climax-first",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("マイ独自セラムEX", r_cli_custom.stdout)
            self.assertIn("シワが消える", r_cli_custom.stdout)
            self.assertIn("hand_demo.mp4", r_cli_custom.stdout)

        # 5. dist/starter-kit/google_drive_auto_setup.gs passes node --check and contains all required entrypoints
        gas_path = DIST_DIR / "starter-kit/google_drive_auto_setup.gs"
        self.assertTrue(gas_path.is_file(), "Missing dist/starter-kit/google_drive_auto_setup.gs")
        gas_txt = gas_path.read_text(encoding="utf-8")
        self.assertNotIn("__STARTER_BASE_URL__", gas_txt, "Unreplaced placeholder in dist GAS script")
        for token in ("function setupMyDrive", "function doGet", "function doPost", "starter-kit/manifest.json", "workspace_config.v1.json"):
            self.assertIn(token, gas_txt, f"Missing required GAS construct: {token}")
        with tempfile.NamedTemporaryFile("w", suffix=".cjs", encoding="utf-8", delete=False) as tf:
            tf.write(gas_txt)
            gas_tmp = tf.name
        try:
            r_gas = subprocess.run(["node", "--check", gas_tmp], capture_output=True, text=True)
            self.assertEqual(r_gas.returncode, 0, f"GAS syntax check failed: {r_gas.stderr}")
        finally:
            Path(gas_tmp).unlink(missing_ok=True)

        # 6. Browser E2E per-user case lifecycle: 0 initial cases, add, edit, T4-B fallback, Drive URL ID extraction, delete, backup import/export, cross-session isolation
        node_v200 = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert');

const html = fs.readFileSync(process.argv[1], 'utf8');
const payloadMatch = html.match(/<script id="osPayload" type="application\/json">([\s\S]*?)<\/script>/);
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(payloadMatch && scriptMatch);

function parseAttrs(raw) {
  const attrs = {};
  const re = /([a-zA-Z0-9_-]+)(?:="([^"]*)")?/g;
  let m;
  while ((m = re.exec(raw))) attrs[m[1]] = m[2] !== undefined ? m[2] : '';
  return attrs;
}

function bootSession(initialStorageObj = {}) {
  const store = new Map(Object.entries(initialStorageObj));
  const localStorageMock = {
    getItem: (k) => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => { store.set(String(k), String(v)); },
    removeItem: (k) => { store.delete(k); },
    clear: () => { store.clear(); },
  };
  const elementsById = new Map();
  const docElements = [];
  let copiedTexts = [];

  class El {
    constructor(tag, attrs = {}) {
      this.tagName = String(tag || 'div').toUpperCase();
      this.attrs = { ...attrs };
      this.id = attrs.id || '';
      this.value = attrs.value || '';
      this.href = attrs.href || '';
      this.checked = Object.prototype.hasOwnProperty.call(attrs, 'checked');
      this.hidden = Object.prototype.hasOwnProperty.call(attrs, 'hidden');
      this.open = Object.prototype.hasOwnProperty.call(attrs, 'open');
      this.textContent = '';
      this._innerHTML = '';
      this.style = {};
      this.options = [];
      this.files = [];
      this.children = [];
      this.listeners = {};
      this.width = 1080;
      this.height = 1920;
      this.classList = {
        _set: new Set(String(attrs.class || '').split(/\s+/).filter(Boolean)),
        add: (c) => this.classList._set.add(c),
        remove: (c) => this.classList._set.delete(c),
        contains: (c) => this.classList._set.has(c),
      };
    }
    hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k); }
    getAttribute(k) {
      if (k === 'id') return this.id || null;
      if (k === 'value') return this.value;
      return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null;
    }
    setAttribute(k, v) { this.attrs[k] = String(v); if (k === 'id') this.id = String(v); if (k === 'value') this.value = String(v); }
    removeAttribute(k) { delete this.attrs[k]; }
    addEventListener(type, fn) { (this.listeners[type] = this.listeners[type] || []).push(fn); }
    dispatch(type, ev = {}) {
      const evt = { target: this, preventDefault() {}, stopPropagation() {}, ...ev };
      for (const fn of (this.listeners[type] || []).slice()) fn(evt);
    }
    click() { this.dispatch('click'); }
    focus() {}
    remove() {}
    scrollIntoView() {}
    appendChild(ch) { this.children.push(ch); return ch; }
    getContext() {
      return new Proxy({}, {
        get: (_t, prop) => {
          if (prop === 'measureText') return (s) => ({ width: String(s || '').length * 36 });
          if (prop === 'createLinearGradient') return () => ({ addColorStop() {} });
          return () => {};
        }
      });
    }
    set innerHTML(val) {
      this._innerHTML = String(val || '');
      this.children = [];
      const tagRe = /<(input|button|a|option)\b([^>]*)>/gi;
      let m;
      while ((m = tagRe.exec(this._innerHTML))) {
        const el = new El(m[1], parseAttrs(m[2]));
        this.children.push(el);
        if (el.id) elementsById.set(el.id, el);
      }
    }
    get innerHTML() { return this._innerHTML; }
    querySelectorAll(sel) {
      const out = [];
      for (const ch of this.children) if (matchSel(ch, sel)) out.push(ch);
      return out;
    }
    querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
  }
  function matchSel(el, sel) {
    let m;
    if ((m = sel.match(/^#([a-zA-Z0-9_-]+)$/))) return el.id === m[1];
    if ((m = sel.match(/^input\[name="([^"]+)"\]$/))) return el.tagName === 'INPUT' && el.getAttribute('name') === m[1];
    if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)\]$/))) return el.getAttribute(m[1]) !== null;
    if ((m = sel.match(/^\[([a-zA-Z0-9_-]+)="([^"]+)"\]$/))) return el.getAttribute(m[1]) === m[2];
    if ((m = sel.match(/^\.([a-zA-Z0-9_-]+)\[([a-zA-Z0-9_-]+)\]$/))) return el.classList.contains(m[1]) && el.getAttribute(m[2]) !== null;
    return false;
  }

  const staticTagRe = /<([a-zA-Z0-9]+)\b([^>]*?)\bid="([^"]+)"([^>]*)>/g;
  let sm;
  while ((sm = staticTagRe.exec(html))) {
    const attrs = parseAttrs(sm[2] + ' id="' + sm[3] + '" ' + sm[4]);
    const el = new El(sm[1], attrs);
    elementsById.set(el.id, el);
    docElements.push(el);
  }
  const getEl = (id) => {
    if (!elementsById.has(id)) { const el = new El('div', { id }); elementsById.set(id, el); docElements.push(el); }
    return elementsById.get(id);
  };
  getEl('osPayload').textContent = payloadMatch[1];
  for (const re of [/<button\b([^>]*data-ref-tab=[^>]*)>/g, /<button\b([^>]*data-mode=[^>]*)>/g]) {
    let bm;
    while ((bm = re.exec(html))) {
      const attrs = parseAttrs(bm[1]);
      const el = (attrs.id && elementsById.get(attrs.id)) || new El('button', attrs);
      if (!docElements.includes(el)) docElements.push(el);
    }
  }
  getEl('selPdcaChannel').value = 'screenshot_auto';
  getEl('selPersona').value = 'auto_persona';
  getEl('selAudio').value = 'auto_best';
  getEl('selVideoStyle').value = 'auto_mix';
  getEl('chkClimaxFirst').checked = true;
  getEl('inpSpeed').options = [{ value: '1.0' }, { value: '1.15' }];
  getEl('inpSpeed').value = '1.15';
  getEl('inpTrimTail').value = '0.45';
  getEl('selBurnSubs').value = 'yes';
  getEl('inpArrowSec').value = '14.5';

  const documentMock = {
    documentElement: new El('html'),
    head: new El('head'),
    body: new El('body'),
    getElementById: getEl,
    querySelectorAll: (sel) => {
      const out = [];
      for (const el of docElements) if (matchSel(el, sel)) out.push(el);
      for (const el of elementsById.values()) for (const ch of el.children) if (matchSel(ch, sel) && !out.includes(ch)) out.push(ch);
      return out;
    },
    querySelector: (sel) => documentMock.querySelectorAll(sel)[0] || null,
    createElement: (tag) => new El(tag),
    createRange: () => ({ selectNodeContents() {} }),
    fonts: { ready: Promise.resolve(), load: () => Promise.resolve() },
  };
  const windowMock = {
    location: { protocol: 'https:', origin: 'https://example.test', hostname: 'example.test', pathname: '/', search: '', hash: '', href: 'https://example.test/' },
    addEventListener() {},
    scrollTo() {},
    getSelection: () => ({ removeAllRanges() {}, addRange() {} }),
    getComputedStyle: () => ({ getPropertyValue: () => '' }),
  };
  const sandbox = {
    document: documentMock,
    window: windowMock,
    localStorage: localStorageMock,
    getComputedStyle: windowMock.getComputedStyle,
    navigator: { clipboard: { writeText: (t) => { copiedTexts.push(t); return Promise.resolve(); } } },
    history: { replaceState() {} },
    URL, URLSearchParams, console, Math, Date, JSON, Set, Map, RegExp, Number, String, Boolean, Array, Object, Promise,
    setTimeout: () => 0, clearTimeout: () => {}, requestAnimationFrame: () => 0, cancelAnimationFrame: () => {},
    Image: class { set src(_v) {} },
  };
  vm.runInNewContext(scriptMatch[1], sandbox);
  return { getEl, store, copiedTexts };
}

// A. User 1 fresh session: 0 unregistered cases
const u1 = bootSession();
assert.strictEqual(u1.getEl('driveProductPills').querySelectorAll('[data-drive-key]').length, 0);
assert.strictEqual(u1.getEl('emptyMyCasesBox').hidden, false);

// B. Add case with Drive folder & file URL -> extracts uc?export=download&id=
u1.getEl('openAddCaseBtn').click();
u1.getEl('inpCaseName').value = '独自セラムAlpha';
u1.getEl('selCaseCategory').value = 'スキンケア・美容液';
u1.getEl('selCaseBeforeAfter').value = 'no';
u1.getEl('inpCaseFacts').value = '30mlボトル\nさらっと密着';
u1.getEl('inpCaseNg').value = 'ニキビが治る, 最安値';
u1.getEl('inpCaseDriveUrl').value = 'https://drive.google.com/drive/folders/1MyOwnFolderId123456\nhttps://drive.google.com/file/d/1MyOwnAnchorFile7890/view';
u1.getEl('saveCaseBtn').click();

assert.strictEqual(u1.getEl('driveProductPills').querySelectorAll('[data-drive-key]').length, 1);
assert.strictEqual(u1.getEl('emptyMyCasesBox').hidden, true);
const prompt1 = u1.getEl('step1PromptPreview').textContent;
assert.ok(prompt1.includes('独自セラムAlpha'));
assert.ok(prompt1.includes('https://drive.google.com/uc?export=download&id=1MyOwnAnchorFile7890'));
assert.ok(prompt1.includes('ニキビが治る'));

// C. T4-B safety fallback on before_after=no user case
const t4bRadio = u1.getEl('formatRadioCards').querySelectorAll('input[name="videoFormatChoice"]').find((r) => r.value === 'T4-B');
t4bRadio.checked = true;
t4bRadio.dispatch('change');
assert.ok(u1.getEl('step1PromptPreview').textContent.includes('安全自動フォールバック発動'));

// D. Edit selected case
u1.getEl('editSelectedCaseBtn').click();
u1.getEl('inpCaseName').value = '独自セラムAlpha改';
u1.getEl('saveCaseBtn').click();
assert.ok(u1.getEl('step1PromptPreview').textContent.includes('独自セラムAlpha改'));

// E. GAS auto-setup copy injects live BASE URL
u1.getEl('openDriveSetupBtn').click();
u1.getEl('copyGasSetupBtn').click();
assert.ok(u1.copiedTexts.some((t) => t.includes('function setupMyDrive') && !t.includes('__STARTER_BASE_URL__')));

// F. Export backup & verify persisted localStorage JSON
const savedRaw = u1.store.get('tts_studio_user_workspace_v1');
assert.ok(savedRaw, 'Workspace must persist under tts_studio_user_workspace_v1');
const savedWs = JSON.parse(savedRaw);
assert.strictEqual(savedWs.cases.length, 1);
assert.strictEqual(savedWs.cases[0].display_name, '独自セラムAlpha改');

// G. Delete case -> returns to 0 cases & empty state visible
u1.getEl('deleteSelectedCaseBtn').click();
assert.strictEqual(u1.getEl('driveProductPills').querySelectorAll('[data-drive-key]').length, 0);
assert.strictEqual(u1.getEl('emptyMyCasesBox').hidden, false);

// H. Cross-session isolation: fresh User 2 with clean localStorage sees 0 cases, then imports backup file
const u2 = bootSession();
assert.strictEqual(u2.getEl('driveProductPills').querySelectorAll('[data-drive-key]').length, 0);
u2.getEl('inpWorkspaceBackupFile').files = [{ text: () => Promise.resolve(savedRaw) }];
u2.getEl('inpWorkspaceBackupFile').dispatch('change');

setImmediate(() => {
  assert.strictEqual(u2.getEl('driveProductPills').querySelectorAll('[data-drive-key]').length, 1);
  console.log('V200_PER_USER_ISOLATION_AND_DRIVE_OK');
});
"""
        proc_v20 = subprocess.run(
            ["node", "-e", node_v200, str(DIST_DIR / "index.html")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc_v20.returncode, 0, f"v20.0 Browser E2E failed:\n{proc_v20.stdout}\n{proc_v20.stderr}")
        self.assertIn("V200_PER_USER_ISOLATION_AND_DRIVE_OK", proc_v20.stdout)

    def test_33_v201_oss_security_drive_ux_and_fork_hardening(self) -> None:
        import importlib.util

        # 1. Zero private Drive IDs in dist/fonts/manifest.json, dist/scripts/muse_vm_finisher.py, dist/scripts/muse_studio.py
        old_ids = (
            "1ER4mtP0_wsecSrJ_5AAryWeNlwwUyido",
            "1KeCsz4BXMQCJR6r140pcwc_BTYs9_KTT",
            "14UZet-r7D_XVF3Ckx-E12t8__Mtm3B1J",
            "1z1I8b0IlF8iNbt5YrPc0ALxpxvPk4N6G",
            "1iyDaLOPfF3-cdhUnBw_VAcbacFuHNyrl",
            "1_kMhXttpCHodsNRRs9thllQGp2U5CAJZ",
            "1tL9qS6JcAtMoSYblupRa7hoEfn_TqXOa",
        )
        for rel in ("fonts/manifest.json", "scripts/muse_vm_finisher.py", "scripts/muse_studio.py", "index.html", "llms.txt"):
            txt = (DIST_DIR / rel).read_text(encoding="utf-8")
            for oid in old_ids:
                self.assertNotIn(oid, txt, f"Old Drive ID {oid} leaked into dist/{rel}")

        # 2. Zero old case keys in prompt_selector_catalog.v1.json & zero stale UI wording / setWorkspaceMode crash
        cat = json.loads((DIST_DIR / "data/prompt_selector_catalog.v1.json").read_text(encoding="utf-8"))
        for r in cat.get("reference_videos") or []:
            self.assertEqual(r.get("recommended_case_keys"), [], f"Old case keys leaked in ref {r.get('id')}")

        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        html_no_payload = re.sub(r'<script id="osPayload"[\s\S]*?</script>', "", html)
        html_visible = re.sub(r"<script[\s\S]*?</script>", "", re.sub(r"<style[\s\S]*?</style>", "", html))
        self.assertNotIn("setWorkspaceMode", html)
        for stale in ("v9.2", "共有ドライブ", "共有素材フォルダ", "共有フォルダの実写"):
            self.assertNotIn(stale, html_no_payload, f"Stale UI text '{stale}' in dist/index.html")
        for jargon in (
            "Clean DB Sync",
            "Active 30d",
            "MP4 / MOV / WebM",
            "muse_vm_finisher.py",
            "Shared Space",
            "Google OAuth",
            "drive.file",
            "GAS経由",
            "48h改善",
        ):
            self.assertNotIn(jargon, html_visible, f"Technical jargon '{jargon}' visible in UI HTML")
        self.assertNotIn("NotoSansJP.ttf", (DIST_DIR / "fonts/ライセンス.md").read_text(encoding="utf-8"))
        self.assertNotIn("KINUI", (DIST_DIR / "llms.txt").read_text(encoding="utf-8"))
        self.assertNotIn("TYMO", (DIST_DIR / "data/vessels_and_prompts.v1.json").read_text(encoding="utf-8"))

        # 3. SFX resolution: both whip_flash and legacy alias whip-gesture1 resolve to starter-kit/sfx/whip_flash.wav
        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher_v201", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin_mod = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin_mod)
        p_wf = fin_mod._resolve_sfx_path("whip_flash", None)
        p_wg = fin_mod._resolve_sfx_path("whip-gesture1", None)
        self.assertIsNotNone(p_wf)
        self.assertIsNotNone(p_wg)
        self.assertEqual(p_wf.name, "whip_flash.wav")
        self.assertTrue(p_wg.is_file())

        # 4. GAS hardening: fail-closed checkAuth_, POST-only write/delete in doGet, retry helper, no hardcoded 23
        gas_txt = (DIST_DIR / "starter-kit/google_drive_auto_setup.gs").read_text(encoding="utf-8")
        self.assertIn("if (!storedKey) return false;", gas_txt)
        self.assertIn('if (action !== "sync")', gas_txt)
        self.assertIn("function fetchWithRetry_", gas_txt)
        self.assertNotIn("buildWorkspacePayload_(root, 23)", gas_txt)

        # 5. CLI custom case prompt has zero calm7 nail leak & zero empty 直DL: for local-only setup_my_drive assets
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            r_init = subprocess.run(
                [sys.executable, str(CONTENT_DIR / "scripts/setup_my_drive.py"), "--target-dir", str(td), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            root_dir = Path(json.loads(r_init.stdout)["root_dir"])
            cdir = root_dir / "01_案件素材" / "ガジェット充電器X"
            cdir.mkdir(parents=True, exist_ok=True)
            (cdir / "案件メモ.txt").write_text(
                "商品名: ガジェット充電器X\nカテゴリ: ガジェット・家電\n前後比較: NG\n確定事実:\n- 65W出力\n- 折りたたみプラグ\n",
                encoding="utf-8",
            )
            (cdir / "prod.jpg").write_bytes(b"\xff\xd8\xff\xe0jpg")
            (cdir / "demo.mp4").write_bytes(b"ftypmp42")
            r_scan = subprocess.run(
                [sys.executable, str(CONTENT_DIR / "scripts/setup_my_drive.py"), "--target-dir", str(td), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            cfg_path = Path(json.loads(r_scan.stdout)["config_path"])
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            self.assertEqual(cfg["cases"][0]["confirmed_facts"], ["65W出力", "折りたたみプラグ"])
            r_pr = subprocess.run(
                [sys.executable, str(MUSE_STUDIO_CLI), "prompt", "--case-json", str(cfg_path), "--vessel", "T1", "--climax-first"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertNotIn("カームセブン", r_pr.stdout)
            self.assertNotIn("直DL: \n", r_pr.stdout)
            self.assertIn("チャットへ直接添付", r_pr.stdout)
            self.assertIn("@asu_kurashi", r_pr.stdout)

        # 6. Fork reproducibility: build.mjs --base-url rewrites all Fork-facing files cleanly
        with tempfile.TemporaryDirectory() as tmp:
            fork_copy = Path(tmp) / "repo"
            shutil.copytree(
                REPO_ROOT,
                fork_copy,
                ignore=shutil.ignore_patterns(".git", "node_modules", ".venv", "workspace", "dist"),
            )
            fork_url = "https://thirdparty-dev.github.io/my-tiktok-fork"
            r_fork = subprocess.run(
                ["node", "build.mjs", "--base-url", fork_url],
                cwd=str(fork_copy),
                capture_output=True,
                text=True,
                check=True,
            )
            for rel in (
                "llms.txt",
                "starter-kit/google_drive_auto_setup.gs",
                "scripts/install_muse_skill.sh",
                "muse/SKILL.md",
                "muse/SPACE_APP.md",
                "scripts/muse_studio.py",
            ):
                ftxt = (fork_copy / "dist" / rel).read_text(encoding="utf-8")
                self.assertIn(fork_url, ftxt, f"Fork URL missing in dist/{rel}")
                self.assertNotIn("fukushima-cyber.github.io", ftxt, f"Upstream URL leaked in Fork dist/{rel}")

        # 7. Browser E2E: #navDriveSetupBtn opens panel without crash, secret stripping in backup, local-only case prompts photo attachment
        node_v201 = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert');
const html = fs.readFileSync(process.argv[1], 'utf8');
const payloadMatch = html.match(/<script id="osPayload" type="application\/json">([\s\S]*?)<\/script>/);
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/);
const elements = new Map();
function makeEl(id, tag='div') {
  if (elements.has(id)) return elements.get(id);
  const listeners = {}; const attrs = {};
  const el = {
    id, tagName: tag.toUpperCase(), value: '', textContent: '', innerHTML: '', hidden: id === 'driveSetupPanel' || id === 'caseEditorPanel',
    checked: id === 'chkClimaxFirst', disabled: false, open: false, href: '', download: '',
    options: [{ value: '1.0' }, { value: '1.15' }], files: [],
    classList: { add(){}, remove(){}, contains(){ return false; } },
    setAttribute(k, v){ attrs[k] = String(v); }, getAttribute(k){ return attrs[k] ?? null; },
    removeAttribute(k){ delete attrs[k]; }, hasAttribute(k){ return k in attrs; },
    addEventListener(ev, fn){ (listeners[ev] ||= []).push(fn); },
    click(){ (listeners['click'] || []).forEach(fn => fn({ preventDefault(){}, stopPropagation(){}, target: el })); },
    dispatch(ev){ (listeners[ev] || []).forEach(fn => fn({ preventDefault(){}, stopPropagation(){}, target: el })); },
    querySelector(){ return null; }, querySelectorAll(){ return []; },
    appendChild(){}, remove(){}, focus(){}, scrollIntoView(){},
    getContext(){ return new Proxy({}, { get: (t, p) => p === 'measureText' ? () => ({ width: 50 }) : (p === 'createLinearGradient' ? () => ({ addColorStop(){} }) : () => {}) }); }
  };
  elements.set(id, el);
  return el;
}
for (const m of html.matchAll(/\bid="([^"]+)"/g)) makeEl(m[1]);
elements.get('osPayload').textContent = payloadMatch[1];
elements.get('selAudio').value = 'auto_best';
elements.get('selPersona').value = 'auto_persona';
elements.get('selVideoStyle').value = 'auto_mix';
elements.get('selBurnSubs').value = 'yes';
elements.get('inpSpeed').value = '1.15';
elements.get('inpTrimTail').value = '0.45';
elements.get('inpArrowSec').value = '14.5';
elements.get('selPdcaChannel').value = 'screenshot_auto';
const store = new Map();
const copied = [];
const sandbox = {
  console, Math, Date, JSON, RegExp, Error, Promise, Set, Map, Array, Object, Number, String, Boolean, URL, URLSearchParams,
  setTimeout: () => 1, clearTimeout: () => {}, requestAnimationFrame: () => 1, cancelAnimationFrame: () => {},
  encodeURIComponent, decodeURIComponent, parseInt, parseFloat, isNaN, isFinite,
  localStorage: { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)), removeItem: k => store.delete(k) },
  navigator: { clipboard: { writeText: (t) => { copied.push(t); return Promise.resolve(); } } },
  history: { replaceState(){} },
  location: { protocol: 'https:', origin: 'https://thirdparty.github.io', hostname: 'thirdparty.github.io', pathname: '/tiktok-shop-ai-os/', search: '?space=https://www.meta.ai/spaces/demo', hash: '' },
  document: { documentElement: {}, head: { appendChild(){} }, body: { appendChild(){} }, getElementById: id => elements.get(id) || null, querySelector: () => null, querySelectorAll: () => [], createElement: tag => makeEl('_d' + Math.random(), tag) },
  getComputedStyle: () => ({ getPropertyValue: () => '#000' }),
  window: null,
};
sandbox.window = sandbox;
sandbox.window.addEventListener = () => {};
sandbox.window.scrollTo = () => {};
vm.runInNewContext(scriptMatch[1], sandbox);

// #navDriveSetupBtn works without throwing
elements.get('navDriveSetupBtn').click();
assert.strictEqual(elements.get('driveSetupPanel').hidden, false, 'navDriveSetupBtn must open driveSetupPanel');

// ?space= propagates to mobile dock and PDCA link
assert.strictEqual(elements.get('mobileOpenMuseLink').href, 'https://www.meta.ai/spaces/demo');
assert.strictEqual(elements.get('openMusePdcaLink').href, 'https://www.meta.ai/spaces/demo');

// Local-only imported case (empty download_url) must NOT claim 写真添付は不要
const localWs = JSON.stringify({
  schema: 'tiktok_shop_ai_os.user_workspace.v1',
  drive_connection: { mode: 'gas_webapp', gas_webapp_url: 'https://script.google.com/macros/s/abc/exec?key=SECRET123', gas_sync_key: 'SECRET123' },
  cases: [{ product_key: 'loc1', display_name: 'ローカル商品A', short_label: 'ローカル商品A', category: '食品・ドリンク', image_count: 1, first_party_video_count: 1, images: [{ name: 'a.jpg', download_url: '' }], videos: [{ name: 'v.mp4', download_url: '' }], primary_anchor_asset: { name: 'a.jpg', download_url: '' } }]
});
elements.get('inpWorkspaceBackupFile').files = [{ text: () => Promise.resolve(localWs) }];
elements.get('inpWorkspaceBackupFile').dispatch('change');
setImmediate(() => {
  elements.get('inpProduct').value = 'ローカル商品A';
  elements.get('inpProduct').dispatch('input');
  assert.ok(!elements.get('driveSelectedCard').innerHTML.includes('写真添付は不要'), 'Local-only asset must not claim 写真添付は不要');
  assert.ok(elements.get('step1PromptPreview').textContent.includes('チャットへ直接添付'), 'Prompt must guide direct chat attachment for local-only assets');
  // Export backup strips secrets
  elements.get('exportWorkspaceBtn').click();
  assert.ok(copied.length > 0 && !copied[copied.length - 1].includes('SECRET123'), 'Backup export must strip GAS sync key');
  // Reset browser wipes localStorage
  elements.get('resetBrowserWorkspaceBtn').click();
  assert.strictEqual(store.has('tts_studio_user_workspace_v1'), false, 'Reset button must clear localStorage');
  console.log('V201_HARDENING_ALL_OK');
});
"""
        proc_v201 = subprocess.run(["node", "-e", node_v201, str(DIST_DIR / "index.html")], capture_output=True, text=True, check=False)
        self.assertEqual(proc_v201.returncode, 0, f"v20.1 Browser E2E failed:\n{proc_v201.stdout}\n{proc_v201.stderr}")
        self.assertIn("V201_HARDENING_ALL_OK", proc_v201.stdout)

    def test_34_per_user_profile_isolation_and_url_issuer(self) -> None:
        """Per-person ?user= links must isolate localStorage even in the same browser and issue clean links."""
        node_per_user = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert');
const html = fs.readFileSync(process.argv[1], 'utf8');
const payloadMatch = html.match(/<script id="osPayload" type="application\/json">([\s\S]*?)<\/script>/);
const scriptMatch = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/);
const sharedStore = new Map();

function bootWithSearch(search) {
  const elements = new Map();
  function makeEl(id, tag='div') {
    if (elements.has(id)) return elements.get(id);
    const listeners = {}; const attrs = {};
    const el = {
      id, tagName: tag.toUpperCase(), value: '', textContent: '', innerHTML: '',
      hidden: id === 'driveSetupPanel' || id === 'caseEditorPanel' || id === 'activeUserBadge' || id === 'openIssuedPreviewLink',
      checked: id === 'chkClimaxFirst', disabled: false, open: false, href: '', download: '',
      options: [{ value: '1.0' }, { value: '1.15' }], files: [],
      classList: { add(){}, remove(){}, contains(){ return false; } },
      setAttribute(k, v){ attrs[k] = String(v); }, getAttribute(k){ return attrs[k] ?? null; },
      removeAttribute(k){ delete attrs[k]; }, hasAttribute(k){ return k in attrs; },
      addEventListener(ev, fn){ (listeners[ev] ||= []).push(fn); },
      click(){ (listeners['click'] || []).forEach(fn => fn({ preventDefault(){}, stopPropagation(){}, target: el })); },
      dispatch(ev){ (listeners[ev] || []).forEach(fn => fn({ preventDefault(){}, stopPropagation(){}, target: el })); },
      querySelector(){ return null; }, querySelectorAll(){ return []; },
      appendChild(){}, remove(){}, focus(){}, scrollIntoView(){},
      getContext(){ return new Proxy({}, { get: (t, p) => p === 'measureText' ? () => ({ width: 50 }) : (p === 'createLinearGradient' ? () => ({ addColorStop(){} }) : () => {}) }); }
    };
    elements.set(id, el);
    return el;
  }
  for (const m of html.matchAll(/\bid="([^"]+)"/g)) makeEl(m[1]);
  elements.get('osPayload').textContent = payloadMatch[1];
  elements.get('selAudio').value = 'auto_best';
  elements.get('selPersona').value = 'auto_persona';
  elements.get('selVideoStyle').value = 'auto_mix';
  elements.get('selBurnSubs').value = 'yes';
  elements.get('inpSpeed').value = '1.15';
  elements.get('inpTrimTail').value = '0.45';
  elements.get('inpArrowSec').value = '14.5';
  elements.get('selPdcaChannel').value = 'screenshot_auto';
  const copied = [];
  const sandbox = {
    console, Math, Date, JSON, RegExp, Error, Promise, Set, Map, Array, Object, Number, String, Boolean, URL, URLSearchParams,
    setTimeout: () => 1, clearTimeout: () => {}, requestAnimationFrame: () => 1, cancelAnimationFrame: () => {},
    encodeURIComponent, decodeURIComponent, parseInt, parseFloat, isNaN, isFinite,
    localStorage: {
      getItem: k => sharedStore.has(k) ? sharedStore.get(k) : null,
      setItem: (k, v) => sharedStore.set(k, String(v)),
      removeItem: k => sharedStore.delete(k)
    },
    navigator: { clipboard: { writeText: (t) => { copied.push(t); return Promise.resolve(); } } },
    history: { replaceState(){} },
    location: { protocol: 'https:', origin: 'https://fukushima-cyber.github.io', hostname: 'fukushima-cyber.github.io', pathname: '/tiktok-shop-ai-os/', search, hash: '' },
    document: { documentElement: {}, head: { appendChild(){} }, body: { appendChild(){} }, getElementById: id => elements.get(id) || null, querySelector: () => null, querySelectorAll: () => [], createElement: tag => makeEl('_d' + Math.random(), tag) },
    getComputedStyle: () => ({ getPropertyValue: () => '#000' }),
    window: null,
  };
  sandbox.window = sandbox;
  sandbox.window.addEventListener = () => {};
  sandbox.window.scrollTo = () => {};
  vm.runInNewContext(scriptMatch[1], sandbox);
  return { elements, copied };
}

// 1. User A (?user=tanaka) opens clean workspace, sees badge, registers a case
const tanaka = bootWithSearch('?user=tanaka');
assert.strictEqual(tanaka.elements.get('activeUserBadge').hidden, false);
assert.strictEqual(tanaka.elements.get('activeUserBadge').textContent, '専用スペース：tanaka');
tanaka.elements.get('inpCaseName').value = '田中さん限定商品';
tanaka.elements.get('selCaseCategory').value = 'ヘアケア';
tanaka.elements.get('saveCaseBtn').click();
assert.ok(sharedStore.has('tts_studio_user_workspace_v1::tanaka'), 'Tanaka workspace key must exist');
assert.strictEqual(sharedStore.has('tts_studio_user_workspace_v1'), false, 'Default key must stay untouched');

// 2. User B (?user=sato) opens in the EXACT SAME browser -> starts completely empty!
const sato = bootWithSearch('?user=sato');
assert.strictEqual(sato.elements.get('activeUserBadge').textContent, '専用スペース：sato');
assert.ok(!sato.elements.get('driveProductPills').innerHTML.includes('田中さん限定商品'), 'Sato must not see Tanaka cases');
sato.elements.get('inpCaseName').value = '佐藤さん限定商品';
sato.elements.get('selCaseCategory').value = 'その他';
sato.elements.get('saveCaseBtn').click();
assert.ok(sharedStore.has('tts_studio_user_workspace_v1::sato'), 'Sato workspace key must exist');

// 3. Resetting Tanaka ONLY clears Tanaka, preserving Sato!
tanaka.elements.get('resetBrowserWorkspaceBtn').click();
assert.strictEqual(sharedStore.has('tts_studio_user_workspace_v1::tanaka'), false, 'Tanaka key must be cleared');
assert.strictEqual(sharedStore.has('tts_studio_user_workspace_v1::sato'), true, 'Sato key must stay intact');

// 4. Bulk URL Issuer generates clean per-user URLs and ready-to-send onboarding message
const admin = bootWithSearch('');
admin.elements.get('inpIssueUsers').value = '田中\n佐藤';
admin.elements.get('inpIssueUsers').dispatch('input');
const issuedTxt = admin.elements.get('issuedLinksOutput').textContent;
assert.ok(issuedTxt.includes('?user=%E7%94%B0%E4%B8%AD'), 'Must emit encoded Tanaka link: ' + issuedTxt);
assert.ok(issuedTxt.includes('?user=%E4%BD%90%E8%97%A4'), 'Must emit encoded Sato link: ' + issuedTxt);
admin.elements.get('copyIssuedMessageBtn').click();
assert.ok(admin.copied.length > 0 && admin.copied[admin.copied.length - 1].includes('はじめての使い方'), 'Must copy onboarding message');
console.log('PER_USER_ISOLATION_OK');
"""
        proc = subprocess.run(["node", "-e", node_per_user, str(DIST_DIR / "index.html")], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"Per-user isolation E2E failed:\n{proc.stdout}\n{proc.stderr}")
        self.assertIn("PER_USER_ISOLATION_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
