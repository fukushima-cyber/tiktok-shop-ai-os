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
                            {"start": 16.0, "end": 19.5, "text": "ありがとう黒豚肉汁餃子", "accent": "ありがとう"},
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
        self.assertIn("(OS v9.2)", html)
        llms_head = (DIST_DIR / "llms.txt").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("v9.2", llms_head)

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
        for jargon in ("MOL", "MOA", "EX-005", "EX-007", "EX-011", "PAYOFF", "CHOOSE", "Foley", "POV", "Monid", "JSON", "CTA", "CTR", "オーガニック", "AI肌変化BA"):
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

        # Also verify clean catalog entries contain zero CTA jargon or broken ASR typos
        live = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        for entry in live["entries"]:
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
                    {"start": 3.5, "end": 5.2, "text": "ありがとうカームセブン", "accent": "ありがとう"},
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
        cases_db = json.loads((DIST_DIR / "data/cases_db.v1.json").read_text(encoding="utf-8"))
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

        # 4. Verify browser finisher v9.5 reference telop, sticker arrow bounce & clip_trims sync
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn("let fontSize = 64;", html)
        self.assertIn("const SUBTITLE_POS_Y = { center: 980, lower: 1310, upper: 420 };", html)
        self.assertIn("const ACCENT_SCALE = 1.12;", html)
        self.assertNotIn("const PILL_GAP = 22;", html)
        self.assertNotIn("drawRoundedPill(", html)
        self.assertIn("parseTelopSegments(", html)
        self.assertIn("Math.round(14 * (0.5 + 0.5 * Math.sin(8.8 * timelineSec)))", html)
        self.assertIn("const ax = 108 - bounce;", html)
        self.assertIn("const ay = 1595 + bounce;", html)
        self.assertIn("finisherPlan.clip_trims", html)
        self.assertIn("videoEl.currentTime = cStart;", html)
        self.assertIn("videoEl.currentTime >= cEnd", html)
        self.assertIn("trimmedOffset += (cEnd - cStart);", html)

    def test_10_v94_sticker_exclusion_dropper_copy_pill_gap_and_position_support(self) -> None:
        import importlib.util
        from PIL import Image, ImageDraw

        # 1. Verify calm7 yellow "第1位" sticker clips are excluded from drive_assets_live.v1.json
        sync_spec = importlib.util.spec_from_file_location("sync_drive_assets", CONTENT_DIR / "scripts" / "sync_drive_assets.py")
        assert sync_spec is not None and sync_spec.loader is not None
        sync_mod = importlib.util.module_from_spec(sync_spec)
        sync_spec.loader.exec_module(sync_mod)

        calm_meta = sync_mod.KNOWN_PRODUCT_META["カームセブン素材"]
        excluded_ids = calm_meta.get("exclude_file_ids", {})
        self.assertGreaterEqual(len(excluded_ids), 13)
        self.assertIn("1Y1z8okmT2XdAR03j5FkZxrf8YnBONoj5", excluded_ids)  # FCAE3FA0
        self.assertIn("1aJayS3VBlWruh4xjQ6vmpJg0MDElau6F", excluded_ids)  # 021FE056
        self.assertIn("1dahYD2vkQL-RRcHbxVeR__R7e141DGBB", excluded_ids)  # 85B10F02
        for reason in excluded_ids.values():
            self.assertEqual(reason, "外箱の未確認「第1位」シール映り込み除外")

        drive = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        calm_entry = next(p for p in drive["usable_products"] if p["product_key"] == "calm7")
        calm_video_ids = {v["id"] for v in calm_entry["videos"]}
        self.assertEqual(calm_entry["first_party_video_count"], 5)
        self.assertEqual(calm_video_ids & set(excluded_ids.keys()), set())
        self.assertEqual(calm_entry["primary_anchor_asset"]["id"], "1tL9qS6JcAtMoSYblupRa7hoEfn_TqXOa")

        # 2. Verify dropper-bottle accuracy (zero "2プッシュ" in llms.txt, SCRIPT_HANDBOOK.md, cases_db.v1.json)
        for rel in ("llms.txt", "muse/SCRIPT_HANDBOOK.md", "data/cases_db.v1.json"):
            txt = (DIST_DIR / rel).read_text(encoding="utf-8")
            self.assertNotIn("2プッシュ", txt, f"Dropper bottle physical mismatch ('2プッシュ') still in {rel}")
        self.assertIn("ドバっと出しすぎると重いけど", (DIST_DIR / "llms.txt").read_text(encoding="utf-8"))
        self.assertIn("ドバっと出しすぎると重いけど", (DIST_DIR / "muse/SCRIPT_HANDBOOK.md").read_text(encoding="utf-8"))

        # 3. Verify v9.5 zero-gap inline emphasis, compact 64px sizing & position ("center" | "lower" | "upper")
        fin_spec = importlib.util.spec_from_file_location("muse_vm_finisher", MUSE_VM_FINISHER)
        assert fin_spec is not None and fin_spec.loader is not None
        fin = importlib.util.module_from_spec(fin_spec)
        fin_spec.loader.exec_module(fin)

        self.assertEqual(fin.SUBTITLE_FONT_SIZE, 64)
        self.assertEqual(fin.SUBTITLE_MAX_WIDTH, 820)
        self.assertFalse(hasattr(fin, "PILL_GAP"))
        self.assertFalse(hasattr(fin, "ACCENT_RGBA"))
        self.assertEqual(fin.resolve_subtitle_base_y("center"), 980)
        self.assertEqual(fin.resolve_subtitle_base_y("lower"), 1310)
        self.assertEqual(fin.resolve_subtitle_base_y("upper"), 420)
        self.assertEqual((fin.ARROW_TIP_X, fin.ARROW_TIP_Y), (108, 1595))
        self.assertEqual((fin.ARROW_TAIL_X, fin.ARROW_TAIL_Y), (206, 1497))

        dummy_img = Image.new("RGBA", (fin.CANVAS_W, fin.CANVAS_H), (0, 0, 0, 0))
        dummy_draw = ImageDraw.Draw(dummy_img)
        fpath = fin.detect_japanese_font()
        for sample_ln, sample_acc in [
            ("ありがとうカームセブン", "カームセブン"),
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
                    text="ありがとうカームセブン",
                    accent="カームセブン",
                    out_path=tmp_path / f"sub_{pos}.png",
                    position=pos,
                )
                im = Image.open(out_png)
                alpha = im.getchannel("A")
                bbox = alpha.getbbox()
                self.assertIsNotNone(bbox)
                assert bbox is not None
                centroids[pos] = (bbox[1] + bbox[3]) / 2.0
            self.assertLess(abs(centroids["upper"] - 420), 40)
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
            self.assertGreater(sum(1 for r, g, b, a in ppix if a > 220 and r > 235 and g < 150 and b > 110), 250)
            self.assertGreater(sum(1 for r, g, b, a in ppix if a > 240 and r > 245 and g > 245 and b > 245), 500)

            cyan_png = fin.render_subtitle_card_png(
                text="見た目は{{cyan:濃厚}}なのに",
                accent="",
                out_path=tmp_path / "t_cyan.png",
            )
            cpix = sample_pixels(cyan_png)
            self.assertGreater(sum(1 for r, g, b, a in cpix if a > 220 and r < 140 and g > 175 and b > 220), 200)
            self.assertGreater(sum(1 for r, g, b, a in cpix if a > 240 and r > 245 and g > 245 and b > 245), 500)

            # 2. mincho_editorial + tilt + champagne-gold accent
            mincho_png = fin.render_subtitle_card_png(
                text="ドバっと出すと\n正直重いけど",
                accent="正直重い",
                style="mincho_editorial",
                angle=-3.5,
                out_path=tmp_path / "t_mincho.png",
            )
            mpix = sample_pixels(mincho_png)
            self.assertGreater(sum(1 for r, g, b, a in mpix if a > 220 and r > 240 and g > 215 and 95 <= b <= 190), 150)

            # 3. Sticker arrow PNG has vivid red #F42A35 fill, white border, and click-burst ticks
            arrow_png = fin.render_arrow_overlay_png(tmp_path / "t_arrow.png")
            apix = sample_pixels(arrow_png)
            self.assertGreater(sum(1 for r, g, b, a in apix if a > 230 and r > 225 and g < 70 and b < 75), 1500)
            self.assertGreater(sum(1 for r, g, b, a in apix if a > 230 and r > 245 and g > 245 and b > 245), 1500)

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
                    {"start": 2.4, "end": 3.7, "text": "ありがとう\nカームセブン", "accent": "カームセブン", "position": "upper"},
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


if __name__ == "__main__":
    unittest.main()
