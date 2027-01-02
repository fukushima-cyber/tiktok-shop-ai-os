#!/usr/bin/env python3
"""
Build the anatomized 3-axis selector catalog (`content/data/prompt_selector_catalog.v1.json`)
for TikTok Shop × Meta Muse 2 OS v18.0.

Merges:
  1. content/data/drive_assets_live.v1.json (4 Drive-registered products + reference folders)
  2. content/data/cases_db.v1.json (verified calm7 / senseware_whitemusk dossiers & raw voices)
  3. workspace/work/dermau_v16_center_spoken_t2_plan.json (verified Derma:U bottle facts & 3-line legal_note)
  4. content/data/win_loss_benchmarks.v1.json (TRACE_BP_01..04 + top winners)
  5. content/data/winning_hooks_live.v1.json (31 clean winning entries)
  6. Optional Vault AI watched 300 JSONL (`AI詳細確認済.jsonl`) when present locally

Output is static, repo-committed, and safe for both beginner UI (zero banned jargon in UI fields)
and pinpoint Muse prompt compilation (browser JS + `muse_studio.py prompt`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DATA = REPO_ROOT / "content" / "data"
DRIVE_ASSETS_PATH = CONTENT_DATA / "drive_assets_live.v1.json"
CASES_DB_PATH = CONTENT_DATA / "cases_db.v1.json"
BENCHMARKS_PATH = CONTENT_DATA / "win_loss_benchmarks.v1.json"
WINNING_HOOKS_PATH = CONTENT_DATA / "winning_hooks_live.v1.json"
DERMAU_PLAN_PATH = REPO_ROOT / "workspace" / "work" / "dermau_v16_center_spoken_t2_plan.json"
DEFAULT_AI_WATCHED_PATH = (
    Path.home() / "Documents" / "Obsidian Vault" / "outputs" / "2026-12-16_tiktok1038" / "AI詳細確認済.jsonl"
)
OUT_CATALOG_PATH = CONTENT_DATA / "prompt_selector_catalog.v1.json"

# Must stay 100% aligned with test_08 & test_19 beginner jargon checks
BEGINNER_JARGON_TOKENS = (
    "MOL",
    "MOA",
    "EX-005",
    "EX-007",
    "EX-011",
    "PAYOFF",
    "CHOOSE",
    "Foley",
    "POV",
    "Monid",
    "JSON",
    "CTA",
    "CTR",
    "オーガニック",
    "AI肌変化BA",
    "商材",
)
BEGINNER_BA_RE = re.compile(r"\bBA\b|肌変化BA")


def sanitize_ui_text(text: str) -> str:
    """Replace internal/marketing jargon in UI-facing labels with plain Japanese."""
    s = str(text or "").strip()
    replacements = [
        ("AI肌変化BA", "AIによる肌変化の使用前後比較"),
        ("肌変化BA", "肌変化の使用前後比較"),
        ("商材", "商品"),
        ("オーガニック", "通常投稿"),
        ("Foley", "生活音"),
        ("POV", "手元目線"),
        ("JSON", "仕上げ用データ"),
        ("CTA", "購入案内"),
        ("CTR", "クリック率"),
        ("Monid", "集計データ"),
        ("PAYOFF", "結果先出し"),
        ("CHOOSE", "疑問検証"),
        ("MOL", "視聴前の気分"),
        ("MOA", "購入の決め手"),
        ("EX-005", ""),
        ("EX-007", ""),
        ("EX-011", ""),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    s = re.sub(r"\bBA\b", "使用前後の比較", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    return s


def assert_ui_clean(obj: Any, path_label: str = "root") -> None:
    if isinstance(obj, str):
        for tok in BEGINNER_JARGON_TOKENS:
            if tok in obj:
                raise ValueError(f"Banned beginner jargon '{tok}' found in UI field {path_label}: {obj}")
        if BEGINNER_BA_RE.search(obj):
            raise ValueError(f"Banned BA token found in UI field {path_label}: {obj}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            assert_ui_clean(item, f"{path_label}[{idx}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            assert_ui_clean(v, f"{path_label}.{k}")


def format_views_ja(views: int) -> str:
    n = int(views or 0)
    if n >= 10000:
        val = n / 10000.0
        if val >= 100:
            return f"{val:.1f}万再生"
        return f"{val:.1f}万再生".replace(".0万", "万")
    if n > 0:
        return f"{n:,}再生"
    return "実視聴分析済"


def load_ai_watched_index(jsonl_path: Path) -> dict[str, dict[str, Any]]:
    index: dict[str, dict[str, Any]] = {}
    if not jsonl_path.exists():
        return index
    with jsonl_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            vid = str(rec.get("動画ID") or "").strip()
            if not vid:
                m = re.search(r"/video/(\d+)", str(rec.get("URL") or ""))
                if m:
                    vid = m.group(1)
            if vid:
                index[vid] = rec
    return index


def parse_cut_times(raw: Any) -> list[float]:
    if isinstance(raw, list):
        out = []
        for x in raw:
            try:
                out.append(float(x))
            except (TypeError, ValueError):
                pass
        return out
    if isinstance(raw, str):
        out = []
        for part in raw.split(","):
            part = part.strip()
            if not part:
                continue
            try:
                out.append(float(part))
            except ValueError:
                pass
        return out
    return []


# Verified shot descriptions for registered Drive video clips (never fabricated)
CALM7_CLIP_LABELS: dict[str, str] = {
    "15A9C73E-CE06-4214-854F-3A9C9ED838AC.MOV": "04：塗布前の素肌頬〜白い筋〜塗り広げ〜なじみ後の連続実写",
    "22A7AA0E-A06D-4A6D-BCAF-9FEEBD460260.MOV": "05：ピタッと吸いつく表面サラサラの頬タッチ実写",
    "36829376-2165-48AF-B3C7-773BBCE41ED5.MOV": "10：成分ラベル接写・ボトル正面・手元持ち実写（基準アンカー）",
    "C0135783-81FD-4FCF-B921-D38004C3A02B.MOV": "15：開栓〜スポイト糸引き〜先端の白い濃厚ドロップ接写",
    "FCBAE53A-69C9-4590-A957-3B7D30DEF804.MOV": "19：朝の光の中のツヤ頬実写",
}

SENSEWARE_CLIP_LABELS: dict[str, str] = {
    "senseware_add20261031_01_wrist_apply_raw.mp4": "01：手首内側に指でバームを塗布する手元実写（6.1s）",
    "senseware_add20261031_02_cans_boxes_pushin_raw.mp4": "02：黒丸缶2個と黒箱2個へのプッシュイン（3.3s・手なし・締め向き）",
    "senseware_add20261031_03_wrist_twist_raw.mp4": "03：手首をひねって香りを確認する手元実写（3.0s・横に商品）",
    "senseware_add20261031_04_open_lid_raw.mp4": "04：黒丸缶のふたを開けて白い固形バームを見せる手元実写（3.2s）",
    "senseware_add20261031_05_palms_present_raw.mp4": "05：両手のひらに2箱と2缶を提示する手元実写（4.3s）",
    "senseware_add20261031_06_finger_scoop_raw.mp4": "06：黒丸缶から白い固形バームを指ですくう接写（3.9s）",
    "senseware_add20261031_09_two_cans_hands_raw.mp4": "09：両手に黒丸缶1個ずつ提示（2.4s・左ホワイトムスク／右ベルガモット・左右反転厳禁）",
    "senseware_add20261031_10_cans_boxes_pushin2_raw.mp4": "10：缶と箱に寄る短尺カット（2.0s・手なし）",
    "senseware_add20261031_11_wrist_apply_4k_raw.mp4": "11：4K手首塗布・なじみ接写（6.6s・01別テイク）",
    "senseware_add20261031_12a_boxes_present_raw.mp4": "12a：2箱を手前に提示（9.0s・左手前ベルガモット／右手前ホワイトムスク）",
    "senseware_add20261031_12b_cans_only_raw.mp4": "12b：缶2個提示（1.9s・0.4〜1.0sのみ手なし缶2個）",
    "senseware_add20261031_13_flatlay_pushin_raw.mp4": "13：真上から2缶・2箱の平置きプッシュイン（4.2s・手なし）",
    "senseware_add20261031_14_single_can_gray_raw.mp4": "14：グレー背景に黒丸缶1個（4.8s・ふたに香り名なし／香り名発話行NG）",
}

DERMAU_DEFAULT_LEGAL_NOTE = (
    "※美容液成分95%以上（基材を除く、水を含む）／ケラチン・ビオチン：毛髪補修。\n"
    "※ブロー・ブラッシング併用時のイメージを含みます。\n"
    "※個人の感想であり効果効能を保証するものではありません。"
)

DERMAU_DEFAULT_TTS_PRONUNCIATIONS: dict[str, str] = {
    "Derma:U": "ダーマユー",
    "PDRN": "ピーディーアールエヌ",
    "95%": "きゅうじゅうごパーセント",
    "95％": "きゅうじゅうごパーセント",
    "3種": "さんしゅ",
    "3種類": "さんしゅるい",
    "肌管理発想": "はだかんりはっそう",
    "洗う方": "あらうほう",
}

DERMAU_CLIP_LABELS: dict[str, str] = {
    "v18.mp4": "v18：同一人物・同一室内のブラッシング＆毛先・水光ツヤ髪実写（主軸確認済み）",
}


def build_cases(
    drive_assets: dict[str, Any],
    cases_db: dict[str, Any],
    dermau_plan: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    cases_by_id = {c["case_id"]: c for c in cases_db.get("cases", [])}
    ref_folders = drive_assets.get("reference_only_folders", [])

    def find_ref_folder(prefix: str) -> dict[str, Any] | None:
        for rf in ref_folders:
            if rf.get("folder_name", "").startswith(prefix):
                return {
                    "folder_name": rf["folder_name"],
                    "folder_url": rf["folder_url"],
                    "structure_only_warning": "このフォルダ内は第三者投稿・研究参考用のみです。映像の切り貼り・流用は厳禁（構成やカット速度の参考のみに使用し、映像は自社素材＋Muse 2で制作）。",
                }
        return None

    out: list[dict[str, Any]] = []
    for prod in drive_assets.get("usable_products", []):
        pkey = prod["product_key"]
        cid = prod.get("case_id") or pkey
        db_case = cases_by_id.get(prod.get("case_id") or "")

        # Map clips with verified labels
        clips_list = []
        for v in prod.get("videos", []):
            name = v["name"]
            if pkey == "calm7":
                shot_label = CALM7_CLIP_LABELS.get(name, f"自社撮影クリップ（{name}）")
            elif pkey == "senseware_whitemusk":
                shot_label = SENSEWARE_CLIP_LABELS.get(name, f"自社撮影HDRクリップ（{name}）")
            elif pkey == "derma_u":
                shot_label = DERMAU_CLIP_LABELS.get(name, f"公式実写ヘアケアクリップ（{name}）")
            else:
                shot_label = f"登録実写クリップ（{name}）"
            clips_list.append(
                {
                    "name": name,
                    "id": v["id"],
                    "download_url": v["download_url"],
                    "source_group": v.get("source_group", ""),
                    "shot_label": shot_label,
                }
            )

        images_list = [
            {
                "name": im["name"],
                "id": im["id"],
                "download_url": im["download_url"],
                "usage_note": im.get("usage_note", "商品基準写真"),
            }
            for im in prod.get("images", [])
        ]

        if pkey == "calm7" and db_case:
            cf = db_case["confirmed_facts"]
            rd = db_case["raw_review_dossier"]
            ng = db_case["ng_boundaries"]
            entry = {
                "product_key": pkey,
                "case_id": "calm7",
                "short_label": sanitize_ui_text(prod["short_label"]),
                "display_name": sanitize_ui_text(prod["display_name"]),
                "category": sanitize_ui_text(prod["category"]),
                "before_after_eligible": False,
                "recommended_formats": ["T2", "T3", "T1", "T4-A"],
                "container_and_texture": cf["appearance_note"],
                "confirmed_facts_lines": [
                    f"正式商品名：{db_case['formal_name']}（ブランド：{db_case['brand']}／容量：{cf['capacity_display']} ※通常投稿では確認済みセール時を除き台詞・字幕・投稿文に具体的な金額「○円」は出さず、体験と公式販売実績で納得を作る）",
                    "公式実績：TikTok Shop公式KINUIストア販売数11.4万個超（レビュー2,800件 ★4.3 ※台本に入れる場合は数字を2枚連続で読み上げず、『公式11.4万個売れも納得』のように最大1ビート・1フレーズ以内に絞ること）",
                    "ボトル印字の主役成分：植物性PDRN・ナイアシンアミド・3種のCICA・パンテノール（パンフレット的な件数読み上げは避け、肌なじみや重ね塗り卒業の理由として使う）",
                    "容器・液の物理特徴：緑色の外箱＋すりガラス調マットスポイト瓶。半透明〜白濁のとろみ糸引き液なのに伸ばすとスッと肌になじみ、ほぼ無臭",
                ],
                "n1_pain_and_doubt": {
                    "sample_basis": rd["sample_basis"],
                    "prior_method_frustrations": rd["comparison_rivals"],
                    "biggest_pre_purchase_doubts": rd["biggest_pre_purchase_doubts"],
                    "honest_usage_conditions": [
                        "スポイトは少し吸いにくく、ドバっと欲張って出しすぎると最初はペタつく",
                        "夜2滴・朝1滴（または朝は薄く1滴）に調整すれば、メイク前にティッシュで押さえずにそのままベースメイクへ進める",
                    ],
                },
                "raw_voice_quotes": rd["raw_voice_excerpts"],
                "ng_rules": {
                    "banned_terms": ng["banned_terms"],
                    "caution_note": ng["caution_note"],
                    "ng_summary": sanitize_ui_text(prod["ng_summary"]),
                },
                "required_legal_note": "",
                "tts_pronunciations": {
                    **db_case.get("tts_pronunciations", {}),
                    "1滴": "いってき",
                    "無臭": "むしゅう",
                    "糸引いて": "いと、ひいて",
                    "糸引く": "いと、ひく",
                },
                "clip_rules": [
                    "自社撮影SDR 5本（04頬塗布・05頬タッチ・10ラベル正面・15糸引きドロップ・19朝のツヤ頬）を最優先で使用（背景の外箱に未確認「第1位」シールが映る13本は除外済み）",
                    "0.0秒ピーク先出し時は『15 糸引き超接写（zoom:1.35〜1.50、0.9〜1.2s）』→『05 表面サラサラ頬タッチ（1.0〜1.2s）』の2連打でギャップを見せ切ってから whip_flash で巻き戻し、中盤の再登場時は0秒と同じ秒区間を繰り返さず『開栓〜引き上げ→04 頬の白い筋から塗り広げなじみ連続実写』へ展開する",
                    "実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）：実写クリップに特徴的な手元・ネイル・肌質・照明がある場合、AI補完カットに別人の素爪や異なる肌質の手を長く映すのは厳禁。frame_sheet.py --extract-ref で抜いた実写手元フレームを @Image2 に固定してネイル・肌色・照明を一致させるか、手や爪を映さない『生活小物／鏡前の引きカット』等で 1カット・1.2〜1.5秒以内 に留めてすぐ実写へ戻すこと（AI補完カットの2ビート連続・2.0秒超え禁止）。",
                ],
                "drive_assets_summary": {
                    "folder_url": prod["folder_url"],
                    "primary_anchor_asset": prod["primary_anchor_asset"],
                    "color_note": prod["color_note"],
                    "image_count": prod["image_count"],
                    "first_party_video_count": prod["first_party_video_count"],
                    "total_usable_count": prod["total_usable_count"],
                    "images": images_list,
                    "clips": clips_list,
                    "reference_folder": find_ref_folder("カームセブン"),
                },
            }
        elif pkey == "senseware_whitemusk" and db_case:
            cf = db_case["confirmed_facts"]
            rd = db_case["raw_review_dossier"]
            ng = db_case["ng_boundaries"]
            entry = {
                "product_key": pkey,
                "case_id": "senseware_whitemusk",
                "short_label": sanitize_ui_text(prod["short_label"]),
                "display_name": sanitize_ui_text(prod["display_name"]),
                "category": sanitize_ui_text(prod["category"]),
                "before_after_eligible": False,
                "recommended_formats": ["T1", "T3", "T2", "T4-A"],
                "container_and_texture": cf["appearance_note"],
                "confirmed_facts_lines": [
                    f"正式商品名：{db_case['formal_name']}（ブランド：{db_case['brand']}／男性向け練り香水）",
                    "香りの仕様：本体＝ホワイトムスク、特典でつく香り＝ベルガモット",
                    "確認済み公式特典の正式表記（1文字も変えない／出稿前に有効性を依頼者確認・終了日は言わない）：「今期間限定で、1個の値段でベルガモットの香りもついてくる」",
                    "容器・中身の物理特徴：黒い平たい丸缶（ふた中央に金の王冠ロゴ）と黒い外箱。中身は指ですくって手首に塗る白い固形クリーム状バーム（スプレー噴射描写は厳禁）",
                    "香りの表現上限：案件規約により「近くにいるときだけふわっと」まで（異性に好かれる・モテ・フェロモン方向への言い換え禁止）",
                ],
                "n1_pain_and_doubt": {
                    "sample_basis": rd["sample_basis"],
                    "prior_method_frustrations": rd["comparison_rivals"],
                    "biggest_pre_purchase_doubts": rd["biggest_pre_purchase_doubts"],
                    "honest_usage_conditions": [
                        "正直、半日は持たず2時間くらいで香りは薄くなる",
                        "その代わり霧が飛び散らず無音なので、仕事終わりや外出前にポケットからサッと塗り直せる／2個あれば家用とカバン用に分けられる",
                    ],
                },
                "raw_voice_quotes": rd["raw_voice_excerpts"],
                "ng_rules": {
                    "banned_terms": ng["banned_terms"],
                    "caution_note": ng["caution_note"],
                    "ng_summary": sanitize_ui_text(prod["ng_summary"]),
                },
                "required_legal_note": "",
                "tts_pronunciations": {
                    **db_case.get("tts_pronunciations", {}),
                    "ホワイトムスク": "ホワイト ムスク",
                    "今期間限定": "いまきかんげんてい",
                    "1プッシュ": "ワンプッシュ",
                    "1個": "いっこ",
                    "2個": "にこ",
                    "2時間": "にじかん",
                    "2種類": "にしゅるい",
                },
                "clip_rules": [
                    "自社撮影13本はすべて HDR HLG のため SDR (bt709) へ色変換必須（ベルガモット単独缶08とRED転載フォルダは流用除外済み）",
                    "香り取り違え防止：09両手2缶は「左＝ホワイトムスク・右＝ベルガモット」で左右反転厳禁／12a2箱は「左手前ベルガモット・右手前ホワイトムスク」／14単缶は香り名発話行NG",
                    "禁止順：前半で『04（ふた）→06（すくう）→01または11（手首）』を単調な手順説明順に3連続で並べない",
                ],
                "drive_assets_summary": {
                    "folder_url": prod["folder_url"],
                    "primary_anchor_asset": prod["primary_anchor_asset"],
                    "color_note": prod["color_note"],
                    "image_count": prod["image_count"],
                    "first_party_video_count": prod["first_party_video_count"],
                    "total_usable_count": prod["total_usable_count"],
                    "images": images_list,
                    "clips": clips_list,
                    "reference_folder": find_ref_folder("センスウェア香水/"),
                },
            }
        elif pkey == "derma_u":
            dm = dermau_plan or {}
            legal_note = str(dm.get("legal_note") or DERMAU_DEFAULT_LEGAL_NOTE)
            tts_dict = dict(DERMAU_DEFAULT_TTS_PRONUNCIATIONS)
            if isinstance(dm.get("tts_pronunciations"), dict):
                for k, v in dm["tts_pronunciations"].items():
                    if k:
                        tts_dict[str(k)] = str(v)
            entry = {
                "product_key": pkey,
                "case_id": "derma_u",
                "short_label": sanitize_ui_text(prod["short_label"]),
                "display_name": sanitize_ui_text(prod["display_name"]),
                "category": sanitize_ui_text(prod["category"]),
                "before_after_eligible": True,
                "recommended_formats": ["T4-B", "T2", "T3"],
                "container_and_texture": "基準写真 IMG_8009.jpg のボトル2本セット（シャンプー＆トリートメント）。正面に『肌管理発想』『美容液成分95%以上』『PDRN3種』『ケラチン・ビオチン』印字。",
                "confirmed_facts_lines": [
                    "正式商品名：Derma:U（ダーマユー）美容液シャンプー＆トリートメント",
                    "ボトル印字の確定事実：『肌管理発想』『美容液成分95%以上（基材を除く、水を含む）』『PDRN3種』『ケラチン・ビオチン：毛髪補修』",
                    "成分訴求の切り口：トリートメントだけでなく洗う方のシャンプーにもPDRN3種・ケラチン・ビオチンが配合されている点",
                    "表現方針：未確認の価格・割引率・ランキングは創作せず、ブロー・ブラッシング併用時の指通り・まとまり・朝の扱いやすさで見せる",
                ],
                "n1_pain_and_doubt": {
                    "sample_basis": "リポジトリ検証済みボトル印字・制作ドシエ（dermau_v16_center_spoken_t2_plan.json）",
                    "prior_method_frustrations": [
                        "顔の肌管理には課金するのに、髪はパサつく毛先をオイルでごまかしながらシャンプーは香りだけで選んでいた",
                        "朝のブラッシングでクシが引っかかり、毛先が広がってセットに時間がかかる",
                    ],
                    "biggest_pre_purchase_doubts": [
                        "『美容液成分95%以上』って結局ほぼ水じゃないの？（※基材を除く・水を含む注記を正直に添え、その上のPDRN3種×ケラチン×ビオチンが洗う方にも入っている点で納得を作る）",
                        "洗っただけで本当にツヤ髪になるの？（※『正直洗っただけでこうはならない。ちゃんと乾かしてとかしたら毛先までこのまとまり』とブロー併用を正直に開示）",
                    ],
                    "honest_usage_conditions": [
                        "洗っただけで自然乾燥のまま真っ直ぐにはならない。きちんとドライヤーで乾かしてブラッシングすることで毛先のまとまりとツヤが出る",
                    ],
                },
                "raw_voice_quotes": [],
                "ng_rules": {
                    "banned_terms": [
                        "髪質改善",
                        "うねりが治る",
                        "くせ毛が治る",
                        "縮毛矯正いらず",
                        "ダメージが完全に修復",
                        "ランキング1位",
                    ],
                    "caution_note": "薬機法効能断定（髪質改善・うねりが治る等）および未確認セール煽りは禁止。必ず3行の常時注記（美容液成分95%以上の注記・ブロー併用イメージ・個人の感想）を画面左上安全圏へ常時表示すること。",
                    "ng_summary": sanitize_ui_text(prod["ng_summary"]),
                },
                "required_legal_note": legal_note,
                "tts_pronunciations": tts_dict,
                "clip_rules": [
                    "IMG_8009.jpg を @Image1 基準写真に直結利用可。実写動画クリップ（特に v18.mp4：同一人物・同一室内のブラッシング＆ツヤ髪）を優先活用",
                    "T4-B（使用前後比較）を使う場合は、同一人物・同一室内照明で 0〜2.1s超接写Before＋2.1〜4.2s全体Before＋😢 → 4.2s rgb_flash曲ドロップAfter＋😎 → ラスト2秒ボトル正面＋左上3行legal_note常時表示を厳守",
                    "ダーマユー/参考動画 サブフォルダ内の第三者映像は流用厳禁",
                ],
                "drive_assets_summary": {
                    "folder_url": prod["folder_url"],
                    "primary_anchor_asset": prod["primary_anchor_asset"],
                    "color_note": prod["color_note"],
                    "image_count": prod["image_count"],
                    "first_party_video_count": prod["first_party_video_count"],
                    "total_usable_count": prod["total_usable_count"],
                    "images": images_list,
                    "clips": clips_list,
                    "reference_folder": find_ref_folder("ダーマユー/"),
                },
            }
        else:
            # tymo_curl (and any future Drive product) — strictly verified metadata only
            entry = {
                "product_key": pkey,
                "case_id": cid,
                "short_label": sanitize_ui_text(prod["short_label"]),
                "display_name": sanitize_ui_text(prod["display_name"]),
                "category": sanitize_ui_text(prod["category"]),
                "before_after_eligible": bool(prod.get("before_after_eligible", False)),
                "recommended_formats": ["T4-B", "T1", "T2"] if pkey == "tymo_curl" else ["T2", "T1", "T3", "T4-A"],
                "container_and_texture": (
                    "基準写真 IMG_8010.jpg の自動巻きカールアイロン本体（ラベル・形状・カラーは必ず @Image1 に完全固定）。"
                    if pkey == "tymo_curl"
                    else "共有ドライブ基準素材（@Image1）の形状・ラベルに完全固定。"
                ),
                "confirmed_facts_lines": (
                    [
                        "正式商品名：TYMO 自動巻きカールアイロン",
                        "確認済み素材：商品基準写真 IMG_8010.jpg（1枚・実写動画0本のため写真起点フルMuse 2生成）",
                        "確認済み訴求軸：不器用でも片手で巻ける構造・朝のセット時短の手元実演（※未確認の温度数値・割引率・販売本数・ランキングは一切創作禁止）",
                    ]
                    if pkey == "tymo_curl"
                    else [f"対象商品：{prod['display_name']}（共有素材ドライブ登録済み）"]
                ),
                "n1_pain_and_doubt": {
                    "sample_basis": "sync_drive_assets.py 確定メタデータ（新規に数字を創作せず、必要時は公開生口コミを調査して事実のみ採用）",
                    "prior_method_frustrations": (
                        [
                            "従来のコテは手首の返し方が難しく、左右のカールがバラバラになったり後ろ髪がうまく巻けなかった",
                            "忙しい朝にコテ巻きへ時間をかけられず、結局いつも一つ結びで妥協していた",
                        ]
                        if pkey == "tymo_curl"
                        else []
                    ),
                    "biggest_pre_purchase_doubts": (
                        [
                            "自動巻きって髪が絡まったり不器用だと扱いづらくない？",
                            "自然な巻き上がりになるのか、本当に片手でラクなのか？",
                        ]
                        if pkey == "tymo_curl"
                        else []
                    ),
                    "honest_usage_conditions": (
                        [
                            "一度に太すぎる毛束を入れず適量ずつ挟むと絡まりにくく均一に巻きやすい",
                        ]
                        if pkey == "tymo_curl"
                        else []
                    ),
                },
                "raw_voice_quotes": [],
                "ng_rules": {
                    "banned_terms": (
                        [
                            "絶対に火傷しない",
                            "絶対に傷まない",
                            "ランキング1位",
                            "最安値",
                        ]
                        if pkey == "tymo_curl"
                        else list(
                            dict.fromkeys(
                                ["ランキング1位", "最安値", "絶対に治る"]
                                + [str(w).strip() for w in (prod.get("ng_words") or []) if str(w).strip()]
                            )
                        )
                    ),
                    "caution_note": prod["ng_summary"],
                    "ng_summary": sanitize_ui_text(prod["ng_summary"]),
                },
                "required_legal_note": (
                    "※スタイリング効果は個人の髪質・使用環境により異なります。\n※仕上がりには個人差があります。"
                    if pkey == "tymo_curl"
                    else ""
                ),
                "tts_pronunciations": {"TYMO": "タイモ"} if pkey == "tymo_curl" else {},
                "clip_rules": (
                    [
                        "Drive内に自社実写動画が0本のため、IMG_8010.jpg を @Image1 基準写真に固定して全カットを Muse Image 2 + Muse Video 2 で直接生成",
                        "TYMO/参考動画 サブフォルダおよび第三者YouTube動画は映像流用厳禁（構成参考のみ）",
                    ]
                    if pkey == "tymo_curl"
                    else []
                ),
                "drive_assets_summary": {
                    "folder_url": prod["folder_url"],
                    "primary_anchor_asset": prod["primary_anchor_asset"],
                    "color_note": prod["color_note"],
                    "image_count": prod["image_count"],
                    "first_party_video_count": prod["first_party_video_count"],
                    "total_usable_count": prod["total_usable_count"],
                    "images": images_list,
                    "clips": clips_list,
                    "reference_folder": find_ref_folder("TYMO/") if pkey == "tymo_curl" else None,
                },
            }
        out.append(entry)
    return out


def build_formats() -> list[dict[str, Any]]:
    # Note: Every `ui_*` field MUST be 100% free of BEGINNER_JARGON_TOKENS and `\bBA\b`!
    return [
        {
            "code": "AUTO",
            "ui_code": "おまかせ3案",
            "ui_short_desc": "商品の特徴に合わせて、違う切り口の3パターンを並べて提案します。",
            "ui_fit_note": "まず方向性を比べたい時におすすめ",
            "ui_duration_badge": "15〜22秒・3案比較",
            "legacy_style": "auto_mix",
            "default_climax_first": True,
            "requires_before_after_eligible": False,
            "target_duration_sec": "15〜22秒（型に応じて最適化）",
            "target_cuts": "10〜15カット（T4-Bは5〜6カット）",
            "audio_mode": "商品適性に応じて話し言葉型（T1〜T3）と声なし型（T4-AまたはT4-B）を独立変数で組み分け",
            "v17_prompt_rules": [
                "独立変数が異なる3つの型で台本3案を比較提示し、そのうち最強の推奨1案についてMuse 2生成と仕上げJSON（layout_version: 17）まで完遂せよ。",
                "前後比較が使える商品（髪・美容家電・メイク発色・掃除・収納等）は3案の中に話し言葉レビュー型（T1〜T3）2案＋声なし曲切り替え前後比較型（T4-B）1案を含めること。",
                "前後比較が不適・規約対象外の商品（スキンケア肌変化・香水等）はT4-Bを使わず、話し言葉型（T1〜T3）と声なし手元実演型（T4-A）で3案を組むこと。",
            ],
        },
        {
            "code": "T1",
            "ui_code": "T1 結論・変化先出し",
            "ui_short_desc": "0秒目から『できるようになった変化』や特典の結論を出して、実演で裏付けます。",
            "ui_fit_note": "特典あり・時短・わかりやすい変化向け",
            "ui_duration_badge": "15〜20秒・11〜13カット",
            "legacy_style": "spoken_ugc",
            "default_climax_first": True,
            "requires_before_after_eligible": False,
            "target_duration_sec": "15〜20秒",
            "target_cuts": "11〜13発話ビート（総発話140〜160モーラ目安で息継ぎを残し、ラスト約0.9秒は無言で商品正面＋赤下矢印を余韻ホールド）",
            "audio_mode": "1人称の話し言葉ナレーション＋控えめBGM＋節目SE（効果音ラボ）",
            "v17_prompt_rules": [
                "単一型ロック（T1 結論・変化先出し型）：別案へ分散せずT1の1本に全火力を集中する。",
                "0.0秒から完了後の行動変化・使用瞬間・確認済み特典（ある場合のみ）を1文目で言い切り、開始3.5秒以内に実演カットへ突入する。",
                "中盤で『前のやり方で奪われていた手間』と『★1〜2の正直な弱点・使いこなし条件』を1拍入れて信頼をロックし、終盤は悩み1息呼び戻し→左下公式リンクからカート追加で締める。",
                "11〜13発話ビート（総発話140〜160モーラ目安で息継ぎを残し、ラスト約0.9秒は無言で商品正面＋赤下矢印を余韻ホールド）を厳守し、14〜15ビートの詰め込み早口を避ける。",
            ],
        },
        {
            "code": "T2",
            "ui_code": "T2 本音・乗り換え物語",
            "ui_short_desc": "前のやり方の小さな損から入り、乗り換えた理由と正直な弱点まで本音で語ります。",
            "ui_fit_note": "スキンケア・日用品・買い替え商品に王道",
            "ui_duration_badge": "18〜21.5秒・11〜13カット",
            "legacy_style": "spoken_ugc",
            "default_climax_first": True,
            "requires_before_after_eligible": False,
            "target_duration_sec": "18〜21.5秒",
            "target_cuts": "11〜13発話ビート（総発話140〜160モーラ目安で息継ぎを残し、ラスト約0.9秒は無言で商品正面＋赤下矢印を余韻ホールド）",
            "audio_mode": "1人称の本音独り言ナレーション＋控えめBGM＋節目SE",
            "v17_prompt_rules": [
                "単一型ロック（T2 本音・乗り換え物語型）：別案へ分散せずT2の1本に全火力を集中する。",
                "0秒ピーク先出しON時は『ピーク映像先出し→どういうこと！？驚き→whip_flash巻き戻し』から入り、前の習慣の無自覚な損（例：ティッシュで押さえてた／オイルでごまかしてた）を突く。",
                "新認知の種明かし→★1〜2に基づく正直な弱点と現実的な使いこなし（夜2滴・朝1滴等）→公式実績または納得感→左下公式リンクからカート追加の会話順で組む。",
                "11〜13発話ビート（総発話140〜160モーラ目安で息継ぎを残し、ラスト約0.9秒は無言で商品正面＋赤下矢印を余韻ホールド）を厳守し、14〜15ビートの詰め込み早口を避ける。",
            ],
        },
        {
            "code": "T3",
            "ui_code": "T3 疑問検証・2人掛け合い",
            "ui_short_desc": "『本当に大丈夫？』という本音の警戒や、2人のリアルな掛け合いで疑いをひっくり返します。",
            "ui_fit_note": "広告っぽさを消したい・疑問が多い商品向け",
            "ui_duration_badge": "18〜22秒・11〜13カット",
            "legacy_style": "spoken_ugc",
            "default_climax_first": True,
            "requires_before_after_eligible": False,
            "target_duration_sec": "18〜22秒",
            "target_cuts": "11〜13発話ビート（総発話140〜160モーラ目安で息継ぎを残し、ラスト約0.9秒は無言で商品正面＋赤下矢印を余韻ホールド）",
            "audio_mode": "2人掛け合い（撮影側 camera＝アイスシアン文字／本人 subject＝純白文字・全ビート accent:\"\"）または本音警戒ソロ検証",
            "v17_prompt_rules": [
                "単一型ロック（T3 疑問検証・2人掛け合い型）：別案へ分散せずT3の1本に全火力を集中する。",
                "2人掛け合い時は話者色分け（camera＝アイスシアン #B8F2FF、subject＝純白 #FFFFFF）を使い、装飾過多を防ぐため全ビート accent:\"\" を厳守する。",
                "0〜2.5秒で買い手最大の疑念または身内のツッコミ被せから入り、開始3.5秒以内に同条件の実演検証へ直結。弱点も隠さず開示した上で納得と左下カート案内へ繋ぐ。",
                "11〜13発話ビート（総発話140〜160モーラ目安で息継ぎを残し、ラスト約0.9秒は無言で商品正面＋赤下矢印を余韻ホールド）を厳守し、14〜15ビートの詰め込み早口を避ける。",
            ],
        },
        {
            "code": "T4-A",
            "ui_code": "T4-A 声なし・手元の実演",
            "ui_short_desc": "ナレーションの声は入れず、音楽・効果音・短い中央テロップと手元の動きだけで見せ切ります。",
            "ui_fit_note": "とろみ・質感・開封・動きが気持ちいい商品向け",
            "ui_duration_badge": "15〜18秒・10〜12カット",
            "legacy_style": "silent_macro",
            "default_climax_first": True,
            "requires_before_after_eligible": False,
            "target_duration_sec": "15〜18秒",
            "target_cuts": "10〜12カット（1カット1.1〜1.6秒）",
            "audio_mode": "ナレーション声ゼロ（mute_clip_audio/無発話）・BGM＋効果音ラボSE＋中央短文テロップ約8枚",
            "v17_prompt_rules": [
                "単一型ロック（T4-A 声なし・手元物理実演型）：ナレーション音声ゼロ。BGMと効果音ラボSE、8枚前後の短い中央カードだけで最後まで見せ切る。",
                "0秒ピーク先出しON時は最も気持ちいい物理現象を0.0秒に先出し→whip_flash巻き戻し→手順・質感の連続マクロ→後半でピーク現象を着地まで保護（protected_source）して回収する。",
                "ラスト2.0〜2.5秒は商品実物正面（ロゴがy<1420に収まる上寄り配置）＋左下赤下矢印の無言ホールドで切る。",
            ],
        },
        {
            "code": "T4-B",
            "ui_code": "T4-B 声なし・使用前後の比較",
            "ui_short_desc": "声なしで使用前の2カットと😢から、曲の切り替えで使用後と😎へ一気に反転させます。",
            "ui_fit_note": "髪・美容家電・メイク・掃除など見た目が大きく変わる商品専用",
            "ui_duration_badge": "11〜14秒・5〜6カット",
            "ui_badge": "髪・家電・メイク向け",
            "legacy_style": "before_after_drop",
            "default_climax_first": False,
            "requires_before_after_eligible": True,
            "target_duration_sec": "11〜14秒",
            "target_cuts": "5〜6カット（2.0〜2.5秒刻み）",
            "audio_mode": "ナレーション声ゼロ・4.2秒曲ドロップ同期（rgb_flash）＋😢/😎の1絵文字のみ",
            "v17_prompt_rules": [
                "単一型ロック（T4-B 声なし・使用前後比較 曲ドロップ型）：ナレーション声ゼロ。",
                "0.0〜2.1s：対象部位を画面65%以上に寄せた超接写Before＋中央😢 ／ 2.1〜4.2s：全体・動作のBefore2カット目＋中央😢継続。",
                "4.2〜9.4s：曲ドロップに同期した transition:\"rgb_flash\" で同一空間・同一照明のAfter2カット＋中央😎へ反転。",
                "9.4〜11.4s（ラスト2秒）：商品ボトル/本体正面＋上部白1行文字＋真っ直ぐ赤下矢印2秒無言ホールド。条件注記（legal_note 3行）は画面左上安全圏へ常時表示。",
                "※万一、対象商品が薬機法・案件規約上『使用前後の比較』不可（スキンケア肌変化・香水等）の場合は、T4-Bを使わず安全なT4-A（声なし手元実演）またはT2/T3へ自動フォールバックすること。",
            ],
        },
    ]


def build_reference_videos(
    benchmarks: dict[str, Any],
    winning_hooks: dict[str, Any],
    watched_idx: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    # Helper to enrich from AI詳細確認済.jsonl if present locally
    def watched_extra(video_id: str) -> dict[str, Any]:
        rec = watched_idx.get(str(video_id), {})
        if not rec:
            return {}
        cuts = parse_cut_times(rec.get("カット候補秒"))
        return {
            "watched_observation": str(rec.get("観察") or "").strip(),
            "watched_transfer_hypothesis": str(rec.get("転用仮説") or "").strip(),
            "watched_median_shot_sec": rec.get("ショット中央値秒"),
            "watched_cut_count": len(cuts) + 1 if cuts else None,
        }

    # 18 canonical anatomized mother blueprints (verified from win_loss_benchmarks + AI詳細確認済.jsonl + winning_hooks_live)
    canonical_specs: list[dict[str, Any]] = [
        {
            "id": "urayari492",
            "video_id": "7697468444173733141",
            "handle": "urayari492",
            "url": "https://www.tiktok.com/@urayari492/video/7697468444173733141",
            "views": 8523000,
            "duration_sec": 26,
            "target_duration_sec": 20,
            "target_cuts": 14,
            "median_shot_sec": 1.4,
            "format_code": "T2",
            "recommended_case_keys": ["calm7", "senseware_whitemusk", "derma_u", "tymo_curl"],
            "category_tags": ["全ジャンル万能", "日用品・美容", "乗り換え王道"],
            "ui_hook_headline": "「もっと早く買っとけばよかった」従来の不便→大正解→実演→洗面台",
            "ui_flow_summary": "後悔の一言で止め、前の道具の不便→商品寄りで『大正解』→実演→片付け→左下案内まで王道順で運ぶ852万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_02_SWITCH_REGRET_20S",
                "target_duration_sec": 20.0,
                "target_cuts": 14,
                "median_shot_sec": 1.4,
                "opening_0_to_2s_anatomy": "0.0〜1.6sで『もっと早く買っておけばよかった』と本音の後悔を出し、1.6sで前の手段（ハサミ等）の具体的な不便映像へ即切替する。",
                "second_by_second_phases": [
                    "0.0〜1.6s (Cut 1): 結論の後悔フック『もっと早く買っとけばよかった』＋象徴カット",
                    "1.6〜5.4s (Cuts 2〜4): 前の手段（従来品・習慣）の具体的な不便と顔をしかめるリアル場面",
                    "5.4〜9.0s (Cuts 5〜7): 乗り換えた本商品へ寄りながら『これに変えて大正解』で新認知提示",
                    "9.0〜15.0s (Cuts 8〜11): 仕組みの可視化→実際の手元実演→生活空間（洗面台等）での使いやすさ・正直な注意点",
                    "15.0〜20.0s (Cuts 12〜14): 納得理由の締め→箱/本体正面＋左下公式リンクからカート追加＆真っ直ぐ赤下矢印",
                ],
                "why_it_converts": "商品の説明から入らず『今やっている前の習慣の損』を1.6秒目で映像化するため、自分事化が最速で完了し完視聴と購入が両立する。",
                "strict_transfer_boundary": "1:1で真似るのは『後悔→前の不便→大正解の寄り→実演→生活空間→左下案内』の秒数リズムと感情順だけ。ハサミ等の元ネタや固有セリフは一切写さず、対象案件の確定事実と生口コミへ完全置換する。",
            },
        },
        {
            "id": "sana_bihada",
            "video_id": "7717223270948277511",
            "handle": "sana_bihada",
            "url": "https://www.tiktok.com/@sana_bihada/video/7717223270948277511",
            "views": 166000,
            "duration_sec": 20,
            "target_duration_sec": 20,
            "target_cuts": 18,
            "median_shot_sec": 0.93,
            "format_code": "T2",
            "recommended_case_keys": ["calm7"],
            "category_tags": ["スキンケア・美容液", "美容液実測勝者", "顔出しなし手元"],
            "ui_hook_headline": "0秒瓶傾け→箱瓶→スポイト→滴下→塗り広げ（美容液実測勝ち動画）",
            "ui_flow_summary": "顔出しなし・0.93秒刻みの手元連続カットで、スポイトから滴下・塗り広げの質感を高速で見せ切る美容液実測勝者。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_02_SWITCH_REGRET_20S",
                "target_duration_sec": 20.0,
                "target_cuts": 16,
                "median_shot_sec": 0.93,
                "opening_0_to_2s_anatomy": "0.0〜0.9sで瓶を傾ける手元初動→0.9〜1.6sで箱と瓶を揃え、1.6〜3.6sでキャップを回してスポイトを引き上げるまで止めずに見せる。",
                "second_by_second_phases": [
                    "0.0〜1.6s (Cuts 1〜2): 0〜0.9s 瓶傾け手元 → 0.9〜1.6s 制止・本音フックに合わせて箱と瓶を提示",
                    "1.6〜4.5s (Cuts 3〜4): 1.6〜3.6s スポイト抜き（連続で見せてとろみ期待を作る） → 3.6〜4.5s 濃厚1滴の滴下接写",
                    "4.5〜9.9s (Cuts 5〜10): 4.5〜5.8s 塗り広げなじみ実演 → 0.9〜1.0s刻みでテクスチャ反転と主役成分の納得をテンポ良く連打",
                    "9.9〜17.2s (Cuts 11〜14): 滴下と塗布を再掲しながら正直な使用量条件（夜2滴・朝1滴）と翌朝の体感メリットを畳みかける",
                    "17.2〜20.0s (Cuts 15〜16): 18.2sからボトル正面＋左下公式リンクからカート追加＆真っ直ぐ赤下矢印",
                ],
                "why_it_converts": "顔出しなしでも中央値0.93秒の高速手元カットと『スポイト抜き→滴下→伸び』の物理シズル連続で、2秒離脱を防ぎながら質感不安を潰している。",
                "strict_transfer_boundary": "1:1で真似るのは『0〜0.9s瓶→0.9〜1.6s箱瓶→1.6〜3.6sスポイト→3.6〜4.5s滴下→4.5〜5.8s塗り広げ』の0.93s刻み手元リズムだけ。薬機NGの毛穴・肌荒れ改善断定や未確認セール煽りは絶対に入れず、対象案件の確定事実のみに置換する。",
            },
        },
        {
            "id": "hapiko_beauty",
            "video_id": "7717262861323570433",
            "handle": "hapiko_beauty",
            "url": "https://www.tiktok.com/@hapiko_beauty/video/7717262861323570433",
            "views": 3638000,
            "duration_sec": 24,
            "target_duration_sec": 20,
            "target_cuts": 16,
            "median_shot_sec": 1.0,
            "format_code": "T2",
            "recommended_case_keys": ["calm7", "derma_u"],
            "category_tags": ["スキンケア・美容液", "メイク・コスメ", "冒頭5秒6カット"],
            "ui_hook_headline": "0.0秒塗布初動→0.6秒容器→1.6秒実演（冒頭5秒6カット×1.0秒刻み）",
            "ui_flow_summary": "0.0秒からいきなり塗布動作で始まり、冒頭5秒間に6カットを切り替えてバズ警戒層を一気に引き込む363万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_02_SWITCH_REGRET_20S",
                "target_duration_sec": 20.0,
                "target_cuts": 16,
                "median_shot_sec": 1.0,
                "opening_0_to_2s_anatomy": "0.0〜0.6sで肌・唇への塗布光沢アップから即スタート→0.6〜1.6sで強い第一声とともに容器を提示→1.6〜2.5sで再び実演へ戻す超高速3連打。",
                "second_by_second_phases": [
                    "0.0〜2.5s (Cuts 1〜3): 0〜0.6s 塗布シズル超接写 → 0.6〜1.6s 容器提示＋バズ警戒突破フック → 1.6〜2.5s 使用実演",
                    "2.5〜5.3s (Cuts 4〜7): 容器アップ→箱→手元試し→全体持ちと冒頭5秒で計6カットを切る",
                    "5.3〜12.2s (Cuts 8〜11): 塗布直後→なじんだ後／拭いた後の同距離ギャップ比較で『見た目の予想を裏切る仕上がり』を実証",
                    "12.2〜17.9s (Cuts 12〜14): 仕上がりを見ながら容器を傾け、正直な使用コツと手放せない理由を早口テンポで語る",
                    "17.9〜20.0s (Cuts 15〜16): 商品正面＋左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "冒頭5秒6カット・中央値1.0秒の密度で視覚の飽きをゼロにし、中盤に『塗った直後 vs なじんだ後』の同距離証拠を置くことでバズ商品への懐疑を突破している。",
                "strict_transfer_boundary": "1:1で真似るのは0.0秒塗布初動と冒頭5秒6カットのリズム・同距離ギャップ実証の配置だけ。元動画のティント表現や未確認クーポン文言は持ち込まない。",
            },
        },
        {
            "id": "asu_kurashi",
            "video_id": "7713135509593148690",
            "handle": "asu_kurashi",
            "url": "https://www.tiktok.com/@asu_kurashi/video/7713135509593148690",
            "views": 5138000,
            "duration_sec": 16,
            "target_duration_sec": 16,
            "target_cuts": 14,
            "median_shot_sec": 1.13,
            "format_code": "T1",
            "recommended_case_keys": ["senseware_whitemusk", "calm7", "tymo_curl"],
            "category_tags": ["特典・結論高速", "全ジャンル万能", "16秒14カット"],
            "ui_hook_headline": "16秒・14カット高速結論直撃＋6秒目で買い手の心配を先回り回収",
            "ui_flow_summary": "0〜2秒で結論や特典の衝撃を直撃し、6秒目で『本当なの？大丈夫？』の疑念を先回り解消して16秒で一気に切る513万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_01_FAST_OFFER_15S",
                "target_duration_sec": 16.0,
                "target_cuts": 14,
                "median_shot_sec": 1.13,
                "opening_0_to_2s_anatomy": "0.0〜2.0sで軽い伴奏＋高いSEとともに結論・特典の衝撃1フレーズを言い切り、2.1sからすぐ実物の動作（取り出し・開封）へ入る。",
                "second_by_second_phases": [
                    "0.0〜2.1s (Cuts 1〜2): 結論・確認済み特典の衝撃1フレーズ＋実物初動",
                    "2.1〜6.4s (Cuts 3〜5): 動作実演しながら確認済み条件・価値の理由をテンポ良く提示",
                    "6.4〜10.9s (Cuts 6〜9): 6.4sで箱と本体を並べ『本当に大丈夫？と心配になるけど〜』と買い手の最大の疑念を先回り代弁して根拠提示",
                    "10.9〜14.5s (Cuts 10〜12): 使用部位・実演アップで体感メリットを1点に絞って証明",
                    "14.5〜16.0s (Cuts 13〜14): 商品正面へ戻し左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "強い結論を出した直後の6秒目に視聴者が頭の中で浮かべる警戒心（『安すぎ/怪しくない？』）を先回りして言語化・解消するため、16秒で完視聴と購入が同時に跳ねる。",
                "strict_transfer_boundary": "1:1で真似るのは16秒14カットの速度と『結論先出し→6秒目の疑問先回り回収→実演→正面締め』の骨子だけ。未確認の定価・割引額・ブラックフライデー等のセール語は絶対に捏造しない。",
            },
        },
        {
            "id": "kai_mensbeauty",
            "video_id": "7706070910213623046",
            "handle": "kai_mensbeauty",
            "url": "https://www.tiktok.com/@kai_mensbeauty/video/7706070910213623046",
            "views": 212139,
            "duration_sec": 13,
            "target_duration_sec": 14,
            "target_cuts": 12,
            "median_shot_sec": 1.1,
            "format_code": "T1",
            "recommended_case_keys": ["senseware_whitemusk"],
            "category_tags": ["ボディ・香り・オーラル", "香り・ボディ実測勝者", "13秒高速"],
            "ui_hook_headline": "13秒超高速で『1個買うともう1個』特典の衝撃を0秒直撃（実測勝者）",
            "ui_flow_summary": "同じ特典でも25秒に伸ばすと失速するところを、13秒に凝縮して実物2個提示→手首塗布→左下案内まで一気に駆け抜けた実測勝者。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_01_FAST_OFFER_15S",
                "target_duration_sec": 14.0,
                "target_cuts": 12,
                "median_shot_sec": 1.1,
                "opening_0_to_2s_anatomy": "0.0秒から両手で実物2個を見せ、余計な前置きゼロで『1個の値段でもう1個ついてくる』特典衝撃を即提示する。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜2): 0.0秒両手2個提示＋強い口語フック（単品で買うのちょっと待って等）",
                    "2.4〜5.2s (Cuts 3〜5): 確認済み公式特典の正式表記を実物2缶・2箱・開封の連打で見せる",
                    "5.2〜9.6s (Cuts 6〜9): 手首塗布1動作実演＋近くにいるときだけふわっと香る体感＋2時間前後で薄くなる正直弱点と無音塗り直し",
                    "9.6〜12.2s (Cuts 10〜11): 家用とカバン用で2個分けられる生活情景",
                    "12.2〜14.0s (Cut 12): 2種セット正面＋左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "手元主体の素材でも13〜15秒に凝縮して2個提示の視覚衝撃を0秒に置くことで、業者カタログ離脱（16.5秒超の単調接写即死）を完全に回避している。",
                "strict_transfer_boundary": "1:1で真似るのは13〜15秒の超高速圧縮リズムと0秒2個提示。未確認の金額・半額・お得・無料単独・終了日や効能誇張を厳禁とし、確認済み公式特典表記を一字一句守る。",
            },
        },
        {
            "id": "gadget_king01",
            "video_id": "7717288391649332488",
            "handle": "gadget_king01",
            "url": "https://www.tiktok.com/@gadget_king01/video/7717288391649332488",
            "views": 6311,
            "duration_sec": 26,
            "target_duration_sec": 16,
            "target_cuts": 14,
            "median_shot_sec": 0.77,
            "format_code": "T1",
            "recommended_case_keys": ["senseware_whitemusk"],
            "category_tags": ["ボディ・香り・オーラル", "練り香水超高速カット", "冒頭5秒6カット"],
            "ui_hook_headline": "0秒ふた正面→1s塗布→1.6sつまみ→2.3s箱→3s取出→3.8s開封（0.77秒刻み）",
            "ui_flow_summary": "冒頭5秒間に6カットを叩き込む練り香水系の超高速手元カット母型。携帯性は胸ポケットへ入れる1カットで証明。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_01_FAST_OFFER_15S",
                "target_duration_sec": 16.0,
                "target_cuts": 14,
                "median_shot_sec": 0.77,
                "opening_0_to_2s_anatomy": "0.0〜1.0s ふた正面 → 1.0〜1.6s 手首塗布 → 1.6〜2.3s 指幅比較つまみ、と最初の2.3秒で3カットを切り替える超高速手元展開。",
                "second_by_second_phases": [
                    "0.0〜2.3s (Cuts 1〜3): 0s ふた正面 → 1.0s 手首塗布 → 1.6s 指でつまんでサイズ感提示",
                    "2.3〜4.8s (Cuts 4〜6): 2.3s 黒い箱スライド → 3.0s 箱から取出し → 3.8s ふた開封（※自社素材の04→06→01単調3連は回避）",
                    "4.8〜9.6s (Cuts 7〜10): 確認済み公式特典を効果音で区切って提示→指ですくい手首へなじませる接写",
                    "9.6〜13.5s (Cuts 11〜12): スプレーと違う無音調整＋胸ポケット／カバン収納で携帯性を1カット実証",
                    "13.5〜16.0s (Cuts 13〜14): 2缶・2箱正面＋左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "0.77秒中央値の視覚切替により、手元カット中心でも飽きる隙を一切作らず、サイズ感と携帯性を言葉ではなく指幅・ポケット収納の画で即納得させている。",
                "strict_transfer_boundary": "1:1で真似るのは冒頭5秒6カットの高速手元リズムとポケット収納による携帯性実証だけ。元動画の『女子ウケ/モテ/バグセール』系表現は案件NG語のため完全禁止とし、公式規約表現のみへ置換する。",
            },
        },
        {
            "id": "aisa_1029",
            "video_id": "7715387462675139846",
            "handle": "aisa.1029",
            "url": "https://www.tiktok.com/@aisa.1029/video/7715387462675139846",
            "views": 5533770,
            "duration_sec": 51,
            "target_duration_sec": 18,
            "target_cuts": 13,
            "median_shot_sec": 1.3,
            "format_code": "T1",
            "recommended_case_keys": ["calm7", "tymo_curl", "derma_u"],
            "category_tags": ["スキンケア・美容液", "朝の時短・行動変化", "553万再生"],
            "ui_hook_headline": "「寝坊した日もこれ塗るだけで終わるの助かりすぎる」朝の時短行動変化先出し",
            "ui_flow_summary": "『時短・便利』の抽象語を捨て、『寝坊した朝』という具体的な1場面と行動変化を0秒で言い切る553万再生の結論先出し母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_01_FAST_OFFER_15S",
                "target_duration_sec": 18.0,
                "target_cuts": 13,
                "median_shot_sec": 1.3,
                "opening_0_to_2s_anatomy": "0.0〜2.0sで『寝坊した日もこれだけで終わるの助かりすぎる』と具体的な朝の切羽詰まった場面×完了行動を1文目で言い切る。",
                "second_by_second_phases": [
                    "0.0〜2.5s (Cuts 1〜2): 具体的な切羽詰まった朝場面（寝坊した日等）＋これ1つで終わる行動変化を先出し",
                    "2.5〜7.0s (Cuts 3〜6): 開始3.5秒以内の即使用実演（塗布・セット動作）で待ち時間ゼロの証拠を見せる",
                    "7.0〜12.5s (Cuts 7〜10): なぜこれ1つで済むのかの構造・成分の種明かし＋正直な1点の使いこなし条件",
                    "12.5〜16.0s (Cuts 11〜12): 気づいたらリピ用まで欲しくなる日常のラクさを自然な生活画で回収",
                    "16.0〜18.0s (Cut 13): 商品正面＋朝のバタバタ呼び戻し→左下公式リンクからカート追加",
                ],
                "why_it_converts": "『時短できます』という売り手語ではなく『寝坊した日』という誰もが経験するピンチに結びつけるため、0秒で感情移入と価値理解が同時に起きる。",
                "strict_transfer_boundary": "1:1で真似るのは『具体ピンチ場面×行動変化の0秒言い切り→即実演→理由→リピート納得』の展開順。他商品のファンデ文脈は持ち込まず対象案件の生活場面へ置換する。",
            },
        },
        {
            "id": "miyabichan27",
            "video_id": "7720937023128800519",
            "handle": "miyabichan27",
            "url": "https://www.tiktok.com/@miyabichan27/video/7720937023128800519",
            "views": 951147,
            "duration_sec": 58,
            "target_duration_sec": 17,
            "target_cuts": 12,
            "median_shot_sec": 1.3,
            "format_code": "T1",
            "recommended_case_keys": ["calm7", "tymo_curl"],
            "category_tags": ["メイク・コスメ", "極限シーン実証", "95万再生"],
            "ui_hook_headline": "「麻辣湯たべても色残ってるのすごくない？」過酷な日常1場面で結果先出し",
            "ui_flow_summary": "『落ちにくい・崩れにくい』のスペック語を捨て、過酷な日常シーン直後の結果1発で証明する95万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_01_FAST_OFFER_15S",
                "target_duration_sec": 17.0,
                "target_cuts": 12,
                "median_shot_sec": 1.3,
                "opening_0_to_2s_anatomy": "0.0〜2.0sで『（過酷な日常条件）の後なのにまだこの状態』という具体的な耐久・結果の証拠を会話調の驚きで突きつける。",
                "second_by_second_phases": [
                    "0.0〜2.5s (Cuts 1〜2): 過酷な日常場面直後の仕上がり証拠＋『〜してもこれ残ってるのすごくない？』驚きフック",
                    "2.5〜7.5s (Cuts 3〜6): 実際に使っている手元・塗布/操作の高速実演カットへ切り替え",
                    "7.5〜13.0s (Cuts 7〜10): なぜそうなるかの質感・構造の種明かし＋正直な弱点1行",
                    "13.0〜17.0s (Cuts 11〜12): 普段使いの安心感回収→商品正面＋左下公式リンクからカート追加",
                ],
                "why_it_converts": "抽象的な機能語（高密着・高耐久・ベタつかない）を『具体的な過酷シーン1つ』へ翻訳することで、初見の脳に一瞬で実力が刺さる。",
                "strict_transfer_boundary": "1:1で真似るのは『具体過酷シーン直後の結果先出し→実演→種明かし→回収』の論理構造だけ。対象案件の事実に基づくリアルな日常シーン（例：塗ってすぐ下地を重ねてもヨレない、湿気や夕方の帰り道等）へ完全置換する。",
            },
        },
        {
            "id": "hachimichi59",
            "video_id": "7716438728054410503",
            "handle": "hachimichi59",
            "url": "https://www.tiktok.com/@hachimichi59/video/7716438728054410503",
            "views": 5658000,
            "duration_sec": 53,
            "target_duration_sec": 21,
            "target_cuts": 15,
            "median_shot_sec": 1.4,
            "format_code": "T3",
            "recommended_case_keys": ["calm7", "senseware_whitemusk", "derma_u", "tymo_curl"],
            "category_tags": ["2人掛け合い", "全ジャンル万能", "565万再生"],
            "ui_hook_headline": "2.7秒で身内のツッコミ声が被る距離感リアリズム×洗面台2人会話",
            "ui_flow_summary": "撮影側の素のツッコミが被る2声掛け合いで広告臭を消し、合図→反応の間を活かして手渡し余韻で締める565万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_03_TWO_PERSON_BANTER_22S",
                "target_duration_sec": 21.0,
                "target_cuts": 15,
                "median_shot_sec": 1.4,
                "opening_0_to_2s_anatomy": "0.0〜2.7sで撮影側（camera＝アイスシアン文字）の素のツッコミ・疑問が被り、本人（subject＝白文字）の無防備な反応から即スタートする。",
                "second_by_second_phases": [
                    "0.0〜3.5s (Cuts 1〜3): 撮影側の素のツッコミ被せ（camera：アイスシアン）×本人の即反応（subject：純白）で広告臭をゼロ化",
                    "3.5〜10.5s (Cuts 4〜8): 生活空間（洗面台・テーブル）で相手が気になっている疑問を掛け合いながら使用実演",
                    "10.5〜15.5s (Cuts 9〜12): 効果音で会話を切り替え、質感・仕上がりの驚きと正直な弱点1点を2人で確認",
                    "15.5〜18.5s (Cuts 13〜14): 商品を手渡す／貸し合う日常の余韻カット",
                    "18.5〜21.0s (Cut 15): 最後の約2.5秒は商品正面＋左下公式リンクからカート追加＆真っ直ぐ赤下矢印に集中",
                ],
                "why_it_converts": "1人語りの商品紹介より、撮影側のツッコミが視聴者の本音（『それ本当にいいの？』）を代弁するため、初見の警戒心が解けて565万再生級まで伸びる。",
                "strict_transfer_boundary": "1:1で真似るのは『camera（アイスシアン）×subject（純白）の2声掛け合い・質問→実演→効果音切替→手渡し余韻→ラスト2.5秒商品誘導』の構造だけ。全ビート accent:\"\" を厳守し、元動画のホワイトニング商材内容は一切入れない。",
            },
        },
        {
            "id": "kotorin",
            "video_id": "7701231756875255048",
            "handle": "kotorin___",
            "url": "https://www.tiktok.com/@kotorin___/video/7701231756875255048",
            "views": 5480000,
            "duration_sec": 55,
            "target_duration_sec": 21,
            "target_cuts": 14,
            "median_shot_sec": 1.4,
            "format_code": "T3",
            "recommended_case_keys": ["calm7", "derma_u", "tymo_curl"],
            "category_tags": ["0秒衝撃先出し", "2人驚き反応", "548万再生"],
            "ui_hook_headline": "0秒に2人の驚き反応を先出し→3.7秒巻き戻し「何やってんの」→終盤回収",
            "ui_flow_summary": "中盤のピーク反応を0.0秒にフラッシュフォワード先出しし、3.7秒で日常へ巻き戻してから終盤にもう一度同じ瞬間を回収する548万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_03_TWO_PERSON_BANTER_22S",
                "target_duration_sec": 21.0,
                "target_cuts": 14,
                "median_shot_sec": 1.4,
                "opening_0_to_2s_anatomy": "0.0〜3.1sで終盤の最も驚くリアクションの一部を先にフラッシュフォワードで見せ、3.7sで引きの日常画面へ巻き戻し『何やってんの』と本編を始める。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜2): 終盤ピーク映像＋驚き声の先出し（『え、どういうこと！？』）で0秒フックロック",
                    "2.4〜5.2s (Cuts 3〜4): whip_flash（whip_flash.wav）で日常の引き場面へ巻き戻し、ツッコミ『何やってんの』から前の困りごとを提示",
                    "5.2〜12.5s (Cuts 5〜9): 商品使用手順と質感の検証実演（正直な使いこなし条件も1拍開示）",
                    "12.5〜17.5s (Cuts 10〜12): 冒頭で先出ししたピーク瞬間を今度は着地まで完全回収（protected_source保護）して納得爆発",
                    "17.5〜21.0s (Cuts 13〜14): 声の余韻を切り、箱・本体正面＋左下赤下矢印2.5〜3秒で締める",
                ],
                "why_it_converts": "0秒で結論の驚きだけを見せて『なぜそうなったか』の未完ループを作り、巻き戻し→終盤回収で視聴維持率を最後まで牽引する構造。",
                "strict_transfer_boundary": "1:1で真似るのは『0秒ピーク先出し→whip_flash巻き戻し→実演検証→終盤で冒頭カット回収→箱＋下矢印』のフラッシュフォワード骨格だけ。使用時間と効能を結び付けた薬機断定は禁止。",
            },
        },
        {
            "id": "_2ji_shinmamanichijo_",
            "video_id": "7699498244698688789",
            "handle": "_2ji_shinmamanichijo_",
            "url": "https://www.tiktok.com/@_2ji_shinmamanichijo_/video/7699498244698688789",
            "views": 1491144,
            "duration_sec": 20,
            "target_duration_sec": 19,
            "target_cuts": 14,
            "median_shot_sec": 1.3,
            "format_code": "T3",
            "recommended_case_keys": ["calm7", "senseware_whitemusk", "derma_u"],
            "category_tags": ["矛盾現象フック", "スキンケア・コスメ", "149万再生"],
            "ui_hook_headline": "「どーゆー構造？？」矛盾する物理現象の驚きで止める20秒検証型",
            "ui_flow_summary": "『とろみ糸引きなのにベタつかない』『油だけ取って水分残る』のような一見矛盾する現象を『どーゆー構造？？』と素で驚く149万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_03_TWO_PERSON_BANTER_22S",
                "target_duration_sec": 19.0,
                "target_cuts": 14,
                "median_shot_sec": 1.3,
                "opening_0_to_2s_anatomy": "0.0〜2.0sで相反する2つの物理特性（例：濃厚糸引きなのに表面サラサラ）を並べて見せ、『どーゆー構造？？』と素の本音で止める。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜2): 矛盾現象の視覚アップ＋『〜なのに〜なの、どーゆー構造？？』の素の驚きフック",
                    "2.4〜7.5s (Cuts 3〜6): 予想に反する質感・挙動を手元超接写で連続検証（伸ばした直後・触った瞬間）",
                    "7.5〜13.0s (Cuts 7〜10): その構造・成分の種明かし＋『ただし〜すると重い/崩れる』の正直な留保条件",
                    "13.0〜16.5s (Cuts 11〜12): 仕上がりの気持ちよさを一言の体感比喩（例：朝すぐメイクいける等）で定着",
                    "16.5〜19.0s (Cuts 13〜14): 本体正面＋左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "『AなのにB』という認知的不協和（矛盾ギャップ）を0秒に置くことで、視聴者の脳が答えを確かめずにはいられなくなり中盤の実演まで引き込まれる。",
                "strict_transfer_boundary": "1:1で真似るのは『AなのにBの矛盾現象→どーゆー構造？？→手元検証→種明かし』の展開だけ。必ず対象案件の確定事実にある物理ギャップへ置き換える。",
            },
        },
        {
            "id": "emiiseyo",
            "video_id": "7718016875287891201",
            "handle": "emiiseyo",
            "url": "https://www.tiktok.com/@emiiseyo/video/7718016875287891201",
            "views": 1037100,
            "duration_sec": 175,
            "target_duration_sec": 20,
            "target_cuts": 14,
            "median_shot_sec": 1.4,
            "format_code": "T3",
            "recommended_case_keys": ["calm7", "senseware_whitemusk", "derma_u"],
            "category_tags": ["逆張り制止フック", "メイク・コスメ", "103万再生"],
            "ui_hook_headline": "0〜3.7秒 逆張り制止フック「これ以上〜作らないで」→即回収＆無音実験",
            "ui_flow_summary": "一見ネガティブな制止フックで止め、直後に『嘘です、良すぎて困る』と反転し、実験瞬間だけ声を抜いて結果で見せる103万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_03_TWO_PERSON_BANTER_22S",
                "target_duration_sec": 20.0,
                "target_cuts": 14,
                "median_shot_sec": 1.4,
                "opening_0_to_2s_anatomy": "0.0〜2.2sで実物の質感・色見本を見せながら逆張り制止フレーズ（『もうこれ以上〜作らないで』等）を出し、直後に本音の反転へ繋げる。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜2): 0秒質感アップ＋逆張り制止・警戒フックでスクロール停止",
                    "2.4〜5.2s (Cuts 3〜4): 『冗談はさておき使ってみたら悔しいほど良かった』と即反転して商品全体提示",
                    "5.2〜11.8s (Cuts 5〜9): 実験パート（こする・なじませる・塗る）の肝心な1.5秒だけ声を一拍抜いて映像の証拠を焼き付ける→『えっ』の素の反応",
                    "11.8〜16.8s (Cuts 10〜12): 正直な注意点・向く人向かない人の切り分け",
                    "16.8〜20.0s (Cuts 13〜14): 商品正面＋左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "褒め言葉の代わりに逆張り制止で警戒を外し、実験の最中に一瞬声を止めて『映像の事実』を先に見せることで売り込み臭を消している。",
                "strict_transfer_boundary": "1:1で真似るのは『逆張り制止フック→即反転→実験一瞬の間→素の驚き→正直留保』の20秒凝縮骨格だけ（元動画175秒の長尺をそのまま真似ず20秒に凝縮）。",
            },
        },
        {
            "id": "atrise_no_kurashi",
            "video_id": "7717593028575202581",
            "handle": "atrise_no_kurashi",
            "url": "https://www.tiktok.com/@atrise_no_kurashi/video/7717593028575202581",
            "views": 558532,
            "duration_sec": 24,
            "target_duration_sec": 21,
            "target_cuts": 15,
            "median_shot_sec": 0.74,
            "format_code": "T2",
            "recommended_case_keys": ["derma_u", "tymo_curl"],
            "category_tags": ["ヘアケア", "美容家電・ツール", "お風呂上がり動線"],
            "ui_hook_headline": "「立ってるだけで髪乾かせる時代きた」お風呂上がり動線×0.74秒高速カット",
            "ui_flow_summary": "0〜2.2秒で新しい生活動作を先出しし、6.7秒で『やっとお風呂終わったのに…』のリアルな疲れへ繋いで共感を爆発させる55万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_02_SWITCH_REGRET_20S",
                "target_duration_sec": 21.0,
                "target_cuts": 15,
                "median_shot_sec": 0.74,
                "opening_0_to_2s_anatomy": "0.0〜2.2sで『〜するだけで終わる時代きた』と行動変化の画を先出しし、2.3sで本体・3.0sで構造の寄りへ0.74s刻みで畳みかける。",
                "second_by_second_phases": [
                    "0.0〜2.3s (Cuts 1〜2): 行動変化が一発でわかる使用風景＋『〜するだけで終わる時代きた』",
                    "2.3〜6.7s (Cuts 3〜6): 本体寄り→構造アップ→横・後ろからの使用風景をテンポ良く連打",
                    "6.7〜11.0s (Cuts 7〜10): 以前のリアルな詰み場面（お風呂上がり・朝のバタバタ）を短い別カットで対比",
                    "11.0〜17.5s (Cuts 11〜13): 操作手順のカンタンさ＋正直なコツ＋同時進行できる新しい生活風景",
                    "17.5〜21.0s (Cuts 14〜15): 『もう手放せない』＋商品正面＋左下公式リンクからカート追加",
                ],
                "why_it_converts": "『便利』ではなく『お風呂後のしんどい作業がこう変わる』という生活動線丸ごとの変化を0.74秒中央値の快テンポで見せている。",
                "strict_transfer_boundary": "1:1で真似るのは『行動変化先出し→構造寄り→以前の詰み場面対比→カンタン手順→生活動線回収』の高速カット構造だけ。ドライヤースタンド固有の吸盤描写は入れず対象商品（ヘアケア・美容家電等）へ置換する。",
            },
        },
        {
            "id": "kota_cosme",
            "video_id": "7720473135241334024",
            "handle": "kota_cosme",
            "url": "https://www.tiktok.com/@kota_cosme/video/7720473135241334024",
            "views": 83343,
            "duration_sec": 17,
            "target_duration_sec": 18,
            "target_cuts": 14,
            "median_shot_sec": 0.85,
            "format_code": "T2",
            "recommended_case_keys": ["tymo_curl", "derma_u"],
            "category_tags": ["美容家電・ツール", "ヘアアイロン向け", "不器用突破"],
            "ui_hook_headline": "「ガチ不器用な私も初回からするする巻けた」苦手意識の突破×17秒実演",
            "ui_flow_summary": "『不器用だから自分には無理』という購入直前の壁を0秒の当事者告白で壊し、17秒で実演と選び方まで渡す美容家電向け母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_02_SWITCH_REGRET_20S",
                "target_duration_sec": 18.0,
                "target_cuts": 14,
                "median_shot_sec": 0.85,
                "opening_0_to_2s_anatomy": "0.0〜2.0sで『ガチ不器用な私も初回からするする巻けた』と自分と同じ苦手意識を持つ視聴者を即ロックし、手元動作を見せる。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜3): 苦手告白フック（ガチ不器用な私も初回から〜）＋するする動く実演先出し",
                    "2.4〜6.5s (Cuts 4〜7): 前のコテ・やり方で諦めていた失敗（左右バラバラ・後ろが巻けない等）との対比",
                    "6.5〜12.5s (Cuts 8〜11): 片手で挟んで巻ける構造の超接写＋『毛束を欲張りすぎない』正直な使いこなしコツ",
                    "12.5〜15.5s (Cuts 12〜13): 仕上がりのツヤ・動きと、髪の長さ・タイプ別の選び方ヒント",
                    "15.5〜18.0s (Cut 14): 本体正面＋左下公式リンクからカート追加＆赤下矢印",
                ],
                "why_it_converts": "美容家電の最大の買わない理由『プロや器用な人だからできたんでしょ？』を1文目で潰し、手元実演の0.85秒テンポで再現可能性を証明している。",
                "strict_transfer_boundary": "1:1で真似るのは『不器用当事者告白→前の失敗対比→構造接写→コツ開示→仕上がり締め』の17〜18秒構成だけ。未確認の色バリエーションや割引率は創作禁止。",
            },
        },
        {
            "id": "x8_oe_",
            "video_id": "7717182575285947700",
            "handle": "x8_oe_",
            "url": "https://www.tiktok.com/@x8_oe_/video/7717182575285947700",
            "views": 156451,
            "duration_sec": 22,
            "target_duration_sec": 17,
            "target_cuts": 12,
            "median_shot_sec": 1.13,
            "format_code": "T4-A",
            "recommended_case_keys": ["senseware_whitemusk", "calm7", "tymo_curl"],
            "category_tags": ["声なし・手元実演", "全ジャンル万能", "物理開封・打音", "1.13秒刻み"],
            "ui_hook_headline": "0〜1.6秒 箱並べ硬い打音→声なし連続マクロ実演（1.13秒刻み）",
            "ui_flow_summary": "声ゼロ・音楽と硬い打音・開閉音だけでパッケージの質感と中身の使用感を連続アップで見せ切る声なし手元実演母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 17.0,
                "target_cuts": 12,
                "median_shot_sec": 1.13,
                "opening_0_to_2s_anatomy": "0.0〜1.6sで箱や容器を指で並べ・傾け、硬い接触音（SE）を重ねて言葉ゼロで視線と耳を止める。",
                "second_by_second_phases": [
                    "0.0〜2.2s (Cuts 1〜2): 0秒手元初動（容器・箱の質感アップ＋硬い打音SE＋中央1息テロップ）",
                    "2.2〜6.5s (Cuts 3〜5): 開封・フタ開け・取り出しを1.1〜1.4s刻みで連続カット（声なし・接触SE同期）",
                    "6.5〜12.0s (Cuts 6〜9): 中身のテクスチャ・塗布・動きの超接写マクロ連続（ピーク区間は文字数を極小化）",
                    "12.0〜14.8s (Cuts 10〜11): 仕上がり質感と使用後の余韻カット",
                    "14.8〜17.0s (Cut 12): 商品正面（上寄り配置）＋左下真っ直ぐ赤下矢印2.2秒無言ホールド",
                ],
                "why_it_converts": "AI音声の違和感や売り込み臭が完全にゼロになり、開封音とマクロ質感の気持ちよさだけで完視聴率と保存率を稼げる。",
                "strict_transfer_boundary": "1:1で真似るのは声ゼロ・1.13秒刻みの物理開封＆質感マクロリズムだけ。リップ固有のピンク箱表現は使わず、対象案件の実物容器と質感（黒丸缶／スポイト糸引き等）へ完全置換する。",
            },
        },
        {
            "id": "52retzsv8yp",
            "video_id": "7717551718334025012",
            "handle": "52retzsv8yp",
            "url": "https://www.tiktok.com/@52retzsv8yp/video/7717551718334025012",
            "views": 684316,
            "duration_sec": 16,
            "target_duration_sec": 16,
            "target_cuts": 12,
            "median_shot_sec": 0.94,
            "format_code": "T4-A",
            "recommended_case_keys": ["calm7", "senseware_whitemusk", "derma_u"],
            "category_tags": ["声なし・手元実演", "全ジャンル万能", "1.2秒結果先出し→巻き戻し", "0.94秒刻み"],
            "ui_hook_headline": "1.2秒結果先出し→2.6秒から使用過程へ巻き戻し→終盤再提示（声なし0.94s刻み）",
            "ui_flow_summary": "説明の声ゼロで冒頭に最も気持ちいいピークを先出しし、音楽の区切りで使用過程へ巻き戻してから終盤に再提示して締める声なし母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 16.0,
                "target_cuts": 12,
                "median_shot_sec": 0.94,
                "opening_0_to_2s_anatomy": "0.0〜2.5sで声ゼロのまま仕上がりの気持ちいいピーク画を短く先出しし、2.6sの曲区切り（whip_flash）から実際の使用手順へ巻き戻す。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜2): 声ゼロ・ピーク質感／仕上がり先出し＋短い疑問テロップ（例：これでベタつかない？）",
                    "2.4〜4.0s (Cut 3): 曲の区切り＋whip_flash で使用開始・容器開封カットへ巻き戻し",
                    "4.0〜11.5s (Cuts 4〜9): 0.9〜1.2s刻みの塗布・実演・なじみ過程の連続マクロ（中央短文カード計6〜8枚）",
                    "11.5〜14.0s (Cuts 10〜11): 冒頭で先出ししたピーク質感を着地まで保護（protected_source）して再提示",
                    "14.0〜16.0s (Cut 12): 商品ボトル/本体正面＋左下赤下矢印2秒無言ホールド",
                ],
                "why_it_converts": "声なしでも『結果先出し→巻き戻し→過程→再提示』のループ構造を入れることで、単なる無音BGM動画より圧倒的に離脱が減る。",
                "strict_transfer_boundary": "1:1で真似るのは『冒頭ピーク先出し→曲区切り巻き戻し→0.94s刻み実演→終盤再提示→ラスト2秒ボトル矢印』の構造だけ。スキンケア等で薬機NGの『Day1→Day7肌変化』やAI顔変化は絶対に入れず、実写の質感・なじみ・使用感で組むこと。",
            },
        },
        {
            "id": "chi_pu_pu",
            "video_id": "7716511382186888456",
            "handle": "chi_pu_pu",
            "url": "https://www.tiktok.com/@chi_pu_pu/video/7716511382186888456",
            "views": 39199,
            "duration_sec": 12,
            "target_duration_sec": 12,
            "target_cuts": 5,
            "median_shot_sec": 2.2,
            "format_code": "T4-B",
            "recommended_case_keys": ["derma_u", "tymo_curl"],
            "category_tags": ["ヘアケア", "美容家電・ツール", "12秒曲切り替え前後比較"],
            "ui_hook_headline": "12秒・使用前2カット😢 → 4.2秒曲切り替え使用後😎 → ボトル正面（前後比較母型）",
            "ui_flow_summary": "説明をすべて削ぎ落とし、0〜4.2秒の強い使用前2カットと4.2秒の曲切り替え使用後の落差だけで見せ切る12秒前後比較の標準母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 11.4,
                "target_cuts": 5,
                "median_shot_sec": 2.2,
                "opening_0_to_2s_anatomy": "声ゼロ。0.0〜2.1sで対象部位（毛先広がり・パサつき等）を画面65%以上に寄せた超接写Before＋中央😢＋左上3行注記から即開始。",
                "second_by_second_phases": [
                    "0.0〜2.1s (Cut 1): 対象部位を画面65%以上に寄せた赤裸々Before超接写＋中央😢＋左上3行legal_note",
                    "2.1〜4.2s (Cut 2): 全体・動作（クシ引っかかり・広がり等）の2カット目Before＋中央😢継続",
                    "4.2〜6.8s (Cut 3): 4.2s曲ドロップ完全同期 transition:\"rgb_flash\" で同一人物・同一室内照明の水光まとまりAfter1カット目＋中央😎",
                    "6.8〜9.4s (Cut 4): 指通り・動きが伝わるAfter2カット目＋中央😎継続",
                    "9.4〜11.4s (Cut 5): 商品正面＋上部白1行文字＋真っ直ぐ赤下矢印2秒無言ホールド（左上3行legal_note常時維持）",
                ],
                "why_it_converts": "12秒の極短尺で説明ノイズを一切排し、Before2カットの溜めから4.2秒曲ドロップの瞬間変化だけで本能的な『欲しい』を作る。",
                "strict_transfer_boundary": "1:1で真似るのは11.4〜12秒・5カット・4.2秒rgb_flash曲ドロップ構造と😢/😎の1絵文字ルール。前後比較適性あり商品（ヘアケア・美容家電・メイク等）専用とし、必ず3行legal_noteを常時表示する。",
            },
        },
        {
            "id": "tamukun_36",
            "video_id": "7713137227752164629",
            "handle": "tamukun_36",
            "url": "https://www.tiktok.com/@tamukun_36/video/7713137227752164629",
            "views": 1628618,
            "duration_sec": 17,
            "target_duration_sec": 14,
            "target_cuts": 6,
            "median_shot_sec": 1.07,
            "format_code": "T4-B",
            "recommended_case_keys": ["derma_u", "tymo_curl"],
            "category_tags": ["メイク・コスメ", "ヘアケア・家電", "162万再生曲ドロップ"],
            "ui_hook_headline": "4.4秒の歌声転換に映像変化を完全同期する曲切り替え母型（162.8万再生）",
            "ui_flow_summary": "0〜4.4秒の前フリから歌声・ビート転換の0.0秒差で仕上がりへ切り替わり、サビに合わせて角度を変え続ける162万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 14.0,
                "target_cuts": 6,
                "median_shot_sec": 1.5,
                "opening_0_to_2s_anatomy": "声なし。0.0〜4.4sの掛け声・前奏区間でBefore状態を2カット見せ、4.4sの歌声・サビ切り替わりと完全に同じフレームでAfterへ切り替える。",
                "second_by_second_phases": [
                    "0.0〜2.2s (Cut 1): 0秒視覚インパクトBefore1カット目＋中央😢＋左上legal_note",
                    "2.2〜4.4s (Cut 2): 視線や動作で転換を予告するBefore2カット目＋中央😢",
                    "4.4〜8.5s (Cuts 3〜4): 4.4s曲ドロップ同期 rgb_flash で仕上がりAfterへ一発転換＋中央😎",
                    "8.5〜11.8s (Cut 5): 手で隠す／髪をかき上げる動作に合わせて別角度の仕上がりAfterを畳みかける",
                    "11.8〜14.0s (Cut 6): 元動画に不足していた商品正面カット＋上部白1行＋左下赤下矢印2.2秒ホールドを確実に補完",
                ],
                "why_it_converts": "音の転換点（4.4秒）と視覚変化のフレームを1フレーム単位で同期させることで快感とリピート再生を生み、162.8万再生（いいね率7.1%）を叩き出している。",
                "strict_transfer_boundary": "1:1で真似るのは4.4秒音転換同期のカットリズムとサビ中の角度反復だけ。元動画には商品提示と購入案内が不足しているため、必ずラスト2秒に商品正面＋赤下矢印＋legal_noteを補完して売れる設計にする。",
            },
        },
        {
            "id": "remi_chan_dermau",
            "video_id": "7707562353516088583",
            "handle": "remi...chan",
            "url": "https://www.tiktok.com/@remi...chan/video/7707562353516088583",
            "views": 3089712,
            "duration_sec": 12,
            "target_duration_sec": 12,
            "target_cuts": 5,
            "median_shot_sec": 2.33,
            "format_code": "T4-B",
            "recommended_case_keys": ["derma_u", "tymo_curl"],
            "category_tags": ["ヘアケア", "ヘアケア実測勝者", "12秒曲切り替え前後比較"],
            "ui_hook_headline": "12秒・曲の切り替わりで髪の広がり→毛先までブラシ通過→ボトル2本（309万再生）",
            "ui_flow_summary": "声なし12秒。約3.5秒の歌切り替えに髪の動きを合わせ、7.4秒の毛先ブラッシングから10.2秒のボトル2本＋下矢印で締める309万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 11.8,
                "target_cuts": 5,
                "median_shot_sec": 2.33,
                "opening_0_to_2s_anatomy": "声ゼロ。0.0〜2.1sでパサつき・広がり毛先のBefore超接写＋中央😢、2.1〜4.2sでクシ引っかかり・全体Before2カット目を見せ、曲の切り替わりへ溜めを作る。",
                "second_by_second_phases": [
                    "0.0〜2.1s (Cut 1): 毛先広がりBefore超接写（画面65%以上）＋中央😢＋左上3行legal_note",
                    "2.1〜4.2s (Cut 2): 全体・ブラッシング前のBefore2カット目＋中央😢継続",
                    "4.2〜7.2s (Cut 3): 4.2s曲ドロップ同期 transition:\"rgb_flash\" でツヤのある髪を広げて落とすAfter1カット目＋中央😎",
                    "7.2〜9.8s (Cut 4): ブラシを根元から毛先までスッと一度で通すAfter2カット目＋中央😎継続",
                    "9.8〜11.8s (Cut 5): ボトル2本正面＋上部白1行文字＋左下公式リンクへの真っ直ぐ赤下矢印2秒無言ホールド",
                ],
                "why_it_converts": "12秒の短尺で説明の声を一切入れず、歌の切り替わり→毛先まで引っかからないブラシ通過→ラスト2秒のボトル2本＋下向き誘導だけで308.9万再生を達成している。",
                "strict_transfer_boundary": "1:1で真似るのは12秒・5カットの曲切り替え→毛先ブラシ通過→ラスト2秒ボトル正面＋下矢印のリズム。光沢を薬機的な髪質改善効果と断定せず、必ずBefore2カット（😢）と3行の常時注記（legal_note）を添えること。",
            },
        },
        {
            "id": "m_kyna_silent",
            "video_id": "7716558682258951444",
            "handle": "m_kyna",
            "url": "https://www.tiktok.com/@m_kyna/video/7716558682258951444",
            "views": 110534,
            "duration_sec": 22,
            "target_duration_sec": 17,
            "target_cuts": 12,
            "median_shot_sec": 1.34,
            "format_code": "T4-A",
            "recommended_case_keys": ["senseware_whitemusk", "calm7"],
            "category_tags": ["声なし・手元実演", "香水・開封手元", "1.3秒刻み"],
            "ui_hook_headline": "0秒セット並び→1.0秒手首→1.8秒袋→3.2秒箱引き抜き（香水系の声なし手元実演）",
            "ui_flow_summary": "ナレーション声ゼロ。0秒の商品並びから手首・箱の開封音・手元への塗布を1.3秒刻みでテンポ良く繋ぎ、最後にセット正面と左下矢印で締める11.1万再生母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 17.0,
                "target_cuts": 12,
                "median_shot_sec": 1.34,
                "opening_0_to_2s_anatomy": "声ゼロ。0.0〜1.0sで商品セット全体を布・卓上に並べて見せ、1.0〜1.8sですぐ手首の使用部位アップへ切り替える冒頭5秒4回切替の高速導入。",
                "second_by_second_phases": [
                    "0.0〜1.8s (Cuts 1〜2): 0.0〜1.0s 商品ラインナップ全体 → 1.0〜1.8s 手首アップで使う場面を即提示",
                    "1.8〜4.5s (Cuts 3〜4): 外箱・パッケージから本体を引き出す開封手元＋短い効果音で曲の節目に合わせる",
                    "4.5〜11.5s (Cuts 5〜9): 容器ラベル見せ→指ですくう／手の甲や手首へ伸ばす連続マクロ実演（中央短文カード）",
                    "11.5〜14.8s (Cuts 10〜11): 身につけた後の自然な手元・持ち運びの余韻カット",
                    "14.8〜17.0s (Cut 12): 商品セット正面（上寄り配置）＋左下真っ直ぐ赤下矢印2.2秒無言ホールド",
                ],
                "why_it_converts": "開始5秒以内に4回カットを切り替え、各アイテムを『ラベル接写→使う部位（手首・手元）』のペアで声なしのまま見せるため、香水やスキンケアの質感が直感で伝わる。",
                "strict_transfer_boundary": "1:1で真似るのは『0秒全品→1秒手首→3.2秒箱開封→ラベルと塗布部位のペア連続→ラストセット正面＋矢印』の1.34秒刻みリズムだけ。練り香水案件ではスプレー噴射描写を絶対に入れず固形バーム塗布に置換すること。",
            },
        },
        {
            "id": "ai_kira0_kinui",
            "video_id": "7718290396148665607",
            "handle": "ai_kira0",
            "url": "https://www.tiktok.com/@ai_kira0/video/7718290396148665607",
            "views": 83745,
            "duration_sec": 25,
            "target_duration_sec": 16,
            "target_cuts": 12,
            "median_shot_sec": 1.0,
            "format_code": "T4-A",
            "recommended_case_keys": ["calm7"],
            "category_tags": ["声なし・手元実演", "糸引きテクスチャ", "1.0秒刻み"],
            "ui_hook_headline": "声なし1.0秒刻み・手を離すと糸を引く濃厚テクスチャ実演→容器接写＋赤下矢印",
            "ui_flow_summary": "話し声ゼロ・1.0秒中央値の高速カットで、塗布→曲のサビに合わせた塗り広げ→手を離した瞬間の糸引き質感を視覚だけで証明するスキンケア声なし母型。",
            "prompt_dna": {
                "trace_blueprint_id": "TRACE_BP_04_BEAT_DROP_BA_12S",
                "target_duration_sec": 16.0,
                "target_cuts": 12,
                "median_shot_sec": 1.0,
                "opening_0_to_2s_anatomy": "声ゼロ。0.0〜1.8sで気になる頬・目元を指し示し、2秒台からすぐ濃厚な液・クリームを肌に置く実演へ1.0秒刻みで入る。",
                "second_by_second_phases": [
                    "0.0〜2.4s (Cuts 1〜2): 0秒で糸引きピーク先出し（または素肌部位の提示）→whip_flashで使用開始へ",
                    "2.4〜6.5s (Cuts 3〜6): 肌に液を置く→曲の盛り上がりに合わせて頬全体へスッと塗り広げる1.0秒刻みカット",
                    "6.5〜11.5s (Cuts 7〜9): 手のひら・指で触れて離した瞬間の糸引き／吸いつきと、なじんだ後の表面サラサラ感を対比",
                    "11.5〜13.8s (Cuts 10〜11): 朝の光の中の自然なツヤ頬余韻（異なる照明・別衣装の前後比較は禁止）",
                    "13.8〜16.0s (Cut 12): 容器接写正面（上寄り配置）＋左下真っ直ぐ赤下矢印2.2秒無言ホールド",
                ],
                "why_it_converts": "説明の声ゼロでも『肌に置く→伸ばす→触れて手を離す（糸引き・密着）』の1.0秒刻み視覚証拠だけで濃厚さと肌なじみが一目で伝わる。",
                "strict_transfer_boundary": "1:1で真似るのは声なし1.0秒刻みの『塗布→塗り広げ→触れて離す糸引き・密着→ラスト容器＋赤下矢印』の手元・頬質感デモ構造だけ。スキンケア案件では撮影条件や表情が違う前後比較を効能根拠にせず、必ずテクスチャと肌なじみ実演で組むこと。",
            },
        },
    ]

    refs: list[dict[str, Any]] = []
    seen_video_ids: set[str] = set()
    seen_ids: set[str] = set()
    live_posted_by_id: dict[str, str] = {
        str(e.get("id") or ""): str(e.get("posted_at") or "")
        for e in winning_hooks.get("entries", [])
        if e.get("id")
    }

    for spec in canonical_specs:
        vid = str(spec["video_id"])
        seen_video_ids.add(vid)
        seen_ids.add(spec["id"])
        extra = watched_extra(vid)
        dur = int(spec["duration_sec"])
        t_dur = int(spec["target_duration_sec"])
        t_cuts = int(spec["target_cuts"])
        med = float(spec["median_shot_sec"])
        tempo_label = f"{t_dur}秒目安・{t_cuts}カット（1カット約{med:.1f}秒）"
        if spec["format_code"] == "T4-B":
            tempo_label = f"{t_dur}秒・{t_cuts}カット（4.2秒曲切り替え）"
        dna = dict(spec["prompt_dna"])
        if extra.get("watched_observation"):
            dna["watched_observation_excerpt"] = extra["watched_observation"][:280]
        if extra.get("watched_transfer_hypothesis"):
            dna["watched_transfer_hypothesis"] = extra["watched_transfer_hypothesis"][:220]

        item = {
            "id": spec["id"],
            "video_id": vid,
            "handle": spec["handle"],
            "url": spec["url"],
            "posted_at": live_posted_by_id.get(vid, ""),
            "views": int(spec["views"]),
            "views_label": format_views_ja(int(spec["views"])),
            "duration_sec": dur,
            "cut_tempo_label": sanitize_ui_text(tempo_label),
            "format_code": spec["format_code"],
            "recommended_case_keys": [],
            "category_tags": [sanitize_ui_text(t) for t in spec["category_tags"]],
            "ui_hook_headline": sanitize_ui_text(spec["ui_hook_headline"]),
            "ui_flow_summary": sanitize_ui_text(spec["ui_flow_summary"]),
            "is_canonical": True,
            "prompt_dna": dna,
        }
        refs.append(item)

    # Also auto-integrate remaining clean video entries from winning_hooks_live.v1.json (excluding /photo/ and dur<=0)
    vessel_to_format = {
        "T1_PAYOFF_VLOG": "T1",
        "T2_STOP_SWITCH": "T2",
        "T3_CHOOSE_VERIFY": "T3",
        "T4_SILENT_DEMO": "T4-A",
    }
    cat_to_cases = {
        "スキンケア・美容液": ["calm7"],
        "ボディ・香り・オーラル": ["senseware_whitemusk"],
        "ヘアケア": ["derma_u", "tymo_curl"],
        "美容家電・ツール": ["tymo_curl", "derma_u"],
        "メイク・コスメ": ["calm7", "derma_u"],
    }
    format_to_bp = {
        "T1": "TRACE_BP_01_FAST_OFFER_15S",
        "T2": "TRACE_BP_02_SWITCH_REGRET_20S",
        "T3": "TRACE_BP_03_TWO_PERSON_BANTER_22S",
        "T4-A": "TRACE_BP_04_BEAT_DROP_BA_12S",
        "T4-B": "TRACE_BP_04_BEAT_DROP_BA_12S",
    }

    for entry in winning_hooks.get("entries", []):
        vid = str(entry.get("id") or "").strip()
        url = str(entry.get("url") or "").strip()
        dur_raw = float(entry.get("duration_sec") or 0)
        if not vid or vid in seen_video_ids or "/photo/" in url or dur_raw <= 0:
            continue
        seen_video_ids.add(vid)
        handle = str(entry.get("handle") or "").strip()
        base_slug = re.sub(r"[^a-zA-Z0-9_]+", "_", handle).strip("_").lower() or f"ref_{vid[-6:]}"
        slug = base_slug if base_slug not in seen_ids else f"{base_slug}_{vid[-4:]}"
        seen_ids.add(slug)

        vessel_id = str(entry.get("vessel_id") or "")
        raw_cat = str(entry.get("category") or "")
        t4b_hair_ids = {
            "7717210444338826504",
            "7717530978226408710",
            "7717933146532220168",
            "7716805452113169682",
        }
        if vessel_id == "T4_SILENT_DEMO" and (vid in t4b_hair_ids or raw_cat == "ヘアケア"):
            fcode = "T4-B"
        else:
            fcode = vessel_to_format.get(vessel_id, "T2")

        extra = watched_extra(vid)
        med = float(entry.get("shot_med_sec") or extra.get("watched_median_shot_sec") or (2.2 if fcode == "T4-B" else 1.4))
        if med <= 0 or med > 8.0:
            med = 2.2 if fcode == "T4-B" else 1.4
        if fcode == "T4-B":
            target_dur = 12
            target_cuts = 5
        else:
            target_dur = min(22, max(14, int(round(dur_raw)))) if dur_raw <= 26 else 20
            target_cuts = max(10, min(16, int(round(target_dur / max(0.85, min(med, 2.0))))))

        hook_clean = sanitize_ui_text(entry.get("hook_text") or entry.get("caption_excerpt") or "")[:92]
        bp_clean = sanitize_ui_text(entry.get("reusable_blueprint") or entry.get("why_it_worked") or "")
        flow_summary = (
            bp_clean[:115] + ("…" if len(bp_clean) > 115 else "")
            if bp_clean
            else (
                "声なし曲切り替えの前後比較構成。使用前2カットから曲の転換点で使用後へ切り替え、最後に商品正面と下矢印で締める構成。"
                if fcode == "T4-B"
                else f"{int(round(dur_raw))}秒の実績動画。0秒フックから開始3.5秒以内の実演→証拠→左下購入案内へ繋ぐ構成。"
            )
        )
        obs = extra.get("watched_observation") or str(entry.get("why_it_worked") or "")
        hyp = extra.get("watched_transfer_hypothesis") or str(entry.get("reusable_blueprint") or "")

        if fcode == "T4-B":
            phases = [
                f"0.0〜4.2s (Before 2カット): 声なし・対象部位のBefore超接写＋全体Before＋中央😢＋左上3行legal_note（{hook_clean or '0秒Before提示'}）",
                "4.2〜9.4s (曲切り替えAfter 2カット): 4.2s曲ドロップ同期 transition:\"rgb_flash\" で同一人物・同一照明のAfter2カット＋中央😎へ反転",
                f"9.4〜{target_dur:.1f}s (締め・誘導): 商品ボトル／本体正面＋上部白1行文字＋真っ直ぐ赤下矢印2秒無言ホールド（左上3行legal_note常時維持）",
            ]
            opening_anatomy = (
                f"声なし。0.0〜4.2sでBefore2カット＋中央😢を見せ、4.2sの曲切り替わり（rgb_flash）でAfterへ反転する"
                f"（実測元尺 {int(round(dur_raw))}秒 → 12秒前後比較母型へ凝縮トレース）"
            )
            tempo_label = f"{target_dur}秒・{target_cuts}カット（4.2秒曲切り替え）"
            rec_cases = ["derma_u", "tymo_curl"]
        else:
            phases = [
                f"0.0〜2.5s (冒頭フック): {hook_clean or '0秒実演・本音フックで停止'}",
                f"2.5〜{round(target_dur * 0.45, 1)}s (実演・転換): 開始3.5秒以内に使用動作へ入り、予想を覆す質感や手軽さを手元寄りで見せる",
                f"{round(target_dur * 0.45, 1)}〜{round(target_dur * 0.82, 1)}s (証拠・正直条件): 接写証拠と★1〜2に基づく現実的な使いこなし条件を1拍開示",
                f"{round(target_dur * 0.82, 1)}〜{target_dur:.1f}s (締め・誘導): 商品正面＋左下公式リンクからカート追加＆真っ直ぐ赤下矢印",
            ]
            opening_anatomy = f"0.0〜2.5s：{hook_clean or '実物アクション＋本音フック'}（実測元尺 {int(round(dur_raw))}秒 → 短尺 {target_dur}秒へ凝縮トレース）"
            tempo_label = f"{target_dur}秒目安・{target_cuts}カット（1カット約{med:.1f}秒）"
            rec_cases = list(cat_to_cases.get(raw_cat, ["calm7"]))
        if hyp:
            phases.insert(1, f"実視聴転用骨格: {hyp[:150]}")

        cat = sanitize_ui_text(raw_cat or "美容・日用品")
        dna = {
            "trace_blueprint_id": format_to_bp.get(fcode, "TRACE_BP_02_SWITCH_REGRET_20S"),
            "target_duration_sec": float(target_dur),
            "target_cuts": target_cuts,
            "median_shot_sec": round(med, 2),
            "opening_0_to_2s_anatomy": opening_anatomy,
            "second_by_second_phases": phases,
            "why_it_converts": (obs[:220] if obs else f"{format_views_ja(int(entry.get('views') or 0))}を獲得したクリーン実績動画。冒頭の具体フックから実演証拠へ繋ぐ構造。"),
            "strict_transfer_boundary": (
                "1:1で真似るのは声なし12秒・曲切り替えの前後比較リズムだけ。必ず前後比較適性あり商品（ヘアケア・美容家電等）に限定し、Before2カット（😢）と左上3行legal_noteを常時表示すること。"
                if fcode == "T4-B"
                else "カット速度と感情の反転順だけを1:1でトレースし、商品名・固有セリフ・他社映像は一切持ち込まず対象案件の確定事実と生口コミへ完全置換する。"
            ),
        }
        refs.append(
            {
                "id": slug,
                "video_id": vid,
                "handle": handle,
                "url": url,
                "posted_at": str(entry.get("posted_at") or ""),
                "views": int(entry.get("views") or 0),
                "views_label": format_views_ja(int(entry.get("views") or 0)),
                "duration_sec": int(round(dur_raw)),
                "cut_tempo_label": sanitize_ui_text(tempo_label),
                "format_code": fcode,
                "recommended_case_keys": [],
                "category_tags": [cat, f"{fcode}型"],
                "ui_hook_headline": hook_clean or f"@{handle} の好調構成",
                "ui_flow_summary": sanitize_ui_text(flow_summary),
                "is_canonical": False,
                "prompt_dna": dna,
            }
        )

    return refs


def build_catalog(ai_watched_path: Path = DEFAULT_AI_WATCHED_PATH) -> dict[str, Any]:
    drive_assets = json.loads(DRIVE_ASSETS_PATH.read_text(encoding="utf-8"))
    cases_db = json.loads(CASES_DB_PATH.read_text(encoding="utf-8"))
    benchmarks = json.loads(BENCHMARKS_PATH.read_text(encoding="utf-8"))
    winning_hooks = json.loads(WINNING_HOOKS_PATH.read_text(encoding="utf-8"))
    dermau_plan = (
        json.loads(DERMAU_PLAN_PATH.read_text(encoding="utf-8"))
        if DERMAU_PLAN_PATH.exists()
        else None
    )
    watched_idx = load_ai_watched_index(ai_watched_path)

    cases = build_cases(drive_assets, cases_db, dermau_plan)
    formats = build_formats()
    reference_videos = build_reference_videos(benchmarks, winning_hooks, watched_idx)

    # Strict UI-field jargon check before writing!
    for f in formats:
        assert_ui_clean(
            {
                "ui_code": f["ui_code"],
                "ui_short_desc": f["ui_short_desc"],
                "ui_fit_note": f["ui_fit_note"],
                "ui_duration_badge": f["ui_duration_badge"],
                "ui_badge": f.get("ui_badge", ""),
            },
            f"formats[{f['code']}]",
        )
    for c in cases:
        assert_ui_clean(
            {
                "short_label": c["short_label"],
                "display_name": c["display_name"],
                "category": c["category"],
                "ng_summary": c["ng_rules"]["ng_summary"],
            },
            f"cases[{c['product_key']}]",
        )
    for r in reference_videos:
        assert_ui_clean(
            {
                "views_label": r["views_label"],
                "cut_tempo_label": r["cut_tempo_label"],
                "category_tags": r["category_tags"],
                "ui_hook_headline": r["ui_hook_headline"],
                "ui_flow_summary": r["ui_flow_summary"],
            },
            f"reference_videos[{r['id']}]",
        )

    now_jst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S JST")
    return {
        "schema": "tiktok_shop_ai_os.prompt_selector_catalog.v1",
        "version": "18.1.0",
        "synced_at": now_jst,
        "watched_source_enriched": bool(watched_idx),
        "cases": cases,
        "custom_case_template": {
            "product_key": "custom",
            "short_label": "別の商品・URL",
            "display_name": "自由入力の商品またはページURL",
            "category": "全ジャンル対応",
            "before_after_eligible": None,
            "recommended_formats": ["AUTO", "T2", "T1", "T3", "T4-A", "T4-B"],
            "rules": [
                "公開レビュー・SNSから生口コミ20件（★4〜5＋★1〜2）を3軸抽出する（5件未満なら創作せず2択確認）",
                "未確認の価格・割引率・ランキング・『空焚きは傷む』等の無根拠な取扱説明書注意は絶対に創作しない",
                "スマホ写真1枚を @Image1 として固定し、手元の実写動画も添付された場合は実写優先＋不足1〜3カットのみ Muse 2［R15連続性ロック］でハイブリッド補完する",
            ],
        },
        "formats": formats,
        "reference_videos": reference_videos,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build prompt_selector_catalog.v1.json for OS v18.0")
    parser.add_argument("--out", type=Path, default=OUT_CATALOG_PATH)
    parser.add_argument("--ai-watched", type=Path, default=DEFAULT_AI_WATCHED_PATH)
    args = parser.parse_args()

    payload = build_catalog(ai_watched_path=args.ai_watched)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.exists():
        try:
            existing = json.loads(args.out.read_text(encoding="utf-8"))
            if isinstance(existing, dict):
                existing_cmp = {k: v for k, v in existing.items() if k != "synced_at"}
                payload_cmp = {k: v for k, v in payload.items() if k != "synced_at"}
                if existing_cmp == payload_cmp and existing.get("synced_at"):
                    payload["synced_at"] = existing["synced_at"]
                    print(
                        f"[build_selector_catalog] Unchanged {args.out} "
                        f"(cases={len(payload['cases'])}, formats={len(payload['formats'])}, "
                        f"reference_videos={len(payload['reference_videos'])}, "
                        f"watched_enriched={payload['watched_source_enriched']})"
                    )
                    return 0
        except Exception:
            pass
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"[build_selector_catalog] Wrote {args.out} "
        f"(cases={len(payload['cases'])}, formats={len(payload['formats'])}, "
        f"reference_videos={len(payload['reference_videos'])}, "
        f"watched_enriched={payload['watched_source_enriched']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
