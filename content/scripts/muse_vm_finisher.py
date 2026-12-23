#!/usr/bin/env python3
"""
Meta Muse Secure VM & Local FFmpeg Video Finisher (`muse_vm_finisher.py` / v9.5)

Designed to run inside Meta Muse's Linux Secure VM (`~/workspace/custom-skills/tiktok-shop-muse2-os/`)
or any local machine with `python3` + `Pillow` + `ffmpeg`.

Upgrades in v9.5 (Reference-Grade Telop & Jet-Cut Engine):
  - Reference-accurate Japanese telop rendering (zero artificial red pill boxes / zero PILL_GAP):
    * Compact block typography: 64px base (auto-shrinks down to 48px inside 820px max width),
      1.20x line height, 3-level vertical anchors (`center`=980, `lower`=1310, `upper`=420).
    * `ugc_pop` (default): pure white `#FFFFFF` + thick `#0D0E12` outline (`round(fs*0.15)`) +
      soft drop shadow (`offset=(0,5), blur=6, alpha=175`). Inline emphasis (`accent` + `accent_color`
      or `{{yellow:...}}` / `{{gold:...}}` / `{{pink:...}}` / `{{cyan:...}}`) renders seamlessly at
      `gap=0` and `1.12x` scale with vertical 2-stop glossy gradients and multi-layer outlines
      (`yellow`/`gold`: `#FFF8B2 -> #FFC41E` + dark outline; `pink`: `#FFA8CE -> #FF3E84` +
      white inner sticker rim + dark plum outer rim; `cyan`: `#C8F8FF -> #1CBAEE` + white inner rim
      + deep navy outer rim).
    * `mincho_editorial`: bold Mincho (Hiragino Mincho ProN W6 / NotoSerifCJK-Bold), 2-layer soft
      shadow + fine 3px dark stroke + champagne gold `#FFE680` emphasis + optional `angle` tilt.
    * Snappy pop-in entrance (`anim="pop"` default: 0.085s ease-out 14px rise) and 2-line staggered
      pop (`anim="stagger"`) via tight cropped overlay PNGs for fast FFmpeg compositing.
  - Lower-left TikTok Shop sticker arrow (`tip=(108, 1595)`, `tail=(206, 1497)`): chunky vivid red
    `#F42A35` arrow polygon + 8px pure-white sticker rim + 2px dark hairline + drop shadow + 3 white
    click-burst ticks, animated with crisp `sin(8.8*t)` 14px bounce.
  - Multi-cut & jet-cut video engine:
    * `clip_trims` supports `"clip"` (0-based input clip index, defaults to array index `i`),
      `"zoom"` (`1.0..1.85`), `"pan_x"`, `"pan_y"`, and per-cut `"sfx"`.
    * `normalize_jet_subtitles` splits overly long multi-clause blocks into single-breath chunks,
      and auto jump-zoom (`1.00x <-> 1.14x`) breaks up static long takes when `jet_cut` is active.
  - Breathless Neural TTS & SFX jet-cut audio (`--auto-tts`):
    * Generates per-beat `edge-tts` (`ja-JP-NanamiNeural`, `--voice-speed 1.28`), strips leading /
      trailing / internal dead air, stitches with `0.02s` inter-beat gap, auto-locks every subtitle
      timestamp to millisecond precision, fits `clip_trims` to `voice_end + 0.14s`, mixes per-cut
      SFX at `-15dB`, and normalizes with `loudnorm=I=-14:TP=-1.2:LRA=7`.
"""

from __future__ import annotations

import argparse
import functools
import json
import math
import re
import shutil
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

SUBTITLE_FONT_SIZE = 64
SUBTITLE_MIN_FONT_SIZE = 48
SUBTITLE_LINE_HEIGHT = int(round(SUBTITLE_FONT_SIZE * 1.20))  # 77px
SUBTITLE_BASE_Y = 980
SUBTITLE_POSITION_Y: dict[str, int] = {
    "center": 980,
    "lower": 1310,
    "upper": 420,
}
SUBTITLE_MAX_WIDTH = 820
ACCENT_SCALE = 1.12
POP_DURATION_SEC = 0.085
POP_OFFSET_PX = 14
STAGGER_RATIO = 0.36

ACCENT_STYLES: dict[str, dict[str, Any]] = {
    "yellow": {
        "top_rgb": (255, 248, 178),     # #FFF8B2
        "bottom_rgb": (255, 196, 30),   # #FFC41E
        "outer_stroke_rgba": (13, 14, 18, 255),  # #0D0E12
        "outer_stroke_ratio": 0.172,    # ~11px at 64px
        "inner_rim_rgba": None,
        "inner_rim_ratio": 0.0,
    },
    "gold": {
        "top_rgb": (255, 248, 178),     # #FFF8B2
        "bottom_rgb": (255, 196, 30),   # #FFC41E
        "outer_stroke_rgba": (13, 14, 18, 255),
        "outer_stroke_ratio": 0.172,
        "inner_rim_rgba": None,
        "inner_rim_ratio": 0.0,
    },
    "pink": {
        "top_rgb": (255, 168, 206),     # #FFA8CE
        "bottom_rgb": (255, 62, 132),   # #FF3E84
        "outer_stroke_rgba": (22, 10, 18, 255),  # #160A12
        "outer_stroke_ratio": 0.188,    # ~12px at 64px
        "inner_rim_rgba": (255, 255, 255, 255),  # #FFFFFF
        "inner_rim_ratio": 0.078,       # ~5px at 64px
    },
    "cyan": {
        "top_rgb": (200, 248, 255),     # #C8F8FF
        "bottom_rgb": (28, 186, 238),   # #1CBAEE
        "outer_stroke_rgba": (10, 18, 28, 255),  # #0A121C
        "outer_stroke_ratio": 0.188,    # ~12px at 64px
        "inner_rim_rgba": (255, 255, 255, 255),  # #FFFFFF
        "inner_rim_ratio": 0.078,       # ~5px at 64px
    },
}

INLINE_TAG_RE = re.compile(r"\{\{(yellow|gold|pink|cyan):([^{}]+)\}\}")

ARROW_TIP_X = 108
ARROW_TIP_Y = 1595
ARROW_TAIL_X = 206
ARROW_TAIL_Y = 1497
ARROW_RED_RGBA = (244, 42, 53, 255)  # #F42A35
ARROW_RIM_WHITE_RGBA = (255, 255, 255, 255)
ARROW_OUTER_INK_RGBA = (16, 18, 22, 255)
ARROW_BOUNCE_X_EXPR = "round(-14*(0.5+0.5*sin(8.8*t)))"
ARROW_BOUNCE_Y_EXPR = "round(14*(0.5+0.5*sin(8.8*t)))"

DEFAULT_TTS_PRONUNCIATIONS: dict[str, str] = {
    "カームセブン": "カーム セブン",
    "KINUI": "きぬゆい",
    "MAGINA": "マギナ",
    "Derma:U": "ダーマユー",
    "TYMO": "タイモ",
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

FFMPEG_FALLBACK_PATHS = [
    "/Users/zankokunakegashitatokihagaze/.local/share/reason/desktop/ffmpeg/9.1/ffmpeg",
    str(Path.home() / ".local/share/reason/desktop/ffmpeg/9.1/ffmpeg"),
    "/opt/homebrew/bin/ffmpeg",
    "/usr/local/bin/ffmpeg",
]

FFPROBE_FALLBACK_PATHS = [
    "/Users/zankokunakegashitatokihagaze/.local/share/reason/desktop/ffprobe/9.1/ffprobe",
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
    """Resolve spoken TTS text for a subtitle item (prefers explicit `tts_text`, then applies dictionary)."""
    raw = str(sub.get("tts_text") or "").strip()
    if not raw:
        raw = strip_telop_tags(str(sub.get("text") or "")).replace("\n", "")
    return apply_tts_pronunciations(raw, plan)


def resolve_edge_tts_text(sub: dict[str, Any], plan: dict[str, Any] | None = None) -> str:
    """Resolve natural spoken text tuned for Neural `edge-tts` (avoids artificial space pauses)."""
    txt = resolve_subtitle_tts_text(sub, plan)
    for src, dst in EDGE_TTS_READING_HINTS.items():
        txt = txt.replace(src, dst)
    return txt.strip()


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
) -> dict[str, Any]:
    widths: list[float] = []
    total_w = 0.0
    for seg in segments:
        f = font_accent if seg["accent_color"] is not None else font_normal
        w = float(draw.textlength(seg["text"], font=f))
        widths.append(w)
        total_w += w
    return {
        "segments": segments,
        "widths": widths,
        "total_w": total_w,
    }


def _load_font_pair(fpath: str, font_index: int, size: int) -> tuple[Any, Any]:
    from PIL import ImageFont

    if not fpath:
        default_font = ImageFont.load_default()
        return default_font, default_font
    acc_size = max(size + 2, int(round(size * ACCENT_SCALE)))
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
) -> tuple[Any, Any, int]:
    size = SUBTITLE_FONT_SIZE
    while size >= SUBTITLE_MIN_FONT_SIZE:
        fn, fa = _load_font_pair(fpath, font_index, size)
        widest = max(
            (_measure_styled_line(segs, fn, fa, draw)["total_w"] for segs in parsed_lines),
            default=0.0,
        )
        if widest <= max_width:
            return fn, fa, size
        size -= 2
    fn, fa = _load_font_pair(fpath, font_index, SUBTITLE_MIN_FONT_SIZE)
    return fn, fa, SUBTITLE_MIN_FONT_SIZE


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


def _render_subtitle_image(
    text: str,
    accent: str = "",
    font_path: str = "",
    position: str = "center",
    style: str = "ugc_pop",
    accent_color: str = "yellow",
    angle: float = 0.0,
    line_indices: list[int] | None = None,
) -> Any:
    """
    Core 1080x1920 RGBA subtitle renderer supporting:
      - `ugc_pop` (default): 64px compact bold Gothic, gap=0 1.12x inline gradient emphasis
        (`yellow`/`gold`/`pink`/`cyan`), thick dark outlines + white inner sticker rim for pink/cyan,
        and soft drop shadow (`offset=(0,5), blur=6, alpha=175`).
      - `mincho_editorial`: bold Mincho W6, 2-layer soft shadow, fine 3px dark stroke, champagne gold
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
    font_normal, font_accent, font_size = _load_fitted_fonts(
        fpath, font_index, parsed_lines, probe_draw, max_width=SUBTITLE_MAX_WIDTH
    )

    line_step = int(round(font_size * 1.20))
    anchor_y = resolve_subtitle_base_y(position)
    base_y = anchor_y - ((len(lines) - 1) * (line_step / 2.0))

    active_indices = set(range(len(lines))) if line_indices is None else set(line_indices)

    # Precompute segment coordinates across all lines (zero artificial gap!)
    positioned_lines: list[dict[str, Any]] = []
    for idx, segs in enumerate(parsed_lines):
        if idx not in active_indices:
            continue
        lay = _measure_styled_line(segs, font_normal, font_accent, probe_draw)
        y = base_y + idx * line_step
        cursor_x = (CANVAS_W - lay["total_w"]) / 2.0
        seg_items: list[dict[str, Any]] = []
        for seg, w in zip(segs, lay["widths"]):
            is_acc = seg["accent_color"] is not None
            seg_items.append(
                {
                    "text": seg["text"],
                    "accent_color": seg["accent_color"],
                    "font": font_accent if is_acc else font_normal,
                    "x": cursor_x,
                    "y": y - (round(font_size * 0.02) if is_acc else 0.0),
                    "w": w,
                }
            )
            cursor_x += w
        positioned_lines.append({"y": y, "items": seg_items})

    if not positioned_lines:
        return img

    if is_mincho:
        # 2-layer soft shadow: wide ambient shadow (blur=9) + close grounding shadow (blur=2)
        shadow_wide = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        shadow_near = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        sw_draw = ImageDraw.Draw(shadow_wide)
        sn_draw = ImageDraw.Draw(shadow_near)
        fine_stroke = max(2, int(round(font_size * 0.047)))  # ~3px at 64px

        for pl in positioned_lines:
            for it in pl["items"]:
                sw_draw.text(
                    (it["x"], it["y"] + 6.0),
                    it["text"],
                    font=it["font"],
                    fill=(0, 0, 0, 165),
                    anchor="lm",
                    stroke_width=fine_stroke + 2,
                    stroke_fill=(0, 0, 0, 165),
                )
                sn_draw.text(
                    (it["x"], it["y"] + 2.0),
                    it["text"],
                    font=it["font"],
                    fill=(0, 0, 0, 185),
                    anchor="lm",
                    stroke_width=fine_stroke,
                    stroke_fill=(0, 0, 0, 185),
                )

        img = Image.alpha_composite(img, shadow_wide.filter(ImageFilter.GaussianBlur(radius=9)))
        img = Image.alpha_composite(img, shadow_near.filter(ImageFilter.GaussianBlur(radius=2)))
        draw = ImageDraw.Draw(img)

        # Pass 2: delicate dark rim across all segments first
        for pl in positioned_lines:
            for it in pl["items"]:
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
        # `ugc_pop`: thick dark outer outline + optional white inner sticker rim (pink/cyan) + glossy gradient
        base_stroke = max(7, int(round(font_size * 0.15)))  # ~10px at 64px
        shadow_layer = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow_layer)

        # Pass 1: unified drop shadow (offset=(0,5), blur=6, alpha=175)
        for pl in positioned_lines:
            for it in pl["items"]:
                ac = it["accent_color"]
                if ac is not None:
                    spec = ACCENT_STYLES[ac]
                    ow = max(8, int(round(font_size * spec["outer_stroke_ratio"])))
                else:
                    ow = base_stroke
                sdraw.text(
                    (it["x"], it["y"] + 5.0),
                    it["text"],
                    font=it["font"],
                    fill=SHADOW_RGBA,
                    anchor="lm",
                    stroke_width=ow,
                    stroke_fill=SHADOW_RGBA,
                )
        img = Image.alpha_composite(img, shadow_layer.filter(ImageFilter.GaussianBlur(radius=6)))
        draw = ImageDraw.Draw(img)

        # Pass 2: outer dark outlines for ALL segments first (keeps gap=0 joins spotless)
        for pl in positioned_lines:
            for it in pl["items"]:
                ac = it["accent_color"]
                if ac is not None:
                    spec = ACCENT_STYLES[ac]
                    ow = max(8, int(round(font_size * spec["outer_stroke_ratio"])))
                    oc = spec["outer_stroke_rgba"]
                else:
                    ow = base_stroke
                    oc = INK_RGBA
                draw.text(
                    (it["x"], it["y"]),
                    it["text"],
                    font=it["font"],
                    fill=oc,
                    anchor="lm",
                    stroke_width=ow,
                    stroke_fill=oc,
                )

        # Pass 3: pure-white inner sticker rim for multi-rim accent colors (`pink`, `cyan`)
        for pl in positioned_lines:
            for it in pl["items"]:
                ac = it["accent_color"]
                if ac is None:
                    continue
                spec = ACCENT_STYLES[ac]
                if spec["inner_rim_rgba"] is not None and spec["inner_rim_ratio"] > 0:
                    iw = max(3, int(round(font_size * spec["inner_rim_ratio"])))
                    ic = spec["inner_rim_rgba"]
                    draw.text(
                        (it["x"], it["y"]),
                        it["text"],
                        font=it["font"],
                        fill=ic,
                        anchor="lm",
                        stroke_width=iw,
                        stroke_fill=ic,
                    )

        # Pass 4: pure-white normal text & vertical 2-stop glossy gradient accent fills
        draw = ImageDraw.Draw(img)
        for pl in positioned_lines:
            for it in pl["items"]:
                ac = it["accent_color"]
                if ac is not None:
                    spec = ACCENT_STYLES[ac]
                    _draw_vertical_gradient_text(
                        img,
                        it["x"],
                        it["y"],
                        it["text"],
                        it["font"],
                        spec["top_rgb"],
                        spec["bottom_rgb"],
                    )
                else:
                    draw.text(
                        (it["x"], it["y"]),
                        it["text"],
                        font=it["font"],
                        fill=PAPER_RGBA,
                        anchor="lm",
                    )

    if abs(float(angle or 0.0)) > 0.05:
        # Match Canvas `ctx.rotate(angle * Math.PI / 180)` sign convention (negative = counter-clockwise)
        img = img.rotate(
            -float(angle),
            resample=Image.Resampling.BICUBIC,
            center=(CANVAS_W / 2.0, anchor_y),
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


def _draw_offset_polygon(draw: Any, pts: list[tuple[float, float]], radius: float, fill: tuple[int, int, int, int]) -> None:
    """Draw a rounded-corner expanded polygon silhouette (smooth sticker border without sharp miters)."""
    draw.polygon(pts, fill=fill)
    if radius <= 0.5:
        return
    width = max(1, int(round(radius * 2.0)))
    n = len(pts)
    for i in range(n):
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        draw.line([p1, p2], fill=fill, width=width)
        x, y = p1
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=fill)


def render_arrow_overlay_png(out_path: Path) -> Path:
    """
    Render a 1080x1920 transparent PNG with a chunky TikTok Shop sticker arrow pointing down-left
    (`tip=(108, 1595)`, `tail=(206, 1497)`):
      - Vivid red `#F42A35` solid arrow polygon
      - Pure white 8px outer sticker border `#FFFFFF`
      - Crisp 2px dark outer hairline `#101216` + soft drop shadow
      - 3 white click-burst ticks radiating around the arrow tip
    Rendered at 2x supersampling for silky anti-aliased edges.
    """
    from PIL import Image, ImageDraw, ImageFilter

    # Supersampled 2x local tile covering x=[0..340], y=[1400..1740] -> 340x340 logical px
    tile_x0, tile_y0 = 0, 1400
    tile_w, tile_h = 340, 340
    ss = 2
    hi_w, hi_h = tile_w * ss, tile_h * ss

    def to_hi(px: float, py: float) -> tuple[float, float]:
        return ((px - tile_x0) * ss, (py - tile_y0) * ss)

    # Axis u from tail to tip, perpendicular v
    dx = ARROW_TIP_X - ARROW_TAIL_X
    dy = ARROW_TIP_Y - ARROW_TAIL_Y
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    vx, vy = -uy, ux

    def local_pt(s: float, t: float, ox: float = 0.0, oy: float = 0.0) -> tuple[float, float]:
        wx = ARROW_TAIL_X + ux * s + vx * t + ox
        wy = ARROW_TAIL_Y + uy * s + vy * t + oy
        return to_hi(wx, wy)

    # Chunky 7-point TikTok sticker arrow polygon
    poly_spec = [
        (0.0, 15.0),
        (length - 52.0, 17.0),
        (length - 58.0, 42.0),
        (length, 0.0),
        (length - 58.0, -42.0),
        (length - 52.0, -17.0),
        (0.0, -15.0),
    ]
    pts = [local_pt(s, t) for s, t in poly_spec]
    pts_shadow = [local_pt(s, t, ox=0.0, oy=7.0) for s, t in poly_spec]

    # 3 white click-burst ticks radiating around tip (108, 1595)
    base_ang = math.atan2(dy, dx)  # ~135 deg in screen coordinates
    burst_specs = [
        (base_ang, 22.0, 48.0),
        (base_ang - math.radians(44.0), 22.0, 44.0),
        (base_ang + math.radians(44.0), 22.0, 44.0),
    ]

    def draw_ticks(draw_obj: Any, width_px: float, color: tuple[int, int, int, int], oy: float = 0.0) -> None:
        r = (width_px / 2.0) * ss
        w_hi = max(1, int(round(width_px * ss)))
        for ang, d0, d1 in burst_specs:
            p0 = to_hi(ARROW_TIP_X + math.cos(ang) * d0, ARROW_TIP_Y + math.sin(ang) * d0 + oy)
            p1 = to_hi(ARROW_TIP_X + math.cos(ang) * d1, ARROW_TIP_Y + math.sin(ang) * d1 + oy)
            draw_obj.line([p0, p1], fill=color, width=w_hi)
            draw_obj.ellipse([p0[0] - r, p0[1] - r, p0[0] + r, p0[1] + r], fill=color)
            draw_obj.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=color)

    hi_shadow = Image.new("RGBA", (hi_w, hi_h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(hi_shadow)
    _draw_offset_polygon(sdraw, pts_shadow, radius=10.0 * ss, fill=(0, 0, 0, 165))
    draw_ticks(sdraw, width_px=12.0, color=(0, 0, 0, 150), oy=7.0)
    hi_shadow = hi_shadow.filter(ImageFilter.GaussianBlur(radius=7 * ss))

    hi_fg = Image.new("RGBA", (hi_w, hi_h), (0, 0, 0, 0))
    fdraw = ImageDraw.Draw(hi_fg)

    # 1. Outer crisp black hairline (2px outside 8px white sticker rim -> total radius 10px)
    _draw_offset_polygon(fdraw, pts, radius=10.0 * ss, fill=ARROW_OUTER_INK_RGBA)
    # 2. Pure white sticker border (8px)
    _draw_offset_polygon(fdraw, pts, radius=8.0 * ss, fill=ARROW_RIM_WHITE_RGBA)
    # 3. Vivid TikTok red polygon body (#F42A35)
    _draw_offset_polygon(fdraw, pts, radius=0.0, fill=ARROW_RED_RGBA)
    # 4. Click-burst ticks: crisp dark outer outline + pure white core
    draw_ticks(fdraw, width_px=12.0, color=ARROW_OUTER_INK_RGBA, oy=0.0)
    draw_ticks(fdraw, width_px=8.0, color=ARROW_RIM_WHITE_RGBA, oy=0.0)

    hi_combined = Image.alpha_composite(hi_shadow, hi_fg)
    tile = hi_combined.resize((tile_w, tile_h), resample=Image.Resampling.LANCZOS)

    full = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    full.alpha_composite(tile, dest=(tile_x0, tile_y0))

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
    search_dirs.extend([Path.cwd() / "workspace" / "sfx", repo_root / "workspace" / "sfx"])
    for d in search_dirs:
        if not d.is_dir():
            continue
        for cand_name in (raw, f"{raw}.mp3", f"{raw}.wav", f"{raw}.m4a"):
            p = d / cand_name
            if p.is_file():
                return p
    return None


def _fit_clip_trims_to_duration(
    plan: dict[str, Any],
    clip_infos: list[dict[str, Any]],
    target_total_dur: float,
    beat_timings: list[tuple[float, float]] | None = None,
) -> None:
    """
    Adjust `plan["clip_trims"]` so the assembled video duration matches `target_total_dur`
    (voice_end + 0.14s) with zero trailing silence.
    If `len(clip_trims)` aligns with `beat_timings` (`N` or `N+1` shots for `N` beats),
    shot boundaries lock closely to beat transitions while respecting clip duration limits.
    """
    trims = plan.get("clip_trims")
    if not isinstance(trims, list) or not trims:
        return

    speed = float(plan.get("speed") or 1.0)
    target_raw_total = target_total_dur * speed

    # Compute desired durations per shot
    n_trims = len(trims)
    desired_durs: list[float] = []
    if beat_timings and n_trims in (len(beat_timings), len(beat_timings) + 1):
        n_beats = len(beat_timings)
        for i in range(n_beats):
            b_start, b_end = beat_timings[i]
            next_start = beat_timings[i + 1][0] if i + 1 < n_beats else target_total_dur
            span = max(0.55, (next_start - b_start) * speed)
            if i == n_beats - 1 and n_trims == n_beats + 1:
                # Split the final beat cleanly across the closing anchor shot + CTA close-up shot
                half1 = round(span * 0.48, 3)
                half2 = round(span - half1, 3)
                desired_durs.append(half1)
                desired_durs.append(half2)
            else:
                desired_durs.append(round(span, 3))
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

    # Clamp each shot to its source clip length (shift start slightly earlier if near clip end)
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
                min_start = 1.35 if c_start >= 1.35 else 0.0
                c_start = max(min_start, c_start - overflow)
                c_end = min(raw_dur - 0.03, c_start + want_d)
        ct["start"] = round(c_start, 3)
        ct["end"] = round(c_end, 3)
        ct.pop("duration", None)
        actual_durs.append(max(0.2, ct["end"] - ct["start"]))

    # Final micro-adjustment on the last shot so total duration matches target_raw_total exactly
    diff = target_raw_total - sum(actual_durs)
    if abs(diff) > 0.005 and trims:
        last_ct = trims[-1]
        clip_idx = int(last_ct.get("clip") if last_ct.get("clip") is not None else (len(trims) - 1))
        clip_idx = max(0, min(len(clip_infos) - 1, clip_idx)) if clip_infos else 0
        raw_dur = float(clip_infos[clip_idx].get("duration") or 20.0) if clip_infos else 20.0
        probed = bool(clip_infos[clip_idx].get("probed")) if clip_infos else False
        new_end = float(last_ct["end"]) + diff
        if probed and new_end > raw_dur - 0.03:
            shift = new_end - (raw_dur - 0.03)
            last_ct["start"] = round(max(0.0, float(last_ct["start"]) - shift), 3)
            new_end = raw_dur - 0.03
        if new_end > float(last_ct["start"]) + 0.35:
            last_ct["end"] = round(new_end, 3)


def build_jetcut_voice_track(
    plan: dict[str, Any],
    work_dir: Path,
    clip_infos: list[dict[str, Any]] | None = None,
    voice: str = "ja-JP-NanamiNeural",
    voice_speed: float = 1.28,
    voice_rate: str = "+14%",
    inter_gap_sec: float = 0.02,
    tail_pad_sec: float = 0.14,
    ffmpeg_bin: str | None = None,
    edge_tts_bin: str | None = None,
) -> tuple[Path, dict[str, Any]]:
    """
    Synthesize breathless Neural TTS per subtitle beat using `edge-tts`:
      - Trims leading, trailing, and internal silence via `silenceremove` + `areverse`
      - Speeds up with `atempo=<voice_speed>`
      - Stitches all beats with `inter_gap_sec` (default 0.02s — zero dead air!)
      - Locks every subtitle's `[start, end]` (and `cta_arrow_from_sec`) to exact measured timings
      - Fits `plan["clip_trims"]` to `final_voice_end + tail_pad_sec`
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
    speed = float(updated_plan.get("speed") or 1.0)
    clamped_vspeed = max(0.5, min(2.0, float(voice_speed)))

    beat_wavs: list[Path] = []
    beat_durs: list[float] = []

    for idx, sub in enumerate(subtitles):
        spoken = resolve_edge_tts_text(sub, updated_plan)
        if not spoken:
            continue
        raw_mp3 = tts_dir / f"beat_{idx:02d}_raw.mp3"
        clean_wav = tts_dir / f"beat_{idx:02d}_clean.wav"

        tts_cmd = [
            resolved_tts,
            "--voice",
            voice,
            f"--rate={voice_rate}",
            "--text",
            spoken,
            "--write-media",
            str(raw_mp3),
        ]
        res_tts = subprocess.run(tts_cmd, capture_output=True, text=True, check=False)
        if res_tts.returncode != 0 or not raw_mp3.exists():
            raise RuntimeError(f"[muse_vm_finisher] edge-tts 失敗 (beat {idx}): {res_tts.stderr.strip()}")

        af_chain = (
            "silenceremove=start_periods=1:start_silence=0.012:start_threshold=-40dB:"
            "stop_periods=-1:stop_duration=0.10:stop_threshold=-42dB,"
            "areverse,"
            "silenceremove=start_periods=1:start_silence=0.012:start_threshold=-40dB,"
            "areverse,"
            f"atempo={clamped_vspeed:.3f},"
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
        beat_wavs.append(clean_wav)
        beat_durs.append(dur)

    if not beat_wavs:
        raise RuntimeError("[muse_vm_finisher] 発話テキストが空のため音声を生成できませんでした。")

    # Stitch all beat WAVs with exact `inter_gap_sec` and tail pad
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
    if tail_pad_sec > 0.001:
        filter_parts.append(
            f"anullsrc=channel_layout=stereo:sample_rate=48000,"
            f"atrim=duration={tail_pad_sec:.4f},asetpts=PTS-STARTPTS[tailpad]"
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

    # Lock every subtitle timestamp to exact beat boundaries (zero flicker between consecutive beats)
    cursor = 0.0
    beat_timings: list[tuple[float, float]] = []
    wav_idx = 0
    for sub in subtitles:
        spoken = resolve_edge_tts_text(sub, updated_plan)
        if not spoken:
            continue
        dur = beat_durs[wav_idx]
        b_start = cursor
        b_end = cursor + dur
        beat_timings.append((b_start, b_end))
        is_last = wav_idx == len(beat_durs) - 1
        sub_end_out = (b_end + tail_pad_sec) if is_last else (b_end + inter_gap_sec)
        # Convert output-timeline seconds back to plan timeline units (pre-speed)
        sub["start"] = round(b_start * speed, 3)
        sub["end"] = round(sub_end_out * speed, 3)
        sub["lock_chunk"] = True
        cursor = b_end + (0.0 if is_last else inter_gap_sec)
        wav_idx += 1

    total_voice_dur = cursor + tail_pad_sec

    # Lock `cta_arrow_from_sec` to the final beat start (or keep explicit earlier cue if within range)
    if beat_timings:
        last_beat_start = beat_timings[-1][0]
        if updated_plan.get("cta_arrow_from_sec") is None or float(updated_plan["cta_arrow_from_sec"]) > total_voice_dur * speed - 0.5:
            updated_plan["cta_arrow_from_sec"] = round(last_beat_start * speed, 3)
        else:
            # Align arrow start cleanly to the final beat when auto-tts runs
            updated_plan["cta_arrow_from_sec"] = round(last_beat_start * speed, 3)

    if clip_infos is not None and isinstance(updated_plan.get("clip_trims"), list):
        _fit_clip_trims_to_duration(updated_plan, clip_infos, total_voice_dur, beat_timings=beat_timings)

    return stitched_wav, updated_plan


def _build_scale_crop_filter(zoom: float, pan_x: float, pan_y: float) -> str:
    z = max(1.0, min(1.85, float(zoom or 1.0)))
    if z <= 1.001:
        return (
            f"scale={CANVAS_W}:{CANVAS_H}:force_original_aspect_ratio=increase,"
            f"crop={CANVAS_W}:{CANVAS_H}"
        )
    zw = int(round(CANVAS_W * z))
    zh = int(round(CANVAS_H * z))
    if zw % 2 == 1:
        zw += 1
    if zh % 2 == 1:
        zh += 1
    px = max(-1.0, min(1.0, float(pan_x or 0.0)))
    py = max(-1.0, min(1.0, float(pan_y or 0.0)))
    max_dx = (zw - CANVAS_W) / 2.0
    max_dy = (zh - CANVAS_H) / 2.0
    cx = int(round(max_dx + px * max_dx))
    cy = int(round(max_dy + py * max_dy))
    cx = max(0, min(zw - CANVAS_W, cx))
    cy = max(0, min(zh - CANVAS_H, cy))
    return (
        f"scale={zw}:{zh}:force_original_aspect_ratio=increase,"
        f"crop={zw}:{zh},crop={CANVAS_W}:{CANVAS_H}:{cx}:{cy}"
    )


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
    speed = float(plan.get("speed") or 1.15)
    trim_tail = max(0.0, float(plan.get("trim_tail_sec") if plan.get("trim_tail_sec") is not None else 0.45))
    burn_subs = bool(plan.get("burn_subtitles", True))
    arrow_raw_sec = float(plan.get("cta_arrow_from_sec") if plan.get("cta_arrow_from_sec") is not None else 15.0)
    raw_clip_trims = plan.get("clip_trims") if isinstance(plan.get("clip_trims"), list) else None
    explicit_jet_cut = plan.get("jet_cut") is True
    jet_cut_enabled = bool(plan.get("jet_cut", True))

    if clip_infos is not None:
        infos = [dict(ci) for ci in clip_infos]
    else:
        infos = [probe_clip_info(c) for c in clips]
        if clip_durations is not None:
            for idx, d in enumerate(clip_durations):
                if idx < len(infos):
                    infos[idx]["duration"] = float(d)

    # Auto-normalize overly long subtitles into single-breath jet chunks
    raw_subtitles = list(plan.get("subtitles") or [])
    if jet_cut_enabled and raw_subtitles:
        effective_subtitles = normalize_jet_subtitles(
            raw_subtitles,
            max_chunk_sec=1.85,
            min_chars_to_split=0 if explicit_jet_cut else 20,
        )
    else:
        effective_subtitles = raw_subtitles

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

            # Auto jump-zoom split for long single takes when `jet_cut: true` is explicitly requested
            if explicit_jet_cut and not has_explicit_zoom and eff > 1.75:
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
                            "sfx": ct.get("sfx") if p_i == 0 else None,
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
                        "sfx": ct.get("sfx"),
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
                        for sub in effective_subtitles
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
    # Each overlay entry: dict with png, start_out, end_out, is_arrow, bx, by, pop
    overlay_items: list[dict[str, Any]] = []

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
            sub_anim = str(sub.get("anim") or "pop").strip().lower()
            lines = [ln.strip() for ln in txt.split("\n") if ln.strip()]

            if sub_anim == "stagger" and len(lines) >= 2:
                # Layer A: line 0 pops at s_out and stays visible until e_out
                png_a, bx_a, by_a = render_subtitle_card_cropped(
                    text=txt,
                    accent=sub_accent,
                    out_path=work_dir / f"sub_{idx:02d}_l0.png",
                    font_path=font_path,
                    position=sub_pos,
                    style=sub_style,
                    accent_color=sub_color,
                    angle=sub_angle,
                    line_indices=[0],
                )
                overlay_files.append(png_a)
                overlay_items.append(
                    {
                        "png": png_a,
                        "start_out": s_out,
                        "end_out": e_out,
                        "is_arrow": False,
                        "bx": bx_a,
                        "by": by_a,
                        "pop": True,
                    }
                )
                # Layer B: remaining lines pop at s_out + 0.36 * (e_out - s_out)
                s2_out = s_out + STAGGER_RATIO * (e_out - s_out)
                png_b, bx_b, by_b = render_subtitle_card_cropped(
                    text=txt,
                    accent=sub_accent,
                    out_path=work_dir / f"sub_{idx:02d}_l1.png",
                    font_path=font_path,
                    position=sub_pos,
                    style=sub_style,
                    accent_color=sub_color,
                    angle=sub_angle,
                    line_indices=list(range(1, len(lines))),
                )
                overlay_files.append(png_b)
                overlay_items.append(
                    {
                        "png": png_b,
                        "start_out": s2_out,
                        "end_out": e_out,
                        "is_arrow": False,
                        "bx": bx_b,
                        "by": by_b,
                        "pop": True,
                    }
                )
            else:
                png_path, bx, by = render_subtitle_card_cropped(
                    text=txt,
                    accent=sub_accent,
                    out_path=work_dir / f"sub_{idx:02d}.png",
                    font_path=font_path,
                    position=sub_pos,
                    style=sub_style,
                    accent_color=sub_color,
                    angle=sub_angle,
                )
                overlay_files.append(png_path)
                overlay_items.append(
                    {
                        "png": png_path,
                        "start_out": s_out,
                        "end_out": e_out,
                        "is_arrow": False,
                        "bx": bx,
                        "by": by,
                        "pop": (sub_anim != "none"),
                    }
                )

    total_out_dur = trimmed_cursor / speed
    arrow_out_start = min(max(0.0, total_out_dur - 0.6), raw_to_out_sec(arrow_raw_sec))
    arrow_loop_dur = total_out_dur + 0.5
    arrow_png = render_arrow_overlay_png(work_dir / "cta_arrow.png")
    overlay_files.append(arrow_png)
    overlay_items.append(
        {
            "png": arrow_png,
            "start_out": arrow_out_start,
            "end_out": arrow_loop_dur,
            "is_arrow": True,
            "bx": 0,
            "by": 0,
            "pop": False,
        }
    )

    # Resolve any per-cut SFX files
    sfx_events: list[tuple[Path, float]] = []
    for sh in shots:
        sfx_name = sh.get("sfx")
        if sfx_name:
            resolved_sfx = _resolve_sfx_path(str(sfx_name), sfx_dir)
            if resolved_sfx is not None:
                sfx_events.append((resolved_sfx, float(sh["out_start"])))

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

    sfx_inp_indices: list[tuple[int, float]] = []
    for sfx_path, sfx_sec in sfx_events:
        sfx_inp_indices.append((next_inp, sfx_sec))
        next_inp += 1
        cmd.extend(["-i", str(sfx_path)])

    filter_parts: list[str] = []

    # If any input clip is referenced by multiple shots, explicitly split its video (and audio) stream
    clip_use_counts: dict[int, int] = {}
    for sh in shots:
        ci = sh["clip_idx"]
        clip_use_counts[ci] = clip_use_counts.get(ci, 0) + 1

    clip_v_cursor: dict[int, int] = {}
    clip_a_cursor: dict[int, int] = {}
    for ci, count in sorted(clip_use_counts.items()):
        if count > 1:
            v_outs = "".join(f"[src{ci}_v{k}]" for k in range(count))
            filter_parts.append(f"[{ci}:v]split={count}{v_outs}")
            if infos[ci].get("has_audio"):
                a_outs = "".join(f"[src{ci}_a{k}]" for k in range(count))
                filter_parts.append(f"[{ci}:a]asplit={count}{a_outs}")
        clip_v_cursor[ci] = 0
        clip_a_cursor[ci] = 0

    concat_inputs: list[str] = []
    hdr_chain = ""
    for s_idx, sh in enumerate(shots):
        ci = sh["clip_idx"]
        info = infos[ci]
        c_start = sh["start"]
        c_end = sh["end"]
        eff = sh["eff"]

        if clip_use_counts[ci] > 1:
            v_in = f"[src{ci}_v{clip_v_cursor[ci]}]"
            clip_v_cursor[ci] += 1
        else:
            v_in = f"[{ci}:v]"

        color_prefix = ""
        if info.get("is_hdr_hlg"):
            if not hdr_chain:
                hdr_chain = _build_hdr_to_sdr_filter(resolved_ffmpeg)
            color_prefix = hdr_chain

        scale_crop = _build_scale_crop_filter(sh["zoom"], sh["pan_x"], sh["pan_y"])
        filter_parts.append(
            f"{v_in}trim=start={c_start:.3f}:end={c_end:.3f},setpts=PTS-STARTPTS,"
            f"{color_prefix}{scale_crop},fps=30,format=yuv420p[v{s_idx}]"
        )

        if info.get("has_audio"):
            if clip_use_counts[ci] > 1:
                a_in = f"[src{ci}_a{clip_a_cursor[ci]}]"
                clip_a_cursor[ci] += 1
            else:
                a_in = f"[{ci}:a]"
            filter_parts.append(
                f"{a_in}atrim=start={c_start:.3f}:end={c_end:.3f},asetpts=PTS-STARTPTS,"
                f"aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a{s_idx}]"
            )
        else:
            filter_parts.append(
                f"anullsrc=channel_layout=stereo:sample_rate=48000,"
                f"atrim=duration={eff:.3f},asetpts=PTS-STARTPTS,"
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
        f"[acat]{build_atempo_chain(speed)},atrim=duration={total_out_dur:.3f},asetpts=PTS-STARTPTS[aclip]"
    )

    if voice_inp_idx is not None:
        filter_parts.append(
            f"[{voice_inp_idx}:a]aresample=48000,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"apad,atrim=duration={total_out_dur:.3f},asetpts=PTS-STARTPTS[avoice]"
        )
        filter_parts.append("[aclip]volume=0.14[aclip_bed]")
        filter_parts.append("[aclip_bed][avoice]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[amain_raw]")
    else:
        filter_parts.append("[aclip]anull[amain_raw]")

    # Optional per-cut SFX overlays at -15 dB (volume=0.18)
    if sfx_inp_indices:
        sfx_labels: list[str] = ["[amain_raw]"]
        for k, (s_inp, s_sec) in enumerate(sfx_inp_indices):
            delay_ms = max(0, int(round(s_sec * 1000.0)))
            lbl = f"sfx{k}"
            filter_parts.append(
                f"[{s_inp}:a]aresample=48000,"
                f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"volume=0.18,adelay={delay_ms}|{delay_ms},"
                f"apad,atrim=duration={total_out_dur:.3f},asetpts=PTS-STARTPTS[{lbl}]"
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
            f"anoisesrc=color=pink:amplitude=0.04:sample_rate=48000:duration={total_out_dur:.3f},"
            f"lowpass=f=450,highpass=f=60,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[rtone]"
        )
        filter_parts.append("[amain][rtone]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[amix_out]")
    else:
        filter_parts.append("[amain]anull[amix_out]")

    if voice_inp_idx is not None and ffmpeg_has_filter(resolved_ffmpeg, "loudnorm"):
        filter_parts.append(
            f"[amix_out]loudnorm=I=-14:TP=-1.2:LRA=7,aresample=48000,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"atrim=duration={total_out_dur:.3f},asetpts=PTS-STARTPTS[aout]"
        )
    else:
        filter_parts.append("[amix_out]anull[aout]")

    prev_v = "vspd"
    for j, (ov, inp_idx) in enumerate(zip(overlay_items, overlay_input_indices)):
        next_v = f"vov{j}"
        s_out = ov["start_out"]
        e_out = ov["end_out"]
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
            pop_y_expr = (
                f"{by}+if(lt(t-{s_out:.3f},{POP_DURATION_SEC:.3f}),"
                f"round({POP_OFFSET_PX}*pow(max(0,1-(t-{s_out:.3f})/{POP_DURATION_SEC:.3f}),2)),0)"
            )
            filter_parts.append(
                f"[{prev_v}][{inp_idx}:v]overlay="
                f"x='{bx}':y='{pop_y_expr}':"
                f"eval=frame:eof_action=pass:"
                f"enable='between(t,{s_out:.3f},{e_out:.3f})'[{next_v}]"
            )
        else:
            bx = int(ov["bx"])
            by = int(ov["by"])
            filter_parts.append(
                f"[{prev_v}][{inp_idx}:v]overlay={bx}:{by}:"
                f"enable='between(t,{s_out:.3f},{e_out:.3f})'[{next_v}]"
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
    """Download a public Google Drive asset directly via uc?export=download&id=<FILE_ID>."""
    url = f"https://drive.google.com/uc?export=download&id={file_id.strip()}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    out_path = dest_dir / f"drive_clip_{idx:02d}.mp4"
    with urllib.request.urlopen(req, timeout=60) as resp:
        cd = resp.headers.get("Content-Disposition", "")
        if ".mov" in cd.lower():
            out_path = dest_dir / f"drive_clip_{idx:02d}.mov"
        elif ".jpg" in cd.lower() or ".jpeg" in cd.lower():
            out_path = dest_dir / f"drive_asset_{idx:02d}.jpg"
        out_path.write_bytes(resp.read())
    return out_path


def main() -> int:
    p = argparse.ArgumentParser(
        description="Meta Muse Secure VM & Local FFmpeg Video Finisher (v9.5 Reference Telop, Jet-Cut & Auto-TTS)"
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
    p.add_argument("--voice-speed", type=float, default=1.28, help="Neural TTS atempo speed multiplier (default: 1.28)")
    p.add_argument("--voice-rate", default="+14%", help="edge-tts natural prosody rate adjustment (default: +14%%)")
    p.add_argument("--inter-gap-sec", type=float, default=0.02, help="Gap between TTS beats in seconds (default: 0.02)")
    p.add_argument("--sfx-dir", default="", help="Optional directory containing SFX files referenced by clip_trims[].sfx")
    p.add_argument("--no-room-tone", action="store_true", help="Disable subtle -46 dB ambient room tone bed")
    p.add_argument("--dry-run", action="store_true", help="Render PNG overlays and print FFmpeg command without running FFmpeg")
    args = p.parse_args()

    work_dir = Path(tempfile.mkdtemp(prefix="muse_finisher_"))
    clips = [Path(c) for c in args.clips]
    for idx, fid in enumerate(args.drive_ids):
        if args.dry_run:
            dummy = work_dir / f"drive_clip_{idx:02d}_{fid}.mp4"
            dummy.write_bytes(b"drive_placeholder")
            clips.append(dummy)
        else:
            clips.append(download_drive_file(fid, work_dir, idx))

    if not clips:
        raise SystemExit("[muse_vm_finisher] --clips または --drive-ids のいずれかを1本以上指定してください。")

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    out_video = Path(args.out)
    out_video.parent.mkdir(parents=True, exist_ok=True)
    voice_path = Path(args.voice_track) if args.voice_track else None
    sfx_dir = Path(args.sfx_dir) if args.sfx_dir else None

    if voice_path is not None and not args.dry_run and not voice_path.exists():
        raise SystemExit(f"[muse_vm_finisher] --voice-track が見つかりません: {voice_path}")

    ffmpeg_bin = find_ffmpeg_binary()
    clip_infos = [probe_clip_info(c) for c in clips]

    if args.auto_tts and not args.dry_run:
        voice_path, plan = build_jetcut_voice_track(
            plan=plan,
            work_dir=work_dir,
            clip_infos=clip_infos,
            voice=args.voice,
            voice_speed=args.voice_speed,
            voice_rate=args.voice_rate,
            inter_gap_sec=args.inter_gap_sec,
            ffmpeg_bin=ffmpeg_bin,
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
    )

    if args.dry_run:
        print(
            json.dumps(
                {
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
    print(f"[muse_vm_finisher] 完成動画を書き出しました: {out_video}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
