#!/usr/bin/env python3
"""
TikTok Shop AI運用OS：Muse.ai / GrokBot 向け JSON駆動 本番動画レンダリングエンジン（Skill 06）

特徴:
  - ffmpeg に drawtext (libfreetype) が入っていない軽量VM/Homebrew環境でも動くよう、
    Pillow で 1080x1920 の透明PNGテロップをピクセル実測付きで描画し overlay 合成する（Pillow不在時のみ drawtext へ自動フォールバック）。
  - 日本語フォント自動検出（豆腐文字防止）＋ 記号・改行・クォートでのクラッシュゼロ。
  - 2.0倍以内寄せ・1.1倍以内スロー・SDR/HLG色空間統一・32bit効果音線形ミックス・全体1.2倍速。
  - 「本線mp4（効果音あり）」＋「ナレのみmp4」の2本出力＋1秒コンタクトシートPNG＋ebur128音量ログ自動生成。

使い方:
  python3 render_video.py --plan ./plan.json --out-dir ./output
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

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    HAS_PIL = True
except Exception:
    HAS_PIL = False

for _extra_bin in (
    os.path.dirname(sys.executable),
    os.path.expanduser("~/.local/share/reason/desktop/ffmpeg/9.1"),
    os.path.expanduser("~/.local/share/reason/desktop/ffprobe/9.1"),
    "/opt/homebrew/bin",
    "/usr/local/bin",
):
    if os.path.isdir(_extra_bin) and _extra_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{_extra_bin}:{os.environ.get('PATH', '')}"

TTS_PRONUNCIATION_FIXES: list[tuple[str, str]] = [
    ("朝の支度", "朝のしたく"),
    ("身支度", "みじたく"),
    ("下支度", "したじたく"),
    ("支度", "したく"),
    ("KINUI", "キヌユイ"),
    ("Calm-7", "カームセブン"),
    ("CALM-7", "カームセブン"),
    ("一択", "いったく"),
    ("1本目", "いっぽんめ"),
    ("2本目", "にほんめ"),
    ("1滴", "いってき"),
    ("2滴", "にてき"),
    ("3滴", "さんてき"),
    ("1日", "いちにち"),
    ("今トクトク", "いまトクトク"),
    ("トクトクSALE", "トクトクセール"),
    ("SALE", "セール"),
    ("高見え", "たかみえ"),
    ("生え際", "はえぎわ"),
    ("小鼻", "こばな"),
    ("頬", "ほほ"),
    ("重ね塗り", "かさねぬり"),
    ("後回し", "あとまわし"),
    ("使い心地", "つかいごこち"),
    ("塗り心地", "ぬりごこち"),
    ("肌馴染み", "はだなじみ"),
    ("肌なじみ", "はだなじみ"),
]


def apply_tts_pronunciation_fixes(text: str) -> str:
    out = text
    for src, dst in TTS_PRONUNCIATION_FIXES:
        out = out.replace(src, dst)
    return out

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansJP-Bold.otf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/NotoSansJP-Bold.ttf",
]


def run(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )


def ffmpeg_has_filter(name: str) -> bool:
    res = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], text=True, capture_output=True)
    return bool(re.search(rf"\b{re.escape(name)}\b", res.stdout))


def detect_jp_font(explicit: str = "") -> str:
    if explicit and os.path.isfile(explicit):
        return explicit
    for c in FONT_CANDIDATES:
        if os.path.isfile(c):
            return c
    if shutil.which("fc-list"):
        res = subprocess.run(["fc-list", ":lang=ja", "file"], text=True, capture_output=True)
        for line in res.stdout.splitlines():
            p = line.split(":")[0].strip()
            if p and os.path.isfile(p):
                return p
    raise RuntimeError(
        "日本語フォントが見つかりません。preflight_muse.sh を実行するか plan.json の font_path を指定してください。"
    )


MINCHO_CANDIDATES = [
    ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
    ("/usr/share/fonts/noto-cjk/NotoSerifCJK-Bold.ttc", 0),
    ("/usr/share/fonts/truetype/noto/NotoSerifCJK-Bold.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSerifJP-Bold.otf", 0),
    ("/Library/Fonts/NotoSerifJP-Bold.otf", 0),
    ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),  # index 2 = W6
]


def detect_mincho_font() -> tuple[str, int] | None:
    for p, idx in MINCHO_CANDIDATES:
        if os.path.isfile(p):
            return (p, idx)
    if shutil.which("fc-list"):
        res = subprocess.run(["fc-list", ":lang=ja", "file", "family"], text=True, capture_output=True)
        for line in res.stdout.splitlines():
            path, _, fam = line.partition(":")
            if re.search(r"Serif|Mincho|明朝", fam, re.I) and os.path.isfile(path.strip()):
                return (path.strip(), 0)
    return None


def resolve_font(specs: list[dict], base: tuple[str, int], warnings: list[str], label: str,
                 default_family: str = "") -> tuple[str, int]:
    """フォント指定を「細かい指定→全体指定→実行環境の自動検出」の順に解決する。
    実在しないパスや明朝の未導入で止めず、置き換えて warnings に残す（他の実行環境でも書き出しを止めない）。"""
    family = ""
    for sp in specs:
        fp = str(sp.get("font_path") or "")
        if fp:
            if os.path.isfile(fp):
                return (fp, int(sp.get("font_index", 0)))
            warnings.append(f"{label}: font_path が見つからないため自動検出のフォントで描きました: {fp}")
        if sp.get("font_family"):
            family = str(sp["font_family"]).strip().lower()
            break  # 細かい階層の font_family は、粗い階層の font_path より優先
    family = family or default_family
    if family == "mincho":
        found = detect_mincho_font()
        if found:
            return found
        warnings.append(f"{label}: 明朝フォントが見つからないためゴシックで描きました（Noto Serif CJK を入れると明朝になります）")
    idx = next((int(sp["font_index"]) for sp in specs if "font_index" in sp and not sp.get("font_path")), base[1])
    return (base[0], idx if base[0] else 0)


def ffprobe_duration(path: str) -> float:
    res = run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        capture=True,
    )
    return float(res.stdout.strip())


def ensure_cut_audio(cut: dict, voice: str, work_dir: str) -> str:
    cid = cut["id"]
    out_wav = os.path.join(work_dir, f"nar_{cid:02d}.wav")
    if cut.get("audio_wav") and os.path.isfile(cut["audio_wav"]):
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", cut["audio_wav"],
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_f32le", out_wav,
            ]
        )
        return out_wav

    raw_reading = (cut.get("reading") or cut.get("telop") or "").replace("。", "、").replace("\n", "、").strip()
    # Neural日本語TTSは単語間スペースがあると区切りがブツ切り・カタコト化するため除去し、頻出誤読語（支度→したく等）を事前置換する
    reading = apply_tts_pronunciation_fixes(re.sub(r"[ 　]+", "", raw_reading))
    if not reading:
        raise ValueError(f"Cut {cid}: reading または audio_wav が必要です。")
    if not shutil.which("edge-tts"):
        raise RuntimeError("edge-tts が見つかりません。pip install edge-tts を実行するか audio_wav を渡してください。")

    tmp_mp3 = os.path.join(work_dir, f"nar_{cid:02d}.mp3")
    run(["edge-tts", "--voice", voice, "--text", reading, "--write-media", tmp_mp3])
    run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", tmp_mp3,
            "-af", "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,areverse",
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_f32le", out_wav,
        ]
    )
    return out_wav


KINSOKU_HEAD = set("っゃゅょぁぃぅぇぉッャュョァィゥェォー、。！？!?」』）)].,・…")
PARTICLES = ("から", "まで", "より", "けど", "のに", "ので", "って", "には", "では", "とは", "は", "が", "を", "に", "で", "と", "へ", "の", "も", "、", "。", "！", "？")


def _char_class(ch: str) -> str:
    code = ord(ch)
    if 0x4E00 <= code <= 0x9FFF:
        return "kanji"
    if 0x30A0 <= code <= 0x30FF or ch == "ー":
        return "kata"
    if 0x3040 <= code <= 0x309F:
        return "hira"
    if ch.isascii() and ch.isalnum():
        return "alnum"
    return "other"


def _find_best_break(text: str, draw, font, stroke_w: int, max_width: int) -> int:
    """単語分断・禁則違反・孤立文字(1〜2文字)を避けて自然な文節切れ目を選ぶ"""
    n = len(text)
    # まずmax_widthに収まる最大インデックスを調べる
    max_fit = 0
    for i in range(1, n + 1):
        bbox = draw.textbbox((0, 0), text[:i], font=font, stroke_width=stroke_w)
        if (bbox[2] - bbox[0]) <= max_width:
            max_fit = i
        else:
            break
    if max_fit >= n:
        return n
    if max_fit <= 2:
        return max(1, max_fit)

    # 残り部分も1行に収まりやすいよう、理想的な分割位置（中央寄り）を目標にする
    target = max(3, min(max_fit, round(n / 2)))
    best_idx = None
    best_score = -10**9

    for i in range(2, max_fit + 1):
        left = text[:i]
        right = text[i:]
        if not right:
            continue
        # 行頭禁則文字が次行の先頭に来る位置は強く避ける
        if right[0] in KINSOKU_HEAD:
            continue

        score = 0.0
        # 1) 読点・句点・感嘆符・スペースの直後は最優先
        if left[-1] in "、。！？!? 　":
            score += 100
        # 2) 助詞・接続語の直後
        elif any(left.endswith(p) for p in PARTICLES):
            score += 65
        # 3) 文字種の切れ目（例: 漢字/カタカナ/英数字 -> ひらがな、または逆）
        elif _char_class(left[-1]) != _char_class(right[0]):
            # ただし「数字＋助数詞(7つ/1個)」や「漢字＋送り仮名(言わ/れた)」の分断は減点
            if _char_class(left[-1]) == "alnum" and _char_class(right[0]) == "hira":
                score -= 20
            elif _char_class(left[-1]) == "kanji" and _char_class(right[0]) == "hira":
                score += 5
            else:
                score += 40
        else:
            # 同じ文字種（特にカタカナ・漢字・英数字の単語途中）は強く減点
            if _char_class(left[-1]) in ("kata", "kanji", "alnum"):
                score -= 60
            else:
                score -= 10

        # 4) 孤立文字（左または右が1〜2文字だけ）を強く減点
        if len(right) <= 2 or len(left) <= 2:
            score -= 80
        # 5) 左右バランス（中央に近いほど読みやすい）
        score -= abs(i - target) * 6.0

        if score > best_score:
            best_score = score
            best_idx = i

    return best_idx if best_idx is not None else max_fit


def wrap_japanese_telop(text: str, draw, font, stroke_w: int, max_width: int) -> list[str]:
    """明示的な \n を尊重しつつ、幅超過時のみ日本語の文節・バランスで改行する"""
    raw_lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    wrapped: list[str] = []
    for ln in raw_lines:
        cur = ln
        while cur:
            bbox = draw.textbbox((0, 0), cur, font=font, stroke_width=stroke_w)
            if (bbox[2] - bbox[0]) <= max_width:
                wrapped.append(cur)
                break
            idx = _find_best_break(cur, draw, font, stroke_w, max_width)
            if idx <= 0 or idx >= len(cur):
                wrapped.append(cur)
                break
            wrapped.append(cur[:idx].rstrip(" 　"))
            cur = cur[idx:].lstrip(" 　")
    return wrapped


COLOR_TAG_MAP = {
    "yellow": (255, 228, 72),
    "gold": (255, 214, 70),
    "pink": (255, 130, 165),
    "coral": (255, 118, 92),
    "cyan": (110, 232, 255),
    "white": (255, 255, 255),
}
INLINE_TAG_RE = re.compile(r"\{\{(yellow|gold|pink|coral|cyan|white):([^{}]+)\}\}")


def strip_color_tags(text: str) -> str:
    return INLINE_TAG_RE.sub(r"\2", text or "")


def parse_color_runs(line: str, default_rgb: tuple[int, int, int]) -> list[tuple[str, tuple[int, int, int]]]:
    runs: list[tuple[str, tuple[int, int, int]]] = []
    pos = 0
    for m in INLINE_TAG_RE.finditer(line):
        if m.start() > pos:
            runs.append((line[pos:m.start()], default_rgb))
        col_name = m.group(1)
        runs.append((m.group(2), COLOR_TAG_MAP.get(col_name, default_rgb)))
        pos = m.end()
    if pos < len(line):
        runs.append((line[pos:], default_rgb))
    return runs or [(line, default_rgb)]


def _draw_telop_line(
    canvas: Image.Image,
    raw_ln: str,
    plain_ln: str,
    x: int,
    y: int,
    font,
    fill_rgb: tuple[int, int, int],
    stroke_w: int,
    has_tags: bool,
    telop_style: str = "gothic_stroke",
) -> None:
    if telop_style == "price_gold" or telop_style.startswith("grad_"):
        # グラデ文字（価格の金・成分見出しの色分け用）。行内の色タグは無視して1色系で描く
        key = "gold" if telop_style == "price_gold" else telop_style[5:]
        colors = PALETTE_COLORS.get(key, PALETTE_COLORS["gold"])
        _draw_gradient_text(canvas, (x, y), plain_ln, font, colors, max(6, stroke_w))
        return
    if telop_style == "mincho_shadow":
        # 柔らかい多層ドロップシャドウ＋繊細な暗め縁取り（SAKIYOMI系モダン明朝スタイル）
        # 明るい商品・肌の上でも読めるよう、広めの柔らかい影＋締まった近接影＋やや太めの暗い縁を重ねる
        shadow_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow_layer)
        soft_sw = max(4, int(round(stroke_w * 0.6)))
        sdraw.text((x + 3, y + 5), plain_ln, font=font, fill=(0, 0, 0, 230), stroke_width=soft_sw, stroke_fill=(0, 0, 0, 210))
        canvas.alpha_composite(shadow_layer.filter(ImageFilter.GaussianBlur(radius=max(6, stroke_w))))
        tight = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(tight).text((x + 2, y + 3), plain_ln, font=font, fill=(0, 0, 0, 200), stroke_width=2, stroke_fill=(0, 0, 0, 180))
        canvas.alpha_composite(tight.filter(ImageFilter.GaussianBlur(radius=2)))

        draw = ImageDraw.Draw(canvas)
        thin_sw = max(3, int(round(stroke_w * 0.38)))
        if not has_tags:
            draw.text((x, y), plain_ln, font=font, fill=(*fill_rgb, 255), stroke_width=thin_sw, stroke_fill=(16, 18, 22, 235))
        else:
            runs = parse_color_runs(raw_ln, fill_rgb)
            prefix = ""
            for seg, seg_rgb in runs:
                pref_w = int(draw.textlength(prefix, font=font)) if prefix else 0
                sx = x + pref_w
                draw.text((sx, y), seg, font=font, fill=(*seg_rgb, 255), stroke_width=thin_sw, stroke_fill=(16, 18, 22, 235))
                prefix += seg
    else:
        draw = ImageDraw.Draw(canvas)
        if not has_tags:
            draw.text((x + 3, y + 3), plain_ln, font=font, fill=(0, 0, 0, 190), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 190))
            draw.text((x, y), plain_ln, font=font, fill=(*fill_rgb, 255), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 255))
        else:
            runs = parse_color_runs(raw_ln, fill_rgb)
            prefix = ""
            for seg, seg_rgb in runs:
                pref_w = int(draw.textlength(prefix, font=font)) if prefix else 0
                sx = x + pref_w
                draw.text((sx + 3, y + 3), seg, font=font, fill=(0, 0, 0, 190), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 190))
                draw.text((sx, y), seg, font=font, fill=(*seg_rgb, 255), stroke_width=stroke_w, stroke_fill=(0, 0, 0, 255))
                prefix += seg


def render_telop_png(
    text: str,
    font_path: str,
    out_png: str,
    pos_y: int | str | None = "center",
    font_size: int = 60,
    fill_rgb: tuple[int, int, int] = (255, 255, 255),
    max_width: int = 720,
    font_index: int = 0,
    telop_style: str = "gothic_stroke",
    telop_angle: float = 0.0,
    line_scales: list[float] | None = None,
    split_lines_prefix: str | None = None,
) -> dict:
    """1080x1920 透明PNGにテロップを描画し、実測幅(px)・改行品質・安全領域収まりを返す。
    {{yellow:...}}等のインライン色強調、明朝ソフトシャドウ、斜め角度、行別サイズ強弱、行別時間差レイヤー出力に対応。"""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    base_font = ImageFont.truetype(font_path, font_size, index=font_index)
    base_stroke_w = max(8, int(round(font_size * 0.14)))
    line_gap = 18 if telop_style == "mincho_shadow" else 14

    has_tags = bool(INLINE_TAG_RE.search(text or ""))
    if telop_style == "price" and not line_scales and len([ln for ln in (text or "").splitlines() if ln.strip()]) >= 2:
        line_scales = [0.62] * (len([ln for ln in text.splitlines() if ln.strip()]) - 1) + [1.9]
    if has_tags or line_scales or abs(telop_angle) > 0.1:
        raw_lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
        wrapped_raw = raw_lines
        wrapped = [strip_color_tags(ln) for ln in raw_lines]
    else:
        wrapped = wrap_japanese_telop(text, draw, base_font, base_stroke_w, max_width)
        wrapped_raw = wrapped

    # 画面幅安全マージン（大きい斜め強調時は左右各80px以上残る920pxまで許容し自動縮小）
    safe_max_w = 900 if (telop_style == "mincho_shadow" or line_scales or abs(telop_angle) > 0.1) else max_width

    line_metrics = []
    max_measured_w = 0
    total_h = 0
    for idx_l, (raw_ln, plain_ln) in enumerate(zip(wrapped_raw, wrapped)):
        sc = float(line_scales[idx_l]) if (line_scales and idx_l < len(line_scales)) else 1.0
        l_size = max(32, int(round(font_size * sc)))
        l_font = ImageFont.truetype(font_path, l_size, index=font_index)
        l_sw = max(5, int(round(l_size * 0.125)))
        bbox = draw.textbbox((0, 0), plain_ln, font=l_font, stroke_width=l_sw)
        tw = bbox[2] - bbox[0]
        # はみ出し防止の自動フィット
        if tw > safe_max_w and tw > 0:
            l_size = max(30, int(l_size * (safe_max_w / tw)))
            l_font = ImageFont.truetype(font_path, l_size, index=font_index)
            l_sw = max(5, int(round(l_size * 0.125)))
            bbox = draw.textbbox((0, 0), plain_ln, font=l_font, stroke_width=l_sw)
            tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        max_measured_w = max(max_measured_w, tw)
        line_metrics.append((raw_ln, plain_ln, tw, th, l_font, l_sw))
        total_h += th + (line_gap if idx_l > 0 else 0)

    if pos_y is None or (isinstance(pos_y, str) and pos_y.strip().lower() == "center"):
        y_start = int((1920 - total_h) / 2)
    else:
        y_start = int(pos_y)

    pivot_y = y_start + total_h / 2.0
    line_pngs: list[str] = []

    def _line_style(i: int) -> str:
        # price: 最終行だけ金グラデの大きい価格、それ以外は白＋黒縁の「○○円から」等
        if telop_style == "price":
            return "price_gold" if i == len(line_metrics) - 1 else "gothic_stroke"
        return telop_style

    y = y_start
    for idx_l, (raw_ln, plain_ln, tw, th, l_font, l_sw) in enumerate(line_metrics):
        x = int((1080 - tw) / 2)
        _draw_telop_line(img, raw_ln, plain_ln, x, y, l_font, fill_rgb, l_sw, has_tags, telop_style=_line_style(idx_l))
        if split_lines_prefix:
            l_img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            _draw_telop_line(l_img, raw_ln, plain_ln, x, y, l_font, fill_rgb, l_sw, has_tags, telop_style=_line_style(idx_l))
            if abs(telop_angle) > 0.1:
                l_img = l_img.rotate(-telop_angle, resample=Image.Resampling.BICUBIC, center=(540, pivot_y))
            lp = f"{split_lines_prefix}_l{idx_l}.png"
            l_img.save(lp, "PNG")
            line_pngs.append(lp)
        y += th + line_gap

    if abs(telop_angle) > 0.1:
        img = img.rotate(-telop_angle, resample=Image.Resampling.BICUBIC, center=(540, pivot_y))

    y_end = y - line_gap if line_metrics else y_start
    img.save(out_png, "PNG")

    # 改行・表記品質の機械チェック
    break_issues = []
    if len(wrapped) >= 3:
        break_issues.append(f"3行以上（{len(wrapped)}行）になっています。1カット2行以内に収めてください")
    if len(wrapped) >= 2 and len(wrapped[-1]) <= 2:
        break_issues.append(f"最終行が孤立文字（'{wrapped[-1]}'）です。句読点を打つ位置で改行を調整してください")
    for idx_l, ln in enumerate(wrapped):
        if "、" in ln or "。" in ln:
            break_issues.append(f"{idx_l+1}行目に句読点（、。）が含まれています。テロップは句読点なしにし、改行位置で区切ってください")
        if idx_l > 0 and ln and ln[0] in KINSOKU_HEAD:
            break_issues.append(f"{idx_l+1}行目の先頭が禁則文字（'{ln[0]}'）です")

    return {
        "lines": wrapped,
        "max_width_px": max_measured_w,
        "y_start": y_start,
        "y_end": y_end,
        "within_x180_900": max_measured_w <= safe_max_w,
        "above_y1500": y_end <= 1500,
        "break_issues": break_issues,
        "line_pngs": line_pngs,
    }


# ---------------------------------------------------------------------------
# 演出パレット（Pillowで出入りのフレーム列を作り、ffmpegで重ねる）
# 参考動画を丸写しせず、ビートの役割ごとに選んで使うための部品群。
# ---------------------------------------------------------------------------

ANIM_FPS = 30
PALETTE_TELOP_ANIMS = {"pop", "streak", "wipe", "glint", "rise", "blur_in"}
PALETTE_COLORS = {
    "pink": ((255, 196, 222), (255, 92, 150), (150, 20, 70)),
    "cyan": ((214, 250, 255), (60, 196, 236), (10, 80, 120)),
    "orange": ((255, 236, 170), (255, 140, 40), (120, 50, 10)),
    "gold": ((255, 248, 196), (246, 180, 40), (92, 52, 12)),
    "yellow": ((255, 255, 214), (255, 222, 60), (100, 70, 0)),
    "red": ((255, 214, 196), (236, 52, 40), (110, 10, 10)),
    "white": ((255, 255, 255), (226, 230, 236), (20, 22, 26)),
}

try:
    import numpy as _np
    HAS_NP = True
except Exception:
    HAS_NP = False


def _ease_out(p: float) -> float:
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def _load_font(path: str, size: int, index: int = 0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception:
        return ImageFont.truetype(path, size)


def _draw_gradient_text(
    canvas: Image.Image,
    xy: tuple[int, int],
    text: str,
    font,
    colors: tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]],
    stroke_w: int,
    inner_stroke_rgb: tuple[int, int, int] | None = (255, 255, 255),
    glow: bool = True,
) -> None:
    """上明るめ→下濃いめのグラデ文字＋白の内縁＋濃色の外縁＋柔らかいグロー（見出し・価格用）"""
    top_rgb, base_rgb, outline_rgb = colors
    x, y = xy
    if glow:
        g = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text((x, y), text, font=font, fill=(*base_rgb, 200), stroke_width=stroke_w + 8, stroke_fill=(*base_rgb, 170))
        canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(radius=max(6, stroke_w))))
    d = ImageDraw.Draw(canvas)
    d.text((x + 2, y + 4), text, font=font, fill=(*outline_rgb, 255), stroke_width=stroke_w, stroke_fill=(*outline_rgb, 255))
    if inner_stroke_rgb:
        d.text((x, y), text, font=font, fill=(*inner_stroke_rgb, 255), stroke_width=max(2, stroke_w // 2), stroke_fill=(*inner_stroke_rgb, 255))
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
    bbox = mask.getbbox()
    if not bbox:
        return
    h = max(1, bbox[3] - bbox[1])
    grad = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for yy in range(bbox[1], bbox[3] + 1):
        p = (yy - bbox[1]) / h
        p2 = min(1.0, p * 1.6)
        col = tuple(int(top_rgb[k] * (1 - p2) + base_rgb[k] * p2) for k in range(3))
        gd.line([(bbox[0], yy), (bbox[2], yy)], fill=(*col, 255))
    canvas.paste(grad, (0, 0), mask)


def _text_width(font, text: str, stroke_w: int) -> int:
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    b = d.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    return b[2] - b[0]


def _fit_font(font_path: str, text: str, size: int, max_w: int, stroke_ratio: float, index: int = 0):
    f = _load_font(font_path, size, index)
    sw = max(3, int(round(size * stroke_ratio)))
    w = _text_width(f, text, sw)
    if w > max_w and w > 0:
        size = max(28, int(size * max_w / w))
        f = _load_font(font_path, size, index)
        sw = max(3, int(round(size * stroke_ratio)))
    return f, sw, size


def render_headline_png(hl: dict, font_path: str, out_png: str, font_index: int = 0) -> dict:
    """画面上部に出し続ける見出しブロック（キャッチ＋補足＋小補足）を描く。
    hl = {"text": "ナイアシンアミド配合", "color": "cyan", "sub": "高保湿！ベタつかない", "sub2": "...", "y": 150}"""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    y = int(hl.get("y", 150))
    colors = PALETTE_COLORS.get(str(hl.get("color", "orange")), PALETTE_COLORS["orange"])
    lines_out = []
    text = strip_color_tags(str(hl.get("text") or "")).strip()
    if text:
        f, sw, sz = _fit_font(font_path, text, int(hl.get("size", 112)), 980, 0.11, font_index)
        tw = _text_width(f, text, sw)
        _draw_gradient_text(img, (int((1080 - tw) / 2), y), text, f, colors, sw)
        y += int(sz * 1.18) + 6
        lines_out.append(text)
    for key, size, ratio in (("sub", 60, 0.13), ("sub2", 44, 0.14)):
        s = strip_color_tags(str(hl.get(key) or "")).strip()
        if not s:
            continue
        f, sw, sz = _fit_font(font_path, s, int(hl.get(f"{key}_size", size)), 960, ratio, font_index)
        tw = _text_width(f, s, sw)
        x = int((1080 - tw) / 2)
        sub_rgb = PALETTE_COLORS.get(str(hl.get(f"{key}_color", "")), None)
        d = ImageDraw.Draw(img)
        fill = sub_rgb[1] if sub_rgb else (255, 255, 255)
        d.text((x + 2, y + 3), s, font=f, fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
        d.text((x, y), s, font=f, fill=(*fill, 255), stroke_width=sw, stroke_fill=(20, 20, 24, 255))
        y += int(sz * 1.2) + 4
        lines_out.append(s)
    img.save(out_png, "PNG")
    return {"lines": lines_out, "y_end": y, "overlaps_center_telop": y > 760}


def render_caption_png(text: str, font_path: str, out_png: str, y: int = 1290, size: int = 38, font_index: int = 0) -> dict:
    """画面下の小さなナレーション字幕（最大2行、TikTok下部UIより上）"""
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = _load_font(font_path, size, font_index)
    sw = max(3, int(round(size * 0.14)))
    lines = wrap_japanese_telop(strip_color_tags(text), d, f, sw, 900)
    yy = y
    for ln in lines:
        tw = _text_width(f, ln, sw)
        d.text((int((1080 - tw) / 2), yy), ln, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(12, 12, 14, 255))
        yy += int(size * 1.3)
    img.save(out_png, "PNG")
    issues = []
    if len(lines) > 2:
        issues.append(f"字幕が{len(lines)}行です（2行以内）")
    if yy > 1420:
        issues.append(f"字幕下端 y={yy} が下部UI（y≈1430〜）に掛かります")
    return {"lines": lines, "y_end": yy, "issues": issues}


def render_card_png(card: dict, out_png: str) -> dict:
    """スクショや実績画像を角丸カード化して胸元に浮かせる（白縁・影・わずかな傾き・任意の丸囲み）"""
    src = Image.open(card["image"]).convert("RGBA")
    width = int(card.get("width", 860))
    scale = width / src.width
    h = int(src.height * scale)
    max_h = int(card.get("max_height", 900))
    if h > max_h:
        crop_top = int(card.get("crop_top_ratio", 0.0) * src.height)
        src = src.crop((0, crop_top, src.width, min(src.height, crop_top + int(max_h / scale))))
        h = int(src.height * scale)
    im = src.resize((width, h), Image.Resampling.LANCZOS)
    radius = int(card.get("radius", 30))
    border = int(card.get("border", 6))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
    framed = Image.new("RGBA", (im.width + border * 2, im.height + border * 2), (0, 0, 0, 0))
    ImageDraw.Draw(framed).rounded_rectangle((0, 0, framed.width - 1, framed.height - 1), radius=radius + border, fill=(255, 255, 255, 235))
    framed.paste(im, (border, border), mask)
    ring = card.get("ring")
    if ring:
        rd = ImageDraw.Draw(framed)
        ring_color = str(ring.get("color", "yellow"))
        if ring_color not in {"yellow", "white", "gold"}:
            ring_color = "yellow"  # 赤い囲み・矢印はOSで使わない。黄・白・金だけ許可
        rc = PALETTE_COLORS[ring_color][1]
        rx, ry = border + ring["x"] * im.width, border + ring["y"] * im.height
        rw, rh = ring["w"] * im.width, ring["h"] * im.height
        rd.ellipse((rx, ry, rx + rw, ry + rh), outline=(*rc, 255), width=int(ring.get("stroke", 9)))
    tilt = float(card.get("tilt", 0.0))
    if abs(tilt) > 0.05:
        framed = framed.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
    canvas = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    shadow = Image.new("RGBA", framed.size, (0, 0, 0, 0))
    shadow.putalpha(framed.getchannel("A").point(lambda a: int(a * 0.55)))
    cx = int((1080 - framed.width) / 2) + int(card.get("x_offset", 0))
    cy = int(card.get("y", 640))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(radius=18)), (cx + 6, cy + 18))
    canvas.alpha_composite(framed, (cx, cy))
    canvas.save(out_png, "PNG")
    replaced = bool(ring) and str(ring.get("color", "yellow")) not in {"yellow", "white", "gold"}
    return {"x": cx, "y": cy, "w": framed.width, "h": framed.height, "y_end": cy + framed.height, "ring_color_replaced": replaced}


def _hmotion_blur(im: Image.Image, length: int) -> Image.Image:
    """横方向の流し（残像）。numpyがあれば平均シフト、無ければ近似ぼかし"""
    if length <= 1:
        return im
    if HAS_NP:
        a = _np.asarray(im).astype(_np.float32)
        a[..., :3] *= a[..., 3:4] / 255.0
        acc = _np.zeros_like(a)
        k = max(2, min(14, length // 6))
        for i in range(k):
            sh = int(round(-length / 2 + length * i / (k - 1)))
            acc += _np.roll(a, sh, axis=1)
        acc /= k
        alpha = acc[..., 3:4]
        rgb = _np.where(alpha > 0, acc[..., :3] * 255.0 / _np.maximum(alpha, 1e-3), 0)
        out = _np.concatenate([_np.clip(rgb, 0, 255), _np.clip(alpha, 0, 255)], axis=-1).astype(_np.uint8)
        return Image.fromarray(out, "RGBA")
    return im.filter(ImageFilter.BoxBlur(max(1, length // 4)))


def make_anim_frames(final_png: str, kind: str, out_prefix: str, reverse: bool = False) -> tuple[str, int, float]:
    """最終状態の1080x1920 PNGから出入りのフレーム列を作る。戻り値: (パターン, 枚数, 秒数)
    kind: pop / streak / wipe / glint / rise / blur_in"""
    base = Image.open(final_png).convert("RGBA")
    bbox = base.getbbox()
    if not bbox:
        return ("", 0, 0.0)
    pad = 160
    bx0, by0 = max(0, bbox[0] - pad), max(0, bbox[1] - pad)
    bx1, by1 = min(1080, bbox[2] + pad), min(1920, bbox[3] + pad)
    crop = base.crop((bx0, by0, bx1, by1))
    cw, ch = crop.size
    n = {"pop": 5, "streak": 4, "wipe": 11, "glint": 13, "rise": 6, "blur_in": 5}.get(kind, 5)
    frames = []
    for i in range(n):
        p = (i + 1) / (n + 1)
        e = _ease_out(p)
        layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        if kind == "pop":
            s = 1.18 - 0.18 * e
            im = crop.resize((max(2, int(cw * s)), max(2, int(ch * s))), Image.Resampling.BICUBIC)
            layer.paste(im, ((cw - im.width) // 2, (ch - im.height) // 2), im)
            layer.putalpha(layer.getchannel("A").point(lambda a, e=e: int(a * min(1.0, 0.35 + e))))
        elif kind == "streak":
            dx = int(-140 * (1 - e))
            im = _hmotion_blur(crop, int(120 * (1 - e)))
            layer.paste(im, (dx, 0), im)
            layer.putalpha(layer.getchannel("A").point(lambda a, e=e: int(a * min(1.0, 0.5 + e))))
        elif kind in {"wipe", "glint"}:
            edge = int((bbox[0] - bx0) + (bbox[2] - bbox[0]) * e)
            soft = 46
            m = Image.new("L", (cw, ch), 0)
            md = ImageDraw.Draw(m)
            md.rectangle((0, 0, max(0, edge - soft), ch), fill=255)
            for k in range(soft):
                md.line([(edge - soft + k, 0), (edge - soft + k, ch)], fill=int(255 * (1 - k / soft)))
            a = Image.composite(crop, layer, m)
            layer = a
            if kind == "glint":
                band = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
                ImageDraw.Draw(band).rectangle((edge - 26, 0, edge + 6, ch), fill=(255, 255, 255, 210))
                band = band.filter(ImageFilter.GaussianBlur(radius=10))
                txt_a = crop.getchannel("A").point(lambda v: 255 if v > 40 else 0)
                band.putalpha(Image.composite(band.getchannel("A"), Image.new("L", (cw, ch), 0), txt_a))
                layer.alpha_composite(band)
        elif kind == "rise":
            dy = int(46 * (1 - e))
            layer.paste(crop, (0, dy), crop)
            layer.putalpha(layer.getchannel("A").point(lambda a, e=e: int(a * e)))
        elif kind == "blur_in":
            layer = crop.filter(ImageFilter.GaussianBlur(radius=14 * (1 - e)))
            layer.putalpha(layer.getchannel("A").point(lambda a, e=e: int(a * min(1.0, 0.3 + e))))
        else:
            layer = crop
        full = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        full.paste(layer, (bx0, by0), layer)
        frames.append(full)
    if reverse:
        frames = frames[::-1]
    for i, fr in enumerate(frames):
        fr.save(f"{out_prefix}_{i:03d}.png", "PNG")
    return (f"{out_prefix}_%03d.png", n, n / ANIM_FPS)


class _Layers:
    """overlay連結の小さなビルダー（入力番号とラベルを管理）"""

    def __init__(self, cmd: list[str], fc_parts: list[str], cur_label: str, next_idx: int, dur: float):
        self.cmd, self.fc, self.cur, self.idx, self.dur = cmd, fc_parts, cur_label, next_idx, dur

    def _ov(self, src_label: str, enable: str | None, extra: str = "") -> None:
        out = f"[L{self.idx}]"
        en = f":enable='{enable}'" if enable else ""
        self.fc.append(f"{self.cur}{src_label}overlay=0:0:eof_action=pass{en}{extra}{out}")
        self.cur = out
        self.idx += 1

    def static(self, png: str, start: float = 0.0, end: float | None = None) -> None:
        self.cmd += ["-loop", "1", "-t", f"{self.dur:.4f}", "-i", png]
        end = self.dur if end is None else end
        self._ov(f"[{self.idx}:v]", f"between(t,{start:.3f},{end:.3f})")

    def seq(self, pattern: str, start: float) -> None:
        self.cmd += ["-framerate", str(ANIM_FPS), "-i", pattern]
        lbl = f"[sq{self.idx}]"
        self.fc.append(f"[{self.idx}:v]format=rgba,setpts=PTS+{start:.3f}/TB{lbl}")
        self._ov(lbl, None)

    def animated(self, png: str, anim_in: str, work_prefix: str, start: float = 0.0, anim_out: str = "none") -> None:
        """入り（Pillowフレーム列）→静止→出（逆再生フレーム列）の3区間で重ねる"""
        t_in = 0.0
        if anim_in and anim_in != "none":
            pat, n, t_in = make_anim_frames(png, anim_in, f"{work_prefix}_in")
            if n:
                self.seq(pat, start)
        t_out = 0.0
        out_pat = ""
        if anim_out and anim_out != "none":
            out_pat, n_out, t_out = make_anim_frames(png, "streak" if anim_out == "streak" else "blur_in", f"{work_prefix}_out", reverse=True)
            if not n_out:
                t_out = 0.0
        hold_end = max(start + t_in + 0.05, self.dur - t_out)
        self.static(png, start + t_in, hold_end)
        if t_out > 0:
            self.seq(out_pat, hold_end)


def render_telop_avoiding_card(card_box: dict | None, text: str, font_path: str, out_png: str, **kw) -> dict:
    """中央テロップが浮かせカードに重なる時だけ、カードの上（余白が無ければ下）へずらして描き直す"""
    info = render_telop_png(text, font_path, out_png, **kw)
    pos = kw.get("pos_y", "center")
    if not card_box or not (pos is None or (isinstance(pos, str) and pos.strip().lower() == "center")):
        return info
    top, bottom = card_box["y"] - 20, card_box["y_end"] + 20
    if info["y_end"] < top or info["y_start"] > bottom:
        return info
    h = info["y_end"] - info["y_start"]
    above = card_box["y"] - h - 36
    new_y = above if above >= 240 else card_box["y_end"] + 36
    for lp in info.get("line_pngs", []):
        try:
            os.remove(lp)
        except OSError:
            pass
    kw = {**kw, "pos_y": int(new_y)}
    info = render_telop_png(text, font_path, out_png, **kw)
    info["moved_for_card"] = "above" if new_y == above else "below"
    return info


def escape_drawtext_path(p: str) -> str:
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def measure_ebur128(mp4_path: str) -> dict:
    res = subprocess.run(
        ["ffmpeg", "-i", mp4_path, "-af", "ebur128=peak=true", "-f", "null", "-"],
        text=True,
        capture_output=True,
    )
    txt = res.stderr
    i_match = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", txt)
    p_match = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", txt)
    return {
        "integrated_lufs": float(i_match[-1]) if i_match else None,
        "true_peak_dbfs": float(p_match[-1]) if p_match else None,
    }


def measure_scdet_shots(mp4_path: str, total_dur: float) -> dict:
    res = subprocess.run(
        ["ffmpeg", "-i", mp4_path, "-vf", "scdet=threshold=7", "-an", "-f", "null", "-"],
        text=True,
        capture_output=True,
    )
    cuts = [float(x) for x in re.findall(r"lavfi\.scd\.time:\s*([\d\.]+)", res.stderr)]
    pts = [0.0] + [c for c in cuts if 0.08 < c < total_dur - 0.08] + [total_dur]
    intervals = [round(pts[i + 1] - pts[i], 2) for i in range(len(pts) - 1)]
    over_1_85 = [
        {"start": round(pts[i], 2), "end": round(pts[i + 1], 2), "sec": intervals[i]}
        for i in range(len(intervals))
        if intervals[i] > 1.85
    ]
    return {
        "detected_shot_count": len(intervals),
        "scdet_max_shot_sec": max(intervals) if intervals else round(total_dur, 2),
        "shots_over_1_85s": over_1_85,
    }


def render_builtin_cta_arrow_png(out_png: str) -> str:
    """TikTok Shop左下の商品リンク(y=1430〜1530)の直上(矢先 x≈84, y≈1416)を正確に指す白太矢印PNGを内部生成する"""
    if not HAS_PIL:
        return ""
    S = 2
    W, H = 190 * S, 190 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Diagonal shaft from top-right (152, 28) down-left to head tip (34, 168)
    pts_poly = [
        (134 * S, 24 * S),
        (164 * S, 54 * S),
        (88 * S, 130 * S),
        (114 * S, 156 * S),
        (30 * S, 172 * S),
        (46 * S, 88 * S),
        (72 * S, 114 * S),
    ]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 3 * S, y + 5 * S) for x, y in pts_poly], fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(radius=6 * S)))

    d = ImageDraw.Draw(im)
    d.polygon(pts_poly, fill=(255, 255, 255, 255), outline=(16, 18, 24, 255))
    # Reinforce crisp dark outline
    for k in range(len(pts_poly)):
        p1 = pts_poly[k]
        p2 = pts_poly[(k + 1) % len(pts_poly)]
        d.line([p1, p2], fill=(16, 18, 24, 255), width=5 * S)
    im = im.resize((W // S, H // S), Image.Resampling.LANCZOS)
    im.save(out_png)
    return out_png


ALLOWED_VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}

_PHARMA_NG_RE = re.compile(
    r"治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|"
    r"ニキビが治|毛穴が消|絶対|必ず|100%|１００％|誰でも|一晩で"
)
_DEFENSIVE_DISCLAIMER_RE = re.compile(r"個人の感想です|個人差があります")
_SPEC_RECITATION_RE = re.compile(
    r"(整肌|保湿|美容|有効|配合|植物|天然)成分\s*[0-9０-９一二三四五六七八九十]+\s*(種|種類|つ|個)|"
    r"[0-9０-９一二三四五六七八九十]+\s*(つの|種の|種類|項目)?\s*フリー(処方)?|"
    r"[0-9０-９一二三四五六七八九十]+\s*無添加|"
    r"(香料|着色料|アルコール|パラベン|鉱物油|界面活性剤)など\s*[0-9０-９]|"
    r"特許(取得|構造|技術).{0,10}(配合|採用)|独自開発の.{0,10}処方"
)
_WEAK_HOOK_RE = re.compile(
    r"^(この|これ|ちょっと|まず|今日は|見て).{0,16}(ちょっと見て|見てみて|見て[。！!？?\s]*$|開けてみ|使ってみ|紹介し|レビューし)"
)
_ACTION_NARRATION_RE = re.compile(
    r"キャップを外して|箱を開けて|箱から出して|スポイトから落ちる|手に出して伸ばすと.{0,12}(広がる|伸びる)"
)
_AI_CLICHE_ENDING_RE = re.compile(
    r"((処方|設計|仕様|構造|成分|タイプ|特徴|理由|魅力)なの|(広がるの|なじむの|伸びるの|使えるの|できるの|落ちるの|切れるの|入るの|すごいの|助かるの|てみたの|ってみたの)|じゃん)[。！!\s]*$"
)
_BROCHURE_ADDON_RE = re.compile(
    r"なのも.{0,12}(理由|ポイント|魅力|特徴|嬉しい)|(夜にも|朝にも|外出先にも)(入れやすく|使いやすく|使えて)|さらに.{0,16}(配合|搭載|採用)|兼ね備え"
)
_DUAL_SCENE_MORNING_RE = re.compile(r"朝.{0,8}(メイク|支度)|メイク前")
_DUAL_SCENE_NIGHT_ADDON_RE = re.compile(r"(無臭|香り).{0,14}夜|夜にも|朝も夜も|朝晩どっちも")
_PAST_COMPLAINT_RE = re.compile(r"(前使ってた|前のは|前のやつ|前の美容液|前のアイテム|今までは|使う前は).{0,28}(ペタ|ベタ|乾く|待っ|焦っ|重く|嫌|ダメ|無理|絡ま|面倒)")
_VALID_CLIP_ROLES = {"broll", "demo", "label", "pack"}


def validate_visual_role_alignment(plan: dict) -> None:
    """映像の役割タグ（broll/demo/label/pack）と台詞の意味・ネタバレ時刻・B-roll混入・隣接未切替をレンダリング前に強制検査する"""
    cuts = plan.get("cuts") or []
    meta = plan.get("_meta") or {}
    speed = float(plan.get("speed", 1.2))
    chars_per_sec = 6.8 * (speed / 1.2)
    prod_kw = str(meta.get("product") or "").strip()
    errors: list[str] = []

    flat: list[dict] = []
    t_walk = 0.0
    first_prod_t: float | None = None
    for i, c in enumerate(cuts):
        cid = c.get("id", i + 1)
        raw_clips = c.get("clips")
        sub_clips = list(raw_clips) if isinstance(raw_clips, list) and raw_clips else [c]
        reading = str(c.get("reading") or "")
        telop = str(c.get("telop") or "")
        if first_prod_t is None and prod_kw and (prod_kw in reading or prod_kw in telop):
            first_prod_t = round(t_walk, 2)
        read_clean = re.sub(r"[、。！？!?\s　]", "", reading or telop)
        est_d = max(0.55, round(len(read_clean) / max(1.0, chars_per_sec) + 0.12, 2))
        weights = [max(0.05, float(sc.get("weight", 1.0))) for sc in sub_clips]
        w_sum = sum(weights)
        is_past = bool(_PAST_COMPLAINT_RE.search(reading))
        for s_idx, (sc, w) in enumerate(zip(sub_clips, weights), start=1):
            lbl = f"Cut {cid}.{s_idx}" if len(sub_clips) > 1 else f"Cut {cid}"
            role = str(sc.get("role") or c.get("role") or "").strip().lower()
            src = str(sc.get("source") or "")
            if role not in _VALID_CLIP_ROLES:
                errors.append(
                    f"{lbl}: クリップに role タグ（broll / demo / label / pack）が未設定です（現在: '{role or 'なし'}）。"
                )
            sc_dur = round(est_d * w / w_sum, 2)
            flat.append({
                "lbl": lbl,
                "t_start": round(t_walk, 2),
                "role": role,
                "src": src,
                "start_sec": float(sc.get("start_sec", c.get("start_sec", 0.0))),
                "zoom": float(sc.get("zoom", c.get("zoom", 1.0))),
                "is_past": is_past,
            })
            t_walk += sc_dur

    reveal_win = meta.get("product_reveal_window_sec")
    late_rev = float(reveal_win[0]) if isinstance(reveal_win, list) and reveal_win else (first_prod_t or 0.0)
    if first_prod_t is not None and first_prod_t >= 10.0:
        late_rev = max(late_rev, first_prod_t)

    if late_rev >= 10.0:
        min_lbl_t = max(8.5, late_rev - 3.0)
        for fc in flat:
            if fc["t_start"] < min_lbl_t and fc["role"] in {"label", "pack"}:
                errors.append(
                    f"{fc['lbl']} (t={fc['t_start']}s): 商品種明かし（{late_rev:.1f}s以降）より前に role='{fc['role']}' が置かれておりネタバレになります。"
                )

    for fc in flat:
        if fc["is_past"] and fc["role"] in {"demo", "label", "pack"} and str(meta.get("angle_id") or "") != "A3_compare_pause":
            errors.append(
                f"{fc['lbl']}: 過去の不満を語るカットに自社商品の '{fc['role']}' が当たっています。生活風景の role='broll' を当ててください。"
            )

    mid_end = late_rev if late_rev >= 10.0 else max(10.0, t_walk * 0.72)
    mid_demos = [fc for fc in flat if 3.0 <= fc["t_start"] <= mid_end and not fc["is_past"] and fc["role"] == "demo"]
    if len(cuts) >= 4 and not mid_demos:
        errors.append("中盤の実演抜け: 商品の良さを語る中盤に role='demo'（塗る・使う実演）が1枚もありません。")

    if not bool(meta.get("allow_no_broll")) and len(cuts) >= 4:
        brolls = [fc for fc in flat if fc["role"] == "broll"]
        prod_dirs = {os.path.dirname(os.path.abspath(fc["src"])) for fc in flat if fc["role"] in {"label", "pack"} and fc["src"]}
        if len(brolls) < 2:
            errors.append(f"生活B-roll不足: role='broll' が {len(brolls)} 枚です（最低2枚混ぜてください）。")
        for bc in brolls:
            if bc["src"] and os.path.dirname(os.path.abspath(bc["src"])) in prod_dirs and not re.search(r"broll|mixkit|pexels|pinterest|scene|life", os.path.basename(bc["src"]), re.I):
                errors.append(f"{bc['lbl']}: role='broll' に商品物撮りと同じフォルダの素材が指定されています。別ロケーションの生活B-rollを使ってください。")

    if flat and flat[-1]["role"] == "broll":
        errors.append(f"{flat[-1]['lbl']}: ラストCTAの最終クリップは role='pack' または 'label' にしてください。")

    for k in range(len(flat) - 1):
        a, b = flat[k], flat[k + 1]
        if a["src"] and b["src"] and os.path.abspath(a["src"]) == os.path.abspath(b["src"]):
            if abs(b["start_sec"] - a["start_sec"]) < 2.8 and abs(b["zoom"] - a["zoom"]) < 0.22:
                errors.append(
                    f"{a['lbl']} → {b['lbl']}: 同一ファイル（{os.path.basename(a['src'])}）の近い秒数（{a['start_sec']}s→{b['start_sec']}s）が連続し1.5秒切替に見えません。"
                )

    if errors:
        raise ValueError(
            "映像役割・構成ゲート（Visual Role Gate）で不合格のため書き出しを停止しました:\n  - " + "\n  - ".join(errors)
        )


def validate_script_quality(cuts: list[dict]) -> None:
    """レンダリング直前の台本品質ハードゲート（audit-planを飛ばした単一モデルでもパンフレット台本の書き出しを強制拒否する）"""
    errors: list[str] = []
    for i, c in enumerate(cuts):
        cid = c.get("id", i + 1)
        reading = str(c.get("reading") or "").strip()
        telop = str(c.get("telop") or "").strip()
        for fld, txt in (("reading", reading), ("telop", telop)):
            if not txt:
                continue
            m_ng = _PHARMA_NG_RE.search(txt)
            if m_ng:
                errors.append(f"Cut {cid} ({fld}): 薬機法/景表法NG語 '{m_ng.group(0)}' は使用禁止です。")
            if _DEFENSIVE_DISCLAIMER_RE.search(txt):
                errors.append(f"Cut {cid} ({fld}): '個人の感想です' 等の注記は広告臭くなるため禁止です。")
        if reading:
            m_spec = _SPEC_RECITATION_RE.search(reading)
            if m_spec:
                errors.append(
                    f"Cut {cid}: 成分数・フリー処方・仕様の読み上げ（'{m_spec.group(0)}'）はPR臭で離脱されるため禁止です（EX-01/NG07）。1場面の体感に書き換えてください。"
                )
            if i == 0 and _WEAK_HOOK_RE.search(reading):
                errors.append(
                    f"Cut {cid}: 冒頭フックが画面案内（'{reading}'）になっており止まりません（EX-08/AV10）。思い込みの否定・過去の失敗・違和感から始めてください。"
                )
            if i <= 1 and _ACTION_NARRATION_RE.search(reading):
                errors.append(
                    f"Cut {cid}: 画面の動作実況（'{reading[:32]}'）は禁止です（AV10）。動作は画で見せ、台詞は前の手段での困り場面を話してください。"
                )
            m_end = _AI_CLICHE_ENDING_RE.search(reading)
            if m_end:
                errors.append(
                    f"Cut {cid}: AI特有の語尾（'{m_end.group(0).strip()}'）は禁止です（Skill 04）。自然な一人称口語に直してください。"
                )
            m_bro = _BROCHURE_ADDON_RE.search(reading)
            if m_bro:
                errors.append(
                    f"Cut {cid}: パンフレット的な要素継ぎ足し（'{m_bro.group(0)}'）は禁止です（1本＝1場面1ベネフィット違反：EX-03）。"
                )
    full_r = " ".join(str(c.get("reading") or "") for c in cuts)
    if _DUAL_SCENE_MORNING_RE.search(full_r) and _DUAL_SCENE_NIGHT_ADDON_RE.search(full_r):
        errors.append("全体構成: 朝メイク場面と夜ケア・無臭等の複数場面が1本に詰め込まれています（1本＝1場面1ベネフィット違反：EX-03）。")
    if errors:
        joined = "\n  - ".join(errors)
        raise ValueError(
            "台本品質ゲート（Script Quality Gate）で不合格のため書き出しを停止しました。台本を直して `sheet_db.py audit-plan` を通してください:\n  - "
            + joined
        )


def validate_real_video_source(src: str, cid: int) -> None:
    """AI生成静止画スライドやffmpeg合成入力(lavfi等)の混入をコードレベルで拒否する"""
    if not src or src.startswith(("lavfi:", "color=", "testsrc", "smptebars")):
        raise ValueError(f"Cut {cid}: 合成・ダミー映像の生成は禁止されています（実写動画ファイルを指定してください）: {src}")
    if not os.path.isfile(src):
        raise ValueError(f"Cut {cid}: 実在する動画ファイルが見つかりません（勝手に生成せず依頼者へ不足素材を伝えてください）: {src}")
    ext = os.path.splitext(src)[1].lower()
    if ext not in ALLOWED_VIDEO_EXTS:
        raise ValueError(
            f"Cut {cid}: 静止画や非動画ファイル（{ext}）は素材として禁止です。実写動画ファイル（{sorted(ALLOWED_VIDEO_EXTS)}）のみ使用してください。"
        )


def normalize_jp_for_compare(text: str) -> str:
    return re.sub(r"[\s、。！？!?「」『』（）()\n・ー\-]+", "", text or "").lower()


def decode_audio_16k_f32(path: str):
    import numpy as np
    res = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
        check=True,
        stdout=subprocess.PIPE,
    )
    return np.frombuffer(res.stdout, dtype=np.float32)


def verify_audio_with_whisper(cut_metas: list[dict], model_size: str = "small") -> tuple[list[dict], list[str]]:
    try:
        from faster_whisper import WhisperModel
    except Exception:
        return ([{"status": "skipped", "reason": "faster-whisper not installed"}], [])

    from difflib import SequenceMatcher
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    checks = []
    warns = []
    for m in cut_metas:
        c = m["cut"]
        cid = c["id"]
        audio_np = decode_audio_16k_f32(m["wav"])
        segs, _ = model.transcribe(audio_np, language="ja", vad_filter=False)
        heard = "".join(s.text.strip() for s in segs).strip()
        exp_telop = strip_color_tags((c.get("telop") or "").replace("\n", ""))
        exp_read = (c.get("reading") or "")
        n_heard = normalize_jp_for_compare(heard)
        r_telop = SequenceMatcher(None, normalize_jp_for_compare(exp_telop), n_heard).ratio() if exp_telop else 0.0
        r_read = SequenceMatcher(None, normalize_jp_for_compare(exp_read), n_heard).ratio() if exp_read else 0.0
        best_ratio = round(max(r_telop, r_read), 2)
        ok = best_ratio >= 0.45 and bool(n_heard)
        checks.append({
            "cut": cid,
            "expected": exp_telop or exp_read,
            "transcribed": heard,
            "match_ratio": best_ratio,
            "ok": ok,
        })
        if not ok:
            warns.append(f"Cut {cid}: 音声文字起こし不一致の疑い（期待: '{exp_telop}' / 認識: '{heard}' / ratio={best_ratio}）")
    return checks, warns


def render(plan: dict, out_dir: str, verify_whisper: bool = True, whisper_model: str = "small", plan_path: str = "") -> dict:
    if int(plan.get("version") or 0) == 2:
        if not plan_path:
            raise ValueError("storyboard.json (version 2) のレンダリングにはファイルパス (--plan) が必要です。")
        import shop
        compiled = shop.compile_and_audit_storyboard(Path(plan_path).resolve())
        return shop.render_locked_outputs(compiled, Path(out_dir).resolve())
    raise ValueError(
        "[LEGACY_SCHEMA_BLOCKED] v5.0 以降、音声尺による映像再配分や未検品B-roll混入を防ぐため旧 cuts[] 形式の直接レンダリングは廃止されました。"
        "必ず `python3 content/scripts/shop.py prepare <素材フォルダ> --product \"<商品名>\"` で storyboard.json (version: 2) を生成し、"
        "`python3 content/scripts/shop.py build <storyboard.json>` で書き出してください。"
    )
    os.makedirs(out_dir, exist_ok=True)
    speed = float(plan.get("speed", 1.2))
    color_mode = plan.get("color_mode", "sdr").lower()
    voice = plan.get("voice", "ja-JP-NanamiNeural")
    title = re.sub(r"[^\w\-]+", "_", plan.get("title", "tiktok_output"))
    font_path = detect_jp_font(plan.get("font_path", ""))
    base_font = (font_path, int(plan.get("font_index", 0)) if font_path == plan.get("font_path") else 0)
    plan_font_spec = {"font_family": plan.get("font_family")} if plan.get("font_family") else {}
    cuts = plan.get("cuts") or []
    if not cuts:
        raise ValueError("cuts が空です。")
    if not plan.get("_skip_script_gate"):
        validate_script_quality(cuts)
    if not plan.get("_skip_role_gate"):
        validate_visual_role_alignment(plan)

    use_pil_overlay = HAS_PIL
    has_drawtext = ffmpeg_has_filter("drawtext")
    if not use_pil_overlay and not has_drawtext:
        raise RuntimeError(
            "テロップ描画手段がありません。pip install pillow を実行するか libfreetype 有効な ffmpeg を使ってください。"
        )

    with tempfile.TemporaryDirectory(prefix="tts_render_") as work:
        cut_metas = []
        total_pre_speed = 0.0
        for c in cuts:
            raw_clips = c.get("clips")
            sub_clips = list(raw_clips) if isinstance(raw_clips, list) and raw_clips else [c]
            for s_i, sc in enumerate(sub_clips, start=1):
                validate_real_video_source(str(sc.get("source") or ""), f"{c['id']}.{s_i}" if len(sub_clips) > 1 else c["id"])
                z_sc = float(sc.get("zoom", c.get("zoom", 1.0)))
                sl_sc = float(sc.get("slow_pts", c.get("slow_pts", 1.0)))
                if z_sc > 2.0 + 1e-6:
                    raise ValueError(f"Cut {c['id']} clip {s_i}: zoom={z_sc} は上限 2.0 倍を超えています。")
                if sl_sc > 1.1 + 1e-6:
                    raise ValueError(f"Cut {c['id']} clip {s_i}: slow_pts={sl_sc} は上限 1.1 倍を超えています。")
            wav = ensure_cut_audio(c, voice, work)
            dur = ffprobe_duration(wav)
            weights = [max(0.05, float(sc.get("weight", 1.0))) for sc in sub_clips]
            w_sum = sum(weights)
            sub_durs = [dur * w / w_sum for w in weights]
            if sub_durs:
                sub_durs[-1] = max(0.1, dur - sum(sub_durs[:-1]))
            cut_metas.append({
                "cut": c,
                "wav": wav,
                "dur": dur,
                "start_timeline": total_pre_speed,
                "sub_clips": sub_clips,
                "sub_durs": sub_durs,
            })
            total_pre_speed += dur

        est_final_sec = total_pre_speed / speed
        warnings = []
        if est_final_sec < 10.0:
            warnings.append(f"完成見込み尺 {est_final_sec:.2f}秒 が10秒未満です")

        do_whisper = bool(verify_whisper and not plan.get("skip_verify_whisper", False))
        whisper_checks = []
        if do_whisper:
            w_model = str(plan.get("whisper_model") or whisper_model or "small")
            whisper_checks, w_warns = verify_audio_with_whisper(cut_metas, model_size=w_model)
            if w_warns and not plan.get("_allow_whisper_mismatch"):
                raise ValueError(
                    "TTS音声の読み間違い検査（Whisper Gate）で不一致を検出したため停止しました。該当箇所の reading をひらがな表記に直して再実行してください:\n  - "
                    + "\n  - ".join(w_warns)
                )
            warnings.extend(w_warns)

        clip_list_file = os.path.join(work, "clips.txt")
        audio_list_file = os.path.join(work, "audios.txt")
        fill_rgb = (191, 191, 191) if color_mode == "hlg" else (255, 255, 255)
        text_color_hex = "#BFBFBF" if color_mode == "hlg" else "#FFFFFF"
        telop_checks = []
        palette_log: list[dict] = []
        prev_headline_key = None

        def build_sub_vf(sc: dict, parent_c: dict, sc_dur: float, is_first: bool, used_list: list[str]) -> list[str]:
            z_v = float(sc.get("zoom", parent_c.get("zoom", 1.0)))
            pan_x = max(-1.0, min(1.0, float(sc.get("pan_x", parent_c.get("pan_x", 0.0)))))
            pan_y = max(-1.0, min(1.0, float(sc.get("pan_y", parent_c.get("pan_y", 0.0)))))
            sl_v = float(sc.get("slow_pts", parent_c.get("slow_pts", 1.0)))
            sw_v = int(1080 * z_v // 2) * 2
            sh_v = int(1920 * z_v // 2) * 2
            cx_expr = f"(iw-1080)*{(0.5 + 0.5 * pan_x):.4f}"
            cy_expr = f"(ih-1920)*{(0.5 + 0.5 * pan_y):.4f}"
            vf = [
                f"setpts={sl_v}*PTS",
                "fps=30",
                f"scale={sw_v}:{sh_v}:force_original_aspect_ratio=increase",
                f"crop=1080:1920:'{cx_expr}':'{cy_expr}'",
                "setsar=1",
            ]
            cm_v = str(sc.get("camera_motion") if "camera_motion" in sc else (parent_c.get("camera_motion") if is_first else "none") or plan.get("camera_motion") or "none").strip().lower()
            if cm_v != "none" and sc_dur > 0.25:
                d_safe = max(0.3, sc_dur)
                if cm_v == "punch_in":
                    z_expr = f"1+0.16*(1-pow(max(0,1-t/0.22),3))+0.05*min(1,t/{d_safe:.3f})"
                elif cm_v == "snap_out":
                    z_expr = f"1+0.04*(1-min(1,t/{d_safe:.3f}))+0.16*pow(max(0,1-t/0.20),3)"
                elif cm_v == "push_in":
                    z_expr = f"1+0.12*min(1,t/{d_safe:.3f})"
                elif cm_v == "pull_out":
                    z_expr = f"1.13-0.12*min(1,t/{d_safe:.3f})"
                else:
                    z_expr = ""
                if z_expr:
                    vf += [
                        f"scale=w='trunc(1080*({z_expr})/2)*2':h='trunc(1920*({z_expr})/2)*2':eval=frame",
                        "crop=1080:1920:'(iw-1080)/2':'(ih-1920)/2'",
                    ]
                    used_list.append(f"camera:{cm_v}")

            bg_f = sc.get("bg_focus") if "bg_focus" in sc else parent_c.get("bg_focus")
            if bg_f:
                dim_v = float(sc.get("bg_focus_dim", parent_c.get("bg_focus_dim", 0.36)))
                vf += ["gblur=sigma=16", f"drawbox=x=0:y=0:w=iw:h=ih:color=black@{dim_v:.2f}:t=fill"]
                if "bg_focus" not in used_list:
                    used_list.append("bg_focus")

            ci_v = str(sc.get("cut_in") if "cut_in" in sc else (parent_c.get("cut_in") if is_first else "none") or "none").strip().lower()
            if ci_v == "zoom_blur":
                vf.append("gblur=sigma=11:enable='lt(t,0.067)'")
                used_list.append("cut_in:zoom_blur")
            elif ci_v == "whip":
                vf.append("gblur=sigma=34:sigmaV=0.6:enable='lt(t,0.067)'")
                used_list.append("cut_in:whip")

            src_hlg = bool(sc.get("source_is_hlg", parent_c.get("source_is_hlg", False)))
            if color_mode == "hlg" and not src_hlg:
                vf += [
                    "zscale=tin=bt709:pin=bt709:min=bt709:rin=limited:t=linear:p=bt2020",
                    "format=gbrpf32le",
                    "colorchannelmixer=rr=2.0:gg=2.0:bb=2.0",
                    "zscale=tin=linear:t=arib-std-b67:m=bt2020nc:r=limited",
                    "setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc:range=tv",
                ]
            elif color_mode != "hlg":
                # iPhone .mov (yuvj420p/pc) と フリーB-roll .mp4 (yuv420p/tv) を混在 concat -c copy した際の H.264 SPS 不一致・末尾PTSフリーズを防ぐ
                vf += [
                    "scale=in_range=auto:out_range=tv",
                    "format=yuv420p",
                    "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
                ]
            return vf

        with open(clip_list_file, "w", encoding="utf-8") as cf, open(audio_list_file, "w", encoding="utf-8") as af:
            for meta in cut_metas:
                c = meta["cut"]
                cid = c["id"]
                dur = meta["dur"]
                sub_clips = meta["sub_clips"]
                sub_durs = meta["sub_durs"]
                raw_telop_y = c.get("telop_y", "center")
                pos_y: int | str = "center" if raw_telop_y in (None, "", "center") else int(raw_telop_y)
                drawtext_y = "(h-text_h)/2" if pos_y == "center" else str(pos_y)
                telop_text = (c.get("telop") or "").strip()
                used: list[str] = []

                base_vf = build_sub_vf(sub_clips[0], c, sub_durs[0], True, used) if len(sub_clips) == 1 else []

                clip_out = os.path.join(work, f"cut_{cid:02d}.mp4")
                v_enc = (
                    ["-c:v", "libx265", "-profile:v", "main10", "-pix_fmt", "yuv420p10le", "-crf", "18", "-tag:v", "hvc1",
                     "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
                    if color_mode == "hlg"
                    else ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
                )

                overlay_path = (c.get("overlay_path") or "").strip()
                use_builtin_arrow = bool(c.get("cta_arrow")) or overlay_path == "builtin:arrow_white_bl"
                if use_builtin_arrow and use_pil_overlay:
                    builtin_arrow_png = os.path.join(work, "builtin_cta_arrow.png")
                    if not os.path.isfile(builtin_arrow_png):
                        render_builtin_cta_arrow_png(builtin_arrow_png)
                    overlay_path = builtin_arrow_png
                    ov_x = int(c.get("overlay_x", 44))
                    ov_y = int(c.get("overlay_y", 1240))
                else:
                    ov_x = int(c.get("overlay_x", 0))
                    ov_y = int(c.get("overlay_y", 0))
                    if "arrow" in overlay_path.lower() and 0 < ov_y < 1190:
                        ov_y = 1235
                has_overlay = bool(overlay_path and os.path.isfile(overlay_path))

                card_box = None
                card = c.get("card") if isinstance(c.get("card"), dict) else None
                if card and not os.path.isfile(str(card.get("image") or "")):
                    warnings.append(f"Cut {cid}: card.image が見つからないためカードを省略しました: {card.get('image')}")
                    card = None
                headline = c.get("headline") if isinstance(c.get("headline"), dict) else None
                caption = (c.get("caption") or "").strip()
                has_palette = use_pil_overlay and bool(card or headline or caption or c.get("telop_chunks"))

                if (telop_text and use_pil_overlay) or has_overlay or has_palette or len(sub_clips) > 1:
                    cmd = ["ffmpeg", "-y", "-v", "error"]
                    fc_parts: list[str] = []
                    if len(sub_clips) == 1:
                        cmd += ["-ss", str(sub_clips[0].get("start_sec", 0.0)), "-t", f"{dur:.4f}", "-i", sub_clips[0]["source"]]
                        fc_parts.append(f"[0:v]{','.join(base_vf)}[bg]")
                        next_idx = 1
                    else:
                        sc_labels: list[str] = []
                        for s_k, (sc, s_dur) in enumerate(zip(sub_clips, sub_durs)):
                            cmd += ["-ss", str(sc.get("start_sec", 0.0)), "-t", f"{s_dur:.4f}", "-i", sc["source"]]
                            sc_vf = build_sub_vf(sc, c, s_dur, s_k == 0, used)
                            fmt_fix = "" if color_mode == "hlg" else ",format=yuv420p"
                            fc_parts.append(f"[{s_k}:v]{','.join(sc_vf)}{fmt_fix},trim=duration={s_dur:.4f},setpts=PTS-STARTPTS[sc{s_k}]")
                            sc_labels.append(f"[sc{s_k}]")
                        fc_parts.append(f"{''.join(sc_labels)}concat=n={len(sub_clips)}:v=1:a=0,setpts=PTS-STARTPTS[bg]")
                        next_idx = len(sub_clips)
                    cur_label = "[bg]"

                    # 浮かせカード（スクショ・実績・購入画面など。実写の上に乗せる補足素材）
                    if card:
                        card_png = os.path.join(work, f"card_{cid:02d}.png")
                        card_info = render_card_png(card, card_png)
                        card_box = card_info
                        if card_info.get("ring_color_replaced"):
                            warnings.append(f"Cut {cid}: 丸囲みの色 {card['ring'].get('color')} は使えないため黄色にしました")
                        lay = _Layers(cmd, fc_parts, cur_label, next_idx, dur)
                        lay.animated(card_png, str(card.get("anim", "pop")), os.path.join(work, f"card_{cid:02d}"),
                                     start=float(card.get("start", 0.0)), anim_out=str(card.get("anim_out", "none")))
                        cur_label, next_idx = lay.cur, lay.idx
                        used.append(f"card:{card.get('anim', 'pop')}")
                        telop_checks.append({"cut": cid, "card": card_info})

                    # 編集用エフェクト・透過GIF/PNGオーバーレイ（実写ベース映像の上に乗せる用途のみ許可）
                    if has_overlay:
                        ov_ext = os.path.splitext(overlay_path)[1].lower()
                        ov_anim = str(c.get("overlay_anim") or plan.get("overlay_anim") or "none").strip().lower()
                        if ov_ext == ".gif":
                            cmd += ["-ignore_loop", "0", "-t", f"{dur:.4f}", "-i", overlay_path]
                            fc_parts.append(f"{cur_label}[{next_idx}:v]overlay={ov_x}:{ov_y}:shortest=1[ov{next_idx}]")
                        elif ov_ext in {".png", ".webp"}:
                            cmd += ["-loop", "1", "-t", f"{dur:.4f}", "-i", overlay_path]
                            if use_builtin_arrow:
                                fc_parts.append(
                                    f"{cur_label}[{next_idx}:v]overlay=x={ov_x}:y='{ov_y}+10*sin(2*PI*t/0.75)':eval=frame:shortest=1[ov{next_idx}]"
                                )
                            elif ov_anim == "pop_up":
                                fc_parts.append(
                                    f"[{next_idx}:v]format=rgba,"
                                    f"scale=w='trunc(iw*(1+0.10*pow(max(0,1-t/0.16),2))/2)*2':h='-2':eval=frame,"
                                    f"fade=t=in:st=0:d=0.10:alpha=1[ovsrc{next_idx}]"
                                )
                                fc_parts.append(
                                    f"{cur_label}[ovsrc{next_idx}]overlay=x='{ov_x}-(w-overlay_w)/2':y='{ov_y}+38*pow(max(0,1-t/0.18),2)':eval=frame:shortest=1[ov{next_idx}]"
                                )
                            else:
                                fc_parts.append(f"{cur_label}[{next_idx}:v]overlay={ov_x}:{ov_y}:shortest=1[ov{next_idx}]")
                        else:
                            cmd += ["-stream_loop", "-1", "-t", f"{dur:.4f}", "-i", overlay_path]
                            fc_parts.append(f"{cur_label}[{next_idx}:v]overlay={ov_x}:{ov_y}:shortest=1[ov{next_idx}]")
                        cur_label = f"[ov{next_idx}]"
                        next_idx += 1

                    # 上部見出しブロック：同じ見出しが続く間は静止、変わったカットだけ入りの演出
                    if headline and use_pil_overlay:
                        hl_png = os.path.join(work, f"headline_{cid:02d}.png")
                        hl_font, hl_idx = resolve_font(
                            [{"font_path": plan.get("headline_font_path"), "font_index": plan.get("headline_font_index", 0),
                              "font_family": plan.get("headline_font_family")}],
                            (font_path, 0) if not plan.get("font_path") else base_font, warnings, f"Cut {cid} 見出し")
                        hl_info = render_headline_png(headline, hl_font, hl_png, font_index=hl_idx)
                        hl_key = json.dumps(headline, ensure_ascii=False, sort_keys=True)
                        hl_anim = "none" if hl_key == prev_headline_key else str(headline.get("anim", "glint"))
                        prev_headline_key = hl_key
                        lay = _Layers(cmd, fc_parts, cur_label, next_idx, dur)
                        lay.animated(hl_png, hl_anim, os.path.join(work, f"headline_{cid:02d}"))
                        cur_label, next_idx = lay.cur, lay.idx
                        used.append(f"headline:{hl_anim}")
                        telop_checks.append({"cut": cid, "headline": hl_info})
                    elif not headline:
                        prev_headline_key = None

                    # 文節送り字幕：1カットの中で2〜8文字ずつ話に合わせて切り替える（顔出し・語り型の小テロップ）
                    chunks = [ch for ch in (c.get("telop_chunks") or []) if (ch.get("text") if isinstance(ch, dict) else str(ch)).strip()]
                    if chunks and use_pil_overlay:
                        norm = [ch if isinstance(ch, dict) else {"text": str(ch)} for ch in chunks]
                        weights = [max(1, len(strip_color_tags(ch["text"]).replace("\n", ""))) for ch in norm]
                        total_w = float(sum(weights))
                        t0 = 0.0
                        lay = _Layers(cmd, fc_parts, cur_label, next_idx, dur)
                        for k, ch in enumerate(norm):
                            seg = dur * weights[k] / total_w
                            st = float(ch.get("start", t0))
                            en = dur if k == len(norm) - 1 else float(ch.get("end", st + seg))
                            t0 = en
                            ch_png = os.path.join(work, f"chunk_{cid:02d}_{k:02d}.png")
                            ch_style = str(ch.get("style") or c.get("telop_style") or plan.get("telop_style") or "mincho_shadow")
                            ch_font, ch_idx = resolve_font([ch, c, plan_font_spec], base_font, warnings, f"Cut {cid} chunk {k}",
                                                           default_family="mincho" if ch_style == "mincho_shadow" else "")
                            ch_info = render_telop_avoiding_card(
                                card_box, ch["text"], ch_font, ch_png,
                                pos_y=ch.get("y", pos_y), font_size=int(ch.get("size", c.get("font_size") or 62)),
                                fill_rgb=fill_rgb, font_index=ch_idx,
                                telop_style=ch_style, telop_angle=float(ch.get("angle", 0.0)), line_scales=ch.get("line_scales"),
                            )
                            ch_info.pop("line_pngs", None)
                            telop_checks.append({"cut": cid, "chunk": k, **ch_info})
                            for bi in ch_info.get("break_issues", []):
                                warnings.append(f"Cut {cid} chunk {k}: {bi}")
                            anim = str(ch.get("anim", "none"))
                            sub = _Layers(lay.cmd, lay.fc, lay.cur, lay.idx, en)
                            sub.animated(ch_png, anim if anim in PALETTE_TELOP_ANIMS else "none",
                                         os.path.join(work, f"chunk_{cid:02d}_{k:02d}"), start=st,
                                         anim_out=str(ch.get("exit", "none")))
                            lay.cur, lay.idx = sub.cur, sub.idx
                            used.append(f"chunk:{ch_style}/{anim}")
                        cur_label, next_idx = lay.cur, lay.idx

                    if telop_text and use_pil_overlay and not chunks:
                        png_path = os.path.join(work, f"telop_{cid:02d}.png")
                        f_sz = int(c.get("font_size") or plan.get("font_size") or 68)
                        t_style_pre = str(c.get("telop_style") or plan.get("telop_style") or "gothic_stroke")
                        t_font, f_idx = resolve_font([c, plan_font_spec], base_font, warnings, f"Cut {cid}",
                                                     default_family="mincho" if t_style_pre == "mincho_shadow" else "")
                        t_style = str(c.get("telop_style") or plan.get("telop_style") or "gothic_stroke")
                        t_angle = float(c.get("telop_angle", plan.get("telop_angle", 0.0)))
                        t_scales = c.get("line_scales")
                        t_anim = str(c.get("telop_anim") or plan.get("telop_anim") or "none").strip().lower()
                        split_prefix = os.path.join(work, f"telop_{cid:02d}") if t_anim == "stagger_pop" else None
                        t_info = render_telop_avoiding_card(
                            card_box,
                            telop_text,
                            t_font,
                            png_path,
                            pos_y=pos_y,
                            font_size=f_sz,
                            fill_rgb=fill_rgb,
                            font_index=f_idx,
                            telop_style=t_style,
                            telop_angle=t_angle,
                            line_scales=t_scales,
                            split_lines_prefix=split_prefix,
                        )
                        line_pngs = t_info.pop("line_pngs", [])
                        telop_checks.append({"cut": cid, **t_info})
                        if not t_info["above_y1500"]:
                            warnings.append(f"Cut {cid}: テロップ下端 y={t_info['y_end']} が y1500 を超えています")
                        for bi in t_info.get("break_issues", []):
                            warnings.append(f"Cut {cid}: {bi}")

                        used.append(f"telop:{t_style}/{t_anim}")
                        t_exit = str(c.get("telop_exit") or "none").strip().lower()
                        if t_anim in PALETTE_TELOP_ANIMS or t_exit != "none":
                            lay = _Layers(cmd, fc_parts, cur_label, next_idx, dur)
                            lay.animated(png_path, t_anim if t_anim in PALETTE_TELOP_ANIMS else "none",
                                         os.path.join(work, f"telop_{cid:02d}"), start=float(c.get("telop_start", 0.0)), anim_out=t_exit)
                            cur_label, next_idx = lay.cur, lay.idx
                        elif t_anim == "stagger_pop" and len(line_pngs) >= 2:
                            stagger_ratio = float(c.get("stagger_ratio", 0.36))
                            for l_i, l_png in enumerate(line_pngs):
                                st_t = 0.0 if l_i == 0 else min(max(0.22, dur * stagger_ratio * l_i), max(0.25, dur - 0.35))
                                cmd += ["-loop", "1", "-t", f"{dur:.4f}", "-i", l_png]
                                t_rel = f"max(0,t-{st_t:.3f})"
                                fc_parts.append(
                                    f"[{next_idx}:v]format=rgba,"
                                    f"scale=w='trunc(iw*(1+0.18*pow(max(0,1-{t_rel}/0.14),2))/2)*2':h='-2':eval=frame,"
                                    f"fade=t=in:st={st_t:.3f}:d=0.07:alpha=1[tl{next_idx}]"
                                )
                                out_lbl = "[vout]" if l_i == len(line_pngs) - 1 else f"[vt{next_idx}]"
                                fc_parts.append(
                                    f"{cur_label}[tl{next_idx}]overlay=x='(W-w)/2':y='(H-h)/2':eval=frame:enable='gte(t,{st_t:.3f})':shortest=1{out_lbl}"
                                )
                                cur_label = out_lbl
                                next_idx += 1
                        elif t_anim in {"punch", "stagger_pop"}:
                            cmd += ["-loop", "1", "-t", f"{dur:.4f}", "-i", png_path]
                            fc_parts.append(
                                f"[{next_idx}:v]format=rgba,"
                                f"scale=w='trunc(iw*(1+0.20*pow(max(0,1-t/0.14),2))/2)*2':h='-2':eval=frame,"
                                f"fade=t=in:st=0:d=0.07:alpha=1[tl{next_idx}]"
                            )
                            fc_parts.append(
                                f"{cur_label}[tl{next_idx}]overlay=x='(W-w)/2':y='(H-h)/2':eval=frame:shortest=1[vout]"
                            )
                            cur_label = "[vout]"
                            next_idx += 1
                        elif t_anim == "slide_up":
                            cmd += ["-loop", "1", "-t", f"{dur:.4f}", "-i", png_path]
                            fc_parts.append(f"[{next_idx}:v]format=rgba,fade=t=in:st=0:d=0.09:alpha=1[tl{next_idx}]")
                            fc_parts.append(
                                f"{cur_label}[tl{next_idx}]overlay=x=0:y='28*pow(max(0,1-t/0.16),2)':eval=frame:shortest=1[vout]"
                            )
                            cur_label = "[vout]"
                            next_idx += 1
                        else:
                            cmd += ["-loop", "1", "-t", f"{dur:.4f}", "-i", png_path]
                            fc_parts.append(f"{cur_label}[{next_idx}:v]overlay=0:0:shortest=1[vout]")
                            cur_label = "[vout]"
                            next_idx += 1
                    elif telop_text and has_drawtext and not use_pil_overlay:
                        txt_file = os.path.join(work, f"telop_{cid:02d}.txt")
                        with open(txt_file, "w", encoding="utf-8") as tf:
                            tf.write(telop_text)
                        fc_parts.append(
                            f"{cur_label}drawtext=fontfile='{escape_drawtext_path(font_path)}':"
                            f"textfile='{escape_drawtext_path(txt_file)}':"
                            f"fontsize=68:fontcolor={text_color_hex}:borderw=8:bordercolor=black:"
                            f"shadowx=3:shadowy=3:line_spacing=12:x=(w-text_w)/2:y={drawtext_y}[vout]"
                        )
                        cur_label = "[vout]"

                    # 下部の小さなナレーション字幕（見出しレイアウトで本文を全文見せたい時）
                    if caption and use_pil_overlay:
                        cap_png = os.path.join(work, f"caption_{cid:02d}.png")
                        cap_info = render_caption_png(caption, font_path, cap_png, y=int(c.get("caption_y", plan.get("caption_y", 1290))),
                                                      size=int(c.get("caption_size", plan.get("caption_size", 38))))
                        for iss in cap_info["issues"]:
                            warnings.append(f"Cut {cid}: {iss}")
                        lay = _Layers(cmd, fc_parts, cur_label, next_idx, dur)
                        lay.static(cap_png)
                        cur_label, next_idx = lay.cur, lay.idx
                        used.append("caption")

                    if color_mode != "hlg":
                        fc_parts.append(
                            f"{cur_label}scale=in_range=auto:out_range=tv,format=yuv420p,"
                            f"setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[vsdr_out]"
                        )
                        cur_label = "[vsdr_out]"
                    cmd += ["-filter_complex", ";".join(fc_parts), "-map", cur_label, "-t", f"{dur:.4f}", "-an", *v_enc, clip_out]
                else:
                    if telop_text and has_drawtext:
                        txt_file = os.path.join(work, f"telop_{cid:02d}.txt")
                        with open(txt_file, "w", encoding="utf-8") as tf:
                            tf.write(telop_text)
                        base_vf.append(
                            f"drawtext=fontfile='{escape_drawtext_path(font_path)}':"
                            f"textfile='{escape_drawtext_path(txt_file)}':"
                            f"fontsize=68:fontcolor={text_color_hex}:borderw=8:bordercolor=black:"
                            f"shadowx=3:shadowy=3:line_spacing=12:x=(w-text_w)/2:y={drawtext_y}"
                        )
                    cmd = [
                        "ffmpeg", "-y", "-v", "error",
                        "-ss", str(c.get("start_sec", 0.0)), "-t", f"{dur:.4f}", "-i", c["source"],
                        "-vf", ",".join(base_vf), "-t", f"{dur:.4f}", "-an", *v_enc, clip_out,
                    ]

                run(cmd)
                palette_log.append({"cut": cid, "used": used})
                cf.write(f"file '{clip_out}'\n")
                af.write(f"file '{meta['wav']}'\n")

        concat_vid = os.path.join(work, "concat_vid.mp4")
        concat_nar = os.path.join(work, "concat_nar.wav")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", clip_list_file, "-c", "copy", concat_vid])
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", audio_list_file, "-c:a", "pcm_f32le", concat_nar])

        sfx_entries = [m for m in cut_metas if m["cut"].get("sfx_path") and os.path.isfile(m["cut"]["sfx_path"])]
        if len(sfx_entries) > 6:
            warnings.append(f"効果音数が {len(sfx_entries)} か所です（目安4〜6か所）")

        mixed_wav = os.path.join(work, "mixed_sfx.wav")
        if sfx_entries:
            inputs = ["-i", concat_nar]
            fc = ["[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=mono[nar]"]
            mix_labels = ["[nar]"]
            for idx, m in enumerate(sfx_entries, start=1):
                inputs += ["-i", m["cut"]["sfx_path"]]
                delay_ms = int(round(m["start_timeline"] * 1000))
                gain_db = float(m["cut"].get("sfx_gain_db", -5.0))
                fc.append(
                    f"[{idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=mono,"
                    f"volume={gain_db}dB,adelay={delay_ms}|{delay_ms}[s{idx}]"
                )
                mix_labels.append(f"[s{idx}]")
            fc.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0:duration=first[mix]")
            run(
                ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
                 "-map", "[mix]", "-ar", "48000", "-ac", "1", "-c:a", "pcm_f32le", mixed_wav]
            )
        else:
            shutil.copyfile(concat_nar, mixed_wav)

        out_main = os.path.join(out_dir, f"{title}_main_sfx.mp4")
        out_nar = os.path.join(out_dir, f"{title}_nar_only.mp4")
        out_silent = os.path.join(out_dir, f"{title}_silent_for_tiktok.mp4")
        v_enc_final = (
            ["-c:v", "libx265", "-profile:v", "main10", "-pix_fmt", "yuv420p10le", "-crf", "18", "-tag:v", "hvc1",
             "-color_primaries", "bt2020", "-color_trc", "arib-std-b67", "-colorspace", "bt2020nc", "-color_range", "tv"]
            if color_mode == "hlg"
            else ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                  "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
        )
        for wav_in, mp4_out in [(mixed_wav, out_main), (concat_nar, out_nar)]:
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", concat_vid, "-i", wav_in,
                    "-filter_complex", f"[0:v]setpts=PTS/{speed},fps=30[v];[1:a]atempo={speed},alimiter=limit=0.84:attack=1:release=50[a]",
                    "-map", "[v]", "-map", "[a]", *v_enc_final,
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4_out,
                ]
            )
        if bool(plan.get("export_silent", True)):
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", concat_vid,
                    "-vf", f"setpts=PTS/{speed},fps=30", "-an", *v_enc_final,
                    "-movflags", "+faststart", out_silent,
                ]
            )

        # 演出の偏り検査（参考動画の丸写しや、1つの演出の使い回しを機械的に見つける）
        from collections import Counter
        usage = Counter(u for row in palette_log for u in row["used"])
        telop_kinds = [u for row in palette_log for u in row["used"] if u.startswith("telop:")]
        if len(telop_kinds) >= 5:
            top_kind, top_n = Counter(telop_kinds).most_common(1)[0]
            if top_n / len(telop_kinds) >= 0.8 and not top_kind.endswith("/none"):
                warnings.append(f"演出の偏り: {top_kind} がテロップの{top_n}/{len(telop_kinds)}カットで使われています。強調カットだけに絞ってください")
        if usage.get("bg_focus", 0) > 2:
            warnings.append(f"背景フォーカスが{usage['bg_focus']}カットあります（1本2か所まで）")
        punchy = sum(n for k, n in usage.items() if k in {"camera:punch_in", "cut_in:zoom_blur", "cut_in:whip"})
        if len(cuts) >= 4 and punchy > max(3, len(cuts) // 2):
            warnings.append(f"寄り・ブラーの切り替えが{punchy}か所あり多すぎます（強調語に絞る）")

        max_cut_limit = float(plan.get("max_cut_sec", 1.5))
        visual_clips_final: list[dict] = []
        for m in cut_metas:
            cid_m = m["cut"]["id"]
            for s_idx, s_dur in enumerate(m["sub_durs"], start=1):
                sec_final = round(s_dur / speed, 2)
                lbl = f"{cid_m}.{s_idx}" if len(m["sub_durs"]) > 1 else str(cid_m)
                visual_clips_final.append({"clip": lbl, "sec": sec_final})
                if sec_final > max_cut_limit + 0.05:
                    warnings.append(
                        f"Clip {lbl}: 映像カット尺 {sec_final}s が編集上限 {max_cut_limit}s を超えています（台本は削らず clips[] を追加して画を切り替えてください）"
                    )
        avg_visual_sec = round(sum(x["sec"] for x in visual_clips_final) / len(visual_clips_final), 2) if visual_clips_final else 0.0
        max_visual_sec = max((x["sec"] for x in visual_clips_final), default=0.0)

        final_dur = ffprobe_duration(out_main)
        est_tiles = max(1, int(final_dur) + 1)
        rows = max(1, math.ceil(est_tiles / 5))
        contact_png = os.path.join(out_dir, f"{title}_contact_sheet.png")
        run(["ffmpeg", "-y", "-v", "error", "-i", out_main, "-vf", f"fps=1,scale=270:-1,tile=5x{rows}", "-frames:v", "1", contact_png])

        loud_main = measure_ebur128(out_main)
        loud_nar = measure_ebur128(out_nar)
        scdet_info = measure_scdet_shots(out_main, final_dur)
        for s_ov in scdet_info.get("shots_over_1_85s", []):
            warnings.append(
                f"実測視覚カット超過（scdet）: {s_ov['start']}s〜{s_ov['end']}s（{s_ov['sec']}s）で画面が切り替わっていません。別背景クリップを挟んでください"
            )

        report = {
            "title": title,
            "telop_engine": "pillow_overlay" if use_pil_overlay else "ffmpeg_drawtext",
            "color_mode": color_mode,
            "font_used": font_path,
            "speed": speed,
            "final_duration_sec": round(final_dur, 2),
            "visual_clip_count": len(visual_clips_final),
            "avg_visual_clip_sec": avg_visual_sec,
            "max_visual_clip_sec": max_visual_sec,
            "scdet_visual_audit": scdet_info,
            "visual_clips_sec": visual_clips_final,
            "outputs": {
                "main_sfx_mp4": out_main,
                "nar_only_mp4": out_nar,
                "silent_for_tiktok_mp4": out_silent if bool(plan.get("export_silent", True)) else None,
                "contact_sheet_png": contact_png,
            },
            "telop_checks": telop_checks,
            "whisper_checks": whisper_checks,
            "loudness_main": loud_main,
            "loudness_nar_only": loud_nar,
            "sfx_count": len(sfx_entries),
            "palette_usage": dict(usage),
            "palette_by_cut": palette_log,
            "warnings": warnings,
            "notes": "HLG書き出しの場合、コンタクトシートPNGはSDR表示のため実物より明るく見えることがあります。" if color_mode == "hlg" else "",
        }
        report_path = os.path.join(out_dir, f"{title}_inspect.json")
        with open(report_path, "w", encoding="utf-8") as rf:
            json.dump(report, rf, ensure_ascii=False, indent=2)
        return report


def render_with_variants(plan: dict, out_dir: str, verify_whisper: bool = True, whisper_model: str = "small", plan_path: str = "") -> dict:
    if int(plan.get("version") or 0) == 2:
        return render(plan, out_dir, verify_whisper=verify_whisper, whisper_model=whisper_model, plan_path=plan_path)
    variants = plan.get("hook_variants") or []
    if not variants:
        return render(plan, out_dir, verify_whisper=verify_whisper, whisper_model=whisper_model, plan_path=plan_path)

    base_title = plan.get("title", "tiktok_output")
    base_cuts = list(plan.get("cuts") or [])
    if not base_cuts:
        raise ValueError("cuts が空です。")

    results = []
    for idx, v in enumerate(variants, start=1):
        label = re.sub(r"[^\w\-]+", "_", str(v.get("label") or f"hook{idx}"))
        v_cut1 = dict(base_cuts[0])
        v_cut1.update(v.get("cut1") or v)
        v_cut1["id"] = base_cuts[0].get("id", 1)
        v_plan = dict(plan)
        v_plan["title"] = f"{base_title}_{label}"
        v_plan["cuts"] = [v_cut1] + base_cuts[1:]
        v_plan.pop("hook_variants", None)
        results.append(render(v_plan, out_dir, verify_whisper=verify_whisper, whisper_model=whisper_model))

    summary = {
        "title": base_title,
        "mode": "hook_variants_batch",
        "variant_count": len(results),
        "variants": results,
    }
    safe_title = re.sub(r"[^\w\-]+", "_", base_title)
    summary_path = os.path.join(out_dir, f"{safe_title}_variants_summary.json")
    with open(summary_path, "w", encoding="utf-8") as sf:
        json.dump(summary, sf, ensure_ascii=False, indent=2)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="TikTok Shop OS JSON-driven video renderer")
    parser.add_argument("--plan", required=True, help="Path to plan.json")
    parser.add_argument("--out-dir", default="./output", help="Output directory")
    parser.add_argument("--verify-whisper", action="store_true", default=True, help="Verify generated TTS audio against text using faster-whisper (default ON)")
    parser.add_argument("--no-verify-whisper", action="store_false", dest="verify_whisper", help="Disable faster-whisper audio verification")
    parser.add_argument("--whisper-model", default="small", help="faster-whisper model size (tiny/base/small)")
    args = parser.parse_args()
    with open(args.plan, encoding="utf-8") as f:
        plan = json.load(f)
    rep = render_with_variants(plan, args.out_dir, verify_whisper=args.verify_whisper, whisper_model=args.whisper_model, plan_path=args.plan)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
