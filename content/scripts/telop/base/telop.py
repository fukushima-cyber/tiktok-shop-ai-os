#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
telop.py — 日本語バラエティ風テロップ PNG レンダラー (Pillow)

  python3 telop.py --list
  python3 telop.py --style kyouchou_yellow --text 'まさかの\n展開！' --out out.png
  python3 telop.py --style 強調_黄オレンジ --text '長い文章を自動で折り返す' --max-width 900 --out out.png

出力は透過PNG（自動トリミング＋余白付き）。内部では --ss 倍（既定2倍）で描画して縮小するため、
フチや縁取りのジャギーが出にくい。
"""
import argparse, json, os, sys, math

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
except ImportError:
    sys.exit("Pillow が必要です: pip install --user pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
DEFAULT_STYLES = os.path.join(HERE, "styles.json")
_WEIGHT_NAMES = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular",
                 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}


def resolve_font(font_path):
    """styles.json の font はファイル名（または相対パス）。fonts/ から解決する。"""
    if not font_path:
        raise SystemExit("スタイルに font がありません")
    if os.path.isfile(font_path):
        return font_path
    name = os.path.basename(font_path)
    env_dir = os.environ.get("TELOP_FONT_DIR", "")
    candidates = []
    if not os.path.isabs(font_path):
        candidates.append(os.path.join(HERE, font_path))
        candidates.append(os.path.join(PACK_ROOT, font_path))
    candidates.extend([
        os.path.join(HERE, "fonts", name),
        os.path.join(PACK_ROOT, "fonts", name),
        os.path.join(env_dir, name) if env_dir else "",
    ])
    for cand in candidates:
        if cand and os.path.isfile(cand):
            return cand
    fetch = os.path.join(PACK_ROOT, "fetch_fonts.py")
    raise SystemExit(
        f"フォントが見つかりません: {name}\n"
        f"次を実行してください: python3 {fetch}"
    )


def load_typeface(style, fpx):
    path = resolve_font(style["font"])
    font = ImageFont.truetype(path, fpx, index=style.get("font_index", 0))
    weight = style.get("font_weight")
    if not weight:
        return font
    try:
        axes = font.get_variation_axes()
    except Exception:
        axes = None
    if not axes:
        return font
    name = _WEIGHT_NAMES.get(int(weight))
    if name:
        try:
            font.set_variation_by_name(name)
            return font
        except Exception:
            pass
    try:
        font.set_variation_by_axes([int(weight)])
    except Exception as exc:
        raise SystemExit(f"可変フォントの太さを設定できません: {path} weight={weight}: {exc}")
    return font

# 行頭禁則（この文字では行を始めない）
KINSOKU_HEAD = set("、。，．・：；？！?!)]}）］｝〕〉》」』】ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶー〜…‥ゝゞヽヾ")
# 行末禁則（この文字では行を終えない）
KINSOKU_TAIL = set("([{（［｛〔〈《「『【")


# ---------------------------------------------------------------- utils
def load_styles(path=DEFAULT_STYLES):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["styles"] if isinstance(data, dict) else data


def find_style(styles, key):
    key = str(key).strip()
    for s in styles:
        if key in (s["id"], s["name"]):
            return s
    if key.isdigit():                      # 番号指定 (1始まり)
        i = int(key) - 1
        if 0 <= i < len(styles):
            return styles[i]
    cands = [s for s in styles if key in s["id"] or key in s["name"]]
    if len(cands) == 1:
        return cands[0]
    raise SystemExit(f"スタイルが見つかりません: {key}  (--list で一覧)")


def hex2rgba(c):
    c = c.lstrip("#")
    if len(c) == 6:
        c += "ff"
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4, 6))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(4))


def gradient_column(stops, h):
    """stops: [[pos(0-1), '#hex'], ...] -> list of RGBA (len h)"""
    st = sorted([(float(p), hex2rgba(c)) for p, c in stops])
    out = []
    for y in range(h):
        t = y / max(1, h - 1)
        if t <= st[0][0]:
            out.append(st[0][1]); continue
        if t >= st[-1][0]:
            out.append(st[-1][1]); continue
        for (p0, c0), (p1, c1) in zip(st, st[1:]):
            if p0 <= t <= p1:
                out.append(lerp(c0, c1, (t - p0) / max(1e-6, p1 - p0)))
                break
    return out


def paint_layer(size, paint, line_bands):
    """paint: '#hex' or {'type':'linear','stops':[...]} ; グラデは行ごとに縦方向に適用"""
    W, H = size
    if isinstance(paint, str):
        return Image.new("RGBA", size, hex2rgba(paint))
    stops = paint["stops"]
    img = Image.new("RGBA", size, hex2rgba(stops[0][1]))
    # 行ごとの帯 (y0,y1) にグラデを貼る。帯の外側は端色で延長。
    bands = sorted(line_bands)
    for i, (y0, y1) in enumerate(bands):
        h = max(2, y1 - y0)
        col = gradient_column(stops, h)
        strip = Image.new("RGBA", (1, h))
        strip.putdata(col)
        strip = strip.resize((W, h), Image.NEAREST)
        top_lim = 0 if i == 0 else (bands[i - 1][1] + y0) // 2
        bot_lim = H if i == len(bands) - 1 else (y1 + bands[i + 1][0]) // 2
        if y0 > top_lim:
            img.paste(Image.new("RGBA", (W, y0 - top_lim), col[0]), (0, top_lim))
        img.paste(strip, (0, y0))
        if bot_lim > y1:
            img.paste(Image.new("RGBA", (W, bot_lim - y1), col[-1]), (0, y1))
    return img


def colorize(mask, paint, bands):
    layer = paint_layer(mask.size, paint, bands)
    a = ImageChops.multiply(layer.getchannel("A"), mask)
    layer.putalpha(a)
    return layer


def scale_alpha(mask, k):
    if k == 1:
        return mask
    return mask.point(lambda v: min(255, int(v * k)))


def fill_small_holes(mask, max_area):
    try:
        import numpy as np
        from scipy import ndimage
    except ImportError:
        return mask
    a = np.asarray(mask)
    b = a >= 250
    holes = ndimage.binary_fill_holes(b) & ~b
    if not holes.any():
        return mask
    lab, n = ndimage.label(holes)
    areas = ndimage.sum(holes, lab, index=np.arange(1, n + 1))
    small = np.zeros(n + 1, bool)
    small[1:] = areas <= max_area
    keep = ndimage.binary_dilation(small[lab], iterations=2)
    out = a.copy()
    out[keep] = 255
    return Image.fromarray(out, "L")


# ---------------------------------------------------------------- layout
def char_adv(font, ch, spacing):
    return font.getlength(ch) + spacing


def line_width(font, line, spacing):
    if not line:
        return 0
    return sum(font.getlength(c) for c in line) + spacing * (len(line) - 1)


def wrap_text(text, font, spacing, max_w):
    out = []
    for para in text.split("\n"):
        if max_w is None or line_width(font, para, spacing) <= max_w:
            out.append(para); continue
        cur = ""
        for ch in para:
            if cur and line_width(font, cur + ch, spacing) > max_w:
                # 禁則処理: 行頭禁則文字は前の行にぶら下げ
                if ch in KINSOKU_HEAD:
                    cur += ch; continue
                carry = ""
                while cur and cur[-1] in KINSOKU_TAIL:
                    carry = cur[-1] + carry; cur = cur[:-1]
                out.append(cur); cur = carry + ch
            else:
                cur += ch
        out.append(cur)
    return out


# ---------------------------------------------------------------- render
def render(style, text, size=None, max_width=None, ss=2, pad=None, align="center",
           line_spacing=None):
    base = float(style.get("size", 96))
    size = float(size or base)
    k = size / base * ss                       # スタイル内 px 値 → 内部描画 px
    fpx = int(round(size * ss))
    font = load_typeface(style, fpx)
    spacing = style.get("letter_spacing", 0) * k
    lh = (line_spacing or style.get("line_spacing", 1.18)) * fpx

    strokes = style.get("strokes", [])          # outer -> inner
    widths = [s["width"] * k for s in strokes]
    R = sum(widths)                             # 外側シルエットの半径

    text = text.replace("\\n", "\n")
    mw = None
    if max_width:
        mw = max_width * ss - 2 * R
    lines = wrap_text(text, font, spacing, mw)

    glows = style.get("glow", []) or []
    if isinstance(glows, dict): glows = [glows]
    shadows = style.get("shadow", []) or []
    if isinstance(shadows, dict): shadows = [shadows]
    box = style.get("box")

    extra = R + 4
    for g in glows:
        extra = max(extra, R + g["radius"] * k * 3)
    for sh in shadows:
        ox, oy = sh.get("offset", [0, 0])
        extra = max(extra, R + (abs(ox) + abs(oy) + sh.get("blur", 0) * 3 + sh.get("spread", 0)) * k)
    if box:
        bp = box.get("pad", [24, 12])
        extra = max(extra, R + max(bp) * k + 4)
    M = int(math.ceil(extra)) + 8

    widths_l = [line_width(font, ln, spacing) for ln in lines]
    TW = max(widths_l) if widths_l else 0
    TH = lh * (len(lines) - 1) + fpx
    W = int(math.ceil(TW + 2 * M))
    H = int(math.ceil(TH + 2 * M))

    ascent, descent = font.getmetrics()
    # 行ごとの描画位置とグラデ帯（em 枠: ベースライン-0.88em 〜 +0.12em）
    pos, bands = [], []
    for i, ln in enumerate(lines):
        lw = widths_l[i]
        if align == "left":
            x = M
        elif align == "right":
            x = M + TW - lw
        else:
            x = M + (TW - lw) / 2
        baseline = M + i * lh + fpx * 0.88
        pos.append((x, baseline))
        bands.append((int(baseline - fpx * 0.88), int(baseline + fpx * 0.12)))

    dist_cache = {}

    def text_mask(stroke_r):
        if stroke_r > 0:
            try:
                import numpy as np
                from scipy import ndimage
            except ImportError:
                np = None
            if np is not None:
                # 塗りマスクからの距離で太らせる（文字同士の継ぎ目が出ない・角は丸ジョイン）
                if "d" not in dist_cache:
                    a = np.asarray(text_mask(0), dtype=np.float32) / 255.0
                    inside = a >= 0.5
                    dout = ndimage.distance_transform_edt(~inside)
                    # 境界ピクセルはカバレッジで補正（サブピクセル精度）
                    dout = np.where(inside, 0.5 - a, dout - 0.5 + (0.5 - a).clip(0, 0.5))
                    dist_cache["d"] = dout
                d = dist_cache["d"]
                m = np.clip(stroke_r - d + 0.5, 0.0, 1.0)
                return Image.fromarray((m * 255 + 0.5).astype(np.uint8), "L")
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        sw = int(round(stroke_r))
        for (x, by), ln in zip(pos, lines):
            cx = x
            for ch in ln:
                d.text((cx, by), ch, font=font, fill=255, anchor="ls",
                       stroke_width=sw, stroke_fill=255)
                cx += char_adv(font, ch, spacing)
        return m

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 背景帯（ナレーション用など）
    if box:
        bx0 = M + 0 - box.get("pad", [24, 12])[0] * k - R
        by0 = bands[0][0] - box.get("pad", [24, 12])[1] * k - R
        bx1 = M + TW + box.get("pad", [24, 12])[0] * k + R
        by1 = bands[-1][1] + box.get("pad", [24, 12])[1] * k + R
        bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(bl).rounded_rectangle([bx0, by0, bx1, by1],
                                             radius=box.get("radius", 10) * k,
                                             fill=hex2rgba(box.get("color", "#000000B0")))
        canvas = Image.alpha_composite(canvas, bl)

    outer = text_mask(R) if R > 0 else text_mask(0)

    # 影（offset/blur/spread、steps>1 で押し出し＝立体影）
    for sh in shadows:
        ox, oy = [v * k for v in sh.get("offset", [0, 0])]
        spread = sh.get("spread", 0) * k
        m = text_mask(R + spread) if spread else outer
        steps = int(sh.get("steps", 1))
        acc = Image.new("L", (W, H), 0)
        for s in range(1, steps + 1):
            t = s / steps
            acc = ImageChops.lighter(acc, ImageChops.offset(m, int(round(ox * t)), int(round(oy * t))))
        if sh.get("blur", 0):
            acc = acc.filter(ImageFilter.GaussianBlur(sh["blur"] * k))
        canvas = Image.alpha_composite(canvas, colorize(acc, sh.get("color", "#000000A0"), bands))

    # 外側グロー
    for g in glows:
        m = outer.filter(ImageFilter.GaussianBlur(g["radius"] * k))
        m = scale_alpha(m, g.get("strength", 1.0))
        canvas = Image.alpha_composite(canvas, colorize(m, g["color"], bands))

    # フチ（外→内）
    r = R
    for si, (s, w) in enumerate(zip(strokes, widths)):
        m = text_mask(r)
        if si > 0:
            # 内側フチの小さな「抜け穴」を埋め、外フチ色の点々（ゴミ）が出ないようにする
            m = fill_small_holes(m, (0.14 * fpx) ** 2)
        canvas = Image.alpha_composite(canvas, colorize(m, s.get("paint", s.get("color")), bands))
        r -= w

    # 塗り
    fill = style.get("fill", "#FFFFFF")
    canvas = Image.alpha_composite(canvas, colorize(text_mask(0), fill, bands))

    # 縮小（プリマルチプライドで縁の色にじみを防ぐ）
    if ss != 1:
        canvas = canvas.convert("RGBa").resize((max(1, W // ss), max(1, H // ss)),
                                               Image.LANCZOS).convert("RGBA")
    # 自動トリミング
    pad = style.get("pad", 12) if pad is None else pad
    a = canvas.getchannel("A").point(lambda v: 255 if v > 2 else 0)
    bb = a.getbbox()
    if bb:
        canvas = canvas.crop(bb)
    out = Image.new("RGBA", (canvas.width + 2 * pad, canvas.height + 2 * pad), (0, 0, 0, 0))
    out.paste(canvas, (pad, pad))
    return out


# ---------------------------------------------------------------- cli
def main():
    ap = argparse.ArgumentParser(description="日本語テロップ PNG レンダラー")
    ap.add_argument("--style", "-s", help="スタイル id / 日本語名 / 番号")
    ap.add_argument("--text", "-t", help="テキスト（改行は \\n）")
    ap.add_argument("--out", "-o", default="telop.png")
    ap.add_argument("--size", type=float, help="文字サイズ px（フチ等も比例して拡縮）")
    ap.add_argument("--max-width", type=int, help="最大幅 px（超えたら自動改行・禁則あり）")
    ap.add_argument("--align", choices=["center", "left", "right"], default="center")
    ap.add_argument("--line-spacing", type=float, help="行送り（文字サイズ比, 既定1.18）")
    ap.add_argument("--pad", type=int, help="トリミング後の余白 px（既定12）")
    ap.add_argument("--ss", type=int, default=2, help="スーパーサンプリング倍率（既定2）")
    ap.add_argument("--styles", default=DEFAULT_STYLES, help="styles.json のパス")
    ap.add_argument("--list", action="store_true", help="スタイル一覧")
    a = ap.parse_args()

    styles = load_styles(a.styles)
    if a.list:
        for i, s in enumerate(styles, 1):
            print(f"{i:02d}  {s['id']:<22} {s['name']:<16} {s.get('use','')}")
        return
    if not a.style or a.text is None:
        ap.error("--style と --text が必要です（一覧は --list）")
    st = find_style(styles, a.style)
    img = render(st, a.text, size=a.size, max_width=a.max_width, ss=a.ss, pad=a.pad,
                 align=a.align, line_spacing=a.line_spacing)
    img.save(a.out, optimize=True)
    print(f"{a.out}  {img.width}x{img.height}  style={st['id']} ({st['name']})")


if __name__ == "__main__":
    main()
