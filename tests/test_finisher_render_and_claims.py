#!/usr/bin/env python3
"""仕上げの実書き出し、表示の根拠、PDCAの保留、公開ファイルの中身を確かめる回帰テスト。"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content"
SCRIPTS_DIR = CONTENT_DIR / "scripts"
DIST_DIR = REPO_ROOT / "dist"


def load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FINISHER = load_script("muse_vm_finisher")
FFMPEG = FINISHER.find_ffmpeg_binary()
FFPROBE = FINISHER.find_ffprobe_binary()


@unittest.skipUnless(FFMPEG and FFPROBE, "ffmpeg / ffprobe が無い環境では実書き出しを確認できない")
class TestFinisherRealRender(unittest.TestCase):
    """llms.txt に載せた見本JSONを、そのまま実動画へ合成する。"""

    @staticmethod
    def _sample_plan() -> dict[str, Any]:
        llms = (DIST_DIR / "llms.txt").read_text(encoding="utf-8")
        block = re.search(r"```json\s*([\s\S]*?)```", llms)
        assert block is not None
        return json.loads(block.group(1))

    def _render(self, sizes: list[str], seconds: float) -> None:
        plan = self._sample_plan()
        self.assertTrue(plan.get("jet_cut"))
        self.assertNotIn("clip_trims", plan)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            clips: list[str] = []
            for i, size in enumerate(sizes):
                clip = tmp_path / f"clip{i}.mp4"
                subprocess.run(
                    [
                        FFMPEG, "-v", "error", "-y",
                        "-f", "lavfi", "-i", f"testsrc2=size={size}:rate=30:duration={seconds}",
                        "-f", "lavfi", "-i", f"sine=frequency=440:duration={seconds}",
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-shortest", str(clip),
                    ],
                    check=True,
                )
                clips.append(str(clip))
            plan_path = tmp_path / "plan.json"
            plan_path.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
            out = tmp_path / "out.mp4"
            res = subprocess.run(
                [
                    sys.executable, str(SCRIPTS_DIR / "muse_vm_finisher.py"),
                    "--clips", *clips, "--plan", str(plan_path), "--out", str(out),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr[-1500:])
            probe = json.loads(
                subprocess.run(
                    [
                        FFPROBE, "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,sample_aspect_ratio:format=duration",
                        "-of", "json", str(out),
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
            )
            video = next(s for s in probe["streams"] if s["codec_type"] == "video")
            self.assertEqual((video["width"], video["height"]), (1080, 1920))
            self.assertEqual(video["sample_aspect_ratio"], "1:1")
            self.assertTrue(any(s["codec_type"] == "audio" for s in probe["streams"]))
            tail = float(plan["trim_tail_sec"])
            want = len(sizes) * (seconds - tail) / float(plan["speed"])
            self.assertAlmostEqual(float(probe["format"]["duration"]), want, delta=0.3)

    def test_llms_sample_renders_single_clip(self) -> None:
        self._render(["1080x1920"], 5.0)

    def test_llms_sample_renders_two_clips_of_different_sizes(self) -> None:
        self._render(["720x1280", "1280x720"], 3.0)



class TestViewsPerDay(unittest.TestCase):
    def test_views_per_day_uses_latest_views_and_run_date(self) -> None:
        sync = load_script("sync_winning_db")
        today = dt.date.today()
        posted = (today - dt.timedelta(days=10)).isoformat()
        vid = "7700000000000000001"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "videos.json").write_text(
                json.dumps(
                    {
                        vid: {
                            "id": vid,
                            "url": f"https://www.tiktok.com/@sample/video/{vid}",
                            "author": {"handle": "sample"},
                            "views": 40000,
                            "likes": 100,
                            "text": "折りたたみ傘を開くところ",
                            "postedAt": posted,
                            "last_seen_at": today.isoformat(),
                            "metrics": {"is_good": True, "period": "直近1ヶ月"},
                        }
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            # 分析時点の古い1日平均が残っていても、掲載値には使わない
            (tmp_path / "master_100.jsonl").write_text(
                json.dumps(
                    {
                        "id": vid,
                        "handle": "sample",
                        "views": 1000,
                        "views_per_day": 99999,
                        "age_days": 1,
                        "hook_text": "0〜2秒 折りたたみ傘を片手で開いて見せる",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            with mock.patch.multiple(
                sync,
                VAULT_DATA_DIR=tmp_path,
                ANALYSIS_DIR=tmp_path,
                CONTENT_DATA_DIR=tmp_path,
                WINNING_100_PATH=tmp_path / "winning_videos_100.json",
            ):
                payload = sync.build_live_payload()
        entry = next(e for e in payload["entries"] if e["id"] == vid)
        self.assertEqual(entry["views_per_day"], 4000)
        self.assertEqual(entry["views_checked_at"], today.isoformat())
        self.assertEqual(payload["stats"]["latest_entry_posted_at"], posted)

    def test_script_pairs_do_not_carry_fixed_view_counts(self) -> None:
        pairs = json.loads((CONTENT_DIR / "data/script_pairs.v1.json").read_text(encoding="utf-8"))
        for item in [*pairs["exemplars"], *(p["higher"] for p in pairs["pairs"])]:
            self.assertNotIn("views_per_day", item)


class TestAuditListedTerms(unittest.TestCase):
    def _audit(self, text: str) -> tuple[int, dict[str, Any]]:
        res = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "muse_studio.py"), "audit", "--text", text],
            capture_output=True,
            text=True,
            check=False,
        )
        return res.returncode, json.loads(res.stdout)

    def test_efficacy_claims_are_blocked(self) -> None:
        for text in ("シワ改善", "アトピーに効く", "髪が生えてきた"):
            with self.subTest(text=text):
                code, result = self._audit(text)
                self.assertEqual(code, 2)
                self.assertEqual(result["status"], "BLOCKED_OUTER_LOCK")

    def test_ordinary_text_is_not_blocked_and_result_is_not_a_guarantee(self) -> None:
        for text in ("髪の生え際まで乾かしやすい", "服のシワが伸びる", "朝の支度が1つ減った"):
            with self.subTest(text=text):
                code, result = self._audit(text)
                self.assertEqual(code, 0, result)
                self.assertNotEqual(result["status"], "PASS")
                self.assertIn("保証しません", result["note"])


def page_script() -> str:
    html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
    match = re.search(r"<script>([\s\S]*?)</script>", html)
    assert match is not None
    return match.group(1)


def page_function(name: str) -> str:
    match = re.search(rf"^      (?:async )?function {name}\([\s\S]*?^      \}}$", page_script(), re.M)
    assert match is not None, name
    return match.group(0)


def run_node(code: str) -> Any:
    proc = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=False, timeout=30)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


# (channel, views, orders, 2秒維持率, 離脱秒, CTR) -> 判定
PDCA_CASES: list[tuple[tuple[Any, ...], str]] = [
    (("organic", 8500, 0, None, None, None), "HOLD_NEED_METRICS"),
    (("organic", 8500, 0, 45, None, None), "HOLD_NEED_METRICS"),
    (("organic", 8500, 0, None, None, 0.4), "HOLD_NEED_METRICS"),
    (("organic", 500, 0, None, None, None), "HOLD_NEED_METRICS"),
    (("ad", 5000, 0, None, None, None), "HOLD_NEED_METRICS"),
    (("ad", 5000, 0, None, None, 0.5), "HOLD_NEED_METRICS"),
    (("organic", 8500, 0, 45, None, 0.4), "CLOSING_SWAP"),
    (("organic", 500, 0, 20, None, None), "HOOK_SWAP_3"),
    (("organic", 8500, 0, None, None, 2.4), "PAGE_MISMATCH_STOP"),
    (("organic", 8500, 0, None, 7.5, None), "MID_CLIFF_SWAP"),
    (("organic", 5000, 2, None, None, None), "WINNER_SCALE_3"),
]


class TestPdcaHold(unittest.TestCase):
    def test_cli_holds_when_metrics_are_missing(self) -> None:
        studio = load_script("muse_studio")
        for (channel, views, orders, ret, cliff, ctr), want in PDCA_CASES:
            with self.subTest(channel=channel, views=views, ret=ret, cliff=cliff, ctr=ctr):
                self.assertEqual(studio.diagnose_48h(views, orders, ret, cliff, ctr, channel, "unknown")[0], want)

    def test_cli_does_not_print_swap_prompt_on_hold(self) -> None:
        res = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "muse_studio.py"), "pdca", "--product", "傘", "--views", "8500"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("HOLD_NEED_METRICS", res.stdout)
        self.assertNotIn("1変数差し替えだけを実行・生成", res.stdout)

    def test_page_holds_when_metrics_are_missing(self) -> None:
        helper = re.search(r"^      function holdNeedMetrics\([\s\S]*?^      \}$", page_script(), re.M)
        rows = [[*case, want] for case, want in PDCA_CASES]
        code = (
            (helper.group(0) if helper else "")
            + page_function("diagnosePdca")
            + page_function("buildPromptText")
            + """
const els = {};
const document = { getElementById: (id) => (els[id] = els[id] || { value: '', hidden: false }) };
const BASE = ''; const activeMode = 'pdca'; const esc = String;
const text = (v) => (v === null ? '' : String(v));
const out = ROWS.map(([channel, views, orders, ret, cliff, ctr]) => {
  document.getElementById('selPdcaChannel').value = channel === 'ad' ? 'ad_ng' : channel;
  document.getElementById('inpViews').value = text(views);
  document.getElementById('inpOrders').value = text(orders);
  document.getElementById('inpRet2s').value = text(ret);
  document.getElementById('inpCliffSec').value = text(cliff);
  document.getElementById('inpCtr').value = text(ctr);
  return [diagnosePdca().code, buildPromptText()];
});
console.log(JSON.stringify(out));
""".replace("ROWS", json.dumps(rows))
        )
        for (case, want), (got, prompt) in zip(PDCA_CASES, run_node(code)):
            with self.subTest(case=case):
                self.assertEqual(got, want)
                self.assertEqual("差し替えだけを実行・生成" in prompt, not want.startswith("HOLD_"))


RECORDING_HARNESS = """
const listeners = {};
const els = {};
const document = {
  hidden: false,
  getElementById: (id) => (els[id] = els[id] || { value: '', disabled: false, focus() {} }),
  addEventListener: (type, fn) => { (listeners[type] = listeners[type] || []).push(fn); },
  removeEventListener: (type, fn) => { listeners[type] = (listeners[type] || []).filter((f) => f !== fn); },
  createElement: () => video,
};
const video = {
  duration: 4, paused: true, ended: false, playbackRate: 1, _t: 0,
  set src(_v) { setTimeout(() => this.onloadedmetadata(), 0); },
  get currentTime() { return this._t; },
  set currentTime(v) { this._t = v; setTimeout(() => this.onseeked && this.onseeked(), 0); },
  async play() { this.paused = false; },
  pause() { this.paused = true; },
};
let frames = 0;
const requestAnimationFrame = (fn) => setTimeout(() => {
  frames += 1;
  if (!video.paused) video._t += 0.5;
  if (HIDE && frames === 3) {
    document.hidden = true; (listeners.visibilitychange || []).forEach((f) => f());
    document.hidden = false; (listeners.visibilitychange || []).forEach((f) => f());
  }
  fn();
}, 0);
const cancelAnimationFrame = () => {};
class MediaRecorder {
  constructor() { this.state = 'inactive'; recorders.push(this); }
  start() { this.state = 'recording'; }
  stop() { this.state = 'inactive'; if (this.onstop) this.onstop(); }
}
const recorders = [];
class MediaStream {}
const node = { connect() {} };
class AudioContext {
  createMediaStreamDestination() { return { stream: { getAudioTracks: () => [] } }; }
  createMediaElementSource() { return node; }
  async resume() {}
  async close() {}
}
const window = { AudioContext };
const URL = { createObjectURL: () => 'blob:x', revokeObjectURL() {} };
const canvas = { captureStream: () => ({ getVideoTracks: () => [] }) };
const clipFiles = [{}];
const finisherPlan = null;
let isRendering = false;
const previewAnimId = 0;
const dlLink = { hidden: true };
const statusEl = {};
const stepProgress = { step3Exported: false };
const updateStepperUi = () => {}; const showToast = () => {};
const drawCoverVideo = () => {}; const drawOverlays = () => {};
const normalizeJetSubtitles = (x) => x; const pickSupportedMime = () => 'video/mp4';
renderFinishedVideo(true).then(() => console.log(JSON.stringify({
  linkHidden: dlLink.hidden, exported: stepProgress.step3Exported, status: statusEl.textContent,
  busy: isRendering, recorder: recorders[0].state, listeners: (listeners.visibilitychange || []).length,
})));
"""


class TestRecordingInterruptedByHiddenTab(unittest.TestCase):
    def _record(self, hide: bool) -> dict[str, Any]:
        harness = RECORDING_HARNESS.replace("HIDE", "true" if hide else "false")
        return run_node(page_function("renderFinishedVideo") + harness)

    def test_hidden_tab_is_not_treated_as_finished(self) -> None:
        got = self._record(hide=True)
        self.assertTrue(got["linkHidden"])
        self.assertFalse(got["exported"])
        self.assertIn("もう一度", got["status"])
        self.assertEqual((got["busy"], got["recorder"], got["listeners"]), (False, "inactive", 0))

    def test_visible_tab_finishes(self) -> None:
        got = self._record(hide=False)
        self.assertFalse(got["linkHidden"])
        self.assertTrue(got["exported"])
        self.assertIn("完成しました", got["status"])
        self.assertEqual(got["listeners"], 0)


class TestPublishedText(unittest.TestCase):
    @staticmethod
    def _published() -> list[tuple[str, str]]:
        return [
            (str(p.relative_to(DIST_DIR)), p.read_text(encoding="utf-8"))
            for p in sorted(DIST_DIR.rglob("*"))
            if p.is_file() and p.suffix in {".html", ".txt", ".md", ".json", ".py", ".sh"}
        ]

    def test_no_unsupported_rates_or_safety_guarantees(self) -> None:
        pattern = re.compile(
            r"S\+A(?:勝)?率|違反・禁止型0件|違反0件|ノイズ(?:データ)? ?0件|DBから完全(?:排除|除外|削除)|"
            r"安全に転用|安全な台本|絶対法則|純粋クリーン"
        )
        texts = [*self._published(), ("README.md", (REPO_ROOT / "README.md").read_text(encoding="utf-8"))]
        for name, text in texts:
            found = pattern.search(text)
            self.assertIsNone(found, f"{name}: {found.group(0) if found else ''}")

    def test_catalog_states_how_entries_are_chosen(self) -> None:
        live = json.loads((DIST_DIR / "data/winning_hooks_live.v1.json").read_text(encoding="utf-8"))
        html = (DIST_DIR / "index.html").read_text(encoding="utf-8")
        self.assertIn(f"選んだ{len(live['entries'])}本です", html)
        self.assertIn(live["stats"]["latest_entry_posted_at"], html)
        self.assertIn("自動で増えるわけではありません", html)

    def test_no_private_links_or_local_paths(self) -> None:
        pattern = re.compile(r"docs\.google\.com/spreadsheets/d/[A-Za-z0-9_-]{20,}|/Users/[A-Za-z0-9._-]+")
        for name, text in self._published():
            self.assertIsNone(pattern.search(text), name)

    def test_reference_folders_have_no_link(self) -> None:
        drive = json.loads((DIST_DIR / "data/drive_assets_live.v1.json").read_text(encoding="utf-8"))
        self.assertTrue(drive["reference_only_folders"])
        for ref in drive["reference_only_folders"]:
            self.assertEqual(set(ref), {"folder_name", "usable_for_video", "rule"})
        for prod in drive["usable_products"]:
            self.assertTrue(prod["folder_url"].startswith("https://drive.google.com/drive/folders/"))


class TestSheetIdFallback(unittest.TestCase):
    def test_sheet_id_comes_from_env_then_local_state_then_empty(self) -> None:
        sheet_db = load_script("sheet_db")
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state.json"
            with mock.patch.object(sheet_db, "COLLECTOR_STATE_PATH", state), mock.patch.dict(os.environ):
                os.environ.pop("TIKTOK_SHOP_SHEET_ID", None)
                self.assertEqual(sheet_db.default_sheet_id(), "")
                state.write_text(json.dumps({"spreadsheet_id": "from-state"}), encoding="utf-8")
                self.assertEqual(sheet_db.default_sheet_id(), "from-state")
                os.environ["TIKTOK_SHOP_SHEET_ID"] = "from-env"
                self.assertEqual(sheet_db.default_sheet_id(), "from-env")


if __name__ == "__main__":
    unittest.main()
