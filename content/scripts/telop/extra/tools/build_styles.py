#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate styles.json and registry.json for the extra telop pack.

Does not touch base/styles.json. Font fields are file names; telop.py
resolves them against content/scripts/telop/fonts (see fetch_fonts.py).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)          # extra/

F = {
    "R":  "MPLUSRounded1c-Black.ttf",
    "M1": "MPLUS1p-Black.ttf",
    "DE": "DelaGothicOne-Regular.ttf",
    "RK": "RocknRollOne-Regular.ttf",
    "RG": "ReggaeOne-Regular.ttf",
    "YU": "YuseiMagic-Regular.ttf",
    "ZN": "ZenMaruGothic-Black.ttf",
    "MO": "MochiyPopOne-Regular.ttf",
    "HA": "HachiMaruPop-Regular.ttf",
    "PO": "PottaOne-Regular.ttf",
    "RA": "RampartOne-Regular.ttf",
    "KW": "KiwiMaru-Medium.ttf",
    "KS": "KosugiMaru-Regular.ttf",
    "KD": "KaiseiDecol-Bold.ttf",
}
FN = {
    "R":  "Rounded Mplus 1c Black",
    "M1": "M PLUS 1p Black",
    "DE": "Dela Gothic One",
    "RK": "RocknRoll One",
    "RG": "Reggae One",
    "YU": "Yusei Magic",
    "ZN": "Zen Maru Gothic Black",
    "MO": "Mochiy Pop One",
    "HA": "Hachi Maru Pop",
    "PO": "Potta One",
    "RA": "Rampart One",
    "KW": "Kiwi Maru Medium",
    "KS": "Kosugi Maru",
    "KD": "Kaisei Decol Bold",
}

def g(*stops):
    n = len(stops)
    out = []
    for i, s in enumerate(stops):
        if isinstance(s, (list, tuple)):
            out.append([s[0], s[1]])
        else:
            out.append([round(i / (n - 1), 3), s])
    return {"type": "linear", "stops": out}

def S(c, w):
    return {"color": c, "width": w}

def GL(c, r, s=1.0):
    return {"color": c, "radius": r, "strength": s}

def SH(x, y, blur, c, steps=1, spread=0):
    d = {"offset": [x, y], "blur": blur, "color": c}
    if steps > 1:
        d["steps"] = steps
    if spread:
        d["spread"] = spread
    return d

SOFT = SH(0, 5, 6, "#00000088")
L = []

def add(id, name, use, sample, font, fill, strokes=(), glow=(), shadow=(),
        size=96, ls=-2, box=None, pool=True, inspiration="", sources=None, capcut=False):
    d = {
        "id": id, "name": name, "use": use, "sample": sample,
        "font": F[font], "font_index": 0, "font_name": FN[font], "size": size,
        "letter_spacing": ls, "fill": fill, "strokes": list(strokes),
        "glow": list(glow), "shadow": list(shadow),
        "pool": pool, "inspiration": inspiration, "capcut": capcut,
        "sources": sources or [],
    }
    if box:
        d["box"] = box
    L.append(d)

# ---- Variety-show feel (inspired by バラエティ telop categories; original designs) ----
add("dela_kiiro", "デラ_黄オレンジ",
    "極太のフック・一番言いたいポイント", "自動でくるくる巻いてくれる！", "DE",
    g("#FFF46A", [0.5, "#FFC21A"], "#FF8400"),
    [S("#3B1800", 6), S("#FFFFFF", 10)], shadow=[SOFT], ls=-1,
    inspiration="variety-show yellow→orange gradient, dark+white double outline (same spirit as 強調_黄オレンジ, Dela Gothic One)")

add("rockn_ao", "ロックン_青",
    "場面転換・クールな説明・信頼感", "挟んでボタンを押すだけだよ！", "RK",
    g("#A8E8FF", [0.5, "#3E9BFF"], "#1747D8"),
    [S("#081650", 6), S("#FFFFFF", 10)], shadow=[SOFT],
    inspiration="variety-show light→deep blue gradient, dark+white double outline")

add("reggae_pink", "レゲエ_ピンク",
    "かわいい・美容・ときめきの強調", "香りがする！", "RG",
    g("#FFD0F0", [0.5, "#FF52BC"], "#C4007A"),
    [S("#5A0038", 5), S("#FFFFFF", 9)], glow=[GL("#FF2EA6", 14, 1.3)],
    inspiration="variety-show pink fill with white stroke and soft pink outer glow")

add("zen_midori", "禅丸_緑光",
    "成功・おすすめ・爽やかな決め台詞", "これ、すごくいいよ！", "ZN",
    g("#E0FFD8", [0.55, "#6BF06B"], "#1EBE48"),
    [S("#0A380A", 5), S("#FFFFFF", 9)], glow=[GL("#2BFF6A", 12, 1.2), GL("#00C040", 20, 0.5)],
    inspiration="variety-show green gradient with neon-green outer glow")

add("mplus1p_aka", "エムプラス_赤",
    "注意・急いで・強く推す一言", "今だけこの値段だよ！", "M1",
    g("#FF8080", [0.5, "#FF1A1A"], "#BE0000"),
    [S("#3A0000", 5), S("#FFFFFF", 9)], shadow=[SOFT],
    inspiration="variety-show red pop, dark+white double outline, heavy gothic")

add("yusei_murasaki", "遊星_紫ネオン",
    "ちょっと特別・神秘・結果発表", "温度も切り替えられるよ！", "YU",
    g("#F3E2FF", [0.5, "#B26CFF"], "#7428EE"),
    [S("#2A0850", 5), S("#FFFFFF", 8)],
    glow=[GL("#B13BFF", 12, 1.3), GL("#7A00FF", 20, 0.55)], ls=0,
    inspiration="variety-show purple neon glow")

add("potta_honoo", "ポッタ_炎",
    "熱い・盛り上がり・限定感", "今だけ！", "PO",
    g("#FFF58A", [0.3, "#FFC000"], [0.65, "#FF5A00"], "#CF0E00"),
    [S("#4A0600", 6), S("#FFD24A", 2)],
    glow=[GL("#FF6A00", 12, 1.6), GL("#FF2000", 28, 0.85)],
    inspiration="variety-show fire/orange glow")

add("kaisei_kin", "解星_金",
    "高級・ご褒美・上質な印象", "とうあも愛用してるよ！", "KD",
    g("#FFF7CF", [0.32, "#F2D27A"], [0.52, "#B1802A"], [0.72, "#FFE7A0"], "#A06C18"),
    [S("#1A0F02", 6), S("#7A4E10", 2)],
    glow=[GL("#FFC94A", 10, 0.45)], shadow=[SH(0, 4, 6, "#000000AA")], ls=0,
    inspiration="variety-show gold/beige luxury serif")

add("yusei_shirofude", "遊星_白筆",
    "気合・本音・シンプルな一言", "ほんとにおすすめ！", "YU",
    "#FFFFFF",
    [S("#000000", 5)], shadow=[SH(3, 5, 3, "#000000B0")], ls=0,
    inspiration="variety-show plain white brush-ish hand lettering with a dark outline so it stays readable on light product cards")

add("mochi_kurofuchi", "もちポップ_黒縁",
    "ポップな強調・親しみやすい見出し", "自動でくるくる巻いてくれる！", "MO",
    g("#FFF9A8", [0.45, "#FFE000"], "#FFAE00"),
    [S("#1A1200", 8)], shadow=[SH(0, 7, 0, "#1A1200", steps=6)], ls=-1,
    inspiration="variety-show heavy black-outlined pop (hard shadow)")

add("rampart_lemon", "ランパート_レモン",
    "めちゃくちゃ目立つ短いフック", "今だけ！", "RA",
    g("#FFFDE8", [0.5, "#FFE44A"], "#FFC400"),
    [S("#2E1E00", 6), S("#FFFFFF", 8)], shadow=[SOFT], ls=-1,
    inspiration="variety-show heavy block pop, lemon yellow, double outline")

add("reggae_lime", "レゲエ_黄緑",
    "おすすめ・安心・ナチュラルな推し", "すごく使いやすいよ！", "RG",
    g("#F4FF96", [0.5, "#ABE63C"], "#58BC18"),
    [S("#1B4504", 5), S("#FFFFFF", 8)], shadow=[SOFT],
    inspiration="variety-show yellow-green gradient, dark+white double outline")

add("dela_cyan", "デラ_氷青",
    "涼しげ・テック・クリーンな印象", "温度も切り替えられるよ！", "DE",
    g("#EEFEFF", [0.6, "#86E5FF"], "#2CC2EE"),
    [S("#0D3A68", 6), S("#FFFFFF", 9)], glow=[GL("#5FE0FF", 14, 1.15)], ls=-1,
    inspiration="variety-show icy aqua with soft blue outer glow")

add("zen_berry", "禅丸_ベリー",
    "女性向け・美容・リッチなかわいさ", "とうあも愛用してるよ！", "ZN",
    g("#F8D0FF", [0.5, "#D24AFF"], "#8A00B8"),
    [S("#3A0050", 5), S("#FFFFFF", 9)], glow=[GL("#D24AFF", 12, 1.1)],
    inspiration="variety-show berry purple, white stroke, soft glow")

add("potta_sunset", "ポッタ_夕焼け",
    "やさしく目立つCTA・夕方っぽい暖かさ", "黄色いカバンのマークから買えるよ", "PO",
    g("#FFE0C4", [0.5, "#FF7A5A"], "#E83040"),
    [S("#4A1008", 5), S("#FFFFFF", 9)], shadow=[SOFT],
    inspiration="variety-show sunset rose/coral, not the same yellow as the favorite")

add("rockn_gin", "ロックン_銀",
    "しっかりめ・特番感・落ち着いた強調", "公式のカールアイロンだよ！", "RK",
    g("#FFFFFF", [0.42, "#D2D2D2"], [0.52, "#7E7E7E"], [0.78, "#C9C9C9"], "#F4F4F4"),
    [S("#151515", 6), S("#F0F0F0", 4)], shadow=[SOFT],
    inspiration="variety-show silver/chrome luxury, not gold")

# ---- CapCut-inspired (looks only; no CapCut assets or paid fonts) ----
SRC_SHIROKURO = [
    "https://chiripoteto.com/2026/03/05/capcut_telop/",
    "https://www.blue-moon.jp/capcut-telop-how-to-add/",
    "https://studio.monoist.work/entry/add-texts-at-capcut",
]
SRC_KIIRO = [
    "https://www.capcut.com/ja-jp/resource/caption-style",
    "https://www.blue-moon.jp/capcut-telop-how-to-add/",
]
SRC_PINK = [
    "https://chiripoteto.com/2026/03/10/capcut_cutetelop/",
]
SRC_ZABUTON = [
    "https://oiuy.net/archives/49538",
    "https://studio.monoist.work/entry/add-texts-at-capcut",
    "https://chiripoteto.com/2026/03/10/capcut_cutetelop/",
]
SRC_CUTE = [
    "https://chiripoteto.com/2026/03/10/capcut_cutetelop/",
    "https://goodfreefonts.com/6768/",
]
SRC_GRAD = [
    "https://www.capcut.com/ja-jp/resource/gradient-text",
]

add("capcut_shirokuro", "キャプカット_白黒縁",
    "どの背景でも読む字幕・基本の話し言葉", "黄色いカバンのマークから買えるよ", "M1",
    "#FFFFFF",
    [S("#000000", 8)], shadow=[SH(2, 3, 2, "#00000099")], ls=-1,
    inspiration="CapCut default look: white fill + thick black outline (白文字＋黒縁). M PLUS 1p Black as a free stand-in for the paid 新ゴ Pro Heavy used in past CapCut projects.",
    sources=SRC_SHIROKURO, capcut=True)

add("capcut_kiiro", "キャプカット_黄強調",
    "スマホで一番読ませたい強調字幕", "今だけこの値段だよ！", "M1",
    g("#FFF9A8", [0.45, "#FFE000"], "#FFAE00"),
    [S("#1A1200", 8)], shadow=[SH(0, 4, 2, "#000000AA")], ls=-1,
    inspiration="CapCut/TikTok 'most readable' mobile look: vivid yellow bold type with a strong black outline.",
    sources=SRC_KIIRO, capcut=True)

add("capcut_pinkfuchi", "キャプカット_白ピンク縁",
    "かわいい字幕・美容系のひと言", "香りがする！", "ZN",
    "#FFFFFF",
    [S("#FF4FA8", 8)], glow=[GL("#FF8AD0", 10, 0.8)], shadow=[SH(0, 3, 3, "#00000066")],
    inspiration="CapCut cute-telop tip: white fill + pink outline (白文字＋ピンク縁).",
    sources=SRC_PINK, capcut=True)

add("zabuton_kuro", "座布団_黒帯",
    "複雑な画面でも読ませる帯つき字幕", "黄色いカバンのマークから買えるよ", "M1",
    "#FFFFFF",
    [], shadow=[], ls=0,
    box={"color": "#000000E6", "pad": [22, 12], "radius": 16},
    inspiration="CapCut 座布団テロップ / テキスト背景: white text on a rounded black band.",
    sources=SRC_ZABUTON, capcut=True)

add("zabuton_pastel", "座布団_ピンク帯",
    "美容・Vlog向けのやさしい帯つき字幕", "自動でくるくる巻いてくれる！", "ZN",
    "#4A2040",
    [], shadow=[], ls=-1,
    box={"color": "#FFD6E8F0", "pad": [28, 16], "radius": 20},
    inspiration="CapCut cute background-box tip: dark text on a pastel pink rounded band, beauty/vlog feel.",
    sources=SRC_ZABUTON + SRC_PINK, capcut=True)

add("hachi_momo", "はち丸_桃色",
    "ゆるふわ・美容・親しみやすい見出し", "とうあも愛用してるよ！", "HA",
    g("#FFEAF5", [0.55, "#FFB0D8"], "#FF6AB0"),
    [S("#8A2048", 5), S("#FFFFFF", 8)], glow=[GL("#FF8AD0", 12, 0.9)], ls=0,
    inspiration="CapCut 丸文字・ゆるふわ系 (blogs often name ZEN丸ゴシック / cute rounded). Hachi Maru Pop with peach-pink.",
    sources=SRC_CUTE, capcut=True)

add("kiwi_mint", "キウイ_ミント",
    "やさしく清潔感のある丸文字", "すごく使いやすいよ！", "KW",
    g("#E8FFF6", [0.55, "#7EF0C8"], "#1DBA88"),
    [S("#0A4A38", 5), S("#FFFFFF", 8)], shadow=[SOFT], ls=0,
    inspiration="CapCut rounded-gothic / soft vlog palette, mint green, Kiwi Maru.",
    sources=SRC_CUTE, capcut=True)

add("kosugi_sora", "こすぎ_空色",
    "やわらかい丸ゴシックの説明・CTA", "黄色いカバンのマークから買えるよ", "KS",
    g("#C6F2FF", "#55C2FF"),
    [S("#0A3A68", 6), S("#FFFFFF", 9)], shadow=[SH(0, 6, 0, "#1C66CC"), SH(0, 9, 7, "#00000066")], ls=0,
    inspiration="CapCut rounded gothic (Kosugi Maru) with sky-blue pop outline, close to variety ポップ_空色.",
    sources=SRC_CUTE, capcut=True)

add("mochi_pastel", "もちポップ_パステル",
    "弾むようなかわいい強調", "自動でくるくる巻いてくれる！", "MO",
    g("#FFF6E8", [0.5, "#FFD0A8"], "#FF9A7A"),
    [S("#8A4030", 5), S("#FFFFFF", 9)], glow=[GL("#FFC8A0", 12, 0.8)], ls=-1,
    inspiration="CapCut ポップ・バラエティ系 / cute rounded pop (Mochiy Pop One is a free stand-in for paid/Pro cute display faces).",
    sources=SRC_CUTE, capcut=True)

add("mplus_metal", "メタル_黄赤",
    "金属っぽい黄〜赤の太字強調", "今だけこの値段だよ！", "R",
    g("#FFF8A0", [0.35, "#FFD000"], [0.65, "#FF6A00"], "#E01010"),
    [S("#3A0A00", 4), S("#FFE89A", 3), S("#FFFFFF", 8)], shadow=[SOFT],
    inspiration="Look inspired by the recurring CapCut text effect 'ART JP METAL M8 BRIGHT YELLOW RED BOLD' in past projects: yellow→red metal gradient, bright highlight stroke. Original effect/assets were not copied.",
    sources=SRC_GRAD, capcut=True)

add("aka_shirofuchi", "強調_赤白縁",
    "キーワードだけ赤で目立たせる", "今だけ！", "M1",
    g("#FF6A6A", [0.5, "#EC1D1D"], "#B40014"),
    [S("#FFFFFF", 8)], shadow=[SH(0, 4, 4, "#00000099")], ls=-1,
    inspiration="CapCut emphasis-word look from past projects: red fill around #EC1D1D with a white outline.",
    sources=SRC_SHIROKURO, capcut=True)

# ----- write -----
styles_doc = {
    "version": 1,
    "units": "px（size 基準。--size 変更時はフチ・影・グローも比例拡縮）",
    "fill_format": "'#RRGGBB(AA)' または {type:linear, stops:[[0-1位置, 色],...]}（各行の上→下）",
    "strokes_order": "outer→inner（width は各フチの太さ）",
    "renderer": "../base/telop.py",
    "fonts": "ファイル名。../fonts/ に fetch_fonts.py が置く。Cherry Bomb One は使わない。",
    "note": "base/styles.json は変更しない。ここは追加スタイル。",
    "styles": L,
}
json.dump(styles_doc, open(os.path.join(ROOT, "styles.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# registry includes the approved favorite from the original pack
fav = {
    "id": "kyouchou_yellow",
    "name": "強調_黄オレンジ",
    "pack": "original",
    "pack_path": "../base/styles.json",
    "pool": True,
    "font_name": "Rounded Mplus 1c Black",
    "size": 96,
    "fill": g("#FFF46A", [0.5, "#FFC21A"], "#FF8400"),
    "strokes": [S("#3B1800", 6), S("#FFFFFF", 10)],
    "glow": [],
    "shadow": [SOFT],
    "inspiration": "Approved favorite for TYMO shop videos.",
    "capcut": False,
    "sources": [],
    "use": "一番言いたいポイント・特集タイトルの強調",
}
reg_styles = [fav]
for s in L:
    reg_styles.append({
        "id": s["id"], "name": s["name"], "pack": "extra",
        "pack_path": "styles.json",
        "pool": bool(s.get("pool", True)),
        "font_name": s["font_name"], "font": s["font"],
        "size": s["size"], "fill": s["fill"], "strokes": s["strokes"],
        "glow": s["glow"], "shadow": s["shadow"],
        "inspiration": s.get("inspiration", ""),
        "capcut": bool(s.get("capcut")),
        "sources": s.get("sources", []),
        "use": s.get("use", ""),
    })

registry = {
    "version": 1,
    "original_pack": "../base",
    "extra_pack": ".",
    "renderer": "../base/telop.py",
    "favorite": "kyouchou_yellow",
    "default_size_large": 101,
    "band": {"y0": 560, "y1": 1000, "centre": 800},
    "max_width": 932,
    "pool": "curated = favorite + new styles with pool=true",
    "styles": reg_styles,
}
json.dump(registry, open(os.path.join(ROOT, "registry.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(L), "new styles;", sum(1 for s in reg_styles if s["pool"]), "in curated pool")
for s in L:
    print(f"  {s['id']:<22} {s['name']:<16} {s['font_name']}")
