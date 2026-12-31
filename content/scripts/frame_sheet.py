#!/usr/bin/env python3
"""
TikTok Shop AI運用OS：0.5秒刻み精密フレームシート生成 & 参考動画構造抽出ツール

用途:
  1. 自社素材の「一番画が強い0.5秒（とろみが落ちる・ツヤが出る・ラベルが正面向く瞬間）」を
     タイムスタンプ付きグリッド画像で目視特定し、plan.json の start_sec を正確に決める。
  2. 共有Drive等の参考動画（競合ヒット動画）を 1.0秒刻みシート＋（faster-whisper導入時）
     タイムスタンプ付き文字起こしへ分解し、売れた構成・フック秒数を構造分析する。
  3. Muse Video 2 生成クリップの顔ドリフト・商品ラベル変形・物理破綻を一目で検品するため、
     マスター画像（KF1/キャラシート）と商品画像（@Image1）を左端に並べて複数クリップの
     開始〜中盤〜終盤フレームを横並び比較する検品シート（--review）を生成する。

  4. 実写動画から Muse Image 2 (`@Image2`) 用のクリーンなSDR (bt709) 基準静止画を1枚切り出す
     （--extract-ref）。iPhone等のHDR HLG/PQ素材も自動トーンマップ変換して色ズレを防ぐ。

使い方:
  python3 frame_sheet.py --input ./assets/I_apply.mov --out ./work/I_05s.png --step 0.5
  python3 frame_sheet.py --input ./ref_hit.mp4 --out ./work/ref_sheet.png --step 1.0 --transcribe
  python3 frame_sheet.py --review --master ./kf1.png --product ./prod.png --clips ./c1.mp4 ./c2.mp4 --out ./work/review.png
  python3 frame_sheet.py --extract-ref ./assets/real.mov --at 0.5 --out ./work/real_ref_sdr.png
"""

from __future__ import annotations
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont

for _extra_bin in (
    os.path.dirname(sys.executable),
    os.path.expanduser("~/.local/share/reason/desktop/ffmpeg/9.1"),
    os.path.expanduser("~/.local/share/reason/desktop/ffprobe/9.1"),
    "/opt/homebrew/bin",
    "/usr/local/bin",
):
    if os.path.isdir(_extra_bin) and _extra_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{_extra_bin}:{os.environ.get('PATH', '')}"


def ffprobe_duration(path: str) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        check=True,
        text=True,
        capture_output=True,
    )
    return float(res.stdout.strip())


def _parse_rate(rate_str: str) -> float:
    s = str(rate_str or "").strip()
    if "/" in s:
        num, den = s.split("/", 1)
        try:
            d = float(den)
            return float(num) / d if d > 0 else 0.0
        except ValueError:
            return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def ffprobe_video_meta(path: str) -> dict:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=color_transfer,r_frame_rate,avg_frame_rate:format=duration",
            "-of", "json",
            path,
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    data = json.loads(res.stdout or "{}")
    dur_raw = (data.get("format") or {}).get("duration")
    dur = float(dur_raw) if dur_raw is not None else ffprobe_duration(path)
    streams = data.get("streams") or []
    s0 = streams[0] if streams else {}
    color_transfer = str(s0.get("color_transfer") or "").strip().lower()
    fps = _parse_rate(s0.get("avg_frame_rate") or "") or _parse_rate(s0.get("r_frame_rate") or "")
    return {"duration": dur, "color_transfer": color_transfer, "fps": fps}


def _ffmpeg_has_filter(filter_name: str) -> bool:
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return False
    needle = f" {filter_name} "
    return any(needle in ln for ln in res.stdout.splitlines())


def extract_reference_frame(
    video_path: str,
    at_sec: float = 0.5,
    out_png: str = "",
    max_h: int = 1920,
) -> dict:
    """Extract a single clean SDR bt709 PNG keyframe from real footage for @Image2 continuity."""
    meta = ffprobe_video_meta(video_path)
    dur = max(0.0, float(meta["duration"]))
    fps = float(meta.get("fps") or 0.0)
    color_transfer = str(meta.get("color_transfer") or "").lower()
    ts = max(0.0, min(float(at_sec), max(0.0, dur - 0.08)))
    is_hdr = color_transfer in ("arib-std-b67", "smpte2084")

    if not out_png:
        base, _ = os.path.splitext(os.path.abspath(video_path))
        out_png = f"{base}_ref_{ts:.2f}s.png"
    out_abs = os.path.abspath(out_png)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    tmp_png = f"{os.path.splitext(out_abs)[0]}.{os.getpid()}.tmp.png"

    even_max_h = max(2, (int(max_h) // 2) * 2)
    scale_expr = (
        f"scale=w='if(gt(ih,{even_max_h}),trunc(iw*{even_max_h}/ih/2)*2,trunc(iw/2)*2)':"
        f"h='if(gt(ih,{even_max_h}),{even_max_h},trunc(ih/2)*2)'"
    )

    if is_hdr and _ffmpeg_has_filter("zscale") and _ffmpeg_has_filter("tonemap"):
        primary_vf = (
            "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
            "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=rgb24,"
            f"{scale_expr}"
        )
        fallback_vf = f"eq=brightness=-0.05:saturation=0.86,format=rgb24,{scale_expr}"
    elif is_hdr:
        primary_vf = f"eq=brightness=-0.05:saturation=0.86,format=rgb24,{scale_expr}"
        fallback_vf = ""
    else:
        primary_vf = f"{scale_expr},format=rgb24"
        fallback_vf = ""

    def _try_extract(seek_args: list[str], vf: str) -> tuple[bool, subprocess.CompletedProcess[str]]:
        if os.path.exists(tmp_png):
            os.unlink(tmp_png)
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            *seek_args, "-i", video_path,
            "-frames:v", "1",
            "-vf", vf,
            tmp_png,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        ok = res.returncode == 0 and os.path.isfile(tmp_png) and os.path.getsize(tmp_png) > 0
        return ok, res

    effective_ts = ts
    last_res: subprocess.CompletedProcess[str] | None = None
    try:
        vf_candidates = [primary_vf] + ([fallback_vf] if fallback_vf else [])
        retry_ts = max(0.0, min(ts, dur - (1.0 / max(fps, 0.5))))
        seek_candidates: list[tuple[list[str], float]] = [
            (["-ss", f"{ts:.3f}"], ts),
        ]
        if abs(retry_ts - ts) > 1e-4:
            seek_candidates.append((["-ss", f"{retry_ts:.3f}"], retry_ts))
        seek_candidates.append((["-sseof", "-0.1"], retry_ts))
        if ts > 0.0:
            seek_candidates.append((["-ss", "0.000"], 0.0))

        extracted = False
        for seek_args, cand_ts in seek_candidates:
            for vf in vf_candidates:
                ok, res = _try_extract(seek_args, vf)
                last_res = res
                if ok:
                    extracted = True
                    effective_ts = cand_ts
                    break
            if extracted:
                break

        if not extracted:
            err_detail = (last_res.stderr.strip() if last_res and last_res.stderr else "0 frames extracted")
            raise RuntimeError(
                f"Failed to extract reference frame from {video_path} at {ts:.3f}s: {err_detail}"
            )

        with Image.open(tmp_png) as im:
            im.load()
            w, h = im.size

        os.replace(tmp_png, out_abs)
    finally:
        if os.path.exists(tmp_png):
            try:
                os.unlink(tmp_png)
            except OSError:
                pass

    return {
        "input": os.path.abspath(video_path),
        "at_sec": round(effective_ts, 3),
        "duration_sec": round(dur, 3),
        "is_hdr_converted": bool(is_hdr),
        "size": [w, h],
        "output_png": out_abs,
    }


def load_font(size: int = 20):
    candidates = [
        "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for p in candidates:
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_frame_sheet(
    video_path: str,
    out_png: str,
    step: float = 0.5,
    start: float = 0.0,
    end: float | None = None,
    cols: int = 6,
    thumb_w: int = 240,
    max_frames: int = 72,
) -> dict:
    dur = ffprobe_duration(video_path)
    t_end = min(dur, end) if end is not None else dur
    times = []
    t = max(0.0, start)
    while t < t_end - 0.05 and len(times) < max_frames:
        times.append(round(t, 2))
        t += step

    if not times:
        raise ValueError(f"フレーム抽出対象がありません: duration={dur:.2f}s")

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    font = load_font(22)

    with tempfile.TemporaryDirectory(prefix="frame_sheet_") as tmp:
        thumbs = []
        for idx, ts in enumerate(times):
            jpg = os.path.join(tmp, f"f_{idx:03d}.jpg")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ts:.2f}", "-i", video_path,
                    "-frames:v", "1",
                    "-vf", f"scale={thumb_w}:-2",
                    jpg,
                ],
                check=True,
            )
            if os.path.isfile(jpg):
                im = Image.open(jpg).convert("RGB")
                d = ImageDraw.Draw(im)
                label = f"{ts:05.2f}s"
                bbox = d.textbbox((0, 0), label, font=font)
                lw, lh = bbox[2] - bbox[0], bbox[3] - bbox[1]
                d.rectangle([6, 6, 6 + lw + 14, 6 + lh + 10], fill=(0, 0, 0))
                d.text((13, 10), label, font=font, fill=(255, 255, 0))
                thumbs.append((ts, im))

        tw, th = thumbs[0][1].size
        rows = math.ceil(len(thumbs) / cols)
        sheet = Image.new("RGB", (tw * cols, th * rows), (18, 18, 18))
        for idx, (_, im) in enumerate(thumbs):
            r, c = divmod(idx, cols)
            sheet.paste(im, (c * tw, r * th))
        sheet.save(out_png)

    return {
        "input": os.path.abspath(video_path),
        "duration_sec": round(dur, 2),
        "step_sec": step,
        "frames_extracted": len(times),
        "time_range": [times[0], times[-1]],
        "output_png": os.path.abspath(out_png),
    }


def transcribe_video(video_path: str, model_size: str = "small") -> dict:
    try:
        from faster_whisper import WhisperModel
        import numpy as np
    except Exception:
        return {"status": "skipped", "reason": "faster-whisper is not installed"}

    res = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video_path, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
        check=True,
        stdout=subprocess.PIPE,
    )
    audio_np = np.frombuffer(res.stdout, dtype=np.float32)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_np, language="ja", vad_filter=True)
    items = []
    for seg in segments:
        items.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
        })
    return {
        "status": "ok",
        "language": getattr(info, "language", "ja"),
        "segments": items,
        "full_text": "".join(x["text"] for x in items),
    }


def _fit_tile(im: Image.Image, tile_w: int, tile_h: int, bg=(20, 20, 20)) -> Image.Image:
    src = im.convert("RGB")
    src.thumbnail((tile_w, tile_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (tile_w, tile_h), bg)
    x = (tile_w - src.width) // 2
    y = (tile_h - src.height) // 2
    canvas.paste(src, (x, y))
    return canvas


def _draw_badge(im: Image.Image, text: str, font, bg_rgb=(0, 0, 0), fg_rgb=(255, 255, 0)) -> Image.Image:
    out = im.copy()
    d = ImageDraw.Draw(out)
    bbox = d.textbbox((0, 0), text, font=font)
    lw, lh = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.rectangle([6, 6, 6 + lw + 14, 6 + lh + 10], fill=bg_rgb)
    d.text((13, 10), text, font=font, fill=fg_rgb)
    return out


def render_review_sheet_from_images(
    clip_rows: list[tuple[str, list[tuple[float, Image.Image]]]],
    out_png: str,
    ref_images: list[tuple[str, Image.Image]] | None = None,
    thumb_w: int = 240,
    thumb_h: int = 426,
) -> dict:
    """Render a side-by-side QC comparison sheet with master/product references on the left."""
    if not clip_rows:
        raise ValueError("検品対象のクリップ行がありません")

    refs = ref_images or []
    max_samples = max(len(frames) for _, frames in clip_rows)
    total_cols = len(refs) + max_samples
    total_rows = len(clip_rows)
    pad = 8
    sheet_w = total_cols * thumb_w + (total_cols + 1) * pad
    sheet_h = total_rows * thumb_h + (total_rows + 1) * pad

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    font = load_font(18)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (16, 16, 18))

    for r_idx, (clip_label, frames) in enumerate(clip_rows):
        y = pad + r_idx * (thumb_h + pad)
        for c_idx, (ref_label, ref_im) in enumerate(refs):
            x = pad + c_idx * (thumb_w + pad)
            tile = _fit_tile(ref_im, thumb_w, thumb_h)
            bg = (16, 92, 54) if "MASTER" in ref_label.upper() else (20, 74, 138)
            tile = _draw_badge(tile, ref_label, font, bg_rgb=bg, fg_rgb=(255, 255, 255))
            sheet.paste(tile, (x, y))

        for s_idx, (ts, frame_im) in enumerate(frames):
            x = pad + (len(refs) + s_idx) * (thumb_w + pad)
            tile = _fit_tile(frame_im, thumb_w, thumb_h)
            badge = f"{clip_label} {ts:05.2f}s"
            tile = _draw_badge(tile, badge, font, bg_rgb=(0, 0, 0), fg_rgb=(255, 232, 80))
            sheet.paste(tile, (x, y))

    sheet.save(out_png)
    return {
        "mode": "review_sheet",
        "clips_checked": len(clip_rows),
        "references_attached": [lbl for lbl, _ in refs],
        "samples_per_clip": max_samples,
        "output_png": os.path.abspath(out_png),
        "qc_checklist": [
            "顔・瞳・髪型・服装が全タイムスタンプで MASTER KF1 と一致しているか",
            "商品形状・色・ラベル文字が PRODUCT @Image1 と一致し回転モーフしていないか",
            "勝手な開閉・中身の消失/すり替えなど物理破綻がないか",
            "指の本数・接触・表情（過度な泣き顔/広告笑顔）に不自然さがないか",
        ],
    }


def make_review_sheet(
    clips: list[str],
    out_png: str,
    master_path: str | None = None,
    product_path: str | None = None,
    samples: int = 5,
    thumb_w: int = 240,
) -> dict:
    if not clips:
        raise ValueError("--clips で1本以上の動画ファイルを指定してください")
    samples = max(2, min(samples, 12))
    thumb_h = int(round(thumb_w * 16 / 9))

    refs: list[tuple[str, Image.Image]] = []
    if master_path:
        refs.append(("MASTER KF1", Image.open(master_path).convert("RGB")))
    if product_path:
        refs.append(("PRODUCT @Image1", Image.open(product_path).convert("RGB")))

    clip_rows: list[tuple[str, list[tuple[float, Image.Image]]]] = []
    with tempfile.TemporaryDirectory(prefix="review_sheet_") as tmp:
        for c_idx, clip_path in enumerate(clips):
            dur = ffprobe_duration(clip_path)
            t_start = min(0.05, max(0.0, dur * 0.02))
            t_end = max(t_start, dur - 0.15)
            times = [
                round(t_start + (t_end - t_start) * i / (samples - 1), 2)
                for i in range(samples)
            ]
            clip_label = f"C{c_idx + 1}"
            extracted: list[tuple[float, Image.Image]] = []
            for f_idx, ts in enumerate(times):
                jpg = os.path.join(tmp, f"c{c_idx}_{f_idx:02d}.jpg")
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-ss", f"{ts:.2f}", "-i", clip_path,
                        "-frames:v", "1",
                        "-vf", f"scale={thumb_w}:-2",
                        jpg,
                    ],
                    check=True,
                )
                if os.path.isfile(jpg):
                    extracted.append((ts, Image.open(jpg).convert("RGB")))
            clip_rows.append((clip_label, extracted))

    return render_review_sheet_from_images(
        clip_rows=clip_rows,
        out_png=out_png,
        ref_images=refs,
        thumb_w=thumb_w,
        thumb_h=thumb_h,
    )


def main() -> None:
    p = argparse.ArgumentParser(description="Generate timestamped 0.5s frame sheet, review QC sheet & optional transcript")
    p.add_argument("--input", help="Input video file path (standard frame sheet mode)")
    p.add_argument("--out", required=True, help="Output PNG path")
    p.add_argument("--step", type=float, default=0.5, help="Interval in seconds (default: 0.5)")
    p.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    p.add_argument("--end", type=float, default=None, help="End time in seconds")
    p.add_argument("--cols", type=int, default=6, help="Grid columns (default: 6)")
    p.add_argument("--max-frames", type=int, default=72, help="Max frames to extract")
    p.add_argument("--transcribe", action="store_true", help="Also transcribe audio with faster-whisper if installed")
    p.add_argument("--whisper-model", default="small", help="Whisper model size (tiny/base/small)")
    p.add_argument("--review", action="store_true", help="Generate side-by-side QC review sheet against master/product refs")
    p.add_argument("--clips", nargs="+", help="One or more generated video clips for --review mode")
    p.add_argument("--master", help="Master character/KF1 reference image path for --review mode")
    p.add_argument("--product", help="Product @Image1 reference image path for --review mode")
    p.add_argument("--samples", type=int, default=5, help="Number of sampled timestamps per clip in --review mode (default: 5)")
    p.add_argument("--extract-ref", metavar="VIDEO_PATH", help="Extract one clean SDR bt709 reference PNG keyframe from a real video for @Image2")
    p.add_argument("--at", type=float, default=0.5, help="Timestamp in seconds for --extract-ref (default: 0.5)")
    args = p.parse_args()

    if args.extract_ref:
        meta = extract_reference_frame(
            video_path=args.extract_ref,
            at_sec=args.at,
            out_png=args.out,
        )
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return

    if args.review:
        clips = args.clips or ([args.input] if args.input else [])
        meta = make_review_sheet(
            clips=clips,
            out_png=args.out,
            master_path=args.master,
            product_path=args.product,
            samples=args.samples,
        )
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return

    if not args.input:
        p.error("--input is required unless --review is set")

    meta = make_frame_sheet(
        args.input,
        args.out,
        step=args.step,
        start=args.start,
        end=args.end,
        cols=args.cols,
        max_frames=args.max_frames,
    )
    if args.transcribe:
        meta["transcript"] = transcribe_video(args.input, model_size=args.whisper_model)
        json_path = os.path.splitext(args.out)[0] + "_analysis.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        meta["analysis_json"] = os.path.abspath(json_path)

    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
