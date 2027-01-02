#!/usr/bin/env python3
"""
Starter Kit Asset & Manifest Builder (`build_starter_kit.py`) for TikTok Shop AI OS v20.0.

Deterministically builds 100% redistributable (MIT / CC0 / SIL OFL 1.1) generic starter assets
that are pre-populated into every user's personal Google Drive ("TikTok Shop Studio（マイ素材ドライブ）"):
  - 5 SIL OFL 1.1 fonts + 4 license docs (referenced from content/fonts/ without duplicating .ttf files)
  - 4 Pillow-rendered MIT/CC0 arrow & guide overlays (content/starter-kit/arrows/)
  - 6 procedurally synthesized CC0 PCM WAV sound effects (content/starter-kit/sfx/)
  - 2 compact 1080x1920 30fps yuv420p bt709 H.264 MP4 background clips (content/starter-kit/broll/)
  - 2 case folder guide & memo templates (content/starter-kit/templates/)
  - Google Apps Script zero-GCP auto-provisioner (content/starter-kit/google_drive_auto_setup.gs)
  - Unified manifest (content/starter-kit/manifest.json)
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import random
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DIR = REPO_ROOT / "content"
FONTS_DIR = CONTENT_DIR / "fonts"
STARTER_DIR = CONTENT_DIR / "starter-kit"
ARROWS_DIR = STARTER_DIR / "arrows"
SFX_DIR = STARTER_DIR / "sfx"
BROLL_DIR = STARTER_DIR / "broll"
TEMPLATES_DIR = STARTER_DIR / "templates"
GAS_PATH = STARTER_DIR / "google_drive_auto_setup.gs"
MANIFEST_PATH = STARTER_DIR / "manifest.json"

DRIVE_ROOT_DEFAULT_NAME = "TikTok Shop Studio（マイ素材ドライブ）"

DRIVE_FOLDERS = [
    "01_案件素材",
    "02_動画素材共通",
    "02_動画素材共通/フォント",
    "02_動画素材共通/矢印・ガイドパーツ",
    "02_動画素材共通/効果音（CC0汎用SE）",
    "02_動画素材共通/汎用背景クリップ",
]

FFMPEG_FALLBACK_PATHS = [
    str(Path.home() / ".local/share/reason/desktop/ffmpeg/9.1/ffmpeg"),
    "/opt/homebrew/bin/ffmpeg",
    "/usr/local/bin/ffmpeg",
]


def find_ffmpeg_binary() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    for cand in FFMPEG_FALLBACK_PATHS:
        if Path(cand).is_file():
            return cand
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return exe
    except Exception:
        pass
    return ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# 1. Pillow Arrow & Guide Overlay Generators (MIT / CC0)
# ---------------------------------------------------------------------------

def _draw_thick_arrow(
    draw: Any,
    pts: list[tuple[float, float]],
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int],
    outline_px: int = 8,
) -> None:
    for dx in range(-outline_px, outline_px + 1):
        for dy in range(-outline_px, outline_px + 1):
            if dx * dx + dy * dy <= outline_px * outline_px:
                shifted = [(x + dx, y + dy) for (x, y) in pts]
                draw.polygon(shifted, fill=outline)
    draw.polygon(pts, fill=fill)


def _generate_arrow_red_straight_down(out_path: Path) -> None:
    from PIL import Image, ImageDraw

    w, h = 240, 260
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    pts = [
        (92, 24),
        (148, 24),
        (148, 138),
        (198, 138),
        (120, 232),
        (42, 138),
        (92, 138),
    ]
    _draw_thick_arrow(draw, pts, fill=(244, 36, 52, 255), outline=(255, 255, 255, 255), outline_px=9)
    im.save(out_path, format="PNG", optimize=True)


def _generate_arrow_red_bl_diagonal(out_path: Path) -> None:
    from PIL import Image, ImageDraw

    w, h = 280, 280
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    # 45-degree diagonal arrow pointing bottom-left
    cx, cy = 140.0, 140.0
    base_pts = [
        (-26, -98),
        (26, -98),
        (26, 8),
        (72, 8),
        (0, 98),
        (-72, 8),
        (-26, 8),
    ]
    angle = math.radians(40)
    ca, sa = math.cos(angle), math.sin(angle)
    rot_pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for (x, y) in base_pts]
    _draw_thick_arrow(draw, rot_pts, fill=(244, 36, 52, 255), outline=(255, 255, 255, 255), outline_px=9)
    im.save(out_path, format="PNG", optimize=True)


def _generate_arrow_white_bounce_bl_gif(out_path: Path) -> None:
    from PIL import Image, ImageDraw

    w, h = 220, 260
    frames: list[Image.Image] = []
    n_frames = 12
    for i in range(n_frames):
        phase = (i / n_frames) * 2.0 * math.pi
        dy = round(14.0 * (0.5 + 0.5 * math.sin(phase)))
        frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(frame)
        pts = [
            (84, 24 + dy),
            (136, 24 + dy),
            (136, 128 + dy),
            (182, 128 + dy),
            (110, 214 + dy),
            (38, 128 + dy),
            (84, 128 + dy),
        ]
        _draw_thick_arrow(draw, pts, fill=(255, 255, 255, 255), outline=(20, 24, 32, 255), outline_px=8)
        frames.append(frame)
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=55,
        loop=0,
        disposal=2,
        transparency=0,
    )


def _generate_cta_guide_pill(out_path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    w, h = 360, 220
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    font_path = FONTS_DIR / "MPLUSRounded1c-Black.ttf"
    font = (
        ImageFont.truetype(str(font_path), 40)
        if font_path.is_file()
        else ImageFont.load_default()
    )
    label = "ここから買えるよ"
    bbox = draw.textbbox((0, 0), label, font=font, stroke_width=6)
    tw = bbox[2] - bbox[0]
    tx = (w - tw) / 2.0 - bbox[0]
    ty = 20.0 - bbox[1]
    draw.text(
        (tx, ty),
        label,
        font=font,
        fill=(255, 255, 255, 255),
        stroke_width=7,
        stroke_fill=(20, 24, 32, 255),
    )
    pts = [
        (156, 86),
        (204, 86),
        (204, 148),
        (238, 148),
        (180, 206),
        (122, 148),
        (156, 148),
    ]
    _draw_thick_arrow(draw, pts, fill=(244, 36, 52, 255), outline=(255, 255, 255, 255), outline_px=7)
    im.save(out_path, format="PNG", optimize=True)


# ---------------------------------------------------------------------------
# 2. Procedural 100% Original CC0 PCM WAV Sound Effect Synthesizer
# ---------------------------------------------------------------------------

SAMPLE_RATE = 48000


def _write_mono_wav(out_path: Path, samples: list[float]) -> None:
    clamped = [max(-0.95, min(0.95, float(s))) for s in samples]
    pcm = struct.pack(f"<{len(clamped)}h", *[int(s * 32767.0) for s in clamped])
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm)


def _synth_whip_flash(out_path: Path) -> None:
    dur = 0.24
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(2001)
    samples: list[float] = []
    lp = 0.0
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        u = t / dur
        env = math.sin(math.pi * u) ** 1.4
        # Smooth upward-then-downward sweep tone + filtered breath noise
        freq = 320.0 + 1850.0 * math.sin(math.pi * u) ** 1.2
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        raw_noise = rng.uniform(-1.0, 1.0)
        alpha = 0.08 + 0.32 * math.sin(math.pi * u)
        lp = lp + alpha * (raw_noise - lp)
        val = env * (0.42 * lp + 0.34 * math.sin(phase))
        samples.append(val)
    _write_mono_wav(out_path, samples)


def _synth_pa_pop(out_path: Path) -> None:
    dur = 0.14
    n = int(SAMPLE_RATE * dur)
    samples: list[float] = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        u = t / dur
        env = min(1.0, t / 0.008) * math.exp(-u * 6.5)
        freq = 440.0 + 760.0 * (1.0 - math.exp(-u * 8.0))
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        val = env * (0.72 * math.sin(phase) + 0.20 * math.sin(2.0 * phase))
        samples.append(val)
    _write_mono_wav(out_path, samples)


def _synth_pikon_point(out_path: Path) -> None:
    dur = 0.28
    n = int(SAMPLE_RATE * dur)
    samples: list[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        if t < 0.12:
            env1 = min(1.0, t / 0.005) * math.exp(-t * 22.0)
            val += env1 * 0.55 * math.sin(2.0 * math.pi * 1046.5 * t)
        if t >= 0.075:
            t2 = t - 0.075
            env2 = min(1.0, t2 / 0.005) * math.exp(-t2 * 14.0)
            val += env2 * (0.62 * math.sin(2.0 * math.pi * 1567.98 * t2) + 0.18 * math.sin(2.0 * math.pi * 3135.96 * t2))
        samples.append(val)
    _write_mono_wav(out_path, samples)


def _synth_don_impact(out_path: Path) -> None:
    dur = 0.42
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(2004)
    samples: list[float] = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        u = t / dur
        env = min(1.0, t / 0.004) * math.exp(-u * 6.0)
        freq = 54.0 + 145.0 * math.exp(-t * 28.0)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        click = math.exp(-t * 95.0) * 0.28 * rng.uniform(-1.0, 1.0)
        body = env * (0.78 * math.sin(phase) + 0.18 * math.sin(2.0 * phase))
        samples.append(body + click)
    _write_mono_wav(out_path, samples)


def _synth_shakin_reveal(out_path: Path) -> None:
    dur = 0.36
    n = int(SAMPLE_RATE * dur)
    partials = [1318.51, 1975.53, 2637.02, 3520.00, 4186.01]
    samples: list[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for idx, freq in enumerate(partials):
            onset = idx * 0.018
            if t >= onset:
                dt_s = t - onset
                env = min(1.0, dt_s / 0.006) * math.exp(-dt_s * (9.0 + idx * 1.4))
                val += env * (0.28 / (1.0 + 0.25 * idx)) * math.sin(2.0 * math.pi * freq * dt_s)
        samples.append(val)
    _write_mono_wav(out_path, samples)


def _synth_cta_chime(out_path: Path) -> None:
    dur = 0.48
    n = int(SAMPLE_RATE * dur)
    notes = [(0.00, 783.99), (0.08, 987.77), (0.16, 1174.66), (0.24, 1567.98)]
    samples: list[float] = []
    for i in range(n):
        t = i / SAMPLE_RATE
        val = 0.0
        for onset, freq in notes:
            if t >= onset:
                dt_s = t - onset
                env = min(1.0, dt_s / 0.006) * math.exp(-dt_s * 9.5)
                val += env * (0.30 * math.sin(2.0 * math.pi * freq * dt_s) + 0.08 * math.sin(4.0 * math.pi * freq * dt_s))
        samples.append(val)
    _write_mono_wav(out_path, samples)


# ---------------------------------------------------------------------------
# 3. Compact Deterministic 1080x1920 30fps bt709 H.264 B-Roll Clips
# ---------------------------------------------------------------------------

def _render_backdrop_png(out_png: Path, top_rgb: tuple[int, int, int], bottom_rgb: tuple[int, int, int], glow_rgb: tuple[int, int, int]) -> None:
    from PIL import Image, ImageDraw

    w, h = 1080, 1920
    im = Image.new("RGB", (w, h), top_rgb)
    draw = ImageDraw.Draw(im)
    for y in range(h):
        t = y / float(h - 1)
        r = int(round(top_rgb[0] * (1.0 - t) + bottom_rgb[0] * t))
        g = int(round(top_rgb[1] * (1.0 - t) + bottom_rgb[1] * t))
        b = int(round(top_rgb[2] * (1.0 - t) + bottom_rgb[2] * t))
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    # Subtle soft tabletop / window light studio band for natural depth
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for step in range(10, 0, -1):
        rad = 180 + step * 52
        alpha = max(3, 18 - step)
        od.ellipse(
            [w * 0.5 - rad, h * 0.32 - rad, w * 0.5 + rad, h * 0.32 + rad],
            fill=(glow_rgb[0], glow_rgb[1], glow_rgb[2], alpha),
        )
    # Soft studio desk horizon at lower third
    od.rectangle([0, int(h * 0.72), w, h], fill=(bottom_rgb[0], bottom_rgb[1], bottom_rgb[2], 70))
    merged = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    merged.save(out_png, format="PNG")


def _generate_broll_mp4(
    out_mp4: Path,
    top_rgb: tuple[int, int, int],
    bottom_rgb: tuple[int, int, int],
    glow_rgb: tuple[int, int, int],
    ffmpeg_bin: str,
) -> None:
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg binary not found; cannot build starter B-roll MP4")
    with tempfile.TemporaryDirectory() as tmp:
        bg_png = Path(tmp) / "bg.png"
        _render_backdrop_png(bg_png, top_rgb, bottom_rgb, glow_rgb)
        # Subtle slow zoom-in (1.0 -> 1.045) over 90 frames (3.0s @ 30fps), yuv420p bt709 + silent stereo AAC
        vf = (
            "scale=1134:2016,"
            "zoompan=z='1+0.0005*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,"
            "format=yuv420p,setsar=1"
        )
        cmd = [
            ffmpeg_bin,
            "-v",
            "error",
            "-y",
            "-loop",
            "1",
            "-i",
            str(bg_png),
            "-f",
            "lavfi",
            "-t",
            "3.0",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-vf",
            vf,
            "-t",
            "3.0",
            "-r",
            "30",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "26",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "64k",
            "-movflags",
            "+faststart",
            "-shortest",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True)


# ---------------------------------------------------------------------------
# 4. Templates & Google Apps Script Auto-Provisioner
# ---------------------------------------------------------------------------

TEMPLATE_CASE_GUIDE_MD = """# 案件フォルダの作り方（TikTok Shop Studio マイ素材ドライブ）

この `01_案件素材/` フォルダの中に、**あなたの商品ごとのフォルダを1つずつ作成**してください。
他の利用者の案件は一切混ざらず、あなた自身がここに入れた案件だけがWeb画面へ表示されます。

## フォルダ構成の例

```text
01_案件素材/
├── マイ美容液A/
│   ├── 案件メモ.txt            ← 下のテンプレートをコピーして記入（任意）
│   ├── product_bottle.jpg     ← 商品基準写真（@Image1 として自動連携）
│   ├── hand_demo_01.mp4       ← 自分で撮った実写動画（あれば複数OK）
│   └── 参考動画/               ← 「参考」が付くフォルダは研究専用（映像流用から自動除外）
```

## 同期のポイント
- `案件メモ.txt` を置いておくと、商品名・カテゴリ・前後比較の可否・確定事実・NGワード・常時注記が自動で読み込まれます。
- フォルダ名に `参考` が入るサブフォルダや、`参考` / `ScreenRecording` を含むファイル名は自動で除外されます。
- Web画面の「ドライブ同期」ボタン、またはローカルCLI（`npm run setup:drive`）でいつでも最新状態を取り込めます。
"""

TEMPLATE_CASE_MEMO_TXT = """商品名: ここに正式な商品名を入力
カテゴリ: スキンケア・美容液
前後比較: NG
確定事実: ここに確認済みの成分・容量・公式特徴を1行で入力（未確認の価格やランキングは書かない）
NGワード: 治る, 消える, ランキング1位, 最安値
常時注記: ※個人の感想であり効果効能を保証するものではありません。
"""

GOOGLE_APPS_SCRIPT_SOURCE = r"""/**
 * TikTok Shop Studio — Personal Google Drive Auto-Provisioner & Sync Bridge (OSS v20.0)
 *
 * 1回だけ `setupMyDrive` を実行すると、あなたのGoogleドライブに
 * 「TikTok Shop Studio（マイ素材ドライブ）」フォルダ一式を自動作成し、
 * 同梱フォント5種・矢印パーツ・CC0効果音・汎用背景動画・案件テンプレートをすべて自動格納します。
 *
 * さらに「デプロイ → 新しいデプロイ → ウェブアプリ（アクセスできるユーザー：全員）」として公開すると、
 * 出力される専用接続URL（アクセスキー付き）をWeb画面に貼るだけで、
 * 案件登録・写真/動画の自動格納・最新同期までブラウザから完結します。
 */

const DEFAULT_STARTER_BASE_URL = "__STARTER_BASE_URL__";
const DRIVE_ROOT_NAME = "TikTok Shop Studio（マイ素材ドライブ）";
const PROP_ROOT_FOLDER_ID = "TTS_STUDIO_ROOT_FOLDER_ID";
const PROP_SYNC_KEY = "TTS_STUDIO_SYNC_KEY";
const PROP_BASE_URL = "TTS_STUDIO_STARTER_BASE_URL";
const PROP_STARTER_COUNT = "TTS_STUDIO_STARTER_COUNT";
const MAX_UPLOAD_BASE64_CHARS = 22 * 1024 * 1024; // ~16MB raw binary limit for GAS doPost stability

const IMAGE_EXTS = { jpg: true, jpeg: true, png: true, webp: true };
const VIDEO_EXTS = { mp4: true, mov: true, m4v: true, webm: true };

function getOrCreateSubFolder_(parent, name) {
  const it = parent.getFoldersByName(name);
  if (it.hasNext()) {
    return it.next();
  }
  return parent.createFolder(name);
}

function getOrCreatePath_(rootFolder, relPath) {
  const parts = String(relPath || "").split("/").filter(Boolean);
  let cur = rootFolder;
  for (let i = 0; i < parts.length; i++) {
    cur = getOrCreateSubFolder_(cur, parts[i]);
  }
  return cur;
}

function ensureSyncKey_(props) {
  let key = props.getProperty(PROP_SYNC_KEY);
  if (!key) {
    key = Utilities.getUuid().replace(/-/g, "");
    props.setProperty(PROP_SYNC_KEY, key);
  }
  return key;
}

function resolveBaseUrl_(customBaseUrl, props) {
  const raw = String(customBaseUrl || props.getProperty(PROP_BASE_URL) || DEFAULT_STARTER_BASE_URL || "").trim();
  const clean = raw.replace(/\/+$/, "");
  if (clean && clean !== "__STARTER_BASE_URL__") {
    props.setProperty(PROP_BASE_URL, clean);
    return clean;
  }
  return "";
}

function getOrCreateRootFolder_(props) {
  const savedId = props.getProperty(PROP_ROOT_FOLDER_ID);
  if (savedId) {
    try {
      const f = DriveApp.getFolderById(savedId);
      if (!f.isTrashed()) {
        return f;
      }
    } catch (_e) {}
  }
  const existing = DriveApp.getFoldersByName(DRIVE_ROOT_NAME);
  const root = existing.hasNext() ? existing.next() : DriveApp.createFolder(DRIVE_ROOT_NAME);
  props.setProperty(PROP_ROOT_FOLDER_ID, root.getId());
  return root;
}

function writeOrReplaceTextFile_(folder, fileName, text, mimeType) {
  const it = folder.getFilesByName(fileName);
  if (it.hasNext()) {
    const f = it.next();
    f.setContent(text);
    return f;
  }
  return folder.createFile(fileName, text, mimeType || "text/plain");
}

function fileExt_(name) {
  const idx = String(name || "").lastIndexOf(".");
  return idx >= 0 ? String(name).slice(idx + 1).toLowerCase() : "";
}

function makeSlugKey_(name, fallbackId) {
  const ascii = String(name || "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
  if (ascii && ascii.length >= 2) {
    return ascii.slice(0, 32);
  }
  return "case_" + String(fallbackId || Utilities.getUuid()).replace(/[^a-zA-Z0-9]/g, "").slice(0, 10).toLowerCase();
}

function parseCaseMemoText_(rawText) {
  const out = {};
  let currentListKey = null;
  const lines = String(rawText || "").split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\s*([^:：]+)\s*[:：]\s*(.*)\s*$/);
    if (!m) {
      const cont = lines[i].trim().replace(/^[-・*]\s*/, "").trim();
      if (cont && (currentListKey === "confirmed_facts" || currentListKey === "ng_words")) {
        if (!Array.isArray(out[currentListKey])) out[currentListKey] = [];
        out[currentListKey].push(cont);
      } else if (cont && currentListKey === "required_legal_note") {
        out.required_legal_note = ((out.required_legal_note || "") + "\n" + cont).trim();
      }
      continue;
    }
    const k = m[1].trim();
    const v = m[2].trim();
    currentListKey = null;
    if (k === "商品名" || k === "案件名") {
      if (v) out.display_name = v;
    } else if (k === "カテゴリ" || k === "ジャンル") {
      if (v) out.category = v;
    } else if (k === "前後比較" || k === "使用前後比較") {
      if (v) out.before_after_eligible = /^(ok|true|yes|あり|可|使える)$/i.test(v);
    } else if (k === "確定事実" || k === "特徴") {
      currentListKey = "confirmed_facts";
      if (v) out.confirmed_facts = v.split(/[\/／|｜]/).map((s) => s.trim()).filter(Boolean);
    } else if (k === "NGワード" || k === "NG" || k === "注意点") {
      currentListKey = "ng_words";
      if (v) out.ng_words = v.split(/[,、\/／]/).map((s) => s.trim()).filter(Boolean);
    } else if (k === "常時注記") {
      currentListKey = "required_legal_note";
      if (v) out.required_legal_note = v.replace(/\\n/g, "\n");
    }
  }
  return out;
}

function fetchWithRetry_(url, maxRetries) {
  const attempts = Math.max(1, Number(maxRetries || 2));
  let lastResp = null;
  let lastErr = null;
  for (let a = 1; a <= attempts; a++) {
    try {
      const resp = UrlFetchApp.fetch(url, { muteHttpExceptions: true });
      if (resp.getResponseCode() === 200) return resp;
      lastResp = resp;
    } catch (err) {
      lastErr = err;
    }
    if (a < attempts) Utilities.sleep(800 * a);
  }
  if (lastResp) return lastResp;
  throw lastErr || new Error("Fetch failed: " + url);
}

function collectMediaFromFolder_(folder, sourceGroup, imagesOut, videosOut) {
  const files = folder.getFiles();
  while (files.hasNext()) {
    const f = files.next();
    const name = f.getName();
    if (/参考|ScreenRecording/i.test(name)) continue;
    const ext = fileExt_(name);
    const entry = {
      name: name,
      id: f.getId(),
      kind: IMAGE_EXTS[ext] ? "image" : (VIDEO_EXTS[ext] ? "video" : "other"),
      source_group: sourceGroup,
      download_url: "https://drive.google.com/uc?export=download&id=" + f.getId(),
    };
    if (entry.kind === "image") imagesOut.push(entry);
    else if (entry.kind === "video") videosOut.push(entry);
  }
}

function scanUserCases_(rootFolder) {
  const casesRoot = getOrCreateSubFolder_(rootFolder, "01_案件素材");
  const subFolders = casesRoot.getFolders();
  const cases = [];
  while (subFolders.hasNext()) {
    const folder = subFolders.next();
    const folderName = folder.getName();
    if (folderName.indexOf("_") === 0 || /参考/i.test(folderName)) continue;

    let meta = {};
    const jsonIt = folder.getFilesByName("case_meta.json");
    if (jsonIt.hasNext()) {
      try {
        meta = JSON.parse(jsonIt.next().getBlob().getDataAsString("UTF-8"));
      } catch (_e) {}
    }
    const memoIt = folder.getFilesByName("案件メモ.txt");
    if (memoIt.hasNext()) {
      const parsedMemo = parseCaseMemoText_(memoIt.next().getBlob().getDataAsString("UTF-8"));
      meta = Object.assign({}, parsedMemo, meta);
    }

    const images = [];
    const videos = [];
    collectMediaFromFolder_(folder, "直下素材", images, videos);

    const nested = folder.getFolders();
    while (nested.hasNext()) {
      const nf = nested.next();
      const nName = nf.getName();
      if (/参考|^RED$/i.test(nName)) continue;
      collectMediaFromFolder_(nf, nName, images, videos);
    }

    const displayName = String(meta.display_name || folderName).trim();
    const shortLabel = String(meta.short_label || displayName).trim();
    const primaryAnchor = images[0] || videos[0] || null;
    const ngWords = Array.isArray(meta.ng_words) ? meta.ng_words : [];
    const ngSummary = String(
      meta.ng_summary ||
      (ngWords.length ? "避けたい表現：" + ngWords.join("・") : "未確認の価格・割引率・効能断定を避け、確認済み事実と実物素材で見せる。")
    );

    cases.push({
      product_key: String(meta.product_key || makeSlugKey_(folderName, folder.getId())),
      case_id: String(meta.case_id || meta.product_key || makeSlugKey_(folderName, folder.getId())),
      folder_name: folderName,
      display_name: displayName,
      short_label: shortLabel,
      category: String(meta.category || "その他"),
      before_after_eligible: Boolean(meta.before_after_eligible),
      confirmed_facts: Array.isArray(meta.confirmed_facts) ? meta.confirmed_facts : [],
      ng_words: ngWords,
      ng_summary: ngSummary,
      required_legal_note: String(meta.required_legal_note || ""),
      folder_id: folder.getId(),
      folder_url: "https://drive.google.com/drive/folders/" + folder.getId(),
      image_count: images.length,
      first_party_video_count: videos.length,
      red_video_count: 0,
      total_usable_count: images.length + videos.length,
      primary_anchor_asset: primaryAnchor,
      images: images,
      videos: videos,
    });
  }
  return cases;
}

function buildWorkspacePayload_(rootFolder, starterCount) {
  const cases = scanUserCases_(rootFolder);
  return {
    schema: "tiktok_shop_ai_os.user_workspace.v1",
    version: "20.0.0",
    synced_at: new Date().toISOString(),
    drive_connection: {
      mode: "gas_webapp",
      root_folder_id: rootFolder.getId(),
      root_folder_name: rootFolder.getName(),
      root_folder_url: "https://drive.google.com/drive/folders/" + rootFolder.getId(),
      starter_assets_count: Number(starterCount || 0),
    },
    cases: cases,
  };
}

/**
 * 初回セットアップ（1回だけ実行してください）。
 * マイ素材ドライブのフォルダ一式を作成し、フォント5種・矢印・CC0効果音・汎用背景動画を自動格納します。
 */
function setupMyDrive(customBaseUrl) {
  const props = PropertiesService.getScriptProperties();
  const baseUrl = resolveBaseUrl_(customBaseUrl, props);
  const syncKey = ensureSyncKey_(props);
  const root = getOrCreateRootFolder_(props);

  const requiredDirs = [
    "01_案件素材",
    "02_動画素材共通",
    "02_動画素材共通/フォント",
    "02_動画素材共通/矢印・ガイドパーツ",
    "02_動画素材共通/効果音（CC0汎用SE）",
    "02_動画素材共通/汎用背景クリップ",
  ];
  for (let i = 0; i < requiredDirs.length; i++) {
    getOrCreatePath_(root, requiredDirs[i]);
  }

  let installed = 0;
  let skipped = 0;
  let totalManifestItems = 0;
  const failed = [];

  if (baseUrl) {
    const manifestUrl = baseUrl + "/starter-kit/manifest.json";
    const resp = fetchWithRetry_(manifestUrl, 2);
    if (resp.getResponseCode() !== 200) {
      throw new Error("starter-kit/manifest.json の取得に失敗しました (HTTP " + resp.getResponseCode() + "): " + manifestUrl);
    }
    const manifest = JSON.parse(resp.getContentText("UTF-8"));
    const items = manifest.assets || [];
    totalManifestItems = items.length;

    for (let j = 0; j < items.length; j++) {
      const item = items[j];
      const targetFolder = getOrCreatePath_(root, item.drive_subfolder);
      const existing = targetFolder.getFilesByName(item.name);
      if (existing.hasNext()) {
        skipped++;
        continue;
      }
      const assetUrl = baseUrl + "/" + String(item.source_rel_url || "").replace(/^\/+/, "");
      try {
        const fileResp = fetchWithRetry_(assetUrl, 2);
        if (fileResp.getResponseCode() !== 200) {
          failed.push(item.name + " (HTTP " + fileResp.getResponseCode() + ")");
          Logger.log("Skip failed asset (" + fileResp.getResponseCode() + "): " + assetUrl);
          continue;
        }
        const blob = fileResp.getBlob().setName(item.name);
        targetFolder.createFile(blob);
        installed++;
      } catch (err) {
        failed.push(item.name + " (" + String(err) + ")");
        Logger.log("Skip failed asset (error): " + assetUrl + " -> " + String(err));
      }
    }
  }

  const storedCount = installed + skipped;
  props.setProperty(PROP_STARTER_COUNT, String(storedCount));
  const payload = buildWorkspacePayload_(root, storedCount);
  writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");

  Logger.log("=== TikTok Shop Studio マイ素材ドライブ自動構築 完了 ===");
  Logger.log("マイドライブURL: https://drive.google.com/drive/folders/" + root.getId());
  Logger.log("スターター素材: 新規格納 " + installed + "件 ／ 既存保持 " + skipped + "件 ／ 目標 " + totalManifestItems + "件");
  if (failed.length > 0) {
    Logger.log("未取得ファイル（" + failed.length + "件・setupMyDriveを再実行すると未取得分のみ再開します）: " + failed.join(", "));
  }
  Logger.log("検出されたマイ案件数: " + payload.cases.length + "件");
  Logger.log("専用アクセスキー (key): " + syncKey);
  Logger.log("WebアプリURLをデプロイ後、Web画面の「ドライブ自動設定」へURLとアクセスキーを貼り付けてください。");
  return {
    ok: failed.length === 0,
    root_folder_id: root.getId(),
    root_folder_url: "https://drive.google.com/drive/folders/" + root.getId(),
    installed: installed,
    skipped: skipped,
    failed: failed,
    starter_assets_count: storedCount,
    sync_key: syncKey,
    cases_count: payload.cases.length,
  };
}

function jsonOut_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function checkAuth_(e, bodyObj) {
  const props = PropertiesService.getScriptProperties();
  const storedKey = props.getProperty(PROP_SYNC_KEY);
  if (!storedKey) return false;
  const reqKey = (bodyObj && bodyObj.key) || (e && e.parameter && e.parameter.key) || "";
  return String(reqKey) === String(storedKey);
}

function getStarterCount_(props) {
  const raw = Number(props.getProperty(PROP_STARTER_COUNT) || 0);
  return Number.isFinite(raw) && raw > 0 ? raw : 0;
}

function handleAction_(action, params, bodyObj) {
  const props = PropertiesService.getScriptProperties();
  const root = getOrCreateRootFolder_(props);
  const casesRoot = getOrCreateSubFolder_(root, "01_案件素材");
  const starterCount = getStarterCount_(props);

  if (action === "sync") {
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign({ ok: true }, payload);
  }

  if (action === "save_case") {
    const caseData = (bodyObj && bodyObj.case) || {};
    const folderName = String(caseData.folder_name || caseData.display_name || caseData.short_label || "").trim();
    if (!folderName) {
      return { ok: false, error: "案件名が必要です" };
    }
    let targetFolder = null;
    if (caseData.folder_id) {
      try {
        const existingById = DriveApp.getFolderById(String(caseData.folder_id));
        if (!existingById.isTrashed()) {
          if (existingById.getName() !== folderName) {
            existingById.setName(folderName);
          }
          targetFolder = existingById;
        }
      } catch (_e) {}
    }
    if (!targetFolder) {
      targetFolder = getOrCreateSubFolder_(casesRoot, folderName);
    }
    const metaToSave = {
      product_key: caseData.product_key || makeSlugKey_(folderName, targetFolder.getId()),
      case_id: caseData.case_id || caseData.product_key || makeSlugKey_(folderName, targetFolder.getId()),
      folder_name: folderName,
      display_name: caseData.display_name || folderName,
      short_label: caseData.short_label || caseData.display_name || folderName,
      category: caseData.category || "その他",
      before_after_eligible: Boolean(caseData.before_after_eligible),
      confirmed_facts: Array.isArray(caseData.confirmed_facts) ? caseData.confirmed_facts : [],
      ng_words: Array.isArray(caseData.ng_words) ? caseData.ng_words : [],
      ng_summary: caseData.ng_summary || "",
      required_legal_note: caseData.required_legal_note || "",
    };
    writeOrReplaceTextFile_(targetFolder, "case_meta.json", JSON.stringify(metaToSave, null, 2), "application/json");
    const memoLines = [
      "商品名: " + metaToSave.display_name,
      "カテゴリ: " + metaToSave.category,
      "前後比較: " + (metaToSave.before_after_eligible ? "OK" : "NG"),
      "確定事実: " + metaToSave.confirmed_facts.join(" / "),
      "NGワード: " + metaToSave.ng_words.join(", "),
      "常時注記: " + String(metaToSave.required_legal_note || "").replace(/\r?\n/g, "\\n"),
    ];
    writeOrReplaceTextFile_(targetFolder, "案件メモ.txt", memoLines.join("\n") + "\n", "text/plain");
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign({ ok: true, folder_id: targetFolder.getId() }, payload);
  }

  if (action === "upload_asset") {
    const folderName = String((bodyObj && bodyObj.folder_name) || "").trim();
    const fileName = String((bodyObj && bodyObj.file_name) || "").trim();
    const mimeType = String((bodyObj && bodyObj.mime_type) || "application/octet-stream").trim();
    const base64Data = String((bodyObj && bodyObj.base64) || "").trim();
    const shareLink = bodyObj && bodyObj.share_with_link === true;
    if (!folderName || !fileName || !base64Data) {
      return { ok: false, error: "folder_name, file_name, base64 が必要です" };
    }
    if (base64Data.length > MAX_UPLOAD_BASE64_CHARS) {
      return { ok: false, error: "ファイルサイズ上限（約15MB）を超えています。Googleドライブの案件フォルダへ直接追加後に同期してください。" };
    }
    const targetFolder = getOrCreateSubFolder_(casesRoot, folderName);
    const bytes = Utilities.base64Decode(base64Data);
    const blob = Utilities.newBlob(bytes, mimeType, fileName);
    const created = targetFolder.createFile(blob);
    let shared = false;
    if (shareLink) {
      try {
        created.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
        shared = true;
      } catch (_e) {}
    }
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign(
      {
        ok: true,
        file: {
          id: created.getId(),
          name: created.getName(),
          shared_with_link: shared,
          download_url: shared ? ("https://drive.google.com/uc?export=download&id=" + created.getId()) : "",
        },
      },
      payload
    );
  }

  if (action === "delete_case") {
    const folderName = String((bodyObj && bodyObj.folder_name) || (params && params.folder_name) || "").trim();
    if (folderName) {
      const it = casesRoot.getFoldersByName(folderName);
      while (it.hasNext()) {
        const f = it.next();
        const metaIt = f.getFilesByName("case_meta.json");
        while (metaIt.hasNext()) metaIt.next().setTrashed(true);
        const memoIt = f.getFilesByName("案件メモ.txt");
        while (memoIt.hasNext()) memoIt.next().setTrashed(true);
        f.setTrashed(true);
      }
    }
    const payload = buildWorkspacePayload_(root, starterCount);
    writeOrReplaceTextFile_(root, "workspace_config.v1.json", JSON.stringify(payload, null, 2), "application/json");
    return Object.assign({ ok: true }, payload);
  }

  return { ok: false, error: "Unsupported action: " + action };
}

function doGet(e) {
  if (!checkAuth_(e, null)) {
    return jsonOut_({ ok: false, error: "Unauthorized: run setupMyDrive() first and supply a valid key" });
  }
  const action = (e && e.parameter && e.parameter.action) || "sync";
  if (action !== "sync") {
    return jsonOut_({ ok: false, error: "POST required for write/delete actions" });
  }
  return jsonOut_(handleAction_("sync", (e && e.parameter) || {}, null));
}

function doPost(e) {
  let bodyObj = {};
  try {
    if (e && e.postData && e.postData.contents) {
      bodyObj = JSON.parse(e.postData.contents);
    }
  } catch (_e) {
    return jsonOut_({ ok: false, error: "Invalid request body" });
  }
  if (!checkAuth_(e, bodyObj)) {
    return jsonOut_({ ok: false, error: "Unauthorized: run setupMyDrive() first and supply a valid key" });
  }
  const action = bodyObj.action || (e && e.parameter && e.parameter.action) || "sync";
  return jsonOut_(handleAction_(action, (e && e.parameter) || {}, bodyObj));
}
"""


# ---------------------------------------------------------------------------
# Manifest Specification (23 Starter Assets)
# ---------------------------------------------------------------------------

ASSET_SPECS: list[dict[str, str]] = [
    # 5 SIL OFL 1.1 Fonts (referenced directly from content/fonts/)
    {
        "id": "font_mplus_rounded_black",
        "name": "MPLUSRounded1c-Black.ttf",
        "category": "font",
        "source_rel_url": "fonts/MPLUSRounded1c-Black.ttf",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "font/ttf",
        "description": "標準テロップ本命（丸太字・高視認・SIL OFL 1.1）",
    },
    {
        "id": "font_mplus_rounded_extrabold",
        "name": "MPLUSRounded1c-ExtraBold.ttf",
        "category": "font",
        "source_rel_url": "fonts/MPLUSRounded1c-ExtraBold.ttf",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "font/ttf",
        "description": "漢字が多い行の代替丸太字（SIL OFL 1.1）",
    },
    {
        "id": "font_mplus_rounded_bold",
        "name": "MPLUSRounded1c-Bold.ttf",
        "category": "font",
        "source_rel_url": "fonts/MPLUSRounded1c-Bold.ttf",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "font/ttf",
        "description": "左上常時注記・補足テロップ用（SIL OFL 1.1）",
    },
    {
        "id": "font_zen_maru_black",
        "name": "ZenMaruGothic-Black.ttf",
        "category": "font",
        "source_rel_url": "fonts/ZenMaruGothic-Black.ttf",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "font/ttf",
        "description": "柔らかい印象の丸ゴシック極太（SIL OFL 1.1）",
    },
    {
        "id": "font_klee_one_semibold",
        "name": "KleeOne-SemiBold.ttf",
        "category": "font",
        "source_rel_url": "fonts/KleeOne-SemiBold.ttf",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "font/ttf",
        "description": "手書き風の補足テロップ向け（SIL OFL 1.1）",
    },
    # 4 Font License Documents (referenced directly from content/fonts/)
    {
        "id": "license_ofl_mplus_rounded",
        "name": "OFL_MPLUSRounded1c.txt",
        "category": "font_license",
        "source_rel_url": "fonts/OFL_MPLUSRounded1c.txt",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "text/plain",
        "description": "M PLUS Rounded 1c 公式 SIL OFL 1.1 ライセンス全文",
    },
    {
        "id": "license_ofl_zen_maru",
        "name": "OFL_ZenMaruGothic.txt",
        "category": "font_license",
        "source_rel_url": "fonts/OFL_ZenMaruGothic.txt",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "text/plain",
        "description": "Zen Maru Gothic 公式 SIL OFL 1.1 ライセンス全文",
    },
    {
        "id": "license_ofl_klee_one",
        "name": "OFL_KleeOne.txt",
        "category": "font_license",
        "source_rel_url": "fonts/OFL_KleeOne.txt",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "text/plain",
        "description": "Klee One 公式 SIL OFL 1.1 ライセンス全文",
    },
    {
        "id": "license_fonts_readme_ja",
        "name": "ライセンス.md",
        "category": "font_license",
        "source_rel_url": "fonts/ライセンス.md",
        "drive_subfolder": "02_動画素材共通/フォント",
        "mime_type": "text/markdown",
        "description": "同梱フォントのSIL OFL 1.1日本語案内",
    },
    # 4 Arrow & Guide Overlays (MIT / CC0)
    {
        "id": "arrow_red_straight_down",
        "name": "arrow_red_straight_down.png",
        "category": "arrow",
        "source_rel_url": "starter-kit/arrows/arrow_red_straight_down.png",
        "drive_subfolder": "02_動画素材共通/矢印・ガイドパーツ",
        "mime_type": "image/png",
        "description": "標準・真っ直ぐ下向き赤矢印（白フチ透過PNG）",
    },
    {
        "id": "arrow_red_bl_diagonal",
        "name": "arrow_red_bl_diagonal.png",
        "category": "arrow",
        "source_rel_url": "starter-kit/arrows/arrow_red_bl_diagonal.png",
        "drive_subfolder": "02_動画素材共通/矢印・ガイドパーツ",
        "mime_type": "image/png",
        "description": "左下向き斜め赤矢印（白フチ透過PNG）",
    },
    {
        "id": "arrow_white_bounce_bl",
        "name": "arrow_white_bounce_bl.gif",
        "category": "arrow",
        "source_rel_url": "starter-kit/arrows/arrow_white_bounce_bl.gif",
        "drive_subfolder": "02_動画素材共通/矢印・ガイドパーツ",
        "mime_type": "image/gif",
        "description": "上下バウンス白矢印（透過アニメーションGIF）",
    },
    {
        "id": "cta_guide_pill",
        "name": "cta_guide_pill.png",
        "category": "arrow",
        "source_rel_url": "starter-kit/arrows/cta_guide_pill.png",
        "drive_subfolder": "02_動画素材共通/矢印・ガイドパーツ",
        "mime_type": "image/png",
        "description": "「ここから買えるよ」＋赤下矢印セット（透過PNG）",
    },
    # 6 Procedural CC0 PCM WAV Sound Effects
    {
        "id": "sfx_whip_flash",
        "name": "whip_flash.wav",
        "category": "sfx",
        "source_rel_url": "starter-kit/sfx/whip_flash.wav",
        "drive_subfolder": "02_動画素材共通/効果音（CC0汎用SE）",
        "mime_type": "audio/wav",
        "description": "場面巻き戻し・高速切替スウィープ音（CC0合成WAV）",
    },
    {
        "id": "sfx_pa_pop",
        "name": "pa_pop.wav",
        "category": "sfx",
        "source_rel_url": "starter-kit/sfx/pa_pop.wav",
        "drive_subfolder": "02_動画素材共通/効果音（CC0汎用SE）",
        "mime_type": "audio/wav",
        "description": "軽快なポップ出現音（CC0合成WAV）",
    },
    {
        "id": "sfx_pikon_point",
        "name": "pikon_point.wav",
        "category": "sfx",
        "source_rel_url": "starter-kit/sfx/pikon_point.wav",
        "drive_subfolder": "02_動画素材共通/効果音（CC0汎用SE）",
        "mime_type": "audio/wav",
        "description": "要点・気づきピコン音（CC0合成WAV）",
    },
    {
        "id": "sfx_don_impact",
        "name": "don_impact.wav",
        "category": "sfx",
        "source_rel_url": "starter-kit/sfx/don_impact.wav",
        "drive_subfolder": "02_動画素材共通/効果音（CC0汎用SE）",
        "mime_type": "audio/wav",
        "description": "衝撃フック・結論ドン音（CC0合成WAV）",
    },
    {
        "id": "sfx_shakin_reveal",
        "name": "shakin_reveal.wav",
        "category": "sfx",
        "source_rel_url": "starter-kit/sfx/shakin_reveal.wav",
        "drive_subfolder": "02_動画素材共通/効果音（CC0汎用SE）",
        "mime_type": "audio/wav",
        "description": "商品登場・仕上がりキラキラ音（CC0合成WAV）",
    },
    {
        "id": "sfx_cta_chime",
        "name": "cta_chime.wav",
        "category": "sfx",
        "source_rel_url": "starter-kit/sfx/cta_chime.wav",
        "drive_subfolder": "02_動画素材共通/効果音（CC0汎用SE）",
        "mime_type": "audio/wav",
        "description": "終盤リンク案内チャイム音（CC0合成WAV）",
    },
    # 2 Compact 1080x1920 30fps bt709 Generic Background Clips
    {
        "id": "broll_studio_clean_light",
        "name": "studio_clean_light_9x16.mp4",
        "category": "broll",
        "source_rel_url": "starter-kit/broll/studio_clean_light_9x16.mp4",
        "drive_subfolder": "02_動画素材共通/汎用背景クリップ",
        "mime_type": "video/mp4",
        "description": "クリーンライト背景見本クリップ（1080x1920 30fps 3秒・仕上げ器テスト＆背景用）",
    },
    {
        "id": "broll_studio_warm_morning",
        "name": "studio_warm_morning_9x16.mp4",
        "category": "broll",
        "source_rel_url": "starter-kit/broll/studio_warm_morning_9x16.mp4",
        "drive_subfolder": "02_動画素材共通/汎用背景クリップ",
        "mime_type": "video/mp4",
        "description": "朝の自然光風背景見本クリップ（1080x1920 30fps 3秒・仕上げ器テスト＆背景用）",
    },
    # 2 Case Folder Templates
    {
        "id": "template_case_folder_guide",
        "name": "_案件フォルダ作成見本.md",
        "category": "template",
        "source_rel_url": "starter-kit/templates/_案件フォルダ作成見本.md",
        "drive_subfolder": "01_案件素材",
        "mime_type": "text/markdown",
        "description": "マイ案件フォルダの作り方ガイド",
    },
    {
        "id": "template_case_memo",
        "name": "_案件メモ_テンプレート.txt",
        "category": "template",
        "source_rel_url": "starter-kit/templates/_案件メモ_テンプレート.txt",
        "drive_subfolder": "01_案件素材",
        "mime_type": "text/plain",
        "description": "案件ごとの商品名・確定事実・NG語を自動読込させるメモ雛形",
    },
]


def ensure_starter_assets(force: bool = False) -> dict[str, Any]:
    for d in (STARTER_DIR, ARROWS_DIR, SFX_DIR, BROLL_DIR, TEMPLATES_DIR):
        d.mkdir(parents=True, exist_ok=True)

    # Arrows
    arrow_builders = {
        ARROWS_DIR / "arrow_red_straight_down.png": _generate_arrow_red_straight_down,
        ARROWS_DIR / "arrow_red_bl_diagonal.png": _generate_arrow_red_bl_diagonal,
        ARROWS_DIR / "arrow_white_bounce_bl.gif": _generate_arrow_white_bounce_bl_gif,
        ARROWS_DIR / "cta_guide_pill.png": _generate_cta_guide_pill,
    }
    for path, fn in arrow_builders.items():
        if force or not path.is_file():
            fn(path)

    # SFX
    sfx_builders = {
        SFX_DIR / "whip_flash.wav": _synth_whip_flash,
        SFX_DIR / "pa_pop.wav": _synth_pa_pop,
        SFX_DIR / "pikon_point.wav": _synth_pikon_point,
        SFX_DIR / "don_impact.wav": _synth_don_impact,
        SFX_DIR / "shakin_reveal.wav": _synth_shakin_reveal,
        SFX_DIR / "cta_chime.wav": _synth_cta_chime,
    }
    for path, fn in sfx_builders.items():
        if force or not path.is_file():
            fn(path)

    # B-roll MP4s
    broll_specs = [
        (BROLL_DIR / "studio_clean_light_9x16.mp4", (245, 247, 250), (226, 232, 240), (255, 255, 255)),
        (BROLL_DIR / "studio_warm_morning_9x16.mp4", (252, 247, 238), (238, 224, 206), (255, 248, 232)),
    ]
    need_broll = any(force or not p.is_file() for (p, _, _, _) in broll_specs)
    if need_broll:
        ffmpeg_bin = find_ffmpeg_binary()
        for out_mp4, top_rgb, bot_rgb, glow_rgb in broll_specs:
            if force or not out_mp4.is_file():
                _generate_broll_mp4(out_mp4, top_rgb, bot_rgb, glow_rgb, ffmpeg_bin)

    # Templates
    tpl_map = {
        TEMPLATES_DIR / "_案件フォルダ作成見本.md": TEMPLATE_CASE_GUIDE_MD,
        TEMPLATES_DIR / "_案件メモ_テンプレート.txt": TEMPLATE_CASE_MEMO_TXT,
    }
    for path, content in tpl_map.items():
        if force or not path.is_file() or path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8")

    # Google Apps Script template
    gas_text = GOOGLE_APPS_SCRIPT_SOURCE.lstrip("\n")
    if force or not GAS_PATH.is_file() or GAS_PATH.read_text(encoding="utf-8") != gas_text:
        GAS_PATH.write_text(gas_text, encoding="utf-8")

    # Build manifest entries with exact size & SHA-256
    manifest_assets: list[dict[str, Any]] = []
    for spec in ASSET_SPECS:
        src_path = CONTENT_DIR / spec["source_rel_url"]
        if not src_path.is_file():
            raise FileNotFoundError(f"Starter asset missing: {src_path}")
        manifest_assets.append(
            {
                "id": spec["id"],
                "name": spec["name"],
                "category": spec["category"],
                "source_rel_url": spec["source_rel_url"],
                "drive_subfolder": spec["drive_subfolder"],
                "mime_type": spec["mime_type"],
                "size_bytes": src_path.stat().st_size,
                "sha256": sha256_file(src_path),
                "description": spec["description"],
            }
        )

    now_jst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S JST")
    payload: dict[str, Any] = {
        "schema": "tiktok_shop_ai_os.starter_kit.v1",
        "version": "20.0.0",
        "generated_at": now_jst,
        "drive_root_default_name": DRIVE_ROOT_DEFAULT_NAME,
        "drive_folders": DRIVE_FOLDERS,
        "gas_script_rel_url": "starter-kit/google_drive_auto_setup.gs",
        "asset_count": len(manifest_assets),
        "assets": manifest_assets,
    }

    if MANIFEST_PATH.is_file() and not force:
        try:
            existing = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
            if isinstance(existing, dict):
                ex_cmp = {k: v for k, v in existing.items() if k != "generated_at"}
                new_cmp = {k: v for k, v in payload.items() if k != "generated_at"}
                if ex_cmp == new_cmp and existing.get("generated_at"):
                    payload["generated_at"] = existing["generated_at"]
                    return payload
        except Exception:
            pass

    MANIFEST_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Build deterministic OSS starter kit assets & manifest.json")
    parser.add_argument("--force", action="store_true", help="Regenerate all binary/text starter assets even if present")
    args = parser.parse_args()

    payload = ensure_starter_assets(force=args.force)
    print(
        f"[build_starter_kit] Ready: {MANIFEST_PATH} "
        f"(assets={payload['asset_count']}, folders={len(payload['drive_folders'])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
