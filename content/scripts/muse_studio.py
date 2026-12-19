#!/usr/bin/env python3
"""
TikTok Shop × Meta Muse 2 Prompt Compiler & Blueprint Engine (`muse_studio.py` / OS v6.0)

Muse Image 2（`@Image1..N` 商品ロック・2K・9:16 キーフレーム生成）と
Muse Video 2（マルチショット `Shot 1..N`・ネイティブ同期音声/Foley・9:16 動画生成）に完全特化したプロンプト＆構成コンパイラ。

使い方:
  1) 商材から5つの異なる切り口（毎回同じ台本にならない角度バリエーション）を一覧出力:
     python3 content/scripts/muse_studio.py angles --product "カームセブン" --benefits "白くて濃厚なのに水みたいに伸びる,朝メイク前にベタつかない,無香料・CICA・ナイアシンアミド配合"

  2) 指定アングルで Muse Image 2 + Muse Video 2 完全プロンプトパック（JSON + Markdown）を生成:
     python3 content/scripts/muse_studio.py compile \
       --product "カームセブン" \
       --brand "KINUI" \
       --category "美容液" \
       --pain "朝のメイク前にとろみ美容液を使うとベタついてファンデがヨレる" \
       --surprise "乳液みたいに真っ白で濃厚なのに、肌に広げた瞬間スッと水みたいにほどけて白残りしない" \
       --benefit "しっとりツヤが出るのに表面がペタつかず、すぐ化粧できてゆらぎやすい時期の毎日ケアに使いやすい" \
       --spec "無香料、CICA・ナイアシンアミド・PDRN配合、清潔なスポイト容器" \
       --angle-id gap_surprise \
       --mode pro_3clip \
       --persona faceless_hand \
       --offer none \
       --out-dir ./output/muse2_calm7
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CONTENT_DIR = SCRIPT_DIR.parent
DATA_DIR = CONTENT_DIR / "data"
VIDEOS_DB_PATH = DATA_DIR / "winning_videos_100.json"
STRUCT_INDEX_PATH = DATA_DIR / "structure_index.v1.json"
PROOF_PROFILES_PATH = DATA_DIR / "proof_profiles.v1.json"
UNIVERSAL_PATTERNS_PATH = DATA_DIR / "universal_patterns.json"

PHARMA_NG_RE = re.compile(
    r"治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|"
    r"ニキビが治|毛穴が消|絶対|必ず|誰でも|一晩で|"
    r"(効果|実感|満足|解決|改善)\s*(100%|１００％)|(100%|１００％)\s*(治|消|効|解決|改善|落ち)"
)
DISCLAIMER_NG_RE = re.compile(r"個人の感想です|個人差があります")
OFFER_WORD_RE = re.compile(
    r"セール|半額|[0-9０-９]+[%％]\s*(オフ|off|OFF)|バグ価格|激安|爆安|値下げ|"
    r"期間限定|今日だけ|今だけ|残り[0-9０-９]+(日|時間)|通常価格に戻"
)
BANNED_SLOP_BUZZWORDS = (
    "8k", "4k", "hyper-realistic", "hyperrealistic", "unreal engine",
    "octane render", "masterpiece", "trending on artstation", "ultra hd",
    "award-winning", "photorealistic perfection",
)

# 6 Distinct Persuasion Angles so repeated runs on the SAME product (e.g. Calm-7) NEVER produce identical scripts!
ANGLE_ARCHETYPES: dict[str, dict[str, Any]] = {
    "gap_surprise": {
        "id": "gap_surprise",
        "universal_pattern": "G03",
        "label": "見た目ギャップ逆転型（濃そうなのに水みたいに消える等）",
        "hook_formula": "第一印象の見た目と実際の使用感の強烈なギャップで0.8秒目に指を止める",
        "best_when": "液色・粘度・サイズ・断面に視覚的ギャップがある商材（通常期の王道）",
        "lighting": "Bright natural morning daylight from a side window hitting a clean travertine bathroom vanity, crisp specular reflections, realistic contact shadows",
    },
    "morning_pain": {
        "id": "morning_pain",
        "universal_pattern": "G07",
        "label": "日常の失敗場面ピンポイント救済型（朝メイク前のヨレ・外出先の電池切れ等）",
        "hook_formula": "誰もが経験した『あの時間帯のイラッとする失敗』を冒頭1.5秒で突きつける",
        "best_when": "使う時間帯や具体的な失敗シーンが明確な商材",
        "lighting": "Soft warm 8:00 AM window sunlight across a lived-in Japanese dressing mirror and tidy wooden counter, shallow depth of field",
    },
    "skeptic_flip": {
        "id": "skeptic_flip",
        "universal_pattern": "G04",
        "label": "正直レビュー・買う前の不安裏返し型（重そう？小さい？を実演で覆す）",
        "hook_formula": "買う前に誰もが迷う最大の懸念・低評価ポイントを最初に認めてから実演で覆す",
        "best_when": "SNSでよく見るが『実際どうなん？』と疑われている商材・2本目以降のバリエーション",
        "lighting": "Clean neutral daylight in a minimalist Japanese apartment tabletop, honest close-up smartphone UGC framing without beauty filters",
    },
    "stop_regret": {
        "id": "stop_regret",
        "universal_pattern": "G10",
        "label": "一度やめて戻ったリピート本音型（他へ浮気して分かった手放せない理由）",
        "hook_formula": "『一度やめて後悔した』『結局これに戻った』という実体験の重みで信頼を取る",
        "best_when": "リピート率が高い消耗品・スキンケア・食品・日用品",
        "lighting": "Golden-hour late afternoon sunlight entering a tidy Japanese washroom shelf, warm authentic skin tones, grounded handheld camera",
    },
    "time_saving_hack": {
        "id": "time_saving_hack",
        "universal_pattern": "G07",
        "label": "3秒時短・ストレスゼロ実演型（手間抜き・ワンタッチ完結）",
        "hook_formula": "面倒な工程がこれ1つで終わる気持ちよさをテンポ良く見せる",
        "best_when": "ガジェット・調理・掃除・オールインワン系・携帯ミスト",
        "lighting": "Crisp bright overhead kitchen or desk task lighting mixed with natural daylight, high-contrast surface detail, zero clutter",
    },
    "sale_urgency": {
        "id": "sale_urgency",
        "universal_pattern": "G23",
        "label": "公式セール・買い時速報型（※セール確認時のみ解禁）",
        "hook_formula": "普段迷っていた人へ『今この条件で買える』理由と実演を同時にぶつける",
        "best_when": "トクトクSALE・ブラックフライデー・公式クーポン等の一次根拠がある時限定",
        "lighting": "Punchy bright daylight close-up with dynamic handheld push-in on the hero package and active texture proof",
    },
}

# Genre -> Physical Visual Blueprints for Muse Image 2 & Muse Video 2 (works even when DB has 0 videos of that product!)
GENRE_VISUAL_PHYSICS: dict[str, dict[str, Any]] = {
    "skincare_serum": {
        "camera_lens": "iPhone 16 Pro vertical 9:16 UGC framing paired with 85mm macro f/2.8 close-ups for liquid and skin texture",
        "keyframe_1_visual": "The exact product bottle from @Image1 resting on a clean sunlit Japanese washbasin counter beside its open box; a manicured feminine hand twists open the cap and lifts the dropper/applicator so the rich serum glistens at the tip",
        "keyframe_2_visual": "Macro close-up of the back of a healthy Japanese woman's hand under soft side window light, a plump drop of serum matching @Image2 poised on bare skin with crisp specular highlight",
        "keyframe_3_visual": "Hero two-shot of the exact bottle and package from @Image1 held cleanly in a Japanese woman's hand at chest level in a bright room, label typography sharp and legible, lower-left corner clean for TikTok cart UI",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Tight vertical close-up of the bottle from @Image1 on a sunlit vanity; fingers briskly twist the cap and pull the dropper upward, revealing thick glistening serum on the glass pipette.",
            "Shot 2 (1.8–4.0s): Hard cut to macro angle as the pipette releases one plump, rich drop onto the back of a clean hand.",
            "Shot 3 (4.0–6.0s): Subtle push-in as the hand tilts slightly, showing the surprising viscosity and sheen of the drop before spreading.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.2s): Macro close-up starting from Keyframe 2; index and middle fingers glide smoothly across the drop in one fluid sweep, melting the opaque texture into a sheer watery veil.",
            "Shot 2 (2.2–4.2s): Hard cut to a slightly wider hand angle tilting toward the window light, revealing a fresh hydrated dewy glow with zero white residue.",
            "Shot 3 (4.2–6.0s): Crisp close-up of fingertips lightly tapping the hydrated skin surface and lifting cleanly away with zero sticky stringiness.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): Medium close-up of the bottle from @Image1 being picked up cleanly from the tidy vanity shelf, showing the hygienic dropper and clean label.",
            "Shot 2 (2.0–4.0s): Hard cut to macro rack-focus across the front label of @Image1 catching soft natural daylight.",
            "Shot 3 (4.0–6.0s): Hero shot from Keyframe 3 holding @Image1 steady in frame while the other hand gestures subtly toward the bottom-left shopping cart area.",
        ],
        "foley_1": "Crisp glass cap twist, subtle liquid suction sound from pipette, quiet morning room tone.",
        "foley_2": "Soft silky skin glide sound, light clean finger tap, natural room acoustics.",
        "foley_3": "Gentle glass bottle pick-up click, warm conversational room tone.",
    },
    "cosmetics_color": {
        "camera_lens": "Vertical 9:16 smartphone UGC camera + 60mm macro f/2.8 swatch optics with true-to-life color rendering",
        "keyframe_1_visual": "The exact cosmetic item from @Image1 opened in a Japanese woman's hand under bright natural window daylight, showing the applicator tip and rich pigment close up",
        "keyframe_2_visual": "Macro swatch on fair-warm Japanese inner wrist/back of hand matching @Image2, crisp pigment edge and natural glossy/velvet finish",
        "keyframe_3_visual": "Hero close-up of the cosmetic case and box from @Image1 held neatly in hand with clean lower-left space",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Tight close-up of @Image1 clicking open in hand, pulling out the applicator tip loaded with fresh pigment.",
            "Shot 2 (1.8–3.9s): Hard cut to macro view of the applicator gliding a single vivid stroke onto clean skin.",
            "Shot 3 (3.9–6.0s): Close-up tilt under window light showing the immediate color payoff and texture.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.1s): Macro shot starting from Keyframe 2 as a fingertip gently blends the edge of the swatch smoothly without patchiness.",
            "Shot 2 (2.1–4.2s): Hard cut to a clean tissue lightly pressing once against the set finish, showing minimal transfer and lasting sheen.",
            "Shot 3 (4.2–6.0s): Slow wrist turn catching natural daylight to highlight the dimensional finish.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): Compact/tube from @Image1 slipping effortlessly into a small everyday makeup pouch.",
            "Shot 2 (2.0–4.0s): Hard cut to macro front view of @Image1 label and shade details.",
            "Shot 3 (4.0–6.0s): Steady hero hold of @Image1 from Keyframe 3 with a subtle gesture toward bottom-left.",
        ],
        "foley_1": "Crisp cosmetic cap click, smooth velvet applicator swipe.",
        "foley_2": "Light fingertip blend, soft tissue press, natural room tone.",
        "foley_3": "Soft pouch zip/touch, crisp case click.",
    },
    "spray_mist_fragrance": {
        "camera_lens": "Vertical 9:16 35mm f/1.8 backlit natural sunlight setup to capture ultra-fine mist particles clearly",
        "keyframe_1_visual": "The exact spray/mist bottle from @Image1 held against warm backlit morning sunlight with a darker neutral wall behind so fine micro-mist is clearly visible",
        "keyframe_2_visual": "Close-up of @Image1 mid-spray releasing an ultra-fine cloud of micro-droplets that disperses evenly without heavy wet drips",
        "keyframe_3_visual": "Hero shot of @Image1 beside a compact daily bag/pouch showing portable size and crisp front label",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Backlit close-up of a finger pressing the nozzle of @Image1 once, releasing a photogenic cloud of ultra-fine mist in natural sunbeams.",
            "Shot 2 (1.8–3.8s): Hard cut to macro view of the bottle silhouette and fine mist hanging softly in the air without large droplets.",
            "Shot 3 (3.8–6.0s): Clean medium close-up pulling @Image1 out of its box on a sunlit wooden dresser.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.0s): Light mist settling onto hair/wrist from 20cm away, leaving an airy natural sheen without wetness.",
            "Shot 2 (2.0–4.0s): Hard cut to slipping @Image1 smoothly into a small handbag side pocket to prove everyday portability.",
            "Shot 3 (4.0–6.0s): Close-up rotating @Image1 in hand so the glass/bottle finish catches daylight.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): One final crisp backlit spritz from @Image1.",
            "Shot 2 (2.0–4.0s): Macro focus on the exact front typography of @Image1.",
            "Shot 3 (4.0–6.0s): Steady hero frame from Keyframe 3 with clean lower-left space for cart link.",
        ],
        "foley_1": "Crisp airy atomizer spritz ('psshh'), subtle morning room ambience.",
        "foley_2": "Soft fabric rustle of handbag pocket, gentle glass handling.",
        "foley_3": "Light clean mist spritz, warm room tone.",
    },
    "food_cooking": {
        "camera_lens": "Vertical 9:16 35mm f/2.0 warm appetizing kitchen daylight + 65mm macro for sizzling crust and juicy cross-section",
        "keyframe_1_visual": "The exact food package from @Image1 opened on a clean wooden Japanese kitchen counter beside raw/pre-cooked pieces arranged neatly on a skillet",
        "keyframe_2_visual": "Appetizing macro shot matching @Image2 of freshly cooked golden-brown food on a ceramic plate being split open with wooden chopsticks, steam rising",
        "keyframe_3_visual": "Hero shot of the package from @Image1 beside the plated hot dish on a sunlit dining table",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Appetizing macro cold-open of chopsticks lifting a freshly cooked golden piece with visible steam rising.",
            "Shot 2 (1.8–3.8s): Hard cut to opening the package from @Image1 and placing pieces directly into a hot pan—showing zero prep hassle.",
            "Shot 3 (3.8–6.0s): Close-up of sizzling pan surface with lid lifting in a burst of fragrant white steam.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.2s): Macro close-up starting from Keyframe 2 as chopsticks press and split the crispy exterior, revealing juicy filling/texture inside.",
            "Shot 2 (2.2–4.2s): Hard cut to dipping/lifting a piece up toward camera, crisp crust and steam catching natural window light.",
            "Shot 3 (4.2–6.0s): Plated serving shot on a tidy Japanese dining table showing generous portion size.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): Compact freezer/pantry storage view of @Image1 showing how neatly it stocks at home.",
            "Shot 2 (2.0–4.0s): Hard cut to crisp front view of package @Image1.",
            "Shot 3 (4.0–6.0s): Hero two-shot from Keyframe 3 of @Image1 package + steaming plate, subtle gesture toward bottom-left cart.",
        ],
        "foley_1": "Lively pan sizzle, lid lift steam whoosh, crisp kitchen acoustics.",
        "foley_2": "Crisp crunch as chopsticks split the crust, subtle ceramic plate clink.",
        "foley_3": "Clean package rustle, warm dining room ambience.",
    },
    "power_bank_gadget": {
        "camera_lens": "Vertical 9:16 28mm f/2.0 crisp modern lifestyle desk/cafe optics + sharp macro on connector and LED indicator",
        "keyframe_1_visual": "The exact gadget/charger from @Image1 held next to a smartphone in one palm on a sunlit cafe table, emphasizing ultra-compact size and cable-free convenience",
        "keyframe_2_visual": "Close-up of @Image1 snapped directly into the smartphone port with the charging indicator/LED visibly lit up matching @Image2",
        "keyframe_3_visual": "Hero shot of @Image1 and its box held cleanly in hand with sharp product details and open bottom-left cart zone",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Close-up POV of a smartphone with low battery anxiety on a desk, then hand immediately brings in the compact @Image1.",
            "Shot 2 (1.8–3.8s): Hard cut to macro shot snapping @Image1 effortlessly into the phone with one hand—no tangled cables.",
            "Shot 3 (3.8–6.0s): Tight shot of the LED/screen charging indicator lighting up immediately.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.1s): Starting from Keyframe 2, holding and scrolling the smartphone comfortably in one hand while @Image1 stays attached cleanly.",
            "Shot 2 (2.1–4.1s): Hard cut to slipping @Image1 into a tiny coin pocket or mini-pouch next to wireless earbuds for scale.",
            "Shot 3 (4.1–6.0s): 180-degree hand rotation showing build quality, port design, and matte finish of @Image1.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): Unfolding/plugging detail of @Image1 on a clean desk.",
            "Shot 2 (2.0–4.0s): Macro focus on @Image1 brand mark and compact form factor.",
            "Shot 3 (4.0–6.0s): Steady hero frame from Keyframe 3 pointing subtly toward bottom-left cart.",
        ],
        "foley_1": "Satisfying magnetic/connector snap click, subtle electronic charge chime.",
        "foley_2": "Light pocket slide rustle, clean tactile button/case click.",
        "foley_3": "Crisp desk placement tap, quiet modern room tone.",
    },
    "fabric_cleaner_lint": {
        "camera_lens": "Vertical 9:16 50mm f/2.2 raking side window light across fabric weave so pilling/dust contrast is crystal clear",
        "keyframe_1_visual": "Raking side-light macro shot of a knitted sweater with visible fuzz/pilling while a hand positions the exact tool from @Image1 at the edge",
        "keyframe_2_visual": "Split-area same-sweater close-up where the right half just passed by @Image1 looks smooth and refreshed next to the untreated left half",
        "keyframe_3_visual": "Hero shot of @Image1 held cleanly in hand beside the refreshed garment in a bright tidy room",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Raking-light macro close-up of a worn knit sleeve with obvious fuzz/lint that makes it look tired.",
            "Shot 2 (1.8–4.0s): Hard cut to placing @Image1 onto the fabric and gliding smoothly across in one steady stroke.",
            "Shot 3 (4.0–6.0s): Tight close-up revealing the newly smoothed fabric path directly behind @Image1.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.2s): Starting from Keyframe 2, side-by-side macro pan across the same fabric comparing untreated fuzz vs smooth restored weave under identical lighting.",
            "Shot 2 (2.2–4.2s): Hard cut to popping open the dust/lint chamber of @Image1 showing the collected fuzz inside.",
            "Shot 3 (4.2–6.0s): Hand brushing lightly over the restored knit cuff showing soft undamaged texture.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): Compact grip view of @Image1 turning off cleanly in hand.",
            "Shot 2 (2.0–4.0s): Crisp front shot of @Image1 body and design.",
            "Shot 3 (4.0–6.0s): Steady hero frame from Keyframe 3 with bottom-left cart space.",
        ],
        "foley_1": "Gentle low hum/brush glide across knit fabric, tactile fabric swipe.",
        "foley_2": "Crisp chamber pop click, soft hand brush on wool.",
        "foley_3": "Clean power switch click, quiet room tone.",
    },
    "bag_storage": {
        "camera_lens": "Vertical 9:16 28mm f/2.2 bright natural entryway/desk daylight showing true proportions and compartment layout",
        "keyframe_1_visual": "The exact bag/pouch from @Image1 unzipped wide open on a sunlit wooden table next to everyday items (smartphone, wallet, bottle, pouch) ready to pack",
        "keyframe_2_visual": "Overhead-angled close-up of all items neatly organized inside the compartments of @Image1 without bulging",
        "keyframe_3_visual": "Hero shot of @Image1 zipped shut with clean silhouette held effortlessly in hand/on shoulder",
        "clip_1_shots": [
            "Shot 1 (0.0–1.8s): Close-up of a cluttered cluster of daily essentials on a table, then @Image1 opens wide in one smooth zip.",
            "Shot 2 (1.8–4.0s): Hard cut to briskly slotting bottle, wallet, pouch, and phone into dedicated pockets of @Image1.",
            "Shot 3 (4.0–6.0s): Overhead close-up showing every item standing upright and visible at a glance.",
        ],
        "clip_2_shots": [
            "Shot 1 (0.0–2.1s): Starting from Keyframe 2, zipping @Image1 closed smoothly in one pull—silhouette stays sleek without awkward bulging.",
            "Shot 2 (2.1–4.1s): Hard cut to one-handed reach pulling out a phone/key instantly from the outer quick-access pocket.",
            "Shot 3 (4.1–6.0s): Medium shot lifting @Image1 onto wrist/shoulder showing lightweight balance and texture.",
        ],
        "clip_3_shots": [
            "Shot 1 (0.0–2.0s): Close-up of stitching, zipper hardware, and material finish on @Image1.",
            "Shot 2 (2.0–4.0s): Clean front profile of @Image1 on a sunlit surface.",
            "Shot 3 (4.0–6.0s): Steady hero frame from Keyframe 3 with clean bottom-left cart space.",
        ],
        "foley_1": "Smooth metal/nylon zipper pull, soft thud of items slotting neatly into pockets.",
        "foley_2": "Crisp closing zip, light fabric pick-up rustle.",
        "foley_3": "Subtle hardware clink, natural room tone.",
    },
}


def load_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def detect_proof_profile(product: str, category: str, explicit_profile: str = "") -> tuple[str, dict[str, Any]]:
    profiles_db = load_json(PROOF_PROFILES_PATH)["profiles"]
    if explicit_profile and explicit_profile in profiles_db:
        return explicit_profile, profiles_db[explicit_profile]
    hay = f"{product} {category}".lower()
    best_id = "skincare_serum"
    best_hits = 0
    for pid, pinfo in profiles_db.items():
        hits = sum(1 for kw in pinfo.get("keywords", []) if kw.lower() in hay)
        if hits > best_hits:
            best_hits = hits
            best_id = pid
    return best_id, profiles_db[best_id]


def match_winning_db(product: str, proof_id: str, proof_obj: dict[str, Any], offer: str = "none") -> list[dict[str, Any]]:
    v_db = {int(v["no"]): v for v in load_json(VIDEOS_DB_PATH)["videos"]}
    s_idx = load_json(STRUCT_INDEX_PATH)["rows"]
    compat_roles = set(proof_obj.get("compatible_db_roles") or [])
    prod_low = product.strip().lower()
    matches: list[dict[str, Any]] = []

    for s_row in s_idx:
        no = int(s_row["no"])
        v_row = v_db.get(no, {})
        evs = s_row.get("events") or []
        ev_roles = [e["role"] for e in evs]
        matched_roles = [r for r in ev_roles if r in compat_roles]
        same_prod = any(prod_low in t.lower() or t.lower() in prod_low for t in (s_row.get("product_tags") or []) if prod_low)
        if not matched_roles and not same_prod:
            continue
        deps = set(s_row.get("observed_dependencies") or [])
        clean_bonus = 1.0 if (offer == "verified_sale" or not (deps & {"sale", "discount", "coupon"})) else 0.5
        vpd = float(v_row.get("views_per_day") or 0.0)
        score = round(
            35.0 * min(1.0, len(set(matched_roles)) / 3.0)
            + 30.0 * (1.0 if same_prod else 0.0)
            + 20.0 * (1.0 if s_row.get("tabletop_candidate") else 0.6)
            + 10.0 * clean_bonus
            + 5.0 * min(1.0, math.log10(max(1.0, vpd)) / 5.5),
            2,
        )
        matches.append({
            "no": no,
            "handle": v_row.get("handle") or "",
            "same_product": same_prod,
            "score": score,
            "views": v_row.get("views") or 0,
            "views_per_day": round(vpd, 1),
            "duration_sec": v_row.get("duration_sec") or 20,
            "hook_text": v_row.get("hook_text") or "",
            "screen_note": s_row.get("screen_note") or "",
            "transfer_roles": list(dict.fromkeys(matched_roles or ev_roles))[:5],
        })
    matches.sort(key=lambda x: (-x["score"], -x["views_per_day"]))
    return matches[:5]


def sanitize_and_audit_copy(lines: list[str], offer: str) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    for i, txt in enumerate(lines, start=1):
        m_ph = PHARMA_NG_RE.search(txt)
        if m_ph:
            issues.append({"code": "PHARMA_NG", "message": f"Clip {i}: 薬機法/景表法NG表現 '{m_ph.group(0)}' が含まれています。使用感・見た目の表現へ言い換えてください。"})
        if DISCLAIMER_NG_RE.search(txt):
            issues.append({"code": "DISCLAIMER_NG", "message": f"Clip {i}: '※個人の感想です' 等の注記は禁止です（広告臭で離脱するため削除）。"})
        if offer == "none" and OFFER_WORD_RE.search(txt):
            issues.append({"code": "OFFER_UNVERIFIED", "message": f"Clip {i}: 通常期（offer=none）に未確認のセール・割引表現が含まれています: '{txt}'"})
    return issues


def strip_slop_buzzwords(prompt: str) -> str:
    out = prompt
    for bw in BANNED_SLOP_BUZZWORDS:
        out = re.sub(rf"\b{re.escape(bw)}\b", "", out, flags=re.I)
    return re.sub(r"\s{2,}", " ", out).strip()


def build_dialogue_for_angle(
    angle_id: str,
    product: str,
    brand: str,
    pain: str,
    surprise: str,
    benefit: str,
    spec: str,
    offer_text: str,
    offer_mode: str,
) -> tuple[list[str], list[list[str]]]:
    full_name = f"{brand}の{product}" if brand and brand.lower() not in product.lower() else product
    p_clean = pain.strip("。、 ") or "使う前のちょっとしたストレスや失敗"
    s_clean = surprise.strip("。、 ") or "実際に手に取った瞬間の質感と動きのギャップ"
    b_clean = benefit.strip("。、 ") or "毎日ストレスなく気持ちよく使い続けられること"
    sp_clean = spec.strip("。、 ") or "細部まで使いやすい設計"

    if angle_id == "morning_pain":
        c1 = f"{p_clean}って地味にストレスじゃない？これに変えてから一気にラクになった。"
        c2 = f"見て、{s_clean}。しかも{b_clean}。"
        c3 = f"{sp_clean}なのも嬉しい。{full_name}、左下のカートから見てみて。"
    elif angle_id == "skeptic_flip":
        c1 = f"買う前は{p_clean}かもって迷ってたんだけど、試して印象がひっくり返った。"
        c2 = f"{s_clean}し、{b_clean}の。"
        c3 = f"{sp_clean}で毎日使いやすい。{full_name}、左下のカートから見てみて。"
    elif angle_id == "stop_regret":
        c1 = f"一度やめて別のに浮気したけど、やっぱり{p_clean}のが嫌でこれに戻った。"
        c2 = f"戻った理由は、{s_clean}ところ。{b_clean}。"
        c3 = f"{sp_clean}で使い勝手も抜かりなし。{full_name}は左下のカートから。"
    elif angle_id == "time_saving_hack":
        c1 = f"忙しい時に{p_clean}の、もう終わりにしない？これ1つで毎日が本当にラクになる。"
        c2 = f"実際、{s_clean}。だから{b_clean}。"
        c3 = f"{sp_clean}なのも心強い。{full_name}、左下のカートから見てみて。"
    elif angle_id == "sale_urgency" and offer_mode == "verified_sale" and offer_text:
        c1 = f"{full_name}狙ってた人、今{offer_text}になってる。{p_clean}人にこそ試してほしい。"
        c2 = f"{s_clean}し、{b_clean}から毎日手放せない。"
        c3 = f"{sp_clean}なのも人気の理由。{offer_text}のうちに左下のカートから見てみて。"
    else:
        # Default: gap_surprise
        c1 = f"{p_clean}で悩んでる人、ちょっとこれ見て。最初の見た目と全然違うの。"
        c2 = f"{s_clean}し、{b_clean}。"
        c3 = f"{sp_clean}なのも心強い。{full_name}、左下のカートからチェックしてみて。"

    telops = [
        [p_clean[:18], "これ見て驚いた"],
        [s_clean[:18], b_clean[:18]],
        [sp_clean[:18], f"{full_name}\n左下のカートから"],
    ]
    return [c1, c2, c3], telops


def compile_muse2_pack(
    product: str,
    brand: str = "",
    category: str = "",
    proof_profile: str = "",
    pain: str = "",
    surprise: str = "",
    benefit: str = "",
    spec: str = "",
    angle_id: str = "gap_surprise",
    mode: str = "pro_3clip",
    persona: str = "faceless_hand",
    offer: str = "none",
    offer_text: str = "",
) -> dict[str, Any]:
    proof_id, proof_obj = detect_proof_profile(product, category, proof_profile)
    vis = GENRE_VISUAL_PHYSICS.get(proof_id, GENRE_VISUAL_PHYSICS["skincare_serum"])
    if angle_id == "sale_urgency" and offer != "verified_sale":
        angle_id = "gap_surprise"
    angle = ANGLE_ARCHETYPES.get(angle_id, ANGLE_ARCHETYPES["gap_surprise"])
    db_matches = match_winning_db(product, proof_id, proof_obj, offer=offer)

    dialogues, telops = build_dialogue_for_angle(
        angle_id=angle["id"],
        product=product,
        brand=brand,
        pain=pain,
        surprise=surprise,
        benefit=benefit,
        spec=spec,
        offer_text=offer_text,
        offer_mode=offer,
    )
    audit_issues = sanitize_and_audit_copy(dialogues, offer=offer)
    if audit_issues:
        raise ValueError("\n".join(f"[{x['code']}] {x['message']}" for x in audit_issues))

    persona_note = (
        "Face-less Japanese creator tabletop/POV aesthetic: only clean natural hands and wrists enter the frame, never showing a face."
        if persona == "faceless_hand"
        else "Authentic 20s-30s Japanese creator UGC selfie-mirror & close-up cutaways, natural skin texture without heavy beauty filters, relatable apartment setting."
    )
    brand_typo = f'Exact brand typography "{brand} {product}" preserved from @Image1.' if brand else f'Exact package label and shape of "{product}" preserved from @Image1.'

    # 1) Muse Image 2 Keyframe Prompts (2K, 9:16, @Image1..2 product lock)
    image2_keyframes = [
        {
            "id": "KF1_hook_anchor",
            "model": "muse-image-2",
            "aspect_ratio": "9:16",
            "resolution": "2k",
            "reference_inputs": ["@Image1 (商品正面の実写画像)"],
            "prompt": strip_slop_buzzwords(
                f"Vertical 9:16 editorial UGC still photograph. {vis['keyframe_1_visual']}. "
                f"{brand_typo} {angle['lighting']}. {persona_note} "
                "Real optical depth of field, authentic surface micro-texture, natural contact shadows. No floating text overlays, no watermarks."
            ),
        },
        {
            "id": "KF2_proof_peak",
            "model": "muse-image-2",
            "aspect_ratio": "9:16",
            "resolution": "2k",
            "reference_inputs": ["@Image1 (商品正面の実写画像)", "@Image2 (中身・質感・作動状態の実写画像 ※あれば)"],
            "prompt": strip_slop_buzzwords(
                f"Vertical 9:16 macro commercial-UGC still photograph. {vis['keyframe_2_visual']}. "
                f"{angle['lighting']}. {persona_note} "
                "Crisp physical material detail, realistic specular reflection, true-to-life colors. No burned-in text, no watermarks."
            ),
        },
        {
            "id": "KF3_hero_cta",
            "model": "muse-image-2",
            "aspect_ratio": "9:16",
            "resolution": "2k",
            "reference_inputs": ["@Image1 (商品正面の実写画像)"],
            "prompt": strip_slop_buzzwords(
                f"Vertical 9:16 hero product still photograph. {vis['keyframe_3_visual']}. "
                f"{brand_typo} {angle['lighting']}. {persona_note} "
                "Sharp legible label geometry locked to @Image1, clean uncluttered lower-left quadrant reserved for TikTok Shop cart card. No text overlays."
            ),
        },
    ]

    # 2) Muse Video 2 Multi-Shot Director Prompts
    voice_anchor = " Conversational, brisk 1.25x-tempo Japanese creator voiceover (anchored to @Audio1 if provided), zero dead pauses:"
    if mode == "fast_1clip":
        single_prompt = strip_slop_buzzwords(
            f"[Identity & Asset Lock]: Lock the exact product geometry, color, and label of {product} to @Image1 (and texture details to @Image2). "
            f"{persona_note} Camera: {vis['camera_lens']}. Lighting: {angle['lighting']}.\n\n"
            f"[Multi-Shot Timeline (16s, 9:16)]:\n"
            f"- {vis['clip_1_shots'][0]}\n"
            f"- {vis['clip_1_shots'][1].replace('1.8–4.0s', '2.0–4.5s').replace('1.8–3.8s', '2.0–4.5s')}\n"
            f"- {vis['clip_2_shots'][0].replace('0.0–2.2s', '4.5–8.0s').replace('0.0–2.1s', '4.5–8.0s')}\n"
            f"- {vis['clip_2_shots'][1].replace('2.2–4.2s', '8.0–11.5s').replace('2.1–4.2s', '8.0–11.5s')}\n"
            f"- {vis['clip_3_shots'][2].replace('4.0–6.0s', '11.5–16.0s')}\n\n"
            f"[Dialogue & Audio]:{voice_anchor} \"{' '.join(dialogues)}\"\n"
            f"Audio: {vis['foley_1']} {vis['foley_2']} No background music distortion. "
            "No on-screen subtitles, no floating text, no watermarks."
        )
        video2_clips = [{
            "id": "CLIP_ALL_16S",
            "title": "16秒一発マルチショット生成（Fast Mode）",
            "model": "muse-video-2",
            "duration": 16,
            "aspect_ratio": "9:16",
            "resolution": "720p",
            "first_frame": "KF1_hook_anchor",
            "reference_inputs": ["@Image1", "@Image2 (任意)", "@Audio1 (任意・声質固定)"],
            "spoken_japanese": " ".join(dialogues),
            "prompt": single_prompt,
        }]
    else:
        video2_clips = []
        clip_meta = [
            ("CLIP1_HOOK_6S", "Scene 1（0〜6秒）：違和感フック＆導入実演（3カット内蔵）", "KF1_hook_anchor", vis["clip_1_shots"], vis["foley_1"], dialogues[0]),
            ("CLIP2_PROOF_6S", "Scene 2（6〜12秒）：決定的な物理変化＆ベネフィット実証（3カット内蔵）", "KF2_proof_peak", vis["clip_2_shots"], vis["foley_2"], dialogues[1]),
            ("CLIP3_CTA_6S", "Scene 3（12〜18秒）：商品特徴＆左下カート誘導（3カット内蔵）", "KF3_hero_cta", vis["clip_3_shots"], vis["foley_3"], dialogues[2]),
        ]
        for cid, ctitle, kf_id, shot_lines, foley_txt, dlg in clip_meta:
            shots_joined = "\n".join(f"- {s}" for s in shot_lines)
            vp = strip_slop_buzzwords(
                f"[Identity & Asset Lock]: Start from {kf_id} and strictly preserve the exact product package, proportions, and label from @Image1. "
                f"{persona_note} Camera: {vis['camera_lens']}. Lighting: {angle['lighting']}.\n\n"
                f"[Multi-Shot Breakdown (6s, 9:16, 3 brisk cuts)]:\n{shots_joined}\n\n"
                f"[Dialogue & Audio]:{voice_anchor} \"{dlg}\"\n"
                f"Audio: {foley_txt} Clean close-mic Japanese speech synchronized to the cuts, zero dead air. "
                "No burned-in subtitles, no floating text overlays, no watermarks."
            )
            video2_clips.append({
                "id": cid,
                "title": ctitle,
                "model": "muse-video-2",
                "duration": 6,
                "aspect_ratio": "9:16",
                "resolution": "720p",
                "first_frame": kf_id,
                "reference_inputs": ["@Image1", "@Image2 (任意)", "@Audio1 (任意・声質固定)"],
                "spoken_japanese": dlg,
                "prompt": vp,
            })

    total_chars = sum(len(re.sub(r"[\s、。！？!?]+", "", d)) for d in dialogues)
    total_sec = 16 if mode == "fast_1clip" else 18

    # 3) All-in-one Direct Execution Prompt for Meta Muse Chat!
    ref_summary = (
        "、".join(f"No.{m['no']} @{m['handle']}（{m['views']:,}再生）" for m in db_matches[:3])
        if db_matches else f"汎用勝ち型 {angle['universal_pattern']} × {proof_obj['label']}"
    )
    clean_prod_tag = re.sub(r"\s+", "", product)
    clean_brand_tag = re.sub(r"\s+", "", brand) if brand else ""
    muse_agent_master_prompt = (
        f"あなたはTikTok Shop特化の『Muse 2 クリエイティブディレクター』です。\n"
        f"添付した商品実写画像を `@Image1`（2枚目があれば `@Image2`、声サンプルがあれば `@Audio1`）としてロックし、"
        f"以下の確定設計（参照勝ち構造: {ref_summary} / 切り口: {angle['label']}）に従って、"
        f"**① Muse Image 2（9:16・2K）でキーフレーム3枚を生成 → ② 続けて Muse Video 2（9:16・720p・音声同期）で各クリップを生成** してください。\n\n"
        f"【絶対ルール】\n"
        f"- 商品のボトル・パッケージ形状・ロゴは必ず `@Image1` を厳密維持し、架空容器に変形させないこと\n"
        f"- 動画ピクセル内に日本語字幕を焼き込まないこと（文字化け・二重字幕防止のため `No burned-in subtitles` を厳守）\n"
        f"- `※個人の感想です` や薬機法NG語、未確認のセール表現を一切足さないこと\n\n"
        f"---\n"
        f"### STEP 1: Muse Image 2 で生成するキーフレーム（9:16 / 2K）\n"
        + "\n\n".join(f"#### {kf['id']}\n```text\n{kf['prompt']}\n```" for kf in image2_keyframes)
        + "\n\n---\n"
        f"### STEP 2: Muse Video 2 で生成するマルチショット動画（9:16 / 720p / 音声同期）\n"
        + "\n\n".join(
            f"#### {vc['title']}（duration: {vc['duration']}s / first_frame: {vc['first_frame']}）\n```text\n{vc['prompt']}\n```"
            for vc in video2_clips
        )
        + "\n\n---\n"
        f"### STEP 3: TikTok投稿用テロップ＆キャプション控え（一緒に出力）\n"
        + "\n".join(f"- Clip {i}: 「{d}」" for i, d in enumerate(dialogues, start=1))
        + f"\n- キャプション先頭: `#PR #{clean_prod_tag}`"
    )

    payload = {
        "schema": "muse2.prompt_pack.v6",
        "product": product,
        "brand": brand,
        "proof_profile": proof_id,
        "proof_profile_label": proof_obj["label"],
        "angle": angle,
        "mode": mode,
        "persona": persona,
        "offer": offer,
        "total_duration_sec": total_sec,
        "total_visual_shots": 5 if mode == "fast_1clip" else 9,
        "total_spoken_chars": total_chars,
        "target_chars_per_sec": round(total_chars / total_sec, 2),
        "matched_winning_db": db_matches,
        "muse_image_2_keyframes": image2_keyframes,
        "muse_video_2_clips": video2_clips,
        "tiktok_post_copy": {
            "spoken_lines": dialogues,
            "telop_suggestions": telops,
            "caption": f"#PR #{clean_prod_tag}" + (f" #{clean_brand_tag}" if clean_brand_tag else ""),
        },
        "muse_chat_one_paste_prompt": muse_agent_master_prompt,
    }
    payload["pack_sha256"] = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    return payload


def list_angles_for_product(product: str, category: str = "", offer: str = "none") -> dict[str, Any]:
    proof_id, proof_obj = detect_proof_profile(product, category)
    db_matches = match_winning_db(product, proof_id, proof_obj, offer=offer)
    angles = [
        {
            "angle_id": aid,
            "label": a["label"],
            "universal_pattern": a["universal_pattern"],
            "hook_formula": a["hook_formula"],
            "best_when": a["best_when"],
            "enabled": (aid != "sale_urgency" or offer == "verified_sale"),
        }
        for aid, a in ANGLE_ARCHETYPES.items()
    ]
    return {
        "product": product,
        "proof_profile": proof_id,
        "proof_profile_label": proof_obj["label"],
        "required_real_reference_photos": [
            "@Image1: 商品本体・正面ラベルが鮮明に写った実写画像（EC商品画像またはスマホ写真1枚でOK）",
            "@Image2: 液の質感・断面・点灯状態などの特徴写真（任意・なければ Muse Image 2 が @Image1 から生成）",
        ],
        "matched_winning_db": db_matches,
        "available_angles": angles,
    }


def cmd_angles(args: argparse.Namespace) -> int:
    res = list_angles_for_product(args.product, args.category, args.offer)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_compile(args: argparse.Namespace) -> int:
    try:
        pack = compile_muse2_pack(
            product=args.product,
            brand=args.brand,
            category=args.category,
            proof_profile=args.proof_profile,
            pain=args.pain,
            surprise=args.surprise,
            benefit=args.benefit,
            spec=args.spec,
            angle_id=args.angle_id,
            mode=args.mode,
            persona=args.persona,
            offer=args.offer,
            offer_text=args.offer_text,
        )
    except ValueError as exc:
        print(json.dumps({"verdict": "FAIL", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    if args.out_dir:
        od = Path(args.out_dir).resolve()
        od.mkdir(parents=True, exist_ok=True)
        (od / "muse2_prompt_pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (od / "MUSE_PASTE_PROMPT.md").write_text(pack["muse_chat_one_paste_prompt"] + "\n", encoding="utf-8")
    print(json.dumps(pack, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop × Meta Muse 2 (Muse Image 2 + Muse Video 2) Prompt Compiler")
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("angles", help="List 6 non-repetitive persuasion angles and matched 252-DB references for any product")
    pa.add_argument("--product", required=True)
    pa.add_argument("--category", default="")
    pa.add_argument("--offer", choices=["none", "verified_sale"], default="none")
    pa.set_defaults(func=cmd_angles)

    pc = sub.add_parser("compile", help="Compile Muse Image 2 + Muse Video 2 prompt pack")
    pc.add_argument("--product", required=True)
    pc.add_argument("--brand", default="")
    pc.add_argument("--category", default="")
    pc.add_argument("--proof-profile", default="")
    pc.add_argument("--pain", required=True, help="Viewer's specific situation/pain before using")
    pc.add_argument("--surprise", required=True, help="Visual/tactile gap or key physical action")
    pc.add_argument("--benefit", required=True, help="Post-use comfort/benefit in everyday life")
    pc.add_argument("--spec", default="", help="Confirmed product facts/specs")
    pc.add_argument("--angle-id", choices=list(ANGLE_ARCHETYPES.keys()), default="gap_surprise")
    pc.add_argument("--mode", choices=["pro_3clip", "fast_1clip"], default="pro_3clip")
    pc.add_argument("--persona", choices=["faceless_hand", "ugc_creator"], default="faceless_hand")
    pc.add_argument("--offer", choices=["none", "verified_sale"], default="none")
    pc.add_argument("--offer-text", default="")
    pc.add_argument("--out-dir", default="")
    pc.set_defaults(func=cmd_compile)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
