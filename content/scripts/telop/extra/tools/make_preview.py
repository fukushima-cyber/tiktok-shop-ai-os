#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the あア grid (black) and, if a frame image is present, the spoken-line contact sheet."""
import os, sys

EXTRA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.dirname(EXTRA)
BASE = os.path.join(PACK, "base")
sys.path.insert(0, BASE)
sys.path.insert(0, EXTRA)
import telop, pick_style
from PIL import Image, ImageDraw, ImageFont

ROOT = EXTRA
FRAME = os.path.join(ROOT, "frame_tymo_clean.jpg")
SIZE_LARGE = 101          # int(round(78*1.3)) from telops_v7e.py
MAX_W = 932
BAND_C = 800
CROP_Y0, CROP_Y1 = 430, 1250   # product + telop band, full 1080 width (real size)

def _label_font_path():
    fonts = os.path.join(PACK, "fonts")
    candidates = [
        os.path.join(fonts, "NotoSerifJP[wght].ttf"),
        os.path.join(fonts, "MPLUS1p-Black.ttf"),
        os.path.join(fonts, "KosugiMaru-Regular.ttf"),
        os.path.join(fonts, "MPLUSRounded1c-Black.ttf"),
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None

LABEL_FONT = _label_font_path()

SAMPLE_AA = "あア"
# Spoken lines, pre-broken so they stay in the 932px / ~400px band at 101px
LINE_A = "黄色いカバンの\nマークから買えるよ"
LINE_B = "自動でくるくる\n巻いてくれる！"


def label_font(px):
    if not LABEL_FONT:
        return ImageFont.load_default()
    try:
        return ImageFont.truetype(LABEL_FONT, px, index=0)
    except Exception:
        return ImageFont.load_default()


def styles_in_order():
    """Favorite first, then extra styles, matching the registry."""
    reg = pick_style.load_registry()
    all_st = {s["id"]: s for s in pick_style.load_all_styles()}
    return [all_st[s["id"]] for s in reg["styles"]]


def render_aa(st, size=108):
    return telop.render(st, SAMPLE_AA, size=size, pad=8, ss=2)


def make_grid(path):
    styles = styles_in_order()
    cols = 6
    rows = (len(styles) + cols - 1) // cols
    cell_w, cell_h = 320, 280
    pad = 16
    header_h = 64
    W = pad + cols * cell_w + pad
    H = header_h + pad + rows * cell_h + pad
    canvas = Image.new("RGB", (W, H), (12, 12, 14))
    d = ImageDraw.Draw(canvas)
    title_f = label_font(28)
    sub_f = label_font(16)
    name_f = label_font(15)
    d.text((pad, 16), "テロップスタイル追加パック  （あア）", font=title_f, fill=(240, 240, 240))
    d.text((pad, 48), "左上はお気に入りの強調_黄オレンジ。他は新しいスタイル。商用利用できるフリーフォントのみ。",
           font=sub_f, fill=(160, 160, 165))

    for i, st in enumerate(styles):
        r, c = divmod(i, cols)
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h
        # inner black tile
        tile = Image.new("RGB", (cell_w - 8, cell_h - 8), (0, 0, 0))
        try:
            aa = render_aa(st)
        except Exception as e:
            print("FAIL aa", st["id"], e)
            continue
        # fit aa into the upper part of the tile
        max_tw, max_th = cell_w - 40, cell_h - 86
        sc = min(1.0, max_tw / aa.width, max_th / aa.height)
        if sc < 1:
            aa = aa.resize((max(1, int(aa.width * sc)), max(1, int(aa.height * sc))), Image.LANCZOS)
        tx = (tile.width - aa.width) // 2
        ty = 16 + (max_th - aa.height) // 2
        tile_rgba = tile.convert("RGBA")
        tile_rgba.alpha_composite(aa, (tx, ty))
        tile = tile_rgba.convert("RGB")
        td = ImageDraw.Draw(tile)
        caption = f"{st['name']}  {st['id']}"
        # wrap caption if needed
        tw = td.textlength(caption, font=name_f)
        cy = tile.height - 36
        if tw > tile.width - 16:
            caption = st["name"]
        td.text(((tile.width - td.textlength(caption, font=name_f)) / 2, cy),
                caption, font=name_f, fill=(200, 200, 200))
        canvas.paste(tile, (x0 + 4, y0 + 4))

    canvas.save(path, quality=92, optimize=True)
    print("grid", canvas.size, path)


def stack_lines(st, text, size=SIZE_LARGE):
    """Stack like telops_v7e, except box/座布団 styles which must be one render so the band stays together."""
    text = text.replace("\\n", "\n")
    if st.get("box"):
        return telop.render(st, text, size=size, pad=0, ss=2, line_spacing=1.12)
    lines = [ln for ln in text.split("\n") if ln]
    imgs = [telop.render(st, ln, size=size, pad=0, ss=2) for ln in lines]
    W = max(i.width for i in imgs)
    ov = 12
    while len(imgs) > 1 and sum(i.height for i in imgs) - ov * (len(imgs) - 1) > 400:
        ov += 1
        if ov > 40:
            break
    H = sum(i.height for i in imgs) - ov * (len(imgs) - 1)
    c = Image.new("RGBA", (W, H))
    y = 0
    for i in imgs:
        c.alpha_composite(i, ((W - i.width) // 2, y))
        y += i.height - ov
    return c


def compose_frame(st, text, bg):
    """Render spoken lines at real 101px and place at centre y=800 on a 1080x1920 TYMO frame."""
    frame = bg.copy().convert("RGBA")
    img = stack_lines(st, text)
    x = (1080 - img.width) // 2
    y = BAND_C - img.height // 2
    if y < 560:
        y = 560
    if y + img.height > 1100:
        y = max(520, 1100 - img.height)
    frame.alpha_composite(img, (x, y))
    return frame, img.size


def make_tymo_sheet(path):
    if not os.path.isfile(FRAME):
        print("skip tymo sheet (frame not in the pack):", FRAME)
        return []
    styles = styles_in_order()
    bg = Image.open(FRAME).convert("RGB")
    # Two phrases, alternated so both appear; every style also gets a name label
    phrases = [LINE_A, LINE_B]
    crops = []
    info = []
    for i, st in enumerate(styles):
        text = phrases[i % 2]
        fr, (tw, th) = compose_frame(st, text, bg)
        crop = fr.crop((0, CROP_Y0, 1080, CROP_Y1))
        # name bar at top of crop
        bar_h = 48
        bar = Image.new("RGBA", (1080, bar_h), (0, 0, 0, 200))
        bd = ImageDraw.Draw(bar)
        nf = label_font(26)
        flag = "お気に入り  " if st["id"] == "kyouchou_yellow" else ""
        label = f"{flag}{st['name']}   {st['id']}   {st.get('font_name','')}   {tw}x{th}px @101"
        bd.text((16, 8), label, font=nf, fill=(255, 255, 255, 255))
        out = crop.convert("RGBA")
        out.alpha_composite(bar, (0, 0))
        crops.append(out.convert("RGB"))
        flag_w = "WIDE" if tw > MAX_W else ("TALL" if th > 440 else "OK")
        info.append((st["id"], text.replace("\n", "/"), tw, th, flag_w))
        print(f"  tymo {st['id']:<22} {flag_w} {tw}x{th}  {text.replace(chr(10),'/')}")

    cols = 3
    rows = (len(crops) + cols - 1) // cols
    cw, ch = crops[0].size  # 1080 x (CROP_Y1-CROP_Y0) — real pixel size of the band
    gap = 16
    header_h = 72
    W = gap + cols * (cw + gap)
    H = header_h + gap + rows * (ch + gap)
    sheet = Image.new("RGB", (W, H), (24, 24, 26))
    d = ImageDraw.Draw(sheet)
    tf = label_font(32)
    sf = label_font(20)
    d.text((gap, 14), "サンプル行（実サイズ 101px / 最大幅932px）を TYMO のフレームに重ねたもの", font=tf, fill=(240, 240, 240))
    d.text((gap, 48), "帯は y560–1000、中央 y800。「黄色いカバンのマークから買えるよ」と「自動でくるくる巻いてくれる！」を交互に表示。縮小せず、クロップして並べています。",
           font=sf, fill=(170, 170, 175))
    for i, im in enumerate(crops):
        r, c = divmod(i, cols)
        sheet.paste(im, (gap + c * (cw + gap), header_h + gap + r * (ch + gap)))
    # JPEG of a very large sheet — use reasonable quality
    sheet.save(path, quality=85, optimize=True, subsampling=1)
    print("tymo sheet", sheet.size, path)
    over = [x for x in info if x[4] != "OK"]
    if over:
        print("SIZE WARNINGS:")
        for row in over:
            print(" ", row)
    return info


def main():
    os.makedirs(os.path.join(ROOT, "samples"), exist_ok=True)
    make_grid(os.path.join(ROOT, "preview_grid.jpg"))
    make_tymo_sheet(os.path.join(ROOT, "preview_tymo.jpg"))
    # also save a lighter send-size of the grid
    g = Image.open(os.path.join(ROOT, "preview_grid.jpg"))
    g.save(os.path.join(ROOT, "preview_grid_send.jpg"), quality=80, optimize=True)
    print("done")


if __name__ == "__main__":
    main()
