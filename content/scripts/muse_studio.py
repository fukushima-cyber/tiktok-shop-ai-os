#!/usr/bin/env python3
"""
TikTok Shop × Meta Muse 2 Self-Improving Prompt Engine (`muse_studio.py` / OS v6.1)

「推測ではなく実測知見で書き、制作のたびに学習してプロンプトが進化する」閉ループ型コンパイラ:
  1) 実測知見コーパス (`content/data/muse2_prompt_brain.v1.json`):
     - Muse Image 2 公式 5-Beat 単一段落スキャフォールド + 大文字 `@Image1` 不変要素バインディング
     - Muse Video 2 `reference_images` 一貫性ロック + ショット内セリフ帰属 + 画角2段階ジャンプ `Hard cut to` + `no background music`
     - 縦型9:16 スマートズーム安全領域（水平中央80%・縦18〜64%に主役占有率38〜48%・下部35%UI余白）+ 252本勝ちDB冒頭2秒アンカー
  2) 制作ごとの継続学習 (`./ledger/prompt_memory.json`):
     - 生成時の違和感・崩れ（ラベル崩れ、容器ドリフト、モーフ、指崩れ、CG臭、語尾切れ、BGM混入等）や自然文メモ、
       および投稿後48h/GMV実績（再生数・いいね・保存・注文数・GMV ROI）を `learn` コマンドで記録。
     - 次回の `compile` 実行時に、蓄積された修正パッチ・最適文字/秒キャップ・1クリップ内カット数・勝ちアングル・独自ルールを自動注入する。

使い方:
  # 1. 学習メモリーを反映した最新プロンプトパックを生成
  python3 content/scripts/muse_studio.py compile \
    --product "カームセブン" --brand "KINUI" --category "美容液" \
    --pain "朝のメイク前にとろみ美容液を塗るとベタついてヨレる" \
    --surprise "乳液みたいに真っ白で濃厚なのに広げると水みたいにほどける" \
    --benefit "ツヤが出るのにペタつかずすぐ化粧できる" \
    --spec "無香料・CICAやナイアシンアミド配合のスポイト容器" \
    --memory ./ledger/prompt_memory.json

  # 2. 生成結果の違和感・改善発見・または48h/GMV配信結果を学習させる（次回から自動反映！）
  python3 content/scripts/muse_studio.py learn \
    --product "カームセブン" --genre skincare_serum --angle-id skeptic_flip \
    --note "瓶を回すとロゴ文字が少し崩れた。セリフの最後が少し急ぎ気味。スポイトは真横マクロが一番白さが映えた" \
    --custom-video-rule "Hold the glass pipette horizontally against side window light for 0.6s before releasing the drop." \
    --memory ./ledger/prompt_memory.json
"""

from __future__ import annotations

import argparse
import datetime as dt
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
PROMPT_BRAIN_PATH = DATA_DIR / "muse2_prompt_brain.v1.json"
DEFAULT_MEMORY_PATH = Path("./ledger/prompt_memory.json")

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

# Genre -> global-transferable vs product-scoped repair classification
GLOBAL_PHYSICS_SYMPTOMS = {
    "cut_morphed",
    "hand_finger_artifact",
    "liquid_physics_fake",
    "voice_cut_off",
    "voice_too_slow_or_flat",
    "unwanted_bgm_or_noise",
    "stray_text_artifact",
}

ANGLE_ARCHETYPES: dict[str, dict[str, Any]] = {
    "skeptic_flip": {
        "id": "skeptic_flip",
        "universal_pattern": "G04",
        "label": "正直レビュー・買う前の不安裏返し型（G04）",
        "hook_formula": "買う前に誰もが迷う最大の懸念を最初に認めてから実演で覆す",
        "best_when": "SNSでよく見るが『実際どうなん？』と疑われている商材",
        "lighting": "Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment",
    },
    "gap_surprise": {
        "id": "gap_surprise",
        "universal_pattern": "G03",
        "label": "見た目ギャップ逆転型（G03）",
        "hook_formula": "第一印象の見た目と実際の使用感の強烈なギャップで0.8秒目に指を止める",
        "best_when": "液色・粘度・サイズ・断面に視覚的ギャップがある商材（通常期の王道）",
        "lighting": "Crisp directional morning window light across a pale stone washbasin counter casting defined contact shadows, balanced by soft indoor ambient fill",
    },
    "morning_pain": {
        "id": "morning_pain",
        "universal_pattern": "G07",
        "label": "日常の失敗場面ピンポイント救済型（G07）",
        "hook_formula": "誰もが経験した『あの時間帯のイラッとする失敗』を冒頭1.5秒で突きつける",
        "best_when": "使う時間帯や具体的な失敗シーンが明確な商材",
        "lighting": "Warm 8:00 AM natural window sunlight raking across a lived-in Japanese vanity counter, organic shadow falloff, subtle CMOS sensor grain",
    },
    "stop_regret": {
        "id": "stop_regret",
        "universal_pattern": "G10",
        "label": "一度やめて戻ったリピート本音型（G10）",
        "hook_formula": "『一度やめて後悔した』『結局これに戻った』という実体験の重みで信頼を取る",
        "best_when": "リピート率が高い消耗品・スキンケア・食品・日用品",
        "lighting": "Late-afternoon golden window light entering a tidy Japanese washroom shelf, true-to-life skin tones and restrained natural color",
    },
    "time_saving_hack": {
        "id": "time_saving_hack",
        "universal_pattern": "G07",
        "label": "3秒時短・ストレスゼロ実演型（G07）",
        "hook_formula": "面倒な工程がこれ1つで終わる気持ちよさをテンポ良く見せる",
        "best_when": "ガジェット・調理・掃除・オールインワン系・携帯ミスト",
        "lighting": "Bright natural daylight mixed with clean overhead kitchen or desk illumination, high-contrast surface micro-detail, zero background clutter",
    },
    "sale_urgency": {
        "id": "sale_urgency",
        "universal_pattern": "G23",
        "label": "公式セール・買い時速報型（G23・セール確認時のみ）",
        "hook_formula": "普段迷っていた人へ『今この条件で買える』理由と実演を同時にぶつける",
        "best_when": "トクトクSALE・ブラックフライデー等の一次根拠がある時限定",
        "lighting": "Bright directional daylight highlighting the hero package and active texture proof with crisp specular contrast",
    },
}

# Empirically structured 5-Beat Keyframes + Scale-Jumped Single-Action Shots per Genre
GENRE_VISUAL_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "skincare_serum": {
        "shot_genre": "Vertical 9:16 candid iPhone 16 Pro UGC product photograph",
        "kf1_subject": "a clean Japanese woman's hand lifting the glass dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched, occupying 44% of the upper-center safe zone) beside its open box on a pale travertine washbasin",
        "kf1_evidence": "thick glistening serum coating the glass pipette tip with a defined liquid meniscus, real contact shadows beneath the bottle base, and natural glass refraction",
        "kf2_subject": "extreme 85mm macro view of the back of a healthy Japanese woman's hand occupying 46% of the central frame, with one plump serum drop matching @Image2 poised on bare skin",
        "kf2_evidence": "fine unretouched skin pores, crisp specular window highlight on the dome of the drop, and natural surface tension before spreading",
        "kf3_subject": "hero two-shot of the exact bottle and box from @Image1 held steady at chest height in the upper-central safe zone (x: 15%–85%, y: 20%–62%), keeping all printed label typography sharp and unaltered",
        "kf3_evidence": "realistic finger contact shadows against the frosted surface and natural daylight reflection along the bottle shoulder",
        "context_rest": "a lived-in minimalist Japanese washroom background softly out of focus at f/2.0, leaving deliberate uncluttered surface space across the lower 35% for TikTok Shop UI",
        "clip1_shots_3": [
            ("28mm medium tabletop close-up", "a hand lifts the dropper straight up from the exact bottle in @Image1 (occupying 44% of upper-center frame), revealing thick serum coating the glass pipette", "crisp glass cap release and subtle liquid suction"),
            ("extreme 85mm macro close-up", "the pipette tip releases a single plump drop onto bare back-of-hand skin with natural gravity", "delicate wet drop landing"),
            ("tight angled macro static shot", "the hand tilts 10 degrees toward window light so the dense drop catches a bright specular highlight", "quiet natural morning room tone"),
        ],
        "clip2_shots_3": [
            ("extreme 85mm macro close-up", "one index fingertip glides in a single smooth straight stroke across the drop, melting the opaque texture into a sheer watery film", "soft silky wet serum glide on skin"),
            ("medium-tight 50mm hand view", "the hydrated hand tilts gently toward side window daylight, revealing a fresh dewy sheen with zero white residue", "subtle natural skin movement"),
            ("85mm macro static close-up", "one clean fingertip taps the hydrated skin surface once and lifts cleanly away with zero sticky stringing", "light clean finger tap"),
        ],
        "clip3_shots_3": [
            ("35mm medium tabletop shot", "a hand picks up the exact bottle from @Image1 cleanly from the tidy vanity shelf", "gentle glass base lift from stone"),
            ("70mm tight front close-up", "slow linear camera push-in onto the front label of @Image1 held upright and facing the lens squarely", "quiet indoor room ambience"),
            ("35mm hero framing", "the hand holds @Image1 and its package steady in the upper-center safe zone while leaving the lower-left cart area completely open", "warm natural room tone"),
        ],
    },
    "cosmetics_color": {
        "shot_genre": "Vertical 9:16 candid smartphone UGC cosmetic photograph",
        "kf1_subject": "a Japanese woman's hand opening the exact cosmetic item from @Image1 (keeping its exact case geometry, shade color, and brand lettering untouched, occupying 42% of upper-center frame) to reveal the pigment-loaded applicator tip",
        "kf1_evidence": "velvety/glossy pigment sheen on the applicator tip, crisp specular highlight on the case edge, and real contact shadows across the fingers",
        "kf2_subject": "60mm macro view of a fresh single-stroke swatch matching @Image2 on a fair-warm Japanese inner wrist occupying 45% of the central frame",
        "kf2_evidence": "unretouched skin micro-texture visible beneath the even pigment film and crisp wet/velvet reflection edge",
        "kf3_subject": "hero close-up of the exact cosmetic case and box from @Image1 held upright in the upper-center safe zone with sharp unaltered brand typography",
        "kf3_evidence": "accurate color fidelity and natural contact shadows across the palm",
        "context_rest": "a bright sunlit Japanese dressing table softly defocused behind, with deliberate uncluttered negative space in the lower 35% for TikTok Shop UI",
        "clip1_shots_3": [
            ("35mm medium close-up", "a hand pulls the applicator wand smoothly out of the exact case in @Image1 in the upper-center frame", "crisp cosmetic cap pop"),
            ("extreme 65mm macro close-up", "the applicator glides one clean vivid swatch stroke across bare inner-wrist skin", "smooth velvet swipe"),
            ("tight macro static view", "the wrist tilts slightly toward window daylight, showing rich true-to-life color payoff", "quiet morning room tone"),
        ],
        "clip2_shots_3": [
            ("65mm macro close-up", "one fingertip softly blends the outer edge of the swatch in a single smooth pass without patchiness", "soft skin blend sound"),
            ("35mm medium-tight view", "a clean white tissue presses once lightly onto the set swatch and lifts away cleanly", "delicate paper tissue touch"),
            ("60mm macro close-up", "slow wrist tilt catching natural daylight across the dimensional finish", "quiet room ambience"),
        ],
        "clip3_shots_3": [
            ("35mm tabletop shot", "a hand slips the compact @Image1 effortlessly into an open mini makeup pouch", "soft fabric pouch touch"),
            ("70mm tight front close-up", "slow linear push-in onto the upright front label of @Image1", "subtle case click"),
            ("35mm hero framing", "steady hold of @Image1 in the upper-center safe zone with an uncluttered lower-left cart area", "natural room tone"),
        ],
    },
    "spray_mist_fragrance": {
        "shot_genre": "Vertical 9:16 backlit natural-light UGC product photograph",
        "kf1_subject": "a Japanese hand holding the exact spray bottle from @Image1 upright in the upper-center frame (keeping its exact bottle silhouette, nozzle, and front typography untouched, 42% occupancy) against warm side-backlit morning sunbeams",
        "kf1_evidence": "glass refraction, crisp nozzle detail, and real finger contact shadows",
        "kf2_subject": "50mm close-up of @Image1 mid-spritz releasing an ultra-fine cloud of micro-droplets suspended evenly in directional sunlight against a darker neutral wall",
        "kf2_evidence": "individual micro-mist particles catching backlight without heavy wet drips",
        "kf3_subject": "hero two-shot of @Image1 beside a compact daily bag in the upper-center safe zone, front label sharp and unaltered",
        "kf3_evidence": "true-to-scale bottle proportions and realistic contact shadow on a wooden dresser",
        "context_rest": "a tidy Japanese bedroom vanity softly out of focus, keeping the lower 35% surface uncluttered for TikTok Shop UI",
        "clip1_shots_3": [
            ("35mm backlit medium close-up", "one index finger presses the nozzle of @Image1 once, releasing a photogenic cloud of ultra-fine mist into morning sunbeams", "crisp airy atomizer spritz"),
            ("85mm macro close-up", "fine micro-mist hangs and disperses softly in mid-air with zero heavy droplets", "delicate mist hiss"),
            ("35mm tabletop view", "a hand lifts @Image1 cleanly out of its open package on a sunlit dresser", "light cardboard box slide"),
        ],
        "clip2_shots_3": [
            ("50mm medium-tight shot", "ultra-fine mist settles lightly onto hair ends from 20cm away, leaving a natural airy sheen", "soft airy spritz"),
            ("28mm POV shot", "a hand slips @Image1 smoothly into a small everyday handbag pocket", "soft bag lining rustle"),
            ("65mm close-up", "slow linear push-in onto the upright bottle @Image1 catching window light", "quiet room tone"),
        ],
        "clip3_shots_3": [
            ("35mm backlit close-up", "one crisp final spritz from @Image1 into warm sunbeams", "clean atomizer spritz"),
            ("75mm macro front view", "tack-sharp focus on the upright front label of @Image1", "quiet room ambience"),
            ("35mm hero framing", "steady hold of @Image1 in the upper-center safe zone with open lower-left cart space", "natural room tone"),
        ],
    },
    "food_cooking": {
        "shot_genre": "Vertical 9:16 appetizing natural-light Japanese kitchen UGC photograph",
        "kf1_subject": "the exact food package from @Image1 (keeping its exact bag/box design, colors, and printed title untouched, 44% occupancy) beside neatly arranged pieces on a hot black skillet",
        "kf1_evidence": "authentic frost/crust texture, real contact shadows on the wooden counter, and subtle heat shimmer",
        "kf2_subject": "65mm macro close-up of freshly cooked golden-brown food matching @Image2 on a ceramic plate being split open by wooden chopsticks in the central safe zone",
        "kf2_evidence": "glistening meat/filling juice inside the cross-section, crispy blistered golden crust, and wisps of white steam",
        "kf3_subject": "hero two-shot of the exact package from @Image1 held beside the steaming plated dish in the upper-center safe zone",
        "kf3_evidence": "natural window highlights on the ceramic rim and crisp package print locked to @Image1",
        "context_rest": "a clean warm Japanese dining table softly defocused with uncluttered tabletop space across the lower 35% for TikTok Shop UI",
        "clip1_shots_3": [
            ("65mm macro cold-open", "wooden chopsticks lift one freshly cooked golden-brown piece as white steam rises into morning kitchen light", "appetizing crisp crust lift and gentle sizzle"),
            ("28mm kitchen POV shot", "a hand opens @Image1 and places pieces directly onto a skillet in one effortless motion", "clean pouch rustle and pan contact sizzle"),
            ("50mm tight pan view", "a hand lifts the skillet lid, releasing a fragrant cloud of white steam", "lively pan sizzle and steam whoosh"),
        ],
        "clip2_shots_3": [
            ("85mm extreme macro close-up", "wooden chopsticks press down and split the crispy golden exterior in half, revealing glistening juicy filling inside", "crisp audible crust crunch"),
            ("50mm close-up", "chopsticks lift the juicy cross-section half closer to the lens with steam rising", "subtle ceramic plate clink"),
            ("28mm dining table shot", "a generous freshly cooked plate sits ready on a sunlit Japanese dining table", "warm kitchen room tone"),
        ],
        "clip3_shots_3": [
            ("35mm medium shot", "a hand seals/holds the tidy package @Image1 showing easy home freezer storage", "crisp package seal touch"),
            ("70mm front close-up", "slow linear push-in onto the front package typography of @Image1", "quiet dining room tone"),
            ("35mm hero framing", "steady two-shot of @Image1 package beside the steaming dish in the upper-center safe zone, lower-left open", "warm room ambience"),
        ],
    },
    "power_bank_gadget": {
        "shot_genre": "Vertical 9:16 modern lifestyle tech UGC photograph",
        "kf1_subject": "a Japanese hand holding the exact compact gadget/charger from @Image1 (keeping its exact body dimensions, port geometry, matte finish, and brand mark untouched, 40% occupancy) next to a smartphone on a sunlit cafe table",
        "kf1_evidence": "precise anodized/matte surface sheen, connector pin detail, and natural contact shadows across the palm",
        "kf2_subject": "60mm macro close-up of @Image1 snapped directly into the bottom port of a smartphone with its LED/charging indicator visibly illuminated matching @Image2",
        "kf2_evidence": "crisp emissive LED glow, flush gapless port connection, and realistic screen glass reflection",
        "kf3_subject": "hero close-up of @Image1 and its box held upright in the upper-center safe zone with sharp unaltered brand typography",
        "kf3_evidence": "clean industrial edges and natural daylight falloff",
        "context_rest": "a minimalist sunlit wooden desk softly blurred at f/2.0 with uncluttered lower-third desk space for TikTok Shop UI",
        "clip1_shots_3": [
            ("28mm POV close-up", "a hand brings the ultra-compact @Image1 into frame right beside a smartphone on a cafe table", "light desk pick-up sound"),
            ("75mm extreme macro close-up", "the connector of @Image1 snaps straight into the smartphone charging port in one clean one-handed click", "satisfying solid connector snap"),
            ("60mm tight close-up", "the charging indicator LED and phone charging icon light up immediately", "subtle crisp charge chime"),
        ],
        "clip2_shots_3": [
            ("35mm POV hand shot", "one hand comfortably holds and scrolls the smartphone while @Image1 stays seamlessly attached without dangling wires", "light finger screen tap"),
            ("50mm close-up", "a hand slips @Image1 effortlessly into a tiny mini-pouch pocket beside wireless earbuds for scale", "soft pouch slide"),
            ("70mm macro static shot", "slow camera push-in onto the clean matte body and port build of @Image1", "quiet room tone"),
        ],
        "clip3_shots_3": [
            ("35mm desk close-up", "a hand sets the phone upright using @Image1 neatly on a sunlit desk", "crisp desk placement tap"),
            ("75mm front close-up", "tack-sharp focus on the upright front brand mark of @Image1", "quiet modern room tone"),
            ("35mm hero framing", "steady hold of @Image1 and package in the upper-center safe zone with open lower-left cart space", "clean indoor ambience"),
        ],
    },
    "fabric_cleaner_lint": {
        "shot_genre": "Vertical 9:16 raking-light home care UGC photograph",
        "kf1_subject": "a hand positioning the exact tool from @Image1 (keeping its exact body shape, mesh head, and color untouched, 42% occupancy) at the edge of a pilled knit sweater sleeve",
        "kf1_evidence": "raking side-window light throwing individual wool pills into sharp relief alongside real contact shadow beneath the mesh head",
        "kf2_subject": "65mm macro split-area view of the same sweater knit where the right half passed by @Image1 shows smooth restored yarn beside the fuzzy untreated left half",
        "kf2_evidence": "individual knit loops clearly visible under identical directional light with zero fabric damage",
        "kf3_subject": "hero shot of @Image1 held upright in the upper-center safe zone beside the folded refreshed sweater",
        "kf3_evidence": "clean stainless mesh reflection and sharp unaltered product silhouette",
        "context_rest": "a bright tidy Japanese living room table softly out of focus with uncluttered lower-third surface for TikTok Shop UI",
        "clip1_shots_3": [
            ("75mm raking-light macro", "close-up of a worn knit sweater cuff covered in visible fuzz and pilling", "soft wool fabric touch"),
            ("35mm medium-tight shot", "a hand glides @Image1 across the sweater in one steady straight pass", "gentle steady trimmer hum over wool"),
            ("80mm macro close-up", "a clean smooth lane of restored knit weave appears directly behind @Image1", "soft fabric brush"),
        ],
        "clip2_shots_3": [
            ("75mm macro pan", "slow lateral camera pan comparing untreated pilled wool on the left vs smooth restored knit on the right under identical side light", "quiet room tone"),
            ("50mm close-up", "a hand pops open the lint chamber of @Image1 revealing collected fuzz inside", "crisp plastic chamber click"),
            ("50mm tactile shot", "fingers brush once across the restored sweater sleeve showing soft undamaged knit", "soft hand pat on knitwear"),
        ],
        "clip3_shots_3": [
            ("35mm medium close-up", "a thumb clicks @Image1 off cleanly in hand", "crisp power button click"),
            ("70mm front close-up", "slow linear push-in onto the upright front body of @Image1", "quiet room ambience"),
            ("35mm hero framing", "steady hold of @Image1 beside the refreshed knit in the upper-center safe zone, lower-left open", "natural room tone"),
        ],
    },
    "bag_storage": {
        "shot_genre": "Vertical 9:16 natural-light lifestyle organization UGC photograph",
        "kf1_subject": "the exact bag/pouch from @Image1 (keeping its exact fabric texture, color, hardware, and logo untouched, 46% occupancy) unzipped wide open beside daily essentials on a wooden table",
        "kf1_evidence": "crisp stitching grain, metallic zipper teeth glint, and real contact shadows beneath each item",
        "kf2_subject": "45-degree overhead close-up of bottle, wallet, phone, and cosmetic pouch standing upright inside the compartments of @Image1 without bulging",
        "kf2_evidence": "structured interior dividers holding shape and natural shadow depth inside pockets",
        "kf3_subject": "hero shot of @Image1 zipped shut with a clean slim silhouette held in the upper-center safe zone",
        "kf3_evidence": "true material drape, hardware reflection, and unaltered logo typography",
        "context_rest": "a bright minimalist Japanese entryway softly blurred behind with uncluttered lower-third space for TikTok Shop UI",
        "clip1_shots_3": [
            ("35mm tabletop shot", "two hands pull the zipper of @Image1 wide open in one smooth motion beside scattered daily essentials", "smooth zipper pull"),
            ("50mm close-up", "a hand slots a bottle and wallet briskly into the upright interior pockets of @Image1", "soft neat pocket thud"),
            ("35mm overhead angle", "all daily essentials sit neatly organized and visible at a glance inside @Image1", "quiet room tone"),
        ],
        "clip2_shots_3": [
            ("50mm close-up", "a hand zips @Image1 closed smoothly in one pull while the outer silhouette stays sleek and unbulged", "crisp closing zip"),
            ("35mm POV shot", "one hand pulls a smartphone smoothly out of the outer quick-access pocket", "light fabric slide"),
            ("35mm medium shot", "lifting @Image1 comfortably onto the wrist showing lightweight balance", "gentle strap rustle"),
        ],
        "clip3_shots_3": [
            ("75mm macro close-up", "slow push-in across the stitching, zipper hardware, and logo of @Image1", "subtle hardware clink"),
            ("35mm front profile", "@Image1 stands upright on a sunlit counter keeping its clean shape", "quiet room ambience"),
            ("35mm hero framing", "steady hold of @Image1 in the upper-center safe zone with open lower-left cart space", "natural room tone"),
        ],
    },
}


def load_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def load_prompt_brain() -> dict[str, Any]:
    return load_json(PROMPT_BRAIN_PATH)


def empty_memory() -> dict[str, Any]:
    return {
        "schema": "muse2.prompt_memory.v1",
        "generation_count": 0,
        "updated_at": dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "global_repairs": {},
        "genre_repairs": {},
        "product_repairs": {},
        "genre_pacing_delta": {},
        "product_retired_angles": {},
        "product_winning_angles": {},
        "custom_rules": [],
        "winning_exemplars": [],
        "history": [],
    }


def load_memory(mem_path: Path | None) -> dict[str, Any]:
    if mem_path and mem_path.is_file():
        data = load_json(mem_path)
        base = empty_memory()
        base.update(data)
        return base
    return empty_memory()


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


def count_jp_chars(txt: str) -> int:
    return len(re.sub(r"[\s、。！？!?「」『』（）()・…]+", "", txt or ""))


def compress_japanese_to_budget(line: str, max_chars: int) -> str:
    """When learned memory detects voice_cut_off, trim conversational padding particles without losing core meaning."""
    if count_jp_chars(line) <= max_chars:
        return line
    tightened = line
    replacements = [
        ("迷ってたんだけど、", "迷ってたけど、"),
        ("印象がひっくり返った。", "印象が変わった。"),
        ("地味にストレスじゃない？", "ストレスじゃない？"),
        ("一気にラクになった。", "ラクになった。"),
        ("毎日が本当にラクになる。", "毎日がラクになる。"),
        ("チェックしてみて。", "見てみて。"),
        ("毎日使いやすい。", "使いやすい。"),
        ("なのも心強い。", "なのも良い。"),
        ("なのも嬉しい。", "のも嬉しい。"),
        ("ちょっとこれ見て。", "これ見て。"),
    ]
    for old, new in replacements:
        if count_jp_chars(tightened) <= max_chars:
            break
        tightened = tightened.replace(old, new)
    return tightened


def split_line_across_shots(line: str, n_shots: int) -> list[str]:
    """Split a clip's spoken Japanese line into per-shot clauses so dialogue sits INSIDE each Shot block (Rule R06)."""
    if n_shots <= 1:
        return [line.strip()]
    parts = [p.strip() for p in re.split(r"(?<=[、。！？!?])", line.strip()) if p.strip()]
    if len(parts) >= n_shots:
        # Group sequentially into n_shots balanced buckets
        buckets = [""] * n_shots
        for idx, pt in enumerate(parts):
            b_i = min(n_shots - 1, int(idx * n_shots / len(parts)))
            buckets[b_i] = (buckets[b_i] + pt).strip()
        if all(buckets):
            return buckets
    # Fallback: split cleanly at particle boundary near proportional character marks
    s = line.strip()
    out: list[str] = []
    rem = s
    for k in range(n_shots - 1, 0, -1):
        target = max(4, len(rem) // (k + 1))
        best = target
        for off in range(0, min(6, target - 1)):
            for cand in (target + off, target - off):
                if 3 <= cand <= len(rem) - 3 and rem[cand - 1] in "、。はがをにでとへもやのしどて":
                    best = cand
                    break
            else:
                continue
            break
        out.append(rem[:best].strip())
        rem = rem[best:].strip()
    out.append(rem)
    return [x for x in out if x]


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
    return re.sub(r"[ \t]{2,}", " ", out).strip()


def select_evolved_angle(
    requested_angle: str,
    product: str,
    offer: str,
    memory: dict[str, Any],
    auto_select: bool = False,
) -> tuple[str, str]:
    """Selects or rotates away from retired angles based on learned PDCA memory!"""
    prod_key = product.strip().lower()
    retired = set((memory.get("product_retired_angles") or {}).get(prod_key, []))
    winners = (memory.get("product_winning_angles") or {}).get(prod_key, [])

    if requested_angle == "sale_urgency" and offer != "verified_sale":
        requested_angle = "gap_surprise"

    if (auto_select or requested_angle in retired) and len(retired) < len(ANGLE_ARCHETYPES) - 1:
        # Prefer an untested angle first, or proven winner if requested_angle failed
        order = ["skeptic_flip", "gap_surprise", "morning_pain", "stop_regret", "time_saving_hack"]
        if offer == "verified_sale":
            order.insert(0, "sale_urgency")
        for cand in order:
            if cand not in retired and cand not in winners:
                reason = (
                    f"前回 '{requested_angle}' が冒頭未達のため未テストの '{cand}' へ自動ローテーション"
                    if requested_angle in retired else f"未テスト切り口 '{cand}' を自動選定"
                )
                return cand, reason
        for w in winners:
            if w not in retired:
                return w, f"過去WIN実績のある '{w}' を優先選定"

    return requested_angle, "指定アングルを採用"


def collect_active_learnings(
    product: str,
    proof_id: str,
    memory: dict[str, Any],
    brain: dict[str, Any],
) -> dict[str, Any]:
    prod_key = product.strip().lower()
    ops = brain["repair_operators"]

    active_ids: list[str] = []
    for src_map in (
        memory.get("global_repairs") or {},
        (memory.get("genre_repairs") or {}).get(proof_id) or {},
        (memory.get("product_repairs") or {}).get(prod_key) or {},
    ):
        for sym_id, count in src_map.items():
            if count > 0 and sym_id in ops and sym_id not in active_ids:
                active_ids.append(sym_id)

    img_patches: list[str] = []
    vid_patches: list[str] = []
    applied_notes: list[str] = []
    max_shots_per_clip = 3
    pacing_delta = float((memory.get("genre_pacing_delta") or {}).get(proof_id, 0.0))

    for sym_id in active_ids:
        op = ops[sym_id]
        if op.get("image2_patch"):
            img_patches.append(op["image2_patch"])
        if op.get("video2_patch"):
            vid_patches.append(op["video2_patch"])
        if op.get("max_shots_per_clip_override"):
            max_shots_per_clip = min(max_shots_per_clip, int(op["max_shots_per_clip_override"]))
        applied_notes.append(f"[{sym_id}] {op['label']}対策を自動注入")

    for cr in (memory.get("custom_rules") or []):
        cr_prod = (cr.get("product") or "").strip().lower()
        cr_genre = cr.get("genre") or ""
        if (not cr_prod and not cr_genre) or cr_prod == prod_key or (not cr_prod and cr_genre == proof_id):
            if cr.get("image2_rule"):
                img_patches.append(cr["image2_rule"])
            if cr.get("video2_rule"):
                vid_patches.append(cr["video2_rule"])
            applied_notes.append(f"[custom] {cr.get('note') or cr.get('video2_rule') or cr.get('image2_rule')}")

    win_ex = [
        w for w in (memory.get("winning_exemplars") or [])
        if w.get("genre") == proof_id or (w.get("product") or "").lower() == prod_key
    ]
    if win_ex:
        latest_w = win_ex[-1]
        applied_notes.append(
            f"[WIN実績継承] {latest_w.get('product')}×{latest_w.get('angle_id')} "
            f"(再生{latest_w.get('views', 0):,} / 注文{latest_w.get('orders', 0)}) の勝ち構成リズムを継承"
        )

    chars_per_sec_cap = round(max(6.2, min(9.5, 8.6 + pacing_delta)), 2)
    return {
        "active_repair_ids": active_ids,
        "image2_patches": img_patches,
        "video2_patches": vid_patches,
        "max_shots_per_clip": max_shots_per_clip,
        "chars_per_sec_cap": chars_per_sec_cap,
        "applied_notes": applied_notes,
        "winning_exemplars_matched": win_ex[-2:],
    }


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
    max_chars_per_6s: int,
) -> tuple[list[str], list[list[str]]]:
    full_name = f"{brand}の{product}" if brand and brand.lower() not in product.lower() else product
    p_clean = pain.strip("。、 ") or "使う前のちょっとしたストレス"
    s_clean = surprise.strip("。、 ") or "手に取った瞬間の質感と動きのギャップ"
    b_clean = benefit.strip("。、 ") or "毎日気持ちよく使い続けられること"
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
        c1 = f"{p_clean}で悩んでる人、ちょっとこれ見て。最初の見た目と全然違うの。"
        c2 = f"{s_clean}し、{b_clean}。"
        c3 = f"{sp_clean}なのも心強い。{full_name}、左下のカートからチェックしてみて。"

    raw_lines = [
        compress_japanese_to_budget(c1, max_chars_per_6s),
        compress_japanese_to_budget(c2, max_chars_per_6s),
        compress_japanese_to_budget(c3, max_chars_per_6s),
    ]
    telops = [
        [p_clean[:16], "試して印象が変わった"],
        [s_clean[:16], b_clean[:16]],
        [sp_clean[:16], f"{full_name}\n左下のカートから"],
    ]
    return raw_lines, telops


def audit_compiled_prompts(keyframes: list[dict[str, Any]], clips: list[dict[str, Any]]) -> dict[str, Any]:
    """10-Point Mechanical Prompt Quality Audit verifying zero guesswork violations."""
    all_prompt_text = " ".join(k["prompt"] for k in keyframes) + " " + " ".join(c["prompt"] for c in clips)
    checks: dict[str, bool] = {
        "case_sensitive_Image1_bound": all("@Image1" in k["prompt"] for k in keyframes[::2]) and all("@Image1" in c["prompt"] for c in clips),
        "no_lowercase_image_tag_bug": "@image" not in all_prompt_text,
        "five_beat_single_paragraph_image2": all("\n" not in k["prompt"].strip() and len(k["prompt"]) >= 220 for k in keyframes),
        "inline_quoted_dialogue_inside_shots": all('Shot 1' in c["prompt"] and 'saying: "' in c["prompt"] for c in clips),
        "hard_cut_explicit_scale_jump": all("Hard cut to " in c["prompt"] for c in clips),
        "no_background_music_enforced": all("no background music" in c["prompt"].lower() for c in clips),
        "no_onscreen_text_enforced": all("no burned-in" in c["prompt"].lower() or "no on-screen text" in c["prompt"].lower() or "zero burned-in" in c["prompt"].lower() for c in clips),
        "safe_zone_occupancy_specified": all("lower 35%" in k["prompt"] or "safe zone" in k["prompt"] for k in keyframes),
        "zero_banned_slop_buzzwords": all(
            not re.search(rf"\b{re.escape(bw)}\b", all_prompt_text, re.I)
            for bw in BANNED_SLOP_BUZZWORDS
        ),
        "reference_images_mode_consistent": all("@Image1" in c["reference_inputs"][0] for c in clips),
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "audit_pass": passed == len(checks),
        "score": f"{passed}/{len(checks)}",
        "checks": checks,
    }


def compile_muse2_pack(
    product: str,
    brand: str = "",
    category: str = "",
    proof_profile: str = "",
    pain: str = "",
    surprise: str = "",
    benefit: str = "",
    spec: str = "",
    angle_id: str = "skeptic_flip",
    auto_angle: bool = False,
    mode: str = "pro_3clip",
    persona: str = "faceless_hand",
    offer: str = "none",
    offer_text: str = "",
    memory_path: Path | None = None,
) -> dict[str, Any]:
    brain = load_prompt_brain()
    memory = load_memory(memory_path)
    proof_id, proof_obj = detect_proof_profile(product, category, proof_profile)
    bp = GENRE_VISUAL_BLUEPRINTS.get(proof_id, GENRE_VISUAL_BLUEPRINTS["skincare_serum"])

    chosen_angle_id, angle_reason = select_evolved_angle(angle_id, product, offer, memory, auto_select=auto_angle)
    angle = ANGLE_ARCHETYPES.get(chosen_angle_id, ANGLE_ARCHETYPES["skeptic_flip"])
    learned = collect_active_learnings(product, proof_id, memory, brain)
    db_matches = match_winning_db(product, proof_id, proof_obj, offer=offer)

    max_chars_6s = int(round(6.0 * learned["chars_per_sec_cap"]))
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
        max_chars_per_6s=max_chars_6s,
    )
    audit_issues = sanitize_and_audit_copy(dialogues, offer=offer)
    if audit_issues:
        raise ValueError("\n".join(f"[{x['code']}] {x['message']}" for x in audit_issues))

    persona_clause = (
        "strictly face-less Japanese creator POV where only clean natural hands and wrists enter the frame"
        if persona == "faceless_hand"
        else "authentic 20s Japanese creator UGC framing with natural unretouched skin texture and relatable apartment depth"
    )
    brand_quote = f'Exact printed brand mark "{brand} {product}" locked to @Image1.' if brand else f'Exact printed label "{product}" locked to @Image1.'
    img_extra = (" " + " ".join(learned["image2_patches"])) if learned["image2_patches"] else ""
    vid_extra = (" " + " ".join(learned["video2_patches"])) if learned["video2_patches"] else ""

    # 1) Muse Image 2 Keyframe Prompts — Strict Official 5-Beat Single Coherent Paragraph (R02, R03, R07)
    kf_defs = [
        ("KF1_hook_anchor", ["@Image1 (商品正面の実写画像)"], bp["kf1_subject"], bp["kf1_evidence"]),
        ("KF2_proof_peak", ["@Image1 (商品正面の実写画像)", "@Image2 (質感・断面・点灯の実写 ※任意)"], bp["kf2_subject"], bp["kf2_evidence"]),
        ("KF3_hero_cta", ["@Image1 (商品正面の実写画像)"], bp["kf3_subject"], bp["kf3_evidence"]),
    ]
    image2_keyframes: list[dict[str, Any]] = []
    for kf_id, refs, subj, evid in kf_defs:
        p_5beat = strip_slop_buzzwords(
            f"{bp['shot_genre']} featuring {subj}, {persona_clause}. "
            f"{brand_quote if '@Image1' in subj else ''} "
            f"Physical details show {evid}. "
            f"Grounded in {bp['context_rest']}. "
            f"{angle['lighting']}, subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.{img_extra}"
        )
        image2_keyframes.append({
            "id": kf_id,
            "model": "muse-image-2",
            "aspect_ratio": "9:16",
            "resolution": "2k",
            "reference_inputs": refs,
            "prompt": p_5beat,
        })

    # 2) Muse Video 2 Multi-Shot Director Prompts (R01 reference_images + R04 1-action-1-camera + R05 Hard cut scale jump + R06 inline shot dialogue & no BGM)
    n_shots_clip = learned["max_shots_per_clip"]
    delivery_tag = (
        "accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying"
        if persona == "faceless_hand"
        else "with natural Japanese creator vocal delivery (close-mic clarity, brisk conversational pace) saying"
    )

    def build_clip_prompt(raw_shots: list[tuple[str, str, str]], dlg_line: str, anchor_kf: str) -> str:
        active_shots = raw_shots[:n_shots_clip]
        clauses = split_line_across_shots(dlg_line, len(active_shots))
        while len(clauses) < len(active_shots):
            clauses.append("")
        step_dur = round(6.0 / len(active_shots), 1)

        shot_blocks: list[str] = []
        foley_list: list[str] = []
        for idx_s, ((cam_scale, phys_act, foley_cue), clause) in enumerate(zip(active_shots, clauses), start=1):
            t0 = round((idx_s - 1) * step_dur, 1)
            t1 = 6.0 if idx_s == len(active_shots) else round(idx_s * step_dur, 1)
            prefix = f"Shot {idx_s} ({t0:.1f}–{t1:.1f}s): {cam_scale.capitalize()}," if idx_s == 1 else f"Shot {idx_s} ({t0:.1f}–{t1:.1f}s): Hard cut to {cam_scale},"
            dlg_part = f', {delivery_tag}: "{clause}"' if clause else ""
            shot_blocks.append(f"{prefix} {phys_act}{dlg_part}.")
            foley_list.append(foley_cue)

        header = (
            f"Vertical 9:16 UGC product video referencing @Image1 (the exact {product} package, keeping its geometry, cap, color, and front label untouched across every cut) "
            f"and @Image2 ({anchor_kf} lighting and scene layout anchor). {persona_clause.capitalize()}. {angle['lighting']}."
        )
        audio_tail = (
            f"Audio: {', '.join(foley_list)}, crisp close-mic Japanese vocal track, "
            f"no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.{vid_extra}"
        )
        return strip_slop_buzzwords(header + "\n\n" + "\n".join(shot_blocks) + "\n\n" + audio_tail)

    if mode == "fast_1clip":
        fast_shots = [bp["clip1_shots_3"][0], bp["clip1_shots_3"][1], bp["clip2_shots_3"][0], bp["clip3_shots_3"][2]]
        fast_clauses = [dialogues[0], dialogues[1], dialogues[2], ""]
        blocks = []
        times = [(0.0, 4.0), (4.0, 8.0), (8.0, 12.5), (12.5, 16.0)]
        for i_s, ((cam, act, _), cl, (t0, t1)) in enumerate(zip(fast_shots, fast_clauses, times), start=1):
            pref = f"Shot {i_s} ({t0:.1f}–{t1:.1f}s): {cam.capitalize()}," if i_s == 1 else f"Shot {i_s} ({t0:.1f}–{t1:.1f}s): Hard cut to {cam},"
            d_s = f', {delivery_tag}: "{cl}"' if cl else ""
            blocks.append(f"{pref} {act}{d_s}.")
        p_fast = strip_slop_buzzwords(
            f"Vertical 9:16 UGC product video referencing @Image1 (exact {product} package locked across all cuts) and @Image2 (KF1_hook_anchor). "
            f"{persona_clause.capitalize()}. {angle['lighting']}.\n\n"
            + "\n".join(blocks)
            + f"\n\nAudio: crisp tactile product Foley, clear close-mic Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.{vid_extra}"
        )
        video2_clips = [{
            "id": "CLIP_ALL_16S",
            "title": "16秒一発マルチショット（4カット内蔵・reference_images一貫性ロック）",
            "model": "muse-video-2",
            "conditioning_mode": "reference_images",
            "duration": 16,
            "aspect_ratio": "9:16",
            "resolution": "720p",
            "reference_inputs": ["@Image1 (商品正面実写)", "@Image2 (KF1_hook_anchor)"],
            "spoken_japanese": " ".join(dialogues),
            "prompt": p_fast,
        }]
    else:
        c_specs = [
            ("CLIP1_HOOK_6S", f"Scene 1（0〜6秒）：冒頭2秒アンカー＆導入（{n_shots_clip}カット内蔵）", "KF1_hook_anchor", bp["clip1_shots_3"], dialogues[0]),
            ("CLIP2_PROOF_6S", f"Scene 2（6〜12秒）：物理変化マクロ＆快適さ実証（{n_shots_clip}カット内蔵）", "KF2_proof_peak", bp["clip2_shots_3"], dialogues[1]),
            ("CLIP3_CTA_6S", f"Scene 3（12〜18秒）：商品スペック＆左下カート誘導（{n_shots_clip}カット内蔵）", "KF3_hero_cta", bp["clip3_shots_3"], dialogues[2]),
        ]
        video2_clips = []
        for cid, ctitle, kf_id, r_shots, dlg in c_specs:
            video2_clips.append({
                "id": cid,
                "title": ctitle,
                "model": "muse-video-2",
                "conditioning_mode": "reference_images",
                "duration": 6,
                "aspect_ratio": "9:16",
                "resolution": "720p",
                "reference_inputs": ["@Image1 (商品正面実写)", f"@Image2 ({kf_id})"],
                "spoken_japanese": dlg,
                "prompt": build_clip_prompt(r_shots, dlg, kf_id),
            })

    prompt_audit = audit_compiled_prompts(image2_keyframes, video2_clips)
    total_chars = sum(count_jp_chars(d) for d in dialogues)
    total_sec = 16 if mode == "fast_1clip" else 18
    total_cuts = 4 if mode == "fast_1clip" else (3 * n_shots_clip)
    gen_num = int(memory.get("generation_count", 0)) + 1

    ref_summary = (
        "、".join(f"No.{m['no']} @{m['handle']}（{m['views']:,}再生）" for m in db_matches[:3])
        if db_matches else f"汎用勝ち型 {angle['universal_pattern']} × {proof_obj['label']}"
    )
    clean_prod_tag = re.sub(r"\s+", "", product)
    clean_brand_tag = re.sub(r"\s+", "", brand) if brand else ""
    learned_banner = (
        "\n".join(f"  - {nt}" for nt in learned["applied_notes"])
        if learned["applied_notes"] else "  - 初期実測コーパス R01〜R08（8原則）を標準適用"
    )

    muse_agent_master_prompt = (
        f"あなたはTikTok Shop特化の『自己進化型 Muse 2 クリエイティブディレクター（Generation #{gen_num}）』です。\n"
        f"添付した商品実写画像を厳密に大文字タグ `@Image1` としてロックし、"
        f"以下の学習済み設計（参照構造: {ref_summary} / 切り口: {angle['label']} [{angle_reason}]）に従って、"
        f"**① Muse Image 2（9:16・2K）でキーフレーム3枚を生成 → ② 続けて各キーフレームを `@Image2` に添えて Muse Video 2（9:16・720p・reference_imagesモード・音声同期）で動画生成 → ③ 最後に下記の8項目で生成映像・音声を自己検品し、崩れがあれば最大2回プロンプトを自動修正して再生成** してから提出してください。\n\n"
        f"【今回自動反映された学習メモリー（Generation #{gen_num} / 発話上限 {learned['chars_per_sec_cap']}字/秒）】\n"
        f"{learned_banner}\n\n"
        f"---\n"
        f"### STEP 1: Muse Image 2 キーフレーム生成（9:16 / 2K / 公式5-Beat単一段落）\n\n"
        + "\n\n".join(f"#### {kf['id']}\n```text\n{kf['prompt']}\n```" for kf in image2_keyframes)
        + "\n\n---\n"
        f"### STEP 2: Muse Video 2 マルチショット動画生成（9:16 / 720p / ショット内セリフ＆Foley同期）\n"
        f"※ハードカット後の商品変形を防ぐため、`first_frame` 単独ではなく `reference_images` に `@Image1`（商品実写）と `@Image2`（対応するSTEP 1の2Kキーフレーム）を渡してください。\n\n"
        + "\n\n".join(
            f"#### {vc['title']}（duration: {vc['duration']}s / refs: {', '.join(vc['reference_inputs'])}）\n```text\n{vc['prompt']}\n```"
            for vc in video2_clips
        )
        + "\n\n---\n"
        f"### STEP 3: Muse 自身の生成後マルチモーダル自己検品＆自動リテイク規約（提出前必須）\n"
        f"生成した画像・動画を自分の視覚・聴覚で確認し、1つでも該当したらユーザーへ出す前にプロンプトへ修正パッチを足して再生成すること：\n"
        f"1. ラベル文字・ロゴが `@Image1` から崩れた → ボトル回転を止め、レンズ正対（12度以内）＋カメラpush-inへ修正して再生成\n"
        f"2. Hard cut がヌルッと変形（モーフ）した → 前後ショットの焦点距離差を `28mm Medium → 85mm Extreme Macro` に広げて再生成\n"
        f"3. 指が増えた・手元が不自然 → 指1本の直線グライド1動作だけに単純化して再生成\n"
        f"4. セリフ語尾が切れた / BGMが混ざった → セリフを4文字削り末尾0.6秒のroom-tone余白と `zero musical score` を強めて再生成\n"
        f"5. 合格したら、今回うまくいったプロンプトの発見を1行メモとして添え、以下のTikTok投稿用テキストを一緒に出力する：\n"
        + "\n".join(f"   - Clip {i}: 「{d}」" for i, d in enumerate(dialogues, start=1))
        + f"\n   - キャプション先頭: `#PR #{clean_prod_tag}`"
    )

    payload = {
        "schema": "muse2.prompt_pack.v6.1",
        "generation_number": gen_num,
        "product": product,
        "brand": brand,
        "proof_profile": proof_id,
        "proof_profile_label": proof_obj["label"],
        "angle": angle,
        "angle_selection_reason": angle_reason,
        "mode": mode,
        "persona": persona,
        "offer": offer,
        "total_duration_sec": total_sec,
        "total_visual_shots": total_cuts,
        "total_spoken_chars": total_chars,
        "target_chars_per_sec": round(total_chars / total_sec, 2),
        "learned_state_applied": learned,
        "prompt_quality_audit": prompt_audit,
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


def infer_symptoms_from_note(note: str, brain: dict[str, Any]) -> list[str]:
    if not note.strip():
        return []
    found: list[str] = []
    for sym_id, op in brain["repair_operators"].items():
        if any(kw in note for kw in op.get("keywords", [])):
            found.append(sym_id)
    return found


def record_learning_event(
    memory_path: Path,
    product: str,
    genre: str = "",
    angle_id: str = "skeptic_flip",
    symptoms: list[str] | None = None,
    note: str = "",
    custom_image_rule: str = "",
    custom_video_rule: str = "",
    views: int | None = None,
    likes: int | None = None,
    saves: int | None = None,
    orders: int | None = None,
    gmv_roi: str = "",
    mark_win: bool = False,
) -> dict[str, Any]:
    brain = load_prompt_brain()
    ops = brain["repair_operators"]
    mem = load_memory(memory_path)
    proof_id, _ = detect_proof_profile(product, genre, genre)
    prod_key = product.strip().lower()

    detected = list(dict.fromkeys((symptoms or []) + infer_symptoms_from_note(note, brain)))
    detected = [s for s in detected if s in ops]

    # 3-Stage 48h / GMV PDCA auto-diagnosis
    pdca_verdict = "LEARNING_LOGGED"
    if views is not None:
        v = max(0, int(views))
        lk = max(0, int(likes or 0))
        sv = max(0, int(saves or 0))
        od = max(0, int(orders or 0))
        roi = (gmv_roi or "").strip().lower()
        like_rate = (lk / v) if v > 0 else 0.0
        save_rate = (sv / v) if v > 0 else 0.0

        if roi == "ok" or (od >= 2 and roi != "ng"):
            pdca_verdict = "WIN"
            mark_win = True
        elif od == 1 and roi == "":
            pdca_verdict = "INSUFFICIENT_DATA_NEED_ROI"
        elif roi == "ng":
            pdca_verdict = "LOSE_ROI_NG"
            if "low_cart_ctr_or_gmv" not in detected:
                detected.append("low_cart_ctr_or_gmv")
        elif v < 1000 and od == 0:
            pdca_verdict = "BOTTLENECK_L1_HOOK"
            if "low_hook_stop_rate" not in detected:
                detected.append("low_hook_stop_rate")
        elif like_rate < 0.005 and save_rate < 0.0015 and od == 0:
            pdca_verdict = "BOTTLENECK_L2_RETENTION"
            if "low_save_or_watch_rate" not in detected:
                detected.append("low_save_or_watch_rate")
        elif od == 0:
            pdca_verdict = "BOTTLENECK_L3_CART_CTA"
            if "low_cart_ctr_or_gmv" not in detected:
                detected.append("low_cart_ctr_or_gmv")

    mem["generation_count"] = int(mem.get("generation_count", 0)) + 1
    mem["updated_at"] = dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    pacing_shift = 0.0
    for sym_id in detected:
        op = ops[sym_id]
        pacing_shift += float(op.get("pacing_delta", 0.0))
        if sym_id in GLOBAL_PHYSICS_SYMPTOMS:
            g_map = mem.setdefault("genre_repairs", {}).setdefault(proof_id, {})
            g_map[sym_id] = int(g_map.get(sym_id, 0)) + 1
        else:
            p_map = mem.setdefault("product_repairs", {}).setdefault(prod_key, {})
            p_map[sym_id] = int(p_map.get(sym_id, 0)) + 1

        if op.get("rotate_angle") and angle_id:
            ret_list = mem.setdefault("product_retired_angles", {}).setdefault(prod_key, [])
            if angle_id not in ret_list:
                ret_list.append(angle_id)

    if abs(pacing_shift) > 1e-6:
        gp = mem.setdefault("genre_pacing_delta", {})
        gp[proof_id] = round(max(-2.4, min(1.0, float(gp.get(proof_id, 0.0)) + pacing_shift)), 2)

    if custom_image_rule.strip() or custom_video_rule.strip():
        mem.setdefault("custom_rules", []).append({
            "added_at": mem["updated_at"],
            "product": product,
            "genre": proof_id,
            "note": note.strip(),
            "image2_rule": custom_image_rule.strip(),
            "video2_rule": custom_video_rule.strip(),
        })

    if mark_win:
        pdca_verdict = "WIN"
        w_angles = mem.setdefault("product_winning_angles", {}).setdefault(prod_key, [])
        if angle_id and angle_id not in w_angles:
            w_angles.append(angle_id)
        mem.setdefault("winning_exemplars", []).append({
            "recorded_at": mem["updated_at"],
            "product": product,
            "genre": proof_id,
            "angle_id": angle_id,
            "views": views or 0,
            "orders": orders or 0,
            "gmv_roi": gmv_roi or "ok",
            "note": note.strip(),
        })

    event_summary = {
        "generation": mem["generation_count"],
        "timestamp": mem["updated_at"],
        "product": product,
        "genre": proof_id,
        "angle_id": angle_id,
        "verdict": pdca_verdict,
        "detected_symptoms": detected,
        "mutations_activated": [ops[s]["label"] for s in detected],
        "new_genre_chars_per_sec_cap": round(max(6.2, min(9.5, 8.6 + float(mem.get("genre_pacing_delta", {}).get(proof_id, 0.0)))), 2),
        "note": note.strip(),
    }
    mem.setdefault("history", []).append(event_summary)
    save_json(memory_path, mem)
    return {
        "status": "LEARNED_AND_SAVED",
        "memory_path": str(memory_path.resolve()),
        "event": event_summary,
    }


def list_angles_for_product(product: str, category: str = "", offer: str = "none", memory_path: Path | None = None) -> dict[str, Any]:
    proof_id, proof_obj = detect_proof_profile(product, category)
    mem = load_memory(memory_path)
    prod_key = product.strip().lower()
    retired = set((mem.get("product_retired_angles") or {}).get(prod_key, []))
    winners = set((mem.get("product_winning_angles") or {}).get(prod_key, []))
    db_matches = match_winning_db(product, proof_id, proof_obj, offer=offer)
    angles = [
        {
            "angle_id": aid,
            "label": a["label"],
            "universal_pattern": a["universal_pattern"],
            "hook_formula": a["hook_formula"],
            "status": "WIN_PROVEN" if aid in winners else ("RETIRED_LOW_HOOK" if aid in retired else "AVAILABLE"),
            "enabled": (aid != "sale_urgency" or offer == "verified_sale") and (aid not in retired),
        }
        for aid, a in ANGLE_ARCHETYPES.items()
    ]
    return {
        "product": product,
        "generation_count": mem.get("generation_count", 0),
        "proof_profile": proof_id,
        "proof_profile_label": proof_obj["label"],
        "matched_winning_db": db_matches,
        "available_angles": angles,
    }


def cmd_angles(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    res = list_angles_for_product(args.product, args.category, args.offer, mem_p)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_compile(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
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
            auto_angle=args.auto_angle,
            mode=args.mode,
            persona=args.persona,
            offer=args.offer,
            offer_text=args.offer_text,
            memory_path=mem_p,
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


def cmd_learn(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    sym_list = [x.strip() for x in (args.symptoms or "").split(",") if x.strip()]
    res = record_learning_event(
        memory_path=mem_p,
        product=args.product,
        genre=args.genre,
        angle_id=args.angle_id,
        symptoms=sym_list,
        note=args.note,
        custom_image_rule=args.custom_image_rule,
        custom_video_rule=args.custom_video_rule,
        views=args.views,
        likes=args.likes,
        saves=args.saves,
        orders=args.orders,
        gmv_roi=args.gmv_roi,
        mark_win=args.win,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    mem = load_memory(mem_p)
    print(json.dumps({"memory_path": str(mem_p.resolve()), **mem}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop × Meta Muse 2 Self-Improving Prompt Engine (v6.1)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("angles", help="List 6 angles with learned WIN / RETIRED status and 252-DB matches")
    pa.add_argument("--product", required=True)
    pa.add_argument("--category", default="")
    pa.add_argument("--offer", choices=["none", "verified_sale"], default="none")
    pa.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    pa.set_defaults(func=cmd_angles)

    pc = sub.add_parser("compile", help="Compile Muse Image 2 + Muse Video 2 prompts using accumulated prompt_memory.json")
    pc.add_argument("--product", required=True)
    pc.add_argument("--brand", default="")
    pc.add_argument("--category", default="")
    pc.add_argument("--proof-profile", default="")
    pc.add_argument("--pain", required=True)
    pc.add_argument("--surprise", required=True)
    pc.add_argument("--benefit", required=True)
    pc.add_argument("--spec", default="")
    pc.add_argument("--angle-id", choices=list(ANGLE_ARCHETYPES.keys()), default="skeptic_flip")
    pc.add_argument("--auto-angle", action="store_true", help="Auto-rotate to best untested/winning angle from memory")
    pc.add_argument("--mode", choices=["pro_3clip", "fast_1clip"], default="pro_3clip")
    pc.add_argument("--persona", choices=["faceless_hand", "ugc_creator"], default="faceless_hand")
    pc.add_argument("--offer", choices=["none", "verified_sale"], default="none")
    pc.add_argument("--offer-text", default="")
    pc.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    pc.add_argument("--out-dir", default="")
    pc.set_defaults(func=cmd_compile)

    pl = sub.add_parser("learn", help="Record generation defects, discovered prompt tricks, or 48h/GMV metrics to evolve next prompts")
    pl.add_argument("--product", required=True)
    pl.add_argument("--genre", default="")
    pl.add_argument("--angle-id", default="skeptic_flip")
    pl.add_argument("--symptoms", default="", help="Comma-separated symptom IDs (e.g. label_warped,voice_cut_off)")
    pl.add_argument("--note", default="", help="Natural language feedback (auto-detects symptoms too!)")
    pl.add_argument("--custom-image-rule", default="", help="Explicit new rule to inject into future Muse Image 2 prompts")
    pl.add_argument("--custom-video-rule", default="", help="Explicit new rule to inject into future Muse Video 2 prompts")
    pl.add_argument("--views", type=int, default=None)
    pl.add_argument("--likes", type=int, default=None)
    pl.add_argument("--saves", type=int, default=None)
    pl.add_argument("--orders", type=int, default=None)
    pl.add_argument("--gmv-roi", choices=["", "ok", "ng"], default="")
    pl.add_argument("--win", action="store_true", help="Explicitly promote this prompt pattern as a winner")
    pl.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    pl.set_defaults(func=cmd_learn)

    ps = sub.add_parser("status", help="Show accumulated prompt learning ledger")
    ps.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    ps.set_defaults(func=cmd_status)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
