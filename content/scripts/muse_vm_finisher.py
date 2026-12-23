#!/usr/bin/env python3
"""
Meta Muse Secure VM & Local FFmpeg Video Finisher (`muse_vm_finisher.py` / v9.0)

Designed to run inside Meta Muse's Linux Secure VM (`~/workspace/custom-skills/tiktok-shop-muse2-os/`)
or any local machine with `python3` + `Pillow` + `ffmpeg`.

Why Pillow PNG overlays + FFmpeg `overlay` filter?
  - Many cloud VM `ffmpeg` builds lack `libfreetype` / `libharfbuzz` (`drawtext`), causing Japanese
    subtitles to fail or garble.
  - Rendering crisp 1080x1920 transparent PNG subtitle cards & lower-left Shop arrow via Pillow
    works on 100% of `ffmpeg` builds, preserves Fukushima-san's EX-007 breath-unit centered layout,
    draws the exact accent highlight band behind `accent`, and locks timestamps to raw source clip
    seconds before applying `speed` (`setpts` / `atempo`).
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

CANVAS_W = 1080
CANVAS_H = 1920

# Editorial palette matching .hallmark/tokens.css (Newsprint ink / paper / crimson accent)
INK_RGBA = (24, 23, 21, 255)
PAPER_RGBA = (252, 250, 245, 255)
ACCENT_RGBA = (186, 38, 38, 242)

CANDIDATE_FONTS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansJP-Bold.otf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/NotoSansJP-Bold.ttf",
]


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


def render_subtitle_card_png(
    text: str,
    accent: str,
    out_path: Path,
    font_path: str = "",
) -> Path:
    """Render a 1080x1920 transparent PNG with centered EX-007 breath-unit subtitle & accent band."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fpath = detect_japanese_font(font_path)
    font = ImageFont.truetype(fpath, 60) if fpath else ImageFont.load_default()

    lines = [ln.strip() for ln in str(text).split("\n") if ln.strip()]
    if not lines:
        img.save(out_path, "PNG")
        return out_path

    base_y = 1180 - ((len(lines) - 1) * 44)
    for idx, ln in enumerate(lines):
        y = base_y + idx * 88
        bbox = draw.textbbox((0, 0), ln, font=font)
        total_w = bbox[2] - bbox[0]
        total_h = bbox[3] - bbox[1]
        start_x = (CANVAS_W - total_w) / 2.0

        if accent and accent in ln:
            acc_idx = ln.index(accent)
            prefix = ln[:acc_idx]
            pre_w = (draw.textbbox((0, 0), prefix, font=font)[2] - draw.textbbox((0, 0), prefix, font=font)[0]) if prefix else 0
            acc_box = draw.textbbox((0, 0), accent, font=font)
            acc_w = acc_box[2] - acc_box[0]
            draw.rounded_rectangle(
                [
                    start_x + pre_w - 10,
                    y - total_h / 2.0 - 10,
                    start_x + pre_w + acc_w + 10,
                    y + total_h / 2.0 + 14,
                ],
                radius=10,
                fill=ACCENT_RGBA,
            )

        draw.text(
            (CANVAS_W / 2.0, y),
            ln,
            font=font,
            fill=PAPER_RGBA,
            anchor="mm",
            stroke_width=8,
            stroke_fill=INK_RGBA,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path


def render_arrow_overlay_png(out_path: Path) -> Path:
    """Render a 1080x1920 transparent PNG pointing cleanly toward the lower-left TikTok Shop card."""
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ax, ay = 175, 1560
    bx, by = ax + 128, ay - 128

    for width, color in ((28, INK_RGBA), (14, PAPER_RGBA)):
        draw.line([(bx, by), (ax, ay)], fill=color, width=width)
        draw.line([(ax, ay), (ax + 70, ay - 8)], fill=color, width=width)
        draw.line([(ax, ay), (ax + 8, ay - 70)], fill=color, width=width)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path


def probe_duration_sec(clip_path: Path, fallback_sec: float = 20.0) -> float:
    if shutil.which("ffprobe"):
        res = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(clip_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            val = float(res.stdout.strip())
            if val > 0:
                return val
        except ValueError:
            pass
    return fallback_sec


def build_atempo_chain(speed: float) -> str:
    if math.isclose(speed, 1.0, abs_tol=1e-3):
        return "anull"
    # FFmpeg atempo accepts 0.5..2.0
    clamped = max(0.5, min(2.0, speed))
    return f"atempo={clamped:.3f}"


def generate_overlays_and_ffmpeg_cmd(
    clips: list[Path],
    plan: dict[str, Any],
    work_dir: Path,
    out_video: Path,
    clip_durations: list[float] | None = None,
    font_path: str = "",
) -> tuple[list[str], list[Path]]:
    """
    Generate all subtitle + arrow PNG overlays in `work_dir` and build the exact `ffmpeg` command.
    Subtitles & `cta_arrow_from_sec` in `plan` are specified in RAW source seconds (pre-speed),
    matching `Muse Video 2` prompt timestamps 1:1.
    """
    speed = float(plan.get("speed") or 1.15)
    trim_tail = max(0.0, float(plan.get("trim_tail_sec") if plan.get("trim_tail_sec") is not None else 0.45))
    burn_subs = bool(plan.get("burn_subtitles", True))
    arrow_raw_sec = float(plan.get("cta_arrow_from_sec") or 15.0)

    durs = clip_durations or [probe_duration_sec(c) for c in clips]

    # Map raw source timestamp -> trimmed concatenation timestamp (pre-speed)
    # Clip i occupies raw [raw_offset, raw_offset + raw_dur], trimmed to effective_len = max(0.4, raw_dur - trim_tail)
    segments: list[tuple[float, float, float]] = []  # (raw_start, raw_end, trimmed_offset)
    raw_cursor = 0.0
    trimmed_cursor = 0.0
    for d in durs:
        eff = max(0.4, d - trim_tail)
        segments.append((raw_cursor, raw_cursor + d, trimmed_cursor))
        raw_cursor += d
        trimmed_cursor += eff

    def raw_to_out_sec(raw_t: float) -> float:
        for r_start, r_end, t_off in segments:
            eff = max(0.4, (r_end - r_start) - trim_tail)
            if raw_t <= r_end + 1e-3:
                local = max(0.0, min(eff, raw_t - r_start))
                return (t_off + local) / speed
        return trimmed_cursor / speed

    overlay_files: list[Path] = []
    overlay_Windows: list[tuple[Path, float, float]] = []

    if burn_subs:
        for idx, sub in enumerate(plan.get("subtitles") or []):
            txt = str(sub.get("text") or "").strip()
            if not txt:
                continue
            s_out = raw_to_out_sec(float(sub.get("start") or 0.0))
            e_out = raw_to_out_sec(float(sub.get("end") or 0.0))
            if e_out <= s_out + 0.05:
                continue
            png_path = render_subtitle_card_png(
                text=txt,
                accent=str(sub.get("accent") or ""),
                out_path=work_dir / f"sub_{idx:02d}.png",
                font_path=font_path,
            )
            overlay_files.append(png_path)
            overlay_Windows.append((png_path, s_out, e_out))

    total_out_dur = trimmed_cursor / speed
    arrow_out_start = min(max(0.0, total_out_dur - 2.5), raw_to_out_sec(arrow_raw_sec))
    arrow_png = render_arrow_overlay_png(work_dir / "cta_arrow.png")
    overlay_files.append(arrow_png)
    overlay_Windows.append((arrow_png, arrow_out_start, total_out_dur + 0.5))

    cmd: list[str] = ["ffmpeg", "-y"]
    for c in clips:
        cmd.extend(["-i", str(c)])
    for ov_png, _, _ in overlay_Windows:
        cmd.extend(["-i", str(ov_png)])

    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    for i, d in enumerate(durs):
        eff = max(0.4, d - trim_tail)
        filter_parts.append(
            f"[{i}:v]trim=start=0:end={eff:.3f},setpts=PTS-STARTPTS,"
            f"scale={CANVAS_W}:{CANVAS_H}:force_original_aspect_ratio=increase,"
            f"crop={CANVAS_W}:{CANVAS_H},fps=30,format=yuv420p[v{i}]"
        )
        filter_parts.append(
            f"[{i}:a]atrim=start=0:end={eff:.3f},asetpts=PTS-STARTPTS[a{i}]"
        )
        concat_inputs.append(f"[v{i}][a{i}]")

    n_clips = len(clips)
    if n_clips > 1:
        filter_parts.append(
            f"{''.join(concat_inputs)}concat=n={n_clips}:v=1:a=1[vcat][acat]"
        )
    else:
        filter_parts.append("[v0]null[vcat]")
        filter_parts.append("[a0]anull[acat]")

    filter_parts.append(f"[vcat]setpts=PTS/{speed:.4f}[vspd]")
    filter_parts.append(f"[acat]{build_atempo_chain(speed)}[aout]")

    prev_v = "vspd"
    for j, (_, s_out, e_out) in enumerate(overlay_Windows):
        inp_idx = n_clips + j
        next_v = f"vov{j}"
        filter_parts.append(
            f"[{prev_v}][{inp_idx}:v]overlay=0:0:enable='between(t,{s_out:.3f},{e_out:.3f})'[{next_v}]"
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
    p = argparse.ArgumentParser(description="Meta Muse Secure VM & Local FFmpeg Video Finisher (Drive Direct Fetch Ready)")
    p.add_argument("--clips", nargs="*", default=[], help="Local input MP4/MOV clips from Muse Video 2")
    p.add_argument(
        "--drive-ids",
        nargs="*",
        default=[],
        help="Optional Google Drive file IDs from TTSオートフロー (auto-downloaded via uc?export=download)",
    )
    p.add_argument("--plan", required=True, help="Path to Finisher JSON file")
    p.add_argument("--out", default="tiktok_shop_finished.mp4", help="Output MP4 path")
    p.add_argument("--font", default="", help="Optional Japanese Gothic Bold TTF/TTC path")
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

    cmd, overlays = generate_overlays_and_ffmpeg_cmd(
        clips=clips,
        plan=plan,
        work_dir=work_dir,
        out_video=out_video,
        font_path=args.font,
    )

    if args.dry_run:
        print(json.dumps({"overlays_rendered": [str(x) for x in overlays], "ffmpeg_cmd": cmd}, ensure_ascii=False, indent=2))
        return 0

    if not shutil.which("ffmpeg"):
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
