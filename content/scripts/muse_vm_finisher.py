#!/usr/bin/env python3
"""
Meta Muse Secure VM & Local FFmpeg Video Finisher (`muse_vm_finisher.py` / v9.9)

Designed to run inside Meta Muse's Linux Secure VM (`~/workspace/custom-skills/tiktok-shop-muse2-os/`)
or any local machine with `python3` + `Pillow` + `ffmpeg`.

Upgrades in v9.9 (Full-Throttle Viral TikTok UGC Engine):
  - 100% classic `効果音ラボ` (`soundeffect-lab.info`) SFX palette (`AUTO_UGC_SFX_CYCLE`), Voice-Pocket
    EQ (`equalizer=f=2800:t=q:w=1.2:g=-2.0,highshelf=f=5800:g=-2.2`) so SFX sits cleanly under human
    consonants, and per-subtitle `stagger_sfx` synced to Line 2 pop-in.
  - 2-tier impact typography (`line_scales`, `font_size` override, wider `880px` impact canvas so
    climax beats never shrink, `anim="impact"` 0.14s slam-bounce) + optional top `hook_tag` (`Y=265`).
  - Dynamic camera motion (`camera_motion: "push_in" | "punch_in"`) via FFmpeg `eval=frame` zoom+crop.
  - Zero-agency bottom-left UGC stamp (`0°` horizontal `ここから買えるよ` + sleek straight downward
    red arrow `#F42434`, strictly above TikTok Shop's `y=1440` bar).
"""

from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import http.cookiejar
import json
import math
import re
import shutil
import struct
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

CANVAS_W = 1080
CANVAS_H = 1920

# Reference-grade UGC telop palette (no red pill boxes, seamless inline gradient emphasis)
INK_RGBA = (13, 14, 18, 255)
PAPER_RGBA = (255, 255, 255, 255)
SHADOW_RGBA = (0, 0, 0, 175)

MINCHO_INK_RGBA = (16, 18, 22, 255)
MINCHO_ACCENT_TOP_RGB = (255, 244, 186)
MINCHO_ACCENT_BOTTOM_RGB = (255, 224, 102)

SUBTITLE_DEFAULT_FONT_SIZE = 62
SUBTITLE_FONT_SIZE = SUBTITLE_DEFAULT_FONT_SIZE
SUBTITLE_MIN_FONT_SIZE = 44
SUBTITLE_LINE_HEIGHT = int(round(SUBTITLE_FONT_SIZE * 1.22))  # 76px
SUBTITLE_BASE_Y = 980
SUBTITLE_POSITION_Y: dict[str, int] = {
    "center": 980,
    "lower": 1310,
    "upper": 360,
    "upper_mid": 520,
}
SUBTITLE_MAX_WIDTH = 820
SUBTITLE_IMPACT_MAX_WIDTH = 880
ACCENT_SCALE = 1.12
POP_DURATION_SEC = 0.085
POP_IMPACT_SEC = 0.14
POP_OFFSET_PX = 14
STAGGER_RATIO = 0.44

HOOK_TAG_Y = 265
HOOK_TAG_FONT_SIZE = 36
HOOK_TAG_STROKE = 7
HOOK_TAG_TILT_DEG = 0.0

ACCENT_STYLES: dict[str, dict[str, Any]] = {
    "yellow": {
        "top_rgb": (255, 245, 158),      # #FFF59E
        "bottom_rgb": (255, 208, 40),    # #FFD028
        "outer_stroke_rgba": (13, 14, 18, 255),  # #0D0E12
        "outer_stroke_ratio": 0.15,      # ~9px at 63px accent size
        "inner_rim_rgba": None,
        "inner_rim_ratio": 0.0,
        "shadow_offset_y": 5.0,
        "shadow_rgba": (0, 0, 0, 175),
    },
    "gold": {
        "top_rgb": (255, 245, 158),      # #FFF59E
        "bottom_rgb": (255, 208, 40),    # #FFD028
        "outer_stroke_rgba": (13, 14, 18, 255),
        "outer_stroke_ratio": 0.15,
        "inner_rim_rgba": None,
        "inner_rim_ratio": 0.0,
        "shadow_offset_y": 5.0,
        "shadow_rgba": (0, 0, 0, 175),
    },
    "pink": {
        "top_rgb": (255, 255, 255),      # #FFFFFF pure white core (native TikTok style, zero blur)
        "bottom_rgb": (255, 255, 255),   # #FFFFFF
        "outer_stroke_rgba": (228, 44, 106, 255),  # #E42C6A vivid coral-rose outline
        "outer_stroke_ratio": 0.16,      # ~10px at 63px accent size
        "inner_rim_rgba": None,
        "inner_rim_ratio": 0.0,
        "shadow_offset_y": 4.0,
        "shadow_rgba": (0, 0, 0, 185),
    },
    "cyan": {
        "top_rgb": (212, 252, 255),      # #D4FCFF
        "bottom_rgb": (56, 200, 248),    # #38C8F8
        "outer_stroke_rgba": (10, 18, 28, 255),  # #0A121C
        "outer_stroke_ratio": 0.15,      # ~9px at 63px accent size
        "inner_rim_rgba": None,
        "inner_rim_ratio": 0.0,
        "shadow_offset_y": 5.0,
        "shadow_rgba": (0, 0, 0, 175),
    },
}

INLINE_TAG_RE = re.compile(r"\{\{(yellow|gold|pink|cyan):([^{}]+)\}\}")

APPLE_COLOR_EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
APPLE_COLOR_EMOJI_STRIKES = (20, 32, 40, 48, 64, 96, 160)
EMOJI_SHADOW_PAD = 12
_EMOJI_ATOM = r"(?:[\u203C\u2049]|[\u2600-\u27BF]|[\U0001F000-\U0001FAFF])(?:\uFE0F|[\U0001F3FB-\U0001F3FF])*"
EMOJI_CLUSTER_RE = re.compile(rf"{_EMOJI_ATOM}(?:\u200D{_EMOJI_ATOM})*")
TTS_EMOJI_STRIP_RE = re.compile(r"[\u203C\u2049\u2600-\u27BF\U0001F000-\U0001FAFF\uFE0F\u200D]")
RED_RIM_EMOJIS = ("\u203c", "\u2049")

DEFAULT_CTA_BADGE_TEXT = "ここから買えるよ"
CTA_PINK_STROKE_RGBA = (228, 44, 106, 255)  # #E42C6A native TikTok coral-pink stroke
CTA_ARROW_RED_RGBA = (244, 36, 52, 255)  # #F42434 clean straight downward red arrow
CTA_STAMP_X_MIN = 22
CTA_STAMP_X_MAX = 288
CTA_STAMP_Y_MIN = 1168
CTA_STAMP_Y_MAX = 1408
CTA_STAMP_TILT_DEG = 0.0
ARROW_BOUNCE_X_EXPR = "0"
ARROW_BOUNCE_Y_EXPR = "round(16*(0.5+0.5*sin(8.8*t)))"

DEFAULT_SFX_VOLUME = 0.46
DEFAULT_INTER_GAP_SEC = 0.065
DEFAULT_TAIL_PAD_SEC = 0.90
AUTO_UGC_SFX_CYCLE = (
    "drum-japanese2",
    "whip-gesture1",
    "pikon",
    "bishi",
    "shock",
    "pa",
    "sceneswitch1",
    "kiran",
    "tin1_short",
    "shakin1",
    "jajan",
    "punch-swing1",
)

DEFAULT_TTS_PRONUNCIATIONS: dict[str, str] = {
    "カームセブン": "カーム セブン",
    "KINUI": "きぬゆい",
    "MAGINA": "マギナ",
    "Derma:U": "ダーマユー",
    "TYMO": "タイモ",
    "PDRN": "ピーディーアールエヌ",
    "CICA": "シカ",
    "脂性肌": "ししょうはだ",
    "混合肌": "こんごうはだ",
    "2滴": "にてき",
    "11万本": "じゅういちまんぼん",
    "11万個": "じゅういちまんこ",
    "助かりすぎる": "たすかりすぎる",
    "助かる": "たすかる",
    "下地": "したじ",
    "1滴": "いってき",
    "石けん": "せっけん",
    "石鹸": "せっけん",
    "音も出さず": "おともださず",
    "音出さず": "おとださず",
    "単品": "たんぴん",
    "1プッシュ": "ワンプッシュ",
    "無臭": "むしゅう",
    "今期間限定": "いまきかんげんてい",
    "塗れる": "ぬれる",
    "95%": "きゅうじゅうごパーセント",
    "95％": "きゅうじゅうごパーセント",
    "3種": "さんしゅ",
    "3種類": "さんしゅるい",
    "肌管理発想": "はだかんりはっそう",
    "洗う方": "あらうほう",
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
    "料理下手": "りょうりべた",
    "挽いた": "ひいた",
    "挽きたて": "ひきたて",
    "挽く": "ひく",
    "空振り": "からぶり",
    "糸引いて": "いと、ひいて",
    "糸引く": "いと、ひく",
}

EDGE_TTS_READING_HINTS: dict[str, str] = {
    "カーム セブン": "カームセブン",
    "1滴": "いってき",
    "１滴": "いってき",
    "下地": "したじ",
}

CANDIDATE_FONTS = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansJP-Bold.otf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/NotoSansJP-Bold.ttf",
]

CANDIDATE_MINCHO_FONTS: list[tuple[str, int]] = [
    ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),  # W6
    ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 0),  # W3 fallback
    ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
    ("/usr/share/fonts/noto-cjk/NotoSerifCJK-Bold.ttc", 0),
    ("/usr/share/fonts/truetype/noto/NotoSerifCJK-Bold.ttc", 0),
    ("/Library/Fonts/NotoSerifJP-Bold.ttf", 0),
]

# v16.0 Low-Cognitive-Load Center-Lock & Drive Bundled Fonts (SIL OFL 1.1)
V16_SUBTITLE_ANCHOR_Y = 960
V16_SUBTITLE_FONT_SIZE = 66
V16_SUBTITLE_STROKE_PX = 7
V16_SUBTITLE_LINE_HEIGHT_PX = 86
V16_SUBTITLE_MAX_WIDTH = 666
V16_MAX_RENDERED_CARD_WIDTH_PX = 720
V16_MAX_CARD_RIGHT_X = 920
V16_SPEAKER_ICE_CYAN_TOP_RGB = (216, 248, 255)      # #D8F8FF
V16_SPEAKER_ICE_CYAN_BOTTOM_RGB = (152, 228, 255)   # #98E4FF

FONT_PRESETS: dict[str, dict[str, Any]] = {
    "rounded_black": {
        "file": "MPLUSRounded1c-Black.ttf",
        "source_rel_url": "fonts/MPLUSRounded1c-Black.ttf",
        "sha256": "d5981a59ccc5f00da1bd3ae46750fa95cd165b0e6b3a5fc7a1945f94c59449e3",
        "family": "M PLUS Rounded 1c",
        "weight": "Black",
        "license_file": "OFL_MPLUSRounded1c.txt",
    },
    "rounded_extrabold": {
        "file": "MPLUSRounded1c-ExtraBold.ttf",
        "source_rel_url": "fonts/MPLUSRounded1c-ExtraBold.ttf",
        "sha256": "8e7c15901dca87f1451b356dda594f7d092ba252a5dcc47da74523a242493c36",
        "family": "M PLUS Rounded 1c",
        "weight": "ExtraBold",
        "license_file": "OFL_MPLUSRounded1c.txt",
    },
    "rounded_bold": {
        "file": "MPLUSRounded1c-Bold.ttf",
        "source_rel_url": "fonts/MPLUSRounded1c-Bold.ttf",
        "sha256": "c358630584e8e2d8fbd6121d0f4693255ffef6d1e6d4f3441fd6e5a963a11f9e",
        "family": "M PLUS Rounded 1c",
        "weight": "Bold",
        "license_file": "OFL_MPLUSRounded1c.txt",
    },
    "maru_black": {
        "file": "ZenMaruGothic-Black.ttf",
        "source_rel_url": "fonts/ZenMaruGothic-Black.ttf",
        "sha256": "6bd74fe76cd39ee0ec18775c3661d845343fb3f6f8fa09a3076638417baf741f",
        "family": "Zen Maru Gothic",
        "weight": "Black",
        "license_file": "OFL_ZenMaruGothic.txt",
    },
    "klee_semibold": {
        "file": "KleeOne-SemiBold.ttf",
        "source_rel_url": "fonts/KleeOne-SemiBold.ttf",
        "sha256": "b031ec426c23ca1143ef1f7d58bee7a79efe119ed654152f121c922202b303fd",
        "family": "Klee One",
        "weight": "SemiBold",
        "license_file": "OFL_KleeOne.txt",
    },
}

FFMPEG_FALLBACK_PATHS = [
    str(Path.home() / ".local/share/reason/desktop/ffmpeg/9.1/ffmpeg"),
    "/opt/homebrew/bin/ffmpeg",
    "/usr/local/bin/ffmpeg",
]

FFPROBE_FALLBACK_PATHS = [
    str(Path.home() / ".local/share/reason/desktop/ffprobe/9.1/ffprobe"),
    "/opt/homebrew/bin/ffprobe",
    "/usr/local/bin/ffprobe",
]


def find_ffmpeg_binary() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    for cand in FFMPEG_FALLBACK_PATHS:
        if Path(cand).is_file():
            return cand
    return ""


def find_ffprobe_binary() -> str:
    found = shutil.which("ffprobe")
    if found:
        return found
    for cand in FFPROBE_FALLBACK_PATHS:
        if Path(cand).is_file():
            return cand
    return ""


def find_edge_tts_binary() -> str:
    found = shutil.which("edge-tts")
    if found:
        return found
    repo_root = Path(__file__).resolve().parent.parent.parent
    candidates = [
        repo_root / ".venv" / "bin" / "edge-tts",
        Path.cwd() / ".venv" / "bin" / "edge-tts",
        Path.home() / ".hermes" / "hermes-agent" / "venv" / "bin" / "edge-tts",
    ]
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return ""


@functools.lru_cache(maxsize=16)
def ffmpeg_has_filter(ffmpeg_bin: str, filter_name: str) -> bool:
    if not ffmpeg_bin:
        return False
    res = subprocess.run(
        [ffmpeg_bin, "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return False
    needle = f" {filter_name} "
    return any(needle in ln for ln in res.stdout.splitlines())


def strip_telop_tags(text: str) -> str:
    """Strip inline color tags like `{{yellow:...}}` to plain text."""
    return INLINE_TAG_RE.sub(lambda m: m.group(2), str(text or ""))


def strip_emojis_for_tts(text: str) -> str:
    """Strip all emoji codepoints, replace ellipses with pause commas, and collapse repeated `！`/`？`."""
    out = TTS_EMOJI_STRIP_RE.sub("", str(text or ""))
    out = re.sub(r"[…]+|\.{3,}", "、", out)
    out = re.sub(r"、{2,}", "、", out)
    out = re.sub(r"[！!]{2,}", "！", out)
    out = re.sub(r"[？?]{2,}", "？", out)
    out = re.sub(r"\s+", " ", out).strip()
    return out


def split_emoji_runs(text: str) -> list[tuple[str, bool]]:
    """
    Split text into contiguous `(chunk, is_emoji)` runs.
    Full-width Japanese `！` (`\uFF01`), `？` (`\uFF1F`), `…` (`\u2026`), `〜` (`\u301C`) — including
    `！！！！！！` — remain in Japanese text runs so they inherit thick outline + gradient fills.
    """
    s = str(text or "")
    if not s:
        return []
    runs: list[tuple[str, bool]] = []
    pos = 0
    for m in EMOJI_CLUSTER_RE.finditer(s):
        if m.start() > pos:
            runs.append((s[pos : m.start()], False))
        runs.append((m.group(0), True))
        pos = m.end()
    if pos < len(s):
        runs.append((s[pos:], False))
    return runs


_CTA_NAVIGATION_MARKERS = ("左下の公式", "カートに追加", "ショップから")


def _strip_emoji_runs_preserve_newlines(text: str) -> str:
    """Remove all emoji runs while preserving intentional line breaks and trimming per-line spaces."""
    s = str(text or "")
    if not s:
        return ""
    cleaned = "".join(chunk for chunk, is_em in split_emoji_runs(s) if not is_em)
    cleaned = cleaned.replace("\ufe0f", "").replace("\u200d", "")
    cleaned = re.sub(r"\{\{(?:yellow|gold|pink|cyan):\s*\}\}", "", cleaned)
    lines = [re.sub(r"[ \t]{2,}", " ", ln).strip() for ln in cleaned.split("\n")]
    return "\n".join(ln for ln in lines if ln)


def normalize_amateur_ugc_plan(plan: dict[str, Any]) -> dict[str, Any]:
    """
    Mechanically guarantee amateur UGC visual quality for ANY product plan:
      1. 0 deg horizontal lock on all subtitles and optional `hook_tag` (`angle = 0.0`).
      2. Badge normalization: `cta_badge_text` containing `‼️`/`‼`/`👇` -> `ここから買えるよ`
         (empty `""` is preserved untouched for T4-B arrow-only mode).
      3. Emoji spam stripper: preserve pure-emoji cards (e.g. T4-B `😢`/`😎`); if >1 normal
         text subtitle cards contain emojis, strip all emoji runs from every normal text card's
         `text` and `accent`.
      4. 70-80% clean white text lock: clear `accent` on CTA navigation beats (`左下の公式`,
         `カートに追加`, `ショップから`) and cap remaining accented cards to at most 3 evenly
         spaced beats (preferring middle/turn beats).
    Bypassed only when `plan.get("preserve_raw_decorations") is True`.
    """
    if not isinstance(plan, dict):
        return plan
    out = copy.deepcopy(plan)
    if out.get("preserve_raw_decorations") is True:
        return out

    # 1. 0 deg horizontal lock on hook_tag
    hook_tag = out.get("hook_tag")
    if isinstance(hook_tag, dict):
        hook_tag["angle"] = 0.0

    # 2. Badge normalization (preserve empty "" for T4-B arrow-only mode)
    if "cta_badge_text" in out and isinstance(out["cta_badge_text"], str):
        badge = out["cta_badge_text"]
        if badge != "" and ("\u203c" in badge or "👇" in badge):
            out["cta_badge_text"] = DEFAULT_CTA_BADGE_TEXT

    subtitles = out.get("subtitles")
    if not isinstance(subtitles, list):
        return out

    normal_text_indices: list[int] = []
    emoji_text_card_count = 0

    for idx, sub in enumerate(subtitles):
        if not isinstance(sub, dict):
            continue
        # 1. 0 deg horizontal lock on every subtitle
        sub["angle"] = 0.0

        raw_text = str(sub.get("text") or "")
        plain_no_emoji = strip_emojis_for_tts(strip_telop_tags(raw_text)).strip()
        if not raw_text.strip() or plain_no_emoji == "":
            # Pure emoji card (e.g. T4-B 😢 / 😎) or empty -> leave text 100% untouched
            continue

        normal_text_indices.append(idx)
        if any(is_em for _, is_em in split_emoji_runs(raw_text)):
            emoji_text_card_count += 1

    # 3. Emoji spam stripper when >1 normal text cards contain emojis
    if emoji_text_card_count > 1:
        for idx in normal_text_indices:
            sub = subtitles[idx]
            sub["text"] = _strip_emoji_runs_preserve_newlines(str(sub.get("text") or ""))
            if isinstance(sub.get("accent"), str) and sub["accent"]:
                sub["accent"] = _strip_emoji_runs_preserve_newlines(sub["accent"]).replace("\n", " ").strip()

    # 4. 70-80% clean white text lock (clear CTA accents, cap remaining accents at 3)
    accented_indices: list[int] = []
    for idx in normal_text_indices:
        sub = subtitles[idx]
        plain_txt = strip_telop_tags(str(sub.get("text") or ""))
        if any(marker in plain_txt for marker in _CTA_NAVIGATION_MARKERS):
            sub["accent"] = ""
            continue
        if str(sub.get("accent") or "").strip():
            accented_indices.append(idx)

    if len(accented_indices) > 3:
        n = len(accented_indices)
        keep_positions = {min(n - 1, int(math.floor((k + 0.5) * n / 3.0))) for k in range(3)}
        keep_indices = {accented_indices[pos] for pos in keep_positions}
        for idx in accented_indices:
            if idx not in keep_indices:
                subtitles[idx]["accent"] = ""

    return out


def _find_bundled_fonts_dir() -> Path | None:
    script_dir = Path(__file__).resolve().parent
    candidates = [
        script_dir.parent / "fonts",
        script_dir.parent.parent / "content" / "fonts",
        script_dir.parent.parent / "dist" / "fonts",
        Path.cwd() / "content" / "fonts",
        Path.cwd() / "dist" / "fonts",
    ]
    for cand in candidates:
        if cand.is_dir():
            return cand
    return None


def _load_bundled_font_manifest() -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {k: dict(v) for k, v in FONT_PRESETS.items()}
    fdir = _find_bundled_fonts_dir()
    if fdir is not None:
        mpath = fdir / "manifest.json"
        if mpath.is_file():
            try:
                data = json.loads(mpath.read_text(encoding="utf-8"))
                for k, v in (data.get("fonts") or {}).items():
                    if isinstance(v, dict) and v.get("file"):
                        merged[str(k)] = dict(v)
            except Exception:
                pass
    return merged


def _download_drive_bytes(file_id: str, timeout: int = 60) -> bytes:
    """Download a public Google Drive file, handling virus-scan confirmation HTML pages."""
    fid = str(file_id or "").strip()
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    opener.addheaders = [("User-Agent", "Mozilla/5.0")]
    url = f"https://drive.google.com/uc?export=download&id={fid}"
    with opener.open(url, timeout=timeout) as resp:
        data = resp.read()
        ct = resp.headers.get("Content-Type", "")
    if b"<!DOCTYPE html>" in data[:512] or b"<html" in data[:512].lower() or "text/html" in ct:
        text = data.decode("utf-8", errors="replace")
        m_act = re.search(r'<form[^>]+id="download-form"[^>]+action="([^"]+)"', text)
        m_uuid = re.search(r'name="uuid"\s+value="([^"]+)"', text)
        m_conf = re.search(r'name="confirm"\s+value="([^"]+)"', text)
        if m_act:
            act = m_act.group(1).replace("&amp;", "&")
            params = [f"id={fid}", "export=download"]
            params.append(f"confirm={m_conf.group(1)}" if m_conf else "confirm=t")
            if m_uuid:
                params.append(f"uuid={m_uuid.group(1)}")
            sep = "&" if "?" in act else "?"
            url2 = act + sep + "&".join(params)
        else:
            url2 = f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
        with opener.open(url2, timeout=timeout) as resp2:
            data = resp2.read()
    return data


def resolve_bundled_font(preset_or_path: str = "rounded_black", allow_download: bool = True) -> str:
    """
    Resolve a bundled Drive font by preset key (`rounded_black`, `rounded_extrabold`, `rounded_bold`,
    `maru_black`, `klee_semibold`), filename, or explicit file path.
    Checks local `content/fonts/` or `dist/fonts/` first, then falls back to SHA-256 verified
    Google Drive cache in `/tmp/muse_fonts/<sha256>_<file>` for standalone Secure VM runs.
    """
    raw = str(preset_or_path or "rounded_black").strip() or "rounded_black"
    direct_p = Path(raw)
    if direct_p.is_file():
        return str(direct_p)

    manifest = _load_bundled_font_manifest()
    spec = manifest.get(raw)
    if spec is None:
        for v in manifest.values():
            if str(v.get("file") or "").lower() == Path(raw).name.lower():
                spec = v
                break
    if spec is None:
        spec = manifest.get("rounded_black")
    if not spec:
        return ""

    fname = str(spec["file"])
    expected_sha = str(spec.get("sha256") or "").strip().lower()
    drive_id = str(spec.get("drive_id") or "").strip()

    fdir = _find_bundled_fonts_dir()
    if fdir is not None:
        local_cand = fdir / fname
        if local_cand.is_file():
            return str(local_cand)

    cache_dir = Path("/tmp/muse_fonts")
    cache_name = f"{expected_sha[:16]}_{fname}" if expected_sha else fname
    cache_path = cache_dir / cache_name
    if cache_path.is_file():
        if not expected_sha or _sha256_file(cache_path).lower() == expected_sha:
            return str(cache_path)

    if allow_download and drive_id:
        try:
            data = _download_drive_bytes(drive_id, timeout=60)
            magic = data[:4]
            if magic not in (b"\x00\x01\x00\x00", b"OTTO"):
                return ""
            actual_sha = hashlib.sha256(data).hexdigest().lower()
            if expected_sha and actual_sha != expected_sha:
                return ""
            cache_dir.mkdir(parents=True, exist_ok=True)
            cache_path.write_bytes(data)
            return str(cache_path)
        except Exception:
            return ""
    return ""


@functools.lru_cache(maxsize=16)
def _parse_ttf_cmap_codepoints(font_path: str) -> frozenset[int] | None:
    """Parse TrueType/OpenType `cmap` table (format 4 / format 12) into supported Unicode codepoints."""
    p = Path(font_path)
    if not p.is_file():
        return None
    try:
        data = p.read_bytes()
        if len(data) < 12 or data[:4] not in (b"\x00\x01\x00\x00", b"OTTO"):
            return None
        num_tables = struct.unpack(">H", data[4:6])[0]
        cmap_off = None
        for i in range(num_tables):
            rec_off = 12 + i * 16
            if rec_off + 16 > len(data):
                break
            tag = data[rec_off : rec_off + 4]
            if tag == b"cmap":
                cmap_off = struct.unpack(">I", data[rec_off + 8 : rec_off + 12])[0]
                break
        if cmap_off is None or cmap_off + 4 > len(data):
            return None
        num_sub = struct.unpack(">H", data[cmap_off + 2 : cmap_off + 4])[0]
        codepoints: set[int] = set()
        for i in range(num_sub):
            sub_rec = cmap_off + 4 + i * 8
            if sub_rec + 8 > len(data):
                break
            pid, eid, rel_off = struct.unpack(">HHI", data[sub_rec : sub_rec + 8])
            if not (pid == 0 or (pid == 3 and eid in (1, 10))):
                continue
            tbl = cmap_off + rel_off
            if tbl + 2 > len(data):
                continue
            fmt = struct.unpack(">H", data[tbl : tbl + 2])[0]
            if fmt == 4 and tbl + 14 <= len(data):
                seg_count = struct.unpack(">H", data[tbl + 6 : tbl + 8])[0] // 2
                end_off = tbl + 14
                start_off = end_off + seg_count * 2 + 2
                delta_off = start_off + seg_count * 2
                range_off = delta_off + seg_count * 2
                for s in range(seg_count):
                    end_c = struct.unpack(">H", data[end_off + s * 2 : end_off + s * 2 + 2])[0]
                    start_c = struct.unpack(">H", data[start_off + s * 2 : start_off + s * 2 + 2])[0]
                    id_delta = struct.unpack(">h", data[delta_off + s * 2 : delta_off + s * 2 + 2])[0]
                    id_roff = struct.unpack(">H", data[range_off + s * 2 : range_off + s * 2 + 2])[0]
                    if start_c == 0xFFFF and end_c == 0xFFFF:
                        continue
                    for cp in range(start_c, end_c + 1):
                        if id_roff == 0:
                            gid = (cp + id_delta) & 0xFFFF
                        else:
                            g_idx_off = range_off + s * 2 + id_roff + (cp - start_c) * 2
                            if g_idx_off + 2 > len(data):
                                gid = 0
                            else:
                                raw_gid = struct.unpack(">H", data[g_idx_off : g_idx_off + 2])[0]
                                gid = (raw_gid + id_delta) & 0xFFFF if raw_gid != 0 else 0
                        if gid != 0:
                            codepoints.add(cp)
            elif fmt == 12 and tbl + 16 <= len(data):
                n_groups = struct.unpack(">I", data[tbl + 12 : tbl + 16])[0]
                g_off = tbl + 16
                for g in range(n_groups):
                    if g_off + 12 > len(data):
                        break
                    sc, ec, sgid = struct.unpack(">III", data[g_off : g_off + 12])
                    g_off += 12
                    for cp in range(sc, ec + 1):
                        if sgid + (cp - sc) != 0:
                            codepoints.add(cp)
        return frozenset(codepoints) if codepoints else None
    except Exception:
        return None


def check_font_glyph_coverage(font_path: str, texts: list[str] | str) -> list[str]:
    """
    Verify that every non-whitespace, non-emoji character in `texts` is covered by `font_path`
    (no `.notdef` tofu boxes). Returns a deduplicated list of missing characters (`[]` = 100% OK).
    """
    if isinstance(texts, str):
        items = [texts]
    else:
        items = [str(t or "") for t in texts]

    chars_to_check: list[str] = []
    seen: set[str] = set()
    for raw in items:
        plain = strip_telop_tags(raw)
        for chunk, is_em in split_emoji_runs(plain):
            if is_em:
                continue
            for ch in chunk:
                if ch.isspace() or ch in ("\u200b", "\u200c", "\u200d", "\ufeff", "\ufe0f"):
                    continue
                if ch not in seen:
                    seen.add(ch)
                    chars_to_check.append(ch)
    if not chars_to_check:
        return []

    cmap = _parse_ttf_cmap_codepoints(font_path)
    if cmap is not None:
        return [ch for ch in chars_to_check if ord(ch) not in cmap]

    # Fallback: Pillow glyph mask comparison against .notdef
    from PIL import ImageFont

    try:
        pil_font = ImageFont.truetype(font_path, 48)
    except OSError:
        return chars_to_check
    notdef_mask = bytes(pil_font.getmask("\u0378"))
    missing: list[str] = []
    for ch in chars_to_check:
        m = bytes(pil_font.getmask(ch))
        if not m or m == notdef_mask:
            missing.append(ch)
    return missing


def _plan_has_pure_emoji_card(plan: dict[str, Any]) -> bool:
    for sub in plan.get("subtitles") or []:
        if not isinstance(sub, dict):
            continue
        raw_text = str(sub.get("text") or "").strip()
        if not raw_text:
            continue
        plain_no_emoji = strip_emojis_for_tts(strip_telop_tags(raw_text)).strip()
        if plain_no_emoji == "":
            return True
    return False


def apply_v16_layout(plan: dict[str, Any], legacy_layout: bool = False) -> dict[str, Any]:
    """
    Apply v16.0 Low-Cognitive-Load Center-Lock layout rules:
      - Skipped when `legacy_layout=True`, `preserve_raw_decorations=True`, explicit
        `layout_version < 16`, or pure-emoji T4-B plans (`😢`/`😎`).
      - Forces all subtitle beats to `position="center"` (`subtitle_anchor_y=960`), disables
        `hook_tag` (`enabled=False`), sets Drive rounded bold font (`rounded_black` / `rounded_bold`),
        sets uniform `66px` / `7px` stroke / `86px` line height / `666px` pre-render max width /
        `1.0x` accent scale, caps `anim="impact"` at <=2 cards (others `"none"`), and sets
        ice-cyan speaker tint for T3 `mic_profile="camera"` while keeping `(540, 960)` fixed.
    """
    if not isinstance(plan, dict):
        return plan
    out = copy.deepcopy(plan)
    if legacy_layout or out.get("preserve_raw_decorations") is True:
        return out
    if out.get("layout_version") is not None:
        try:
            if int(out["layout_version"]) < 16:
                return out
        except (TypeError, ValueError):
            pass
    fmt = str(out.get("format") or "").strip().upper()
    if fmt == "T4-B" or _plan_has_pure_emoji_card(out):
        return out

    out["layout_version"] = max(16, int(out.get("layout_version") or 16))
    out["subtitle_anchor_y"] = int(out.get("subtitle_anchor_y") or V16_SUBTITLE_ANCHOR_Y)
    out["font_preset"] = str(out.get("font_preset") or "rounded_black").strip() or "rounded_black"
    out["legal_note_font_preset"] = (
        str(out.get("legal_note_font_preset") or "rounded_bold").strip() or "rounded_bold"
    )
    if str(out.get("legal_note") or "").strip():
        out.setdefault("legal_note_x", 44)
        out.setdefault("legal_note_y", 202)
        out.setdefault("legal_note_font_size", 22)
        out.setdefault("legal_note_stroke_px", 2)
        out.setdefault("legal_note_line_height", 30)

    hook_tag = out.get("hook_tag")
    if isinstance(hook_tag, dict):
        hook_tag["angle"] = 0.0
        hook_tag["enabled"] = False

    out["subtitle_font_size"] = int(out.get("subtitle_font_size") or V16_SUBTITLE_FONT_SIZE)
    out["subtitle_stroke_px"] = int(out.get("subtitle_stroke_px") or V16_SUBTITLE_STROKE_PX)
    out["subtitle_line_height_px"] = int(out.get("subtitle_line_height_px") or V16_SUBTITLE_LINE_HEIGHT_PX)
    out["subtitle_max_width"] = int(out.get("subtitle_max_width") or V16_SUBTITLE_MAX_WIDTH)
    out["accent_scale"] = float(out.get("accent_scale") if out.get("accent_scale") is not None else 1.0)
    out["max_rendered_card_width_px"] = int(
        out.get("max_rendered_card_width_px") or V16_MAX_RENDERED_CARD_WIDTH_PX
    )

    subtitles = out.get("subtitles")
    if not isinstance(subtitles, list):
        return out

    mic_profiles = {
        str(s.get("mic_profile") or "").strip().lower()
        for s in subtitles
        if isinstance(s, dict) and str(s.get("mic_profile") or "").strip()
    }
    voices = {
        str(s.get("voice") or "").strip()
        for s in subtitles
        if isinstance(s, dict) and str(s.get("voice") or "").strip()
    }
    is_two_speaker = (fmt == "T3") or (len(mic_profiles) >= 2) or (len(voices) >= 2) or ("camera" in mic_profiles)

    impact_used = 0
    for sub in subtitles:
        if not isinstance(sub, dict):
            continue
        sub["position"] = "center"
        sub["angle"] = 0.0
        if not sub.get("lock_font_size"):
            sub["font_size"] = out["subtitle_font_size"]

        raw_anim = str(sub.get("anim") or "none").strip().lower()
        if raw_anim == "impact" and impact_used < 2:
            sub["anim"] = "impact"
            impact_used += 1
        else:
            sub["anim"] = "none"

        mic = str(sub.get("mic_profile") or "").strip().lower()
        tint = str(sub.get("speaker_tint") or "").strip().lower()
        if is_two_speaker and (mic == "camera" or tint == "ice_cyan"):
            sub["speaker_tint"] = "ice_cyan"
        elif tint == "ice_cyan":
            sub["speaker_tint"] = "ice_cyan"
        elif is_two_speaker and mic == "subject":
            sub["speaker_tint"] = "white"

    return out


@functools.lru_cache(maxsize=8)
def _load_apple_emoji_font(strike_sz: int) -> Any:
    from PIL import ImageFont

    if not Path(APPLE_COLOR_EMOJI_FONT).exists():
        return None
    try:
        return ImageFont.truetype(APPLE_COLOR_EMOJI_FONT, strike_sz)
    except OSError:
        return None


@functools.lru_cache(maxsize=256)
def _render_emoji_cluster_cached(cluster: str, target_px: int, fallback_font_path: str = "") -> Any:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

    tpx = max(12, int(round(target_px)))
    strike_sz = 96 if tpx > 64 else 64
    efont = _load_apple_emoji_font(strike_sz)
    glyph: Any = None

    if efont is not None:
        scratch = Image.new("RGBA", (strike_sz * 3, strike_sz * 3), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(scratch)
        try:
            sdraw.text((strike_sz, strike_sz), cluster, font=efont, embedded_color=True)
        except Exception:
            pass
        bbox = scratch.getchannel("A").getbbox()
        if bbox is None and "\ufe0f" not in cluster:
            scratch = Image.new("RGBA", (strike_sz * 3, strike_sz * 3), (0, 0, 0, 0))
            sdraw = ImageDraw.Draw(scratch)
            try:
                sdraw.text((strike_sz, strike_sz), cluster + "\ufe0f", font=efont, embedded_color=True)
            except Exception:
                pass
            bbox = scratch.getchannel("A").getbbox()
        if bbox is not None:
            cropped = scratch.crop(bbox)
            scale = tpx / float(strike_sz)
            new_w = max(1, int(round(cropped.width * scale)))
            new_h = max(1, int(round(cropped.height * scale)))
            glyph = cropped.resize((new_w, new_h), resample=Image.Resampling.LANCZOS)

    if glyph is None:
        # Graceful fallback when Apple Color Emoji.ttc is absent (e.g. Linux VM)
        fpath = detect_japanese_font(fallback_font_path)
        try:
            fb_font = ImageFont.truetype(fpath, tpx) if fpath else ImageFont.load_default()
        except OSError:
            fb_font = ImageFont.load_default()
        scratch = Image.new("RGBA", (tpx * 3, tpx * 3), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(scratch)
        fill_rgba = (232, 42, 68, 255) if any(c in cluster for c in RED_RIM_EMOJIS) else PAPER_RGBA
        sdraw.text((tpx, tpx), cluster, font=fb_font, fill=fill_rgba)
        bbox = scratch.getchannel("A").getbbox()
        if bbox is not None:
            glyph = scratch.crop(bbox)
        else:
            glyph = Image.new("RGBA", (max(4, tpx // 2), tpx), (0, 0, 0, 0))

    pad = EMOJI_SHADOW_PAD
    fg = Image.new("RGBA", (glyph.width + 2 * pad, glyph.height + 2 * pad), (0, 0, 0, 0))
    fg.alpha_composite(glyph, dest=(pad, pad))

    # Crisp 2px rounded white silhouette rim on red symbol emojis (‼️ / ⁉️) so they pop on dark scenes
    if any(ch in cluster for ch in RED_RIM_EMOJIS):
        src_a = fg.getchannel("A")
        rim_a = src_a.copy()
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx == 0 and dy == 0:
                    continue
                if dx * dx + dy * dy <= 5:
                    shifted = ImageChops.offset(src_a, dx, dy)
                    rim_a = ImageChops.lighter(rim_a, shifted)
        rim_layer = Image.new("RGBA", fg.size, (255, 255, 255, 255))
        rim_layer.putalpha(rim_a)
        fg = Image.alpha_composite(rim_layer, fg)

    # Clean soft dark drop shadow (offset=(0, 3), blur=4, alpha=175) — never stroke black over emoji face
    fg_a = fg.getchannel("A")
    sh_a_src = fg_a.point(lambda v: (v * 175) // 255)
    sh_a = Image.new("L", fg.size, 0)
    sh_a.paste(sh_a_src, (0, 3))
    sh_a = sh_a.filter(ImageFilter.GaussianBlur(radius=4))
    shadow_layer = Image.new("RGBA", fg.size, (0, 0, 0, 255))
    shadow_layer.putalpha(sh_a)
    return Image.alpha_composite(shadow_layer, fg)


def render_emoji_cluster_rgba(cluster: str, target_px: int, font_path: str = "") -> Any:
    """
    Render one color emoji cluster at `target_px` using macOS `Apple Color Emoji.ttc` exact bitmap
    strikes (`64`/`96`) + LANCZOS resize + soft drop shadow (plus 2px white rim for `‼️`/`⁉️`).
    Falls back cleanly to the primary Japanese font when `Apple Color Emoji.ttc` is unavailable.
    """
    return _render_emoji_cluster_cached(str(cluster), max(12, int(round(target_px))), str(font_path or "")).copy()


def _emoji_cluster_advance(cluster: str, target_px: int, font_path: str = "") -> float:
    im = _render_emoji_cluster_cached(str(cluster), max(12, int(round(target_px))), str(font_path or ""))
    glyph_w = max(1, im.width - 2 * EMOJI_SHADOW_PAD)
    return float(glyph_w) + max(2.0, target_px * 0.06)


def apply_tts_pronunciations(text: str, plan: dict[str, Any] | None = None) -> str:
    """Apply built-in + plan-defined pronunciation dictionary so TTS reads brand/product names cleanly."""
    out = strip_telop_tags(str(text or ""))
    mapping = dict(DEFAULT_TTS_PRONUNCIATIONS)
    if isinstance(plan, dict) and isinstance(plan.get("tts_pronunciations"), dict):
        for k, v in plan["tts_pronunciations"].items():
            if str(k).strip():
                mapping[str(k)] = str(v)
    for src in sorted(mapping.keys(), key=len, reverse=True):
        out = out.replace(src, mapping[src])
    return out


def resolve_subtitle_tts_text(sub: dict[str, Any], plan: dict[str, Any] | None = None) -> str:
    """Resolve spoken TTS text for a subtitle item (prefers explicit `tts_text`, strips emojis, applies dictionary)."""
    raw = str(sub.get("tts_text") or "").strip()
    if not raw:
        raw = strip_telop_tags(str(sub.get("text") or "")).replace("\n", "")
    cleaned = strip_emojis_for_tts(raw)
    return apply_tts_pronunciations(cleaned, plan)


def resolve_edge_tts_text(sub: dict[str, Any], plan: dict[str, Any] | None = None) -> str:
    """Resolve natural spoken text tuned for Neural `edge-tts` (strips emojis and avoids artificial space pauses)."""
    txt = resolve_subtitle_tts_text(sub, plan)
    for src, dst in EDGE_TTS_READING_HINTS.items():
        txt = txt.replace(src, dst)
    return strip_emojis_for_tts(txt)


def detect_japanese_font(explicit_font: str = "") -> str:
    if explicit_font and Path(explicit_font).exists():
        return explicit_font
    for cand in CANDIDATE_FONTS:
        if Path(cand).exists():
            return cand
    if shutil.which("fc-list"):
        res = subprocess.run(
            ["fc-list", ":lang=ja", "file"],
            capture_output=True,
            text=True,
            check=False,
        )
        for ln in res.stdout.splitlines():
            p = ln.split(":", 1)[0].strip()
            if p and Path(p).exists():
                return p
    return ""


def detect_mincho_font(explicit_font: str = "") -> tuple[str, int]:
    for cand, idx in CANDIDATE_MINCHO_FONTS:
        if Path(cand).exists():
            return cand, idx
    fallback = detect_japanese_font(explicit_font)
    return fallback, 0


def resolve_subtitle_base_y(position: str | None) -> int:
    key = str(position or "center").strip().lower()
    return SUBTITLE_POSITION_Y.get(key, SUBTITLE_BASE_Y)


def parse_styled_line(
    ln: str,
    accent: str = "",
    accent_color: str = "yellow",
) -> list[dict[str, Any]]:
    """
    Parse one subtitle line into contiguous zero-gap segments:
      [{"text": "...", "accent_color": None | "yellow" | "gold" | "pink" | "cyan"}, ...]
    Supports both inline `{{yellow:...}}` / `{{pink:...}}` / `{{cyan:...}}` / `{{gold:...}}` tags
    and plain `accent` substring highlighting (applied only to untagged spans).
    """
    norm_color = str(accent_color or "yellow").strip().lower()
    if norm_color not in ACCENT_STYLES:
        norm_color = "yellow"

    raw_segments: list[dict[str, Any]] = []
    pos = 0
    for m in INLINE_TAG_RE.finditer(ln):
        if m.start() > pos:
            raw_segments.append({"text": ln[pos : m.start()], "accent_color": None})
        raw_segments.append({"text": m.group(2), "accent_color": m.group(1).lower()})
        pos = m.end()
    if pos < len(ln):
        raw_segments.append({"text": ln[pos:], "accent_color": None})

    if not raw_segments:
        return []

    acc = str(accent or "").strip()
    if not acc:
        return [seg for seg in raw_segments if seg["text"]]

    out: list[dict[str, Any]] = []
    for seg in raw_segments:
        if seg["accent_color"] is not None or acc not in seg["text"]:
            if seg["text"]:
                out.append(seg)
            continue
        rem = seg["text"]
        while acc in rem:
            idx = rem.index(acc)
            if idx > 0:
                out.append({"text": rem[:idx], "accent_color": None})
            out.append({"text": acc, "accent_color": norm_color})
            rem = rem[idx + len(acc) :]
        if rem:
            out.append({"text": rem, "accent_color": None})
    return [seg for seg in out if seg["text"]]


def _measure_styled_line(
    segments: list[dict[str, Any]],
    font_normal: Any,
    font_accent: Any,
    draw: Any,
    font_path: str = "",
) -> dict[str, Any]:
    widths: list[float] = []
    seg_runs: list[list[tuple[str, bool, float]]] = []
    total_w = 0.0
    for seg in segments:
        f = font_accent if seg["accent_color"] is not None else font_normal
        seg_px = int(getattr(f, "size", SUBTITLE_FONT_SIZE))
        runs_measured: list[tuple[str, bool, float]] = []
        seg_w = 0.0
        for chunk, is_emoji in split_emoji_runs(seg["text"]):
            if is_emoji:
                rw = _emoji_cluster_advance(chunk, seg_px, font_path=font_path)
            else:
                rw = float(draw.textlength(chunk, font=f))
            runs_measured.append((chunk, is_emoji, rw))
            seg_w += rw
        seg_runs.append(runs_measured)
        widths.append(seg_w)
        total_w += seg_w
    return {
        "segments": segments,
        "widths": widths,
        "seg_runs": seg_runs,
        "total_w": total_w,
    }


def _load_font_pair(
    fpath: str,
    font_index: int,
    size: int,
    accent_scale: float | None = None,
) -> tuple[Any, Any]:
    from PIL import ImageFont

    if not fpath:
        default_font = ImageFont.load_default()
        return default_font, default_font
    eff_scale = ACCENT_SCALE if accent_scale is None else float(accent_scale)
    if eff_scale <= 1.001:
        acc_size = size
    else:
        acc_size = max(size + 2, int(round(size * eff_scale)))
    try:
        fn = ImageFont.truetype(fpath, size, index=font_index)
        fa = ImageFont.truetype(fpath, acc_size, index=font_index)
    except OSError:
        fn = ImageFont.truetype(fpath, size)
        fa = ImageFont.truetype(fpath, acc_size)
    return fn, fa


def _load_fitted_fonts(
    fpath: str,
    font_index: int,
    parsed_lines: list[list[dict[str, Any]]],
    draw: Any,
    max_width: int = SUBTITLE_MAX_WIDTH,
    base_size: int = SUBTITLE_FONT_SIZE,
    accent_scale: float | None = None,
) -> tuple[Any, Any, int]:
    min_sz = min(SUBTITLE_MIN_FONT_SIZE, max(40, int(round(base_size))))
    size = max(min_sz, int(round(base_size)))
    while size >= min_sz:
        fn, fa = _load_font_pair(fpath, font_index, size, accent_scale=accent_scale)
        widest = max(
            (_measure_styled_line(segs, fn, fa, draw, font_path=fpath)["total_w"] for segs in parsed_lines),
            default=0.0,
        )
        if widest <= max_width:
            return fn, fa, size
        size -= 2
    fn, fa = _load_font_pair(fpath, font_index, min_sz, accent_scale=accent_scale)
    return fn, fa, min_sz


def _fit_single_line_fonts(
    fpath: str,
    font_index: int,
    segs: list[dict[str, Any]],
    draw: Any,
    target_size: int,
    max_width: int,
    accent_scale: float | None = None,
) -> tuple[Any, Any, int]:
    min_sz = min(SUBTITLE_MIN_FONT_SIZE, max(32, int(round(target_size))))
    size = max(min_sz, int(round(target_size)))
    while size >= min_sz:
        fn, fa = _load_font_pair(fpath, font_index, size, accent_scale=accent_scale)
        w = _measure_styled_line(segs, fn, fa, draw, font_path=fpath)["total_w"]
        if w <= max_width:
            return fn, fa, size
        size -= 2
    fn, fa = _load_font_pair(fpath, font_index, min_sz, accent_scale=accent_scale)
    return fn, fa, min_sz


def _draw_vertical_gradient_text(
    canvas: Any,
    x: float,
    y: float,
    text: str,
    font: Any,
    top_rgb: tuple[int, int, int],
    bottom_rgb: tuple[int, int, int],
) -> None:
    """Render crisp text filled with a vertical 2-stop gradient clipped tightly to glyph alpha."""
    from PIL import Image, ImageDraw

    mask = Image.new("L", canvas.size, 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.text((x, y), text, font=font, fill=255, anchor="lm")
    bbox = mask.getbbox()
    if not bbox:
        return

    x0, y0, x1, y1 = bbox
    w = max(1, x1 - x0)
    h = max(1, y1 - y0)

    # Build a 1px-wide vertical gradient strip and expand across glyph width
    strip = Image.new("RGBA", (1, h))
    spx = strip.load()
    denom = max(1, h - 1)
    r0, g0, b0 = top_rgb
    r1, g1, b1 = bottom_rgb
    for row in range(h):
        t = row / denom
        # Slight glossy midpoint boost in upper half for juicy TikTok sheen
        t_curve = pow(t, 1.15)
        r = int(round(r0 + (r1 - r0) * t_curve))
        g = int(round(g0 + (g1 - g0) * t_curve))
        b = int(round(b0 + (b1 - b0) * t_curve))
        spx[0, row] = (r, g, b, 255)
    grad = strip.resize((w, h), resample=Image.Resampling.NEAREST)
    sub_mask = mask.crop(bbox)
    grad.putalpha(sub_mask)
    canvas.alpha_composite(grad, dest=(x0, y0))


def _measure_rendered_alpha_bbox(img: Any, alpha_thresh: int = 16) -> tuple[int, int, int, int] | None:
    mask = img.getchannel("A").point(lambda a: 255 if a >= alpha_thresh else 0)
    return mask.getbbox()


def _render_subtitle_image_once(
    text: str,
    accent: str = "",
    font_path: str = "",
    position: str = "center",
    style: str = "ugc_pop",
    accent_color: str = "yellow",
    angle: float = 0.0,
    line_indices: list[int] | None = None,
    font_size: int | None = None,
    line_scales: list[float] | None = None,
    max_width: int | None = None,
    anchor_y_override: int | None = None,
    accent_scale: float | None = None,
    stroke_px: int | None = None,
    line_height_px: int | None = None,
    speaker_tint: str = "",
) -> Any:
    """
    Core 1080x1920 RGBA subtitle renderer supporting:
      - `ugc_pop` (default): bold Gothic/Rounded, gap=0 inline gradient emphasis (`yellow`/`gold`/
        `pink`/`cyan`), per-subtitle `font_size` override, 2-tier `line_scales`, optional v16
        `anchor_y_override`, `accent_scale=1.0`, `stroke_px`, `line_height_px`, and `speaker_tint`.
      - `mincho_editorial`: bold Mincho W6, 2-layer soft shadow, fine dark stroke, champagne gold
        `#FFE680` emphasis, and optional `angle` tilt.
      - Optional `line_indices` subset for pixel-exact `stagger` multi-layer rendering.
    """
    from PIL import Image, ImageDraw, ImageFilter

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    lines = [ln.strip() for ln in str(text).split("\n") if ln.strip()]
    if not lines:
        return img

    style_key = str(style or "ugc_pop").strip().lower()
    is_mincho = style_key == "mincho_editorial"

    if is_mincho:
        fpath, font_index = detect_mincho_font(font_path)
    else:
        fpath, font_index = detect_japanese_font(font_path), 0

    parsed_lines = [parse_styled_line(ln, accent=accent, accent_color=accent_color) for ln in lines]
    probe_draw = ImageDraw.Draw(img)

    base_fs = (
        max(40, min(124, int(round(float(font_size)))))
        if font_size is not None
        else SUBTITLE_FONT_SIZE
    )
    has_line_scales = isinstance(line_scales, (list, tuple)) and len(line_scales) > 0
    if max_width is not None:
        effective_max_width = int(max_width)
    elif has_line_scales or base_fs > SUBTITLE_FONT_SIZE:
        effective_max_width = SUBTITLE_IMPACT_MAX_WIDTH
    else:
        effective_max_width = SUBTITLE_MAX_WIDTH

    eff_accent_scale = ACCENT_SCALE if accent_scale is None else float(accent_scale)

    line_font_specs: list[tuple[Any, Any, int]] = []
    if has_line_scales:
        assert line_scales is not None
        for idx, segs in enumerate(parsed_lines):
            sc = float(line_scales[idx]) if idx < len(line_scales) else 1.0
            sc = max(0.60, min(1.80, sc))
            target_sz = int(round(base_fs * sc))
            line_font_specs.append(
                _fit_single_line_fonts(
                    fpath,
                    font_index,
                    segs,
                    probe_draw,
                    target_sz,
                    effective_max_width,
                    accent_scale=accent_scale,
                )
            )
    else:
        fn_u, fa_u, fs_u = _load_fitted_fonts(
            fpath,
            font_index,
            parsed_lines,
            probe_draw,
            max_width=effective_max_width,
            base_size=base_fs,
            accent_scale=accent_scale,
        )
        line_font_specs = [(fn_u, fa_u, fs_u) for _ in parsed_lines]

    anchor_y = int(anchor_y_override) if anchor_y_override is not None else resolve_subtitle_base_y(position)
    if len(lines) == 1:
        line_ys = [float(anchor_y)]
    elif not has_line_scales:
        uniform_fs = line_font_specs[0][2]
        if line_height_px is not None:
            ratio = uniform_fs / float(max(1, base_fs))
            line_step = max(int(round(uniform_fs * 1.18)), int(round(float(line_height_px) * ratio)))
        else:
            line_step = int(round(uniform_fs * 1.22))
        base_y = anchor_y - ((len(lines) - 1) * (line_step / 2.0))
        line_ys = [base_y + idx * line_step for idx in range(len(lines))]
    else:
        lh_ratio = (float(line_height_px) / float(max(1, base_fs))) if line_height_px is not None else 1.26
        steps = [
            int(round(((line_font_specs[i][2] + line_font_specs[i + 1][2]) / 2.0) * max(1.22, lh_ratio)))
            for i in range(len(lines) - 1)
        ]
        total_span = sum(steps)
        cur_y = float(anchor_y) - total_span / 2.0
        line_ys = [cur_y]
        for st in steps:
            cur_y += st
            line_ys.append(cur_y)

    active_indices = set(range(len(lines))) if line_indices is None else set(line_indices)

    # Precompute segment/emoji-run coordinates across all lines (zero artificial gap!)
    positioned_lines: list[dict[str, Any]] = []
    for idx, segs in enumerate(parsed_lines):
        if idx not in active_indices:
            continue
        fn_i, fa_i, fs_i = line_font_specs[idx]
        acc_size_i = fs_i if eff_accent_scale <= 1.001 else max(fs_i + 2, int(round(fs_i * eff_accent_scale)))
        lay = _measure_styled_line(segs, fn_i, fa_i, probe_draw, font_path=fpath)
        y = line_ys[idx]
        cursor_x = (CANVAS_W - lay["total_w"]) / 2.0
        seg_items: list[dict[str, Any]] = []
        for seg, runs_measured in zip(segs, lay["seg_runs"]):
            is_acc = seg["accent_color"] is not None
            run_font = fa_i if is_acc else fn_i
            run_size = acc_size_i if is_acc else fs_i
            run_y = y - (round(fs_i * 0.02) if (is_acc and eff_accent_scale > 1.001) else 0.0)
            for chunk, is_emoji, rw in runs_measured:
                seg_items.append(
                    {
                        "text": chunk,
                        "is_emoji": is_emoji,
                        "accent_color": seg["accent_color"],
                        "font": run_font,
                        "size": run_size,
                        "x": cursor_x,
                        "y": run_y,
                        "w": rw,
                    }
                )
                cursor_x += rw
        positioned_lines.append({"y": y, "items": seg_items})

    if not positioned_lines:
        return img

    use_ice_cyan = str(speaker_tint or "").strip().lower() == "ice_cyan"

    if is_mincho:
        # 2-layer soft shadow: wide ambient shadow (blur=9) + strong close grounding shadow (blur=2)
        shadow_wide = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        shadow_near = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        sw_draw = ImageDraw.Draw(shadow_wide)
        sn_draw = ImageDraw.Draw(shadow_near)

        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"]:
                    continue
                fine_stroke = max(4, int(round(it["size"] * 0.07)))
                sw_draw.text(
                    (it["x"], it["y"] + 6.0),
                    it["text"],
                    font=it["font"],
                    fill=(0, 0, 0, 185),
                    anchor="lm",
                    stroke_width=fine_stroke + 2,
                    stroke_fill=(0, 0, 0, 185),
                )
                sn_draw.text(
                    (it["x"], it["y"] + 2.0),
                    it["text"],
                    font=it["font"],
                    fill=(0, 0, 0, 215),
                    anchor="lm",
                    stroke_width=fine_stroke,
                    stroke_fill=(0, 0, 0, 215),
                )

        img = Image.alpha_composite(img, shadow_wide.filter(ImageFilter.GaussianBlur(radius=9)))
        img = Image.alpha_composite(img, shadow_near.filter(ImageFilter.GaussianBlur(radius=2)))
        draw = ImageDraw.Draw(img)

        # Pass 2: crisp dark rim across all text segments first
        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"]:
                    continue
                fine_stroke = max(4, int(round(it["size"] * 0.07)))
                draw.text(
                    (it["x"], it["y"]),
                    it["text"],
                    font=it["font"],
                    fill=MINCHO_INK_RGBA,
                    anchor="lm",
                    stroke_width=fine_stroke,
                    stroke_fill=MINCHO_INK_RGBA,
                )

        # Pass 3: crisp pure-white or champagne-gold fill
        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"]:
                    continue
                if it["accent_color"] is not None:
                    _draw_vertical_gradient_text(
                        img,
                        it["x"],
                        it["y"],
                        it["text"],
                        it["font"],
                        MINCHO_ACCENT_TOP_RGB,
                        MINCHO_ACCENT_BOTTOM_RGB,
                    )
                else:
                    draw.text(
                        (it["x"], it["y"]),
                        it["text"],
                        font=it["font"],
                        fill=PAPER_RGBA,
                        anchor="lm",
                    )
    else:
        # `ugc_pop`: crisp single outer outline (zero muddy white inner rim!) + vibrant fill
        shadow_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow_layer)

        # Pass 1: unified drop shadow (pink uses tighter offset=(0,4), alpha=185)
        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"]:
                    continue
                ac = it["accent_color"]
                if ac is not None:
                    spec = ACCENT_STYLES[ac]
                    ow = (
                        int(stroke_px)
                        if stroke_px is not None
                        else max(8, int(round(it["size"] * spec["outer_stroke_ratio"])))
                    )
                    sy = float(spec.get("shadow_offset_y", 5.0))
                    sc = spec.get("shadow_rgba", SHADOW_RGBA)
                else:
                    ow = int(stroke_px) if stroke_px is not None else max(7, int(round(it["size"] * 0.15)))
                    sy = 5.0
                    sc = SHADOW_RGBA
                sdraw.text(
                    (it["x"], it["y"] + sy),
                    it["text"],
                    font=it["font"],
                    fill=sc,
                    anchor="lm",
                    stroke_width=ow,
                    stroke_fill=sc,
                )
        img = Image.alpha_composite(img, shadow_layer.filter(ImageFilter.GaussianBlur(radius=6)))
        draw = ImageDraw.Draw(img)

        # Pass 2a: outer dark outlines for normal segments first
        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"] or it["accent_color"] is not None:
                    continue
                nw = int(stroke_px) if stroke_px is not None else max(7, int(round(it["size"] * 0.15)))
                draw.text(
                    (it["x"], it["y"]),
                    it["text"],
                    font=it["font"],
                    fill=INK_RGBA,
                    anchor="lm",
                    stroke_width=nw,
                    stroke_fill=INK_RGBA,
                )

        # Pass 2b: outer outlines for accent segments (keeps coral-rose pink rim clean at gap=0 joins)
        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"]:
                    continue
                ac = it["accent_color"]
                if ac is None:
                    continue
                spec = ACCENT_STYLES[ac]
                ow = (
                    int(stroke_px)
                    if stroke_px is not None
                    else max(8, int(round(it["size"] * spec["outer_stroke_ratio"])))
                )
                oc = spec["outer_stroke_rgba"]
                draw.text(
                    (it["x"], it["y"]),
                    it["text"],
                    font=it["font"],
                    fill=oc,
                    anchor="lm",
                    stroke_width=ow,
                    stroke_fill=oc,
                )

        # Pass 3: pure-white (or T3 ice-cyan) normal text & razor-sharp accent fills
        draw = ImageDraw.Draw(img)
        for pl in positioned_lines:
            for it in pl["items"]:
                if it["is_emoji"]:
                    continue
                ac = it["accent_color"]
                if ac is not None:
                    spec = ACCENT_STYLES[ac]
                    if spec["top_rgb"] == spec["bottom_rgb"]:
                        r, g, b = spec["top_rgb"]
                        draw.text(
                            (it["x"], it["y"]),
                            it["text"],
                            font=it["font"],
                            fill=(r, g, b, 255),
                            anchor="lm",
                        )
                    else:
                        _draw_vertical_gradient_text(
                            img,
                            it["x"],
                            it["y"],
                            it["text"],
                            it["font"],
                            spec["top_rgb"],
                            spec["bottom_rgb"],
                        )
                elif use_ice_cyan:
                    _draw_vertical_gradient_text(
                        img,
                        it["x"],
                        it["y"],
                        it["text"],
                        it["font"],
                        V16_SPEAKER_ICE_CYAN_TOP_RGB,
                        V16_SPEAKER_ICE_CYAN_BOTTOM_RGB,
                    )
                else:
                    draw.text(
                        (it["x"], it["y"]),
                        it["text"],
                        font=it["font"],
                        fill=PAPER_RGBA,
                        anchor="lm",
                    )

    # Pass 4: composite native full-color emojis inline (never stroked with black ink)
    for pl in positioned_lines:
        for it in pl["items"]:
            if not it["is_emoji"]:
                continue
            em_im = render_emoji_cluster_rgba(it["text"], it["size"], font_path=fpath)
            glyph_w = max(1, em_im.width - 2 * EMOJI_SHADOW_PAD)
            dx = (it["w"] - glyph_w) / 2.0
            paste_x = int(round(it["x"] + dx - EMOJI_SHADOW_PAD))
            paste_y = int(round(it["y"] - em_im.height / 2.0))
            if paste_x < 0 or paste_y < 0 or paste_x + em_im.width > CANVAS_W or paste_y + em_im.height > CANVAS_H:
                crop_x0 = max(0, -paste_x)
                crop_y0 = max(0, -paste_y)
                crop_x1 = min(em_im.width, CANVAS_W - paste_x)
                crop_y1 = min(em_im.height, CANVAS_H - paste_y)
                if crop_x1 > crop_x0 and crop_y1 > crop_y0:
                    img.alpha_composite(
                        em_im.crop((crop_x0, crop_y0, crop_x1, crop_y1)),
                        dest=(max(0, paste_x), max(0, paste_y)),
                    )
            else:
                img.alpha_composite(em_im, dest=(paste_x, paste_y))

    if abs(float(angle or 0.0)) > 0.05:
        # Match Canvas `ctx.rotate(angle * Math.PI / 180)` sign convention (negative = counter-clockwise)
        img = img.rotate(
            -float(angle),
            resample=Image.Resampling.BICUBIC,
            center=(CANVAS_W / 2.0, anchor_y),
        )

    return img


def _render_subtitle_image(
    text: str,
    accent: str = "",
    font_path: str = "",
    position: str = "center",
    style: str = "ugc_pop",
    accent_color: str = "yellow",
    angle: float = 0.0,
    line_indices: list[int] | None = None,
    font_size: int | None = None,
    line_scales: list[float] | None = None,
    max_width: int | None = None,
    anchor_y_override: int | None = None,
    accent_scale: float | None = None,
    stroke_px: int | None = None,
    line_height_px: int | None = None,
    speaker_tint: str = "",
    max_bbox_width: int | None = None,
) -> Any:
    """
    Wrapper around `_render_subtitle_image_once` that optionally enforces a strict post-render
    visible bbox width limit (`alpha >= 16`: `bbox_width <= max_bbox_width` and `right_x < 920`)
    by stepping `font_size` down in 2px increments when needed (v16 low-cognitive-load guard).
    """
    cur_fs = font_size
    img = _render_subtitle_image_once(
        text=text,
        accent=accent,
        font_path=font_path,
        position=position,
        style=style,
        accent_color=accent_color,
        angle=angle,
        line_indices=line_indices,
        font_size=cur_fs,
        line_scales=line_scales,
        max_width=max_width,
        anchor_y_override=anchor_y_override,
        accent_scale=accent_scale,
        stroke_px=stroke_px,
        line_height_px=line_height_px,
        speaker_tint=speaker_tint,
    )
    if max_bbox_width is None:
        return img

    fs_try = int(cur_fs) if cur_fs is not None else SUBTITLE_FONT_SIZE
    while fs_try > 40:
        bb = _measure_rendered_alpha_bbox(img, alpha_thresh=16)
        if not bb:
            break
        bw = bb[2] - bb[0]
        if bw <= int(max_bbox_width) and bb[2] < V16_MAX_CARD_RIGHT_X:
            break
        fs_try -= 2
        img = _render_subtitle_image_once(
            text=text,
            accent=accent,
            font_path=font_path,
            position=position,
            style=style,
            accent_color=accent_color,
            angle=angle,
            line_indices=line_indices,
            font_size=fs_try,
            line_scales=line_scales,
            max_width=max_width,
            anchor_y_override=anchor_y_override,
            accent_scale=accent_scale,
            stroke_px=stroke_px,
            line_height_px=line_height_px,
            speaker_tint=speaker_tint,
        )
    return img


def render_subtitle_card_png(
    text: str,
    accent: str,
    out_path: Path,
    font_path: str = "",
    position: str = "center",
    style: str = "ugc_pop",
    accent_color: str = "yellow",
    angle: float = 0.0,
    line_indices: list[int] | None = None,
    font_size: int | None = None,
    line_scales: list[float] | None = None,
    max_width: int | None = None,
    anchor_y_override: int | None = None,
    accent_scale: float | None = None,
    stroke_px: int | None = None,
    line_height_px: int | None = None,
    speaker_tint: str = "",
    max_bbox_width: int | None = None,
) -> Path:
    """Render a full 1080x1920 transparent subtitle PNG."""
    img = _render_subtitle_image(
        text=text,
        accent=accent,
        font_path=font_path,
        position=position,
        style=style,
        accent_color=accent_color,
        angle=angle,
        line_indices=line_indices,
        font_size=font_size,
        line_scales=line_scales,
        max_width=max_width,
        anchor_y_override=anchor_y_override,
        accent_scale=accent_scale,
        stroke_px=stroke_px,
        line_height_px=line_height_px,
        speaker_tint=speaker_tint,
        max_bbox_width=max_bbox_width,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path


def render_subtitle_card_cropped(
    text: str,
    accent: str,
    out_path: Path,
    font_path: str = "",
    position: str = "center",
    style: str = "ugc_pop",
    accent_color: str = "yellow",
    angle: float = 0.0,
    line_indices: list[int] | None = None,
    pad: int = 24,
    font_size: int | None = None,
    line_scales: list[float] | None = None,
    max_width: int | None = None,
    anchor_y_override: int | None = None,
    accent_scale: float | None = None,
    stroke_px: int | None = None,
    line_height_px: int | None = None,
    speaker_tint: str = "",
    max_bbox_width: int | None = None,
    metrics_out: dict[str, int] | None = None,
) -> tuple[Path, int, int]:
    """
    Render subtitle onto a tight even-dimensioned transparent PNG cropped around its alpha bbox
    with `pad` px margin, returning `(out_path, bx, by)` for fast FFmpeg animated overlay compositing.
    """
    img = _render_subtitle_image(
        text=text,
        accent=accent,
        font_path=font_path,
        position=position,
        style=style,
        accent_color=accent_color,
        angle=angle,
        line_indices=line_indices,
        font_size=font_size,
        line_scales=line_scales,
        max_width=max_width,
        anchor_y_override=anchor_y_override,
        accent_scale=accent_scale,
        stroke_px=stroke_px,
        line_height_px=line_height_px,
        speaker_tint=speaker_tint,
        max_bbox_width=max_bbox_width,
    )
    if isinstance(metrics_out, dict):
        vis_bb = _measure_rendered_alpha_bbox(img, alpha_thresh=16)
        if vis_bb:
            metrics_out["bbox_width_px"] = int(vis_bb[2] - vis_bb[0])
            metrics_out["right_x"] = int(vis_bb[2])
            metrics_out["left_x"] = int(vis_bb[0])
            metrics_out["top_y"] = int(vis_bb[1])
            metrics_out["bottom_y"] = int(vis_bb[3])
    bbox = img.getchannel("A").getbbox()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not bbox:
        img.crop((0, 0, 4, 4)).save(out_path, "PNG")
        return out_path, 0, 0

    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(CANVAS_W, bbox[2] + pad)
    y1 = min(CANVAS_H, bbox[3] + pad)
    # Enforce even dimensions for clean FFmpeg yuv/rgba blending
    if (x1 - x0) % 2 == 1:
        if x1 < CANVAS_W:
            x1 += 1
        elif x0 > 0:
            x0 -= 1
    if (y1 - y0) % 2 == 1:
        if y1 < CANVAS_H:
            y1 += 1
        elif y0 > 0:
            y0 -= 1
    cropped = img.crop((x0, y0, x1, y1))
    cropped.save(out_path, "PNG")
    return out_path, x0, y0


def _render_hook_tag_image(
    text: str,
    font_path: str = "",
    y: int = HOOK_TAG_Y,
    font_size: int = HOOK_TAG_FONT_SIZE,
    stroke_w: int = HOOK_TAG_STROKE,
    angle: float = HOOK_TAG_TILT_DEG,
) -> Any:
    """
    Render a casual TikTok-native top eyebrow hook tag at `y=265` (`36px` W8 pure-white text +
    `7px #0D0E12` black stroke + inline color emoji + soft drop shadow, subtle `-1.5°` tilt).
    """
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    clean_text = strip_telop_tags(str(text or "").replace("\n", " ")).strip()
    if not clean_text:
        return img

    fpath = detect_japanese_font(font_path)
    runs = split_emoji_runs(clean_text)
    probe = ImageDraw.Draw(img)
    fs = max(24, int(round(font_size)))
    tfont: Any = ImageFont.load_default()
    measured: list[tuple[str, bool, float]] = []
    total_w = 0.0
    while fs >= 24:
        if fpath:
            try:
                tfont = ImageFont.truetype(fpath, fs, index=0)
            except OSError:
                tfont = ImageFont.truetype(fpath, fs)
        else:
            tfont = ImageFont.load_default()
        measured = []
        total_w = 0.0
        for chunk, is_em in runs:
            if is_em:
                rw = _emoji_cluster_advance(chunk, fs + 2, font_path=fpath)
            else:
                rw = float(probe.textlength(chunk, font=tfont))
            measured.append((chunk, is_em, rw))
            total_w += rw
        if total_w <= 860.0 or not fpath:
            break
        fs -= 2

    sw = max(5, int(round(stroke_w * (fs / float(max(1, font_size))))))
    anchor_y = float(y)
    cursor_x = (CANVAS_W - total_w) / 2.0

    sh_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(sh_layer)
    cx = cursor_x
    for chunk, is_em, rw in measured:
        if not is_em:
            sh_draw.text(
                (cx, anchor_y + 4.0),
                chunk,
                font=tfont,
                fill=SHADOW_RGBA,
                anchor="lm",
                stroke_width=sw,
                stroke_fill=SHADOW_RGBA,
            )
        cx += rw
    img = Image.alpha_composite(img, sh_layer.filter(ImageFilter.GaussianBlur(radius=5)))
    draw = ImageDraw.Draw(img)

    cx = cursor_x
    for chunk, is_em, rw in measured:
        if not is_em:
            draw.text(
                (cx, anchor_y),
                chunk,
                font=tfont,
                fill=INK_RGBA,
                anchor="lm",
                stroke_width=sw,
                stroke_fill=INK_RGBA,
            )
        cx += rw
    cx = cursor_x
    for chunk, is_em, rw in measured:
        if not is_em:
            draw.text((cx, anchor_y), chunk, font=tfont, fill=PAPER_RGBA, anchor="lm")
        cx += rw

    cx = cursor_x
    for chunk, is_em, rw in measured:
        if is_em:
            em_im = render_emoji_cluster_rgba(chunk, fs + 2, font_path=fpath)
            glyph_w = max(1, em_im.width - 2 * EMOJI_SHADOW_PAD)
            dx = (rw - glyph_w) / 2.0
            px = int(round(cx + dx - EMOJI_SHADOW_PAD))
            py = int(round(anchor_y - em_im.height / 2.0))
            img.alpha_composite(em_im, dest=(max(0, px), max(0, py)))
        cx += rw

    if abs(float(angle or 0.0)) > 0.05:
        img = img.rotate(
            -float(angle),
            resample=Image.Resampling.BICUBIC,
            center=(CANVAS_W / 2.0, anchor_y),
        )
    return img


def render_hook_tag_png(
    text: str,
    out_path: Path,
    font_path: str = "",
    y: int = HOOK_TAG_Y,
    font_size: int = HOOK_TAG_FONT_SIZE,
    stroke_w: int = HOOK_TAG_STROKE,
    angle: float = HOOK_TAG_TILT_DEG,
) -> Path:
    """Render full 1080x1920 transparent PNG for the opening top hook tag."""
    img = _render_hook_tag_image(
        text=text,
        font_path=font_path,
        y=y,
        font_size=font_size,
        stroke_w=stroke_w,
        angle=angle,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path


def render_hook_tag_cropped(
    text: str,
    out_path: Path,
    font_path: str = "",
    y: int = HOOK_TAG_Y,
    font_size: int = HOOK_TAG_FONT_SIZE,
    stroke_w: int = HOOK_TAG_STROKE,
    angle: float = HOOK_TAG_TILT_DEG,
    pad: int = 24,
) -> tuple[Path, int, int]:
    """Render tight even-dimensioned cropped PNG for the top hook tag, returning `(out_path, bx, by)`."""
    img = _render_hook_tag_image(
        text=text,
        font_path=font_path,
        y=y,
        font_size=font_size,
        stroke_w=stroke_w,
        angle=angle,
    )
    bbox = img.getchannel("A").getbbox()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not bbox:
        img.crop((0, 0, 4, 4)).save(out_path, "PNG")
        return out_path, 0, 0

    x0 = max(0, bbox[0] - pad)
    y0 = max(0, bbox[1] - pad)
    x1 = min(CANVAS_W, bbox[2] + pad)
    y1 = min(CANVAS_H, bbox[3] + pad)
    if (x1 - x0) % 2 == 1:
        if x1 < CANVAS_W:
            x1 += 1
        elif x0 > 0:
            x0 -= 1
    if (y1 - y0) % 2 == 1:
        if y1 < CANVAS_H:
            y1 += 1
        elif y0 > 0:
            y0 -= 1
    img.crop((x0, y0, x1, y1)).save(out_path, "PNG")
    return out_path, x0, y0


def render_legal_note_png(
    note_text: str,
    out_path: Path,
    font_path: str = "",
    x0: int = 34,
    y0: int = 124,
    font_size: int = 20,
    stroke_px: int = 2,
    line_spacing: int = 27,
) -> Path:
    """
    Render a compliant top-left horizontal micro-disclaimer (default `20px` W6 white, `line_spacing=27px`,
    left-aligned at `x=34, y=124` with subtle `2px #0D0E12` stroke + soft drop shadow) on 1080x1920 RGBA.
    Never sent to TTS.
    """
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    lines = [ln.strip() for ln in str(note_text or "").split("\n") if ln.strip()]
    if not lines:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, "PNG")
        return out_path

    # Prefer W6 Gothic for crisp micro-disclaimer legibility unless explicit font_path supplied
    w6_cand = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"
    fpath = w6_cand if (not font_path and Path(w6_cand).exists()) else detect_japanese_font(font_path)
    fs = int(font_size)
    lsp = int(line_spacing)
    sw = max(1, int(stroke_px))
    if fpath:
        try:
            lfont = ImageFont.truetype(fpath, fs, index=0)
        except OSError:
            lfont = ImageFont.truetype(fpath, fs)
    else:
        lfont = ImageFont.load_default()

    sh_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(sh_layer)
    for idx, ln in enumerate(lines):
        ly = int(y0) + idx * lsp
        sh_draw.text(
            (int(x0), ly + 2),
            ln,
            font=lfont,
            fill=(0, 0, 0, 170),
            anchor="la",
            stroke_width=sw,
            stroke_fill=(0, 0, 0, 170),
        )
    img = Image.alpha_composite(img, sh_layer.filter(ImageFilter.GaussianBlur(radius=3)))

    draw = ImageDraw.Draw(img)
    for idx, ln in enumerate(lines):
        ly = int(y0) + idx * lsp
        draw.text(
            (int(x0), ly),
            ln,
            font=lfont,
            fill=PAPER_RGBA,
            anchor="la",
            stroke_width=sw,
            stroke_fill=INK_RGBA,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path


def render_arrow_overlay_png(
    out_path: Path,
    badge_text: str = DEFAULT_CTA_BADGE_TEXT,
    font_path: str = "",
) -> Path:
    """
    Render a 1080x1920 transparent PNG with ZERO tilt (`0°` straight horizontal badge + sleek
    straight-downward vivid red arrow `#F42434`), strictly inside `x=[22..288], y=[1168..1416]`
    so even at max `+16px` vertical bounce it remains strictly above TikTok Shop's `y=1440` bar:
      - Line 1 (omitted when `badge_text == ""`): `38px` W8 Gothic pure-white `#FFFFFF` fill +
        crisp `8px #E42C6A` coral-rose stroke + inline color emoji, centered at `x=154, y=1242` (`0°`)
      - Below: sleek pure vivid-red downward arrow (`#F42434`, no white sticker outline) centered at
        `x=154`, shaft width `28px` from `y=1280` (or `y=1246` when no badge) to `y=1344`,
        head width `78px` and head height `50px` (`(115, 1344) -> (193, 1344) -> (154, 1394)`),
        with clean dark drop shadow (`offset=(0, 4), blur=5, alpha=170`). Zero pill box, zero tilt.
    """
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    full = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    clean_badge = str(badge_text or "").strip()
    fpath = detect_japanese_font(font_path)
    cx_center = 154.0

    # 1. Straight horizontal badge text (`0°`, no pill box)
    if clean_badge:
        runs = split_emoji_runs(clean_badge)
        probe = ImageDraw.Draw(full)
        badge_fs = 38
        bfont: Any = ImageFont.load_default()
        measured_runs: list[tuple[str, bool, float]] = []
        total_w = 0.0
        while badge_fs >= 24:
            if fpath:
                try:
                    bfont = ImageFont.truetype(fpath, badge_fs, index=0)
                except OSError:
                    bfont = ImageFont.truetype(fpath, badge_fs)
            else:
                bfont = ImageFont.load_default()
            measured_runs = []
            total_w = 0.0
            for chunk, is_em in runs:
                if is_em:
                    rw = _emoji_cluster_advance(chunk, badge_fs + 2, font_path=fpath)
                else:
                    rw = float(probe.textlength(chunk, font=bfont))
                measured_runs.append((chunk, is_em, rw))
                total_w += rw
            if total_w <= 252.0 or not fpath:
                break
            badge_fs -= 2

        stroke_w = max(6, int(round(badge_fs * (8.0 / 38.0))))
        badge_y = 1236.0
        cursor_x = cx_center - total_w / 2.0

        sh_text = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        sh_tdraw = ImageDraw.Draw(sh_text)
        cx = cursor_x
        for chunk, is_em, rw in measured_runs:
            if not is_em:
                sh_tdraw.text(
                    (cx, badge_y + 4.0),
                    chunk,
                    font=bfont,
                    fill=(0, 0, 0, 170),
                    anchor="lm",
                    stroke_width=stroke_w,
                    stroke_fill=(0, 0, 0, 170),
                )
            cx += rw
        full = Image.alpha_composite(full, sh_text.filter(ImageFilter.GaussianBlur(radius=4)))

        fdraw = ImageDraw.Draw(full)
        cx = cursor_x
        for chunk, is_em, rw in measured_runs:
            if not is_em:
                fdraw.text(
                    (cx, badge_y),
                    chunk,
                    font=bfont,
                    fill=CTA_PINK_STROKE_RGBA,
                    anchor="lm",
                    stroke_width=stroke_w,
                    stroke_fill=CTA_PINK_STROKE_RGBA,
                )
            cx += rw
        cx = cursor_x
        for chunk, is_em, rw in measured_runs:
            if not is_em:
                fdraw.text(
                    (cx, badge_y),
                    chunk,
                    font=bfont,
                    fill=PAPER_RGBA,
                    anchor="lm",
                )
            cx += rw
        cx = cursor_x
        for chunk, is_em, rw in measured_runs:
            if is_em:
                em_im = render_emoji_cluster_rgba(chunk, badge_fs + 2, font_path=fpath)
                glyph_w = max(1, em_im.width - 2 * EMOJI_SHADOW_PAD)
                dx = (rw - glyph_w) / 2.0
                px = int(round(cx + dx - EMOJI_SHADOW_PAD))
                py = int(round(badge_y - em_im.height / 2.0))
                full.alpha_composite(em_im, dest=(max(0, px), max(0, py)))
            cx += rw

    # 2. Sleek straight-downward pure vivid red arrow (`#F42434`, 0° vertical, no white sticker outline)
    shaft_top = 1280 if clean_badge else 1258
    shaft_half = 14  # 28px shaft width
    head_half = 39   # 78px head width
    tip_y = 1394
    head_top_y = tip_y - 50  # 1344 (50px head height)
    arrow_poly = [
        (int(cx_center) - shaft_half, shaft_top),
        (int(cx_center) + shaft_half, shaft_top),
        (int(cx_center) + shaft_half, head_top_y),
        (int(cx_center) + head_half, head_top_y),
        (int(cx_center), tip_y),
        (int(cx_center) - head_half, head_top_y),
        (int(cx_center) - shaft_half, head_top_y),
    ]

    arrow_fg = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    adraw = ImageDraw.Draw(arrow_fg)
    adraw.polygon(arrow_poly, fill=CTA_ARROW_RED_RGBA)

    # Clean dark drop shadow (offset=(0, 4), blur=5, alpha=170)
    sh_a_src = arrow_fg.getchannel("A").point(lambda v: (v * 170) // 255)
    sh_a = Image.new("L", (CANVAS_W, CANVAS_H), 0)
    sh_a.paste(sh_a_src, (0, 4))
    sh_a = sh_a.filter(ImageFilter.GaussianBlur(radius=5))
    sh_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 255))
    sh_layer.putalpha(sh_a)

    full = Image.alpha_composite(full, sh_layer)
    full = Image.alpha_composite(full, arrow_fg)

    # Trim sub-visible blur halo (<6 alpha) for tight safe-zone bbox
    trimmed_a = full.getchannel("A").point(lambda a: 0 if a < 6 else a)
    full.putalpha(trimmed_a)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    full.save(out_path, "PNG")
    return out_path


def _split_text_into_jet_chunks(text: str, target_chunks: int) -> list[str]:
    """Split a long subtitle string into `target_chunks` readable single-breath chunks."""
    raw = str(text or "").strip()
    if not raw or target_chunks <= 1:
        return [raw] if raw else []

    lines = [ln.strip() for ln in raw.split("\n") if ln.strip()]
    if len(lines) >= target_chunks:
        # Group lines evenly into target_chunks
        groups: list[str] = []
        per = len(lines) / target_chunks
        for i in range(target_chunks):
            a = int(round(i * per))
            b = int(round((i + 1) * per))
            part = "\n".join(lines[a:b]).strip()
            if part:
                groups.append(part)
        if len(groups) >= 2:
            return groups

    # Split clauses by line breaks, Japanese punctuation, or spaces
    tokens = [t.strip() for t in re.split(r"[\n、。！？!?　 ]+", raw) if t.strip()]
    if len(tokens) >= 2:
        k = min(target_chunks, len(tokens))
        total_len = sum(len(strip_telop_tags(t)) for t in tokens)
        target_len = max(1.0, total_len / k)
        chunks: list[str] = []
        buf: list[str] = []
        buf_len = 0
        for idx, tok in enumerate(tokens):
            tok_len = len(strip_telop_tags(tok))
            rem_tokens = len(tokens) - idx
            rem_chunks = k - len(chunks)
            if buf and (buf_len + tok_len > target_len * 1.18 or rem_tokens == rem_chunks - 1):
                chunks.append("\n".join(buf) if len(buf) <= 2 else "".join(buf))
                buf = [tok]
                buf_len = tok_len
            else:
                buf.append(tok)
                buf_len += tok_len
        if buf:
            chunks.append("\n".join(buf) if len(buf) <= 2 else "".join(buf))
        if len(chunks) >= 2:
            return chunks

    return [raw]


def normalize_jet_subtitles(
    subtitles: list[dict[str, Any]],
    max_chunk_sec: float = 1.85,
    min_chars_to_split: int = 0,
) -> list[dict[str, Any]]:
    """
    Auto-split overly long (> `max_chunk_sec`) multi-line or multi-clause subtitle blocks
    into snappy 0.85-1.45s single-breath pop chunks proportional to character count,
    unless `lock_chunk: True` is set on the subtitle.
    """
    result: list[dict[str, Any]] = []
    for sub in subtitles:
        if not isinstance(sub, dict):
            continue
        txt = str(sub.get("text") or "").strip()
        if not txt:
            continue
        s = float(sub.get("start") or 0.0)
        e = float(sub.get("end") or 0.0)
        dur = e - s
        plain = strip_telop_tags(txt).replace("\n", "")
        lines = [ln.strip() for ln in txt.split("\n") if ln.strip()]
        has_multi_part = (len(lines) >= 2) or bool(re.search(r"[、。！？!?　 ]", txt))
        should_split = (
            dur > max_chunk_sec
            and not bool(sub.get("lock_chunk"))
            and has_multi_part
            and (min_chars_to_split <= 0 or len(plain) >= min_chars_to_split or len(lines) >= 3)
        )
        if not should_split:
            result.append(dict(sub))
            continue

        target_chunks = max(2, int(round(dur / 1.15)))
        parts = _split_text_into_jet_chunks(txt, target_chunks)
        if len(parts) < 2:
            result.append(dict(sub))
            continue

        weights = [max(1, len(strip_telop_tags(p).replace("\n", ""))) for p in parts]
        total_w = float(sum(weights))
        cur = s
        orig_accent = str(sub.get("accent") or "")
        for idx, (part, w) in enumerate(zip(parts, weights)):
            seg_dur = dur * (w / total_w)
            nxt = e if idx == len(parts) - 1 else round(cur + seg_dur, 3)
            item = dict(sub)
            item["start"] = round(cur, 3)
            item["end"] = round(nxt, 3)
            item["text"] = part
            if orig_accent and orig_accent not in strip_telop_tags(part):
                item["accent"] = ""
            if item.get("anim") == "stagger" and "\n" not in part:
                item["anim"] = "pop"
            item.pop("tts_text", None)
            result.append(item)
            cur = nxt
    return result


def probe_clip_info(clip_path: Path, fallback_sec: float = 20.0) -> dict[str, Any]:
    """
    Probe a video clip via `ffprobe` for duration, audio stream presence, and HDR HLG (`arib-std-b67`).
    Safely falls back when `ffprobe` is unavailable or `clip_path` is a dry-run placeholder.
    """
    ffprobe_bin = find_ffprobe_binary()
    if ffprobe_bin and clip_path.exists():
        res = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                str(clip_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            try:
                data = json.loads(res.stdout)
                streams = data.get("streams") or []
                fmt = data.get("format") or {}
                dur = fallback_sec
                if fmt.get("duration"):
                    try:
                        val = float(fmt["duration"])
                        if val > 0:
                            dur = val
                    except ValueError:
                        pass
                has_audio = any(s.get("codec_type") == "audio" for s in streams)
                is_hdr_hlg = False
                for s in streams:
                    if s.get("codec_type") == "video":
                        if dur == fallback_sec and s.get("duration"):
                            try:
                                vdur = float(s["duration"])
                                if vdur > 0:
                                    dur = vdur
                            except ValueError:
                                pass
                        ct = str(s.get("color_transfer") or "").lower()
                        cp = str(s.get("color_primaries") or "").lower()
                        cs = str(s.get("color_space") or "").lower()
                        if ct in ("arib-std-b67", "smpte2084") or cp == "bt2020" or "bt2020" in cs:
                            is_hdr_hlg = True
                return {
                    "duration": dur,
                    "has_audio": has_audio,
                    "is_hdr_hlg": is_hdr_hlg,
                    "probed": bool(streams),
                }
            except json.JSONDecodeError:
                pass
    return {
        "duration": fallback_sec,
        "has_audio": False,
        "is_hdr_hlg": False,
        "probed": False,
    }


def probe_duration_sec(clip_path: Path, fallback_sec: float = 20.0) -> float:
    return float(probe_clip_info(clip_path, fallback_sec=fallback_sec)["duration"])


def build_atempo_chain(speed: float) -> str:
    if math.isclose(speed, 1.0, abs_tol=1e-3):
        return "anull"
    clamped = max(0.5, min(2.0, speed))
    return f"atempo={clamped:.3f}"


def _build_hdr_to_sdr_filter(ffmpeg_bin: str) -> str:
    if ffmpeg_has_filter(ffmpeg_bin, "zscale") and ffmpeg_has_filter(ffmpeg_bin, "tonemap"):
        return (
            "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
            "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
        )
    if ffmpeg_has_filter(ffmpeg_bin, "colorspace"):
        return "eq=gamma=0.92:saturation=0.95:contrast=1.03,colorspace=all=bt709:iall=bt2020:fast=1,"
    return "eq=gamma=0.92:saturation=0.95:contrast=1.03,"


SFX_ALIASES: dict[str, tuple[str, ...]] = {
    "whip-gesture1": ("whip_flash", "whip_flash.wav"),
    "whip-gesture1.mp3": ("whip_flash", "whip_flash.wav"),
    "whip_flash": ("whip_flash.wav", "whip-gesture1.mp3"),
    "pa1": ("pa_pop", "pa_pop.wav"),
    "pikon": ("pikon_point", "pikon_point.wav"),
    "don": ("don_impact", "don_impact.wav"),
    "shakin": ("shakin_reveal", "shakin_reveal.wav"),
    "chime": ("cta_chime", "cta_chime.wav"),
}


def _resolve_sfx_path(sfx_name: str, sfx_dir: Path | None) -> Path | None:
    raw = str(sfx_name or "").strip()
    if not raw:
        return None
    direct = Path(raw)
    if direct.is_file():
        return direct
    search_dirs: list[Path] = []
    if sfx_dir is not None:
        search_dirs.append(sfx_dir)
    repo_root = Path(__file__).resolve().parent.parent.parent
    search_dirs.extend(
        [
            Path.cwd() / "workspace" / "sfx",
            repo_root / "workspace" / "sfx",
            repo_root / "content" / "starter-kit" / "sfx",
            repo_root / "dist" / "starter-kit" / "sfx",
            Path(__file__).resolve().parent.parent / "starter-kit" / "sfx",
        ]
    )
    cand_bases: list[str] = [raw]
    for alias in SFX_ALIASES.get(raw.lower(), ()):
        if alias not in cand_bases:
            cand_bases.append(alias)
    for base in cand_bases:
        for d in search_dirs:
            if not d.is_dir():
                continue
            for cand_name in (base, f"{base}.wav", f"{base}.mp3", f"{base}.m4a"):
                p = d / cand_name
                if p.is_file():
                    return p
    return None


def _fit_clip_trims_to_duration(
    plan: dict[str, Any],
    clip_infos: list[dict[str, Any]],
    target_total_dur: float,
    beat_timings: list[tuple[float, float]] | None = None,
) -> list[tuple[float, float]] | None:
    """
    Adjust `plan["clip_trims"]` so the assembled video duration matches `target_total_dur`
    (speech_end + 0.35s tail margin) on an exact 30fps frame grid with zero cumulative drift.
    When `len(clip_trims) >= len(beat_timings)`, every beat transition locks 1:1 on the exact
    30fps frame boundary (splitting the final beat + 0.35s tail equally across trailing shots).
    Returns per-beat frame-locked `(out_start, out_end)` bounds when aligned, else `None`.
    """
    trims = plan.get("clip_trims")
    if not isinstance(trims, list) or not trims:
        return None

    speed = float(plan.get("speed") or 1.0)
    fps = 30.0
    total_frames = max(len(trims) * 6, int(math.ceil(target_total_dur * fps)))
    aligned_total_out = total_frames / fps
    target_raw_total = aligned_total_out * speed

    n_trims = len(trims)
    desired_durs: list[float] = []
    locked_beat_bounds: list[tuple[float, float]] | None = None

    if beat_timings and n_trims >= len(beat_timings):
        n_beats = len(beat_timings)
        trailing_shots = n_trims - n_beats + 1
        beat_frame_bounds: list[tuple[int, int]] = []
        prev_f = 0
        for i in range(n_beats):
            if i < n_beats - 1:
                next_t = beat_timings[i + 1][0]
                max_allowed = total_frames - ((n_beats - 1 - i) + trailing_shots) * 6
                f_end = max(prev_f + 6, min(max_allowed, int(round(next_t * fps))))
            else:
                f_end = total_frames
            beat_frame_bounds.append((prev_f, f_end))
            prev_f = f_end

        locked_beat_bounds = [(fs / fps, fe / fps) for fs, fe in beat_frame_bounds]

        for i, (fs, fe) in enumerate(beat_frame_bounds):
            beat_frames = fe - fs
            if i == n_beats - 1 and trailing_shots > 1:
                base_part = beat_frames // trailing_shots
                rem = beat_frames - base_part * trailing_shots
                for k in range(trailing_shots):
                    part_frames = base_part + (1 if k >= trailing_shots - rem else 0)
                    desired_durs.append((part_frames / fps) * speed)
            else:
                desired_durs.append((beat_frames / fps) * speed)
    else:
        cur_durs = []
        for idx, ct in enumerate(trims):
            s = max(0.0, float(ct.get("start") or 0.0))
            if ct.get("end") is not None:
                d = max(0.25, float(ct["end"]) - s)
            elif ct.get("duration") is not None:
                d = max(0.25, float(ct["duration"]))
            else:
                d = 1.15
            cur_durs.append(d)
        cur_sum = sum(cur_durs) or 1.0
        scale = target_raw_total / cur_sum
        desired_durs = [max(0.45, d * scale) for d in cur_durs]

    # Clamp each shot to its source clip length (shift start earlier if near end so duration stays exact)
    actual_durs: list[float] = []
    for idx, (ct, want_d) in enumerate(zip(trims, desired_durs)):
        clip_idx = int(ct.get("clip") if ct.get("clip") is not None else idx)
        clip_idx = max(0, min(len(clip_infos) - 1, clip_idx)) if clip_infos else 0
        raw_dur = float(clip_infos[clip_idx].get("duration") or 20.0) if clip_infos else 20.0
        probed = bool(clip_infos[clip_idx].get("probed")) if clip_infos else False

        c_start = max(0.0, float(ct.get("start") or 0.0))
        c_end = c_start + want_d
        if probed and raw_dur > 0:
            if c_end > raw_dur - 0.03:
                overflow = c_end - (raw_dur - 0.03)
                c_start = max(0.0, c_start - overflow)
                c_end = min(raw_dur - 0.03, c_start + want_d)
        ct["start"] = round(c_start, 4)
        ct["end"] = round(c_end, 4)
        ct.pop("duration", None)
        actual_durs.append(max(0.2, ct["end"] - ct["start"]))

    # Final micro-adjustment on the last shot so total duration is never shorter than target_raw_total
    diff = target_raw_total - sum(actual_durs)
    if abs(diff) > 0.002 and trims:
        last_ct = trims[-1]
        clip_idx = int(last_ct.get("clip") if last_ct.get("clip") is not None else (len(trims) - 1))
        clip_idx = max(0, min(len(clip_infos) - 1, clip_idx)) if clip_infos else 0
        raw_dur = float(clip_infos[clip_idx].get("duration") or 20.0) if clip_infos else 20.0
        probed = bool(clip_infos[clip_idx].get("probed")) if clip_infos else False
        new_end = float(last_ct["end"]) + diff
        if probed and new_end > raw_dur - 0.03:
            shift = new_end - (raw_dur - 0.03)
            last_ct["start"] = round(max(0.0, float(last_ct["start"]) - shift), 4)
            new_end = raw_dur - 0.03
        if new_end > float(last_ct["start"]) + 0.35:
            last_ct["end"] = round(new_end, 4)

    return locked_beat_bounds


def build_jetcut_voice_track(
    plan: dict[str, Any],
    work_dir: Path,
    clip_infos: list[dict[str, Any]] | None = None,
    voice: str = "ja-JP-NanamiNeural",
    voice_speed: float = 1.24,
    voice_rate: str = "+0%",
    inter_gap_sec: float = DEFAULT_INTER_GAP_SEC,
    tail_pad_sec: float | None = None,
    ffmpeg_bin: str | None = None,
    edge_tts_bin: str | None = None,
    meta_out: dict[str, Any] | None = None,
) -> tuple[Path, dict[str, Any]]:
    """
    Synthesize natural-cadence Neural TTS per subtitle beat using `edge-tts`:
      - Natural prosody (`--voice-rate "+0%"`) with clean crisp tempo (`--voice-speed 1.24`)
      - Supports per-beat `voice`, `voice_rate`, and `mic_profile` (`"camera"` / `"subject"`) for T3 banter
      - Trims dead air cleanly between beats while preserving soft final-beat endings (`-52dB`)
      - Stitches all beats with `inter_gap_sec` (default 0.065s natural breathing gap) + `tail_pad_sec`
        (default `plan.tail_pad_sec` or 0.90s unobstructed visual tail hold)
      - Locks every subtitle's `[start, end]`, `cta_arrow_from_sec`, and `clip_trims` 1:1 on the
        30fps frame grid, ending the last subtitle at `speech_end + min(0.18, effective_tail_pad)`
        while extending the final `clip_trims[-1]` video cut through `total_voice_dur`
    Returns `(voice_wav_path, updated_plan)`.
    """
    resolved_ffmpeg = ffmpeg_bin or find_ffmpeg_binary()
    resolved_tts = edge_tts_bin or find_edge_tts_binary()
    if not resolved_ffmpeg:
        raise RuntimeError("[muse_vm_finisher] --auto-tts には ffmpeg が必要です。")
    if not resolved_tts:
        raise RuntimeError(
            "[muse_vm_finisher] edge-tts が見つかりません (.venv/bin/edge-tts または PATH を確認してください)。"
        )

    updated_plan = json.loads(json.dumps(plan, ensure_ascii=False))
    subtitles = updated_plan.get("subtitles") or []
    if not subtitles:
        raise RuntimeError("[muse_vm_finisher] --auto-tts には plan['subtitles'] が1件以上必要です。")

    tts_dir = work_dir / "auto_tts"
    tts_dir.mkdir(parents=True, exist_ok=True)
    if updated_plan.get("speed") is None:
        updated_plan["speed"] = 1.0
    speed = float(updated_plan.get("speed") or 1.0)
    clamped_vspeed = max(0.5, min(2.0, float(voice_speed)))
    resolved_tail_pad = (
        float(tail_pad_sec)
        if tail_pad_sec is not None
        else (
            float(updated_plan["tail_pad_sec"])
            if updated_plan.get("tail_pad_sec") is not None
            else DEFAULT_TAIL_PAD_SEC
        )
    )
    effective_tail_pad = max(0.35, resolved_tail_pad)

    spoken_entries: list[tuple[int, dict[str, Any], str]] = []
    for idx, sub in enumerate(subtitles):
        spoken = resolve_edge_tts_text(sub, updated_plan)
        if spoken:
            spoken_entries.append((idx, sub, spoken))

    if not spoken_entries:
        raise RuntimeError("[muse_vm_finisher] 発話テキストが空のため音声を生成できませんでした。")

    beat_wavs: list[Path] = []
    beat_durs: list[float] = []
    voices_used: list[str] = []
    max_beat_eff_speed = 0.0
    raw_trims_for_prot = updated_plan.get("clip_trims")
    use_1to1_prot = (
        bool(updated_plan.get("jet_cut", True))
        and isinstance(raw_trims_for_prot, list)
        and len(raw_trims_for_prot) == len(subtitles)
    )

    for pos, (idx, sub, spoken) in enumerate(spoken_entries):
        is_last_beat = pos == len(spoken_entries) - 1
        raw_mp3 = tts_dir / f"beat_{idx:02d}_raw.mp3"
        clean_wav = tts_dir / f"beat_{idx:02d}_clean.wav"
        beat_voice = str(sub.get("voice") or voice).strip() or voice
        beat_rate = str(sub.get("voice_rate") or voice_rate).strip() or voice_rate
        beat_rate_pct = _parse_voice_rate_pct(beat_rate)
        beat_eff_speed = (1.0 + beat_rate_pct / 100.0) * clamped_vspeed
        if beat_eff_speed > max_beat_eff_speed:
            max_beat_eff_speed = beat_eff_speed
        mic_profile = str(sub.get("mic_profile") or "").strip().lower()
        if beat_voice not in voices_used:
            voices_used.append(beat_voice)

        tts_cmd = [
            resolved_tts,
            "--voice",
            beat_voice,
            f"--rate={beat_rate}",
            "--text",
            spoken,
            "--write-media",
            str(raw_mp3),
        ]
        res_tts = subprocess.run(tts_cmd, capture_output=True, text=True, check=False)
        if res_tts.returncode != 0 or not raw_mp3.exists():
            raise RuntimeError(f"[muse_vm_finisher] edge-tts 失敗 (beat {idx}): {res_tts.stderr.strip()}")

        # Keep soft trailing consonants (e.g., 「ン」) 100% intact on the final beat
        tail_silence = "0.040" if is_last_beat else "0.015"
        tail_thresh = "-52dB" if is_last_beat else "-46dB"
        mic_filter = ""
        if mic_profile == "camera":
            mic_filter = "volume=0dB,"
        elif mic_profile == "subject":
            mic_filter = "volume=-1.8dB,lowpass=f=10500,"
        af_chain = (
            "silenceremove=start_periods=1:start_silence=0.012:start_threshold=-42dB:"
            "stop_periods=-1:stop_duration=0.10:stop_threshold=-44dB,"
            "areverse,"
            f"silenceremove=start_periods=1:start_silence={tail_silence}:start_threshold={tail_thresh},"
            "areverse,"
            f"atempo={clamped_vspeed:.3f},"
            f"{mic_filter}"
            "aresample=48000,aformat=sample_fmts=s16:sample_rates=48000:channel_layouts=stereo"
        )
        res_trim = subprocess.run(
            [
                resolved_ffmpeg,
                "-y",
                "-i",
                str(raw_mp3),
                "-af",
                af_chain,
                "-c:a",
                "pcm_s16le",
                str(clean_wav),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if res_trim.returncode != 0 or not clean_wav.exists():
            raise RuntimeError(f"[muse_vm_finisher] TTS無音カット失敗 (beat {idx}): {res_trim.stderr.strip()}")

        dur = probe_duration_sec(clean_wav, fallback_sec=1.0)
        if use_1to1_prot and 0 <= idx < len(raw_trims_for_prot) and isinstance(raw_trims_for_prot[idx], dict):
            ct_prot = raw_trims_for_prot[idx]
            prot_obj = ct_prot.get("protected_source") if isinstance(ct_prot.get("protected_source"), dict) else None
            min_dur_req = max(
                float(ct_prot.get("min_duration_sec") or 0.0),
                float((prot_obj or {}).get("min_frames") or 0) / 30.0,
            )
            if prot_obj and prot_obj.get("end") is not None:
                c_st_req = max(0.0, float(ct_prot.get("start") or 0.0))
                min_dur_req = max(min_dur_req, max(0.0, float(prot_obj["end"]) - c_st_req))
            if min_dur_req > 0.0:
                extra_hold = effective_tail_pad if is_last_beat else inter_gap_sec
                if (dur + extra_hold) < (min_dur_req + 0.02):
                    pad_target = max(dur, (min_dur_req + 0.034) - (effective_tail_pad if is_last_beat else 0.0))
                    if pad_target > dur + 0.005:
                        padded_wav = tts_dir / f"beat_{idx:02d}_padded.wav"
                        res_pad = subprocess.run(
                            [
                                resolved_ffmpeg,
                                "-y",
                                "-i",
                                str(clean_wav),
                                "-af",
                                f"apad,atrim=duration={pad_target:.4f},asetpts=PTS-STARTPTS,"
                                "aresample=48000,aformat=sample_fmts=s16:sample_rates=48000:channel_layouts=stereo",
                                "-c:a",
                                "pcm_s16le",
                                str(padded_wav),
                            ],
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                        if res_pad.returncode == 0 and padded_wav.exists():
                            clean_wav = padded_wav
                            dur = probe_duration_sec(clean_wav, fallback_sec=pad_target)
        beat_wavs.append(clean_wav)
        beat_durs.append(dur)

    # Stitch all beat WAVs with exact `inter_gap_sec` and `effective_tail_pad` (>= 0.35s)
    stitched_wav = work_dir / "voice_jetcut.wav"
    cmd_stitch: list[str] = [resolved_ffmpeg, "-y"]
    for bw in beat_wavs:
        cmd_stitch.extend(["-i", str(bw)])

    filter_parts: list[str] = []
    concat_labels: list[str] = []
    gap_count = 0
    for i in range(len(beat_wavs)):
        concat_labels.append(f"[{i}:a]")
        if i < len(beat_wavs) - 1 and inter_gap_sec > 0.001:
            g_lbl = f"gap{gap_count}"
            filter_parts.append(
                f"anullsrc=channel_layout=stereo:sample_rate=48000,"
                f"atrim=duration={inter_gap_sec:.4f},asetpts=PTS-STARTPTS[{g_lbl}]"
            )
            concat_labels.append(f"[{g_lbl}]")
            gap_count += 1
    if effective_tail_pad > 0.001:
        filter_parts.append(
            f"anullsrc=channel_layout=stereo:sample_rate=48000,"
            f"atrim=duration={effective_tail_pad:.4f},asetpts=PTS-STARTPTS[tailpad]"
        )
        concat_labels.append("[tailpad]")

    filter_parts.append(f"{''.join(concat_labels)}concat=n={len(concat_labels)}:v=0:a=1[vout]")
    cmd_stitch.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[vout]",
            "-c:a",
            "pcm_s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(stitched_wav),
        ]
    )
    res_stitch = subprocess.run(cmd_stitch, capture_output=True, text=True, check=False)
    if res_stitch.returncode != 0:
        raise RuntimeError(f"[muse_vm_finisher] TTS連結失敗: {res_stitch.stderr.strip()}")

    # Measure exact beat boundaries and ensure total duration >= speech_end + 0.35s tail margin
    cursor = 0.0
    beat_timings: list[tuple[float, float]] = []
    for wav_idx, dur in enumerate(beat_durs):
        b_start = cursor
        b_end = cursor + dur
        beat_timings.append((b_start, b_end))
        is_last = wav_idx == len(beat_durs) - 1
        cursor = b_end + (0.0 if is_last else inter_gap_sec)

    speech_end = cursor
    actual_stitched_dur = probe_duration_sec(stitched_wav, fallback_sec=speech_end + effective_tail_pad)
    raw_target_dur = max(speech_end + effective_tail_pad, actual_stitched_dur)
    total_voice_dur = math.ceil(raw_target_dur * 30.0) / 30.0

    locked_beat_bounds: list[tuple[float, float]] | None = None
    if clip_infos is not None and isinstance(updated_plan.get("clip_trims"), list):
        locked_beat_bounds = _fit_clip_trims_to_duration(
            updated_plan,
            clip_infos,
            total_voice_dur,
            beat_timings=beat_timings,
        )

    # Lock every subtitle timestamp 1:1 with the 30fps frame-aligned shot boundaries (or exact audio beats).
    # For the final subtitle, end at `speech_end + min(0.18, effective_tail_pad)` while keeping the final
    # video cut (`clip_trims[-1]`) extended through `total_voice_dur` for an unobstructed silent tail hold.
    last_sub_end_out = round(speech_end + min(0.18, effective_tail_pad), 3)
    for wav_idx, (_, sub, _) in enumerate(spoken_entries):
        is_last = wav_idx == len(spoken_entries) - 1
        if locked_beat_bounds is not None and wav_idx < len(locked_beat_bounds):
            s_out, e_out = locked_beat_bounds[wav_idx]
        else:
            b_start, b_end = beat_timings[wav_idx]
            s_out = b_start
            e_out = total_voice_dur if is_last else (b_end + inter_gap_sec)
        if is_last:
            e_out = min(e_out, max(s_out + 0.1, last_sub_end_out))
        sub["start"] = round(s_out * speed, 4)
        sub["end"] = round(e_out * speed, 4)
        sub["lock_chunk"] = True

    # Lock `cta_arrow_from_sec` cleanly to the CTA beat start (respects explicit `cta_arrow_from_beat` or valid in-range `cta_arrow_from_sec`)
    bounds_src = locked_beat_bounds if locked_beat_bounds else beat_timings
    if bounds_src:
        explicit_cta_beat = updated_plan.get("cta_arrow_from_beat")
        explicit_cta_sec = plan.get("cta_arrow_from_sec")
        has_valid_explicit_sec = (
            explicit_cta_sec is not None
            and 0.0 <= float(explicit_cta_sec) < (total_voice_dur * speed)
        )
        if explicit_cta_beat is not None:
            cta_b_idx = max(0, min(len(bounds_src) - 1, int(explicit_cta_beat) - 1))
            updated_plan["cta_arrow_from_sec"] = round(bounds_src[cta_b_idx][0] * speed, 4)
        elif has_valid_explicit_sec:
            updated_plan["cta_arrow_from_sec"] = round(float(explicit_cta_sec), 4)
        else:
            updated_plan["cta_arrow_from_sec"] = resolve_cta_arrow_start_sec(spoken_entries, bounds_src, speed)

    # Lock optional top `hook_tag["end"]` cleanly to `subtitles[end_beat - 1]["end"]` when `end_beat` is specified
    hook_tag = updated_plan.get("hook_tag")
    if isinstance(hook_tag, dict) and hook_tag.get("end_beat") is not None and subtitles:
        eb_idx = max(0, min(len(subtitles) - 1, int(hook_tag["end_beat"]) - 1))
        hook_tag["end"] = subtitles[eb_idx]["end"]

    if isinstance(meta_out, dict):
        meta_out["clean_speech_total_sec"] = round(sum(beat_durs), 4)
        meta_out["beat_clean_durations_sec"] = [round(d, 4) for d in beat_durs]
        meta_out["speech_end_sec"] = round(speech_end, 4)
        meta_out["total_voice_dur_sec"] = round(total_voice_dur, 4)
        meta_out["voices_used"] = voices_used
        meta_out["tail_pad_sec"] = round(effective_tail_pad, 4)
        meta_out["max_beat_effective_voice_speed"] = round(max_beat_eff_speed, 4)

    return stitched_wav, updated_plan


def resolve_cta_arrow_start_sec(
    spoken_entries: list[tuple[int, dict[str, Any], str]],
    bounds_src: list[tuple[float, float]],
    speed: float = 1.0,
    explicit_cta_beat: int | None = None,
) -> float:
    """Resolve `cta_arrow_from_sec` to the start of the CTA beat block (supports explicit 1-indexed `cta_arrow_from_beat`)."""
    if explicit_cta_beat is not None and bounds_src:
        cta_idx = max(0, min(len(bounds_src) - 1, int(explicit_cta_beat) - 1))
        return round(bounds_src[cta_idx][0] * speed, 4)
    cta_idx = len(bounds_src) - 1
    search_start = max(0, len(spoken_entries) - 3)
    found_left_lower = False
    for wav_idx in range(search_start, len(spoken_entries)):
        _, sub_entry, _ = spoken_entries[wav_idx]
        if "左下" in str(sub_entry.get("text") or ""):
            cta_idx = wav_idx
            found_left_lower = True
            break
    if (
        not found_left_lower
        and spoken_entries
        and str(spoken_entries[-1][1].get("position") or "").strip().lower() == "upper"
    ):
        first_upper = len(spoken_entries) - 1
        while (
            first_upper > search_start
            and str(spoken_entries[first_upper - 1][1].get("position") or "").strip().lower() == "upper"
        ):
            first_upper -= 1
        cta_idx = first_upper
    cta_idx = min(cta_idx, len(bounds_src) - 1)
    return round(bounds_src[cta_idx][0] * speed, 4)


def _compute_stagger_mid_out(s_out: float, e_out: float) -> float:
    dur = max(0.1, e_out - s_out)
    offset = max(0.32, min(0.65, dur * STAGGER_RATIO))
    if offset >= dur - 0.08:
        offset = dur * 0.44
    return s_out + offset


def _build_sfx_voice_pocket_eq(ffmpeg_bin: str) -> str:
    """Carve a gentle voice pocket at 2.8kHz and tame harsh highs above 5.8kHz on SFX."""
    has_eq = ffmpeg_has_filter(ffmpeg_bin, "equalizer")
    has_hs = ffmpeg_has_filter(ffmpeg_bin, "highshelf")
    has_tr = ffmpeg_has_filter(ffmpeg_bin, "treble")
    parts: list[str] = []
    if has_eq:
        parts.append("equalizer=f=2800:t=q:w=1.2:g=-2.0")
    if has_hs:
        parts.append("highshelf=f=5800:g=-2.2")
    elif has_tr:
        parts.append("treble=f=5800:g=-2.2")
    return ",".join(parts) if parts else "anull"


def _build_scale_crop_filter(
    zoom: float,
    pan_x: float,
    pan_y: float,
    camera_motion: str = "",
    dur_sec: float = 1.3,
    out_w: int = CANVAS_W,
    out_h: int = CANVAS_H,
    aspect_pan_x: float | None = None,
) -> str:
    z = max(1.0, min(2.50, float(zoom or 1.0)))
    px = max(-1.0, min(1.0, float(pan_x or 0.0)))
    py = max(-1.0, min(1.0, float(pan_y or 0.0)))
    motion = str(camera_motion or "").strip().lower()

    if aspect_pan_x is not None:
        apx = max(-1.0, min(1.0, float(aspect_pan_x)))
        fx = (1.0 + apx) / 2.0
        fy = (1.0 + py) / 2.0
        if motion in ("punch_in", "push_in"):
            if motion == "punch_in":
                z0 = max(1.0, z - 0.11)
                z1 = max(1.14, z)
                dz = max(0.01, z1 - z0)
                z_expr = f"{z0:.4f}+{dz:.4f}*(1-pow(max(0,1-min(1,t/0.20)),2))"
            else:
                z0 = max(1.0, z - 0.08)
                z1 = max(1.10, z)
                dz = max(0.01, z1 - z0)
                d_eff = max(0.40, float(dur_sec or 1.3))
                z_expr = f"{z0:.4f}+{dz:.4f}*min(1,t/{d_eff:.4f})"
            return (
                f"scale=w='max({out_w},trunc({out_w}*({z_expr})/2)*2)':"
                f"h='max({out_h},trunc({out_h}*({z_expr})/2)*2)':"
                f"force_original_aspect_ratio=increase:eval=frame,"
                f"crop={out_w}:{out_h}:"
                f"x='max(0,min(iw-{out_w},trunc((iw-{out_w})*{fx:.4f})))':"
                f"y='max(0,min(ih-{out_h},trunc((ih-{out_h})*{fy:.4f})))'"
            )
        zw = out_w if z <= 1.001 else int(round(out_w * z))
        zh = out_h if z <= 1.001 else int(round(out_h * z))
        if zw % 2 == 1:
            zw += 1
        if zh % 2 == 1:
            zh += 1
        return (
            f"scale=w={zw}:h={zh}:force_original_aspect_ratio=increase,"
            f"crop={out_w}:{out_h}:"
            f"x='max(0,min(iw-{out_w},trunc((iw-{out_w})*{fx:.4f})))':"
            f"y='max(0,min(ih-{out_h},trunc((ih-{out_h})*{fy:.4f})))'"
        )

    if motion in ("punch_in", "push_in"):
        if motion == "punch_in":
            z0 = max(1.0, z - 0.11)
            z1 = max(1.14, z)
            dz = max(0.01, z1 - z0)
            z_expr = f"{z0:.4f}+{dz:.4f}*(1-pow(max(0,1-min(1,t/0.20)),2))"
        else:
            z0 = max(1.0, z - 0.08)
            z1 = max(1.10, z)
            dz = max(0.01, z1 - z0)
            d_eff = max(0.40, float(dur_sec or 1.3))
            z_expr = f"{z0:.4f}+{dz:.4f}*min(1,t/{d_eff:.4f})"
        fx = (1.0 + px) / 2.0
        fy = (1.0 + py) / 2.0
        min_pre_w = 1280 if out_w == CANVAS_W else out_w
        min_pre_h = 2276 if out_h == CANVAS_H else out_h
        pre_w = max(min_pre_w, int(math.ceil(out_w * max(1.18, z) / 2.0) * 2))
        pre_h = max(min_pre_h, int(math.ceil(out_h * max(1.18, z) / 2.0) * 2))
        return (
            f"scale={pre_w}:{pre_h}:force_original_aspect_ratio=increase,crop={pre_w}:{pre_h},"
            f"scale=w='max({out_w},trunc({out_w}*({z_expr})/2)*2)':"
            f"h='max({out_h},trunc({out_h}*({z_expr})/2)*2)':eval=frame,"
            f"crop={out_w}:{out_h}:"
            f"x='max(0,min(iw-{out_w},trunc((iw-{out_w})*{fx:.4f})))':"
            f"y='max(0,min(ih-{out_h},trunc((ih-{out_h})*{fy:.4f})))'"
        )

    if z <= 1.001:
        return (
            f"scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
            f"crop={out_w}:{out_h}"
        )
    zw = int(round(out_w * z))
    zh = int(round(out_h * z))
    if zw % 2 == 1:
        zw += 1
    if zh % 2 == 1:
        zh += 1
    max_dx = (zw - out_w) / 2.0
    max_dy = (zh - out_h) / 2.0
    cx = int(round(max_dx + px * max_dx))
    cy = int(round(max_dy + py * max_dy))
    cx = max(0, min(zw - out_w, cx))
    cy = max(0, min(zh - out_h, cy))
    return (
        f"scale={zw}:{zh}:force_original_aspect_ratio=increase,"
        f"crop={zw}:{zh},crop={out_w}:{out_h}:{cx}:{cy}"
    )


def ensure_subtitle_timings(
    subtitles: list[dict[str, Any]],
    shots_or_clip_trims: list[dict[str, Any]] | None = None,
    fallback_total_sec: float = 0.0,
) -> list[dict[str, Any]]:
    """Synthesize start/end timestamps for untimed subtitles from shot durations so they are never silently dropped."""
    out = [dict(s) for s in (subtitles or []) if isinstance(s, dict)]
    if not out:
        return out
    needs_timing = any(float(s.get("end") or 0.0) <= float(s.get("start") or 0.0) for s in out)
    if not needs_timing:
        return out

    shot_durs: list[float] = []
    for sh in (shots_or_clip_trims or []):
        if not isinstance(sh, dict):
            continue
        if sh.get("eff") is not None:
            d = float(sh["eff"])
        elif sh.get("end") is not None:
            d = float(sh["end"]) - float(sh.get("start") or 0.0)
        elif sh.get("duration") is not None:
            d = float(sh["duration"])
        else:
            d = 0.0
        if d > 0.0:
            shot_durs.append(d)

    if len(out) == len(shot_durs) and len(shot_durs) > 0:
        cur = 0.0
        for sub, d in zip(out, shot_durs):
            sub["start"] = round(cur, 4)
            sub["end"] = round(cur + d, 4)
            cur += d
        return out

    total_span = sum(shot_durs) if sum(shot_durs) > 0.0 else (fallback_total_sec if fallback_total_sec > 0.0 else len(out) * 1.4)
    weights = [max(1, len(strip_telop_tags(str(s.get("text") or "")).replace("\n", "").strip())) for s in out]
    total_w = float(sum(weights) or len(out))
    cur = 0.0
    for idx, (sub, w) in enumerate(zip(out, weights)):
        nxt = total_span if idx == len(out) - 1 else (cur + total_span * (w / total_w))
        sub["start"] = round(cur, 4)
        sub["end"] = round(nxt, 4)
        cur = nxt
    return out


def generate_overlays_and_ffmpeg_cmd(
    clips: list[Path],
    plan: dict[str, Any],
    work_dir: Path,
    out_video: Path,
    clip_durations: list[float] | None = None,
    clip_infos: list[dict[str, Any]] | None = None,
    font_path: str = "",
    voice_track: Path | None = None,
    enable_room_tone: bool = True,
    ffmpeg_bin: str | None = None,
    sfx_dir: Path | None = None,
    bgm_track: Path | None = None,
    bgm_volume: float = -1.0,
    keep_clip_audio: bool = False,
    meta_out: dict[str, Any] | None = None,
) -> tuple[list[str], list[Path]]:
    """
    Generate all cropped subtitle PNG overlays + sticker arrow PNG in `work_dir` and build the exact
    `ffmpeg` command:
      - Multi-cut `clip_trims` with `"clip"` index, `"zoom"`, `"pan_x"`, `"pan_y"`, and `"sfx"`.
      - Auto jet-cut subtitle splitting (`normalize_jet_subtitles`) and optional jump-zoom breakup
        for long static clips when `jet_cut` is enabled.
      - Fast cropped subtitle overlays with 0.085s ease-out pop entrance (`anim="pop"` default)
        and 2-line staggered pop (`anim="stagger"`).
      - Chunky TikTok red-white-bordered sticker arrow with `sin(8.8*t)` dynamic bounce.
      - Auto-handles audio-less clips (`anullsrc`), HDR HLG (`bt709`), external voice track,
        per-cut SFX mixing (`volume=0.18`), room tone bed, and `-14 LUFS` `loudnorm`.
    """
    resolved_ffmpeg = ffmpeg_bin or find_ffmpeg_binary() or "ffmpeg"
    is_v16 = int(plan.get("layout_version") or 0) >= 16
    if plan.get("speed") is not None:
        speed = float(plan["speed"])
    elif voice_track is not None or is_v16:
        speed = 1.0
    else:
        speed = 1.15
    trim_tail = max(0.0, float(plan.get("trim_tail_sec") if plan.get("trim_tail_sec") is not None else 0.45))
    burn_subs = bool(plan.get("burn_subtitles", True))
    raw_clip_trims = plan.get("clip_trims") if isinstance(plan.get("clip_trims"), list) else None
    explicit_jet_cut = plan.get("jet_cut") is True
    jet_cut_enabled = bool(plan.get("jet_cut", True))

    effective_font_path = str(font_path or "").strip()
    if not effective_font_path and is_v16:
        effective_font_path = resolve_bundled_font(str(plan.get("font_preset") or "rounded_black"))
    resolved_sub_font = detect_japanese_font(effective_font_path)

    legal_font_path = ""
    if is_v16:
        legal_font_path = resolve_bundled_font(str(plan.get("legal_note_font_preset") or "rounded_bold"))

    if clip_infos is not None:
        infos = [dict(ci) for ci in clip_infos]
    else:
        infos = [probe_clip_info(c) for c in clips]
        if clip_durations is not None:
            for idx, d in enumerate(clip_durations):
                if idx < len(infos):
                    infos[idx]["duration"] = float(d)

    raw_subtitles_initial = list(plan.get("subtitles") or [])
    if jet_cut_enabled and raw_subtitles_initial:
        pre_shot_subtitles = normalize_jet_subtitles(
            raw_subtitles_initial,
            max_chunk_sec=1.85,
            min_chars_to_split=0 if explicit_jet_cut else 20,
        )
    else:
        pre_shot_subtitles = raw_subtitles_initial

    # Build shot list: each entry references a source clip index + trim + zoom/pan + optional sfx
    # Preserve 100% backward compatibility when `clip_trims` is omitted or has implicit index `i`.
    shots: list[dict[str, Any]] = []
    segments: list[tuple[float, float, float]] = []  # (raw_start, raw_end, trimmed_offset) for non-trim mode
    raw_cursor = 0.0
    trimmed_cursor = 0.0

    if raw_clip_trims is not None:
        for idx, ct in enumerate(raw_clip_trims):
            if not isinstance(ct, dict):
                continue
            clip_idx = int(ct.get("clip") if ct.get("clip") is not None else idx)
            if clip_idx < 0 or clip_idx >= len(infos):
                clip_idx = max(0, min(len(infos) - 1, clip_idx))
            info = infos[clip_idx]
            raw_dur = float(info.get("duration") or 20.0)
            c_start = max(0.0, float(ct.get("start") or 0.0))
            if ct.get("end") is not None:
                c_end = float(ct["end"])
            elif ct.get("duration") is not None:
                c_end = c_start + float(ct["duration"])
            else:
                c_end = max(c_start + 0.4, raw_dur - trim_tail)
            if info.get("probed") and raw_dur > 0:
                c_end = min(raw_dur, max(c_start + 0.2, c_end))
            eff = max(0.2, c_end - c_start)
            has_explicit_zoom = ct.get("zoom") is not None
            raw_layout = str(ct.get("layout") or "").strip().lower()
            shot_layout = raw_layout if raw_layout in ("split_v", "split_h") else ""
            sec_clip_idx: int | None = None
            sec_start = max(0.0, float(ct.get("secondary_start") or 0.0))
            if shot_layout and ct.get("secondary_clip") is not None:
                sec_clip_idx = max(0, min(len(infos) - 1, int(ct["secondary_clip"])))
            elif shot_layout:
                sec_clip_idx = (clip_idx + 1) % len(infos)

            # Auto jump-zoom split for long single takes when `jet_cut: true` is explicitly requested
            raw_apx = ct.get("aspect_pan_x")
            shot_apx = float(raw_apx) if (raw_apx is not None and str(raw_apx).strip() != "") else None
            if explicit_jet_cut and not has_explicit_zoom and not shot_layout and eff > 1.75:
                n_parts = max(2, int(round(eff / 1.25)))
                step = eff / n_parts
                for p_i in range(n_parts):
                    ps = c_start + p_i * step
                    pe = c_end if p_i == n_parts - 1 else (c_start + (p_i + 1) * step)
                    peff = max(0.2, pe - ps)
                    shots.append(
                        {
                            "clip_idx": clip_idx,
                            "start": ps,
                            "end": pe,
                            "eff": peff,
                            "out_start": trimmed_cursor / speed,
                            "zoom": 1.14 if (p_i % 2 == 1) else 1.0,
                            "pan_x": float(ct.get("pan_x") or 0.0),
                            "pan_y": float(ct.get("pan_y") or 0.0),
                            "aspect_pan_x": shot_apx,
                            "camera_motion": str(ct.get("camera_motion") or "").strip().lower() if p_i == 0 else "",
                            "transition": str(ct.get("transition") or "").strip().lower() if p_i == 0 else "",
                            "layout": "",
                            "secondary_clip_idx": None,
                            "secondary_start": 0.0,
                            "sfx": ct.get("sfx") if p_i == 0 else None,
                            "sfx_gain": ct.get("sfx_gain") if p_i == 0 else None,
                            "sfx_offset_sec": float(ct.get("sfx_offset_sec") or 0.0) if p_i == 0 else 0.0,
                            "protected_source": ct.get("protected_source") if p_i == 0 else None,
                        }
                    )
                    trimmed_cursor += peff
            else:
                shots.append(
                    {
                        "clip_idx": clip_idx,
                        "start": c_start,
                        "end": c_end,
                        "eff": eff,
                        "out_start": trimmed_cursor / speed,
                        "zoom": float(ct.get("zoom") or 1.0),
                        "pan_x": float(ct.get("pan_x") or 0.0),
                        "pan_y": float(ct.get("pan_y") or 0.0),
                        "aspect_pan_x": shot_apx,
                        "camera_motion": str(ct.get("camera_motion") or "").strip().lower(),
                        "transition": str(ct.get("transition") or "").strip().lower(),
                        "layout": shot_layout,
                        "secondary_clip_idx": sec_clip_idx,
                        "secondary_start": sec_start,
                        "sfx": ct.get("sfx"),
                        "sfx_gain": ct.get("sfx_gain"),
                        "sfx_offset_sec": float(ct.get("sfx_offset_sec") or 0.0),
                        "protected_source": ct.get("protected_source"),
                    }
                )
                trimmed_cursor += eff
    else:
        for i, info in enumerate(infos):
            raw_dur = float(info.get("duration") or 20.0)
            c_start = 0.0
            c_end = max(0.4, raw_dur - trim_tail)
            eff = c_end
            segments.append((raw_cursor, raw_cursor + raw_dur, trimmed_cursor))

            # If `jet_cut: true` explicitly on long raw clip, punch-in jump-zoom at subtitle boundaries
            if explicit_jet_cut and eff > 1.75:
                sub_cuts = sorted(
                    {
                        float(sub.get("start") or 0.0) - raw_cursor
                        for sub in pre_shot_subtitles
                        if raw_cursor + 0.5 < float(sub.get("start") or 0.0) < raw_cursor + eff - 0.5
                    }
                )
                bounds = [0.0] + sub_cuts + [eff]
                # Further subdivide any span still > 1.75s
                refined: list[tuple[float, float]] = []
                for a, b in zip(bounds[:-1], bounds[1:]):
                    span = b - a
                    if span > 1.75:
                        k = max(2, int(round(span / 1.25)))
                        for j in range(k):
                            refined.append((a + j * (span / k), b if j == k - 1 else a + (j + 1) * (span / k)))
                    elif span >= 0.2:
                        refined.append((a, b))
                for p_i, (ps, pe) in enumerate(refined):
                    peff = max(0.2, pe - ps)
                    shots.append(
                        {
                            "clip_idx": i,
                            "start": ps,
                            "end": pe,
                            "eff": peff,
                            "out_start": (trimmed_cursor + ps) / speed,
                            "zoom": 1.14 if (p_i % 2 == 1) else 1.0,
                            "pan_x": 0.0,
                            "pan_y": 0.0,
                            "sfx": None,
                        }
                    )
            else:
                shots.append(
                    {
                        "clip_idx": i,
                        "start": c_start,
                        "end": c_end,
                        "eff": eff,
                        "out_start": trimmed_cursor / speed,
                        "zoom": 1.0,
                        "pan_x": 0.0,
                        "pan_y": 0.0,
                        "sfx": None,
                    }
                )
            raw_cursor += raw_dur
            trimmed_cursor += eff

    use_assembled_timeline = raw_clip_trims is not None

    # Ensure untimed subtitles receive synthesized timings from shots, resolve pre-split CTA beat, then normalize jet chunks
    raw_subtitles = ensure_subtitle_timings(
        raw_subtitles_initial,
        shots_or_clip_trims=shots,
        fallback_total_sec=trimmed_cursor,
    )
    if plan.get("cta_arrow_from_sec") is not None:
        arrow_raw_sec = float(plan["cta_arrow_from_sec"])
    elif plan.get("cta_arrow_from_beat") is not None and raw_subtitles:
        cta_b_idx = max(0, min(len(raw_subtitles) - 1, int(plan["cta_arrow_from_beat"]) - 1))
        arrow_raw_sec = float(raw_subtitles[cta_b_idx].get("start") or 0.0)
    else:
        arrow_raw_sec = 15.0

    if jet_cut_enabled and raw_subtitles:
        effective_subtitles = normalize_jet_subtitles(
            raw_subtitles,
            max_chunk_sec=1.85,
            min_chars_to_split=0 if explicit_jet_cut else 20,
        )
    else:
        effective_subtitles = raw_subtitles

    def raw_to_out_sec(raw_t: float) -> float:
        if use_assembled_timeline:
            return max(0.0, min(trimmed_cursor, raw_t)) / speed
        for (r_start, r_end, t_off), info in zip(segments, infos):
            raw_dur = float(info.get("duration") or 20.0)
            eff = max(0.4, raw_dur - trim_tail)
            if raw_t <= r_end + 1e-3:
                local = max(0.0, min(eff, raw_t - r_start))
                return (t_off + local) / speed
        return trimmed_cursor / speed

    overlay_files: list[Path] = []
    # Each overlay entry: dict with png, start_out, end_out, is_arrow, is_subtitle, bx, by, pop, anim
    overlay_items: list[dict[str, Any]] = []
    stagger_sfx_events: list[tuple[str, float, float | None]] = []

    hook_tag_rendered = False
    # Optional visual-only top eyebrow hook tag (`plan["hook_tag"]`, never sent to TTS)
    hook_tag = plan.get("hook_tag")
    if (
        isinstance(hook_tag, dict)
        and hook_tag.get("enabled") is not False
        and str(hook_tag.get("text") or "").strip()
    ):
        ht_text = str(hook_tag["text"]).strip()
        ht_start_raw = float(hook_tag.get("start") or 0.0)
        if hook_tag.get("end") is not None:
            ht_end_raw = float(hook_tag["end"])
        elif hook_tag.get("end_beat") is not None and effective_subtitles:
            eb_idx = max(0, min(len(effective_subtitles) - 1, int(hook_tag["end_beat"]) - 1))
            ht_end_raw = float(effective_subtitles[eb_idx].get("end") or 4.2)
        else:
            ht_end_raw = 4.2
        ht_s_out = raw_to_out_sec(ht_start_raw)
        ht_e_out = raw_to_out_sec(ht_end_raw)
        if ht_e_out > ht_s_out + 0.05:
            ht_y = int(hook_tag.get("y") or HOOK_TAG_Y)
            ht_fs = int(hook_tag.get("font_size") or HOOK_TAG_FONT_SIZE)
            ht_angle = float(hook_tag["angle"]) if hook_tag.get("angle") is not None else HOOK_TAG_TILT_DEG
            ht_png, ht_bx, ht_by = render_hook_tag_cropped(
                text=ht_text,
                out_path=work_dir / "hook_tag.png",
                font_path=effective_font_path,
                y=ht_y,
                font_size=ht_fs,
                angle=ht_angle,
            )
            hook_tag_rendered = True
            overlay_files.append(ht_png)
            overlay_items.append(
                {
                    "png": ht_png,
                    "start_out": ht_s_out,
                    "end_out": ht_e_out,
                    "is_arrow": False,
                    "is_subtitle": False,
                    "bx": ht_bx,
                    "by": ht_by,
                    "pop": True,
                    "anim": "pop",
                }
            )

    v16_anchor_y_override = int(plan.get("subtitle_anchor_y") or V16_SUBTITLE_ANCHOR_Y) if is_v16 else None
    v16_accent_scale = float(plan.get("accent_scale") if plan.get("accent_scale") is not None else 1.0) if is_v16 else None
    v16_stroke_px = int(plan.get("subtitle_stroke_px") or V16_SUBTITLE_STROKE_PX) if is_v16 else None
    v16_line_height_px = int(plan.get("subtitle_line_height_px") or V16_SUBTITLE_LINE_HEIGHT_PX) if is_v16 else None
    v16_max_bbox_width = int(plan.get("max_rendered_card_width_px") or V16_MAX_RENDERED_CARD_WIDTH_PX) if is_v16 else None

    position_jump_count = 0
    prev_pos_sig: tuple[str, int] | None = None
    max_rendered_card_width_px = 0
    max_card_right_x = 0

    if burn_subs:
        for idx, sub in enumerate(effective_subtitles):
            txt = str(sub.get("text") or "").strip()
            if not txt:
                continue
            s_out = raw_to_out_sec(float(sub.get("start") or 0.0))
            e_out = raw_to_out_sec(float(sub.get("end") or 0.0))
            if e_out <= s_out + 0.05:
                continue

            sub_accent = str(sub.get("accent") or "")
            sub_pos = str(sub.get("position") or "center")
            sub_style = str(sub.get("style") or "ugc_pop")
            sub_color = str(sub.get("accent_color") or "yellow")
            sub_angle = float(sub.get("angle") or 0.0)
            sub_anim = str(sub.get("anim") or ("none" if is_v16 else "pop")).strip().lower()
            sub_speaker_tint = str(sub.get("speaker_tint") or "").strip().lower()
            if not sub_speaker_tint and is_v16 and str(sub.get("mic_profile") or "").strip().lower() == "camera":
                sub_speaker_tint = "ice_cyan"

            eff_anchor_y = v16_anchor_y_override if is_v16 else resolve_subtitle_base_y(sub_pos)
            pos_sig = (sub_pos.strip().lower(), int(eff_anchor_y or SUBTITLE_BASE_Y))
            if prev_pos_sig is not None and pos_sig != prev_pos_sig:
                position_jump_count += 1
            prev_pos_sig = pos_sig

            sub_font_size = (
                int(sub["font_size"])
                if sub.get("font_size") is not None
                else (int(plan.get("subtitle_font_size") or V16_SUBTITLE_FONT_SIZE) if is_v16 else None)
            )
            raw_line_scales = sub.get("line_scales")
            sub_line_scales = (
                [float(x) for x in raw_line_scales]
                if isinstance(raw_line_scales, (list, tuple)) and len(raw_line_scales) > 0
                else None
            )
            if is_v16:
                sub_max_w = int(plan.get("subtitle_max_width") or V16_SUBTITLE_MAX_WIDTH)
            else:
                use_wide_max = (
                    sub_line_scales is not None
                    or (sub_font_size is not None and sub_font_size > SUBTITLE_FONT_SIZE)
                    or sub_anim == "impact"
                )
                sub_max_w = SUBTITLE_IMPACT_MAX_WIDTH if use_wide_max else SUBTITLE_MAX_WIDTH
            lines = [ln.strip() for ln in txt.split("\n") if ln.strip()]

            if sub_anim == "stagger" and len(lines) >= 2:
                m_a: dict[str, int] = {}
                # Layer A: line 0 pops at s_out and stays visible until e_out
                png_a, bx_a, by_a = render_subtitle_card_cropped(
                    text=txt,
                    accent=sub_accent,
                    out_path=work_dir / f"sub_{idx:02d}_l0.png",
                    font_path=effective_font_path,
                    position=sub_pos,
                    style=sub_style,
                    accent_color=sub_color,
                    angle=sub_angle,
                    line_indices=[0],
                    font_size=sub_font_size,
                    line_scales=sub_line_scales,
                    max_width=sub_max_w,
                    anchor_y_override=v16_anchor_y_override,
                    accent_scale=v16_accent_scale,
                    stroke_px=v16_stroke_px,
                    line_height_px=v16_line_height_px,
                    speaker_tint=sub_speaker_tint,
                    max_bbox_width=v16_max_bbox_width,
                    metrics_out=m_a,
                )
                max_rendered_card_width_px = max(max_rendered_card_width_px, int(m_a.get("bbox_width_px") or 0))
                max_card_right_x = max(max_card_right_x, int(m_a.get("right_x") or 0))
                overlay_files.append(png_a)
                overlay_items.append(
                    {
                        "png": png_a,
                        "start_out": s_out,
                        "end_out": e_out,
                        "is_arrow": False,
                        "is_subtitle": True,
                        "bx": bx_a,
                        "by": by_a,
                        "pop": True,
                        "anim": "pop",
                    }
                )
                # Layer B: remaining lines pop at exact mid_out (and optional stagger_sfx fires here!)
                s2_out = _compute_stagger_mid_out(s_out, e_out)
                m_b: dict[str, int] = {}
                png_b, bx_b, by_b = render_subtitle_card_cropped(
                    text=txt,
                    accent=sub_accent,
                    out_path=work_dir / f"sub_{idx:02d}_l1.png",
                    font_path=effective_font_path,
                    position=sub_pos,
                    style=sub_style,
                    accent_color=sub_color,
                    angle=sub_angle,
                    line_indices=list(range(1, len(lines))),
                    font_size=sub_font_size,
                    line_scales=sub_line_scales,
                    max_width=sub_max_w,
                    anchor_y_override=v16_anchor_y_override,
                    accent_scale=v16_accent_scale,
                    stroke_px=v16_stroke_px,
                    line_height_px=v16_line_height_px,
                    speaker_tint=sub_speaker_tint,
                    max_bbox_width=v16_max_bbox_width,
                    metrics_out=m_b,
                )
                max_rendered_card_width_px = max(max_rendered_card_width_px, int(m_b.get("bbox_width_px") or 0))
                max_card_right_x = max(max_card_right_x, int(m_b.get("right_x") or 0))
                overlay_files.append(png_b)
                overlay_items.append(
                    {
                        "png": png_b,
                        "start_out": s2_out,
                        "end_out": e_out,
                        "is_arrow": False,
                        "is_subtitle": True,
                        "bx": bx_b,
                        "by": by_b,
                        "pop": True,
                        "anim": "pop",
                    }
                )
                stagger_sfx_name = str(sub.get("stagger_sfx") or "").strip()
                if stagger_sfx_name:
                    stagger_sfx_gain = (
                        float(sub["stagger_sfx_gain"]) if sub.get("stagger_sfx_gain") is not None else None
                    )
                    stagger_sfx_events.append((stagger_sfx_name, s2_out, stagger_sfx_gain))
            else:
                m_c: dict[str, int] = {}
                png_path, bx, by = render_subtitle_card_cropped(
                    text=txt,
                    accent=sub_accent,
                    out_path=work_dir / f"sub_{idx:02d}.png",
                    font_path=effective_font_path,
                    position=sub_pos,
                    style=sub_style,
                    accent_color=sub_color,
                    angle=sub_angle,
                    font_size=sub_font_size,
                    line_scales=sub_line_scales,
                    max_width=sub_max_w,
                    anchor_y_override=v16_anchor_y_override,
                    accent_scale=v16_accent_scale,
                    stroke_px=v16_stroke_px,
                    line_height_px=v16_line_height_px,
                    speaker_tint=sub_speaker_tint,
                    max_bbox_width=v16_max_bbox_width,
                    metrics_out=m_c,
                )
                max_rendered_card_width_px = max(max_rendered_card_width_px, int(m_c.get("bbox_width_px") or 0))
                max_card_right_x = max(max_card_right_x, int(m_c.get("right_x") or 0))
                overlay_files.append(png_path)
                overlay_items.append(
                    {
                        "png": png_path,
                        "start_out": s_out,
                        "end_out": e_out,
                        "is_arrow": False,
                        "is_subtitle": True,
                        "bx": bx,
                        "by": by,
                        "pop": (sub_anim != "none"),
                        "anim": sub_anim,
                    }
                )

    total_out_dur = trimmed_cursor / speed
    total_out_frames = max(1, int(round(total_out_dur * 30.0)))

    # v16 zero-blank-frame integer 30fps subtitle timing snapping (Astra R1 1-2.1)
    blank_transition_frames = 0
    if is_v16:
        sub_ovs = [ov for ov in overlay_items if ov.get("is_subtitle")]
        for ov in sub_ovs:
            sf = max(0, int(round(float(ov["start_out"]) * 30.0)))
            ef = max(sf + 1, int(round(float(ov["end_out"]) * 30.0)))
            ov["start_frame"] = sf
            ov["end_frame"] = ef
        for k in range(len(sub_ovs) - 1):
            cur_ov = sub_ovs[k]
            nxt_ov = sub_ovs[k + 1]
            # Snap contiguous / near-contiguous subtitle cards to exact frame boundary (0 blank, 0 overlap)
            if abs(nxt_ov["start_frame"] - cur_ov["end_frame"]) <= 2:
                cur_ov["end_frame"] = max(cur_ov["start_frame"] + 1, nxt_ov["start_frame"])
            elif nxt_ov["start_frame"] > cur_ov["end_frame"]:
                blank_transition_frames += nxt_ov["start_frame"] - cur_ov["end_frame"]
        if sub_ovs and abs(total_out_frames - sub_ovs[-1]["end_frame"]) <= 3:
            sub_ovs[-1]["end_frame"] = max(sub_ovs[-1]["start_frame"] + 1, total_out_frames)

    if isinstance(meta_out, dict):
        shot_durs_out = [round(float(sh["eff"]) / speed, 4) for sh in shots]
        boundary_frames = [0]
        cum_frames = 0
        for sh in shots:
            nf = max(1, int(round((float(sh["eff"]) / speed) * 30.0)))
            cum_frames += nf
            boundary_frames.append(cum_frames)
        meta_out["shot_durations_sec"] = shot_durs_out
        meta_out["shot_boundary_frames"] = boundary_frames
        meta_out["total_out_dur_sec"] = round(total_out_dur, 4)
        meta_out["layout_version"] = int(plan.get("layout_version") or 15)
        meta_out["font_file"] = Path(resolved_sub_font).name if resolved_sub_font else ""
        meta_out["font_path"] = resolved_sub_font
        meta_out["font_sha256"] = (
            _sha256_file(Path(resolved_sub_font)) if (resolved_sub_font and Path(resolved_sub_font).is_file()) else ""
        )
        meta_out["legal_note_font_file"] = Path(legal_font_path).name if legal_font_path else ""
        meta_out["subtitle_anchor_y"] = int(v16_anchor_y_override) if is_v16 else SUBTITLE_BASE_Y
        meta_out["hook_tag_rendered"] = bool(hook_tag_rendered)
        meta_out["position_jump_count"] = int(position_jump_count)
        meta_out["max_rendered_card_width_px"] = int(max_rendered_card_width_px)
        meta_out["max_card_right_x"] = int(max_card_right_x)
        meta_out["blank_transition_frames"] = int(blank_transition_frames)
        meta_out["transitions_used"] = [
            str(sh.get("transition") or "").strip().lower()
            for sh in shots
            if str(sh.get("transition") or "").strip()
        ]
        protected_verified: list[dict[str, Any]] = []
        for s_idx, sh in enumerate(shots):
            ps_obj = sh.get("protected_source")
            if isinstance(ps_obj, dict):
                nf = max(1, int(round((float(sh["eff"]) / speed) * 30.0)))
                ps_start = float(ps_obj["start"]) if ps_obj.get("start") is not None else None
                ps_end = float(ps_obj["end"]) if ps_obj.get("end") is not None else None
                ps_min_f = int(ps_obj.get("min_frames") or 0)
                protected_verified.append(
                    {
                        "shot_index": s_idx,
                        "clip": int(sh["clip_idx"]),
                        "actual_source_start": round(float(sh["start"]), 4),
                        "actual_source_end": round(float(sh["end"]), 4),
                        "actual_frames": nf,
                        "protected_start": ps_start,
                        "protected_end": ps_end,
                        "min_frames": ps_min_f,
                        "covered": (
                            (ps_start is None or float(sh["start"]) <= ps_start + 1e-4)
                            and (ps_end is None or float(sh["end"]) >= ps_end - 1e-4)
                            and (nf >= ps_min_f)
                        ),
                    }
                )
        meta_out["protected_shots_verified"] = protected_verified

    # Optional top-left compliant micro-disclaimer (`plan["legal_note"]`, never sent to TTS)
    legal_note_text = str(plan.get("legal_note") or "").strip()
    if legal_note_text:
        if is_v16:
            ln_png = render_legal_note_png(
                note_text=legal_note_text,
                out_path=work_dir / "legal_note.png",
                font_path=legal_font_path or effective_font_path,
                x0=int(plan.get("legal_note_x") or 44),
                y0=int(plan.get("legal_note_y") or 202),
                font_size=int(plan.get("legal_note_font_size") or 22),
                stroke_px=int(plan.get("legal_note_stroke_px") or 2),
                line_spacing=int(plan.get("legal_note_line_height") or 30),
            )
        else:
            ln_png = render_legal_note_png(
                note_text=legal_note_text,
                out_path=work_dir / "legal_note.png",
                font_path=effective_font_path,
            )
        overlay_files.append(ln_png)
        overlay_items.append(
            {
                "png": ln_png,
                "start_out": 0.0,
                "end_out": total_out_dur + 0.5,
                "is_arrow": False,
                "is_subtitle": False,
                "bx": 0,
                "by": 0,
                "pop": False,
                "anim": "none",
            }
        )

    arrow_out_start = min(max(0.0, total_out_dur - 0.6), raw_to_out_sec(arrow_raw_sec))
    arrow_loop_dur = total_out_dur + 0.5
    raw_badge_text = plan.get("cta_badge_text", DEFAULT_CTA_BADGE_TEXT)
    cta_badge_text = "" if raw_badge_text is None else str(raw_badge_text)
    arrow_png = render_arrow_overlay_png(
        work_dir / "cta_arrow.png",
        badge_text=cta_badge_text,
        font_path=effective_font_path,
    )
    overlay_files.append(arrow_png)
    overlay_items.append(
        {
            "png": arrow_png,
            "start_out": arrow_out_start,
            "end_out": arrow_loop_dur,
            "is_arrow": True,
            "is_subtitle": False,
            "bx": 0,
            "by": 0,
            "pop": False,
        }
    )

    # Auto-SFX rhythm for jet-cut videos unless selective mode / auto_sfx=False
    selective_sfx = (
        plan.get("auto_sfx") is False
        or str(plan.get("sfx_density") or "").strip().lower() == "selective"
    )
    if jet_cut_enabled and not selective_sfx and len(shots) >= 2:
        specified_sfx_count = sum(1 for sh in shots if bool(str(sh.get("sfx") or "").strip()))
        if specified_sfx_count / float(len(shots)) < 0.5:
            cyc_idx = 0
            for s_i, sh in enumerate(shots):
                if sh.get("sfx") is not None:
                    continue
                if s_i % 5 == 4:
                    continue
                sh["sfx"] = AUTO_UGC_SFX_CYCLE[cyc_idx % len(AUTO_UGC_SFX_CYCLE)]
                cyc_idx += 1

    # Resolve any per-cut SFX files with optional per-shot `sfx_gain` + per-subtitle `stagger_sfx`
    sfx_events: list[tuple[Path, float, float]] = []
    for sh in shots:
        sfx_name = sh.get("sfx")
        if sfx_name:
            resolved_sfx = _resolve_sfx_path(str(sfx_name), sfx_dir)
            if resolved_sfx is not None:
                raw_gain = sh.get("sfx_gain")
                gain = DEFAULT_SFX_VOLUME if raw_gain is None else max(0.05, min(1.5, float(raw_gain)))
                sfx_at = max(0.0, float(sh["out_start"]) + float(sh.get("sfx_offset_sec") or 0.0))
                sfx_events.append((resolved_sfx, sfx_at, gain))
    for st_name, st_sec, st_raw_gain in stagger_sfx_events:
        resolved_st_sfx = _resolve_sfx_path(st_name, sfx_dir)
        if resolved_st_sfx is not None:
            st_gain = DEFAULT_SFX_VOLUME if st_raw_gain is None else max(0.05, min(1.5, float(st_raw_gain)))
            sfx_events.append((resolved_st_sfx, float(st_sec), st_gain))

    # Assemble FFmpeg input list
    cmd: list[str] = [resolved_ffmpeg, "-y"]
    for c in clips:
        cmd.extend(["-i", str(c)])

    overlay_input_indices: list[int] = []
    for ov in overlay_items:
        overlay_input_indices.append(len(clips) + len(overlay_input_indices))
        if ov["is_arrow"]:
            cmd.extend(["-loop", "1", "-framerate", "30", "-t", f"{arrow_loop_dur:.3f}", "-i", str(ov["png"])])
        elif ov["pop"]:
            loop_t = max(0.3, min(total_out_dur + 0.25, ov["end_out"] + 0.15))
            cmd.extend(["-loop", "1", "-framerate", "30", "-t", f"{loop_t:.3f}", "-i", str(ov["png"])])
        else:
            cmd.extend(["-i", str(ov["png"])])

    next_inp = len(clips) + len(overlay_items)
    voice_inp_idx: int | None = None
    if voice_track is not None:
        voice_inp_idx = next_inp
        next_inp += 1
        cmd.extend(["-i", str(voice_track)])

    sfx_inp_indices: list[tuple[int, float, float]] = []
    for sfx_path, sfx_sec, sfx_gain in sfx_events:
        sfx_inp_indices.append((next_inp, sfx_sec, sfx_gain))
        next_inp += 1
        cmd.extend(["-i", str(sfx_path)])

    bgm_inp_idx: int | None = None
    bgm_start_sec = max(0.0, float(plan.get("bgm_start_sec") or 0.0))
    if bgm_volume >= 0.0:
        eff_bgm_vol = max(0.0, min(1.5, float(bgm_volume)))
    elif plan.get("bgm_volume") is not None:
        eff_bgm_vol = max(0.0, min(1.5, float(plan["bgm_volume"])))
    else:
        eff_bgm_vol = 0.095 if voice_track is not None else 0.80
    if bgm_track is not None:
        bgm_inp_idx = next_inp
        next_inp += 1
        cmd.extend(["-ss", f"{bgm_start_sec:.3f}", "-stream_loop", "-1", "-i", str(bgm_track)])

    effective_keep_clip_audio = bool(keep_clip_audio) or bool(plan.get("keep_clip_audio"))
    mute_clip_audio = (
        (bool(plan.get("mute_clip_audio")) and not bool(keep_clip_audio))
        or (bgm_track is not None and voice_track is None and not effective_keep_clip_audio)
    )

    filter_parts: list[str] = []

    # If any input clip is referenced by multiple shots (including split_v/split_h secondary panes), split streams
    clip_v_use_counts: dict[int, int] = {}
    clip_a_use_counts: dict[int, int] = {}
    for sh in shots:
        ci = sh["clip_idx"]
        clip_v_use_counts[ci] = clip_v_use_counts.get(ci, 0) + 1
        clip_a_use_counts[ci] = clip_a_use_counts.get(ci, 0) + 1
        if sh.get("layout") in ("split_v", "split_h") and sh.get("secondary_clip_idx") is not None:
            sci = int(sh["secondary_clip_idx"])
            clip_v_use_counts[sci] = clip_v_use_counts.get(sci, 0) + 1

    clip_v_cursor: dict[int, int] = {}
    clip_a_cursor: dict[int, int] = {}
    for ci, count in sorted(clip_v_use_counts.items()):
        if count > 1:
            v_outs = "".join(f"[src{ci}_v{k}]" for k in range(count))
            filter_parts.append(f"[{ci}:v]split={count}{v_outs}")
        clip_v_cursor[ci] = 0
    for ci, count in sorted(clip_a_use_counts.items()):
        if count > 1 and infos[ci].get("has_audio") and not mute_clip_audio:
            a_outs = "".join(f"[src{ci}_a{k}]" for k in range(count))
            filter_parts.append(f"[{ci}:a]asplit={count}{a_outs}")
        clip_a_cursor[ci] = 0

    concat_inputs: list[str] = []
    hdr_chain = ""
    for s_idx, sh in enumerate(shots):
        ci = sh["clip_idx"]
        info = infos[ci]
        c_start = sh["start"]
        c_end = sh["end"]
        eff = sh["eff"]
        shot_layout = str(sh.get("layout") or "").strip().lower()
        sec_ci = sh.get("secondary_clip_idx")

        if clip_v_use_counts[ci] > 1:
            v_in = f"[src{ci}_v{clip_v_cursor[ci]}]"
            clip_v_cursor[ci] += 1
        else:
            v_in = f"[{ci}:v]"

        color_prefix = ""
        if info.get("is_hdr_hlg"):
            if not hdr_chain:
                hdr_chain = _build_hdr_to_sdr_filter(resolved_ffmpeg)
            color_prefix = hdr_chain

        n_frames = max(1, int(round(eff * 30.0)))
        has_tpad = ffmpeg_has_filter(resolved_ffmpeg, "tpad")
        frame_lock = (
            f",tpad=stop_mode=clone:stop_duration=0.100,trim=end_frame={n_frames},setpts=PTS-STARTPTS"
            if has_tpad
            else ""
        )
        tr_name = str(sh.get("transition") or "").strip().lower()
        transition_chain = ""
        if tr_name == "rgb_flash":
            if ffmpeg_has_filter(resolved_ffmpeg, "rgbashift"):
                transition_chain = (
                    ",format=rgba,rgbashift=rh=-14:bh=14:rv=4:bv=-4:enable='lt(t,0.22)',"
                    "eq=brightness=0.09:saturation=1.14:enable='lt(t,0.16)'"
                )
            else:
                transition_chain = ",eq=brightness=0.11:contrast=1.10:enable='lt(t,0.18)'"
        elif tr_name == "flash_white":
            transition_chain = (
                ",drawbox=c=white@0.28:t=fill:enable='eq(n,0)',"
                "drawbox=c=white@0.16:t=fill:enable='eq(n,1)',"
                "drawbox=c=white@0.07:t=fill:enable='eq(n,2)'"
            )
        elif tr_name == "whip_flash":
            whip_base = (
                ",scale=w='1080+2*round(42*pow(max(0,1-t*30/5),2))':h=-2:eval=frame,"
                "crop=1080:1920:x='iw-1080':y='(ih-1920)/2'"
            )
            if ffmpeg_has_filter(resolved_ffmpeg, "gblur"):
                whip_base += ",gblur=sigma=10:sigmaV=0:enable='lt(n,2)'"
            transition_chain = (
                whip_base
                + ",drawbox=c=white@0.28:t=fill:enable='eq(n,0)',"
                + "drawbox=c=white@0.16:t=fill:enable='eq(n,1)',"
                + "drawbox=c=white@0.07:t=fill:enable='eq(n,2)'"
            )

        if shot_layout in ("split_v", "split_h") and sec_ci is not None:
            sec_ci_int = int(sec_ci)
            sec_info = infos[sec_ci_int]
            if clip_v_use_counts[sec_ci_int] > 1:
                sec_v_in = f"[src{sec_ci_int}_v{clip_v_cursor[sec_ci_int]}]"
                clip_v_cursor[sec_ci_int] += 1
            else:
                sec_v_in = f"[{sec_ci_int}:v]"

            sec_color_prefix = ""
            if sec_info.get("is_hdr_hlg"):
                if not hdr_chain:
                    hdr_chain = _build_hdr_to_sdr_filter(resolved_ffmpeg)
                sec_color_prefix = hdr_chain

            if shot_layout == "split_v":
                pane_w, pane_h = CANVAS_W, CANVAS_H // 2
                stack_filter = "vstack=inputs=2"
                divider_filter = f"drawbox=x=0:y={pane_h - 3}:w={CANVAS_W}:h=6:color=white:t=fill"
            else:
                pane_w, pane_h = CANVAS_W // 2, CANVAS_H
                stack_filter = "hstack=inputs=2"
                divider_filter = f"drawbox=x={pane_w - 3}:y=0:w=6:h={CANVAS_H}:color=white:t=fill"

            pri_scale = _build_scale_crop_filter(
                sh["zoom"],
                sh["pan_x"],
                sh["pan_y"],
                camera_motion=str(sh.get("camera_motion") or ""),
                dur_sec=eff,
                out_w=pane_w,
                out_h=pane_h,
                aspect_pan_x=sh.get("aspect_pan_x"),
            )
            sec_scale = _build_scale_crop_filter(
                1.0,
                0.0,
                0.0,
                camera_motion="",
                dur_sec=eff,
                out_w=pane_w,
                out_h=pane_h,
            )
            sec_raw_dur = float(sec_info.get("duration") or 20.0)
            sec_start = max(0.0, float(sh.get("secondary_start") or 0.0))
            if sec_info.get("probed") and sec_raw_dur > 0:
                sec_start = min(sec_start, max(0.0, sec_raw_dur - 0.2))
                sec_end = min(sec_raw_dur, sec_start + eff)
            else:
                sec_end = sec_start + eff
            sec_pad = max(0.100, eff - max(0.0, sec_end - sec_start) + 0.100)
            sec_frame_lock = (
                f",tpad=stop_mode=clone:stop_duration={sec_pad:.3f},trim=end_frame={n_frames},setpts=PTS-STARTPTS"
                if has_tpad
                else ""
            )
            filter_parts.append(
                f"{v_in}trim=start={c_start:.3f}:end={c_end:.3f},setpts=PTS-STARTPTS,"
                f"{color_prefix}{pri_scale},fps=30{frame_lock},setsar=1,format=yuv420p[v{s_idx}_p]"
            )
            filter_parts.append(
                f"{sec_v_in}trim=start={sec_start:.3f}:end={sec_end:.3f},setpts=PTS-STARTPTS,"
                f"{sec_color_prefix}{sec_scale},fps=30{sec_frame_lock},setsar=1,format=yuv420p[v{s_idx}_s]"
            )
            filter_parts.append(
                f"[v{s_idx}_p][v{s_idx}_s]{stack_filter},{divider_filter}{transition_chain},setsar=1,format=yuv420p[v{s_idx}]"
            )
        else:
            scale_crop = _build_scale_crop_filter(
                sh["zoom"],
                sh["pan_x"],
                sh["pan_y"],
                camera_motion=str(sh.get("camera_motion") or ""),
                dur_sec=eff,
                aspect_pan_x=sh.get("aspect_pan_x"),
            )
            filter_parts.append(
                f"{v_in}trim=start={c_start:.3f}:end={c_end:.3f},setpts=PTS-STARTPTS,"
                f"{color_prefix}{scale_crop},fps=30{frame_lock}{transition_chain},setsar=1,format=yuv420p[v{s_idx}]"
            )

        if info.get("has_audio") and not mute_clip_audio:
            if clip_a_use_counts[ci] > 1:
                a_in = f"[src{ci}_a{clip_a_cursor[ci]}]"
                clip_a_cursor[ci] += 1
            else:
                a_in = f"[{ci}:a]"
            filter_parts.append(
                f"{a_in}atrim=start={c_start:.3f}:end={c_end:.3f},asetpts=PTS-STARTPTS,"
                f"aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"apad,atrim=duration={eff:.4f},asetpts=PTS-STARTPTS[a{s_idx}]"
            )
        else:
            filter_parts.append(
                f"anullsrc=channel_layout=stereo:sample_rate=48000,"
                f"atrim=duration={eff:.4f},asetpts=PTS-STARTPTS,"
                f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a{s_idx}]"
            )
        concat_inputs.append(f"[v{s_idx}][a{s_idx}]")

    n_shots = len(shots)
    if n_shots > 1:
        filter_parts.append(f"{''.join(concat_inputs)}concat=n={n_shots}:v=1:a=1[vcat][acat]")
    else:
        filter_parts.append("[v0]null[vcat]")
        filter_parts.append("[a0]anull[acat]")

    filter_parts.append(f"[vcat]setpts=PTS/{speed:.4f}[vspd]")
    filter_parts.append(
        f"[acat]{build_atempo_chain(speed)},apad,atrim=duration={total_out_dur:.4f},asetpts=PTS-STARTPTS[aclip]"
    )

    if voice_inp_idx is not None:
        filter_parts.append(
            f"[{voice_inp_idx}:a]aresample=48000,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"apad,atrim=duration={total_out_dur:.4f},asetpts=PTS-STARTPTS[avoice]"
        )
        clip_bed_vol = "0.0" if mute_clip_audio else "0.14"
        filter_parts.append(f"[aclip]volume={clip_bed_vol}[aclip_bed]")
        filter_parts.append("[aclip_bed][avoice]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[amain_raw]")
    else:
        if mute_clip_audio:
            filter_parts.append("[aclip]volume=0.0[amain_raw]")
        else:
            filter_parts.append("[aclip]anull[amain_raw]")

    # Optional per-cut & stagger SFX overlays with Voice-Pocket EQ (default DEFAULT_SFX_VOLUME=0.46)
    if sfx_inp_indices:
        sfx_eq = _build_sfx_voice_pocket_eq(resolved_ffmpeg)
        sfx_labels: list[str] = ["[amain_raw]"]
        for k, (s_inp, s_sec, s_gain) in enumerate(sfx_inp_indices):
            delay_ms = max(0, int(round(s_sec * 1000.0)))
            lbl = f"sfx{k}"
            filter_parts.append(
                f"[{s_inp}:a]aresample=48000,"
                f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"{sfx_eq},volume={s_gain:.3f},adelay={delay_ms}|{delay_ms},"
                f"apad,atrim=duration={total_out_dur:.4f},asetpts=PTS-STARTPTS[{lbl}]"
            )
            sfx_labels.append(f"[{lbl}]")
        filter_parts.append(
            f"{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:duration=first:dropout_transition=0:normalize=0[amain]"
        )
    else:
        filter_parts.append("[amain_raw]anull[amain]")

    use_room_tone = enable_room_tone and (plan.get("room_tone") is not False)
    if use_room_tone:
        filter_parts.append(
            f"anoisesrc=color=pink:amplitude=0.04:sample_rate=48000:duration={total_out_dur:.4f},"
            f"lowpass=f=450,highpass=f=60,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[rtone]"
        )
        filter_parts.append("[amain][rtone]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[amix_pre_bgm]")
    else:
        filter_parts.append("[amain]anull[amix_pre_bgm]")

    if bgm_inp_idx is not None:
        bgm_eq = (
            "equalizer=f=2600:t=q:w=1.1:g=-3.0,"
            if (voice_track is not None and ffmpeg_has_filter(resolved_ffmpeg, "equalizer"))
            else ""
        )
        fade_dur = min(0.45, max(0.05, total_out_dur))
        fade_start = max(0.0, total_out_dur - fade_dur)
        filter_parts.append(
            f"[{bgm_inp_idx}:a]aresample=48000,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"{bgm_eq}atrim=duration={total_out_dur:.4f},asetpts=PTS-STARTPTS,"
            f"volume={eff_bgm_vol:.4f},afade=t=out:st={fade_start:.4f}:d={fade_dur:.4f}[abgm]"
        )
        filter_parts.append("[amix_pre_bgm][abgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[amix_out]")
    else:
        filter_parts.append("[amix_pre_bgm]anull[amix_out]")

    if voice_inp_idx is not None and ffmpeg_has_filter(resolved_ffmpeg, "loudnorm"):
        filter_parts.append(
            f"[amix_out]apad=pad_dur=0.350,loudnorm=I=-14:TP=-1.2:LRA=7,aresample=48000,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=duration={total_out_dur:.4f},asetpts=PTS-STARTPTS[aout]"
        )
    else:
        filter_parts.append("[amix_out]anull[aout]")

    prev_v = "vspd"
    for j, (ov, inp_idx) in enumerate(zip(overlay_items, overlay_input_indices)):
        next_v = f"vov{j}"
        s_out = ov["start_out"]
        e_out = ov["end_out"]
        use_frame_enable = bool(is_v16 and ov.get("is_subtitle") and "start_frame" in ov and "end_frame" in ov)
        if use_frame_enable:
            sf = int(ov["start_frame"])
            ef = max(sf + 1, int(ov["end_frame"]))
            enable_expr = f"between(n,{sf},{ef - 1})"
        else:
            e_disp = (
                max(s_out + 0.001, e_out - 0.005)
                if (not ov["is_arrow"] and e_out < total_out_dur - 0.05)
                else e_out
            )
            enable_expr = f"between(t,{s_out:.3f},{e_disp:.3f})"

        if ov["is_arrow"]:
            filter_parts.append(
                f"[{prev_v}][{inp_idx}:v]overlay="
                f"x='{ARROW_BOUNCE_X_EXPR}':y='{ARROW_BOUNCE_Y_EXPR}':"
                f"eval=frame:shortest=1:"
                f"enable='between(t,{s_out:.3f},{e_out:.3f})'[{next_v}]"
            )
        elif ov["pop"]:
            bx = int(ov["bx"])
            by = int(ov["by"])
            if ov.get("anim") == "impact":
                pop_y_expr = (
                    f"{by}-if(lt(t-{s_out:.3f},{POP_IMPACT_SEC:.3f}),"
                    f"round(26*sin(3.14159*(t-{s_out:.3f})/{POP_IMPACT_SEC:.3f})*(1-(t-{s_out:.3f})/{POP_IMPACT_SEC:.3f})),0)"
                )
            else:
                pop_y_expr = (
                    f"{by}+if(lt(t-{s_out:.3f},{POP_DURATION_SEC:.3f}),"
                    f"round({POP_OFFSET_PX}*pow(max(0,1-(t-{s_out:.3f})/{POP_DURATION_SEC:.3f}),2)),0)"
                )
            filter_parts.append(
                f"[{prev_v}][{inp_idx}:v]overlay="
                f"x='{bx}':y='{pop_y_expr}':"
                f"eval=frame:eof_action=pass:"
                f"enable='{enable_expr}'[{next_v}]"
            )
        else:
            bx = int(ov["bx"])
            by = int(ov["by"])
            filter_parts.append(
                f"[{prev_v}][{inp_idx}:v]overlay={bx}:{by}:"
                f"enable='{enable_expr}'[{next_v}]"
            )
        prev_v = next_v

    cmd.extend(
        [
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            f"[{prev_v}]",
            "-map",
            "[aout]",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(out_video),
        ]
    )
    return cmd, overlay_files


def download_drive_file(file_id: str, dest_dir: Path, idx: int) -> Path:
    """Download a public Google Drive asset directly via uc?export=download&id=<FILE_ID> (handles confirm pages)."""
    fid = file_id.strip()
    data = _download_drive_bytes(fid, timeout=120)
    ext = ".mp4"
    if data[:3] == b"\xff\xd8\xff":
        ext = ".jpg"
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        ext = ".png"
    elif b"qt  " in data[:32]:
        ext = ".mov"
    out_path = dest_dir / f"drive_clip_{idx:02d}_{fid[:8]}{ext}"
    out_path.write_bytes(data)
    return out_path


_DRIVE_ID_QUERY_RE = re.compile(r"[?&]id=([A-Za-z0-9_-]{4,})")
_DRIVE_ID_PATH_RE = re.compile(r"/d/([A-Za-z0-9_-]{4,})")


def extract_drive_file_id(entry: dict[str, Any]) -> str:
    """Extract a Google Drive file ID from `drive_id`, `download_url`, or `url`."""
    if not isinstance(entry, dict):
        return ""
    direct = str(entry.get("drive_id") or "").strip()
    if direct:
        return direct
    for key in ("download_url", "url"):
        raw = str(entry.get(key) or "").strip()
        if not raw:
            continue
        m = _DRIVE_ID_QUERY_RE.search(raw) or _DRIVE_ID_PATH_RE.search(raw)
        if m:
            return m.group(1)
    return ""


def resolve_hybrid_clip_inputs(
    plan: dict[str, Any],
    cli_clips: list[str | Path],
    cli_drive_ids: list[str],
    work_dir: Path,
    dry_run: bool = False,
) -> list[Path]:
    """
    Resolve ordered input clip paths from CLI args and optional declarative `plan["clip_sources"]`.
    - When `clip_sources` is absent or empty, preserves 100% backward-compatible ordering:
      `cli_clips` followed by `cli_drive_ids`.
    - When `clip_sources` is a non-empty list, resolves each slot in `clip` order, deduplicating
      Drive clips when an already-local matching file was passed via `--clips`.
    """
    raw_sources = plan.get("clip_sources") if isinstance(plan, dict) else None
    if not isinstance(raw_sources, list) or len(raw_sources) == 0:
        clips = [Path(c) for c in cli_clips]
        for idx, fid in enumerate(cli_drive_ids):
            if dry_run:
                dummy = work_dir / f"drive_clip_{idx:02d}_{fid}.mp4"
                dummy.write_bytes(b"drive_placeholder")
                clips.append(dummy)
            else:
                clips.append(download_drive_file(fid, work_dir, idx))
        return clips

    indexed_sources = [
        (int(item.get("clip", idx)), idx, item)
        for idx, item in enumerate(raw_sources)
        if isinstance(item, dict)
    ]
    indexed_sources.sort(key=lambda t: (t[0], t[1]))
    sorted_sources = [t[2] for t in indexed_sources]

    local_pool: list[Path] = [Path(c) for c in cli_clips]
    drive_pool: list[str] = [str(d).strip() for d in cli_drive_ids if str(d).strip()]
    resolved: list[Path] = []

    def _pop_local_matching(predicate: Any) -> Path | None:
        for i, p in enumerate(local_pool):
            if predicate(p):
                return local_pool.pop(i)
        return None

    def _remove_local_same(target: Path) -> None:
        try:
            t_res = target.resolve()
        except OSError:
            t_res = target
        for i, p in enumerate(local_pool):
            try:
                p_res = p.resolve()
            except OSError:
                p_res = p
            if p == target or p_res == t_res or p.name == target.name:
                local_pool.pop(i)
                return

    # Reserve any CLI local files that match a drive slot's file basename or drive_id
    drive_slot_fids: set[str] = set()
    drive_slot_hints: set[str] = set()
    for item in sorted_sources:
        k = str(item.get("kind") or "").strip().lower()
        item_fid = extract_drive_file_id(item)
        item_hint = str(item.get("file") or "").strip()
        if k == "drive" or bool(item_fid):
            if item_fid:
                drive_slot_fids.add(item_fid)
            if item_hint:
                drive_slot_hints.add(Path(item_hint).name)

    def _is_reserved_for_drive(p: Path) -> bool:
        return any(df in p.name for df in drive_slot_fids) or (p.name in drive_slot_hints)

    for slot_idx, item in enumerate(sorted_sources):
        kind = str(item.get("kind") or "").strip().lower()
        fid = extract_drive_file_id(item)
        file_hint = str(item.get("file") or "").strip()

        if kind == "drive" or bool(fid):
            picked: Path | None = None
            if file_hint and Path(file_hint).is_file():
                picked = Path(file_hint)
                _remove_local_same(picked)
            if picked is None:
                picked = _pop_local_matching(
                    lambda p, _fid=fid, _hint=file_hint: (
                        (bool(_fid) and _fid in p.name)
                        or (bool(_hint) and p.name == Path(_hint).name)
                    )
                )
            if picked is not None:
                if fid and fid in drive_pool:
                    drive_pool.remove(fid)
                resolved.append(picked)
                continue

            if not fid and drive_pool:
                fid = drive_pool.pop(0)
            elif fid and fid in drive_pool:
                drive_pool.remove(fid)

            if fid:
                if dry_run:
                    dummy = work_dir / f"drive_clip_{slot_idx:02d}_{fid}.mp4"
                    dummy.write_bytes(b"drive_placeholder")
                    resolved.append(dummy)
                else:
                    resolved.append(download_drive_file(fid, work_dir, slot_idx))
            elif local_pool:
                resolved.append(local_pool.pop(0))
            else:
                raise FileNotFoundError(
                    f"[muse_vm_finisher] clip_sources[{slot_idx}] (drive) の drive_id または対応ファイルが見つかりません。"
                )
        else:
            picked_local: Path | None = None
            if file_hint and Path(file_hint).is_file():
                picked_local = Path(file_hint)
                _remove_local_same(picked_local)
            elif file_hint:
                picked_local = _pop_local_matching(lambda p, _hint=file_hint: p.name == Path(_hint).name)

            if picked_local is None and local_pool:
                future_fids = [
                    extract_drive_file_id(nxt)
                    for nxt in sorted_sources[slot_idx + 1 :]
                    if extract_drive_file_id(nxt)
                ]
                future_hints = [
                    Path(str(nxt.get("file") or "").strip()).name
                    for nxt in sorted_sources[slot_idx + 1 :]
                    if str(nxt.get("file") or "").strip()
                ]
                picked_local = _pop_local_matching(
                    lambda p, _fids=future_fids, _hints=future_hints: (
                        (not _is_reserved_for_drive(p))
                        and (not any(f in p.name for f in _fids))
                        and (p.name not in _hints)
                    )
                )
                if picked_local is None:
                    # Only fall back to non-reserved local files; NEVER steal a drive slot's real footage
                    picked_local = _pop_local_matching(lambda p: not _is_reserved_for_drive(p))

            if picked_local is None:
                raise FileNotFoundError(
                    f"[muse_vm_finisher] clip_sources[{slot_idx}] ({kind or 'muse_video'}) に対応する動画ファイルが見つかりません（Drive実写ファイルはAIスロットへ割当不可）。"
                )
            resolved.append(picked_local)

    # Preserve any explicitly supplied extra clips/drive IDs not referenced by clip_sources
    for extra_local in local_pool:
        resolved.append(extra_local)
    for extra_idx, extra_fid in enumerate(drive_pool):
        slot_no = len(resolved) + extra_idx
        if dry_run:
            dummy = work_dir / f"drive_clip_{slot_no:02d}_{extra_fid}.mp4"
            dummy.write_bytes(b"drive_placeholder")
            resolved.append(dummy)
        else:
            resolved.append(download_drive_file(extra_fid, work_dir, slot_no))

    return resolved


def _parse_voice_rate_pct(rate_str: str | None) -> float:
    s = str(rate_str or "").strip().replace("%", "")
    if not s:
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_render_receipt(
    *,
    plan_path: Path,
    out_video: Path,
    auto_tts: bool,
    voice_name: str,
    voice_rate: str,
    voice_speed: float,
    inter_gap_sec: float,
    render_meta: dict[str, Any],
    tail_pad_sec: float | None = None,
) -> Path:
    rate_pct = _parse_voice_rate_pct(voice_rate) if auto_tts else 0.0
    v_speed = float(voice_speed) if auto_tts else 1.0
    global_eff = (1.0 + rate_pct / 100.0) * v_speed if auto_tts else 1.0
    beat_max_eff = float(render_meta.get("max_beat_effective_voice_speed") or 0.0) if auto_tts else 0.0
    eff_speed = round(max(global_eff, beat_max_eff), 4) if auto_tts else 1.0
    actual_dur = probe_duration_sec(out_video, fallback_sec=float(render_meta.get("total_out_dur_sec") or 0.0))
    if auto_tts:
        voices_used = list(render_meta.get("voices_used") or ([voice_name] if voice_name else []))
        resolved_tail_pad = (
            float(render_meta["tail_pad_sec"])
            if render_meta.get("tail_pad_sec") is not None
            else (float(tail_pad_sec) if tail_pad_sec is not None else DEFAULT_TAIL_PAD_SEC)
        )
    else:
        voices_used = []
        resolved_tail_pad = 0.0
    layout_ver = int(render_meta.get("layout_version") or 15)
    receipt = {
        "schema": "muse_vm_finisher.render_receipt.v16" if layout_ver >= 16 else "muse_vm_finisher.render_receipt.v15",
        "layout_version": layout_ver,
        "plan_path": str(plan_path),
        "plan_sha256": _sha256_file(plan_path) if plan_path.exists() else "",
        "video_path": str(out_video),
        "video_sha256": _sha256_file(out_video),
        "font_file": str(render_meta.get("font_file") or ""),
        "font_sha256": str(render_meta.get("font_sha256") or ""),
        "legal_note_font_file": str(render_meta.get("legal_note_font_file") or ""),
        "subtitle_anchor_y": int(render_meta.get("subtitle_anchor_y") or SUBTITLE_BASE_Y),
        "hook_tag_rendered": bool(render_meta.get("hook_tag_rendered", False)),
        "position_jump_count": int(render_meta.get("position_jump_count") or 0),
        "max_rendered_card_width_px": int(render_meta.get("max_rendered_card_width_px") or 0),
        "max_card_right_x": int(render_meta.get("max_card_right_x") or 0),
        "blank_transition_frames": int(render_meta.get("blank_transition_frames") or 0),
        "voice_name": voice_name if auto_tts else None,
        "voices_used": voices_used,
        "voice_rate": voice_rate if auto_tts else None,
        "voice_rate_pct": round(rate_pct, 4),
        "voice_speed": round(v_speed, 4),
        "effective_voice_speed": eff_speed,
        "inter_gap_sec": round(float(inter_gap_sec), 4) if auto_tts else 0.0,
        "tail_pad_sec": round(float(resolved_tail_pad), 4),
        "shot_durations_sec": list(render_meta.get("shot_durations_sec") or []),
        "shot_boundary_frames": list(render_meta.get("shot_boundary_frames") or []),
        "transitions_used": list(render_meta.get("transitions_used") or []),
        "protected_shots_verified": list(render_meta.get("protected_shots_verified") or []),
        "clean_speech_total_sec": render_meta.get("clean_speech_total_sec") if auto_tts else None,
        "speech_end_sec": render_meta.get("speech_end_sec") if auto_tts else None,
        "total_duration_sec": round(float(actual_dur), 4),
    }
    receipt_path = Path(f"{out_video}.render_receipt.json")
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return receipt_path


def main() -> int:
    p = argparse.ArgumentParser(
        description="Meta Muse Secure VM & Local FFmpeg Video Finisher (v10.0 Hybrid Real+AI, Reference Telop, Jet-Cut & Auto-TTS)"
    )
    p.add_argument("--clips", nargs="*", default=[], help="Local input MP4/MOV clips from Muse Video 2 or Drive")
    p.add_argument(
        "--drive-ids",
        nargs="*",
        default=[],
        help="Optional Google Drive file IDs from TTSオートフロー (auto-downloaded via uc?export=download)",
    )
    p.add_argument("--plan", required=True, help="Path to Finisher JSON file")
    p.add_argument("--out", default="tiktok_shop_finished.mp4", help="Output MP4 path")
    p.add_argument("--font", default="", help="Optional Japanese Gothic Bold TTF/TTC path")
    p.add_argument("--voice-track", default="", help="Optional externally generated narration audio file (WAV/M4A/MP3/AIFF)")
    p.add_argument("--auto-tts", action="store_true", help="Auto-generate breathless Neural TTS (edge-tts) and lock beat timings")
    p.add_argument("--voice", default="ja-JP-NanamiNeural", help="edge-tts voice name (default: ja-JP-NanamiNeural)")
    p.add_argument("--voice-speed", type=float, default=1.24, help="Neural TTS atempo speed multiplier (default: 1.24)")
    p.add_argument("--voice-rate", default="+0%", help="edge-tts natural prosody rate adjustment (default: +0%%)")
    p.add_argument("--inter-gap-sec", type=float, default=DEFAULT_INTER_GAP_SEC, help="Gap between TTS beats in seconds (default: 0.065)")
    p.add_argument("--tail-pad-sec", type=float, default=None, help="Trailing silence hold after final beat in seconds (default: plan.tail_pad_sec or 0.90)")
    p.add_argument("--sfx-dir", default="", help="Optional directory containing SFX files referenced by clip_trims[].sfx")
    p.add_argument("--bgm-track", default="", help="Optional BGM audio track (MP3/WAV/M4A) mixed cleanly under speech or driving T4 BA")
    p.add_argument("--bgm-volume", "--bgm-gain", dest="bgm_volume", type=float, default=-1.0, help="BGM linear volume override (<0 auto-resolves: 0.095 w/ voice, 0.80 w/o voice)")
    p.add_argument("--keep-clip-audio", action="store_true", help="Keep raw clip audio even when --bgm-track is active or plan sets mute_clip_audio")
    p.add_argument("--no-room-tone", action="store_true", help="Disable subtle -46 dB ambient room tone bed")
    p.add_argument("--legacy-layout", action="store_true", help="Keep pre-v16 subtitle positions and hook_tag layout")
    p.add_argument("--dry-run", action="store_true", help="Render PNG overlays and print FFmpeg command without running FFmpeg")
    args = p.parse_args()

    work_dir = Path(tempfile.mkdtemp(prefix="muse_finisher_"))
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    plan = normalize_amateur_ugc_plan(plan)
    plan = apply_v16_layout(plan, legacy_layout=bool(args.legacy_layout))
    clips = resolve_hybrid_clip_inputs(
        plan=plan,
        cli_clips=args.clips,
        cli_drive_ids=args.drive_ids,
        work_dir=work_dir,
        dry_run=args.dry_run,
    )

    if not clips:
        raise SystemExit(
            "[muse_vm_finisher] --clips、--drive-ids、または plan.json の clip_sources を1本以上指定してください。"
        )

    out_video = Path(args.out)
    out_video.parent.mkdir(parents=True, exist_ok=True)
    voice_path = Path(args.voice_track) if args.voice_track else None
    sfx_dir = Path(args.sfx_dir) if args.sfx_dir else None
    bgm_path = Path(args.bgm_track) if args.bgm_track else None

    if voice_path is not None and not args.dry_run and not voice_path.exists():
        raise SystemExit(f"[muse_vm_finisher] --voice-track が見つかりません: {voice_path}")
    if bgm_path is not None and not args.dry_run and not bgm_path.exists():
        raise SystemExit(f"[muse_vm_finisher] --bgm-track が見つかりません: {bgm_path}")

    ffmpeg_bin = find_ffmpeg_binary()
    clip_infos = [probe_clip_info(c) for c in clips]
    render_meta: dict[str, Any] = {}

    if args.auto_tts and not args.dry_run:
        voice_path, plan = build_jetcut_voice_track(
            plan=plan,
            work_dir=work_dir,
            clip_infos=clip_infos,
            voice=args.voice,
            voice_speed=args.voice_speed,
            voice_rate=args.voice_rate,
            inter_gap_sec=args.inter_gap_sec,
            tail_pad_sec=args.tail_pad_sec,
            ffmpeg_bin=ffmpeg_bin,
            meta_out=render_meta,
        )

    cmd, overlays = generate_overlays_and_ffmpeg_cmd(
        clips=clips,
        plan=plan,
        work_dir=work_dir,
        out_video=out_video,
        clip_infos=clip_infos,
        font_path=args.font,
        voice_track=voice_path,
        enable_room_tone=not args.no_room_tone,
        ffmpeg_bin=ffmpeg_bin or "ffmpeg",
        sfx_dir=sfx_dir,
        bgm_track=bgm_path,
        bgm_volume=args.bgm_volume,
        keep_clip_audio=args.keep_clip_audio,
        meta_out=render_meta,
    )

    if args.dry_run:
        print(
            json.dumps(
                {
                    "resolved_clips": [str(c) for c in clips],
                    "overlays_rendered": [str(x) for x in overlays],
                    "ffmpeg_cmd": cmd,
                    "tts_resolved_subtitles": [
                        resolve_subtitle_tts_text(s, plan) for s in (plan.get("subtitles") or [])
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if not ffmpeg_bin:
        raise SystemExit(
            "[muse_vm_finisher] ffmpeg が見つかりません。Muse外の端末では公開サイトのブラウザ完結フィニッシャー（#finisher）を使ってください。"
        )

    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        raise SystemExit(res.returncode)
    receipt_path = write_render_receipt(
        plan_path=Path(args.plan),
        out_video=out_video,
        auto_tts=bool(args.auto_tts),
        voice_name=args.voice,
        voice_rate=args.voice_rate,
        voice_speed=args.voice_speed,
        inter_gap_sec=args.inter_gap_sec,
        tail_pad_sec=args.tail_pad_sec,
        render_meta=render_meta,
    )
    print(f"[muse_vm_finisher] 完成動画を書き出しました: {out_video}")
    print(f"[muse_vm_finisher] レンダー証跡を書き出しました: {receipt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
