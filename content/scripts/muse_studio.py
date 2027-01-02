#!/usr/bin/env python3
"""
TikTok Shop × Meta Muse 2 OS v15.0 CLI (`muse_studio.py`)

Provides:
  1. `sync`         — Sync clean-only Monid winning videos (purging all banned/risky videos) into winning_hooks_live.v1.json
  2. `hooks`        — Query clean live winning hooks by Fukushima's 4 Clean Formats (T1..T4), category, or keyword
  3. `benchmark`    — Query empirical >=100k winners vs <=300 dead flops (separating /video/ from /photo/ carousels)
  4. `preflight`    — Run 6 automated blocking gates (Compliance, UGC/TTS Danger Kanji, Virality/Anti-Flop, Pacing/Mora Density, Rendered MP4, Cross-Review Receipt)
  5. `prompt`       — Build ready-to-paste Meta Muse prompts (Space / Quick Chat / Clean Format-anchored)
  6. `pdca`         — Diagnose 48h post metrics via MOL->Plot->MOA hypothesis cycle and emit 1-variable surgical swap prompt
  7. `audit`        — Outer 4-Point Hard Guard ONLY (unverified offer/stats, Yakujiho/Keihyoho/platform/callout bans, case banned terms)
  8. `cross-review` — Build Context-Isolated Carbon × (Fable ⇄ Astra) Cross-Review Packets & verify Gate 1..6 receipts
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import statistics
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DIR = REPO_ROOT / "content"
DATA_DIR = CONTENT_DIR / "data"
LIVE_HOOKS_PATH = DATA_DIR / "winning_hooks_live.v1.json"
BENCHMARKS_PATH = DATA_DIR / "win_loss_benchmarks.v1.json"
CASES_PATH = DATA_DIR / "cases_db.v1.json"
DRIVE_ASSETS_PATH = DATA_DIR / "drive_assets_live.v1.json"
SELECTOR_CATALOG_PATH = DATA_DIR / "prompt_selector_catalog.v1.json"
LEGACY_FIXTURES_PATH = DATA_DIR / "legacy_pre_v16_fixtures.v1.json"
FONTS_MANIFEST_PATH = CONTENT_DIR / "fonts" / "manifest.json"
SYNC_SCRIPT = CONTENT_DIR / "scripts" / "sync_winning_db.py"
FINISHER_SCRIPT = CONTENT_DIR / "scripts" / "muse_vm_finisher.py"
LOCAL_VIDEOS_JSON = Path.home() / "VaultData" / "tiktok-shop-beauty-daily" / "videos.json"

DEFAULT_BASE_URL = "https://fukushima-cyber.github.io/tiktok-shop-ai-os"

CROSS_REVIEW_ROSTER: dict[str, dict[str, Any]] = {
    "orchestrator": {
        "role": "orchestrator_and_graft_judge",
        "providerInstanceId": "antigravity",
        "model": "gemini-4-carbon",
        "vendor": "google",
    },
    "fable": {
        "role": "creative_saleswriting_and_hook_firepower",
        "providerInstanceId": "claudeAgent",
        "model": "claude-fable-5-2",
        "options": {"effort": "high"},
        "vendor": "anthropic",
    },
    "astra": {
        "role": "empirical_benchmark_timing_and_tier1_audit",
        "providerInstanceId": "codex",
        "model": "gpt-6.3-astra",
        "options": {"reasoningEffort": "high"},
        "vendor": "openai",
    },
    "neon": {
        "role": "implementation_ffmpeg_render_and_preflight",
        "providerInstanceId": "antigravity",
        "model": "gemini-4-neon",
        "options": {"thought_level": "high"},
        "vendor": "google",
    },
}

INLINE_COLOR_TAG_RE = re.compile(r"\{\{[a-zA-Z0-9_-]+:([^}]*)\}\}")
SMALL_YOON_KANA = set("ゃゅょぁぃぅぇぉゎャュョァィゥェォヮ")
MORA_PUNCT_RE = re.compile(r"[\s、。，．・！？!?「」『』（）()\[\]【】…‥〜~\-‐‑–—:：;；/／\"“”'‘’#.,_+*=|]")
MAX_SPOKEN_MORAS_PER_SEC = 15.5

UNVERIFIED_PRICE_DISCOUNT_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"[0-9０-９,，]+\s*円"), "未確認の価格数値（価格が確認済みの場合は --offer-verified を指定）"),
    (re.compile(r"[0-9０-９]+\s*[%％]\s*(?:OFF|オフ|引き)|半額"), "未確認の割引率・半額表現（確認済みの場合は --offer-verified を指定）"),
]

UNVERIFIED_DEADLINE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"今日まで|本日まで|残り[0-9０-９]+|間もなく終了|[0-9０-９]+日まで"),
        "未確認のセール終了期限（終了日が確認済みの場合は --deadline-verified を指定）",
    ),
]

UNVERIFIED_RANKING_SALES_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"累計[0-9０-９]+万|No\.?\s*1|第1位|ランキング1位"),
        "未確認の販売実績・No.1表記（確認済みの場合は --ranking-verified を指定）",
    ),
]

UNVERIFIED_OFFER_PATTERNS: list[tuple[re.Pattern[str], str]] = (
    UNVERIFIED_PRICE_DISCOUNT_PATTERNS
    + UNVERIFIED_DEADLINE_PATTERNS
    + UNVERIFIED_RANKING_SALES_PATTERNS
)

HARD_LEGAL_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"治る|治す|完治|消える|毛穴消しゴム|シミが消|ニキビが治|肌荒れが治|若返る|体臭が消|加齢臭が消|痩せる"),
        "薬機法・効能断定リスク（治療・消失・身体変化の断定）",
    ),
    (
        re.compile(r"誰でも必ず|100[%％]確実|[0-9０-９]{2}[%％]の人が実感|最短[0-9０-９]+日で解決"),
        "景表法・効果/期間の保証リスク",
    ),
    (
        re.compile(r"この動画は検索しても出てこない|二度と出ない動画"),
        "媒体規約NG（根拠のない希少性・限定煽り）",
    ),
    (
        re.compile(r"[0-9]{2}歳のあなたへ|困っている人へ|悩んでいる人へ|肌が汚いあなた|デブ|ハゲ"),
        "媒体審査制限リスク（個人属性・悩みの二人称名指し・劣等感喚起）",
    ),
]

UGC_CLICHE_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"白い練乳"), "素人っぽさを壊すライター比喩（白い練乳）"),
    (re.compile(r"ノンシリコン無臭|無臭ノンシリコン"), "助詞を抜いた広告仕様の名詞圧縮（ノンシリコン無臭）"),
    (re.compile(r"11万本売れのこれ1本"), "通販カタログ決め台詞の名詞圧縮（11万本売れのこれ1本）"),
    (
        re.compile(r"一気通貫|最適解|最適なアプローチ|ソリューション|いかがでしたか|(?:な|の)方も多いのではないでしょうか"),
        "AIビジネス解説・ブログ定型句",
    ),
]

TTS_DANGER_KANJI: tuple[str, ...] = (
    "石けん",
    "石鹸",
    "音出",
    "脂性肌",
    "混合肌",
    "下地",
    "1滴",
    "2滴",
    "助かり",
    "1個",
    "2個",
    "洗う方",
)

FALLBACK_DEFAULT_TTS_PRONUNCIATIONS: dict[str, str] = {
    "カームセブン": "カーム セブン",
    "KINUI": "きぬゆい",
    "MAGINA": "マギナ",
    "Derma:U": "ダーマユー",
    "TYMO": "タイモ",
    "PDRN": "ピーディーアールエヌ",
    "CICA": "シカ",
    "脂性肌": "ししょうはだ",
    "混合肌": "こんごうはだ",
    "2滴": "にてき",
    "11万本": "じゅういちまんぼん",
    "11万個": "じゅういちまんこ",
    "助かりすぎる": "たすかりすぎる",
    "助かる": "たすかる",
    "下地": "したじ",
    "1滴": "いってき",
    "石けん": "せっけん",
    "石鹸": "せっけん",
    "音も出さず": "おともださず",
    "音出さず": "おとださず",
    "単品": "たんぴん",
    "1プッシュ": "ワンプッシュ",
    "無臭": "むしゅう",
    "今期間限定": "いまきかんげんてい",
    "塗れる": "ぬれる",
    "95%": "きゅうじゅうごパーセント",
    "95％": "きゅうじゅうごパーセント",
    "3種": "さんしゅ",
    "3種類": "さんしゅるい",
    "肌管理発想": "はだかんりはっそう",
    "洗う方": "あらうほう",
    "強火": "つよび",
    "中火": "ちゅうび",
    "空焚き": "からだき",
    "薄焼き卵": "うすやきたまご",
    "炒り卵": "いりたまご",
    "溶き卵": "ときたまご",
    "1枚": "いちまい",
    "粉派": "コナハ",
    "焙煎": "ばいせん",
    "珈琲豆": "コーヒーまめ",
    "珈琲": "コーヒー",
    "料理下手": "りょうりべた",
    "挽いた": "ひいた",
    "挽きたて": "ひきたて",
    "挽く": "ひく",
    "空振り": "からぶり",
    "糸引いて": "いと、ひいて",
    "糸引く": "いと、ひく",
}

EMPTY_BRIDGE_CARD_RE = re.compile(
    r"^(?:何(?:枚|本|個|種類)も(?:比べた|試した|使った)|(?:いろいろ|色々)(?:比べた|試した|使った)|いいから見てて|とりあえず見て)(?:んだ)?(?:けど|けどさ|んだけど)?$"
)
UNVERIFIED_MANUAL_WARNING_RE = re.compile(r"空焚き|コートが傷む|中火までだけど")

SENSEWARE_OFFICIAL_OFFER = "今期間限定で、1個の値段でベルガモットの香りもついてくる"
SENSEWARE_SCENT_CEILING_RE = re.compile(
    r"石けんみたい|石鹸みたい|石けんのよう|石鹸のよう|サボンのよう|柔軟剤みたい"
)
SENSEWARE_OFFER_TRIGGER_RE = re.compile(r"ベルガモット|1個の値段で|期間限定")
SENSEWARE_ASSET_ID_RE = re.compile(r"senseware[^/\\]*?_(12[ab]|0[1-9]|1[0-4])(?:_|\.)", re.I)

MAX_EFFECTIVE_VOICE_SPEED = 1.45
SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$", re.I)
CROSS_REVIEW_PLACEHOLDER_IDS = {
    "same",
    "ok",
    "none",
    "test",
    "dummy",
    "tbd",
    "n/a",
    "na",
    "null",
    "placeholder",
}
CROSS_REVIEW_TRIVIAL_QUOTES = {"", "ok", "問題なし", "none", "n/a", "na", "なし", "same"}

STATIC_HANDLESS_OPENING_RE = re.compile(
    r"手なし|static_box|静止物撮り|物撮りのみ|箱のみ",
    re.I,
)
ACTIVE_OPENING_ACTION_RE = re.compile(
    r"手元|両手|手のひら|手首|指|塗布|すくう|ふたを開け|開封|人物|顔|頬|髪|シャツ|ジャケット|身支度|洗面台|大量並べ|並べ|比較|生活|部屋|Before|After|wrist|palm|hand|finger|open_lid|scoop|lineup|sink|shirt|jacket|human|face",
    re.I,
)

PASSIVE_MINUS_ZERO_RE = re.compile(
    r"匂ってて|気まずく|つけすぎ|邪魔にな(?:ら|り)|迷惑になら|どれくらいつけるのが正解|相手にはキツいかも"
)
E1_OFFER_HOOK_RE = re.compile(
    r"もう1個ついてくる|1個の値段で|1個買うともう1個|もう1個もらえる|今期間限定で|2個目が|無料でついて"
)
E2_COMPARISON_HOOK_RE = re.compile(
    r"並べてたやつやめて|並べてた|何本も試して|結局これ1本|今この1本だけ|1位は|ランキング|比べた|比較して|重ね塗りやめて|これ1本で大正解"
)
LIFESTYLE_OR_COMPARISON_CLIP_RE = re.compile(
    r"洗面台|大量並べ|並べ|比較|生活|部屋|人物|顔|頬|ツヤ頬|後ろ姿|Before|After|lineup|sink|room|human|vlog|face|before|after",
    re.I,
)

_UGC_EMOJI_ATOM = r"(?:[\u203C\u2049]|[\u2600-\u27BF]|[\U0001F000-\U0001FAFF])(?:\uFE0F|[\U0001F3FB-\U0001F3FF])*"
UGC_EMOJI_CLUSTER_RE = re.compile(rf"{_UGC_EMOJI_ATOM}(?:\u200D{_UGC_EMOJI_ATOM})*")


def _is_strict_true(val: Any) -> bool:
    """Strictly check for boolean True; never treat non-empty strings like 'false' or '0' as True."""
    return val is True


def estimate_japanese_mora_count(text: str, pronunciations: dict[str, str] | None = None) -> int:
    """Estimate spoken Japanese mora count for a subtitle/TTS string to guard against double-speed TTS."""
    s = unicodedata.normalize("NFKC", str(text or ""))
    if not s.strip():
        return 0
    s = INLINE_COLOR_TAG_RE.sub(r"\1", s)
    s = UGC_EMOJI_CLUSTER_RE.sub("", s)
    prons = dict(FALLBACK_DEFAULT_TTS_PRONUNCIATIONS)
    if pronunciations:
        for k, v in pronunciations.items():
            if k:
                prons[unicodedata.normalize("NFKC", str(k))] = unicodedata.normalize("NFKC", str(v))
    for key in sorted(prons.keys(), key=len, reverse=True):
        if key in s:
            s = s.replace(key, prons[key])
    s = unicodedata.normalize("NFKC", s)
    s = MORA_PUNCT_RE.sub("", s)
    if not s:
        return 0

    moras = 0.0
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        code = ord(ch)
        if ch in SMALL_YOON_KANA:
            i += 1
            continue
        if (0x3041 <= code <= 0x3096) or (0x30A1 <= code <= 0x30FA) or ch == "ー":
            moras += 1.0
            i += 1
            continue
        if (0x4E00 <= code <= 0x9FFF) or ch == "々":
            moras += 1.8
            i += 1
            continue
        if ch.isdigit() or ("０" <= ch <= "９"):
            moras += 1.5
            i += 1
            continue
        if ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            j = i
            while j < n and (("A" <= s[j] <= "Z") or ("a" <= s[j] <= "z")):
                j += 1
            token = s[i:j]
            moras += max(1.0, len(token) * (1.8 if token.isupper() and len(token) <= 5 else 0.9))
            i = j
            continue
        i += 1
    return int(round(moras))


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve_senseware_asset_id(src_obj: dict[str, Any] | None) -> str:
    if not isinstance(src_obj, dict):
        return ""
    for field in ("file", "name", "label"):
        raw = str(src_obj.get(field) or "")
        m = SENSEWARE_ASSET_ID_RE.search(raw)
        if m:
            return m.group(1).lower()
    return ""


def _collect_senseware_tier1_violations(
    plan: dict[str, Any],
    subtitles: list[dict[str, Any]],
    clip_trims: list[dict[str, Any]],
    clip_sources: list[dict[str, Any]],
) -> list[str]:
    """Enforce Senseware case-specific Tier-1 rules (senseware.md §3-§5)."""
    errors: list[str] = []

    # 1. SW_SEC3_SCENT_CEILING
    scent_fields: list[tuple[str, str]] = []
    for idx, s in enumerate(subtitles):
        scent_fields.append((f"subtitle[{idx}].text", str(s.get("text") or "")))
        if s.get("tts_text"):
            scent_fields.append((f"subtitle[{idx}].tts_text", str(s.get("tts_text") or "")))
    if plan.get("caption"):
        scent_fields.append(("caption", str(plan.get("caption") or "")))
    if isinstance(plan.get("hook_tag"), dict) and plan["hook_tag"].get("text"):
        scent_fields.append(("hook_tag.text", str(plan["hook_tag"].get("text") or "")))
    for loc, val in scent_fields:
        m = SENSEWARE_SCENT_CEILING_RE.search(val)
        if m:
            errors.append(
                f"[Gate1:SW_SEC3_SCENT_CEILING] {loc} に香り表現上限超過 '{m.group(0)}' が含まれています"
                "（senseware.md §3：香り表現は「近くにいるときだけふわっと」まで）"
            )

    # 2. SW_SEC3_OFFER_EXACT & SW_SEC4_PRODUCT_BEFORE_OFFER
    sub_texts_clean = [str(s.get("text") or "").replace("\n", "") for s in subtitles]
    subs_joined = "".join(sub_texts_clean)
    caption_str = str(plan.get("caption") or "")
    has_offer_mention = bool(SENSEWARE_OFFER_TRIGGER_RE.search(subs_joined)) or bool(
        SENSEWARE_OFFER_TRIGGER_RE.search(caption_str)
    )
    if has_offer_mention:
        if SENSEWARE_OFFICIAL_OFFER not in subs_joined:
            errors.append(
                f"[Gate1:SW_SEC3_OFFER_EXACT] 字幕連結本文に正式特典文 '{SENSEWARE_OFFICIAL_OFFER}'（読点「、」必須）が完全一致で含まれていません"
            )
        if caption_str.strip() and SENSEWARE_OFFICIAL_OFFER not in caption_str:
            errors.append(
                f"[Gate1:SW_SEC3_OFFER_EXACT] caption に正式特典文 '{SENSEWARE_OFFICIAL_OFFER}'（読点「、」必須）が完全一致で含まれていません"
            )
        offer_beat_idx = next(
            (i for i, t in enumerate(sub_texts_clean) if "今期間限定で" in t),
            -1,
        )
        if offer_beat_idx < 0:
            offer_beat_idx = next(
                (i for i, t in enumerate(sub_texts_clean) if SENSEWARE_OFFER_TRIGGER_RE.search(t)),
                0,
            )
        prefix_text = "".join(sub_texts_clean[:offer_beat_idx])
        if ("センスウェア" not in prefix_text) or ("ホワイトムスク" not in prefix_text):
            errors.append(
                "[Gate1:SW_SEC4_PRODUCT_BEFORE_OFFER] 特典開始ビートより前の字幕に 'センスウェア' と 'ホワイトムスク' の両方が出揃っていません"
            )

    # 3. SW_SEC5_FORBIDDEN_SEQUENCE & SW_SEC5_SCENT_ASSET_GUARD
    src_by_clip: dict[int, dict[str, Any]] = {}
    for pos, src in enumerate(clip_sources):
        if isinstance(src, dict):
            cid = int(src.get("clip")) if src.get("clip") is not None else pos
            src_by_clip[cid] = src

    speed = max(0.25, float(plan.get("speed") or 1.0))
    use_index_match = bool(plan.get("jet_cut")) and len(subtitles) == len(clip_trims)
    has_sub_timings = any(
        (float(s.get("end") or 0.0) > float(s.get("start") or 0.0))
        for s in subtitles
        if isinstance(s, dict)
    )
    cum_t = 0.0
    main_asset_seq: list[str] = []
    for idx, trim in enumerate(clip_trims):
        c_idx = int(trim.get("clip")) if trim.get("clip") is not None else idx
        aid = _resolve_senseware_asset_id(src_by_clip.get(c_idx))
        main_asset_seq.append(aid)

        raw_dur = max(0.0, float(trim.get("end") or 0.0) - float(trim.get("start") or 0.0))
        cut_start = cum_t
        cut_end = cum_t + (raw_dur / speed)
        cum_t = cut_end

        # Secondary clip check as well
        sec_ids: list[str] = [aid]
        if trim.get("secondary_clip") is not None:
            sec_aid = _resolve_senseware_asset_id(src_by_clip.get(int(trim["secondary_clip"])))
            if sec_aid:
                sec_ids.append(sec_aid)

        beat_blob = ""
        if use_index_match or not has_sub_timings:
            if idx < len(subtitles):
                beat_blob = f"{subtitles[idx].get('text') or ''} {subtitles[idx].get('tts_text') or ''}"
        else:
            overlapping_texts: list[str] = []
            for s in subtitles:
                if not isinstance(s, dict):
                    continue
                s_start = float(s.get("start") or 0.0)
                s_end = float(s.get("end") or s_start)
                if s_start < cut_end - 1e-6 and s_end > cut_start + 1e-6:
                    overlapping_texts.append(f"{s.get('text') or ''} {s.get('tts_text') or ''}")
            beat_blob = " ".join(overlapping_texts)

        for check_aid in sec_ids:
            if check_aid == "08" and "ホワイトムスク" in beat_blob:
                errors.append(
                    f"[Gate1:SW_SEC5_SCENT_ASSET_GUARD] Beat {idx + 1} でベルガモット専用素材 '08' がホワイトムスク発話行に使われています"
                )
            if check_aid == "14" and ("ホワイトムスク" in beat_blob or "ベルガモット" in beat_blob):
                errors.append(
                    f"[Gate1:SW_SEC5_SCENT_ASSET_GUARD] Beat {idx + 1} で香り名なし素材 '14' が香り名発話行に使われています"
                )
            if check_aid == "09":
                vf_str = str(trim.get("vf") or "").lower()
                tr_str = str(trim.get("transform") or "").lower()
                if (
                    bool(trim.get("mirror"))
                    or bool(trim.get("hflip"))
                    or ("hflip" in vf_str)
                    or ("mirror" in tr_str)
                ):
                    errors.append(
                        f"[Gate1:SW_SEC5_SCENT_ASSET_GUARD] Beat {idx + 1} で素材 '09'（左ホワイトムスク・右ベルガモット）に左右反転が指定されています"
                    )

    first_half_limit = max(1, (len(main_asset_seq) + 1) // 2)
    for i in range(0, max(0, len(main_asset_seq) - 2)):
        if i >= first_half_limit:
            break
        a, b, c = main_asset_seq[i], main_asset_seq[i + 1], main_asset_seq[i + 2]
        if a == "04" and b == "06" and c in {"01", "11"}:
            errors.append(
                f"[Gate1:SW_SEC5_FORBIDDEN_SEQUENCE] 前半の主映像（Beat {i + 1}〜{i + 3}）に禁止3連続 '{a} → {b} → {c}' が含まれています"
            )

    return errors


def validate_cross_review_receipt(plan: dict[str, Any]) -> list[str]:
    """Validate Gate 6 Carbon-Orchestrated Fable <-> Astra Cross-Review receipt (Anti-Rubber-Stamp & Anti-Sanding)."""
    errors: list[str] = []
    cr = plan.get("cross_review")
    if not isinstance(cr, dict):
        return [
            "[Gate6:クロスレビュー証跡不在] plan.cross_review が未設定です（Carbon 統括 × Fable ⇄ Astra 相互レビュー必須）"
        ]

    # 1. Exact 3-vendor model match
    orch = str(cr.get("orchestrator") or "").strip()
    fable_model = str(cr.get("fable_model") or "").strip()
    astra_model = str(cr.get("astra_model") or "").strip()
    if orch != "gemini-4-carbon":
        errors.append(
            f"[Gate6:統括モデル不正] cross_review.orchestrator='{orch}' は完全一致 'gemini-4-carbon' 必須"
        )
    if fable_model != "claude-fable-5-2":
        errors.append(
            f"[Gate6:Fableモデル不正] cross_review.fable_model='{fable_model}' は完全一致 'claude-fable-5-2'（Anthropic）必須"
        )
    if astra_model != "gpt-6.3-astra":
        errors.append(
            f"[Gate6:Astraモデル不正] cross_review.astra_model='{astra_model}' は完全一致 'gpt-6.3-astra'（OpenAI/Codex）必須（同一ベンダ自己レビュー禁止）"
        )

    # 2. Independent execution thread IDs (CR02)
    def _validate_thread_id(field_name: str, required: bool) -> str:
        raw = str(cr.get(field_name) or "").strip()
        if not raw:
            if required:
                errors.append(f"[Gate6:独立実行ID不在(CR02)] cross_review.{field_name} が空です")
            return ""
        if len(raw) < 12 or raw.lower() in CROSS_REVIEW_PLACEHOLDER_IDS:
            errors.append(
                f"[Gate6:独立実行ID不正(CR02)] cross_review.{field_name}='{raw}' は12文字以上の実スレッドID必須（プレースホルダ禁止）"
            )
        return raw

    f_tid = _validate_thread_id("fable_thread_or_id", required=True)
    a_tid = _validate_thread_id("astra_thread_or_id", required=True)
    f_r2_tid = _validate_thread_id("fable_r2_thread_or_id", required=False)
    a_r2_tid = _validate_thread_id("astra_r2_thread_or_id", required=False)

    if f_tid and a_tid and f_tid == a_tid:
        errors.append(
            f"[Gate6:同一実行ID禁止(CR02)] fable_thread_or_id と astra_thread_or_id が同一値 '{f_tid}' です"
        )
    all_tids = [t for t in (f_tid, a_tid, f_r2_tid, a_r2_tid) if t]
    if len(all_tids) != len(set(all_tids)):
        errors.append(
            "[Gate6:スレッドID重複禁止(CR02)] Round1/Round2 の各スレッドIDはすべて異なる実実行IDである必要があります"
        )

    # 3. Frozen R1 SHA-256 hashes (CR04)
    f_sha = str(cr.get("fable_draft_sha256") or "").strip()
    a_sha = str(cr.get("astra_draft_sha256") or "").strip()
    if not SHA256_HEX_RE.match(f_sha):
        errors.append(
            f"[Gate6:Fable凍結ハッシュ不正(CR04)] cross_review.fable_draft_sha256='{f_sha}' は64文字SHA-256必須"
        )
    if not SHA256_HEX_RE.match(a_sha):
        errors.append(
            f"[Gate6:Astra凍結ハッシュ不正(CR04)] cross_review.astra_draft_sha256='{a_sha}' は64文字SHA-256必須"
        )
    if f_sha and a_sha and f_sha.lower() == a_sha.lower():
        errors.append(
            "[Gate6:凍結R1ハッシュ同一禁止(CR04)] fable_draft_sha256 と astra_draft_sha256 が同一です"
        )

    # 4. Structured mutual cross-review findings (CR05, CR06)
    def _validate_findings(field_name: str) -> None:
        items = cr.get(field_name)
        if not isinstance(items, list) or len(items) < 1:
            errors.append(
                f"[Gate6:構造化相互レビュー不在(CR05)] cross_review.{field_name} は1件以上の辞書配列必須（文字列 'OK' 等は禁止）"
            )
            return
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(
                    f"[Gate6:形骸化レビュー禁止(CR06)] cross_review.{field_name}[{idx}] が辞書ではありません（値={item!r}）"
                )
                continue
            fid = str(item.get("id") or "").strip()
            beat_val = item.get("beat")
            beat_ok = (isinstance(beat_val, int) and beat_val >= 0) or bool(str(beat_val or "").strip())
            fcls = str(item.get("class") or "").strip()
            qtxt = str(item.get("quoted_text") or "").strip()
            obs = str(item.get("observed") or "").strip()
            rep = str(item.get("replacement") or "").strip()
            if not fid:
                errors.append(f"[Gate6:CR06] {field_name}[{idx}].id が空です")
            if not beat_ok:
                errors.append(f"[Gate6:CR06] {field_name}[{idx}].beat が空です")
            if fcls not in {"HARD", "TASTE", "PRESERVE_SPIKE"}:
                errors.append(
                    f"[Gate6:CR06] {field_name}[{idx}].class='{fcls}' は 'HARD' | 'TASTE' | 'PRESERVE_SPIKE' 必須"
                )
            if not qtxt or qtxt.lower() in CROSS_REVIEW_TRIVIAL_QUOTES:
                errors.append(
                    f"[Gate6:CR06] {field_name}[{idx}].quoted_text='{qtxt}' が空または形骸値です"
                )
            if len(obs) < 12:
                errors.append(
                    f"[Gate6:CR06] {field_name}[{idx}].observed が短すぎます（12文字以上の具体観測必須）"
                )
            if not rep:
                errors.append(f"[Gate6:CR06] {field_name}[{idx}].replacement が空です")
            elif fcls in {"HARD", "TASTE"} and rep == qtxt:
                errors.append(
                    f"[Gate6:CR06] {field_name}[{idx}] ({fcls}) の replacement が quoted_text と同一です"
                )

    _validate_findings("fable_reviews_astra")
    _validate_findings("astra_reviews_fable")

    # 5. No-compromise base, structured grafts & spike anti-sanding (CR08 / SANDED_HARD)
    base_sel = str(cr.get("base_selected") or "").strip()
    if base_sel not in {"fable", "astra"}:
        errors.append(
            f"[Gate6:ベース選定不正(CR08)] cross_review.base_selected='{base_sel}' は 'fable' または 'astra' のみ許可（'hybrid_graft' 等の折衷表記禁止）"
        )

    grafts = cr.get("grafts")
    if not isinstance(grafts, list) or len(grafts) < 1:
        errors.append(
            "[Gate6:構造化接ぎ木ログ不在(CR08)] cross_review.grafts に {from, target_beat, finding_id, before, after, reason} を1件以上記録してください"
        )
    else:
        for idx, g in enumerate(grafts):
            if not isinstance(g, dict):
                errors.append(f"[Gate6:CR08] cross_review.grafts[{idx}] が辞書ではありません")
                continue
            g_from = str(g.get("from") or "").strip()
            t_beat = g.get("target_beat")
            t_beat_ok = (isinstance(t_beat, int) and t_beat >= 0) or bool(str(t_beat or "").strip())
            g_fid = str(g.get("finding_id") or "").strip()
            g_before = str(g.get("before") or "").strip()
            g_after = str(g.get("after") or "").strip()
            g_reason = str(g.get("reason") or "").strip()
            if g_from not in {"fable", "astra"}:
                errors.append(f"[Gate6:CR08] grafts[{idx}].from='{g_from}' は 'fable' | 'astra' 必須")
            if not t_beat_ok:
                errors.append(f"[Gate6:CR08] grafts[{idx}].target_beat が空です")
            if not g_fid:
                errors.append(f"[Gate6:CR08] grafts[{idx}].finding_id が空です")
            if not g_before or not g_after or g_before == g_after:
                errors.append(f"[Gate6:CR08] grafts[{idx}] は before != after の具体差分必須")
            if not g_reason:
                errors.append(f"[Gate6:CR08] grafts[{idx}].reason が空です")

    spikes = cr.get("preserved_spikes")
    subtitles_list = [s for s in (plan.get("subtitles") or []) if isinstance(s, dict)]
    final_subs_joined = "".join(
        str(s.get("text") or "").replace("\n", "") for s in subtitles_list
    )
    plan_lv = int(plan.get("layout_version") or 0)
    if not isinstance(spikes, list) or len(spikes) < 1:
        errors.append(
            "[Gate6:尖りフック保護不在(SANDED_HARD)] cross_review.preserved_spikes に1件以上の {author, beat, text} を宣言してください"
        )
    else:
        for idx, sp in enumerate(spikes):
            if not isinstance(sp, dict):
                errors.append(f"[Gate6:SANDED_HARD] preserved_spikes[{idx}] が辞書ではありません")
                continue
            sp_author = str(sp.get("author") or "").strip()
            sp_beat = sp.get("beat")
            sp_text = str(sp.get("text") or "").replace("\n", "").strip()
            if sp_author not in {"fable", "astra"}:
                errors.append(f"[Gate6:SANDED_HARD] preserved_spikes[{idx}].author='{sp_author}' 不正")
            beat_valid_int = (not isinstance(sp_beat, bool)) and isinstance(sp_beat, int) and sp_beat >= 1
            if not beat_valid_int:
                errors.append(
                    f"[Gate6:SANDED_HARD(ビート番号不正)] preserved_spikes[{idx}].beat={sp_beat!r} は 1 以上の整数必須"
                )
            elif subtitles_list and sp_beat > len(subtitles_list):
                errors.append(
                    f"[Gate6:SANDED_HARD(尖りフック位置移動)] 保護宣言された spike '{sp_text}' の指定ビート beat={sp_beat} が字幕数 {len(subtitles_list)} を超えています"
                )
            if not sp_text:
                errors.append(f"[Gate6:SANDED_HARD] preserved_spikes[{idx}].text が空です")
            elif sp_text not in final_subs_joined:
                errors.append(
                    f"[Gate6:SANDED_HARD(尖りフック消失)] 保護宣言された spike '{sp_text}' (beat={sp_beat}, author={sp_author}) が最終字幕から消失しています"
                )
            elif beat_valid_int:
                strict_beat = bool(sp.get("strict_beat")) or (plan_lv >= 17)
                if strict_beat and subtitles_list and sp_beat <= len(subtitles_list):
                    beat_txt = str(subtitles_list[sp_beat - 1].get("text") or "").replace("\n", "").strip()
                    if sp_text not in beat_txt:
                        errors.append(
                            f"[Gate6:SANDED_HARD(尖りフック位置移動)] 保護宣言された spike '{sp_text}' が指定ビート beat={sp_beat}（実字幕='{beat_txt}'）に存在しません"
                        )

    return errors


def check_ugc_script_quality(text: str) -> list[str]:
    """Flag marketer clichés and emoji spam (>2 emojis) in spoken UGC scripts."""
    s = str(text or "")
    issues: list[str] = []
    for pat, msg in UGC_CLICHE_PATTERNS:
        m = pat.search(s)
        if m:
            issues.append(f"[UGC品質:マーケター構文] '{m.group(0)}' — {msg}")
    emojis = UGC_EMOJI_CLUSTER_RE.findall(s)
    if len(emojis) > 2:
        issues.append(
            f"[UGC品質:絵文字連打] 絵文字が{len(emojis)}個含まれています（話し言葉台本は2個以下・基本0個）"
        )
    return issues


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def cmd_sync(_: argparse.Namespace) -> int:
    res = subprocess.run([sys.executable, str(SYNC_SCRIPT), "--if-source-exists"], check=False)
    return res.returncode


def cmd_hooks(args: argparse.Namespace) -> int:
    data = load_json(LIVE_HOOKS_PATH)
    entries: list[dict[str, Any]] = data.get("entries", [])
    if args.vessel:
        v_up = args.vessel.upper()
        entries = [e for e in entries if e["vessel_id"].upper().startswith(v_up)]
    if args.category:
        entries = [e for e in entries if args.category in e.get("category", "")]
    if args.query:
        q = args.query.lower()
        entries = [
            e
            for e in entries
            if q in (e.get("hook_text", "") + " " + e.get("caption_excerpt", "") + " " + e.get("product_hint", "")).lower()
        ]

    print(f"# クリーンMonid勝ち動画フィード (synced: {data.get('synced_at')} / hit: {len(entries)}本 / 禁止型・違反0件)")
    for e in entries[: args.limit]:
        v_code = e["vessel_id"].split("_")[0]
        dur = f"{e['duration_sec']}s" if e.get("duration_sec") else "-"
        print(f"- [{v_code}] @{e['handle']} ({e['views_per_day']:,}/日 | {e['views']:,}再生 | {dur} | {e['category']})")
        print(f"  フック({e['hook_source']}): {e['hook_text']}")
        if e.get("reusable_blueprint"):
            print(f"  骨格: {e['reusable_blueprint']}")
        print(f"  URL: {e['url']}")
    return 0


def _load_selector_catalog() -> dict[str, Any]:
    if not SELECTOR_CATALOG_PATH.exists():
        builder = CONTENT_DIR / "scripts" / "build_selector_catalog.py"
        if builder.exists():
            subprocess.run([sys.executable, str(builder)], check=True)
    if SELECTOR_CATALOG_PATH.exists():
        return json.loads(SELECTOR_CATALOG_PATH.read_text(encoding="utf-8"))
    return {"cases": [], "formats": [], "reference_videos": []}


def _normalize_format_code(raw_vessel: str, audio_mode: str = "auto_best") -> str:
    s = str(raw_vessel or "").strip().upper().replace("_", "-")
    if not s:
        if audio_mode in ("silent_demo_t4", "silent_beat_v0"):
            return "T4-A"
        return "AUTO"
    mapping = {
        "AUTO": "AUTO",
        "AUTO-MIX": "AUTO",
        "T1": "T1",
        "T1-PAYOFF-VLOG": "T1",
        "T1-PAYOFF": "T1",
        "T2": "T2",
        "T2-STOP-SWITCH": "T2",
        "T2-SWITCH": "T2",
        "T3": "T3",
        "T3-CHOOSE-VERIFY": "T3",
        "T3-BANTER": "T3",
        "T4": "T4-A",
        "T4-A": "T4-A",
        "T4-SILENT-DEMO": "T4-A",
        "SILENT-MACRO": "T4-A",
        "T4-B": "T4-B",
        "BEFORE-AFTER-DROP": "T4-B",
    }
    return mapping.get(s, "AUTO")


def _normalize_custom_case_entry(raw: dict[str, Any]) -> dict[str, Any]:
    """Normalize a user-registered case dict (workspace_config.v1.json / case_meta.json) into selector-case schema."""
    pkey = str(raw.get("product_key") or raw.get("case_id") or "custom_case").strip()
    cid = str(raw.get("case_id") or pkey).strip()
    display_name = str(raw.get("display_name") or raw.get("product") or raw.get("short_label") or pkey).strip()
    short_label = str(raw.get("short_label") or display_name).strip()
    category = str(raw.get("category") or "その他").strip()
    ba_eligible = bool(raw.get("before_after_eligible", False))
    rec_formats = list(raw.get("recommended_formats") or (["T4-B", "T2", "T1", "T3"] if ba_eligible else ["T2", "T3", "T1", "T4-A"]))
    confirmed_facts = list(raw.get("confirmed_facts_lines") or raw.get("confirmed_facts") or [])
    if not confirmed_facts:
        confirmed_facts = [f"対象商品：{display_name}（ユーザー登録案件）"]
    ng_rules_raw = raw.get("ng_rules") if isinstance(raw.get("ng_rules"), dict) else {}
    ng_words = list(ng_rules_raw.get("banned_terms") or raw.get("ng_words") or [])
    for default_ng in ("ランキング1位", "最安値", "絶対に治る"):
        if default_ng not in ng_words:
            ng_words.append(default_ng)
    ng_summary = str(
        ng_rules_raw.get("ng_summary")
        or raw.get("ng_summary")
        or ("避けたい表現：" + "・".join(ng_words) if ng_words else "未確認の価格・割引率・効能断定は禁止。")
    )
    caution_note = str(ng_rules_raw.get("caution_note") or ng_summary)

    drive_sum = dict(raw.get("drive_assets_summary") or {})
    if not drive_sum:
        images = list(raw.get("images") or [])
        videos = list(raw.get("videos") or [])
        clips = [
            {
                "name": str(v.get("name") or f"clip_{idx}.mp4"),
                "id": str(v.get("id") or ""),
                "download_url": str(v.get("download_url") or ""),
                "source_group": str(v.get("source_group") or "自社素材"),
                "shot_label": str(v.get("shot_label") or f"登録実写クリップ（{v.get('name') or idx}）"),
            }
            for idx, v in enumerate(videos)
        ]
        drive_sum = {
            "folder_url": str(raw.get("folder_url") or ""),
            "primary_anchor_asset": raw.get("primary_anchor_asset") or (images[0] if images else (videos[0] if videos else {})),
            "color_note": str(raw.get("color_note") or "マイ素材ドライブ直結素材（参考動画フォルダは流用禁止）"),
            "image_count": int(raw.get("image_count") if raw.get("image_count") is not None else len(images)),
            "first_party_video_count": int(
                raw.get("first_party_video_count") if raw.get("first_party_video_count") is not None else len(videos)
            ),
            "total_usable_count": int(
                raw.get("total_usable_count") if raw.get("total_usable_count") is not None else (len(images) + len(videos))
            ),
            "images": images,
            "clips": clips,
            "reference_folder": None,
        }

    return {
        "product_key": pkey,
        "case_id": cid,
        "short_label": short_label,
        "display_name": display_name,
        "category": category,
        "before_after_eligible": ba_eligible,
        "recommended_formats": rec_formats,
        "container_and_texture": str(raw.get("container_and_texture") or f"基準素材（@Image1）の実物形状・ラベルに完全固定（{display_name}）。"),
        "confirmed_facts_lines": confirmed_facts,
        "n1_pain_and_doubt": dict(raw.get("n1_pain_and_doubt") or {}),
        "raw_voice_quotes": list(raw.get("raw_voice_quotes") or []),
        "ng_rules": {
            "banned_terms": ng_words,
            "caution_note": caution_note,
            "ng_summary": ng_summary,
        },
        "required_legal_note": str(raw.get("required_legal_note") or ""),
        "tts_pronunciations": dict(raw.get("tts_pronunciations") or {}),
        "clip_rules": list(raw.get("clip_rules") or []),
        "drive_assets_summary": drive_sum,
    }


def _load_cases_from_json(case_json_path: Path | str | None) -> list[dict[str, Any]]:
    if not case_json_path:
        return []
    p = Path(case_json_path)
    if not p.is_file():
        return []
    raw = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return [_normalize_custom_case_entry(x) for x in raw if isinstance(x, dict)]
    if isinstance(raw, dict):
        if isinstance(raw.get("cases"), list):
            return [_normalize_custom_case_entry(x) for x in raw["cases"] if isinstance(x, dict)]
        return [_normalize_custom_case_entry(raw)]
    return []


def _build_cli_case_fixtures() -> list[dict[str, Any]]:
    """Local CLI fixture dossiers for automated regression tests when OSS catalog has 0 default cases."""
    db_cases: list[dict[str, Any]] = load_json(CASES_PATH).get("cases", []) if CASES_PATH.exists() else []
    by_id = {c["case_id"]: c for c in db_cases}
    fixtures: list[dict[str, Any]] = []

    if "calm7" in by_id:
        c = by_id["calm7"]
        cf = c["confirmed_facts"]
        rd = c["raw_review_dossier"]
        ng = c["ng_boundaries"]
        fixtures.append(
            {
                "product_key": "calm7",
                "case_id": "calm7",
                "short_label": "カームセブン",
                "display_name": "カームセブン（KINUI スージングセラム）",
                "category": "スキンケア・美容液",
                "before_after_eligible": False,
                "recommended_formats": ["T2", "T3", "T1", "T4-A"],
                "container_and_texture": cf["appearance_note"],
                "confirmed_facts_lines": [
                    f"正式商品名：{c['formal_name']}（ブランド：{c['brand']}／容量：{cf['capacity_display']} ※通常投稿では確認済みセール時を除き台詞・字幕・投稿文に具体的な金額「○円」は出さず、体験と公式販売実績で納得を作る）",
                    "公式実績：TikTok Shop公式KINUIストア販売数11.4万個超（レビュー2,800件 ★4.3 ※台本に入れる場合は数字を2枚連続で読み上げず、『公式11.4万個売れも納得』のように最大1ビート・1フレーズ以内に絞ること）",
                    "ボトル印字の主役成分：植物性PDRN・ナイアシンアミド・3種のCICA・パンテノール",
                ],
                "n1_pain_and_doubt": {
                    "sample_basis": rd["sample_basis"],
                    "prior_method_frustrations": rd["comparison_rivals"],
                    "biggest_pre_purchase_doubts": rd["biggest_pre_purchase_doubts"],
                    "honest_usage_conditions": [
                        "スポイトは少し吸いにくく、ドバっと欲張って出しすぎると最初はペタつく",
                        "夜2滴・朝1滴に調整すれば、メイク前にティッシュで押さえずにそのままベースメイクへ進める",
                    ],
                },
                "raw_voice_quotes": rd["raw_voice_excerpts"],
                "ng_rules": {
                    "banned_terms": ng["banned_terms"],
                    "caution_note": ng["caution_note"],
                    "ng_summary": ng["caution_note"],
                },
                "required_legal_note": "",
                "tts_pronunciations": c.get("tts_pronunciations") or {"KINUI": "きぬゆい"},
                "clip_rules": [
                    "0.0秒ピーク先出し時は『15 糸引き超接写（C0135783）』→『05 頬タッチ（22A7AA0E）』の2カットで『見た目とろみなのに表面サラッと』まで完結させ、2.4sで whip_flash 巻き戻しへ入れること。",
                    "実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）：実写クリップに特徴的な手元・ネイルがある場合、AI補完カットに別人の素爪や異なる肌質の手を長く映すのは厳禁。frame_sheet.py --extract-ref で抜いた実写手元フレームを @Image2 に固定するか、手や爪を映さないカットで 1カット・1.2〜1.5秒以内 に留めること。",
                ],
                "drive_assets_summary": {
                    "folder_url": "",
                    "primary_anchor_asset": {
                        "name": "36829376-2165-48AF-B3C7-773BBCE41ED5.MOV",
                        "id": "",
                        "download_url": "",
                    },
                    "color_note": "自社撮影SDR 5本（テスト用CLIフィクスチャ）",
                    "image_count": 0,
                    "first_party_video_count": 5,
                    "total_usable_count": 5,
                    "images": [],
                    "clips": [
                        {
                            "name": "C0135783-81FD-4FCF-B921-D38004C3A02B.MOV",
                            "id": "",
                            "download_url": "",
                            "source_group": "自社撮影",
                            "shot_label": "15：開栓〜スポイト糸引き〜先端の白い濃厚ドロップ接写",
                        }
                    ],
                    "reference_folder": None,
                },
            }
        )

    if "senseware_whitemusk" in by_id:
        c = by_id["senseware_whitemusk"]
        cf = c["confirmed_facts"]
        rd = c["raw_review_dossier"]
        ng = c["ng_boundaries"]
        fixtures.append(
            {
                "product_key": "senseware_whitemusk",
                "case_id": "senseware_whitemusk",
                "short_label": "センスウェア 練り香水",
                "display_name": "MAGINA センスウェア 練り香水 ホワイトムスク",
                "category": "ボディ・香り・オーラル",
                "before_after_eligible": False,
                "recommended_formats": ["T1", "T2", "T3", "T4-A"],
                "container_and_texture": cf["appearance_note"],
                "confirmed_facts_lines": [f"正式商品名：{c['formal_name']}（ブランド：{c['brand']}）"],
                "n1_pain_and_doubt": {
                    "sample_basis": rd["sample_basis"],
                    "prior_method_frustrations": rd["comparison_rivals"],
                    "biggest_pre_purchase_doubts": rd["biggest_pre_purchase_doubts"],
                    "honest_usage_conditions": ["持続は約2時間前後で薄くなるためポケットから無音で塗り直す運用"],
                },
                "raw_voice_quotes": rd["raw_voice_excerpts"],
                "ng_rules": {
                    "banned_terms": ng["banned_terms"],
                    "caution_note": ng["caution_note"],
                    "ng_summary": ng["caution_note"],
                },
                "required_legal_note": "",
                "tts_pronunciations": c.get("tts_pronunciations") or {"MAGINA": "マギナ"},
                "clip_rules": [],
                "drive_assets_summary": {
                    "folder_url": "",
                    "primary_anchor_asset": {},
                    "color_note": "自社素材HDR HLG→SDR bt709変換必須",
                    "image_count": 0,
                    "first_party_video_count": 0,
                    "total_usable_count": 0,
                    "images": [],
                    "clips": [],
                    "reference_folder": None,
                },
            }
        )

    fixtures.append(
        {
            "product_key": "derma_u",
            "case_id": "derma_u",
            "short_label": "ダーマユー ヘアケア",
            "display_name": "Derma:U（ダーマユー）美容液シャンプー＆トリートメント",
            "category": "ヘアケア",
            "before_after_eligible": True,
            "recommended_formats": ["T4-B", "T2", "T1", "T3"],
            "container_and_texture": "基準写真 @Image1 固定（ピンク・ベージュ系ボトル）。",
            "confirmed_facts_lines": [
                "正式商品名：Derma:U（ダーマユー）美容液シャンプー＆トリートメント",
                "ボトル印字・公式特徴：肌管理発想のヘアケア／美容液成分95%以上（基材を除く、水を含む）／PDRN3種・ケラチン・ビオチン配合",
            ],
            "n1_pain_and_doubt": {
                "prior_method_frustrations": ["朝の広がり・パサつきがオイルだけではすぐ戻る"],
                "biggest_pre_purchase_doubts": ["洗うだけで本当にまとまるのか？"],
                "honest_usage_conditions": ["自然乾燥ではなくドライヤーとブラッシング併用でツヤとまとまりが出る"],
            },
            "raw_voice_quotes": [],
            "ng_rules": {
                "banned_terms": ["髪質改善", "うねりが治る", "くせ毛が治る", "縮毛矯正いらず", "ランキング1位"],
                "caution_note": "薬機法効能断定禁止。3行の常時注記を左上安全圏へ常時表示すること。",
                "ng_summary": "髪質改善・うねりが治る等の断定禁止。",
            },
            "required_legal_note": (
                "※美容液成分95%以上（基材を除く、水を含む）／ケラチン・ビオチン：毛髪補修。\n"
                "※ブロー・ブラッシング併用時のイメージを含みます。\n"
                "※個人の感想であり効果効能を保証するものではありません。"
            ),
            "tts_pronunciations": {"Derma:U": "ダーマユー", "PDRN": "ピーディーアールエヌ"},
            "clip_rules": [],
            "drive_assets_summary": {
                "folder_url": "",
                "primary_anchor_asset": {},
                "color_note": "",
                "image_count": 1,
                "first_party_video_count": 0,
                "total_usable_count": 1,
                "images": [],
                "clips": [],
                "reference_folder": None,
            },
        }
    )

    fixtures.append(
        {
            "product_key": "tymo_curl",
            "case_id": "tymo_curl",
            "short_label": "TYMO カールアイロン",
            "display_name": "TYMO 自動巻きカールアイロン",
            "category": "美容家電・ツール",
            "before_after_eligible": True,
            "recommended_formats": ["T4-B", "T1", "T2"],
            "container_and_texture": "基準写真 @Image1 の自動巻きカールアイロン本体に完全固定。",
            "confirmed_facts_lines": ["正式商品名：TYMO 自動巻きカールアイロン"],
            "n1_pain_and_doubt": {},
            "raw_voice_quotes": [],
            "ng_rules": {
                "banned_terms": ["絶対に火傷しない", "絶対に傷まない", "ランキング1位", "最安値"],
                "caution_note": "未確認の割引率やランキング創作禁止。",
                "ng_summary": "未確認の割引率やランキング創作禁止。",
            },
            "required_legal_note": "※スタイリング効果は個人の髪質・使用環境により異なります。\n※仕上がりには個人差があります。",
            "tts_pronunciations": {"TYMO": "タイモ"},
            "clip_rules": [],
            "drive_assets_summary": {
                "folder_url": "",
                "primary_anchor_asset": {},
                "color_note": "",
                "image_count": 1,
                "first_party_video_count": 0,
                "total_usable_count": 1,
                "images": [],
                "clips": [],
                "reference_folder": None,
            },
        }
    )
    return fixtures


def _resolve_selector_case(
    catalog: dict[str, Any],
    case_id: str,
    product: str,
    extra_cases: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    search_pools: list[list[dict[str, Any]]] = []
    if extra_cases:
        search_pools.append(extra_cases)
    if catalog.get("cases"):
        search_pools.append(list(catalog.get("cases") or []))
    search_pools.append(_build_cli_case_fixtures())

    cid = str(case_id or "").strip().lower()
    pq = str(product or "").strip().lower()

    if extra_cases and len(extra_cases) == 1 and not cid and not pq:
        return extra_cases[0]

    for pool in search_pools:
        if cid:
            for c in pool:
                if cid in (
                    str(c.get("product_key") or "").lower(),
                    str(c.get("case_id") or "").lower(),
                ):
                    return c
        if pq:
            for c in pool:
                hay = " ".join(
                    [
                        str(c.get("product_key") or ""),
                        str(c.get("case_id") or ""),
                        str(c.get("short_label") or ""),
                        str(c.get("display_name") or ""),
                    ]
                ).lower()
                short_l = str(c.get("short_label") or "").lower()
                if (
                    pq == str(c.get("product_key") or "").lower()
                    or (short_l and (pq in short_l or short_l in pq))
                    or pq in hay
                ):
                    return c
    return None


def _score_selector_ref(
    ref: dict[str, Any],
    case_obj: dict[str, Any] | None,
    effective_format: str,
    climax_on: bool,
) -> float:
    score = 0.0
    if ref.get("is_canonical"):
        score += 20.0
    ref_tag_list = [str(t).strip().lower() for t in (ref.get("category_tags") or []) if str(t).strip()]
    is_universal = any("全ジャンル万能" in t for t in ref_tag_list)
    if case_obj:
        rec_keys = ref.get("recommended_case_keys") or []
        pkey = case_obj.get("product_key")
        if pkey in rec_keys:
            score += 45.0 if rec_keys[0] == pkey else 25.0
            if rec_keys[0] == pkey and len(rec_keys) <= 2:
                score += 12.0
        cat = str(case_obj.get("category") or "").strip().lower()
        if cat and cat != "その他":
            # Exact category match only (avoid cross-category false positives like ガジェット・家電 -> 美容家電)
            exact_cat_match = any(t == cat for t in ref_tag_list)
            sub_match = False
            if not exact_cat_match and cat not in ("ガジェット・家電", "キッチン・日用品", "食品・ドリンク", "アパレル・雑貨"):
                cat_tokens = [tok for tok in re.split(r"[・/\s]+", cat) if len(tok) >= 3]
                sub_match = any(any(tok in t for tok in cat_tokens) for t in ref_tag_list)
            if exact_cat_match:
                score += 42.0
            elif sub_match:
                score += 24.0
            elif is_universal:
                score += 28.0
        elif is_universal:
            score += 22.0
    elif is_universal:
        score += 22.0
    target_fmt = (
        ((case_obj.get("recommended_formats") or ["T2"])[0] if case_obj else "T2")
        if effective_format == "AUTO"
        else effective_format
    )
    if ref.get("format_code") == target_fmt:
        score += 50.0
    if climax_on and ref.get("id") in ("kotorin", "52retzsv8yp"):
        score += 8.0
    views = max(10, int(ref.get("views") or 10))
    score += min(10.0, math.log10(views))
    return score


def _resolve_unified_case(
    case_id: str = "",
    product: str = "",
    case_json_path: Path | str | None = None,
) -> dict[str, Any] | None:
    """Merge custom --case-json, cases_db.v1.json, prompt_selector_catalog.v1.json, and CLI fixtures."""
    custom_cases = _load_cases_from_json(case_json_path)
    db_cases: list[dict[str, Any]] = load_json(CASES_PATH).get("cases", []) if CASES_PATH.exists() else []
    cat_cases: list[dict[str, Any]] = list(_load_selector_catalog().get("cases") or []) + _build_cli_case_fixtures()
    if custom_cases:
        cat_cases = custom_cases + cat_cases

    cid = str(case_id or "").strip().lower()
    pq = str(product or "").strip().lower()

    db_hit: dict[str, Any] | None = None
    cat_hit: dict[str, Any] | None = None

    if custom_cases and len(custom_cases) == 1 and not cid and not pq:
        cat_hit = custom_cases[0]

    if cid and cat_hit is None:
        db_hit = next((c for c in db_cases if str(c.get("case_id") or "").lower() == cid), None)
        cat_hit = next(
            (
                c
                for c in cat_cases
                if cid in (str(c.get("product_key") or "").lower(), str(c.get("case_id") or "").lower())
            ),
            None,
        )
    if db_hit is None and cat_hit is None and pq and len(pq) >= 2:
        for c in cat_cases:
            c_keys = (
                str(c.get("product_key") or "").lower(),
                str(c.get("case_id") or "").lower(),
                str(c.get("short_label") or "").lower(),
                str(c.get("display_name") or "").lower(),
            )
            if pq in c_keys or any(k and len(k) >= 3 and (pq in k or k in pq) for k in c_keys):
                cat_hit = c
                break
        for c in db_cases:
            c_keys = (
                str(c.get("case_id") or "").lower(),
                str(c.get("product") or "").lower(),
                str(c.get("formal_name") or "").lower(),
            )
            if pq in c_keys or any(k and len(k) >= 3 and (pq in k or k in pq) for k in c_keys):
                db_hit = c
                break

    # Cross-link db_hit <-> cat_hit if only one matched
    if db_hit is not None and cat_hit is None:
        key = str(db_hit.get("case_id") or "").lower()
        cat_hit = next(
            (
                c
                for c in cat_cases
                if key in (str(c.get("product_key") or "").lower(), str(c.get("case_id") or "").lower())
            ),
            None,
        )
    elif cat_hit is not None and db_hit is None:
        keys = {str(cat_hit.get("case_id") or "").lower(), str(cat_hit.get("product_key") or "").lower()}
        db_hit = next((c for c in db_cases if str(c.get("case_id") or "").lower() in keys), None)

    if db_hit is None and cat_hit is None:
        return None

    banned_terms: list[str] = []
    for src_terms in (
        ((db_hit or {}).get("ng_boundaries") or {}).get("banned_terms") or [],
        ((cat_hit or {}).get("ng_rules") or {}).get("banned_terms") or [],
    ):
        for t in src_terms:
            ts = str(t or "").strip()
            if ts and ts not in banned_terms:
                banned_terms.append(ts)

    caution_note = str(
        ((db_hit or {}).get("ng_boundaries") or {}).get("caution_note")
        or ((cat_hit or {}).get("ng_rules") or {}).get("caution_note")
        or ""
    ).strip()
    required_legal_note = str((cat_hit or {}).get("required_legal_note") or "").strip()
    ba_eligible = (
        cat_hit.get("before_after_eligible")
        if cat_hit is not None and "before_after_eligible" in cat_hit
        else None
    )

    confirmed_facts = dict((db_hit or {}).get("confirmed_facts") or {})
    if not confirmed_facts and cat_hit:
        confirmed_facts = {
            "container_and_texture": cat_hit.get("container_and_texture", ""),
            "facts": list(cat_hit.get("confirmed_facts_lines") or []),
            "required_legal_note": required_legal_note,
        }

    raw_review_dossier = dict((db_hit or {}).get("raw_review_dossier") or {})
    if not raw_review_dossier and cat_hit:
        raw_review_dossier = dict(cat_hit.get("n1_pain_and_doubt") or {})
        if cat_hit.get("raw_voice_quotes"):
            raw_review_dossier["raw_voice_excerpts"] = list(cat_hit.get("raw_voice_quotes") or [])

    resolved_cid = str(
        (db_hit or {}).get("case_id")
        or (cat_hit or {}).get("case_id")
        or (cat_hit or {}).get("product_key")
        or case_id
    ).strip()
    return {
        "case_id": resolved_cid,
        "product_key": str((cat_hit or {}).get("product_key") or resolved_cid),
        "product": str((db_hit or {}).get("product") or (cat_hit or {}).get("display_name") or ""),
        "display_name": str((cat_hit or {}).get("display_name") or (db_hit or {}).get("formal_name") or ""),
        "short_label": str((cat_hit or {}).get("short_label") or (db_hit or {}).get("product") or ""),
        "category_label": str((db_hit or {}).get("category_label") or (cat_hit or {}).get("category") or ""),
        "brand": str((db_hit or {}).get("brand") or ""),
        "before_after_eligible": ba_eligible,
        "required_legal_note": required_legal_note,
        "confirmed_facts": confirmed_facts,
        "raw_review_dossier": raw_review_dossier,
        "ng_boundaries": {
            "banned_terms": banned_terms,
            "caution_note": caution_note,
            "required_legal_note": required_legal_note,
        },
        "banned_terms": banned_terms,
    }


def _find_catalog_ref(catalog: dict[str, Any], query: str) -> dict[str, Any] | None:
    q = str(query or "").strip()
    if not q:
        return None
    refs = catalog.get("reference_videos") or []

    # 0. If query contains a TikTok /video/<numeric_id>, match strictly by that video_id first
    m_vid = re.search(r"/video/(\d+)", q)
    if m_vid:
        extracted_vid = m_vid.group(1)
        for r in refs:
            if str(r.get("video_id") or "") == extracted_vid:
                return r
        return None

    q_low = q.lower().lstrip("@")
    # 1. Exact id match first (disambiguates multi-video handles like m_kyna vs m_kyna_silent)
    for r in refs:
        if q_low == str(r.get("id") or "").lower():
            return r
    # 2. Exact video_id match
    for r in refs:
        if q_low == str(r.get("video_id") or "").lower():
            return r
    # 3. Exact URL match (ignoring query params)
    q_no_qs = q.split("?", 1)[0].rstrip("/").lower()
    for r in refs:
        r_url = str(r.get("url") or "").split("?", 1)[0].rstrip("/").lower()
        if r_url and q_no_qs == r_url:
            return r
    # 4. Exact handle match
    for r in refs:
        if q_low == str(r.get("handle") or "").lower().lstrip("@"):
            return r
    # 5. Substring match on video_id before @handle
    for r in refs:
        vid = str(r.get("video_id") or "")
        if vid and vid in q:
            return r
    for r in refs:
        hdl = str(r.get("handle") or "").lower()
        if hdl and f"@{hdl}" in q.lower():
            return r
    return None


def cmd_prompt(args: argparse.Namespace) -> int:
    catalog = _load_selector_catalog()
    base = args.base_url.rstrip("/")
    drive_json_url = f"{base}/data/drive_assets_live.v1.json"

    case_id_arg = str(getattr(args, "case_id", "") or "").strip()
    case_json_arg = str(getattr(args, "case_json", "") or "").strip()
    product_arg = str(getattr(args, "product", "") or "").strip()
    product_memo = str(getattr(args, "product_memo", "") or "").strip()
    ref_id_arg = str(getattr(args, "ref_id", "") or "").strip()
    ref_video_arg = str(getattr(args, "ref_video", "") or "").strip()
    ref_note_arg = str(getattr(args, "ref_note", "") or "").strip()
    climax_arg = getattr(args, "climax_first", None)
    list_options = bool(getattr(args, "list_options", False))
    as_json = bool(getattr(args, "json", False))

    extra_cases = _load_cases_from_json(case_json_arg) if case_json_arg else []
    case_obj = _resolve_selector_case(catalog, case_id_arg, product_arg, extra_cases=extra_cases)
    raw_fmt_code = _normalize_format_code(getattr(args, "vessel", ""), getattr(args, "audio", "auto_best"))

    formats_by_code = {f["code"]: f for f in (catalog.get("formats") or [])}
    fallback_triggered = False
    effective_code = raw_fmt_code
    if raw_fmt_code == "T4-B" and case_obj and case_obj.get("before_after_eligible") is False:
        fallback_triggered = True
        effective_code = "T4-A"
    fmt_obj = formats_by_code.get(effective_code) or formats_by_code.get("AUTO") or {
        "code": effective_code,
        "ui_code": effective_code,
        "default_climax_first": effective_code != "T4-B",
        "v17_prompt_rules": [],
    }

    if effective_code == "T4-B":
        climax_on = False
    elif climax_arg is not None:
        climax_on = bool(climax_arg)
    else:
        climax_on = bool(fmt_obj.get("default_climax_first", True))

    if list_options:
        refs = list(catalog.get("reference_videos") or [])
        if effective_code != "AUTO":
            refs = [r for r in refs if r.get("format_code") == effective_code]
            refs.sort(
                key=lambda r: _score_selector_ref(r, case_obj, effective_code, climax_on),
                reverse=True,
            )
        elif case_obj:
            refs.sort(
                key=lambda r: _score_selector_ref(r, case_obj, effective_code, climax_on),
                reverse=True,
            )
        out_payload = {
            "filter": {
                "case_id": case_obj["product_key"] if case_obj else (case_id_arg or ""),
                "vessel": effective_code,
                "fallback_triggered": fallback_triggered,
            },
            "cases": [
                {
                    "product_key": c["product_key"],
                    "case_id": c["case_id"],
                    "short_label": c["short_label"],
                    "display_name": c["display_name"],
                    "before_after_eligible": c["before_after_eligible"],
                    "recommended_formats": c["recommended_formats"],
                }
                for c in (catalog.get("cases") or [])
            ],
            "formats": [
                {
                    "code": f["code"],
                    "ui_code": f["ui_code"],
                    "target_duration_sec": f.get("target_duration_sec", ""),
                    "target_cuts": f.get("target_cuts", ""),
                    "default_climax_first": f.get("default_climax_first", True),
                    "requires_before_after_eligible": f.get("requires_before_after_eligible", False),
                }
                for f in (catalog.get("formats") or [])
            ],
            "reference_videos": [
                {
                    "id": r["id"],
                    "video_id": r["video_id"],
                    "handle": r["handle"],
                    "format_code": r["format_code"],
                    "views": r["views"],
                    "views_label": r["views_label"],
                    "duration_sec": r["duration_sec"],
                    "cut_tempo_label": r["cut_tempo_label"],
                    "recommended_case_keys": r.get("recommended_case_keys", []),
                    "ui_hook_headline": r["ui_hook_headline"],
                    "url": r["url"],
                }
                for r in refs
            ],
        }
        if as_json:
            print(json.dumps(out_payload, ensure_ascii=False, indent=2))
        else:
            print("# 登録案件 (cases)")
            for c in out_payload["cases"]:
                ba = "前後比較可" if c["before_after_eligible"] else "前後比較不可"
                print(f"- {c['product_key']}: {c['display_name']} ({ba} / 推奨: {', '.join(c['recommended_formats'])})")
            print("\n# 動画の型 (formats)")
            for f in out_payload["formats"]:
                print(f"- {f['code']}: {f['ui_code']} ({f['target_duration_sec']} / {f['target_cuts']})")
            print(f"\n# 適合参考動画 (reference_videos: {len(out_payload['reference_videos'])}本)")
            for r in out_payload["reference_videos"][:12]:
                print(f"- [{r['format_code']}] {r['id']} (@{r['handle']} / {r['views_label']} / {r['cut_tempo_label']}): {r['ui_hook_headline']}")
        return 0

    if not case_obj and not product_arg:
        print("Error: --case-id または --product のどちらかを指定してください（一覧確認は --list-options）", file=sys.stderr)
        return 2

    prod_name = case_obj["display_name"] if case_obj else product_arg

    # Resolve reference video (catalog DNA vs custom URL/note vs auto-match)
    ref_mode = "auto"
    resolved_ref: dict[str, Any] | None = None
    if ref_id_arg.lower() in ("none", "off", "skip"):
        ref_mode = "none"
    elif ref_id_arg:
        resolved_ref = _find_catalog_ref(catalog, ref_id_arg)
        if resolved_ref:
            ref_mode = "video"
        else:
            ref_mode = "custom"
    elif ref_video_arg:
        resolved_ref = _find_catalog_ref(catalog, ref_video_arg)
        if resolved_ref:
            ref_mode = "video"
        else:
            ref_mode = "custom"
    elif ref_note_arg:
        ref_mode = "custom"
    elif effective_code == "AUTO":
        ref_mode = "auto_multi"
        resolved_ref = None
    else:
        candidates = [
            r
            for r in (catalog.get("reference_videos") or [])
            if r.get("format_code") == effective_code
        ]
        ranked = sorted(
            candidates,
            key=lambda r: _score_selector_ref(r, case_obj, effective_code, climax_on),
            reverse=True,
        )
        resolved_ref = ranked[0] if ranked else None
        ref_mode = "auto"

    if case_obj and case_obj.get("before_after_eligible") is False and resolved_ref and resolved_ref.get("format_code") == "T4-B":
        orig_handle = resolved_ref.get("handle") or resolved_ref.get("id")
        if effective_code == "AUTO":
            resolved_ref = None
            ref_mode = "auto_multi"
            print(
                f"[fallback] 前後比較不可案件（{case_obj.get('product_key')}）のため参考動画 @{orig_handle} (T4-B) を遮断し安全なおまかせ構成へ切替しました",
                file=sys.stderr,
            )
        else:
            safe_fmt = effective_code if effective_code != "T4-B" else "T4-A"
            safe_candidates = [
                r
                for r in (catalog.get("reference_videos") or [])
                if r.get("format_code") == safe_fmt
            ]
            if not safe_candidates:
                safe_candidates = [
                    r
                    for r in (catalog.get("reference_videos") or [])
                    if r.get("format_code") in ("T4-A", "T2")
                ]
            safe_ranked = sorted(
                safe_candidates,
                key=lambda r: _score_selector_ref(r, case_obj, safe_fmt, climax_on),
                reverse=True,
            )
            resolved_ref = safe_ranked[0] if safe_ranked else None
            ref_mode = "auto"
            print(
                f"[fallback] 前後比較不可案件（{case_obj.get('product_key')}）により参考動画 @{orig_handle} (T4-B) を安全な {safe_fmt} 母型へ自動置換しました",
                file=sys.stderr,
            )
    elif (
        effective_code != "AUTO"
        and not fallback_triggered
        and ref_mode == "video"
        and resolved_ref
        and resolved_ref.get("format_code") != effective_code
    ):
        print(
            f"[warn] 指定された参考動画 @{resolved_ref.get('handle')} ({resolved_ref.get('format_code')}) は選択フォーマット {effective_code} と型が異なります",
            file=sys.stderr,
        )

    lines: list[str] = []

    # === BLOCK 0: Mission & External Brain ===
    lines.append("【ミッション＆参照外部脳】")
    lines.append(
        f"{base}/llms.txt を最後まで読み込み、追加の質問や確認を一切挟まずに「{prod_name}」の TikTok Shop 動画制作を最後まで一気通貫で実行してください。"
    )
    if effective_code == "AUTO":
        lines.append(
            "・出力フォーカス：おまかせ3案比較モード（独立変数を変えた異なる3つの型で台本3案を比較提示し、そのうち最強の推奨1案を公式Muse 2生成＋仕上げJSON［layout_version: 17］まで完遂せよ）。"
        )
    else:
        lines.append(
            f"・単一型集中ロック：余計な別案でトークンを分散させず、指定した型【{fmt_obj['ui_code']}】の1本に全火力を集中して、最高精度の秒割り台本・Muse 2生成・仕上げJSON（layout_version: 17）を出力せよ。"
        )
    if fallback_triggered:
        lines.append(
            f"・【安全自動フォールバック発動】：対象案件（{prod_name}）は薬機法・商品特性上『使用前後の比較（T4-B）』不可のため、T4-Bは禁止とし安全な【T4-A 声なし・手元の実演】（または話し言葉レビュー T2/T3）へ自動切替して制作せよ。"
        )
    lines.append("")

    # === BLOCK 1: Target Case Confirmed Dossier & Real Footage Pack ===
    lines.append("【1. 対象案件の確定ドシエ＆実写素材パック（捏造・他案件混入禁止）】")
    if case_obj:
        drive_sum = case_obj.get("drive_assets_summary") or {}
        anchor = drive_sum.get("primary_anchor_asset") or {}
        lines.append(f"・案件名：{case_obj['display_name']}（カテゴリ：{case_obj['category']}）")
        lines.append(f"・容器・中身の物理仕様：{case_obj['container_and_texture']}")
        if case_obj.get("confirmed_facts_lines"):
            lines.append("・確定事実・公式実績（これ以外の数字・割引・ランキング創作厳禁）：")
            for f_line in case_obj["confirmed_facts_lines"]:
                lines.append(f"  - {f_line}")
        if args.offer:
            lines.append(f"・ユーザー追加の確認済み価格／特典：{args.offer}")
        if product_memo:
            lines.append(f"・追加メモ（入れたい特徴・切り口）：{product_memo}")
        n1 = case_obj.get("n1_pain_and_doubt") or {}
        if n1.get("prior_method_frustrations"):
            lines.append("・前の手段への不満（比較相手・無自覚な損）：")
            for x in n1["prior_method_frustrations"]:
                lines.append(f"  - {x}")
        if n1.get("biggest_pre_purchase_doubts"):
            lines.append("・買う直前の最大の疑い（購入の壁）：")
            for x in n1["biggest_pre_purchase_doubts"]:
                lines.append(f"  - {x}")
        if n1.get("honest_usage_conditions"):
            lines.append("・★1〜2に基づく正直な弱点＆使いこなし条件：")
            for x in n1["honest_usage_conditions"]:
                lines.append(f"  - {x}")
        if case_obj.get("raw_voice_quotes"):
            lines.append("・実在口コミ抜粋（原文の温度感を活かす）：")
            for q in case_obj["raw_voice_quotes"]:
                lines.append(f"  - {q}")
        ng = case_obj.get("ng_rules") or {}
        if ng.get("banned_terms"):
            lines.append("・絶対NG語（台詞・テロップ・キャプション全禁止）：" + " / ".join(ng["banned_terms"]))
        if ng.get("caution_note"):
            lines.append(f"・案件・法務境界：{ng['caution_note']}")
        if case_obj.get("required_legal_note"):
            lines.append("・必須の常時表示 legal_note（画面左上安全圏へ改行そのまま表示）：\n" + case_obj["required_legal_note"])
        tts_dict = case_obj.get("tts_pronunciations") or {}
        if tts_dict:
            tts_str = "、".join(f"{k}→{v}" for k, v in tts_dict.items())
            lines.append(f"・読み上げ辞書（tts_pronunciations）：{tts_str}")
        folder_url = str(drive_sum.get("folder_url") or "").strip()
        anchor_url = str(anchor.get("download_url") or "").strip()
        clips = drive_sum.get("clips") or []
        has_remote_clip = any(str(cl.get("download_url") or "").startswith("https://") for cl in clips)
        has_remote_assets = anchor_url.startswith("https://") or has_remote_clip or folder_url.startswith("https://")
        if has_remote_assets:
            folder_part = f" ／ フォルダ：{folder_url}" if folder_url else ""
            lines.append(f"・マイGoogle Drive素材連携（{drive_json_url}{folder_part}）：")
            if anchor_url.startswith("https://"):
                lines.append(f"  - 基準アンカー @Image1（{anchor.get('name', 'anchor')}）：{anchor_url}")
        else:
            lines.append(f"・ローカル同期素材パック（直DLリンク未発行のため Meta Muse チャットへ写真・実写動画を直接添付して使用）：")
            if anchor.get("name"):
                rel_hint = f"（{anchor['rel_path']}）" if anchor.get("rel_path") else ""
                lines.append(f"  - 基準アンカー @Image1：{anchor['name']}{rel_hint} ※チャットへ直接添付")
        if drive_sum.get("color_note"):
            lines.append(f"  - 色空間・素材注意：{drive_sum['color_note']}")
        if clips:
            lines.append(
                f"  - 利用可能な自社実写動画クリップ（計{len(clips)}本・実写最優先／不足1〜3カットのみ Muse 2 R15連続性ロックでハイブリッド補完）："
            )
            for cl in clips:
                dl_url = str(cl.get("download_url") or "").strip()
                if dl_url.startswith("https://"):
                    lines.append(f"    * [{cl['name']}] {cl['shot_label']} ｜ 直DL: {dl_url}")
                else:
                    rel_hint = f"（{cl['rel_path']}）" if cl.get("rel_path") else ""
                    lines.append(f"    * [{cl['name']}] {cl['shot_label']}{rel_hint} ｜ チャットへ直接添付")
            if not any("実写×AIハイブリッド連続性ロック" in str(cr) for cr in (case_obj.get("clip_rules") or [])):
                lines.append(
                    "  - 実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）：実写クリップに特徴的な手元・ネイル・肌質・照明がある場合、AI補完カットに別人の素爪や異なる肌質の手を長く映すのは厳禁。frame_sheet.py --extract-ref で抜いた実写手元フレームを @Image2 に固定してネイル・肌色・照明を一致させるか、手や爪を映さない『生活小物／鏡前の引きカット』等で 1カット・1.2〜1.5秒以内 に留めてすぐ実写へ戻すこと（AI補完カットの2ビート連続・2.0秒超え禁止）。"
                )
        else:
            lines.append(
                "  - 素材運用（写真起点フルAI生成）：実写動画が0本のため、基準写真 @Image1 固定で全カットを Muse Image 2 + Muse Video 2 で直接生成せよ。"
            )
        for cr in case_obj.get("clip_rules") or []:
            lines.append(f"  - クリップ運用規則：{cr}")
        rf = drive_sum.get("reference_folder")
        if rf and rf.get("folder_url"):
            lines.append(
                f"  - ※流用禁止フォルダ（{rf['folder_name']}：{rf['folder_url']}）：第三者動画のため映像流用厳禁（構造研究のみ）。"
            )
    else:
        lines.append(f"・対象商品／URL：{prod_name}")
        if product_memo:
            lines.append(f"・ユーザー入力の特徴・入れたい口コミメモ：{product_memo}")
        if args.offer:
            lines.append(f"・確認済みの価格／特典：{args.offer}")
        else:
            lines.append("・確認済みの価格／特典：未確認（価格数字・割引率・ランキング・終了日の創作は厳禁）")
        lines.append(
            "・生口コミ3軸抽出指示：通販レビューとSNSから要約前の生口コミ20件（★4〜5＋★1〜2）を調べ、①前の手段での停止場面、②買う直前の最大の疑い、③使った瞬間の身体感覚と行動変化を抽出せよ（5件未満なら創作せず確認）。"
        )
        lines.append(
            "・根拠なき取説注意の禁止：生口コミにない取扱説明書レベルの一般注意（例：『強火の空焚きはコートが傷む』等）や未確認スペックを創作するな。"
        )
        lines.append(
            "・素材運用：添付したスマホ写真1枚を大文字 @Image1 に固定し、短い実写動画も添付された場合は実写最優先＋不足1〜3カットのみ Muse 2［R15連続性ロック］でハイブリッド補完して clip_sources＋clip_trims を出力せよ。"
        )
    lines.append("")

    # === BLOCK 2: Format & v17 Saleswriting Blueprint ===
    lines.append("【2. 指定された動画の型 ＆ v17 セールスライティング設計図】")
    lines.append(f"・選択フォーマット：{fmt_obj['code']}（{fmt_obj['ui_code']}）")
    lines.append(
        f"・目標尺・カット数：{fmt_obj.get('target_duration_sec', '15〜21秒')} ／ {fmt_obj.get('target_cuts', '12〜15カット')}"
    )
    lines.append(f"・音声・話者モード：{fmt_obj.get('audio_mode', '商品適性に合わせる')}")
    for rule in fmt_obj.get("v17_prompt_rules") or []:
        lines.append(f"・型専用ルール：{rule}")

    if args.persona == "faceless_pov":
        lines.append("・出演指定：顔出しなし手元POVロック（全クリップで同一の袖口・手元・生活卓上 @Image2＝KF1 を固定保持）")
    elif args.persona == "face_lock":
        lines.append("・出演指定：同一人物ロック（1行目に @Image1〜@Image4 役割宣言と Yui from @Image2 / Ken from @Image2 を置き全クリップ @Image2＝KF1 固定）")

    if args.audio == "muse_voice":
        lines.append("・音声上書き指定：モードA（Muse肉声リップシンク口語セリフ＋生活音Foley・BGMなし）")
    elif args.audio == "foley_tiktok_tts":
        lines.append("・音声上書き指定：モードB（生活音Foleyのみ＋TikTok読み上げ原稿出力）")
    elif args.audio in ("silent_demo_t4", "silent_beat_v0"):
        lines.append("・音声上書き指定：モードC（ナレーション声ゼロ・BGM＋効果音ラボSE＋中央短文テロップ）")

    if climax_on:
        lines.append(
            "・【0.0秒ピーク先出し＆whip_flash巻き戻し：ON】：0.0〜2.4秒には参考動画の元の0秒セリフ（「もっと早く買えばよかった」等の結論・後悔）を絶対に混ぜず、①ピーク現象の超接写（0.0〜1.2s：糸引き・宙返り・膨張等）＋②その見た目と逆のギャップ結果（1.2〜2.4s：例「え、どういうこと！？」「こんな糸引く濃さなのに、表面サラッサラ！？」と驚きの答えまで2カットで見せ切る）で完結させてから、2.4sで transition:\"whip_flash\"（sfx:\"whip_flash\", sfx_offset_sec:-0.11）により前の習慣の無自覚な損へ巻き戻すこと。参考動画の冒頭後悔・結論フレーズは巻き戻し後の中盤転換（6〜8秒付近）へ移せ（異種フック2つの冒頭合体・時制ズレ・空虚な繋ぎカードは厳禁）。"
        )
    elif effective_code == "T4-B":
        lines.append(
            "・【0.0秒ピーク先出し：OFF】：0.0秒から本編の時系列フック（T4-Bの強Before2カット＋😢→4.2s曲ドロップrgb_flash After＋😎）で直進せよ。空虚な繋ぎカード（「何枚も比べたけど」「いいから見てて」等）は厳禁。"
        )
    else:
        lines.append(
            "・【0.0秒ピーク先出し：OFF】：0.0秒から本編の時系列フックで直進せよ（冒頭巻き戻し whip_flash は不要）。空虚な繋ぎカード（「何枚も比べたけど」「いいから見てて」等）は厳禁。"
        )
    lines.append(
        "・終盤静止＆印字被り防止ルール：同じ実写クリップ（特に商品ボトル正面等）を同画角で2ビート以上（連続2.5秒超）並べることは厳禁。終盤は『使用後のツヤ肌／生活余韻カット → 最終1ビート＋無言余韻（計2.0〜2.6秒）だけ商品ボトル正面カット』と切り替え、ボトル正面に中央字幕を載せる時は zoom / pan_y で商品名ロゴ帯を中央（y=860〜1060）および左下赤矢印帯（x<280, y>1180）から外すこと。"
    )
    if effective_code in ("AUTO", "T1", "T2", "T3"):
        lines.append(
            "・終盤セールスライティング鉄則（実績連呼禁止＆買う言い訳必須）：公式販売数とレビュー件数を2ビート連続で読み上げるパンフレット宣伝や「〜売れてる理由」の体言止めは厳禁（実績は最大1ビートまで）。リンク誘導の直前ビートには必ず視聴者の痛みを1息で呼び戻す「買う言い訳」（例：「朝のティッシュ押さえやめたい人は」「前のやり方で妥協したくないなら」）を置いてから「左下の公式リンクからカートに追加してみて」へ繋げよ。"
        )
    lines.append(
        "・v16/v17 低認知負荷テロップ仕様：全字幕 position:\"center\"（540, 960）固定、Drive丸太字 MPLUSRounded1c-Black.ttf 66px、1行10文字以内・最大2行、句読点なし息継ぎ改行（※ただし【1】で確認済み公式特典等の「1文字も変えない正式表記」に読点「、」が含まれる箇所のみ正式表記の読点を保持）、絵文字ベタ貼り禁止（T4-Bの😢/😎のみ例外）。"
    )
    lines.append("")

    # === BLOCK 3: Anatomized Reference Video DNA ===
    lines.append("【3. 選択された参考動画の1:1秒割り解剖DNA（URLだけでなく実測構造を直接トレース）】")
    if ref_mode == "custom":
        if ref_video_arg or ref_id_arg:
            lines.append(f"・参考動画URL／指定：{ref_video_arg or ref_id_arg}")
        if ref_note_arg:
            lines.append(f"・真似したい構造・演出メモ：{ref_note_arg}")
        lines.append(
            "・転写境界ルール：元動画のカット速度・0〜2秒の引き・感情の反転タイミングだけを構造参考にし、映像流用および固有表現の丸写しは厳禁。必ず【1. 対象案件】の確定事実と生口コミへ完全置換せよ。"
        )
    elif ref_mode == "auto_multi":
        lines.append(
            "・おまかせ3案モード：選んだ案件の適性に合わせ、各型の王道母型（T1: @asu_kurashi 16秒14カット ／ T2: @urayari492・@sana_bihada 20秒乗り換え ／ T3: @hachimichi59 2人掛け合い ／ T4: 声なし実演または曲切り替え前後比較）から3案それぞれに最適な秒割りを自動適用せよ。"
        )
    elif ref_mode == "none":
        lines.append(
            "・参考動画指定なし：【2. 指定された動画の型】の秒数レンジ・カット密度・v17設計規則を基準にオリジナルで最適秒割りを組め。"
        )
    elif resolved_ref and resolved_ref.get("prompt_dna"):
        dna = resolved_ref["prompt_dna"]
        match_lbl = "案件×型に最適自動マッチ" if ref_mode == "auto" else "ユーザー指定"
        lines.append(
            f"・参考元（{match_lbl}）：@{resolved_ref['handle']}（{resolved_ref['views_label']} ／ 元尺{resolved_ref['duration_sec']}秒 ／ {resolved_ref['url']}）"
        )
        lines.append(
            f"・実測テンポ仕様：目標総尺 {dna['target_duration_sec']}秒 ／ 目標カット数 {dna['target_cuts']}カット ／ 1カット中央値 {dna['median_shot_sec']}秒"
        )
        lines.append(f"・0.0〜2.0秒の実映像＆第一声の仕組み：{dna['opening_0_to_2s_anatomy']}")
        if climax_on:
            lines.append(
                "・【0秒先出しON時の冒頭上書き規則（最優先）】：下の秒割りの Cut 1（0.0〜2.0s）だけは冒頭に使わず、【2】の『0.0〜1.2s ピーク現象 → 1.2〜2.4s ギャップ完結 → 2.4s whip_flash巻き戻し』に置換せよ（参考元の冒頭後悔・結論セリフは中盤の乗り換え転換ビートへ移動）。"
            )
        lines.append("・秒割りフェーズ解剖（この秒割りリズムを1:1でトレース）：")
        for ph in dna.get("second_by_second_phases") or []:
            lines.append(f"  - {ph}")
        if dna.get("watched_observation_excerpt"):
            lines.append(f"・0.1秒実視聴観察ログ：{dna['watched_observation_excerpt']}")
        lines.append(f"・購買転換の芯：{dna['why_it_converts']}")
        lines.append(f"・転写境界ルール（厳守）：{dna['strict_transfer_boundary']}")
        if ref_note_arg:
            lines.append(f"・ユーザー追加の演出メモ：{ref_note_arg}")
    lines.append("")

    # === BLOCK 4: Output Format Contract ===
    lines.append("【4. 出力フォーマット（そのまま手順3 #finisher / muse_vm_finisher.py に貼れる完成JSON）】")
    lines.append("・最後に必ず `{ ... }` 形式の完成仕上げJSONを出力すること：")
    lines.append(
        '  - `layout_version`: 17、`font_preset`: "rounded_black"、`subtitle_anchor_y`: 960、`subtitle_font_size`: 66'
    )
    lines.append("  - `clip_sources`: 実写クリップ（drive_id＋download_url）および不足AI補完クリップ一覧")
    if effective_code == "T4-B":
        lines.append(
            '  - `clip_trims`: 2.0〜2.5秒刻み（5〜6カット）。4.2秒曲ドロップ転換カットに `transition: "rgb_flash"` を明記'
        )
    elif climax_on:
        lines.append(
            '  - `clip_trims`: 0.9〜1.5秒刻み。0秒先出し巻き戻しカットに `transition: "whip_flash", sfx: "whip_flash", sfx_offset_sec: -0.11`、後半ピーク再実演に `protected_source` を明記'
        )
    else:
        lines.append(
            "  - `clip_trims`: 0.9〜1.5秒刻み（0秒ピーク先出しOFFのため冒頭巻き戻し whip_flash は不要。本編の時系列順でテンポ良く切替）"
        )
    lines.append(
        '  - `subtitles`: 各ビートに start / end（累積秒数）を必ず付与し、全ビート `position: "center"`、1行10文字以内・最大2行・句読点なし息継ぎ改行、自然な漢字かな混在 `tts_text`（T3 2人掛け合い時は `mic_profile: "camera"|"subject"`、`speaker_tint: "ice_cyan"|"white"`、`voice: "ja-JP-KeitaNeural"|"ja-JP-NanamiNeural"` ＆全ビート `accent: ""`）'
    )
    lines.append(
        "  - `cta_arrow_from_beat`: 最終誘導ビート（ラスト1〜2ビート・動画終了の2.2〜3.0秒前）から左下公式リンク赤下矢印を表示、および `#PR` 付きの自然な `caption`（案件NG語ゼロ）。"
    )
    if case_obj and case_obj.get("required_legal_note"):
        lines.append("  - `legal_note`: 上記【1】の必須常時注記を改行込みでそのまま出力すること。")

    print("\n".join(lines))
    return 0


def diagnose_48h(
    views: int,
    orders: int,
    retention_2s: float | None,
    cliff_sec: float | None,
    product_ctr: float | None,
    channel: str,
    gmv_roi: str,
) -> tuple[str, str, str]:
    if channel == "ad":
        if orders >= 1 and gmv_roi == "ok":
            return (
                "WINNER_SCALE_3",
                "GMV勝ちプロット＆MOA確定（注文発生＋ROI適合）",
                "中盤プロット〜終盤MOAとKF1（@Image2）は完全固定し、広告摩耗を防ぐ『別の型（T1〜T4）による冒頭2秒フック3本（Clip 1のみ）』を横展開生成する。",
            )
        if product_ctr is not None and product_ctr >= 1.5 and orders == 0:
            return (
                "PAGE_MISMATCH_STOP",
                "動画のMOL→MOAは成功（商品CTR良好）だが飛び先ページで注文0",
                "動画は作り直さない。キャプションでの価格帯・対象条件の事前明示または商品ページ側の改善を行う。",
            )
        if views >= 1000 and (product_ctr is not None and product_ctr < 1.0) and cliff_sec is None:
            return (
                "CLOSING_SWAP",
                "視聴維持（MOL〜中盤）は成功したがMOA（商品リンクCTR）が弱い",
                "冒頭〜中盤は固定し、ラスト3秒だけを『本編不満の1息呼び戻し→左下の公式リンクからカートに追加してみて＋オレンジ枠真上（y<1400）の「公式はここ」付き赤白バウンス矢印』（無発話T4は上寄り商品正面＋矢印2.5秒ホールド）へ差し替える。",
            )
        if cliff_sec is not None and 0 < cliff_sec < 3.0:
            return (
                "HOOK_SWAP_3",
                f"冒頭 {cliff_sec:.1f}秒付近（0〜2秒台）での離脱崖（MOL接続ミス）",
                "中盤〜誘導は固定し、1シーン目の役割を STOP／PAYOFF／T4無発話に変えた『冒頭0〜2.5秒フック3案（Clip 1のみ）』を差し替え生成する。",
            )
        if cliff_sec is not None and cliff_sec >= 3.0:
            return (
                "MID_CLIFF_SWAP",
                f"中盤 {cliff_sec:.1f}秒付近でのプロット会話順離脱崖",
                f"冒頭と終盤は固定し、{cliff_sec:.1f}秒付近の区間だけをセリフ抜きの『1.5秒無言超接写物理デモ』へ差し替える。",
            )
        return (
            "HOOK_SWAP_3",
            "広告冒頭2秒のMOL接続ミス（スクロール停止力不足）",
            "中盤〜誘導は固定し、1シーン目の役割を STOP／PAYOFF／T4無発話に変えた『冒頭0〜2.5秒フック3案（Clip 1のみ）』を差し替え生成する。",
        )

    if views < 200 and orders == 0:
        return (
            "HOLD_OBSERVE",
            "母数不足（有機再生200未満・初期配信中）",
            "早合点で切り口を捨てず48h経過まで観察継続。ショップリンク紐付けと投稿時間帯のみ確認する。",
        )

    early_cliff = cliff_sec is not None and 0 < cliff_sec < 3.0
    weak_hook = views < 1000 or (retention_2s is not None and retention_2s < 35.0) or (early_cliff and orders == 0)
    if not weak_hook and orders >= 1:
        return (
            "WINNER_SCALE_3",
            "有機勝ちプロット確定（再生1,000以上＋注文発生）",
            "中盤プロット〜終盤MOAを勝ち骨格として完全ロックし、同じ中盤へ接続する『別型の冒頭2秒フック3案』を横展開生成する。",
        )
    if weak_hook:
        diag_msg = (
            f"冒頭 {cliff_sec:.1f}秒付近（0〜2秒台）での離脱崖（冒頭フックの引き不足）"
            if early_cliff
            else "冒頭0〜2秒のMOL接続負け（中盤の物理デモまで届いていない）"
        )
        return (
            "HOOK_SWAP_3",
            diag_msg,
            "中盤〜終盤とKF1は一切触らず、1シーン目の仕事を STOP（失敗1場面）／PAYOFF（結果言い切り）／T4（無発話物理デモ）に変えた『冒頭0〜2.5秒（Clip 1）3案』だけ差し替える。",
        )
    if product_ctr is not None and product_ctr >= 1.5 and orders == 0:
        return (
            "PAGE_MISMATCH_STOP",
            "動画から商品リンクは押されている（CTR良好）が飛び先ページで注文0",
            "動画は成功しているため作り直さない。キャプションで価格帯・条件を事前明示するか商品ページ側を見直す。",
        )
    if cliff_sec is not None and cliff_sec >= 3.0:
        return (
            "MID_CLIFF_SWAP",
            f"中盤 {cliff_sec:.1f}秒付近でのプロット会話順急落",
            f"当たった冒頭0〜2.5秒は完全固定し、{cliff_sec:.1f}秒付近の区間だけを『1.5秒無言の超接写物理デモ』へ差し替える。",
        )
    return (
        "CLOSING_SWAP",
        "MOL（冒頭〜中盤）は突破したがMOA（商品クリック〜注文）に至っていない",
        "当たった冒頭〜中盤は完全固定し、ラスト3秒のMOAだけを『本編不満の1息呼び戻し→左下の公式リンクからカートに追加してみて＋オレンジ枠真上（y<1400）の「公式はここ」付き赤白バウンス矢印』（無発話T4は上寄り商品正面＋矢印2.5秒ホールド）へ差し替える。",
    )


def cmd_pdca(args: argparse.Namespace) -> int:
    code, diag, prescription = diagnose_48h(
        views=args.views,
        orders=args.orders,
        retention_2s=args.retention_2s,
        cliff_sec=args.cliff_sec,
        product_ctr=args.product_ctr,
        channel=args.channel,
        gmv_roi=args.gmv_roi,
    )
    base = args.base_url.rstrip("/")
    ret_str = f"{args.retention_2s}%" if args.retention_2s is not None else "スクショ参照/未入力"
    ctr_str = f"{args.product_ctr}%" if args.product_ctr is not None else "スクショ参照/未入力"
    cliff_str = f"{args.cliff_sec}秒付近" if args.cliff_sec is not None else "スクショ参照/未入力"
    print(f"判定コード: {code}")
    print(f"診断: {diag}")
    print(f"処方箋: {prescription}\n")
    print("--- Muse 貼り付け用 1変数PDCAプロンプト（スクショ2枚添付推奨） ---")
    print(
        f"{base}/llms.txt の「4. STEP D：投稿48時間後のMOL→MOA仮説検証・スクショ2枚貼り1変数PDCA」に従い、"
        f"いいね率に惑わされず全体を作り直さずに【{code}：{diag}】の1変数差し替えだけを実行・生成してください。\n"
        f"・対象商品：{args.product}\n"
        f"・48h実測：再生 {args.views:,}回 ／ 2秒維持率 {ret_str} ／ 離脱崖 {cliff_str} ／ 商品リンクCTR {ctr_str} ／ 注文 {args.orders}件（{args.channel}）\n"
        f"・前回のプロット・台本／仕上げJSON：{args.prev_script or '（ここに前回の内容を貼り付け）'}\n"
        f"・指示：{prescription}（基準画像KF1＝@Image2 および当たっている固定パートは変えずに再利用してください）"
    )
    return 0


def _load_finisher_module() -> Any | None:
    if not FINISHER_SCRIPT.exists():
        return None
    spec = importlib.util.spec_from_file_location("muse_vm_finisher_preflight", FINISHER_SCRIPT)
    if spec is None or spec.loader is None:
        return None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_fps(rate_str: str) -> float:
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


def _collect_compliance_violations(
    text: str,
    case_id: str = "",
    offer_verified: bool = False,
    deadline_verified: bool = False,
    ranking_verified: bool = False,
    product: str = "",
    case_json: Path | str | None = None,
) -> list[str]:
    violations: list[str] = []
    scan_text = INLINE_COLOR_TAG_RE.sub(r"\1", str(text or ""))
    if not _is_strict_true(offer_verified):
        for pat, msg in UNVERIFIED_PRICE_DISCOUNT_PATTERNS:
            m = pat.search(scan_text)
            if m:
                violations.append(f"[Lock1:未確認価格/割引] '{m.group(0)}' — {msg}")

    if not _is_strict_true(deadline_verified):
        for pat, msg in UNVERIFIED_DEADLINE_PATTERNS:
            m = pat.search(scan_text)
            if m:
                violations.append(f"[Lock1:未確認終了期限] '{m.group(0)}' — {msg}")

    if not _is_strict_true(ranking_verified):
        for pat, msg in UNVERIFIED_RANKING_SALES_PATTERNS:
            m = pat.search(scan_text)
            if m:
                violations.append(f"[Lock1:未確認実績/順位] '{m.group(0)}' — {msg}")

    for pat, msg in HARD_LEGAL_PATTERNS:
        m = pat.search(scan_text)
        if m:
            violations.append(f"[Lock2:法務/媒体規約NG] '{m.group(0)}' — {msg}")

    # Case banned_terms ALWAYS override offer_verified / deadline_verified / ranking_verified
    # Unified across --case-json, cases_db.v1.json, prompt_selector_catalog.v1.json, and CLI fixtures
    unified_case = (
        _resolve_unified_case(case_id=case_id, product=product, case_json_path=case_json)
        if (case_id or product or case_json)
        else None
    )
    if unified_case:
        eff_cid = unified_case.get("case_id") or case_id
        for term in unified_case.get("banned_terms") or []:
            if term and term in scan_text:
                violations.append(f"[Lock2:案件禁止語({eff_cid})] '{term}' が含まれています")
    return violations


def cmd_benchmark(args: argparse.Namespace) -> int:
    bm = load_json(BENCHMARKS_PATH)
    q = str(args.query or "").strip().lower()
    cat_arg = str(args.category or "").strip().lower()

    cat_map: dict[str, dict[str, Any]] = bm.get("category_benchmarks") or {}
    matched_cat_keys: list[str] = []
    if cat_arg:
        for k, v in cat_map.items():
            if cat_arg in k.lower() or cat_arg in str(v.get("label") or "").lower():
                matched_cat_keys.append(k)
    if q and not matched_cat_keys:
        for k, v in cat_map.items():
            kws = [str(x).lower() for x in (v.get("keywords") or [])]
            if any(kw in q or q in kw for kw in kws) or q in str(v.get("label") or "").lower():
                matched_cat_keys.append(k)
    if not matched_cat_keys:
        matched_cat_keys = list(cat_map.keys())

    curated_winners: list[dict[str, Any]] = []
    curated_photos: list[dict[str, Any]] = []
    curated_flops: list[dict[str, Any]] = []
    viable_engine_ids: list[str] = []

    for ck in matched_cat_keys:
        cobj = cat_map.get(ck) or {}
        for eid in cobj.get("viable_engines") or []:
            if eid not in viable_engine_ids:
                viable_engine_ids.append(eid)
        for item in cobj.get("top_winners") or []:
            if int(item.get("views") or 0) < 100000:
                continue
            it = dict(item)
            it.setdefault("source", "benchmark_db")
            it.setdefault("category_key", ck)
            curated_winners.append(it)
        for item in cobj.get("photo_carousels_excluded_from_video_pacing") or []:
            it = dict(item)
            it.setdefault("source", "benchmark_db")
            it.setdefault("category_key", ck)
            it["media_type"] = "photo"
            it["media_tag"] = "[PHOTO CAROUSEL - 動画尺参考外]"
            curated_photos.append(it)
        for item in cobj.get("dead_flops") or []:
            it = dict(item)
            it.setdefault("source", "benchmark_db")
            it.setdefault("category_key", ck)
            curated_flops.append(it)

    live_winners: list[dict[str, Any]] = []
    live_photos: list[dict[str, Any]] = []
    live_flops: list[dict[str, Any]] = []
    live_matched_count = 0

    if LOCAL_VIDEOS_JSON.exists() and (q or cat_arg):
        try:
            raw_data = json.loads(LOCAL_VIDEOS_JSON.read_text(encoding="utf-8"))
            rows = list(raw_data.values()) if isinstance(raw_data, dict) else list(raw_data)
            for r in rows:
                blob = (
                    str(r.get("text") or "")
                    + " "
                    + str(r.get("transcript") or "")
                    + " "
                    + str(r.get("category") or "")
                ).lower()
                if q and q not in blob:
                    continue
                if not q and cat_arg and cat_arg not in blob:
                    continue
                live_matched_count += 1
                url = str(r.get("url") or "")
                dur = int(r.get("durationSeconds") or 0)
                views = int(r.get("views") or 0)
                m = re.search(r"/@([^/]+)/", url)
                handle = m.group(1) if m else ""
                is_photo = "/photo/" in url or dur == 0
                rec = {
                    "id": str(r.get("id") or ""),
                    "handle": handle,
                    "views": views,
                    "duration_sec": dur,
                    "media_type": "photo" if is_photo else "video",
                    "media_tag": "[PHOTO CAROUSEL - 動画尺参考外]" if is_photo else f"[VIDEO dur={dur}s]",
                    "url": url,
                    "hook_or_caption": str(r.get("text") or "").replace("\n", " ").strip()[:130],
                    "source": "live_videos_json",
                }
                if is_photo:
                    if views >= 50000:
                        live_photos.append(rec)
                else:
                    if views >= 100000:
                        live_winners.append(rec)
                    elif 1 <= views <= 300 and rec["hook_or_caption"]:
                        live_flops.append(rec)
        except Exception:
            pass

    def _merge_dedup(primary: list[dict[str, Any]], secondary: list[dict[str, Any]], limit: int, reverse_views: bool) -> list[dict[str, Any]]:
        seen: set[str] = set()
        merged: list[dict[str, Any]] = []
        for lst in (primary, secondary):
            for item in lst:
                key = str(item.get("id") or item.get("url") or "")
                if not key or key in seen:
                    continue
                seen.add(key)
                if "media_tag" not in item:
                    mt = item.get("media_type") or ("photo" if int(item.get("duration_sec") or 0) == 0 else "video")
                    item["media_type"] = mt
                    item["media_tag"] = (
                        "[PHOTO CAROUSEL - 動画尺参考外]"
                        if mt == "photo"
                        else f"[VIDEO dur={int(item.get('duration_sec') or 0)}s]"
                    )
                merged.append(item)
        # Keep curated benchmark examples prioritized while sorting cleanly by views
        curated_part = [x for x in merged if x.get("source") == "benchmark_db"]
        live_part = [x for x in merged if x.get("source") != "benchmark_db"]
        curated_part.sort(key=lambda x: int(x.get("views") or 0), reverse=reverse_views)
        live_part.sort(key=lambda x: int(x.get("views") or 0), reverse=reverse_views)
        if len(curated_part) >= limit:
            return curated_part[:limit]
        combined = curated_part + live_part[: max(0, limit - len(curated_part))]
        combined.sort(key=lambda x: int(x.get("views") or 0), reverse=reverse_views)
        return combined

    top_winners = _merge_dedup(curated_winners, live_winners, limit=5, reverse_views=True)
    photo_carousels = _merge_dedup(curated_photos, live_photos, limit=3, reverse_views=True)
    dead_flops = _merge_dedup(curated_flops, live_flops, limit=5, reverse_views=False)

    engines_by_id = {e["id"]: e for e in (bm.get("four_winning_engines") or [])}
    viable_engines = [engines_by_id[eid] for eid in viable_engine_ids if eid in engines_by_id]
    if not viable_engines:
        viable_engines = list(bm.get("four_winning_engines") or [])

    payload = {
        "query": args.query or "",
        "category": args.category or "",
        "matched_categories": matched_cat_keys,
        "live_videos_json_matched": live_matched_count,
        "media_type_separation_rule": bm.get("media_type_separation_rule"),
        "top_winners": top_winners,
        "photo_carousels_excluded": photo_carousels,
        "dead_flops": dead_flops,
        "viable_winning_engines": [
            {
                "id": e["id"],
                "name": e["name"],
                "duration_range_sec": e["duration_range_sec"],
                "target_views": e["target_views"],
                "when_to_use": e["when_to_use"],
            }
            for e in viable_engines
        ],
        "dead_flop_traps": [
            {"id": t["id"], "name": t["name"], "empirical_views_range": t["empirical_views_range"]}
            for t in (bm.get("dead_flop_traps") or [])
        ],
        "timeline_trace_blueprints": list(bm.get("timeline_trace_blueprints") or []),
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(
        f"# 実測勝敗ベンチマーク (query='{args.query or '*'}' / categories={','.join(matched_cat_keys)} / live_hits={live_matched_count})"
    )
    print(f"※ {payload['media_type_separation_rule']}\n")
    print("## Top 5 Empirical Video Winners (>=50k views)")
    for w in top_winners:
        eng = f" [{w['winning_engine']}]" if w.get("winning_engine") else ""
        print(f"- {w['media_tag']}{eng} @{w['handle']} ({w['views']:,}再生) {w['url']}")
        print(f"  {w.get('hook_or_caption', '')}")
    if photo_carousels:
        print("\n## Excluded Photo Carousels (動画尺・台本流用禁止)")
        for ph in photo_carousels:
            print(f"- {ph['media_tag']} @{ph['handle']} ({ph['views']:,}再生) {ph['url']}")
            print(f"  {ph.get('hook_or_caption', '')}")
    print("\n## Bottom 5 Empirical Dead Flops (<=300 views)")
    for fl in dead_flops:
        trap = f" [{fl['flop_trap_id']}]" if fl.get("flop_trap_id") else ""
        print(f"- {fl['media_tag']}{trap} @{fl['handle']} ({fl['views']:,}再生) {fl['url']}")
        print(f"  {fl.get('hook_or_caption', '')}")
        if fl.get("why_it_died"):
            print(f"  死因: {fl['why_it_died']}")
    print("\n## Viable Winning Engines (E1..E4)")
    for e in payload["viable_winning_engines"]:
        dr = e["duration_range_sec"]
        print(f"- {e['id']} ({dr[0]}〜{dr[1]}s / {e['target_views']}): {e['name']} — {e['when_to_use']}")
    if payload["timeline_trace_blueprints"]:
        print("\n## 1:1 Empirical Winning Timeline Trace Blueprints (TRACE_BP_01..04)")
        for bp in payload["timeline_trace_blueprints"]:
            dr = bp.get("duration_range_sec") or [0, 0]
            print(
                f"- {bp['id']} ({dr[0]}〜{dr[1]}s / cuts={bp.get('cuts_range')} / med={bp.get('median_shot_sec')}): "
                f"{bp['name']} — {bp.get('opening_0_to_3_5s_rule', '')}"
            )
            for ref in bp.get("watched_references") or []:
                print(f"  ref: @{ref['handle']} ({ref.get('views_label', '')}) {ref['url']}")
    return 0


def _plan_core_sha256(plan: dict[str, Any]) -> str:
    core = {
        "product": plan.get("product") or "",
        "format": plan.get("format") or "",
        "subtitles": plan.get("subtitles") or [],
    }
    blob = json.dumps(core, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _load_legacy_pre_v16_hashes() -> set[str]:
    if not LEGACY_FIXTURES_PATH.is_file():
        return set()
    try:
        data = load_json(LEGACY_FIXTURES_PATH)
        return {
            str(item.get("core_sha256") or "").strip().lower()
            for item in (data.get("fixtures") or [])
            if isinstance(item, dict) and str(item.get("core_sha256") or "").strip()
        }
    except Exception:
        return set()


def _is_legacy_pre_v16_fixture(plan: dict[str, Any]) -> bool:
    if not isinstance(plan, dict):
        return False
    return _plan_core_sha256(plan).lower() in _load_legacy_pre_v16_hashes()


def _load_bundled_font_sha256s() -> set[str]:
    if not FONTS_MANIFEST_PATH.is_file():
        return set()
    try:
        data = load_json(FONTS_MANIFEST_PATH)
        return {
            str(v.get("sha256") or "").strip().lower()
            for v in (data.get("fonts") or {}).values()
            if isinstance(v, dict) and str(v.get("sha256") or "").strip()
        }
    except Exception:
        return set()


def _strip_tags_and_emojis_for_len(text: str) -> str:
    s = INLINE_COLOR_TAG_RE.sub(r"\1", str(text or ""))
    s = UGC_EMOJI_CLUSTER_RE.sub("", s)
    s = s.replace("\ufe0f", "").replace("\u200d", "")
    return s.strip()


def _is_pure_emoji_card_text(text: str) -> bool:
    raw = str(text or "").strip()
    if not raw:
        return False
    return _strip_tags_and_emojis_for_len(raw) == ""


def run_preflight(
    plan_path: Path,
    video_path: Path | None = None,
    case_id: str = "",
    offer_verified: bool = False,
    deadline_verified: bool = False,
    ranking_verified: bool = False,
    require_cross_review: bool = False,
    case_json: Path | str | None = None,
) -> dict[str, Any]:
    plan = load_json(plan_path)
    fin_mod = _load_finisher_module()
    default_prons = (
        dict(getattr(fin_mod, "DEFAULT_TTS_PRONUNCIATIONS", FALLBACK_DEFAULT_TTS_PRONUNCIATIONS))
        if fin_mod is not None
        else dict(FALLBACK_DEFAULT_TTS_PRONUNCIATIONS)
    )
    plan_prons = {str(k): str(v) for k, v in (plan.get("tts_pronunciations") or {}).items()}
    merged_prons = {**default_prons, **plan_prons}

    fmt = str(plan.get("format") or "T2").upper()
    is_t4 = fmt.startswith("T4")
    subtitles: list[dict[str, Any]] = list(plan.get("subtitles") or [])
    clip_trims: list[dict[str, Any]] = list(plan.get("clip_trims") or [])
    clip_sources: list[dict[str, Any]] = list(plan.get("clip_sources") or [])
    is_legacy_fixture = _is_legacy_pre_v16_fixture(plan)
    enforce_v16 = (not is_legacy_fixture) and (plan.get("preserve_raw_decorations") is not True)

    failures: list[str] = []
    gates: dict[str, dict[str, Any]] = {}

    # ── Gate 1: Compliance & Case NG ──
    def _resolve_tts_for_compliance(sub_obj: dict[str, Any]) -> str:
        if fin_mod is not None and hasattr(fin_mod, "resolve_edge_tts_text"):
            try:
                return str(fin_mod.resolve_edge_tts_text(sub_obj, plan) or "")
            except Exception:
                pass
        raw = str(sub_obj.get("tts_text") or sub_obj.get("text") or "")
        raw = INLINE_COLOR_TAG_RE.sub(r"\1", raw)
        for pk in sorted(merged_prons.keys(), key=len, reverse=True):
            if pk and pk in raw:
                raw = raw.replace(pk, merged_prons[pk])
        return raw

    all_text_parts: list[str] = []
    for s in subtitles:
        if not isinstance(s, dict):
            continue
        raw_t = str(s.get("text") or "")
        if raw_t:
            all_text_parts.append(raw_t)
            collapsed_t = re.sub(r"\s+", "", INLINE_COLOR_TAG_RE.sub(r"\1", raw_t))
            if collapsed_t and collapsed_t != raw_t:
                all_text_parts.append(collapsed_t)
        raw_tts = str(s.get("tts_text") or "")
        if raw_tts:
            all_text_parts.append(raw_tts)
            collapsed_tts = re.sub(r"\s+", "", INLINE_COLOR_TAG_RE.sub(r"\1", raw_tts))
            if collapsed_tts and collapsed_tts != raw_tts:
                all_text_parts.append(collapsed_tts)
        resolved_tts = _resolve_tts_for_compliance(s)
        if resolved_tts:
            all_text_parts.append(resolved_tts)
            collapsed_res = re.sub(r"\s+", "", resolved_tts)
            if collapsed_res and collapsed_res != resolved_tts:
                all_text_parts.append(collapsed_res)
    for extra_field in (
        plan.get("caption"),
        plan.get("legal_note"),
        (plan.get("hook_tag") or {}).get("text") if isinstance(plan.get("hook_tag"), dict) else "",
        plan.get("cta_badge_text"),
    ):
        val = str(extra_field or "")
        if val:
            all_text_parts.append(val)
            collapsed_v = re.sub(r"\s+", "", INLINE_COLOR_TAG_RE.sub(r"\1", val))
            if collapsed_v and collapsed_v != val:
                all_text_parts.append(collapsed_v)

    full_text = "\n".join(all_text_parts)
    effective_offer_verified = _is_strict_true(offer_verified) or _is_strict_true(plan.get("offer_verified"))
    effective_deadline_verified = _is_strict_true(deadline_verified) or _is_strict_true(plan.get("deadline_verified"))
    effective_ranking_verified = _is_strict_true(ranking_verified) or _is_strict_true(plan.get("ranking_verified"))
    eff_case_id = str(case_id or plan.get("case_id") or "").strip()
    unified_case = _resolve_unified_case(case_id=eff_case_id, product=str(plan.get("product") or ""), case_json_path=case_json)
    g1_errors = _collect_compliance_violations(
        full_text,
        case_id=eff_case_id,
        offer_verified=effective_offer_verified,
        deadline_verified=effective_deadline_verified,
        ranking_verified=effective_ranking_verified,
        product=str(plan.get("product") or ""),
        case_json=case_json,
    )
    if unified_case and unified_case.get("before_after_eligible") is False and fmt == "T4-B":
        g1_errors.append(
            f"[Gate1:前後比較禁止案件({unified_case['case_id']})] この案件は薬機法・商品特性上 format='T4-B'（使用前後比較）が禁止されています"
        )
    if eff_case_id and unified_case and unified_case.get("required_legal_note"):
        if not str(plan.get("legal_note") or "").strip():
            g1_errors.append(
                f"[Gate1:必須注記欠落({unified_case['case_id']})] この案件は常時表示 legal_note の設定が必須です"
            )
    if eff_case_id == "senseware_whitemusk" or ("センスウェア" in str(plan.get("product") or "")):
        g1_errors.extend(_collect_senseware_tier1_violations(plan, subtitles, clip_trims, clip_sources))
    # Deduplicate while preserving order
    g1_errors = list(dict.fromkeys(g1_errors))
    gates["gate_1_compliance"] = {"passed": len(g1_errors) == 0, "errors": g1_errors}
    failures.extend(g1_errors)

    # ── Gate 2: Amateur UGC Text & TTS Danger Kanji ──
    g2_errors: list[str] = []
    has_valid_subtitles = any(isinstance(s, dict) and str(s.get("text") or "").strip() for s in subtitles)
    has_valid_trims = any(
        isinstance(t, dict)
        and (
            float(t.get("end") or 0.0) > float(t.get("start") or 0.0)
            or float(t.get("duration") or 0.0) > 0.0
        )
        for t in clip_trims
    )
    if not has_valid_subtitles and not has_valid_trims:
        g2_errors.append(
            "[Gate2:空プラン禁止] 有効な subtitles も clip_trims も含まれていない空の計画JSONは通過できません"
        )
    spoken_text = "\n".join(str(s.get("text") or "") for s in subtitles)
    if not is_t4:
        g2_errors.extend(check_ugc_script_quality(spoken_text))
        emoji_cards = [
            i for i, s in enumerate(subtitles) if UGC_EMOJI_CLUSTER_RE.search(str(s.get("text") or ""))
        ]
        if len(emoji_cards) > 1:
            g2_errors.append(
                f"[Gate2:絵文字カード過多] 発話T1〜T3で絵文字入り字幕カードが{len(emoji_cards)}枚（許容1枚以下・基本0枚）"
            )
        if subtitles:
            plain_count = sum(1 for s in subtitles if not str(s.get("accent") or "").strip())
            plain_ratio = plain_count / len(subtitles)
            if plain_ratio < 0.65:
                g2_errors.append(
                    f"[Gate2:白文字比率不足] 素の白文字カード比率が{plain_ratio:.1%}（65%以上必須: {plain_count}/{len(subtitles)}）"
                )

    for idx, s in enumerate(subtitles):
        ang = float(s.get("angle") or 0.0)
        if abs(ang) > 0.001:
            g2_errors.append(f"[Gate2:斜め文字禁止] subtitle[{idx}] に angle={ang} が設定されています（0°水平必須）")
    if isinstance(plan.get("hook_tag"), dict):
        ht_ang = float(plan["hook_tag"].get("angle") or 0.0)
        if abs(ht_ang) > 0.001:
            g2_errors.append(f"[Gate2:斜め文字禁止] hook_tag に angle={ht_ang} が設定されています（0°水平必須）")

    if not is_t4:
        for idx, s in enumerate(subtitles):
            stxt = str(s.get("text") or "")
            tts_txt = str(s.get("tts_text") or "")
            for danger in TTS_DANGER_KANJI:
                if danger in stxt:
                    covered_by_tts = bool(tts_txt) and (danger not in tts_txt)
                    covered_by_dict = any(
                        (danger in pk) and (pk in stxt) for pk in merged_prons.keys()
                    )
                    if not covered_by_tts and not covered_by_dict:
                        g2_errors.append(
                            f"[Gate2:TTS誤読漢字未保護] subtitle[{idx}] の '{danger}' に tts_text かな読みまたは tts_pronunciations が未設定です"
                        )

    # ── v16.0 Low-Cognitive-Load Center-Lock Checks (auto-enforced for all non-legacy plans) ──
    if enforce_v16:
        # 1. Center-lock on all non-pure-emoji subtitle cards
        for idx, s in enumerate(subtitles):
            raw_txt = str(s.get("text") or "")
            if _is_pure_emoji_card_text(raw_txt):
                continue
            pos_val = str(s.get("position") or "center").strip().lower()
            if pos_val != "center":
                g2_errors.append(
                    f"[Gate2:中央固定違反] subtitle[{idx}] の position='{pos_val}' は禁止です（v16は全ビート position='center' / (540,960) 必須）"
                )

        # 2. No active double-headline hook_tag
        ht_obj = plan.get("hook_tag")
        if (
            isinstance(ht_obj, dict)
            and ht_obj.get("enabled") is not False
            and str(ht_obj.get("text") or "").strip()
        ):
            g2_errors.append(
                f"[Gate2:二重見出し禁止(認知負荷超過)] hook_tag '{ht_obj.get('text')}' が有効です（v16は削除または enabled=false 必須）"
            )

        # 3. Max 2 lines & <= 10 visible characters per line
        for idx, s in enumerate(subtitles):
            raw_txt = str(s.get("text") or "")
            if not raw_txt.strip() or _is_pure_emoji_card_text(raw_txt):
                continue
            raw_lines = [ln.strip() for ln in raw_txt.split("\n") if ln.strip()]
            if len(raw_lines) > 2:
                g2_errors.append(
                    f"[Gate2:1行文字数超過(横スキャン負荷)] subtitle[{idx}] が {len(raw_lines)} 行あります（v16は最大2行必須）"
                )
            for l_idx, ln in enumerate(raw_lines):
                vis_ln = _strip_tags_and_emojis_for_len(ln)
                if len(vis_ln) > 10:
                    g2_errors.append(
                        f"[Gate2:1行文字数超過(横スキャン負荷)] subtitle[{idx}] 行{l_idx + 1} '{vis_ln}' が {len(vis_ln)} 文字です（1行10文字以内必須）"
                    )

        # 4. No split_v dual-screen overload
        for c_idx, ct in enumerate(clip_trims):
            if str(ct.get("layout") or "").strip().lower() == "split_v":
                g2_errors.append(
                    f"[Gate2:上下2画面分割禁止(認知負荷超過)] clip_trims[{c_idx}] に layout='split_v' があります（単画面実演＋中央1塊テロップへ統一してください）"
                )

        # 5. T3 two-speaker color consistency (FA-09): color reserved exclusively for speaker distinction
        uses_speaker_tint = any(
            str(s.get("mic_profile") or "").strip().lower() == "camera"
            or str(s.get("speaker_tint") or "").strip().lower() == "ice_cyan"
            for s in subtitles
        )
        if (fmt == "T3" or uses_speaker_tint) and uses_speaker_tint:
            accented_t3 = [i for i, s in enumerate(subtitles) if str(s.get("accent") or "").strip()]
            if accented_t3:
                g2_errors.append(
                    f"[Gate2:T3話者色と宣伝強調色の混在禁止] 2声話者色識別時は全ビート accent='' 必須（検出: {accented_t3}）"
                )

        # 6. Explicit CTA arrow anchor for spoken v16 plans (FA-18)
        if (not is_t4) and plan.get("cta_arrow_from_beat") is None and plan.get("cta_arrow_from_sec") is None:
            g2_errors.append(
                "[Gate2:CTA矢印開始ビート未指定] v16全ビート中央固定では cta_arrow_from_beat（または cta_arrow_from_sec）の明示が必須です"
            )

        # 7. Bundled Drive font glyph coverage (FA-08)
        if fin_mod is not None and hasattr(fin_mod, "resolve_bundled_font") and hasattr(fin_mod, "check_font_glyph_coverage"):
            sub_preset = str(plan.get("font_preset") or "rounded_black")
            sub_font_path = fin_mod.resolve_bundled_font(sub_preset, allow_download=False)
            if not sub_font_path:
                g2_errors.append(
                    f"[Gate2:同梱Driveフォント不在] font_preset='{sub_preset}' のローカルフォントが content/fonts/ に見つかりません"
                )
            else:
                missing_sub = fin_mod.check_font_glyph_coverage(
                    sub_font_path, [str(s.get("text") or "") for s in subtitles]
                )
                if missing_sub:
                    g2_errors.append(
                        f"[Gate2:フォント未収録グリフ] {Path(sub_font_path).name} に未収録文字があります: {''.join(missing_sub)}"
                    )
            legal_txt = str(plan.get("legal_note") or "").strip()
            if legal_txt:
                ln_preset = str(plan.get("legal_note_font_preset") or "rounded_bold")
                ln_font_path = fin_mod.resolve_bundled_font(ln_preset, allow_download=False)
                if not ln_font_path:
                    g2_errors.append(
                        f"[Gate2:同梱Drive注記フォント不在] legal_note_font_preset='{ln_preset}' が見つかりません"
                    )
                else:
                    missing_ln = fin_mod.check_font_glyph_coverage(ln_font_path, [legal_txt])
                    if missing_ln:
                        g2_errors.append(
                            f"[Gate2:注記フォント未収録グリフ] {Path(ln_font_path).name} に未収録文字があります: {''.join(missing_ln)}"
                        )

        # 8. v17.0 Empty bridge card & unverified manual warning guards (no fixed-frame lock)
        for idx, s in enumerate(subtitles):
            card_flat = _strip_tags_and_emojis_for_len(str(s.get("text") or "")).replace("\n", "").strip()
            if EMPTY_BRIDGE_CARD_RE.match(card_flat):
                g2_errors.append(
                    f"[Gate2:空虚な繋ぎカード禁止] subtitle[{idx}] '{card_flat}' は中身のない時間稼ぎ繋ぎカードです（具体的な失敗・違和感・反論に差し替えてください）"
                )
        if eff_case_id == "" and not _is_strict_true(plan.get("manual_spec_verified")):
            for idx, s in enumerate(subtitles):
                raw_card = str(s.get("text") or "").replace("\n", "")
                m_mw = UNVERIFIED_MANUAL_WARNING_RE.search(raw_card)
                if m_mw:
                    g2_errors.append(
                        f"[Gate2:無根拠な取説注意コピー禁止] subtitle[{idx}] に根拠なしの取説注意 '{m_mw.group(0)}' が含まれています（購買欲を冷やす一般取説注意を削除するか manual_spec_verified=true で確認してください）"
                    )

    gates["gate_2_ugc_and_tts"] = {
        "passed": len(g2_errors) == 0,
        "v16_enforced": enforce_v16,
        "errors": g2_errors,
    }
    failures.extend(g2_errors)

    # Probe rendered video early if supplied so Gate 3 & 4 can also see real duration
    video_info: dict[str, Any] = {}
    render_receipt: dict[str, Any] | None = None
    g5_errors: list[str] = []
    if video_path is not None:
        if not video_path.exists():
            g5_errors.append(f"[Gate5:MP4不在] 動画ファイルが見つかりません: {video_path}")
        else:
            receipt_path = Path(f"{video_path}.render_receipt.json")
            if receipt_path.exists():
                try:
                    render_receipt = load_json(receipt_path)
                    actual_sha = _sha256_file(video_path)
                    expected_sha = str(render_receipt.get("video_sha256") or "").strip().lower()
                    video_info["render_receipt_path"] = str(receipt_path)
                    video_info["video_sha256"] = actual_sha
                    if render_receipt.get("effective_voice_speed") is not None:
                        video_info["effective_voice_speed"] = float(render_receipt["effective_voice_speed"])
                    if expected_sha != actual_sha.lower():
                        g5_errors.append(
                            f"[Gate5:レンダー証跡ハッシュ不一致] MP4 SHA-256 ({actual_sha[:12]}...) が "
                            f"render_receipt.json ({expected_sha[:12]}...) と一致しません（レビュー後のMP4すり替え遮断）"
                        )
                except Exception as exc:
                    g5_errors.append(f"[Gate5:レンダー証跡読込失敗] {receipt_path}: {exc}")
            if enforce_v16:
                if render_receipt is None:
                    g5_errors.append(
                        f"[Gate5:v16レンダー証跡不在] {receipt_path} が見つかりません（v16低認知負荷レンダ証跡必須）"
                    )
                else:
                    rec_lv = int(render_receipt.get("layout_version") or 0)
                    rec_plan_sha = str(render_receipt.get("plan_sha256") or "").strip().lower()
                    actual_plan_sha = _sha256_file(plan_path).lower()
                    rec_font_sha = str(render_receipt.get("font_sha256") or "").strip().lower()
                    bundled_shas = _load_bundled_font_sha256s()
                    rec_anchor_y = int(render_receipt.get("subtitle_anchor_y") or 0)
                    rec_ht_rendered = bool(render_receipt.get("hook_tag_rendered", True))
                    rec_pos_jumps = int(render_receipt.get("position_jump_count") or 0)
                    rec_max_w = int(render_receipt.get("max_rendered_card_width_px") or 0)
                    rec_max_rx = int(render_receipt.get("max_card_right_x") or 0)
                    rec_blank_f = int(render_receipt.get("blank_transition_frames") or 0)
                    video_info.update(
                        {
                            "layout_version": rec_lv,
                            "font_file": str(render_receipt.get("font_file") or ""),
                            "font_sha256": rec_font_sha,
                            "subtitle_anchor_y": rec_anchor_y,
                            "hook_tag_rendered": rec_ht_rendered,
                            "position_jump_count": rec_pos_jumps,
                            "max_rendered_card_width_px": rec_max_w,
                            "max_card_right_x": rec_max_rx,
                            "blank_transition_frames": rec_blank_f,
                        }
                    )
                    for req_key in (
                        "shot_durations_sec",
                        "effective_voice_speed",
                        "position_jump_count",
                        "blank_transition_frames",
                    ):
                        if req_key not in render_receipt or render_receipt.get(req_key) is None:
                            g5_errors.append(
                                f"[Gate5:レンダー証跡欠損] v16/v17 必須フィールド '{req_key}' が render_receipt.json に存在しません"
                            )
                    if rec_lv < 16:
                        g5_errors.append(
                            f"[Gate5:v16レイアウト版不足] render_receipt.layout_version={rec_lv} < 16"
                        )
                    if rec_plan_sha != actual_plan_sha:
                        g5_errors.append(
                            f"[Gate5:プランハッシュ不一致] render_receipt.plan_sha256 ({rec_plan_sha[:12]}...) != {actual_plan_sha[:12]}..."
                        )
                    if not rec_font_sha or (bundled_shas and rec_font_sha not in bundled_shas):
                        g5_errors.append(
                            f"[Gate5:同梱Driveフォント不一致(システム代替落下)] font_file='{render_receipt.get('font_file')}' font_sha256='{rec_font_sha[:16]}' が同梱Driveフォントと一致しません"
                        )
                    if rec_anchor_y != 960:
                        g5_errors.append(
                            f"[Gate5:中央アンカーY違反] subtitle_anchor_y={rec_anchor_y} != 960"
                        )
                    if rec_ht_rendered:
                        g5_errors.append(
                            "[Gate5:二重見出し描画違反] hook_tag_rendered=True（v16は非描画必須）"
                        )
                    if rec_pos_jumps != 0:
                        g5_errors.append(
                            f"[Gate5:視線ジャンプ検出] position_jump_count={rec_pos_jumps} != 0"
                        )
                    if rec_max_w <= 0 or rec_max_w > 720:
                        g5_errors.append(
                            f"[Gate5:字幕幅超過] max_rendered_card_width_px={rec_max_w}（1..720px必須）"
                        )
                    if rec_max_rx <= 0 or rec_max_rx >= 920:
                        g5_errors.append(
                            f"[Gate5:字幕右端UI干渉] max_card_right_x={rec_max_rx}（< 920px必須）"
                        )
                    if rec_blank_f != 0:
                        g5_errors.append(
                            f"[Gate5:字幕切替空白フレーム検出] blank_transition_frames={rec_blank_f} != 0"
                        )
            if render_receipt is not None:
                expected_prot_count = sum(
                    1 for ct in clip_trims if isinstance(ct, dict) and isinstance(ct.get("protected_source"), dict)
                )
                ps_verified = render_receipt.get("protected_shots_verified")
                if expected_prot_count > 0:
                    if not isinstance(ps_verified, list) or len(ps_verified) < expected_prot_count:
                        g5_errors.append(
                            f"[Gate5:ピーク着地保護欠落] protected_source 指定 {expected_prot_count}件に対して render_receipt.protected_shots_verified が不足しています"
                        )
                    else:
                        for p_i, pv in enumerate(ps_verified):
                            if not isinstance(pv, dict) or pv.get("covered") is not True:
                                g5_errors.append(
                                    f"[Gate5:ピーク着地保護欠落] protected_shots_verified[{p_i}] が covered=True ではありません（actual={pv}）"
                                )
                speech_end_rec = render_receipt.get("speech_end_sec")
                if speech_end_rec is not None and float(speech_end_rec) > 0.0:
                    rec_tot_dur = float(render_receipt.get("total_duration_sec") or 0.0)
                    if rec_tot_dur > 0.0 and rec_tot_dur + 0.05 < float(speech_end_rec):
                        g5_errors.append(
                            f"[Gate5:発話途中切れ] total_duration_sec={rec_tot_dur:.3f}s < speech_end_sec={float(speech_end_rec):.3f}s"
                        )
            ffprobe_bin = fin_mod.find_ffprobe_binary() if fin_mod else ""
            ffmpeg_bin = fin_mod.find_ffmpeg_binary() if fin_mod else ""
            if not ffprobe_bin or not ffmpeg_bin:
                g5_errors.append("[Gate5:FFmpeg不在] ffprobe または ffmpeg が見つかりません")
            else:
                probe = subprocess.run(
                    [ffprobe_bin, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video_path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if probe.returncode != 0:
                    g5_errors.append(f"[Gate5:ffprobe失敗] {probe.stderr.strip()[:200]}")
                else:
                    pdata = json.loads(probe.stdout)
                    streams = pdata.get("streams") or []
                    vstream = next((st for st in streams if st.get("codec_type") == "video"), None)
                    astream = next((st for st in streams if st.get("codec_type") == "audio"), None)
                    fmt_dur = float((pdata.get("format") or {}).get("duration") or 0.0)
                    if not vstream:
                        g5_errors.append("[Gate5:映像ストリーム不在] video stream がありません")
                    else:
                        w = int(vstream.get("width") or 0)
                        h = int(vstream.get("height") or 0)
                        fps = _parse_fps(vstream.get("r_frame_rate") or vstream.get("avg_frame_rate") or "0")
                        cspace = str(vstream.get("color_space") or "").lower()
                        ctrans = str(vstream.get("color_transfer") or "").lower()
                        vdur = float(vstream.get("duration") or fmt_dur or 0.0)
                        video_info.update(
                            {
                                "width": w,
                                "height": h,
                                "fps": round(fps, 3),
                                "color_space": cspace or "unspecified",
                                "color_transfer": ctrans or "unspecified",
                                "video_duration": round(vdur, 3),
                            }
                        )
                        if (w, h) != (1080, 1920):
                            g5_errors.append(f"[Gate5:解像度NG] {w}x{h}（1080x1920必須）")
                        if not (29.0 <= fps <= 31.0):
                            g5_errors.append(f"[Gate5:FPS NG] {fps:.2f}fps（~30fps必須）")
                        if ctrans in {"arib-std-b67", "smpte2084"} or cspace in {"bt2020nc", "bt2020ncl"}:
                            g5_errors.append(
                                f"[Gate5:HDR未変換NG] color_space={cspace}, color_transfer={ctrans}（SDR bt709変換必須）"
                            )
                    if not astream:
                        g5_errors.append("[Gate5:音声ストリーム不在] audio stream がありません")
                    else:
                        adur = float(astream.get("duration") or fmt_dur or 0.0)
                        vdur = float(video_info.get("video_duration") or fmt_dur or 0.0)
                        video_info["audio_duration"] = round(adur, 3)
                        if abs(vdur - adur) > 0.20:
                            g5_errors.append(
                                f"[Gate5:AVズレNG] video={vdur:.3f}s vs audio={adur:.3f}s（差 {abs(vdur - adur):.3f}s > 0.20s）"
                            )
                    fdet = subprocess.run(
                        [ffmpeg_bin, "-i", str(video_path), "-vf", "freezedetect=n=-60dB:d=0.45", "-f", "null", "-"],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    freeze_hits = [ln for ln in fdet.stderr.splitlines() if "freeze_start" in ln]
                    video_info["freeze_intervals"] = len(freeze_hits)
                    if freeze_hits:
                        g5_errors.append(
                            f"[Gate5:静止フリーズ検出] freezedetect(>=0.45s) が {len(freeze_hits)}箇所検出されました"
                        )

    # Synthesize effective subtitle timings when subtitles omit start/end so Gate 3 & Gate 4 never see 0.0s phantom shots
    effective_subtitles: list[dict[str, Any]] = [dict(s) for s in subtitles if isinstance(s, dict)]
    trim_durs = [
        max(
            0.0,
            (float(t["end"]) - float(t.get("start") or 0.0))
            if t.get("end") is not None
            else float(t.get("duration") or 0.0),
        )
        for t in clip_trims
        if isinstance(t, dict)
    ]
    subtitles_missing_timing = bool(effective_subtitles) and any(
        float(s.get("end") or 0.0) <= float(s.get("start") or 0.0) for s in effective_subtitles
    )
    if subtitles_missing_timing and sum(trim_durs) > 0:
        if len(effective_subtitles) == len(trim_durs) and all(d > 0 for d in trim_durs):
            cur_t = 0.0
            for s_obj, d_val in zip(effective_subtitles, trim_durs):
                s_obj["start"] = round(cur_t, 4)
                s_obj["end"] = round(cur_t + d_val, 4)
                cur_t += d_val
        else:
            tot_trim = sum(trim_durs)
            per_sub = tot_trim / max(1, len(effective_subtitles))
            cur_t = 0.0
            for idx_s, s_obj in enumerate(effective_subtitles):
                nxt_t = tot_trim if idx_s == len(effective_subtitles) - 1 else (cur_t + per_sub)
                s_obj["start"] = round(cur_t, 4)
                s_obj["end"] = round(nxt_t, 4)
                cur_t = nxt_t

    # ── Gate 3: Empirical Virality & Anti-Flop Gate ──
    g3_errors: list[str] = []
    if video_info.get("video_duration"):
        total_dur = float(video_info["video_duration"])
    elif effective_subtitles and max(float(s.get("end") or 0.0) for s in effective_subtitles) > 0:
        total_dur = max(float(s.get("end") or 0.0) for s in effective_subtitles)
    elif trim_durs:
        total_dur = sum(trim_durs)
    else:
        total_dur = 0.0

    explicit_engine = str(plan.get("winning_engine") or "").strip()
    inferred_engine = explicit_engine

    if is_t4:
        has_rgb_flash = any(str(t.get("transition") or "") == "rgb_flash" for t in clip_trims)
        flash_idx = next((i for i, t in enumerate(clip_trims) if str(t.get("transition") or "") == "rgb_flash"), -1)
        is_t4b = has_rgb_flash and flash_idx >= 2
        is_t4a = total_dur <= 19.5
        if not (is_t4b or is_t4a):
            g3_errors.append(
                f"[Gate3:T4冗長NG] T4形式ですが {total_dur:.1f}s あり、2カット強Before+rgb_flash(T4-B)でも19.5s以内の物理シズル(T4-A)でもありません"
            )
        if not inferred_engine:
            inferred_engine = "E4_VISCERAL_PHYSICAL_DROP"
    else:
        opening_2 = "\n".join(str(s.get("text") or "") for s in subtitles[:2])
        opening_4 = "\n".join(str(s.get("text") or "") for s in subtitles[:4])
        clip_blob = " ".join(
            f"{c.get('label', '')} {c.get('file', '')}" for c in clip_sources
        )
        has_e1 = bool(E1_OFFER_HOOK_RE.search(opening_4))
        has_e2 = bool(E2_COMPARISON_HOOK_RE.search(opening_4)) or ("大量並べ" in clip_blob or "lineup" in clip_blob.lower())
        has_lifestyle_or_comparison = bool(LIFESTYLE_OR_COMPARISON_CLIP_RE.search(clip_blob))
        has_passive_opening = bool(PASSIVE_MINUS_ZERO_RE.search(opening_2))
        has_e3 = has_lifestyle_or_comparison and not has_passive_opening

        if not inferred_engine:
            if has_e1:
                inferred_engine = "E1_OFFER_SHOCK"
            elif has_e2:
                inferred_engine = "E2_RIVAL_RANKING_1ST"
            elif has_e3:
                inferred_engine = "E3_HUMAN_STORY_GAP"
            else:
                inferred_engine = "NONE_DETECTED"

        if has_passive_opening and not (has_e1 or has_e2 or has_e3):
            g3_errors.append(
                "FLOP_01_MINUS_ZERO_PASSIVE: 冒頭1〜2ビートが『買わなければ0円で解決するマイナスゼロの守り訴求』単独になっており、"
                "確認済み特典衝撃(E1)・複数比較1位(E2)・人間生活ドラマ(E3)のいずれも乗っていません。"
            )

        high_zoom_shots = sum(1 for t in clip_trims if float(t.get("zoom") or 1.0) >= 1.8)
        all_parts_only = (len(clip_sources) > 0) and (not has_lifestyle_or_comparison)
        if total_dur > 16.5 and (high_zoom_shots >= 4 or (all_parts_only and not has_e1 and not has_e2)):
            g3_errors.append(
                "FLOP_02_MONOTONOUS_CLOSEUP_OVER_16S: 16.5秒超で全カットが手元・単品パーツ接写のみ"
                "（2倍超ズーム多用・生活場面や比較フックなし）。15秒以内の高速オファー型に絞るか、生活空間・比較棚カットを入れてください。"
            )

        # Gate 3 FLOP_04_HANDLESS_STATIC_OPENING: opening [0.0, 3.5) must NOT be 100% handless static product shots
        if clip_sources and clip_trims:
            src_by_clip = {int(c.get("clip")): c for c in clip_sources if c.get("clip") is not None}
            use_sub_bounds = bool(
                plan.get("jet_cut")
                and len(effective_subtitles) == len(clip_trims)
                and len(effective_subtitles) >= 2
                and all(float(s.get("end") or 0.0) > float(s.get("start") or 0.0) for s in effective_subtitles)
            )
            opening_shots: list[dict[str, Any]] = []
            cum_open = 0.0
            for idx, trim in enumerate(clip_trims):
                if use_sub_bounds:
                    s_t = float(effective_subtitles[idx].get("start") or 0.0)
                    e_t = float(effective_subtitles[idx].get("end") or s_t)
                else:
                    s_t = cum_open
                    d_t = max(
                        0.0,
                        (float(trim["end"]) - float(trim.get("start") or 0.0))
                        if trim.get("end") is not None
                        else float(trim.get("duration") or 0.0),
                    )
                    e_t = s_t + d_t
                    cum_open = e_t
                if s_t < 3.5 and e_t > 0.0:
                    opening_shots.append(trim)
            if opening_shots:
                def _is_handless_static_shot(trim_obj: dict[str, Any]) -> bool:
                    c_ids: list[int] = []
                    if isinstance(trim_obj.get("clips"), list):
                        for ci in trim_obj["clips"]:
                            if isinstance(ci, dict) and ci.get("clip") is not None:
                                c_ids.append(int(ci["clip"]))
                            elif isinstance(ci, int):
                                c_ids.append(ci)
                    elif trim_obj.get("clip") is not None:
                        c_ids.append(int(trim_obj["clip"]))
                    if not c_ids:
                        return False
                    blobs = []
                    for ci in c_ids:
                        sobj = src_by_clip.get(ci) or (clip_sources[ci] if 0 <= ci < len(clip_sources) else None)
                        if sobj:
                            blobs.append(f"{sobj.get('label', '')} {sobj.get('file', '')}")
                    joined_b = " ".join(blobs)
                    return bool(STATIC_HANDLESS_OPENING_RE.search(joined_b)) and not bool(
                        ACTIVE_OPENING_ACTION_RE.search(joined_b)
                    )

                if all(_is_handless_static_shot(sh) for sh in opening_shots):
                    g3_errors.append(
                        "FLOP_04_HANDLESS_STATIC_OPENING: 冒頭0〜3.5秒がすべて『手なし・静止物撮り』のみになっています。"
                        "実視聴上位に合わせ0.0〜3.5秒以内に手元実演・開封・人物・生活カットを入れてください。"
                    )

    gates["gate_3_virality_and_antiflop"] = {
        "passed": len(g3_errors) == 0,
        "detected_engine": inferred_engine,
        "total_duration_sec": round(total_dur, 2),
        "errors": g3_errors,
    }
    failures.extend(g3_errors)

    # ── Gate 4: Shot Pacing Gate ──
    g4_errors: list[str] = []
    avg_limit = 2.6 if is_t4 else 1.85
    max_single_limit = 5.5 if is_t4 else 2.80
    receipt_shot_durs = (
        [float(x) for x in render_receipt.get("shot_durations_sec") or []]
        if isinstance(render_receipt, dict) and render_receipt.get("shot_durations_sec")
        else None
    )
    if receipt_shot_durs:
        shot_durs = receipt_shot_durs
    elif (
        plan.get("jet_cut")
        and len(effective_subtitles) >= 2
        and not is_t4
        and all(float(s.get("end") or 0.0) > float(s.get("start") or 0.0) for s in effective_subtitles)
    ):
        shot_durs = [max(0.0, float(s.get("end") or 0.0) - float(s.get("start") or 0.0)) for s in effective_subtitles]
    elif trim_durs and any(d > 0 for d in trim_durs):
        shot_durs = trim_durs
    else:
        shot_durs = [max(0.0, float(s.get("end") or 0.0) - float(s.get("start") or 0.0)) for s in effective_subtitles]
    if (has_valid_subtitles or has_valid_trims) and (not shot_durs or max(shot_durs) <= 0.0):
        g4_errors.append(
            "[Gate4:タイムライン尺不在] subtitles と clip_trims のいずれにも正の秒数（start/end）が設定されていません"
        )

    opening_5s_cuts = 0
    cum_t = 0.0
    for d in shot_durs:
        if 0.0 <= cum_t < 5.0:
            opening_5s_cuts += 1
        cum_t += d

    avg_shot = (sum(shot_durs) / len(shot_durs)) if shot_durs else 0.0
    median_shot = statistics.median(shot_durs) if shot_durs else 0.0
    max_shot = max(shot_durs) if shot_durs else 0.0
    rendered_avg = (
        float(video_info["video_duration"]) / len(shot_durs)
        if video_info.get("video_duration") and shot_durs
        else avg_shot
    )
    if (not is_t4) and total_dur >= 10.0 and opening_5s_cuts < 3:
        g4_errors.append(
            f"[Gate4:冒頭5秒カット密度不足] 冒頭0〜5.0秒のカット数が{opening_5s_cuts}カットです（実視聴上位基準：3カット以上必須）"
        )
    if avg_shot > avg_limit:
        g4_errors.append(f"[Gate4:平均カット尺超過] 平均ショット尺 {avg_shot:.2f}s > {avg_limit:.2f}s")
    if rendered_avg > avg_limit:
        g4_errors.append(f"[Gate4:実レンダ平均カット尺超過] 実動画平均ショット尺 {rendered_avg:.2f}s > {avg_limit:.2f}s")
    if max_shot > max_single_limit:
        g4_errors.append(f"[Gate4:最長カット尺超過] 最長ショット尺 {max_shot:.2f}s > {max_single_limit:.2f}s")

    # v17+ anti-stall check: ban >=3 consecutive clip_trims using the exact same clip & framing for >3.2s
    if int(plan.get("layout_version") or 0) >= 17 and len(clip_trims) >= 3:
        run_entries: list[tuple[int, float, float, float]] = []
        stall_detected = False
        for ct_i, ct_obj in enumerate(clip_trims):
            if not isinstance(ct_obj, dict):
                run_entries = []
                continue
            c_idx = int(ct_obj["clip"]) if ct_obj.get("clip") is not None else ct_i
            c_dur = max(0.0, float(ct_obj.get("end") or 0.0) - float(ct_obj.get("start") or 0.0))
            c_zoom = float(ct_obj.get("zoom") if ct_obj.get("zoom") is not None else 1.0)
            c_pany = float(ct_obj.get("pan_y") if ct_obj.get("pan_y") is not None else 0.0)
            if run_entries:
                prev_clip, _, prev_zoom, prev_pany = run_entries[-1]
                same_clip = c_idx == prev_clip
                framing_changed = (abs(c_zoom - prev_zoom) >= 0.25) or (abs(c_pany - prev_pany) >= 0.25)
                if same_clip and not framing_changed:
                    run_entries.append((c_idx, c_dur, c_zoom, c_pany))
                else:
                    run_entries = [(c_idx, c_dur, c_zoom, c_pany)]
            else:
                run_entries = [(c_idx, c_dur, c_zoom, c_pany)]
            if len(run_entries) >= 3 and sum(x[1] for x in run_entries) > 3.2:
                stall_detected = True
                break
        if stall_detected:
            g4_errors.append(
                "[Gate4:同一クリップ3連続静止] 同じクリップが同画角で3カット以上連続（計3.2秒超）し画面が静止しています。別カットを挟むか構成を切り替えてください"
            )

    effective_voice_speed: float | None = None
    if isinstance(render_receipt, dict) and render_receipt.get("effective_voice_speed") is not None:
        effective_voice_speed = float(render_receipt["effective_voice_speed"])
        if effective_voice_speed > MAX_EFFECTIVE_VOICE_SPEED + 1e-6:
            g4_errors.append(
                f"[Gate4:二重倍速TTS禁止] render_receipt.effective_voice_speed={effective_voice_speed:.4f} > "
                f"{MAX_EFFECTIVE_VOICE_SPEED:.2f}（voice-rate と voice-speed の二重倍速を遮断）"
            )

    estimated_total_moras = 0
    moras_per_sec = 0.0
    clean_speech_moras_per_sec: float | None = None
    if not is_t4:
        estimated_total_moras = sum(
            estimate_japanese_mora_count(str(s.get("tts_text") or s.get("text") or ""), merged_prons)
            for s in subtitles
        )
        if total_dur > 0:
            moras_per_sec = round(estimated_total_moras / total_dur, 2)
            if moras_per_sec > MAX_SPOKEN_MORAS_PER_SEC:
                g4_errors.append(
                    f"[Gate4:発話モーラ過密(二重倍速リスク)] 推定総モーラ {estimated_total_moras} / {total_dur:.2f}s = "
                    f"{moras_per_sec:.2f} moras/s > {MAX_SPOKEN_MORAS_PER_SEC:.1f}（早口・二重倍速リスク。セリフ圧縮または秒数延長が必要）"
                )
        if isinstance(render_receipt, dict) and render_receipt.get("clean_speech_total_sec"):
            clean_sec = float(render_receipt["clean_speech_total_sec"])
            if clean_sec > 0:
                clean_speech_moras_per_sec = round(estimated_total_moras / clean_sec, 2)
                if clean_speech_moras_per_sec > MAX_SPOKEN_MORAS_PER_SEC:
                    g4_errors.append(
                        f"[Gate4:実発話密度超過(二重倍速リスク)] 推定総モーラ {estimated_total_moras} / "
                        f"clean_speech_total_sec {clean_sec:.2f}s = {clean_speech_moras_per_sec:.2f} moras/s > "
                        f"{MAX_SPOKEN_MORAS_PER_SEC:.1f}"
                    )

    # Strict trace_blueprint duration & cut-count check for v15+ renders (require_cross_review or render_receipt present)
    bp_id = str(plan.get("trace_blueprint") or "").strip()
    if (
        video_path is not None
        and video_info.get("video_duration")
        and bp_id
        and (require_cross_review or render_receipt is not None)
        and BENCHMARKS_PATH.exists()
    ):
        bm_data = load_json(BENCHMARKS_PATH)
        bp_obj = next(
            (b for b in (bm_data.get("timeline_trace_blueprints") or []) if b.get("id") == bp_id),
            None,
        )
        if bp_obj:
            dr = bp_obj.get("duration_range_sec") or []
            if len(dr) == 2:
                vdur_chk = float(video_info["video_duration"])
                if not (float(dr[0]) - 0.15 <= vdur_chk <= float(dr[1]) + 0.15):
                    g4_errors.append(
                        f"[Gate4:BP実動画尺逸脱] {bp_id} の許容尺 {dr[0]}〜{dr[1]}s（±0.15s）に対して実動画は {vdur_chk:.2f}s です"
                    )
            cr_rng = bp_obj.get("cuts_range") or []
            actual_cuts_cnt = len(receipt_shot_durs) if receipt_shot_durs else len(clip_trims)
            if len(cr_rng) == 2 and actual_cuts_cnt > 0:
                if not (int(cr_rng[0]) <= actual_cuts_cnt <= int(cr_rng[1])):
                    g4_errors.append(
                        f"[Gate4:BPカット数逸脱] {bp_id} の許容カット数 {cr_rng[0]}〜{cr_rng[1]} に対して実カット数は {actual_cuts_cnt} です"
                    )

    gates["gate_4_shot_pacing"] = {
        "passed": len(g4_errors) == 0,
        "opening_5s_cuts": opening_5s_cuts,
        "avg_shot_sec": round(avg_shot, 2),
        "median_shot_sec": round(median_shot, 2),
        "rendered_avg_shot_sec": round(rendered_avg, 2),
        "max_shot_sec": round(max_shot, 2),
        "effective_voice_speed": effective_voice_speed,
        "estimated_total_moras": estimated_total_moras,
        "moras_per_sec": moras_per_sec,
        "clean_speech_moras_per_sec": clean_speech_moras_per_sec,
        "used_render_receipt": bool(receipt_shot_durs),
        "errors": g4_errors,
    }
    failures.extend(g4_errors)

    # ── Gate 5: Rendered MP4 Technical & Audio Gate ──
    if video_path is not None:
        gates["gate_5_rendered_mp4"] = {
            "passed": len(g5_errors) == 0,
            "video_info": video_info,
            "errors": g5_errors,
        }
        failures.extend(g5_errors)
    else:
        gates["gate_5_rendered_mp4"] = {
            "passed": True,
            "skipped": True,
            "errors": [],
        }

    # ── Gate 6: Carbon-Orchestrated Fable <-> Astra Cross-Review Receipt Gate ──
    if require_cross_review or (plan.get("cross_review") is not None):
        g6_errors = validate_cross_review_receipt(plan)
        gates["gate_6_cross_review"] = {
            "passed": len(g6_errors) == 0,
            "errors": g6_errors,
        }
        failures.extend(g6_errors)
    else:
        gates["gate_6_cross_review"] = {
            "passed": True,
            "skipped": True,
            "errors": [],
        }

    if failures:
        publish_readiness = "REJECTED"
    elif video_path is None:
        if not gates["gate_6_cross_review"].get("skipped"):
            publish_readiness = "CROSS_REVIEW_VERIFIED_NO_VIDEO"
        else:
            publish_readiness = "PLAN_PREFLIGHT_ONLY_NO_VIDEO"
    elif (plan.get("offer_verified") is False) and not _is_strict_true(offer_verified):
        publish_readiness = "RENDER_VERIFIED_PENDING_OFFER_CONFIRMATION"
    else:
        publish_readiness = "RENDER_VERIFIED"

    return {
        "status": "PASS" if not failures else "REJECTED",
        "publish_readiness": publish_readiness,
        "plan": str(plan_path),
        "video": str(video_path) if video_path else None,
        "case_id": eff_case_id or None,
        "gates": gates,
        "failures": failures,
    }


def cmd_preflight(args: argparse.Namespace) -> int:
    plan_path = Path(args.plan)
    video_path = Path(args.video) if args.video else None
    result = run_preflight(
        plan_path=plan_path,
        video_path=video_path,
        case_id=args.case_id,
        offer_verified=args.offer_verified,
        deadline_verified=args.deadline_verified,
        ranking_verified=args.ranking_verified,
        require_cross_review=bool(getattr(args, "require_cross_review", False)),
        case_json=getattr(args, "case_json", "") or None,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"# Preflight Result: {result['status']} ({result['plan']})")
        for gname, gdata in result["gates"].items():
            mark = "SKIP" if gdata.get("skipped") else ("PASS" if gdata["passed"] else "FAIL")
            print(f"- [{mark}] {gname}")
            for err in gdata.get("errors") or []:
                print(f"    -> {err}")
    return 0 if result["status"] == "PASS" else 1


def build_cross_review_packet(
    case_id: str = "",
    product: str = "",
    plan_path: Path | None = None,
) -> dict[str, Any]:
    """Compile a context-isolated Carbon x (Fable <-> Astra) Cross-Review Packet."""
    case_obj = _resolve_unified_case(case_id=case_id, product=product)

    eff_case_id = (case_obj or {}).get("case_id") or case_id
    eff_product = product or (case_obj or {}).get("product") or eff_case_id or "対象商材"
    confirmed_facts = (case_obj or {}).get("confirmed_facts") or {}
    ng_boundaries = (case_obj or {}).get("ng_boundaries") or {}
    raw_review_dossier = (case_obj or {}).get("raw_review_dossier") or {}

    usable_drive_assets: dict[str, Any] = {}
    if DRIVE_ASSETS_PATH.exists():
        drive = load_json(DRIVE_ASSETS_PATH)
        for dp in drive.get("usable_products") or []:
            if (eff_case_id and (dp.get("case_id") == eff_case_id or dp.get("product_key") == eff_case_id)) or (
                eff_product
                and (
                    eff_product.lower() in str(dp.get("display_name") or "").lower()
                    or eff_product.lower() in str(dp.get("short_label") or "").lower()
                )
            ):
                usable_drive_assets = {
                    "product_key": dp.get("product_key"),
                    "display_name": dp.get("display_name"),
                    "before_after_eligible": dp.get("before_after_eligible"),
                    "color_note": dp.get("color_note"),
                    "ng_summary": dp.get("ng_summary"),
                    "primary_anchor_asset": dp.get("primary_anchor_asset"),
                    "image_count": dp.get("image_count", 0),
                    "first_party_video_count": dp.get("first_party_video_count", 0),
                    "videos": [
                        {"name": v.get("name"), "id": v.get("id"), "download_url": v.get("download_url")}
                        for v in (dp.get("videos") or [])
                    ],
                }
                break
    if not usable_drive_assets and eff_case_id:
        fx = next((f for f in _build_cli_case_fixtures() if f.get("product_key") == eff_case_id or f.get("case_id") == eff_case_id), None)
        if fx:
            dsum = fx.get("drive_assets_summary") or {}
            usable_drive_assets = {
                "product_key": fx.get("product_key"),
                "display_name": fx.get("display_name"),
                "before_after_eligible": fx.get("before_after_eligible"),
                "color_note": dsum.get("color_note", ""),
                "ng_summary": (fx.get("ng_rules") or {}).get("ng_summary", ""),
                "primary_anchor_asset": dsum.get("primary_anchor_asset"),
                "image_count": dsum.get("image_count", 0),
                "first_party_video_count": dsum.get("first_party_video_count", 0),
                "videos": [
                    {"name": v.get("name"), "id": v.get("id"), "download_url": v.get("download_url")}
                    for v in (dsum.get("clips") or [])
                ],
            }

    bm = load_json(BENCHMARKS_PATH) if BENCHMARKS_PATH.exists() else {}
    cat_map: dict[str, dict[str, Any]] = bm.get("category_benchmarks") or {}
    q_tokens = [
        t.lower()
        for t in (
            eff_product,
            eff_case_id,
            str((case_obj or {}).get("category_label") or ""),
            str((case_obj or {}).get("brand") or ""),
        )
        if t
    ]
    matched_cat_keys: list[str] = []
    for ck, cv in cat_map.items():
        kws = [str(x).lower() for x in (cv.get("keywords") or [])]
        lbl = str(cv.get("label") or "").lower()
        if any(
            (kw in tok or tok in kw or ck.lower() in tok or tok in lbl)
            for tok in q_tokens
            for kw in (kws or [ck.lower()])
        ):
            matched_cat_keys.append(ck)
    if not matched_cat_keys:
        matched_cat_keys = list(cat_map.keys())

    cat_winners: list[dict[str, Any]] = []
    cat_flops: list[dict[str, Any]] = []
    for ck in matched_cat_keys:
        cobj = cat_map.get(ck) or {}
        cat_winners.extend(cobj.get("top_winners") or [])
        cat_flops.extend(cobj.get("dead_flops") or [])
    cat_winners.sort(key=lambda x: int(x.get("views") or 0), reverse=True)
    cat_flops.sort(key=lambda x: int(x.get("views") or 0))
    trace_blueprints = list(bm.get("timeline_trace_blueprints") or [])

    baseline_metrics: dict[str, Any] | None = None
    if plan_path is not None and plan_path.exists():
        bplan = load_json(plan_path)
        bsubs = list(bplan.get("subtitles") or [])
        btrims = list(bplan.get("clip_trims") or [])
        bfmt = str(bplan.get("format") or "T2").upper()
        b_is_t4 = bfmt.startswith("T4")
        if bsubs and max(float(s.get("end") or 0.0) for s in bsubs) > 0:
            btotal = max(float(s.get("end") or 0.0) for s in bsubs)
        elif btrims:
            btotal = sum(max(0.0, float(t.get("end") or 0.0) - float(t.get("start") or 0.0)) for t in btrims)
        else:
            btotal = 0.0
        bprons = {**FALLBACK_DEFAULT_TTS_PRONUNCIATIONS, **{str(k): str(v) for k, v in (bplan.get("tts_pronunciations") or {}).items()}}
        if bplan.get("jet_cut") and len(bsubs) >= 2 and not b_is_t4:
            bdurs = [max(0.0, float(s.get("end") or 0.0) - float(s.get("start") or 0.0)) for s in bsubs]
        elif btrims:
            bdurs = [max(0.0, float(t.get("end") or 0.0) - float(t.get("start") or 0.0)) for t in btrims]
        else:
            bdurs = [max(0.0, float(s.get("end") or 0.0) - float(s.get("start") or 0.0)) for s in bsubs]
        bopen5 = 0
        cum = 0.0
        for d in bdurs:
            if 0.0 <= cum < 5.0:
                bopen5 += 1
            cum += d
        bmoras = 0 if b_is_t4 else sum(
            estimate_japanese_mora_count(str(s.get("tts_text") or s.get("text") or ""), bprons) for s in bsubs
        )
        baseline_metrics = {
            "plan_path": str(plan_path),
            "format": bfmt,
            "winning_engine": bplan.get("winning_engine"),
            "trace_blueprint": bplan.get("trace_blueprint"),
            "total_duration_sec": round(btotal, 2),
            "subtitle_count": len(bsubs),
            "clip_trim_count": len(btrims),
            "opening_5s_cuts": bopen5,
            "avg_shot_sec": round(sum(bdurs) / len(bdurs), 2) if bdurs else 0.0,
            "max_shot_sec": round(max(bdurs), 2) if bdurs else 0.0,
            "estimated_total_moras": bmoras,
            "moras_per_sec": round(bmoras / btotal, 2) if (btotal > 0 and not b_is_t4) else 0.0,
        }

    banned_terms_str = "、".join(ng_boundaries.get("banned_terms") or []) or "（未確認価格・終了期限・No.1表記・薬機効能断定・二人称名指し）"
    caution_str = str(ng_boundaries.get("caution_note") or "")
    facts_json_str = json.dumps(confirmed_facts, ensure_ascii=False)
    bp_summary = " / ".join(f"{b['id']}({b['duration_range_sec'][0]}-{b['duration_range_sec'][1]}s)" for b in trace_blueprints)

    round1_fable_brief = (
        f"【Round 1 履歴遮断ブリーフ｜Fable（claude-fable-5-2）担当：表現火力・口語フック・感情アイロニー設計】\n"
        f"対象商品：{eff_product}（case_id: {eff_case_id or 'custom'}）\n"
        f"確定事実：{facts_json_str}\n"
        f"絶対NG（外枠Tier1）：{banned_terms_str} {caution_str}\n"
        f"任務：減点回避の無難な80点優等生コピーを徹底排除し、①0〜2秒で指を止める当事者の生口語フック、②ネガ→ニュートラル→ポジの感情起伏＆アイロニー、③8秒付近の飽き防止カード転換、④財布を動かす終盤トリガーを最大火力で書き切る。業者臭（白い練乳・ノンシリコン無臭・最適なアプローチ等）と絵文字連打は禁止。"
    )

    round1_astra_brief = (
        f"【Round 1 履歴遮断ブリーフ｜Astra（gpt-6.3-astra）担当：実測9,291本整合・モーラ密度・映像1:1一致・Tier1監査】\n"
        f"対象商品：{eff_product}（case_id: {eff_case_id or 'custom'}）\n"
        f"実測タイムライン骨格：{bp_summary}\n"
        f"利用可能Drive実写数：動画 {usable_drive_assets.get('first_party_video_count', 0)}本 / 静止画 {usable_drive_assets.get('image_count', 0)}枚（BA可否={usable_drive_assets.get('before_after_eligible')}）\n"
        f"絶対NG（外枠Tier1）：{banned_terms_str} {caution_str}\n"
        f"任務：①10万再生超の勝ちエンジン（E1〜E4）とTRACE_BP_01〜04への1:1整合、②発話モーラ密度<=15.5 moras/s（二重倍速防止）＆発話型平均ショット<=1.85s・最長<=2.80s・冒頭5秒>=3カット、③実写Driveクリップと発話内容の1:1一致、④FLOP_01〜04とTier1法務・案件NGの全件検証を行い、秒割り設計と監査所見を出す。"
    )

    round2_fable_reviews_astra_template = (
        f"【Round 2 相互クロスレビュー｜Fable（claude-fable-5-2）→ Astra案を斬る】\n"
        f"対象商品：{eff_product}\n"
        f"監査観点：Astra案の「正確だが退屈・優等生・説明過多・口語温度低下・フックの丸め込み」を容赦なく指摘し、"
        f"1秒目でFYPの指を止める具体的な口語差し替え案と感情カード転換の強化案を提示せよ。\n"
        f"--- ここに Astra Round 1 出力を貼付 ---\n{{ASTRA_ROUND1_OUTPUT}}"
    )

    round2_astra_reviews_fable_template = (
        f"【Round 2 相互クロスレビュー｜Astra（gpt-6.3-astra）→ Fable案を監査する】\n"
        f"対象商品：{eff_product}\n"
        f"監査観点：Fable案の熱量を丸めずに、①Tier1法務・案件NG語・未確認オファー違反、②発話モーラ密度（>15.5 moras/s の二重倍速リスク）、"
        f"③冒頭3.5秒手なし静止放置（FLOP_04）やカット尺超過（平均>1.85s / 最長>2.80s）、④実写Drive映像と発話の物理矛盾だけを厳密に検出し修正指示を出せ。\n"
        f"--- ここに Fable Round 1 出力を貼付 ---\n{{FABLE_ROUND1_OUTPUT}}"
    )

    carbon_graft_rules = {
        "orchestrator": CROSS_REVIEW_ROSTER["orchestrator"],
        "policy": "no_compromise_graft",
        "japanese_rule": "折衷禁止：Tier1法務・実測破綻はAstraが絶対拒否権、表現火力・口語フックはFableの最高温度を優先接ぎ木",
        "astra_hard_veto_domains": [
            "Tier 1 legal / platform / case banned_terms / unverified offer or deadline violations",
            "Empirical FLOP_01..FLOP_04 violations",
            "Spoken mora density > 15.5 moras/s (double-speed chipmunk TTS risk) or shot pacing violations",
            "Physical mismatch between Drive real footage and spoken claims",
        ],
        "fable_priority_graft_domains": [
            "0-2s spoken consumer hook firepower (un-neutered colloquial heat)",
            "Emotional arc, irony & 8s card pivot",
            "Natural spoken Japanese rhythm & wallet-moving closing trigger",
        ],
        "required_plan_receipt_schema": {
            "orchestrator": "gemini-4-carbon",
            "fable_model": "claude-fable-5-2",
            "astra_model": "gpt-6.3-astra",
            "fable_thread_or_id": "<T3 thread link or id (>=12 chars, unique)>",
            "astra_thread_or_id": "<T3 thread link or id (>=12 chars, unique)>",
            "fable_r2_thread_or_id": "<optional Round 2 T3 thread id (unique)>",
            "astra_r2_thread_or_id": "<optional Round 2 T3 thread id (unique)>",
            "fable_draft_sha256": "<64-hex SHA-256 of frozen Fable R1 draft>",
            "astra_draft_sha256": "<64-hex SHA-256 of frozen Astra R1 draft>",
            "round1_fable_summary": "<1-2 line summary of Fable R1>",
            "round1_astra_summary": "<1-2 line summary of Astra R1>",
            "fable_reviews_astra": [
                {
                    "id": "F-A-01",
                    "beat": 1,
                    "class": "HARD | TASTE | PRESERVE_SPIKE",
                    "quoted_text": "<exact quote from Astra R1>",
                    "observed": "<>=12 chars concrete critique>",
                    "replacement": "<concrete upgrade>",
                }
            ],
            "astra_reviews_fable": [
                {
                    "id": "A-F-01",
                    "beat": 1,
                    "class": "HARD | TASTE | PRESERVE_SPIKE",
                    "quoted_text": "<exact quote from Fable R1>",
                    "observed": "<>=12 chars concrete empirical/Tier1 audit>",
                    "replacement": "<minimal fix preserving heat>",
                }
            ],
            "base_selected": "fable | astra (hybrid_graft forbidden)",
            "layer_bases": {"text": "fable", "visual": "astra", "tempo": "astra"},
            "grafts": [
                {
                    "from": "fable | astra",
                    "target_beat": 1,
                    "finding_id": "F-A-01",
                    "before": "<before text/clip>",
                    "after": "<after text/clip>",
                    "reason": "<why grafted without compromise>",
                }
            ],
            "preserved_spikes": [
                {
                    "author": "fable | astra",
                    "beat": 1,
                    "text": "<exact spike text verified present in final subtitles>",
                }
            ],
        },
    }

    return {
        "schema": "tiktok_shop_ai_os.cross_review_packet.v15",
        "case_id": eff_case_id or None,
        "product": eff_product,
        "roster": CROSS_REVIEW_ROSTER,
        "confirmed_facts": confirmed_facts,
        "ng_boundaries": ng_boundaries,
        "raw_review_dossier": raw_review_dossier,
        "usable_drive_assets": usable_drive_assets,
        "empirical_benchmarks": {
            "matched_categories": matched_cat_keys,
            "top_winners": cat_winners[:5],
            "dead_flops": cat_flops[:5],
            "timeline_trace_blueprints": trace_blueprints,
        },
        "baseline_plan_metrics": baseline_metrics,
        "round1_fable_brief": round1_fable_brief,
        "round1_astra_brief": round1_astra_brief,
        "round2_fable_reviews_astra_template": round2_fable_reviews_astra_template,
        "round2_astra_reviews_fable_template": round2_astra_reviews_fable_template,
        "carbon_graft_rules": carbon_graft_rules,
    }


def cmd_cross_review(args: argparse.Namespace) -> int:
    if args.mode == "verify":
        if not args.plan:
            print("Error: --plan is required when --mode verify", file=sys.stderr)
            return 2
        result = run_preflight(
            plan_path=Path(args.plan),
            video_path=Path(args.video) if args.video else None,
            case_id=args.case_id,
            offer_verified=args.offer_verified,
            deadline_verified=args.deadline_verified,
            ranking_verified=args.ranking_verified,
            require_cross_review=True,
        )
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(f"# Cross-Review Verify Result (Gate 1..6): {result['status']} ({result['plan']})")
            for gname, gdata in result["gates"].items():
                mark = "SKIP" if gdata.get("skipped") else ("PASS" if gdata["passed"] else "FAIL")
                print(f"- [{mark}] {gname}")
                for err in gdata.get("errors") or []:
                    print(f"    -> {err}")
        return 0 if result["status"] == "PASS" else 1

    packet = build_cross_review_packet(
        case_id=args.case_id,
        product=args.product,
        plan_path=Path(args.plan) if args.plan else None,
    )
    if args.json:
        print(json.dumps(packet, ensure_ascii=False, indent=2))
    else:
        print(f"# v15.0 Cross-Review Packet: {packet['product']} (case_id={packet['case_id']})")
        print("## 4-Model Asymmetric Roster")
        for k, v in packet["roster"].items():
            print(f"- {k}: {v['model']} ({v['providerInstanceId']} / {v['vendor']}) — {v['role']}")
        print("\n## Round 1 Isolated Prompts")
        print(packet["round1_fable_brief"])
        print("")
        print(packet["round1_astra_brief"])
        print("\n## Round 3 Carbon Graft Rule")
        print(f"- {packet['carbon_graft_rules']['japanese_rule']}")
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    text = args.text
    violations = _collect_compliance_violations(
        text,
        case_id=args.case_id,
        offer_verified=args.offer_verified,
        deadline_verified=args.deadline_verified,
        ranking_verified=args.ranking_verified,
    )

    checked_locks = [
        "Lock1: 未確認オファー・実績",
        "Lock2: 薬機法・景表法・媒体規約・二人称名指し・案件NG語",
        "Lock3/4: 物理仕様・口コミ整合（文字単位の言い換え検閲は廃止済み）",
    ]
    if getattr(args, "ugc_strict", False):
        violations.extend(check_ugc_script_quality(text))
        checked_locks.append("UGC Strict: マーケター構文・絵文字連打チェック")

    result = {
        "status": "PASS" if not violations else "BLOCKED_OUTER_LOCK",
        "checked_locks": checked_locks,
        "violations": violations,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not violations else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop × Meta Muse 2 OS v9.0 CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sync", help="Sync clean-only Monid winning DB into content/data/winning_hooks_live.v1.json")

    p_hooks = sub.add_parser("hooks", help="Query clean live Monid winning hooks")
    p_hooks.add_argument("--vessel", help="Filter by clean format code (T1..T4)")
    p_hooks.add_argument("--category", help="Filter by category substring")
    p_hooks.add_argument("--query", help="Keyword search")
    p_hooks.add_argument("--limit", type=int, default=10)

    p_bm = sub.add_parser("benchmark", help="Query empirical >=100k winners vs <=300 dead flops (video vs photo separated)")
    p_bm.add_argument("--query", default="", help="Product or keyword query")
    p_bm.add_argument("--category", default="", help="Category key or label filter")
    p_bm.add_argument("--json", action="store_true", help="Emit JSON payload")

    p_pf = sub.add_parser("preflight", help="Run 6 automated blocking gates on a production plan (and optional rendered MP4)")
    p_pf.add_argument("--plan", required=True, help="Path to finisher plan JSON")
    p_pf.add_argument("--video", default="", help="Optional rendered MP4 path for Gate 5 technical/freeze verification")
    p_pf.add_argument("--case-id", default="", help="Optional case_id from cases_db.v1.json or --case-json")
    p_pf.add_argument("--case-json", default="", help="Optional path to custom case JSON or workspace_config.v1.json")
    p_pf.add_argument("--offer-verified", action="store_true", help="Mark official client price/discount as verified (never bypasses deadlines, rankings, or case banned_terms)")
    p_pf.add_argument("--deadline-verified", action="store_true", help="Mark official campaign end-date/deadline wording as verified")
    p_pf.add_argument("--ranking-verified", action="store_true", help="Mark official cumulative sales/No.1 ranking wording as verified")
    p_pf.add_argument("--require-cross-review", action="store_true", help="Require Gate 6 Carbon x (Fable <-> Astra) cross_review receipt in plan JSON")
    p_pf.add_argument("--json", action="store_true", help="Emit JSON payload")

    p_cr = sub.add_parser("cross-review", help="Build context-isolated Carbon x (Fable <-> Astra) cross-review packet or verify Gate 1..6")
    p_cr.add_argument("--mode", choices=["packet", "verify"], required=True, help="packet: emit Round1/2/3 isolated packet; verify: run Gate 1..6 preflight requiring cross_review")
    p_cr.add_argument("--case-id", default="", help="Case ID from cases_db.v1.json")
    p_cr.add_argument("--product", default="", help="Optional product name (fallback if case-id omitted)")
    p_cr.add_argument("--plan", default="", help="Plan JSON path (required for verify; optional baseline metrics for packet)")
    p_cr.add_argument("--video", default="", help="Optional rendered MP4 path for Gate 5 verification")
    p_cr.add_argument("--offer-verified", action="store_true")
    p_cr.add_argument("--deadline-verified", action="store_true")
    p_cr.add_argument("--ranking-verified", action="store_true")
    p_cr.add_argument("--json", action="store_true", help="Emit JSON payload")

    p_prompt = sub.add_parser("prompt", help="Generate high-density 3-axis Muse v18 prompt (or list options)")
    p_prompt.add_argument("--product", default="", help="Product name or URL (optional when --case-id or --list-options is set)")
    p_prompt.add_argument("--case-id", default="", help="Case ID from --case-json or local CLI fixtures")
    p_prompt.add_argument("--case-json", default="", help="Path to custom case JSON or workspace_config.v1.json")
    p_prompt.add_argument("--product-memo", default="", help="Optional product feature or review memo for new/custom products")
    p_prompt.add_argument("--offer", default="", help="Verified price/discount/offer if any")
    p_prompt.add_argument(
        "--audio",
        choices=["auto_best", "muse_voice", "foley_tiktok_tts", "silent_demo_t4", "silent_beat_v0"],
        default="auto_best",
    )
    p_prompt.add_argument("--persona", choices=["auto_persona", "face_lock", "faceless_pov"], default="auto_persona")
    p_prompt.add_argument("--vessel", default="", help="Target format (AUTO / T1 / T2 / T3 / T4-A / T4-B)")
    p_prompt.add_argument("--ref-id", default="", help="Anatomized reference video id or @handle from prompt_selector_catalog.v1.json (or 'none')")
    p_prompt.add_argument("--ref-video", default="", help="Optional clean winning video URL/handle reference (auto-resolved to DNA if in catalog)")
    p_prompt.add_argument("--ref-note", default="", help="Optional custom reference note on what to trace")
    climax_grp = p_prompt.add_mutually_exclusive_group()
    climax_grp.add_argument("--climax-first", dest="climax_first", action="store_true", default=None, help="Force ON 0.0s climax flash-forward + whip_flash rewind")
    climax_grp.add_argument("--no-climax-first", dest="climax_first", action="store_false", help="Force OFF 0.0s climax flash-forward")
    p_prompt.add_argument("--list-options", action="store_true", help="List available cases, formats, and matched reference videos")
    p_prompt.add_argument("--json", action="store_true", help="Emit JSON output (for --list-options)")
    p_prompt.add_argument("--base-url", default=DEFAULT_BASE_URL)

    p_pdca = sub.add_parser("pdca", help="Run 48h MOL->MOA 1-variable PDCA diagnosis")
    p_pdca.add_argument("--product", required=True)
    p_pdca.add_argument("--views", type=int, required=True)
    p_pdca.add_argument("--likes", type=int, default=0)
    p_pdca.add_argument("--saves", type=int, default=0)
    p_pdca.add_argument("--orders", type=int, default=0)
    p_pdca.add_argument("--retention-2s", type=float, default=None)
    p_pdca.add_argument("--cliff-sec", type=float, default=None)
    p_pdca.add_argument("--product-ctr", type=float, default=None)
    p_pdca.add_argument("--channel", choices=["organic", "ad"], default="organic")
    p_pdca.add_argument("--gmv-roi", choices=["ok", "ng", "unknown"], default="unknown")
    p_pdca.add_argument("--prev-script", default="")
    p_pdca.add_argument("--base-url", default=DEFAULT_BASE_URL)

    p_audit = sub.add_parser("audit", help="Run Outer 4-Point Hard Guard check")
    p_audit.add_argument("--text", required=True)
    p_audit.add_argument("--case-id", default="")
    p_audit.add_argument("--offer-verified", action="store_true")
    p_audit.add_argument("--deadline-verified", action="store_true")
    p_audit.add_argument("--ranking-verified", action="store_true")
    p_audit.add_argument("--ugc-strict", action="store_true", help="Also check amateur UGC script quality (clichés & emoji spam)")

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    dispatch = {
        "sync": cmd_sync,
        "hooks": cmd_hooks,
        "benchmark": cmd_benchmark,
        "preflight": cmd_preflight,
        "cross-review": cmd_cross_review,
        "prompt": cmd_prompt,
        "pdca": cmd_pdca,
        "audit": cmd_audit,
    }
    return dispatch[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
