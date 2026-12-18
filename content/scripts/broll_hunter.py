#!/usr/bin/env python3
"""
TikTok Shop AI運用OS：外部実写B-roll収集・検品 & 編集オーバーレイ生成ツール

自社撮影素材だけで全カットが単調になるのを防ぐため、前半の生活・悩み・共感パート用の
実写B-roll（Pinterest / 公開RED / Mixkit / Pexels）を収集・フレーム検品し、
必要に応じてコメント吹き出しやバッジ等の編集オーバーレイPNG/GIFを生成します。

使い方:
  # 1. Pinterest 動画ピンURLを動画取得＋9:16フレーム検品シート自動生成
  python3 broll_hunter.py fetch-pinterest --url "https://www.pinterest.com/pin/..." --out-dir ./assets/pinterest --sheet-dir ./work/broll_sheets

  # 2. Pinterest 動画探索用の検索URL・公開候補取得
  python3 broll_hunter.py search-pinterest --query "aesthetic morning skincare routine" --limit 10

  # 3. Mixkit からキー不要で生活B-rollを検索（商用無料・透かしなし）
  python3 broll_hunter.py search-mixkit --query "cosmetics" --limit 15

  # 4. Pexels API から縦9:16専用検索（環境変数 PEXELS_API_KEY が必要）
  python3 broll_hunter.py search-pexels --query "skincare hand" --limit 10

  # 5. 公開RED（小紅書）投稿URLを yt-dlp で取得＋フレーム検品シート自動生成
  python3 broll_hunter.py fetch-red --url "https://www.xiaohongshu.com/explore/..." --out-dir ./assets/red

  # 6. 選んだMP4 URLをダウンロード＋1秒刻み検品シート生成
  python3 broll_hunter.py download --url "https://assets.mixkit.co/..." --out ./assets/broll/clip.mp4 --sheet ./work/clip_sheet.png

  # 7. 編集オーバーレイ生成（コメント吹き出しPNG / 左上バッジPNG）
  python3 broll_hunter.py make-overlay --kind comment --text "美容液って結局何本使えばいいの？" --out ./work/comment_q.png
"""

from __future__ import annotations
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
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


def load_jp_font(size: int = 34, heavy: bool = False):
    if heavy:
        candidates = [
            "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc",
            "/System/Library/Fonts/ヒラギノ角ゴシック W9.ttc",
            "/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc",
            "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
            "/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
        ]
    for p in candidates:
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def ffprobe_info(path: str) -> dict:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate:format=duration",
            "-of", "json", path,
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    data = json.loads(res.stdout)
    st = (data.get("streams") or [{}])[0]
    fmt = data.get("format") or {}
    w = int(st.get("width") or 0)
    h = int(st.get("height") or 0)
    dur = float(fmt.get("duration") or 0.0)
    orient = "portrait" if h >= w else "landscape"
    # 1080x1920へフィットさせる線形拡大倍率（1920x1080横→縦切り出しは約1.78倍）
    crop_factor_for_9_16 = 1.0 if orient == "portrait" else round(1920.0 / max(1, h), 2)
    return {
        "width": w,
        "height": h,
        "duration_sec": round(dur, 2),
        "orientation": orient,
        "base_crop_factor_to_9_16": crop_factor_for_9_16,
        "within_2x_rule": crop_factor_for_9_16 <= 2.0,
    }


def make_inspect_sheet(video_path: str, out_png: str, max_frames: int = 12) -> str:
    info = ffprobe_info(video_path)
    dur = max(0.5, info["duration_sec"])
    step = max(0.5, round(dur / max_frames, 2))
    times = []
    t = 0.2
    while t < dur - 0.1 and len(times) < max_frames:
        times.append(round(t, 2))
        t += step
    if not times:
        times = [0.0]

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    font = load_jp_font(22)
    with tempfile.TemporaryDirectory(prefix="broll_sheet_") as tmp:
        thumbs = []
        for idx, ts in enumerate(times):
            jpg = os.path.join(tmp, f"f_{idx:02d}.jpg")
            # Preview cropped to 9:16 vertical so face/watermark/crop check is exact
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ts:.2f}", "-i", video_path,
                    "-frames:v", "1",
                    "-vf", "scale=270:480:force_original_aspect_ratio=increase,crop=270:480",
                    jpg,
                ],
                check=True,
            )
            if os.path.isfile(jpg):
                im = Image.open(jpg).convert("RGB")
                d = ImageDraw.Draw(im)
                label = f"{ts:05.2f}s"
                bbox = d.textbbox((0, 0), label, font=font)
                d.rectangle([6, 6, 20 + bbox[2] - bbox[0], 16 + bbox[3] - bbox[1]], fill=(0, 0, 0))
                d.text((12, 10), label, font=font, fill=(255, 255, 0))
                thumbs.append(im)
        cols = min(4, len(thumbs))
        rows = math.ceil(len(thumbs) / cols)
        sheet = Image.new("RGB", (270 * cols, 480 * rows), (18, 18, 18))
        for idx, im in enumerate(thumbs):
            r, c = divmod(idx, cols)
            sheet.paste(im, (c * 270, r * 480))
        sheet.save(out_png)
    return os.path.abspath(out_png)


def search_mixkit(query: str, limit: int = 15) -> list[dict]:
    slug = re.sub(r"[^a-zA-Z0-9\-]+", "-", query.strip().lower()).strip("-")
    urls_to_try = [
        f"https://mixkit.co/free-stock-video/discover/{urllib.parse.quote(slug)}/",
        f"https://mixkit.co/free-stock-video/{urllib.parse.quote(slug)}/",
    ]
    items = []
    seen = set()
    for url in urls_to_try:
        r = subprocess.run(["curl", "-fsSL", url], text=True, capture_output=True)
        if r.returncode != 0:
            continue
        for block in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', r.stdout, re.S):
            try:
                data = json.loads(block)
            except Exception:
                continue
            graph = data.get("@graph") if isinstance(data, dict) else None
            nodes = graph if isinstance(graph, list) else ([data] if isinstance(data, dict) else [])
            for node in nodes:
                if not isinstance(node, dict) or node.get("@type") != "VideoObject":
                    continue
                mp4 = node.get("contentUrl") or ""
                if not mp4 or mp4 in seen:
                    continue
                seen.add(mp4)
                items.append({
                    "source": "mixkit",
                    "name": node.get("name", ""),
                    "description": node.get("description", ""),
                    "mp4_url": mp4,
                    "thumb_url": node.get("thumbnailUrl", ""),
                    "license": node.get("license", "https://mixkit.co/license/#videoFree"),
                })
                if len(items) >= limit:
                    return items
    return items


def search_pexels(query: str, limit: int = 10, orientation: str = "portrait") -> dict:
    api_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not api_key:
        return {"status": "missing_api_key", "hint": "環境変数 PEXELS_API_KEY を設定するとPexels縦動画API検索が使えます（https://www.pexels.com/api/）"}
    qs = urllib.parse.urlencode({"query": query, "per_page": limit, "orientation": orientation})
    req = urllib.request.Request(
        f"https://api.pexels.com/videos/search?{qs}",
        headers={"Authorization": api_key},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    results = []
    for v in data.get("videos", []):
        files = sorted(v.get("video_files", []), key=lambda f: abs((f.get("height") or 0) - 1920))
        best = files[0] if files else {}
        results.append({
            "source": "pexels",
            "id": v.get("id"),
            "duration": v.get("duration"),
            "width": best.get("width"),
            "height": best.get("height"),
            "mp4_url": best.get("link"),
            "page_url": v.get("url"),
        })
    return {"status": "ok", "items": results}


def download_mp4(url: str, out_path: str, sheet_path: str = "") -> dict:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    subprocess.run(["curl", "-fsSL", "-L", url, "-o", out_path], check=True)
    info = ffprobe_info(out_path)
    out = {"downloaded": os.path.abspath(out_path), **info}
    if sheet_path:
        out["inspect_sheet_png"] = make_inspect_sheet(out_path, sheet_path)
    return out


def search_pinterest(query: str, limit: int = 10) -> dict:
    """Pinterest公開動画ピン検索URLの生成＋公開HTMLから取得可能なピン候補の抽出（ログイン壁突破は行わない）"""
    q = query.strip()
    search_url = f"https://www.pinterest.com/search/videos/?q={urllib.parse.quote(q)}"
    pins: list[str] = []
    seen: set[str] = set()
    try:
        r = subprocess.run(
            ["curl", "-fsSL", "-L", "-A", "Mozilla/5.0", search_url],
            text=True,
            capture_output=True,
            timeout=12,
        )
        if r.returncode == 0 and r.stdout:
            for m in re.finditer(r"https?://(?:www\.)?pinterest\.[a-z.]+/pin/(\d+)/?", r.stdout):
                pu = f"https://www.pinterest.com/pin/{m.group(1)}/"
                if pu not in seen:
                    seen.add(pu)
                    pins.append(pu)
                    if len(pins) >= limit:
                        break
    except Exception:
        pass
    return {
        "source": "pinterest",
        "query": q,
        "search_url": search_url,
        "found_pin_urls": pins,
        "note": (
            "取得できたピンURLは `fetch-pinterest --url <URL>` でMP4取得＋9:16検品できます。"
            if pins
            else "Pinterest検索はJS/ログイン依存のため自動抽出できない場合があります。search_url を開いて良さそうな動画ピンURLを1〜3本貼ってもらうか、商用無料 Mixkit / Pexels へ切り替えてください。"
        ),
        "rights_notice": "Pinterest動画は第三者投稿のため、GMV広告配信や権利厳格案件では構成/撮影見本として参照し、本番素材は自社撮影＋Mixkit/Pexelsを優先してください。",
    }


def fetch_pinterest(url: str, out_dir: str, sheet_dir: str = "") -> dict:
    """Pinterest動画ピンURL（pinterest.com/pin/... または pin.it/...）をMP4取得＋9:16検品シート生成"""
    os.makedirs(out_dir, exist_ok=True)
    downloaded_path = ""
    err_msg = ""

    # 1. Try yt-dlp first (native Pinterest video extractor)
    if shutil.which("yt-dlp"):
        tpl = os.path.join(out_dir, "pin_%(id)s.%(ext)s")
        before = set(os.listdir(out_dir))
        res = subprocess.run(
            ["yt-dlp", "--no-playlist", "-f", "mp4/bestvideo+bestaudio/best", "--merge-output-format", "mp4", "-o", tpl, url],
            text=True,
            capture_output=True,
        )
        if res.returncode == 0:
            after = [os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.endswith(".mp4") and f not in before]
            if not after:
                after = sorted(
                    [os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.endswith(".mp4") and f.startswith("pin_")],
                    key=os.path.getmtime,
                    reverse=True,
                )
            if after:
                downloaded_path = after[0]
        else:
            err_msg = (res.stderr or res.stdout).strip()[-400:]

    # 2. Fallback: extract public v1.pinimg.com mp4 URL from unauthenticated pin page
    if not downloaded_path:
        try:
            r = subprocess.run(
                ["curl", "-fsSL", "-L", "-A", "Mozilla/5.0", url],
                text=True,
                capture_output=True,
                timeout=15,
            )
            if r.returncode == 0 and r.stdout:
                mp4_urls = re.findall(r"https://v\d*\.pinimg\.com/videos/[^\s\"'<>\\]+\.mp4", r.stdout)
                if mp4_urls:
                    best_mp4 = sorted(set(mp4_urls), key=lambda u: ("720p" in u or "1080" in u, len(u)), reverse=True)[0]
                    pid_m = re.search(r"/pin/(\d+)", url)
                    fname = f"pin_{pid_m.group(1) if pid_m else 'video'}.mp4"
                    out_fp = os.path.join(out_dir, fname)
                    subprocess.run(["curl", "-fsSL", "-L", best_mp4, "-o", out_fp], check=True)
                    downloaded_path = out_fp
        except Exception as exc:
            err_msg = f"{err_msg} / fallback: {exc}".strip(" /")

    if not downloaded_path or not os.path.isfile(downloaded_path):
        return {
            "status": "no_video_or_blocked",
            "url": url,
            "error": err_msg or "動画ストリームが見つかりませんでした（静止画ピンまたはアクセス制限の可能性）。",
            "fallback": "静止画ピンは使用不可です。別の動画ピンURLを渡すか、Mixkit / Pexels、または手持ち素材の別タイムコードへ切り替えてください。",
        }

    info = ffprobe_info(downloaded_path)
    out = {
        "status": "ok",
        "source": "pinterest",
        "downloaded": os.path.abspath(downloaded_path),
        **info,
        "rights_notice": "9:16検品シートで顔・他社ロゴ・文字・静止感がないか確認し、広告配信案件での権利可否も確認してください。",
    }
    if sheet_dir:
        os.makedirs(sheet_dir, exist_ok=True)
        base = os.path.splitext(os.path.basename(downloaded_path))[0]
        out["inspect_sheet_png"] = make_inspect_sheet(downloaded_path, os.path.join(sheet_dir, f"{base}_9x16_inspect.png"))
    return out


def fetch_red(url: str, out_dir: str, sheet_dir: str = "") -> dict:
    if not shutil.which("yt-dlp"):
        raise RuntimeError("yt-dlp が見つかりません。")
    os.makedirs(out_dir, exist_ok=True)
    tpl = os.path.join(out_dir, "red_%(id)s.%(ext)s")
    res = subprocess.run(
        ["yt-dlp", "--no-playlist", "-f", "mp4/bestvideo+bestaudio/best", "--merge-output-format", "mp4", "-o", tpl, url],
        text=True,
        capture_output=True,
    )
    if res.returncode != 0:
        return {
            "status": "blocked_or_failed",
            "url": url,
            "error": (res.stderr or res.stdout).strip()[-500:],
            "fallback": "公開REDがログイン制限等で取得不可の場合は、Drive既存RED素材または Mixkit / Pexels へ切り替えてください。",
        }
    mp4s = sorted(
        [os.path.join(out_dir, f) for f in os.listdir(out_dir) if f.endswith(".mp4")],
        key=os.path.getmtime,
        reverse=True,
    )
    if not mp4s:
        return {"status": "no_file_downloaded", "url": url}
    latest = mp4s[0]
    info = ffprobe_info(latest)
    out = {"status": "ok", "downloaded": os.path.abspath(latest), **info}
    if sheet_dir:
        os.makedirs(sheet_dir, exist_ok=True)
        base = os.path.splitext(os.path.basename(latest))[0]
        out["inspect_sheet_png"] = make_inspect_sheet(latest, os.path.join(sheet_dir, f"{base}_9x16_inspect.png"))
    return out


def make_overlay(kind: str, text: str, out_png: str, subtext: str = "", footer: str = "") -> dict:
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    if kind == "comment":
        # TikTok comment-reply style pill card (clean white card with subtle shadow)
        W, H = 760, 220
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([14, 18, W - 10, H - 10], radius=28, fill=(0, 0, 0, 90))
        d.rounded_rectangle([8, 10, W - 16, H - 18], radius=28, fill=(255, 255, 255, 245))
        f_sub = load_jp_font(24)
        f_main = load_jp_font(34)
        header = subtext or "視聴者コメントへの返信"
        d.text((38, 28), header, font=f_sub, fill=(115, 115, 120, 255))
        lines = text.split("\\n") if "\\n" in text else text.split("\n")
        y = 72
        for line in lines[:2]:
            d.text((38, y), line, font=f_main, fill=(24, 24, 28, 255))
            y += 48
        im.save(out_png)
    elif kind == "review":
        from PIL import ImageFilter
        # 2x supersampled clean white social-proof / review summary / price card with tag chip & optional legal footer
        S = 2
        has_footer = bool((footer or "").strip())
        W, H = 780 * S, (238 if has_footer else 206) * S
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pad = 24 * S
        rx0, ry0, rx1, ry1 = pad, 16 * S, W - pad, H - 24 * S
        rad = 26 * S

        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([rx0, ry0 + 8 * S, rx1, ry1 + 8 * S], radius=rad, fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=12 * S))
        im.alpha_composite(sh)

        d = ImageDraw.Draw(im)
        d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=rad, fill=(255, 255, 255, 248), outline=(232, 234, 240, 255), width=3 * S)

        f_chip = load_jp_font(19 * S, heavy=True)
        f_sub = load_jp_font(22 * S, heavy=True)
        f_main = load_jp_font(30 * S, heavy=True)
        f_foot = load_jp_font(18 * S, heavy=False)

        # Header chip ("REVIEW" or custom prefix split by "|", e.g. "公式実績|カームセブン単体")
        raw_sub = (subtext or "REVIEW|高評価レビュー傾向").strip()
        if "|" in raw_sub:
            chip_lbl, header = [x.strip() for x in raw_sub.split("|", 1)]
        else:
            chip_lbl, header = "REVIEW", raw_sub

        cbb = d.textbbox((0, 0), chip_lbl, font=f_chip)
        cw, ch = cbb[2] - cbb[0], cbb[3] - cbb[1]
        cx0, cy0 = rx0 + 26 * S, ry0 + 20 * S
        chip_w = cw + 24 * S
        chip_h = 34 * S
        chip_bg = (255, 44, 85, 255) if any(k in chip_lbl for k in ("公式", "価格", "SALE")) else (24, 26, 34, 255)
        d.rounded_rectangle([cx0, cy0, cx0 + chip_w, cy0 + chip_h], radius=10 * S, fill=chip_bg)
        d.text((cx0 + (chip_w - cw) // 2 - cbb[0], cy0 + (chip_h - ch) // 2 - cbb[1] - 1 * S), chip_lbl, font=f_chip, fill=(255, 255, 255, 255))
        d.text((cx0 + chip_w + 14 * S, cy0 + 4 * S), header, font=f_sub, fill=(92, 96, 108, 255))

        lines = text.split("\\n") if "\\n" in text else text.split("\n")
        y = ry0 + 68 * S
        for line in lines[:2]:
            d.text((rx0 + 26 * S, y), line, font=f_main, fill=(22, 24, 30, 255))
            y += 45 * S

        if has_footer:
            d.text((rx0 + 26 * S, ry1 - 36 * S), footer.strip(), font=f_foot, fill=(120, 124, 134, 255))

        im = im.resize((W // S, H // S), Image.Resampling.LANCZOS)
        im.save(out_png)
    elif kind == "badge":
        from PIL import ImageFilter
        # 2x supersampled high-craft TikTok Shop sale badge (crisp anti-aliasing, gradient, drop shadow, two-tone typography)
        S = 2
        W, H = 680 * S, 160 * S
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        style = (subtext or "sale").strip().lower()
        is_bf = style in ("bf", "blackfriday", "black_friday")

        # Measure segments for clean visual hierarchy (highlight "SALE" in warm gold)
        f_main = load_jp_font(42 * S, heavy=True)
        f_tag = load_jp_font(24 * S, heavy=True)
        tag_label = "BLACK FRIDAY" if is_bf else "TikTok Shop"

        # Split text around "SALE" if present so SALE gets accent color + clean optical kerning
        parts = re.split(r"(SALE)", text)
        parts = [p for p in parts if p]

        tmp_d = ImageDraw.Draw(im)
        seg_metrics = []
        total_tw = 0
        max_th = 0
        seg_gap = 6 * S
        for idx_p, p in enumerate(parts):
            bb = tmp_d.textbbox((0, 0), p, font=f_main)
            pw, ph = bb[2] - bb[0], bb[3] - bb[1]
            seg_metrics.append((p, pw, ph, bb[0], bb[1]))
            total_tw += pw + (seg_gap if idx_p > 0 else 0)
            max_th = max(max_th, ph)

        # Pill geometry tightly fitted around text with generous breathing room
        pad_x = 58 * S
        pill_w = min(W - 40 * S, max(460 * S, total_tw + pad_x * 2))
        pill_h = 84 * S
        px0 = (W - pill_w) // 2
        py0 = 52 * S
        px1 = px0 + pill_w
        py1 = py0 + pill_h
        radius = pill_h // 2

        # Soft drop shadow
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle([px0, py0 + 10 * S, px1, py1 + 10 * S], radius=radius, fill=(0, 0, 0, 135))
        sh = sh.filter(ImageFilter.GaussianBlur(radius=14 * S))
        im.alpha_composite(sh)

        # Gradient fill inside rounded pill mask
        grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(grad)
        c_left = (18, 20, 26) if is_bf else (255, 31, 90)
        c_right = (44, 46, 56) if is_bf else (255, 98, 42)
        for x in range(px0, px1 + 1):
            t = (x - px0) / max(1, (px1 - px0))
            r = int(c_left[0] + (c_right[0] - c_left[0]) * t)
            g = int(c_left[1] + (c_right[1] - c_left[1]) * t)
            b = int(c_left[2] + (c_right[2] - c_left[2]) * t)
            gd.line([(x, py0), (x, py1)], fill=(r, g, b, 248))

        # Subtle glossy top highlight inside pill
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hl)
        hd.rounded_rectangle([px0 + 6 * S, py0 + 4 * S, px1 - 6 * S, py0 + pill_h // 2], radius=radius // 2, fill=(255, 255, 255, 42))
        grad.alpha_composite(hl)

        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle([px0, py0, px1, py1], radius=radius, fill=255)
        pill_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pill_layer.paste(grad, (0, 0), mask)
        im.alpha_composite(pill_layer)

        d = ImageDraw.Draw(im)
        rim_col = (246, 200, 95, 255) if is_bf else (255, 255, 255, 240)
        d.rounded_rectangle([px0, py0, px1, py1], radius=radius, outline=rim_col, width=4 * S)

        # Floating mini eyebrow chip centered on top edge ("TikTok Shop" or "BLACK FRIDAY")
        tbb = d.textbbox((0, 0), tag_label, font=f_tag)
        ttw, tth = tbb[2] - tbb[0], tbb[3] - tbb[1]
        chip_w = ttw + 36 * S
        chip_h = 36 * S
        cx0 = (W - chip_w) // 2
        cy0 = py0 - 26 * S
        chip_fill = (246, 200, 95, 255) if is_bf else (20, 22, 28, 248)
        chip_txt = (18, 20, 26, 255) if is_bf else (255, 255, 255, 255)
        d.rounded_rectangle([cx0, cy0, cx0 + chip_w, cy0 + chip_h], radius=chip_h // 2, fill=chip_fill, outline=(255, 255, 255, 230), width=2 * S)
        d.text(
            (cx0 + (chip_w - ttw) // 2 - tbb[0], cy0 + (chip_h - tth) // 2 - tbb[1] - 1 * S),
            tag_label,
            font=f_tag,
            fill=chip_txt,
        )

        # Draw main bold text with crisp subtle drop shadow + warm gold accent on "SALE"
        cur_x = (W - total_tw) // 2
        base_y = py0 + (pill_h - max_th) // 2 + 6 * S
        for idx_p, (p, pw, ph, bx0, by0) in enumerate(seg_metrics):
            if idx_p > 0:
                cur_x += seg_gap
            fill_col = (255, 232, 92, 255) if p == "SALE" else (255, 255, 255, 255)
            ty = base_y - by0
            tx = cur_x - bx0
            d.text((tx + 2 * S, ty + 3 * S), p, font=f_main, fill=(0, 0, 0, 120))
            d.text((tx, ty), p, font=f_main, fill=fill_col)
            cur_x += pw

        im = im.resize((W // S, H // S), Image.Resampling.LANCZOS)
        im.save(out_png)
    else:
        raise ValueError(f"Unsupported overlay kind: {kind}")
    return {"status": "ok", "kind": kind, "output_png": os.path.abspath(out_png)}


def main() -> None:
    p = argparse.ArgumentParser(description="TikTok Shop OS B-roll hunter & overlay helper")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_mk = sub.add_parser("search-mixkit")
    p_mk.add_argument("--query", required=True)
    p_mk.add_argument("--limit", type=int, default=15)

    p_px = sub.add_parser("search-pexels")
    p_px.add_argument("--query", required=True)
    p_px.add_argument("--limit", type=int, default=10)
    p_px.add_argument("--orientation", default="portrait")

    p_dl = sub.add_parser("download")
    p_dl.add_argument("--url", required=True)
    p_dl.add_argument("--out", required=True)
    p_dl.add_argument("--sheet", default="")

    p_pin_s = sub.add_parser("search-pinterest")
    p_pin_s.add_argument("--query", required=True)
    p_pin_s.add_argument("--limit", type=int, default=10)

    p_pin_f = sub.add_parser("fetch-pinterest")
    p_pin_f.add_argument("--url", required=True)
    p_pin_f.add_argument("--out-dir", required=True)
    p_pin_f.add_argument("--sheet-dir", default="")

    p_red = sub.add_parser("fetch-red")
    p_red.add_argument("--url", required=True)
    p_red.add_argument("--out-dir", required=True)
    p_red.add_argument("--sheet-dir", default="")

    p_ov = sub.add_parser("make-overlay")
    p_ov.add_argument("--kind", choices=["comment", "badge", "review"], required=True)
    p_ov.add_argument("--text", required=True)
    p_ov.add_argument("--subtext", default="")
    p_ov.add_argument("--footer", default="")
    p_ov.add_argument("--out", required=True)

    args = p.parse_args()
    if args.cmd == "search-mixkit":
        print(json.dumps(search_mixkit(args.query, args.limit), ensure_ascii=False, indent=2))
    elif args.cmd == "search-pexels":
        print(json.dumps(search_pexels(args.query, args.limit, args.orientation), ensure_ascii=False, indent=2))
    elif args.cmd == "download":
        print(json.dumps(download_mp4(args.url, args.out, args.sheet), ensure_ascii=False, indent=2))
    elif args.cmd == "search-pinterest":
        print(json.dumps(search_pinterest(args.query, args.limit), ensure_ascii=False, indent=2))
    elif args.cmd == "fetch-pinterest":
        print(json.dumps(fetch_pinterest(args.url, args.out_dir, args.sheet_dir), ensure_ascii=False, indent=2))
    elif args.cmd == "fetch-red":
        print(json.dumps(fetch_red(args.url, args.out_dir, args.sheet_dir), ensure_ascii=False, indent=2))
    elif args.cmd == "make-overlay":
        print(json.dumps(make_overlay(args.kind, args.text, args.out, args.subtext, args.footer), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
