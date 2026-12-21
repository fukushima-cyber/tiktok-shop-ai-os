#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TikTok Shop × Meta Muse 2 Auto-Research, Case Database & Self-Learning Prompt Engine (`muse_studio.py` / OS v7.4)

Astra Round-4 Sign-Off Edition (v7.4):
  1) 根拠必須ゲート (`readiness: ready | needs_evidence | needs_identity`)：保護主張（朝/メイク前・ひと拭き・非粘着・よれ防止・水/油調理・素材・数値等）の原文含意テーブルと非包装トークン被覆率検証により、1単語一致（『箱は白色です』等）での偽装通過を完全遮断
  2) 説明欄を含むSKU識別＋内蔵一次検証案件（カームセブン30ml・センスウェア ホワイトムスク）の単位付与前フラッグシップ照合（通常登録・タイトル直書き・JSON取込の全経路で仕様矛盾を遮断）
  3) 21種の直交物理メカニック（冷菓スイーツの `steam` 自己衝突解消、練り香水の未確認質感削除、2m寝室コードの静止画・動画背景一致、夜用ケアの全KF/動画から昼光語を完全除去）
  4) 述語末の留保否定（`〜とは言えません`・`〜とは限らない`・`〜わけではない` 等）の極性保護＋水×油独立ストリップ解析（`水200mlと油小さじ2杯が必要` の水保持・`加水不要＋油大さじ1杯` の非加水厳密維持）
  5) 丸括弧付きRFC3986署名URL（`/item(1)?token=...`）と残存トークン引数の完全除去＋CLIアトミック保存（`ENOSPC` 保護）
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import hashlib
import html as html_lib
import ipaddress
import json
import math
import os
import re
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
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
AUTO_RESEARCH_BRAIN_PATH = DATA_DIR / "auto_research_brain.v1.json"
UGC_STRUCTURE_BRAIN_PATH = DATA_DIR / "ugc_structure_brain.v1.json"
BUILTIN_CASES_DB_PATH = DATA_DIR / "cases_db.v1.json"
DEFAULT_LOCAL_CASES_DB_PATH = Path("./ledger/cases_db.json")
DEFAULT_MEMORY_PATH = Path("./ledger/prompt_memory.json")

# --- 8 Hard Script-Quality Gates (EX-01..EX-10 + Legal Compliance) ---
PHARMA_NG_RE = re.compile(
    r"治る|治す|治った|完治|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|加齢臭が消える|"
    r"ニキビが治|毛穴が消|黒ずみが消|シミが消|肌荒れが治|皮膚病が治|貧血が治|痩せる|脂肪が燃える|病気が治|"
    r"絶対|必ず|誰でも|一晩で|"
    r"(効果|実感|満足|解決|改善)\s*(100%|１００％)|(100%|１００％)\s*(治|消|効|解決|改善|落ち)"
)
DISCLAIMER_NG_RE = re.compile(r"個人の感想です|個人差があります")
OFFER_WORD_RE = re.compile(
    r"[0-9０-９一二三四五六七八九十百千万,，]+\s*(?:円|銭)|一銭|[¥￥$＄]\s*[0-9０-９,，]+|(?<![A-Za-z])[0-9０-９]+\s*(?:yen|YEN|usd|USD|ドル)|"
    r"(?:[0-9０-９一二三四五六七八九十百千万億,，]+)\s*分の\s*(?:[0-9０-９一二三四五六七八九十百千万億,，]+)(?![0-9０-９一二三四五六七八九十百千万億,，]|\s*(?:ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|ml|mL|ML|Ml|l|L|ℓ|㍑|㎖|cc|㏄|kg|KG|Kg|㎏|g|G|㌘|mg|MG|Mg|㎎|cm|CM|㎝|㌢|mm|MM|㎜|m|M|㍍)(?![A-Za-z]))|[0-9０-９]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9０-９]+\s*の?(?:価格|値段|料金|金額|安さ)|"
    r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:[%％]|パーセント|ﾊﾟｰｾﾝﾄ|percent|pct)\s*(?:オフ|off|OFF|引き|割引|還元)|"
    r"[0-9０-９一二三四五六七八九十]+\s*割\s*(?:引|引き|オフ|off|OFF|安)|"
    r"セール|タイムセール|半額|はんがく|半値|割引|わりびき|値引き|ねびき|値下げ|ねさげ|バグ価格|激安|爆安|最安|格安|破格|特価|定価|通常価格|特別価格|限定価格|お試し価格|初回価格|キャンペーン価格|販売価格|お値段|ワンコイン|実質[0-9０-９無タ]|コスパ最強|お得|おとく|"
    r"無料|むりょう|(?<![ァ-ヶー])タダ(?:で|です|だ|にな|同然|[。、！!？?\s]|$)|ただで(?:もらえ|あげ|配|届|試|使)|無償|むしょう|(?<![0-9０-９,，.])[0０]\s*円|フリーサンプル|プレゼント|贈呈|進呈|全員に(?:配布|配っ|あげ|もらえ|当た)|申し込(?:んで|み|む|め)|"
    r"お代|おだい|代金|だいきん|お支払い?|おしはらい|いただきません|頂きません|払わなくて(?:いい|よい|OK|大丈夫)|"
    r"(?:お金|おかね|費用|ひよう|料金|りょうきん|代金|だいきん|お代|おだい|支払い?|しはらい|送料|手数料|追加料金|負担|財布|さいふ)[^。！？!?\n]{0,14}(?:かから(?:ない|ず)|かかりません|いら(?:ない|ず)|いりません|不要|必要(?:あり|な)|なし|無し|ゼロ|(?<![0-9０-９])[0０]|出さず|払わ)|(?:手出し|自己負担)(?:ゼロ|なし|(?<![0-9０-９])[0０])|"
    r"返金|へんきん|払い戻し|(?:全額|ぜんがく|お金|おかね|代金|だいきん|お代|料金)[^。！？!?\n]{0,12}(?:戻|もど|返|かえ)|お戻し|おもどし|お返し|おかえし|(?:気に入ら|合わな|満足でき)[^。！？!?\n]{0,14}(?:戻|もど|返|かえ)|全額(?:返|保証|バック|戻)|保証|ほしょう|補償|返品|へんぴん|交換(?:無料|対応|保証|でき|いたし|しま)|無条件で?(?:返品|交換)|(?:無償|無料|新品[にと])交換|(?:故障|破損|不良|不具合|壊れ|こわれ)[^。！？!?\n]{0,16}(?:新品|しんぴん|交換|こうかん|替え|かえ|お?届け|お?送り|発送|無償|無料)|新品を?(?:お?届け|お?送り|交換|発送)|クーリングオフ|リスクゼロ|ノーリスク|"
    r"(?:無料|日間|[0-9０-９一二三四五六七八九十]+日)の?(?:お試し|トライアル)|お試し(?:期間|セット|キャンペーン)|"
    r"特典|クーポン|おまけ|ノベルティ|キャッシュバック|ポイント(?:[0-9０-９]+倍|還元|バック|進呈|付与|付き)|送料(?:無料|込み|0円|負担なし|弊社負担)|手数料無料|セット割|まとめ買い割|[0-9０-９一二三]+個(?:買うと|購入で)|もう[1一](?:個|本|箱|袋|つ)(?:ついて|付いて|無料|おまけ|入っ)|"
    r"期間限定|数量限定|初回限定|WEB限定|Web限定|オンライン限定|先着[0-9０-９一二三四五六七八九十]*|締め切り|締切|しめきり|打ち切り|"
    r"[0-9０-９一二三四五六七八九十]+\s*(?:個|本|点|台|枚|セット|名|名様)\s*限定|限定\s*[0-9０-９一二三四五六七八九十]+\s*(?:個|本|点|台|枚|セット|名|名様)|"
    r"(?:今週末|今月末|今週|今月|今日|きょう|本日|明日|あした|明後日|今夜|今晩|こんや|こんばん|年内|連休)(?:だけ|まで|限り|限定|で終了|中に終了|終了|で締|で打ち切|です[。！!？?\s]*$)|[0-9０-９一二三四五六七八九十]+\s*月\s*[0-9０-９一二三四五六七八九十]+\s*日\s*まで|今(?:だけ|なら|週限り|月限り|日限り|すぐ買)|"
    r"在庫|ざいこ|ラスト\s*(?:[0-9０-９一二三四五六七八九十]+\s*(?:個|本|点|台|枚|箱|袋|セット|名)?|ワン)|"
    r"残り\s*(?:[0-9０-９一二三四五六七八九十]+\s*(?:日|日間|時間|分|秒|個|点|本|枚|箱|袋|セット|名|名様|枠)|わずか|僅か|あと少し)|のこり\s*(?:わずか|すこし|[0-9０-９一二三四五六七八九十]+)|"
    r"あと\s*[0-9０-９一二三四五六七八九十]+\s*(?:日|日間|時間|分|個|点|本|枚|箱|セット|名|枠)|"
    r"[0-9０-９一二三四五六七八九十]+\s*(?:日|日間|時間)(?:で終了|以内に終了|限定|限り)|"
    r"(?:販売|受付|期間|キャンペーン|セール|配布|公開).{0,6}終了|(?:まもなく|もうすぐ|予告なく)終了|(?:なくな|無くな)り次第|終了(?:です|します|間近|直前|寸前|前に)|"
    r"売り切れ|完売|品薄|(?:次回|再)入荷未定|早い者勝ち|はやいものがち|お早めに|"
    r"安(?:い|く|さ)|おかね|おさいふ|さいふを?ださず|いっさい.{0,8}(?:とら|とり|かか)|とりません|とらないよ?|おしまい(?:です|だ|だよ)|"
    r"もらえ(?:ます|るよ|る|ちゃう)|ぜんぶただ|(?<![ぁ-んァ-ヶー])ただ(?:です|だ|だよ|で|にな|[。、！!？?\s]|$)|"
    r"(?:あたらしい|しんぴん).{0,10}(?:おくり|おくっ|とどけ)|ぜんいんに?(?:くば|あげ|ぷれぜんと)|くばります|くばってる|"
    r"ねあげ|ねさげ|(?<![ぁ-ん])やすいよ"
)
SPEC_RECITATION_RE = re.compile(
    r"(整肌|保湿|美容|有効|配合|植物|天然)成分\s*[0-9０-９一二三四五六七八九十]+\s*(種|種類|つ|個)|"
    r"[0-9０-９一二三四五六七八九十]+\s*(つの|種の|種類|項目)?\s*フリー(処方)?|"
    r"[0-9０-９一二三四五六七八九十]+\s*無添加|"
    r"(香料|着色料|アルコール|パラベン|鉱物油|界面活性剤)など\s*[0-9０-９]|"
    r"特許(取得|構造|技術).{0,10}(配合|採用)|独自開発の.{0,10}処方"
)
BROCHURE_ADDON_RE = re.compile(
    r"なのも.{0,12}(理由|ポイント|魅力|特徴|嬉しい|心強い|人気の理由)|"
    r"さらに.{0,16}(配合|搭載|採用)|兼ね備え"
)
THIRD_PERSON_REVIEW_RE = re.compile(
    r"口コミ[でがはも]|評判[でのが]|という声|って声|らしいです|みんな使って"
)
WEAK_HOOK_OR_NARRATION_RE = re.compile(
    r"^(この|これ|ちょっと|まず|今日は|見て).{0,16}(ちょっと見て|見てみて|開けてみ|使ってみ|紹介し|レビューし)|"
    r"キャップを外して|箱を開けて|箱から出して|スポイトから落ちる"
)
AI_CLICHE_ENDING_RE = re.compile(
    r"((処方|設計|仕様|構造|成分|タイプ|特徴|理由|魅力)なの|"
    r"(広がるの|なじむの|伸びるの|使えるの|できるの|落ちるの|切れるの|入るの|すごいの|助かるの|てみたの|ってみたの|違うの)|"
    r"じゃん)[。！!\s]*$"
)
EC_SEO_SPAM_RE = re.compile(
    r"【\s*[^】]*(?:公式|送料|ポイント|ランキング|第?[0-9０-９]+(?:位|冠)|あす楽|即納|発送|出荷|営業日|ギフト対応|正規品|国内正規|メガ割|スーパーSALE|スーパーセール|お買い物マラソン|ブラックフライデー|セール|SALE|クーポン|割引|OFF|オフ|プレゼント|キャンペーン|新着|人気|話題|注目|おすすめ|定番|大好評|高評価|受賞|ベストコスメ|雑誌掲載|テレビ紹介)[^】]*\s*】|"
    r"送料無料|ポイント[0-9０-９]+倍|楽天.{0,8}1位|あす楽|即納|ギフト対応|Amazon\.co\.jp|[0-9]\+[0-9]★"
)

BANNED_SLOP_BUZZWORDS = (
    "8k", "4k", "hyper-realistic", "hyperrealistic", "unreal engine",
    "octane render", "masterpiece", "trending on artstation", "ultra hd",
    "award-winning", "photorealistic perfection",
)

GLOBAL_PHYSICS_SYMPTOMS = {
    "cut_morphed",
    "hand_finger_artifact",
    "liquid_physics_fake",
    "voice_cut_off",
    "voice_too_slow_or_flat",
    "unwanted_bgm_or_noise",
    "stray_text_artifact",
}

STEM_IMMEDIATE_NEGATION_RE = re.compile(
    r"^(?:なかった|ない|ず|ません|ることなく|なし|ゼロ|無かった)"
)

SKU_DISTINGUISHER_RE = re.compile(
    r"(?:(?:[0-9０-９]+(?:\s*と\s*|[^\S\r\n]+))?[0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+|[0-9０-９]+(?:\.[0-9０-９]+)?)\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|袋セット|本セット|個セット|点セット|mah|wh|ml|kg|mg|cm|mm|g|l|m|枚|個|本|粒|包|袋)|"
    r"ホワイトムスク|シトラス|ベルガモット|サボン|ラベンダー|ローズ|無香料|"
    r"ブラック|ホワイト|シルバー|グレー|ピンク|ブルー|ネイビー|ベージュ|ブラウン|"
    r"詰替|詰め替え|レフィル|夜用|朝用|メンズ|レディース|キッズ|犬用|猫用|[2-9２-９]点セット",
    re.I,
)

VARIANT_MODIFIER_WORDS = ("詰替", "詰め替え", "レフィル", "夜用", "朝用", "セット", "2点", "3点", "ミニ", "大容量", "メンズ", "キッズ", "犬用", "猫用")

ANGLE_ARCHETYPES: dict[str, dict[str, Any]] = {
    "skeptic_flip": {
        "id": "skeptic_flip",
        "universal_pattern": "G04",
        "label": "買う前の不安・思い込み反転型（G04）",
        "hook_formula": "買う前に迷う最大の懸念や日常の詰まりから入り実演で解決を見せる",
        "lighting": "Natural morning side-window daylight with slight mobile auto-exposure highlight roll-off on the sheer curtain edge, mixed with cool indoor apartment room bounce and honest ungraded color",
    },
    "gap_surprise": {
        "id": "gap_surprise",
        "universal_pattern": "G03",
        "label": "見た目・変化ギャップ実感型（G03）",
        "hook_formula": "第一印象の見た目と実際の使用感のギャップで指を止める",
        "lighting": "Crisp morning window daylight across an everyday lived-in counter with real contact shadow falloff, subtle mobile HDR shadow detail, and true-to-life ungraded color",
    },
    "morning_pain": {
        "id": "morning_pain",
        "universal_pattern": "G07",
        "label": "日常のイライラ場面ピンポイント解決型（G07）",
        "hook_formula": "誰もが経験した具体的な時間帯・場所のストレスから入る",
        "lighting": "Warm morning window sunlight raking across a lived-in Japanese home counter, natural shadow gradient, slight highlight clipping on bright window edges, and fine raw mobile sensor grain",
    },
    "stop_regret": {
        "id": "stop_regret",
        "universal_pattern": "G10",
        "label": "一度やめて戻った出戻りリピート本音型（G10）",
        "hook_formula": "一度離れたり他を試して結局これに戻った実体験で信頼を取る",
        "lighting": "Late-afternoon slanting window light entering a lived-in Japanese apartment room mixed with warm indoor household bulb bounce, true ungraded mobile camera colors",
    },
    "time_saving_hack": {
        "id": "time_saving_hack",
        "universal_pattern": "G07",
        "label": "迷いゼロ・ワンアクション時短習慣型（G07）",
        "hook_formula": "面倒だった複数工程がこれ1つで完結する気持ちよさを見せる",
        "lighting": "Bright everyday window daylight mixed with practical indoor ceiling illumination, deep natural room clarity, and unretouched surface micro-detail",
    },
    "sale_urgency": {
        "id": "sale_urgency",
        "universal_pattern": "G23",
        "label": "公式セール・期間限定特典決着型（G23・一次確認時のみ）",
        "hook_formula": "一次確認済みの特典・セール条件と実演を同時に提示する",
        "lighting": "Direct natural window daylight highlighting the real package surface and active texture with honest mobile camera dynamic range",
    },
}


def load_json(path: Path) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def atomic_write_text(path: Path, content: str) -> None:
    """Writes to a same-directory temp file, fsyncs, and atomically replaces target so ENOSPC never truncates an existing DB."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name = ""
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=str(path.parent),
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tf:
            tmp_name = tf.name
            tf.write(content)
            tf.flush()
            os.fsync(tf.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        if tmp_name:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
        raise


def save_json(path: Path, data: Any) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    atomic_write_text(path, payload)


def load_prompt_brain() -> dict[str, Any]:
    return load_json(PROMPT_BRAIN_PATH)


def load_research_brain() -> dict[str, Any]:
    return load_json(AUTO_RESEARCH_BRAIN_PATH)


_UGC_BRAIN_CACHE: dict[str, Any] = {}


def load_ugc_structure_brain() -> dict[str, Any]:
    if "v" not in _UGC_BRAIN_CACHE:
        _UGC_BRAIN_CACHE["v"] = load_json(UGC_STRUCTURE_BRAIN_PATH)
    return _UGC_BRAIN_CACHE["v"]


def fnv1a_32_hex(text: str) -> str:
    """UTF-8 byte-level 32-bit FNV-1a hash producing identical 8-char hex across Python and Browser JS."""
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def _norm_frac_div_slug(s: str) -> str:
    fw_map = str.maketrans("０１２３４５６７８９，", "0123456789,")
    s1 = re.sub(
        r"([0-9０-９]+)[^\S\r\n]+([0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+|[0-9０-９]*[\u00bc-\u00be\u2150-\u215f])",
        lambda m_m: m_m.group(1).translate(fw_map) + "and" + m_m.group(2),
        s or "",
    )
    return re.sub(
        r"([0-9０-９,，]+)\s*[/／⁄∕÷⧸╱]\s*([0-9０-９,，]+)",
        lambda m_f: m_f.group(1).translate(fw_map).replace(",", "")
        + "div"
        + m_f.group(2).translate(fw_map).replace(",", ""),
        s1,
    )


def _extract_sku_tokens(text: str) -> set[str]:
    norm = re.sub(r"\s+", "", _norm_cap_numeric_str(text or "").lower()).translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    return set(SKU_DISTINGUISHER_RE.findall(norm))


def compute_sku_case_id(product: str, brand: str = "", formal_name: str = "", allow_builtin_alias: bool = True) -> str:
    norm_b = re.sub(r"[\s　・/／⁄∕÷⧸╱\-_()（）]+", "", (brand or "").strip().lower())
    raw_p_slug = _norm_frac_div_slug((formal_name or product or "").strip())
    norm_p = re.sub(r"[\s　・/／⁄∕÷⧸╱\-_()（）]+", "", raw_p_slug.lower())
    norm_full = (norm_b + norm_p) if (norm_b and not norm_p.startswith(norm_b)) else norm_p
    sku_key = f"{norm_b}::{norm_p}"

    if allow_builtin_alias:
        # Strict canonical built-in aliases ONLY when no custom text/variant overrides them
        calm7_aliases = {
            "カームセブン", "kinuiカームセブン", "キヌユイカームセブン",
            "カームセブン30ml", "kinuiカームセブン30ml",
            "カームセブンスージングセラム", "kinuiカームセブンスージングセラム",
            "カームセブンスージングセラム30ml", "kinuiカームセブンスージングセラム30ml",
            "calm7", "kinuicalm7", "calm730ml",
        }
        if norm_full in calm7_aliases or norm_p in calm7_aliases:
            return "calm7"

        senseware_wm_aliases = {
            "センスウェアホワイトムスク", "maginaセンスウェアホワイトムスク",
            "センスウェア練り香水ホワイトムスク", "maginaセンスウェア練り香水ホワイトムスク",
            "センスウェアバーム練り香水ホワイトムスク", "maginaセンスウェアバーム練り香水ホワイトムスク",
            "sensewarewhitemusk", "maginasensewarewhitemusk",
        }
        if norm_full in senseware_wm_aliases or norm_p in senseware_wm_aliases:
            return "senseware_whitemusk"

    base_label = raw_p_slug
    raw_combo = (
        base_label
        if (brand and base_label.lower().startswith(brand.strip().lower()))
        else f"{brand}_{base_label}"
    ).strip("_ ").lower()
    has_non_ascii = bool(re.search(r"[^\x00-\x7F]", f"{brand}{product}{formal_name}"))
    ascii_slug = re.sub(r"[^a-z0-9]+", "_", raw_combo).strip("_")
    if ascii_slug and re.match(r"^[0-9_]+$", ascii_slug):
        ascii_slug = f"case_{ascii_slug}"
    digest = fnv1a_32_hex(sku_key)

    if not has_non_ascii and len(ascii_slug) >= 4:
        return f"{ascii_slug[:28]}_{digest[:6]}"
    prefix = f"{ascii_slug[:16]}_" if ascii_slug else "case_"
    return f"{prefix}{digest}"


def load_builtin_cases_map() -> dict[str, dict[str, Any]]:
    by_id: dict[str, dict[str, Any]] = {}
    if BUILTIN_CASES_DB_PATH.is_file():
        builtin = load_json(BUILTIN_CASES_DB_PATH)
        for c in builtin.get("cases") or []:
            by_id[c["case_id"]] = c
    return by_id


def load_merged_cases_db(local_db_path: Path | None = None) -> dict[str, dict[str, Any]]:
    by_id = load_builtin_cases_map()
    if local_db_path and local_db_path.is_file():
        local_data = load_json(local_db_path)
        for c in local_data.get("cases") or []:
            cid = c["case_id"]
            # Never allow an unready/pending draft to hide a verified ready built-in flagship case!
            if cid in by_id and by_id[cid].get("readiness") == "ready" and c.get("readiness") != "ready":
                continue
            by_id[cid] = c
    return by_id


def _norm_key(s: str) -> str:
    return re.sub(r"[\s　・/／⁄∕÷⧸╱\-_()（）]+", "", _norm_frac_div_slug(s or "").lower())


def find_case_in_db(
    cases_map: dict[str, dict[str, Any]],
    case_id: str = "",
    product: str = "",
    brand: str = "",
) -> dict[str, Any] | None:
    """3-Tier SKU-Safe Lookup: 1) exact case_id -> 2) exact SKU (variant-consistent) -> 3) unique non-conflicting partial."""
    if case_id and case_id in cases_map:
        return cases_map[case_id]
    q_prod = _norm_key(product)
    q_brand = _norm_key(brand)
    if not q_prod:
        return None

    q_sku_tokens = _extract_sku_tokens(f"{brand} {product}")
    q_full = q_brand + q_prod

    # Tier 2A: Exact formal_name match (or exact product match when no conflicting SKU tokens exist)
    for c in cases_map.values():
        cb = _norm_key(c.get("brand", ""))
        cp = _norm_key(c.get("product", ""))
        cf = _norm_key(c.get("formal_name", ""))
        c_tokens = _extract_sku_tokens(f"{c.get('brand', '')} {c.get('formal_name', '')} {c.get('product', '')}")
        if q_sku_tokens and c_tokens and q_sku_tokens != c_tokens and q_prod not in {cf, cb + cf}:
            continue
        if q_brand and cb == q_brand and (q_prod in {cp, cf} or q_full in {cb + cp, cb + cf}):
            return c
        if not q_brand and q_full in {cf, cb + cf}:
            return c

    # Tier 2B: Exact product match only when unambiguous and SKU tokens don't conflict
    exact_prod_hits = []
    for c in cases_map.values():
        if q_brand and _norm_key(c.get("brand", "")) != q_brand:
            continue
        if q_prod not in {_norm_key(c.get("product", "")), _norm_key(c.get("formal_name", ""))}:
            continue
        c_tokens = _extract_sku_tokens(f"{c.get('formal_name', '')} {c.get('product', '')}")
        if q_sku_tokens and c_tokens and not q_sku_tokens.issubset(c_tokens):
            continue
        exact_prod_hits.append(c)
    if len(exact_prod_hits) == 1:
        return exact_prod_hits[0]

    # Tier 3: Guarded unambiguous partial match (blocks 30ml vs 50ml, Citrus vs White Musk, Refill vs Main)
    if len(q_prod) < 4:
        return None
    candidates: list[dict[str, Any]] = []
    for c in cases_map.values():
        cb = _norm_key(c.get("brand", ""))
        if q_brand and cb and cb != q_brand and q_brand not in q_prod:
            continue
        cp = _norm_key(c.get("product", ""))
        cf = _norm_key(c.get("formal_name", ""))
        full_c = cb + cf
        if "＆" in c.get("product", "") and "＆" not in product and "&" not in product:
            continue
        mod_conflict = any((mv in product) != (mv in (c.get("product", "") + c.get("formal_name", ""))) for mv in VARIANT_MODIFIER_WORDS)
        if mod_conflict:
            continue
        c_tokens = _extract_sku_tokens(f"{c.get('formal_name', '')} {c.get('product', '')}")
        if q_sku_tokens and c_tokens and q_sku_tokens != c_tokens:
            continue
        if q_prod in cp or q_prod in full_c or (len(cp) >= 4 and cp in q_prod and not q_sku_tokens):
            candidates.append(c)

    if len(candidates) == 1:
        return candidates[0]
    return None


def upsert_case_to_db(case_record: dict[str, Any], target_db_path: Path) -> Path:
    if target_db_path.is_file():
        db_obj = load_json(target_db_path)
    else:
        db_obj = {
            "schema": "muse2.cases_db.v1",
            "updated_at": "",
            "cases": [],
        }
    db_obj["updated_at"] = dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    cases_list: list[dict[str, Any]] = db_obj.get("cases") or []
    replaced = False
    for idx, existing in enumerate(cases_list):
        if existing.get("case_id") == case_record["case_id"]:
            cases_list[idx] = case_record
            replaced = True
            break
    if not replaced:
        cases_list.append(case_record)
    db_obj["cases"] = cases_list
    save_json(target_db_path, db_obj)
    return target_db_path


# ============================================================================
# SECURITY, TITLE SANITIZER, POLARITY-SAFE EVIDENCE PARSER & AUTO-RESEARCH
# ============================================================================

def is_safe_public_url(url: str) -> tuple[bool, str]:
    """Blocks private IPs, localhost, .invalid, and signed/token URLs from external reader forwarding."""
    if not url:
        return False, "URL未指定"
    try:
        parsed = urllib.parse.urlparse(url.strip())
    except Exception:
        return False, "URL形式が不正です"
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False, "http:// または https:// から始まる公開URLを指定してください"
    host = parsed.hostname.lower()
    if host in {"localhost", "example.com", "www.example.com", "example.org", "example.net"} or host.endswith((".local", ".internal", ".invalid", ".test")):
        return False, f"非公開またはサンプルドメイン ({host}) は商品ページとして取得できません"
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False, "プライベートIPアドレスへの接続は禁止されています"
    except ValueError:
        pass
    if re.search(r"(?:^|&)(?:X-Amz-Signature|Signature|sig|token|access_token|auth|api_key|secret)=", parsed.query, re.I):
        return False, "署名・トークン付きURLの外部読取転送を遮断しました"
    return True, ""


def scrub_urls_from_raw_text(text: str) -> str:
    """Removes embedded http(s)/www URLs (including parenthesized paths like /item(1)?token=dummy) and residual query/token parameters."""
    if not text:
        return ""

    def _strip_url_match(m: re.Match[str]) -> str:
        u = m.group(0)
        rest = ""
        while u.endswith(")") and u.count(")") > u.count("("):
            u = u[:-1]
            rest = ")" + rest
        return " " + rest

    out = re.sub(r"(?:https?://|www\.)[^\s　<>「」『』【】（）\"']+", _strip_url_match, text, flags=re.I)
    out = re.sub(
        r"(?:\?[A-Za-z0-9_\-%=&.~]+|\b(?:X-Amz-[A-Za-z\-]+|Signature|sig|token|access_token|refresh_token|auth|api_key|apikey|secret)=[^\s　<>「」『』【】（）()\"',、。]+)",
        " ",
        out,
        flags=re.I,
    )
    out = re.sub(r"\(\s*\)|（\s*）", " ", out)
    return out


def strip_ec_nav_noise(text: str, r_brain: dict[str, Any]) -> str:
    out = scrub_urls_from_raw_text(text or "")
    for phrase in r_brain.get("ec_nav_noise_phrases", []):
        if phrase in {"送料別", "送料無料"}:
            continue
        out = out.replace(phrase, " ")
    out = re.sub(r"ポイント[0-9０-９]+倍|送料無料(?!\s*[（(])|送料別(?!途|\s*[:：＝=]|\s*[（(]?\s*(?:税込\s*|約\s*)?[0-9０-９])", " ", out)
    return re.sub(r"[ \t]{2,}", " ", out).strip()


LONGEST_UNIT_QTY_RE = re.compile(
    r"(?:^|(?<=[\s　|｜(（])|(?<![0-9０-９])(?<=[/／]))"
    r"(?:(?:[0-9０-９一二三四五六七八九十]+\s*と\s*)?[0-9０-９一二三四五六七八九十百千万,，]+\s*分の\s*[0-9０-９一二三四五六七八九十百千万,，]+|[0-9０-９]+(?:\.[0-9０-９]+)?[eEｅＥ][+＋\-－−]?[0-9０-９]+|(?:[0-9０-９]+(?:\s*と\s*|[^\S\r\n]+))?[0-9０-９,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9０-９,，]+|[0-9０-９]*(?:\s*と\s*|[^\S\r\n]+)?[\u00bc-\u00be\u2150-\u215f]|[1-9１-９][0-9０-９]{0,2}(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]+)[0-9０-９]{3})+(?:\.[0-9０-９]+)?|[0-9０-９]+(?:\.[0-9０-９]+)?)\s*"
    r"(?:枚入り|枚入|個入り|個入|粒入り|粒入|袋セット|本セット|個セット|点セット|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|mAh|mah|Wh|kcal|mL|ML|ml|kg|mg|cm|mm|W|L|ℓ|㍑|㎖|㎎|㎏|㎝|㎜|㌘|㌢|㍍|㏄|g|m|枚|個|本|粒|包|袋)"
    r"(?=$|[\s　/／|｜,、)）】\]])",
    re.I,
)


def clean_ec_product_title(raw_title: str, explicit_brand: str = "", r_brain: dict[str, Any] | None = None) -> tuple[str, str, str]:
    """
    Returns (detected_brand, spoken_product, formal_name_with_sku_variant):
      - formal_name preserves capacity/scent/color/pack-variant (e.g. 'C 美容液 30ml' vs 'C 美容液 50ml') so SKUs never collide!
      - spoken_product strips longest-first units ('5000mAh', '70枚入り'), version numbers ('2.0'), and color suffixes ('ブラック') cleanly with ZERO leftover fragments ('Ah', 'り').
    """
    brain = r_brain or load_research_brain()
    txt = _preprocess_multiline_spec_body(html_lib.unescape(raw_title or "")).strip()
    txt = re.sub(r"[\r\n\u2028\u2029\v\f\t]+", " ", txt)

    # Strip mall prefixes first
    txt = re.sub(r"^(?:Amazon(?:\.co\.jp|\.com)?|楽天市場|Yahoo!ショッピング|Qoo10)\s*[:：\-|｜]\s*", " ", txt, flags=re.I)
    txt = re.sub(r"\[Qoo10\]|\b[0-9]\+[0-9][★☆♪✨]*", " ", txt, flags=re.I)

    detected_brand = explicit_brand.strip()
    if not detected_brand:
        b_match = re.search(r"【\s*([A-Za-z0-9ァ-ヶー＆&・]{2,18})(?:\s*公式)?\s*】", txt)
        if b_match:
            cand = b_match.group(1)
            if not re.search(
                r"公式|送料|ポイント|限定|セール|ランキング|位|セット|無料|クーポン|発送|正規品|メガ割|Qoo10|Amazon|楽天|"
                r"詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル|お試し|トライアル|ミニ|大容量|サンプル|試供品|別売|付属|同梱|旧",
                cand,
                re.I,
            ):
                detected_brand = cand

    raw_has_refill_tag = bool(
        re.search(r"詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル", txt)
        and not re.search(r"(?:詰め替え|詰替|レフィル|リフィル)[^】）)\s]{0,6}(?:別売|なし|不可|非対応)", txt)
    )

    # Apply SEO noise patterns EXCEPT unit quantities first so formal_name keeps '30ml' vs '50ml'
    cleaned_keep_units = txt
    for pat in brain.get("ec_title_noise_patterns", [])[:-1]:
        cleaned_keep_units = re.sub(pat, " ", cleaned_keep_units, flags=re.I)

    cleaned_keep_units = re.sub(r"[★☆♪✨※]+", " ", cleaned_keep_units)
    cleaned_keep_units = re.sub(r"^[！!:：\-|｜/／・\s　]+", "", cleaned_keep_units)
    protected_title = re.sub(
        r"([0-9０-９][^\S\r\n]*)([/／])([^\S\r\n]*[0-9０-９])",
        lambda m_fs: m_fs.group(1) + ("\ue0f0" if m_fs.group(2) == "/" else "\ue0f1") + m_fs.group(3),
        cleaned_keep_units,
    )
    protected_title = re.sub(
        r"((?:ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|mm|㎜|m|㍍|リットル|グラム|メートル)[^\S\r\n]*)([/／])([^\S\r\n]*[0-9０-９.,，]+(?![^\S\r\n]*(?:円|税込|税抜|枚|個|粒|包|袋|本|セット|mAh|Wh|W|kcal|g|kg|mg|ml|mL|L|cm|mm)))",
        lambda m_fs: m_fs.group(1) + ("\ue0f0" if m_fs.group(2) == "/" else "\ue0f1") + m_fs.group(3),
        protected_title,
        flags=re.I,
    )
    segments = [
        s.replace("\ue0f0", "/").replace("\ue0f1", "／").strip(" 　-―—–/／|｜・:：,、！!")
        for s in re.split(r"[｜|/／]| - | ― ", protected_title)
    ]
    segments = [s for s in segments if len(s) >= 2 and s.lower() not in {"ビューティー", "コスメ", "家電", "食品", "ファッション"}]
    formal_raw = segments[0] if segments else re.sub(r"\s+", " ", cleaned_keep_units).strip()
    formal_no_parens = re.sub(r"\s*[（(][^）)]{1,56}[）)]", " ", formal_raw)
    formal_no_parens = re.sub(r"\s*[（(][^）)]*$", " ", formal_no_parens)
    formal = re.sub(r"\s{2,}", " ", formal_no_parens).strip() or re.sub(r"\s{2,}", " ", formal_raw).strip()
    formal_norm_chk = _norm_cap_numeric_str(formal)
    if _has_malformed_sep_cap(formal_norm_chk):
        formal = re.sub(r"\s{2,}", " ", _strip_malformed_sep_cap(formal_norm_chk)).strip()
    if raw_has_refill_tag and formal and not re.search(r"詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル", formal):
        formal = f"{formal} 詰め替え"

    if not detected_brand:
        lead_en = re.match(r"^([A-Za-z][A-Za-z0-9&\-]{0,15})\s+(.{2,})$", formal)
        if lead_en and lead_en.group(1).upper() not in {"USB", "LED", "UV", "SPF", "PA", "TYPE", "CICA"}:
            detected_brand = lead_en.group(1).strip()

    # Now build spoken_product by removing longest-first unit quantities, trailing version digits, and color/generic suffixes
    for_spoken = LONGEST_UNIT_QTY_RE.sub(" ", formal)
    for_spoken = re.sub(r"\s{2,}", " ", for_spoken).strip()

    generic_or_spec_tail = {
        "美容液", "導入美容液", "化粧水", "乳液", "トナーパッド", "フェイスマスク", "シートマスク",
        "韓国コスメ", "スキンケア", "練り香水", "香水", "モバイルバッテリー", "急速充電器",
        "充電ケーブル", "お取り寄せ", "メンズ", "レディース", "小型", "直挿し", "軽量",
        "無香料", "ストレッチ", "ストレート", "2点セット", "3点セット",
        "ブラック", "ホワイト", "シルバー", "グレー", "ピンク", "ブルー", "ネイビー", "ベージュ", "ブラウン",
    }
    tokens = [t for t in for_spoken.split(" ") if t]
    if detected_brand and tokens and tokens[0].lower() == detected_brand.lower() and len(tokens) >= 2:
        tokens = tokens[1:]
    tech_only_prefixes = {"usb", "usb-c", "type-c", "led", "uv", "spf", "pa", "type", "cica"}
    while len(tokens) >= 2 and (
        tokens[-1] in generic_or_spec_tail
        or re.match(r"^(?:ver\.?[0-9]+(?:\.[0-9]+)?|[0-9]+\.[0-9]+)$", tokens[-1], re.I)
    ) and len("".join(tokens[:-1])) >= 3 and " ".join(tokens[:-1]).lower() not in tech_only_prefixes:
        tokens.pop()

    short_tokens: list[str] = []
    for tk in tokens:
        if len("".join(short_tokens)) >= 16 and len(short_tokens) >= 1:
            break
        short_tokens.append(tk)
    spoken = " ".join(short_tokens).strip() or for_spoken[:20] or formal[:20]
    return detected_brand, spoken, formal[:56]


def fetch_url_evidence(url: str, timeout_sec: int = 7) -> dict[str, Any]:
    result: dict[str, Any] = {
        "url": url,
        "ok": False,
        "method": "none",
        "title": "",
        "brand": "",
        "price": "",
        "description": "",
        "reviews": [],
        "body_text": "",
        "error": "",
    }
    safe_ok, safe_err = is_safe_public_url(url)
    if not safe_ok:
        result["error"] = safe_err
        return result

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
        "Accept-Language": "ja,en-US;q=0.8,en;q=0.6",
    }

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw_bytes = resp.read(450_000)
            ctype = resp.headers.get("Content-Type", "")
        enc_m = re.search(r"charset=([A-Za-z0-9_\-]+)", ctype, re.I)
        enc = enc_m.group(1) if enc_m else "utf-8"
        html_str = raw_bytes.decode(enc, errors="replace")

        if re.search(r"captcha|verify you are human|ロボットではない|Cloudflare Turnstile", html_str[:6000], re.I) and len(html_str) < 15000:
            result["error"] = "対象サイト側のアクセス保護（CAPTCHA等）により自動読取を停止しました。ページ本文コピペまたはMuse Web検索を使ってください。"
            return result

        t_m = re.search(r"<title[^>]*>(.*?)</title>", html_str, re.I | re.S)
        if t_m:
            result["title"] = html_lib.unescape(re.sub(r"\s+", " ", t_m.group(1))).strip()
        for meta_pat in (
            r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']',
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']description["\']',
        ):
            m_d = re.search(meta_pat, html_str, re.I)
            if m_d:
                result["description"] = html_lib.unescape(m_d.group(1)).strip()
                break

        for ld_m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html_str, re.I | re.S):
            try:
                ld_obj = json.loads(ld_m.group(1).strip())
            except Exception:
                continue
            nodes = ld_obj if isinstance(ld_obj, list) else (ld_obj.get("@graph") or [ld_obj])
            for nd in nodes:
                if not isinstance(nd, dict):
                    continue
                if "Product" in str(nd.get("@type") or ""):
                    if not result["title"] and nd.get("name"):
                        result["title"] = str(nd["name"])
                    br = nd.get("brand")
                    if isinstance(br, dict) and br.get("name"):
                        result["brand"] = str(br["name"])
                    elif isinstance(br, str):
                        result["brand"] = br
                    if nd.get("description") and not result["description"]:
                        result["description"] = str(nd["description"])
                    offers = nd.get("offers")
                    if isinstance(offers, list) and offers:
                        offers = offers[0]
                    if isinstance(offers, dict) and offers.get("price") is not None:
                        result["price"] = str(offers["price"])
                    revs = nd.get("review") or []
                    if isinstance(revs, dict):
                        revs = [revs]
                    for rv in revs[:25]:
                        if isinstance(rv, dict):
                            body = rv.get("reviewBody") or rv.get("description") or ""
                            if body:
                                result["reviews"].append(str(body).strip())

        stripped = re.sub(r"<(script|style|noscript|svg|header|footer|nav)[^>]*>.*?</\1>", " ", html_str, flags=re.I | re.S)
        stripped = re.sub(r"<[^>]+>", " ", stripped)
        stripped = html_lib.unescape(re.sub(r"\s+", " ", stripped)).strip()
        result["body_text"] = stripped[:18000]
        if len(stripped) >= 180 or result["description"]:
            result["ok"] = True
            result["method"] = "direct_html"
            return result
    except Exception as exc:
        result["error"] = f"direct fetch failed: {exc}"

    # Jina Reader fallback ONLY for verified public URLs
    try:
        j_req = urllib.request.Request("https://r.jina.ai/" + url, headers=headers)
        with urllib.request.urlopen(j_req, timeout=timeout_sec) as resp:
            md_txt = resp.read(250_000).decode("utf-8", errors="replace")
        if len(md_txt.strip()) >= 160 and "captcha" not in md_txt[:2000].lower():
            t_line = re.search(r"^Title:\s*(.+)$", md_txt, re.M)
            if t_line and not result["title"]:
                result["title"] = t_line.group(1).strip()
            result["body_text"] = md_txt[:18000]
            result["ok"] = True
            result["method"] = "jina_reader"
            result["error"] = ""
    except Exception as exc:
        if not result["error"]:
            result["error"] = f"reader fetch failed: {exc}"
    return result


def strip_negated_correction_spans(text: str) -> str:
    """
    Rewrites or removes explicitly negated antecedents in corrective contrast ('XではなくY' / 'XじゃなくY'):
      - Bare entity contrast: '水ではなく油...' -> '水は使わず、油...', '油ではなく水...' -> '油は使わず、水...'
      - Entity-preserving quantity correction: '水100mlではなく(水)?200ml' -> '水200ml', '油大さじ1杯ではなく(油)?小さじ1杯' -> '油小さじ1杯'
      - General spec/feature correction: '2mではなく30cm' -> '30cm', '編み込みではなくナイロン' -> 'ナイロン', '無香料ではなくシトラス' -> 'シトラス'
      - Preserves hedged denials ('わけではなく') and additive coordinators ('だけでなく', 'ばかりでなく').
    """
    s = text or ""
    if "ではなく" not in s and "じゃなく" not in s:
        return s
    s = re.sub(
        r"(?<![ァ-ヶー一-龠0-9０-９A-Za-z])(?:お?水|加水)[をがはも]?(?:では|じゃ)なく(?:て)?[、，\s]*(?=(?!\s*(?:[0-9０-９]|お?水|加水|お湯|熱湯))[^\s。！？!?\n\r])",
        "水は使わず、",
        s,
    )
    s = re.sub(
        r"(?<![ァ-ヶー一-龠0-9０-９A-Za-z])(?:サラダ)?油[をがはも]?(?:では|じゃ)なく(?:て)?[、，\s]*(?=(?!\s*(?:大さじ|小さじ|[0-9０-９]|(?:サラダ)?油))[^\s。！？!?\n\r])",
        "油は使わず、",
        s,
    )
    qty_corr_re = re.compile(
        r"((?:お?水|加水量?|お湯|熱湯|(?:サラダ)?油)[をがはも]?\s*)"
        r"(?:(?:大さじ|小さじ)\s*(?:[0-9０-９]+\s*と\s*[0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+|[0-9０-９一二三]+(?:\.[0-9０-９]+|\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+)?)\s*(?:杯半|杯)?|"
        r"(?:[0-9０-９]+\s*と\s*[0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+|[0-9０-９一二三]+(?:\.[0-9０-９]+|\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+)?)\s*(?:ml|mL|L|cc|カップ半|カップ|g|kg|mg|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|秒|分|枚|粒|本|杯半|杯))"
        r"[にでとへを]?(?:では|じゃ)なく(?:て)?[、，\s]*"
    )
    s = qty_corr_re.sub(
        lambda m: "" if re.match(r"^(?:お?水|加水|お湯|熱湯|(?:サラダ)?油)", s[m.end():]) else m.group(1),
        s,
    )
    s = re.sub(
        r"[0-9０-９]+\s*と\s*[0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+\s*(?:mAh|mah|Wh|kcal|ml|mL|ML|L|ℓ|㎖|cc|kg|㎏|g|mg|㎎|cm|㎝|センチ|mm|㎜|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|時間|分|秒|カップ|杯|枚|個|粒|包|袋|本)[にでとへを]?(?:では|じゃ)なく(?:て)?[、，\s]*(?=[^\s。！？!?\n\r])",
        "",
        s,
        flags=re.I,
    )
    s = re.sub(
        r"([^。！？!?\n\r、，はがもをにへでと（()）「」]{1,28}?)(?<!わけ)(?<!だけで)(?<!ばかりで)[にでとへを]?(?:では|じゃ)なく(?:て)?[、，\s]*(?=[^\s。！？!?\n\r])",
        "",
        s,
    )
    return s


_NON_PROD_VOL_WT_PAT = r"[0-9]+(?:\.[0-9]+)?\s*(?:ml|mL|L|cc|mg|g|kg)(?![A-Za-z])"
NON_PRODUCT_QTY_SPAN_RE = re.compile(
    rf"(?:(?<!天然)(?<!炭酸)(?<!精製)(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?:量)?(?!餃子)|加水量?|差し水|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳|"
    rf"(?:サラダ|ごま|オリーブ)?(?<!醤)(?<!しょう)(?<!ラー)油|オイル|醤油|しょうゆ|しょう油|料理酒|みりん|だし|出汁|タレ|たれ|つけだれ|調味料|砂糖|塩)"
    rf"(?:(?:や|と|・|または|又は)(?:お?水|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳))*"
    rf"\s*(?:の(?:量|分量))?\s*(?:[をはがもにでと、，:：＝=（(]\s*)*(?:約|およそ)?\s*"
    rf"{_NON_PROD_VOL_WT_PAT}(?:\s*(?:から|〜|~|～|\-|または|又は|あるいは|と|や|・)\s*{_NON_PROD_VOL_WT_PAT})*"
    r"|"
    rf"{_NON_PROD_VOL_WT_PAT}\s*[）)]*\s*"
    r"(?:の\s*(?:(?<!天然)(?<!炭酸)(?<!精製)(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳|(?:サラダ|ごま)?油|醤油)|"
    r"(?:を|に|へ|ほど|程度|くらい|ぐらい)?\s*(?:加え|入れ|足し|足す|注い|注ぎ|注ぐ|ひい|引い|ひく|引く|混ぜ|溶か|割っ|割り|沸か)|"
    r"で\s*(?:蒸し焼き|溶か|割っ|割り|希釈|薄め))"
    r"|"
    r"(?:梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|台紙)"
    r"(?:のみ|単体|込み|込|時|用|全体)?(?:の?(?:重量|重さ|総重量|質量|容量|サイズ|寸法|外寸|内寸|幅|横幅|縦|高さ|長さ|全長|奥行き?|奥行|厚み?|厚さ|直径|三辺合計))?"
    r"\s*(?:[はがもをにで、，:：＝=（(]\s*)*(?:幅|横幅|縦|高さ|長さ|全長|奥行き?|奥行|厚み?|厚さ|直径)?\s*(?:約|およそ)?\s*"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|ml|mL|L|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"(?:空き?(?:瓶|容器|ボトル|缶|箱|ケース|チューブ|ジャー)|(?:キャップ|フタ|ふた|蓋|スポイト|ポンプ|ノズル|スパチュラ|ピンセット|計量スプーン))"
    r"(?:の?(?:重量|重さ|総重量|質量|容量|サイズ|寸法|長さ|高さ|幅|直径))?\s*(?:[はがもをにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|ml|mL|cc|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"(?:容器|ボトル|瓶|缶|箱|袋|ケース)(?:(?:のみ|単体|込み|込|だけ)|の?(?:重量|重さ|総重量|質量|サイズ|寸法|外寸|内寸|幅|横幅|縦|高さ|長さ|全長|奥行き?|奥行|厚み?|厚さ|直径))"
    r"\s*(?:[はがもをにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"箱\s*(?:[はがもをにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])\s*"
    r"(?:[（(]\s*(?:梱包|発送|配送|外箱|化粧箱|内箱|箱|パッケージ|包装|容器|ボトル|風袋)[^）)]*[）)]|の\s*(?:外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|容器))"
    r"|"
    r"(?:総|全体|本体|商品|製品|容器|ボトル|瓶|缶)?(?:の)?(?<!正味)(?<!内容)(?:重量|重さ|質量)\s*(?:[はがもをにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg)(?![A-Za-z])"
    r"|"
    r"(?:1|一)(?:個|粒|枚|包|切れ|切)(?:あたり|当たり|につき|分)?(?:の?(?:重さ|重量|質量|内容量|容量|サイズ|長さ|大きさ|目安量?|分量|量))?\s*"
    r"(?:[はがもをにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|ml|mL|cc|cm|センチ|mm)(?![A-Za-z])"
    r"|"
    r"(?:1|一)(?:回|食|人前|杯|日|滴)(?:あたり|当たり|分|につき)?\s*(?:の?(?:使用量|目安量?|摂取量|分量|量|重さ|重量))?\s*(?:[をはがもにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:ml|mL|L|cc|mg|g|kg|粒(?!入り|入)|包|袋(?!セット)|枚(?!入り|入)|滴|回)(?![A-Za-z])"
    r"|"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋|食|杯|回|人前|cm|mm)(?![A-Za-z])\s*[）)]*\s*(?:あたり|当たり|につき|単価)"
    r"|"
    r"[0-9,]+(?:\.[0-9]+)?\s*円(?:\s*[（(]税込[)）])?\s*[/／]\s*[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋)(?![A-Za-z])"
    r"|"
    r"(?:栄養成分(?:表示)?)\s*[（(:：はがも、，\s]*[0-9]+(?:\.[0-9]+)?\s*(?:g|mg|ml|mL)(?:\s*(?:あたり|当たり))?[）)]?"
    r"|"
    r"(?:たんぱく質|タンパク質|蛋白質|脂質|炭水化物|糖質|糖類|食物繊維|食塩相当量|塩分(?:相当量)?|ナトリウム|カルシウム|鉄分|亜鉛|マグネシウム|カリウム|コラーゲン|ヒアルロン酸|カフェイン|ポリフェノール)"
    r"\s*(?:[はがもを、，:：＝=（(]\s*)*(?:約|およそ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg)(?![A-Za-z])"
    r"|"
    r"(?:1|一)(?:個|粒|枚|包|本|袋|切|切れ|回|日|食|杯|人前)(?:あたり|当たり|につき|分|の?(?:価格|値段|料金|単価|コスト))?\s*"
    r"(?:[はがもで、，:：＝=（(\s])*(?:税込\s*|税抜\s*|約\s*|およそ\s*)*[0-9,]+(?:\.[0-9]+)?\s*円"
    r"|"
    r"[0-9]+\s*(?:粒|包|袋|枚|滴)\s*(?:ずつ|程度|ほど|くらい|ぐらい|を目安|が|でも|(?:を|ずつ)?\s*(?:飲|噛|なめて|溶か|手にと|手に取|取り出し))"
    r"|"
    r"(?:幅|横幅|縦|高さ|奥行き?|奥行|厚み?|厚さ|直径|外径|内径|口径|底径|全高|全幅|外寸|内寸|三辺合計|マチ|身幅|着丈|袖丈|肩幅|股下|総丈|ウエスト|ヒップ)"
    r"\s*(?:[はがもを、，:：＝=（(]\s*)*(?:約|およそ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"(?:身長|体重|耐荷重)\s*[:：はがもをで]?\s*(?:約|およそ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:cm|センチ|mm|メートル|m|kg|g)(?![A-Za-z])"
    r"|"
    r"(?:フライパン|鍋|お皿|食洗機|庫内|(?:スマホ)?ケース|コンセント|ベッド|枕元|外箱|化粧箱|段ボール|ダンボール)(?:の(?:直径|サイズ|高さ|幅|奥行き|厚さ|厚み)|から|まで)\s*(?:[をはがもにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"(?:直径|高さ|幅|奥行き|厚さ|厚み|サイズ)?\s*[0-9]+(?:\.[0-9]+)?\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])\s*の\s*(?:フライパン|鍋|お皿|食洗機|庫内|(?:スマホ)?ケース|棚|引き出し|外箱|化粧箱|段ボール|ダンボール)"
    r"|"
    r"(?<![A-Za-z0-9.])[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])\s*"
    r"(?:〜|~|～|から|\-|－|または|もしくは|ないし)\s*(?:約\s*|およそ\s*)?"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"(?<![A-Za-z0-9.])[0-9]+(?:\.[0-9]+)?\s*(?:〜|~|～|から|または|もしくは|ないし)\s*(?:約\s*|およそ\s*)?"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"(?:(?:約|およそ|大体|だいたい|ほぼ|[~〜～]|最大(?:で)?|最小(?:で)?|最低|最高|上限|下限|平均|実質|推定|想定|予定|見込み|概算|目安|仮|少なくとも|せいぜい|たかだか|合計|総計)"
    r"(?:の?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|長さ|枚数|個数|粒数))?"
    r"\s*(?:[はがもを、，:：＝=（(]\s*)*)"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|mg|g|kg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?![A-Za-z])"
    r"(?:(?:\s*(?:以下|未満|以内|以上|超(?![え])|を?超え(?:る|ます|ない|ず|ません)|に満た(?:ない|ず|ません)|から(?!といって)|〜|~|～|まで(?!に)|"
    r"前後|程度|ほど|くらい|ぐらい|足らず|たらず|見当|目安|近く|前半|後半|(?:と|＋|\+)\s*(?:少々|少し)|より(?:多|少な|大き|小さ|長|短|重|軽)|"
    r"[とにがはもをで]?\s*(?:なる|する)?\s*(?:予定|見込み|見通し|想定|概算|試算|見積(?:もり)?|目安|仮)|"
    r"に?(?:なりそう|変更|訂正|改定)|"
    r"(?:では|じゃ)(?:ありません|ない|なく)|(?:サイズ|タイプ|セット|ボトル|パック)?\s*も(?:あります|ございます|ご用意|販売|展開|選べ)|"
    r"だった|でした|でしたら|だったら|であれば|なら|かも(?:しれ)?|と思われ|と予想))|"
    r"(?:弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|台(?![所車座目])))"
    r"|"
    r"(?:サンプル|試供品|テスター|おまけ|特典|ノベルティ|別売(?:り)?(?:品)?)(?:の?(?:内容量|正味量|容量|重さ|重量|サイズ|長さ))?"
    r"\s*(?:[はがもをにで、，:：＝=（(]\s*)*(?:約|およそ)?\s*"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本|cm|センチ|mm|メートル|m)(?![A-Za-z])"
    r"|"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:ml|mL|L|cc|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z])\s*(?:の\s*)?(?:サンプル|試供品|テスター|おまけ|特典|ノベルティ)",
    re.I,
)

COOKING_INGR_CLAUSE_RE = re.compile(
    r"(?<!天然)(?<!炭酸)(?<!精製)(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?:量)?(?!餃子)|加水量?|差し水|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳|"
    r"(?:サラダ|ごま|オリーブ)?(?<!醤)(?<!しょう)(?<!ラー)油|醤油|しょうゆ|しょう油|料理酒|みりん|だし|出汁|タレ|たれ|つけだれ|スープ|砂糖|塩"
)

PACKAGING_CLAUSE_RE = re.compile(
    r"梱包|発送時|配送時|輸送時|出荷時|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|"
    r"空き?(?:瓶|容器|ボトル|缶|箱|ケース|チューブ|ジャー)|(?:容器|ボトル|箱|缶|瓶|ケース)(?:のみ|単体|込み|込)"
)

EXPLICIT_NET_CAP_RE = re.compile(
    r"(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量)\s*(?:[はがをも、，:：＝=（(]\s*)*"
    r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉万千百十億])((?:[1-9][0-9]{0,5}(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:mAh|ml|mL|kg|mg|g|L|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包))(?![A-Za-z])",
    re.I,
)

INCOMPAT_MECH_CAP_RE: dict[str, re.Pattern[str]] = {
    "skillet_steam_food": re.compile(r"(?:mAh|ml|mL|L|mg|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "chilled_sweets_bakery": re.compile(r"(?:mAh|ml|mL|L|mg|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "plug_in_powerbank": re.compile(r"(?:ml|mL|L|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包|枚入り|枚入)$", re.I),
    "beauty_hair_appliance": re.compile(r"(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包|枚入り|枚入)$", re.I),
    "fabric_trimmer": re.compile(r"(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包|枚入り|枚入)$", re.I),
    "cable_organizer": re.compile(r"(?:ml|mL|L|mAh|kg|mg|g|粒入り|粒入|粒|包|枚入り|枚入)$", re.I),
    "apparel_wear": re.compile(r"(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包)$", re.I),
    "pouch_bag": re.compile(r"(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包)$", re.I),
    "tableware_mug_kitchen": re.compile(r"(?:mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包)$", re.I),
    "wipe_cloth_cleaner": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "drink_powder_cup": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "pet_care_goods": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "tablet_capsule_supplement": re.compile(r"(?:mAh|ml|mL|L|cm|センチ|メートル|m)$", re.I),
    "dropper_bottle": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "pump_bottle": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "spray_mist": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "tube_cream": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "jar_balm_tin": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "wash_off_cleanser": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "sheet_mask_pad": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
    "color_swatch": re.compile(r"(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$", re.I),
}


def filter_cap_disp_by_mechanics(cap_disp: str, mech_id: str) -> str:
    if not cap_disp or cap_disp.startswith("未確認") or not mech_id:
        return cap_disp or "未確認"
    incompat_rx = INCOMPAT_MECH_CAP_RE.get(mech_id)
    if not incompat_rx:
        return cap_disp
    kept = [
        pt.strip()
        for pt in cap_disp.split("/")
        if pt.strip() and not incompat_rx.search(_normalize_qty_token(pt.strip()))
    ]
    return " / ".join(kept) if kept else "未確認"


PRODUCT_CATEGORY_GROUPS: list[tuple[str, ...]] = [
    ("導入美容液", "美容液", "セラム", "アンプル", "エッセンス"),
    ("拭き取り化粧水", "化粧水", "ローション", "トナー"),
    ("乳液", "エマルジョン", "ミルク"),
    ("フェイスクリーム", "ナイトクリーム", "アイクリーム", "ハンドクリーム", "ボディクリーム", "肉球クリーム", "クリーム"),
    ("クレンジングバーム", "クレンジングオイル", "クレンジングジェル", "クレンジング", "メイク落とし"),
    ("洗顔フォーム", "洗顔料", "洗顔石鹸", "ハンドソープ", "ボディソープ", "ソープ", "石鹸"),
    ("トナーパッド", "拭き取りパッド", "シートマスク", "フェイスマスク", "フェイスパック", "パッド", "マスク", "パック"),
    ("練り香水", "固形バーム", "マルチバーム", "リップバーム", "バーム", "香水", "フレグランス", "オードトワレ", "コロン"),
    ("ヘアオイル", "ヘアミルク", "ヘアミスト", "トリートメント", "コンディショナー", "ヘアパック"),
    ("シャンプー",),
    ("日焼け止め", "UVジェル", "UVミルク", "UVクリーム", "サンスクリーン"),
    ("化粧下地", "プライマー", "ファンデーション", "ファンデ", "コンシーラー", "フェイスパウダー"),
    ("リップティント", "リップスティック", "口紅", "リップ", "グロス"),
    ("ヘアアイロン", "ストレートアイロン", "カールアイロン", "ドライヤー"),
    ("モバイルバッテリー", "バッテリー"),
    ("急速充電器", "ACアダプター", "ACアダプタ", "充電器", "アダプター", "アダプタ"),
    ("充電ケーブル", "充電コード", "延長コード", "USBケーブル", "USB-Cケーブル", "Type-Cケーブル", "ケーブル", "コード"),
    ("イヤホン", "イヤフォン", "ヘッドホン", "ヘッドフォン"),
    ("スマホケース", "iPhoneケース"),
    ("ポーチ", "トートバッグ", "ショルダーバッグ", "バッグ", "リュック"),
    ("ワイドパンツ", "スラックス", "デニム", "パンツ", "ズボン", "スカート"),
    ("Tシャツ", "カットソー", "シャツ", "ブラウス", "ニット", "セーター", "パーカー", "ジャケット", "コート"),
    ("毛玉取り器", "毛玉取り", "毛玉クリーナー"),
    ("メガネ拭き", "眼鏡拭き", "クロス", "クリーナーシート"),
    ("マグカップ", "タンブラー", "コップ", "カップ", "グラス"),
    ("お皿", "小皿", "皿", "プレート", "ボウル", "茶碗", "コースター", "スプーン", "フォーク", "箸"),
    ("冷凍餃子", "水餃子", "餃子", "ぎょうざ", "ギョーザ"),
    ("ハンバーグ", "からあげ", "唐揚げ", "焼売", "シュウマイ", "コロッケ", "チャーハン"),
    ("冷凍チーズケーキ", "チーズケーキ", "冷凍ケーキ", "ケーキ", "タルト", "プリン", "シュークリーム", "アイス"),
    ("プロテイン", "青汁", "スムージー", "粉末ドリンク", "コラーゲンパウダー"),
    ("鉄分サプリ", "サプリメント", "サプリ", "錠剤", "カプセル"),
]

REFILL_VARIANT_WORD_RE = re.compile(r"詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル|スペア|交換用?(?:カートリッジ|パッド|フィルター)")
TRIAL_VARIANT_WORD_RE = re.compile(
    r"お試し(?:サイズ|用|品|セット|パック)?|トライアル(?:サイズ|用|品|セット|キット)?|"
    r"ミニ(?:サイズ|ボトル|チューブ|缶)?|トラベル(?:サイズ|用|セット|キット)?|携帯(?:サイズ|用)?|ハーフサイズ|スモールサイズ"
)
LARGE_VARIANT_WORD_RE = re.compile(
    r"大容量(?:サイズ|タイプ|パック)?|ジャンボ(?:サイズ)?|ビッグサイズ|ラージサイズ|特大(?:サイズ)?|お?徳用(?:サイズ)?|業務用(?:サイズ)?|ファミリーサイズ"
)
MULTISET_VARIANT_TITLE_RE = re.compile(r"[2-9２-９]\s*(?:個|本|点|袋|箱|枚|缶|パック)セット|まとめ買い")

TARGET_IS_REFILL_STMT_RE = re.compile(
    r"(?:^|[。！？!?\n\r]\s*)(?:本品|この商品|当商品|本製品|こちら)は[、，\s]*"
    r"(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|専用|タイプ|パック|パウチ)?(?:です|になります|となります|仕様です)"
    r"(?![^。！？!?\n\r]*(?:では|じゃ)(?:ありません|ない))"
)
SEPARATE_MAIN_PRODUCT_SPEC_RE = re.compile(
    r"(?:本品|本体|現品|通常(?:品|サイズ)|標準サイズ|レギュラー(?:品|サイズ))"
    r"(?:の?(?:内容量|正味量|正味重量|内容重量|容量|重さ|重量|サイズ|販売価格|当店価格|価格|お値段|値段))?"
    r"\s*(?:[はが:：＝=]\s*|\s*[1-9０-９])"
)

ACCESSORY_OR_OTHER_SKU_PREFIX_RE = re.compile(
    r"付属(?:品|の)|同梱(?:品|の)|セットの|別売(?:り)?|オプション|おまけ|特典|ノベルティ|試供品|サンプル|テスター|"
    r"ギフト(?:ボックス|箱|袋|用)?|専用(?:ポンプ|ボトル|ケース|ホルダー|スタンド|ポーチ|箱|袋|キャップ|フタ|スプーン|スパチュラ)|"
    r"別サイズ|他サイズ|サイズ違い|別容量|姉妹品|シリーズ品|従来品|旧(?:品|商品|モデル)"
)


def _evidence_identifies_target_as_refill(ev_text: str) -> bool:
    ev = str(ev_text or "")
    if not TARGET_IS_REFILL_STMT_RE.search(ev):
        return False
    rem = TARGET_IS_REFILL_STMT_RE.sub(" ", ev)
    return not bool(SEPARATE_MAIN_PRODUCT_SPEC_RE.search(rem))


def _cat_term_boundary_pat(term: str) -> str:
    esc = re.escape(term)
    pre = r"(?<![ァ-ヶーA-Za-z])" if re.match(r"^[ァ-ヶーA-Za-z]", term) else ""
    post = r"(?![ァ-ヶーA-Za-z])" if re.search(r"[ァ-ヶーA-Za-z]$", term) else ""
    return f"{pre}{esc}{post}"


_CAT_SPEC_OWNER_TAIL_PAT = (
    r"(?:用|タイプ|サイズ)?(?:の?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|サイズ|長さ|枚数|個数|粒数|"
    r"販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|価格|お値段|値段))?"
    r"\s*(?:[はがも:：＝=（(]\s*(?:約\s*|およそ\s*|税込(?:み)?\s*|税抜(?:き)?\s*)?[0-9]|"
    r"[1-9][0-9]*(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚|個|粒|包|本|cm|センチ|mm|メートル|m|円))"
)
_CAT_OWNER_CACHE: dict[str, tuple[list[str], re.Pattern[str] | None, re.Pattern[str] | None]] = {}


def _build_combined_cat_spec_rx(terms: list[str]) -> re.Pattern[str] | None:
    if not terms:
        return None
    alt = "|".join(_cat_term_boundary_pat(tm) for tm in terms)
    return re.compile(rf"(?:{alt}){_CAT_SPEC_OWNER_TAIL_PAT}", re.I)


def _resolve_product_category_owner_rxs(title_ctx: str) -> tuple[list[str], re.Pattern[str] | None, re.Pattern[str] | None]:
    t_clean = re.sub(r"\s+", "", str(title_ctx or ""))
    if not t_clean:
        return [], None, None
    cached = _CAT_OWNER_CACHE.get(t_clean)
    if cached is not None:
        return cached
    t_low = t_clean.lower()
    indexed_terms: list[tuple[int, str]] = []
    for g_idx, grp in enumerate(PRODUCT_CATEGORY_GROUPS):
        for tm in grp:
            indexed_terms.append((g_idx, tm))
    indexed_terms.sort(key=lambda x: len(x[1]), reverse=True)
    used_spans: list[tuple[int, int]] = []
    target_gids: set[int] = set()
    for g_idx, tm in indexed_terms:
        for m in re.finditer(_cat_term_boundary_pat(tm), t_clean, re.I):
            s0, e0 = m.start(), m.end()
            if any(not (e0 <= us or s0 >= ue) for us, ue in used_spans):
                continue
            used_spans.append((s0, e0))
            target_gids.add(g_idx)
            break
    if not target_gids:
        res_empty: tuple[list[str], re.Pattern[str] | None, re.Pattern[str] | None] = ([], None, None)
        _CAT_OWNER_CACHE[t_clean] = res_empty
        return res_empty
    target_terms = sorted(
        {tm for g_idx in target_gids for tm in PRODUCT_CATEGORY_GROUPS[g_idx]},
        key=len,
        reverse=True,
    )
    foreign_terms = sorted(
        {
            tm
            for g_idx, grp in enumerate(PRODUCT_CATEGORY_GROUPS)
            if g_idx not in target_gids
            for tm in grp
            if tm.lower() not in t_low
        },
        key=len,
        reverse=True,
    )
    res_built = (target_terms, _build_combined_cat_spec_rx(target_terms), _build_combined_cat_spec_rx(foreign_terms))
    _CAT_OWNER_CACHE[t_clean] = res_built
    return res_built


_FW_DIGIT_TRANS = str.maketrans("０１２３４５６７８９", "0123456789")
_FW_CAP_UNIT_TRANS = str.maketrans("ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ％ℓ", "mMlLkKgGcCaAhHwW%L")
_CJK_SQ_UNIT_MAP = {"㎖": "mL", "㎎": "mg", "㎏": "kg", "㎝": "cm", "㎜": "mm", "㍑": "L", "㌘": "g", "㌢": "cm", "㍍": "m", "㏄": "cc"}
_KATAKANA_CAP_UNIT_MAP = {
    "ミリリットル": "ml",
    "リットル": "L",
    "キログラム": "kg",
    "ミリグラム": "mg",
    "グラム": "g",
    "センチメートル": "cm",
    "ミリメートル": "mm",
}
_VULGAR_FRAC_RATIOS: dict[str, tuple[int, int]] = {
    "½": (1, 2),
    "¼": (1, 4),
    "¾": (3, 4),
    "⅒": (1, 10),
    "⅕": (1, 5),
    "⅖": (2, 5),
    "⅗": (3, 5),
    "⅘": (4, 5),
    "⅛": (1, 8),
    "⅜": (3, 8),
    "⅝": (5, 8),
    "⅞": (7, 8),
}
_DISCRETE_INT_ONLY_UNIT_RE = re.compile(r"^(?:円|枚|個|粒|包|袋|本)")
_KANJI_DIGIT_MAP: dict[str, int] = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def _parse_strict_frac_uint(tok: str) -> int:
    s = (tok or "").strip()
    if not s:
        return -1
    if re.fullmatch(r"[1-9][0-9]{0,6}", s):
        v = int(s)
        return v if v <= 1_000_000 else -1
    if re.fullmatch(r"[1-9][0-9]{0,2}(?:[,，][0-9]{3})+", s):
        v = int(re.sub(r"[,，]", "", s))
        return v if v <= 1_000_000 else -1
    return -1


def _parse_sub10000_jp_int(part: str) -> int:
    p = (part or "").strip()
    if not p or re.search(r"[零〇億兆京]", p):
        return -1
    if re.fullmatch(r"[1-9][0-9]{0,3}", p):
        return int(p)
    if re.search(r"[0-9]", p) and not re.search(r"[千百十]", p):
        return -1
    m_k = re.fullmatch(
        r"(?:([1-9]|[一二三四五六七八九])?千)?(?:([1-9]|[一二三四五六七八九])?百)?(?:([1-9]|[一二三四五六七八九])?十)?([1-9]|[一二三四五六七八九])?",
        p,
    )
    if not m_k or not (m_k.group(1) or m_k.group(2) or m_k.group(3) or m_k.group(4) or "千" in p or "百" in p or "十" in p):
        return -1
    def _dval(ch: str | None) -> int:
        if not ch:
            return 1
        return int(ch) if ch.isdigit() else _KANJI_DIGIT_MAP[ch]
    val = 0
    if "千" in p:
        val += _dval(m_k.group(1)) * 1000
    if "百" in p:
        val += _dval(m_k.group(2)) * 100
    if "十" in p:
        val += _dval(m_k.group(3)) * 10
    if m_k.group(4):
        val += _dval(m_k.group(4))
    return val if val > 0 else -1


def _parse_jp_frac_int(tok: str) -> int:
    s = (tok or "").strip()
    if not s or re.search(r"[零〇億兆京]", s):
        return -1
    if re.fullmatch(r"[0-9,，]+", s):
        return _parse_strict_frac_uint(s)
    if "万" in s:
        parts_w = s.split("万")
        if len(parts_w) != 2:
            return -1
        w_coeff = 1 if parts_w[0] == "" else _parse_sub10000_jp_int(parts_w[0])
        if w_coeff <= 0 or w_coeff > 100:
            return -1
        rem_val = 0 if parts_w[1] == "" else _parse_sub10000_jp_int(parts_w[1])
        if rem_val < 0:
            return -1
        tot = w_coeff * 10000 + rem_val
        return tot if 0 < tot <= 1_000_000 else -1
    return _parse_sub10000_jp_int(s)
_VERIFIED_ID_TOKEN_RE = re.compile(
    r"(?:"
    r"(?<![A-Za-zＡ-Ｚａ-ｚ])(?:SPF|ＳＰＦ)[^\S\r\n]*[1-9１-９][0-9０-９][+＋]?(?![0-9０-９])|"
    r"(?:コエンザイム[^\S\r\n]*|(?<![A-Za-zＡ-Ｚａ-ｚ]))[QＱ][^\S\r\n]*(?:10|１０)(?![0-9０-９])|"
    r"(?:ビタミン|(?<![A-Za-zＡ-Ｚａ-ｚ])Vitamin[^\S\r\n]*)(?:[BＢ][^\S\r\n]*(?:12|１２|[1235679１２３５６７９])|[DＤ][^\S\r\n]*[23２３]|[KＫ][^\S\r\n]*[123１２３])(?![0-9０-９])|"
    r"オメガ[^\S\r\n]*[369３６９](?![0-9０-９])|"
    r"(?<![A-Za-zＡ-Ｚａ-ｚ])(?:IPX[0-9０-９]|IP[56５６][0-9０-９]|(?:USB|Bluetooth|Wi[\-]*Fi|iPhone|iPad|Android|iOS)[^\S\r\n]*[0-9０-９]{1,2}(?:[.．][0-9０-９]{1,2})?)(?![0-9０-９])|"
    r"(?<![A-Za-zＡ-Ｚａ-ｚ])(?:(?:No|Ｎｏ)[.．]|(?:Ver|Ｖｅｒ)[.．]|Version[^\S\r\n]+)[^\S\r\n]*[0-9０-９]+(?:[.．][0-9０-９]+)*|"
    r"[#＃][0-9０-９]{1,4}(?![0-9０-９,，.．])|"
    r"(?:型番|品番|商品番号|色番号|管理番号|製造番号|注文番号|ロット(?:番号)?|JAN(?:コード)?|カラー番号|番号)[^\S\r\n]*[:：#＃]?[^\S\r\n]*[0-9０-９]+(?:\-[0-9０-９A-Za-z]+)?|"
    r"第[^\S\r\n]*[0-9０-９]+[^\S\r\n]*(?:世代|弾|位|冠|回|章|部|種|類|号|番)|"
    r"カーム[^\S\r\n]*[7７](?![0-9０-９,，.．])"
    r")",
    re.I,
)


def _mask_verified_id_tokens(s: str) -> tuple[str, list[str]]:
    saved: list[str] = []

    def _sub_id(m_id: re.Match[str]) -> str:
        idx = len(saved)
        saved.append(m_id.group(0))
        return chr(0xE100 + idx)

    return _VERIFIED_ID_TOKEN_RE.sub(_sub_id, str(s or "")), saved


def _unmask_verified_id_tokens(s: str, saved: list[str]) -> str:
    if not saved:
        return s
    out = s
    for idx, orig in enumerate(saved):
        out = out.replace(chr(0xE100 + idx), orig)
    return out


_MALFORMED_SEP_CAP_CORE_RE = re.compile(
    r"(?<![0-9.,，．\ue100-\ue8ff])[0-9]+(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]+)[0-9]+)+(?:\.[0-9]+)?\s*"
    r"(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|"
    r"枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包)(?!ずつ|程度|ほど|くらい|ぐらい|を目安))(?![A-Za-z])",
    re.I,
)
_MALFORMED_SEP_YEN_CORE_RE = re.compile(
    r"(?<![0-9.,，．\ue100-\ue8ff])(?:0,00|[0-9]+(?:(?:[^\S\r\n]+[,，][^\S\r\n]*|[^\S\r\n]*[,，][^\S\r\n]+|[^\S\r\n]+)[0-9]+)+(?:\.[0-9]+)?)\s*円"
)


def _has_malformed_sep_cap(s: str) -> bool:
    masked, _ = _mask_verified_id_tokens(s)
    return bool(_MALFORMED_SEP_CAP_CORE_RE.search(masked))


def _strip_malformed_sep_cap(s: str) -> str:
    masked, saved = _mask_verified_id_tokens(s)
    return _unmask_verified_id_tokens(_MALFORMED_SEP_CAP_CORE_RE.sub(" ", masked), saved)


def _find_malformed_sep_caps(s: str) -> list[str]:
    masked, _ = _mask_verified_id_tokens(s)
    return [m.group(0) for m in _MALFORMED_SEP_CAP_CORE_RE.finditer(masked)]


def _has_malformed_sep_yen(s: str) -> bool:
    masked, _ = _mask_verified_id_tokens(s)
    return bool(_MALFORMED_SEP_YEN_CORE_RE.search(masked))


def _strip_malformed_sep_yen(s: str) -> str:
    masked, saved = _mask_verified_id_tokens(s)
    return _unmask_verified_id_tokens(_MALFORMED_SEP_YEN_CORE_RE.sub(" ", masked), saved)


_UNICODE_MUL_OP_RE = re.compile(r"[∗⁎⁑✱✲✳✴✵✶✷✸✹✺✻✼✽⨯⨰⨱⨲⨳⋆⋇⊗⊛⊠﹡]")
_UNICODE_DIV_OP_RE = re.compile(r"[➗⧸╱⟋∺∻]")
_UNICODE_PLUS_OP_RE = re.compile(r"[➕﹢⊕⊞]")
_UNICODE_MINUS_OP_RE = re.compile(r"[➖﹣⊖⊟]")


def _clean_invisible_and_math_ops(s: str) -> str:
    t = re.sub(r"[\u200b\u200c\u200d\ufeff\ufe00-\ufe0f]", "", str(s or ""))
    t = re.sub(r"[0-9０-９#*]\u20e3", "①", t)
    t = _UNICODE_MUL_OP_RE.sub("×", t)
    t = _UNICODE_DIV_OP_RE.sub("÷", t)
    t = _UNICODE_PLUS_OP_RE.sub("＋", t)
    t = _UNICODE_MINUS_OP_RE.sub("－", t)
    return t


def _preprocess_multiline_spec_body(body_text: str) -> str:
    raw_txt = _clean_invisible_and_math_ops(body_text)
    raw_txt = re.sub(r"[\u2028\u2029\v\f]", "\n", raw_txt)
    if not re.search(r"[\r\n。]", raw_txt):
        return raw_txt
    txt, saved_ids = _mask_verified_id_tokens(raw_txt)
    if re.search(r"[\r\n]", txt):
        txt = re.sub(
            r"((?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|"
            r"ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|"
            r"枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円|"
            r"[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+))"
            r"(?:"
            r"[^\S\r\n]*(?:[+＋➕×✕✖＊\*÷∕⁄±∓]|と|の|のうち(?:の)?|の内(?:の)?|に対する|に対して|を|に|から|より)[^\S\r\n]*[\r\n]+\s*(?=[0-9０-９\u00bc-\u00be\u2150-\u215f一二三四五六七八九十百千万半倍]|あと|さらに|ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|折半|山分け)|"
            r"[^\S\r\n]*[\r\n]+\s*(?=(?:[〜~～\-－]\s*(?:税込|税抜|約|およそ|[0-9０-９])|"
            r"(?:から(?!(?:といって|だ|は|も|こそ|には|では))|まで(?!に)|未満|以下|以内|以上|前後|程度|ほど|くらい|ぐらい|足らず|たらず|弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|台(?![所車座目])|前半|後半|半(?![分額値減増端袋玉身月年日時世透永熟生径周円球面導体])|半分|半量)(?=$|[。、，！？!?\s]|です|になります|となります)|"
            r"[×xX＊\*+＋➕÷∕⁄±∓]\s*(?:[0-9０-９\u00bc-\u00be\u2150-\u215f一二三四五六七八九十百千万.]|半分|半量|半額)|"
            r"を\s*(?:半分|半量|半額|倍|折半|山分け|[0-9０-９一二三四五六七八九十.]+\s*(?:(?:つ|個|本|袋|箱|包|枚|回|日|人|口|パック|セット|段階)\s*に\s*(?:分け|わけ)|で\s*(?:割|わ|除)|等分|倍|[%％]|パー))|"
            r"(?:に|から|より)\s*(?:半分|半量|半額|[0-9０-９一二三四五六七八九十百千万.,，]+(?:\s*(?:ml|mL|ML|L|g|kg|mg|円|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パー|割))?\s*(?:を\s*)?(?:掛け|かけ|足し|たし|加え|くわえ|引い|引き|差し引|減ら|へら|増や|ふや|上乗せ|割引|値引き|オフ|OFF))|"
            r"(?:のうち|の内)(?:の)?\s*(?:ちょうど|きっちり|およそ|約|ほぼ|大体|だいたい)?\s*(?:半分|半量|半額|倍|一部|[0-9０-９\u00bc-\u00be\u2150-\u215f一二三四五六七八九十百千万])|"
            r"(?:と|の|に対する|に対して)\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい)\s*)?(?:半分|半量|半額|倍|あと\s*[0-9０-９]|[0-9０-９\u00bc-\u00be\u2150-\u215f一二三四五六七八九十百]+(?:\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9０-９,，]+|\.[0-9０-９]+|\s*(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|percent|pct|倍|割)|\s*(?:ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|リットル|ミリリットル|グラム|キログラム|円|銭))?(?=$|[。、，！？!?\s]|です)|[0-9０-９一二三四五六七八九十百千万,，]+\s*分の\s*[0-9０-９一二三四五六七八九十百千万,，]+)|"
            r"(?:[0-9０-９,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9０-９,，]+|[\u00bc-\u00be\u2150-\u215f]|[0-9０-９一二三四五六七八九十百千万,，]+\s*分の\s*[0-9０-９一二三四五六七八九十百千万,，]+)(?=$|[。、，！？!?\s]|です)|"
            r"[＋\+]\s*(?:消費税|税(?![込]))|(?:税抜|税別|外税)(?=$|[。、，！？!?\s]|です)|"
            r"[（(](?![^）)\r\n]*[0-9０-９]+\s*(?:円|ml|mL|ML|L|ℓ|㍑|㎖|g|㌘|kg|㎏|mg|㎎|mAh|cm|mm))[^）)\r\n]{0,28}(?:税抜|税別|外税|消費税|送料|別売|付属|同梱|おまけ|特典|サンプル|試供品|テスター|詰め替え|詰替|レフィル|リフィル|お試し|トライアル|ミニ|大容量|業務用|会員|初回|定期|セール|キャンペーン|限定|合計|総量|総重量|[2-9２-９二三四五六七八九十]\s*(?:本|個|点|袋|箱|枚|セット)|参考|仮|暫定|ダミー|未定|予定|目安|旧|従来|他社)[^）)\r\n]{0,20}[)）]))"
            r")",
            lambda m_jn: m_jn.group(0).replace("\r", " ").replace("\n", " "),
            txt,
            flags=re.I,
        )
        # Unit-internal line breaks (e.g. '30m\nL', '2m\nm', '1000m\nAh', '70枚\n入り') -> malformed capacity sentinel
        txt = re.sub(
            r"[0-9０-９]+\s*(?:[mｍMＭ][^\S\r\n]*[\r\n]+\s*(?:[lLｌＬgGｇＧmMｍＭ]|Ah|ah|AH)|[kKｋＫ][^\S\r\n]*[\r\n]+\s*(?:[gGｇＧ]|cal)|[cCｃＣ][^\S\r\n]*[\r\n]+\s*[mMｍＭcCｃＣ]|(?:ミリ|キロ|センチ)[^\S\r\n]*[\r\n]+\s*(?:リットル|グラム|メートル)|(?:枚|個|粒|包)[^\S\r\n]*[\r\n]+\s*入(?:り)?|(?:本|個|点|袋)[^\S\r\n]*[\r\n]+\s*セット)(?![A-Za-z])",
            "0,00ml",
            txt,
        )
        txt = re.sub(
            r"[0-9０-９.]+\s*[eEｅＥ][+＋\-－−]?[^\S\r\n]*[\r\n]+\s*[+＋\-－−]?[0-9０-９]+\s*円|[0-9０-９.]+[^\S\r\n]*[\r\n]+\s*[eEｅＥ][+＋\-－−]?[0-9０-９]+\s*円",
            "0,00円",
            txt,
        )
        txt = re.sub(
            r"(?<![0-9.,，．\ue100-\ue8ff])[0-9０-９]+(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]*と[^\S\r\n]*|[^\S\r\n]+)[0-9０-９]+)*[万千百]?"
            r"(?:[^\S\r\n]*(?:[,，.．/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\*±−]|と)?[^\S\r\n]*[\r\n]+\s*(?:[,，.．/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\*±−]|と)?\s*[0-9０-９]+[万千百]?)+"
            r"(?:(?:[,，.．/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\*±−\s]|と)+[0-9０-９]+)*\s*円",
            "0,00円",
            txt,
        )
        txt = re.sub(
            r"(?<![0-9.,，．\ue100-\ue8ff])[0-9０-９]+(?:[,，.．][0-9０-９]+)*[万千百]?"
            r"[^\S\r\n]*[\r\n]+\s*円(?=$|[\s　。、，！？!?/／|｜（()）】\]])",
            "0,00円",
            txt,
        )
    txt = re.sub(
        r"(?:(?<![0-9.,，．\ue100-\ue8ff])[0-9０-９]+\s*[,，]\s*。|"
        r"(?:販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|価格|お値段|値段)\s*(?:[はがも:：＝=]\s*)?(?:税込(?:み)?\s*|税抜(?:き)?\s*)?[0-9０-９]+[万千百]?\s*[,，]?\s*。)"
        r"\s*[0-9０-９]+(?:[,，.．\s]+[0-9０-９]+)*\s*円",
        "0,00円",
        txt,
    )
    cap_u_pat = (
        r"(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|"
        r"ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|"
        r"枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|"
        r"(?:枚|個|粒|包|袋|本)(?!ずつ|程度|ほど|くらい|ぐらい|を目安)|"
        r"[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+)(?![A-Za-z])"
    )
    if re.search(r"[\r\n]", txt):
        txt = re.sub(
            rf"[0-9０-９.]+\s*[eEｅＥ][+＋\-－−]?[^\S\r\n]*[\r\n]+\s*[+＋\-－−]?[0-9０-９]+\s*{cap_u_pat}|[0-9０-９.]+[^\S\r\n]*[\r\n]+\s*[eEｅＥ][+＋\-－−]?[0-9０-９]+\s*{cap_u_pat}",
            "0,00ml",
            txt,
            flags=re.I,
        )
        txt = re.sub(
            rf"[0-9０-９一二三四五六七八九十百千万億,，]+\s*(?:分の[^\S\r\n]*[\r\n]+\s*[0-9０-９一二三四五六七八九十百千万億,，]+|[^\S\r\n]*[\r\n]+\s*分の\s*[0-9０-９一二三四五六七八九十百千万億,，]+)\s*{cap_u_pat}",
            "0,00ml",
            txt,
            flags=re.I,
        )
        txt = re.sub(
            rf"(?<![0-9.,，．\ue100-\ue8ff])[0-9０-９]+(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]*と[^\S\r\n]*|[^\S\r\n]+)[0-9０-９]+)*[万千百]?"
            rf"(?:[^\S\r\n]*(?:[,，.．/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\*±−]|と)?[^\S\r\n]*[\r\n]+\s*(?:[,，.．/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\*±−]|と)?\s*[0-9０-９]+[万千百]?)+"
            rf"(?:(?:[,，.．/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\*±−\s]|と)+[0-9０-９]+)*\s*{cap_u_pat}",
            "0,00ml",
            txt,
            flags=re.I,
        )
        bare_cap_u_pat = (
            r"(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㎖|cc|kg|㎏|g|mg|㎎|cm|㎝|センチ|mm|㎜|メートル|"
            r"ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|"
            r"枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|"
            r"[ｍＭｌＬｋＫｇＧｃＣａＡｈＨ]+)(?=$|[\s　。、，！？!?/／|｜（()）】\]])"
        )
        txt = re.sub(
            rf"(?<![0-9.,，．\ue100-\ue8ff])[0-9０-９]+(?:[,，.．\s][0-9０-９]+)*[万千百]?"
            rf"[^\S\r\n]*[\r\n]+\s*{bare_cap_u_pat}",
            "0,00ml",
            txt,
            flags=re.I,
        )
    txt = re.sub(
        rf"(?:(?<![0-9.,，．\ue100-\ue8ff])[0-9０-９]+\s*[,，]\s*。|"
        rf"(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重量|重さ|長さ|サイズ)\s*(?:[はがも:：＝=]\s*)?[0-9０-９]+[万千百]?\s*[,，]?\s*。)"
        rf"\s*[0-9０-９]+(?:[,，.．\s]+[0-9０-９]+)*\s*{cap_u_pat}",
        "0,00ml",
        txt,
        flags=re.I,
    )
    return _unmask_verified_id_tokens(txt, saved_ids)


def _format_exact_fraction_or_sentinel(
    whole_s: str,
    num_s: str,
    den_s: str,
    myriad_tok: str,
    unit_tok: str,
) -> str:
    whole = 0
    if whole_s:
        whole = _parse_strict_frac_uint(whole_s)
        if whole <= 0 or whole > 9999:
            return "0,00"
    num = _parse_strict_frac_uint(num_s)
    den = _parse_strict_frac_uint(den_s)
    if num <= 0 or den <= 1 or (whole > 0 and num >= den):
        return "0,00"
    g = math.gcd(num, den)
    r_num = num // g
    r_den = den // g
    tmp_d = r_den
    c2 = 0
    while tmp_d % 2 == 0:
        tmp_d //= 2
        c2 += 1
    c5 = 0
    while tmp_d % 5 == 0:
        tmp_d //= 5
        c5 += 1
    if tmp_d != 1:
        return "0,00"
    myr = (myriad_tok or "").strip()
    if _DISCRETE_INT_ONLY_UNIT_RE.match(unit_tok or ""):
        mult = 10000 if myr == "万" else (1000 if myr == "千" else (100 if myr == "百" else 1))
        if (r_num * mult) % r_den != 0:
            return "0,00"
    if r_den == 1:
        return str(whole + r_num)
    k = max(c2, c5)
    if k > 12:
        return "0,00"
    scale_factor = (5 ** (k - c5)) * (2 ** (k - c2))
    frac_scaled = r_num * scale_factor
    frac_str = str(frac_scaled).zfill(k).rstrip("0")
    if not frac_str:
        return str(whole)
    return f"{whole}.{frac_str}"


def _shift_exact_decimal_str(dec_s: str, pow10: int, myriad_tok: str = "", unit_tok: str = "") -> str:
    s = (dec_s or "").strip()
    if not s or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", s):
        return "0,00"
    if "." in s:
        ip_s, fp_s = s.split(".", 1)
        fp_trim = fp_s.rstrip("0")
        f_len = len(fp_trim)
        digits = (ip_s + fp_trim).lstrip("0")
    else:
        f_len = 0
        digits = s.lstrip("0")
    if not digits:
        return "0,00"
    net_exp = pow10 - f_len
    myr = (myriad_tok or "").strip()
    if _DISCRETE_INT_ONLY_UNIT_RE.match(unit_tok or ""):
        myr_zeros = 4 if myr == "万" else (3 if myr == "千" else (2 if myr == "百" else 0))
        if net_exp + myr_zeros < 0:
            return "0,00"
    if net_exp >= 0:
        res_digits = digits + ("0" * net_exp)
        if len(res_digits) > 6:
            return "0,00"
        return res_digits
    shift = -net_exp
    if len(digits) > shift:
        int_part = digits[:-shift]
        frac_part = digits[-shift:].rstrip("0")
    else:
        int_part = "0"
        frac_part = (("0" * (shift - len(digits))) + digits).rstrip("0")
    if len(int_part) > 6 or len(frac_part) > 12:
        return "0,00"
    return int_part if not frac_part else f"{int_part}.{frac_part}"


@functools.lru_cache(maxsize=8192)
def _norm_cap_numeric_str(raw_s: str) -> str:
    clean_in = _clean_invisible_and_math_ops(raw_s)
    masked_in, saved_ids = _mask_verified_id_tokens(clean_in)
    out = masked_in.translate(_FW_DIGIT_TRANS)
    out = re.sub(r"(?<=\d)．(?=\d)", ".", out)
    out = re.sub(r"[\U0001d7ce-\U0001d7ff]", "①", out)
    out = re.sub(r"(?<=[0-9])[ｅＥ](?=[+＋\-－−]?[0-9])", "e", out)
    out = re.sub(r"(?<=[0-9][eE])＋(?=[0-9])", "+", out)
    out = re.sub(r"(?<=[0-9][eE])[－−](?=[0-9])", "-", out)
    out = re.sub(
        r"(?<=[0-9万千百/／⁄∕÷⧸╱\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])\s*[㎖㎎㎏㎝㎜㍑㌘㌢㍍㏄]",
        lambda m_sq: re.sub(r"[㎖㎎㎏㎝㎜㍑㌘㌢㍍㏄]", lambda c_sq: _CJK_SQ_UNIT_MAP[c_sq.group(0)], m_sq.group(0)),
        out,
    )
    out = re.sub(
        r"(?<=[0-9万千百/／⁄∕÷⧸╱\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])\s*[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ％ℓ]+",
        lambda m: m.group(0).translate(_FW_CAP_UNIT_TRANS),
        out,
    )
    out = re.sub(
        r"(?<=[0-9一二三四五六七八九十百千万零〇\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])(\s*)(ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル)",
        lambda m_ku: m_ku.group(1) + _KATAKANA_CAP_UNIT_MAP[m_ku.group(2)],
        out,
    )
    # Fail closed on unit + 半 ('1L半', '1リットル半', '1Lと半量', '1L＋半分') or unit + ratio/fraction/percent modifier ('2Lの1/2', '1Lの50パーセント', '2000円の50パーセント')
    out = re.sub(
        r"(?<![0-9.,，．])[0-9,，]+(?:\.[0-9]+)?\s*(?:ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m)\s*(?:半(?![分額値減増端袋玉身月年日時世透永熟生径周円球面導体])|半分|半量)",
        "0,00ml",
        out,
    )
    pct_or_ratio_u_pat = (
        r"(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|"
        r"倍|割(?:り(?:引|増)|(?![りれ]))(?:\s*[0-9一二三四五六七八九]+\s*分(?![間で]))?)"
    )
    ratio_adv_opt_pat = r"(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\s*)?"
    post_ratio_mod_pat = (
        rf"{ratio_adv_opt_pat}(?:半額|半値|半量|半分|倍|一部|[0-9,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9,，]+|[\u00bc-\u00be\u2150-\u215f]|"
        rf"[0-9,，一二三四五六七八九十百千万億兆]+\s*分の\s*[0-9,，一二三四五六七八九十百千万億兆]+|"
        rf"[0-9一二三四五六七八九十百千万,，]+(?:\.[0-9]+)?\s*{pct_or_ratio_u_pat})"
    )
    post_ratio_part_pat = r"(?:の|のうち(?:の)?|の内(?:の)?|に対する|に対して)"
    out = re.sub(
        rf"(?<![0-9.,，．])[0-9,，]+(?:\.[0-9]+)?\s*(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|袋|本)\s*(?:{post_ratio_part_pat}\s*{post_ratio_mod_pat}|[÷∕⁄×✕✖＊\*]\s*[0-9,，./／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]+)",
        "0,00ml",
        out,
    )
    out = re.sub(
        rf"(?<![0-9.,，．])[0-9,，]+(?:\.[0-9]+)?\s*円\s*(?:{post_ratio_part_pat}\s*{post_ratio_mod_pat}|[÷∕⁄×✕✖＊\*]\s*[0-9,，./／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]+)",
        "0,00円",
        out,
    )
    # Fail closed on compound additive or arithmetic multi-unit quantities ('1L250ml', '1Lと250cc', '1Lと1/2L', '1キロ500g', '250mL+250mL', '1kg500g', '1m50cm')
    same_dim_conn_pat = r"(?:\s*(?:[+＋➕\-－−➖±×✕✖＊\*÷∕⁄・･]|(?:と|や|および|及び|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)(?:\s*(?:あと|さらに|追加で?))?)\s*|\s*)"
    same_dim_rhs_num_pat = r"(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\s*分の\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9,，]+|[\u00bc-\u00be\u2150-\u215f]|[0-9,，]+(?:\.[0-9]+)?)"
    out = re.sub(
        rf"(?<![0-9.,，．])[0-9,，]+(?:\.[0-9]+)?\s*(?:"
        rf"(?:ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl)(?:{same_dim_conn_pat}{same_dim_rhs_num_pat}\s*(?:ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|デシリットル|センチリットル|マイクロリットル)(?:\s*(?:追加|足し|足す|増量))?|\s*に\s*(?:あと|さらに)?\s*{same_dim_rhs_num_pat}\s*(?:ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|デシリットル|センチリットル|マイクロリットル)\s*(?:追加|足し|足す|加え|増量))|"
        rf"(?:kg|キロ|g|mg|μg)(?:{same_dim_conn_pat}{same_dim_rhs_num_pat}\s*(?:kg|g|mg|μg|マイクログラム|オンス|oz)(?:\s*(?:追加|足し|足す|増量))?|\s*に\s*(?:あと|さらに)?\s*{same_dim_rhs_num_pat}\s*(?:kg|g|mg|μg|マイクログラム|オンス|oz)\s*(?:追加|足し|足す|加え|増量))|"
        rf"(?:m|メートル|cm|センチ|mm|ミリ)(?:{same_dim_conn_pat}{same_dim_rhs_num_pat}\s*(?:m|メートル|cm|センチ|mm|ミリ|インチ|inch)(?:\s*(?:追加|足し|足す|増量))?|\s*に\s*(?:あと|さらに)?\s*{same_dim_rhs_num_pat}\s*(?:m|メートル|cm|センチ|mm|ミリ|インチ|inch)\s*(?:追加|足し|足す|加え|増量))|"
        rf"(?:枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?:\s*(?:[+＋➕\-－−➖±×✕✖＊\*÷∕⁄]|(?:と|や|プラス|足す|たす)(?:\s*(?:あと|さらに|追加で?))?)\s*{same_dim_rhs_num_pat}\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?:\s*(?:追加|足し|足す|増量))?|\s*に\s*(?:あと|さらに)?\s*{same_dim_rhs_num_pat}\s*(?:枚|個|粒|包|袋|本)\s*(?:追加|足し|足す|加え|増量))"
        rf")(?![A-Za-z])",
        "0,00ml",
        out,
    )
    # Quantity-expression target units (NEVER cooking '杯'/'カップ' or time '時間'/'分')
    frac_target_u = (
        r"([万千百]\s*)?"
        r"(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|"
        r"枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|"
        r"枚|個|粒|包|袋|本|円)(?![A-Za-z])"
    )
    bunno_atom_pat = r"(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\s*分の\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+)"
    rhs_qty_atom_pat = rf"(?:[0-9.,，/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]+(?:\s*と\s*[0-9.,，/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]+)*|{bunno_atom_pat})"
    word_conn_pat = r"(?:又は|または|あるいは|もしくは|又|か|や|対|割る|わる|プラス|マイナス|かける|掛ける|足す|たす|引く|ひく|テラ|ギガ|メガ|キロ|ヘクト|デカ|デシ|センチ|ミリ|マイクロ|ナノ|ピコ|or|OR|and|AND)"
    # Stage 1: Whole-expression collapse for superscript/subscript, inequality/approx prefixes ('<2L', '≤2L', '≒2L'), alternative/ambiguous connectors ('1又は1/2L', '1又1/2L', '1か2L', '1・2L', '1プラス2L', '1/2ギガ2L'), non-whole-integer 'と' ('1/2と1/4L', '1.5と1/2L', '2分の1と4分の1L', '1と2L'), identifier-space-frac ('ボトル1 1/2L'), ratio colon ('1:2L'), and math operators
    out = re.sub(
        rf"(?:[0-9.,，/／⁄∕÷⧸╱⟋➗]+\s*(?:と\s*)?)?(?:[0-9]*[⁰¹²³⁴⁵⁶⁷⁸⁹]+[0-9⁰¹²³⁴⁵⁶⁷⁸⁹]*\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9,，₀₁₂₃₄₅₆₇₈₉]+|[0-9,，⁰¹²³⁴⁵⁶⁷⁸⁹]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9]*[₀₁₂₃₄₅₆₇₈₉]+[0-9₀₁₂₃₄₅₆₇₈₉]*)(?=\s*{frac_target_u})",
        "0,00",
        out,
    )
    out = re.sub(
        rf"((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|長さ|サイズ|販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|価格|お値段|値段)\s*(?:[はがも:：＝=]\s*)?|[はが:：＝=]\s*)[\-－−±∓+＋]\s*{rhs_qty_atom_pat}(?=\s*{frac_target_u})",
        r"\g<1>0,00",
        out,
    )
    out = re.sub(
        rf"(?:"
        rf"[（(\[［{{｛]\s*[0-9.,，/／⁄∕÷⧸╱⟋➗+＋\-－−×✕✖＊\*]+\s*[)）\]］}}｝](?:\s*(?:[/／⁄∕÷⧸╱⟋➗+＋\-－−×✕✖＊\*]|と)\s*{rhs_qty_atom_pat})?|"
        rf"(?:[0-9][0-9.,，/／⁄∕÷⧸╱⟋➗]*\s*)?[<＜>＞≦≧≤≥≪≫≒≈≠±∓−√∛∜∑∏∫∂∆∇¬]\s*{rhs_qty_atom_pat}|"
        rf"(?:{bunno_atom_pat}|[0-9\u00bc-\u00be\u2150-\u215f][0-9.,，/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]*)\s*{word_conn_pat}\s*{rhs_qty_atom_pat}|"
        rf"(?:{bunno_atom_pat}|(?:[0-9\u00bc-\u00be\u2150-\u215f][0-9.,，/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]*|[一二三四五六七八九十百千]+)\s*{pct_or_ratio_u_pat}?)\s*の\s*{rhs_qty_atom_pat}|"
        rf"(?:{bunno_atom_pat}|[0-9.,，]*[/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f][0-9.,，/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f]*|[0-9]+\.[0-9]+|0[0-9]*|[0-9]+[,，][0-9,，]*)\s*と\s*{rhs_qty_atom_pat}|"
        rf"[0-9一二三四五六七八九十百千万]+\s*と\s*[0-9]+(?:\.[0-9]+)?|"
        rf"(?<=[ァ-ヶーA-Za-z])[0-9]+[^\S\r\n]+(?:[0-9,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9,，]+|[\u00bc-\u00be\u2150-\u215f])|"
        rf"(?<!特徴)(?<!ポイント)(?<!項目)(?<!手順)(?<!ステップ)(?<!工程)(?<!理由)(?<!メリット)(?<!魅力)(?<!その)(?<!番号)(?<!STEP)(?<!Step)(?<!step)(?<!POINT)(?<!Point)(?<!point)[0-9][0-9.,，/／⁄∕÷⧸╱⟋➗]*\s*[:：∶∷﹕]\s*{rhs_qty_atom_pat}|"
        rf"[0-9][0-9.,，/／⁄∕÷⧸╱⟋➗]*\s*[+＋➕\-－−➖]\s*[0-9.,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9.,，]+|"
        rf"[0-9][0-9.,，/／⁄∕÷⧸╱⟋➗]*\s*(?:[+＋➕×✕✖＊\*⋅∙·‧'’‘＇\x60′٬٫^＾&＆@＠%％‰=＝・･\\＼∖╲⟍⧹]|[xX])\s*(?![eE][+＋\-－−]?[0-9]){rhs_qty_atom_pat}"
        rf")(?=\s*{frac_target_u})",
        "0,00",
        out,
    )

    # Stage 2: Exact scientific notation ('1e3ml' -> '1000ml', '1E3ml' -> '1000ml', '5e-1L' -> '0.5L') and exact terminating fractions ('1万分の1L' -> '0.0001L', '1/2,000L' -> '0.0005L', '1∕2L' -> '0.5L')
    def _sub_sci_frac(m_sc: re.Match[str]) -> str:
        mant_raw = m_sc.group(1) or ""
        exp_raw = (m_sc.group(2) or "").replace("＋", "+").replace("－", "-").replace("−", "-")
        myr_t = m_sc.group(3) or ""
        u_t = m_sc.group(4) or ""
        try:
            exp_v = int(exp_raw)
        except ValueError:
            return "0,00"
        if exp_v < -8 or exp_v > 6:
            return "0,00"
        return _shift_exact_decimal_str(mant_raw, exp_v, myr_t, u_t)

    out = re.sub(
        rf"(?<![A-Za-z0-9.,，．/／⁄∕÷⧸╱⟋➗\\＼:：∶\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋\ue100-\ue8ff])([1-9][0-9]{{0,3}}(?:\.[0-9]{{1,6}})?|0\.[0-9]*[1-9][0-9]*)[eE]([+＋\-－−]?[0-9]{{1,2}})(?=\s*{frac_target_u})",
        _sub_sci_frac,
        out,
    )

    def _sub_bunno_frac(m_bf: re.Match[str]) -> str:
        w_raw = m_bf.group(1) or ""
        d_raw = m_bf.group(2) or ""
        n_raw = m_bf.group(3) or ""
        myr_t = m_bf.group(4) or ""
        u_t = m_bf.group(5) or ""
        ws = ""
        if w_raw:
            wv = _parse_jp_frac_int(w_raw)
            if wv <= 0:
                return "0,00"
            ws = str(wv)
        dv = _parse_jp_frac_int(d_raw)
        nv = _parse_jp_frac_int(n_raw)
        if dv <= 1 or nv <= 0:
            return "0,00"
        return _format_exact_fraction_or_sentinel(ws, str(nv), str(dv), myr_t, u_t)

    out = re.sub(
        rf"(?<![0-9.,，．/／⁄∕÷⧸╱⟋➗\\＼:：∶一二三四五六七八九十百千万億兆零〇\-－−±+＋\ue100-\ue8ff])(?:([0-9]+|[一二三四五六七八九十百零〇]+)\s*と\s*)?([0-9,，一二三四五六七八九十百千万億兆零〇]+)\s*分の\s*([0-9,，一二三四五六七八九十百千万億兆零〇]+)(?=\s*{frac_target_u})",
        _sub_bunno_frac,
        out,
    )

    def _sub_vulgar_frac(m_vf: re.Match[str]) -> str:
        w_s = m_vf.group(1) or ""
        sep_s = m_vf.group(2) or ""
        v_ch = m_vf.group(3)
        myr_t = m_vf.group(4) or ""
        u_t = m_vf.group(5) or ""
        if w_s and sep_s and "と" not in sep_s and ("," in w_s or "，" in w_s or len(w_s) > 3):
            return "0,00"
        if v_ch not in _VULGAR_FRAC_RATIOS:
            return "0,00"
        vn, vd = _VULGAR_FRAC_RATIOS[v_ch]
        return _format_exact_fraction_or_sentinel(w_s, str(vn), str(vd), myr_t, u_t)

    out = re.sub(
        rf"(?<![0-9.,，．/／⁄∕÷⧸╱⟋➗\\＼:：∶\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋\ue100-\ue8ff])(?:([0-9,，]+)(\s*と\s*|[^\S\r\n]+)?)?([\u00bc-\u00be\u2150-\u215f])(?=\s*{frac_target_u})",
        _sub_vulgar_frac,
        out,
    )

    def _sub_slash_frac(m_sf: re.Match[str]) -> str:
        w_s = m_sf.group(1) or ""
        sep_s = m_sf.group(2) or ""
        if w_s and sep_s and "と" not in sep_s and ("," in w_s or "，" in w_s or len(w_s) > 3):
            return "0,00"
        return _format_exact_fraction_or_sentinel(
            w_s,
            m_sf.group(3) or "",
            m_sf.group(4) or "",
            m_sf.group(5) or "",
            m_sf.group(6) or "",
        )

    out = re.sub(
        rf"(?<![0-9.,，．/／⁄∕÷⧸╱⟋➗\\＼:：∶\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋\ue100-\ue8ff])(?:([0-9,，]+)(\s*と\s*|[^\S\r\n]+))?([0-9,，]+)\s*[/／⁄∕÷⧸╱⟋➗]\s*([0-9,，]+)(?=\s*{frac_target_u})",
        _sub_slash_frac,
        out,
    )

    # Stage 3: Fixed-point whole-expression left-residue sweeper — guarantees no unconsumed operator, connector, scientific exponent, or '分の' prefix ever leaves a trailing partial number
    stage3_residue_re = re.compile(
        rf"(?:"
        rf"(?:[0-9.,，一二三四五六七八九十百千万億兆京零〇]+\s*)?分の\s*[0-9.,，一二三四五六七八九十百千万億兆京零〇]+|"
        rf"(?<![A-Za-z])[0-9][0-9.,，]*[A-Za-z_]+[+＋\-－−]?[0-9][0-9.,，]*|"
        rf"[0-9]*[一二三四五六七八九十億兆京零〇\u2160-\u2188\u2460-\u249b\u24ea-\u24ff\u2776-\u2793\u3021-\u3029\u3251-\u325f\u32b1-\u32bf]+[0-9.,，一二三四五六七八九十億兆京零〇\u2160-\u2188\u2460-\u249b\u24ea-\u24ff\u2776-\u2793\u3021-\u3029\u3251-\u325f\u32b1-\u32bf]*[0-9][0-9.,，]*|"
        rf"[0-9\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉][0-9.,，]*\s*(?:と|{word_conn_pat}|[xX]|[/／⁄∕÷⧸╱⟋➗\\＼∖╲⟍⧹∶∷﹕×✕✖＊\*⋅∙·‧'’‘＇\x60′٬٫+＋➕\-－−➖±∓^＾&＆@＠%％‰‱=＝≠≒≈<＜>＞≦≧≤≥≪≫・･])\s*[0-9.,，/／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]*|"
        rf"[0-9.,，．]*[\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉][0-9.,，．/／⁄∕÷⧸╱⟋➗\\＼∖╲⟍⧹∶∷﹕\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\s]*"
        rf")(?=\s*{frac_target_u})"
    )
    for _ in range(6):
        nxt_out = stage3_residue_re.sub("0,00", out)
        if nxt_out == out:
            break
        out = nxt_out

    out = re.sub(r"0,00\s*[万千百]\s*(?=(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))", "0,00", out)
    myriad_unit_rx = r"(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z])"
    myriad_unit_la = rf"(?=\s*{myriad_unit_rx})"
    out = re.sub(
        rf"(?<![0-9.,，．])([1-9])\s*百\s*([0-9]{{2}})\s*{myriad_unit_la}",
        lambda m_b: str(int(m_b.group(1)) * 100 + int(m_b.group(2))),
        out,
    )
    out = re.sub(
        rf"(?<![0-9.,，．])((?:[1-9](?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*))\s*百(?=\s*{myriad_unit_rx})",
        lambda m_b: _shift_exact_decimal_str(m_b.group(1), 2, "", m_b.group(2)),
        out,
    )
    out = re.sub(
        rf"(?<![0-9.,，．])([1-9])\s*千\s*([0-9]{{3}})\s*{myriad_unit_la}",
        lambda m_k: str(int(m_k.group(1)) * 1000 + int(m_k.group(2))),
        out,
    )
    out = re.sub(
        rf"(?<![0-9.,，．])((?:[1-9](?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*))\s*千(?=\s*{myriad_unit_rx})",
        lambda m_k: _shift_exact_decimal_str(m_k.group(1), 3, "", m_k.group(2)),
        out,
    )
    out = re.sub(
        rf"(?<![0-9.,，．])([1-9][0-9]?)\s*万\s*([0-9]{{1,4}}|[1-9][^\S\r\n]*[,，][^\S\r\n]*[0-9]{{3}})\s*{myriad_unit_la}",
        lambda m_w: str(int(m_w.group(1)) * 10000 + int(re.sub(r"[,，\s]+", "", m_w.group(2)))),
        out,
    )
    out = re.sub(
        rf"(?<![0-9.,，．])((?:[1-9][0-9]?(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*))\s*万(?=\s*{myriad_unit_rx})",
        lambda m_w: _shift_exact_decimal_str(m_w.group(1), 4, "", m_w.group(2)),
        out,
    )
    out = re.sub(
        r"[0-9.,，]*[万千百]\s*[0-9][0-9.,，]*(?=\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?![A-Za-z]))",
        "0,00",
        out,
    )
    # Stage 4: Fixed-point whole-expression RIGHT-residue sweeper — guarantees no trailing operator, fraction, mixed 'と' part, or additional same-dimension quantity after a unit leaves the leading unit quantity intact
    cap_base_u_s4 = r"(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?![A-Za-z])"
    not_ortho_unit_la = (
        r"(?![0-9.,，/／⁄∕÷⧸╱⟋➗\s]*(?:分の|円|銭|ドル|税込|税抜|税別|mAh|mah|MAH|Wh|wh|W|w|kcal|"
        r"ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m|"
        r"枚|個|粒|包|袋|本|点|つ|セット|箱|缶|パック|回|日|時間|分|秒|ヶ月|か月|カ月|年|月|週|"
        r"種|種類|色|カラー|段階|位|冠|番|号|代|歳|才|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|倍|割|度|℃|V|A|Hz|章|節|項|[A-Za-z]))"
    )
    verbal_arith_tail_pat = (
        r"(?:"
        r"\s*を\s*(?:[^。、，！？!?\n]{0,18}?(?:で\s*)?(?:(?:割|わ)(?:っ|り|る|れ)|除(?:し|す))|[^。、，！？!?\n]{0,14}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料|定価|通常価格|元値)[^。、，！？!?\n]{0,10}?(?:に\s*(?:(?:足|た)(?:し|す|した)|(?:加|くわ)え|加算|追加|上乗せ|プラス|掛け|かけ|乗じ)|から\s*(?:(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|減じ))|[0-9一二三四五六七八九十]+\s*等分|(?:[0-9一二三四五六七八九十]+(?:\s*(?:つ|個|本|袋|箱|包|枚|回|日|人|口|パック|セット|段階))?|半分|半量|半額|小分け)\s*に\s*(?:(?:割|わ)(?:っ|り|る)|分け|わけ|分割|配分)|(?:[二三四五六七八九十2-9]|半分|半量|半額|倍|小分け)に\s*し(?:た|て|ます)|(?:[0-9一二三四五六七八九十.]+\s*)?倍\s*(?:に\s*)?し(?:た|て|ます)|[0-9一二三四五六七八九十.]+(?:\s*(?:倍|割|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パー|percent|pct))?\s*(?:に\s*)?(?:掛け|かけ|乗じ|足し|たし|増やし|ふやし|減らし|へらし|し(?:た|て|ます))|(?:折半|山分け|半減|倍増|割り引|割引|値引き|値下げ|値上げ|希釈|薄め|換算|按分|分割)|(?:基準|ベース|もと|元|目安|参考)に)|"
        r"\s*に\s*(?:[^。、，！？!?\n]{0,18}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料)[^。、，！？!?\n]{0,10}?)?(?:掛け|かけ|乗じ)|"
        r"\s*に\s*[^。、，！？!?\n]{0,14}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料)[^。、，！？!?\n]{0,10}?(?:(?:足|た)(?:し|す|した)|(?:加|くわ)え|加算|プラス|上乗せ|追加)|"
        r"\s*から\s*(?:[^。、，！？!?\n]{0,20}?)?(?:引(?:い|き|く|いた)|減(?:ら|じ)|へら|差し引|割り引|割引|値引き|オフ|OFF)|"
        r"\s*より(?:も)?\s*[^。、，！？!?\n]{0,18}?(?:引(?:い|き|く|いた)|減(?:ら|り|っ|じ)|へら|少な|多(?:い|く)|増(?:え|や|し)|ふや|安(?:い|く)|高(?:い|く)|下が|上が|割引|値引き|オフ|OFF)|"
        r"\s*で\s*(?:(?:割|わ)(?:っ|り|る|れ)|除(?:し|す))|"
        rf"\s*(?:のうち|の内)(?:の)?\s*{ratio_adv_opt_pat}(?:半分|半量|半額|倍|一部|[0-9,，./／⁄∕÷⧸╱⟋➗\u00bc-\u00be\u2150-\u215f一二三四五六七八九十百千万]+(?:\s*(?:{pct_or_ratio_u_pat}|mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包|袋|本|円|銭))?)"
        r")"
    )
    kome_dec_frac_op_pat = r"※(?=\s*(?:\.[0-9]|[0-9]+\.[0-9]|[0-9,，]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9,，]|[\u00bc-\u00be\u2150-\u215f]))"
    s4_op_rhs_pat = rf"[（(\[［]?\s*(?:半分|半量|[0-9]+(?:\.[0-9]+)?[eE][+＋\-－−]?[0-9]+|[一二三四五六七八九十百千万]+|{rhs_qty_atom_pat})\s*[)）\]］]?(?:\s*倍)?"
    stage4_cap_right_re = re.compile(
        rf"(?<![0-9.,，．])(?:0,00|[0-9,，]+(?:\.[0-9]+)?)\s*{cap_base_u_s4}(?:"
        rf"\s*(?:半(?![分額値減増端袋玉身月年日時世透永熟生径周円球面導体])|半分|半量|(?:と|や|の|[+＋➕])\s*(?:半分|半量|一部|残り))|"
        rf"\s*{post_ratio_part_pat}\s*{post_ratio_mod_pat}|"
        rf"{verbal_arith_tail_pat}|"
        rf"\s*(?:[+＋➕×✕✖＊\*⋅∙÷∕⁄±∓^＾]|{kome_dec_frac_op_pat}|(?<![A-Za-z])[xX](?=\s*[0-9\u00bc-\u00be\u2150-\u215f（(])|[\-－−](?=\s*[（(]?\s*{same_dim_rhs_num_pat}\s*[)）]?\s*(?:$|[。、，！？!?\s)）\]】]|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m(?![A-Za-z])))|[/／⧸╱⟋➗](?=\s*[（(]?\s*{same_dim_rhs_num_pat}\s*[)）]?{not_ortho_unit_la})|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)\s*{s4_op_rhs_pat}(?:\s*(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包|袋|本)(?![A-Za-z]))?|"
        rf"\s*(?:と|や|[+＋➕\-－−])\s*(?:あと|さらに|大さじ|小さじ|コップ)?\s*{same_dim_rhs_num_pat}\s*(?:合|升|勺|カップ|杯|滴|オンス|oz|ポンド|lb|インチ|inch|フィート|ft)|"
        rf"(?:\s*(?:と|や)\s*|[^\S\r\n]*){same_dim_rhs_num_pat}{not_ortho_unit_la}"
        rf")"
    )
    stage4_yen_right_re = re.compile(
        rf"(?<![0-9.,，．])(?:0,00|[0-9,，]+(?:\.[0-9]+)?)\s*円(?:"
        rf"\s*(?:半額|半値|半分|分(?![割払])|(?:と|や|の|[+＋➕])\s*(?:半額|半値|半分|一部))|"
        rf"\s*[（(]?\s*[0-9一二三四五六七八九十.]+\s*(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パー(?![セツマカテトリクスプルキミ])|percent|PERCENT|pct|PCT|割)\s*(?:OFF|off|オフ|引き?|割り?引き?|割引|増し?)\s*[)）]?|"
        rf"\s*{post_ratio_part_pat}\s*{post_ratio_mod_pat}|"
        rf"{verbal_arith_tail_pat}|"
        rf"\s*(?:[+＋➕×✕✖＊\*⋅∙÷∕⁄±∓^＾]|{kome_dec_frac_op_pat}|(?<![A-Za-z])[xX](?=\s*[0-9\u00bc-\u00be\u2150-\u215f（(])|[\-－−](?=\s*[（(]?\s*{same_dim_rhs_num_pat}\s*[)）]?\s*(?:$|[。、，！？!?\s)）\]】]|円|銭))|[/／⧸╱⟋➗](?=\s*[（(]?\s*{same_dim_rhs_num_pat}\s*[)）]?{not_ortho_unit_la})|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)\s*(?:半額|{s4_op_rhs_pat})(?:\s*(?:円|銭))?|"
        rf"\s*(?:と|や)\s*(?:あと|さらに)?\s*{same_dim_rhs_num_pat}(?:\s*(?:円|銭))?(?![0-9.,，\s]*(?:mAh|mah|MAH|Wh|wh|W|w|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|袋|本|点|つ|セット|回|日|時間|分|秒|年|月|週|種|色|%|％|パーセント|ﾊﾟｰｾﾝﾄ|[A-Za-z]))|"
        rf"\s*に\s*(?:あと|さらに)?\s*{same_dim_rhs_num_pat}\s*(?:円|銭)\s*(?:追加|足し|足す|加え|上乗せ|加算)|"
        rf"\s*[0-9,，]+\s*銭"
        rf")"
    )
    for _ in range(6):
        nxt_r = stage4_cap_right_re.sub("0,00ml ", out)
        nxt_r = stage4_yen_right_re.sub("0,00円 ", nxt_r)
        if nxt_r == out:
            break
        out = nxt_r
    all_unit_la = r"(?=\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚|個|粒|包|袋|本|点|つ|回|日|食|杯|人前|滴|W|w|%|％)(?![A-Za-z]))"

    def _merge_any_sep_chain(m_sc: re.Match[str]) -> str:
        g = m_sc.group(1)
        if re.fullmatch(r"[1-9][0-9]{0,2}(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]+)[0-9]{3})+(?:\.[0-9]+)?", g):
            return re.sub(r"[,，\s]+", "", g)
        return g

    out = re.sub(
        rf"(?<![0-9.,，．/／⁄∕÷⧸╱\\＼:：∶\ue100-\ue8ff])([0-9]+(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]+)[0-9]+)+(?:\.[0-9]+)?){all_unit_la}",
        _merge_any_sep_chain,
        out,
    )

    def _merge_yen_chain(m_yc: re.Match[str]) -> str:
        g = m_yc.group(1)
        if re.fullmatch(r"[1-9][0-9]{0,2}(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]+)[0-9]{3})+(?:\.[0-9]{1,2})?", g):
            parts = g.split(".")
            digits_only = re.sub(r"[,，\s]+", "", parts[0])
            rem = len(digits_only) % 3 or 3
            chunks = [digits_only[:rem]] + [digits_only[i:i + 3] for i in range(rem, len(digits_only), 3)]
            return ",".join(chunks) + (("." + parts[1]) if len(parts) > 1 else "")
        return g

    out = re.sub(
        r"(?<![0-9.,，．/／⁄∕÷⧸╱\\＼:：∶\ue100-\ue8ff])([0-9]+(?:(?:[^\S\r\n]*[,，][^\S\r\n]*|[^\S\r\n]+)[0-9]+)+(?:\.[0-9]+)?)(?=\s*円)",
        _merge_yen_chain,
        out,
    )
    return _unmask_verified_id_tokens(out, saved_ids)


def _canonical_cap_compare_key(tok: str) -> str:
    s = re.sub(r"[\s,，]+", "", _norm_cap_numeric_str(tok)).replace("．", ".")
    m = re.fullmatch(
        r"([0-9]+(?:\.[0-9]+)?)(mAh|ml|mL|ML|kg|mg|g|L|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本セット|個セット|点セット|袋セット|cm|センチ|メートル|m)",
        s,
        re.I,
    )
    if not m:
        return s.lower().rstrip("り")
    val = float(m.group(1))
    u = m.group(2)
    u_low = u.lower()

    def _fmt_num(v: float) -> str:
        if abs(v - round(v)) < 1e-6:
            return str(int(round(v)))
        return str(round(v, 4)).rstrip("0").rstrip(".")

    if u_low == "mah":
        return f"mah:{_fmt_num(val)}"
    if u_low in {"ml", "l"}:
        ml_v = val * 1000.0 if u_low == "l" else val
        return f"vol_ml:{_fmt_num(ml_v)}"
    if u_low in {"kg", "g", "mg"}:
        g_v = val * 1000.0 if u_low == "kg" else (val / 1000.0 if u_low == "mg" else val)
        return f"wt_g:{_fmt_num(g_v)}"
    if u_low in {"cm", "センチ", "メートル", "m"}:
        cm_v = val * 100.0 if u_low in {"メートル", "m"} else val
        return f"len_cm:{_fmt_num(cm_v)}"
    u_cnt = u_low.rstrip("り")
    if u_cnt == "粒入":
        u_cnt = "粒"
    return f"cnt:{_fmt_num(val)}:{u_cnt}"


_ALL_CAP_QTY_SCRUB_RE = re.compile(
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本セット|個セット|点セット|袋セット|cm|センチ|mm|メートル|m)(?![A-Za-z])",
    re.I,
)


def _clause_is_non_target_cap_owner(
    cl: str,
    target_is_refill: bool,
    target_is_trial: bool,
    target_is_large: bool,
    target_is_multiset: bool,
    target_cat_rx: re.Pattern[str] | None,
    foreign_cat_rx: re.Pattern[str] | None,
) -> bool:
    m_acc = ACCESSORY_OR_OTHER_SKU_PREFIX_RE.search(cl)
    if m_acc:
        m_qty = _ALL_CAP_QTY_SCRUB_RE.search(cl)
        if not m_qty or m_acc.start() < m_qty.start():
            return True
        tail_after_qty = cl[m_qty.end():]
        if re.search(
            r"(?:[（(]\s*|(?:は|とは)\s*)(?:サンプル|試供品|テスター|おまけ|特典|ノベルティ|別売(?:り)?|他社(?:品|製品)?|従来品|旧(?:品|商品|製品|モデル|仕様))(?!付き|つき|付属|同梱)",
            tail_after_qty,
        ):
            return True
    if _CAP_PACK_OR_MAX_QUAL_RE.search(cl):
        return True
    if not target_is_refill and REFILL_VARIANT_WORD_RE.search(cl):
        return True
    if target_is_refill and re.search(r"本体(?:ボトル|容器)", cl) and not REFILL_VARIANT_WORD_RE.search(cl):
        return True
    if not target_is_trial and TRIAL_VARIANT_WORD_RE.search(cl) and not re.search(r"(?:本品|この商品|当商品|本製品)は", cl):
        return True
    if not target_is_large and LARGE_VARIANT_WORD_RE.search(cl) and not re.search(r"(?:本品|この商品|当商品|本製品)は", cl):
        return True
    if (
        not target_is_multiset
        and (
            MULTISET_VARIANT_TITLE_RE.search(cl)
            or _MULTI_BUNDLE_WORD_RE.search(cl)
            or re.search(r"[2-9二三四五六七八九十]\s*(?:本|個|点|袋|箱|枚|缶|パック)分|(?:合計|総量|総重量|総容量)", cl)
        )
        and not re.search(r"(?:本品|この商品|当商品|本製品)は", cl)
    ):
        return True
    if foreign_cat_rx is not None and foreign_cat_rx.search(cl) and not (target_cat_rx is not None and target_cat_rx.search(cl)):
        return True
    return False


def _clause_is_explicit_target_cap_owner(
    cl: str,
    target_is_refill: bool,
    target_cat_rx: re.Pattern[str] | None,
) -> bool:
    if target_is_refill:
        return bool(REFILL_VARIANT_WORD_RE.search(cl) or re.search(r"本品|この商品|当商品|本製品", cl))
    if re.search(r"本品|この商品|当商品|本製品|現品|通常(?:品|サイズ)|標準サイズ|レギュラー(?:品|サイズ)", cl):
        return True
    return bool(target_cat_rx is not None and target_cat_rx.search(cl))


_LEAD_BRACKET_HDR_RE = re.compile(
    r"^\s*(?:【([^】]{1,32})】|［([^］]{1,32})］|\[([^\]]{1,32})\]|＜([^＞]{1,32})＞|<([^>]{1,32})>|《([^》]{1,32})》|≪([^≫]{1,32})≫|[■◆●▲▼▶▸]\s*([^\s。：:]{1,26})\s*[:：]?)\s*(.*)$"
)
_HDR_ATTR_SUFFIX_GUARD_RE = re.compile(r"(?:付き|つき|付属|同梱|込み|無料|対応|可能|OK|不要|なし|無し|いらず)$", re.I)
_HDR_BACKWARD_ANAPHORA_RE = re.compile(
    r"^(?:(?:なお|ただし|また|ちなみに|※|＊)?[、，\s]*(?:(?:これ|それ|あれ|こちら|そちら|上記|以上|これら|先ほど|さっき|今)(?:の?(?:価格|値段|金額|料金|売価|容量|内容量|正味量|重さ|重量|サイズ|分量|説明|記載|表記|表示|仕様|数値|数字|値|データ|情報|内容|入力|設定|もの))?|この(?:価格|値段|金額|料金|売価|容量|内容量|正味量|重さ|重量|サイズ|分量|説明|記載|表記|表示|仕様|数値|数字|値|データ|情報|内容|入力|設定))は|"
    r"[【［\[（(「『〈《＜<《≪※＊■◆●▲▼▶▸\s]*(?:お詫びと)?(?:訂正|修正|撤回|取り消し|取消|誤り|間違い|誤記|誤植|ミス|不正解|誤)(?:です|します|事項|内容|箇所|対象|項目|あり|有(?:り)?|なし|無し)?(?:[】］\]）)」』〉》＞>》≫:：=＝\s]|$))"
)
_HDR_NON_TARGET_TOPIC_RE = re.compile(
    r"付属|同梱|セットの|別売|オプション|おまけ|特典|ノベルティ|サンプル|試供品|テスター|"
    r"ギフト(?:ボックス|箱|袋)?|専用(?:ポンプ|ボトル|ケース|ホルダー|スタンド|ポーチ|箱|袋|キャップ|フタ|スプーン|スパチュラ)|"
    r"他社|他ブランド|競合|類似品|姉妹品|シリーズ品|別商品|別製品|別サイズ|他サイズ|サイズ違い|別容量|"
    r"従来|旧|過去|去年|昨年|一昨年|当時|以前|改定前|変更前|値上げ前|値下げ前|リニューアル前|"
    r"参考(?:価格|値)?|メーカー希望|希望小売|比較対照|比較対象|"
    r"送料(?!無料|込み)|配送料?|配送費|配達料?|郵送料?|発送料?|返送|返品|手数料|追加料金|クール便|冷凍便|冷蔵便|宅配便?|定形外|メール便|"
    r"初回|2回目|二回目|次回以降|定期(?:便|購入|コース|価格)?|サブスク|会員(?:価格|限定)|セール(?:時|価格)?|キャンペーン(?:時|価格)?|予定(?:価格)?|予価|"
    r"外箱|化粧箱|梱包|パッケージ(?:サイズ|重量)?|容器(?:のみ|単体|重量|サイズ)|"
    r"付け合わせ|つけあわせ|アレンジ(?:レシピ)?"
)
_BARE_HEADING_PRED_VETO_RE = re.compile(
    r"(?:です|ます|ました|でした|だ|である|ない|ません|ある|あります|いる|います|できる|できます|れる|られる|する|します|した|して|"
    r"使う|使える|使え|塗る|飲め|食べ|洗え|焼け|よれ|ベタつ|べたつ|届き|届く|残り|残る|垂れ|張ら|張り|溶け|落ち|取れ|切れ|"
    r"(?:だけ|のみ|ばかり)?(?:で(?:は)?|じゃ)なく(?:て)?|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|に加え(?:て)?|を含め(?:て)?|も含め(?:て)?|をはじめ(?:として)?|を始め(?:として)?|とともに|と共に|と(?:あわせ|合わせ|併せ)(?:て)?|ならびに|並びに|および|及び|(?:を|は)除(?:いて|き|けば|くと)|以外(?:は|が|も))$"
)


_KV_ONLY_TRUTH_RHS_RE = re.compile(
    r"^(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|対象|部分|点|項目|必要|予定))?(?:(?:は|が|も)?\s*(?:なし|無し|ありません|ないです|ございません|ない|不要(?:です)?))|"
    r"正解|当たり|正|正しい|正確|事実|本当|真実|同じ|一緒|そのまま|問題なし|異常なし|間違いなし|誤りなし|OK|○|◯)(?:です|でした|だった|だ)?$"
)
_KV_BAD_OR_TRUTH_RHS_RE = re.compile(
    r"^(?:(?:全くの|まったくの|全然)?別物|(?:別商品|別の商品|他商品|他の商品|他社品|他社製品|別製品|別料理|他料理|旧商品|従来品)(?:の?(?:説明|仕様|情報|内容|数値|口コミ|レビュー|感想|手順|もの))?|"
    r"不正解|誤答|ハズレ|はずれ|正解|当たり|正|正しい|正確|事実|本当|真実|同じ|一緒|そのまま|OK|○|◯|NG|×|✕|✖|バツ|不正|誤|"
    r"間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|"
    r"表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|ダミー|"
    r"無関係|対象外|該当外|未確認|未検証|未使用|未購入|無効|失効|廃止|ボツ|却下|白紙|"
    r"(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾)(?:の?(?:対象|箇所|部分|点|項目|済み|済|必要|予定))?(?:\s*(?:あり|有(?:り)?|必要|なし|無し|不要|ありません|ないです|ございません|ない))?)(?:です|でした|だった|だ)?$"
)


def _classify_section_heading_scope(
    sent_raw: str,
    target_is_refill: bool,
    target_is_trial: bool,
    target_is_large: bool,
    target_is_multiset: bool,
    target_terms: list[str],
    target_cat_rx: re.Pattern[str] | None,
    foreign_cat_rx: re.Pattern[str] | None,
) -> tuple[str, str]:
    st = str(sent_raw or "").strip()
    st_unq = re.sub(r"^[「『\s]+|[」』\s]+$", "", st)
    if (
        not st
        or _HDR_BACKWARD_ANAPHORA_RE.search(st_unq)
        or re.match(
            r"^[・•‣⁃∙●○◯◎■□◆◇▲△▼▽▶▷▸▹★☆※＊\-－ー―—–\*＋\+\s]*(?:"
            r"(?:商品名|品名|製品名|アイテム名|ブランド名|銘柄|型番|品番|販売価格|価格|値段|金額|内容量|容量|重量|重さ|サイズ)\s*[（(【［\[]|"
            r"[【［\[]?\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\s*(?:あり|有(?:り)?))?\s*(?:[】］\]]|\s*[:：=＝]))",
            st_unq,
        )
    ):
        return "", ""

    def _eval_hdr_str(h_raw: str) -> str:
        h = re.sub(r"[:：\s]+$", "", h_raw.strip())
        if not h or _HDR_BACKWARD_ANAPHORA_RE.search(h):
            return ""
        h_core = re.sub(r"(?:について|の説明|の仕様|のご案内|の詳細)(?:です)?$", "", h).strip()
        h_core = re.sub(r"(?:の価格|の容量)$", "", h_core).strip()
        if not h_core or _HDR_ATTR_SUFFIX_GUARD_RE.search(h_core):
            return ""
        if (
            _HDR_NON_TARGET_TOPIC_RE.search(h_core)
            or (not target_is_refill and REFILL_VARIANT_WORD_RE.search(h_core))
            or (target_is_refill and re.search(r"^本体(?:ボトル|容器)?$", h_core) and not REFILL_VARIANT_WORD_RE.search(h_core))
            or (not target_is_trial and TRIAL_VARIANT_WORD_RE.search(h_core))
            or (not target_is_large and LARGE_VARIANT_WORD_RE.search(h_core))
            or (not target_is_multiset and MULTISET_VARIANT_TITLE_RE.search(h_core))
            or (foreign_cat_rx is not None and foreign_cat_rx.search(h_core + "は100円") and not (target_cat_rx is not None and target_cat_rx.search(h_core + "は100円")))
        ):
            return "non_target"
        if target_is_refill and (REFILL_VARIANT_WORD_RE.search(h_core) or re.fullmatch(r"(?:本品|当商品|この商品|本製品|こちら)", h_core)):
            return "target"
        if not target_is_refill and re.fullmatch(
            r"(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ|タイプ)|標準(?:品|サイズ)|レギュラー(?:品|サイズ)|本体(?:ボトル|のみ)?)",
            h_core,
        ):
            return "target"
        for tc in target_terms:
            if re.fullmatch(rf"(?:本|当|この)?{re.escape(tc)}(?:本体)?", h_core):
                return "target"
        return ""

    if re.search(r"^(?:ここからは|ここから先は|以下は)", st):
        if re.search(
            r"^(?:ここからは|ここから先は|以下は)[、，\s]*(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ)|標準サイズ)(?!以外|ではなく|じゃなく)",
            st,
        ):
            return "target", ""
        return "non_target", ""

    mb = _LEAD_BRACKET_HDR_RE.match(st)
    if mb:
        hdr_txt = next((mb.group(i) for i in range(1, 9) if mb.group(i)), "")
        rem_txt = (mb.group(9) or "").strip()
        if not (rem_txt and _KV_BAD_OR_TRUTH_RHS_RE.match(rem_txt)):
            sc = _eval_hdr_str(hdr_txt)
            if sc:
                return sc, rem_txt

    mc = re.match(r"^([^\s。、，：:【】［］\[\]()（）]{2,22})\s*[:：]\s*(.+)$", st)
    if mc and not _BARE_HEADING_PRED_VETO_RE.search(mc.group(1)) and not _KV_BAD_OR_TRUTH_RHS_RE.match(mc.group(2).strip()):
        c_no_mul = MULTISET_VARIANT_TITLE_RE.sub("セット", mc.group(1))
        if not re.search(r"[0-9０-９]", c_no_mul):
            sc_c = _eval_hdr_str(mc.group(1))
            if sc_c:
                return sc_c, mc.group(2).strip()

    if len(st) <= 34 and not re.search(r"[0-9０-９]", st) and re.search(r"(?:について|の説明|の仕様|のご案内|の詳細)(?:です)?$", st):
        sc2 = _eval_hdr_str(st)
        if sc2:
            return sc2, ""

    st_no_mul = MULTISET_VARIANT_TITLE_RE.sub("セット", st)
    if (
        len(st) <= 26
        and not re.match(r"^\s*[（(].*[)）]\s*$", st)
        and not re.search(r"[、，0-9０-９「」『』:：]", st_no_mul)
        and not _BARE_HEADING_PRED_VETO_RE.search(st)
    ):
        sc3 = _eval_hdr_str(st)
        if sc3:
            return sc3, ""
    return "", ""


def _sentence_resets_to_target_product(st: str, target_is_refill: bool, target_terms: list[str]) -> bool:
    s = str(st or "").strip()
    if not s:
        return False
    if target_is_refill:
        return bool(
            re.match(
                r"^(?:本品|当商品|この商品|本製品|こちら|(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|タイプ|パック|パウチ)?)(?:は|が|も|の|について|[：:\s])",
                s,
            )
        )
    if re.match(
        r"^(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ|タイプ)|標準(?:品|サイズ)|レギュラー(?:品|サイズ)|本体(?:ボトル)?)(?:は|が|も|の|について|[：:\s])",
        s,
    ):
        return True
    for tc in target_terms:
        if re.match(rf"^(?:本|当|この)?{re.escape(tc)}(?:本体)?(?:は|が|の(?:内容量|正味量|容量|販売価格|当店価格|価格|お値段|値段|特徴|仕様)|について)", s):
            return True
    return False


_SPEC_PRICE_NOUN_RE = re.compile(
    r"販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|"
    r"価格|お値段|値段|金額|料金|売価|単価|税別|税抜|外税|消費税|税金|値上がり|値上げ|値下がり|値下げ"
)
_SPEC_CAP_NOUN_RE = re.compile(
    r"内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数|分量|"
    r"容器|ボトル|瓶|缶|外箱|化粧箱|梱包|風袋|パッケージ|減量|増量"
)
_MEAS_UNIT_IN_SENT_RE = re.compile(
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])",
    re.I,
)
_EXPERIENTIAL_NON_SPEC_SUBJ_RE = re.compile(
    r"肌|毛穴|乾燥|ベタつ|べたつ|テカ|よれ|ヨレ|崩れ|化粧ノリ|メイク|ファンデ|下地|匂い|香り|刺激|赤み|かゆみ|泡立ち|泡切れ|洗い上がり|寝返り|手間|悩み|ストレス|焦げ|失敗|"
    r"使う量|使用量|塗布量|塗る量|飲む量|食べる量|出す量|プッシュ数|1回量|一回量|使用回数|使う回数|塗る回数|洗う回数|飲む回数|購入回数|リピ(?:ート)?(?:率|回数)?|出番|頻度|時間|持ち(?=[がはも])|コスパ"
)
_NEGATIVE_FEE_EXEMPT_RE = re.compile(
    r"(?:(?:無料|不要|なし|無し|タダ|0円)(?:です|になります|となります|でした)?|かかりません|かからない|頂戴しません|いただきません|発生しません|発生しない|ありません|ございません|できません)$"
)
_PRICE_NON_RETAIL_STRUCT_RE = re.compile(
    r"月額|年額|日額|週額|月払い|年払い|分割(?:払い|金|価格|金額|[0-9]+回)?|リボ(?:払い)?|ボーナス(?:払い|一括)|初回金|[0-9二三四五六七八九十]+回払い|月々|"
    r"年会費|月会費|会費|維持費|管理費|更新料|解約金|違約金|レンタル(?:料|価格|代|金額)?|リース(?:料|価格|代)?|サブスク(?:料金|価格)?|"
    r"頭金|手付金?|内金|申込金|予約金|保証金|デポジット|敷金|礼金|入会金|初期費用|事務手数料|登録料|着手金|前受金|前払金|仮払い?|一部(?:金|負担金)|自己負担(?:額|金)?|実質負担(?:額|金)?|差額|追金|追加金|残金|残価|"
    r"下取り?(?:価格|金額|後|込み|条件)?|買取(?:価格|金額|相場)?|査定(?:額|価格)?|"
    r"卸値|卸売?(?:価格|値)?|仕入れ?(?:値|価格|原価)?|原価|下代|上代|建値|業者(?:価格|販売|向け)?|業務(?:用|価格)|法人(?:価格|向け)|商社価格|取引価格|工場渡し|"
    r"参考(?:価格|値|上代)|希望小売(?:価格)?|メーカー希望|比較対照(?:価格)?|比較対象(?:価格)?|"
    r"開始価格|入札(?:価格|額)?|落札(?:価格|額)?|最低落札|即決価格|オークション|転売(?:価格)?|フリマ(?:価格)?|プレ値|プレミア価格|"
    r"中古(?:品|価格|相場)?|新古品|アウトレット(?:品|価格)?|訳あり(?:品|価格)?|B級品|寄付(?:金額|額)|ふるさと納税|免税(?:価格|店)?|"
    r"社割|社員(?:価格|割引|限定)|スタッフ(?:価格|限定)|関係者(?:価格|限定)|モニター(?:価格|限定)|早割|超早割|クラファン|クラウドファンディング"
)
_REL_PCT_UNIT_PAT = r"(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁)))"
_RELATIVE_RATIO_OR_ARITH_QUAL_PAT = (
    rf"(?:半分|半量|半額|半値|ハーフ|クォーター|折半|山分け|等分|小分け|"
    rf"(?:[0-9一二三四五六七八九十.]+\s*)?倍|[0-9一二三四五六七八九十.]+\s*(?:割(?:り?(?:引|増))?|{_REL_PCT_UNIT_PAT})|"
    rf"[0-9一二三四五六七八九十]+\s*分の\s*[0-9一二三四五六七八九十ー一]+|[0-9]+\s*[/／⁄∕÷⧸╱⟋➗]\s*[0-9]+|[\u00bc-\u00be\u2150-\u215f]|"
    rf"(?:で\s*(?:割|わ)(?:っ|り|る)|除(?:し|す)|を\s*(?:[0-9一二三四五六七八九十.]+\s*(?:で\s*)?)?(?:(?:割|わ)(?:っ|り|る)|掛け|かけ|乗じ)|(?:足|た)(?:し|す|した)|(?:加|くわ)え|(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|(?:増|ふ)や|割り?引き?|割引|値引き|オフ|OFF))"
)
_PRE_TRANSFORM_STATE_PAT = r"(?:縮小|圧縮|伸長|カット|切断|成形|加工|抽出|希釈|濃縮|乾燥|凍結|解凍|加熱|調理|炊飯|湯戻し|変更|改定|リニューアル|減量|増量|分割|割引|値引|値下げ|値上げ|計算|換算|適用)前"
_PRICE_MUTATION_OR_TAX_ANY_RE = re.compile(
    r"値上がり|値上げ|値下がり|値下げ(?![がはも]?ない)|価格改定|料金改定|価格変更|価格見直し|"
    r"(?:販売価格|価格|値段|金額|料金|売価)[がはも]?[^。！？!?\n]{0,16}(?:変わ(?:り|っ|る)|変動|変更|改定|見直|上が(?:り|っ)|下が(?:り|っ)|異な(?:り|る)|違(?:い|う|っ)|未定|不明)|"
    r"(?:今は|現在は|現行(?:品)?は|改定後は?|変更後は?|値上げ後は?|値下げ後は?|リニューアル後は?|セール後は?|最近は?|その後|実際(?:には|は)?|本当は|実は)[^。！？!?\n]{0,18}(?:高くな|安くな|高いです|安いです|半額|半値|(?<!調子が)(?<!気分が)(?<!テンションが)(?<!効率が)(?<!精度が)(?:上が(?:り|っ)|下が(?:り|っ))|値上が|値下が)|"
    rf"[0-9,]+(?:\.[0-9]+)?\s*(?:円|{_REL_PCT_UNIT_PAT}|割)\s*(?:高(?:い|く)|安(?:い|く)|値上が|値下が|引き上げ|引き下げ|上乗せ|加算|増し|引き|割り?引き?|割引|値引き|オフ|OFF)|"
    r"[1-9][0-9,]*\s*円\s*(?:に|へ|まで)\s*(?:な(?:り|っ)|変わ(?:り|っ)|変更|改定|値上げ|値下げ|引き上げ|引き下げ|上が(?:り|っ)|下が(?:り|っ))|"
    r"(?:今は|現在は|現行(?:品)?は|改定後は?|変更後は?|値上げ後は?|値下げ後は?|リニューアル後は?|実際(?:には|は)?|本当は|実は|正確には|正しくは?|正しい(?:販売価格|価格|値段|金額|料金|売価)は|訂正後は?|修正後は?|店頭(?:で)?は|店舗(?:で)?は|実店舗(?:で)?は|通常は)\s*(?:販売価格|価格|値段|金額|料金|売価)?[はがも]?\s*(?:税込(?:み)?\s*|税抜(?:き)?\s*|約\s*|およそ\s*)?[1-9][0-9,]*\s*円|"
    r"(?:その)?うち\s*[1-9][0-9,]*\s*円\s*[はがも]|"
    r"(?:購入|注文|申込|お申し込み|利用|受取|受け取り)(?:に|時|の際)?[はも]?\s*(?:別途|別で|さらに|追加で)?[^。！？!?\n]{0,16}[1-9][0-9,]*\s*円[^。！？!?\n]{0,10}(?:必要|かかり|掛かり|頂戴|発生|加算)|"
    r"(?<!送料は)(?<!配送料は)(?:別途|追加で)\s*(?!送料|配送料)[1-9][0-9,]*\s*円\s*(?:が|は|も)?\s*(?:必要|かかり|掛かり|頂戴|加算|上乗せ)|"
    r"(?:店舗|ショップ|時期|季節|仕入れ|相場|為替|レート|サイズ|カラー|色|ロット|数量)に(?:よって|より|応じて)[^。！？!?\n]{0,16}(?:価格|値段|金額|料金|売価|変動|変わ|異な|違)|"
    r"(?:販売価格|通常価格|小売価格|一般(?:向け)?(?:の)?価格|税込(?:み)?(?:価格)?|総額|支払総額|最終価格|現在(?:の)?価格|本品(?:の)?価格|当店(?:の)?価格)(?:では|じゃ)(?:ありません|ない|ございません)|"
    r"[1-9][0-9,]*\s*円\s*(?:[＋\+]\s*(?:消費税|税(?![込]))|[（(]\s*[＋\+]?\s*(?:外税|消費税(?:別|抜(?:き)?)|税(?:別|抜(?:き)?|別途)?)\s*[)）])|"
    r"(?:消費税|税金?)(?:\s*[0-9.]+(?:%|％|分))?[はがもを]?\s*(?:別|別途|外|加算|プラス|上乗せ|追加|かかり|掛かり|頂戴|必要|請求|含まれ(?:ません|ない|ず|ていません|ていない|ておらず)|除(?:く|い|き))|"
    r"(?:別途|別で|外で)\s*(?:消費税|税金?)(?:\s*[0-9.]+(?:%|％))?[がはもを]?"
)
_CAP_MUTATION_ANY_RE = re.compile(
    r"(?:容量|内容量|正味量|分量|重さ|重量|質量|サイズ|長さ|枚数|個数|粒数)[がはも]?[^。！？!?\n]{0,18}(?:半分|半量|(?:[0-9一二三四五六七八九十]+(?:\.[0-9]+)?\s*)?倍|減(?:り|っ|量|少)|増(?:え|量|加)|変わ(?:り|っ|る)|変更|改定|リニューアル|見直|異な(?:り|る)|違(?:い|う|っ)|未定|不明)|"
    r"(?:減量|増量|容量変更|サイズ変更|仕様変更)(?:され|し(?:ました|ています))|"
    rf"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|本|{_REL_PCT_UNIT_PAT}|割)(?![A-Za-z])\s*(?:多(?:い|く)|少な(?:い|く)|増(?:え|し|量|加)|減(?:り|っ|量|少)|大き(?:い|く)|小さ(?:い|く)|長(?:い|く)|短(?:い|く)|重(?:い|く)|軽(?:い|く))|"
    r"[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|本)(?![A-Za-z])\s*(?:に|へ|まで)\s*(?:な(?:り|っ)|変わ(?:り|っ)|変更|改定|リニューアル|減(?:り|っ|量)|増(?:え|量)|短縮|縮小)|"
    r"(?:今は|現在は|現行(?:品|モデル)?は|リニューアル後は?|変更後は?|改定後は?|仕様変更後は?|実際(?:には|は)?|実測(?:では|は)?|本当は|実は|正確には|正しくは?|正しい(?:内容量|正味量|容量|重さ|重量|サイズ|長さ)は|訂正後は?|修正後は?)\s*(?:内容量|正味量|容量|重さ|重量|サイズ|長さ)?[はがも]?\s*(?:約\s*|およそ\s*)?(?:[1-9][0-9]*(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|枚|個|粒|包)(?![A-Za-z])|"
    r"(?:その)?うち\s*[0-9]+(?:\.[0-9]+)?\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|本)(?![A-Za-z])\s*[はがも]|"
    r"(?:本品(?:の)?(?:容量|内容量|重さ|重量|サイズ|長さ)|現在(?:の)?(?:容量|内容量|重さ|重量|サイズ|長さ)|正味量|実容量|中身(?:の(?:量|容量|重さ))?)(?:では|じゃ)(?:ありません|ない|ございません)"
)
_NEUTRAL_MUTATION_RE = re.compile(
    r"(?:今は|現在は|現行(?:品|モデル|仕様)?(?:で)?は|リニューアル(?:で|後は?)|仕様変更(?:で|後は?)|価格改定(?:で|後は?)|改定後は?|変更後は?|値上げ後は?|値下げ後は?|増量後は?|減量後は?|最近は?|その後|当時と(?:は)?|以前と(?:は)?|発売時と(?:は)?)[^。！？!?\n]{0,24}"
    rf"(?:半分|半量|半額|半値|(?:その|これの|それの|約|およそ)?\s*(?:[0-9一二三四五六七八九十]+(?:\.[0-9]+)?\s*)?倍|[0-9一二三四五六七八九十]+割(?:増し?|引き?|減|増)?|[0-9]+分の[0-9]+|[0-9.]+\s*{_REL_PCT_UNIT_PAT}\s*(?:増|減|アップ|ダウン|引き|割引|オフ|OFF)?|"
    r"減(?:り|っ|少|量)|増(?:え|加|量)|変わ(?:り|っ|る)|変更され|改定され|"
    r"少な(?:い|く)|多(?:い|く)|小さ(?:い|く)|大き(?:い|く)|短(?:い|く)|長(?:い|く)|軽(?:い|く)|重(?:い|く)|高(?:い|く)|安(?:い|く)|"
    r"違(?:い|う|っ)|異な(?:り|る|っ)|別(?:です|になります|となります|の(?:価格|値段|金額|容量|サイズ|長さ|重さ|仕様|もの))|"
    r"調整中|検討中|審査中|準備中|算出中|交渉中|確認中|調査中|改定中|見直し中|未定|未確定|未決定|未承認|未公表|非公開|不明|廃止|"
    r"(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)前|"
    r"(?:仮案|素案|原案|試案|草案|改定案|変更案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|$)|たたき台|叩き台|下書き|ドラフト|"
    r"(?:まだ)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|仮(?![に眠装面名説釈])|暫定|ダミー|参考(?:用|値|程度|価格|表記|記載|まで)?|"
    r"(?:同じ|そのまま|この通り|据え置き)(?:では|じゃ)(?:ありません|ない|ございません)|"
    r"(?:この|その)(?:金額|価格|値段|容量|内容量|量|重さ|サイズ|長さ|数値)(?:では|じゃ)(?:ありません|ない|ございません))|"
    rf"(?:実際(?:には|は)?|実測(?:では|は)?|本当は|実は|正確には)[^。！？!?\n]{{0,24}}(?:少な(?:い|く)|多(?:い|く)|小さ(?:い|く)|大き(?:い|く)|短(?:い|く)|長(?:い|く)|軽(?:い|く)|重(?:い|く)|高(?:い|く)|安(?:い|く)|異な(?:り|る)|違(?:い|う|っ)|{_RELATIVE_RATIO_OR_ARITH_QUAL_PAT}|別)|"
    rf"(?:^(?:ただし|なお|もっとも|とはいえ|ちなみに)[、，\s]*|(?:これ|それ|あれ|こちら|そちら|上記|以上|先ほど|さっき|前出|前述|表記|表示|記載|そこ|ここ|元|基準)\s*(?:の|を|に|から|より|のうち(?:の)?|の内(?:の)?|に対して|に対する)|(?<![ァ-ヶー一-龠])(?:その|この)\s*(?!(?:他|ほか|まま|通り|とおり|場|日|時|後|際|点|ため|為|よう|様|方|上|中|下|辺|へん)))[^。！？!?\n]{{0,18}}{_RELATIVE_RATIO_OR_ARITH_QUAL_PAT}|"
    rf"{_RELATIVE_RATIO_OR_ARITH_QUAL_PAT}(?:に|へ|まで)\s*(?:減(?:り|っ|量)|増(?:え|量)|な(?:り|っ)|変わ(?:り|っ)|変更|縮小|短縮|拡大)|"
    r"(?:これ|それ|表記|記載|以前|当時|従来)より(?:も)?\s*(?:少な(?:い|く)|多(?:い|く)|小さ(?:い|く)|大き(?:い|く)|短(?:い|く)|長(?:い|く)|軽(?:い|く)|重(?:い|く)|高(?:い|く)|安(?:い|く)|増(?:え|量)|減(?:り|っ|量))|"
    r"(?:昨日|きのう|先週|先月|去年|昨年|一昨年|おととし|すでに|既に|[0-9]+月[0-9]+日)(?:で|に|をもって|までの?(?:期間|セール|キャンペーン)?で)?\s*(?:終了|終わ(?:り|っ)|廃止|打ち切り|失効)"
)
_PRICE_ELIG_OR_UNIT_QUAL_RE = re.compile(
    r"税別|税抜(?:き)?|外税|"
    r"(?:会員|メルマガ|LINE|アプリ|WEB|Web|オンライン|店頭|店舗|実店舗|一部店舗|一部地域|初回|新規|お一人様|1人|一人|定期(?:便|購入|コース)?|サブスク|頒布会|タイムセール|セール|キャンペーン|クーポン(?:適用|利用|使用)?|ポイント(?:利用|使用|還元)?|学生|学割|法人|卸|業務用|社員|スタッフ|関係者|モニター|現金(?:払い)?|代引(?:き)?|カード(?:払い)?|本日|今日|今夜|今週|今月|期間|時間|数量|先着)[^。！？!?\n]{0,14}(?:限定|のみ|だけ|専用|対象|限り|条件|適用後|割引後|還元後|利用時|購入時|注文時)|"
    r"(?:初回|新規|会員)(?:の方|の人|のお客様|購入者|注文)(?:のみ|だけ|限定|限り)|"
    r"(?:定期(?:便|購入|コース|割)|サブスク|頒布会|タイムセール|会員価格|初回価格|お試し価格|特別価格|セール価格|キャンペーン価格|卸価格|業務用価格)|"
    r"(?:1|一)(?:本|個|点|袋|箱|枚|粒|包|回|日|食|杯)あたり|(?:日割り|月割り|単価|ドル|ウォン|ユーロ|元|為替|レート)換算"
)
_NON_TARGET_PROD_OWNER_PAT = (
    r"(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|"
    r"(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\s*の?\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|"
    r"(?:前に|以前|昔|先月|去年|前回)\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|"
    r"他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|"
    r"旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|"
    r"前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\s*(?:より|と比べて|に比べ|と比較して))"
)
_SPEC_ERROR_OR_CHANGED_VERB_PAT = (
    r"(?:間違(?:い|っ|え)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|混同|誤認)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|"
    r"誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|設定ミス|印刷ミス|登録ミス|転記ミス|変換ミス|記入ミス|コピペミス|貼り付けミス|ミス(?!な(?:く|い))|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|創作|フィクション|フェイク|虚偽|架空|捏造|事実無根|誤情報|ダミー情報|でたらめ|デタラメ|出鱈目|出まかせ|当てずっぽう|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|"
    r"(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測)(?!以上|通り|どおり|超え|より)|"
    r"根拠(?:が|の|も)?(?:ない|ありません|乏しい|不明|未確認)|裏付け(?:が|の|も)?(?:ない|ありません|取れてい(?:ません|ない))|"
    r"実話(?:では|じゃ)(?:ありません|ない|ございません)|未使用|未開封|未試用|未購入|未体験|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明|"
    r"勘違い|思い違い|見間違い|聞き間違い|書き間違い|入力間違い|打ち間違い|事実と異な|事実に反|実際と異な|実態と異な|真実と異な|不正確|"
    r"(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|"
    r"(?:忘れて(?:ください|下さい)|忘れ(?:ます|ました)|無視(?:し|さ|して)|スルー(?:し|して)|読み飛ばし|なかったことに|無かったことに|白紙に)|"
    r"撤回|取り消|取消|削除|破棄|無効|失効|廃止|ボツ|却下|無関係|(?:差し替え|差替|書き換え|書換|訂正|修正)(?:し|さ|いたし|致し|済み|済|予定|対象)|"
    r"(?:変更|改定|改訂|更新|見直し|刷新|リニューアル|切り替え|切替|移行|廃止|終了|値上げ|値下げ|増量|減量|縮小|拡大|短縮)(?:済み|済|され|し(?:ました|ています|ております|た))"
)
_PRICE_NOUN_DISQUAL_RE = re.compile(
    rf"昨日|きのう|一昨日|おととい|前日|先月|前月|先週|前週|去年|昨年|一昨年|おととし|前年|前年度|昨年度|一昨年度|旧年度|当時|以前|昔|過去|前回|先ほど|さっき|旧|従来|{_PRE_TRANSFORM_STATE_PAT}|発売(?:時|当初)|セール時|キャンペーン時|"
    r"本日限り|今日限り|今夜限り|期間限定|時間限定|数量限定|先着|定期(?:便|購入|コース|割)?|サブスク|頒布会|タイムセール|セール|キャンペーン|クーポン|ポイント還元|会員|初回|お試し|学割|法人|卸|業務用|社員|社割|スタッフ|関係者|モニター|早割|クラファン|"
    r"[0-9]{1,4}年(?:前|時点|当時|度)?|[0-9]+(?:ヶ月|か月|カ月|週間|日)前|[0-9]+月[0-9]+日|まで|来月|来年|来年度|来週|明日|次回|今後|終了|"
    rf"{_SPEC_ERROR_OR_CHANGED_VERB_PAT}|予定|見込み|想定|概算|試算|推計|推定|目安|"
    r"仮(?![に眠装面名説釈])|暫定|ダミー|プレースホルダ|サンプル値|見本|一例|例示|参考例|記入例|入力例|表示例|記載例|具体例|"
    r"(?:仮案|素案|原案|試案|草案|企画案|価格案|料金案|改定案|変更案|候補案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|として|にすぎ|に過ぎ|[。、，）)\s]|$)|"
    r"たたき台|叩き台|下書き|ドラフト|メモ(?:書き|用)?|(?:社内|内部|管理|確認|検証|開発|制作|校正)(?:用|向け|専用|資料|メモ)|"
    r"(?<!パッチ)(?<!アレルギー)(?<!スティンギング)(?<!ノンコメドジェニック)(?<!皮膚刺激)(?<!連続装用)(?<!耐久性)(?<!落下)(?<!品質)テスト(?:用|データ|入力|値|表記|記載|数値|数字|価格|金額)?(?!済み|済|クリア|実施|合格)|"
    r"未定|未確定|未決定|未承認|未公表|非公開|不明|不詳|調査中|確認中|調整中|検討中|審査中|準備中|算出中|交渉中|(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)前|"
    r"(?:まだ|現在)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|"
    r"(?:変更|改定|見直し|修正|前後|変動)(?:の|する|される|となる)(?:可能性|予定|見込み|場合)|"
    r"(?:正式|正確|確定|最終|本番|実売|本当|実際|現行|最新|事実|正しい)[^。！？!?\n]{0,12}(?:では|じゃ|く)(?:ありません|ない|ございません)|"
    rf"参考|希望小売|上限|下限|最大|最小|最低|最高|平均|実質|{_RELATIVE_RATIO_OR_ARITH_QUAL_PAT}|{_NON_TARGET_PROD_OWNER_PAT}|"
    r"他店|他店舗|別店舗|一部店舗|限定店舗|実店舗のみ|店頭(?:のみ|限定)|路面店|百貨店|デパート|免税(?:店|価格)?|空港(?:限定|店)?|アウトレット|他サイト|別サイト|外部サイト|他モール|フリマ|オークション|転売|並行輸入|個人輸入|中古|新古品|訳あり|B級品|"
    r"海外(?!(?:製|産|ブランド|コスメ|メーカー|セレブ|トレンド|人気))|現地|本国|国外|外国|ドル|ウォン|ユーロ|為替|レート|"
    r"別売|付属|同梱|おまけ|特典|サンプル|試供品|送料(?!無料|込み)|配送料|配送費|配達料|返送費|手数料|異な|違"
)
_CAP_PACK_OR_MAX_QUAL_RE = re.compile(
    r"(?:容器|ボトル|瓶|缶|箱|外箱|化粧箱|パッケージ|包装|梱包|風袋|キャップ|フタ|スパチュラ|付属品|氷|グレーズ|シロップ|液汁|タレ|たれ|つゆ|スープ|保冷剤|乾燥剤)(?:込み|込|を含(?:みます|む|んだ|んでい)|ごと|のみ|単体)|"
    r"(?:容器|ボトル|瓶|缶|箱)の?(?:最大|満水|限界|上限)|"
    r"空き?(?:容器|ボトル|瓶|缶|箱|ケース|チューブ|ジャー|パック|パウチ)|"
    r"(?:希釈(?:後|時)|薄めた(?:後|時|とき)|水で戻した(?:後|時)|戻した(?:後|時)|調理後|加熱後|茹で(?:た後|上がり)|炊き上がり|焼き上がり)"
)
_CAP_NOUN_DISQUAL_RE = re.compile(
    rf"昨日|きのう|一昨日|おととい|前日|先月|前月|先週|前週|去年|昨年|一昨年|おととし|前年|前年度|昨年度|一昨年度|旧年度|当時|以前|昔|過去|旧|従来|{_PRE_TRANSFORM_STATE_PAT}|希釈後|調理後|発売(?:時|当初)|"
    r"[0-9]{1,4}年(?:前|時点|当時|度)?|[0-9]+(?:ヶ月|か月|カ月|週間|日)前|まで|来月|来年|来年度|来週|明日|次回|今後|終了|"
    rf"{_SPEC_ERROR_OR_CHANGED_VERB_PAT}|予定|見込み|想定|概算|試算|推計|推定|目安|"
    r"仮(?![に眠装面名説釈])|暫定|ダミー|プレースホルダ|サンプル値|見本|一例|例示|参考例|記入例|入力例|表示例|記載例|具体例|"
    r"(?:仮案|素案|原案|試案|草案|企画案|仕様案|改定案|変更案|候補案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|として|にすぎ|に過ぎ|[。、，）)\s]|$)|"
    r"たたき台|叩き台|下書き|ドラフト|メモ(?:書き|用)?|(?:社内|内部|管理|確認|検証|開発|制作|校正)(?:用|向け|専用|資料|メモ)|"
    r"(?<!パッチ)(?<!アレルギー)(?<!スティンギング)(?<!ノンコメドジェニック)(?<!皮膚刺激)(?<!連続装用)(?<!耐久性)(?<!落下)(?<!品質)テスト(?:用|データ|入力|値|表記|記載|数値|数字|容量)?(?!済み|済|クリア|実施|合格)|"
    r"未定|未確定|未決定|未承認|未公表|非公開|不明|不詳|調査中|確認中|調整中|検討中|審査中|準備中|算出中|交渉中|(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)前|"
    r"(?:まだ|現在)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|"
    r"(?:変更|改定|見直し|修正|前後|変動)(?:の|する|される|となる)(?:可能性|予定|見込み|場合)|"
    r"(?:正式|正確|確定|最終|本番|本当|実際|現行|最新|事実|正しい)[^。！？!?\n]{0,12}(?:では|じゃ|く)(?:ありません|ない|ございません)|"
    rf"参考|上限|下限|最大|最小|最低|最高|平均|理論値|設計値|{_RELATIVE_RATIO_OR_ARITH_QUAL_PAT}|{_NON_TARGET_PROD_OWNER_PAT}|"
    r"海外(?!(?:製|産|ブランド|コスメ|メーカー|セレブ|トレンド|人気))|現地|本国|免税店|業務用|訳あり|中古|"
    r"別売|付属|同梱|おまけ|特典|サンプル|試供品|他店|他店舗|別店舗|他サイト|別サイト|外箱|化粧箱|梱包|風袋|空き?瓶|空き?容器|空き?ボトル|異な|違"
)
_MULTI_BUNDLE_WORD_RE = re.compile(
    r"(?:[2-9二三四五六七八九十百千]+\s*(?:本|個|点|袋|箱|枚|缶|瓶|ボトル|パック|つ|セット|ケース|カートン|ダース)|(?:[1一]\s*)?(?:箱|ケース|カートン|ダース|パレット|ロット|ボール)\s*(?:分|単位|売り|まるごと|丸ごと|合計|総量|総計)|[2-9][0-9]*\s*[×xX＊\*]\s*[0-9]+|[×xX＊\*]\s*(?:[2-9][0-9]*|1[0-9]+|[二三四五六七八九十])|(?<![ァ-ヶー])ペア|複数|まとめ(?:買い|売り|て)?|(?<![ァ-ヶー])セット(?:全体|販売|購入)|箱売り|ケース売り|ダース)"
)
_LEAD_DISCOURSE_CONJ_PAT = (
    r"(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|"
    r"なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|"
    r"すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)"
)
_CASE_OR_FOCUS_PARTICLE_PAT = r"(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)"
_ANAPHORIC_SPEC_SUBJ_PREFIX_PAT = (
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*"
    r"(?:"
    r"(?:(?:これ|それ|あれ|こちら|そちら|あちら|これら|それら|上記|以上|上述|前述|前出|前項|前記|先述|以下|下記|先ほど|さきほど|さっき|直前|冒頭|最初|最後|前半|後半|ここまで|そこまで|これまで|今まで|いままで|先ほどまで|さっきまで|上まで|前まで|これより上|これより前|表記|表示|記載|掲載|記述|入力|設定|登録|説明|案内|正誤|真偽|事実関係|出所|根拠)(?:の?(?:数値|数字|値|データ|情報|内容|入力|設定|登録|仕様|スペック|項目|記載|表記|表示|掲載|記述|説明|説明文|案内|発言|発話|コメント|投稿|主張|回答|書き込み|文|文章|文面|行|箇所|話|件|こと|事|部分|点|もの|分|すべて|全て|全部|両方|双方|一部|片方))?|"
    r"(?:上の|前の|先の|直前の|今の|いまの|先ほどの|さきほどの|さっきの|最初の|最後の|前半の|後半の|ここまでの|そこまでの|これまでの|今までの|いままでの|先ほどまでの|さっきまでの)|"
    r"(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|今の?|いまの?|次の?|以下の?|下記の?|上記の?|以上の?|前述の?|前出の?|先ほどの?|さきほどの?|さっきの?|最初の?|最後の?|前半の?|後半の?|ここまでの?|そこまでの?|これまでの?|今までの?|いままでの?|表記の?|表示の?|記載の?|掲載の?|記述の?)\s*(?:数値|数字|値|データ|情報|内容|入力|設定|登録|仕様|スペック|項目|記載|表記|表示|掲載|記述|説明|説明文|案内|発言|発話|コメント|投稿|主張|回答|書き込み|文|文章|文面|行|箇所|話|件|こと|事|部分|点|もの|分))"
    rf"\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|については|に関しては|に関しましては|だと|では|なら)[^。！？!?、，,\n]{{0,24}}|"
    r"(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|今の?|いまの?|次の?|以下の?|下記の?|上記の?|以上の?|前述の?|前出の?|先ほどの?|さきほどの?|さっきの?|ここまでの?|これまでの?)\s*)?"
    rf"(?:(?:どちらも|いずれも|両方(?:とも|共)|双方(?:とも|共)|[2-9２-９二三四五六七八九十百]+\s*(?:つ|個|件|項目|点|文|行|箇所)(?:とも|共))(?:\s*{_CASE_OR_FOCUS_PARTICLE_PAT})?|"
    rf"(?:すべて|全て|全部|全項目|全件|両方|双方)\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|とも|共)|"
    rf"(?:どちらか|片方|一方|一部|[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|点|文|行|箇所|番)目|[2-9２-９二三四五六七八九十百]+\s*(?:つ|個|件|項目|点|文|行|箇所))(?:\s*の\s*(?:数値|数字|値|データ|情報|内容|入力|設定|登録|仕様|スペック|項目|記載|表記|表示|掲載|記述|説明|説明文|発言|コメント|投稿|文|文章|行|箇所|話|件|部分|点|もの|分))?\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|とも|共|については|に関しては|だと|では|なら))"
    r"[^。！？!?、，,\n]{0,24}|"
    r"(?:すべて|全て|全部|全項目|全件)\s*(?:ただの|単なる|あくまで(?:も)?|私(?:の)?|自分(?:の)?)?\s*|"
    r"(?:あくまで(?:も)?|単なる|ただの)\s*"
    r")"
)
_ANAPHORIC_SPEC_BAD_PRED_CORE_PAT = (
    rf"(?:{_SPEC_ERROR_OR_CHANGED_VERB_PAT}|{_NON_TARGET_PROD_OWNER_PAT}|{_PRE_TRANSFORM_STATE_PAT}|"
    r"(?<!とは)(?<!と)(?<!とは全く)(?<!と全く)(?<!とはまったく)別物|"
    r"(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\s*(?:商品|製品|品物|品|アイテム|案件)|本品|当品)(?:の|への|に対する|についての|に関する)?\s*(?:数値|数字|値|データ|情報|内容|説明|記述|記載|表記|表示|仕様|スペック|分量|価格|容量|口コミ|レビュー|感想|体験談|発言|話|こと|もの)?(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"希釈後|調理後|加熱後|空き?容器|空き?ボトル|空き?瓶|"
    r"(?:ご)?参考(?:値|用|程度|価格|金額|容量|表記|記載|表示|データ|情報|資料|目安|まで)?|概算|試算|推計|推定|想定|見込み|目安|シミュレーション|理論値|設計値|計算値|平均値?|上限値?|下限値?|最大値?|最小値?|最高値?|最低値?|"
    r"仮(?![に眠装面名説釈])|暫定|ダミー|プレースホルダ|サンプル(?:値|用|データ|表記|記載)|見本(?:用|値|データ|表記)?|"
    r"(?:仮案|素案|原案|試案|草案|企画案|改定案|変更案|候補案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|として|にすぎ|に過ぎ|[。、，）)\s]|$)|たたき台|叩き台|下書き|ラフ|ドラフト|メモ(?:書き|用)?|候補|"
    r"(?:社内|内部|管理|確認|検証|開発|制作|校正|審査|練習|デモ)(?:用|向け|専用|資料|メモ|データ)|"
    r"一例|例示|参考例|記入例|入力例|表示例|記載例|具体例|設定例|(?<![一-龠])例(?:です|でした|になります|となります|として|[。、，）)\s]|$)|"
    r"(?<!パッチ)(?<!アレルギー)(?<!スティンギング)(?<!皮膚刺激)テスト(?:用|データ|入力|値|表記|記載|数値|数字)?(?!済み|済|クリア|実施|合格)|"
    r"予定|未定|未確定|未決定|未承認|未公表|非公開|不明|不詳|調査中|確認中|調整中|検討中|審査中|準備中|算出中|交渉中|集計中|更新中|"
    r"(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)(?:前|待ち)|"
    r"(?:まだ|現在)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|"
    r"(?:変更|改定|見直し|修正|前後|変動)(?:の|する|される|となる)(?:可能性|予定|見込み|余地|場合)|"
    r"(?:正式|正確|確定|最終|本番|実売|本当|実際|現行|最新|事実|正しい)(?:な|の)?(?:数値|数字|値|データ|情報|仕様|記載|表記|表示|もの)?(?:では|じゃ|く)(?:ありません|ない|ございません)|"
    r"異な(?:り|る|っ)|違(?:い|う|っ)|当てになりません|あてになりません|信用できません|信頼できません|使えません|採用できません|該当しません|関係ありません|"
    r"(?:昨日|きのう|一昨日|おととい|前日|先週|前週|先月|前月|去年|昨年|一昨年|おととし|前年|前年度|昨年度|一昨年度|旧年度|当時|以前|過去|前回|発売(?:時|当初)|セール(?:時|期間中)|キャンペーン(?:時|期間中)|明日|来週|来月|来年|来年度)(?:まで|の|での|時点|当時)?|"
    r"他店|他店舗|別店舗|一部店舗|限定店舗|実店舗(?:のみ|限定)?|店頭(?:のみ|限定)?|他サイト|別サイト|外部サイト|他モール|免税店|中古(?:品)?|新古品|アウトレット(?:品)?|訳あり(?:品)?|海外(?:版|仕様|モデル|でのもの|向け)?|現地(?:でのもの|仕様|向け)?|本国(?:仕様|でのもの)?|業務用|法人向け|卸(?:用|向け)?|"
    r"別売(?:り|品)?|付属(?:品)?|同梱(?:品|物)?|おまけ|特典|ノベルティ|サンプル|試供品|テスター)"
)
_PRODROP_SPEC_DISQUAL_PAT = (
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    r"(?:(?:間違っ|間違え|誤っ|見間違え|読み間違え|書き間違え|打ち間違え|取り違え|取違え|混同し|勘違いし|思い違いし|誤認し)(?:て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました))|まし(?:た)|ます|た)|"
    r"(?:誤って|間違えて|間違って|うっかり(?:間違えて|誤って)?|勘違いして|思い違いして|取り違えて|混同して|見間違えて|読み間違えて|適当に|でたらめに|デタラメに|いい加減に|冗談で|ふざけて|当てずっぽうで|出まかせで)\s*[^。！？!?、，\n]{0,16}(?:入力|記入|記載|表記|表示|登録|掲載|投稿|送信|公開|反映|書(?:き|い)|貼(?:り|っ)|載せ|コピペ|コピー|転記|言(?:っ|い)|答え|回答|作成|作(?:り|っ))(?:し(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました)|しまい(?:ました)?|しまっ(?:た|て)))|され(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|おり(?:ます|ました)))|まし(?:た)|て(?:い(?:ます|ました|る|た)|おり(?:ます|ました)|しまい(?:ました)?|しまっ(?:た|て))|た)|"
    r"(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|勘|当てずっぽう|出まかせ|イメージ|雰囲気|ノリ|感覚)(?:だけ)?(?:で|から|のまま|に基づいて)\s*[^。！？!?、，\n]{0,16}(?:入力|記入|記載|表記|表示|登録|掲載|投稿|送信|公開|反映|書(?:き|い)|貼(?:り|っ)|載せ|言(?:っ|い)|答え|回答|作成|作(?:り|っ))(?:し(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て)))|まし(?:た)|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て))|た)|"
    r"(?:(?:確認|検証|調査|チェック|計測|測定|実測|試用|使用|購入|実食|試食)(?:も)?(?:せ|し)(?:ずに|ないで)|(?:使わ|試さ|買わ|食べ|飲ま|見|読ま|調べ|確かめ|測ら|計ら|開け)(?:ずに|ないで))\s*[^。！？!?、，\n]{0,16}(?:入力|記入|記載|表記|表示|登録|掲載|投稿|送信|公開|反映|書(?:き|い)|貼(?:り|っ)|載せ|言(?:っ|い)|答え|回答|レビュー|評価|コメント)(?:し(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て)))|まし(?:た)|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て))|た)|"
    r"(?:嘘|ウソ|うそ|デタラメ|でたらめ|出まかせ|適当なこと|架空の話|作り話)\s*を\s*(?:つ(?:き|い)|書(?:き|い)|言(?:っ|い)|入力し|投稿し|載せ)(?:まし(?:た)|ます|た|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て)))|"
    r"(?:実際(?:に|は|には)?\s*)?(?:使っ|使用し|試し|買っ|購入し|食べ|飲ん|塗っ|着|履い|焼い|作っ|調理し|測っ|確認し|検証し)(?:た|ている)\s*(?:わけ|こと|経験|実績)(?:では|じゃ|は|も)\s*(?:ありません|ない|ないです|ございません|なかった)|"
    r"(?:まだ|一度も|1度も|一回も|1回も|実際(?:に|は|には)?)\s*(?:買っ|購入し|届い|開け|開封し|使っ|使用し|試し|塗っ|食べ|飲ん|作っ|焼い|調理し|確認し|検証し|チェックし|実測し|計測し)て(?:は|も)?\s*(?:いません|いない|おりません)|"
    r"(?:裏付け|確認|検証|根拠|確証)が\s*(?:取れて|できて|得られて)\s*(?:いません|いない|おりません)|"
    r"(?:実際(?:に|は|には)?|まだ|現在)?\s*(?:未使用|未開封|未試用|未購入|未体験|未実食|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明)(?:のまま|の状態|の情報|の数値|の話)?(?:です|でした|だった|になります|だ|である)?|"
    r"(?:撤回|取り消|取消|削除|破棄|訂正|修正|差し替え|差替)(?:いた|致)?し(?:ます|ました)|訂正(?:です|でした)|お詫びと訂正です|"
    r"(?:忘れて|無視して|読み飛ばして|スルーして|なかったことにして|無かったことにして)(?:ください|下さい)|"
    r"(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"(?:正確|本当|事実|真実|実話|実体験|実測|確か|有効|適切)(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"(?:正しい|正確な|正式な|確定した|本当の|実際の|事実の|実在の|最新の|現行の|(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\s*(?:商品|製品|品物|品|アイテム|案件)|本品|当品)(?:の|への|に対する|についての|に関する))\s*(?:数値|数字|値|データ|情報|内容|説明|記述|記載|表記|表示|仕様|スペック|分量|価格|容量|口コミ|レビュー|感想|体験談|発言|話|こと|もの)(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"(?:対象[はがも]?\s*)?(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\s*(?:商品|製品|品物|品|アイテム|案件)|本品|当品)(?:のこと|のもの|の話|向け|用)?(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"(?<!とは)(?<!と)(?:全くの|まったくの|全然)?別物(?:です|でした|だった|になります|だ|である)|"
    r"(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\s*(?:商品|製品|品物|品|アイテム|案件|モデル|型番|ブランド|メーカー)(?:と(?:は|も)?|に(?:は|も)?|へ(?:は)?)\s*[^。！？!?、，\n]{0,16})?(?:無関係(?:です|でした|だった|になります|な話です|の情報です|の内容です|だ|である)|(?:何の)?関係(?:が|は|も)?\s*(?:ありません|ない|ないです|ございません)|関連(?:が|は|も)?\s*(?:ありません|ない|ございません)|該当し(?:ません|ていません))|"
    r"(?:これ|それ|上記|以上)?(?:は|も)?(?:私|自分|本人|自社|当店)の(?:体験|感想|口コミ|レビュー|実体験|使用感|商品|製品)(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|"
    r"(?:(?:私|自分|個人(?:的)?|勝手|単なる|ただの|あくまで(?:も)?)の?\s*)?(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測|当てずっぽう|出まかせ|創作|フィクション|架空|ネタ|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|ダミー(?:テキスト|文)?|サンプル文|例文|テンプレ(?:ート)?文?)(?!以上|通り|どおり|超え|より)(?:の?(?:話|内容|数値|数字|記述|説明|感想|意見|文章|文|もの|こと|域))?(?:です|でした|だった|になります|にすぎません|に過ぎません|だ|である)|"
    r"(?:根拠|裏付け|証拠|確証)(?:の|が|も)\s*(?:ない|乏しい|不明な)?\s*(?:話|情報|内容|数値|数字|説明|記述|噂)?(?:です|でした|だった|ありません|ございません|だ|である)|"
    r"(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|"
    r"(?:真)?(?:逆|反対|あべこべ)(?:です|でした|になります|になりました|となります|になっています|だった|だ)|"
    r"(?:誤り|間違い|誤記|誤植|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|貼り付けミス|不備|事実誤認|誤爆|誤投稿|誤送信|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|でたらめ|デタラメ|出鱈目|虚偽|冗談|ジョーク)(?:(?:が|の)(?:あり(?:ます|ました)|含まれ(?:てい(?:ます|ました)|ます)|(?:見つかり|発覚し|判明し|分かり|わかり|確認され|出|生じ)(?:ます|ました|てい(?:ます|ました)|た)?)|(?:だと|であると|と|であることが|だということが)(?:分かり|わかり|判明し|発覚し|気づき|気付き|確認され)(?:ます|ました|てい(?:ます|ました)|た)?|で(?:す|した)|だった|になります|となります|になっています|となっております|だ|である)?|"
    r"(?:事実|実際|実態|真実)と異な(?:ります|りました|っています|っておりました)|事実に反し(?:ます|ています)|"
    r"(?:勘違い|思い違い|見間違い|書き間違い|入力間違い|取り違え|事実無根|無効|失効|廃止|未定|非公開|調査中|確認中|調整中|検討中|(?:変更|改定|改訂|廃止|終了)(?:済み|済))(?:(?:だと|と)(?:分かり|わかり|判明し|気づき|気付き)(?:ます|ました|た)?|です|でした|だった|になります|となります|になっています|となっております|だ|である)?)|"
    rf"(?:{_NON_TARGET_PROD_OWNER_PAT})(?:(?:だと|であると|と)(?:分かり|わかり|判明し|発覚し|気づき|気付き)(?:ます|ました|た)?|です|でした|だった|になります|になりました|となります|でございます|だ|である)|"
    rf"(?:(?:実際(?:に|は|には)?|本当(?:に|は)?|実は|さっき|先ほど)\s*)?(?:書(?:い|き)|記入し|入力し|記載し|掲載し|投稿し|登録し|貼っ|コピペし|コピーし|転記し|載せ|説明し|紹介し|レビューし|評価し|使っ|使用し|試し|買っ|購入し|食べ|飲ん|焼い|作っ|見)(?:た|てい(?:る|た))のは\s*(?:{_NON_TARGET_PROD_OWNER_PAT}|(?<!とは)(?<!と)別物|(?:私|自分)?の?(?:想像|推測|憶測|予想|作り話|つくり話|創作|フィクション|嘘|ウソ|勘違い|思い違い))(?:の?(?:方|ほう|こと|もの|話|感想|口コミ|レビュー|説明|数値|数字))?(?:だけ|のみ)?(?:です|でした|だった|になります|だ|である)?|"
    rf"(?:{_NON_TARGET_PROD_OWNER_PAT}|{_PRE_TRANSFORM_STATE_PAT}|別人|他人|他の人|ほかの人|別の人|違う人|第三者|赤の他人|昨日|きのう|一昨日|前日|先週|前週|先月|前月|去年|昨年|一昨年|前年|前年度|昨年度|一昨年度|当時|以前|過去|他店|他店舗|別店舗|他サイト|別サイト|海外(?:版|仕様)?|業務用|別売(?:り|品)?|付属(?:品)?|サンプル|試供品|(?:変更|改定|廃止)(?:済み|済)|間違っ(?:た|ている)|誤っ(?:た|ている))\s*(?:の\s*|についての\s*|に関する\s*)?(?:数値|数字|値|データ|情報|内容|仕様|スペック|記載|表記|表示|記述|説明|発言|話|口コミ|レビュー|感想|体験|体験談|評価|コメント|例|件|こと|もの|分)(?:(?:だと|であると|と)(?:分かり|わかり|判明し|発覚し|気づき|気付き)(?:ます|ました|た)?|です|でした|だった|になります|になりました|となります|でございます|だ|である)?"
    r")\s*$"
)
_PSEUDO_CLEFT_MISTAKE_HEAD_PAT = (
    r"(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|"
    r"(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|"
    r"(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|"
    r"(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|"
    r"(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))"
    r"\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)"
)
_OBJECT_OR_COMITATIVE_MISTAKE_DISQUAL_PAT = (
    r"^(?!\s*(?:お?水|油)(?:と|や|の))(?!.*と(?:は|も)\s*(?:仕様|内容|容量|分量|量|サイズ|特徴|性能|処方|使い方|やり方|作り方)[がはも])"
    rf"{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    r"[^。！？!?、，,\n]{0,22}?"
    r"(?:対象商品|該当商品|商品名|製品名|品名|商品|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|欄|枠|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|"
    r"記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容|説明|説明文|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文|文面|テキスト|原稿|下書き|メモ|話|件|部分|箇所|"
    r"口コミ|レビュー|感想|体験談|コメント|データ|仕様|スペック|詳細|特徴|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|"
    r"数値|数字|値|桁|桁数|小数点(?:の?位置)?|単位|計算|換算|分量|量|時間|回数)"
    rf"\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|につきまして|について)\s*[^。！？!?、，,\n]{{0,20}}?"
    r"(?:(?:間違(?:え|っ|い)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|"
    r"(?:違(?:い(?:ます|ました)|う(?:もの|商品|製品)?(?:です|でした)?|った|っ?て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました)))|異な(?:り(?:ます|ました)|る|った|っ?て(?:い(?:ます|ました|る|た)|おり(?:ます|ました))))|"
    r"(?:ずれ|ズレ)(?:て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました))|まし(?:た)|ます|た)|"
    r"逆(?:に\s*(?:書|入力|記載|記入|登録|表記|表示|掲載|載せ|貼|入れ|し|なっ|覚え|思い)|です|でした|だった|だ|になって(?:い|お|た)|になります|になりました)|"
    r"(?:勘違い|思い違い|早合点|誤解|誤認|混同)(?:し|さ|して|で|です|でした|だった)|"
    r"(?:入れ替わ(?:っ|り)|混ざ(?:っ|り)|混入(?:し|して)|紛れ込(?:み|ん)|抜け(?:て|まし|た)|漏れ(?:て|まし|た)|欠落(?:し|して))|"
    r"(?:忘れて(?:ください|下さい)|忘れ(?:まし|た)|無視(?:し|して)|スルー(?:し|して)|(?:なし|無し|無効|ボツ|白紙|なかったこと|無かったこと)に)|"
    r"(?:取り消|取消|撤回|削除|破棄|訂正|修正)(?:し|さ|いたし|致し)(?:ます|ました|た|て)|"
    r"ミス(?:し|っ|です|でした|だった|だ)|"
    r"正し(?:く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした))|"
    r"正確(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|"
    r"合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず)|"
    r"(?:事実|本当|真実|実話)(?:と異な|に反|(?:では|じゃ)(?:ありません|ない|ございません)))|"
    rf"[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*[^。！？!?、，,\n]{{0,18}}?"
    r"(?:対象商品|該当商品|商品名|製品名|品名|商品|製品|品物|品|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|欄|枠|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|"
    r"記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容|説明|説明文|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文|文面|テキスト|原稿|下書き|メモ|話|件|部分|箇所|"
    r"口コミ|レビュー|感想|体験談|コメント|データ|仕様|スペック|詳細|特徴|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|"
    r"販売価格|当店通常価格|通常価格|定価|価格|お値段|値段|金額|料金|売価|単価|内容量|正味量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数|"
    r"数値|数字|値|桁|桁数|小数点(?:の?位置)?|単位|計算|換算|分量|量|時間|回数)"
    r"(?:の方|のほう|の部分|の箇所|の点|だけ|のみ|ばかり)?(?:です|でした|だった|になります|となります|でございます|だ|である)?\s*$|"
    rf"(?:{_NON_TARGET_PROD_OWNER_PAT})\s*と\s*[^。！？!?、，,\n]{{0,16}}(?:間違(?:え|っ|い)|誤(?:り|っ)|取り違え|取違え|混同|勘違い|思い違い|誤認|入れ替わ|ごちゃ混ぜ|一緒)|"
    rf"(?:{_NON_TARGET_PROD_OWNER_PAT})\s*(?:を|は|が|も|の|に|へ|から|について(?:の)?|に関する|向けの?)[^。！？!?、，,\n]{{0,24}}(?:書(?:い|き)|記入|入力|記載|掲載|投稿|送信|登録|貼(?:り|っ)|コピペ|コピー|転記|引用|抜粋|流用|載せ|混入|混ざ|紛れ込|レビュー|コメント|紹介|説明|評価|案内)"
    r")"
)
_NEUTRAL_DEICTIC_DISQUAL_RE = re.compile(
    rf"(?:{_ANAPHORIC_SPEC_SUBJ_PREFIX_PAT}{_ANAPHORIC_SPEC_BAD_PRED_CORE_PAT}|{_PRODROP_SPEC_DISQUAL_PAT}|{_OBJECT_OR_COMITATIVE_MISTAKE_DISQUAL_PAT})"
)
_BARE_DEMONSTRATIVE_REVIEW_NOUN_RE = re.compile(
    r"^(?:ただし|なお|また|ちなみに|※|＊)?[、，\s]*(?:これ|それ|あれ|こちら|そちら)は[^。！？!?\n]{0,28}(?:感想|口コミ|レビュー|体験談)(?:です|でした|だ|になります)?$"
)
_NON_BENIGN_REVIEW_OWNER_IN_DEMO_RE = re.compile(
    rf"(?:{_NON_TARGET_PROD_OWNER_PAT}|別人|他人|他の人|ほかの人|別の人|違う人|第三者|赤の他人|友人|友達|知人|家族|母|父|姉|妹|兄|弟|妻|夫|彼女|彼氏|同僚|架空|フィクション|創作|ダミー|サンプル|見本|嘘|ウソ|想像|推測|憶測|間違い|誤り)"
)
_NEGATED_SPEC_ERROR_ASSURANCE_RE = re.compile(
    r"(?<!だけの)(?<!のみの)(?<!ばかりの)(?:誤り|間違い|ミス|嘘|ウソ|不備|問題|(?:訂正|修正|撤回|削除|差し替え|変更)(?:の?(?:予定|箇所|対象|部分|点|項目|必要))?)(?:では|じゃ|[はがも])\s*(?:ありません|ない|ございません|なく)|間違いな(?:く|い)|(?:間違っ|間違え|誤っ|取り違え|勘違いし|混同し)て(?:は|も)?\s*(?:いません|いない|おりません)"
)
_PRICE_ONLY_TARGET_NOUN_PAT = (
    r"(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)"
)
_CAP_ONLY_TARGET_NOUN_PAT = (
    r"(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数)"
)
_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT = rf"(?:{_PRICE_ONLY_TARGET_NOUN_PAT}|{_CAP_ONLY_TARGET_NOUN_PAT})"
_GEN_NUMERIC_TARGET_NOUN_PAT = r"(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)"
_VOL_NUMERIC_TARGET_NOUN_PAT = r"(?:分量|(?<![一-龠])量)"
_PURE_NUMERIC_NOUN_CORE_PAT = rf"(?:{_GEN_NUMERIC_TARGET_NOUN_PAT}|{_VOL_NUMERIC_TARGET_NOUN_PAT})"
_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT = (
    r"(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|"
    r"記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|"
    r"口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|"
    r"これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠]))"
)
_ANY_RETRACTION_TARGET_HEAD_RE = re.compile(
    rf"(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})"
)
_NARROW_TARGET_TOKEN_SCAN_RE = re.compile(
    rf"({_PRICE_ONLY_TARGET_NOUN_PAT})|({_CAP_ONLY_TARGET_NOUN_PAT})|({_GEN_NUMERIC_TARGET_NOUN_PAT})|({_VOL_NUMERIC_TARGET_NOUN_PAT})"
)
_SINGLE_CONTRAST_TARGET_NP_PAT = (
    rf"(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\s*)?"
    rf"(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})"
    r"(?:の方|のほう|のこと|の部分|の箇所|の点)?"
)
_CONTRASTIVE_NEG_TARGET_STRIP_RE = re.compile(
    rf"{_SINGLE_CONTRAST_TARGET_NP_PAT}(?:\s*(?:と|や|および|及び|・|、|，)\s*{_SINGLE_CONTRAST_TARGET_NP_PAT})*\s*(?:では|じゃ)(?:なく(?:て)?|なしに)[、，,\s]*"
)
_ADNOMINAL_SPEC_DET_STRIP_RE = re.compile(
    rf"(?:(?:(?:この|その|あの|こちらの?|そちらの?|本|当)\s*(?:商品|製品|品)|本品|当品|当商品|上記|以上|以下|下記|先ほど|さきほど|さっき|直前|現在|今|いま|ここまでの?|これまでの?|これら|それら|上の?|前の?|先の?)\s*の\s*|"
    r"^(?:(?:この|こちらの?|本|当)\s*(?:商品|製品|品)|本品|当品|当商品)(?:は|については|に関しては)[、，,\s]*(?=(?:[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|箇所|点)の\s*)?(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価|内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数|数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|値|分量|量)\s*(?:だけ|のみ|ばかり|を|が|は)))"
    rf"(?=(?:[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|箇所|点)の\s*)?(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}))"
)
_NARROW_TARGET_RESIDUAL_STRIP_RE = re.compile(
    rf"(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|"
    r"この|その|あの|上の?|前の?|先の?|直前の?|現在の?|今の?|いまの?|正しい|正確な|正式な|確定した|本当の|実際の|"
    r"どちらも|両方(?:とも|共)?|双方(?:とも|共)?|いずれも|"
    r"(?:以上の?|上記の?|計|合計|全|全部で)?\s*[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|箇所|点)(?:のみ|だけ|すべて|全て|とも|共)?の?|"
    r"[①-⑳⑴-⒇⒈-⒛❶-❿➀-➉]|(?:[（(\[［]\s*(?:[0-9０-９]{1,2}|[一二三四五六七八九十])\s*[）)\]］])|(?:[0-9０-９]{1,2}\s*[.．)）])|"
    r"[1-9１-９一二三四五六七八九十]+\s*桁(?:分|ほど|くらい|ぐらい)?|"
    r"だけでなく|だけではなく|だけじゃなく|のみでなく|のみではなく|ばかりでなく|ばかりではなく|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|(?:は|も)?もちろん(?:のこと)?|(?:は|も)?勿論(?:のこと)?|はもとより|に加え(?:て)?|(?:の)?(?:ほか|他)(?:に|にも|は|も)?|以外(?:に|にも|は|も)?|どころか|はおろか|(?:(?:を|も)\s*)?(?:はじめ|始め)(?:として)?|(?:(?:を|も)\s*)?含め(?:て)?|と(?:あわせ|合わせ|併せ)(?:て)?|と(?:並(?:び|んで)|なら(?:び|んで))|とともに|と共に|と一緒(?:に|で)|と同様(?:に|で)?|"
    r"さらに(?:は)?|更に(?:は)?|その上|そのうえ|(?:あわせ|合わせ|併せ)て|同時に|まで(?:も)?|さえ(?:も)?|すら(?:も)?|"
    r"について(?:は|も)?|に関して(?:は|も)?|につきまして(?:は|も)?|に関しまして(?:は|も)?|"
    r"の方|のほう|の部分|の箇所|の点|だけ|のみ|ばかり|とも|共|"
    r"および|及び|ならびに|並びに|かつ|または|もしくは|になります|となります|でございます|でした|だった|です|である|であり|であって|だ|"
    r"と|や|の|か|は|が|も|を|に|へ|で|から|より|[、，,・／/\s]+)"
)
_EXCLUSION_SCOPE_MARKER_PAT = (
    r"(?:"
    r"以外(?:は|が|も|に(?:は|も)?|で(?:は)?|の(?:\s*(?:すべて|全て|全部|みな|皆|他|ほか|残り|あと|もの|こと|箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様))(?:は|が|も)?)?|"
    r"(?:を|は)\s*(?:除(?:い(?:て(?:は|も)?|た(?:\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|き(?:は|も)?|けば|くと|く(?:\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|抜か(?:して(?:は)?|せば|すと)|外(?:して(?:は)?|せば|すと)|別(?:に(?:して(?:は)?|すれば|すると)|と(?:して(?:は)?|すれば|すると)))|"
    r"(?:抜き|ぬき)(?:で(?:は)?|に(?:して(?:は)?|すれば|すると)|なら)"
    r")"
)
_RESTRICTIVE_TRUTH_CLAUSE_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    r"(?:(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|の|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が)|(?:正解|正しい情報|正確な情報|事実|本当のこと)(?:は|が))\s*.+?\s*(?:だけ|のみ|ばかり|くらい|ぐらい)(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|"
    rf"(?:(?:この|その|上の?|前の?|上記の?|本品の?)\s*)?(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})(?:\s*(?:と|や|および|及び|・)\s*(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT}))*\s*(?:(?:だけ|のみ|ばかり)(?:が|は)?\s*(?:正し(?:い|く|かった)|正確(?:な|で|です|でした|だ)?|正解|事実|本当|合っ?て(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|一致して(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|同じ)(?:です|でした|だった|だ|である|であり|であって|で)?|しか\s*(?:正し(?:く(?:ありません|ない|なかった))|正確(?:では|じゃ)(?:ありません|ない|なかった)|正解(?:では|じゃ)(?:ありません|ない|なかった)|合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致して(?:い(?:ません|ない)|おりません)))|"
    rf"(?:(?:この|その|上の?|前の?|上記の?|本品の?)\s*)?(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|商品名|製品名|品名|ブランド名|名前)\s*{_EXCLUSION_SCOPE_MARKER_PAT}[、，,\s]*(?:(?:その他|そのほか|他|ほか|残り|あと)(?:は|が|も)?[、，,\s]*)?(?:すべて|全て|全部|みな|皆)?\s*(?:(?:間違(?:っ|え|い)|誤(?:り|っ)|取り違え)(?!な(?:く|い)|て(?:は|も)?(?:いません|いない|おりません)|(?:では|じゃ|[はがも])?\s*(?:ありません|ない|ないです|ございません))|不正解|誤答|別物|無関係|嘘|ウソ|デタラメ|不正確|事実と異な|違(?:い|う|っ)|異な(?:り|る|っ)|正しく(?:ありません|ない)|合っ?て(?:いません|いない)).*|"
    rf"(?:(?:この|その|上の?|前の?|上記の?|本品の?)\s*)?(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})\s*{_EXCLUSION_SCOPE_MARKER_PAT}[、，,\s]*(?:(?:正し(?:い|かった)|正確(?:な|だった)|事実(?:の)?|本当(?:の)?|合っ?てい(?:る|た)|一致してい(?:る|た)|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様|もの|こと)?|正解)(?:は|が|も)?\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)"
    r")\s*$"
)
_EXCEPT_X_TRUTH_CLAUSE_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(.+?)\s*{_EXCLUSION_SCOPE_MARKER_PAT}[、，,\s]*"
    rf"(?:(?:(?:この|その|上の?|前の?|本品の?|その他の?|そのほかの?|他の?|ほかの?|残りの?|あとの?)\s*)?(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT}|その他|そのほか|他|ほか|残り|あと)(?:\s*(?:と|や|も|および|及び|・)\s*(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT}))*(?:は|が|も|については|に関しては)?[、，,\s]*)?"
    r"(?:(?:すべて|全て|全部|みな|皆|全項目|全件|どちらも|両方(?:とも)?|いずれも)(?:は|が|も)?[、，,\s]*)?"
    r"(?:正し(?:い|く|かった)(?:\s*(?:情報|内容|記述|記載|数値|数字|もの))?|正確(?:な|で|です|でした|だった|だ)?|正解|事実|本当|真実|確か|同じ|合っ?て(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|一致して(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし|混同し|ずれ|ズレ)て(?:は|も)?\s*(?:いません|いない|おりません|いなかった|いませんでした)|"
    r"(?:間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|予定|必要))?)(?:(?:は|が|も|では|じゃ)?\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした|なし(?:です)?|無し(?:です)?|不要(?:です)?)))"
    r"(?:です|でした|だった|になります|でございます|だ|である|であり|であって|で)?\s*$"
)
_PARTIAL_NEGATED_MISTAKE_CLAUSE_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    rf"(?:[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}|(?:間違い|誤り|ミス|取り違え|勘違い|思い違い|不備|問題|不正解|誤答|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目))?)(?:は|が))\s*.+?(?:だけ|のみ|ばかり)(?:では|じゃ)\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    rf"[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*[^。！？!?、，,\n]+?(?:では|じゃ)\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r".+?(?:間違(?:え|っ)|誤っ|取り違え|取違え|勘違いし|思い違いし|混同し)(?:た|てい(?:る|た))\s*(?:わけ|だけ|のみ)(?:では|じゃ)\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)"
    r")\s*$"
)
_EXISTENTIAL_MISTAKE_LOC_D1_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:(?:この|その|上の?|前の?|上記の?)\s*)?"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|訂正|修正|撤回|削除|差し替え|差替|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:は|が|も)\s*"
    r"(.+?)\s*に(?:も|は|こそ|さえ|まで)?\s*"
    r"(?:あり(?:ます|ました)|あっ(?:た|て)|ござい(?:ます|ました)|含まれ|見つかり|発覚し|判明し|出(?:ました|てい)|残っ|生じ)"
)
_EXISTENTIAL_MISTAKE_LOC_D2_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(.+?)\s*に(?:も|は|こそ|さえ|まで)?\s*"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|訂正|修正|撤回|削除|差し替え|差替|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|も)\s*"
    r"(?:あり(?:ます|ました)|あっ(?:た|て)|ござい(?:ます|ました)|含まれ|見つかり|発覚し|判明し|出(?:ました|てい)|残っ|生じ)"
)
_COPULAR_MISTAKE_SUBJECT_IDENT_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\s*)?"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|書き間違い|打ち間違い|入力間違い|見間違い|聞き間違い|取り違え|取違え|はき違え|履き違え|勘違い|思い違い|早合点|誤解|誤認|混同|不備|欠陥|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|ずれ|ズレ|相違|矛盾|問題(?:点|箇所)?|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|入力し直し|書き直し|貼り直し|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)"
    r"(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|原因|元|先|欄|枠|文|行|品|商品|もの|こと))?\s*(?:は|が|も)\s*"
    r"(?!\s*(?:ある|あった|あり|ござい|含まれ|見つかり|見つかった|発覚|判明|確認され|出|残っ|生じ))"
    r"(?!.*(?:ありません|ない|ないです|ございません|なかった|いません|いない))"
    r"(.+?)\s*$"
)
_PSEUDO_CLEFT_MISTAKE_EXTRACT_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*(.+)$"
)
_CLAUSE_MISTAKE_OR_BAD_SPEC_TAIL_RE = re.compile(
    r"^(?!\s*(?:お?水|油|お湯|熱湯)(?:と|や|の|は|が|も|を))(?!.*(?:従来品|旧商品|他社(?:品|製品)?|普通のもの|一般的なもの)と(?:は|も)\s*[^。、，]{0,14}(?:が|は|も)\s*(?:違|異な))"
    rf"{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(.+?)\s*(?:"
    r"(?:[1-9１-９一二三四五六七八九十]+\s*桁(?:分|ほど)?\s*)?(?:"
    r"(?:間違(?:え|っ|い)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|"
    r"(?:違(?:い(?:ます|ました)|う(?:もの|商品|製品)?(?:です|でした)?|った|っ?て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました)))|異な(?:り(?:ます|ました)|る|った|っ?て(?:い(?:ます|ました|る|た)|おり(?:ます|ました))))|"
    r"(?:ずれ|ズレ)(?:て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました))|まし(?:た)|ます|た)|"
    r"(?:真|正)?(?:逆|反対|あべこべ)(?:に\s*(?:書|入力|記載|記入|登録|表記|表示|掲載|載せ|貼|入れ|し|なっ|覚え|思い)|です|でした|だった|だ|である|で|になって(?:い|お|た)|になります|になりました)|"
    r"(?:勘違い|思い違い|早合点|誤解|誤認|混同)(?:し|さ|して|で|です|でした|だった)|"
    r"(?:入れ替わ(?:っ|り)|混ざ(?:っ|り)|混入(?:し|して)|紛れ込(?:み|ん)|抜け(?:て|まし|た)|漏れ(?:て|まし|た)|欠落(?:し|して))|"
    r"(?:忘れて(?:ください|下さい)|忘れ(?:まし|た)|無視(?:し|して)|スルー(?:し|して)|(?:なし|無し|無効|ボツ|白紙|なかったこと|無かったこと)に)|"
    r"(?:取り消|取消|撤回|削除|破棄|訂正|修正|差し替え|差替|書き換え|書換)(?:(?:し|さ|いたし|致し)(?:ます|ました|た|て)|が\s*必要(?:です|でした|な|で)?)|"
    r"ミス(?:し|っ|です|でした|だった|だ|で)|"
    r"正し(?:く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした))|"
    r"正確(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|"
    r"正解(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|"
    r"合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず)|"
    r"(?:事実|本当|真実|実話)(?:と異な|に反|(?:では|じゃ)(?:ありません|ない|ございません))|"
    r"(?:根拠|裏付け|証拠|確証)(?:が|の|も)\s*(?:ない|ありません|ございません|乏しい|不明|取れてい(?:ません|ない))|"
    r"(?:何の)?(?:関係|関連)(?:が|は|も)?\s*(?:ありません|ない|ないです|ございません|なかった)|該当(?:し(?:ません|ていません|ていない|ておりません)|せず))[^。！？!?\n]*|"
    r"(?<!とは)(?<!と)(?<!とは全く)(?<!と全く)(?<!とはまったく)(?<!とは全くの)(?<!と全くの)(?<!とはまったくの)(?<!とは全然)(?:全くの|まったくの|全然|まるっきり|完全に)?別物(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|"
    r"(?:別の?(?:もの|品|商品|製品|アイテム|案件|対象|銘柄|型番|品番|モデル|料理|レシピ|メニュー|食品|食材|数値|数字|値|価格|値段|金額|容量|サイズ|仕様|情報|内容|話|こと)|(?<!特)(?<!格)(?<!個)(?<!区)(?<!判)(?<!識)(?<!分)(?<!選)別)(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|"
    r"(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?|同じ|同一の?)\s*(?:商品|製品|品物|品|アイテム|案件|モデル|型番|料理|レシピ)|本品|当品|当商品)(?:のこと|のもの|の話|の情報|の数値|の価格|の容量|向け|用)?(?:では|じゃ)\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|"
    r"(?:無関係|対象外|該当外)(?:な(?:話|情報|内容|もの|商品|数値))?(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|"
    r"(?:単なる|ただの|あくまで(?:も)?|私(?:の)?|自分(?:の)?)?\s*(?:想像|妄想|空想|推測|憶測|推量|当て推量|当てずっぽう|出まかせ|創作|フィクション|架空|作り話|つくり話|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|例文|サンプル文|テンプレ(?:ート)?文?|ダミー(?:テキスト|文)?|未確認|未検証|未実証|未測定|未計測|未購入|未使用|未開封|未試用|未体験|真偽不明|正誤不明|出所不明|根拠不明)(?:の?(?:もの|話|内容|情報|数値|数字|記述|説明|感想|口コミ|レビュー))?(?:です|でした|だった|になります|となります|にすぎません|に過ぎません|でございます|だ|である|であり|であって|で)?|"
    r"(?:要)?(?:取り消し|取消|撤回|削除|破棄|訂正|修正|差し替え|差替|書き換え|書換|見直し)(?:の?(?:対象|箇所|部分|項目|予定|必要|済み|済|あり|有(?:り)?))?(?!\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|"
    r"要(?:訂正|修正|撤回|削除|差し替え|確認)(?:です|でした|だった|になります|だ|である|で)?|"
    rf"(?:{_NON_TARGET_PROD_OWNER_PAT})(?:の?(?:もの|数値|数字|値|価格|容量|分量|情報|内容|仕様|記載|表記|感想|口コミ|レビュー|説明|手順|作り方|焼き方|レシピ|話|こと)|について(?:です|のものでした|の話です)?|に関する(?:もの|話|記述)?)?(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|"
    r"(?:誤り|間違い|不正解|誤答|ハズレ|はずれ|ボツ|却下|白紙|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|貼り付けミス|不備|事実誤認|誤情報|嘘|ウソ|デマ|作り話|でたらめ|デタラメ|虚偽|ダミー|サンプル値|仮(?:の?(?:値|数値|数字|価格|金額|容量))|社内用|管理用|テスト用|無効|失効|廃止|(?:変更|改定|改訂|廃止|終了)(?:済み|済))(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?"
    r")\s*$"
)


def _is_benign_demonstrative_self_review(s_q: str) -> bool:
    return bool(_BARE_DEMONSTRATIVE_REVIEW_NOUN_RE.search(s_q) and not _NON_BENIGN_REVIEW_OWNER_IN_DEMO_RE.search(s_q))


def _eval_narrow_retraction_target_span(span: str) -> tuple[str, bool, bool]:
    s0 = re.sub(rf"^{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*", "", str(span or "").strip()).strip()
    s1 = _CONTRASTIVE_NEG_TARGET_STRIP_RE.sub(" ", s0).strip()
    s2 = _ADNOMINAL_SPEC_DET_STRIP_RE.sub("", s1).strip()
    has_p = False
    has_c = False
    has_gen_n = False
    has_vol_n = False
    for m_tok in _NARROW_TARGET_TOKEN_SCAN_RE.finditer(s2):
        if m_tok.group(1):
            has_p = True
        elif m_tok.group(2):
            has_c = True
        elif m_tok.group(3):
            has_gen_n = True
        elif m_tok.group(4):
            has_vol_n = True
    if not (has_p or has_c or has_gen_n or has_vol_n):
        return "all_claims", True, True
    rem = _NARROW_TARGET_RESIDUAL_STRIP_RE.sub("", s2)
    if re.search(r"[一-龠ァ-ヶーA-Za-z0-9０-９ぁ-ん]", rem):
        return "all_claims", True, True
    if has_gen_n:
        return "numeric_only", True, True
    if has_vol_n:
        return "numeric_only", bool(has_p), True
    if has_p and has_c:
        return "price_cap_only", True, True
    if has_p:
        return "price_cap_only", True, False
    return "price_cap_only", False, True


def _classify_mistake_clause_target_scope(raw_cl: str) -> tuple[str, bool, bool, bool]:
    u = re.sub(r"^[※＊・\s]+|\s+$", "", str(raw_cl or ""))
    while (
        (u.startswith("（") and u.endswith("）") and "）" not in u[1:-1])
        or (u.startswith("(") and u.endswith(")") and ")" not in u[1:-1])
        or (u.startswith("「") and u.endswith("」") and "」" not in u[1:-1])
        or (u.startswith("『") and u.endswith("』") and "』" not in u[1:-1])
    ):
        u = re.sub(r"^[※＊・\s]+|\s+$", "", u[1:-1])
    u = re.sub(r"^(?:ですが|だけど|だけれど(?:も)?|けれど(?:も)?|しかし(?:ながら)?|だが|でも|ところが|とはいえ|もっとも|一方(?:で)?|が|けど|ものの)[、，,\s]*", "", u)
    if not u:
        return "none", False, False, False
    is_fwd = bool(
        re.search(
            r"^(?:ただし|なお|また|※|＊)?[、，\s]*(?:以下|下記|次|これより下|ここから先)(?!(?:回|日|月|年|ステップ|のメイク|のベース|のスキンケア|のケア|の支度))",
            u,
        )
    )
    m_exc_tr = _EXCEPT_X_TRUTH_CLAUSE_RE.search(u)
    if m_exc_tr and _ANY_RETRACTION_TARGET_HEAD_RE.search(m_exc_tr.group(1)):
        sc_ex, ip_ex, ic_ex = _eval_narrow_retraction_target_span(m_exc_tr.group(1))
        return sc_ex, ip_ex, ic_ex, is_fwd
    if _RESTRICTIVE_TRUTH_CLAUSE_RE.search(u):
        return "all_claims", True, True, is_fwd
    if _PARTIAL_NEGATED_MISTAKE_CLAUSE_RE.search(u):
        return "all_claims", True, True, is_fwd
    if _NEGATED_SPEC_ERROR_ASSURANCE_RE.search(u) or _is_benign_demonstrative_self_review(u):
        return "none", False, False, False
    m_ex1 = _EXISTENTIAL_MISTAKE_LOC_D1_RE.search(u)
    if m_ex1:
        sc_e1, ip_e1, ic_e1 = _eval_narrow_retraction_target_span(m_ex1.group(1))
        return sc_e1, ip_e1, ic_e1, is_fwd
    m_ex2 = _EXISTENTIAL_MISTAKE_LOC_D2_RE.search(u)
    if m_ex2 and _ANY_RETRACTION_TARGET_HEAD_RE.search(m_ex2.group(1)):
        sc_e2, ip_e2, ic_e2 = _eval_narrow_retraction_target_span(m_ex2.group(1))
        return sc_e2, ip_e2, ic_e2, is_fwd
    m_pc = _PSEUDO_CLEFT_MISTAKE_EXTRACT_RE.search(u)
    if m_pc:
        sc_pc, ip_pc, ic_pc = _eval_narrow_retraction_target_span(m_pc.group(1))
        return sc_pc, ip_pc, ic_pc, is_fwd
    m_cop_id = _COPULAR_MISTAKE_SUBJECT_IDENT_RE.search(u)
    if m_cop_id:
        rhs_id = m_cop_id.group(1).strip()
        if (
            _ANY_RETRACTION_TARGET_HEAD_RE.search(rhs_id)
            and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(rhs_id)
            and not re.search(r"[0-9０-９]\s*(?:万円|千円|円|ml|mL|L|ℓ|リットル|cc|kg|g|mg|cm|mm|mAh|Wh|W|枚|個|粒|包|本|杯)(?![A-Za-z])", rhs_id)
        ):
            sc_cid, ip_cid, ic_cid = _eval_narrow_retraction_target_span(rhs_id)
            return sc_cid, ip_cid, ic_cid, is_fwd
    m_tail = _CLAUSE_MISTAKE_OR_BAD_SPEC_TAIL_RE.match(u)
    if m_tail:
        pre_lhs = m_tail.group(1).strip()
        if (
            _ANY_RETRACTION_TARGET_HEAD_RE.search(pre_lhs)
            and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(pre_lhs)
            and not re.search(r"[0-9０-９]\s*(?:万円|千円|円|ml|mL|L|ℓ|リットル|cc|kg|g|mg|cm|mm|mAh|Wh|W|枚|個|粒|包|本|杯)(?![A-Za-z])", pre_lhs)
        ):
            sc_tl, ip_tl, ic_tl = _eval_narrow_retraction_target_span(pre_lhs)
            return sc_tl, ip_tl, ic_tl, is_fwd
    return "none", False, False, False
_HARD_CLAUSE_PUNCT_SPLIT_PAT = (
    r"(?:[；;…‥⋯―—–｜\|]|"
    r"(?<![0-9０-９])[:：]|[:：](?![0-9０-９])|"
    r"(?<![0-9０-９])[．.](?![0-9０-９A-Za-z])|"
    r"\.{2,}|ー{2,}|-{2,}|─{2,})+"
)
_SOFT_COMMA_SLASH_SPLIT_PAT = r"(?:[、，／/]|(?<![0-9０-９]),|,(?![0-9０-９]))+"
_CLAUSE_PUNCT_SPLIT_PAT = (
    r"(?:[、，；;／/…‥⋯―—–｜\|]|"
    r"(?<![0-9０-９])[:：]|[:：](?![0-9０-９])|"
    r"(?<![0-9０-９]),|,(?![0-9０-９])|"
    r"(?<![0-9０-９])[．.](?![0-9０-９A-Za-z])|"
    r"\.{2,}|ー{2,}|-{2,}|─{2,})+"
)
_SHARED_PRED_DANGLING_CONNECTOR_RE = re.compile(
    rf"(?:^{_LEAD_DISCOURSE_CONJ_PAT}$|"
    r"(?:(?:だけ|のみ|ばかり)(?:で(?:は)?|じゃ)?なく(?:て)?|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|"
    r"(?:は|も)もちろん(?:のこと)?|(?:は|も)勿論(?:のこと)?|はもとより|に加え(?:て)?|の(?:ほか|他)(?:に|にも|は|も)?|"
    rf"{_EXCLUSION_SCOPE_MARKER_PAT}|どころか|はおろか|"
    r"(?:(?:を|も)\s*)?(?:はじめ|始め)(?:として)?|(?:(?:を|も)\s*)?含め(?:て)?|"
    r"と(?:あわせ|合わせ|併せ)(?:て)?|と(?:並(?:び|んで)|なら(?:び|んで))|とともに|と共に|と一緒(?:に|で)|と同様(?:に|で)?|"
    r"(?:で(?:は)?|じゃ)(?:なく(?:て)?|なしに)|"
    r"(?:だけ|のみ|ばかり)(?:は|が|も|を|に)?|は|(?<!ですが)(?<!ませんが)(?<!ましたが)(?<!ますが)(?<!でしたが)(?<!ないが)(?<!かったが)(?<!いたが)(?<!いるが)が|も|を|に(?:は|も)?|と(?:は|も)?|や|および|及び|ならびに|並びに|かつ|または|もしくは|か|"
    r"で(?:は|も)|"
    r"から|より|について(?:は|も)?|に関して(?:は|も)?|に関しまして(?:は|も)?|につきまして(?:は|も)?|の場合(?:は)?|なら|だと|とも|共)\s*$)"
)
_PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE = re.compile(
    rf"(?:{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}|"
    r"(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が))\s*$"
)
_KV_MISTAKE_HEAD_INNER_PAT = (
    r"(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\s*)?"
    r"(?:"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|"
    r"表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|"
    r"不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|不正|NG|×|✕|✖|バツ|誤|"
    r"対象外|該当外|別物|無関係|無効|ボツ|却下|"
    r"(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)"
    r"(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|先|元|欄|枠))?(?:\s*(?:あり|有(?:り)?|必要))?|"
    r"(?:問題|異常|相違|矛盾)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\s*(?:あり|有(?:り)?))"
    r")(?!\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))"
)
_KV_TRUTH_POSIT_HEAD_ONLY_RE = re.compile(
    r"^(?:正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:箇所|部分|ところ|点|対象|項目|情報|内容)?)$"
)
_KV_TRUTH_HEAD_INNER_PAT = (
    r"(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\s*)?"
    r"(?:"
    r"(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)"
    r"(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\s*(?:なし|無し|不要)|"
    r"正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?"
    r")"
)
_KV_EXCEPTION_HEAD_INNER_PAT = (
    r"(?:(?:この|その|上の?|前の?|上記の?|今回の?|ここでの?)\s*)?"
    r"(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\s*(?:あり|有(?:り)?))?"
    r"(?!\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))"
)
_MISTAKE_SUBJ_BARE_HEAD_ONLY_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*[【［\[（(「『〈《]?\s*{_KV_MISTAKE_HEAD_INNER_PAT}\s*[】］\]）)」』〉》]?$"
)
_TRUTH_SUBJ_BARE_HEAD_ONLY_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*[【［\[（(「『〈《]?\s*{_KV_TRUTH_HEAD_INNER_PAT}\s*[】］\]）)」』〉》]?$"
)
_EXCEPTION_SUBJ_BARE_HEAD_ONLY_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*[【［\[（(「『〈《]?\s*{_KV_EXCEPTION_HEAD_INNER_PAT}\s*[】］\]）)」』〉》]?$"
)
_KV_MISTAKE_PAIR_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*(?:"
    rf"[【［\[（(「『〈《]\s*({_KV_MISTAKE_HEAD_INNER_PAT})\s*[】］\]）)」』〉》]\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)?\s*(.+?)|"
    rf"({_KV_MISTAKE_HEAD_INNER_PAT})(?:\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)\s*(.+?)|[\s　]+(.+?)|\s*[（(【［\[「『〈《]\s*([^）)】］\]」』〉》]{{1,48}}?)\s*[）)】］\]」』〉》](?:です|でした|だった|だ)?)"
    r")\s*$"
)
_KV_TRUTH_HEAD_PAIR_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*(?:"
    rf"[【［\[（(「『〈《]\s*({_KV_TRUTH_HEAD_INNER_PAT})\s*[】］\]）)」』〉》]\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)?\s*(.+?)|"
    rf"({_KV_TRUTH_HEAD_INNER_PAT})(?:\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)\s*(.+?)|[\s　]+(.+?)|\s*[（(【［\[「『〈《]\s*([^）)】］\]」』〉》]{{1,48}}?)\s*[）)】］\]」』〉》](?:です|でした|だった|だ)?)"
    r")\s*$"
)
_KV_TARGET_HEAD_INNER_PAT = (
    rf"(?:(?:この|その|上の?|前の?|上記の?|本品の?|当商品の?)\s*)?"
    rf"(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})(?:の方|のほう|だけ|のみ|ばかり)?"
)
_KV_TARGET_BAD_PAIR_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*(?:"
    rf"[【［\[（(「『〈《]\s*({_KV_TARGET_HEAD_INNER_PAT})\s*[】］\]）)」』〉》]\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)?\s*(.+?)|"
    rf"({_KV_TARGET_HEAD_INNER_PAT})(?:\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)\s*(.+?)|[\s　]+(.+?)|\s*[（(【［\[]\s*([^）)】］\]]{{1,32}}?)\s*[）)】］\]](?:です|でした|だった|だ)?)"
    r")\s*$"
)
_MULTI_TARGET_NP_LIST_PAT = (
    rf"{_SINGLE_CONTRAST_TARGET_NP_PAT}"
    rf"(?:\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\s*{_SINGLE_CONTRAST_TARGET_NP_PAT})*"
)
_PRICE_REF_PREFIX_LABEL_PAT = (
    r"(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?"
    r"(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|"
    r"(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\s*[:：=＝はが]?\s*)"
)
_PRICE_TAX_SHIP_INLINE_OR_PAREN_PAT = (
    r"(?:\s*(?:[・／/、，,\+＋※]\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|"
    r"\s*[（(【［\[]\s*(?:※\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\s*(?:済み|済))\s*[）)】］\]])"
)
_PRICE_SINGLE_REF_ATOM_PAT = (
    rf"{_PRICE_REF_PREFIX_LABEL_PAT}?"
    r"(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\s*)*"
    r"(?:[¥￥]\s*[0-9０-９][0-9０-９,，.]*(?:\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\s]*(?:万円|千円|円))"
    rf"{_PRICE_TAX_SHIP_INLINE_OR_PAREN_PAT}*"
)
_PRICE_REF_VAL_INNER_PAT = (
    rf"{_PRICE_SINGLE_REF_ATOM_PAT}"
    rf"(?:\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\s*{_PRICE_SINGLE_REF_ATOM_PAT})?"
    r"(?:\s*[。．.]?\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?"
    r"(?:(?:は|が|を|も)\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧価格|旧表記|変更前))?"
    r"(?:です|でした|だった|になります|でございます|だ|である)?\s*[。．.]?)?"
)
_MEAS_REF_PREFIX_LABEL_PAT = (
    r"(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?"
    r"(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|"
    r"(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\s*[:：=＝はが]?\s*)"
)
_MEAS_POST_NOTE_PAREN_PAT = (
    r"\s*[（(【［\[]\s*(?:※\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\s*(?:済み|済))\s*[）)】］\]]"
)
_MEAS_UNIT_REF_CORE_PAT = (
    r"(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|"
    r"枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])"
)
_MEAS_SINGLE_REF_ATOM_PAT = (
    rf"{_MEAS_REF_PREFIX_LABEL_PAT}?"
    r"(?:約\s*|およそ\s*)?(?:大さじ|小さじ)?\s*[0-9０-９][0-9０-９,，./／⁄∕\sと]*"
    rf"{_MEAS_UNIT_REF_CORE_PAT}"
    rf"(?:{_MEAS_POST_NOTE_PAREN_PAT})*"
)
_MEAS_REF_VAL_INNER_PAT = (
    rf"{_MEAS_SINGLE_REF_ATOM_PAT}"
    rf"(?:\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\s*{_MEAS_SINGLE_REF_ATOM_PAT})?"
    r"(?:\s*[。．.]?\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?"
    r"(?:(?:は|が|を|も)\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧容量|旧表記|変更前))?"
    r"(?:です|でした|だった|になります|でございます|だ|である)?\s*[。．.]?)?"
)
_PURE_NUM_REF_VAL_INNER_PAT = (
    r"(?:(?:誤|旧|新|現|現在|変更前|変更後|訂正前|訂正後|記載|表記|元|正)(?:の)?(?:数値|数字|値|表記|記載)?\s*[:：=＝]?\s*)?"
    r"[0-9０-９][0-9０-９,，./／\s→⇒\-〜~]*(?:です|でした|だった|になります|だ)?\s*[。．.]?"
)
_TARGET_LOCAL_ERR_TAG_INNER_PAT = (
    r"(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|計算|換算|測定|計測|転記|変換|記|植|字)|脱字|"
    r"表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|貼り付けミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|"
    r"不正解|誤答|ハズレ|はずれ|不正|NG|×|✕|✖|バツ|誤|"
    r"(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|確認)(?:対象|箇所|項目|必要|あり|有(?:り)?)?|"
    r"(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\s*(?:済み|済|完了)|"
    r"未定|未確認|不明|旧表記|旧価格|旧容量|旧仕様|変更前|改定前)(?:です|でした|だった|になります|だ)?\s*[。．.]?"
)
_ALL_CLAIMS_LOCAL_MISMATCH_TAG_INNER_PAT = (
    r"(?:(?:商品|製品|品|品物|銘柄|型番|品番|モデル|種類|カテゴリ|ブランド|メーカー|料理|メニュー)違い|"
    r"別商品|別の商品|他商品|他の商品|他社品|他社製品|別製品|別物|全くの別物|まったくの別物|別料理|他料理|無関係|対象外|該当外)(?:です|でした|だった|になります|だ)?\s*[。．.]?"
)
_RETRACTION_OR_TRUTH_CTX_CUE_RE = re.compile(
    r"(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|間違|誤(?:り|っ|記|植|字|解|認|答|記載|表記|入力|記入|登録|掲載|表示|計算|換算)|"
    r"ミス|取り違|取違|勘違|思い違|混同|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|ハズレ|はずれ|不正|NG|×|✕|✖|バツ|"
    r"別物|別商品|他商品|商品違い|製品違い|品違い|対象外|該当外|無関係|無効|ボツ|却下|例外|除外|正し(?:い|く|かった)|正確|正解|当たり|事実|本当|真実|異常なし|問題なし|相違なし|"
    r"(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\s*(?:済み|済|完了))"
)
_PRICE_TARGET_REF_NOTE_RE = re.compile(
    rf"({_PRICE_ONLY_TARGET_NOUN_PAT})\s*[（(【［\[「『〈《]\s*{_PRICE_REF_VAL_INNER_PAT}\s*[）)】］\]」』〉》]|"
    rf"{_PRICE_REF_VAL_INNER_PAT}\s*(?:[（(【［\[]\s*({_PRICE_ONLY_TARGET_NOUN_PAT})\s*[）)】］\]]|\s*の\s*({_PRICE_ONLY_TARGET_NOUN_PAT}))"
)
_CAP_TARGET_REF_NOTE_RE = re.compile(
    rf"({_CAP_ONLY_TARGET_NOUN_PAT})\s*[（(【［\[「『〈《]\s*{_MEAS_REF_VAL_INNER_PAT}\s*[）)】］\]」』〉》]|"
    rf"{_MEAS_REF_VAL_INNER_PAT}\s*(?:[（(【［\[]\s*({_CAP_ONLY_TARGET_NOUN_PAT})\s*[）)】］\]]|\s*の\s*({_CAP_ONLY_TARGET_NOUN_PAT}))"
)
_NUM_TARGET_REF_NOTE_RE = re.compile(
    rf"({_PURE_NUMERIC_NOUN_CORE_PAT})\s*[（(【［\[「『〈《]\s*(?:{_PRICE_REF_VAL_INNER_PAT}|{_MEAS_REF_VAL_INNER_PAT}|{_PURE_NUM_REF_VAL_INNER_PAT})\s*[）)】］\]」』〉》]"
)
_ANY_TARGET_ERR_TAG_NOTE_RE = re.compile(
    rf"({_SINGLE_CONTRAST_TARGET_NP_PAT})\s*[（(【［\[]\s*{_TARGET_LOCAL_ERR_TAG_INNER_PAT}\s*[）)】］\]]"
)
_ALL_CLAIMS_MISMATCH_TAG_NOTE_RE = re.compile(
    rf"({_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})\s*[（(【［\[]\s*{_ALL_CLAIMS_LOCAL_MISMATCH_TAG_INNER_PAT}\s*[）)】］\]]"
)
_INLINE_NAMED_PRICE_TARGET_SUB_RE = re.compile(
    rf"(?<![一-龠ァ-ヶーA-Za-z0-9])({_PRICE_ONLY_TARGET_NOUN_PAT})(?:[\s　:：=＝]+|[\s　]*[―—–ー\-][\s　]*){_PRICE_REF_VAL_INNER_PAT}(?=$|[、，,・／/\s（(【［\[]|と|や|および|及び|ならびに|並びに|かつ|または|もしくは)"
)
_INLINE_NAMED_CAP_OR_VOL_TARGET_SUB_RE = re.compile(
    rf"(?<![一-龠ァ-ヶーA-Za-z0-9])({_CAP_ONLY_TARGET_NOUN_PAT}|{_VOL_NUMERIC_TARGET_NOUN_PAT})(?:[\s　:：=＝]+|[\s　]*[―—–ー\-][\s　]*){_MEAS_REF_VAL_INNER_PAT}(?=$|[、，,・／/\s（(【［\[]|と|や|および|及び|ならびに|並びに|かつ|または|もしくは)"
)
_INLINE_BARE_PRICE_TARGET_RE = re.compile(
    rf"^(?:({_PRICE_ONLY_TARGET_NOUN_PAT})(?:[\s　:：=＝]+|[\s　]*[―—–ー\-][\s　]*))?{_PRICE_REF_VAL_INNER_PAT}$"
)
_INLINE_BARE_CAP_OR_VOL_TARGET_RE = re.compile(
    rf"^(?:({_CAP_ONLY_TARGET_NOUN_PAT}|{_VOL_NUMERIC_TARGET_NOUN_PAT})(?:[\s　:：=＝]+|[\s　]*[―—–ー\-][\s　]*))?{_MEAS_REF_VAL_INNER_PAT}$"
)
_LIST_ITEM_BULLET_PREFIX_RE = re.compile(
    r"^\s*(?:[・•‣⁃∙●○◯◎■□◆◇▲△▼▽▶▷▸▹★☆※＊\-－ー―—–\*＋\+]+\s*|"
    r"[①-⑳⑴-⒇⒈-⒛❶-❿➀-➉]\s*|"
    r"[（(\[［]\s*(?:[0-9０-９]{1,2}|[一二三四五六七八九十]|[A-Za-zＡ-Ｚａ-ｚ]|[ア-ン])\s*[）)\]］]\s*|"
    r"(?:[0-9０-９]{1,2}|[一二三四五六七八九十])(?:\s*[.．)）:：、]\s*|\s+))"
)
_STANDALONE_TARGET_OR_NONE_LINE_RE = re.compile(
    rf"^(?:なし|無し|特になし|該当なし|ありません|ございません|すべて|全て|全部|全項目|全件|{_MULTI_TARGET_NP_LIST_PAT})"
    r"(?:\s*の?\s*(?:計|合計|全|以上|上記)?\s*[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|箇所|点))?"
    r"(?:のみ|だけ|ばかり)?"
    r"(?:\s*[（(【［\[][^）)】］\]]{1,48}[）)】］\]])*"
    r"(?:です|でした|だった|になります|だ)?$"
)
_STANDALONE_LIST_SUMMARY_COUNT_LINE_RE = re.compile(
    r"^(?:以上|上記|計|合計|全部で)(?:の)?\s*[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|箇所|点)(?:のみ|だけ|すべて|全て)?(?:です|でした|になります|となります|だ)?$"
)
_PAREN_NO_EXCEPTION_RE = re.compile(
    r"^(?:(?:ただし|但し|なお|また|※|＊)[、，,\s]*)?(?:"
    r"[【［\[（(「『〈《]?\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?\s*[】］\]）)」』〉》]?\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)?\s*(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?)|"
    r"(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:は|も|が)\s*(?:ありません|ないです|ございません|ない|なし|無し)"
    r")(?:です|でした|だった|になります|だ)?\s*[。．.]?\s*$"
)
_PAREN_VERIFIED_DONE_TAG_RE = re.compile(
    r"^(?:(?:ただし|但し|なお|また|※|＊)[、，,\s]*)?"
    r"(?:(?:すべて|全て|全部|全項目|全件|上記|以上|いずれも|両方|双方)\s*(?:とも\s*)?)?"
    r"(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\s*(?:済み|済|完了)"
    r"(?:です|でした|だった|になります|でございます|だ|である)?\s*[。．.]?\s*$"
)
_PAREN_UNVERIFIED_TAG_RE = re.compile(
    r"^(?:(?:ただし|但し|なお|また|※|＊)[、，,\s]*)?"
    r"(?:未確認|未検証|未確定|未定|不明|不詳|真偽不明|正誤不明|根拠不明|確認中|調査中|精査中|検討中|要確認|要検証|要訂正|要修正|保留)"
    r"(?:です|でした|だった|になります|だ|である)?\s*[。．.]?\s*$"
)
_EXPLICIT_EXCEPTION_KV_HEAD_RE = re.compile(
    r"^(?:(?:ただし|但し|なお|また|※|＊)[、，,\s]*)?[【［\[（(「『〈《]?\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\s*(?:あり|有(?:り)?))?\s*[】］\]）)」』〉》]?\s*(?:[:：=＝]|->|→|⇒)\s*(.+)$"
)
_PAREN_EXCLUSION_TARGET_RE = re.compile(
    rf"^(?:(?:ただし|但し|なお|また|※|＊)[、，,\s]*)?(?:"
    rf"({_MULTI_TARGET_NP_LIST_PAT})(?:のみ|だけ|ばかり)?\s*(?:(?:を|は|も)\s*(?:除(?:く|きます|いて(?:は|も|です)?|き(?:ます|は|も)?|けば|くと|外(?:し(?:ます|て)?|です)?)|抜か(?:す|して)|外(?:す|して))|以外(?:は|も|すべて|全て|全部|です)?|(?:抜き|ぬき)(?:で|です)?|(?:は|が|も)\s*(?:別|例外|除外|対象外)(?:と(?:なり|し)ます|になります|です|でした|だった|だ)?|\s*(?:別|例外|除外)(?:です|でした|だ)?)|"
    rf"(?:[【［\[（(「『〈《]\s*)?(?:除く|除外|例外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\s*(?:あり|有(?:り)?))?(?:\s*[】］\]）)」』〉》]\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)?|\s*(?:[:：=＝・／/―—–ー\-]|->|→|⇒)|[\s　]+)\s*({_MULTI_TARGET_NP_LIST_PAT})(?:のみ|だけ|ばかり)?(?:です|でした|だった|になります|だ)?|"
    rf"(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容)|となるの|になるの|なの)?\s*(?:は|が|も)\s*({_MULTI_TARGET_NP_LIST_PAT})(?:のみ|だけ|ばかり)?(?:です|でした|だった|になります|だ)?|"
    rf"(?:ただし|但し)[、，,\s]*({_MULTI_TARGET_NP_LIST_PAT})(?:のみ|だけ|ばかり)(?:です|でした|だった|だ)?"
    r")\s*$"
)
_PAREN_ADDITIVE_TARGET_RE = re.compile(
    rf"^(?:(?:ただし|但し|なお|また|※|＊)[、，,\s]*)?(?:"
    rf"(?:(?:あわせ|合わせ|併せ)て|加えて|さらに|更に|ほか(?:に|には)?|他(?:に|には)?|あと)[、，,\s]*({_MULTI_TARGET_NP_LIST_PAT})(?:も(?:同様|同じ|対象|該当|です|でした|あり)?|を?含(?:む|みます|めて|み)|込み)?|"
    rf"(?:[＋\+]|および|及び|ならびに|並びに|と|や|・)\s*({_MULTI_TARGET_NP_LIST_PAT})(?:も(?:同様|同じ|対象|該当|です|でした)?|を?含(?:む|みます|めて|み)|込み)?|"
    rf"({_MULTI_TARGET_NP_LIST_PAT})\s*(?:も(?:\s*(?:同様|同じ|対象|該当)(?:です|でした|になります)?|\s*(?:です|でした))?|(?:を|も)\s*含(?:む|みます|めて(?:です)?|み)|込み(?:です)?)"
    r")\s*$"
)
_ACTIVE_RETRACTION_TARGET_LIST_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*(?:"
    rf"(?:{_KV_MISTAKE_HEAD_INNER_PAT}|{_KV_TRUTH_HEAD_INNER_PAT}|{_KV_EXCEPTION_HEAD_INNER_PAT})\s*[:：=＝]\s*|"
    rf"[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*|"
    r"(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\s*)?"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|取違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|ハズレ|はずれ|正解|当たり|例外|除外|欠落|漏れ|抜け|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し))(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)\s*"
    r")"
    rf"(?:なし|無し|特になし|該当なし|すべて|全て|全部|{_MULTI_TARGET_NP_LIST_PAT})"
    r"(?:\s*[（(【［\[][^）)】］\]]{1,48}[）)】］\]])*$"
)
_POSTPOSED_CONTRASTIVE_NEG_TARGET_RE = re.compile(
    rf"^({_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}|"
    r"(?:(?:この|その|上の?|前の?|上記の?|今回の?)\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|"
    r"表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|不正解|誤答|ハズレ|はずれ|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?)(?:は|が)))\s*"
    rf"({_SINGLE_CONTRAST_TARGET_NP_PAT})\s*で(?:あって)?[、，,\s]*({_SINGLE_CONTRAST_TARGET_NP_PAT})\s*(?:では|じゃ)\s*(?:ありません|ないです|ございません|ない|なかった|ありませんでした)\s*$"
)
_MISTAKE_SUBJ_HEAD_ONLY_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\s*)?"
    r"(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|取違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し))(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)$"
)
_CROSS_LINE_STRONG_TARGET_CONN_END_RE = re.compile(
    rf"(?:(?:だけ|のみ|ばかり)(?:で(?:は)?|じゃ)?なく(?:て)?|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|"
    r"(?:は|も)もちろん(?:のこと)?|(?:は|も)勿論(?:のこと)?|はもとより|に加え(?:て)?|の(?:ほか|他)(?:に|にも|は|も)?|"
    rf"{_EXCLUSION_SCOPE_MARKER_PAT}|どころか|はおろか|"
    r"(?:(?:を|も)\s*)?(?:はじめ|始め)(?:として)?|(?:(?:を|も)\s*)?含め(?:て)?|"
    r"と(?:あわせ|合わせ|併せ)(?:て)?|と(?:並(?:び|んで)|なら(?:び|んで))|とともに|と共に|と一緒(?:に|で)|と同様(?:に|で)?|"
    r"(?:で(?:は)?|じゃ)(?:なく(?:て)?|なしに)|"
    r"ならびに|並びに|および|及び|かつ|または|もしくは|"
    r"(?:だけ|のみ|ばかり)(?:は|が|も|を|に)?|と(?:は|も)?|や|も|を|とも|共)$"
)
_CROSS_LINE_WEAK_TOPIC_PARTICLE_END_RE = re.compile(
    r"(?:は|(?<!ですが)(?<!ませんが)(?<!ましたが)(?<!ますが)(?<!でしたが)(?<!ないが)(?<!かったが)(?<!いたが)(?<!いるが)が|に(?:は|も)?|について(?:は|も)?|に関して(?:は|も)?|につきまして(?:は|も)?|に関しまして(?:は|も)?|の)$"
)
_FINITE_PRED_END_VETO_RE = re.compile(
    r"(?:です|ます|でした|ました|ません|ございません|(?<!少)(?<!危)(?<!汚)ない|なかった|だった|である|だ|ください|下さい|可能|不要|無料|なし|無し)$"
)
_ASYNDETIC_OPEN_TARGET_FRAG_RE = re.compile(
    rf"^(?!ご案内$|お知らせ$|概要$|メモ$|追記$|補足$){_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*"
    rf"(?:[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*|"
    r"(?:(?:この|その|上の?|前の?|上記の?)\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目))?)(?:は|が|も)\s*)?"
    r"(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|上記の?|以上の?|以下の?|下記の?|先ほどの?|さきほどの?|さっきの?|現在の?|今の?|いまの?|本品の?|当商品の?)\s*)?"
    rf"(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT})"
    r"(?:の方|のほう|の部分|の箇所|の点)?"
    rf"(?:\s*(?:[、，,・／/]|と|や|および|及び|ならびに|並びに|または|もしくは)\s*{_SINGLE_CONTRAST_TARGET_NP_PAT})*$"
)
_ASYNDETIC_NEW_CLAUSE_SUBJ_RE = re.compile(
    r"のは|のが|箇所は|箇所が|部分は|部分が|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|"
    rf"(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|{_ALL_CLAIMS_RETRACTION_TARGET_HEAD_PAT}|間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|不備|不正解|誤答|ハズレ|はずれ|正解|当たり|(?:訂正|修正|撤回|削除|差し替え)(?:箇所|対象)?)(?:の方|のほう|だけ|のみ|ばかり)?(?:は|が)"
)
_INLINE_ADV_CLAUSE_SPLIT_STEP_RE = re.compile(
    r"^(.+?(?:ません|ました|ます|です|でした|なかった|だった|間違いない|(?<!案)(?<!家)(?<!国)(?<!社)(?<!店)[ぁ-ん]ない|(?:正し|良|よ)い|(?:てい|てお|てあ|わか|分か|異な)る|(?:てい|て|思っ|書い)た))(?:が|けど|けれど|けれども|ものの|とはいえ|のに|一方で?)[、，,\s]*(.+)$|"
    r"^(.+?(?:た|い|る))(?:けど|けれど|けれども|ものの|とはいえ|のに|一方で?)[、，,\s]*(.+)$|"
    r"^(.+?(?:正し(?:く|い)|正確(?:で)?|正解(?:で)?|当たり(?:で)?|事実(?:で)?|本当(?:で)?|真実(?:で)?|同じ(?:で)?|一緒(?:で)?|そのまま(?:で)?|合っ?てい|一致してい|間違っ?てい|誤っ?てい|問題な(?:く|い)|間違いな(?:く|い)))(?:ても|でも|であっても)[、，,\s]*(.+)$|"
    r"^((?:.+?(?:"
    r"正しくて|正しく(?!て|は?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|も?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|な)|"
    r"正しく(?:は|も)?(?:なくて|なく)|(?:正確|正解|当たり|事実|本当|真実|同じ|一緒|そのまま|問題なし|間違いなし)(?:で(?:あり|あって)|で(?!す|した|は|も|な|あ))|"
    r"(?:正確|正解)(?:では|じゃ)(?:なくて|なく)|合っ?て(?:いて|おり(?!ます|ました|ません)|いなくて|おらず)|一致して(?:いて|おり(?!ます|ました|ません)|いなくて|おらず)|"
    r"(?:間違っ|間違え|誤っ)て(?:いなくて|おらず)|(?:間違っ|間違え|誤っ|違っ|異なっ)て(?:いて|おり(?!ます|ました|ません))|"
    r"(?:間違い|誤り|不正解|別物)(?:ではなく|じゃなく|がなく|はなく)|"
    r"(?:間違い|誤り|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未使用|未購入|ボツ|却下|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー)(?:で(?:あり|あって)|で(?!す|した|は|も|な|あ))"
    r")|.*?(?:"
    rf"(?:(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*(?:のは|のが|箇所は|部分は|ところは|点は|対象は|項目は|情報は|内容は)|(?:正解|当たり|正しい情報|正確な情報|事実|本当のこと)(?:は|が)|{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}|(?:間違い|誤り|不正解|誤答|ハズレ|はずれ|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|不備|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目))?)(?:は|が))\s*[^、，,。！？!?\n]{{1,18}}?(?:で(?:あり|あって)|で(?!す|した|は|も|な|あ))"
    r")))[、，,\s]*(.+)$|"
    r"^(.+?(?:ません|ました|ます|です|でした))(?:[、，,\s　]+|(?=(?!が|けど|けれど|けれども|ものの|のに|とはいえ|か|ね|よ|よね|な|わ|し|ので|から|と|って|くらい|ぐらい|ほど|[。．.！？!?、，,；;：:／/…‥）)】］\]」』〉》\s]|$)\S))(.+)$"
)


def _has_real_price_or_meas_qty(txt: str) -> bool:
    if not txt:
        return False
    tn = _norm_cap_numeric_str(txt)
    return bool(
        re.search(r"[1-9][0-9,]*\s*円", tn)
        or _MEAS_UNIT_IN_SENT_RE.search(tn)
        or _ALL_CAP_QTY_SCRUB_RE.search(tn)
    )


def _strip_retraction_target_ref_notes(txt: str, allow_bare_qty: bool = False) -> str:
    cur = str(txt or "").strip()
    if not cur:
        return cur
    for _ in range(4):
        prev = cur
        cur = _PRICE_TARGET_REF_NOTE_RE.sub(lambda m: (m.group(1) or m.group(2) or m.group(3) or "価格").strip(), cur)
        cur = _CAP_TARGET_REF_NOTE_RE.sub(lambda m: (m.group(1) or m.group(2) or m.group(3) or "容量").strip(), cur)
        cur = _NUM_TARGET_REF_NOTE_RE.sub(lambda m: (m.group(1) or "数値").strip(), cur)
        if allow_bare_qty:
            cur = _INLINE_NAMED_PRICE_TARGET_SUB_RE.sub(lambda m: (m.group(1) or "価格").strip(), cur)
            cur = _INLINE_NAMED_CAP_OR_VOL_TARGET_SUB_RE.sub(lambda m: (m.group(1) or "容量").strip(), cur)
        cur = _ANY_TARGET_ERR_TAG_NOTE_RE.sub(lambda m: (m.group(1) or "").strip(), cur)
        cur = _ALL_CLAIMS_MISMATCH_TAG_NOTE_RE.sub(lambda m: (m.group(1) or "").strip(), cur)
        if cur == prev:
            break
    if allow_bare_qty:
        cur_core = re.sub(r"(?:です|でした|だった|になります|だ)\s*[。．.]?$", "", cur).strip()
        mp_b = _INLINE_BARE_PRICE_TARGET_RE.match(cur_core)
        if mp_b:
            return (mp_b.group(1) or "価格").strip()
        mc_b = _INLINE_BARE_CAP_OR_VOL_TARGET_RE.match(cur_core)
        if mc_b:
            return (mc_b.group(1) or "分量").strip()
    return cur


def _strip_inline_list_bullets_in_rhs(rhs: str) -> str:
    s = _LIST_ITEM_BULLET_PREFIX_RE.sub("", str(rhs or "").strip()).strip()
    s = re.sub(
        r"(?<=[、，,／/\s])\s*(?:[・•‣⁃∙●○◯◎■□◆◇▲△▼▽▶▷▸▹★☆※＊]\s*|[①-⑳⑴-⒇⒈-⒛❶-❿➀-➉]\s*|[（(\[［]\s*[0-9０-９]{1,2}\s*[）)\]］]\s*|[0-9０-９]{1,2}\s*(?:[.．](?![0-9０-９])|[)）])\s*)",
        "",
        s,
    )
    s = _strip_retraction_target_ref_notes(s, allow_bare_qty=True)
    return s.strip()


def _normalize_single_kv_retraction_piece(piece: str) -> str:
    p_orig = re.sub(r"^[※＊■◆●▲▼▶▸\s]+|\s+$", "", str(piece or ""))
    if not p_orig:
        return ""
    p = _strip_retraction_target_ref_notes(p_orig, allow_bare_qty=False) if _RETRACTION_OR_TRUTH_CTX_CUE_RE.search(p_orig) else p_orig
    if _PAREN_NO_EXCEPTION_RE.match(p):
        return "訂正対象はありません"
    m_exc_solo = _PAREN_EXCLUSION_TARGET_RE.match(p)
    if m_exc_solo and re.search(r"例外|除外", p):
        exc_solo_t = re.sub(r"\s*(?:[、，,・／/])\s*", "と", (m_exc_solo.group(1) or m_exc_solo.group(2) or m_exc_solo.group(3) or m_exc_solo.group(4) or "").strip())
        if exc_solo_t and not _has_real_price_or_meas_qty(exc_solo_t):
            return f"{exc_solo_t}を除いて間違いはありません"
    m_exc_kv = _EXPLICIT_EXCEPTION_KV_HEAD_RE.match(p)
    if m_exc_kv:
        exc_rhs = _strip_inline_list_bullets_in_rhs(m_exc_kv.group(1))
        exc_rhs_clean = re.sub(r"(?:です|でした|だった|になります|だ)\s*[。．.]?$", "", exc_rhs).strip()
        if re.fullmatch(r"(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?)", exc_rhs_clean):
            return "訂正対象はありません"
        if (
            not _has_real_price_or_meas_qty(exc_rhs_clean)
            and not re.search(r"(?:^|[、，,・／/\s]|と|や)(?:なし|無し|特になし|該当なし)(?:$|[、，,・／/\s]|と|や)", exc_rhs_clean)
            and _STANDALONE_TARGET_OR_NONE_LINE_RE.match(exc_rhs_clean)
            and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(exc_rhs_clean)
        ):
            exc_t2 = re.sub(r"\s*(?:[、，,・／/])\s*", "と", exc_rhs_clean)
            return f"{exc_t2}を除いて間違いはありません"
        return "すべて間違いです"
    m_kvt = _KV_TRUTH_HEAD_PAIR_RE.match(p)
    if m_kvt:
        lhst = (m_kvt.group(1) or m_kvt.group(3) or "").strip()
        rhst = _strip_inline_list_bullets_in_rhs(m_kvt.group(2) or m_kvt.group(4) or m_kvt.group(5) or m_kvt.group(6) or "")
        is_posit_t = bool(_KV_TRUTH_POSIT_HEAD_ONLY_RE.match(re.sub(r"^(?:この|その|上の?|前の?|上記の?|今回の?)\s*", "", lhst)))
        if not _has_real_price_or_meas_qty(rhst):
            rhst_clean = re.sub(r"(?:です|でした|だった|になります|だ)\s*[。．.]?$", "", rhst).strip()
            if re.fullmatch(r"(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?)", rhst_clean):
                if is_posit_t:
                    return "すべて間違いです"
                return "訂正対象はありません"
            if (
                _ANY_RETRACTION_TARGET_HEAD_RE.search(rhst_clean)
                and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(rhst_clean)
                and not re.search(r"(?:ました|ます|ません|ございません|なかった|いません|いない)$", rhst_clean)
            ):
                if re.search(r"(?:だけ|のみ|ばかり)", rhst_clean) and not re.search(r"(?:だけ|のみ|ばかり)(?:で(?:は)?|じゃ)なく", rhst_clean):
                    return f"正しいのは{rhst_clean}です"
                return f"{rhst_clean}に間違いはありません"
        if is_posit_t and (m_kvt.group(2) or m_kvt.group(4)):
            return "すべて間違いです"
    m_kv1 = _KV_MISTAKE_PAIR_RE.match(p)
    if m_kv1:
        lhs = (m_kv1.group(1) or m_kv1.group(3) or "").strip()
        rhs = _strip_inline_list_bullets_in_rhs(m_kv1.group(2) or m_kv1.group(4) or m_kv1.group(5) or m_kv1.group(6) or "")
        canon_lhs = (
            "訂正対象"
            if re.search(r"^(?:誤|不正|NG|×|✕|✖|バツ|対象外|該当外|別物|無関係|無効|ボツ|却下)$|(?:あり|有(?:り)?|必要)$", lhs)
            else lhs
        )
        rhs_clean = re.sub(r"(?:です|でした|だった|になります|だ)\s*[。．.]?$", "", rhs).strip()
        if not _has_real_price_or_meas_qty(rhs):
            if re.fullmatch(
                r"(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?|問題なし|異常なし|相違なし|誤りなし|間違いなし|変更なし|修正なし|訂正なし)",
                rhs_clean,
            ):
                return f"{canon_lhs}はありません"
            if re.search(r"(?:^|[、，,・／/\s]|と|や)(?:なし|無し|特になし|該当なし)(?:$|[、，,・／/\s]|と|や)", rhs_clean):
                return f"{canon_lhs}はすべてです"
            if (
                _ANY_RETRACTION_TARGET_HEAD_RE.search(rhs_clean)
                and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(rhs_clean)
                and not re.search(r"(?:ました|ます|ません|ございません|なかった|いません|いない)$", rhs_clean)
            ):
                if rhs_clean and not re.search(r"(?:間違|誤|違|異な|取り違|勘違|撤回|訂正|修正|削除|別物|不正解)", rhs_clean):
                    return f"{canon_lhs}は{rhs_clean}です"
        if (m_kv1.group(2) or m_kv1.group(4)) and not re.search(
            r"^(?:では|じゃ)\s*(?:ありません|ない|ございません)|(?:ではありません|じゃありません|ではない|じゃない|ありません|ございません|いません|いない|なかった|ませんでした)$",
            rhs_clean,
        ):
            return f"{canon_lhs}はすべてです"
    if _has_real_price_or_meas_qty(p):
        return str(piece or "").strip()
    m_pcn = _POSTPOSED_CONTRASTIVE_NEG_TARGET_RE.match(p)
    if m_pcn:
        return f"{m_pcn.group(1).strip()} {m_pcn.group(3).strip()}ではなく{m_pcn.group(2).strip()}です"
    m_kv2 = _KV_TARGET_BAD_PAIR_RE.match(p)
    if m_kv2:
        lhs2 = (m_kv2.group(1) or m_kv2.group(3) or "").strip()
        rhs2 = (m_kv2.group(2) or m_kv2.group(4) or m_kv2.group(5) or m_kv2.group(6) or "").strip()
        if not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(lhs2) and _KV_BAD_OR_TRUTH_RHS_RE.match(rhs2):
            if _KV_ONLY_TRUTH_RHS_RE.match(rhs2):
                if re.search(r"(?:だけ|のみ|ばかり)$", lhs2):
                    return f"正しいのは{lhs2}です"
                return f"{lhs2}に間違いはありません"
            rhs2_clean = re.sub(r"(?:です|でした|だった|だ)$", "", rhs2).strip()
            if re.search(r"^(?:NG|×|✕|✖|バツ|不正|誤)$|(?:あり|有(?:り)?|必要)$", rhs2_clean):
                return f"訂正対象は{lhs2}です"
            return f"{lhs2}は{rhs2_clean}です"
    return p if p != p_orig else str(piece or "").strip()


def _apply_retraction_modifier_to_matrix(matrix_raw: str, mod_raw: str) -> str | None:
    m_clean = re.sub(r"[、，,・／/―—–\s]+$", "", str(matrix_raw or "").strip())
    p_clean_orig = str(mod_raw or "").strip()
    if not m_clean or not p_clean_orig or _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(m_clean):
        return None
    if re.fullmatch(rf"(?:{_LEAD_DISCOURSE_CONJ_PAT}|[※＊・■◆●▲▼▶▸\s])+", m_clean):
        return None
    p_clean = _strip_retraction_target_ref_notes(p_clean_orig, allow_bare_qty=False)
    if _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(p_clean_orig):
        if _EXPLICIT_EXCEPTION_KV_HEAD_RE.match(p_clean):
            m_norm_e = _normalize_single_kv_retraction_piece(m_clean)
            if _is_truth_assurance_clause_core(m_norm_e):
                return "すべて間違いです"
        return None
    if re.match(r"^(?:[【［\[]?\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\s*(?:あり|有(?:り)?))?\s*[】］\]]?\s*[:：=＝]\s*)", p_clean):
        p_hdr, p_rhs = re.split(r"[:：=＝]", p_clean, maxsplit=1)
        p_rhs_s = _strip_inline_list_bullets_in_rhs(p_rhs.strip())
        p_clean = f"{p_hdr.strip()}：{p_rhs_s}"
    if _MISTAKE_SUBJ_BARE_HEAD_ONLY_RE.match(m_clean) or _TRUTH_SUBJ_BARE_HEAD_ONLY_RE.match(m_clean):
        h_unb = re.sub(r"^[※＊■◆●▲▼▶▸\s]*[【［\[（(「『〈《]\s*|\s*[】］\]）)」』〉》]$", "", m_clean).strip()
        cand_kv = _normalize_single_kv_retraction_piece(f"{h_unb}：{p_clean}")
        if cand_kv != f"{h_unb}：{p_clean}":
            return cand_kv
    m_norm = _normalize_single_kv_retraction_piece(m_clean)
    m_is_truth = bool(
        _is_truth_assurance_clause_core(m_norm)
        or re.fullmatch(r"(?:なし|無し|特になし|問題なし|異常なし|誤りなし|間違いなし|訂正なし|修正なし|変更なし)(?:です|でした|だ)?", m_norm)
    )
    m_sc, _, _, m_fwd = _classify_mistake_clause_target_scope(m_norm)
    if m_sc == "none":
        m_sc, m_fwd = _classify_claim_retraction_scope_core(m_norm)

    if _PAREN_NO_EXCEPTION_RE.match(p_clean) or _PAREN_VERIFIED_DONE_TAG_RE.match(p_clean):
        if m_is_truth or m_sc != "none":
            return m_norm
    if _PAREN_UNVERIFIED_TAG_RE.match(p_clean):
        if m_is_truth or m_sc != "none":
            return "すべて未確認です"

    m_exc = _PAREN_EXCLUSION_TARGET_RE.match(p_clean)
    if m_exc:
        exc_t = re.sub(r"\s*(?:[、，,・／/])\s*", "と", (m_exc.group(1) or m_exc.group(2) or m_exc.group(3) or m_exc.group(4) or "").strip())
        if exc_t and not _has_real_price_or_meas_qty(exc_t):
            if m_is_truth:
                return f"{exc_t}を除いて間違いはありません"
            if m_sc != "none":
                return f"{exc_t}を除いてすべて間違っています" if m_sc == "all_claims" else f"{m_norm}、{exc_t}に間違いはありません"
    if _EXPLICIT_EXCEPTION_KV_HEAD_RE.match(p_clean) and (m_is_truth or m_sc != "none"):
        return "すべて間違いです"

    m_add = _PAREN_ADDITIVE_TARGET_RE.match(p_clean)
    if m_add:
        add_t = re.sub(r"\s*(?:[、，,・／/])\s*", "と", (m_add.group(1) or m_add.group(2) or m_add.group(3) or "").strip())
        if add_t and not _has_real_price_or_meas_qty(add_t):
            if m_sc != "none":
                fwd_pfx = "以下の" if m_fwd else ""
                return f"{m_norm}、{fwd_pfx}訂正対象は{add_t}です"
            if m_is_truth:
                return f"{m_norm}、{add_t}に間違いはありません"

    if m_is_truth or m_sc != "none":
        p_norm = _normalize_kv_or_bracket_retraction_seg(p_clean, _depth=1)
        if not _has_real_price_or_meas_qty(p_norm):
            p_clauses = [c.strip() for c in re.split(r"[、，,；;]+", p_norm) if c.strip()]
            has_retraction_or_truth_in_p = False
            for pc in p_clauses:
                psc, _, _, _ = _classify_mistake_clause_target_scope(pc)
                if psc == "none":
                    psc, _ = _classify_claim_retraction_scope_core(pc)
                if psc != "none" or _is_truth_assurance_clause_core(pc):
                    has_retraction_or_truth_in_p = True
                    break
            if has_retraction_or_truth_in_p:
                return f"{m_norm}、{p_norm}"
    return None


def _expand_parenthetical_retraction_modifiers(u: str) -> str:
    cur = str(u or "").strip()
    if not cur:
        return cur
    if _RETRACTION_OR_TRUTH_CTX_CUE_RE.search(cur):
        cur = _strip_retraction_target_ref_notes(cur, allow_bare_qty=False)
    if _has_real_price_or_meas_qty(cur):
        return cur
    for _ in range(4):
        changed_par = False
        for mp in re.finditer(r"[（(【［\[]([^）)】］\]（(【［\[]{1,56})[）)】］\]]", cur):
            if mp.start() == 0:
                continue
            before_p = cur[: mp.start()].strip()
            after_p = cur[mp.end() :].strip()
            after_is_cop = bool(re.fullmatch(r"(?:です|でした|だった|になります|だ)?", after_p))
            if after_is_cop:
                rew = _apply_retraction_modifier_to_matrix(before_p, mp.group(1))
                if rew:
                    cur = rew
                    changed_par = True
                    break
            elif after_p.startswith(("、", "，", ",", "・", "／", "/")):
                rew_mid = _apply_retraction_modifier_to_matrix(before_p, mp.group(1))
                if rew_mid:
                    cur = f"{rew_mid}{after_p}"
                    changed_par = True
                    break
        if not changed_par:
            break
    m_post = re.match(r"^(.+?)[、，,・／/―—–]+\s*((?:(?:ただし|但し|なお|※|＊)[、，,\s]*)?[^、，,；;]+)$", cur)
    if m_post:
        rew_post = _apply_retraction_modifier_to_matrix(m_post.group(1), m_post.group(2))
        if rew_post:
            return rew_post
    return cur


@functools.lru_cache(maxsize=8192)
def _normalize_kv_or_bracket_retraction_seg(seg: str, _depth: int = 0) -> str:
    s = str(seg or "").strip()
    if not s:
        return s
    u = s
    while (
        (u.startswith("（") and u.endswith("）") and "）" not in u[1:-1])
        or (u.startswith("(") and u.endswith(")") and ")" not in u[1:-1])
        or (u.startswith("【") and u.endswith("】") and "】" not in u[1:-1])
        or (u.startswith("［") and u.endswith("］") and "］" not in u[1:-1])
        or (u.startswith("[") and u.endswith("]") and "]" not in u[1:-1])
    ):
        u = u[1:-1].strip()
    if _depth < 2:
        u_exp = _expand_parenthetical_retraction_modifiers(u)
        if u_exp != u:
            u = u_exp
    whole = _normalize_single_kv_retraction_piece(u)
    if whole != u:
        return whole
    if re.search(r"[:：=＝・／/―—–ー\-→⇒\s　（(【［\[「『〈《]", u) and re.search(r"[、，,；;／/]", u):
        parts = re.split(r"([、，,；;／/]+)", u)
        changed = False
        rebuilt: list[str] = []
        for idx_pt, pt in enumerate(parts):
            if idx_pt % 2 == 1:
                rebuilt.append("、" if pt.strip() in {"／", "/"} else pt)
            else:
                np_pt = _normalize_single_kv_retraction_piece(pt)
                if np_pt != pt.strip():
                    changed = True
                rebuilt.append(np_pt if np_pt != pt.strip() else pt)
        if changed:
            return "".join(rebuilt)
    return u if u != s else s


_PSEUDO_CLEFT_TRUTH_ONLY_HEAD_END_RE = re.compile(
    r"(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*"
    r"(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が)\s*$"
)
_ACTIVE_LIST_TRUTH_HEAD_PREFIX_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*(?:"
    rf"({_KV_TRUTH_HEAD_INNER_PAT})\s*[:：=＝]|"
    r"(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\s*)?(?:正解|当たり)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)|"
    r"(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*"
    r"(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が)"
    r")"
)
_ACTIVE_LIST_EXCEPTION_HEAD_PREFIX_RE = re.compile(
    rf"^(?:{_LEAD_DISCOURSE_CONJ_PAT}[、，,\s]*)?[※＊■◆●▲▼▶▸\s]*(?:"
    rf"{_KV_EXCEPTION_HEAD_INNER_PAT}\s*[:：=＝]|"
    r"(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)"
    r")"
)


def _classify_active_retraction_list_kind(cur_for_active: str, in_bullet_list: bool) -> str:
    m_tr = _ACTIVE_LIST_TRUTH_HEAD_PREFIX_RE.match(cur_for_active)
    if m_tr:
        kv_t = (m_tr.group(1) or "").strip()
        if kv_t:
            is_posit = bool(_KV_TRUTH_POSIT_HEAD_ONLY_RE.match(re.sub(r"^(?:この|その|上の?|前の?|上記の?|今回の?)\s*", "", kv_t)))
            return "truth_posit" if is_posit else "truth_neg"
        return "truth_posit"
    if _ACTIVE_LIST_EXCEPTION_HEAD_PREFIX_RE.match(cur_for_active):
        return "exception"
    if not in_bullet_list and re.search(r"[:：=＝はがも]\s*(?:なし|無し|特になし|該当なし)$", cur_for_active):
        return "truth_none_inline"
    return "mistake"


def _parse_standalone_retraction_list_item(
    txt: str,
    active_hdr_kind: str = "",
    is_first_after_bare_hdr: bool = False,
    hdr_has_explicit_marker: bool = False,
) -> tuple[bool, bool, str]:
    s = str(txt or "").strip()
    if not s:
        return False, False, ""
    if (
        (s.startswith("【") and s.endswith("】") and "】" not in s[1:-1])
        or (s.startswith("＜") and s.endswith("＞") and "＞" not in s[1:-1])
        or (s.startswith("《") and s.endswith("》") and "》" not in s[1:-1])
        or (s.startswith("≪") and s.endswith("≫") and "≫" not in s[1:-1])
    ):
        return False, False, ""
    if (
        _MISTAKE_SUBJ_BARE_HEAD_ONLY_RE.match(s)
        or _TRUTH_SUBJ_BARE_HEAD_ONLY_RE.match(s)
        or _EXCEPTION_SUBJ_BARE_HEAD_ONLY_RE.match(s)
    ):
        return False, False, ""
    m_bul = _LIST_ITEM_BULLET_PREFIX_RE.match(s)
    has_bul = bool(m_bul)
    body_raw = s[m_bul.end() :].strip() if m_bul else s
    if not body_raw:
        return False, False, ""
    if active_hdr_kind in {"mistake", "truth_none_inline"} and re.match(
        rf"^(?:[【［\[]?\s*(?:{_KV_TRUTH_HEAD_INNER_PAT}|{_KV_EXCEPTION_HEAD_INNER_PAT})\s*[】］\]]?\s*[:：=＝])",
        body_raw,
    ):
        return False, False, ""
    if active_hdr_kind in {"truth_posit", "truth_neg", "truth_none_inline", "exception"} and re.match(
        rf"^(?:[【［\[]?\s*{_KV_MISTAKE_HEAD_INNER_PAT}\s*[】］\]]?\s*[:：=＝])",
        body_raw,
    ):
        return False, False, ""
    allow_bare = bool(
        (has_bul and active_hdr_kind != "truth_none_inline")
        or (is_first_after_bare_hdr and hdr_has_explicit_marker)
    )
    body_no_paren = re.sub(r"[（(【［\[「『〈《][^）)】］\]」』〉》]*[）)】］\]」』〉》]", "", body_raw)
    parsed_ok = False
    body_clean = ""
    if re.search(r"[:：=＝]|->|→|⇒", body_no_paren):
        if active_hdr_kind != "truth_none_inline":
            body_try_qty = _strip_retraction_target_ref_notes(body_raw, allow_bare_qty=True)
            body_try_np = re.sub(r"[（(【［\[「『〈《][^）)】］\]」』〉》]*[）)】］\]」』〉》]", "", body_try_qty)
            if (
                body_try_qty != body_raw
                and not re.search(r"[:：=＝]|->|→|⇒", body_try_np)
                and not _has_real_price_or_meas_qty(body_try_qty)
                and _STANDALONE_TARGET_OR_NONE_LINE_RE.match(body_try_qty)
            ):
                body_clean = re.sub(r"(?:です|でした|だった|になります|だ)\s*[。．.]?$", "", body_try_qty).strip()
                parsed_ok = True
    else:
        body = _strip_retraction_target_ref_notes(body_raw, allow_bare_qty=allow_bare)
        if body and not _has_real_price_or_meas_qty(body) and _STANDALONE_TARGET_OR_NONE_LINE_RE.match(body):
            body_clean = re.sub(r"(?:です|でした|だった|になります|だ)\s*[。．.]?$", "", body).strip()
            parsed_ok = True
    if parsed_ok:
        return True, has_bul, body_clean
    can_fail_close = bool(
        (has_bul and active_hdr_kind in {"mistake", "exception", "truth_posit"})
        or (
            is_first_after_bare_hdr
            and hdr_has_explicit_marker
            and active_hdr_kind in {"mistake", "exception", "truth_posit"}
            and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(body_raw)
        )
    )
    if can_fail_close:
        return True, has_bul, ("なし" if active_hdr_kind == "truth_posit" else "すべて")
    return False, False, ""


def _rejoin_incomplete_retraction_sents(sents: list[str]) -> list[str]:
    raw_clean_sents = [str(x or "").strip() for x in (sents or []) if str(x or "").strip()]
    if len(raw_clean_sents) <= 1:
        return raw_clean_sents

    def _paren_balance_delta(txt_b: str) -> int:
        opens = len(re.findall(r"[（(【［\[「『]", txt_b))
        closes = len(re.findall(r"[）)】］\]」』]", txt_b))
        return opens - closes

    clean_sents: list[str] = []
    idx_b = 0
    while idx_b < len(raw_clean_sents):
        cur_b = raw_clean_sents[idx_b]
        while idx_b + 1 < len(raw_clean_sents) and _paren_balance_delta(cur_b) > 0:
            nxt_b = raw_clean_sents[idx_b + 1]
            if _paren_balance_delta(nxt_b) < 0 or re.match(r"^[）)】］\]」』]", nxt_b):
                sep_b = "" if re.match(r"^[）)】］\]」』]", nxt_b) else "。"
                cur_b = f"{cur_b}{sep_b}{nxt_b}"
                idx_b += 1
            else:
                break
        clean_sents.append(cur_b)
        idx_b += 1

    if len(clean_sents) <= 1:
        return clean_sents

    def _is_unquant(txt: str) -> bool:
        return not _has_real_price_or_meas_qty(txt)

    pass1: list[str] = []
    idx = 0
    while idx < len(clean_sents):
        cur_raw = clean_sents[idx]
        in_bullet_list = False
        while idx + 1 < len(clean_sents):
            nxt = clean_sents[idx + 1]
            has_trail_comma = bool(re.search(r"[、，,／/…‥⋯―—–]\s*$", cur_raw))
            has_trail_kv_sep = bool(re.search(r"(?:[:：=＝]|->|→|⇒)\s*$", cur_raw))
            cur_core = re.sub(r"[、，,／/…‥⋯―—–:：；;=＝→⇒\s]+$", "", cur_raw)
            if not cur_core:
                break

            is_bare_mistake_kv = bool(_MISTAKE_SUBJ_BARE_HEAD_ONLY_RE.match(cur_core))
            is_bare_truth_kv = not is_bare_mistake_kv and bool(_TRUTH_SUBJ_BARE_HEAD_ONLY_RE.match(cur_core))
            is_bare_exc_kv = not (is_bare_mistake_kv or is_bare_truth_kv) and bool(_EXCEPTION_SUBJ_BARE_HEAD_ONLY_RE.match(cur_core))
            is_bare_kv_hdr = bool(is_bare_mistake_kv or is_bare_truth_kv or is_bare_exc_kv)
            hdr_has_explicit_marker = bool(
                has_trail_kv_sep
                or re.search(r"[【［\[（(「『〈《].+[】］\]）)」』〉》]\s*$", cur_core)
            )
            if is_bare_kv_hdr:
                if is_bare_mistake_kv:
                    bare_kind = "mistake"
                elif is_bare_exc_kv:
                    bare_kind = "exception"
                else:
                    h_unb_t = re.sub(r"^[※＊■◆●▲▼▶▸\s]*[【［\[（(「『〈《]\s*|\s*[】］\]）)」』〉》]$", "", cur_core).strip()
                    bare_kind = "truth_posit" if _KV_TRUTH_POSIT_HEAD_ONLY_RE.match(re.sub(r"^(?:この|その|上の?|前の?|上記の?|今回の?)\s*", "", h_unb_t)) else "truth_neg"
                is_list_it, nxt_has_bul, nxt_item_clean = _parse_standalone_retraction_list_item(
                    nxt,
                    active_hdr_kind=bare_kind,
                    is_first_after_bare_hdr=True,
                    hdr_has_explicit_marker=hdr_has_explicit_marker,
                )
                if is_list_it:
                    cur_lhs0 = re.sub(r"^[※＊■◆●▲▼▶▸\s]*[【［\[（(「『〈《]\s*|\s*[】］\]）)」』〉》]$", "", cur_core).strip()
                    idx += 1
                    cur_raw = f"{cur_lhs0}：{nxt_item_clean}"
                    if nxt_has_bul:
                        in_bullet_list = True
                    continue

            if not is_bare_kv_hdr and _LIST_ITEM_BULLET_PREFIX_RE.match(nxt):
                topic_hdr_kind = ""
                if _MISTAKE_SUBJ_HEAD_ONLY_RE.match(cur_core):
                    topic_hdr_kind = "mistake"
                elif _PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.search(cur_core):
                    topic_hdr_kind = "truth_posit" if _PSEUDO_CLEFT_TRUTH_ONLY_HEAD_END_RE.search(cur_core) else "mistake"
                elif re.search(r"^(?:(?:この|その|上の?|前の?|上記の?)\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)$", cur_core):
                    topic_hdr_kind = "exception"
                if topic_hdr_kind:
                    is_t_it, nxt_t_bul, nxt_t_clean = _parse_standalone_retraction_list_item(
                        nxt,
                        active_hdr_kind=topic_hdr_kind,
                        is_first_after_bare_hdr=True,
                        hdr_has_explicit_marker=True,
                    )
                    if is_t_it:
                        idx += 1
                        cur_raw = f"{cur_core}{nxt_t_clean}"
                        if nxt_t_bul:
                            in_bullet_list = True
                        continue

            cur_core_ref_stripped = (
                _strip_retraction_target_ref_notes(cur_core, allow_bare_qty=False)
                if _RETRACTION_OR_TRUTH_CTX_CUE_RE.search(cur_core)
                else cur_core
            )
            if _RETRACTION_OR_TRUTH_CTX_CUE_RE.search(cur_core_ref_stripped) and _has_real_price_or_meas_qty(cur_core_ref_stripped):
                cur_core_kv_norm = _normalize_single_kv_retraction_piece(cur_core_ref_stripped)
                if not _has_real_price_or_meas_qty(cur_core_kv_norm):
                    cur_core_ref_stripped = cur_core_kv_norm
            nxt_pre_bul = bool(_LIST_ITEM_BULLET_PREFIX_RE.match(nxt))
            cur_for_active = (
                re.sub(r"(?:です|でした|だった|になります|だ)\s*$", "", cur_core_ref_stripped).strip()
                if nxt_pre_bul
                else cur_core_ref_stripped
            )
            if _ACTIVE_RETRACTION_TARGET_LIST_RE.match(cur_for_active) and _is_unquant(cur_for_active):
                act_kind = _classify_active_retraction_list_kind(cur_for_active, in_bullet_list)
                is_act_it, nxt_act_bul, nxt_act_clean = _parse_standalone_retraction_list_item(
                    nxt,
                    active_hdr_kind=act_kind,
                    is_first_after_bare_hdr=False,
                    hdr_has_explicit_marker=False,
                )
                if is_act_it:
                    idx += 1
                    cur_raw = f"{cur_for_active}、{nxt_act_clean}"
                    if nxt_act_bul:
                        in_bullet_list = True
                    continue
                if _STANDALONE_LIST_SUMMARY_COUNT_LINE_RE.match(nxt):
                    cnt_clean = re.sub(r"^(?:以上|上記)(?:の)?", "", re.sub(r"(?:です|でした|になります|となります|だ)$", "", nxt).strip()).strip()
                    idx += 1
                    cur_raw = f"{cur_for_active}の{cnt_clean}" if cnt_clean else cur_for_active
                    continue

            if not _is_unquant(cur_core_ref_stripped) or not _is_unquant(nxt):
                break

            if _FINITE_PRED_END_VETO_RE.search(cur_core):
                break
            has_target_no_exp = bool(
                _ANY_RETRACTION_TARGET_HEAD_RE.search(cur_core)
                and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(cur_core)
            )
            kv_join = bool(
                has_trail_kv_sep
                and (
                    is_bare_kv_hdr
                    or (has_target_no_exp and _KV_BAD_OR_TRUTH_RHS_RE.match(nxt))
                )
            )
            strong_join = bool(
                kv_join
                or _PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.search(cur_core)
                or _MISTAKE_SUBJ_HEAD_ONLY_RE.search(cur_core)
                or (has_target_no_exp and _CROSS_LINE_STRONG_TARGET_CONN_END_RE.search(cur_core))
                or (has_trail_comma and _ASYNDETIC_OPEN_TARGET_FRAG_RE.search(cur_core))
            )
            weak_join = bool(
                not strong_join
                and has_target_no_exp
                and _CROSS_LINE_WEAK_TOPIC_PARTICLE_END_RE.search(cur_core)
            )
            if not (strong_join or weak_join):
                break
            sep = "：" if kv_join else ("" if (cur_core.endswith("の") and not has_trail_comma) else "、")
            cur_lhs = re.sub(r"^[【［\[（(「『〈《]\s*|\s*[】］\]）)」』〉》]$", "", cur_core) if kv_join else cur_core
            idx += 1
            cur_raw = f"{cur_lhs}{sep}{nxt}"
        pass1.append(cur_raw)
        idx += 1

    if len(pass1) <= 1:
        return pass1

    out: list[str] = []
    idx2 = 0
    while idx2 < len(pass1):
        cur_p = pass1[idx2]
        while idx2 + 1 < len(pass1):
            nxt_p = pass1[idx2 + 1]
            nxt_unw = nxt_p
            if (
                (nxt_unw.startswith("（") and nxt_unw.endswith("）") and "）" not in nxt_unw[1:-1])
                or (nxt_unw.startswith("(") and nxt_unw.endswith(")") and ")" not in nxt_unw[1:-1])
            ):
                nxt_unw = nxt_unw[1:-1].strip()
            nxt_chk = _strip_retraction_target_ref_notes(nxt_unw, allow_bare_qty=False)
            if re.match(r"^(?:[【［\[]?\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\s*(?:あり|有(?:り)?))?\s*[】］\]]?\s*[:：=＝]\s*)", nxt_chk):
                nh, nr = re.split(r"[:：=＝]", nxt_chk, maxsplit=1)
                nxt_chk = f"{nh.strip()}：{_strip_inline_list_bullets_in_rhs(nr.strip())}"
            if (
                _PAREN_EXCLUSION_TARGET_RE.match(nxt_chk)
                or _PAREN_ADDITIVE_TARGET_RE.match(nxt_chk)
                or _PAREN_NO_EXCEPTION_RE.match(nxt_chk)
                or _PAREN_VERIFIED_DONE_TAG_RE.match(nxt_chk)
                or _EXPLICIT_EXCEPTION_KV_HEAD_RE.match(nxt_chk)
            ):
                cur_for_mod = (
                    _strip_retraction_target_ref_notes(cur_p, allow_bare_qty=False)
                    if _RETRACTION_OR_TRUTH_CTX_CUE_RE.search(cur_p)
                    else cur_p
                )
                if _RETRACTION_OR_TRUTH_CTX_CUE_RE.search(cur_for_mod) and _has_real_price_or_meas_qty(cur_for_mod):
                    cur_mod_kv = _normalize_single_kv_retraction_piece(cur_for_mod)
                    if not _has_real_price_or_meas_qty(cur_mod_kv):
                        cur_for_mod = cur_mod_kv
                if not _has_real_price_or_meas_qty(cur_for_mod):
                    rew_cross = _apply_retraction_modifier_to_matrix(cur_for_mod, nxt_chk)
                    if rew_cross:
                        idx2 += 1
                        cur_p = rew_cross
                        continue
            break
        out.append(cur_p)
        idx2 += 1
    return out


def _split_inline_adversative_clauses(seg: str) -> list[str]:
    out: list[str] = []
    cur = str(seg or "").strip()
    for _ in range(4):
        m = _INLINE_ADV_CLAUSE_SPLIT_STEP_RE.match(cur)
        if not m:
            break
        lhs = (m.group(1) or m.group(3) or m.group(5) or m.group(7) or m.group(9) or "").strip()
        rhs = (m.group(2) or m.group(4) or m.group(6) or m.group(8) or m.group(10) or "").strip()
        if not lhs or not rhs:
            break
        out.append(lhs)
        cur = rhs
    if cur:
        out.append(cur)
    return out


def _segment_shared_predicate_clauses(text_seg: str) -> list[str]:
    out_clauses: list[str] = []
    norm_seg = _normalize_kv_or_bracket_retraction_seg(str(text_seg or "").strip())
    raw_hard_parts = [_normalize_kv_or_bracket_retraction_seg(p.strip()) for p in re.split(_HARD_CLAUSE_PUNCT_SPLIT_PAT, norm_seg) if p.strip()]
    hard_parts: list[str] = []
    idx_hp = 0
    while idx_hp < len(raw_hard_parts):
        cur_hp = raw_hard_parts[idx_hp]
        while (
            idx_hp + 1 < len(raw_hard_parts)
            and not re.search(r"[1-9][0-9,]*\s*円", cur_hp)
            and not _MEAS_UNIT_IN_SENT_RE.search(cur_hp)
            and not _ALL_CAP_QTY_SCRUB_RE.search(cur_hp)
            and not re.search(r"[1-9][0-9,]*\s*円", raw_hard_parts[idx_hp + 1])
            and not _MEAS_UNIT_IN_SENT_RE.search(raw_hard_parts[idx_hp + 1])
            and not _ALL_CAP_QTY_SCRUB_RE.search(raw_hard_parts[idx_hp + 1])
            and (
                _SHARED_PRED_DANGLING_CONNECTOR_RE.search(cur_hp)
                or _PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.search(cur_hp)
            )
        ):
            idx_hp += 1
            cur_hp = f"{cur_hp}、{raw_hard_parts[idx_hp]}"
        hard_parts.append(cur_hp)
        idx_hp += 1
    for hp in hard_parts:
        for adv_part in _split_inline_adversative_clauses(hp):
            ap = adv_part.strip()
            if not ap:
                continue
            soft_parts = [p.strip() for p in re.split(_SOFT_COMMA_SLASH_SPLIT_PAT, ap) if p.strip()]
            idx_sp = 0
            while idx_sp < len(soft_parts):
                cur_sp = soft_parts[idx_sp]
                while idx_sp + 1 < len(soft_parts) and (
                    _SHARED_PRED_DANGLING_CONNECTOR_RE.search(cur_sp)
                    or (
                        _ASYNDETIC_OPEN_TARGET_FRAG_RE.search(cur_sp)
                        and not (
                            (_PSEUDO_CLEFT_MISTAKE_EXTRACT_RE.search(cur_sp) or _COPULAR_MISTAKE_SUBJECT_IDENT_RE.search(cur_sp))
                            and _ASYNDETIC_NEW_CLAUSE_SUBJ_RE.search(soft_parts[idx_sp + 1])
                        )
                    )
                    or _PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.search(cur_sp)
                ):
                    idx_sp += 1
                    cur_sp = f"{cur_sp}、{soft_parts[idx_sp]}"
                for sub_adv in _split_inline_adversative_clauses(cur_sp):
                    if sub_adv.strip():
                        out_clauses.append(sub_adv.strip())
                idx_sp += 1
    return out_clauses


_TRUTH_ASSURANCE_CLAUSE_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    rf"(?:(?:これ|それ|こちら|上記|以上|上述|先述|すべて|全て|全部|全項目|全件|どちらも|両方(?:とも)?|双方(?:とも)?|いずれも|他|ほか|その他|そのほか|残り|他項目|ここまでの?(?:内容|説明|情報|記載|手順|数値|数字|分量)?|"
    rf"(?:この|その|上の?|前の?|上記の?|以上の?|記載の?|表記の?|本品の?|当商品の?)?\s*{_MULTI_TARGET_NP_LIST_PAT}(?:\s*の?\s*(?:計|合計|全|以上|上記)?\s*[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目|箇所|点))?)"
    r"(?:\s*(?:とも|ともに|共|共に|すべて|全て|全部))?(?:\s*(?:は|が|も|に(?:は|も)?|について(?:は|も)?|に関して(?:は|も)?))?\s*)?"
    r"(?:"
    r"(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|"
    r"表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|問題|異常|欠落|漏れ|抜け|ずれ|ズレ|相違|矛盾|例外|除外|"
    r"(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|予定|必要))?)"
    r"(?:(?:は|が|も|では|じゃ)?\s*(?:ありません|ないです|ございません|ない|なかった|ありませんでした|なし(?:です)?|無し(?:です)?|不要(?:です)?)))|"
    r"(?:(?:嘘|ウソ|嘘偽り|虚偽|デマ|デタラメ|架空|創作|フィクション|作り話|ダミー|不正解|誤答|ハズレ|はずれ|"
    r"別物|別商品|別の商品|他商品|他の商品|他社品|他社製品|別製品|別料理|他料理|無関係|対象外|該当外)"
    r"(?:(?:は|が|も|では|じゃ)\s*(?:ありません|ないです|ございません|ない|なかった|ありませんでした|なし(?:です)?|無し(?:です)?)|\s*(?:なし|無し)(?:です|でした|だ)?))|"
    r"(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし|思い違いし|混同し|ずれ|ズレ)て(?:は|も)?\s*(?:いません|いない|おりません|いなかった|いませんでした)|"
    r"(?:合っ?て|一致して)\s*(?:います|いる|いました|いた|おります)|"
    r"(?:正し(?:い|く)|正確(?:な|で)?|正解|当たり|事実|本当|真実|確か|正式(?:な)?|間違いな(?:い|く))"
    r"\s*(?:情報|内容|数値|数字|値|分量|価格|容量|手順|記載|表記|説明|商品|もの|こと)(?:です|でした|になります|でございます|だ|である|であり|であって)|"
    r"(?:正し(?:い|く|かった)|正確(?:な|で)?|正解|当たり|事実|本当|真実|確か|間違いな(?:い|く)|問題な(?:い|く)|異常な(?:い|く)|相違な(?:い|く)|"
    r"(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\s*(?:済み|済|完了)|そのまま|(?:記載|表記|原文|事実)(?:の)?(?:どおり|通り)|OK|○|◯)"
    r"(?:です|でした|になります|でございます|だ|である|であり|であって)?"
    r"))\s*$"
)


def _is_truth_assurance_clause_core(norm_s: str) -> bool:
    s = re.sub(r"^[※＊・\s]+|\s+$", "", str(norm_s or ""))
    s = re.sub(r"(?:ですが|だけど|だけれど|けれど|けれども|ものの|とはいえ|が|けど|(?<!な)し)\s*$", "", s).strip()
    if (
        not s
        or re.search(r"[（(【［\[「『〈《]", s)
        or _has_real_price_or_meas_qty(s)
        or re.search(r"[0-9０-９]", re.sub(r"[1-9１-９]+\s*(?:つ|個|件|項目|箇所|点)", "", s))
        or re.search(r"だけ|のみ|ばかり|しか|以外|除い|除き|除け|除く|抜き", s)
        or _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(s)
        or _PARTIAL_NEGATED_MISTAKE_CLAUSE_RE.search(s)
        or _RESTRICTIVE_TRUTH_CLAUSE_RE.search(s)
        or _EXCEPT_X_TRUTH_CLAUSE_RE.search(s)
    ):
        return False
    m_sc, _, _, _ = _classify_mistake_clause_target_scope(s)
    if m_sc != "none":
        return False
    return bool(_TRUTH_ASSURANCE_CLAUSE_RE.match(s))


def _is_truth_assurance_clause(raw_cl: str) -> bool:
    return _is_truth_assurance_clause_core(_normalize_kv_or_bracket_retraction_seg(str(raw_cl or "").strip()))


def _check_target_section_spec_invalidated(
    target_sents: list[str],
    target_is_refill: bool,
    target_is_trial: bool,
    target_is_large: bool,
    target_is_multiset: bool,
) -> tuple[bool, bool]:
    target_sents = _rejoin_incomplete_retraction_sents(target_sents)
    p_inv = False
    c_inv = False
    last_kinds: set[str] = set()
    seen_kinds: set[str] = set()

    def _unwrap_seg(x: str) -> str:
        u = re.sub(r"^[※＊・\s]+|\s+$", "", str(x or ""))
        while (
            (u.startswith("（") and u.endswith("）") and "）" not in u[1:-1])
            or (u.startswith("(") and u.endswith(")") and ")" not in u[1:-1])
            or (u.startswith("「") and u.endswith("」") and "」" not in u[1:-1])
            or (u.startswith("『") and u.endswith("』") and "』" not in u[1:-1])
        ):
            u = re.sub(r"^[※＊・\s]+|\s+$", "", u[1:-1])
        return u

    def _eval_unquant_qual_seg(seg: str, forced_kinds: set[str] | None = None, allow_neutral: bool = True) -> None:
        nonlocal p_inv, c_inv
        s_q = _normalize_kv_or_bracket_retraction_seg(_unwrap_seg(seg))
        if not s_q or _is_truth_assurance_clause(s_q):
            return
        has_p_n = bool(_SPEC_PRICE_NOUN_RE.search(s_q))
        has_c_n = bool(_SPEC_CAP_NOUN_RE.search(s_q))
        if forced_kinds is None or "price" in forced_kinds:
            if _PRICE_ELIG_OR_UNIT_QUAL_RE.search(s_q):
                p_inv = True
            elif _PRICE_NON_RETAIL_STRUCT_RE.search(s_q) and not _NEGATIVE_FEE_EXEMPT_RE.search(s_q):
                p_inv = True
            elif re.search(
                r"^(?:ただし|なお|また|※|＊)?[、，\s]*(?:これ|それ|こちら|そちら|上記|以上|これら|先ほど)(?:の?(?:数値|金額|価格|記載|もの))?は[^。！？!?\n]{0,16}(?:送料(?!無料|込み|別)|配送料(?!別)|配送費|配達料|返送費|手数料(?!無料|別))",
                s_q,
            ):
                p_inv = True
            elif (has_p_n or (allow_neutral and forced_kinds is not None and "price" in forced_kinds and not has_c_n)) and (
                _PRICE_NOUN_DISQUAL_RE.search(s_q)
                or (not target_is_multiset and _MULTI_BUNDLE_WORD_RE.search(s_q))
                or (not target_is_refill and REFILL_VARIANT_WORD_RE.search(s_q))
                or (not target_is_trial and TRIAL_VARIANT_WORD_RE.search(s_q))
                or (not target_is_large and LARGE_VARIANT_WORD_RE.search(s_q))
            ):
                p_inv = True
        if forced_kinds is None or "cap" in forced_kinds:
            if _CAP_PACK_OR_MAX_QUAL_RE.search(s_q):
                c_inv = True
            elif (has_c_n or (allow_neutral and forced_kinds is not None and "cap" in forced_kinds and not has_p_n)) and (
                _CAP_NOUN_DISQUAL_RE.search(s_q)
                or (not target_is_multiset and (_MULTI_BUNDLE_WORD_RE.search(s_q) or re.search(r"合計|総量|総重量|総容量", s_q)))
                or (not target_is_refill and REFILL_VARIANT_WORD_RE.search(s_q))
                or (not target_is_trial and TRIAL_VARIANT_WORD_RE.search(s_q))
                or (not target_is_large and LARGE_VARIANT_WORD_RE.search(s_q))
            ):
                c_inv = True
        if _NEUTRAL_MUTATION_RE.search(s_q) and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(s_q):
            if has_p_n and not has_c_n:
                if forced_kinds is None or "price" in forced_kinds:
                    p_inv = True
            elif has_c_n and not has_p_n:
                if forced_kinds is None or "cap" in forced_kinds:
                    c_inv = True
            elif has_p_n and has_c_n:
                if forced_kinds is None or "price" in forced_kinds:
                    p_inv = True
                if forced_kinds is None or "cap" in forced_kinds:
                    c_inv = True
        if allow_neutral:
            m_sc_q, m_ip_q, m_ic_q, m_fwd_q = _classify_mistake_clause_target_scope(s_q)
            if m_sc_q != "none":
                if forced_kinds is not None:
                    eff_t_q = forced_kinds
                elif m_ip_q and m_ic_q and m_sc_q in {"all_claims", "numeric_only"}:
                    eff_t_q = {"price", "cap"} if m_fwd_q else (set(seen_kinds) if seen_kinds else {"price", "cap"})
                else:
                    eff_t_q = set()
                    if m_ip_q:
                        eff_t_q.add("price")
                    if m_ic_q:
                        eff_t_q.add("cap")
                if "price" in eff_t_q and m_ip_q:
                    p_inv = True
                if "cap" in eff_t_q and m_ic_q:
                    c_inv = True
        if allow_neutral and not has_p_n and not has_c_n:
            is_neut_deictic_bad = bool(
                _NEUTRAL_DEICTIC_DISQUAL_RE.search(s_q)
                and not _NEGATED_SPEC_ERROR_ASSURANCE_RE.search(s_q)
                and not _is_benign_demonstrative_self_review(s_q)
            )
            is_neut_bad = bool(
                (_NEUTRAL_MUTATION_RE.search(s_q) and not _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(s_q))
                or is_neut_deictic_bad
                or (
                    not target_is_multiset
                    and (
                        re.search(
                            r"(?:[2-9二三四五六七八九十百千]+\s*(?:本|個|点|袋|箱|枚|缶|瓶|ボトル|パック|つ|セット|ケース|カートン|ダース)|(?:[1一]\s*)?(?:箱|ケース|カートン|ダース|パレット|ロット|ボール)|(?<![ァ-ヶー])ペア|複数|(?<![ァ-ヶー])セット(?:全体)?|全部)(?:セット|分|単位|売り|まるごと|丸ごと|入り|入)?\s*(?:の|での|を)?\s*(?:合計|総計|合算|トータル|総量|総容量|総重量|分|単位|(?:合わせた|足した|合算した|まとめた)(?:量|容量|重さ|重量|長さ|金額|価格|値段|数値|分|もの)?)?(?:です|になります|となります|でございます|でした|だった|だ|である)?$",
                            s_q,
                        )
                        or re.search(
                            r"(?:と|や|＋|\+)[^。！？!?\n]{1,18}の\s*(?:合計|総計|総量|総容量|総重量|合算)(?:です|になります|となります|でした|だった)?$",
                            s_q,
                        )
                    )
                )
                or (
                    not target_is_refill
                    and re.search(
                        r"^(?:ただし|なお|また|ちなみに|※|＊)?[、，\s]*(?:これ|それ|こちら|そちら|上記|以上|これら|(?:この|その|上の?|前の?)(?:数値|数字|値|データ|情報|仕様|記載|表記|もの))(?:の?(?:数値|仕様|記載|もの))?\s*(?:は|が|も)[^。！？!?\n]{0,18}(?:詰め替え|詰替|レフィル|リフィル)",
                        s_q,
                    )
                )
                or (
                    not target_is_trial
                    and re.search(
                        r"^(?:ただし|なお|また|ちなみに|※|＊)?[、，\s]*(?:これ|それ|こちら|そちら|上記|以上|これら|(?:この|その|上の?|前の?)(?:数値|数字|値|データ|情報|仕様|記載|表記|もの))(?:の?(?:数値|仕様|記載|もの))?\s*(?:は|が|も)[^。！？!?\n]{0,18}(?:お試し|トライアル|ミニサイズ|サンプル|試供品)",
                        s_q,
                    )
                )
            )
            if is_neut_bad:
                if forced_kinds is not None:
                    targets = forced_kinds
                elif is_neut_deictic_bad or re.search(
                    r"上記|以上|これら|それら|両方|双方|すべて|全て|全部|全項目|全件|いずれも|どちらも|どちらか|片方|一方|一部|[1-9１-９一二三四五六七八九十百]+\s*(?:つ|個|件|項目|点|文|行|箇所|番)|表記|表示|記載|掲載|記述|情報|内容|説明|(?:この|その|あの|上の?|前の?|直前の?|先ほどの?|さっきの?)?(?:数字|数値|値|データ)",
                    s_q,
                ):
                    if re.search(r"^(?:ただし|なお|また|※|＊)?[、，\s]*(?:以下|下記|次|これより下|ここから先)", s_q):
                        targets = {"price", "cap"}
                    else:
                        targets = set(seen_kinds) if seen_kinds else {"price", "cap"}
                else:
                    targets = last_kinds if last_kinds else {"price", "cap"}
                if "price" in targets:
                    p_inv = True
                if "cap" in targets:
                    c_inv = True

    for raw_st in target_sents:
        st_full = _norm_cap_numeric_str(raw_st).strip()
        st = _normalize_kv_or_bracket_retraction_seg(_unwrap_seg(st_full))
        if not st or _is_pure_truth_assurance_sentence(st):
            continue
        if _PRICE_MUTATION_OR_TAX_ANY_RE.search(st):
            p_inv = True
        for m_ym in re.finditer(r"[0-9][0-9,，.]*\s*円", st):
            ym_s = m_ym.group(0)
            if ("," in ym_s or "，" in ym_s) and not re.fullmatch(r"[1-9][0-9]{0,2}(?:,[0-9]{3})+(?:\.[0-9]{1,2})?\s*円", ym_s):
                p_inv = True
        if _has_malformed_sep_yen(st):
            p_inv = True
        if _CAP_MUTATION_ANY_RE.search(st) or _has_malformed_sep_cap(st):
            c_inv = True
        st_has_quant = bool(re.search(r"[1-9][0-9,]*\s*円", st) or _MEAS_UNIT_IN_SENT_RE.search(st) or _ALL_CAP_QTY_SCRUB_RE.search(st))
        st_for_split = st
        if not st_has_quant:
            for mp_top in re.finditer(r"[（(【［\[「『〈《]([^）)】］\]」』〉》]{1,64})[）)】］\]」』〉》]", st):
                in_top = mp_top.group(1).strip()
                if in_top and not re.fullmatch(r"(?:税込|税込み|送料無料|送料込み)", in_top):
                    for adv_top in _segment_shared_predicate_clauses(in_top):
                        _eval_unquant_qual_seg(adv_top, None, allow_neutral=True)
            st_for_split = re.sub(r"[（(【［\[「『〈《][^）)】］\]」』〉》]{1,64}[）)】］\]」』〉》]", " ", st).strip()
        raw_sub_clauses = (
            [c.strip() for c in re.split(_CLAUSE_PUNCT_SPLIT_PAT, st_for_split) if c.strip()]
            if st_has_quant
            else _segment_shared_predicate_clauses(st_for_split)
        )
        sub_clauses: list[str] = []
        idx_rsc = 0
        while idx_rsc < len(raw_sub_clauses):
            cur_sc = raw_sub_clauses[idx_rsc]
            while (
                idx_rsc + 1 < len(raw_sub_clauses)
                and not re.search(r"[1-9][0-9,]*\s*円", cur_sc)
                and not _MEAS_UNIT_IN_SENT_RE.search(cur_sc)
                and not _ALL_CAP_QTY_SCRUB_RE.search(cur_sc)
                and not re.search(r"[1-9][0-9,]*\s*円", raw_sub_clauses[idx_rsc + 1])
                and not _MEAS_UNIT_IN_SENT_RE.search(raw_sub_clauses[idx_rsc + 1])
                and not _ALL_CAP_QTY_SCRUB_RE.search(raw_sub_clauses[idx_rsc + 1])
                and (
                    _SHARED_PRED_DANGLING_CONNECTOR_RE.search(cur_sc)
                    or (
                        _ASYNDETIC_OPEN_TARGET_FRAG_RE.search(cur_sc)
                        and not (
                            (_PSEUDO_CLEFT_MISTAKE_EXTRACT_RE.search(cur_sc) or _COPULAR_MISTAKE_SUBJECT_IDENT_RE.search(cur_sc))
                            and _ASYNDETIC_NEW_CLAUSE_SUBJ_RE.search(raw_sub_clauses[idx_rsc + 1])
                        )
                    )
                    or _PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.search(cur_sc)
                )
            ):
                idx_rsc += 1
                cur_sc = f"{cur_sc}、{raw_sub_clauses[idx_rsc]}"
            sub_clauses.append(cur_sc)
            idx_rsc += 1
        for idx_c, cl in enumerate(sub_clauses):
            cl_u = _unwrap_seg(cl)
            if not cl_u:
                continue
            is_forward_topic_frag = (
                len(sub_clauses) > 1
                and idx_c < len(sub_clauses) - 1
                and bool(re.search(r"(?:は|については|に関しては|の場合(?:は)?|では|なら|だと|も)\s*$", cl_u))
            )
            has_yen = bool(re.search(r"[1-9][0-9,]*\s*円", cl))
            has_meas = bool(_MEAS_UNIT_IN_SENT_RE.search(cl) or _ALL_CAP_QTY_SCRUB_RE.search(cl))
            if has_yen or has_meas:
                if not is_forward_topic_frag:
                    if not has_yen:
                        _eval_unquant_qual_seg(cl_u, {"price"}, allow_neutral=False)
                    if not has_meas:
                        _eval_unquant_qual_seg(cl_u, {"cap"}, allow_neutral=False)
                cur_kinds: set[str] = set()
                if has_yen:
                    cur_kinds.add("price")
                    seen_kinds.add("price")
                if has_meas and not (not has_yen and _SPEC_PRICE_NOUN_RE.search(cl_u) and not _MEAS_UNIT_IN_SENT_RE.search(cl)):
                    cur_kinds.add("cap")
                    seen_kinds.add("cap")
                if cur_kinds:
                    last_kinds = cur_kinds
                for mp_in in re.finditer(r"[（(【［\[「『〈《]([^）)】］\]」』〉》]{1,64})[）)】］\]」』〉》]", cl):
                    in_txt = mp_in.group(1).strip()
                    if re.fullmatch(r"(?:税込|税込み|送料無料|送料込み)", in_txt):
                        continue
                    if not re.search(r"[1-9][0-9,]*\s*円", in_txt) and not _MEAS_UNIT_IN_SENT_RE.search(in_txt) and not _ALL_CAP_QTY_SCRUB_RE.search(in_txt):
                        _eval_unquant_qual_seg(in_txt, cur_kinds or {"price", "cap"}, allow_neutral=True)
                if has_yen:
                    m_pred_p = re.search(r"[1-9][0-9,]*\s*円(?:\s*[（(][^）)]{1,16}[)）])?\s*(?:は|とは)\s*(.+)$", cl)
                    if m_pred_p and not re.search(r"[1-9][0-9,]*\s*円", m_pred_p.group(1)):
                        _eval_unquant_qual_seg(m_pred_p.group(1), {"price"}, allow_neutral=True)
                if has_meas:
                    m_pred_c = re.search(
                        r"(?<![0-9.,，．万千百十億])(?:[1-9][0-9]*(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包)(?![A-Za-z])(?:\s*[（(][^）)]{1,16}[)）])?\s*(?:は|とは)\s*(.+)$",
                        cl,
                        re.I,
                    )
                    if m_pred_c and not _MEAS_UNIT_IN_SENT_RE.search(m_pred_c.group(1)) and not _ALL_CAP_QTY_SCRUB_RE.search(m_pred_c.group(1)):
                        _eval_unquant_qual_seg(m_pred_c.group(1), {"cap"}, allow_neutral=True)
            else:
                for mp_in2 in re.finditer(r"[（(【［\[「『〈《]([^）)】］\]」』〉》]{1,64})[）)】］\]」』〉》]", cl):
                    in_txt2 = mp_in2.group(1).strip()
                    if not re.fullmatch(r"(?:税込|税込み|送料無料|送料込み)", in_txt2):
                        for p_sub2 in re.split(_CLAUSE_PUNCT_SPLIT_PAT, in_txt2):
                            if p_sub2.strip():
                                for adv_in in _split_inline_adversative_clauses(p_sub2.strip()):
                                    _eval_unquant_qual_seg(adv_in, None, allow_neutral=True)
                if is_forward_topic_frag:
                    continue
                cl_u_no_brk = re.sub(r"[（(【［\[「『〈《][^）)】］\]」』〉》]{1,64}[）)】］\]」』〉》]", " ", cl_u).strip()
                for adv_cl in _split_inline_adversative_clauses(cl_u_no_brk or cl_u):
                    _eval_unquant_qual_seg(adv_cl, None, allow_neutral=True)
    return p_inv, c_inv


def _collect_target_scope_body_sents(
    body_text: str,
    target_is_refill: bool,
    target_is_trial: bool,
    target_is_large: bool,
    target_is_multiset: bool,
    target_cat_terms: list[str],
    target_cat_rx: re.Pattern[str] | None,
    foreign_cat_rx: re.Pattern[str] | None,
) -> list[str]:
    out_sents: list[str] = []
    in_non_t = False
    pre_body = _preprocess_multiline_spec_body(body_text)
    for st in _rejoin_incomplete_retraction_sents([s.strip() for s in re.split(r"[。！？!?\n\r]+", pre_body) if s.strip()]):
        if not st:
            continue
        sc_h, rem_h = _classify_section_heading_scope(
            st,
            target_is_refill,
            target_is_trial,
            target_is_large,
            target_is_multiset,
            target_cat_terms,
            target_cat_rx,
            foreign_cat_rx,
        )
        if sc_h == "non_target":
            in_non_t = True
            continue
        if sc_h == "target":
            in_non_t = False
            if rem_h:
                out_sents.append(rem_h)
            continue
        if in_non_t:
            if _sentence_resets_to_target_product(st, target_is_refill, target_cat_terms):
                in_non_t = False
                out_sents.append(st)
            continue
        out_sents.append(st)
    return out_sents


def scrub_text_for_product_capacity(eff_text: str, has_title_head: bool = True, title_ctx: str = "") -> str:
    if has_title_head:
        lines = (eff_text or "").split("\n")
        head = lines[0] if lines else ""
        body = "\n".join(lines[1:]) if len(lines) > 1 else ""
    else:
        head = ""
        body = eff_text or ""
    eff_title = (title_ctx or head).strip()
    target_is_refill = bool(REFILL_VARIANT_WORD_RE.search(eff_title)) or _evidence_identifies_target_as_refill(body)
    target_is_trial = bool(TRIAL_VARIANT_WORD_RE.search(eff_title))
    target_is_large = bool(LARGE_VARIANT_WORD_RE.search(eff_title))
    target_is_multiset = bool(MULTISET_VARIANT_TITLE_RE.search(f"{eff_title} {head}"))
    target_cat_terms, target_cat_rx, foreign_cat_rx = _resolve_product_category_owner_rxs(eff_title)

    def _scrub_head_str(h_str: str) -> str:
        if not h_str.strip():
            return ""
        hj = _strip_malformed_sep_cap(_norm_cap_numeric_str(h_str))
        hj = NON_PRODUCT_QTY_SPAN_RE.sub(" ", hj)
        if PACKAGING_CLAUSE_RE.search(hj) and not re.search(r"内容量|正味量|正味重量|内容重量|定格容量|実質容量|満水容量|実用容量", hj):
            hj = re.sub(r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])", " ", hj, flags=re.I)
        if COOKING_INGR_CLAUSE_RE.search(hj) and not re.search(r"内容量|容量|正味量|正味重量|内容重量", hj):
            hj = re.sub(r"[0-9]+(?:\.[0-9]+)?\s*(?:ml|mL|L|cc|mg|g)(?![A-Za-z])", " ", hj, flags=re.I)
        return re.sub(r"1[日回]\s*[0-9]+\s*(?:粒|包|袋|枚|滴|回)", " ", hj)

    target_scope_sents = _collect_target_scope_body_sents(
        body,
        target_is_refill,
        target_is_trial,
        target_is_large,
        target_is_multiset,
        target_cat_terms,
        target_cat_rx,
        foreign_cat_rx,
    )
    _, cap_post_invalidated = _check_target_section_spec_invalidated(
        target_scope_sents,
        target_is_refill,
        target_is_trial,
        target_is_large,
        target_is_multiset,
    )
    if cap_post_invalidated:
        return _scrub_head_str(head) if has_title_head else ""

    kept_body_sents: list[str] = []
    for st in target_scope_sents:
        st_num_n = _norm_cap_numeric_str(st)
        if NON_TARGET_REFERENT_RE.search(st) or META_IGNORANCE_RE.search(st):
            continue
        if re.search(
            r"(?:容量|内容量|正味量|重さ|重量|長さ|サイズ)[^。、，！？!?\n]{0,18}(?:予定|見込み|想定|概算|試算|目安|仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用|未定|未確定|調整中|検討中|不明|変更|訂正|改定|間違い|誤り|嘘|ウソ)|"
            r"(?:仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用)[^。、，！？!?\n]{0,12}(?:容量|内容量|正味量|重さ|重量|長さ|サイズ)|"
            r"(?:去年|昨年|一昨年|おととし|当時|以前|昔|過去|旧製品|旧商品|旧モデル|旧仕様|従来品|リニューアル前|改定前|変更前)の?(?:容量|内容量|正味量|重さ|重量|長さ|サイズ|仕様)|"
            r"(?:とは(?:言え|いえ|断言|言い切)|という保証は?(?:ない|ありません)|と聞い.{0,14}(?:違|異な)|と書いてあっただけ)",
            st_num_n,
        ):
            continue
        kept_body_sents.append(st)

    def _strip_non_target_parens(txt_p: str) -> str:
        def _repl_p(m_p: re.Match[str]) -> str:
            inner = m_p.group(1)
            if not _ALL_CAP_QTY_SCRUB_RE.search(inner):
                return m_p.group(0)
            if re.search(
                r"梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|"
                r"空き?瓶|空き?容器|空き?ボトル|空き?缶|空き?箱|(?:容器|ボトル|瓶|缶|箱|ケース)(?:のみ|単体|込み|込)|"
                r"サンプル|試供品|テスター|おまけ|特典|ノベルティ|別売|付属|同梱|参考|他社|従来|旧(?:品|商品|モデル)|"
                r"(?:1|一)(?:個|粒|枚|包|回|食|日|杯)|栄養成分|あたり|当たり|につき",
                inner,
            ):
                return " "
            if not target_is_refill and REFILL_VARIANT_WORD_RE.search(inner):
                return " "
            if not target_is_trial and TRIAL_VARIANT_WORD_RE.search(inner):
                return " "
            if not target_is_large and LARGE_VARIANT_WORD_RE.search(inner):
                return " "
            if foreign_cat_rx is not None and foreign_cat_rx.search(inner) and not (target_cat_rx is not None and target_cat_rx.search(inner)):
                return " "
            return m_p.group(0)

        return re.sub(r"[（(]([^）)]{1,60})[)）]", _repl_p, txt_p)

    cleaned_sents: list[str] = []
    if has_title_head and head.strip():
        cleaned_sents.append(_scrub_head_str(head))

    for sent_raw in kept_body_sents:
        sj = _strip_malformed_sep_cap(_norm_cap_numeric_str(sent_raw))
        sj = _strip_non_target_parens(sj)
        sj = NON_PRODUCT_QTY_SPAN_RE.sub(" ", sj)
        if PACKAGING_CLAUSE_RE.search(sj) and not re.search(r"内容量|正味量|正味重量|内容重量|定格容量|実質容量|満水容量|実用容量", sj):
            sj = re.sub(r"[0-9]+(?:\.[0-9]+)?\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])", " ", sj, flags=re.I)
        sub_out: list[str] = []
        inherited_non_target = False
        for cl in re.split(r"[、，／/]+", sj):
            cl_s = cl.strip()
            if not cl_s:
                continue
            has_qty = bool(_ALL_CAP_QTY_SCRUB_RE.search(cl_s))
            is_non_t = _clause_is_non_target_cap_owner(
                cl_s,
                target_is_refill,
                target_is_trial,
                target_is_large,
                target_is_multiset,
                target_cat_rx,
                foreign_cat_rx,
            )
            is_exp_t = _clause_is_explicit_target_cap_owner(cl_s, target_is_refill, target_cat_rx)
            if is_exp_t and not is_non_t:
                inherited_non_target = False
            if is_non_t or (inherited_non_target and not is_exp_t):
                if not has_qty and re.search(r"(?:は|については|に関しては|の場合(?:は)?|では|なら|だと)\s*$", cl_s):
                    inherited_non_target = True
                elif has_qty:
                    inherited_non_target = False
                continue
            if COOKING_INGR_CLAUSE_RE.search(cl_s) and not re.search(r"内容量|容量|正味量|正味重量|内容重量", cl_s):
                cl_s = re.sub(r"[0-9]+(?:\.[0-9]+)?\s*(?:ml|mL|L|cc|mg|g)(?![A-Za-z])", " ", cl_s, flags=re.I)
            sub_out.append(cl_s)
        if sub_out:
            cleaned_sents.append(" 、 ".join(sub_out))

    return re.sub(r"1[日回]\s*[0-9]+\s*(?:粒|包|袋|枚|滴|回)", " ", " 。 ".join(cleaned_sents))


_CAP_DIM_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("mah", re.compile(r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋万千百十億])([1-9][0-9]{2,5}\s*(?:mAh|mah|MAH))(?![A-Za-z])")),
    ("vol_wt", re.compile(r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋万千百十億])((?:[1-9][0-9]{0,4}(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:ml|mL|ML|kg|mg|g|L))(?![A-Za-z])")),
    (
        "cnt",
        re.compile(
            r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋万千百十億])([1-9][0-9]{0,3}\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット)|"
            r"(?:[5-9]|[1-9][0-9]{1,3})\s*(?:粒|包)|"
            r"(?<=(?:内容量|正味量)[はが:：\s])[1-9]\s*(?:粒|包))"
        ),
    ),
    ("len", re.compile(r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\-－−±+＋万千百十億])((?:[1-9][0-9]{0,2}(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:cm|センチ)|(?:[1-9](?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:メートル|m))(?![A-Za-z])")),
)


def extract_target_product_capacity(
    eff_text: str,
    has_title_head: bool = True,
    title_ctx: str = "",
) -> tuple[str, bool, str]:
    """
    Entity-owner-aware capacity resolver across 4 physical dimensions (mah, vol_wt, cnt, len) and 5 priority tiers.
    Returns (cap_disp, has_title_body_conflict, head_only_cap_disp).
    Fails closed per dimension when 2+ competing values share the winning tier or when title and body contradict.
    """
    if has_title_head:
        lines = (eff_text or "").split("\n")
        head_raw = lines[0] if lines else ""
        body_raw = "\n".join(lines[1:]) if len(lines) > 1 else ""
    else:
        head_raw = ""
        body_raw = eff_text or ""
    eff_title = (title_ctx or head_raw).strip()
    target_is_refill = bool(REFILL_VARIANT_WORD_RE.search(eff_title)) or _evidence_identifies_target_as_refill(body_raw)
    target_is_trial = bool(TRIAL_VARIANT_WORD_RE.search(eff_title))
    target_is_large = bool(LARGE_VARIANT_WORD_RE.search(eff_title))
    target_is_multiset = bool(MULTISET_VARIANT_TITLE_RE.search(f"{eff_title} {head_raw}"))
    target_cat_terms_c, target_cat_rx, foreign_cat_rx_c = _resolve_product_category_owner_rxs(eff_title)

    head_has_malformed_cap = bool(
        has_title_head
        and head_raw.strip()
        and _has_malformed_sep_cap(_norm_cap_numeric_str(_preprocess_multiline_spec_body(head_raw)))
    )
    head_clean = scrub_text_for_product_capacity(head_raw, has_title_head=True, title_ctx=eff_title) if (has_title_head and head_raw.strip()) else ""
    body_clean = scrub_text_for_product_capacity(body_raw, has_title_head=False, title_ctx=eff_title) if body_raw.strip() else ""
    target_body_scope_c = _collect_target_scope_body_sents(
        body_raw,
        target_is_refill,
        target_is_trial,
        target_is_large,
        target_is_multiset,
        target_cat_terms_c,
        target_cat_rx,
        foreign_cat_rx_c,
    )

    def _sent_has_target_malformed_cap(s_b: str) -> bool:
        s_bn = _norm_cap_numeric_str(s_b)
        if not _has_malformed_sep_cap(s_bn):
            return False
        if NON_TARGET_REFERENT_RE.search(s_b) or META_IGNORANCE_RE.search(s_b):
            return False
        for cl_m in re.split(r"[、，]+", s_bn):
            cl_ms = cl_m.strip()
            if not cl_ms or not _has_malformed_sep_cap(cl_ms):
                continue
            cl_probe = re.sub(r"[0-9][0-9,，.]*", "919", cl_ms)
            if _clause_is_non_target_cap_owner(
                cl_probe,
                target_is_refill,
                target_is_trial,
                target_is_large,
                target_is_multiset,
                target_cat_rx,
                foreign_cat_rx_c,
            ):
                continue
            if PACKAGING_CLAUSE_RE.search(cl_ms) and not re.search(r"内容量|正味量|正味重量|内容重量|定格容量|実質容量|満水容量|実用容量", cl_ms):
                continue
            if COOKING_INGR_CLAUSE_RE.search(cl_ms) and not re.search(r"内容量|容量|正味量|正味重量|内容重量", cl_ms):
                continue
            if "919" not in NON_PRODUCT_QTY_SPAN_RE.sub(" ", cl_probe):
                continue
            return True
        return False

    body_has_malformed_cap = any(_sent_has_target_malformed_cap(s_b) for s_b in target_body_scope_c)
    _, body_invalidates_head_cap = _check_target_section_spec_invalidated(
        target_body_scope_c,
        target_is_refill,
        target_is_trial,
        target_is_large,
        target_is_multiset,
    )
    body_has_own_meas = any(
        _MEAS_UNIT_IN_SENT_RE.search(_norm_cap_numeric_str(s_b))
        or _ALL_CAP_QTY_SCRUB_RE.search(_norm_cap_numeric_str(s_b))
        for s_b in target_body_scope_c
    )

    body_clauses = [c.strip() for c in re.split(r"[。！？!?、，／/\n\r]+", body_clean) if c.strip()]

    valid_cap_direct_suffix_re = re.compile(
        r"^\s*"
        r"(?:入り?|ボトル|容器|缶|ジャー|チューブ|パウチ|パック|箱|袋|タイプ|サイズ|仕様|モデル)?"
        r"(?:\s*[（(]\s*(?:[^\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+/／×✕✖÷\-－−()（）]{1,22}(?:付き|つき|付属|同梱|入り|仕様|タイプ|ボトル|容器))?\s*[)）])?"
        r"(?:[\s　・|｜]+"
        r"(?:税込(?:み)?\s*[1-9][0-9,]*\s*円|[1-9][0-9,]*\s*円(?:\s*[（(]\s*税込(?:み)?\s*[)）])?|送料(?:無料|込み)"
        r"|(?:[1-9][0-9]{0,4}(?:\.[0-9]+)?|0\.[0-9]+)\s*(?:mAh|Wh|W|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])"
        r"|[^\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+/／×✕✖÷\-－−]{1,18}(?:付き|つき|付属|同梱))"
        r")*"
        r"\s*(?:入り?(?:です|でございます|になります|となります)?|(?:と|に)?\s*(?:なります|なっております|なっています)|です|でございます|だ|である)?"
        r"\s*$"
    )
    cap_uninterpreted_word_re = re.compile(
        r"半|倍|割|パー|ぱー|分|一部|残り|うち|内|相当|換算|折半|山分け|等分|小分け|"
        r"わっ|わり|わる|割っ|割り|割る|除し|除す|掛け|かけ|乗じ|足し|たし|加え|くわえ|引い|差し引|減ら|へら|増や|ふや|薄め|希釈|"
        r"未満|以下|以内|以上|前後|程度|ほど|くらい|ぐらい|弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|足らず|たらず|"
        r"ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|だいたい|大体|ざっと|わずか|たった|"
        r"最大|最小|最低|最高|上限|下限|平均|合計|総量|総重量|総容量|総計|全部で|合わせて|"
        r"目安|予定|見込み|想定|概算|試算|仮(?![に眠装面名説釈])|暫定|ダミー|参考|旧|従来|他社|別売|おまけ|特典|サンプル|試供品|お試し|トライアル|詰め替え|詰替|レフィル|リフィル|"
        r"価格|値段|金額|料金|値|額|量|数|もの|ぶん"
    )
    num_or_op_any_re = re.compile(
        r"[0-9０-９一二三四五六七八九十百千万億兆零〇\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉/／⁄∕÷⧸╱⟋➗×✕✖＊\*+＋\-－−±%％‰‱]"
    )

    target_cat_alt_c = "|".join(re.escape(tc) for tc in target_cat_terms_c) if target_cat_terms_c else ""
    cap_subj_core_pat = (
        r"本品|当商品|この商品|本製品|これ|こちら|(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|タイプ|パック|パウチ)?"
        if target_is_refill
        else r"本品|当商品|この商品|本製品|これ|こちら|現品|通常(?:品|サイズ|タイプ)|標準(?:品|サイズ)|レギュラー(?:品|サイズ)|本体(?:ボトル|容器)?|ボトル|容器|パウチ|パック|チューブ|ジャー|缶|袋|箱"
    )
    if target_cat_alt_c:
        cap_subj_core_pat = rf"{cap_subj_core_pat}|(?:本|当|この)?(?:{target_cat_alt_c})(?:本体)?"
    valid_cap_body_prefix_re = re.compile(
        rf"^\s*"
        rf"(?:(?:{cap_subj_core_pat})\s*(?:の|[はがも:：＝=])?\s*)?"
        rf"(?:(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|実容量|有効容量|使用可能量|バッテリー容量|液量|中身|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|コード長|ケーブル長|枚数|個数|粒数|包数|入数|入り数|NET|Net|net|ビタミン[A-Za-zＡ-Ｚ]+|ナイアシンアミド|レチノール|ヒアルロン酸|コラーゲン|セラミド|鉄分|葉酸|亜鉛|カルシウム|マグネシウム|ルテイン|GABA|ギャバ)\s*(?:[はがも:：＝=]\s*)?)?"
        rf"(?:(?:たっぷり|しっかり|うれしい|嬉しい|使いやすい|持ち運びやすい|コンパクトな?|スリムな?|軽量|大容量)\s*)?"
        rf"\s*$"
    )

    def _is_valid_confirmed_cap_clause_ctx(cl_s: str, m_st: int, m_en: int, is_hd: bool) -> bool:
        pref_r = cl_s[:m_st]
        suff_r = cl_s[m_en:]
        pref_m, _ = _mask_verified_id_tokens(pref_r)
        pref_m = re.sub(r"[\ue100-\ue8ff]", " ", pref_m)
        if is_hd:
            if re.search(
                rf"(?:(?:約|およそ|ほぼ|大体|だいたい|最大|最小|最低|最高|上限|下限|平均|合計|総量|総計|全部で|ちょうど|きっちり|{_PRE_TRANSFORM_STATE_PAT})|"
                r"(?:半分|半量|半額|倍|割|パー|ぱー|[%％‰‱]|分の|等分|折半|わっ|割っ|除し|掛け|かけ|乗じ|足し|たし|加え|くわえ|引い|差し引|減ら|へら|増や|ふや)[^\s]{0,6})\s*$",
                pref_m,
            ):
                return False
            if re.search(
                r"^\s*(?:(?:の|のうち|の内|に対する|に対して)\s*(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった)?\s*(?:半|倍|割|パー|ぱー|[0-9０-９一二三四五六七八九十百千万億兆零〇\u00bc-\u00be\u2150-\u215f]|一部|残り|うち|内)|"
                r"のうち|の内|に対する|に対して|を|から|より|未満|以下|以内|以上|超|前後|程度|ほど|くらい|ぐらい|弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|足らず|たらず|相当|換算|折半|等分|[×✕✖＊\*÷∕⁄+＋\-－−±%％‰‱])",
                suff_r,
            ):
                return False
            return True
        pref_rem = re.sub(
            r"税込(?:み)?\s*[1-9][0-9,]*\s*円|[1-9][0-9,]*\s*円(?:\s*[（(]\s*税込(?:み)?\s*[)）])?|"
            r"(?<![0-9.,])[1一]\s*(?:袋|箱|缶|ボトル|本|パック|容器|セット)\s*(?:に(?:つき|あたり)?|あたり|当たり)|"
            r"(?:[1-9][0-9]{0,4}(?:\.[0-9]+)?|0\.[0-9]+)\s*(?:mAh|Wh|W|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])(?=[\s　・|｜]+)|"
            r"(?<=[A-Za-z])\-(?=[A-Za-z])",
            " ",
            pref_m,
        )
        pref_rem_clean = re.sub(r"^[,，・|｜/／:：＝=\s　]+|[\s　・|｜]+$", "", pref_rem)
        if num_or_op_any_re.search(pref_rem_clean) or not valid_cap_body_prefix_re.fullmatch(pref_rem_clean):
            return False
        if valid_cap_direct_suffix_re.fullmatch(suff_r):
            return True
        m_att = re.fullmatch(
            r"\s*の\s*(.+?)\s*(?:(?:と|に)?\s*(?:なります|なっております|なっています)|です|でございます|だ|である)?\s*",
            suff_r,
        )
        if m_att:
            np = re.sub(
                r"100\s*(?:[%％]|パーセント|ﾊﾟｰｾﾝﾄ|percent|PERCENT)\s*(天然|由来|純粋|原液|国産|植物|オーガニック|果汁)",
                r"\1",
                m_att.group(1),
            ).strip()
            np_m, _ = _mask_verified_id_tokens(np)
            np_m = re.sub(r"[\ue100-\ue8ff]|(?<=[A-Za-z])\-(?=[A-Za-z])", "", np_m)
            if 1 <= len(np_m) <= 28 and not num_or_op_any_re.search(np_m) and not re.search(r"[()（）]", np_m) and not cap_uninterpreted_word_re.search(np_m):
                return True
        return False

    resolved_tokens: list[str] = []
    head_only_tokens: list[str] = []
    has_conflict = False

    for dim_name, dim_rx in _CAP_DIM_PATTERNS:
        head_map: dict[str, str] = {}
        if head_clean:
            for mh in dim_rx.finditer(head_clean):
                if not _is_valid_confirmed_cap_clause_ctx(head_clean, mh.start(), mh.end(), True):
                    head_has_malformed_cap = True
                    continue
                surf_h = re.sub(r"\s+", "", mh.group(1).strip())
                ck_h = _canonical_cap_compare_key(surf_h)
                if ck_h not in head_map:
                    head_map[ck_h] = surf_h
        if len(head_map) == 1:
            head_only_tokens.append(next(iter(head_map.values())))

        tier_maps: dict[int, dict[str, str]] = {1: {}, 2: {}, 3: {}, 4: {}}
        dim_uninterpreted_net_veto = False
        for cl in body_clauses:
            matches_cl = list(dim_rx.finditer(cl))
            if not matches_cl:
                continue
            is_exp_t = _clause_is_explicit_target_cap_owner(cl, target_is_refill, target_cat_rx)
            has_net_kw = bool(
                re.search(r"内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|実容量|有効容量|使用可能量|液量|中身", cl)
                or (dim_name == "len" and re.search(r"長さ\s*(?:[はがも:：＝=]\s*)?[0-9]", cl))
            )
            tier_idx = 1 if (is_exp_t and has_net_kw) else (2 if is_exp_t else (3 if has_net_kw else 4))
            accepted_in_cl = 0
            for mc in matches_cl:
                if not _is_valid_confirmed_cap_clause_ctx(cl, mc.start(), mc.end(), False):
                    continue
                accepted_in_cl += 1
                surf_b = re.sub(r"\s+", "", mc.group(1).strip())
                ck_b = _canonical_cap_compare_key(surf_b)
                if ck_b not in tier_maps[tier_idx]:
                    tier_maps[tier_idx][ck_b] = surf_b
            if accepted_in_cl == 0 and has_net_kw:
                dim_uninterpreted_net_veto = True

        if dim_uninterpreted_net_veto:
            if len(head_map) > 0:
                has_conflict = True
            continue

        exp_body_map: dict[str, str] = {**tier_maps[2], **tier_maps[1]}
        imp_body_map: dict[str, str] = {**tier_maps[4], **tier_maps[3]}
        if exp_body_map:
            for k3, v3 in tier_maps[3].items():
                if k3 not in exp_body_map:
                    exp_body_map[k3] = v3
            best_body_map = exp_body_map
        else:
            best_body_map = imp_body_map

        if len(head_map) > 1:
            has_conflict = True
            continue
        if len(head_map) == 1:
            hk, h_surf = next(iter(head_map.items()))
            if len(best_body_map) == 1:
                bk = next(iter(best_body_map.keys()))
                if hk != bk:
                    has_conflict = True
                    continue
                resolved_tokens.append(h_surf)
            elif len(best_body_map) > 1:
                has_conflict = True
                continue
            else:
                if body_invalidates_head_cap or body_has_malformed_cap:
                    has_conflict = True
                    continue
                resolved_tokens.append(h_surf)
        else:
            if head_has_malformed_cap and best_body_map:
                has_conflict = True
                continue
            if len(best_body_map) == 1:
                resolved_tokens.append(next(iter(best_body_map.values())))

    cap_disp = " / ".join(dict.fromkeys(resolved_tokens)) if (resolved_tokens and not has_conflict) else "未確認"
    head_only_disp = " / ".join(dict.fromkeys(head_only_tokens)) if head_only_tokens else "未確認"
    return cap_disp, has_conflict, head_only_disp


PRICE_COMPETING_TIER_OR_TEMPORAL_VETO_RE = re.compile(
    r"(?:初回|1回目|一回目|(?:2|二)回目以降|次回以降|定期(?:便|購入|コース|割|価格)?|サブスク|頒布会|"
    r"お試し価格|トライアル価格|会員(?:限定)?価格|特別価格|特価|セール(?:価格|時)?|タイムセール|キャンペーン価格|"
    r"期間限定(?:価格)?|割引後|クーポン(?:適用|利用|使用)(?:後|で|時)?|まとめ(?:買い|割)|セット(?:価格|割)|予価)"
    r"\s*(?:[はがもで、，:：＝=\s])*(?:税込(?:み)?\s*|税抜(?:き)?\s*|約\s*|およそ\s*)?[1-9][0-9,]*\s*円|"
    r"(?:現在|今だけ|今なら|本日限り|今日だけ|期間限定で?)\s*(?:の?(?:販売価格|価格|お値段|値段))?"
    r"\s*(?:[はがも:：＝=]\s*)?(?:税込(?:み)?\s*|税抜(?:き)?\s*)?[1-9][0-9,]*\s*円|"
    r"[1-9][0-9,]*\s*円?\s*(?:〜|~|～|から|\-|－)\s*(?:税込(?:み)?\s*|税抜(?:き)?\s*)?[1-9][0-9,]*\s*円"
)

PRICE_CLAUSE_NON_SELLING_TOPIC_RE = re.compile(
    r"[一-龠]{1,6}(?:費|料(?!理)|賃|税(?![込抜]))|"
    r"(?:箱|袋|紙袋|包装|ラッピング|ギフト|オプション|名入れ|刻印|裾上げ)代|"
    r"送料(?!無料|込み)|配送|配達|郵送|発送|返送|返品|返金|交換|修理|設置|工事|組立|保証|補償|保険|キャンセル|解約|違約|"
    r"手数料|代引|決済|振込|後払い|クール|冷凍便|冷蔵便|宅配|宅急便|郵便|定形|メール便|ネコポス|ゆうパック|ゆうパケット|レターパック|クリックポスト|速達|書留|"
    r"北海道|沖縄|離島|一部地域|全国一律|別途|追加|加算|"
    r"単価|あたり|当たり|につき|換算|日額|月額|年額|週額|分割|頭金|手付金?|内金|申込金|予約金|保証金|デポジット|入会金|初期費用|自己負担|実質負担|下取り?|買取|査定|"
    r"卸値|卸売|仕入れ?|原価|下代|上代|建値|業者|業務用|社割|社員価格|モニター価格|早割|クラファン|免税|他店|他店舗|別店舗|他サイト|別サイト|海外(?!(?:製|産|ブランド|コスメ|人気))|現地|転売|フリマ|オークション|入札|落札|中古|アウトレット|訳あり|"
    r"メーカー希望小売|希望小売|参考価格|比較対照|比較対象|旧価格|従来価格|過去価格|改定前|変更前|値上げ前|値下げ前|"
    r"予定価格|想定価格|見込み価格|概算価格|目安価格|仮価格|仮の|暫定価格|暫定の|ダミー|テスト用|見本|一例|予価|最低価格|最高価格|最大価格|最小価格|平均価格|実質価格|税抜価格|税別価格|税抜|税別|"
    r"別売|おまけ|特典|ノベルティ|サンプル|試供品|テスター|専用(?:ポンプ|ボトル|ケース|ホルダー|スタンド|ポーチ|箱|袋|キャップ|フタ|スプーン|スパチュラ)|"
    r"他社|競合|従来品|旧(?:品|商品|モデル)|姉妹品|シリーズ品|別サイズ|サイズ違い"
)

PRICE_IMMEDIATE_BAD_SUFFIX_RE = re.compile(
    r"^\s*(?:の\s*(?:送料|配送料|郵送料|発送料|配送費|返送費|配達料|手数料|追加料金|クール便|冷凍便|冷蔵便|ラッピング|包装|箱代|袋代|割引|値引き|クーポン|ポイント|キャッシュバック|おまけ|特典|サンプル)|"
    r"[/／]\s*[0-9]*\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋|回|日|食|杯|人前)|"
    r"から(?!といって)|〜|~|～|まで(?!に)|以上|未満|以下|以内|超(?![え])|を?超え|に満た(?:ない|ず)|"
    r"前後|程度|ほど|くらい|ぐらい|弱|強|足らず|たらず|見当|目安|近く|台|前半|後半|スタート|"
    r"[とにがはもをで]?\s*(?:なる|する)?\s*(?:予定|見込み|見通し|想定|目安|概算|試算|見積(?:もり)?|希望|目標|検討|未定|仮)|"
    r"に?(?:なりそう|変更|訂正|改定)|"
    r"かも(?:しれ)?|と思われ|と予想|と想定|と試算|"
    r"OFF|オフ|引き|割引|値引き|値下げ|値上げ|クーポン|キャッシュバック|ポイント|還元|お得|相当|分(?!で)|加算|追加|"
    r"[×xX＊\*]\s*[0-9二三四五六七八九十]|"
    r"[＋\+]\s*(?:消費税|税(?![込]))|[（(]\s*[＋\+]?\s*(?:税抜|税抜き|税別|税別途|外税|消費税(?:別|抜(?:き)?)|税|送料別)\s*[)）]|税抜|税別|外税|"
    r"も(?:あります|ございます)|(?:では|じゃ)(?:ありません|ない|なく)|だった|でした|でしたら|だったら|であれば|なら)",
    re.I,
)


def scrub_text_for_selling_price(eff_text: str) -> str:
    return str(eff_text or "")


def extract_verified_selling_price(eff_text: str, title_ctx: str = "") -> str:
    """
    Fail-Closed Positive Selling-Price Attribution:
    Never adopts unanchored '〇〇円'. Requires an affirmative target-product selling-price anchor
    (Tier 1: 販売価格/当店価格/商品価格/本体価格/税込価格, Tier 2: 通常価格/定価/価格/お値段/値段,
    Tier 3: standalone/target-subject 税込〇〇円 or 〇〇円（税込）) with strict prefix/owner verification
    and zero competing subscription, temporal-sale, range, fee, accessory, or non-target variant prices.
    """
    lines = str(eff_text or "").split("\n")
    head_raw = lines[0] if lines else ""
    body_raw = "\n".join(lines[1:]) if len(lines) > 1 else ""
    eff_title = (title_ctx or head_raw).strip()
    target_is_refill = bool(REFILL_VARIANT_WORD_RE.search(eff_title)) or _evidence_identifies_target_as_refill(body_raw)
    target_is_trial = bool(TRIAL_VARIANT_WORD_RE.search(eff_title))
    target_is_large = bool(LARGE_VARIANT_WORD_RE.search(eff_title))
    target_is_multiset = bool(MULTISET_VARIANT_TITLE_RE.search(f"{eff_title} {head_raw}"))
    target_cat_terms, target_cat_rx, foreign_cat_rx = _resolve_product_category_owner_rxs(eff_title)

    def _norm_price_str(s_p: str) -> str:
        out_p = _norm_cap_numeric_str(s_p)
        out_p = re.sub(
            r"(?<![0-9.,，．])([1-9])\s*百\s*([0-9]{2})\s*円",
            lambda m_b: f"{int(m_b.group(1)) * 100 + int(m_b.group(2))}円",
            out_p,
        )
        out_p = re.sub(
            r"(?<![0-9.,，．])((?:[1-9](?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*))\s*百\s*円",
            lambda m_b: f"{_shift_exact_decimal_str(m_b.group(1), 2, '', '円')}円",
            out_p,
        )
        out_p = re.sub(
            r"(?<![0-9.,，．])([1-9])\s*千\s*([0-9]{3})\s*円",
            lambda m_k: f"{int(m_k.group(1)) * 1000 + int(m_k.group(2))}円",
            out_p,
        )
        out_p = re.sub(
            r"(?<![0-9.,，．])((?:[1-9](?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*))\s*千\s*円",
            lambda m_k: f"{_shift_exact_decimal_str(m_k.group(1), 3, '', '円')}円",
            out_p,
        )
        out_p = re.sub(
            r"(?<![0-9.,，．])([1-9][0-9]?)\s*万\s*([0-9]{1,4}|[1-9],[0-9]{3})\s*円",
            lambda m_w: f"{int(m_w.group(1)) * 10000 + int(m_w.group(2).replace(',', ''))}円",
            out_p,
        )
        out_p = re.sub(
            r"(?<![0-9.,，．])((?:[1-9][0-9]?(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*))\s*万\s*円",
            lambda m_w: f"{_shift_exact_decimal_str(m_w.group(1), 4, '', '円')}円",
            out_p,
        )
        out_p = re.sub(r"[0-9.,，]*[万千百]\s*[0-9][0-9.,，]*\s*円", "0,00円", out_p)
        # Normalize '本体価格1,800円（税込1,980円）' / '税抜1,800円（税込1,980円）' to tax-inclusive price
        out_p = re.sub(
            r"(?:本体価格|税抜(?:き)?(?:価格)?)\s*(?:[はが:：＝=]\s*)?[1-9][0-9,]*\s*円\s*[（(]\s*税込(?:み)?\s*([1-9][0-9,]*)\s*円\s*[)）]",
            r"販売価格: 税込\1円",
            out_p,
        )
        out_p = re.sub(
            r"([1-9][0-9,]*)\s*円\s*[（(]\s*税込(?:み)?\s*([1-9][0-9,]*)\s*円\s*[)）]",
            r"税込\2円",
            out_p,
        )
        return out_p

    target_price_scope_sents = _collect_target_scope_body_sents(
        body_raw,
        target_is_refill,
        target_is_trial,
        target_is_large,
        target_is_multiset,
        target_cat_terms,
        target_cat_rx,
        foreign_cat_rx,
    )
    norm_price_scope_sents = [_norm_price_str(s_p) for s_p in target_price_scope_sents]
    price_post_invalidated, _ = _check_target_section_spec_invalidated(
        norm_price_scope_sents,
        target_is_refill,
        target_is_trial,
        target_is_large,
        target_is_multiset,
    )
    if price_post_invalidated:
        return "未確認（本文使用禁止）"

    kept_sents: list[tuple[bool, str]] = []
    if head_raw.strip():
        h_pr_n = _strip_malformed_sep_yen(_norm_price_str(head_raw.strip()))
        kept_sents.append((True, h_pr_n))

    for st in target_price_scope_sents:
        if _is_pure_truth_assurance_sentence(st):
            continue
        if NON_TARGET_REFERENT_RE.search(st) or META_IGNORANCE_RE.search(st):
            continue
        st_n = _norm_price_str(st)
        if PRICE_COMPETING_TIER_OR_TEMPORAL_VETO_RE.search(st_n):
            return "未確認（本文使用禁止）"
        if re.search(
            r"(?:価格|値段|料金|金額|円)[^。、，！？!?\n]{0,18}(?:予定|見込み|見通し|想定|概算|試算|目安|仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用|変更|訂正|改定|値上げ|値下げ|間違い|誤り|未定|未確定|調整中|検討中|不明|でした|だった)|"
            r"(?:仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用)[^。、，！？!?\n]{0,12}(?:販売価格|価格|値段|料金|金額)|"
            r"(?:去年|昨年|一昨年|おととし|先月|先週|当時|以前|昔|過去|旧|従来|改定前|変更前|値上げ前|値下げ前|発売(?:時|当初)|[0-9]{1,4}年(?:前|時点|当時)|来月|来年|次回|今後)[^。！？!?\n]{0,14}(?:販売価格|価格|値段|料金|金額|[1-9][0-9,]*\s*円)",
            st_n,
        ):
            return "未確認（本文使用禁止）"
        kept_sents.append((False, st_n))

    def _strip_price_parens(cl_p: str) -> str:
        # 1) Fail-closed parenthetical qualifier handling right after '〇〇円（...）': only tax-included / free-shipping / benign accessory inclusions keep the price!
        def _qual_after_yen(m_q: re.Match[str]) -> str:
            inner_q = m_q.group(2)
            if re.fullmatch(r"\s*(?:税込|税込み|内税)\s*", inner_q):
                return m_q.group(0)
            if re.fullmatch(
                r"\s*(?:送料(?:無料|込み)|[^\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+/／×✕✖÷\-－−()（）]{1,20}(?:付き|つき|付属|同梱))?\s*",
                inner_q,
            ) and not (
                PRICE_CLAUSE_NON_SELLING_TOPIC_RE.search(inner_q)
                or _PRICE_NON_RETAIL_STRUCT_RE.search(inner_q)
                or _PRICE_NOUN_DISQUAL_RE.search(inner_q)
                or _PRICE_ELIG_OR_UNIT_QUAL_RE.search(inner_q)
            ):
                return m_q.group(1)
            return "0,00円"

        out_c = re.sub(r"([1-9][0-9,]*(?:\.[0-9]+)?\s*円)\s*[（(]([^）)]{1,48})[)）]", _qual_after_yen, cl_p)
        # 2) Strip remaining non-tax parentheticals that contain yen amounts (e.g. '送料無料（沖縄・離島は税込600円）')
        out_c = re.sub(
            r"[（(](?!\s*(?:税込|税込み|税抜|税抜き)\s*[)）])([^）)]{1,60})[)）]",
            lambda m_r: " " if "円" in m_r.group(1) else m_r.group(0),
            out_c,
        )
        return out_c

    valid_confirmed_price_suffix_re = re.compile(
        r"^\s*"
        r"(?:[（(]\s*(?:税込|税込み|内税|送料無料|送料込み)?\s*[)）]\s*)*"
        r"(?:[\s　・|｜]+"
        r"(?:送料(?:無料|込み)"
        r"|(?:(?:内容量|容量)\s*[:：]?\s*)?(?:[1-9][0-9]{0,4}(?:\.[0-9]+)?|0\.[0-9]+)\s*(?:mAh|Wh|W|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])"
        r"|[^\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+/／×✕✖÷\-－−]{1,18}(?:付き|つき|付属|同梱))"
        r")*"
        r"\s*(?:(?:にて|で)\s*販売(?:中|しております|しています)?|(?:と|に)?\s*(?:なります|なっております|なっています)|です|でございます|だ|である)?"
        r"\s*$"
    )

    def _is_valid_confirmed_price_suffix(suff_raw: str) -> bool:
        if PRICE_IMMEDIATE_BAD_SUFFIX_RE.search(suff_raw):
            return False
        return bool(valid_confirmed_price_suffix_re.fullmatch(suff_raw))

    def _is_valid_target_price_prefix(pref_raw: str, is_head: bool) -> bool:
        pref = re.sub(r"^\s*(?:送料(?:無料|込み)[\s　・/／]*)+", "", pref_raw).strip()
        if not pref:
            return True
        if re.search(
            r"(?:約|およそ|大体|だいたい|ほぼ|ちょうど|きっちり|最大(?:で)?|最小(?:で)?|最低|最高|上限|下限|平均|実質|推定|想定|予定|見込み|概算|目安|仮|"
            r"(?:半|倍|割|パー|ぱー|[%％‰‱]|分の|等分|折半|わっ|割っ|除し|掛け|かけ|足し|たし|引い|差し引|減ら|へら|増や|ふや)[^\s]{0,6})\s*$",
            pref,
        ):
            return False
        if is_head:
            return not bool(
                PRICE_CLAUSE_NON_SELLING_TOPIC_RE.search(pref)
                or (not target_is_refill and REFILL_VARIANT_WORD_RE.search(pref))
                or (not target_is_trial and TRIAL_VARIANT_WORD_RE.search(pref))
            )
        if (
            PRICE_CLAUSE_NON_SELLING_TOPIC_RE.search(pref)
            or re.search(r"付属|同梱|セットの", pref)
            or (not target_is_refill and REFILL_VARIANT_WORD_RE.search(pref))
            or (target_is_refill and re.search(r"本体(?:ボトル|容器)", pref) and not REFILL_VARIANT_WORD_RE.search(pref))
            or (not target_is_trial and TRIAL_VARIANT_WORD_RE.search(pref))
            or (not target_is_large and LARGE_VARIANT_WORD_RE.search(pref))
            or (not target_is_multiset and MULTISET_VARIANT_TITLE_RE.search(pref))
            or (foreign_cat_rx is not None and foreign_cat_rx.search(pref + "は100円") and not (target_cat_rx is not None and target_cat_rx.search(pref + "は100円")))
        ):
            return False
        if target_is_refill and re.fullmatch(
            r"(?:本品|当商品|この商品|本製品|こちら|(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|パック|パウチ)?)\s*(?:の|[はがも])?",
            pref,
        ):
            return True
        if re.fullmatch(
            r"(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ)|標準サイズ|レギュラー(?:品|サイズ)|本体)\s*(?:の|[はがも])?",
            pref,
        ):
            return True
        for t_cat in target_cat_terms:
            if re.fullmatch(rf"(?:本|当|この)?{re.escape(t_cat)}\s*(?:の|[はがも])?", pref):
                return True
        return False

    yen_num_pat = r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\-－−±+＋万千百十億])([1-9][0-9]{0,2}(?:,[0-9]{3})+|[1-9][0-9]{2,5})(?:\.[0-9]{1,2})?"
    tier1_rx = re.compile(
        rf"(販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格)\s*(?:[はがも:：＝=]\s*)?(?:(税込(?:み)?)\s*)?{yen_num_pat}\s*円(\s*[（(]\s*(?:税込|税込み)\s*[)）])?"
    )
    tier2_rx = re.compile(
        rf"(?<!販売)(?<!当店)(?<!商品)(?<!本体)(?<!税込)(?<!税抜)(?<!税別)(?<!希望小売)(?<!参考)(?<!比較対照)(?<!比較対象)(?<!旧)(?<!従来)(?<!過去)(?<!予定)(?<!想定)(?<!見込み)(?<!見込)(?<!概算)(?<!目安)(?<!仮)(?<!最低)(?<!最高)(?<!最大)(?<!最小)(?<!平均)(?<!実質)(?<!初回)(?<!定期)(?<!会員)(?<!特別)(?<!セール)(?<!お試し)(通常価格|定価|価格|お値段|値段)\s*(?:[はがも:：＝=]\s*)?(?:(税込(?:み)?)\s*)?{yen_num_pat}\s*円(\s*[（(]\s*(?:税込|税込み)\s*[)）])?"
    )
    tier3_rx = re.compile(
        rf"(?:(税込(?:み)?)\s*{yen_num_pat}\s*円(\s*[（(]\s*(?:税込|税込み)\s*[)）])?|{yen_num_pat}\s*円(\s*[（(]\s*(?:税込|税込み)\s*[)）]))"
    )

    tier_hits: dict[int, dict[int, bool]] = {1: {}, 2: {}, 3: {}}

    def _record_hit(t_lv: int, val_i: int, has_tax_b: bool) -> None:
        if 100 <= val_i <= 300000:
            tier_hits[t_lv][val_i] = tier_hits[t_lv].get(val_i, False) or has_tax_b

    for is_head_s, sent_s in kept_sents:
        if not is_head_s and (PROHIBITION_SENT_RE.search(sent_s) or HEDGED_DENIAL_SENT_RE.search(sent_s)):
            continue
        sent_p = _strip_price_parens(sent_s)
        inherited_non_target_p = False
        for raw_cl in re.split(r"[、，／/]+", sent_p):
            cl = raw_cl.strip()
            if not cl:
                continue
            has_yen_in_cl = "円" in cl
            cl_has_bad_topic = bool(
                PRICE_CLAUSE_NON_SELLING_TOPIC_RE.search(cl)
                or re.search(r"^(?:付属|同梱|セットの)", cl)
                or (not target_is_refill and REFILL_VARIANT_WORD_RE.search(cl))
                or (not target_is_trial and TRIAL_VARIANT_WORD_RE.search(cl))
                or (not target_is_large and LARGE_VARIANT_WORD_RE.search(cl))
                or (foreign_cat_rx is not None and foreign_cat_rx.search(cl) and not (target_cat_rx is not None and target_cat_rx.search(cl)))
            )
            cl_resets_to_target = bool(re.match(r"^(?:本品|当商品|この商品|本製品)(?:の|[はがも])", cl))
            if cl_resets_to_target:
                inherited_non_target_p = False
            if inherited_non_target_p and not cl_resets_to_target:
                if has_yen_in_cl:
                    inherited_non_target_p = False
                continue
            if not has_yen_in_cl:
                if cl_has_bad_topic and re.search(r"(?:は|については|に関しては|の場合(?:は)?|では|なら|だと)\s*$", cl):
                    inherited_non_target_p = True
                continue
            if re.search(
                r"(?:[0-9.]+\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋|切|切れ|回|日|食|杯|人前|滴)\s*(?:あたり|当たり|につき|単価|換算))|"
                r"(?:(?:1|一)(?:個|粒|枚|包|切|切れ|回|日|食|杯|人前|滴)(?:の?(?:価格|値段|料金|単価|コスト))?)",
                cl,
            ):
                continue

            matched_in_clause = False
            for m1 in tier1_rx.finditer(cl):
                pref1 = cl[:m1.start()]
                suff1 = cl[m1.end():]
                if not _is_valid_target_price_prefix(pref1, is_head_s):
                    continue
                if not _is_valid_confirmed_price_suffix(suff1):
                    return "未確認（本文使用禁止）"
                v1 = int(m1.group(3).replace(",", ""))
                tax1 = ("税込" in (m1.group(1) or "")) or ("税込" in (m1.group(2) or "")) or ("税込" in (m1.group(4) or ""))
                _record_hit(1, v1, tax1)
                matched_in_clause = True
            if matched_in_clause:
                continue

            for m2 in tier2_rx.finditer(cl):
                pref2 = cl[:m2.start()]
                suff2 = cl[m2.end():]
                if not _is_valid_target_price_prefix(pref2, is_head_s):
                    continue
                if not _is_valid_confirmed_price_suffix(suff2):
                    return "未確認（本文使用禁止）"
                v2 = int(m2.group(3).replace(",", ""))
                tax2 = ("税込" in (m2.group(2) or "")) or ("税込" in (m2.group(4) or ""))
                _record_hit(2, v2, tax2)
                matched_in_clause = True
            if matched_in_clause:
                continue

            for m3 in tier3_rx.finditer(cl):
                pref3 = cl[:m3.start()]
                suff3 = cl[m3.end():]
                if not _is_valid_target_price_prefix(pref3, is_head_s) or not _is_valid_confirmed_price_suffix(suff3):
                    continue
                num_str3 = m3.group(2) or m3.group(4) or ""
                if not num_str3:
                    continue
                v3 = int(num_str3.replace(",", ""))
                _record_hit(3, v3, True)

    combined_all: dict[int, bool] = {}
    for t_lv in (1, 2, 3):
        for vk, tk in tier_hits[t_lv].items():
            combined_all[vk] = combined_all.get(vk, False) or tk
    if len(combined_all) == 1:
        v_win, tax_win = next(iter(combined_all.items()))
        return f"{v_win:,}円（税込）" if tax_win else f"{v_win:,}円"
    return "未確認（本文使用禁止）"


def extract_price_and_specs(text: str, ld_price: str = "", title_ctx: str = "") -> tuple[str, str, str]:
    """Decimal-safe positive-anchor selling price + entity-owner target capacity + technical output specs."""
    eff_text = strip_negated_correction_spans(text)
    price_disp = "未確認（本文使用禁止）"
    if ld_price:
        p_clean = str(ld_price).strip().replace(",", "")
        m_dec = re.match(r"^([0-9]+)(?:\.[0-9]+)?$", p_clean)
        if m_dec:
            val = int(m_dec.group(1))
            if 100 <= val <= 300000:
                price_disp = f"{val:,}円"
    if price_disp.startswith("未確認"):
        price_disp = extract_verified_selling_price(eff_text, title_ctx=title_ctx)

    cap_disp, _, _ = extract_target_product_capacity(eff_text, has_title_head=True, title_ctx=title_ctx)

    # Separate power / dimension spec (e.g. 22.5W, 24mm; exclude microwave heating wattage, outer-box dimensions, and phone-case thickness)
    eff_for_tech = re.sub(
        r"(?:電子レンジ|(?<!ク)レンジ(?!ング))[^。！？!?\n]{0,24}[0-9]+(?:\.[0-9]+)?\s*W\b|"
        r"(?:(?:スマホ)?ケース|梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|容器|ボトル)[^。、！？!?\n]{0,18}\b[0-9]+(?:\.[0-9]+)?\s*mm\b",
        " ",
        eff_text,
        flags=re.I,
    )
    spec_tokens = re.findall(r"\b([1-9][0-9]{0,2}(?:\.[0-9]+)?\s*(?:W|mm))\b", eff_for_tech)
    tech_spec = " / ".join(dict.fromkeys(spec_tokens)) if spec_tokens else ""
    return price_disp, cap_disp, tech_spec


def classify_product_taxonomy(title_text: str, evidence_text: str, r_brain: dict[str, Any]) -> dict[str, Any]:
    """
    Orthogonal Product Classifier:
      Separates legal_class, container_mechanics, rinse_mode, target_actor, is_bundle_set, and identity_confident.
      NEVER defaults 0-hit unknown inputs to 'cosmetic / dropper_bottle'!
    """
    title_clean = strip_negated_correction_spans(title_text)
    ev_clean = strip_negated_correction_spans(evidence_text)
    full_text = f"{title_clean}\n{ev_clean}"
    title_low = title_clean.lower()
    full_low = full_text.lower()

    # Check bundle / multi-item set
    is_bundle = bool(re.search(r"[＆&].{1,16}(バーム|オイル|化粧水|美容液|クリーム|パック)|([2-9２-９]点セット)", title_clean))

    # Priority order for mechanics so narrow/specific domains win over generic substrings
    priority_order = [
        "pet_care_goods",
        "beauty_hair_appliance",
        "tablet_capsule_supplement",
        "drink_powder_cup",
        "apparel_wear",
        "pouch_bag",
        "fabric_trimmer",
        "wipe_cloth_cleaner",
        "tableware_mug_kitchen",
        "plug_in_powerbank",
        "cable_organizer",
        "chilled_sweets_bakery",
        "skillet_steam_food",
        "wash_off_cleanser",
        "sheet_mask_pad",
        "color_swatch",
        "spray_mist",
        "jar_balm_tin",
        "pump_bottle",
        "tube_cream",
        "dropper_bottle",
    ]

    best_mech = ""
    best_m_score = 0
    for mid in priority_order:
        mobj = r_brain["container_mechanics"][mid]
        ex_rx = mobj.get("exclude_regex") or ""
        if ex_rx and re.search(ex_rx, title_clean, re.I):
            continue
        if ex_rx and not re.search(mobj["detect_regex"], title_clean, re.I) and re.search(ex_rx, full_text, re.I):
            continue
        det_rx = mobj["detect_regex"]
        title_hits = len(re.findall(det_rx, title_clean, re.I))
        body_hits = len(re.findall(det_rx, ev_clean, re.I))
        # Special boost if wash_off cues appear anywhere in evidence for oils/balms/soaps
        wash_boost = 6 if (mid == "wash_off_cleanser" and re.search(r"洗い流|すすいで|すすぐ|泡切れ|濡れた手", full_text)) else 0
        sc = title_hits * 5 + body_hits * 2 + wash_boost
        if sc > best_m_score:
            best_m_score = sc
            best_mech = mid

    # Legal class scoring
    best_legal = ""
    best_l_score = 0
    for lid, lobj in r_brain["legal_classes"].items():
        sc = 0
        for kw in lobj["keywords"]:
            kw_l = kw.lower()
            # Guard against "パン" matching "パンツ"
            if kw_l == "パン" and "パンツ" in full_low:
                continue
            if kw_l in title_low:
                sc += 4
            elif kw_l in full_low:
                sc += 1
        if lid == "pet_goods" and re.search(r"犬用|猫用|ペット用|肉球", full_text):
            sc += 15
        if lid == "quasi_drug" and re.search(r"医薬部外品|薬用", full_text):
            sc += 10
        if sc > best_l_score:
            best_l_score = sc
            best_legal = lid

    identity_confident = (best_m_score > 0) or (best_l_score >= 4)

    if not best_mech and best_legal:
        fallback_mech = {
            "pet_goods": "pet_care_goods",
            "apparel_bag": "apparel_wear",
            "cosmetic": "dropper_bottle",
            "quasi_drug": "tube_cream",
            "drink_supplement": "tablet_capsule_supplement",
            "food": "skillet_steam_food",
            "gadget": "plug_in_powerbank",
            "household": "tableware_mug_kitchen",
        }
        best_mech = fallback_mech.get(best_legal, "")

    if not best_legal and best_mech:
        mech_to_legal = {
            "pet_care_goods": "pet_goods",
            "apparel_wear": "apparel_bag",
            "pouch_bag": "apparel_bag",
            "beauty_hair_appliance": "gadget",
            "plug_in_powerbank": "gadget",
            "cable_organizer": "gadget",
            "tablet_capsule_supplement": "drink_supplement",
            "drink_powder_cup": "drink_supplement",
            "chilled_sweets_bakery": "food",
            "skillet_steam_food": "food",
            "fabric_trimmer": "household",
            "wipe_cloth_cleaner": "household",
            "tableware_mug_kitchen": "household",
        }
        best_legal = mech_to_legal.get(best_mech, "cosmetic")

    if not identity_confident:
        return {
            "identity_confident": False,
            "legal_class": "unknown",
            "container_mechanics": "unknown",
            "proof_profile": "skincare_serum",
            "rinse_mode": "unknown",
            "target_actor": "neutral_hand",
            "is_bundle": is_bundle,
        }

    m_info = r_brain["container_mechanics"][best_mech]
    target_actor = "pet_owner" if best_mech == "pet_care_goods" else (
        "male_hand" if re.search(r"メンズ|男性向け|男向け|ひげ", full_text) else "neutral_hand"
    )
    return {
        "identity_confident": True,
        "legal_class": best_legal or "cosmetic",
        "container_mechanics": best_mech,
        "proof_profile": m_info["proof_profile"],
        "rinse_mode": m_info.get("rinse_mode", "n/a"),
        "target_actor": target_actor,
        "is_bundle": is_bundle,
    }


META_IGNORANCE_RE = re.compile(
    r"何もわかって|わかっていません|わかりません|分かりません|不明です|未確認です|調査中です|情報なし|詳細不明"
)

POSITIVE_NIKUI_RE = re.compile(
    r"よれにく|ヨレにく|崩れにく|ベタつきにく|べたつきにく|ペタつきにく|断線しにく|シワになりにく|透けにく|"
    r"乾きにく|乾燥しにく|落ちにく|剥がれにく|滑りにく|傷みにく|疲れにく|結露しにく|気になりにく|"
    r"つけすぎになりにく|邪魔になりにく|広がりにく|酔いにく|くもりにく|曇りにく|ダマになりにく|絡まりにく|漏れにく|破れにく|折れにく|逃げにく"
)

SCENT_VARIANT_RE = re.compile(
    r"(ホワイトムスク|シトラス|ベルガモット|サボン|シャボン|ラベンダー|ローズ|金木犀|キンモクセイ|ウッディ|フローラル|ジャスミン|バニラ|ミント|ピーチ|アールグレイ)"
    r"(?!マリー|ヒップ|ウッド|ウォーター|水|エキス|油|オイル|葉|花|果実|果汁|種子|茶エキス)"
)


def enrich_formal_name_with_sku_variants(formal_name: str, evidence_text: str, cap_disp: str) -> str:
    """Appends confirmed target capacity/length/count and target-owned scent/refill variants from description when absent in title."""
    out = formal_name.strip()
    norm_out = re.sub(r"[\s,，]+", "", _norm_cap_numeric_str(out).lower())
    if cap_disp and cap_disp != "未確認":
        primary_cap = cap_disp.split(" / ")[0].strip()
        norm_cap = re.sub(r"[\s,，]+", "", _norm_cap_numeric_str(primary_cap).lower())
        cap_stem = norm_cap.rstrip("り")
        if norm_cap and norm_cap not in norm_out and (not cap_stem or cap_stem not in norm_out):
            out = f"{out} {primary_cap}"
            norm_out += norm_cap
    ev = strip_negated_correction_spans(evidence_text or "")
    t_ref_sc = bool(REFILL_VARIANT_WORD_RE.search(out)) or _evidence_identifies_target_as_refill(ev)
    t_tri_sc = bool(TRIAL_VARIANT_WORD_RE.search(out))
    t_lrg_sc = bool(LARGE_VARIANT_WORD_RE.search(out))
    t_mul_sc = bool(MULTISET_VARIANT_TITLE_RE.search(out))
    t_terms_sc, t_rx_sc, f_rx_sc = _resolve_product_category_owner_rxs(out)
    in_non_t_sc = False
    target_scent_clauses: list[str] = []
    for s_sc in re.split(r"[。！？!?\n\r]+", ev):
        st_sc = s_sc.strip()
        if not st_sc:
            continue
        sc_h_sc, rem_h_sc = _classify_section_heading_scope(
            st_sc, t_ref_sc, t_tri_sc, t_lrg_sc, t_mul_sc, t_terms_sc, t_rx_sc, f_rx_sc
        )
        if sc_h_sc == "non_target":
            in_non_t_sc = True
            continue
        if sc_h_sc == "target":
            in_non_t_sc = False
            if not rem_h_sc:
                continue
            st_sc = rem_h_sc
        elif in_non_t_sc:
            if _sentence_resets_to_target_product(st_sc, t_ref_sc, t_terms_sc):
                in_non_t_sc = False
            else:
                continue
        if NON_TARGET_REFERENT_RE.search(st_sc) or META_IGNORANCE_RE.search(st_sc):
            continue
        for cl_sc in re.split(r"[、，／/]+", st_sc):
            c_sc = cl_sc.strip()
            if not c_sc:
                continue
            if re.search(
                r"付属|同梱|別売|おまけ|特典|ノベルティ|サンプル|試供品|テスター|お試し|トライアル|詰め替え|詰替|レフィル|リフィル|姉妹品|シリーズ|他社|従来|旧(?:品|商品|モデル)|"
                r"も(?:あります|ございます|選べ|ご用意)|無香料|無臭",
                c_sc,
            ):
                continue
            target_scent_clauses.append(c_sc)
    scent_ev = " 。 ".join(target_scent_clauses)
    scent_m = SCENT_VARIANT_RE.search(scent_ev)
    if not scent_m:
        custom_scent_m = re.search(r"(?:香り|フレーバー)は\s*([ァ-ヶー一-龠]{2,12}?)(?:です|の香り|[。、\s]|$)", scent_ev)
        scent_tok = custom_scent_m.group(1).strip() if custom_scent_m else ""
    else:
        scent_tok = scent_m.group(1).strip()
    if scent_tok and scent_tok.lower() not in norm_out:
        if not re.search(rf"{re.escape(scent_tok)}\s*(?:では|じゃ)(?:ありません|ない)", ev):
            out = f"{out} {scent_tok}"
            norm_out += scent_tok.lower()
    if not REFILL_VARIANT_WORD_RE.search(out) and _evidence_identifies_target_as_refill(ev):
        out = f"{out} 詰め替え"
    return out[:64].strip()


def probe_builtin_flagship_id(
    product: str,
    brand: str,
    raw_formal: str,
    explicit_case_id: str = "",
    builtin_map: dict[str, dict[str, Any]] | None = None,
    r_brain: dict[str, Any] | None = None,
) -> str:
    """Detects whether an incoming registration or JSON import refers to an immutable built-in flagship case even when conflicting capacity/unit strings are attached."""
    bmap = builtin_map if builtin_map is not None else load_builtin_cases_map()
    if explicit_case_id and explicit_case_id in bmap:
        return explicit_case_id
    for cand_f in (raw_formal, product):
        cid = compute_sku_case_id(product, brand, cand_f, allow_builtin_alias=True)
        if cid in bmap:
            return cid
    brain = r_brain or load_research_brain()
    for raw_t in (f"{brand} {raw_formal}".strip(), f"{brand} {product}".strip(), raw_formal, product):
        if not raw_t:
            continue
        b_clean, sp_clean, _ = clean_ec_product_title(raw_t, explicit_brand=brand, r_brain=brain)
        cid2 = compute_sku_case_id(sp_clean, brand or b_clean, sp_clean, allow_builtin_alias=True)
        if cid2 in bmap:
            return cid2
    return ""


def check_builtin_spec_conflict(
    builtin_id: str,
    builtin_case: dict[str, Any],
    brand: str,
    title_seed: str,
    evidence_pool: str,
    tax: dict[str, Any],
    cap_disp: str,
    legal_class: str = "",
) -> str:
    """Returns a non-empty error reason if user-supplied specs conflict with an immutable built-in flagship case."""
    blob = f"{title_seed}\n{evidence_pool}"
    if "別商品" in blob:
        return f"内蔵の一次検証済案件『{builtin_case['formal_name']}』に対し『別商品』と指定されているため同一名での上書き登録を停止しました。ブランド名または正式商品名を区別して入力してください。"
    if legal_class and legal_class not in {"unknown", "cosmetic"}:
        return f"内蔵案件『{builtin_case['formal_name']}（化粧品）』と法務区分（{legal_class}）が食い違うため登録を停止しました。"
    if builtin_id == "calm7":
        if brand and brand.strip().lower() not in {"kinui", "キヌユイ"}:
            return f"内蔵案件『KINUI カームセブン』とブランド名（{brand}）が食い違うため登録を停止しました。"
        if _has_malformed_sep_cap(_norm_cap_numeric_str(blob)):
            return "内蔵案件『カームセブン（30ml）』に対し解釈不能または形式不正な容量表記が含まれるため登録を停止しました。"
        if cap_disp != "未確認" and not re.fullmatch(r"30\s*ml", cap_disp.strip().lower()):
            return f"内蔵案件『カームセブン（30ml）』と内容量（{cap_disp}）が食い違うため登録を停止しました。"
        if tax.get("identity_confident") and tax.get("container_mechanics") not in {"dropper_bottle"}:
            return f"内蔵案件『カームセブン（スポイト式）』と容器構造（{tax.get('container_mechanics')}）が食い違うため登録を停止しました。"
        if re.search(r"(?:朝|メイク前).{0,18}(?:使用しないで|使わないで|使えません|使えない|禁止|不可)", blob):
            return "内蔵案件『カームセブン』の一次検証事実と矛盾する禁止条件が含まれるため登録を停止しました。"
    elif builtin_id == "senseware_whitemusk":
        if brand and brand.strip().lower() not in {"magina", "マギナ"}:
            return f"内蔵案件『MAGINA センスウェア ホワイトムスク』とブランド名（{brand}）が食い違うため登録を停止しました。"
        if tax.get("identity_confident") and tax.get("container_mechanics") not in {"jar_balm_tin"}:
            return f"内蔵案件『センスウェア ホワイトムスク（丸缶・固形バーム）』と容器構造（{tax.get('container_mechanics')}）が食い違うため登録を停止しました。"
        sc_m = SCENT_VARIANT_RE.search(evidence_pool)
        if sc_m and sc_m.group(1) != "ホワイトムスク" and "ホワイトムスク" not in evidence_pool:
            return f"内蔵案件『センスウェア ホワイトムスク』に対し異なる香り（{sc_m.group(1)}）が指定されています。商品名に香り名を明記してください。"
    return ""


def _universal_hook_for_merit(merit: str) -> str:
    """Opening line = the everyday failure the first verified merit removes (a question to the viewer, no invented experience)."""
    if "シワ" in merit:
        return "出かける前に、シワが気になったことない？"
    if "洗濯機" in merit:
        return "手洗いが面倒で、着るのを後回しにしてない？"
    if "シルエット" in merit:
        return "着てみたら、思ってたシルエットと違ったことない？"
    if "透けにく" in merit:
        return "明るい場所で、透けてないか気になったことない？"
    if "首元" in merit:
        return "何回か洗ったら、首元がヨレてたことない？"
    if "軽くて" in merit:
        return "重くて、手元で扱いにくかったことない？"
    if "前髪" in merit or "毛先" in merit:
        part = "前髪や毛先" if ("前髪" in merit and "毛先" in merit) else ("前髪" if "前髪" in merit else "毛先")
        return f"出かける直前、{part}がまとまらなかったことない？"
    if "毛玉" in merit:
        return "お気に入りの服、毛玉が目立ってきたことない？"
    if "曇り" in merit:
        return "レンズが曇って、何度も拭き直したことない？"
    if "自立" in merit:
        return "置いたら倒れて、出し入れしにくかったことない？"
    if "温度を保" in merit:
        return "飲もうとしたら、もうぬるくなってたことない？"
    if "結露" in merit:
        return "飲み物を置いたら、机が結露で濡れてたことない？"
    if "溶かしやす" in merit:
        return "粉を溶かしたら、ダマが残ったことない？" if "ダマ" in merit else "粉がなかなか溶けなくて、困ったことない？"
    if "小粒" in merit:
        return "粒が大きくて、飲むのがつらかったことない？"
    if "飲みやすい" in merit:
        return "飲みにくくて、続かなかったことない？"
    if "におい" in merit:
        return "においが気になって、使うのをやめたことない？"
    if "なめらか" in merit or "濃厚" in merit:
        return "買ってみたら、思ってた味と違ったことない？"
    if "ベタつき" in merit:
        return "ベタつきが気になって、使わなくなったことない？"
    if "なじむ" in merit:
        return "なじむまで待つのが面倒で、塗るのを飛ばしてない？"
    return "買ってみたら、思ってた使い心地と違ったことない？"


def _compose_universal_evidence_episode(
    pos_and_fact_sents: list[str],
    spoken_product: str,
    full_name: str,
    mech_id: str,
    mech_label: str,
) -> dict[str, Any] | None:
    """
    Composes a strictly evidence-grounded episode ONLY when at least one verified positive merit or
    concrete usage convenience is explicitly backed in the source text. NEVER stuffs arbitrary unverified
    strings into '...仕様で、普段の生活に取り入れやすい'.
    """
    usable = [
        re.sub(r"^(?:口コミ|レビュー|特徴|仕様|説明)\s*[:：]\s*", "", s).strip(" 　。！")
        for s in pos_and_fact_sents
        if len(s.strip()) >= 6
        and not META_IGNORANCE_RE.search(s)
        and not PHARMA_NG_RE.search(s)
        and not OFFER_WORD_RE.search(s)
        and not SPEC_RECITATION_RE.search(s)
    ]
    if not usable:
        return None

    joined = " / ".join(usable)
    is_food_drink = mech_id in {"chilled_sweets_bakery", "skillet_steam_food", "drink_powder_cup"}
    is_hair = mech_id in {"beauty_hair_appliance", "hair_oil_milk"}
    is_wipe = mech_id == "wipe_cloth_cleaner"
    # 「軽くて手元で扱いやすい」は手に持って使う商品だけ（食感や着心地の「軽い」に当てない）
    is_handheld = mech_id in {"plug_in_powerbank", "cable_organizer", "beauty_hair_appliance", "fabric_trimmer", "pouch_bag", "tableware_mug_kitchen", "wipe_cloth_cleaner"}
    merit_bits: list[str] = []
    merit_patterns: list[tuple[str, str, bool]] = [
        (r"シワになりにく", "シワになりにくい", True),
        (r"洗濯機(?:で洗え(?!ません|ない)|OK|対応(?!して(?:いません|いない)))", "洗濯機で洗えて扱いやすい", True),
        (r"体型カバー|シルエットがきれ", "シルエットがすっきりまとまる", True),
        (r"透けにく", "透けにくくて気兼ねなく使いやすい", True),
        (r"首元.{0,6}ヨレにく", "首元がヨレにくくて着回しやすい", True),
        (r"(?<!味が)(?<!香りが)(?<!仕上がりが)(?:本体が?|容器が?|とても|すごく|かなり|持ち運びも?)?(?:軽量|軽くて|軽い(?:ので|から))", "軽くて手元で扱いやすい", is_handheld),
        (r"(?:前髪|毛先).{0,14}(?:整え|セット|まとま|直し|巻き|通し|使いやす)", "前髪や毛先もサッと整えやすい" if ("前髪" in joined and "毛先" in joined) else ("前髪をサッと整えやすい" if "前髪" in joined else "毛先をサッと整えやすい"), is_hair),
        (r"毛玉.{0,8}(?:カット|取れ|落ち)(?!ません|ない|ず|にく)", "毛玉をサッとお手入れできる", True),
        (r"くもり止め|曇り止め|曇り対策", "サッと拭けてレンズの曇り対策に使いやすい" if "拭" in joined else "レンズの曇り対策に使いやすい", is_wipe),
        (r"自立(?:し(?:て|ます)|する|型|設計)(?!ません|ない)", "置いたまま自立して出し入れしやすい" if "出し入れ" in joined else "置いたまま自立する", True),
        (r"(?:保温|保冷)(?:機能|構造|効果|力|対応|ができ|に優れ|で|も|・)", "飲み頃の温度を保ちやすい", True),
        (r"結露しない|結露しにく", "結露しにくくて机が濡れにくい" if re.search(r"机|デスク|テーブル|濡れ", joined) else "結露しにくい", True),
        (r"ダマにならな|ダマになりにく|溶けやす", "シェイクしてサッと溶かしやすい" if re.search(r"シェイク|シェイカー|振っ", joined) else ("ダマになりにくくて溶かしやすい" if "ダマ" in joined else "サッと溶かしやすい"), mech_id == "drink_powder_cup" and not bool(re.search(r"(?:氷|アイス|チョコ|バター|飴|キャンディ)[がはも]?\s*溶け", joined))),
        (r"小粒.{0,12}飲みやす|飲みやす.{0,12}小粒", "小粒で飲みやすい", mech_id in {"tablet_capsule_supplement", "drink_powder_cup"}),
        (r"飲みやす", "クセが少なくて飲みやすい" if re.search(r"クセ|くせ", joined) else "飲みやすい", mech_id in {"tablet_capsule_supplement", "drink_powder_cup"}),
        (r"無香料|無臭|においが気になら", "においが気になりにくい", not bool(re.search(r"(?:容器|箱|外箱|パッケージ)は?(?:無臭|無香料)", joined))),
        (r"なめらか", "口当たりがなめらかで食べやすい", is_food_drink),
        (r"濃厚", "濃厚な味わいで満足感がある", is_food_drink),
        (r"ベタつかず|ベタつかない|べたつかない|ペタつかず|さらっと|サラッと", "ベタつきにくい", True),
        (r"なじみが良|なじみが早|すっとなじ|スッとなじ|伸びが良|伸びがいい", "すっとなじむ", True),
    ]
    for rx, phrase, allowed_mech in merit_patterns:
        if allowed_mech and re.search(rx, joined) and not any(phrase in b or b in phrase for b in merit_bits):
            merit_bits.append(phrase)
        if len(merit_bits) >= 2:
            break

    if not merit_bits:
        return None

    short_cat = mech_label.split("（")[0].split("・")[0]
    core_merit = "し、".join(merit_bits) if len(merit_bits) == 2 else merit_bits[0]
    line1 = _universal_hook_for_merit(merit_bits[0])
    line2 = f"これは{core_merit}から、普段使いにちょうどいい。"
    line3 = f"気になってた人は{full_name}、詳細を左下から見てみて。"

    return {
        "angle_id": "skeptic_flip",
        "evidence_backed": True,
        "title": "確認済み仕様・使用感ベースの実演編（原文準拠）",
        "demand_vs": f"使い心地や仕様が合うか迷いやすい{short_cat}選び",
        "scene_summary": f"確認済み特徴（{core_merit}）を手元実演で見せる1場面",
        "benefit_core": merit_bits[0],
        "lines_3clip": [
            compress_japanese_to_budget(line1, 38),
            compress_japanese_to_budget(line2, 38),
            compress_japanese_to_budget(line3, 38),
        ],
    }


PROHIBITION_SENT_RE = re.compile(
    r"使用しないで|使わないで|ないで(?:ください|下さい)|ないでね|なきよう|(?<!しか)使えません|(?<!しか)使えない|使用できません|使用できない|でき(?:ません|ない)|"
    r"おやめください|おやめ|避けてください|避けて|お避け|控えてください|控えて|お控え|禁止|厳禁|使用不可|不可|不向き|向きません|向かない|向いてい(?:ません|ない)|"
    r"おすすめしません|推奨しません|非推奨|推奨され(?:ません|ていません|ていない|ない)|非対応|対応して(?:いません|いない|おらず)|対応(?:し(?:ません|ない)|せず)|"
    r"入っていません|入っておりません|付いて(?:いません|いない|おらず)|搭載して(?:いません|いない|おらず)|内蔵して(?:いません|いない|おらず)|装備して(?:いません|いない|おらず)|付属(?:して(?:いません|いない|おらず)|し(?:ません|ない))|"
    r"[一-龠ぁ-んァ-ヶー]{1,10}(?:ない|ずにおく)(?:ほう|方)が(?:いい|良い|よさそう|無難|賢明|安全)|(?:避けた|控えた|やめた|止めた)(?:ほう|方)が(?:いい|良い|無難|安全)|"
    r"(?:食洗機|レンジ|電子レンジ|洗濯機|乾燥機)[はをがも]?\s*使わ(?:ずに?|ないで|ません|ない)|"
    r"(?:お皿|皿|食洗機|レンジ|電子レンジ|オーブン|トースター|洗濯機|乾燥機|ピンセット|スパチュラ|ポンプ|スポイト|ケース|フタ|ふた|蓋|ベッド|枕元|寝室)[はをがもでには]{0,3}\s*使いません|"
    r"手洗い(?:のみ|専用|だけ|です|して|推奨|をおすすめ|で洗)|洗え(?:ません|ない)|入れられ(?:ません|ない)|温められ(?:ません|ない)|解凍でき(?:ません|ない)|加熱でき(?:ません|ない)|充電でき(?:ません|ない)|給電でき(?:ません|ない)|出力でき(?:ません|ない)|溶け(?:ません|ない|ず)|食べられ(?:ません|ない)|飲め(?:ません|ない)|着られ(?:ません|ない)|履け(?:ません|ない)|反応し(?:ません|ない)|動作し(?:ません|ない)|焼けません|焼けない"
)

HEDGED_DENIAL_SENT_RE = re.compile(
    r"(?<![こ])とは[、，\s]*[^。！？!?\n]{0,18}(?:思(?:わない|いません|わなかった|いませんでした|えない|えません|えなかった|えませんでした)|感じ(?:ない|ません|なかった|ませんでした)|言え(?:ない|ません|なかった|ませんでした)|いえ(?:ない|ません|なかった|ませんでした)|限ら(?:ない|ません)|ません|ない|ありません|なかった|ありませんでした|ず|ぬ|かねます|かねる|難い|がたい)(?=[。！？!?、，\s]|$|ので|から|し|が|けど|です)|"
    r"とまで(?:は)?[、，\s]*[^。！？!?\n]{1,18}(?:ません|ない|ありません|ず|いか)|"
    r"(?:という)?わけでは(?:ない|ありません|なく)|(?:という)?わけじゃ(?:ない|ありません|なく)|(?:はず|わけ|筈|訳)[がはも]?\s*(?:ない|ありません|なかっ)|ばかりでは(?:ない|ありません)|どころか|からといって|に越したことは(?:ない|ありません)|"
    r"(?:という|といった|ような)?(?:保証|確証|根拠|証拠|実感|効果|変化|メリット|良さ|意味|自信|機能|性能|構造|能力|効力|余裕|ゆとり|たるみ|端子|コネクタ|ケーブル|コード|スタンド|フタ|ふた|蓋|キャップ|スパチュラ|ピンセット|ポンプ|スポイト|持ち手|取っ手)[はがもに]?\s*(?:ない|ありません|なし|なく|ゼロ|残ら(?:ない|ず)|残りません|見当たら|感じられ|得られ|わから|分から)|"
    r"(?:解凍(?:する)?|温め(?:る)?|加熱(?:する)?|冷蔵(?:する)?|冷凍(?:する)?|洗う|洗浄(?:する)?|充電(?:する)?|使(?:う|用する))\s*(?:必要[はがも]?\s*(?:ない|ありません|なし|なく)|ことは?(?:ない|ありません))|"
    r"(?:事実|本当|真実|正確|本当のこと|効果|おかげ|お陰|作用|実力|力|せい|結果|感想|体験|実績|レビュー|口コミ|調理法|焼き方|作り方|レシピ|手順|方法|分量|話|説明|商品|製品|もの)(?:では|じゃ)(?:ない|ありません|ないです|なく|なかった|ありませんでした)|"
    r"ではありません|ではないです|ではありませんでした|じゃありません|"
    r"(?:信用|信頼|信じ|アテに|あてに)(?:でき(?:ない|ません|なかった|ませんでした)|られ(?:ない|ません|なかった|ませんでした)|がたい|難い|なら(?:ない|ません)|しな(?:い|いで))|"
    r"(?:というのは|なんて|という話は|という口コミは|という宣伝は|との記載は|という評判は|というレビューは)?\s*(?:嘘|ウソ|うそ|嘘っぱち|デマ|間違い|誤り|誤記|誤植|誤解|誇張|誇大|過大|過大広告|誇大広告|言い過ぎ|大げさ|事実無根|フェイク|サクラ|ステマ|やらせ|騙され|だまされ|裏切られ|ハズレ|はずれ|真っ赤な嘘|看板に偽り)(?:です|だ|でした|だった|ですね|かも|だと思|[。！？!?\s]|$)|"
    r"(?:というのは|との記載は|という口コミは|という宣伝は|という評判は).{0,16}(?:違いま|違う|違った|逆で|ありえな|あり得な|疑問|微妙|怪し|無理があ)|"
    r"(?:なんてこと|なんて事|ということ|という事|ようなこと|ような事)[はがも]?\s*(?:ない|ありません|なかった|ありませんでした|一切な)|"
    r"(?:なんて|など)[、，\s]*(?:ない|ありません|なかった|ありませんでした|存在しな|見つからな|ありえな|あり得な)|"
    r"見つかり(?:ません|ませんでした)|見つから(?:ない|ず|なかった)|見当たり(?:ません|ませんでした)|存在し(?:ません|ない)|出会(?:え(?:ません|ない|ず)|ったこと[はがも]?\s*(?:ない|ありません))|"
    r"(?:よれない|ベタつかない|崩れない|使いやすい|飲みやすい|溶けやすい|シワになりにくい|断線しにくい|焼ける)ことは(?:ない|ありません|なかった|ありませんでした)|"
    r"(?:まだ|未だ).{0,22}(?:試して|使って|使用して|塗って|着て|履いて|食べて|飲んで|焼いて|洗って|洗濯して|開けて|開封して|確認して|検証して|実感して|届いて)?(?:いません|いない|ないです|おらず|ません|みていません|みていない)|"
    r"(?:試して|使って|使用して|塗って|着て|履いて|食べて|飲んで|焼いて|洗って|洗濯して|開封して|確認して|検証して)(?:いません|いない|ないです|おらず|みていません|みていない)|"
    r"(?:試し|使っ|使用し|塗っ|飲ん|食べ|着|洗っ)たこと[はがも]?\s*(?:ない|ありません)|"
    r"これから(?:買|購入|注文|試し|使い|使用し|塗り|着て|食べて|飲んで|焼き|洗い|確認し|検証し)|"
    r"(?:明日|今度|週末|来週|今晩|今夜).{0,12}(?:試し|使ってみ|塗ってみ|着てみ|食べてみ|飲んでみ)|"
    r"未使用|未開封|到着待ち|配達待ち|入荷待ち|届くのが楽しみ|届いたら(?:試し|使)|(?:届いた|買った|購入した|開けた)ばかりで.{0,18}(?:分から|わから|これから|まだ|不明)|"
    r"(?:試す|確かめる|検証する|確認する)(?:ため|目的)|"
    r"(?:のか|かどうか|かというと|か(?![らりも]))[はもがを、，\s]*(?:まだ|これから|今後|明日|ちょっと|正直|実際|本当のところ)?\s*(?:分か(?:りません|らない|らず)|わか(?:りません|らない|らず)|不明|未確認|未検証|微妙|疑問|謎|怪し|難し|不安|心配|気にな|様子|検証|調査|確認|検討|迷っ|お試し|試し|使ってみ|知り|教え|予定|これから|何とも|なんとも|判断)|"
    r"何とも(?:言え|いえ)(?:ません|ない)|なんとも(?:言え|いえ)(?:ません|ない)|判断(?:でき(?:ません|ない)|しかね)|"
    r"(?:と|だと|なら|れば|たら)\s*(?:いい(?:のに|な|なぁ|ね|です(?:ね|が)?|のですが|んだけど|けど)|良い(?:のに|な|です(?:ね|が)?|のですが|んだけど|けど)|嬉しい(?:な|のに|のですが|んだけど)|うれしい(?:な|のに|のですが|んだけど)|助かるのに|ありがたいのに)|"
    r"(?:があれば|があったら|があるなら).{0,16}(?:いい|良|嬉し|うれし|買い|購入|欲し|ほし|教え|知り|試し|使い)|"
    r"(?:なら|たら|れば|のなら|とすれば|としたら|のであれば|であれば)(?:ば)?[、，\s]*(?:買い|購入|注文|欲し|ほし|試し|使い|使いた|リピ|検討|選び|最高なのに)|"
    r"(?<!ありが)(?<!めで)(?<!平)(?<!冷)(?<!重)(?<!眠)(?<!リピートし)(?<!リピし)(?<!また買い)(?<!また購入し)[ぁ-ん一-龠ァ-ヶー]たい(?:です|だ|な|なぁ|ね|よ|と思|もの|方|人|けど|が|[。．！？!?\s]|$)|"
    r"(?:て|で)(?:ほしい|欲しい)(?:です|な|[。．！？!?\s]|$)|"
    r"(?:購入|買う|試す|使う|検証|確認|開封|開発|制作|製造)(?:予定|つもり|前)(?:です|だ|[。．！？!?\s]|$)|"
    r"(?:欲し|ほし)(?:いです|いな|くて|[。．！？!?\s]|$)|買うか迷|購入を?迷|検討中|調査中|検証中|開発中|研究中|試作中|企画中|予約中|注文中|配送中|様子見|探(?:し|せ|さ|す|そう)|お探し|さがし(?:て|中)|(?:作|つく|開発|企画|試作|研究)(?:り|りたい|って|る予定|るつもり|中)|(?:願っ|祈っ)て(?:いま|ます|おり)|"
    r"気になって(?:いま|おり|ます|る)|候補に(?:入れて|して)|カートに(?:入れて|入って)|買い物かごに|羨まし|うらやまし|個人差があ|人それぞれ|(?:肌質|人|日|体調|季節)に(?:よりま|よる|よって)|次第(?:です|だ)|"
    r"教えて(?:ください|下さい|ほしい|欲しい|いただけますか|もらえますか)|おすすめ(?:は|を|があれば|を知りたい)|(?:は|って)?ありますか(?=[。．！？!?\s]|$)|"
    r"目指し(?:ました|てい|た|て開発|て作)|(?:理想|目標|条件|希望|願望)(?:です|だ|でした)|"
    r"(?:のに|んだけどな|のですが)[。．！？!?\s]*$|って\s*(?:本当|ホント|マジ|どう|嘘)|"
    r"(?:を|に|と|ことを)\s*期待して(?:購入|買い|注文|いま|ます|まし)|期待を込めて|期待してい(?:た|ました)(?:こと|もの|効果)?(?:です|だ|でした)?|"
    r"(?:と期待してい(?:た|ました)|と思ってい(?:た|ました)|と信じてい(?:た|ました)|と楽しみにしてい(?:た|ました))[。．\s]*$|"
    r"(?:(?:最初は?|初めは?|買う前は?|使う前は?)\s*)?(?:そう\s*)?(?:思っ(?:て)?|考えて|信じて|期待して)い(?:た|ました)|"
    r"(?:そんな|そのような|都合の(?:いい|良い)|うまい|夢のような|魔法のような)[^。！？!?\n]{0,16}(?:ない|ありません|なかった|ありませんでした)|"
    r"(?:かもしれ(?:ません|ない)|といい(?:です|な)|だといい|であってほしい|だと思いたい|はずだった|はずでした|つもりだった)|"
    r"[？?]\s*$|(?<!いい)(?:でしょうか|ですか|ますか|かしら|だろうか|どうなんだろう|どうなんでしょう|気になります|気になるところです)[。．\s]*$|"
    r"一概に(?:は)?[^。！？!?\n]{1,22}(?:ない|ません|ありません|ず)|必ずしも[^。！？!?\n]{1,22}(?:ない|ません|ありません|ず)|"
    r"断言(?:は|も|でき)(?:ない|ません)|言い切(?:れない|れません)|疑問(?:です|が残|だ)|期待外れ|"
    r"(?:良|よ)く(?:は)?(?:ない|なかった|ありません)|"
    r"(?:使い|飲み|洗い|持ち|溶け)やすく(?:は)?(?:ない|なかった|ありません)|"
    r"(?:効果|変化|違い|良さ|メリット)[をがはも]?.{0,6}感じ(?:ない|ません|られず|られない)|"
    r"(?:満足|快適|ラク|清潔|ぴったり|好き)(?:では|じゃ)(?:ない|ありません)|満足(?:できな|していな|せず)|"
    r"(?:口コミ|レビュー|評判|噂|パッケージ|説明欄?|説明文|表記|記載|公式|公式サイト|メーカー|広告|宣伝|サイト|記事|雑誌|ブログ|SNS|インスタ|TikTok|ネット|動画|テレビ|友人|友達|知人|母|姉|妹|娘|家族|同僚|店員|スタッフ|美容部員)(?:によると|によれば|を見ると|を読むと|で見た(?:のですが|ところ)?|で聞いた|(?:の話|の記載|の説明)では|いわく|曰く)|"
    r"と[、，\s]*(?:[一-龠ァ-ヶーA-Za-z0-9]{1,14}(?:さん|ちゃん|氏|様|達|たち)?[がはもにでからより]{1,3}[、，\s]*)?(?:言っ|言わ|いっ|話し|語っ|教え|勧め|薦め|褒め|絶賛|評価|紹介|書いて|書かれ|記載さ|表記さ|載っ|掲載|投稿|噂さ)|"
    r"(?:友人|友達|知人|母|姉|妹|娘|妻|夫|彼|彼女|家族|同僚|先輩|後輩|店員|スタッフ|美容部員|インフルエンサー|YouTuber)(?:が|は|も|から|に|いわく|曰く).{0,28}(?:言っ|いっ|話し|教え|勧め|薦め|褒め|絶賛|使っ|愛用|良い|いい)|"
    r"(?:口コミ|レビュー|SNS|インスタ|TikTok|ネット|広告|宣伝)(?:では|で|に|には|上で|によると).{0,28}(?:言わ|言っ|書か|書いて|記載|載っ|話題|評判|人気|紹介|見まし|見た|聞き)|"
    r"(?:という|との)(?:噂|うわさ|話|声|評判|口コミ|レビュー|情報|宣伝|広告|触れ込み|謳い文句|キャッチコピー)|"
    r"(?:書いて|書かれ|記載され|表記され|載って|掲載され|言われ|謳われ|宣伝され|聞い|写し|転記し|コピペし|コピーし|引用し|抜き出し|抜粋し)(?:て)?(?:ある|いる|いた|あった|た)?だけ|"
    r"例文|見本文|サンプル文|ダミー文|テスト文|テンプレ(?:ート)?文|プレースホルダー|架空|フィクション|創作|捏造|仮想|たとえ話|例え話|"
    r"(?:見本|お手本|参考例|記入例|入力例|練習用)(?:です|だ|でした)|[一-龠ァ-ヶーA-Za-z0-9０-９]{1,16}限定(?:の説明|のレシピ|の分量|の時間|の手順|の条件|の話|です|だ|でした)|"
    r"(?:^|[（(【［\[※＊*])\s*(?:サンプル|ダミー|テスト|見本|例文|例|仮|仮データ|プレースホルダー|架空|フィクション|創作|捏造|誤記|誤植|未確認|未検証|不明|嘘|ウソ|NG|ボツ|却下|削除|撤回)\s*(?:[）)】］\]]|です|だ|でした|$)|"
    r"(?:サンプル|ダミー|テスト|仮|見本|例|練習|検証|実験|AI|自動生成)の?(?:文|文章|テキスト|データ|入力|感想|レビュー|口コミ|体験|投稿|記述|記載|コメント|出力)|"
    r"(?:使わず|使わないで|塗らず|塗らないで|試さず|買わず)(?:に)?(?:書い|過ごし|メイクし)|(?:使っていなかった|塗っていなかった|使わなかった|塗らなかった)(?:日|時|とき|朝)|"
    r"(?:無視|撤回|取り消|取消|破棄|削除)し(?:て|ます)|忘れて(?:ください|下さい)|間違いでした|誤りでした|"
    r"(?:この|その|あの|上の?|前の?|上記の?|以上の?|前述の?|先ほどの?|さっきの?)\s*(?:口コミ|レビュー|感想|体験談|評価|コメント|説明|説明文|文章|文|話|記述|手順|やり方|使い方|焼き方|調理法|レシピ)\s*(?:は|が|も|を|については|に関しては)[^。！？!?\n]{0,24}(?:(?:間違(?:い|っ|え)|誤(?:り|っ))(?!な(?:く|い)|では(?:なく|ない|ありません))|誤記|誤植|ミス|嘘|ウソ|デマ|フェイク|虚偽|無効|撤回|取り消|取消|削除|破棄|(?:変更|改定|廃止)(?:済み|済)|(?:他商品|別商品|他製品|別製品|他の?(?:商品|製品|モデル)|別の?(?:商品|製品|モデル)|他社(?:品|製品)?|旧(?:商品|製品|モデル)|従来品|比較対象|比較用)(?!\s*(?:より|と比べて|に比べ)))|"
    r"だけでは[、，\s]*[^。！？!?\n]{0,24}(?:ません|ない|ありません|ず|無理|不可|ダメ|駄目|不十分|足り)|"
    r"(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|枚|袋|箱|セット|台|つ)分(?:の|です|だ|でした)|(?:合計|総計|トータル|セット全体|全部合わせて)(?:の|で)[0-9０-９一二三四五六七八九十]|"
    r"ここから(?:は|先は?)?[、，\s]*(?!(?:本品|当商品|この商品)の)[^。！？!?\n]{1,28}(?:説明|話|手順|お手入れ|洗い方|記載|紹介|仕様|レビュー|感想)|"
    r"(?:これ|それ|あれ|以上|上記|ここ|先ほど|今)(?:の説明|の手順|の文)?は[^。！？!?\n]{0,28}(?:レシピ|作り方|焼き方|分量|ときの量|時の量|場合の量|ときの時間|時の時間|場合の時間|分の時間|目安の時間|条件|説明|話|文言|コピー|記載|表記|受け売り|引用|例|感想|レビュー|口コミ|評価|体験|体験談|使用感|データ|結果|数値|仕様|性能|特徴|効果|実績)(?:です|だ|でした)|"
    r"(?:みたい|よう)(?:です|だ|でした|だった)[。．\s]*$|(?:ような)?気が(?:しま(?:す|した)|する|した)|"
    r"(?:と聞(?:いた|きまし|いて)|と書いてあ(?:った|りまし)|と書かれ(?:てい(?:た|ます|ました)|た)|と見(?:た|まし)|と評判(?:だ|です|だった|でした)|らしい(?:です)?|とのこと(?:です|でした)?|そうで(?:す|した)|と謳われ[^。！？!?\n]{0,10}|と宣伝され[^。！？!?\n]{0,10}|と紹介され[^。！？!?\n]{0,10})$"
)

NEGATED_DEFECT_RELIEF_RE = re.compile(
    r"よれない|よれず|ヨレない|ヨレず|崩れない|崩れず|(?:ベタ|べた|ペタ)つか(?:ない|ず)|張らない|張らず|垂れない|垂れず|"
    r"焦げない|焦げず|くっつかない|くっつかず|ダマにならない|ダマにならず|漏れない|漏れず|破れない|破れず|折れない|折れず|割れ(?:ない|ず)|断線しない|"
    r"ピリピリせず|ピリピリしない|ピリつかず|ピリつかない|飛び散らず|飛び散らない|広がりすぎない|つけすぎない|つけすぎたくない|失敗したくない|"
    r"[一-龠ぁ-んァ-ヶー]{1,10}すぎ(?:ない|ず|ません|なかった|ませんでした|たくな|になりにく|ることもな|る心配[はがも]?な)|"
    r"(?:良|よ|最高|便利|快適|美味し|おいし|可愛|かわい|凄|すご|優秀|好き|助かり|ラク|楽)すぎ|"
    r"(?:よれる|ヨレる|ベタつく|べたつく|崩れる|漏れる|焦げる|割れる)(?:ことも|心配|不安|感じ|ストレス)[はがも]?\s*(?:ない|ありません|なく|ゼロ)|"
    r"(?:手間|ストレス|問題|不満|不便|不快|難点|欠点|デメリット|心配|不安|違和感|負担|抵抗)[がもは]?\s*(?:ない|なく|ありません|なし|ゼロ|フリー|いら|要ら|省け|減っ|かから(?:ない|ず)|感じ(?:ない|ず|ません))|"
    r"悪く(?:は)?(?:ない|ありません|なかっ)|遅く(?:は)?(?:ない|ありません|なかっ)|面倒(?:では|じゃ|くさく)(?:ない|なく|ありません)|苦手な?(?:私|人|方|自分)(?:でも|にも)"
)

NON_TARGET_REFERENT_RE = re.compile(
    r"(?:他社|他ブランド|別ブランド|他メーカー|別メーカー|某社|某ブランド|某メーカー|競合|類似品?|姉妹品?|系列品?|よそ)|"
    r"別(?:の|商品|製品|アイテム|モデル|バージョン|タイプ|ライン|シリーズ|処方|カラー|色|香り|サイズ|品番|型番)|"
    r"(?:他|ほか)の(?:商品|製品|アイテム|モデル|バージョン|タイプ|ライン|シリーズ|もの|やつ|方|ほう|美容液|セラム|化粧水|ローション|クリーム|パッド|オイル|バーム|香水|サプリ|プロテイン|餃子|食品|ケーブル|コード|バッテリー|パンツ|服|マグ|[一-龠ァ-ヶー]{2,12}[はがもならだとで])|"
    r"(?:旧|旧型|旧作|旧版|旧仕様|旧処方|前作|先代|従来|現行外|廃盤|リニューアル前|改良前|変更前)(?:の|品|製品|商品|モデル|バージョン|タイプ|ライン|シリーズ|処方|仕様|ほう|方|焼き方|作り方|使い方)?|"
    r"(?:以前|昔|(?:^|[、，\s]|これより)前)(?:に(?:使ってい(?:た|る)|愛用してい(?:た|る)|買っ(?:た|てい)|購入し(?:た|てい))|から使ってい(?:た|る)|の)\s*(?:別|他|ほか)?の?(?:品|製品|商品|モデル|バージョン|タイプ|処方|仕様|もの|やつ|ほう|方|焼き方|作り方|使い方|[一-龠ァ-ヶー]{2,12})|"
    r"(?:去年|昨年|一昨年|おととし|先月|先週|この前|当時|今まで|これまで|[0-9０-９一二三四五六七八九十]+(?:年|ヶ月|か月|カ月|週間)前)(?:まで|に|から)?\s*(?:使ってい(?:た|る)|愛用してい(?:た|る)|使用してい(?:た|る)|買っ(?:た|てい)|購入し(?:た|てい))|"
    r"(?:使ってい|愛用してい|使用してい)た(?:もの|やつ|商品|製品|アイテム|ほう|方|美容液|セラム|化粧水|ローション|クリーム|パッド|クレンジング|オイル|バーム|香水|サプリ|餃子|ケーブル|コード|バッテリー)[はがもならだと]|"
    r"(?:これ|この[一-龠ァ-ヶーA-Za-z0-9]{1,12}|本品|当商品|今回の[一-龠ァ-ヶー]{1,10})(?:と(?:は)?違っ?て|と異なり|ではなく|じゃなく|のおかげでは|よりも?|以外の)|"
    r"(?:下地|ファンデ|ファンデーション|日焼け止め|パウダー)を?(?:変えたら|替えたら|のおかげで)|"
    r"(?:一緒に買った|おまけの|試供品の|セットのもう片方の|比較した|乗り換え前の|乗り換えた先の)[一-龠ァ-ヶーA-Za-z0-9]{1,16}|"
    r"比較(?:用|対象|元|先|品|商品|製品)|サンプル品|テスト品|試作品|借りた|借り物|"
    r"別(?:容器|ボトル|本体|メーカー|店舗|ショップ)|"
    r"(?:実際に?|本当に?|今回)?(?:使っ|使用し|試し|買っ|購入し|測っ|検証し)(?:てい)?たのは(?!本品|この商品)[^。！？!?\n]{1,24}(?:モデル|タイプ|バージョン|版|サイズ|長さ|容量|方|ほう|品|製品|商品)|"
    r"(?:メーカー|公式|広告|宣伝|PR|パッケージ|箱|ブランド|販売元|ショップ|LP|サイト|商品ページ|営業|店員|ネット|SNS)の?(?:文言|記載|表記|表現|コピー|宣伝|宣伝文句|謳い文句|うたい文句|キャッチコピー|売り文句|触れ込み|説明|主張|アピール|文句|受け売り|引用)(?:[はがではも]|です|だ|でした|の通り|どおり)|"
    r"(?:キャッチコピー|宣伝文句|謳い文句|うたい文句|売り文句|触れ込み|広告文|PR文|紹介文|公式説明|商品説明文|パッケージ記載)(?:[はがもでは]|です|だ|でした|の通り|どおり)|"
    r"(?:理想|目標|希望|願望|求める)(?:の)?(?:条件|商品|美容液|セラム|化粧水|クリーム|アイテム|形|像)(?:[はがもを]|です|だ|を書|を挙げ)|"
    r"^(?:理想|目標|希望|願望|夢|条件|基準|求める条件|理想形|ベスト|本当)[はがも、，\s]"
)

THIRD_PERSON_EXPERIENCER_RE = re.compile(
    r"(?:友人|友達|友だち|知人|知り合い|母|母親|お母さん|ママ|父|父親|お父さん|パパ|姉|お姉ちゃん|妹|兄|弟|娘|息子|妻|嫁|奥さん|家内|夫|旦那|主人|彼|彼氏|彼女|パートナー|祖母|祖父|家族|親|姉妹|義母|義姉|義妹|親戚|"
    r"同僚|先輩|後輩|上司|部下|先生|店員|スタッフ|販売員|美容部員|BA|メイクさん|ヘアメイク|インフルエンサー|YouTuber|ユーチューバー|モデル|芸能人|女優|タレント|有名人|配信者|"
    r"みんな|皆|別人|他人|他の人|ほかの人|別の人|違う人|第三者|赤の他人|他者|他のユーザー|他の方|周りの人|周囲の人|世間の人|ネットの人|SNSの人|レビュアー|購入者|若い子|若い人|プロ)"
    r"(?:さん|ちゃん|氏|様|達|たち)?(?:[がはもにはで]|だと|なら|の場合|いわく|曰く|からの?|に聞|に使わせ|の(?:肌|髪|体質|顔|手|感想|意見|評価|レビュー|口コミ|話|場合|体験|使用感|お気に入り|おすすめ))|"
    r"(?:乾燥肌|脂性肌|敏感肌|混合肌|普通肌|肌が強い|肌が合う|合う|慣れている|上手な)(?:人|方)(?:[はがもには]|だと|なら|の場合)"
)

SINGLE_OR_CONDITIONAL_TRIAL_RE = re.compile(
    r"初めて(?:使|使用し|塗|試|飲|食|着|履|焼|つけ|付け|開け|開封|買|購入|出し|おろし|手にと|手に取)|"
    r"(?:今日|今朝|昨日|さっき|先ほど)(?:届い|買っ|購入し|開け|開封し)|"
    r"(?:初回|1回目|一回目|初日|使い始め)[はがもでのに]|まだ[1-3一二三]日(?:目)?|"
    r"(?:今まで|これまで|過去に?)?\s*(?:一度|1度|一回|1回)(?:だけ|しか|きり|使っ|試し|塗っ)|たまたま|"
    r"(?:サンプル|試供品|テスター|お試し品)を?(?:使|試|塗|[1一]包|[1一]回)|"
    r"(?:店頭|売り場|売場|カウンター|タッチアップ)(?:で|にて)|手の甲(?:で|に)(?:試した|塗った|出した)だけ|"
    r"(?:[0-9０-９一二三四五六七八九十]+\s*(?:分|時間)|時間)を?(?:置けば|おけば|置いてから|おいてから|置かないと|待てば|待ってから|待たないと|空ければ|あければ|空けてから|あけてから)|"
    r"(?:てから|たあと|た後)(?:なら|であれば|だと|でないと|じゃないと|に限)|"
    r"時間を?かけて|乾か(?:せば|してから|さないと|したあと|した後)|乾いてから|しっかり馴染ませてから|なじませてから|"
    r"(?:ただし|但し)[^。！？!?\n]{0,36}(?:除き|除く|限り|限る|のみ|だけ|場合|選べば|待っ|乾か|少量|薄く|人によ|肌質)|"
    r"(?:場合|とき|時)(?:のみ|だけ|に限|の話)(?:です|だ|[。．！？!?\s]|$)|"
    r"ティッシュ(?:オフ|で押さえ)|スポンジで(?:押さえ|吸い取)|拭き取(?:れば|ったら|ってから|らないと|ると)|"
    r"(?:ごく|ほんの)?(?:少量|少し|米粒大|半滴)(?:だけ)?(?:なら|にすれば|に抑えれば)|"
    r"(?:冬|夏|秋|春|休みの日|休日|マスクしない日)(?:だけ|のみ|以外なら)|"
    r"[一-龠ァ-ヶーA-Za-z0-9０-９]{1,14}以外(?:では|なら|だと|で|は|に|も)|[一-龠ァ-ヶーA-Za-z0-9０-９]{1,16}限定(?:の|です|だ|でした|で)|"
    r"(?:ベッド|枕元|枕|寝室|机|デスク|コンセント)(?:から|を)\s*(?:離れ|降り|出)|"
    r"(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|枚|袋|箱|セット|台|つ)分|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|枚|つ)(?:を|に|で)?\s*(?:つない|繋い|つなげ|繋げ|連結|接続|組み合わせ|束ね|重ね)|つなぎ合わせ|繋ぎ合わせ|継ぎ足し|連結(?:し|して|状態)|"
    r"[一-龠ぁ-んァ-ヶー]{1,12}なければ(?!なら|なり|いけ|ダメ|駄目|無理|不可)|[一-龠ぁ-んァ-ヶー]{1,12}ない限り|"
    r"[一-龠ァ-ヶーぁ-ん]{1,12}(?:えば|(?<!ひ)(?<!引)けば|げば|せば|てば|ねば|べば|めば|(?<!加え)(?<!であ)(?<!なけ)れば)"
)

EXPLICIT_EVERY_MORNING_USE_RE = re.compile(
    r"(?:毎朝|毎日\s*朝の?)\s*(?:の?(?:洗顔後|スキンケア|メイク前)[にで]?\s*)?(?:これ[をがは]?|本品[をがは]?)?(?:使っ|使用し|塗っ|なじませ|つけ|愛用し|助かっ)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)|"
    r"毎日\s*メイク前に\s*(?:これ[をがは]?|本品[をがは]?)?(?:使っ|使用し|塗っ|なじませ|つけ|愛用し)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)|"
    r"(?:朝の?\s*メイク前|朝の?\s*スキンケア)に\s*毎日\s*(?:使っ|使用し|塗っ|なじませ|つけ)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)"
)

EXPLICIT_DAILY_USE_RE = re.compile(
    r"毎日\s*(?:これ[をがは]?|本品[をがは]?)?(?:使っ|使用し|塗っ|なじませ|洗っ|落と|飲ん|出番)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)"
)

NON_DAILY_OR_NON_MORNING_FREQ_RE = re.compile(
    r"週[に一1-6１-６]|週末|平日(?:だけ|のみ|しか)|休日(?:だけ|のみ|しか)|休みの日|仕事のある日|出勤日(?:だけ|のみ|しか)|"
    r"月[に一1-9１-９]|たまに|時々|ときどき|数日に|隔日|[1-9一二三]日おき|イベント|撮影|特別な日|出かける日(?:だけ|のみ|しか)|"
    r"毎晩|夜勤|(?:だけ|しか)(?:使|使用|塗)|"
    r"毎朝[はも]?\s*(?:使わ|使い|塗ら|塗り|使用し|つけ)(?:ない|ません|ず)|毎朝では(?:ない|ありません|なく)"
)

_GENERIC_CATEGORY_DESCRIPTORS = {
    "この", "その", "どの", "あの", "本", "当", "同", "usb", "usb-c", "type-c", "uv", "spf", "cica", "led", "pd", "sns", "ec", "lp", "ai",
    "ビタミン", "レチノール", "シカ", "ヒアルロン", "コラーゲン", "セラミド", "オイル", "ジェル", "フォーム", "ミルク", "ミスト", "バーム",
    "ポンプ", "スポイト", "チューブ", "ボトル", "ジャー", "ガラス", "シリコン", "ナイロン", "メッシュ", "ロング", "ショート", "ミニ",
    "コンパクト", "コードレス", "マグネット", "ワイヤレス", "メンズ", "レディース", "スキンケア", "メイク", "ベース", "ナイト",
    "モーニング", "クリア", "ホワイト", "ブラック",
}

_FW_ALNUM_TRANS = str.maketrans(
    "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ０１２３４５６７８９",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
)


_SAFE_KANJI_CATEGORY_DESCRIPTORS = {
    "今回", "当店", "自社", "弊社", "本品", "当品", "同品", "自分", "手持ち", "愛用", "普段", "毎日", "毎朝", "毎晩",
    "朝用", "夜用", "日中", "保湿", "美白", "薬用", "導入", "発酵", "無添加", "敏感肌", "乾燥肌", "脂性肌", "混合肌", "普通肌",
    "国産", "日本製", "韓国製", "付属", "専用", "別売", "純正", "冷凍",
}


def _has_foreign_named_subject(text: str, target_product: str = "") -> bool:
    if NON_TARGET_REFERENT_RE.search(text):
        return True
    norm_target = re.sub(r"\s+", "", (target_product or "").translate(_FW_ALNUM_TRANS)).lower()
    norm_txt = (text or "").translate(_FW_ALNUM_TRANS)
    m_topic_redef = re.search(
        r"(?:^|[。！？!?\n]\s*)(?:ここからは|ここから先は|(?:この)?(?:対象|洗浄対象|使用対象|説明対象|主語|話題)は)[、，\s]*([一-龠ぁ-んァ-ヶーA-Za-z0-9\-]{1,22}?)(?:について|の説明|のお手入れ|の洗い方|の話|の仕様|のレビュー|の感想|のみ|だけ|です|だ)(?=[。！？!?\s]|$)",
        norm_txt,
    )
    if m_topic_redef:
        redef_np = re.sub(r"^(?:この|当|本|セットの|同梱の|付属の)+", "", m_topic_redef.group(1)).strip().lower()
        redef_core = re.sub(r"本体$", "", redef_np).strip()
        if redef_np not in {"本品", "当商品", "この商品", "商品", "本体"} and (not norm_target or not redef_core or redef_core not in norm_target):
            return True
    for cm in re.finditer(r"([A-Za-z0-9ァ-ヶー一-龠]{1,14})(?:社|ブランド|メーカー|シリーズ|ライン)(?:製|品|の)", norm_txt):
        comp = cm.group(1).lower()
        if comp not in {"自", "当", "同", "本", "この", "その", "御", "弊社", "我が"} and (not norm_target or comp not in norm_target):
            return True
    for vm in re.finditer(r"(?:モデル|タイプ|バージョン|Ver\.?|No\.?|型番)\s*([A-Za-z0-9]+)", norm_txt, re.I):
        vcode = vm.group(1).lower()
        if not norm_target or vcode not in norm_target:
            return True
    if norm_target:
        cat_pat = r"(美容液|セラム|化粧水|ローション|クリーム|パッド|トナーパッド|クレンジング|オイル|バーム|香水|練り香水|サプリ|プロテイン|餃子|冷凍餃子|ケーブル|コード|モバイルバッテリー|バッテリー|パンツ)(?:の?(?:ほう|方))?(?:[はがも]|なら|だと|については|に関しては)"
        for bm in re.finditer(
            rf"(?<![A-Za-z0-9ァ-ヶー])([A-Za-z][A-Za-z0-9.\-]{{0,12}}|[ァ-ヶー]{{2,14}})\s*の?\s*{cat_pat}",
            norm_txt,
        ):
            code = bm.group(1).lower()
            if code not in _GENERIC_CATEGORY_DESCRIPTORS and code not in norm_target:
                return True
        for km in re.finditer(
            rf"(?<![一-龠ぁ-んァ-ヶーA-Za-z0-9])([一-龠]{{2,10}}|ちふれ|なめらか本舗|いち髪)\s*の\s*{cat_pat}",
            norm_txt,
        ):
            kcode = km.group(1).lower()
            if kcode not in _SAFE_KANJI_CATEGORY_DESCRIPTORS and kcode not in norm_target:
                return True
    return False


NEG_COMPLAINT_SENT_RE = re.compile(
    r"よれ(?:ます|まし|た|る|て|やす)|ヨレ(?:ます|まし|た|る|て|やす)|崩れ(?:ます|まし|た|る|て|やす)|浮き(?:ます|まし|た|やす)|浮(?:く|いてしま)|白浮き|"
    r"(?:ベタ|べた|ペタ)つ(?:きまし|きます|いた|いて|く|きが残)|"
    r"焦げ(?:ます|まし|た|る|て|やす)|くっつ(?:きます|きまし|いた|く|いて)|生焼けになり(?:ます|まし|た)|ダマになり(?:ます|まし|た)|ダマにな(?:る|った|って)|"
    r"漏れ(?:ます|まし|た|る|て)|破れ(?:ます|まし|た|る|て)|折れ(?:ます|まし|た|る|て)|割れ(?:ます|まし|た|る|て|やす)|欠け(?:ます|まし|た|る|て|やす)|ヒビが入|ひび割れ|変形し(?:ます|まし|た|て|やす)|変色し(?:ます|まし|た|て|やす)|剥がれ(?:ます|まし|た|る|て|やす)|はがれ(?:ます|まし|た|る|て|やす)|傷つ(?:き|く|い)|断線し(?:ます|まし|た|て)|"
    r"ピンと張|(?<!気を)(?<!胸を)(?<!欲)張(?:ります|りまし|ってしま)|突っ張(?:り|る|っ)|引っ張られ(?:ます|まし|た|る|て)|かさば(?:り|る|っ)|絡ま(?:り|る|っ)|ぐらつ(?:き|く|い)|ガタつ(?:き|く|い)|外れ(?:ます|まし|た|て|やす)|抜け(?:ます|まし|た|て|やす)|倒れ(?:ます|まし|た|る|て|やす)|自立し(?:ません|ない|なかっ)|結露し(?:ます|まし|た|て|やす)|取れ(?:ません|ない|ず)|"
    r"邪魔にな(?:り|る|っ)|硬(?:い|くて|かった)|固(?:い|くて|かった)|縮(?:み|む|ん)|色落ち|透けやす(?:い|く|かった)|傷(?:み|む|ん)|(?<!泡)(?<!水)切れ(?:ます|まし|やす|てしま)|効(?:きません|かない|かず)|熱くな(?:り|る|っ)|"
    r"(?:余裕|ゆとり|たるみ)[がはも]?\s*(?:残ら(?:ない|ず)|残りません|ない|ありません|なく)|ギリギリ|ぎりぎり|パツパツ|ぱつぱつ|カツカツ|かつかつ|垂れ(?:ます|まし|て|る)|"
    r"届(?:きません|かない|かなかっ|かず)|(?<!気)(?<!時間)短(?:いです|いだ|くて|かった)|遅(?:い|かった|くて)|破裂し|爆発し|吹きこぼれ|(?:何度も|何回も).{0,12}(?:すす|洗|拭|塗)|"
    r"乾燥し(?:ます|まし|た|て|やす)|つっぱ(?:り|る|っ)|モロモロが出|ポロポロが出|ムラになり(?:ます|まし|た)|ムラにな(?:る|った|って)|"
    r"(?:乗ら|のら|なじま|馴染ま)(?:ない|なかった|ず|ません|ませんでした)|"
    r"(?:飲み|のみ|使い|つかい|塗り|ぬり|洗い|あらい|持ち|もち|開け|あけ|出し|だし|溶け|とけ|噛み|かみ|切り|きり|拭き|ふき|見|読み|歩き|着|履き|吸い|押し|入れ|取り|落とし|扱い|あつかい)(?:づら|にく)|"
    r"[ァ-ヶー一-龠ぁ-ん]{1,8}づら(?:い|かった|くて|さ)|[ァ-ヶー一-龠ぁ-ん]{1,8}にく(?:い|かった|くて|さ)|"
    r"[一-龠ぁ-んァ-ヶー]{1,10}すぎ(?:ます|まし|た|て|る|な|[。！？!?、，\s]|$)|"
    r"滑りやす(?:い|くな)|滑って危な|ピリつ|ヒリヒリ|かゆくな|荒れ(?:ます|まし|た|てしま)|臭いがきつ|匂いがきつ|臭(?:い|くて|かった)|(?:香り|匂い|におい|臭い)[がはも]?(?:苦手|きつ|強すぎ)|"
    r"壊れ(?:ます|まし|た|て|やす)|詰まり(?:ます|まし|た|やす)|吸(?:わない|いません|わなかっ)|押せ(?:ない|ません|なかっ)|出が悪|液だれ|液漏れ|"
    r"おすすめ(?:でき(?:ない|ません)|し(?:ない|ません)|いたしません)|推奨(?:でき(?:ない|ません)|し(?:ない|ません))|買わない(?:ほう|方)が|買うべきでは|"
    r"困り(?:ます|まし)|困(?:った|る)|足り(?:ない|ません|ず|なかっ)|少なすぎ|多すぎ|薄すぎ|濃すぎ|甘すぎ|辛すぎ|固すぎ|硬すぎ|緩すぎ|ゆるすぎ|短すぎ|(?:ベッド|枕).{0,10}短い|長すぎ|重すぎ|高すぎ|合(?:いません|わない|わなかっ|わず)|"
    r"悪(?:い|かった|くて|く|さ)|最低|最悪|ひどい|酷い|ダメ(?:です|だ|でした|だった|な)|駄目|NG|難点|欠点|弱点|短所|デメリット|ネック|マイナス|不満|不便|不快|不衛生|粗悪|安っぽ|チープ|"
    r"面倒|めんどう|億劫|おっくう|厄介|やっかい|ストレス|手間|残念|イマイチ|いまいち|中途半端|拍子抜け|物足りな|がっかり|ガッカリ|微妙|失敗した(?!くな)|失敗してしま|失敗しま(?:す|した)|失敗例|悪い例|ダメな例|NG例|後悔(?:しま|した|して)|リピ(?:ート)?(?:は|も)?(?:なし|無し|し(?:ない|ません))|二度と買わ|もう買わ(?:ない|ん)|買わなければよかっ|"
    r"(?:乾く|乾かす|なじむ|馴染む|浸透する|吸収される|落ち着く|落ちる|すすぐ|溶ける|解凍する|温まる|冷ます)まで.{0,18}(?:かか|待)|(?:時間|手間)がかか|(?:乾き|なじみ|馴染み|浸透|吸収)が遅|"
    r"(?:すぐ(?:には|に)?|直後は?).{0,18}(?:進め|塗れ|重ねられ|メイクでき|化粧でき|入れられ)(?:ない|ません|ず)|"
    r"何も(?:塗れ|つけられ|重ねられ)(?:ない|ません|ず)|"
    r"(?:下地|ファンデ|ファンデーション|メイク(?!前)|次の工程|次のステップ)[はがもをにへ]?.{0,10}(?:塗れ|進め|重ねられ)(?:ない|ません|ず)|"
    r"入ら(?:ない|ず|なかっ)|入り(?:ません|ませんでした)|水っぽ|油っぽ|べちゃ|ベチャ|ギトギト|パサつ|パサパサ|ボソボソ|固くな|硬くな|生ぬる|ぬるつ|ヌルつ|すすぎ残|"
    r"(?:汚れ|メイク|化粧|マスカラ|ファンデ|油汚れ|ぬめり|ヌメリ|泡)[がはも]?.{0,10}落ち(?:ません|ない|ず|にく)|別売(?:り)?|"
    r"干渉することがある|届かないこと|夜しか使え"
)

POS_RELIEF_SENT_RE = re.compile(
    r"ベタつかず|ベタつかない|べたつかず|べたつかない|ペタつかず|ペタつかない|"
    r"よれない|よれず|ヨレない|ヨレず|(?:ノリ|のり)が良|すぐ下地|手放せない|邪魔になら|"
    r"使いやすい|飲みやすい|洗いやすい|持ちやすい|溶けやすい|助かる|好き|良い|いい|満足|快適|ラク|泡切れ|水切れ|"
    r"広がり|広がって|ジューシー|パリパリ|パリッと|張らない|断線しにく|温められ|温めるだけ|解凍してから|ぴったり|清潔|"
    r"洗える|ダマにならない|ダマにならず|結露しない|においが気にならない|さらっと|サラッと|なじみが良|なじみが早|すっとなじ|スッとなじ|伸びが良|伸びがいい|なめらか|濃厚"
)

ADVERSATIVE_CONCESSION_RE = re.compile(
    r"^(.*?(?:と思っ(?:た|てい)|と期待し|と聞(?:いた|き)|と書いてあっ|と見(?:た|て)|という口コミ|という声|という評判|と評判|と宣伝|らしい|とのこと|と謳っ|分からな|わからな|試していな|使っていな|未確認|不明)[^。！？!?\n]{0,14}?(?:けど|けれど|けれども|が|のに|ものの))[、，\s]*(.+)$"
)

SKILLET_CANNOT_OMIT_PRED_RE = re.compile(
    r"(?:なし|無し|抜き)(?:では|だと|の場合|ではうまく).{0,22}(?:焼け(?:ない|ません|ず)|作れ(?:ない|ません)|調理でき(?:ない|ません)|でき(?:ない|ません)|不可|無理|ダメ|駄目|NG|焦げ|こげ|くっつ|張り付|貼り付|破れ|生焼け|パサつ|固くな|硬くな|失敗|美味しくな|おいしくな)|"
    r"(?:なし|無し|抜き)[はがも]\s*(?:不可|無理|ダメ|駄目|NG|禁止|厳禁|おすすめしません|推奨しません)|"
    r"(?:不要|不必要|なし|無し|いらず|要らず)(?:では|じゃ|という?わけでは|という?わけじゃ|とは)(?:ない|ありません|ないです|言え(?:ない|ません)|いえ(?:ない|ません)|限ら(?:ない|ません)|思(?:わない|いません|えない|えません))|"
    r"(?:いらない|要らない|使わない|入れない|加えない|ひかない|引かない)(?:わけでは|わけじゃ|とは)(?:ない|ありません|言え|いえ|限ら)|"
    r"(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)(?:ずに?|ないで|なくても|ないまま|なくちゃ|なくては).{0,24}(?:ことは?でき(?:ない|ません)|焼け(?:ない|ません)|作れ(?:ない|ません)|調理でき(?:ない|ません)|不可|無理|ダメ|駄目|NG|いけ(?:ない|ません)|なら(?:ない|ず)|なり(?:ません)|わけ(?:では|じゃ)(?:ない|ありません)|焦げ|こげ|くっつ|張り付|貼り付|破れ|生焼け|パサつ|固くな|硬くな|失敗)|"
    r"(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)?(?:なければ|なくては|ねば|ないことには).{0,18}(?:いけ(?:ない|ません)|なら(?:ない|ず)|なり(?:ません)|ダメ|駄目|無理|不可|焼け(?:ない|ません)|作れ(?:ない|ません)|焦げ|こげ|くっつ|張り付|貼り付|生焼け|パサつ|固くな|硬くな|失敗)|"
    r"(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)?ないと(?!き|ころ)(?:.{0,18}(?:いけ(?:ない|ません)|なら(?:ない|ず)|なり(?:ません)|ダメ|駄目|無理|不可|焼け(?:ない|ません)|作れ(?:ない|ません)|調理でき|焦げ|こげ|くっつ|張り付|貼り付|破れ|生焼け|パサつ|固くな|硬くな|失敗)|$|ので|から)"
)

SKILLET_UNCERTAINTY_VETO_RE = re.compile(
    r"分か(?:りません|らない)|わか(?:りません|らない)|不明|未確認|試してい(?:ません|ない)|試してな|使って(?:いません|いない)|焼いて(?:いません|いない)|"
    r"かどうか|(?:でしょうか|ですか|ますか|かな|かしら)[。．？?\s]*$|[？?]\s*$|かもしれ|"
    r"(?:嘘|ウソ|うそ|デマ|間違い|誤り|誇張|事実では|本当では|信用でき)|"
    r"(?:と聞(?:いた|きまし)|らしい(?:です)?|とのこと(?:です)?|そうで(?:す|した)|と期待し)"
)


def extract_affirmed_clause(s: str) -> str:
    """
    When a sentence starts with a hearsay/untested/uncertainty concession ('〜か分からないけど、B', '〜と聞いたけど、B'),
    returns ONLY the speaker-affirmed main clause B so unverified positive words inside A never leak into pos_sents.
    """
    st = strip_negated_correction_spans((s or "").strip())
    m_adv = ADVERSATIVE_CONCESSION_RE.match(st)
    if m_adv:
        pre, main_cl = m_adv.group(1), m_adv.group(2).strip()
        if re.search(r"分からな|わからな|試してい|使っていな|未確認|不明|と聞(?:いた|き)|と書いてあっ|という口コミ|という評判|と宣伝|らしい|とのこと|と謳っ|と期待し", pre):
            return main_cl
    return st


GENERAL_ADVERSATIVE_RE = re.compile(
    r"^(.+?(?:けど|けれど|けれども|ですが|ますが|ものの|とはいえ|(?<!いい)のに|(?:ない|ました|でした|かった)が[、，]|[、，]\s*(?:ただ|しかし|でも)))[、，\s]*(.+)$"
)

SUBORDINATED_POS_TAIL_RE = re.compile(
    r"^[」』”\"）)\s]*(?:と(?!ころ|き)|って|のか|かどうか|か(?!ら)|からといって|からって|にせよ|にしろ|に越したことはな|なら|たら|れば|のなら|とすれば|としたら|のであれば|であれば|"
    r"(?:とき|時|こと|日|場合|箇所|部分|人|肌質)も(?:ある|あり|あっ|いる|いま)|どころか|ように(?!なっ|なり)|"
    r"みたい|よう(?:です|だ|な)|(?:ような)?気が|そう(?:です|だ|で|な)|らし(?:い|く)|はず|わけ|つもり|予定|だろう|でしょう|まい|という|といった|との|"
    r"(?:のは|のが|のを|ことは|ことが|ことを)(?![^。！？!?\n]{0,14}(?:助か|嬉し|うれし|良|いい|最高|ありがた|好き|気に入|便利|ラク|楽)))"
)

_QUOTED_POS_DENIAL_TAIL_RE = re.compile(r"^[」』”\"]+\s*(?:[はがも]|なんて|など)")

_POS_INFLECTION_PREFIX_RE = re.compile(
    r"^(?:いです|い|かった|かったです|くて|く|ます|ました|ません|ませんでした|ない|なかった|ず|る|た|て|で|だ|です)+"
)


def _has_affirmed_unsubordinated_positive(text: str) -> tuple[bool, bool]:
    """
    Returns (has_any_pos_token, has_affirmed_pos_token).
    In head-final Japanese, if every positive token ('よれない', 'ベタつかない', etc.) is followed by a subordinating
    complementizer/conditional/evidential/occasional ('と...', 'なら...', 'のか...', 'ときもある...', 'ように...'),
    it is an embedded/restricted proposition and NOT speaker-affirmed habitual performance!
    """
    matches = list(POS_RELIEF_SENT_RE.finditer(text)) + list(POSITIVE_NIKUI_RE.finditer(text))
    if not matches:
        return False, False
    for m in matches:
        tail = text[m.end():]
        inflected_tail = _POS_INFLECTION_PREFIX_RE.sub("", tail)
        if not SUBORDINATED_POS_TAIL_RE.search(inflected_tail) and not _QUOTED_POS_DENIAL_TAIL_RE.search(inflected_tail):
            return True, True
    return True, False


_ALLOWED_CREASE_SUBJECTS = {
    "ファンデ", "ファンデーション", "メイク", "お化粧", "化粧", "ベースメイク", "ベース", "下地", "化粧下地",
}
_ALLOWED_APPAREL_CREASE_SUBJECTS = {"首元", "襟", "襟元", "袖", "生地", "シルエット"}
_ALLOWED_NONSTICKY_SUBJECTS = {
    "肌", "お肌", "顔", "頬", "表面", "仕上がり", "後肌", "使用感", "塗り心地", "つけ心地", "使い心地",
    "液", "中身", "テクスチャ", "テクスチャー", "これ", "本品", "当商品", "セラム", "美容液", "化粧水",
    "ローション", "パッド", "トナーパッド", "クリーム", "ジェル", "ミルク", "オイル", "バーム",
}


def _extract_head_subject(raw_subj: str) -> str:
    s = re.sub(r"^.*(?:ても|でも|にも|から|ので|たら|れば|前に|後に?|時に?|とき|、|，|\s)", "", raw_subj or "").strip()
    s = re.sub(
        r"^(?:(?:私|わたし|自分|この|その|手持ち|普段|いつも|愛用)の|毎朝|毎日|毎晩|朝|夜|日中|夕方|いつも|普段|全然|まったく|全く|ほとんど|ほぼ|ぜんぜん|やっぱり|やはり|ほんとに|本当に|正直|実際|上から|あとから|後から|塗ったあと|塗った後)+",
        "",
        s,
    ).strip()
    return s


def _has_mismatched_predicate_subject(text: str, target_product: str = "") -> bool:
    norm_target = re.sub(r"\s+", "", (target_product or "").translate(_FW_ALNUM_TRANS)).lower()
    is_apparel = bool(re.search(r"シャツ|パンツ|ニット|服|トップス|ワンピ", target_product or ""))
    txt = text or ""
    if re.search(
        r"(?:アイライン|アイシャドウ|アイメイク|マスカラ|眉毛|まゆげ|眉|リップ|口紅|グロス|チーク|前髪|髪|髪の毛|メガネ|眼鏡|マスク)(?:の|にも|も|が|は)\s*(?:邪魔になら|(?:ノリ|のり)が良)",
        txt,
    ):
        return True
    subj_span = r"([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,22}?)"
    for cm in re.finditer(
        rf"{subj_span}(?:[がは]|(?<![にてで])も)\s*(?:よれ|ヨレ|崩れ|浮き|にじま|滲ま)(?:ない|ず|にく|ません|なかっ)",
        txt,
    ):
        subj = _extract_head_subject(cm.group(1))
        if not subj:
            continue
        if subj in _ALLOWED_CREASE_SUBJECTS:
            continue
        if is_apparel and subj in _ALLOWED_APPAREL_CREASE_SUBJECTS:
            continue
        return True
    for sm in re.finditer(
        rf"{subj_span}(?:[がは]|(?<![にてで])も)\s*(?:ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|ベタつきません|べたつきません|ペタつきません|さらっと|サラッと)",
        txt,
    ):
        subj = _extract_head_subject(sm.group(1))
        if not subj:
            continue
        if subj in _ALLOWED_NONSTICKY_SUBJECTS or (norm_target and subj.lower() in norm_target):
            continue
        return True
    return False


PART_ONLY_SCOPE_RE = re.compile(
    r"(?:フタ|ふた|蓋|キャップ|パッキン|飲み口|ストロー|スリーブ|カバー|ケース|ポーチ|収納袋|外箱|パッケージ|ソーサー|コースター|スプーン|すぷーん|マドラー|お皿|おさら|皿|さら|小皿|受け皿|トレイ|トレー|茶こし|茶漉し|アタッチメント|ノズル|ブラシ|パーツ|部品|付属品)(?:だけ|のみ|しか|ばかり|に限|について|に関して|のお手入れ|の洗い方|の説明|の仕様|の話|の注意)|"
    r"(?:フタ|ふた|蓋|キャップ|パッキン|飲み口|ストロー|スリーブ|ソーサー|コースター|スプーン|すぷーん|マドラー|お皿|おさら|皿|さら|小皿|受け皿|トレイ|トレー|茶こし|茶漉し|カバー|ケース|ポーチ|収納袋|外箱|箱|パッケージ|梱包|洗濯ネット|ネット|ハンガー|タグ|計量スプーン|シェイカー|スパチュラ|ピンセット|パーツ|部品|付属品)(?:[はがもを]|については?|に関しては?)[、，\s]*(?:家庭用|業務用)?(?:食洗機|電子レンジ|レンジ|洗濯機|丸洗い|洗え|洗い流|軽量|軽く|軽い|自立)|"
    r"(?:付属品|別売(?:り)?品?|おまけ|同梱品|(?:付属|別売り?|おまけ|同梱)の[一-龠ぁ-んァ-ヶーA-Za-z0-9\-]{1,16})(?:[はがもをの]|なら|だと|については?|に関しては?|だけ|のみ|しか|に限|です|だ|[。！？!?、，\s]|$)|"
    r"(?:付属|別売り?|おまけ|同梱)[一-龠ぁ-んァ-ヶーA-Za-z0-9\-]{1,16}(?:[はがもを]|なら|だと|については?|に関しては?|だけ|のみ|しか|に限|です|だ)|"
    r"(?:食洗機|レンジ|電子レンジ|洗濯機|丸洗い)[^。！？!?\n]{0,16}(?:なの|できるの|洗えるの|使えるの|対応(?:なの)?)\s*は\s*(?:フタ|ふた|蓋|キャップ|パッキン|カバー|ケース|ポーチ|収納袋|ソーサー|コースター|スプーン|すぷーん|マドラー|お皿|おさら|皿|さら|小皿|受け皿|トレイ|トレー|パーツ|部品|付属品|付属の)|"
    r"本体(?:は|が|も)[^。！？!?\n]{0,18}(?:不可|非対応|禁止|NG|ダメ|手洗い|(?:洗え|使え|入れられ|温められ)(?:ません|ない|ず))|本体以外"
)

AFF_BED_LOCUS_RE = re.compile(
    r"(?:ベッド|枕元|寝室)(?:で(?!は?(?:なく|じゃなく))|の上で|でも|の(?:枕元|上|中)で|のコンセント[がはも]?.{0,18}?(?:遠くても|離れていても|ても|ので|から))|"
    r"枕から遠く?ても|枕から遠い(?:ので|から)"
)

AFF_BED_MOVEMENT_RE = re.compile(
    r"(?:^|[、，\s]|で|でも|の上で|ても|ので|から)\s*(?:寝返りを?(?:打っ|うっ)(?:ても|た時[にでもも]?|たとき[にでもも]?)|動いても|ゴロゴロしても)|"
    r"(?:^|[、，\s]|で|でも|の上で|ながら)\s*(?:スマホ|スマートフォン|iPhone|携帯|端末|手元|手|体|身体)を\s*(?:動かしても|動かした時[にでもも]?|動かしたとき[にでもも]?)|"
    r"(?:ベッド|枕元|寝室)(?:で|でも|の上で)\s*動かしても|"
    r"(?:^|[、，\s]|で|でも|の上で|ながら)\s*(?:体の?向き|寝る向き|向き|姿勢|体勢)を\s*(?:変えても|変えた時[にでもも]?|変えたとき[にでもも]?)"
)

_CABLE_SLACK_PRED_CORE_PAT = (
    r"(?:^|[、，\s]|ても|でも|時に?|ときに?|ので|から)\s*(?:(?:(?:この|本品の)?(?:充電)?(?:コード|ケーブル))(?:が|は|も)\s*)?(?:ピンと)?(?:張ら(?:ない|ず|なく)|突っ張ら(?:ない|ず|なく)|引っ張られ(?:ない|ず|なく))|"
    r"(?:^|[、，\s]|ても|でも|時に?|ときに?|ので|から)\s*(?:(?:(?:この|本品の)?(?:充電)?(?:コード|ケーブル)(?:の長さ)?|長さ)(?:に|には|の|も)\s*)?(?:余裕|ゆとり|たるみ)(?:が|も)\s*(?:あり(?:ます|ました)|ある(?!か|とは|と(?:思|聞|言|書)|わけ|はず|よう|みたい|そう|なら|たら|れば|のに|けど|が)|残(?:り(?:ます|ました)|る(?!か|とは|と(?:思|聞|言|書)|わけ|はず|よう|みたい|そう|なら|たら|れば|のに|けど|が)|って))|"
    r"(?:^|[、，\s]|ても|でも|時に?|ときに?|ので|から)\s*(?:(?:(?:この|本品の)?(?:充電)?(?:コード|ケーブル))(?:が|は|も)|(?:手元|枕元|ベッドの上)(?:まで|に|へ))\s*(?:(?:余裕|ゆとり)を?もって|しっかり|ちゃんと|十分|らくに|楽に|余裕で)\s*届(?:き(?:ます|ました)|く(?!か|とは|と(?:思|聞|言|書)|わけ|はず|よう|みたい|そう|なら|たら|れば|のに|けど|が))"
)

_MATRIX_SLACK_END_PAT = (
    r"\s*(?:です|だ|ね|よ|よね|"
    r"(?:ところ|の|こと|点)[がもは]\s*(?:好き|良|いい|最高|助か|嬉し|うれし|気に入|便利|快適|ラク|楽)[^。！？!?\n]{0,12}|"
    r"(?:し|ので|から)[、，\s]*(?:快適|助か|使いやす|良|いい|最高|ラク|楽|ストレスがな|安心)[^。！？!?\n]{0,16})?\s*$"
)

AFF_CABLE_SLACK_PRED_RE = re.compile(_CABLE_SLACK_PRED_CORE_PAT)
AFF_CABLE_SLACK_MATRIX_RE = re.compile(rf"(?:{_CABLE_SLACK_PRED_CORE_PAT}){_MATRIX_SLACK_END_PAT}")

CABLE_ENV_MOD_OR_EXT_VETO_RE = re.compile(
    r"延長(?:用|の|コード|ケーブル|タップ|アダプタ|コネクタ|し|して|すれ)|(?:コード|ケーブル)を?延長|電源タップ|テーブルタップ|マルチタップ|タコ足|たこ足|変換アダプタ|中継|"
    r"(?:コンセント|差し込み口|差込口|電源|USBポート)(?:の|から)?\s*(?:すぐ)?(?:横|隣|近く|そば|傍|真横|真下|目の前|手元)|(?:コンセント|差し込み口|電源|USBポート)が\s*(?:すぐ)?近(?:い|く)|"
    r"(?:コンセント|差し込み口|差込口|電源|USBポート)[がはも]?\s*(?:枕元|ベッド|ヘッドボード|フレーム|サイドテーブル|手元)(?:に|へ|の横に?|の近くに?|のフレームに?|の宮に?)\s*(?:内蔵|搭載|付属|設置|備え付け|あり|ある|付い|つい)|"
    r"(?:枕元|ベッド|ヘッドボード|フレーム|サイドテーブル)に\s*(?:内蔵|搭載|付属|設置|備え付け)?(?:された|の)?\s*(?:コンセント|差し込み口|電源|USBポート)[がはも]?\s*(?:内蔵|搭載|あり|ある|付い|つい)?|"
    r"(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|セット|つ)分|(?:合計|総計|トータル)の?長さ|"
    r"(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|つ)(?:を|に|で)?\s*(?:つない|繋い|つなげ|繋げ|連結|接続|組み合わせ|束ね)|つなぎ合わせ|繋ぎ合わせ|継ぎ足し|(?:別の|他の|もう[1一]本の?)(?:線|コード|ケーブル)を?\s*(?:足し|つない|繋い|追加)|連結(?:し|して|状態)|"
    r"(?:コンセント|差し込み口|差込口|電源|充電器|アダプタ|ベッド|枕|机|家具)(?:を|の位置を?|の場所を?)\s*[^。！？!?\n]{0,12}(?:移動|移設|増設|変更|近づけ|寄せ|動かし|変え)|"
    r"位置(?:に|へ|を)\s*[^。！？!?\n]{0,16}(?:移動|移設|変更|変え|動かし)|"
    r"固定(?:し|して|すれ)|クリップで留|ホルダーで留"
)

PB_NON_DIRECT_OR_INPUT_VETO_RE = re.compile(
    r"入力(?:端子|専用|のみ|ポート|用)|蓄電|(?:本品|本製品|このバッテリー|当製品|当商品|モバイルバッテリー|バッテリー|予備電池|充電池|本体)(?:を|への?|に|用の?|のみの?|だけの?)\s*(?:充電|給電|蓄電)|"
    r"(?:スマホ|スマートフォン|iPhone|携帯|端末|パソコン|PC|Mac|iPad|タブレット|充電器|アダプタ|コンセント)から[^。！？!?\n]{0,20}(?:充電|給電|蓄電)|"
    r"(?:充電|給電)(?:されるの|できるの|可能なの|先|対象)は[^。！？!?\n]{0,20}(?:本品|本製品|本体|バッテリー|予備電池|充電池|イヤホン|パソコン|PC|タブレット|時計|ウォッチ)|"
    r"ワイヤレス|MagSafe|マグセーフ|Qi|置くだけ|(?:コード|ケーブル)(?:不要|いらず|要らず|なし|無し)なのは|"
    r"(?:ケーブル|コード)(?:内蔵|一体|付き|付属|を引き出し|を伸ばし|が伸び|が必要|を?使(?:い|う|っ)|で接続|を?挿し)|"
    r"別途(?:ケーブル|コード)|ポートを?(?:内蔵|搭載)|"
    r"折りたたみ(?:式|の)?(?:スタンド|ACプラグ|プラグ|傘|かさ|ケース|ポーチ|スマホ|スマートフォン|携帯|バッグ)|スタンド(?:付き|内蔵|一体)|ACプラグ",
    re.I,
)

AFF_FOLDING_CONN_NP_RE = re.compile(
    r"折りたたみ(?:式)?(?:の)?\s*(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力)?(?:端子|コネクタ)(?!用|カバー|キャップ)|"
    r"(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力)?(?:端子|コネクタ)が\s*折りたたみ(?:式)?",
    re.I,
)

AFF_DIRECT_PLUG_CONN_NP_RE = re.compile(
    r"折りたたみ(?:式)?(?:の)?\s*(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力)?(?:端子|コネクタ)(?!用|カバー|キャップ)|"
    r"(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力)?(?:端子|コネクタ)が\s*折りたたみ(?:式)?|"
    r"直挿し(?:式|型|タイプ)?(?:の)?\s*(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力)?(?:端子|コネクタ)|"
    r"(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力)?(?:端子|コネクタ)(?:を|が)\s*(?:本体に)?(?:内蔵|一体)",
    re.I,
)

AFF_DIRECT_PLUG_ACTION_RE = re.compile(
    r"(?:^|[、，\s]|で|から|ので|し|て)\s*(?:(?:スマホ|スマートフォン|iPhone|携帯|端末)(?:に|へ)[、，\s]*)?(?:直接|そのまま)?挿すだけで[、，\s]*(?:そのまま)?(?:(?:スマホ|スマートフォン|iPhone|携帯|端末)[をがも]?\s*)?(?:充電|給電)(?:でき(?:ます|る)|可能|OK)(?!か|とは|わけ|はず)|"
    r"(?:スマホ|スマートフォン|iPhone|携帯|端末)(?:に|へ)[、，\s]*直挿し(?:で|でき|可能|対応|充電)|"
    r"(?:^|[、，\s]|された|した|で|の)\s*(?:ケーブル|コード)(?:不要|いらず|要らず|無し|なし)(?!なのは|のは|とは|か|では|じゃ|という)",
    re.I,
)


def _strip_snippet_label_prefix(line: str) -> str:
    return re.sub(
        r"^(?:肯定根拠原文|仕様・観察原文|注意点・制約原文|禁止・非対応条件|口コミ|レビュー|仕様|特徴|説明)\s*[:：]\s*",
        "",
        line or "",
    ).strip("「」 　")


def _has_bound_direct_plug_powerbank(sents: list[str], full_raw_text: str = "") -> tuple[bool, bool]:
    joined_usable = "\n".join(sents)
    full_blob = f"{full_raw_text}\n{joined_usable}"
    if PB_NON_DIRECT_OR_INPUT_VETO_RE.search(full_blob) or PART_ONLY_SCOPE_RE.search(full_blob):
        return False, False
    allowed_phone_targets = {"スマホ", "スマートフォン", "iphone", "携帯", "スマホ本体", "スマートフォン本体", "iphone本体", "携帯本体"}
    for pm in re.finditer(r"([一-龠ぁ-んァ-ヶーA-Za-z0-9\-]{1,20})(?:に|へ)[、，\s]*(?:直接|そのまま)?(?:挿|差し込|接続し)", full_blob):
        pt = re.sub(r"^.*(?:で|から|ので|ても|、|，|\s)", "", pm.group(1)).strip().lower()
        if pt and pt not in allowed_phone_targets:
            return False, False
    for rm in re.finditer(
        r"(?:充電されるの|給電されるの|充電できるの|給電できるの|充電可能なの|充電先|給電先|充電対象|給電対象|差し込む先|挿す先|接続先)は[、，\s]*([一-龠ぁ-んァ-ヶーA-Za-z0-9\-]{1,24})|"
        r"([一-龠ぁ-んァ-ヶーA-Za-z0-9\-]{1,20})(?:への|用の)\s*(?:充電|給電)",
        full_blob,
    ):
        rt = re.sub(r"(?:です|だ|でした)$", "", (rm.group(1) or rm.group(2) or "").strip()).strip().lower()
        if rt and rt not in allowed_phone_targets:
            return False, False

    pb_pure_spec_re = re.compile(
        r"^(?:(?:価格|定価|税込|容量|重さ|重量|出力)\s*[:：]?\s*)?(?:(?:税込\s*)?[0-9０-９,，.]+\s*(?:円(?:\s*[（(]税込[)）])?|mAh|mah|g|Wh|W)[\s　/／・]*)+$",
        re.I,
    )
    pb_conn_builtin_sent_re = re.compile(
        r"^(?:折りたたみ(?:式)?(?:の)?|直挿し(?:式|型|タイプ)?(?:の)?)\s*"
        r"(?:(?:USB(?:[\s\-]*Type)?[\s\-]*C|Type[\s\-]*C|Lightning|ライトニング)[\s\-]*)?(?:出力(?:用)?)?(?:端子|コネクタ)"
        r"(?:を|が)\s*(?:本体に)?(?:内蔵|一体(?:化)?|搭載)(?:された|した|の)?"
        r"(?:\s*(?:コード|ケーブル)(?:不要|いらず|要らず|なし|無し)の\s*(?:小型)?モバイルバッテリー|しています|です|だ)?$",
        re.I,
    )
    pb_plug_charge_sent_re = re.compile(
        r"^(?:(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:に|へ)[、，\s]*)?(?:直接|そのまま)?挿すだけで[、，\s]*(?:そのまま)?"
        r"(?:(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:を|に|へ)\s*)?(?:充電|給電)(?:できます|できる|可能です|可能|OK(?:です)?)$",
        re.I,
    )
    pb_phone_target_sent_re = re.compile(
        r"^(?:(?:充電されるの|給電されるの|充電できるの|給電できるの|充電先|給電先|充電対象|給電対象|差し込む先|挿す先|接続先)は[、，\s]*(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:です|だ)|"
        r"(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:への|に|を)\s*(?:充電|給電)(?:する(?:ため)?の?(?:もの|仕様|専用)?|専用|用)(?:です|だ))$",
        re.I,
    )
    pb_bag_sent_re = re.compile(
        r"^(?:小さい|小さめの|ミニ)?(?:バッグ|カバン|ポーチ)にも?(?:すっきり)?(?:入る|入ります|収まる|収まります|入れやすい(?:です)?)$"
    )
    pb_thick_case_caveat_sent_re = re.compile(
        r"^(?:極端に)?厚い(?:スマホ)?ケース(?:だと|では|の場合)[、，\s]*端子が(?:干渉|当た|届かない)[^。！？!?\n]{0,30}$"
    )
    for raw_line in _rejoin_incomplete_retraction_sents([_strip_snippet_label_prefix(x) for x in re.split(r"[。！？!?\n\r]+", full_blob) if _strip_snippet_label_prefix(x)]):
        st = strip_negated_correction_spans(raw_line)
        if not st:
            continue
        if _is_pure_price_cap_only_meta_sentence(st) or _is_pure_truth_assurance_sentence(st):
            continue
        if EC_SEO_SPAM_RE.search(st) and not NEG_COMPLAINT_SENT_RE.search(st) and not PROHIBITION_SENT_RE.search(st):
            continue
        st_norm = _norm_cap_numeric_str(st)
        if not (
            pb_pure_spec_re.match(st_norm)
            or pb_conn_builtin_sent_re.match(st)
            or pb_plug_charge_sent_re.match(st)
            or pb_phone_target_sent_re.match(st)
            or pb_bag_sent_re.match(st)
            or pb_thick_case_caveat_sent_re.match(st)
        ):
            return False, False

    is_folding = bool(AFF_FOLDING_CONN_NP_RE.search(joined_usable))
    if "折りたたみ" in full_blob and not is_folding:
        return False, False
    if AFF_DIRECT_PLUG_CONN_NP_RE.search(joined_usable) and AFF_DIRECT_PLUG_ACTION_RE.search(joined_usable):
        return True, is_folding
    return False, False


def _has_non_target_mug_appliance_subject(sents: list[str], full_raw_text: str = "") -> bool:
    full_blob = f"{full_raw_text}\n" + "\n".join(sents)
    if PART_ONLY_SCOPE_RE.search(full_blob):
        return True
    app_pat = re.compile(
        r"(?:家庭用|業務用の?)?\s*(?:食洗機|食器洗い乾燥機|電子レンジ|レンジ|丸洗い)(?:で(?:も|そのまま)?|に(?:も|そのまま)?|[・/／とやも])?"
    )
    pred_pat = re.compile(
        r"そのまま|洗え(?:ます|る|て)|洗浄でき(?:ます|る)|使え(?:ます|る|て)|使用(?:でき(?:ます|る)|可能(?:です)?|可(?:です)?|OK(?:です)?)|"
        r"入れられ(?:ます|る)|入(?:り(?:ます)|る高さ(?:です)?|る)|温められ(?:ます|る)|温め可能(?:です)?|加熱でき(?:ます|る)|"
        r"対応(?:し(?:てい(?:ます|る)|ます)|してい(?:ます|る)|可能(?:です)?|品(?:です)?|です)?|OK(?:です)?|可(?:です)?|"
        r"持ち手(?:に|が|も)?(?:指が[3三３]本入(?:っ|る|り)(?:て)?|(?:握り|持ち)やす(?:い|く|くて))|洗いやす(?:い|く|くて)(?:し)?"
    )
    allowed_residual_re = re.compile(
        r"^(?:(?:毎日|普段(?:から)?)\s*)?(?:(?:(?:この|本|当)?(?:白い|黒い|陶器の?)?(?:(?:マグカップ|マグ|カップ|コップ)(?:本体)?|本体|本品|当商品|この商品|商品|これ|器))(?:は|が|も|を|なら|でも|については|に関しては)?\s*)?$"
    )
    mug_grip_or_wash_sent_re = re.compile(
        r"^(?:(?:この|本品の)?(?:白い|黒い|陶器の?)?(?:(?:マグカップ|マグ|カップ|コップ)(?:本体)?|本体|本品|これ)(?:は|の|も)\s*)?"
        r"(?:持ち手(?:が|は|も)\s*(?:握りやすい|持ちやすい)(?:です|だ)?|持ち手に指が[3三３]本入(?:って|り)[、，\s]*(?:洗いやすい|握りやすい|持ちやすい)?(?:です|だ)?|(?:すっきり)?洗いやすい(?:です|だ)?)$"
    )
    mug_self_topic_or_spec_re = re.compile(
        r"^(?:(?:【公式】\s*)?(?:白い|黒い|陶器の?)?\s*(?:マグカップ|マグ|カップ)\s*(?:(?:[1-9][0-9]{0,4}(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:ml|mL|L))?(?:\s*送料無料)?(?:\s*税込\s*[1-9][0-9,，]+\s*円)?|"
        r"(?:満水容量|実用容量|実容量|適正容量|定格容量|実質容量|内容量|容量)?\s*(?:[はが:：＝=]\s*)?(?:[1-9][0-9]{0,4}(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:ml|mL|L)(?:です|だ)?|"
        r"(?:価格|税込)?\s*(?:[はが:：＝=]\s*)?[1-9][0-9,，]+\s*円(?:\s*[（(]税込[)）])?(?:です|だ)?|"
        r"(?:対象|洗浄対象)は[、，\s]*(?:この)?(?:マグカップ|マグ)(?:本体)?(?:です|だ)|"
        r"(?:この)?(?:マグカップ|マグ)(?:本体)?(?:について|のお手入れ(?:方法)?|の説明)(?:です|だ)?)$"
    )
    for line in _rejoin_incomplete_retraction_sents([_strip_snippet_label_prefix(x) for x in re.split(r"[。！？!?\n\r]+", full_blob) if _strip_snippet_label_prefix(x)]):
        st = strip_negated_correction_spans(line)
        if not st:
            continue
        if _is_pure_price_cap_only_meta_sentence(st) or _is_pure_truth_assurance_sentence(st):
            continue
        if EC_SEO_SPAM_RE.search(st) and not PART_ONLY_SCOPE_RE.search(st) and not NEG_COMPLAINT_SENT_RE.search(st) and not PROHIBITION_SENT_RE.search(st):
            continue
        if re.search(r"食洗機|食器洗い乾燥機|電子レンジ|レンジ|丸洗い", st):
            rem = app_pat.sub(" ", st)
            rem = pred_pat.sub(" ", rem)
            rem = re.sub(r"[、，\s・/／]+", "", rem)
            if not allowed_residual_re.match(rem):
                return True
        elif not (mug_grip_or_wash_sent_re.match(st) or mug_self_topic_or_spec_re.match(_norm_cap_numeric_str(st))):
            return True
    return False

NON_BED_SLACK_DOMAIN_RE = re.compile(
    r"バッテリー|電池|残量|充電残量|声|音声|音|アラーム|電波|Wi-?Fi|ワイファイ|通信|回線|無線|Bluetooth|光|明かり|照明|風|エアコン|香り|匂い|"
    r"予算|金額|価格|値段|お財布|財布|時間|気持ち|心|体力|容量|メモリ|ストレージ|電力|出力|ワット|机|デスク|テーブル|床|フロア|リビング|ソファ|車|車内|車載|後部座席|職場|オフィス|カバン|バッグ|ポーチ|収納|"
    r"スペース|場所|広さ|幅|奥行き|高さ|サイズ|大きさ|重さ|数|口数|ポート|在庫|納期|日程|期間|シーツ|布団|毛布|マットレス"
)

AFF_THAW_PLATE_ACTION_RE = re.compile(
    r"お皿に(?:(?:出し|盛っ|移し)(?:ます|て(?:から|食べ|お召し上がり|ください|下さい)?)|(?:出す|盛る|移す)だけ(?:です|だ)?)"
)

AFF_THAW_SLICE_ACTION_RE = re.compile(
    r"切り分け(?:ます|て(?:から|食べ|お皿|出し|盛っ|お召し上がり|ください|下さい)?|られ(?:ます|る)|るだけ(?:です|だ)?)"
)

THAW_EXTRA_STEP_OR_COOK_VETO_RE = re.compile(
    r"[0-9０-９]+\s*(?:分|秒)|した後に?|したあと|その後|そのあと|解凍後|次に|続いて|さらに|追加で|"
    r"してから.{0,18}(?:置|休ま|温め|焼|加熱|冷や|湯煎|湯せん)|"
    r"オーブン|トースター|電子レンジ|レンジ|フライパン|鍋|湯煎|湯せん|ボイル|加熱|温め|焼(?:き|い|く|け)|蒸し|揚げ|煮|炙り|バーナー|"
    r"解凍(?:しな|せず|不要|禁止|する必要)|そのまま食べ(?:ないで|るのは禁止|られません|られない)|"
    r"使いません|使わず|出さず|出さない|移さず|移さない|盛らず|盛らない|切り分けず|切り分けない|容器から直接|限定|"
    r"半ホール|1カット|一切れ|半分(?:のサイズ|の量)"
)


_CABLE_PURE_SPEC_SENT_RE = re.compile(
    r"^(?:(?:長さ(?:は|が)?\s*)?(?:[1-9][0-9]{1,2}\s*(?:cm|センチ)|(?:[1-9](?:\.[0-9]+)?|0\.[1-9][0-9]*)\s*(?:m|メートル))(?:ある|の|です|だ)?(?:\s*(?:ナイロン(?:素材|製)?|シリコン(?:素材|製)?|編み込み(?:式)?|メッシュ編み?)(?:の)?(?:\s*(?:USB(?:-?C)?[\s\-]*)?(?:充電)?(?:ケーブル|コード))?(?:です|だ)?)?|"
    r"(?:ナイロン|シリコン|編み込み)(?:素材|製|式)?\s*(?:の\s*)?(?:[1-9][0-9]{1,2}\s*(?:cm|センチ)|(?:[1-9](?:\.[0-9]+)?|0\.[1-9][0-9]*)\s*(?:m|メートル))(?:です|だ)?|"
    r"(?:素材|材質)(?:は|が)\s*(?:ナイロン(?:素材|製)?|シリコン(?:素材|製)?|編み込み(?:式)?)(?:です|だ)?|"
    r"(?:マグネット|磁力|磁石)(?:は|には)?\s*(?:非対応|入っていません|入っておりません|不使用|なし)(?:です|だ)?|"
    r"断線しにくい(?:作り|設計|です|だ)?|"
    r"(?:デスク|机)(?:周り|の上)?で(?:使って|使用して)(?:います|ます)|"
    r"(?:価格|税込)\s*[0-9０-９,，]+\s*円(?:\s*[（(]税込[)）])?)$",
    re.I,
)

_CABLE_SINGLE_UNIT_OR_WALL_SENT_RE = re.compile(
    r"^(?:(?:本品|この(?:ケーブル|コード)|これ)?\s*(?:1本|１本|一本)(?:だけ|のみ)?で\s*(?:使って|使用して|つないで|繋いで|接続して)(?:います|いる|ます)|"
    r"(?:1本|１本|一本)(?:あたり|分)?の長さ(?:は[1-9０-９](?:\.[0-9０-９])?\s*(?:m|メートル))?(?:です|だ)|"
    r"延長(?:コード|ケーブル)は(?:使っていません|使用していません|不要です)|"
    r"壁のコンセントに(?:挿して|つないで|繋いで|接続して)(?:います|ます)|"
    r"コンセントは壁にあります)$"
)


def _is_pure_cable_spec_document(full_raw_text: str, allow_short_bed_caveat: bool = False) -> bool:
    if CABLE_ENV_MOD_OR_EXT_VETO_RE.search(full_raw_text or "") or PART_ONLY_SCOPE_RE.search(full_raw_text or ""):
        return False
    short_bed_re = re.compile(r"^ベッド(?:の枕元|周り)?には短すぎ(?:ました|た)$")
    seen_any = False
    for line in _rejoin_incomplete_retraction_sents([_strip_snippet_label_prefix(x) for x in re.split(r"[。！？!?\n\r]+", full_raw_text or "") if _strip_snippet_label_prefix(x)]):
        st = strip_negated_correction_spans(line)
        if not st:
            continue
        if _is_pure_truth_assurance_sentence(st) or ("長さ" not in st and "サイズ" not in st and "寸法" not in st and _is_pure_price_cap_only_meta_sentence(st)):
            continue
        if EC_SEO_SPAM_RE.search(st) and not PART_ONLY_SCOPE_RE.search(st) and not NEG_COMPLAINT_SENT_RE.search(st):
            continue
        seen_any = True
        if _CABLE_PURE_SPEC_SENT_RE.match(_norm_cap_numeric_str(st)) or _CABLE_SINGLE_UNIT_OR_WALL_SENT_RE.match(st):
            continue
        if allow_short_bed_caveat and short_bed_re.match(st):
            continue
        return False
    return seen_any


def _has_bound_bedroom_cable_slack(sents: list[str], full_raw_text: str = "") -> bool:
    full_blob = f"{full_raw_text}\n" + "\n".join(sents)
    if CABLE_ENV_MOD_OR_EXT_VETO_RE.search(full_blob) or PART_ONLY_SCOPE_RE.search(full_blob):
        return False
    neg_bed_cond_re = re.compile(
        r"(?:ベッド|枕元|枕|寝室)\s*(?:以外|の外|から(?:離れ|降り|出)|を(?:離れ|出)|では(?:なく|じゃなく)|じゃなく)|"
        r"動かさ(?:なければ|ないと|ない限り|ずに?|ないで)|動か(?:なければ|ないと|ない限り|ずに?|ないで)|"
        r"寝返りを?(?:打た|うた)(?:なければ|ないと|ずに?|ないで)|引っ張ら(?:なければ|ないと)"
    )
    allowed_move_obj = {"スマホ", "スマートフォン", "iphone", "携帯", "端末", "手元", "手", "体", "身体"}
    allowed_change_obj = {"向き", "体の向き", "身体の向き", "寝る向き", "姿勢", "体勢"}
    allowed_cable_np = {"コード", "ケーブル", "充電コード", "充電ケーブル", "このコード", "このケーブル", "本品のコード", "本品のケーブル", "コードの長さ", "ケーブルの長さ", "長さ"}

    def _is_valid_bed_slack_sent(s: str) -> bool:
        if NON_BED_SLACK_DOMAIN_RE.search(s) or neg_bed_cond_re.search(s) or CABLE_ENV_MOD_OR_EXT_VETO_RE.search(s):
            return False
        if re.search(r"の[、，\s]*(?:コード|ケーブル|長さ)", s) and not re.search(r"(?:本品|充電コード|充電ケーブル|(?<![一-龠ァ-ヶーA-Za-z0-9])コード|(?<![一-龠ァ-ヶーA-Za-z0-9])ケーブル)の[、，\s]*(?:コード|ケーブル|長さ)", s):
            return False
        for om in re.finditer(r"([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,14})を\s*動かして", s):
            obj = re.sub(r"^.*(?:で|でも|から|ので|ても|、|，|\s)", "", om.group(1)).strip().lower()
            if obj and obj not in allowed_move_obj:
                return False
        for cm in re.finditer(r"([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,14})を\s*変えて", s):
            cobj = re.sub(r"^.*(?:で|でも|から|ので|ても|、|，|\s)", "", cm.group(1)).strip()
            if cobj and cobj not in allowed_change_obj:
                return False
        m_niha = re.search(r"([一-龠ァ-ヶーA-Za-z0-9\-]+(?:の[一-龠ァ-ヶーA-Za-z0-9\-]+)*)(?:には|に|は|の)[、，\s]*(?:余裕|ゆとり|たるみ)", s)
        if m_niha and m_niha.group(1) not in allowed_cable_np:
            return False
        m_hara = re.search(r"([一-龠ァ-ヶーA-Za-z0-9\-]+(?:の[一-龠ァ-ヶーA-Za-z0-9\-]+)*)[がはも][、，\s]*(?:ピンと)?(?:張ら|突っ張ら|引っ張られ)", s)
        if m_hara and m_hara.group(1) not in allowed_cable_np:
            return False
        return bool(AFF_BED_LOCUS_RE.search(s) and AFF_BED_MOVEMENT_RE.search(s) and AFF_CABLE_SLACK_MATRIX_RE.search(s))

    has_slack_hit = any(_is_valid_bed_slack_sent(s) for s in sents)
    if not has_slack_hit:
        return False
    for raw_line in _rejoin_incomplete_retraction_sents([_strip_snippet_label_prefix(x) for x in re.split(r"[。！？!?\n\r]+", full_blob) if _strip_snippet_label_prefix(x)]):
        st = strip_negated_correction_spans(raw_line)
        if not st:
            continue
        if _is_pure_truth_assurance_sentence(st) or ("長さ" not in st and "サイズ" not in st and "寸法" not in st and _is_pure_price_cap_only_meta_sentence(st)):
            continue
        if EC_SEO_SPAM_RE.search(st) and not PART_ONLY_SCOPE_RE.search(st) and not NEG_COMPLAINT_SENT_RE.search(st):
            continue
        if not (_is_valid_bed_slack_sent(st) or _CABLE_PURE_SPEC_SENT_RE.match(_norm_cap_numeric_str(st)) or _CABLE_SINGLE_UNIT_OR_WALL_SENT_RE.match(st)):
            return False
    return True


def _is_pure_truth_assurance_sentence(st: str) -> bool:
    raw_s = str(st or "").strip()
    if (
        not raw_s
        or re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", raw_s)
        or _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(raw_s)
        or PART_ONLY_SCOPE_RE.search(raw_s)
        or THIRD_PERSON_EXPERIENCER_RE.search(raw_s)
    ):
        return False
    norm_st = _normalize_kv_or_bracket_retraction_seg(raw_s)
    if (
        not norm_st
        or _has_real_price_or_meas_qty(norm_st)
        or re.search(r"[（(【［\[「『〈《]", norm_st)
        or re.search(r"[0-9０-９]", re.sub(r"[1-9１-９]+\s*(?:つ|個|件|項目|箇所|点)", "", norm_st))
        or NON_TARGET_REFERENT_RE.search(norm_st)
        or _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(norm_st)
        or PART_ONLY_SCOPE_RE.search(norm_st)
        or THIRD_PERSON_EXPERIENCER_RE.search(norm_st)
    ):
        return False
    segs = _segment_shared_predicate_clauses(norm_st)
    if not segs:
        return False
    for cl in segs:
        sc, _ = _classify_claim_retraction_scope(cl)
        if sc != "none":
            return False
        if not _is_truth_assurance_clause(cl):
            return False
    return True


def _is_pure_price_cap_only_meta_sentence(st: str) -> bool:
    raw_s = str(st or "").strip()
    if (
        not raw_s
        or re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", raw_s)
        or _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(raw_s)
        or PART_ONLY_SCOPE_RE.search(raw_s)
        or THIRD_PERSON_EXPERIENCER_RE.search(raw_s)
    ):
        return False
    norm_st = _normalize_kv_or_bracket_retraction_seg(raw_s)
    if (
        not norm_st
        or _has_real_price_or_meas_qty(norm_st)
        or re.search(r"[（(【［\[「『〈《]", norm_st)
        or re.search(r"[0-9０-９]", re.sub(r"[1-9１-９]+\s*(?:つ|個|件|項目|箇所|点)", "", norm_st))
        or NON_TARGET_REFERENT_RE.search(re.sub(r"(?:旧|従来)(?:価格|容量)", "", norm_st))
        or _EXPERIENTIAL_NON_SPEC_SUBJ_RE.search(norm_st)
        or PART_ONLY_SCOPE_RE.search(norm_st)
        or THIRD_PERSON_EXPERIENCER_RE.search(norm_st)
    ):
        return False
    segs = _segment_shared_predicate_clauses(norm_st)
    if not segs:
        return False
    saw_pc = False
    for cl in segs:
        sc, _ = _classify_claim_retraction_scope(cl)
        if sc == "price_cap_only":
            saw_pc = True
            continue
        u_cl = _unwrap_claim_discourse_clause(cl)
        u_core = re.sub(r"(?:ですが|だけど|だけれど|けれど|けれども|ものの|とはいえ|が|けど|(?<!な)し)\s*$", "", u_cl).strip()
        if u_core and (_TRIVIAL_DISCOURSE_HEADING_RE.fullmatch(u_core) or _META_DISCOURSE_NON_CLAIM_CLAUSE_RE.fullmatch(u_core) or _is_truth_assurance_clause(u_core)):
            continue
        return False
    return saw_pc


def classify_sentence_polarity(s: str, target_product: str = "") -> str:
    """
    Discourse-, Referent-, Subject-Predicate-, Experiencer-, Frequency- & Modality-Aware Sentence Polarity Classifier (v7.4).
    """
    st = (s or "").strip()
    if _is_pure_price_cap_only_meta_sentence(st) or _is_pure_truth_assurance_sentence(st):
        return "fact"
    if (
        META_IGNORANCE_RE.search(st)
        or _has_foreign_named_subject(st, target_product)
        or _has_mismatched_predicate_subject(st, target_product)
        or THIRD_PERSON_EXPERIENCER_RE.search(st)
        or SINGLE_OR_CONDITIONAL_TRIAL_RE.search(st)
        or PART_ONLY_SCOPE_RE.search(st)
    ):
        return "neg"

    m_adv = ADVERSATIVE_CONCESSION_RE.match(st)
    target = m_adv.group(2).strip() if m_adv else st
    if (
        META_IGNORANCE_RE.search(target)
        or _has_foreign_named_subject(target, target_product)
        or _has_mismatched_predicate_subject(target, target_product)
        or THIRD_PERSON_EXPERIENCER_RE.search(target)
        or SINGLE_OR_CONDITIONAL_TRIAL_RE.search(target)
        or PART_ONLY_SCOPE_RE.search(target)
    ):
        return "neg"

    if (
        re.search(r"加水|お水|(?<!化粧)水|お湯|熱湯|油", target)
        and SKILLET_CANNOT_OMIT_PRED_RE.search(target)
        and not SKILLET_UNCERTAINTY_VETO_RE.search(target)
    ):
        return "fact"
    if (
        re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", target)
        and re.search(r"(?:入れ|加え|足さ|注が|ひか|引か|使わ)ないで(?:ください|下さい)?", target)
        and not re.search(r"[0-9０-９一二三]", target)
        and not SKILLET_UNCERTAINTY_VETO_RE.search(target)
    ):
        return "fact"

    target_corr = strip_negated_correction_spans(target)
    target_clean = NEGATED_DEFECT_RELIEF_RE.sub("", POSITIVE_NIKUI_RE.sub("", target_corr))
    if (
        HEDGED_DENIAL_SENT_RE.search(target)
        or HEDGED_DENIAL_SENT_RE.search(target_corr)
        or NEG_COMPLAINT_SENT_RE.search(target_clean)
    ):
        return "neg"

    if not m_adv:
        m_gen_adv = GENERAL_ADVERSATIVE_RE.match(target_corr)
        if m_gen_adv:
            cl_a, cl_b = m_gen_adv.group(1).strip(), m_gen_adv.group(2).strip()
            cl_b_clean = NEGATED_DEFECT_RELIEF_RE.sub("", POSITIVE_NIKUI_RE.sub("", cl_b))
            if HEDGED_DENIAL_SENT_RE.search(cl_b) or NEG_COMPLAINT_SENT_RE.search(cl_b_clean) or PROHIBITION_SENT_RE.search(cl_b):
                return "neg"
            has_any_a, _ = _has_affirmed_unsubordinated_positive(cl_a)
            _, has_aff_b = _has_affirmed_unsubordinated_positive(cl_b)
            if has_any_a and not has_aff_b:
                return "neg"

    if PROHIBITION_SENT_RE.search(target_corr):
        return "prohib"
    has_any_pos, has_affirmed_pos = _has_affirmed_unsubordinated_positive(target_corr)
    if has_any_pos:
        return "pos" if has_affirmed_pos else "neg"
    return "neg" if m_adv else "fact"


COOKING_WATER_TOK_PAT = r"(?:お水|水道水|加水量?|お湯|熱湯|(?<![一-龠ァ-ヶーA-Za-z0-9])(?<!しお)(?<!さとう)水(?!餃子|溶き|洗い|拭き|切り|気|分|滴))"
COOKING_OIL_TOK_PAT = r"(?:(?:サラダ|ごま|ゴマ|胡麻|オリーブ|キャノーラ|米|こめ|菜種|なたね|食用)油|(?<![一-龠ァ-ヶーA-Za-z0-9])(?<!しょう)(?<!ねぎ)(?<!にら)(?<!まー)(?<!らー)油)"


def _split_dual_entity_skillet_clause(cl: str) -> list[str]:
    """
    Splits a single clause containing BOTH water and oil into entity-scoped sub-clauses UNLESS they form
    a direct coordinate NP ('水と油は不要', '水・油不要', '水も油も不要', '水だけでなく油も必要', '水200mlと油小さじ2杯が必要').
    NEVER splits inside a single-entity negation like '水なしでは焼けません' or '水は不要ではありません', and NEVER misidentifies '醤油'/'しょう油' as oil!
    """
    coord_np_re = re.compile(
        rf"(?:{COOKING_WATER_TOK_PAT}(?:\s*(?:[0-9０-９]+\s*と\s*[0-9０-９]+[/／][0-9０-９]+|[0-9０-９]+(?:\.[0-9０-９]+|[/／][0-9０-９]+)?)\s*(?:ml|mL|cc|カップ))?|"
        rf"{COOKING_OIL_TOK_PAT}(?:\s*(?:大さじ|小さじ)\s*(?:[0-9０-９]+\s*と\s*[0-9０-９]+[/／][0-9０-９]+|[0-9０-９一二三]+(?:\.[0-9０-９]+|[/／][0-9０-９]+)?)\s*杯?)?)\s*"
        rf"(?:[と・やも]|および|及び|だけでなく|ばかりでなく|のみならず|はもちろん|と同様(?:に)?|と同じく)\s*(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT})"
    )
    if coord_np_re.search(cl):
        return [cl]
    mentions: list[tuple[int, str]] = []
    for m in re.finditer(rf"(?P<w>{COOKING_WATER_TOK_PAT})|(?P<o>{COOKING_OIL_TOK_PAT})", cl):
        kind = "w" if m.group("w") else "o"
        mentions.append((m.start(), kind))
    if len(mentions) < 2 or len({k for _, k in mentions}) < 2:
        return [cl]
    cuts = [0]
    prev_kind = mentions[0][1]
    for pos, kind in mentions[1:]:
        if kind != prev_kind and pos > cuts[-1]:
            cuts.append(pos)
            prev_kind = kind
    cuts.append(len(cl))
    return [cl[cuts[i]:cuts[i + 1]].strip() for i in range(len(cuts) - 1) if cl[cuts[i]:cuts[i + 1]].strip()]


def parse_skillet_water_oil_rules(text: str) -> dict[str, Any]:
    """
    Fail-Closed Entity-Scoped Skillet Water/Oil Parser (v7.4):
      1) Uses lexical cooking-ingredient token boundaries so '醤油'/'しょう油'/'ラー油' or '化粧水'/'香水' are NEVER misidentified as pan oil/water.
      2) Enforces positive cooking target/destination verification (only pan/gyoza destinations allowed; side dishes, sauces, retractions, and historical recipes fail closed).
      3) Protects fractions, 'XではなくY' corrections, and full predicate negations/double-negations.
    """
    raw_ev = text or ""
    ev = re.sub(r"([0-9０-９])\s*[/／]\s*([0-9０-９])", r"\1/\2", strip_negated_correction_spans(raw_ev))
    if not re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}|醤油|しょう油|しょうゆ|正油|ねぎ油|にら油|まー油|らー油|ラー油|辣油|香味油|しお水|さとう水", ev):
        return {
            "ambiguous": False,
            "needs_water": False,
            "water_free": False,
            "needs_oil": False,
            "oil_free": False,
            "w_word": "お水",
            "o_word": "油",
        }
    num_q = r"(?:[0-9０-９]+\s*と\s*[0-9０-９]+[/／][0-9０-９]+|[0-9０-９]+(?:\.[0-9０-９]+|[/／][0-9０-９]+)?|[一二三])"

    qty_prohib_re = re.compile(
        rf"(?:{COOKING_WATER_TOK_PAT}[をがはも]?\s*{num_q}\s*(?:ml|mL|cc|カップ半|カップ)|{num_q}\s*(?:ml|mL|cc|カップ半|カップ)の?{COOKING_WATER_TOK_PAT}|"
        rf"{COOKING_OIL_TOK_PAT}[をがはも]?\s*(?:大さじ|小さじ)\s*{num_q}\s*(?:杯半|杯)?|(?:大さじ|小さじ)\s*{num_q}\s*(?:杯半|杯)?の?{COOKING_OIL_TOK_PAT})"
        r"[^。！？!?\n、，]{0,12}(?:入れ|加え|足さ|注が|ひか|引か|使わ)?(?:ないで|ず|ません|不要|禁止|NG|ダメ|おやめ|避けて)"
    )
    qty_revision_or_range_re = re.compile(
        r"変更|訂正|修正|誤り|間違い|無視|撤回|取り消|取消|忘れ|破棄|旧仕様|新仕様|旧商品|旧モデル|前モデル|従来品|以前の|昔の|去年|昨年|一昨年|先月|過去|当時|他社|別の|または|もしくは|あるいは|の間で|調整|お好みで|"
        r"(?:これ|それ|あれ|以上|上記|先ほど|今)(?:の説明|の手順|の文)?は[^。！？!?\n]{0,28}(?:レシピ|作り方|焼き方|分量|ときの量|時の量|場合の量|説明|話|例)|"
        r"足り(?:ない|ません|ず|なかっ)|[ぁ-ん一-龠]{1,6}すぎ(?!な|ず|たくな|になりにく)|べちゃ|ベチャ|水っぽ|油っぽ|ギトギト|"
        rf"(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}|大さじ|小さじ)[をがはも]?\s*[0-9０-９一二三.]+\s*(?:ml|mL|cc|カップ|杯)?\s*(?:[〜~～\-－–—―]|から|か)\s*(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}|大さじ|小さじ)?\s*[0-9０-９一二三.]+|"
        rf"[0-9０-９一二三.]+\s*(?:ml|mL|cc|カップ|杯)?\s*(?:[〜~～\-－–—―]|から|か)\s*(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}|大さじ|小さじ)?\s*[0-9０-９一二三.]+\s*(?:ml|mL|cc|カップ|杯)"
    )
    qty_inexact_or_scaled_mod_re = re.compile(
        r"[\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄∕÷⧸╱]|"
        r"[0-9０-９一二三]\s*[:：∶]\s*[0-9０-９一二三]\s*(?:杯|カップ|ml|mL|cc)|"
        rf"半分|半量|(?:大さじ|小さじ|{COOKING_WATER_TOK_PAT})[をがはも]?\s*半|"
        r"(?:ml|mL|cc)\s*半|[0-9０-９一二三]\s*半(?!分)|"
        r"[0-9０-９一二三四五六七八九十]+\s*(?:回|度)|ずつ|(?:あたり|当たり|につき|ごとに|毎に)|"
        r"(?:と|や|プラス|＋|\+)\s*(?:少々|少し|ちょい|ちょっと|ひとつまみ|数滴|適量|お好み|アルファ|α)|"
        r"に満た(?:ない|ず)|に届か(?:ない|ず)|を?(?:超え|越え|上回|下回)|(?:抑え|とどめ|留め|制限|控え)|"
        r"[0-9０-９一二三]\s*(?:ml|mL|cc|カップ半|カップ|杯半|杯)?\s*(?:弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|見当|近く|余り|あまり|ちょっと|ちょい|少し|少々|プラス|まで(?:に|です|にして|と)|より\s*(?:少な|多|控え|減ら|増や))|"
        rf"(?:約|およそ|大体|だいたい|最大|最小|最低|上限|下限|少なくとも|せいぜい|多くても|少なくても|たかだか)(?:で|でも|は|も)?\s*(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}|大さじ|小さじ)?\s*[0-9０-９一二三]|"
        r"[0-9０-９一二三四五六七八九十]+\s*分の\s*[0-9０-９一二三四五六七八九]|"
        r"(?:杯|カップ|ml|mL|cc)の\s*(?:[0-9０-９一二三]+|[0-9./／]+|半|倍|割)"
    )
    non_pan_locus_re = re.compile(
        r"醤油|しょう油|しょうゆ|正油|お酢|(?<![一-龠])酢|みりん|味醂|料理酒|ラー油|らー油|辣油|香味油|ねぎ油|にら油|まー油|しお水|さとう水|ケチャップ|マヨネーズ|ドレッシング|ソース|"
        r"付け合わせ|副菜|サラダ(?!油)|チャーハン|炒飯|ラーメン|中華そば|焼きそば|うどん|パスタ|スパゲッティ|味噌汁|みそ汁|野菜炒め|炒め物|麻婆|天ぷら|目玉焼き|卵焼き|オムレツ|"
        r"(?:タレ|たれ|つけだれ|つけダレ|酢醤油|ポン酢|餡|あん(?!しん|まり)|具材?|中具|下味|タネ|たね|肉だね|皮|生地|小麦粉|片栗粉|水溶き|"
        r"スープ|つゆ|汁|出汁|だし|ボウル|小皿|器|蒸し器|せいろ|セイロ|炊飯器|電子レンジ容器|耐熱容器)(?:には?|へ|の|用|は|を)|"
        r"(?:茹で|ゆで|ボイル|水餃子|スープ餃子|揚げ(?:ます|て|る|餃子))|"
        r"(?:仕上げ|食べる(?:とき|時|前|直前)|焼き上が(?:り|った後|ってから)|盛り付け)(?:には?|で)"
    )
    skillet_conditional_scope_re = re.compile(
        r"(?:ただし|但し|条件付き|場合のみ|場合に限|場合です|ときの量|時の量|ときの分量|時の分量)|"
        r"(?:半袋|半分|半量|少量|多め|[0-9０-９一二三四五六七八九十]+\s*(?:個|人前|袋|パック|皿|枚|本))(?:分|用|を?焼く(?:とき|時|場合)|の?(?:半分|分量|量|レシピ|作り方|焼き方|目安|場合|とき|時)|なら|であれば|だと|につき|あたり|当たり|ごとに|毎に)|"
        r"(?:鉄|ステンレス|銅|アルミ|テフロン|フッ素|マーブル|ダイヤモンド|ホットプレート|古い|焦げ付きやすい)(?:加工|コート|製)?の?(?:フライパン|鍋)?(?:を?使う場合|の?(?:場合|とき|時)|なら|であれば|だと|では|のみ|だけ|に限|用)|"
        r"(?:前回|さっき|昨日)は"
    )
    sent_failure_ban_re = re.compile(
        r"失敗|失敗例|悪い例|ダメな例|NG例|敗因|後悔|ダメ|駄目|NG|禁止|不向き|悪い|間違い|誤り|誤解|多い|多め|少ない|少なめ|減ら|控え|避け|やめ|注意|警告|"
        r"では(?:ない|ありません|ないです|なく)|じゃ(?:ない|ありません|ないです|なく)|"
        r"焦げ(?!な|ず)|破れ(?!な|ず)|生焼け|くっつ(?!か)|張り付|貼り付"
    )
    sent_np_mod_re = re.compile(
        r"(?<![一-龠ァ-ヶーA-Za-z0-9])([一-龠ァ-ヶーA-Za-z0-9]{1,16}[ぁ-ん]{0,4})\s*を\s*(?:作|つく|焼|調理|炒め)|"
        r"(?<![一-龠ァ-ヶーA-Za-z0-9])([一-龠ァ-ヶーA-Za-z0-9]{1,16})(?:には|では|に|へ|用の?|は|なら|だと|の(?!で))|"
        r"(?<![一-龠ァ-ヶーA-Za-z0-9ぁ-ん])([ぁ-ん]{3,12})(?:には|用の?|\s*を\s*(?:作|つく|焼|調理|炒め))"
    )
    allowed_sent_np_re = re.compile(
        r"^(?:(?:お?水|水道水|加水量?|お湯|熱湯|(?:サラダ|ごま|ゴマ|胡麻|オリーブ|キャノーラ|米|こめ|菜種|なたね|食用)?油)(?:[0-9０-９一二三.]+(?:ml|mL|cc|カップ|カップ半|杯|杯半)?)?|"
        r"大さじ|小さじ|(?:大さじ|小さじ)?[0-9０-９一二三.]+(?:ml|mL|cc|カップ|カップ半|杯|杯半|人前)?|ml|mL|cc|カップ|カップ半|杯|杯半|"
        r"フライパン|ホットプレート|鍋肌|蓋|フタ|餃子|冷凍餃子|本品|当商品|この商品|商品|製品|これ|今回|当店|自社|"
        r"蒸し焼き|調理|焼き方|作り方|手順|必要|必須|不要|不必要|普段|我が家|家|自宅|適量|少量|常温|水道|付属|規定|指定|記載|"
        r"先|最初|初め|はじめ|次|最後|同時|全体|均等|周り|周囲|隙間|中火|強火|弱火|火|きつね色|焦げ目|焼き目|皮|中|表面|裏|底|"
        r"わたし|私|自分|入れず|加えず|ひかず|引かず|使わず|焼かず|なし|無し)$",
        re.I,
    )
    additive_qty_re = re.compile(r"さらに|追加|足し|足す|合計|分けて")
    foil_prefix_re = re.compile(r"^(?:従来品|他社品|他社|旧モデル|前モデル|一般的な|普通の|今までの|これまでの)[^。！？!?\n]*$")
    truth_assurance_sent_re = re.compile(
        r"^(?:なお|また|※|＊)?[、，\s]*(?:"
        r"(?:(?:これ|それ|こちら|上記|以上|上述|先述|すべて|全て|全部|ここまでの?(?:内容|説明|情報|記載|手順|数値|数字|分量)?|"
        r"(?:この|その|上の?|前の?|上記の?|以上の?|記載の?|表記の?)\s*(?:数値|数字|値|分量|量|情報|内容|説明|記載|表記|記述|手順|作り方|焼き方|レシピ|データ|仕様|話|件|こと))"
        r"(?:\s*(?:は|が|も|に(?:は|も)?|について(?:は)?))?\s*)?"
        r"(?:(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし)て(?:は|も)?\s*(?:いません|いない|おりません)|"
        r"(?:間違い|誤り|ミス|誤記|誤植|嘘|ウソ|不備|問題|嘘偽り)(?:は|が|も|では|じゃ)\s*(?:ありません|ないです|ございません|ない)|"
        r"(?:正し(?:い|く)|正確(?:な|で)?|事実|本当|真実|確か|正式(?:な)?)(?:\s*(?:情報|内容|数値|数字|値|分量|手順|記載|表記|説明|もの|こと))?(?:です|でした|になります|でございます|だ|である)))"
        r"\s*$"
    )

    ambiguous = False

    # Check ALL document/sentence-wide vetoes AND full-sentence dish/target NPs BEFORE comma-splitting!
    raw_sents = _rejoin_incomplete_retraction_sents(
        [_strip_snippet_label_prefix(s) for s in re.split(r"[。！？!?\n\r]+", ev) if _strip_snippet_label_prefix(s)]
    )
    clauses: list[str] = []
    for sent in raw_sents:
        if foil_prefix_re.match(sent):
            continue
        sent_has_wo = bool(re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", sent))
        if not sent_has_wo and (
            truth_assurance_sent_re.match(sent)
            or _is_pure_truth_assurance_sentence(sent)
            or _is_pure_price_cap_only_meta_sentence(sent)
        ):
            continue
        is_cannot_omit_sent = bool(SKILLET_CANNOT_OMIT_PRED_RE.search(sent))
        if (
            SKILLET_UNCERTAINTY_VETO_RE.search(sent)
            or qty_revision_or_range_re.search(sent)
            or qty_inexact_or_scaled_mod_re.search(sent)
            or non_pan_locus_re.search(sent)
            or skillet_conditional_scope_re.search(sent)
            or (sent_failure_ban_re.search(sent) and not is_cannot_omit_sent)
        ):
            ambiguous = True
            continue
        if not is_cannot_omit_sent:
            has_foreign_dish_np = False
            for nm in sent_np_mod_re.finditer(sent):
                ntok = (nm.group(1) or nm.group(2) or nm.group(3) or "").strip()
                if ntok and not allowed_sent_np_re.search(ntok):
                    has_foreign_dish_np = True
                    break
            if has_foreign_dish_np:
                ambiguous = True
                continue
        sent_has_wo = bool(re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", sent))
        if not sent_has_wo:
            continue
        sub_clauses = [
            c.strip()
            for c in re.split(r"[、，＋+]|(?<![0-9０-９])[/／]|[/／](?![0-9０-９])|(?:ですが|けれど|けれども|だけど|ものの|一方で|のに)", sent)
            if c.strip()
        ]
        for rc in sub_clauses:
            if foil_prefix_re.match(rc):
                continue
            clauses.extend(x for x in _split_dual_entity_skillet_clause(rc) if x)

    double_neg_guard_re = re.compile(
        r"(?:では|じゃ|わけでは|わけじゃ|(?<![こ])とは)(?:ない|ありません|ないです|言え|いえ|限ら|思わ|思え)|"
        r"ことは?でき(?:ない|ません)"
    )
    unnecessary_pred_re = re.compile(
        r"不要|不必要|必要[はがも]?\s*(?:ない|ありません|なし|なく)|"
        r"いらず|要らず|いりません|要りません|いらな(?!いわけ|いとは)|要らな(?!いわけ|いとは)|"
        r"なし(?!では|だと|の場合|は不可|はNG|はダメ|は無理)|無し(?!では|だと|の場合|は不可|はNG|はダメ|は無理)|"
        r"(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)(?:ず|ません|ない(?!と|で.{0,18}(?:でき|焼け|作れ|焦げ|くっつ|ダメ|無理|不可))|なく(?!て)|ないで|なくて(?:も|OK|大丈夫|いい|よい|平気|問題な))|"
        r"(?:無く|なく)ても(?:OK|大丈夫|いい|よい|平気|問題な|焼け|作れ|調理)"
    )

    w_qty_token_re = re.compile(rf"({num_q}\s*(?:ml|mL|cc|カップ半|カップ))", re.I)
    o_qty_token_re = re.compile(rf"((?:大さじ|小さじ)\s*{num_q}\s*(?:杯半|杯)?)")

    # Allowlist-only affirmative cooking quantity & action verifiers (rejects '多い', 'やめて', '減らして', '失敗', 'NG', etc.)
    aff_qty_prefix_ban_re = re.compile(
        r"失敗|敗因|後悔|ダメ|駄目|NG|禁止|不要|不向き|悪い|間違い|誤り|多い|多め|少ない|少なめ|減ら|控え|避け|やめ|注意|警告|旧|従来|他社|以前|昔"
    )
    bake_tail = r"(?:焼き(?:ます)?|焼い(?:て|て(?:ください|下さい))|焼く)"
    aff_qty_tail_re = re.compile(
        rf"^\s*(?:の?(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}))?\s*"
        r"(?:"
        r"(?:です|だ)?|"
        r"[がはも]?\s*(?:必要|必須)(?:です|だ|になります)?|"
        rf"で\s*(?:蒸し焼きに\s*(?:します|して|してください|して下さい)|{bake_tail})|"
        r"[をがはも]?\s*(?:(?:ひけ|引け|足せ|注げ|使え)ば|(?:加え|入れ|足し|注ぎ|注い|回し入れ|ひい|引い|ひき|引き|なじませ|使っ|使い|使用し|用意し)"
        r"(?:ます|る|れば|"
        r"(?:て|たら)\s*(?:ください|下さい|から|"
        r"(?:蓋|フタ)を?\s*(?:して|し)(?:ください|下さい|ます)?|"
        rf"(?:蒸し焼きに\s*(?:します|して|してください|して下さい)|{bake_tail}))?))"
        r")\s*$"
    )
    aff_non_qty_pred_re = re.compile(
        r"(?:"
        r"[がはも]?\s*(?:必要|必須)(?:です|だ|になります)?|"
        rf"(?:で\s*)?(?:蒸し焼きに\s*(?:します|して|してください|して下さい)|{bake_tail})|"
        rf"(?:加水すれば|(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT})[をがはも]?\s*(?:ひけ|引け|足せ|注げ|使え)ば|"
        rf"(?:加水し|(?:{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT})[をがはも]?\s*(?:加え|入れ|足し|注ぎ|注い|回し入れ|ひい|引い|ひき|引き|なじませ|使っ|使い|使用し|用意し))"
        rf"(?:ます|る|れば|(?:て|たら)\s*(?:ください|下さい|から|(?:蓋|フタ)を?\s*(?:して|し)(?:ください|下さい|ます)?|(?:蒸し焼きに\s*(?:します|して|してください|して下さい)|{bake_tail}))?))"
        r")\s*$"
    )

    w_cannot_omit = False
    o_cannot_omit = False
    w_free_hit = False
    o_free_hit = False
    w_add_hit = False
    o_add_hit = False
    w_qtys_seen: list[str] = []
    o_qtys_seen: list[str] = []

    def _canon_amt(q: str, is_oil_spoon: bool = False) -> str:
        t = q.translate(str.maketrans("０１２３４５６７８９／．", "0123456789/."))
        t = re.sub(r"\s+", "", t)
        if is_oil_spoon and not (t.endswith("杯") or t.endswith("杯半")):
            t += "杯"
        return t

    allowed_dest_re = re.compile(
        r"(?:フライパン|ホットプレート|鍋肌|餃子|冷凍餃子|本品|当商品|先|最初|初め|はじめ|次|最後|同時|全体|均等|周り|周囲|隙間|入れず|加えず|ひかず|引かず|使わず)$"
    )
    allowed_topic_re = re.compile(
        r"(?:本品|当商品|この商品|これ|今回|当店|自社|餃子|冷凍餃子|フライパン|ホットプレート|調理|焼き方|作り方|普段|我が家|家|自宅)$"
    )
    allowed_genitive_re = re.compile(
        r"(?:ml|mL|cc|カップ|カップ半|杯|杯半|適量|少量|常温|水道|付属|規定|指定|記載|餃子|冷凍餃子|本品|当商品|フライパン)$",
        re.I,
    )
    wo_any_re = re.compile(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}")

    for cl in clauses:
        has_w = bool(re.search(COOKING_WATER_TOK_PAT, cl))
        has_o = bool(re.search(COOKING_OIL_TOK_PAT, cl))
        if not has_w and not has_o:
            continue

        m_first_wo = wo_any_re.search(cl)
        if m_first_wo and m_first_wo.start() > 0:
            prefix = cl[:m_first_wo.start()].strip()
            m_dest = re.search(r"([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,18}?)(?:には|に|へ|用の?)\s*$", prefix)
            if m_dest and not allowed_dest_re.search(m_dest.group(1)):
                ambiguous = True
                continue
            m_top = re.search(r"([一-龠ァ-ヶーA-Za-z0-9]{1,16}|[ぁ-ん]{2,12})(?:では|には|は|なら|だと)\s*$", prefix)
            if m_top and not allowed_topic_re.search(m_top.group(1)):
                ambiguous = True
                continue
            m_gen = re.search(r"([一-龠ァ-ヶーA-Za-z0-9ぁ-ん/.／]{1,18}?)の\s*$", prefix)
            if m_gen and not allowed_genitive_re.search(m_gen.group(1)):
                ambiguous = True
                continue

        if (
            SKILLET_UNCERTAINTY_VETO_RE.search(cl)
            or qty_prohib_re.search(cl)
            or qty_revision_or_range_re.search(cl)
            or qty_inexact_or_scaled_mod_re.search(cl)
        ):
            ambiguous = True
            continue

        if SKILLET_CANNOT_OMIT_PRED_RE.search(cl):
            if has_w:
                w_cannot_omit = True
            if has_o:
                o_cannot_omit = True
            continue

        if unnecessary_pred_re.search(cl) and not double_neg_guard_re.search(cl):
            if has_w:
                w_free_hit = True
            if has_o:
                o_free_hit = True
            continue

        if double_neg_guard_re.search(cl) or aff_qty_prefix_ban_re.search(cl):
            ambiguous = True
            continue

        w_m_objs = list(w_qty_token_re.finditer(cl)) if has_w else []
        o_m_objs = list(o_qty_token_re.finditer(cl)) if has_o else []
        if w_m_objs or o_m_objs:
            last_q_end = max([m.end() for m in w_m_objs] + [m.end() for m in o_m_objs])
            qty_tail = cl[last_q_end:]
            if not aff_qty_tail_re.match(qty_tail):
                ambiguous = True
                continue
            if w_m_objs:
                w_qtys_seen.extend(_canon_amt(m.group(1), False) for m in w_m_objs)
                w_add_hit = True
            elif has_w:
                w_add_hit = True
            if o_m_objs:
                o_qtys_seen.extend(_canon_amt(m.group(1), True) for m in o_m_objs)
                o_add_hit = True
            elif has_o:
                o_add_hit = True
        else:
            if not aff_non_qty_pred_re.search(cl):
                ambiguous = True
                continue
            if has_w:
                w_add_hit = True
            if has_o:
                o_add_hit = True

    if not w_free_hit and not w_add_hit and not w_cannot_omit and re.search(r"蒸し焼き", ev):
        w_add_hit = True

    # Fail closed if multiple distinct quantities or additive multi-step quantities exist for the same ingredient
    if len(set(x.lower() for x in w_qtys_seen)) >= 2 or (len(w_qtys_seen) >= 2 and additive_qty_re.search(ev)):
        ambiguous = True
    if len(set(x.lower() for x in o_qtys_seen)) >= 2 or (len(o_qtys_seen) >= 2 and additive_qty_re.search(ev)):
        ambiguous = True

    # Fail closed if the text states contradictory instructions for the same ingredient
    if (w_free_hit and (w_cannot_omit or w_add_hit)) or (o_free_hit and (o_cannot_omit or o_add_hit)):
        ambiguous = True

    if ambiguous:
        return {
            "ambiguous": True,
            "needs_water": False,
            "water_free": False,
            "needs_oil": False,
            "oil_free": False,
            "w_word": "お水",
            "o_word": "油",
        }

    w_amt_str = w_qtys_seen[0] if w_qtys_seen else ""
    o_amt_str = o_qtys_seen[0] if o_qtys_seen else ""

    needs_water = w_cannot_omit or w_add_hit
    water_free = w_free_hit and not needs_water
    needs_oil = o_cannot_omit or o_add_hit
    oil_free = o_free_hit and not needs_oil

    w_word = f"水{w_amt_str}" if w_amt_str else "お水"
    o_word = f"油{o_amt_str}" if o_amt_str else "油"
    return {
        "ambiguous": False,
        "needs_water": needs_water,
        "water_free": water_free,
        "needs_oil": needs_oil,
        "oil_free": oil_free,
        "w_word": w_word,
        "o_word": o_word,
    }


def _wo_rules_equal(a: dict[str, Any], b: dict[str, Any]) -> bool:
    return (
        bool(a.get("ambiguous")) == bool(b.get("ambiguous"))
        and bool(a.get("needs_water")) == bool(b.get("needs_water"))
        and bool(a.get("water_free")) == bool(b.get("water_free"))
        and bool(a.get("needs_oil")) == bool(b.get("needs_oil"))
        and bool(a.get("oil_free")) == bool(b.get("oil_free"))
        and _normalize_qty_token(str(a.get("w_word") or "")) == _normalize_qty_token(str(b.get("w_word") or ""))
        and _normalize_qty_token(str(a.get("o_word") or "")) == _normalize_qty_token(str(b.get("o_word") or ""))
    )


_PURE_PRICE_CAP_SPEC_SUBJ_ONLY_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    r"(?:(?:どちらも|両方(?:とも)?|いずれも)\s*)?"
    r"(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|上記の?|以上の?|以下の?|下記の?|先ほどの?|さきほどの?|さっきの?|現在の?|今の?|いまの?|本品の?|当商品の?)\s*)?"
    r"(?:[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目)の\s*)?"
    rf"{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}"
    rf"(?:\s*(?:と|や|および|及び|・|、|，)\s*{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT})*"
    rf"(?:\s*(?:の方|のほう))?\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|については|に関しては|どちらも|両方(?:とも)?|いずれも)|"
    rf"[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*(?:この|その|上の?|前の?|上記の?|本品の?|当商品の?)?\s*{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}"
    rf"(?:\s*(?:と|や|および|及び|・)\s*{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT})*(?:の方|のほう|だけ|のみ|ばかり)?(?:です|でした|だった|になります|となります|でございます|だ|である)?\s*$)"
)
_PURE_NUMERIC_SUBJ_ONLY_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    r"(?:(?:どちらも|両方(?:とも)?|いずれも)\s*)?"
    r"(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|上記の?|以上の?|以下の?|下記の?|先ほどの?|さきほどの?|さっきの?|ここまでの?|これまでの?|正しい|正確な|正式な|確定した|本当の|実際の)\s*)?"
    r"(?:[1-9１-９一二三四五六七八九十]+\s*(?:つ|個|件|項目)の\s*)?"
    rf"{_PURE_NUMERIC_NOUN_CORE_PAT}(?:\s*(?:と|や|の|および|及び|・)\s*{_PURE_NUMERIC_NOUN_CORE_PAT})*"
    rf"(?:\s*(?:の方|のほう))?\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|では|じゃ|については|に関しては|どちらも|両方(?:とも)?|いずれも)|"
    rf"[^。！？!?、，,\n]{{0,18}}?{_PSEUDO_CLEFT_MISTAKE_HEAD_PAT}\s*(?:この|その|上の?|前の?|上記の?|ここまでの?)?\s*{_PURE_NUMERIC_NOUN_CORE_PAT}"
    rf"(?:\s*(?:と|や|の|および|及び|・)\s*{_PURE_NUMERIC_NOUN_CORE_PAT})*(?:の方|のほう|だけ|のみ|ばかり)?(?:です|でした|だった|になります|となります|でございます|だ|である)?\s*$)"
)
_CLAIM_NOUN_RETRACTION_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*"
    rf"(?:(?:これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|以下|下記|先ほど|さきほど|さっき|直前)(?:の?(?:口コミ|レビュー|感想|体験談|評価|コメント|発言|発話|投稿|主張|回答|書き込み|使用感|効果|実績|特徴|性能|説明|説明文|記述|記載|文章|文|話|内容|情報|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ))?|"
    rf"(?:この|その|あの|上の?|前の?|先の?|直前の?|今の?|いまの?|次の?|以下の?|下記の?|上記の?|以上の?|先ほどの?|さきほどの?|さっきの?)\s*(?:口コミ|レビュー|感想|体験談|評価|コメント|発言|発話|投稿|主張|回答|書き込み|使用感|効果|実績|特徴|性能|説明|説明文|記述|記載|文章|文|話|内容|情報|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ))"
    rf"\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|については|に関しては)[^。！？!?、，,\n]{{0,24}}(?:{_SPEC_ERROR_OR_CHANGED_VERB_PAT}|{_NON_TARGET_PROD_OWNER_PAT}|架空|フィクション|創作|ダミー|サンプル|見本|一例|記入例)"
)
_TRIVIAL_DISCOURSE_HEADING_RE = re.compile(
    r"^(?:ご案内|お知らせ|商品の?(?:説明|紹介|詳細|仕様|情報)|仕様|スペック|詳細|概要|メモ|追記|補足)(?:です|になります|となります)?$"
)
_META_DISCOURSE_NON_CLAIM_CLAUSE_RE = re.compile(
    rf"^{_LEAD_DISCOURSE_CONJ_PAT}?[、，,\s]*(?:"
    r"(?:訂正|お詫び(?:と訂正)?)(?:です|します|いたします|致します)?|"
    rf"(?:(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\s*(?:のは|のが|箇所は|部分は|ところは|点は|対象は|項目は|情報は|内容は)|(?:正解|正しい情報|正確な情報|事実|本当のこと)(?:は|が))\s*(?!.+(?:だけ|のみ|ばかり|くらい|ぐらい))(?:この|その|本品の?)?\s*(?:{_PURE_PRICE_CAP_SPEC_NOUN_CORE_PAT}|{_PURE_NUMERIC_NOUN_CORE_PAT}|商品|商品名|製品|対象|情報|内容|説明|記載|表記|記述)(?:の?(?:方|ほう))?(?:です|でした|だった|になります|でございます|だ|である|であり|であって|で)?|"
    rf"(?:(?:これ|それ|こちら|上記|以上|すべて|全て|全部|(?:この|その|上の?|前の?|上記の?|以上の?)?\s*(?:数値|数字|値|分量|量|価格|金額|値段|容量|内容量|サイズ|情報|内容|説明|記載|表記|記述|商品|商品名|製品|対象|話|件|こと))(?:\s*(?:{_CASE_OR_FOCUS_PARTICLE_PAT}|について(?:は)?))?\s*)?"
    r"(?:(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし|混同し)て(?:は|も)?\s*(?:いません|いない|おりません|いなくて|おらず|い)|"
    r"(?:間違い|誤り|ミス|誤記|誤植|嘘|ウソ|不備|問題|嘘偽り|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目|必要))?)(?:は|が|も|では|じゃ)?\s*(?:ありません|ないです|ございません|ない|なく)|"
    r"間違いな(?:く|い)(?:と\s*思っ?て\s*(?:い(?:ます|ました|た)|た))?|"
    r"(?:正し(?:い|く|くて)|正確(?:な|で)?|正解|事実|本当|真実|確か|正式(?:な)?|同じ|一緒|同一|そのまま|合っ?て(?:い(?:る|ます|た|ました|て)|おり))(?:\s*(?:情報|内容|数値|数字|値|もの|こと))?(?:です|でした|だ|である|であり|であって|で|(?:と|だと)\s*思っ?て\s*(?:い(?:ます|ました|た)|た))?)"
    r")$"
)
_DANGLING_TOPIC_OR_DISCOURSE_FRAG_RE = re.compile(
    rf"(?:^{_LEAD_DISCOURSE_CONJ_PAT}$|"
    r"(?:(?:だけ|のみ|ばかり)(?:では|じゃ)?なく(?:て)?|ばかりか|のみならず|(?:は|も)もちろん|はもとより|に加えて|のほか(?:に)?|以外(?:に)?も|(?:では|じゃ)なく(?:て)?|(?:だけ|のみ|ばかり)(?:は|が|も|を|に)?|は|(?<!ですが)(?<!ませんが)(?<!ましたが)(?<!ますが)(?<!でしたが)(?<!ないが)(?<!かったが)(?<!いたが)(?<!いるが)が|も|を|に(?:は|も)?|と(?:は|も)?|や|および|及び|ならびに|で(?:は|も)?|から|より|について(?:は)?|に関して(?:は)?|に関しまして(?:は)?|につきまして(?:は)?|の場合(?:は)?|なら|だと|とも|共)$)"
)
_PURE_SPEC_CLAUSE_STRIP_RE = re.compile(
    r"(?:ビタミン[A-Za-zＡ-Ｚ0-9０-９]*|ナイアシンアミド|レチノール|ヒアルロン酸|コラーゲン|セラミド|鉄分|葉酸|亜鉛|カルシウム|マグネシウム|ルテイン|GABA|ギャバ|"
    r"本品|当商品|この商品|本体|外箱|化粧箱|梱包|容器|サンプル|詰め替え(?:用)?|通常|標準|一般|現行|現在|今|実際|本当|正味|実質|定格|満水|実用|内容|販売|当店|商品|希望小売|メーカー希望小売|参考(?:値|用|価格)?|仮(?:の)?(?:数字|数値|価格|容量)?|"
    r"予定(?:してい(?:ます|ました)|です)?|見込み|目安|会員限定|初回限定|お試し(?:用)?|税込(?:み)?|税抜(?:き)?|税別|外税|消費税(?:別|別途|込み|込)?|送料(?:無料|込み|別)?|配送料|配送費|配達料|返送費|手数料|年会費|入会金|別途|別で|かかり(?:ます|ません)|"
    r"サイズ|容量|内容量|正味量|正味重量|内容重量|総容量|総重量|総量|分量|量|重さ|重量|質量|寸法|長さ|全長|幅|横幅|高さ|奥行(?:き)?|厚み?|厚さ|直径|枚数|個数|粒数|本数|回数|"
    r"価格|お値段|値段|金額|料金|売価|単価|定価|卸値|頭金|数値|数字|値|"
    r"[0-9０-９一二三四五六七八九十百千万億.,，．／/⁄∕÷⧸╱×✕✖∗＋\+－\-:：〜~～\u00bc-\u00be\u2150-\u215f]+|"
    r"万円|千円|円|mAh|Wh|W|ml|mL|L|ℓ|リットル|ミリリットル|cc|kg|㎏|キログラム|キロ|g|グラム|mg|ミリグラム|cm|センチ|mm|ミリ|メートル|m|枚|個|粒|包|袋|本|箱|缶|瓶|ボトル|パック|セット|ケース|ダース|つ|"
    r"パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー|percent|PERCENT|pct|PCT|[%％‰‱]|割|倍|半分|半量|半額|半値|折半|"
    r"入り|入|分|あたり|当たり|につき|から|まで|以上|以下|未満|前後|程度|約|およそ|ちょうど|うち|内|"
    r"ではありません|じゃありません|ではない|じゃない|不要(?:です)?|無料(?:です)?|なし|無し|"
    r"になります|となります|でございます|でした|です|である|だ|は|が|も|の|で|に|を|と|や|[、，・／/\s（()）※＊]+)"
)
_INLINE_ADVERSATIVE_RETRACTION_SPLIT_RE = re.compile(
    r"^(.+?(?:ない|ず|ます|ました|です|だ|い|る|た))(?:が|けど|けれど|けれども|ものの)\s*"
    r"((?:これ|それ|上記|以上|この|その|上の?|前の?|ここまでの?|これまでの?|どちらも|両方|すべて|全て|全部|商品|製品|品物|対象|数字|数値|分量|正し|正確|実は逆|逆です|取り違え|混同|忘れ|無視|他商品|別商品|他製品|別製品|他の?(?:商品|製品|品物|美容液|モデル)|別の?(?:商品|製品|品物|美容液|モデル)|他社|旧商品|従来品|比較対象|記載ミス|表記ミス|誤記|誤植|勘違い|思い違い|間違い|誤り|嘘|ウソ|デマ|無効|事実と異な|撤回|取り消|取消|訂正).*)$"
)


def _unwrap_claim_discourse_clause(raw_cl: str) -> str:
    u = re.sub(r"^[※＊・\s]+|\s+$", "", str(raw_cl or ""))
    while (
        (u.startswith("（") and u.endswith("）") and "）" not in u[1:-1])
        or (u.startswith("(") and u.endswith(")") and ")" not in u[1:-1])
        or (u.startswith("「") and u.endswith("」") and "」" not in u[1:-1])
        or (u.startswith("『") and u.endswith("』") and "』" not in u[1:-1])
    ):
        u = re.sub(r"^[※＊・\s]+|\s+$", "", u[1:-1])
    u = re.sub(r"^(?:ですが|だけど|だけれど(?:も)?|けれど(?:も)?|しかし(?:ながら)?|だが|でも|ところが|とはいえ|もっとも|一方(?:で)?|が|けど|ものの)[、，,\s]*", "", u)
    return u


def _classify_claim_retraction_scope_core(u: str) -> tuple[str, bool]:
    if not u:
        return "none", False
    m_sc, _, _, m_fwd = _classify_mistake_clause_target_scope(u)
    if m_sc != "none":
        return m_sc, m_fwd
    if _NEGATED_SPEC_ERROR_ASSURANCE_RE.search(u):
        return "none", False
    is_fwd = bool(
        re.search(
            r"^(?:ただし|なお|また|※|＊)?[、，\s]*(?:以下|下記|次|これより下|ここから先)(?!(?:回|日|月|年|ステップ|のメイク|のベース|のスキンケア|のケア|の支度))",
            u,
        )
    )
    if _PURE_PRICE_CAP_SPEC_SUBJ_ONLY_RE.search(u):
        return "price_cap_only", is_fwd
    if _NEUTRAL_DEICTIC_DISQUAL_RE.search(u) or _CLAIM_NOUN_RETRACTION_RE.search(u):
        if _PURE_NUMERIC_SUBJ_ONLY_RE.search(u):
            return "numeric_only", is_fwd
        return "all_claims", is_fwd
    return "none", False


def _classify_claim_retraction_scope(raw_cl: str) -> tuple[str, bool]:
    return _classify_claim_retraction_scope_core(
        _normalize_kv_or_bracket_retraction_seg(_unwrap_claim_discourse_clause(raw_cl))
    )


def _is_pure_price_or_cap_spec_clause(raw_cl: str, target_prod_ctx: str) -> bool:
    u = _unwrap_claim_discourse_clause(raw_cl)
    u_core = re.sub(r"(?:ですが|だけど|だけれど|けれど|けれども|ものの|とはいえ|が|けど|(?<!な)し)\s*$", "", u).strip()
    if not u_core:
        return True
    if _TRIVIAL_DISCOURSE_HEADING_RE.fullmatch(u_core) or _META_DISCOURSE_NON_CLAIM_CLAUSE_RE.fullmatch(u_core) or _is_truth_assurance_clause(u_core):
        return True
    if classify_sentence_polarity(u_core, target_prod_ctx) != "fact":
        return False
    u_norm = _norm_cap_numeric_str(u_core)
    has_spec_signal = bool(
        re.search(r"[0-9]\s*円", u_norm)
        or _MEAS_UNIT_IN_SENT_RE.search(u_norm)
        or _ALL_CAP_QTY_SCRUB_RE.search(u_norm)
        or _SPEC_PRICE_NOUN_RE.search(u_norm)
        or _SPEC_CAP_NOUN_RE.search(u_norm)
        or re.search(r"送料|配送料|配送費|配達料|返送費|手数料|年会費|入会金", u_norm)
    )
    if not has_spec_signal:
        return False
    rem = _PURE_SPEC_CLAUSE_STRIP_RE.sub("", u_norm)
    return not bool(re.search(r"[一-龠ぁ-んァ-ヶーA-Za-z]", rem))


def _has_sequential_claim_retraction(sents_list: list[str], target_prod_ctx: str) -> bool:
    sents_list = _rejoin_incomplete_retraction_sents(sents_list)
    saw_non_spec = False
    saw_numeric_non_spec = False
    fwd_all = False
    fwd_num = False

    for raw_s in sents_list:
        s_trim = _normalize_kv_or_bracket_retraction_seg(str(raw_s or "").strip())
        if not s_trim:
            continue
        paren_txts: list[str] = []
        for mp in re.finditer(r"[（(【［\[「『〈《]([^）)】］\]」』〉》]{1,64})[）)】］\]」』〉》]", s_trim):
            paren_txts.extend(_segment_shared_predicate_clauses(mp.group(1).strip()))
        s_no_paren = re.sub(r"[（(【［\[「『〈《][^）)】］\]」』〉》]{1,64}[）)】］\]」』〉》]", " ", s_trim).strip()
        sub_parts: list[str] = []
        for rp in _segment_shared_predicate_clauses(s_no_paren):
            m_adv = _INLINE_ADVERSATIVE_RETRACTION_SPLIT_RE.match(rp)
            if m_adv:
                sub_parts.append(m_adv.group(1).strip())
                sub_parts.append(m_adv.group(2).strip())
            else:
                sub_parts.append(rp)

        sent_non_spec = False
        sent_num_non_spec = False
        for sp in sub_parts:
            sc_sub, fwd_sub = _classify_claim_retraction_scope(sp)
            if sc_sub != "none":
                if sc_sub == "all_claims":
                    if fwd_sub:
                        fwd_all = True
                    elif saw_non_spec or sent_non_spec:
                        return True
                elif sc_sub == "numeric_only":
                    if fwd_sub:
                        fwd_num = True
                    elif saw_numeric_non_spec or sent_num_non_spec:
                        return True
                continue
            if not _is_pure_price_or_cap_spec_clause(sp, target_prod_ctx):
                sent_non_spec = True
                has_num_tok = bool(
                    re.search(
                        r"[0-9０-９]|[一二三四五六七八九十百千万]+\s*(?:ml|mL|L|cc|g|kg|mg|cm|mm|m|枚|個|粒|包|本|杯|時間|分|秒|回|滴)",
                        sp,
                    )
                )
                if has_num_tok:
                    sent_num_non_spec = True
                if fwd_all:
                    return True
                if fwd_num and has_num_tok:
                    return True

        if sent_non_spec:
            saw_non_spec = True
        if sent_num_non_spec:
            saw_numeric_non_spec = True

        if paren_txts:
            for p_txt in paren_txts:
                sc_p, fwd_p = _classify_claim_retraction_scope(p_txt)
                if sc_p == "all_claims":
                    if fwd_p:
                        fwd_all = True
                    elif saw_non_spec or sent_non_spec:
                        return True
                elif sc_p == "numeric_only":
                    if fwd_p:
                        fwd_num = True
                    elif saw_numeric_non_spec or sent_num_non_spec:
                        return True

    return False


def analyze_evidence_polarity_and_episodes(*args: Any, **kwargs: Any) -> dict[str, Any]:
    """Evidence analysis, then add what the viewer sees after tapping (price) to every composed CTA line."""
    result = _analyze_evidence_polarity_and_episodes_core(*args, **kwargs)
    for ep_cta in (result.get("custom_episodes") or {}).values():
        lns_cta = ep_cta.get("lines_3clip") if isinstance(ep_cta, dict) else None
        if isinstance(lns_cta, list) and len(lns_cta) == 3:
            lns_cta[2] = add_cta_value_cue(lns_cta[2])
    return result


def _analyze_evidence_polarity_and_episodes_core(
    evidence_text: str,
    spoken_product: str,
    full_name: str,
    mech_id: str,
    mech_label: str = "",
    is_bundle: bool = False,
    title_ctx: str = "",
) -> dict[str, Any]:
    """
    Predicate-Level Polarity, Prohibition, Hedged-Denial, Discourse-Heading Scope & Exact-Spec Episode Synthesizer (v7.4).
    """
    clean_ev_all = scrub_urls_from_raw_text(evidence_text or "").strip()
    result: dict[str, Any] = {
        "has_meaningful_evidence": False,
        "prohibition_only": False,
        "contraindicated_angles": set(),
        "custom_episodes": {},
        "recommended_angle": "",
        "snippets": [],
        "cautions": [],
        "visual_overrides": {},
        "keyframe_overrides": {},
        "shot_overrides": {},
        "lighting_override": "",
    }
    if len(clean_ev_all) < 8:
        return result

    raw_sents = [
        s.strip()
        for s in re.split(r"[。！？!?\n\r]+", clean_ev_all)
        if 1 <= len(s.strip()) <= 200
        and re.search(r"[一-龠ぁ-んァ-ヶーA-Za-z0-9０-９×✕✖○◯]", s)
        and not EC_SEO_SPAM_RE.search(s)
    ]
    if not raw_sents:
        return result

    eff_title_ev = (title_ctx or f"{full_name} {spoken_product}").strip()
    t_is_ref_ev = bool(REFILL_VARIANT_WORD_RE.search(eff_title_ev)) or _evidence_identifies_target_as_refill(clean_ev_all)
    t_is_tri_ev = bool(TRIAL_VARIANT_WORD_RE.search(eff_title_ev))
    t_is_lrg_ev = bool(LARGE_VARIANT_WORD_RE.search(eff_title_ev))
    t_is_mul_ev = bool(MULTISET_VARIANT_TITLE_RE.search(eff_title_ev))
    t_terms_ev, t_cat_rx_ev, f_cat_rx_ev = _resolve_product_category_owner_rxs(eff_title_ev)

    prohibition_sents: list[str] = []
    neg_sents: list[str] = []
    pos_sents: list[str] = []
    neutral_fact_sents: list[str] = []
    target_ev_sents: list[str] = []

    has_foreign_or_3rd_party = False
    in_non_target_sec_ev = False
    saw_non_target_sec_ev = False
    saw_explicit_target_sec_ev = False
    for s in raw_sents:
        sc_hdr_ev, rem_hdr_ev = _classify_section_heading_scope(
            s,
            t_is_ref_ev,
            t_is_tri_ev,
            t_is_lrg_ev,
            t_is_mul_ev,
            t_terms_ev,
            t_cat_rx_ev,
            f_cat_rx_ev,
        )
        if sc_hdr_ev == "non_target":
            in_non_target_sec_ev = True
            saw_non_target_sec_ev = True
            result["snippets"].append(f"仕様・観察原文: 「{s[:160]}」")
            continue
        if sc_hdr_ev == "target":
            in_non_target_sec_ev = False
            saw_explicit_target_sec_ev = True
            result["snippets"].append(f"仕様・観察原文: 「{s[:160]}」")
            if not rem_hdr_ev:
                continue
            s_eff = rem_hdr_ev
        elif in_non_target_sec_ev:
            if _sentence_resets_to_target_product(s, t_is_ref_ev, t_terms_ev):
                in_non_target_sec_ev = False
                saw_explicit_target_sec_ev = True
                s_eff = s
            else:
                if len(result["snippets"]) < 16:
                    result["snippets"].append(f"仕様・観察原文: 「{s[:160]}」")
                continue
        else:
            if _sentence_resets_to_target_product(s, t_is_ref_ev, t_terms_ev):
                saw_explicit_target_sec_ev = True
            s_eff = s

        target_ev_sents.append(s_eff)
        if s_eff == s:
            pol_raw_snip = classify_sentence_polarity(s_eff, f"{full_name} {spoken_product}")
            if pol_raw_snip == "prohib":
                result["snippets"].append(f"禁止・非対応条件: 「{s[:160]}」")
            elif pol_raw_snip == "neg":
                result["snippets"].append(f"注意点・制約原文: 「{s[:160]}」")
            elif pol_raw_snip == "pos":
                result["snippets"].append(f"肯定根拠原文: 「{s[:160]}」")
            elif len(result["snippets"]) < 16:
                result["snippets"].append(f"仕様・観察原文: 「{s[:160]}」")

    for s_rej in _rejoin_incomplete_retraction_sents(target_ev_sents):
        is_pure_meta_ev = _is_pure_price_cap_only_meta_sentence(s_rej) or _is_pure_truth_assurance_sentence(s_rej)
        if is_pure_meta_ev:
            continue
        if _has_foreign_named_subject(s_rej, f"{full_name} {spoken_product}") or THIRD_PERSON_EXPERIENCER_RE.search(s_rej):
            has_foreign_or_3rd_party = True
        pol = classify_sentence_polarity(s_rej, f"{full_name} {spoken_product}")
        if pol == "prohib":
            prohibition_sents.append(s_rej)
        elif pol == "neg":
            neg_sents.append(s_rej)
        elif pol == "pos":
            pos_sents.append(extract_affirmed_clause(s_rej))
        else:
            neutral_fact_sents.append(strip_negated_correction_spans(s_rej))

    if neutral_fact_sents:
        neutral_fact_sents = [
            nf for nf in _rejoin_incomplete_retraction_sents(neutral_fact_sents)
            if not (_is_pure_price_cap_only_meta_sentence(nf) or _is_pure_truth_assurance_sentence(nf))
        ]

    result["has_meaningful_evidence"] = True
    if (saw_non_target_sec_ev and not target_ev_sents) or (in_non_target_sec_ev and not saw_explicit_target_sec_ev):
        result["cautions"].append("見出し・対象指定が詰め替え用・別売り・付属品・旧仕様等の非対象区分に切り替わったまま本品へ戻らないため、台本出力を保留しました。")
        return result
    if has_foreign_or_3rd_party:
        result["cautions"].append("他社・旧商品・比較対象または第三者の感想が含まれており対象商品本人の確定根拠として採用できないため台本出力を保留しました。")
        return result
    if _has_sequential_claim_retraction(target_ev_sents, f"{full_name} {spoken_product}"):
        result["cautions"].append("特徴・口コミ・使用条件が直後または注記で誤り・撤回・他商品情報として否定されているため台本出力を保留しました。")
        return result
    has_wo_only_prohib = (
        mech_id == "skillet_steam_food"
        and bool(prohibition_sents)
        and all(bool(re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", ps)) for ps in prohibition_sents)
    )
    if not pos_sents and not neutral_fact_sents and not neg_sents and prohibition_sents and not has_wo_only_prohib:
        result["prohibition_only"] = True
        result["cautions"].append("禁止事項・非対応条件のみが入力されており肯定的な使用根拠が未確認のため、台本出力を保留しました。")
        return result

    clean_ev = "。".join(target_ev_sents) if target_ev_sents else clean_ev_all
    corr_ev = strip_negated_correction_spans(clean_ev)
    joined_prohib = " / ".join(prohibition_sents)
    joined_neg = " / ".join(neg_sents)
    joined_pos = " / ".join(pos_sents)
    joined_pos_and_fact = " / ".join(pos_sents + neutral_fact_sents)

    # --- Visual & Texture Overrides Strictly from Verified Source Words ---
    if re.search(r"乳白色|白い液|白濁", clean_ev):
        result["visual_overrides"]["texture_visual"] = (
            "milky-white opaque serum drop dispensing from the glass dropper pipette"
            if ("スポイト" in clean_ev or mech_id == "dropper_bottle")
            else "milky-white translucent formula matching the described texture"
        )
    elif re.search(r"黄色いオイル|ビタミンカラー", clean_ev):
        result["visual_overrides"]["texture_visual"] = "clear golden-yellow cleansing oil dispensing from the pump onto wet hands"
    elif re.search(r"白いバーム", clean_ev) and re.search(r"スパチュラ", clean_ev):
        result["visual_overrides"]["texture_visual"] = "smooth white solid cleansing balm lifted cleanly with a small spatula from the open jar"
    elif re.search(r"白い泡", clean_ev):
        result["visual_overrides"]["texture_visual"] = "plump dense white foam dispensing cleanly from the pump head onto one hand"

    if is_bundle:
        result["visual_overrides"]["package_visual"] = "the complete multi-item product set arranged together exactly as shown in @Image1 without omitting either container"
        result["cautions"].append("セット商品のため単品の容器だけに誤認させず紹介する。")

    if mech_id == "sheet_mask_pad":
        has_tweezers_doc = bool(re.search(r"ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)", joined_pos_and_fact)) and not bool(
            re.search(r"ピンセット[はをがも]?\s*(?:使わ|使いません|不要|なし|ない)", clean_ev)
        )
        if not has_tweezers_doc:
            result["keyframe_overrides"]["kf1_subject"] = (
                "unretouched hands holding the exact open tub or pack from @Image1 in the upper-center frame "
                "(keeping its exact container geometry, color, and front label typography untouched) "
                "while clean fingers lift one moistened cotton pad above a lived-in washstand"
            )
            result["shot_overrides"]["clip1_shots_3"] = [
                ["24mm chest-height first-person handheld mobile POV with organic wrist sway", "starting mid-action with @Image1 open on the lived-in washstand as clean fingers lift one moistened pad cleanly from the stack", "damp cotton pad peel and subtle sleeve rustle"],
                ["close palm-distance handheld mobile angle moved near the pad with slight autofocus settle", "tilting the moist textured pad surface slightly toward morning window light", "subtle wet cotton touch"],
                ["close downward handheld mobile view", "laying the moist pad gently onto bare unretouched back-of-hand skin", "soft damp cotton landing on skin"],
            ]

    evening_lamp_lighting = "Warm quiet evening indoor bedroom lamp light casting soft natural shadows across a lived-in bedside table with subtle raw mobile low-light sensor grain"

    # --- Predicate-Level Morning Prohibition vs Concrete Morning Defect Experience vs Morning Positive ---
    morning_prohibited = bool(
        re.search(
            r"(朝|メイク前|日中)[^。！？!?\n]{0,22}(使用しないで|使わないで|使えません|使えない|使用できません|使用できない|(?:使う|使用する)ことは?でき|おやめ|避けて|控えて|禁止|不可|不向き|向きません|向かない|向いてい|おすすめしません|推奨しません)",
            joined_prohib,
        )
    )
    morning_personal_complaint = bool(
        re.search(
            r"(朝|メイク前|ファンデ)[^。！？!?\n]{0,42}(よれ(?:ます|まし|た|て|る|やす)|ヨレ(?:ます|まし|た|て|る|やす)|崩れ(?:ます|まし|た|て|る|やす)|(?:ベタ|べた|ペタ)つ(?:きが残|きます|きまし|いた)|困り|困っ)|夜しか使え",
            joined_neg,
        )
    )
    explicit_night_usage = bool(
        re.search(r"夜(?:しか|は|に|用|の|だけ).{0,20}(?:使|塗|ケア|ひと拭き|拭き|[1一]滴|なじま)|夜に使用|夜はスポイト", corr_ev)
        and not re.search(
            r"夜[^。！？!?\n]{0,24}(?:使用しないで|使わないで|ないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|禁止|不可|不向き|荒れ|かゆ|ピリつ|ヒリヒリ|ダメ|NG|失敗)",
            clean_ev,
        )
    )
    not_fragrance_free = bool(re.search(r"(無香料|無臭).{0,6}(?:では|じゃ)(?:ありません|ない|なく)", joined_prohib + " " + clean_ev))

    if morning_prohibited:
        result["cautions"].append("『朝・メイク前には使用できない』旨の禁止条件があるため、朝訴求と昼光演出を全面遮断しました。")
        result["contraindicated_angles"].update({"morning_pain"})
        if explicit_night_usage and not neg_sents:
            result["lighting_override"] = evening_lamp_lighting
            result["keyframe_overrides"] = {
                "shot_genre": "Raw unedited vertical 9:16 indoor-lamp mobile camera-roll frame (24mm native wide-angle lens, deep natural bedroom focus without fake portrait blur)",
                "kf3_evidence": "realistic finger contact shadows against the container surface under warm evening indoor lamp reflection",
                "context_rest": "a lived-in Japanese bedroom bedside table under warm indoor lamp light with pillow corner in natural smartphone focus behind, tilted slightly downward so bare tabletop fills the lower third of the frame",
            }
            if mech_id == "sheet_mask_pad":
                has_night_tweezers = "ピンセット" in corr_ev and not bool(re.search(r"ピンセット[はをがも]?\s*(?:使わ|使いません|不要|なし|ない)", clean_ev))
                act_p = "ピンセットで1枚取ってひと拭きするだけ" if has_night_tweezers else "1枚取って優しくひと拭きするだけ"
                lift_act_en = (
                    "starting mid-action with @Image1 open under warm indoor lamp light as clean hands use slim tweezers to lift one moistened pad"
                    if has_night_tweezers
                    else "starting mid-action with @Image1 open under warm indoor lamp light as clean fingers lift one moistened pad cleanly"
                )
                if not has_night_tweezers:
                    result["keyframe_overrides"]["kf1_subject"] = "unretouched hands holding the exact open tub or pack from @Image1 in the upper-center frame (keeping its exact container geometry, color, and front label typography untouched) while clean fingers lift one moistened cotton pad under warm indoor lamp light"
                result["shot_overrides"] = {
                    "clip1_shots_3": [
                        ["24mm chest-height first-person evening handheld mobile POV with organic wrist sway", lift_act_en, "damp cotton pad lift and sleeve rustle"],
                        ["close palm-distance handheld mobile angle with slight autofocus settle", "tilting the moist textured pad surface under warm evening lamp light", "subtle wet cotton touch"],
                        ["close downward handheld mobile view", "laying the pad gently onto bare unretouched back-of-hand skin", "soft damp cotton landing on skin"],
                    ],
                    "clip2_shots_3": [
                        ["close palm-distance 24mm handheld mobile view with natural micro-sway", "gliding the moist pad in one gentle straight pass across bare skin under warm evening lamp light", "soft damp cotton wipe across skin"],
                        ["chest-height downward first-person mobile POV", "the refreshed skin settles calmly under warm indoor bedroom light", "light loungewear sleeve rustle"],
                        ["24mm bedside handheld mobile shot", "snapping the lid of @Image1 shut neatly on the bedside table", "crisp plastic lid snap shut"],
                    ],
                    "clip3_shots_3": [
                        ["24mm chest-height handheld mobile POV", "picking up the closed @Image1 container casually beside the warm bedside lamp", "light container lift off wood"],
                        ["close handheld mobile front view brought smoothly near @Image1", "keeping the upright front label typography of @Image1 facing the phone lens squarely in sharp focus", "subtle finger grip shift"],
                        ["casual downward-angled handheld mobile framing", "holding @Image1 steady in the upper-center frame leaving bare bedside table surface across the lower third", "quiet untreated evening bedroom air"],
                    ],
                }
                night_lines = [
                    "このパッドは朝は使えないから、夜の洗顔後のケア専用にしてる。",
                    compress_japanese_to_budget(f"夜に{act_p}で、寝る前の手入れが手早く済む。", 38),
                    compress_japanese_to_budget(f"夜用パッドで探してる人は{full_name}、左下で見てみて。", 38),
                ]
            else:
                act_s = (
                    ("スポイトで1滴ずつ取ってなじませるだけ" if re.search(r"[1一]滴ずつ", corr_ev) else "スポイトで1滴取ってなじませるだけ")
                    if ("スポイト" in corr_ev and re.search(r"[1一]滴", corr_ev))
                    else (
                        "スポイトで取ってなじませるだけ"
                        if "スポイト" in corr_ev
                        else (
                            "ワンプッシュ取ってなじませるだけ"
                            if "ワンプッシュ" in corr_ev
                            else ("ポンプを押してなじませるだけ" if "ポンプ" in corr_ev else "寝る前にゆっくりなじませるだけ")
                        )
                    )
                )
                if mech_id == "dropper_bottle":
                    result["shot_overrides"] = {
                        "clip1_shots_3": [
                            ["24mm chest-height evening first-person handheld mobile POV with organic wrist sway", "starting mid-motion as a natural hand lifts the dropper straight out of the exact bottle @Image1 under warm indoor lamp light", "crisp glass pipette clink against bottle rim"],
                            ["close palm-distance handheld mobile angle with slight autofocus settle", "the pipette tip releases one single drop onto bare unretouched back-of-hand skin", "soft liquid drop landing on skin"],
                            ["casual close handheld mobile view with subtle breathing drift", "the drop rests cleanly on natural skin under warm evening indoor lamp light", "faint evening bedroom air and wrist shift"],
                        ],
                        "clip2_shots_3": [
                            ["close palm-distance 24mm handheld mobile view with natural micro-sway", "one index fingertip glides in one relaxed stroke across the drop under warm lamp light", "soft wet serum glide on skin"],
                            ["chest-height downward first-person mobile POV", "turning the hand slightly under warm evening indoor lamp light showing a calm finish", "soft loungewear sleeve rustle"],
                            ["24mm bedside handheld mobile shot", "setting @Image1 back onto a lived-in wooden bedside tray", "gentle glass base tap on wood"],
                        ],
                        "clip3_shots_3": [
                            ["24mm chest-height handheld mobile POV", "picking up the exact bottle @Image1 casually beside the warm bedside lamp", "light bottle lift tap"],
                            ["close handheld mobile front view brought smoothly near @Image1", "holding @Image1 upright within 10 degrees of the phone lens so the printed label stays tack-sharp", "subtle finger grip shift"],
                            ["casual downward-angled handheld mobile framing", "holding @Image1 steady in the upper-center frame leaving bare bedside table surface across the lower third", "quiet untreated evening room air"],
                        ],
                    }
                night_lines = [
                    "このケアは朝のメイク前には使えないから、寝る前の夜専用にしてる。",
                    compress_japanese_to_budget(f"夜は{act_s}で、1日の終わりの習慣にしやすい。", 38),
                    compress_japanese_to_budget(f"夜用ケアで探してる人は{full_name}、左下で見てみて。", 38),
                ]
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "朝使用NG遵守・寝る前の夜専用ケア実演編（原文準拠）",
                "demand_vs": "朝は使えない夜専用ケアを使う時間帯を間違えず取り入れたい場面",
                "scene_summary": "夜の室内ランプ照明のもとで寝る前のケアとして使う1場面",
                "benefit_core": "朝を避けて夜のケア専用として手順どおり使える",
                "lines_3clip": night_lines,
            }
            result["recommended_angle"] = "skeptic_flip"
            result["contraindicated_angles"] = {"gap_surprise", "morning_pain", "stop_regret", "time_saving_hack"}
            return result
        else:
            result["prohibition_only"] = True
            return result

    if morning_personal_complaint and not morning_prohibited:
        non_morning_neg = any(
            not re.search(
                r"(?:朝|メイク前|ファンデ)[^。！？!?\n]{0,42}(?:よれ(?:ます|まし|た|て|る|やす)|ヨレ(?:ます|まし|た|て|る|やす)|崩れ(?:ます|まし|た|て|る|やす)|(?:ベタ|べた|ペタ)つ(?:きが残|きます|きまし|いた)|困り|困っ)|^夜しか使え",
                ns,
            )
            for ns in neg_sents
        )
        if not explicit_night_usage or non_morning_neg:
            return result
        has_dropper_fact = "スポイト" in corr_ev
        has_milky_fact = bool(re.search(r"乳白色|白い液", corr_ev))
        has_sticky_fact = bool(re.search(r"(?:ベタ|べた|ペタ)つきが残", corr_ev))
        if has_dropper_fact and has_milky_fact and has_sticky_fact:
            body_night = "スポイトで出る乳白色の液はベタつきが残るから、私は夜だけ使ってる。"
        elif has_sticky_fact:
            body_night = "塗ったあとにベタつきが残るから、朝は避けて夜だけ使うようにしてる。"
        else:
            body_night = "朝のメイク前だとよれやすいから、私は寝る前の夜だけ使ってる。"
        hook_night = (
            "朝のメイク前に塗ったらベタつきが残って、ファンデがよれちゃったんだよね。"
            if has_sticky_fact
            else "朝のメイク前にこれを塗ったら、私はファンデがよれちゃったんだよね。"
        )
        result["cautions"].append("口コミで『朝メイク前はファンデがよれる・ベタつきが残る』と報告されているため朝訴求を禁止し、個人の夜使用体験と室内夜照明に限定しました。")
        result["lighting_override"] = evening_lamp_lighting
        result["keyframe_overrides"] = {
            "shot_genre": "Raw unedited vertical 9:16 indoor-lamp mobile camera-roll frame (24mm native wide-angle lens, deep natural bedroom focus without fake portrait blur)",
            "kf1_subject": "an unretouched hand already mid-motion lifting the dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched) in the upper-center frame above a lived-in bedside tray",
            "kf2_evidence": "natural unretouched skin micro-grain, warm evening indoor lamp highlight on the milky-white drop dome, and natural surface tension before spreading",
            "kf3_evidence": "realistic finger contact shadows against the bottle surface and warm evening indoor lamp reflection",
            "context_rest": "a lived-in Japanese bedroom bedside table under warm lamp light with crumpled cotton bedding edge in natural smartphone focus behind, tilted slightly downward so bare tabletop fills the lower third of the frame",
        }
        drop_adj = "milky-white" if has_milky_fact else "serum"
        result["shot_overrides"] = {
            "clip1_shots_3": [
                ["24mm chest-height evening first-person handheld mobile POV with organic wrist sway", "starting mid-motion as a hand lifts the dropper straight out of the exact bottle @Image1 under warm indoor lamp light", "crisp glass pipette clink against bottle rim"],
                ["close palm-distance handheld mobile angle with slight autofocus settle", f"the pipette tip releases a {drop_adj} drop onto bare unretouched back-of-hand skin", "soft liquid drop landing on skin"],
                ["casual close handheld mobile view with subtle breathing drift", f"the {drop_adj} drop rests on natural skin under warm evening indoor lamp light", "faint evening bedroom air and wrist shift"],
            ],
            "clip2_shots_3": [
                ["close palm-distance 24mm handheld mobile view with natural micro-sway", "one index fingertip spreads the drop gently across back-of-hand skin in one calm stroke", "soft wet serum glide on skin"],
                ["chest-height downward first-person mobile POV", "the skin surface catches warm evening lamp light naturally", "soft loungewear sleeve rustle"],
                ["24mm bedside handheld mobile shot", "setting @Image1 back onto a lived-in wooden bedside night-care tray", "gentle glass base tap on wood"],
            ],
            "clip3_shots_3": [
                ["24mm chest-height handheld mobile POV", "picking up the exact bottle @Image1 casually beside the warm bedside lamp", "light bottle lift tap"],
                ["close handheld mobile front view brought smoothly near @Image1", "holding @Image1 upright within 10 degrees of the phone lens so the printed label stays tack-sharp", "subtle finger grip shift"],
                ["casual downward-angled handheld mobile framing", "holding @Image1 steady in the upper-center frame leaving bare bedside table surface across the lower third", "quiet untreated evening room air"],
            ],
        }
        result["custom_episodes"] = {
            "skeptic_flip": {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "朝はベタつき・よれが出たため「夜だけ」使う正直切り分け編（原文準拠）",
                "demand_vs": "朝のメイク前に塗ったらファンデがよれた実体験",
                "scene_summary": "夜の室内ランプ照明のもとで、朝のメイク前を避けて夜だけ使っている個人の切り分け",
                "benefit_core": "朝のメイク前を避けて夜のケア時間だけに絞って使える",
                "lines_3clip": [
                    hook_night,
                    compress_japanese_to_budget(body_night, 38),
                    compress_japanese_to_budget(f"夜用のケアで探してる人は{full_name}、合うか左下で見てみて。", 38),
                ],
            }
        }
        result["recommended_angle"] = "skeptic_flip"
        result["contraindicated_angles"] = {"gap_surprise", "morning_pain", "stop_regret", "time_saving_hack"}
        return result

    # 1) Skincare / Toner Pad positive morning makeup evidence (ONLY from genuinely positive sentences!)
    if mech_id in {"dropper_bottle", "pump_bottle", "tube_cream", "sheet_mask_pad"} and not prohibition_sents:
        morning_pos_hit = (
            not morning_prohibited
            and not morning_personal_complaint
            and not neg_sents
            and bool(
                re.search(
                    r"(?:メイク前|朝|洗顔後).{0,28}(?:ベタつか|べたつか|ペタつか|ベタつきにく|さらっと|サラッと|よれ|ヨレ|崩れ|(?:ノリ|のり)が良|すぐ(?:に)?(?:下地|ファンデ|次|メイク)|待たずに?(?:下地|ファンデ|次|メイク)|邪魔になら)|"
                    r"(?:ファンデ|下地|ベースメイク|化粧ノリ|化粧のり).{0,16}(?:よれない|よれず|よれにく|良|いい|邪魔になら)",
                    joined_pos,
                )
            )
        )
        if morning_pos_hit:
            is_pad = mech_id == "sheet_mask_pad"
            has_every_morning = bool(EXPLICIT_EVERY_MORNING_USE_RE.search(joined_pos_and_fact)) and not bool(NON_DAILY_OR_NON_MORNING_FREQ_RE.search(clean_ev))
            has_morning_makeup_ctx = bool(re.search(r"朝.{0,18}(?:メイク|洗顔|ファンデ|下地|使|塗|なじま|よれ|ベタつ)", joined_pos)) and not bool(re.search(r"毎晩|夜勤", corr_ev))
            has_quick_next = bool(
                re.search(
                    r"すぐ(?:に)?(?:下地|ファンデ|次|メイク|重ね|塗れ|進め)|待たずに?(?:下地|ファンデ|次|メイク|塗れ|進め)|乾き待ち(?:なし|ゼロ|不要)",
                    joined_pos,
                )
            )
            has_no_crease = bool(re.search(r"よれない|よれず|ヨレない|ヨレず|よれにく|ヨレにく|崩れない|崩れず|崩れにく", joined_pos))
            has_non_sticky = bool(re.search(r"ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと", joined_pos))
            if is_pad:
                has_tweezers = bool(re.search(r"ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)", joined_pos_and_fact)) and not bool(re.search(r"ピンセット[はをがも]?\s*(?:使わ|使いません|不要|なし|ない)", clean_ev))
                if not has_tweezers:
                    result["keyframe_overrides"]["kf1_subject"] = "unretouched hands holding the exact open tub or pack from @Image1 in the upper-center frame (keeping its exact container geometry, color, and front label typography untouched) while clean fingers lift one moistened cotton pad above a lived-in washstand"
                    result["shot_overrides"]["clip1_shots_3"] = [
                        ["24mm chest-height first-person handheld mobile POV with organic wrist sway", "starting mid-action with @Image1 open on the lived-in washstand as clean fingers lift one moistened pad cleanly from the stack", "damp cotton pad peel and subtle sleeve rustle"],
                        ["close palm-distance handheld mobile angle moved near the pad with slight autofocus settle", "tilting the moist textured pad surface slightly toward morning window light", "subtle wet cotton touch"],
                        ["close downward handheld mobile view", "laying the moist pad gently onto bare unretouched back-of-hand skin", "soft damp cotton landing on skin"],
                    ]
                has_wipe = bool(re.search(r"ひと拭き|拭き取(?:り|っ|る|れ)|拭(?:き(?:ます|ました)|いて|くと|けば|ける)", joined_pos_and_fact)) and not bool(re.search(r"拭(?:か(?:ない|ず|ないで)|き取ら(?:ない|ず|ないで)|きません)", clean_ev))
                act_phrase = (
                    ("ピンセットで1枚取ってひと拭きすると" if has_tweezers else "メイク前に1枚でひと拭きすると")
                    if has_wipe
                    else ("ピンセットで1枚取って使うと" if has_tweezers else "メイク前に1枚使うと")
                )
                hook_line = "朝の洗顔後、肌がベタつくとすぐ下地やファンデに進めないよね。" if has_morning_makeup_ctx else "メイク前の肌がベタつくと、ベースメイクに進みにくいよね。"
                if has_non_sticky and has_quick_next:
                    body_line = f"これは{act_phrase}、ベタつかずすぐ下地に進める。"
                elif has_non_sticky:
                    body_line = f"これは{act_phrase}、{'肌が' if '肌' in joined_pos else ''}ベタつきにくいんだよね。"
                elif has_quick_next:
                    body_line = f"これは{act_phrase}、すぐ下地に進めるんだよね。"
                else:
                    body_line = f"これは{act_phrase}、メイク前のケアに使える。"
            else:
                has_fande_word = "ファンデ" in joined_pos
                has_shitaji_crease = bool(re.search(r"下地[がはも]\s*(?:よれ|ヨレ|崩れ)", joined_pos)) and not has_fande_word
                has_hada_word = "肌" in joined_pos
                if has_no_crease:
                    c_hook = "ファンデが" if has_fande_word else ("下地が" if has_shitaji_crease else "メイクが")
                    c_body = "ファンデが" if has_fande_word else ("下地が" if has_shitaji_crease else "")
                    hook_line = (
                        f"朝のスキンケアのあと、{c_hook}よれたことない？"
                        if has_morning_makeup_ctx
                        else f"スキンケアのあと、{c_hook}よれたことない？"
                    )
                    if has_every_morning:
                        body_line = f"これはメイク前に使っても{c_body}よれにくくて、毎朝助かってる。"
                    elif has_quick_next:
                        body_line = f"これはメイク前に使っても{c_body}よれにくくて、すぐ次に進める。"
                    else:
                        body_line = f"これはメイク前に使っても、{c_body}よれにくいんだよね。"
                elif has_non_sticky:
                    s_hook = "肌の" if has_hada_word else ""
                    s_body = "肌が" if has_hada_word else ""
                    hook_line = (
                        f"朝のメイク前、{s_hook}ベタつきが引くまで待ってない？"
                        if has_morning_makeup_ctx
                        else f"メイク前のスキンケア、{s_hook}ベタつきが引くまで待ってない？"
                    )
                    if has_every_morning:
                        body_line = f"これはメイク前に使っても{s_body}ベタつきにくくて、毎朝助かってる。"
                    elif has_quick_next:
                        body_line = f"これはメイク前に使っても{s_body}ベタつかず、すぐ下地に進める。"
                    else:
                        body_line = f"これはメイク前に使っても、{s_body}ベタつきにくいんだよね。"
                else:
                    hook_line = (
                        "朝のスキンケアのあと、ベースメイクがうまくのらなかったことない？"
                        if has_morning_makeup_ctx
                        else "スキンケアのあと、ベースメイクがうまくのらなかったことない？"
                    )
                    body_line = "これはメイク前に使っても、ベースメイクの邪魔になりにくい。"
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "メイク前・ファンデ前の使用感編（原文抽出）",
                "demand_vs": "メイク前にベタついたりファンデがよれたりするストレス",
                "scene_summary": "メイク前に使ってスムーズに次のベースメイクへ進める1場面",
                "benefit_core": "メイク前でもベタつきにくくベースメイクへ進みやすい",
                "lines_3clip": [
                    hook_line,
                    body_line,
                    f"メイク前用に探してるなら{full_name}、左下から見てみて。",
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

        if not not_fragrance_free and not neg_sents and re.search(r"無香料|無臭|匂いがな|匂いもな|におわな", joined_pos_and_fact):
            has_daily_ff = bool(EXPLICIT_DAILY_USE_RE.search(joined_pos_and_fact)) and not bool(NON_DAILY_OR_NON_MORNING_FREQ_RE.search(clean_ev))
            result["custom_episodes"]["morning_pain"] = {
                "angle_id": "morning_pain",
                "evidence_backed": True,
                "title": "強い香りが苦手でも使いやすい無香料編（原文抽出）",
                "demand_vs": "香りが鼻に残って途中で使わなくなった前のケア",
                "scene_summary": "においが気になりにくく気兼ねなく使える一場面",
                "benefit_core": "無香料・低臭でにおいを気にせず使える",
                "lines_3clip": [
                    "スキンケアって香りが強いと、使ううちに気になって続かないことあるよね。",
                    "これはにおいが気になりにくいから、毎日ストレスなく使えてる。" if has_daily_ff else "これはにおいが気になりにくいから、気兼ねなく使えてる。",
                    f"香り控えめが好きな人は{full_name}、左下から見てみて。",
                ],
            }
            if not result["recommended_angle"]:
                result["recommended_angle"] = "morning_pain"

    # 2) Wash-off Cleansers & Foaming Hand Soaps (distinct visual actions per sub-type — every claim backed!)
    if mech_id == "wash_off_cleanser" and not neg_sents and not prohibition_sents and not re.search(r"食器|スポンジ|フライパン|鍋|洗濯|掃除|床|トイレ|拭き取り(?:専用|タイプ|のみ)", clean_ev):
        has_white_foam = "白い泡" in joined_pos_and_fact
        has_any_foam = has_white_foam or ("泡" in joined_pos_and_fact)
        has_good_rinse_foam = bool(re.search(r"泡切れ[がもは]?.{0,8}(?:良|いい|よく|早|すっきり)", joined_pos_and_fact))
        if has_any_foam and has_good_rinse_foam:
            has_child = bool(re.search(r"子供|子ども", joined_pos_and_fact))
            has_one_hand = "片手" in joined_pos_and_fact
            has_between_fingers = bool("指の間" in joined_pos_and_fact and re.search(r"広が", joined_pos_and_fact))
            foam_noun = "白い泡" if has_white_foam else "泡"
            if has_child and has_one_hand:
                who = "子どもでも片手で押すだけで"
            elif has_one_hand:
                who = "片手でポンと押すだけで"
            elif re.search(r"ポンプ|押す|押せ|プッシュ", joined_pos_and_fact + full_name):
                who = "ポンプを押すだけで"
            else:
                who = "これなら"
            spread_part = f"{foam_noun}が指の間まで広がって" if has_between_fingers else f"{foam_noun}でそのまま洗えて"
            result["shot_overrides"]["clip1_shots_3"] = [
                ["24mm chest-height washstand handheld mobile POV with organic wrist sway", "starting mid-press as a hand pushes the pump head of the exact bottle @Image1 once over the ceramic sink, dispensing plump dense white foam", "crisp foam pump press and sink porcelain echo"],
                ["close palm-distance handheld mobile angle with slight autofocus settle", "soft dense white foam spreads smoothly between wet fingers with zero manual lathering needed", "soft dense foam cushion rub"],
                ["close angled handheld mobile view over the basin", "lukewarm running tap water splashes across the hands, rinsing the white foam cleanly away in seconds", "lively tap water splash and rinse"],
            ]
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "帰宅直後の洗面所・泡＆泡切れすっきり編（原文抽出）",
                "demand_vs": "帰ってすぐ泡立てたり何度もすすいだりする手洗いの手間",
                "scene_summary": f"洗面所で{who}{foam_noun}が出て、泡切れよくサッとすすげる体験",
                "benefit_core": "泡切れが良くサッとすすげる",
                "lines_3clip": [
                    "外から帰ってすぐの手洗い、まだ泡立てから始めてる？",
                    compress_japanese_to_budget(f"{who}{spread_part}、泡切れもすごくいい。", 38),
                    f"洗面所に置いてる{full_name}、左下から見てみて。",
                ],
            }
            result["recommended_angle"] = "skeptic_flip"
        elif re.search(r"濡れた手(?:で|でも|のまま)(?:も|そのまま)?\s*(?:使(?:え(?:ます|る(?!ポーチ|ケース|袋|ブラシ|容器|ボトル))|う|っ|い)|使用|洗|落と|なじま|OK|対応|大丈夫)", joined_pos_and_fact) and re.search(r"すす(?:ぎ|いで|ぐ|げ)|洗い流", joined_pos_and_fact):
            has_pump_oil = bool(re.search(r"ポンプ|プッシュ", joined_pos_and_fact + full_name))
            oil_act = "ポンプを押してそのまま使えて" if has_pump_oil else "そのまま手にとって使えて"
            result["shot_overrides"]["clip1_shots_3"] = [
                ["24mm chest-height bathroom washstand handheld mobile POV", "starting mid-press as wet hands push the pump of the exact bottle @Image1 once, dispensing golden cleansing oil", "damped pump press and water drip"],
                ["close palm-distance handheld mobile angle with natural micro-sway", "the oil glides effortlessly across wet back-of-hand skin without heavy friction", "silky wet oil glide on skin"],
                ["close angled handheld mobile view over the ceramic basin", "lukewarm running tap water rinses the emulsified oil cleanly off the hand", "running tap water splash and clean rinse"],
            ]
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "お風呂場でも濡れた手のまま使えるクレンジング編（原文抽出）",
                "demand_vs": "一度手を乾いたタオルで拭かないと使えなかったクレンジング",
                "scene_summary": "濡れた手のままなじませ、すすいで落とせるバス・洗面体験",
                "benefit_core": "濡れた手でもそのまま使えてすすぎやすい",
                "lines_3clip": [
                    "クレンジングの前に、わざわざ手を拭いて乾かしてない？",
                    f"これは濡れた手でも{oil_act}、サッとすすげる。",
                    f"毎日ラクに落とせる{full_name}、左下から見てみて。" if (EXPLICIT_DAILY_USE_RE.search(joined_pos_and_fact) and not NON_DAILY_OR_NON_MORNING_FREQ_RE.search(clean_ev)) else f"濡れた手でも使いやすい{full_name}、左下から見てみて。",
                ],
            }
            result["recommended_angle"] = "skeptic_flip"
        elif re.search(r"スパチュラ(?:で|付き|付属|を?使(?:っ|い|う))", joined_pos_and_fact) and re.search(r"バーム", full_name + joined_pos_and_fact) and re.search(r"洗い流|すす(?:ぎ|いで|ぐ|げ)", joined_pos_and_fact):
            balm_noun = "白いバーム" if re.search(r"白いバーム|白色のバーム", joined_pos_and_fact) else "バーム"
            balm_cta_pre = "夜の洗顔前に使ってる" if "夜" in joined_pos_and_fact else "洗い流しやすい"
            result["shot_overrides"]["clip1_shots_3"] = [
                ["24mm chest-height washstand handheld mobile POV with organic wrist sway", "starting mid-scoop as clean hands open the jar @Image1 and lift a neat scoop of white balm with the small spatula", "jar lid touch and crisp spatula scoop"],
                ["close palm-distance handheld mobile angle with slight autofocus settle", "the white balm melts smoothly across dry back-of-hand skin in one relaxed stroke", "soft melting balm rub on skin"],
                ["close angled handheld mobile view over the ceramic basin", "lukewarm running tap water rinses the melted balm cleanly off the skin", "running tap water splash and clean rinse"],
            ]
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": f"スパチュラで清潔に取って洗い流せる{balm_noun}編（原文抽出）",
                "demand_vs": "指を直接ジャーに入れるのが気になったり洗い流しにくいバーム",
                "scene_summary": f"スパチュラで{balm_noun}を清潔にすくい、ぬるま湯ですっきり洗い流す体験",
                "benefit_core": "スパチュラで清潔に取れてすっきり洗い流せる",
                "lines_3clip": [
                    "ジャー型のバーム、まだ直接指を入れて取ってる？",
                    f"これはスパチュラで{balm_noun}を清潔に取れて、すっきり洗い流せる。",
                    compress_japanese_to_budget(f"{balm_cta_pre}{full_name}、左下から見てみて。", 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

    # 3) Frozen Gyoza / Skillet & Microwave Food (Complete 8-branch water x oil truth table + microwave bento!)
    has_non_wo_prohib = any(not re.search(rf"{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", ps) for ps in prohibition_sents)
    if mech_id == "skillet_steam_food" and not neg_sents and not has_non_wo_prohib:
        wo = parse_skillet_water_oil_rules(clean_ev)
        needs_water = wo["needs_water"]
        water_free = wo["water_free"]
        needs_oil = wo["needs_oil"]
        oil_free = wo["oil_free"]
        w_word = wo["w_word"]
        o_word = wo["o_word"]
        has_steam_word = bool(re.search(r"蒸し焼き(?!(?:には?|は)?\s*(?:せず|しない|しません|不要))|(?:蓋|フタ)をして(?!は?いけ)", joined_pos_and_fact))
        has_crispy_juicy = bool(re.search(r"パリパリ|パリッと", joined_pos_and_fact) and re.search(r"ジューシー|肉汁", joined_pos_and_fact))

        if not wo.get("ambiguous") and (oil_free or water_free or needs_water or needs_oil):
            if oil_free and water_free:
                step_line = "水も油も使わずフライパンに並べて蓋をするだけ" if has_steam_word else "水も油も使わずフライパンに並べて焼くだけ"
            elif oil_free and needs_water:
                step_line = f"油なしで並べて{w_word}で蒸し焼きにするだけ" if has_steam_word else f"油なしで{w_word}を加えて焼く手順"
            elif needs_oil and water_free:
                step_line = f"水なしで{o_word}をひいて焼くだけ"
            elif needs_oil and needs_water:
                step_line = f"{o_word}をひいて{w_word}で蒸し焼きにする手順" if has_steam_word else f"{o_word}と{w_word}を加えて焼く手順"
            elif water_free:
                step_line = "水なしでフライパンに並べて焼くだけ"
            elif oil_free:
                step_line = "油をひかずにフライパンへ並べて焼くだけ"
            elif needs_oil:
                step_line = f"フライパンに{o_word}をひいて焼く手順"
            else:
                step_line = f"{w_word}を加えて蓋をして蒸し焼きにするだけ" if has_steam_word else f"{w_word}を加えて焼く手順"

            line2 = (
                f"{step_line}で、皮パリパリで中ジューシー。"
                if has_crispy_juicy
                else f"これは{step_line}で、家でも迷わず焼ける。"
            )
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "調理手順準拠のフライパン実演編（水・油条件厳密一致）",
                "demand_vs": "家で冷凍餃子を焼く時の油や水加減の迷い",
                "scene_summary": f"{step_line}で仕上げる自宅キッチンの1場面",
                "benefit_core": step_line,
                "lines_3clip": [
                    "冷凍餃子、油や水の加減で毎回迷ってない？",
                    compress_japanese_to_budget(line2, 38),
                    compress_japanese_to_budget(f"冷凍庫に置いておきたい{full_name}、左下から見てみて。", 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"
        elif (
            not wo.get("ambiguous")
            and not prohibition_sents
            and re.search(r"(?:電子レンジ|レンジ)で(?:そのまま)?(?:温めるだけ|チンするだけ)", joined_pos_and_fact)
            and not re.search(
                r"(?:お弁当箱|弁当箱|空の容器|お皿|皿|マグカップ|コップ|牛乳|お茶|ご飯|ごはん|白米|付け合わせ|ソース|たれ|タレ|スープ|野菜)[をがは]\s*(?:電子)?レンジ|"
                r"その後|そのあと|次に|続いて|温めた後|加熱後|加熱必須|た後に?|たあと|てから.{0,18}(?:トースター|オーブン|フライパン|焼|揚|蒸ら|置|休ま)|"
                r"トースター|オーブン|フライパン|油で揚げ|湯煎|湯せん|ボイル|グリル|ラップを?(?:かけ|し)|袋から出し|自然解凍",
                clean_ev,
            )
        ):
            is_bento = "お弁当" in joined_pos_and_fact
            is_bite = "一口サイズ" in joined_pos_and_fact
            has_habit_bento = bool(re.search(r"毎朝|毎日", joined_pos_and_fact))
            has_morning_bento = bool("朝" in joined_pos_and_fact and "夜勤" not in clean_ev)
            hook_k = (
                ("毎朝のお弁当に入れるおかず、朝から揚げ物をする余裕なんてないよね。" if has_habit_bento else "お弁当に入れるおかずって、一から揚げ物をする余裕なんてないよね。")
                if is_bento else "平日のごはんにあと一品ほしい時、一から調理するのは手間がかかるよね。"
            )
            body_k = (
                "これはお弁当に入れやすい一口サイズで、電子レンジで温めるだけで出せる。"
                if (is_bento and is_bite)
                else (
                    ("これは電子レンジで温めるだけだから、忙しい朝のお弁当にもすぐ入れられる。" if has_morning_bento else "これは電子レンジで温めるだけだから、お弁当のおかずにもすぐ入れられる。")
                    if is_bento else "これは電子レンジで温めるだけで、すぐ食卓の一品として出せる。"
                )
            )
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "レンジ温め完結・忙しい日の時短おかず編（原文抽出）",
                "demand_vs": "朝から揚げ物やフライパン調理をする余裕がない時間",
                "scene_summary": "電子レンジで温めるだけでお皿やお弁当にすぐ出せる1場面",
                "benefit_core": "電子レンジで温めるだけで手軽に用意できる",
                "lines_3clip": [
                    hook_k,
                    compress_japanese_to_budget(body_k, 38),
                    compress_japanese_to_budget(f"冷凍庫に常備したい{full_name}、左下から見てみて。", 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

    # 4) Charging Cables (Exact length/material/magnet parsing — nylon != braided, bedside keyframes synced!)
    has_non_mag_prohib = any(not re.search(r"マグネット|磁力|磁石", ps) for ps in prohibition_sents)
    if mech_id == "cable_organizer" and not has_non_mag_prohib:
        neg_magnet = bool(re.search(r"(?:マグネット|磁力|磁石).{0,10}(?:非対応|なし|ない|入っていません|入っておりません|不使用)", clean_ev))
        has_magnet = bool(re.search(r"マグネット|磁力|自動でまとまる", corr_ev + full_name)) and not neg_magnet
        if not has_magnet:
            result["visual_overrides"]["cable_behavior"] = "Keep a visible relaxed slack loop of cable resting passively under gravity with zero magnetic recoil, zero magnets, and zero snapping sound."

        cable_accessory_sent_re = re.compile(r"収納袋|ポーチ|(?<!電)袋|ケース|パッケージ|外箱|箱|梱包|バンド|結束バンド|ストラップ|カバー|タグ")
        cable_only_sents = [s for s in (pos_sents + neutral_fact_sents) if not cable_accessory_sent_re.search(s)]
        cable_only_text = " / ".join(cable_only_sents)

        corr_ev_cable = "。".join(
            strip_negated_correction_spans(cs)
            for cs in _rejoin_incomplete_retraction_sents(
                [_strip_snippet_label_prefix(x) for x in re.split(r"[。！？!?\n\r]+", clean_ev) if _strip_snippet_label_prefix(x)]
            )
            if not (
                _is_pure_truth_assurance_sentence(cs)
                or ("長さ" not in cs and "サイズ" not in cs and "寸法" not in cs and _is_pure_price_cap_only_meta_sentence(cs))
            )
        )
        norm_digits = _norm_cap_numeric_str(corr_ev_cable).replace("／", "/")
        cm_all = [float(x) / 100.0 for x in re.findall(r"(?<![0-9.,，．/／⁄∕÷⧸╱:：∶])([1-9][0-9]{1,2})\s*(?:cm|センチ)(?![A-Za-z])", norm_digits, re.I)]
        m_all = [float(x) for x in re.findall(r"(?<![0-9.,，．/／⁄∕÷⧸╱:：∶])((?:[1-9](?:\.[0-9]+)?|0\.[1-9][0-9]*))\s*(?:メートル|m(?![A-Za-z]))", norm_digits, re.I)]
        distinct_cable_lens = {round(v, 3) for v in (cm_all + m_all)}
        non_cable_dim = bool(
            re.search(
                r"(?:パッケージ|外箱|箱|梱包|収納袋|ポーチ|ケース|バンド|結束バンド|コネクタ部?|端子部?|厚さ|厚み|幅|奥行き|高さ|距離|机|デスク|部屋|棚)[^。！？!?\n]{0,16}[0-9.]+\s*(?:cm|m|センチ|メートル)",
                norm_digits,
                re.I,
            )
        )
        cable_len_ambiguous = len(distinct_cable_lens) >= 2 or non_cable_dim or _has_malformed_sep_cap(norm_digits) or bool(
            re.search(
                r"[\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄∕÷⧸╱]|に満た(?:ない|ず)|に届か(?:ない|ず)|を?(?:超え|越え|上回|下回)|"
                r"(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|セット|つ)分|(?:合計|総計|トータル)の?長さ",
                norm_digits,
            )
            or (
                (cm_all or m_all)
                and re.search(
                    r"変更|訂正|誤り|旧商品|旧モデル|または|もしくは|あるいは|[0-9]\s*(?:cm|m|センチ|メートル)?\s*(?:[〜~～\-－–—―]|から|か)\s*[0-9]+\s*(?:cm|m|センチ|メートル)|"
                    r"(?:約|およそ|最大|最小|最低)\s*[0-9]|[0-9]\s*(?:cm|m|センチ|メートル)?\s*(?:半|半分|弱|強|未満|以下|以内|以上|超(?![え])|足らず|前後|程度|くらい|ぐらい|ほど|の半)",
                    norm_digits,
                    re.I,
                )
            )
        )
        norm_cable_only_digits = _norm_cap_numeric_str(cable_only_text).replace("／", "/")
        cm_m = re.search(r"(?<![0-9.,，．/／⁄∕÷⧸╱:：∶])([1-9][0-9]{1,2})\s*(?:cm|センチ)(?![A-Za-z])", norm_cable_only_digits, re.I) if not cable_len_ambiguous else None
        meter_m = re.search(r"(?<![0-9.,，．/／⁄∕÷⧸╱:：∶])((?:[1-9](?:\.[0-9]+)?|0\.[1-9][0-9]*))\s*(?:メートル|m(?![A-Za-z]))", norm_cable_only_digits, re.I) if not cable_len_ambiguous else None
        length_m = (float(cm_m.group(1)) / 100.0) if cm_m else (float(meter_m.group(1)) if meter_m else 0.0)
        length_label = f"{cm_m.group(1)}cm" if cm_m else (f"{meter_m.group(1)}m" if meter_m else "")
        mat_source = f"{cable_only_text} {full_name}"
        is_braided = bool(re.search(r"編み込み|メッシュ編", mat_source))
        is_nylon = bool(re.search(r"ナイロン", mat_source)) and not is_braided
        is_silicone = bool(re.search(r"シリコン", mat_source))
        cable_mat_count = int(is_braided) + int(is_nylon) + int(is_silicone)
        mat_word = "" if cable_mat_count >= 2 else ("編み込み" if is_braided else ("ナイロン素材" if is_nylon else ("シリコン素材" if is_silicone else "")))
        bed_too_short = bool(re.search(r"(?:ベッド|枕).{0,14}(?:短すぎ|短い|届かな)", corr_ev))
        has_bound_bed_slack = _has_bound_bedroom_cable_slack(cable_only_sents, clean_ev)
        other_cable_defect = any(not re.search(r"(?:ベッド|枕).{0,14}(?:短すぎ|短い|届かな)", ns) for ns in neg_sents)

        if cable_len_ambiguous or cable_mat_count >= 2:
            result["cautions"].append("ケーブルの長さまたは素材が複数・付属品混在で単一仕様を確定できないため台本出力を保留しました。")
            return result
        elif bed_too_short and not other_cable_defect and _is_pure_cable_spec_document(clean_ev, allow_short_bed_caveat=True):
            if 0 < length_m <= 0.6:
                l_disp = length_label
                m_phrase = f"{mat_word}でかさばらないから" if mat_word else "コードが余って邪魔にならないから"
                result["cautions"].append(f"長さ{l_disp}でベッド周りには短い旨の記載があるため、枕元余裕訴求を禁止しデスク・手元短距離用途に限定しました。")
                result["custom_episodes"]["skeptic_flip"] = {
                    "angle_id": "skeptic_flip",
                    "evidence_backed": True,
                    "title": f"枕元には短い{l_disp}・手元モバイル用の正直サイズ切り分け編（原文準拠）",
                    "demand_vs": "長さを確認せず買うとベッド周りでは届かない短いケーブルの注意点",
                    "scene_summary": f"長さ{l_disp}のためベッドには使わず、机の上や手元充電用としてすっきり使う切り分け",
                    "benefit_core": f"{l_disp}の短めサイズで手元で余らずすっきり繋げる",
                    "lines_3clip": [
                        f"このコード、長さが{l_disp}だからベッドの枕元で使うには短すぎた。",
                        f"そのぶん{m_phrase}、机の上や手元で繋ぐ用にしてる。",
                        compress_japanese_to_budget(f"{l_disp}の短めを探すなら{full_name}、左下で見てみて。", 38),
                    ],
                }
                result["recommended_angle"] = "skeptic_flip"
            else:
                result["cautions"].append("ベッドでは短い旨の不満のみが確認され、肯定できる利用場面が未確定のため台本出力を保留しました。")
                return result
        elif length_m >= 1.5 and not neg_sents and has_bound_bed_slack:
            l_disp = f"{int(length_m) if length_m.is_integer() else length_m}メートル"
            cta_mat = f"寝室用の{mat_word}コードなら" if (mat_word and mat_word not in full_name) else "寝室用の長いコードなら"
            sheath_en = "braided outer weave" if is_braided else "supple cable jacket"
            # Synchronize BOTH Step 1 Keyframes AND Step 2 Video Clips to bedroom bedside nightstand!
            result["keyframe_overrides"] = {
                "shot_genre": "Raw unedited vertical 9:16 mobile camera-roll frame (24mm native wide-angle lens, deep lived-in bedroom focus without fake portrait blur)",
                "kf1_subject": "an unretouched hand holding the exact long charging cable from @Image1 in the upper-center frame (keeping its exact cable outer sheath texture, connector housing, color, and brand mark untouched) beside a crumpled cotton pillow and bedside nightstand",
                "kf2_subject": "close palm-distance handheld mobile view of @Image1 plugged into a smartphone on a lived-in cotton bedsheet in the upper-center frame with a generous relaxed slack loop draping loosely from the bedside nightstand under gravity",
                "kf2_evidence": f"supple tangle-free drape across the cotton bedsheet folds and honest room light along the {sheath_en}",
                "kf3_subject": "casual chest-height handheld mobile view of @Image1 loosely coiled beside a smartphone on the bedroom nightstand in the upper-center frame with sharp unaltered brand lettering",
                "kf3_evidence": "clean connector housing finish and real nightstand contact shadow",
                "context_rest": "a lived-in Japanese bedroom nightstand and cotton bedsheet in deep natural smartphone focus behind, tilted slightly downward so bare sheet or wood fills the lower third of the frame",
            }
            result["shot_overrides"]["clip1_shots_3"] = [
                ["24mm chest-height first-person bedroom handheld mobile POV with organic wrist sway", "starting mid-motion as a hand plugs the exact long cable @Image1 into a smartphone beside a cotton pillow on the bed", "crisp USB-C connector click and cotton sheet rustle"],
                ["casual wide downward handheld mobile view", "showing a generous relaxed slack loop of @Image1 draping loosely from the nightstand onto the bedsheet with zero tension", "soft cord settle across bedsheet"],
                ["close palm-distance handheld mobile inspection", f"moving the phone closer to the {sheath_en} resting slack across the lived-in cotton bedsheet", "faint linen fabric rustle"],
            ]
            result["shot_overrides"]["clip2_shots_3"] = [
                ["24mm first-person bed handheld mobile POV with natural body-roll sway", "shifting the connected smartphone sideways across the pillow as if rolling over in bed while plenty of @Image1 slack stays loose and un-pulled", "crumpled cotton duvet and pillow sheet rustle"],
                ["casual angled handheld mobile view toward the nightstand", "confirming the nightstand side of @Image1 stays completely relaxed with zero taut pulling", "light cord slide on wood"],
                ["close palm-distance handheld mobile angle", f"inspecting the reinforced connector neck and {sheath_en} of @Image1 in hand", "light finger tap on connector collar"],
            ]
            result["shot_overrides"]["clip3_shots_3"] = [
                ["24mm chest-height handheld mobile POV", "setting @Image1 loosely coiled beside the smartphone on the wooden bedside nightstand", "gentle cord and phone tap on wood"],
                ["close handheld mobile front view brought smoothly near @Image1", f"keeping the connector housing, brand mark, and {sheath_en} of @Image1 squarely sharp in the phone lens", "subtle sleeve rustle"],
                ["casual downward-angled handheld mobile framing", "holding @Image1 steady in the upper-center frame leaving bare nightstand surface across the lower third", "natural untreated bedroom room air"],
            ]
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": f"枕元のコンセントが遠くても寝返りで張らない{l_disp}編（原文抽出）",
                "demand_vs": "枕元のコンセントが遠くて寝返りを打つたびコードがピンと張る短いケーブル",
                "scene_summary": f"長さが{l_disp}あるためベッドの上でスマホを動かしてもたるみの余裕が残る寝室体験",
                "benefit_core": f"{l_disp}の長さで枕元でもコードが引っ張られない",
                "lines_3clip": [
                    "枕元のコンセントが遠いと、寝返りを打っただけでコードがピンと張るよね。",
                    f"これは長さが{l_disp}あるから、ベッドで動かしても余裕が残る。",
                    compress_japanese_to_budget(f"{cta_mat}{full_name}、左下から見てみて。", 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"
        elif not neg_sents and length_m > 0 and (length_label or mat_word or neg_magnet) and _is_pure_cable_spec_document(clean_ev) and not re.search(r"ベッド|枕|寝返り|寝室|床|フロア|リビング|ソファ|車|車内|車載|後部座席|電車|新幹線|飛行機|カフェ|キッチン|台所|洗面所|浴室|お風呂|屋外|キャンプ|余裕|ゆとり|たるみ|届|以外|離れ|降り", clean_ev):
            spec_bits = [b for b in [length_label, f"{mat_word}式" if mat_word == "編み込み" else mat_word] if b]
            if re.search(r"断線しにく", corr_ev):
                spec_bits.append("断線しにくい作り")
            if neg_magnet and not spec_bits:
                spec_bits.append("磁石なしの標準仕様")
            spec_desc = "の".join(spec_bits[:2]) if len(spec_bits) >= 2 else (spec_bits[0] if spec_bits else "扱いやすい設計")
            has_desk_ev = bool(re.search(r"デスク|机", corr_ev))
            use_scene = "通勤のカバンに入れても" if "通勤" in corr_ev else (("デスクの手元接続でも" if (0 < length_m <= 0.6) else "デスク周りの普段使いで") if has_desk_ev else "普段使いで")
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": f"{spec_desc}・普段使いケーブル実演編（原文準拠）",
                "demand_vs": "毎日抜き差しするコードの素材や長さ選びの迷い",
                "scene_summary": f"{spec_desc}で{use_scene}取り回しやすい1場面",
                "benefit_core": f"{spec_desc}で用途に合わせて扱いやすい",
                "lines_3clip": [
                    "充電コードの長さが合わなくて、使いにくかったことない？",
                    compress_japanese_to_budget(f"これは{spec_desc}だから、{use_scene}扱いやすい。", 38),
                    compress_japanese_to_budget(f"仕様が合う人は{full_name}、左下で見てみて。", 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

    # 5) Plug-in Power Bank (Strict direct-plug output connector + NP-local folding verification!)
    if mech_id == "plug_in_powerbank" and not prohibition_sents:
        non_case_neg = any(
            not (
                re.search(r"(?:厚い(?:スマホ)?ケース|ケースが(?:極端に)?厚い).{0,18}(?:干渉|届かない)|ケース.{0,10}厚い.{0,14}(?:干渉|届かない)", ns)
                and not re.search(r"全く|ぜんぜん|普通のケース|標準のケース|使えません|充電できません", ns)
            )
            for ns in neg_sents
        )
        has_extreme_thick = bool(re.search(r"極端に厚い", corr_ev))
        has_thick_caveat = has_extreme_thick or bool(re.search(r"ケース.{0,12}(?:厚い|干渉|届かない)", corr_ev))
        ok_direct_pb, is_fold_pb = _has_bound_direct_plug_powerbank(pos_sents + neutral_fact_sents, clean_ev)
        if not non_case_neg and ok_direct_pb:
            conn_word = "折りたたみ端子が本体に付いてる" if is_fold_pb else "端子が本体に付いてる"
            if not is_fold_pb:
                result["keyframe_overrides"]["kf1_subject"] = "an unretouched hand holding the exact compact charger from @Image1 with its built-in USB-C connector ready in the upper-center frame (keeping its exact body dimensions, connector geometry, matte finish, and brand mark untouched) beside a small open daily bag and smartphone on a wooden cafe table"
                result["keyframe_overrides"]["kf1_evidence"] = "real finger skin micro-grain, honest matte casing reflection, built-in connector clearance detail, paper coffee napkin corner nearby, and natural window shadow on wood"
                result["shot_overrides"]["clip1_shots_3"] = [
                    ["24mm chest-height first-person handheld mobile POV with organic wrist sway", "starting mid-reach as a hand picks up the compact @Image1 with its built-in connector ready from beside a small open bag on a sunlit wooden cafe table", "light casing pick-up tap on wood and bag fabric rustle"],
                    ["close palm-distance handheld mobile angle with slight autofocus settle", "lining up and clicking the built-in connector of @Image1 directly into the bottom port of the smartphone", "crisp solid USB-C port click"],
                    ["casual chest-height first-person mobile hand view", "holding the smartphone and attached @Image1 comfortably in one hand with zero dangling cords", "natural finger grip shift on phone case"],
                ]
            thick_label = "極端に厚いケースは" if has_extreme_thick else "厚いケースだと"
            cta_line = (
                f"{thick_label}当たることもある{spoken_product}、左下で形を見てね。"
                if has_thick_caveat else f"外出用ポーチに入れやすい{full_name}、左下から見てみて。"
            )
            if has_thick_caveat:
                result["cautions"].append("スマホケースが極端に厚いと端子が干渉する場合があるため、Clip 3冒頭の接続部横画と同期して形状確認を促します。")
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "小さいバッグでコード不要・端子一体型＆ケース確認編（原文抽出）",
                "demand_vs": "小さいバッグで出かける日に充電コードまで入れるとかさばる悩み",
                "scene_summary": f"{conn_word}から充電中もコードが垂れず片手でスマホを持てる外出体験",
                "benefit_core": f"{conn_word}ためコード無しで片手充電できる",
                "lines_3clip": [
                    "小さいバッグで出かける日、充電用のコードまで入れてる？",
                    f"これは{conn_word}から、挿すだけでコードが垂れない。",
                    compress_japanese_to_budget(cta_line, 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

    # 6) Tableware / Mug (Each claim — 3-finger handle, easy grip, easy wash, dishwasher, height, microwave — verified independently!)
    if mech_id == "tableware_mug_kitchen" and not neg_sents and not prohibition_sents and not _has_non_target_mug_appliance_subject(pos_sents + neutral_fact_sents, clean_ev):
        has_dw = bool(re.search(r"食洗機(?:に(?:も)?(?:対応|使える|入れられ|入る)|で(?:も)?洗え|(?:使用)?(?:可|OK|対応))(?!不可|非対応|NG|禁止|では|じゃ|し(?:ません|ない)|せず|て(?:いません|いない))", joined_pos_and_fact))
        has_dw_height = has_dw and bool(re.search(r"食洗機.{0,14}入る高さ|入る高さ", joined_pos_and_fact))
        has_mw = bool(re.search(r"(?:電子)?レンジ(?:に(?:も)?(?:対応|使える|入れられ)|で(?:も|そのまま)?(?:温められ|加熱でき|使え)|(?:使用)?(?:可|OK|対応))(?!不可|非対応|NG|禁止|では|じゃ|し(?:ません|ない)|せず|て(?:いません|いない))", joined_pos_and_fact))
        has_3fingers = bool(re.search(r"(?:持ち手|取っ手|ハンドル).{0,12}指が[三3]本入(?:っ|る|り)|指が[三3]本入(?:っ|る|り).{0,10}(?:持ち手|取っ手|ハンドル)", joined_pos_and_fact))
        has_easy_wash = bool(re.search(r"洗いやす", joined_pos_and_fact)) and not bool(re.search(r"(?:庫内|フィルター|スポンジ|外箱|箱)[がはも]\s*洗いやす", joined_pos_and_fact))
        has_easy_grip = bool(re.search(r"持ち手.{0,12}(?:握りやす|持ちやす)|(?:握りやす|持ちやす).{0,10}持ち手", joined_pos_and_fact))

        if has_3fingers and has_easy_wash:
            grip = "持ち手に指が3本入って洗いやすい"
        elif has_3fingers and has_easy_grip:
            grip = "持ち手に指が3本入って握りやすい"
        elif has_3fingers:
            grip = "持ち手に指が3本入る作り"
        elif has_easy_grip and has_easy_wash:
            grip = "持ち手が握りやすくて洗いやすい"
        elif has_easy_grip:
            grip = "持ち手が握りやすい"
        elif has_easy_wash:
            grip = "すっきり洗いやすい"
        else:
            grip = ""

        if has_dw and has_mw:
            heat = "食洗機にもレンジにも使える"
        elif has_dw_height:
            heat = "食洗機にそのまま入る高さ"
        elif has_dw:
            heat = "食洗機で洗える" if re.search(r"食洗機で(?:も)?洗え", joined_pos_and_fact) else "食洗機に対応している"
        elif has_mw:
            heat = "レンジでそのまま温められる" if "そのまま" in joined_pos_and_fact else "レンジで温められる"
        else:
            heat = ""

        if heat or grip:
            if grip and heat:
                conn_p = "で、" if grip.endswith("作り") else "し、"
                mug_body = f"これは{grip}{conn_p}{heat}。"
            elif heat:
                mug_body = f"これは{heat}から、普段のキッチンで扱いやすい。"
            else:
                conn_g = "だから" if grip.endswith("作り") else "から"
                mug_body = f"これは{grip}{conn_g}、普段使いにちょうどいい。"
            mug_hook = (
                "持ち手が狭いマグ、気づいたら使わなくなってない？"
                if (has_dw and (has_3fingers or has_easy_grip))
                else (f"今のマグカップ、{'食洗機やレンジ' if (has_dw and has_mw) else ('食洗機' if has_dw else 'レンジ')}に使えなくて出番が減ってない？" if (has_dw or has_mw) else "毎日のマグカップ、持ちにくいのを我慢して使ってない？")
            )
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": "確認済み持ち手・食洗機・レンジ仕様準拠のマグ実演編（原文抽出）",
                "demand_vs": "持ち手やお手入れ条件が合わず出番が減るマグカップ",
                "scene_summary": f"{'・'.join(x for x in [grip, heat] if x)}キッチン体験",
                "benefit_core": heat or grip,
                "lines_3clip": [
                    mug_hook,
                    compress_japanese_to_budget(mug_body, 38),
                    compress_japanese_to_budget(
                        f"毎日出番が多い{full_name}、左下から見てみて。" if (EXPLICIT_DAILY_USE_RE.search(joined_pos_and_fact) and not NON_DAILY_OR_NON_MORNING_FREQ_RE.search(clean_ev)) else f"キッチンで扱いやすい{full_name}、左下から見てみて。",
                        38,
                    ),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

    # 7) Chilled Sweets & Bakery (Single-step complete thaw-to-serve allowlist; 'お皿に出すだけ' only when 'お皿/皿' is backed!)
    if mech_id == "chilled_sweets_bakery" and not neg_sents and not prohibition_sents:
        clean_ev_thaw = "。".join(
            ts for ts in _rejoin_incomplete_retraction_sents(
                [_strip_snippet_label_prefix(x) for x in re.split(r"[。！？!?\n\r]+", clean_ev) if _strip_snippet_label_prefix(x)]
            )
            if "解凍" in ts or "時間" in ts or not (_is_pure_truth_assurance_sentence(ts) or _is_pure_price_cap_only_meta_sentence(ts))
        )
        all_time_mentions = re.findall(r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:時間半|時間|分|秒)", clean_ev_thaw)
        has_sub_hour_or_multi_step = bool(
            len(all_time_mentions) >= 2
            or THAW_EXTRA_STEP_OR_COOK_VETO_RE.search(clean_ev_thaw)
        )
        clean_ev_th_norm = _norm_cap_numeric_str(clean_ev_thaw)
        thaw_ambig = has_sub_hour_or_multi_step or _has_malformed_sep_cap(clean_ev_th_norm) or bool(
            re.search(
                r"[\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄∕÷⧸╱]|[0-9０-９]\s*[/／⁄∕÷⧸╱:：∶]\s*[0-9０-９]+\s*時間|変更|訂正|誤り|旧商品|旧モデル|または|もしくは|あるいは|"
                r"不要|不必要|必要[はがも]?\s*(?:ない|ありません|なし)|禁止|しないで|溶け|水っぽ|パサつ|失敗|"
                r"に満た(?:ない|ず)|に届か(?:ない|ず)|を?(?:超え|越え|上回|下回)|(?:と|プラス|＋|\+)\s*(?:少々|少し)|"
                r"[0-9０-９]\s*(?:時間)?\s*(?:[〜~～\-－–—―]|から|か)\s*[0-9０-９]+\s*時間|"
                r"(?:約|およそ|最大|最小|最低)\s*[0-9０-９]|[0-9０-９]\s*(?:時間)?\s*(?:半分|半量|弱|強|未満|以下|以内|以上|超(?![え])|足らず|前後|程度|くらい|ぐらい|ほど|の半)",
                clean_ev_th_norm,
            )
        )
        aff_thaw_sent_re = re.compile(
            r"^\s*(?:食べる前に[、，\s]*)?((?:冷蔵庫で|冷蔵室で|常温で|室温で|自然解凍で)\s*[0-9０-９]+(?:\.[0-9０-９]+)?\s*時間(?:半)?)\s*"
            r"解凍(?:して(?:から)?\s*お皿に(?:(?:出し|盛っ)(?:ます|て(?:ください|下さい)?)|(?:出す|盛る)だけ(?:です|だ)?)|"
            r"してから(?:お皿に(?:出し|盛っ)て)?(?:食べ(?:ます|て(?:ください|下さい)?|られ(?:ます|る))|お召し上がり(?:ください|下さい)|切り分け(?:ます|て)))\s*$"
        )
        pure_spec_sent_re = re.compile(r"^\s*(?:価格|定価|税込|内容量)?\s*[0-9０-９,，.\s]+(?:円|g|kg|個入り?|ホール)(?:\s*[（(]税込[)）])?\s*$")
        non_thaw_sents = [
            s for s in (pos_sents + neutral_fact_sents)
            if not aff_thaw_sent_re.match(s) and not (pure_spec_sent_re.match(_norm_cap_numeric_str(s)) and not _has_malformed_sep_cap(_norm_cap_numeric_str(s)))
        ]
        if non_thaw_sents:
            thaw_ambig = True
        thaw_matches = [aff_thaw_sent_re.match(s) for s in (pos_sents + neutral_fact_sents)]
        thaw_valid = [m for m in thaw_matches if m is not None]
        if not thaw_ambig and len(thaw_valid) == 1:
            tw = re.sub(r"\s+", "", thaw_valid[0].group(1)).translate(str.maketrans("０１２３４５６７８９．", "0123456789."))
            if re.search(r"常温|室温", tw):
                result["keyframe_overrides"]["kf1_evidence"] = "authentic crumb and cream texture, clean cross-section edges, clean ceramic glaze reflection, and natural contact shadows on the wooden table"
            has_plate_ev = bool(AFF_THAW_PLATE_ACTION_RE.search(joined_pos_and_fact))
            has_cut_ev = bool(AFF_THAW_SLICE_ACTION_RE.search(joined_pos_and_fact))
            if has_plate_ev:
                step_s = f"{tw}解凍してからお皿に出すだけ"
                body_s = f"これは食べる前に{step_s}で、家でゆっくり楽しめる。"
            elif has_cut_ev:
                step_s = f"{tw}解凍してから切り分ける手順"
                body_s = f"これは{tw}解凍してから切り分けられるから、家でゆっくり楽しめる。"
            else:
                step_s = f"{tw}解凍してから食べる手順"
                body_s = f"これは{tw}解凍してから食べられるから、家でゆっくり楽しめる。"
            result["custom_episodes"]["skeptic_flip"] = {
                "angle_id": "skeptic_flip",
                "evidence_backed": True,
                "title": f"{step_s}の冷菓実演編（原文準拠）",
                "demand_vs": "お取り寄せ冷凍スイーツを家で食べる時の解凍手順の確認",
                "scene_summary": f"{step_s}で味わえる自宅テーブルの1場面",
                "benefit_core": step_s,
                "lines_3clip": [
                    "お取り寄せの冷凍スイーツ、解凍の仕方で失敗したことない？",
                    compress_japanese_to_budget(body_s, 38),
                    compress_japanese_to_budget(f"おうち時間用に置きたい{full_name}、左下から見てみて。", 38),
                ],
            }
            result["recommended_angle"] = "skeptic_flip"

    # 8) Universal Evidence-Grounded Composer ONLY when zero unresolved complaints/prohibitions and explicit merit exists
    allow_universal_fallback = True
    if mech_id == "plug_in_powerbank":
        allow_universal_fallback = False
    elif mech_id == "tableware_mug_kitchen" and _has_non_target_mug_appliance_subject(pos_sents + neutral_fact_sents, clean_ev):
        allow_universal_fallback = False
    elif mech_id == "cable_organizer" and not _is_pure_cable_spec_document(clean_ev):
        allow_universal_fallback = False
    elif mech_id == "skillet_steam_food" and parse_skillet_water_oil_rules(clean_ev).get("ambiguous"):
        allow_universal_fallback = False
    elif mech_id == "chilled_sweets_bakery" and (
        len(re.findall(r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:時間半|時間|分|秒)", clean_ev)) >= 2
        or THAW_EXTRA_STEP_OR_COOK_VETO_RE.search(clean_ev)
    ):
        allow_universal_fallback = False

    if not result["custom_episodes"] and not neg_sents and not prohibition_sents and allow_universal_fallback:
        univ_ep = _compose_universal_evidence_episode(
            pos_sents + neutral_fact_sents,
            spoken_product=spoken_product,
            full_name=full_name,
            mech_id=mech_id,
            mech_label=mech_label,
        )
        if univ_ep:
            result["custom_episodes"]["skeptic_flip"] = univ_ep
            result["recommended_angle"] = "skeptic_flip"

    # Disputed review cautions
    if re.search(r"(毛穴|黒ずみ|シミ).{0,16}(分からな|わからな|効果な|変わらな|感じられな)", clean_ev):
        result["cautions"].append("口コミで毛穴・シミへの即効性は賛否が割れるため台詞で約束せず、メイク前後の使用感に絞る。")
    if re.search(r"(量が少な|減りが早|すぐ無くな)", clean_ev):
        result["cautions"].append("大容量・長持ち誇張は避け、1回の使用感に絞る。")

    return result


# ============================================================================
# CLAUSE-SAFE SHOT SPLITTER & PROPORTIONAL DURATION ALLOCATOR (<= 8.6 chars/s)
# ============================================================================

def count_jp_chars(txt: str) -> int:
    return len(re.sub(r"[\s、。！？!?「」『』（）()・…]+", "", txt or ""))


def compress_japanese_to_budget(line: str, max_chars: int) -> str:
    if count_jp_chars(line) <= max_chars:
        return line
    tightened = line
    replacements = [
        ("思ってたんだけど、", "思ってたけど、"),
        ("迷ってたんだけど、", "迷ってたけど、"),
        ("避けてたんだけど、", "避けてたけど、"),
        ("なっちゃうよね。", "なるよね。"),
        ("なんだよね。", "なんだ。"),
        ("ちゃったんだよね。", "ちゃった。"),
        ("左下のカートから見てみて。", "左下から見てみて。"),
        ("左下のカートからチェックしてみて。", "左下から見てみて。"),
        ("左下のカートから値段を見てみて。", "左下から値段を見てみて。"),
        ("一番気になるところだよね。", "気になるよね。"),
        ("気になりやすいよね。", "気になるよね。"),
        ("から使いやすい。", "。"),
        ("ほんと助かる。", "助かる。"),
        ("正直、", ""),
        ("ほんとに", ""),
        ("やっぱり", ""),
        ("バタバタする", "忙しい"),
        ("フローリング", "床"),
    ]
    for old, new in replacements:
        if count_jp_chars(tightened) <= max_chars:
            break
        tightened = tightened.replace(old, new)
    return tightened


def split_into_natural_clauses(line: str, max_clauses: int, force_three_above_chars: int = 36) -> list[str]:
    """
    Splits a Japanese spoken line ONLY at natural breath/clause boundaries.
    NEVER cuts mid-word ('し|っくり', '入れっぱなし|で', 'から|って', 'いると|きだけ') and NEVER leaves leading commas!
    When total chars >= force_three_above_chars, splits across 3 safe breath units so all 6.0s are utilized for speech.
    """
    s = re.sub(r"\s+", " ", (line or "").strip())
    if not s or max_clauses <= 1:
        return [s] if s else [""]

    primary = [p.strip() for p in re.split(r"(?<=[。！？!?、])", s) if p.strip()]
    # Never isolate a 1–3 char opening word like '朝、' or '正直、' alone in Shot 1!
    if len(primary) >= 2 and count_jp_chars(primary[0]) <= 3:
        primary[0] = primary[0] + primary[1]
        primary.pop(1)

    total_ch = count_jp_chars(s)
    split_threshold = 16 if (total_ch >= force_three_above_chars and max_clauses >= 3) else 23

    expanded: list[str] = []
    # Strictly conjugated clause boundaries ONLY (never matches noun+から like 'にからあげ'!)
    safe_conj_re = re.compile(
        r"^(.{7,}?(?:たんだけど|なんだけど|だけど|けれど|たけど|るけど|いけど|たから|るから|いから|だから|ますから|たのに|るのに|いのに|なのに|だけで|くても|ても|たら))"
        r"(?![っーたてでだきこ思言もはがをにへのとや、。！？!?]|から|まで|だけ|ほど|くらい|ぐらい|あげ|揚げ)"
        r"(.{7,})$"
    )
    for idx_p, chunk in enumerate(primary):
        remaining_after = len(primary) - idx_p - 1
        if count_jp_chars(chunk) > split_threshold and (len(expanded) + remaining_after) < max_clauses:
            m = safe_conj_re.match(chunk)
            if m and not (re.search(r"[A-Za-z0-9.\-]$", m.group(1)) and re.match(r"^[A-Za-z0-9.\-]", m.group(2))):
                expanded.append(m.group(1).strip(" 、"))
                expanded.append(m.group(2).strip(" 、"))
                continue
        expanded.append(chunk)

    # Clean any accidental leading punctuation
    expanded = [re.sub(r"^[、。！？!?\s]+", "", c).strip() for c in expanded if re.sub(r"^[、。！？!?\s]+", "", c).strip()]
    if not expanded:
        return [""]

    # Group sequentially down to <= max_clauses balanced breath units
    while len(expanded) > max_clauses:
        best_i = 0
        best_len = 10**9
        for i in range(len(expanded) - 1):
            comb = count_jp_chars(expanded[i]) + count_jp_chars(expanded[i + 1])
            if comb < best_len:
                best_len = comb
                best_i = i
        sep = "" if expanded[best_i].endswith(("、", "。", "！", "？", "!", "?")) else "、"
        expanded[best_i] = expanded[best_i] + sep + expanded[best_i + 1]
        expanded.pop(best_i + 1)

    return expanded


def allocate_timed_shots(
    raw_shots: list[list[str]],
    dlg_line: str,
    n_shots: int,
    clip_dur: float,
    cps_cap: float,
    silent_tail: bool = False,
) -> list[dict[str, Any]]:
    """
    Allocates shot durations proportionally to spoken character count so:
      - Every spoken shot is >= 1.1s and stays <= cps_cap chars/sec
      - Unspoken visual beat gets >= 1.0s room-tone hold without starving spoken shots
      - silent_tail: the last shot is the proof moment shown without voice, only when the line still fits in the rest
    """
    active = raw_shots[:n_shots]
    m = len(active)
    if silent_tail and m >= 2 and count_jp_chars(dlg_line) <= (clip_dur - 1.2) * cps_cap:
        clauses = split_into_natural_clauses(dlg_line, m - 1)
        while len(clauses) < m - 1:
            clauses.append("")
        clauses = clauses[: m - 1] + [""]
    else:
        clauses = split_into_natural_clauses(dlg_line, m)
    while len(clauses) < m:
        clauses.append("")

    min_spoken_dur = 1.1
    min_silent_dur = 1.0
    safe_cps = max(5.6, cps_cap - 0.5)
    char_counts = [count_jp_chars(c) for c in clauses]

    req_durs = [
        max(min_spoken_dur, round(math.ceil((ch / safe_cps) * 10.0) / 10.0, 1)) if ch > 0 else min_silent_dur
        for ch in char_counts
    ]
    total_req = sum(req_durs)

    if total_req <= clip_dur:
        rem = round(clip_dur - total_req, 2)
        weights = [
            1.0 if ch == 0 else ((ch + 4.0) if idx < m - 1 else (ch + 5.5))
            for idx, ch in enumerate(char_counts)
        ]
        w_sum = sum(weights) or 1.0
        durs = [round(req_durs[i] + rem * (weights[i] / w_sum), 1) for i in range(m)]
    else:
        spoken_hard_mins = [
            max(min_spoken_dur, round(math.ceil((ch / cps_cap) * 10.0) / 10.0, 1)) if ch > 0 else min_silent_dur
            for ch in char_counts
        ]
        sum_hard = sum(spoken_hard_mins)
        if sum_hard <= clip_dur:
            rem = round(clip_dur - sum_hard, 2)
            weights = [0.2 if ch == 0 else float(ch) for ch in char_counts]
            w_sum = sum(weights) or 1.0
            durs = [round(spoken_hard_mins[i] + rem * (weights[i] / w_sum), 1) for i in range(m)]
        else:
            durs = [max(0.9, round(clip_dur * (rq / total_req), 1)) for rq in req_durs]

    # Fix 0.1s rounding drift without pushing any spoken shot above cps_cap
    diff_tenths = int(round((clip_dur - sum(durs)) * 10))
    step = 0.1 if diff_tenths > 0 else -0.1
    for _ in range(abs(diff_tenths)):
        if step > 0:
            # Give +0.1s to the highest-CPS spoken shot (or final shot if all silent)
            best_idx = max(range(m), key=lambda k: (char_counts[k] / durs[k]) if char_counts[k] > 0 else (0.01 if k == m - 1 else 0.0))
            durs[best_idx] = round(durs[best_idx] + 0.1, 1)
        else:
            # Take -0.1s from silent shot > min_silent_dur or lowest-CPS shot with headroom
            candidates = [
                k for k in range(m)
                if (char_counts[k] == 0 and durs[k] - 0.1 >= min_silent_dur - 1e-6)
                or (char_counts[k] > 0 and durs[k] - 0.1 >= min_spoken_dur - 1e-6 and (char_counts[k] / (durs[k] - 0.1)) <= cps_cap)
            ]
            pick = min(candidates, key=lambda k: (char_counts[k] / durs[k]) if char_counts[k] > 0 else -1.0) if candidates else (m - 1)
            durs[pick] = max(0.8, round(durs[pick] - 0.1, 1))

    timed: list[dict[str, Any]] = []
    cursor = 0.0
    for i, ((cam, act, foley), cl, dur) in enumerate(zip(active, clauses, durs), start=1):
        t0 = round(cursor, 1)
        t1 = round(clip_dur if i == m else cursor + dur, 1)
        actual_d = max(0.5, round(t1 - t0, 1))
        ch = count_jp_chars(cl)
        timed.append({
            "index": i,
            "t0": t0,
            "t1": t1,
            "duration": actual_d,
            "camera": cam,
            "action": act,
            "foley": foley,
            "clause": cl,
            "chars": ch,
            "cps": round(ch / actual_d, 2) if ch > 0 else 0.0,
        })
        cursor = t1
    return timed


# ============================================================================
# UGC STORYBOARD COMPOSER (script first, visuals follow the script)
#   Shared dictionary: content/data/ugc_structure_brain.v1.json (mirrored 1:1 in build.mjs)
# ============================================================================

def _ugc_claim_strings(claim: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for grp in ("shots", "keyframes"):
        for variants in (claim.get(grp) or {}).values():
            for items in variants.values():
                out.extend(str(x) for x in items)
    return out


def select_ugc_claim(
    ep: dict[str, Any],
    dialogues: list[str],
    mech_id: str,
    forbidden_words: list[str],
    u_brain: dict[str, Any],
) -> dict[str, Any] | None:
    """Picks the visual proof for what line 2 actually says (then the episode benefit, then the scene)."""
    benefit = str(ep.get("benefit_core") or "")
    line2 = dialogues[1] if len(dialogues) > 1 else ""
    scene = str(ep.get("scene_summary") or "")
    full_txt = " ".join([line2, benefit, scene])
    for src in (line2, benefit, scene):
        if not src:
            continue
        for cl in u_brain["claims"]:
            if mech_id not in cl["mechs"]:
                continue
            if not re.search(cl["match_regex"], src):
                continue
            if cl.get("context_regex") and not re.search(cl["context_regex"], full_txt):
                continue
            if cl.get("exclude_regex") and re.search(cl["exclude_regex"], full_txt):
                continue
            blob = " ".join(_ugc_claim_strings(cl))
            if any(re.search(rf"\b{re.escape(fw)}\b", blob, re.I) for fw in forbidden_words):
                continue
            return cl
    return None


def ugc_product_terms(case_rec: dict[str, Any]) -> list[str]:
    """Spoken names of the product (product / brand tokens) used to tell when a clause turns to the product."""
    out: list[str] = []
    cat = str(case_rec.get("category_label") or "")
    for src in (case_rec.get("product") or "", case_rec.get("brand") or ""):
        for tok in re.split(r"[\s　]+", str(src)):
            if len(tok) >= 3 and tok not in out and tok not in cat:
                out.append(tok)
    return out


def _ugc_clip_clauses(line: str, n: int, silent_tail: bool, cps_cap: float) -> list[str]:
    """Same breath-unit split that allocate_timed_shots uses, so roles can follow what each shot actually says."""
    if silent_tail and n >= 2 and count_jp_chars(line) <= (6.0 - 1.2) * cps_cap:
        clauses = split_into_natural_clauses(line, n - 1)
        while len(clauses) < n - 1:
            clauses.append("")
        clauses = clauses[: n - 1] + [""]
    else:
        clauses = split_into_natural_clauses(line, n)
    while len(clauses) < n:
        clauses.append("")
    return clauses


def compose_ugc_storyboard(
    ep: dict[str, Any],
    dialogues: list[str],
    mech_id: str,
    persona: str,
    target_actor: str,
    src_clips: list[list[list[str]]],
    n_shots_clip: int,
    mode: str,
    forbidden_words: list[str],
    u_brain: dict[str, Any],
    cps_cap: float,
    product_terms: list[str],
) -> dict[str, Any]:
    """
    Assigns every shot slot a role (hook → turn → proof → silent proof peak → CTA) and resolves its visual:
    the matched claim's shot when the script talks about it, otherwise the container / evidence shot for that role.
    """
    variant = "faceless" if persona == "faceless_hand" else "creator"
    pt = u_brain["pronoun_tokens"]
    toks = pt[target_actor] if target_actor in ("female_hand", "male_hand") else pt["default"]

    def _fill(s: str) -> str:
        return s.replace("{S}", toks["S"]).replace("{P}", toks["P"]).replace("{O}", toks["O"])

    line1 = dialogues[0] if dialogues else ""
    line2 = dialogues[1] if len(dialogues) > 1 else ""
    if re.search(u_brain["hook_modes"]["after_regex"], line1):
        hook_mode = "after"
    elif re.search(u_brain["hook_modes"]["reveal_regex"], line1) and not re.search(u_brain["hook_modes"]["reveal_exclude_regex"], line1):
        hook_mode = "reveal"
    else:
        hook_mode = "before"
    claim = select_ugc_claim(ep, dialogues, mech_id, forbidden_words, u_brain)
    cr = u_brain["clause_roles"]
    hook_from_claim = bool(claim) and hook_mode != "reveal" and bool(re.search(claim["hook_regex"], line1))
    # 冒頭が「やめた」「休んでた」のように使っていない時の話なら、冒頭も主張の“使う前”の画にする
    if (
        not hook_from_claim
        and claim is not None
        and hook_mode == "before"
        and "HOOK_BEFORE" in claim["shots"]
        and re.search(cr["stop_hook_regex"], line1)
        and not re.search(cr["stop_hook_exclude_regex"], line1)
    ):
        hook_from_claim = True
    hook_bound = set(u_brain["hook_bound_roles"])

    if mode == "fast_1clip":
        role_rows = [list(u_brain["fast_roles"][hook_mode])]
    else:
        seq_key = "2" if n_shots_clip <= 2 else "3"
        role_rows = [list(r)[: max(1, n_shots_clip)] for r in u_brain["role_sequences"][hook_mode][seq_key]]

    silent_idx = int(u_brain["silent_tail_clip_index"])
    silent_peak_clip = (
        silent_idx
        if mode != "fast_1clip" and len(role_rows) > silent_idx and role_rows[silent_idx] and role_rows[silent_idx][-1] == "PROOF_PEAK"
        else -1
    )
    terms = [t for t in product_terms if len(t) >= 3]
    if mode != "fast_1clip":
        # 1本目の2つ目の区切りが「今は〜」「この〜」・商品名なら、前の悩みではなく商品を見せる
        if len(role_rows[0]) > 1 and role_rows[0][1] == "BEFORE_DETAIL":
            c_turn = _ugc_clip_clauses(line1, len(role_rows[0]), False, cps_cap)[1]
            if (
                c_turn
                and (re.search(cr["turn_clause_regex"], c_turn) or any(t in c_turn for t in terms))
                and not re.search(cr["turn_exclude_regex"], c_turn)
            ):
                role_rows[0][1] = "TURN_REVEAL"
        # 2本目の最初の区切りが「〜がなくて」「前の〜」なら、主張の困りごとの画を当てる
        if (
            claim is not None
            and "HOOK_BEFORE" in claim["shots"]
            and len(role_rows) > 1
            and role_rows[1]
            and role_rows[1][0] == "CLAIM_TEXTURE"
        ):
            c_abs = _ugc_clip_clauses(line2, len(role_rows[1]), silent_peak_clip == 1, cps_cap)[0]
            if c_abs and re.search(cr["absence_clause_regex"], c_abs) and not re.search(cr["absence_exclude_regex"], c_abs):
                role_rows[1][0] = "PROOF_BEFORE"

    fb = u_brain["fallback_roles"]
    fb_fast = u_brain.get("fast_fallback_overrides") or {}
    used: set[str] = set()
    claim_used: set[str] = set()
    clips_out: list[list[list[str]]] = []
    sources_out: list[list[str]] = []
    for row in role_rows:
        shots_row: list[list[str]] = []
        src_row: list[str] = []
        for role in row:
            claim_role = role
            if role == "PROOF_BEFORE" and claim is not None:
                # 冒頭で使った“使う前”の画とできるだけ重ならないようにする
                claim_role = next(
                    (r for r in ("HOOK_BEFORE", "BEFORE_DETAIL") if r in claim["shots"] and r not in claim_used),
                    "HOOK_BEFORE",
                )
            if claim is not None and claim_role in claim["shots"] and (hook_from_claim or role not in hook_bound):
                claim_used.add(claim_role)
                cam, act, fol = claim["shots"][claim_role][variant]
                shots_row.append([_fill(cam), _fill(act), _fill(fol)])
                src_row.append("claim")
                continue
            cands = fb_fast[role] if (mode == "fast_1clip" and role in fb_fast) else fb[role]
            pick = None
            for c in cands:
                if f"{c[0]}:{c[1]}" not in used:
                    pick = c
                    break
            if pick is None:
                pick = cands[0]
            used.add(f"{pick[0]}:{pick[1]}")
            base_clip = src_clips[pick[0]]
            sh = [str(x) for x in base_clip[min(pick[1], len(base_clip) - 1)]]
            if role == "CTA_POINT":
                sh[1] = sh[1] + u_brain["cta_point_suffix"]
            shots_row.append(sh)
            src_row.append("base")
        clips_out.append(shots_row)
        sources_out.append(src_row)

    kf1 = None
    kf2 = None
    if claim is not None:
        kfs = claim.get("keyframes") or {}
        if hook_from_claim and hook_mode in kfs:
            kf1 = [_fill(x) for x in kfs[hook_mode][variant]]
        if "peak" in kfs:
            kf2 = [_fill(x) for x in kfs["peak"][variant]]

    return {
        "hook_mode": hook_mode,
        "claim_id": claim["id"] if claim else "",
        "claim_label": claim["label"] if claim else "",
        "hook_from_claim": hook_from_claim,
        "roles": role_rows,
        "role_labels": [
            [
                (u_brain.get("fallback_role_labels") or {}).get(r, u_brain["role_labels"][r]) if src == "base" else u_brain["role_labels"][r]
                for r, src in zip(row, src_row)
            ]
            for row, src_row in zip(role_rows, sources_out)
        ],
        "sources": sources_out,
        "clips": clips_out,
        "kf1": kf1,
        "kf2": kf2,
        "silent_peak_clip": silent_peak_clip,
        "fast_clause_plan": list(u_brain["fast_clause_plan"]),
    }


def polish_storyboard_shots(
    clips: list[list[list[str]]],
    tex_detail: str,
    mech_id: str,
    is_evening_mode: bool,
) -> list[list[list[str]]]:
    out: list[list[list[str]]] = []
    for row in clips:
        new_row: list[list[str]] = []
        for cam, act, fol in row:
            if tex_detail and "milky-white" in tex_detail and mech_id == "dropper_bottle":
                act = (
                    act.replace("glistening drop", "plump milky-white drop")
                    .replace("viscous serum coating", "milky-white serum coating")
                    .replace("across the drop", "across the milky-white drop")
                )
            if is_evening_mode:
                act = sanitize_daylight_for_evening(act)
                fol = sanitize_daylight_for_evening(fol)
            new_row.append([cam, act, fol])
        out.append(new_row)
    return out


UGC_TOKEN_RE = re.compile(r"[一-龠々]{2,}|[ァ-ヶー]{2,}")
# One-kanji word stems with kana after them (迷って / 迷わず, 水の / 水なし), minus the most generic ones.
UGC_STEM_RE = re.compile(r"[一-龠々]+(?=[ぁ-ゖ])")
UGC_STEM_STOP = "今私人朝夜日時前後上下中方気本毎"


def _ugc_payoff_tokens(txt: str) -> list[str]:
    toks = UGC_TOKEN_RE.findall(txt)
    toks += [t for t in UGC_STEM_RE.findall(txt) if len(t) >= 2 or t not in UGC_STEM_STOP]
    return toks


def ugc_hook_payoff(
    dialogues: list[str],
    storyboard: dict[str, Any],
    has_evidence_proof_shots: bool,
    u_brain: dict[str, Any],
    product_terms: str = "",
) -> tuple[bool, str]:
    """Is the hook's problem answered inside the same video (script-writing: 伏線回収 / 点と点).

    Only the hook (line 1) and the claim (line 2) are compared: the CTA (line 3) repeats the product name almost
    every time and must not count as an answer. Product, brand and category words never count as a shared word.
    A mismatch with another claim's problem is checked before any word-overlap shortcut.
    """
    line1 = dialogues[0] if dialogues else ""
    line2 = dialogues[1] if len(dialogues) > 1 else ""
    name_toks = UGC_TOKEN_RE.findall(str(product_terms or ""))
    shared = [
        t for t in _ugc_payoff_tokens(line1)
        if t in line2 and not any(t in n or n in t for n in name_toks)
    ]
    claims = {c["id"]: c for c in u_brain["claims"]}
    cl = claims.get(storyboard.get("claim_id") or "")
    if cl is None:
        if has_evidence_proof_shots:
            return True, "根拠に合わせた専用カットで答えている"
        if shared:
            return True, "冒頭の言葉を2文目で受けている。答えになっているかは台本を読んで確かめる"
        return False, "冒頭の話に答える画や言葉がない"
    if storyboard.get("hook_mode") in ("after", "reveal"):
        return True, cl["label"]
    others_hit = [
        other for other in u_brain["claims"]
        if other["id"] != cl["id"]
        and set(other.get("mechs") or []) & set(cl.get("mechs") or [])
        and any(not re.search(cl["hook_regex"], m.group(0)) for m in re.finditer(other["hook_regex"], line1))
    ]
    if storyboard.get("hook_from_claim") or re.search(cl["hook_regex"], line1):
        if others_hit:
            return True, f"冒頭は『{others_hit[0]['label']}』の困りごとにも読める。『{cl['label']}』で答えているかは台本を読んで確かめる"
        return True, cl["label"]
    if others_hit:
        return False, f"冒頭は『{others_hit[0]['label']}』の困りごと、見せているのは『{cl['label']}』"
    if shared:
        return True, f"冒頭の言葉を2文目で受けている。『{cl['label']}』が答えになっているかは台本を読んで確かめる"
    return True, "冒頭と主張の対応は台本を読んで確かめる"


def add_cta_value_cue(line: str, u_brain: dict[str, Any] | None = None) -> str:
    """Add what the viewer gets after tapping (price) to the CTA line (script-writing: CTA成熟度マップ / 感情動線設計 closing)."""
    ub = u_brain or load_ugc_structure_brain()
    cv = ub["cta_value"]
    s = str(line)
    if re.search(cv["value_regex"], s):
        return s
    for old, new in cv["rewrites"]:
        if old in s:
            cand = s.replace(old, new, 1)
            return cand if count_jp_chars(cand) <= int(cv["max_chars"]) else s
    return s


def audit_ugc_structure(
    dialogues: list[str],
    timed_list: list[list[dict[str, Any]]],
    storyboard: dict[str, Any],
    cps_cap: float,
    has_evidence_proof_shots: bool,
    u_brain: dict[str, Any],
    product_terms: str = "",
) -> dict[str, Any]:
    """Script-structure checks from the script-writing skill and the 252-video DB (separate from the 18-point format audit)."""
    sc = u_brain["structure_checks"]
    line1 = dialogues[0] if dialogues else ""
    first_unit = split_into_natural_clauses(line1, 3)[0] if line1 else ""
    hook_chars = count_jp_chars(first_unit)
    all_shots = [st for ts in timed_list for st in ts]
    flat_roles = [r for row in storyboard["roles"] for r in row]
    silent_durs = [float(st["duration"]) for st in all_shots if not st.get("clause")]
    max_silent = max(silent_durs) if silent_durs else 0.0
    total_silent = round(sum(silent_durs), 1)
    max_shot = max((float(st["duration"]) for st in all_shots), default=0.0)
    max_shot_limit = float(sc["max_shot_seconds_fast"]) if len(timed_list) == 1 else float(sc["max_shot_seconds"])
    peak_silent = any(rl == "PROOF_PEAK" and not st.get("clause") for st, rl in zip(all_shots, flat_roles))
    cta_lines = [i for i, d in enumerate(dialogues) if "左下" in d]
    payoff_ok, payoff_detail = ugc_hook_payoff(dialogues, storyboard, has_evidence_proof_shots, u_brain, product_terms)
    checks = [
        {
            "id": "hook_short",
            "label": "冒頭の一言が短い（22字・3秒以内）",
            "ok": hook_chars <= int(sc["hook_max_chars"]) and (hook_chars / cps_cap) <= float(sc["hook_max_seconds"]),
            "detail": f"{hook_chars}字",
        },
        {
            "id": "hook_not_generic",
            "label": "前置きや決まり文句の共感で始めていない",
            "ok": not re.search(sc["generic_empathy_regex"], line1) and not re.search(sc["conditional_opening_regex"], line1),
            "detail": "",
        },
        {
            "id": "hook_has_pain_or_event",
            "label": "冒頭に困りごとか出来事がある",
            "ok": bool(re.search(sc["pain_or_incident_regex"], line1)),
            "detail": "",
        },
        {
            "id": "claim_shown",
            "label": "2文目で言ったことを、同じ場面の画で見せている",
            "ok": bool(storyboard["claim_id"]) or has_evidence_proof_shots,
            "detail": storyboard["claim_label"] or ("根拠に合わせた専用カット" if has_evidence_proof_shots else "容器の標準カットのまま"),
        },
        {
            "id": "silent_proof_beat",
            "label": "証明の瞬間は声を止め、画だけで見せている",
            "ok": peak_silent,
            "detail": "",
        },
        {
            "id": "single_cta_last",
            "label": "購入の案内は最後に1回だけ",
            "ok": cta_lines == [len(dialogues) - 1] and dialogues[-1].count("左下") == 1,
            "detail": "",
        },
        {
            "id": "no_dead_air",
            "label": "無音や長回しで間延びしていない",
            "ok": max_silent <= float(sc["max_silent_shot_seconds"]) and total_silent <= float(sc["max_total_silent_seconds"]) and max_shot <= max_shot_limit,
            "detail": f"無音{total_silent:.1f}秒",
        },
        {
            "id": "hook_paid_off",
            "label": "冒頭で出した困りごとに、同じ動画の中で答えている",
            "ok": payoff_ok,
            "detail": payoff_detail,
        },
        {
            "id": "cta_says_value",
            "label": "購入の案内で、押した先で分かること（値段など）を言っている",
            "ok": bool(dialogues) and bool(re.search(sc["cta_value_regex"], dialogues[-1])),
            "detail": "",
        },
    ]
    passed = sum(1 for c in checks if c["ok"])
    return {"checks": checks, "passed": passed, "total": len(checks), "score": f"{passed}/{len(checks)}"}


# ============================================================================
# RESEARCH PIPELINE -> CASE RECORD BUILDER
# ============================================================================

TELOP_PARTICLES = "はがをにでともへやの"


def _telop_is_hira(ch: str) -> bool:
    return "\u3041" <= ch <= "\u3096"


def _telop_width(txt: str) -> float:
    return sum(0.5 if (ch.isascii() and ch.isalnum()) else 1.0 for ch in txt if ch not in " \u3000")


TELOP_CONJ_ENDINGS = (("から", ""), ("けど", ""), ("ので", ""), ("のに", ""), ("ても", "ら"), ("たら", "し"), ("だけ", "どでじ"))
TELOP_NO_BREAK_BEFORE = "感的性用式系込済付風状？！"
TELOP_SOLO_PARTICLES = "はがをにでも"


def _telop_segments(clause: str) -> list[str]:
    """Breath-unit segments (EX-007): break after a particle or a 2+ hiragana run before a content word,
    after a conjunctive ending (だから/たら/だけ...), or at a space. Never inside もっちり感 / ひと塗り / 持ち手."""
    segs: list[str] = []
    cur = ""
    hira_run = ""
    for ch in clause:
        if ch in " \u3000":
            if cur:
                segs.append(cur + " ")
                cur = ""
                hira_run = ""
            continue
        brk = False
        if cur and hira_run:
            if not _telop_is_hira(ch):
                if ch not in "ー々" + TELOP_NO_BREAK_BEFORE and not hira_run.endswith(("ひと", "ふた")):
                    brk = len(hira_run) >= 2 or hira_run in TELOP_PARTICLES
            elif len(hira_run) == 1 and hira_run in TELOP_SOLO_PARTICLES and len(cur) > 1 and not _telop_is_hira(cur[-2]) and ch not in "はもの" + "し" and not (hira_run == "で" and ch in "るたてなれき") and not (hira_run == "に" and ch == "な" and cur[-2] == "気"):
                brk = True
            else:
                for end_w, bad_next in TELOP_CONJ_ENDINGS:
                    if hira_run.endswith(end_w) and len(hira_run) > len(end_w) and ch not in bad_next:
                        brk = True
                        break
        if brk:
            segs.append(cur)
            cur = ""
            hira_run = ""
        cur += ch
        hira_run = (hira_run + ch) if _telop_is_hira(ch) else ""
    if cur:
        segs.append(cur)
    return segs


TELOP_HARD_MAX = 13.0
TELOP_BREATH_ENDINGS = ("から", "けど", "ので", "のに", "ても", "たら")


def _telop_break_cost(seg: str) -> float:
    """How bad a line break right after this segment reads (0 = natural breath, higher = splits a phrase)."""
    body = seg.rstrip(" \u3000")
    if body != seg:
        return 0.0
    for end_w in TELOP_BREATH_ENDINGS:
        # だから / ないから are a breath; 上から / 左下から are "from" and bind to what follows.
        if body.endswith(end_w) and len(body) > len(end_w) and _telop_is_hira(body[-len(end_w) - 1]):
            return 0.0
    if body.endswith("なら"):
        return 0.0
    if all(_telop_is_hira(c) for c in body):
        return 5.0
    if body.endswith("から"):
        return 2.0
    last = body[-1:]
    if last in ("は", "が", "を"):
        return 0.0
    if last == "も":
        return 5.0
    if last == "の":
        return 5.0
    if last in ("に", "で", "と", "へ", "や"):
        return 2.0
    return 3.0


def _telop_chunks(clause: str, max_width: float = 10.0) -> list[str]:
    """Pack breath segments into rows (2 rows per caption). Rows aim at max_width but may run to TELOP_HARD_MAX
    rather than split a phrase (EX-007: break at breath, not at a character count). No 1-2 character rows."""
    segs = _telop_segments(clause)
    n = len(segs)
    if n == 0:
        return []
    widths = [_telop_width(sg) for sg in segs]
    best = [0.0] + [float("inf")] * n
    back = [0] * (n + 1)
    for j in range(1, n + 1):
        w = 0.0
        for i in range(j - 1, -1, -1):
            w += widths[i]
            if w > TELOP_HARD_MAX and j - i > 1:
                break
            cost = best[i] + 1.0
            if w > max_width:
                cost += (w - max_width) * 3.0
            if w <= 2:
                cost += 50.0
            elif w <= 3:
                cost += 8.0
            elif w <= 4:
                cost += 5.0
            slack = max_width - w if w < max_width else 0.0
            cost += 0.02 * slack * slack
            if i > 0:
                cost += _telop_break_cost(segs[i - 1])
            if cost < best[j] - 1e-9:
                best[j] = cost
                back[j] = i
    rows: list[str] = []
    j = n
    while j > 0:
        i = back[j]
        rows.append("".join(segs[i:j]).strip())
        j = i
    rows.reverse()
    return ["\n".join(rows[k:k + 2]) for k in range(0, len(rows), 2)]


def build_telops_for_lines(lines: list[str], full_name: str) -> list[list[str]]:
    """On-screen caption suggestions: 、。 dropped (？！ kept), line breaks at breath units, never mid-word (Vault EX-007)."""
    out: list[list[str]] = []
    for idx, ln in enumerate(lines):
        if idx == len(lines) - 1:
            name_chunks = _telop_chunks(str(full_name or "").strip()) or [""]
            out.append([name_chunks[0], "左下から\n値段をチェック" if "値段を" in str(ln) else "左下のカートから\nチェック"])
            continue
        parts: list[tuple[str, str]] = []
        for m in re.finditer(r"([^。！？!?、]+)([。！？!?、]*)", str(ln)):
            body = m.group(1).strip(" \u3000")
            if not body:
                continue
            # 、and 。 are dropped; a question or exclamation mark stays, or 「気にしてない？」 reads as the opposite.
            mark = "？" if re.search(r"[？?]", m.group(2)) else ("！" if re.search(r"[！!]", m.group(2)) else "")
            if parts and body.startswith(("って", "と思")):
                # 「ほんと？って思ったけど」: the quote stays with what it quotes.
                prev_body, prev_mark = parts[-1]
                parts[-1] = (prev_body + prev_mark + body, mark)
                continue
            parts.append((body, mark))
        chunks: list[str] = []
        carry = ""
        for k, (body, mark) in enumerate(parts):
            if carry:
                body = carry + " " + body
                carry = ""
            if k < len(parts) - 1 and _telop_width(body + mark) <= 2:
                # 「え、」「ねえ、」alone would be a 1-2 character caption: join it to the next clause.
                carry = body + mark
                continue
            cl_chunks = _telop_chunks(body)
            if cl_chunks and mark:
                cl_chunks[-1] += mark
            chunks.extend(cl_chunks)
        out.append(chunks or [str(ln)])
    return out


def build_muse_deep_research_prompt(product: str, brand: str = "", url: str = "") -> str:
    safe_url = url.strip() if (url and is_safe_public_url(url)[0]) else ""
    target_desc = f"ブランド「{brand}」の商品「{product}」" if brand else f"商品「{product or '調査対象商品'}」"
    url_clause = f"（公開URL: {safe_url} ）" if safe_url else ""
    cid = compute_sku_case_id(product or "item", brand)
    r_brain = load_research_brain()
    mech_keys = " / ".join(f"`{k}`" for k in r_brain["container_mechanics"].keys())
    legal_keys = " / ".join(f"`{k}`" for k in r_brain["legal_classes"].keys())
    return (
        f"あなたはTikTok Shop特化の事実照合リサーチャー兼脚本設計者です。{target_desc}{url_clause}について、"
        f"Web検索で ①公式LPの確定ファクト（価格・容量・容器の開閉/吐出形状・洗い流し有無・対象者・薬機法/景表法区分） ②Amazon・楽天・@cosme・LIPS・Qoo10等の実在口コミ（肯定と否定・使用禁止の極性を絶対に反転させないこと）を調査し、"
        f"案件データベースへ登録できる以下の `case_record.v1` JSONコードブロック1つだけを出力してください。\n\n"
        f"【絶対ルール】\n"
        f"- 1クリップ（6秒）の台詞は必ず38文字以内（発話密度 8.0字/秒以下）の自然な口語にする\n"
        f"- 『成分〇種』『〇フリー』『〜なのも嬉しい』『口コミで〜』『ちょっと見て』『〜なの。』『※個人の感想です』は禁止\n"
        f"- 3文の役割を守る：1文目は視聴者の困りごとか出来事から入る（『〜って大事だよね』のような決まり文句の共感や『〜する時、』の前置きで始めない。最初の区切りは22字以内）。2文目は画面で見せられる使用感を1つ、具体的な動作と場面で言う。3文目でだけ1回『左下』へ案内し、押した先で分かること（例：『左下から値段を見てみて』）を一言入れる。安い・お得などの評価は確認できた時だけ言う\n"
        f"- 否定口コミ（よれる・重い・短すぎる等）や使用禁止条件を肯定ベネフィットに捏造しない。根拠が見つからない場合は `readiness` を `\"needs_evidence\"` にし `episodes` を空オブジェクト `{{}}` にする\n"
        f"- `legal_class` は次から実物に一致する1つを選ぶ: {legal_keys}\n"
        f"- `container_mechanics` は次から実物に一致する1つを選ぶ（未確認で美容液に固定しないこと）: {mech_keys}\n\n"
        f"```json\n"
        f'{{\n'
        f'  "case_id": "{cid}",\n'
        f'  "readiness": "<根拠が確認できた場合のみ ready / 未確認なら needs_evidence>",\n'
        f'  "product": "{product}",\n'
        f'  "formal_name": "<容量・香り・色を含む公式正式商品名>",\n'
        f'  "brand": "{brand}",\n'
        f'  "category_label": "<カテゴリ名>",\n'
        f'  "legal_class": "<実物の法務区分を選択>",\n'
        f'  "proof_profile": "<skincare_serum | cosmetics_color | food_cooking | power_bank_gadget>",\n'
        f'  "container_mechanics": "<21種の物理メカニックから実物に一致する1つを選択>",\n'
        f'  "recommended_angle": "skeptic_flip",\n'
        f'  "research_provenance": {{\n'
        f'    "status": "muse_web_researched",\n'
        f'    "status_label": "Muse Web検索リサーチ済（公式＋口コミ横断）",\n'
        f'    "researched_at": "{dt.datetime.now().strftime("%Y-%m-%d")}",\n'
        f'    "sources": ["<参照した実在の公式ページやレビューサイト名>"],\n'
        f'    "evidence_snippets": ["<確認した仕様・口コミ根拠1>", "<確認した仕様・口コミ根拠2>"]\n'
        f'  }},\n'
        f'  "confirmed_facts": {{\n'
        f'    "price_display": "<税込価格または未確認（本文使用禁止）>",\n'
        f'    "capacity_display": "<容量・長さ・枚数または未確認>",\n'
        f'    "appearance_note": "<容器の色・形・中身の見た目>",\n'
        f'    "verified_offer_text": ""\n'
        f'  }},\n'
        f'  "ng_boundaries": {{\n'
        f'    "banned_terms": ["治る", "消える", "絶対", "必ず", "第1位"],\n'
        f'    "caution_note": "<使用禁止条件・口コミで割れる効能・薬機法上の注意点>"\n'
        f'  }},\n'
        f'  "buying_objections": ["<買う前のブレーキ1>"],\n'
        f'  "episodes": {{\n'
        f'    "skeptic_flip": {{"angle_id": "skeptic_flip", "evidence_backed": true, "title": "<切り口名>", "demand_vs": "<何と比べて>", "scene_summary": "<1場面>", "benefit_core": "<確認済みベネフィット1つ>", "lines_3clip": ["<0-6s 38字以内>", "<6-12s 38字以内>", "<12-18s 38字以内>"]}}\n'
        f'  }}\n'
        f'}}\n'
        f"```"
    )


GENERIC_CLAIM_STOP_TOKENS = {
    "これは", "これなら", "この", "その", "仕様", "普段", "普段使", "普段使い", "生活", "毎日", "使い", "使う", "使っ", "使え",
    "使いやす", "使いやすい", "扱いやす", "扱いやすい", "取り回し", "取り入れ", "詳細", "左下", "カート", "チェック",
    "見て", "見てみて", "気にな", "気になっ", "探して", "探してる", "おすすめ", "定番", "アイテム", "ケア", "タイプ", "サイズ",
    "商品", "本体", "専用", "自分", "手元", "机の上", "デスク", "お皿", "おうち", "時間", "習慣", "手入れ", "お手入れ", "手早く", "済む",
    "余裕", "残る", "進め", "進める", "助かっ", "楽しめ", "楽しめる", "取って", "なじませ", "並べて",
    "焼く", "焼くだけ", "焼ける", "迷わず", "迷わ", "ひいて", "加えて", "手順", "出す", "出すだけ", "出せる", "出し入れ", "温める", "フライパン",
    "切り分け", "設計", "作り", "標準", "可能", "対応", "便利", "安心", "快適", "満足", "満足感",
    "口当たり", "味わい", "食べやす", "着やす", "着回し", "整えやす", "保ちやす", "飲み頃", "温度",
    "数日", "触れた", "鏡の前", "そのまま", "キヌユイ", "マギナ", "アンカー", "メディキューブ",
    # Static packaging / color / bare product-category nouns NEVER count as functional claim grounding on their own
    "箱", "外箱", "容器", "ボトル", "パッケージ", "外観", "デザイン", "カラー", "白色", "白い箱", "黒色", "緑色", "青色", "赤色",
    "パッド", "トナーパッド", "セラム", "美容液", "化粧水", "クリーム", "オイル", "ソープ", "サプリ", "ケーブル", "バッテリー", "餃子", "パンツ", "シート", "マスク",
}

CLAIM_SYNONYM_GROUPS: list[re.Pattern[str]] = [
    re.compile(r"軽量|軽い|軽く"),
    re.compile(r"体型カバー|シルエット"),
    re.compile(r"ダマにな|溶け|溶かし"),
    re.compile(r"ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと"),
    re.compile(r"馴染|なじみ|なじむ|なじんだ|なじんで|すっとなじ|スッとなじ|伸びが良|伸びがいい"),
    re.compile(r"とろみ|とろっ"),
    re.compile(r"メイク前|下地|ファンデ|化粧ノリ|化粧のり"),
    re.compile(r"リピート|買い直し|2本目"),
    re.compile(r"ゆらぎ|生理前|季節の変わり目"),
    re.compile(r"クリーム|固形バーム|バーム"),
    re.compile(r"無香料|無臭|におい|匂いがな|匂いもな|におわ"),
    re.compile(r"子供|子ども"),
    re.compile(r"水|お水|加水"),
    re.compile(r"油をひいて|油と|油"),
    re.compile(r"水なし|水も油も使わず|水不要|水は不要|水いらず|加水不要|水を?入れず|水を?使わず|水[はを]?入れないで|水[はを]?加えないで"),
    re.compile(r"油なし|水も油も使わず|油不要|油は不要|油いらず|油を?ひかず|油を?引かず|油を?使わず|油[はを]?ひかないで|油[はを]?引かないで"),
    re.compile(r"3本|三本"),
]


PURE_CONTENT_TOK_RE = re.compile(
    r"(?:大さじ|小さじ)\s*(?:[0-9０-９]+\s*と\s*[0-9０-９]+\s*[/／]\s*[0-9０-９]+|[0-9０-９一二三]+(?:\.[0-9０-９]+|\s*[/／]\s*[0-9０-９]+)?)\s*(?:杯半|杯)?|"
    r"(?:[0-9０-９]+\s*と\s*[0-9０-９]+\s*[/／]\s*[0-9０-９]+|[0-9０-９]+(?:\.[0-9０-９]+|\s*[/／]\s*[0-9０-９]+)?)\s*(?:ml|mL|cc|カップ半|カップ|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間半|時間|秒|分|本|杯半|杯|滴)|"
    r"[0-9０-９]+(?:\.[0-9０-９]+)?|[一-龠]+|[ァ-ヶー]+|[A-Za-z]{2,12}|[Ａ-Ｚａ-ｚ]+|[\uff65-\uff9f]+"
)

HIRA_RUN_RE = re.compile(r"[ぁ-んー]{2,}")
SPACED_KANA_OBFUSC_RE = re.compile(r"(?:(?:^|[\s　・,、.．/／\-])[ぁ-んァ-ヶ]){2,}")
AFFIRM_CLIP_NEG_MORPH_RE = re.compile(r"ない|ません|ず(?!つ)|ぬ|なくて|ないで|じゃな|ではな")
AFFIRM_INTERROGATIVE_RE = re.compile(r"[?？]|(?:ですか|ますか|でしょうか|かしら)[。！!\s]*$")

UNNEGATED_DEFECT_PRED_RE = re.compile(
    r"(?:コード|ケーブル|端|先)[がはも]?(?:垂れ|たれ)(?:る|ます|まし|た|て|てる|ている|てい|ちゃう|ちゃっ|てしま|やす|がち)|"
    r"(?:ファンデ|メイク|化粧|下地|首元)[がはも]?(?:よれ|ヨレ|崩れ|くずれ)(?:る|ます|まし|た|て|てる|ている|てい|ちゃう|ちゃっ|てしま|やす|がち)|"
    r"(?:壊れ|こわれ|折れ|おれ|破れ|やぶれ|割れ|われ|欠け|漏れ|もれ|焦げ|こげ|剥がれ|はがれ|外れ|はずれ|倒れ|こぼれ|汚れ|よごれ|詰ま|つま|断線し|断線す|故障し|破損し|劣化し|錆び|さび|腐り|くさり|絡ま|からま|干渉し|邪魔にな)(?:る|ます|まし|た|て|てる|ている|てい|ちゃう|ちゃっ|てしま|やす|がち)|"
    r"(?:コード|ケーブル)[がはも]?(?:張る|張り|張っ|はる|はっ|引っ張られ(?!な|ず))|"
    r"(?:ベタつ|べたつ|ペタつ|ぺたつ|パサつ|ぱさつ|ゴワつ|ごわつ|ヌルつ|ぬるつ|ギトつ|ピリピリし|ヒリヒリし|チクチクし)(?:く|き|いて|いた|きやす|きがち)(?!にく|づら)|"
    r"(?:ダマ|だま|シワ|しわ|毛玉)に(?:なる|なり(?!にく)|なっ)|"
    r"(?:白浮き|白残り|突っ張り|つっぱり|結露|色落ち|型崩れ|生焼け|吹きこぼれ|失敗|後悔)(?:する|します|して|した|しちゃ|しがち)|"
    r"(?:使い|扱い|飲み|食べ|洗い|溶け|溶かし|なじみ|馴染み|伸び|広がり|まとまり|整え|持ち|握り|出し|入れ|出し入れし|切り|焼き|温め|剥がし|拭き|すすぎ|落とし|着|履|続け|始め|選び)(?:にく|づら)|"
    r"(?:使いやす|扱いやす|飲みやす|食べやす|洗いやす|溶けやす|なじみやす|持ちやす|握りやす|続けやす|良|よ|いい|きれい|清潔|衛生的|快適|便利|安心|なめらか|濃厚|ジューシー|パリパリ|しっとり|もっちり|さらっと|すっきり)(?:く(?:は)?ない|く(?:は)?ありません|じゃ(?:ない|ありません)|では(?:ない|ありません))"
)

BAD_ROLE_INVERSION_RE = re.compile(
    r"(?:ピンセット|スパチュラ|スポイト|ポンプ|フライパン|電子レンジ|レンジ|オーブン|トースター|冷蔵庫|冷凍庫|食洗機|洗濯機)を[^。、！？!?]{0,12}(?:取っ|取り|取る|塗っ|塗り|なじませ|すくっ|すくい|拭い|拭き|ひと拭き|並べて|焼い|焼く|焼け|温め|解凍|洗っ|洗い|洗え|飲ん|食べ|入れ|出し|盛っ)|"
    r"[0-9０-９一二三]+\s*(?:枚|滴|粒|個|本|包)で[^。、！？!?]{0,10}(?:ピンセット|スパチュラ|スポイト|ポンプ|容器|ボトル|箱|缶|袋)を|"
    r"(?:スマホ|スマートフォン|iPhone|パソコン|PC|タブレット|イヤホン|バッグ|ポーチ|ベッド|机|デスク|コンセント)[がはも](?:[^。、！？!?]{0,10})?(?:本体|端子|折りたたみ端子|直挿し端子|コネクタ|コード|ケーブル)に(?:付い|つい|内蔵|搭載|一体)|"
    r"(?:端子|折りたたみ端子|直挿し端子|コネクタ|コード|ケーブル|本体)[がはも](?:スマホ|スマートフォン|iPhone|パソコン|PC|イヤホン|バッグ|ポーチ|ベッド|机|デスク)に(?:付い|つい|内蔵|搭載|一体)|"
    r"(?:コード|ケーブル)[がはも](?:本体|端子)に(?:付い|つい)|"
    r"(?:本体|スマホ|スマートフォン|iPhone|端子|折りたたみ端子|直挿し端子|コネクタ|コード|ケーブル)の(?:付い|つい|内蔵|搭載)|"
    r"(?:本体|スマホ|スマートフォン|端子|折りたたみ端子|直挿し端子|コネクタ)[がはも](?:垂れ|たれ)|"
    r"(?:食洗機|電子レンジ|レンジ|冷蔵庫|冷凍庫|洗濯機|フライパン)(?:に|で)指が|"
    r"持ち手(?:に|で)(?:温め|解凍|洗え|そのまま入)|"
    r"食洗機(?:で|に)[^。、！？!?]{0,12}(?:温め|加熱|解凍|焼い|焼く|焼け)|"
    r"(?:電子レンジ|(?<!ク)レンジ(?!ング))(?:で|に)[^。、！？!?]{0,12}(?:洗っ|洗い|洗え|丸洗い|すすぎ|すすぐ|すすげ)|"
    r"(?:冷蔵庫|冷蔵室|冷凍庫)(?:で|に)[^。、！？!?]{0,12}(?:温め|加熱|焼い|焼く|焼け|蒸し焼き|洗っ|洗い|洗え)|"
    r"ピンセットで(?:肌|顔|頬|鼻|おでこ|首|手)を?(?:拭|ひと拭き|塗|なじませ)|"
    r"スパチュラで(?:肌|顔|頬|鼻|目元)を?(?:洗|拭|ひと拭き)"
)

REPEATED_ACTION_PHRASE_RE = re.compile(
    r"([一-龠ァ-ヶー]{2,8}(?:だけ|して|すると|取って|押して|塗って|拭いて|洗って|温めて|解凍して|並べて|焼いて|挿すだけ|ひと拭き))[^。]{0,10}\1|"
    r"([一-龠ァ-ヶー]{1,8}[ぁ-ん]{1,5})(?:[、，\s・]|さらに|また)*\2|"
    r"([ぁ-ん]{2,6}(?:いて|いで|って|んで|して|えて|れて|けて|べて|めて|だけ))(?:[、，\s・]|さらに|また)*\3|"
    r"([一-龠]{1,6})(?:いて|いで|って|んで|して|えて|れて|けて|べて|めて)[、，\s]*\4(?:[くぐすつぬぶむるうえけせてねべめれ]|ます|まし|た|て)|"
    r"([一-龠ァ-ヶー]{2,8})(?:と|や|・|\s)+\5"
)

_DIM_QTY_SEP_PAT = r"(?:の(?:量|分量|長さ|重さ|重量|容量|出力|時間|本数|枚数|回数|価格|値段))?[はがもをにでと、，,:：＝=→\s（(「『【]*"
MISMATCHED_DIM_QTY_RE = re.compile(
    rf"長さ{_DIM_QTY_SEP_PAT}[0-9０-９.]+\s*(?:ml|mL|cc|g|kg|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))|"
    rf"(?:重さ|重量){_DIM_QTY_SEP_PAT}[0-9０-９.]+\s*(?:ml|mL|cc|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))|"
    rf"出力{_DIM_QTY_SEP_PAT}[0-9０-９.]+\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh)|"
    rf"(?:容量|内容量){_DIM_QTY_SEP_PAT}(?:(?:大さじ|小さじ)\s*[0-9０-９./／一二三]+\s*杯?|[0-9０-９.]+\s*(?:cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|本|枚|滴|円|W(?![A-Za-z])))|"
    rf"(?:1回|一回){_DIM_QTY_SEP_PAT}[1-9][0-9]+\s*(?:ml|mL|g|kg|mAh|Wh|W(?![A-Za-z]))|"
    rf"解凍{_DIM_QTY_SEP_PAT}(?:(?:大さじ|小さじ)\s*[0-9０-９./／一二三]+\s*杯?|[0-9０-９.]+\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|杯|本|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z])))|"
    rf"[0-9０-９.]+\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|杯|本|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))[）)」』】、，\s]*解凍|"
    rf"指{_DIM_QTY_SEP_PAT}[0-9０-９一二三]+\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))",
    re.I,
)

DIRECT_WATER_OWNER_PRE_RE = re.compile(r"(?<!化粧)(?<!香)(?<!防)(?<!撥)(お?水(?!餃子))(?:(を|は|が|も))?[ \t]*$")
DIRECT_OIL_OWNER_PRE_RE = re.compile(r"((?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)(?:(を|は|が|も))?[ \t]*$")
COORD_OIL_PRE_RE = re.compile(r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油\s*(?:と|や|も|・|、|，|および|及び)\s*$")
COORD_WATER_PRE_RE = re.compile(r"(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)\s*(?:と|や|も|・|、|，|および|及び)\s*$")


def _norm_fw_latin(s_fw: str) -> str:
    return str(s_fw or "").translate(
        str.maketrans(
            "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
            "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
        )
    )


def _verify_fail_closed_wo_qty_ownership_core(
    txt_raw: str,
    wo_obj: dict[str, Any],
    qty_re_obj: re.Pattern[str],
    mech_id_val: str,
    lbl_val: str,
) -> tuple[bool, str]:
    txt_n = _norm_fw_latin(txt_raw)
    if MISMATCHED_DIM_QTY_RE.search(txt_n):
        return False, f"{lbl_val} に物理量と単位の不整合な組み合わせが含まれています。"
    if mech_id_val == "plug_in_powerbank" and re.search(rf"(?:容量|バッテリー){_DIM_QTY_SEP_PAT}[0-9０-９.]+\s*(?:g|kg)\b", txt_n, re.I):
        return False, f"{lbl_val} のバッテリー容量単位が不整合です。"
    is_wo_ctx = (
        mech_id_val == "skillet_steam_food"
        or wo_obj.get("ambiguous")
        or wo_obj["needs_water"]
        or wo_obj["water_free"]
        or wo_obj["needs_oil"]
        or wo_obj["oil_free"]
        or bool(re.search(r"加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油", txt_n))
    )
    if not is_wo_ctx:
        return True, ""
    cooking_units = {"ml", "mL", "cc", "カップ", "g", "kg", "秒", "分", "時間", "杯", "滴"}
    for qm_c in qty_re_obj.finditer(txt_n):
        u_c = qm_c.group("unit") or ""
        is_cook_q = bool(qm_c.group("spoon")) or (u_c in cooking_units) or (u_c.lower() in {"ml", "cc", "g", "kg"})
        if not is_cook_q:
            continue
        pre_c = txt_n[:qm_c.start()]
        post_c = txt_n[qm_c.end():]
        if re.match(r"^\s*の\s*(?:(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)", post_c):
            return False, f"{lbl_val} の調理分量（{qm_c.group(0).strip()}）の修飾対象が曖昧または不整合です。"
        mw_p = DIRECT_WATER_OWNER_PRE_RE.search(pre_c)
        mo_p = DIRECT_OIL_OWNER_PRE_RE.search(pre_c)
        if mw_p:
            before_ing = pre_c[:mw_p.start()]
            has_part = bool(mw_p.group(2))
            if COORD_OIL_PRE_RE.search(before_ing) and (has_part or wo_obj["o_word"] != "油"):
                return False, f"{lbl_val} の調理分量（{qm_c.group(0).strip()}）の対象食材が並列で確定できません。"
            if COORD_WATER_PRE_RE.search(before_ing):
                return False, f"{lbl_val} に水の並列重複が含まれています。"
            got_w = _normalize_qty_token("水" + qm_c.group(0))
            exp_w = _normalize_qty_token(wo_obj["w_word"])
            if wo_obj.get("ambiguous") or not wo_obj["needs_water"] or got_w != exp_w:
                return False, f"{lbl_val} の水分量（{qm_c.group(0).strip()}）が根拠原文の水分量と一致しません。"
        elif mo_p:
            before_ing = pre_c[:mo_p.start()]
            has_part = bool(mo_p.group(2))
            if COORD_WATER_PRE_RE.search(before_ing) and (has_part or wo_obj["w_word"] != "お水"):
                return False, f"{lbl_val} の調理分量（{qm_c.group(0).strip()}）の対象食材が並列で確定できません。"
            if COORD_OIL_PRE_RE.search(before_ing):
                return False, f"{lbl_val} に油の並列重複が含まれています。"
            got_o = _normalize_qty_token("油" + qm_c.group(0))
            if re.search(r"大さじ|小さじ", got_o) and not (got_o.endswith("杯") or got_o.endswith("杯半")):
                got_o += "杯"
            exp_o = _normalize_qty_token(wo_obj["o_word"])
            if wo_obj.get("ambiguous") or not wo_obj["needs_oil"] or got_o != exp_o:
                return False, f"{lbl_val} の油分量（{qm_c.group(0).strip()}）が根拠原文の油分量と一致しません。"
        else:
            return False, f"{lbl_val} の調理分量（{qm_c.group(0).strip()}）の対象食材を確定できないため出力を停止しました。"
    return True, ""


WO_OR_FRY_PROC_MENTION_RE = re.compile(
    r"加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油|"
    r"蒸し焼き|焼(?:く|け|き|い)|フライパン(?:で|に|へ)|並べ(?:て|る)|火にかけ|蓋をして|フタをして|ふたをして|加熱するだけ"
)


def _strip_pure_wo_meta_phrases_core(s_wo: str, prod_p: str = "", formal_p: str = "") -> str:
    out_wo = str(s_wo or "")
    for nm_wo in (formal_p, prod_p):
        if nm_wo and ("焼" in nm_wo or "水" in nm_wo or "油" in nm_wo):
            out_wo = out_wo.replace(nm_wo, " ")
    out_wo = re.sub(r"焼く(?:時|とき)(?:、|の|に|は|も)", " ", out_wo)
    return re.sub(
        r"(?:(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油[やと・](?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|"
        r"(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)[やと・](?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)の?(?:加減|分量|量|割合|条件(?:厳密一致)?)",
        " ",
        out_wo,
    )


def _verify_cooking_action_polarity_core(
    txt_raw: str,
    wo_obj: dict[str, Any],
    allow_oil_pour: bool,
    lbl_val: str,
    check_polarity: bool = True,
) -> tuple[bool, str]:
    s_ap = str(txt_raw or "")
    if re.search(
        r"(?:(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)[はがもを：:、，\s（(]*[0-9０-９]+(?![0-9０-９./／と]*\s*(?:ml|mL|cc|カップ|g|kg|杯|秒|分|時間|滴))",
        s_ap,
    ):
        return False, f"{lbl_val} の水・油分量に単位が欠落しています。"
    if re.search(
        r"(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)\s*(?:[をはがもで]\s*)?(?:[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))?\s*(?:[をはがもで]\s*)?(?:ひい|引い|ひく|引く|ひき|引き|ひかれ|引かれ)",
        s_ap,
    ):
        return False, f"{lbl_val} の水に対する調理動作（ひく）が不適切です。"
    if re.search(
        r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油\s*(?:[をはがも]\s*)?(?:(?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?|[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))?\s*で蒸し焼き",
        s_ap,
    ):
        return False, f"{lbl_val} の油に対する調理動作（蒸し焼き）が不適切です。"
    if not allow_oil_pour and re.search(
        r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油\s*(?:[をはがも]\s*)?(?:(?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?|[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))?\s*(?:[をはがも]\s*)?(?:加え|入れ|足し|足す|注い|注ぎ|注ぐ|加わ)",
        s_ap,
    ):
        return False, f"{lbl_val} の油に対する調理動作が根拠原文（油をひく）と一致しません。"
    if check_polarity and not wo_obj.get("ambiguous"):
        if (wo_obj["needs_water"] or wo_obj["needs_oil"]) and re.search(
            r"(?:並べて|そのまま|フライパン(?:で|に|へ)|家で)\s*焼くだけ|(?:^|[、。！？!?\s]|[はがも])焼くだけ",
            s_ap,
        ):
            return False, f"{lbl_val} が必須の加水・油工程に対し『焼くだけ』と工程省略を断定しており矛盾しています。"
        if wo_obj["needs_oil"] and re.search(
            r"(?<!化粧)(?<!香)(?<!防)(?<!撥)(?:お?水(?!餃子)|水[0-9０-９./／と]*\s*(?:ml|mL|cc|カップ半|カップ)?)(?:だけ|のみ)(?:で|を)",
            s_ap,
        ):
            return False, f"{lbl_val} の『水だけ』表現が必須の油工程と矛盾しています。"
        if wo_obj["needs_water"] and re.search(
            r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油(?:(?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?)?(?:だけ|のみ)(?:で|を)",
            s_ap,
        ):
            return False, f"{lbl_val} の『油だけ』表現が必須の加水工程と矛盾しています。"
        if wo_obj["needs_water"] and re.search(
            r"水なし(?!では)|水も油も使わず|水いらず|加水不要|"
            r"(?<!化粧)(?<!香)(?<!防)(?<!撥)(?:お?水(?!餃子)|加水)(?:\s*[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))?(?:[^。！？!?]{0,20})?(?:は|が|も|を)?\s*(?:不要|不必要|なし(?!では)|無し(?!では)|いらず|要らず|いりません|(?:使わ|入れ|加え|足さ|注が)(?:ず|ない|ません))",
            s_ap,
        ):
            return False, f"{lbl_val} が調理根拠（加水必要）に対し『水なし・不使用』と矛盾しています。"
        if wo_obj["water_free"] and re.search(
            r"(?:(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|水[0-9０-９./／と]*\s*(?:ml|mL|cc|カップ半|カップ)?)を?(?:加え|入れ|足し|注い|注ぎ)|加水し|蒸し焼き",
            s_ap,
        ):
            return False, f"{lbl_val} が調理根拠（加水不要）に対し加水・蒸し焼きと矛盾しています。"
        if wo_obj["needs_oil"] and re.search(
            r"油なし(?!では)|水も油も使わず|油をひかず|油いらず|油不要|"
            r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油(?:\s*(?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?)?(?:[^。！？!?]{0,24})?(?:は|が|も|を)?\s*(?:不要|不必要|なし(?!では)|無し(?!では)|いらず|要らず|いりません|(?:使わ|入れ|加え|ひか|引か)(?:ず|ない|ません))",
            s_ap,
        ):
            return False, f"{lbl_val} が調理根拠（油必要）に対し『油なし・不使用』と矛盾しています。"
        if wo_obj["oil_free"] and re.search(
            r"油(?:大さじ|小さじ|[0-9０-９./／]|と[0-9０-９]|杯|半|\s)*を?(?:ひい|引い|ひく|引く|ひき|引き|加え|入れ)",
            s_ap,
        ):
            return False, f"{lbl_val} が調理根拠（油不要）に対し油使用と矛盾しています。"
    return True, ""


def _verify_cooking_wo_completeness_core(
    txt_cook: str,
    lbl_cook: str,
    wo_obj: dict[str, Any],
    allow_steam_act: bool,
    allow_oil_pour_act: bool,
) -> tuple[bool, str]:
    ok_ap, err_ap = _verify_cooking_action_polarity_core(txt_cook, wo_obj, allow_oil_pour_act, lbl_cook, check_polarity=True)
    if not ok_ap:
        return False, err_ap
    w_hits_c = list(re.finditer(r"加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)", txt_cook))
    o_hits_c = list(re.finditer(r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油", txt_cook))
    if len(w_hits_c) > 1:
        return False, f"{lbl_cook} に水の指示が複数回重複しています。"
    if len(o_hits_c) > 1:
        return False, f"{lbl_cook} に油の指示が複数回重複しています。"
    if len(re.findall(r"蒸し焼き", txt_cook)) > 1:
        return False, f"{lbl_cook} に蒸し焼き指示が重複しています。"

    if wo_obj["needs_water"]:
        if len(w_hits_c) != 1:
            return False, f"{lbl_cook} に必須の加水工程（{wo_obj['w_word']}）が欠落しています。"
        wm_c = w_hits_c[0]
        if wm_c.group(0) == "加水" and wo_obj["w_word"] != "お水":
            return False, f"{lbl_cook} に必須の水分量（{wo_obj['w_word']}）が欠落しています。"
        after_w_c = txt_cook[wm_c.end():]
        pre_w_wo = False
        if wo_obj["w_word"] != "お水":
            m_wq_c = re.match(r"\s*(を\s*)?([0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))", after_w_c)
            if not m_wq_c or _normalize_qty_token("水" + m_wq_c.group(2)) != _normalize_qty_token(wo_obj["w_word"]):
                return False, f"{lbl_cook} の水分量が根拠原文（{wo_obj['w_word']}）と一致しません。"
            pre_w_wo = bool(m_wq_c.group(1))
            after_wq_c = after_w_c[m_wq_c.end():]
        else:
            if re.match(r"\s*(?:を\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])", after_w_c):
                return False, f"{lbl_cook} に根拠原文にない水分量が指定されています。"
            after_wq_c = after_w_c
        if wm_c.group(0) == "加水":
            if not re.match(r"^\s*して", after_wq_c):
                return False, f"{lbl_cook} の加水動作が不適切です。"
        elif pre_w_wo:
            if not re.match(r"^\s*(?:加え|入れ|足し|注い|注ぎ)(?:て|る|ます)", after_wq_c):
                return False, f"{lbl_cook} の水に対する調理動作が根拠原文と一致しません。"
        elif not (
            re.match(r"^\s*を?(?:加え|入れ|足し|注い|注ぎ)(?:て|る|ます)", after_wq_c)
            or (allow_steam_act and re.match(r"^\s*で蒸し焼き", after_wq_c))
        ):
            return False, f"{lbl_cook} の水に対する調理動作が根拠原文と一致しません。"
    elif wo_obj["water_free"]:
        if len(w_hits_c) != 1 or not re.search(r"水なし(?!では)|水も油も使わず|水を?(?:入れず|使わず|加えず)|加水不要", txt_cook):
            return False, f"{lbl_cook} に『水なし（加水不要）』の条件が欠落しています。"
    else:
        if len(w_hits_c) != 0:
            return False, f"{lbl_cook} に根拠原文にない水の言及が含まれています。"

    if wo_obj["needs_oil"]:
        if len(o_hits_c) != 1:
            return False, f"{lbl_cook} に必須の油工程（{wo_obj['o_word']}）が欠落しています。"
        om_c = o_hits_c[0]
        after_o_c = txt_cook[om_c.end():]
        pre_o_wo = False
        if wo_obj["o_word"] != "油":
            m_oq_c = re.match(
                r"\s*(を\s*)?((?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?|[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))",
                after_o_c,
            )
            if not m_oq_c:
                return False, f"{lbl_cook} に必須の油分量（{wo_obj['o_word']}）が欠落しています。"
            got_o_c = _normalize_qty_token("油" + m_oq_c.group(2))
            if re.search(r"大さじ|小さじ", got_o_c) and not (got_o_c.endswith("杯") or got_o_c.endswith("杯半")):
                got_o_c += "杯"
            if got_o_c != _normalize_qty_token(wo_obj["o_word"]):
                return False, f"{lbl_cook} の油分量が根拠原文（{wo_obj['o_word']}）と一致しません。"
            pre_o_wo = bool(m_oq_c.group(1))
            after_oq_c = after_o_c[m_oq_c.end():]
        else:
            if re.match(r"\s*(?:を\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])", after_o_c):
                return False, f"{lbl_cook} に根拠原文にない油分量が指定されています。"
            after_oq_c = after_o_c
        if pre_o_wo:
            valid_oil_act_c = (
                re.match(r"^\s*(?:ひいて|引いて|ひく|引く|ひき|引き)", after_oq_c)
                or (allow_oil_pour_act and re.match(r"^\s*(?:入れ|加え)(?:て|る|ます)", after_oq_c))
            )
        else:
            valid_oil_act_c = (
                re.match(r"^\s*を?(?:ひいて|引いて|ひく|引く|ひき|引き)", after_oq_c)
                or (wo_obj["needs_water"] and re.match(r"^\s*と\s*(?:お?水|水[0-9０-９])", after_oq_c))
                or (allow_oil_pour_act and re.match(r"^\s*を?(?:入れ|加え)(?:て|る|ます)", after_oq_c))
            )
        if not valid_oil_act_c:
            return False, f"{lbl_cook} の油に対する調理動作が根拠原文と一致しません。"
    elif wo_obj["oil_free"]:
        if len(o_hits_c) != 1 or not re.search(r"油なし(?!では)|水も油も使わず|油を?(?:ひかずに?|引かずに?|使わず)|油不要", txt_cook):
            return False, f"{lbl_cook} に『油なし（油不要）』の条件が欠落しています。"
    else:
        if len(o_hits_c) != 0:
            return False, f"{lbl_cook} に根拠原文にない油の言及が含まれています。"

    sc_verb_c = re.sub(r"水を?(?:入れず|使わず|加えず)|油を?(?:ひかずに?|引かずに?|使わず)|水も油も使わず", " ", txt_cook)
    spread_v_cnt = len(re.findall(r"(?:ひい|引い)(?:て|た)|(?:ひく|引く)|(?:ひき|引き)ます", sc_verb_c))
    add_v_cnt = len(re.findall(r"(?:加え|入れ|足し|注い|注ぎ)(?:て|る|ます)", sc_verb_c))
    max_spread_v = 1 if wo_obj["needs_oil"] else 0
    max_add_v = (1 if wo_obj["needs_water"] else 0) + (1 if (wo_obj["needs_oil"] and allow_oil_pour_act and spread_v_cnt == 0) else 0)
    if spread_v_cnt > max_spread_v or add_v_cnt > max_add_v:
        return False, f"{lbl_cook} に調理動作（加える／入れる／ひく等）の重複指示が含まれています。"
    return True, ""

NP_PAIR_RE = re.compile(r"([0-9０-９./／]*[一-龠ァ-ヶーA-Za-z]{1,14})(が|を|に|へ|で|から|だけ|も|(?<!落)と(?!せ|さ|し|す|れ|ら|り|る))")
MICRO_CLAUSE_SPLIT_RE = re.compile(r"[。！？!?、，・]+|だけで|てから|れて|えて|える|られる|から|ので|(?<=[い])し")
STRUCTURAL_NP_NOUNS = {
    "これ", "それ", "私", "自分", "家", "普段", "普段使い", "生活", "手元", "机", "上",
    "手順", "仕様", "習慣", "時間", "終わり", "左下", "カート", "詳細", "形", "人", "方",
    "出番", "相性", "場所", "用途", "特徴", "作り", "設計", "用", "前", "次", "サッ", "清潔",
    "気", "手軽", "用意", "スムーズ", "手元実演", "場面", "1場面",
}

SPOKEN_INABILITY_OR_ABSENCE_RE = re.compile(
    r"付いて(?:ない|いない|ません|おらず)|ついて(?:ない|いない|ません)|入って(?:ない|いない|ません)|はいって(?:ない|いない|ません)|"
    r"内蔵して(?:ない|いない|ません)|搭載して(?:ない|いない|ません)|付属して(?:ない|いない|ません)|対応して(?:ない|いない|ません)|"
    r"でき(?:ない|ません|ず)|使え(?:ない|ません|ず)|洗え(?:ない|ません|ず)|溶け(?:ない|ません|ず)|焼け(?:ない|ません|ず)|"
    r"飲め(?:ない|ません|ず)|食べられ(?:ない|ません|ず)|着られ(?:ない|ません|ず)|入ら(?:ない|ず)|届か(?:ない|ず)|"
    r"進め(?:ない|ません|ず)|挿せ(?:ない|ません|ず)|つながら(?:ない|ず)|繋がら(?:ない|ず)|温まら(?:ない|ず)|"
    r"落ち(?:ない|ません|ず)|なじま(?:ない|ず)|広がら(?:ない|ず)|まとまら(?:ない|ず)|反応し(?:ない|ません|ず)|動か(?:ない|ず)|"
    r"とは(?:思|言|いえ|限)|わけでは|わけじゃ|嘘|ウソ|うそ|間違い|デマ"
)

CTA_HIRA_ALLOW_RUNS = {
    "いておきたい", "いてる", "いやすい", "うか", "えめが", "おうち", "から", "きたい", "きな",
    "したい", "してる", "してるなら", "しやすい", "すなら", "てみて", "てね", "でも", "とせる",
    "なら", "になってた", "めを", "れやすい", "てほしい",
}

PROOF_HIRA_ALLOW_RUNS = {
    "あるから", "いたまま", "いにちょうどいい", "いてるから", "いやすい", "いやすいし", "いで",
    "えて", "えてる", "えやすい", "える", "かしても", "かしやすい", "かってる", "から",
    "がある", "がきれ", "がすっきりまとまる", "がって", "きするだけで", "きにする", "きにするだけで",
    "くだけで", "くて", "けにく", "けにくくて", "けやす", "けられるから", "けて", "ける",
    "これは", "これはお", "さが", "さらっと", "して", "してからお", "してそのまま",
    "しにく", "しにくい", "しにくくて", "しめる", "しやすい", "すだけで", "すっきり",
    "すっとなじ", "すっとなじむ", "すっとなじむから", "する", "せる", "そのぶん",
    "たりがなめらかで", "だから", "だけ", "だよね", "ちやすい", "った", "つきにくい",
    "つきにくいし", "つきにくいんだよね", "ってなじませるだけで", "ってひと", "っても", "ってる",
    "てみて", "でも", "でひと", "でゆっくり", "とお", "とすすげる", "となじ", "どもでも",
    "なじみが", "なめらか", "にく", "にくくて", "にしてる", "にしやすい", "になってた",
    "になりにく", "になりにくい", "になりにくいから", "になりにくくて", "にも",
    "びが", "びがいい", "びで", "べやすい", "べて", "べられるから", "べる",
    "ます", "みやす", "みやすい", "みやすいから", "められる", "める",
    "よれにくいんだよね", "がよれにくいんだよね", "がよれにくくて",
    "りやすいし", "るから", "れが", "れしやすい", "れて", "れできる",
    "れにくい", "れもすごくいい", "れやすい", "わいで", "わりの", "をひいて",
}

HOOK_HIRA_ALLOW_RUNS = PROOF_HIRA_ALLOW_RUNS | {
    "れた",
    "いて", "いと", "いやすさって", "ううちに", "うには", "えない", "えないから", "えるかで",
    "かが", "かける", "かさないと", "かないことあるよね", "かったり", "がよれちゃったんだよね", "がよれないかが",
    "この", "さい", "さと", "しする", "したりしたくないよね", "すぎた", "せの",
    "っただけで", "ったら", "ったり", "って", "ってすぐの", "つかないかが", "つくとすぐ",
    "てたり", "との", "なのがいいよね", "なんてないよね", "になって", "になるよね", "には",
    "びたいよね", "まで", "めないよね", "もすすいだりするの", "らないと", "りが", "りを",
    "るのが", "るよね", "れてる", "れるおかずって", "わなくなるよね", "わるよね", "をする",
    "いる", "ことある",
    "がよれたことない",
    "んでる",
    "さや",
    "をなんとなくで",
    "したことない",
    "らなくて",
    "だけで",
    "つきが",
    "ずに",
    "めてない",
    "ってない",
    "くまで",
    "んでない",
    "わざわざ",
    "まだ",
    "かしてない",
    "その",
    "えなくて",
    "になったことない",
    "うのをやめたことない",
    "のあと",
    "いが",
    "がまとまらなかったことない",
    "がなかなか",
    "きくて",
    "がうまくのらなかったことない",
    "るのを",
    "てみたら",
    "けなくて",
    "むのがつらかったことない",
    "ってみたら",
    "しにしてない",
    "ってた",
    "ったことない",
    "づいたら",
    "わなくなってない",
    "わなくて",
    "いにくかったことない",
    "わなくなったことない",
    "いたら",
    "れてたことない",
    # UGC hook rewrite 2026-12-21: state-of-behavior questions instead of generic empathy
}

META_HIRA_ALLOW_RUNS = HOOK_HIRA_ALLOW_RUNS | CTA_HIRA_ALLOW_RUNS | {
    "あるため", "いた", "いてるため", "いの", "うと", "えず", "えてすすぎやすい", "えなかった",
    "おかず", "かしてもたるみの", "かない", "かないと", "がない", "がよれた", "がよれたりする",
    "くても", "きにするだけ", "くだけ", "げる", "さで", "さを", "しい", "しで", "すすいで",
    "すだけの", "せず", "たため", "ため", "だけに", "っている", "ってすぐ", "ついたり",
    "つき", "つきにくく", "つたび", "てる", "できる", "ですっきり", "でにおいを", "でもそのまま",
    "として", "としてすっきり", "どおり", "なくて", "にすくい", "にすぐ", "にせず", "になったり",
    "になりにくく", "ぬるま", "ねなく", "のため", "のまま", "のままなじませ", "のもとで", "びの",
    "めるだけで", "めるだけでお", "もすすいだりする", "やお", "よれが", "らずすっきり",
    "らない", "られない", "りで", "りでは", "れすっきり", "れず", "れたい", "れてすっきり",
    "れよく", "れるとかさばる", "れるのが", "わえる", "わず", "わせて", "わなくなった", "ーに",
}

CAUTION_HIRA_ALLOW_RUNS = {
    "があるため", "がよれる", "はよれる", "されているため", "しました", "できない", "には", "りには", "れるため",
    "だけを", "せず", "にせず", "しない", "はせず", "どおりに", "いし", "やその", "いと", "して", "します", "への",
}

SAFE_STRUCTURAL_COMPOUNDS_RE = re.compile(
    r"1場面|1日の終わり|仕事終わり|切り分け|正直サイズ切り分け|正直切り分け|取り回し|"
    r"一から揚げ物をする余裕|調理をする余裕がない|1枚取って|1滴取って|1滴ずつ取って|公式案内"
)

CTA_CART_CUE_RE = re.compile(r"左下|カート|チェック|見てみて|詳細")
CTA_VALUE_CUE_RE = re.compile(r"の?値段を(?=見てみて|左下)")

CTA_STRUCTURAL_ALLOW_TOKENS = {
    "左下", "カート", "チェック", "詳細", "値段", "見", "探", "気", "人", "方",
    "合", "選", "試", "使", "置", "常備", "入", "扱", "始", "続", "迷",
    "好", "苦手", "嫌", "飛", "物足", "仕様", "普段", "普段使", "出番",
    "朝", "夜", "夜用", "前用", "外出用", "寝室用", "時間用",
    "ポーチ", "ポケット", "カバン", "通勤", "洗面所", "冷凍庫", "キッチン", "ケア", "メイク", "ラク",
}

PROOF_STRUCTURAL_ALLOW_TOKENS = {
    "これ", "仕様", "普段", "普段使", "生活", "使", "扱", "取り回し", "取り入れ",
    "詳細", "左下", "カート", "チェック", "見", "気", "探", "おすすめ", "定番", "アイテム", "ケア", "タイプ", "サイズ",
    "商品", "本体", "専用", "自分", "私", "手元", "机", "上", "デスク", "皿", "時間", "習慣", "手入れ", "手入", "手早", "済",
    "進", "助", "楽", "取", "並", "焼", "迷", "加", "手順", "出", "出し入れ", "温", "フライパン",
    "設計", "作", "標準", "可能", "対応", "便利", "安心", "快適", "満足", "満足感",
    "口当", "味", "食", "着", "着回し", "整", "保", "飲", "温度",
    "数日", "触", "鏡", "前", "次", "日", "家", "寝", "夜", "押", "拭", "蒸", "繋", "動", "付", "垂", "入", "用",
    "サッ", "ゼロ", "ツン", "ピンセット", "ベッド", "コード", "ベースメイク", "メイク", "下地", "ベタ", "メートル",
    "指先", "清潔", "素材",
}

HOOK_STRUCTURAL_ALLOW_TOKENS = PROOF_STRUCTURAL_ALLOW_TOKENS | {
    "コンセント", "シンプル", "ジャー", "スキンケア", "バッグ", "ピン", "ファンデ", "スイーツ", "バーム", "クレンジング",
    "一度手", "一番大事", "一旦", "一見", "乾", "何度", "充電", "充電用", "冷凍", "冷凍餃子", "出番", "加減", "合",
    "地味", "型", "場所", "塗", "変", "外", "夜専用", "大事", "失敗", "寄", "寝返", "差", "帰", "張",
    "心地", "手間", "打", "揚", "時", "普段抜", "普通", "朝", "枕元", "水", "油", "洗顔後", "泡立", "洗面所",
    "物", "狭", "直接指", "相性", "粒選", "肌", "衛生的", "遠", "選", "長", "面倒", "食洗機", "解凍",
    "予定", "休", "匂", "強", "待", "後悔", "振", "昔", "聞", "途中", "酔", "電車",
    "決",
    "仕方",
    "減",
    "目",
    "引",
    "手洗",
    "始",
    "後回",
    "思",
    "明",
    "何回",
    "直前",
    "置",
    "困",
    "大",
    "買",
    "毎回迷",
    "今",
    "違",
    "倒",
    # UGC hook rewrite 2026-12-21
}

META_STRUCTURAL_ALLOW_TOKENS = HOOK_STRUCTURAL_ALLOW_TOKENS | CTA_STRUCTURAL_ALLOW_TOKENS | {
    "NG", "ベース", "ケース", "ケーブル", "ガジェット", "ガラス", "ストレス", "スムーズ", "スパチュラ", "スマホ",
    "タオル", "テーブル", "バス", "マグ", "マグカップ", "モバイル", "ランプ", "レンジ", "ワンプッシュ",
    "不要", "仕上", "仕様準拠", "低臭", "体験", "使用感", "使用感編", "個人", "充電中", "冷菓実演編",
    "一場面", "原文抽出", "原文準拠", "場面", "外出体験", "外出先", "完結", "実体験", "実演編", "室内",
    "寝室体験", "帰宅直後", "弁当", "忙", "悩", "手元充電用", "手元実演", "手洗", "手軽", "持", "指",
    "時短", "時間帯", "朝使用", "条件", "正直", "正直切", "毎日抜", "気兼", "水加減", "油条件厳密一致",
    "泡切", "注意点", "洗面体験", "洗顔", "減", "湯", "無香料", "無香料編", "照明", "片手", "片手充電",
    "特徴", "用意", "用途", "直接", "短", "確認", "確認済", "確認編", "端子一体型", "絞", "編", "自宅",
    "解凍手順", "調理", "調理手順準拠", "遵守", "避", "間違", "電子", "風呂場",
}

CAUTION_STRUCTURAL_ALLOW_TOKENS = {
    "デスク", "メイク", "シミ", "毛穴", "使用", "使用感", "個人", "全面遮断", "前", "前後",
    "即効性", "周", "報告", "夜使用体験", "室内夜照明", "手元短距離", "手元短距離用途", "旨", "昼光演出",
    "朝訴求", "枕元余裕訴求", "禁止条件", "約束", "記載",
    "場合", "Clip", "3", "冒頭", "接続部横画", "同期", "形状確認", "促",
    "セット", "商品", "単品", "容器", "誤認", "紹介", "大容量", "長持", "誇張", "避", "1", "回",
}


def _normalize_qty_token(raw_q: str) -> str:
    s = raw_q.strip()
    for sq_k, sq_v in _CJK_SQ_UNIT_MAP.items():
        s = s.replace(sq_k, sq_v)
    s = s.lower().translate(
        str.maketrans("０１２３４５６７８９一二三／．ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ％ℓ", "0123456789123/.mmllkkggccaahhww%l")
    )
    s = re.sub(r"[\s,，]+", "", s)
    s = s.replace("メートル", "m").replace("センチ", "cm")
    return s


def verify_episode_grounded_in_snippets(
    lines: list[str],
    clean_snips: list[str],
    prod: str,
    brand: str,
    formal: str,
    caution_blob: str,
    cat_label: str = "",
    ep_meta: dict[str, Any] | None = None,
    verified_offer: str = "",
    is_sale: bool = False,
    canon_builtin_lines: list[set[str]] | None = None,
    mech_id: str = "",
) -> tuple[bool, str]:
    """
    Strict Entailment & Multi-Token Grounding Verifier (v7.4):
      1) Separates positive/factual snippet sentences from prohibitions, hedged denials, and complaints.
      2) Enforces a Protected Claim Entailment Table across all 3 lines (morning/makeup, wiping, non-sticky, no-crease,
         water/oil rules, material, numbers, appliances, etc.) so 1-word packaging overlap ('箱は白色です') NEVER passes.
      3) Excludes static packaging/color words from functional token matching and requires >= 50% functional token coverage in Clip 2.
    """
    raw_stripped = [
        re.sub(r"^(?:肯定根拠原文|仕様・観察原文|注意点・制約原文|禁止・非対応条件)\s*[:：]\s*", "", s).strip("「」 ")
        for s in clean_snips
    ]
    snip_raw_all = "\n".join(x for x in raw_stripped if x)
    if not snip_raw_all or META_IGNORANCE_RE.search(snip_raw_all):
        return False, "根拠（evidence_snippets）に有効な商品特徴・使用根拠が含まれていません。"

    joined_ln = " ".join(str(x) for x in lines)
    affirm_ln = f"{lines[1]} {lines[2]}"

    snip_sents_all = [
        x.strip()
        for x in re.split(r"[。！？!?\n\r]+", snip_raw_all)
        if len(x.strip()) >= 1 and re.search(r"[一-龠ぁ-んァ-ヶーA-Za-z0-9０-９×✕✖○◯]", x)
    ]
    target_prod_ctx = f"{brand} {formal} {prod}".strip()
    t_is_ref_v = bool(REFILL_VARIANT_WORD_RE.search(target_prod_ctx)) or _evidence_identifies_target_as_refill(snip_raw_all)
    t_is_tri_v = bool(TRIAL_VARIANT_WORD_RE.search(target_prod_ctx))
    t_is_lrg_v = bool(LARGE_VARIANT_WORD_RE.search(target_prod_ctx))
    t_is_mul_v = bool(MULTISET_VARIANT_TITLE_RE.search(target_prod_ctx))
    t_terms_v, t_cat_rx_v, f_cat_rx_v = _resolve_product_category_owner_rxs(target_prod_ctx)

    snip_sents: list[str] = []
    in_non_target_sec_v = False
    saw_non_target_sec_v = False
    saw_explicit_target_sec_v = False
    for st_all in snip_sents_all:
        sc_hdr_v, rem_hdr_v = _classify_section_heading_scope(
            st_all, t_is_ref_v, t_is_tri_v, t_is_lrg_v, t_is_mul_v, t_terms_v, t_cat_rx_v, f_cat_rx_v
        )
        if sc_hdr_v == "non_target":
            in_non_target_sec_v = True
            saw_non_target_sec_v = True
            continue
        if sc_hdr_v == "target":
            in_non_target_sec_v = False
            saw_explicit_target_sec_v = True
            if rem_hdr_v:
                snip_sents.append(rem_hdr_v)
            continue
        if in_non_target_sec_v:
            if _sentence_resets_to_target_product(st_all, t_is_ref_v, t_terms_v):
                in_non_target_sec_v = False
                saw_explicit_target_sec_v = True
                snip_sents.append(st_all)
            continue
        if _sentence_resets_to_target_product(st_all, t_is_ref_v, t_terms_v):
            saw_explicit_target_sec_v = True
        snip_sents.append(st_all)

    if (saw_non_target_sec_v and not snip_sents) or (in_non_target_sec_v and not saw_explicit_target_sec_v):
        return False, "見出し・対象指定が非対象区分（詰め替え用・別売り・付属品・旧仕様等）に切り替わったまま本品へ戻らないため受理できません。"

    snip_raw = "\n".join(snip_sents) if snip_sents else snip_raw_all
    full_caution = f"{caution_blob}\n{snip_raw}"

    if _has_sequential_claim_retraction(snip_sents, target_prod_ctx):
        return False, "根拠原文内の特徴・口コミが後続文または注記で誤り・撤回・他商品情報として否定されているため受理できません。"

    usable_sents: list[str] = []
    prohib_sents_seen: list[str] = []
    neg_sents_seen: list[str] = []
    for st in _rejoin_incomplete_retraction_sents(snip_sents):
        if _is_pure_price_cap_only_meta_sentence(st) or _is_pure_truth_assurance_sentence(st):
            continue
        if _has_foreign_named_subject(st, target_prod_ctx) or THIRD_PERSON_EXPERIENCER_RE.search(st):
            return False, "他社・旧商品・比較対象または第三者の感想が含まれており対象商品の根拠として受理できません。"
        pol = classify_sentence_polarity(st, target_prod_ctx)
        if pol == "prohib":
            prohib_sents_seen.append(st)
            continue
        if pol == "neg":
            neg_sents_seen.append(st)
            continue
        usable_sents.append(extract_affirmed_clause(st))

    snip_corr_pre = strip_negated_correction_spans(snip_raw)
    c2_morning_avoid_scrub = re.sub(r"朝(?:のメイク前)?(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))", " ", affirm_ln)
    is_honest_night_split = bool(
        re.search(r"夜(?:だけ|用|専用|は|に)|寝る前", str(lines[1]))
        and not re.search(r"朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中", c2_morning_avoid_scrub)
        and re.search(r"夜(?:しか|は|に|用|の|だけ)|寝る前", snip_corr_pre)
    )
    c2_bed_avoid_scrub = re.sub(r"(?:ベッド|枕元|寝室)(?:には|では|は|周りでは)(?:使わず|使えない|使わない|届かない|短すぎ|短い)", " ", affirm_ln)
    is_honest_short_cable_split = bool(
        re.search(r"短すぎた|ベッド.{0,12}(?:短|届かな)", joined_ln)
        and re.search(r"机の上|手元", str(lines[1]))
        and not re.search(r"ベッド|枕元|枕|寝室|寝返り", c2_bed_avoid_scrub)
        and re.search(r"[1-6]0\s*(?:cm|センチ)|0\.[1-6]\s*(?:m|メートル)", snip_corr_pre, re.I)
    )
    is_honest_thick_case_caveat = bool(
        re.search(r"ケース.{0,10}当たる", str(lines[2]))
        and not re.search(r"ケース(?:でも|も|のまま|を外さず)(?:使え|大丈夫|挿せ|充電でき|問題な|干渉しな)|ケース.{0,10}(?:当たら|干渉し)(?:ない|ず)", joined_ln)
        and any(re.search(r"折りたたみ|内蔵", us) for us in usable_sents)
    )

    unhandled_prohib = False
    if prohib_sents_seen and not is_honest_night_split:
        unhandled_prohib = any(
            not re.search(rf"マグネット|磁力|磁石|{COOKING_WATER_TOK_PAT}|{COOKING_OIL_TOK_PAT}", ps)
            for ps in prohib_sents_seen
        )
        if unhandled_prohib:
            return False, "禁止・非対応条件が含まれており肯定台本の裏付けになりません。"

    for ns in neg_sents_seen:
        if is_honest_night_split and re.search(
            r"(?:朝|メイク前|ファンデ)[^。！？!?\n]{0,42}(?:よれ(?:ます|まし|た|て|る|やす)|ヨレ(?:ます|まし|た|て|る|やす)|崩れ(?:ます|まし|た|て|る|やす)|(?:ベタ|べた|ペタ)つ(?:きが残|きます|きまし|いた)|困り|困っ)|^夜しか使え",
            ns,
        ):
            continue
        if is_honest_short_cable_split and re.search(r"(?:ベッド|枕).{0,14}(?:短すぎ|短い|届かな)", ns):
            continue
        if is_honest_thick_case_caveat and re.search(
            r"(?:厚い(?:スマホ)?ケース|ケースが(?:極端に)?厚い).{0,18}(?:干渉|届かない)|ケース.{0,10}厚い.{0,14}(?:干渉|届かない)",
            ns,
        ) and not re.search(r"全く|ぜんぜん|普通のケース|標準のケース|使えません|充電できません", ns):
            continue
        return False, "根拠に否定・留保否定（〜とは言えません等）・未体験・使いづらさ等の苦情が含まれており肯定台本の裏付けになりません。"

    wo_pre = parse_skillet_water_oil_rules(snip_raw)
    if not usable_sents and not (
        is_honest_night_split
        or is_honest_short_cable_split
        or (not unhandled_prohib and not wo_pre.get("ambiguous") and (wo_pre["water_free"] or wo_pre["oil_free"]))
    ):
        return False, "禁止・否定・留保条件のみで肯定的な使用根拠が含まれていません。"

    snip_corr = strip_negated_correction_spans(snip_raw)
    usable_snip = "\n".join(usable_sents) if usable_sents else snip_corr

    morning_ban = bool(
        re.search(
            r"(?:朝|メイク前|日中|ファンデ)[^。！？!?\n]{0,48}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|(?:使う|使用する)ことは?でき|避けて|禁止|不可|不向き|向きません|向かない|向いてい|おすすめしません|推奨しません|よれ(?:ます|てしま|まし|た|る)|ベタつ(?:きが残|きます|きまし|いた)|試してい(?:ません|ない)|使って(?:いません|いない)|分か(?:りません|らない)|わか(?:りません|らない)|不明|未確認|事実では|本当では|間違い|嘘|ウソ|うそ|信用でき|信じられ|探し|作りたい|とは[、，\s]*[^。！？!?\n]{0,18}(?:ません|ない|ず|かね|難い|がたい|思わ|思え)|とまで|わけでは|わけじゃ|保証[はがも]?\s*(?:ない|ありません))|夜しか使え|夜専用|夜のみ(?:使|使用)",
            full_caution,
        )
    )
    is_builtin_sku_early = (brand.upper(), prod) in {("KINUI", "カームセブン"), ("MAGINA", "センスウェア ホワイトムスク")}

    def _early_unchanged_builtin(idx_e: int) -> bool:
        if canon_builtin_lines is not None:
            return str(lines[idx_e]).strip() in canon_builtin_lines[idx_e]
        return is_builtin_sku_early

    if morning_ban:
        for idx_mb in (1, 2):
            if not _early_unchanged_builtin(idx_mb):
                mb_sc = re.sub(r"朝(?:のメイク前)?(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))", " ", str(lines[idx_mb]))
                if re.search(r"朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中", mb_sc):
                    return False, "禁止・否定・未確認根拠（朝使用NG・夜限定・朝よれ報告）と台詞の使用時間帯が矛盾しています。"
        if not _early_unchanged_builtin(0):
            mb_c1 = re.sub(
                r"(?:朝|メイク前|化粧前)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)",
                " ",
                str(lines[0]),
            )
            if re.search(r"朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中", mb_c1):
                return False, "禁止・否定・未確認根拠（朝使用NG・夜限定）とClip 1の使用時間帯が矛盾しています。"

    night_ban = bool(
        re.search(
            r"(?:夜|寝る前|就寝)[^。！？!?\n]{0,36}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|(?:使う|使用する)ことは?でき|禁止|不可)|朝しか使え|朝専用|朝のみ(?:使|使用)",
            full_caution,
        )
    )
    if night_ban:
        for idx_nb in (1, 2):
            if not _early_unchanged_builtin(idx_nb):
                nb_sc = re.sub(r"夜(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))", " ", str(lines[idx_nb]))
                if re.search(r"夜|毎晩|寝る前|就寝", nb_sc):
                    return False, "禁止・限定根拠（夜使用NG・朝限定）と台詞の使用時間帯が矛盾しています。"
        if not _early_unchanged_builtin(0):
            nb_c1 = re.sub(
                r"(?:夜|寝る前|就寝)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|困)",
                " ",
                str(lines[0]),
            )
            if re.search(r"夜|毎晩|寝る前|就寝", nb_c1):
                return False, "禁止・限定根拠（夜使用NG・朝限定）とClip 1の使用時間帯が矛盾しています。"

    bed_short_ban = bool(
        re.search(r"(?:ベッド|枕元|枕|寝室)[^。！？!?\n]{0,24}(?:短すぎ|短い|届かな|使え(?:ない|ません)|不向き|不便|無理)", full_caution)
    )
    if bed_short_ban:
        for idx_bb in (1, 2):
            if not _early_unchanged_builtin(idx_bb):
                bb_sc = re.sub(r"(?:ベッド|枕元|寝室)(?:には|では|は|周りでは)(?:使わず|使えない|使わない|届かない|短すぎ|短い)", " ", str(lines[idx_bb]))
                if re.search(r"ベッド|枕元|枕|寝室|寝返り", bb_sc):
                    return False, "短距離ケーブル制約（ベッド・枕元では短い）と台詞の利用場面が矛盾しています。"
        if not _early_unchanged_builtin(0):
            bb_c1 = re.sub(
                r"(?:ベッド|枕元|枕|寝室)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|短すぎ|短い|届かな|不向き|不便|無理)",
                " ",
                str(lines[0]),
            )
            if re.search(r"ベッド|枕元|枕|寝室|寝返り", bb_c1):
                return False, "短距離ケーブル制約（ベッド・枕元では短い）とClip 1の利用場面が矛盾しています。"

    thick_case_ban = bool(re.search(r"ケース.{0,18}(?:干渉|届かな|外し|使え(?:ない|ません))", full_caution))
    if thick_case_ban and re.search(
        r"ケース(?:でも|も|のまま|を外さず)(?:使え|大丈夫|挿せ|充電でき|問題な|干渉しな)|ケース.{0,10}(?:当たら|干渉し)(?:ない|ず)",
        joined_ln,
    ):
        return False, "ケース干渉注意根拠に対し台詞が『厚いケースでも使える・干渉しない』と矛盾しています。"

    wo_snip = parse_skillet_water_oil_rules(snip_raw)
    if wo_snip.get("ambiguous") and re.search(r"水なし|油なし|水も油も|お水|(?<!化粧)(?<!香)(?<!防)(?<!撥)水[0-9０-９をがはと]|油(?:大さじ|小さじ|を|と)|蒸し焼き", affirm_ln):
        return False, "調理根拠（水・油）に曖昧・未確認・数量禁止・矛盾が含まれるため調理手順を確定できません。"
    if wo_snip["needs_water"] and re.search(r"水なし(?!では)|水も油も使わず|水いらず", joined_ln):
        return False, "調理根拠（加水必要）に対し台詞が『水なし』と矛盾しています。"
    if wo_snip["water_free"] and re.search(r"(?:お?水|水[0-9０-９./／と]*\s*(?:ml|mL|cc|カップ半|カップ)?)を?(?:加え|入れ|足し)|蒸し焼き", joined_ln):
        return False, "調理根拠（加水不要・水なし）に対し台詞が加水・蒸し焼きを指示しており矛盾しています。"
    if wo_snip["needs_oil"] and re.search(r"油なし(?!では)|水も油も使わず|油をひかず", joined_ln):
        return False, "調理根拠（油必要）に対し台詞が『油なし』と矛盾しています。"
    if wo_snip["oil_free"] and re.search(r"油(?:大さじ|小さじ|[0-9０-９./／]|と[0-9０-９]|杯|半)*を?(?:ひいて|引いて|加え)", joined_ln):
        return False, "調理根拠（油不要）に対し台詞が油の使用を指示しており矛盾しています。"

    # Protected Claim Entailment Table across Clip 2 + Clip 3 (every specific positive claim MUST exist in usable_snip)
    protected_rules: list[tuple[str, str, str]] = [
        (r"メイク前|朝の洗顔|朝用|朝のメイク", r"朝|メイク前|洗顔後|下地|ファンデ|化粧ノリ|化粧のり", "朝・メイク前使用"),
        (r"すぐ(?:に)?ファンデ|待たずに?ファンデ|ファンデに進め", r"(?:すぐ|待たず|待ち時間なし|そのまま)[^。、！？!?\n]{0,16}ファンデ", "待ち時間なしでファンデへ進める速さ"),
        (r"すぐ(?:に)?(?:下地|次|メイク|重ね|塗れ|進め)|待たずに?(?:下地|次|メイク)", r"すぐ|待たず|待ち時間なし|乾き待ち|スッと|すっと", "待ち時間なし・すぐ次工程へ進める速さ"),
        (r"ファンデ", r"ファンデ", "ファンデーションへの使用感"),
        (r"下地", r"下地|メイク前にも邪魔になら", "化粧下地への連携"),
        (r"ベースメイクの邪魔になりにく", r"ファンデ|下地|ベースメイク|化粧ノリ|化粧のり", "ベースメイクとの相性"),
        (r"化粧ノリ|化粧のり", r"化粧ノリ|化粧のり", "化粧ノリ"),
        (r"肌が(?:ベタつ|べたつ|ペタつ)", r"肌", "肌のベタつきにくさ"),
        (r"汚れ|黒ずみ|角質|くすみ", r"汚れ|黒ずみ|角質|くすみ", "汚れ・角質ケア"),
        (r"ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと", r"ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと", "ベタつきにくさ"),
        (r"よれにく|よれない|よれず|ヨレにく|ヨレない|ヨレず|崩れにく", r"よれにく|よれない|よれず|ヨレにく|ヨレない|ヨレず|崩れにく|(?:ノリ|のり)が良", "よれにくさ"),
        (r"ピンセット", r"ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)", "ピンセット仕様"),
        (r"ひと拭き|拭き取", r"ひと拭き|拭き取(?:り|っ|る|れ)|拭(?:き(?:ます|ました)|いて|くと|けば|ける)", "拭き取り動作"),
        (r"スパチュラ", r"スパチュラ(?:で|付き|付属|を?使(?:っ|い|う))", "スパチュラ付属"),
        (r"白いバーム", r"白い?(?:固形)?バーム|白色", "白いバーム外観"),
        (r"濡れた手", r"濡れた手", "濡れた手対応"),
        (r"ポンプを押", r"ポンプ|プッシュ|押す|押せ", "ポンプ操作"),
        (r"片手で", r"片手", "片手操作"),
        (r"指の間", r"指の間", "指の間への広がり"),
        (r"白い泡", r"白い泡", "白い泡特徴"),
        (r"泡切れ", r"泡切れ", "泡切れの良さ"),
        (r"泡立て", r"泡", "泡特徴"),
        (r"無香料|無臭|においが気になりにく|におわな|香り控えめ", r"無香料|無臭|(?:匂い|におい|香り)[がもは]?(?:ない|なく|なし|気になら|控えめ)|におわな", "無香料・低臭"),
        (r"ふわっと香|つけすぎになりにく|つけすぎない", r"ふわっと|控えめ|強すぎな|つけすぎ|練り香水|バーム", "香りの広がり方"),
        (r"パリパリ|パリッと", r"パリパリ|パリッと", "皮の食感"),
        (r"ジューシー|肉汁", r"ジューシー|肉汁", "ジューシー食感"),
        (r"電子レンジ|レンジで|レンジにも", r"レンジ", "電子レンジ対応"),
        (r"温めるだけ", r"温めるだけ|チンするだけ", "レンジ温め完結"),
        (r"解凍", r"解凍", "解凍手順"),
        (r"お皿に出す|お皿へ出す", AFF_THAW_PLATE_ACTION_RE.pattern, "お皿への盛り付け手順"),
        (r"切り分け", AFF_THAW_SLICE_ACTION_RE.pattern, "切り分け手順"),
        (r"デスク", r"デスク|机", "デスク使用"),
        (r"冷蔵庫で", r"冷蔵庫", "冷蔵庫解凍"),
        (r"冷蔵室で", r"冷蔵室", "冷蔵室解凍"),
        (r"常温で", r"常温", "常温解凍"),
        (r"室温で", r"室温", "室温解凍"),
        (r"自然解凍で", r"自然解凍", "自然解凍"),
        (r"食洗機", r"食洗機", "食洗機対応"),
        (r"入る高さ", r"高さ", "食洗機に入る高さ"),
        (r"洗いやす", r"洗いやす", "洗いやすさ"),
        (r"握りやす", r"握りやす", "握りやすさ"),
        (r"指が[3三]本", r"指が[3三]本入(?:っ|る|り)", "指3本の持ち手"),
        (r"お弁当", r"弁当", "お弁当用途"),
        (r"一口サイズ", r"一口", "一口サイズ"),
        (r"折りたたみ端子", AFF_FOLDING_CONN_NP_RE.pattern, "折りたたみ端子構造"),
        (r"コードが垂れな|端子が本体に付い|直挿し", AFF_DIRECT_PLUG_ACTION_RE.pattern, "直挿し給電構造"),
        (r"寝返り|ベッドで動かして|寝室用", r"ベッド|枕|寝返り|寝室", "寝室・枕元用途"),
        (r"余裕が残る", AFF_CABLE_SLACK_PRED_RE.pattern, "コードの余裕・張らなさ"),
        (r"編み込み", r"編み込み|メッシュ編", "編み込み素材"),
        (r"ナイロン", r"ナイロン", "ナイロン素材"),
        (r"シリコン", r"シリコン", "シリコン素材"),
        (r"断線しにく", r"断線しにく", "断線しにくさ"),
        (r"洗濯機", r"洗濯機", "洗濯機対応"),
        (r"シワになりにく", r"シワになりにく", "防シワ特徴"),
        (r"透けにく", r"透けにく", "透けにくさ"),
        (r"毛玉", r"毛玉", "毛玉ケア"),
        (r"くもり止め|曇り対策", r"くもり|曇り", "曇り対策"),
        (r"自立", r"自立", "自立構造"),
        (r"飲み頃の温度|保温|保冷", r"保温|保冷", "保温・保冷"),
        (r"結露", r"結露", "結露しにくさ"),
        (r"溶かしやす|溶けやす|ダマにな", r"溶けやす|ダマにな", "溶けやすさ"),
        (r"小粒", r"小粒", "小粒仕様"),
        (r"急速充電|高速充電", r"急速充電|高速充電", "急速充電性能"),
        (r"フル充電", r"フル充電", "フル充電回数"),
        (r"大容量", r"大容量", "大容量仕様"),
        (r"防水|耐水|防滴", r"防水|耐水|防滴", "防水・耐水性能"),
        (r"PSE|認証済|特許取得", r"PSE|認証|特許", "認証・特許仕様"),
        (r"ワイヤレス充電|MagSafe|マグセーフ", r"ワイヤレス充電|MagSafe|マグセーフ", "ワイヤレス充電仕様"),
        (r"日本製|国産", r"日本製|国産", "製造国仕様"),
        (r"オーガニック", r"オーガニック", "オーガニック仕様"),
    ]
    for claim_rx, req_rx, label in protected_rules:
        if re.search(claim_rx, affirm_ln):
            check_target = snip_corr if (is_honest_night_split and label in {"拭き取り動作"}) else usable_snip
            if not re.search(req_rx, check_target):
                return False, f"台詞の主張『{label}』に対応する肯定根拠が evidence_snippets 内に存在しません。"

    if re.search(r"水なし(?!では)|水も油も使わず|水いらず", affirm_ln) and not wo_snip["water_free"]:
        return False, "台詞の『水なし』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"油なし(?!では)|水も油も使わず|油をひかず", affirm_ln) and not wo_snip["oil_free"]:
        return False, "台詞の『油なし』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"(?:お?水|水[0-9０-９./／と]*\s*(?:ml|mL|cc|カップ半|カップ)?)を?(?:加え|入れ|足し)|蒸し焼き", affirm_ln) and not wo_snip["needs_water"]:
        return False, "台詞の『加水・蒸し焼き』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"油(?:大さじ|小さじ|[0-9０-９./／]|と[0-9０-９]|杯|半)*を?(?:ひいて|引いて|加え|と)", affirm_ln) and not wo_snip["needs_oil"]:
        return False, "台詞の『油使用』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"スポイト", affirm_ln) and "スポイト" not in snip_corr:
        return False, "台詞の『スポイト』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"乳白色|白い液", affirm_ln) and not re.search(r"乳白色|白い液|白濁", snip_corr):
        return False, "台詞の『乳白色テクスチャ』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"夜(?:だけ|用|専用)", affirm_ln) and not re.search(r"夜|寝る前|就寝", snip_corr):
        return False, "台詞の『夜用・夜使用』に対応する根拠が evidence_snippets 内に存在しません。"

    has_every_morning_ev = bool(EXPLICIT_EVERY_MORNING_USE_RE.search(usable_snip)) and not bool(NON_DAILY_OR_NON_MORNING_FREQ_RE.search(snip_raw))
    has_daily_ev = bool(EXPLICIT_DAILY_USE_RE.search(usable_snip)) and not bool(NON_DAILY_OR_NON_MORNING_FREQ_RE.search(snip_raw))
    freq_check_parts: list[str] = []
    for idx_f in (1, 2):
        s_f = str(lines[idx_f]).strip()
        if canon_builtin_lines and s_f in canon_builtin_lines[idx_f]:
            continue
        freq_check_parts.append(s_f)
    freq_check_ln = " ".join(freq_check_parts)
    if "毎朝" in freq_check_ln and not has_every_morning_ev:
        return False, "台詞の『毎朝』に対応する対象商品の毎朝使用根拠が evidence_snippets 内に存在しません。"
    if "毎日" in freq_check_ln and not has_daily_ev:
        return False, "台詞の『毎日』に対応する対象商品の毎日使用根拠が evidence_snippets 内に存在しません。"
    if "毎晩" in freq_check_ln and "毎晩" not in usable_snip:
        return False, "台詞の『毎晩』に対応する根拠が evidence_snippets 内に存在しません。"
    if re.search(r"使い続け|続けてる|続いてる", freq_check_ln) and not re.search(r"使い続け|続けて|続けられ|継続|毎日|毎朝|毎晩|ずっと", usable_snip):
        return False, "台詞の継続使用主張に対応する根拠が evidence_snippets 内に存在しません。"

    # Exact Tokenized Numeric, Fraction & Post-Modifier Quantity Set Entailment on Clip 2
    qty_mod_tail = r"(?:半|(?:と|の)?(?:半分|半量)|弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|近く|ちょっと|ちょい|ずつ|(?:を)?[0-9０-９一二三]+回|(?:と|＋|\+)(?:少々|少し)|に満たない|を超えない|まで|より(?:少な|多|控え)|の?[0-9０-９一二三]+倍)"
    qty_num_core = (
        r"[0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+(?:\.[0-9０-９]+)?|"
        r"[0-9０-９]+(?:\s*と\s*|[^\S\r\n]+)[0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+|"
        r"[0-9０-９一二三\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]+(?:\.[0-9０-９]+|\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，₀₁₂₃₄₅₆₇₈₉]+)?"
    )
    qty_token_re = re.compile(
        rf"(?P<spoon>大さじ|小さじ)\s*(?P<snum>{qty_num_core})\s*(?P<scup>杯)?(?P<smod>{qty_mod_tail})?|"
        rf"(?P<pre>約|およそ|最大|最小|最低|上限|下限)?\s*(?P<num>{qty_num_core})\s*(?P<unit>ml|mL|L(?![A-Za-z])|cc|カップ|mg(?![A-Za-z])|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間|秒|分|本|杯|滴|mAh|Wh|W(?![A-Za-z])|円|日間|日(?!の終わり|中|常|頃|本)|ヶ月|か月|カ月|年間|年|[%％]|倍|割)(?P<umod>{qty_mod_tail})?",
        flags=re.I,
    )
    if re.search(r"ベッドで動かして|余裕が残る", affirm_ln) and not _has_bound_bedroom_cable_slack(usable_sents, snip_raw):
        return False, "寝室・ベッドでのコードの余裕に対応する同一場面の肯定根拠が evidence_snippets 内に存在しません。"

    if re.search(r"コードが垂れな|端子が本体に付い|折りたたみ端子", affirm_ln):
        ok_pb_v, is_fold_v = _has_bound_direct_plug_powerbank(usable_sents, snip_raw)
        if not ok_pb_v or ("折りたたみ端子" in affirm_ln and not is_fold_v):
            return False, "直挿し給電端子または折りたたみ端子構造に対応する本体出力根拠が evidence_snippets 内に存在しません。"

    if re.search(r"食洗機|レンジ(?:で(?:そのまま)?温められ|にも使え)|持ち手(?:が握りやす|に指が)", affirm_ln) and _has_non_target_mug_appliance_subject(usable_sents, snip_raw):
        return False, "食洗機・レンジ・お手入れ対象が本体以外（付属品・パーツ等）を含む、または未確認話題が混在しているため受理できません。"

    if re.search(r"机の上や手元で繋ぐ|普段使いで扱いやすい|デスクの手元接続|デスク周りの普段使い", affirm_ln) and not _is_pure_cable_spec_document(snip_raw, allow_short_bed_caveat=is_honest_short_cable_split):
        return False, "ケーブル仕様原文に複数本合計・付属品・未確認話題が含まれているため単一ケーブル訴求を受理できません。"

    if "解凍" in affirm_ln:
        snip_raw_thaw = "。".join(
            ts for ts in _rejoin_incomplete_retraction_sents(snip_sents)
            if "解凍" in ts or "時間" in ts or not (_is_pure_truth_assurance_sentence(ts) or _is_pure_price_cap_only_meta_sentence(ts))
        )
        thaw_time_mentions = re.findall(r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:時間半|時間|分|秒)", snip_raw_thaw)
        if len(thaw_time_mentions) >= 2 or THAW_EXTRA_STEP_OR_COOK_VETO_RE.search(snip_raw_thaw):
            return False, "解凍手順に複数工程・加熱工程・禁止・不要・時間矛盾が含まれるため単一解凍主張を受理できません。"

    if re.search(r"(?:電子レンジ|レンジ)で温めるだけ", affirm_ln):
        if re.search(r"その後|そのあと|次に|続いて|温めた後|加熱後|加熱必須|た後に?|たあと|トースター|オーブン|フライパン|油で揚げ|湯煎|湯せん|ボイル|グリル|ラップを?(?:かけ|し)|袋から出し|自然解凍", snip_raw):
            return False, "レンジ加熱以外の工程・調理条件が含まれるため『温めるだけ』の主張を受理できません。"

    snip_qty_src = _norm_cap_numeric_str(snip_corr if is_honest_short_cable_split else usable_snip)
    snip_qty_set: set[str] = set()
    snip_qty_counts: dict[str, int] = {}

    def _canon_qty_count_key(qm_obj: re.Match[str]) -> str:
        qk = _normalize_qty_token(qm_obj.group(0))
        if qm_obj.group("spoon") and not qm_obj.group("smod") and not (qk.endswith("杯") or qk.endswith("杯半")):
            qk += "杯"
        return qk

    for sqm in qty_token_re.finditer(snip_qty_src):
        q0 = _normalize_qty_token(sqm.group(0))
        snip_qty_set.add(q0)
        if sqm.group("spoon") and not sqm.group("smod"):
            base_sp = re.sub(r"杯$", "", q0)
            snip_qty_set.add(base_sp)
            snip_qty_set.add(base_sp + "杯")
        ck0 = _canon_qty_count_key(sqm)
        snip_qty_counts[ck0] = snip_qty_counts.get(ck0, 0) + 1

    is_builtin_sku = (brand.upper(), prod) in {("KINUI", "カームセブン"), ("MAGINA", "センスウェア ホワイトムスク")}
    if canon_builtin_lines is not None:
        qty_check_indexed = [
            (idx_q, str(lines[idx_q]))
            for idx_q in range(3)
            if str(lines[idx_q]).strip() not in canon_builtin_lines[idx_q]
        ]
    elif is_builtin_sku:
        qty_check_indexed = [(1, str(lines[1]))]
    else:
        qty_check_indexed = [(0, str(lines[0])), (1, str(lines[1])), (2, str(lines[2]))]
    for idx_qi, q_ln_raw in qty_check_indexed:
        q_ln = _norm_cap_numeric_str(q_ln_raw.replace(verified_offer, " ") if (is_sale and verified_offer) else q_ln_raw)
        if _has_malformed_sep_cap(q_ln):
            return False, f"Clip {idx_qi + 1} に桁区切り形式が不正な数値主張が含まれています。"
        q_ln_for_mult = q_ln
        if idx_qi == 2:
            for nm_q in (_norm_cap_numeric_str(formal), formal, _norm_cap_numeric_str(prod), prod):
                if nm_q and nm_q in q_ln_for_mult:
                    q_ln_for_mult = q_ln_for_mult.replace(nm_q, " ", 1)
                    break
        if REPEATED_ACTION_PHRASE_RE.search(q_ln_for_mult):
            return False, f"Clip {idx_qi + 1} に同一動作または対象語の不自然な重複が含まれています。"
        line_q_counts: dict[str, int] = {}
        for qm in qty_token_re.finditer(q_ln):
            if qm.group("spoon"):
                q_tok = _normalize_qty_token(qm.group(0))
                if q_tok not in snip_qty_set:
                    return False, f"台詞の数値主張（{qm.group(0).strip()}）が evidence_snippets 内に存在しません。"
            else:
                num_norm = qm.group("num").translate(str.maketrans("０１２３４５６７８９一二三／．", "0123456789123/."))
                unit_norm = qm.group("unit")
                if not (not qm.group("pre") and not qm.group("umod") and num_norm == "1" and unit_norm in {"枚", "滴", "本"}):
                    q_tok = _normalize_qty_token(qm.group(0))
                    if q_tok not in snip_qty_set:
                        return False, f"台詞の数値主張（{qm.group(0).strip()}）が evidence_snippets 内に存在しません。"
        for qm_m in qty_token_re.finditer(q_ln_for_mult):
            ck_m = _canon_qty_count_key(qm_m)
            line_q_counts[ck_m] = line_q_counts.get(ck_m, 0) + 1
            allow_cnt = snip_qty_counts.get(ck_m, 0)
            if allow_cnt == 0 and ck_m in {"1枚", "1滴", "1本"}:
                allow_cnt = 1
            if line_q_counts[ck_m] > allow_cnt:
                return False, f"Clip {idx_qi + 1} で分量・数量（{qm_m.group(0).strip()}）が根拠原文の出現回数を超えて重複しています。"

    # Thick-case caveat modifier preservation across ALL clips and metadata (do not broaden '極端に厚いケース' to '厚いケース' or 'ケース全般')
    def _verify_thick_case_field(tc_txt: str, tc_lbl: str) -> tuple[bool, str]:
        if re.search(r"ケース.{0,10}(?:当たる|干渉)", tc_txt):
            if "極端に厚い" in snip_raw:
                if not re.search(r"極端に厚い(?:スマホ)?ケース.{0,10}(?:当たる|干渉)", tc_txt):
                    return False, f"{tc_lbl} でケース干渉条件（『極端に厚い』）の限定範囲が省略・拡大されています。"
            elif re.search(r"厚い.{0,8}ケース|ケース.{0,8}厚い", snip_raw):
                if not re.search(r"厚い(?:スマホ)?ケース.{0,10}(?:当たる|干渉)", tc_txt):
                    return False, f"{tc_lbl} でケース干渉条件（『厚いケース』）の限定修飾が省略されています。"
        return True, ""

    for idx_tc in range(3):
        if (canon_builtin_lines is None or str(lines[idx_tc]).strip() not in canon_builtin_lines[idx_tc]) and not is_builtin_sku:
            ok_tc, err_tc = _verify_thick_case_field(str(lines[idx_tc]), f"Clip {idx_tc + 1}")
            if not ok_tc:
                return False, err_tc
    if ep_meta is not None and not is_builtin_sku and canon_builtin_lines is None:
        for mk_tc in ("title", "demand_vs", "scene_summary", "benefit_core"):
            if ep_meta.get(mk_tc):
                ok_mtc, err_mtc = _verify_thick_case_field(str(ep_meta[mk_tc]), f"エピソードメタデータ（{mk_tc}）")
                if not ok_mtc:
                    return False, err_mtc

    # Universal Cross-Domain Anchoring across ALL 3 Clips and ALL 4 Episode Metadata Fields
    dom_ctx_corr = f"{prod} {formal}\n{snip_corr}"
    dom_ctx_raw = f"{prod} {formal}\n{snip_raw}"
    is_mug_ctx = mech_id in {"tableware_mug", "tableware_mug_kitchen"} or bool(re.search(r"マグ|カップ|食器", dom_ctx_corr))
    universal_domain_rules: list[tuple[str, str, str, bool]] = [
        (r"解凍", r"解凍", "解凍", False),
        (r"夜(?:だけ|用|専用)", r"夜|寝る前|就寝", "夜用・夜専用", False),
        (r"ベッド|枕元|寝返り|寝室", r"ベッド|枕|寝返り|寝室", "寝室・ベッド用途", True),
        (r"ピンセット", r"ピンセット", "ピンセット", False),
        (r"スパチュラ", r"スパチュラ", "スパチュラ", False),
        (r"スポイト", r"スポイト", "スポイト", False),
        (r"折りたたみ端子|端子一体型", AFF_FOLDING_CONN_NP_RE.pattern + r"|直挿し|端子.{0,8}内蔵|内蔵.{0,8}端子", "端子一体型", False),
        (r"ファンデ|ベースメイク|下地|メイク前", r"朝|メイク前|洗顔|下地|ファンデ|化粧|メイク|美容液|パッド|バーム|クレンジング|スキンケア", "メイク・スキンケア文脈", False),
        (r"無香料|低臭", r"無香料|無臭|におい|匂い|香り|におわ", "無香料・低臭", False),
        (r"泡立|泡切|白い泡", r"泡", "泡特徴", False),
        (r"食洗機", r"食洗機", "食洗機", False),
        (r"電子レンジ|(?<!ク)レンジ(?!ング)", r"(?<!ク)レンジ(?!ング)", "電子レンジ", False),
    ]

    def _verify_domain_anchoring(dom_txt: str, dom_lbl: str) -> tuple[bool, str]:
        sc_dom = re.sub(r"食洗機や(?:電子)?レンジ(?:に使えるかで|の手間)|持ち手・食洗機・レンジ仕様準拠", " ", dom_txt) if is_mug_ctx else dom_txt
        for d_crx, d_rrx, d_name, use_raw_d in universal_domain_rules:
            if re.search(d_crx, sc_dom):
                if not re.search(d_rrx, dom_ctx_raw if use_raw_d else dom_ctx_corr):
                    return False, f"{dom_lbl} の主張（『{d_name}』）に対応する根拠が evidence_snippets 内に存在しません。"
        return True, ""

    for idx_dm in range(3):
        if (canon_builtin_lines is None or str(lines[idx_dm]).strip() not in canon_builtin_lines[idx_dm]) and not is_builtin_sku:
            ok_dm, err_dm = _verify_domain_anchoring(str(lines[idx_dm]), f"Clip {idx_dm + 1}")
            if not ok_dm:
                return False, err_dm
    if ep_meta is not None and not is_builtin_sku and canon_builtin_lines is None:
        for mk_dm in ("title", "demand_vs", "scene_summary", "benefit_core"):
            if ep_meta.get(mk_dm):
                ok_mdm, err_mdm = _verify_domain_anchoring(str(ep_meta[mk_dm]), f"エピソードメタデータ（{mk_dm}）")
                if not ok_mdm:
                    return False, err_mdm

    # Chilled sweets thaw duration, locus, and single-occurrence completeness across ALL clips and metadata
    has_mandatory_thaw_ev = "解凍" in usable_snip
    m_th_dur = re.search(r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*時間(?:半)?", usable_snip)
    m_th_loc = re.search(r"(冷蔵庫|冷蔵室|常温|室温|自然解凍)で", usable_snip)

    def _verify_thaw_field(th_txt: str, th_lbl: str, allow_meta_hook: bool = False, require_thaw: bool = False) -> tuple[bool, str]:
        for loc_cand in ("冷蔵庫", "冷蔵室", "常温", "室温", "自然解凍"):
            if (loc_cand + "で") in th_txt and loc_cand not in usable_snip:
                return False, f"{th_lbl} の場所条件（{loc_cand}で）が根拠原文と一致しません。"
        if has_mandatory_thaw_ev and re.search(r"解凍(?:せず|しないで|なし|不要|いらず)", th_txt):
            return False, f"{th_lbl} が必須の解凍工程を否定しています。"
        if "解凍" not in th_txt:
            if has_mandatory_thaw_ev and (
                require_thaw or re.search(r"(?:お皿に出す|切り分ける|袋から出す|箱から出す|そのまま食べ(?:る|られる))だけ", th_txt)
            ):
                return False, f"{th_lbl} に必須の解凍工程が欠落しています。"
            return True, ""
        if len(re.findall(r"解凍", th_txt)) > 1:
            return False, f"{th_lbl} に解凍工程の重複記載が含まれています。"
        if allow_meta_hook:
            th_rem = re.sub(r"解凍の?(?:手順|時間|方法|仕方|確認)", " ", th_txt)
            if "解凍" not in th_rem and not re.search(
                r"冷蔵庫|冷蔵室|常温|室温|自然解凍|[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:時間|分|秒)",
                th_txt,
            ):
                return True, ""
        if m_th_dur and _normalize_qty_token(m_th_dur.group(0)) not in _normalize_qty_token(th_txt):
            return False, f"{th_lbl} に解凍時間の指定が根拠原文から欠落しています。"
        if m_th_loc and (m_th_loc.group(1) + "で") not in th_txt:
            return False, f"{th_lbl} に解凍場所（冷蔵庫で／常温で等）の指定が根拠原文から欠落しています。"
        return True, ""

    for idx_th in range(3):
        if (canon_builtin_lines is None or str(lines[idx_th]).strip() not in canon_builtin_lines[idx_th]) and not is_builtin_sku:
            th_s = str(lines[idx_th])
            if idx_th == 2:
                for nm_th3 in (formal, prod):
                    if nm_th3:
                        th_s = th_s.replace(nm_th3, " ")
                if "解凍" in th_s or (has_mandatory_thaw_ev and re.search(r"(?:お皿に出す|切り分ける|そのまま食べ(?:る|られる))だけ", th_s)):
                    return False, "Clip 3（CTA）に追加または省略された解凍手順を含めることはできません。"
            else:
                ok_th, err_th = _verify_thaw_field(
                    th_s,
                    f"Clip {idx_th + 1}",
                    allow_meta_hook=(idx_th == 0),
                    require_thaw=(idx_th == 1 and mech_id == "chilled_sweets_bakery"),
                )
                if not ok_th:
                    return False, err_th
    if ep_meta is not None and not is_builtin_sku and canon_builtin_lines is None:
        for mk_th in ("title", "demand_vs", "scene_summary", "benefit_core"):
            if ep_meta.get(mk_th):
                ok_mth, err_mth = _verify_thaw_field(
                    str(ep_meta[mk_th]),
                    f"エピソードメタデータ（{mk_th}）",
                    allow_meta_hook=(mk_th == "demand_vs"),
                    require_thaw=(mk_th in {"scene_summary", "benefit_core"} and mech_id == "chilled_sweets_bakery"),
                )
                if not ok_mth:
                    return False, err_mth

    # Universal Fail-Closed Ingredient-Quantity Ownership, Action-Ingredient Compatibility & Dimension-Unit Binding across ALL 3 Clips AND ALL 4 Episode Metadata Fields
    allow_oil_pour_eq = bool(re.search(rf"{COOKING_OIL_TOK_PAT}[^。、]*?(?:入れ|加え)", usable_snip))

    def _verify_any_field_entity_qty(txt_eq: str, lbl_eq: str) -> tuple[bool, str]:
        ok_own, err_own = _verify_fail_closed_wo_qty_ownership_core(txt_eq, wo_snip, qty_token_re, mech_id, lbl_eq)
        if not ok_own:
            return False, err_own
        return _verify_cooking_action_polarity_core(txt_eq, wo_snip, allow_oil_pour_eq, lbl_eq, check_polarity=True)

    for idx_eq in range(3):
        if (canon_builtin_lines is None or str(lines[idx_eq]).strip() not in canon_builtin_lines[idx_eq]) and not is_builtin_sku:
            eq_txt_check = str(lines[idx_eq])
            if idx_eq == 2:
                for nm_eq3 in (formal, prod):
                    if nm_eq3 and nm_eq3 in eq_txt_check and not re.search(rf"(?:お?水|油|[:：＝=（(]|は、|を、)\s*{re.escape(nm_eq3)}", eq_txt_check):
                        eq_txt_check = eq_txt_check.replace(nm_eq3, " ", 1)
                        break
            ok_eq, err_eq = _verify_any_field_entity_qty(eq_txt_check, f"Clip {idx_eq + 1}")
            if not ok_eq:
                return False, err_eq
    if ep_meta is not None and not is_builtin_sku and canon_builtin_lines is None:
        for mk_eq in ("title", "demand_vs", "scene_summary", "benefit_core"):
            if ep_meta.get(mk_eq):
                ok_meq, err_meq = _verify_any_field_entity_qty(str(ep_meta[mk_eq]), f"エピソードメタデータ（{mk_eq}）")
                if not ok_meq:
                    return False, err_meq

    # Skillet cooking water & oil 4-axis completeness (target, quantity, action, exact count === 1, zero omission & zero duplication)
    has_active_wo_rule = (not wo_snip.get("ambiguous")) and (
        wo_snip["needs_water"] or wo_snip["water_free"] or wo_snip["needs_oil"] or wo_snip["oil_free"]
    )
    if has_active_wo_rule:
        allow_steam_act = bool(re.search(r"蒸し焼き|蓋|フタ|ふた", snip_corr))
        allow_oil_pour_act = bool(re.search(rf"{COOKING_OIL_TOK_PAT}[^。、]*?(?:入れ|加え)", usable_snip))

        def _verify_mentioned_wo_action_qty_only(txt_q_wo: str, lbl_q_wo: str) -> tuple[bool, str]:
            sc_q_wo = _strip_pure_wo_meta_phrases_core(txt_q_wo, prod, formal)
            for wm_q in re.finditer(r"加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)", sc_q_wo):
                if wo_snip["needs_water"]:
                    if wm_q.group(0) == "加水" and wo_snip["w_word"] != "お水":
                        return False, f"{lbl_q_wo} に必須の水分量（{wo_snip['w_word']}）が欠落しています。"
                    af_w = sc_q_wo[wm_q.end():]
                    pre_w_q = False
                    if wo_snip["w_word"] != "お水":
                        m_wq = re.match(r"\s*(を\s*)?([0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))", af_w)
                        if not m_wq or _normalize_qty_token("水" + m_wq.group(2)) != _normalize_qty_token(wo_snip["w_word"]):
                            return False, f"{lbl_q_wo} の水分量が根拠原文（{wo_snip['w_word']}）と一致しません。"
                        pre_w_q = bool(m_wq.group(1))
                        af_wq = af_w[m_wq.end():]
                    else:
                        if re.match(r"\s*(?:を\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])", af_w):
                            return False, f"{lbl_q_wo} に根拠原文にない水分量が指定されています。"
                        af_wq = af_w
                    if wm_q.group(0) == "加水":
                        if not re.match(r"^\s*して", af_wq):
                            return False, f"{lbl_q_wo} の加水動作が不適切です。"
                    elif pre_w_q:
                        if not re.match(r"^\s*(?:加え|入れ|足し|注い|注ぎ)(?:て|てる|ている|る|ます)", af_wq):
                            return False, f"{lbl_q_wo} の水に対する調理動作が根拠原文と一致しません。"
                    elif not (
                        re.match(r"^\s*を?(?:加え|入れ|足し|注い|注ぎ)(?:て|てる|ている|る|ます)", af_wq)
                        or (allow_steam_act and re.match(r"^\s*で蒸し焼き", af_wq))
                    ):
                        return False, f"{lbl_q_wo} の水に対する調理動作が根拠原文と一致しません。"
                elif wo_snip["water_free"]:
                    if not re.search(r"水なし(?!では)|水も油も使わず|水を?(?:入れず|使わず|加えず)|加水不要", sc_q_wo):
                        return False, f"{lbl_q_wo} の水に関する記載が『水なし（加水不要）』根拠と一致しません。"
                else:
                    return False, f"{lbl_q_wo} に根拠原文にない水の言及が含まれています。"
            for om_q in re.finditer(r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油", sc_q_wo):
                if wo_snip["needs_oil"]:
                    af_o = sc_q_wo[om_q.end():]
                    pre_o_q = False
                    if wo_snip["o_word"] != "油":
                        m_oq = re.match(
                            r"\s*(を\s*)?((?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?|[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))",
                            af_o,
                        )
                        if not m_oq:
                            return False, f"{lbl_q_wo} に必須の油分量（{wo_snip['o_word']}）が欠落しています。"
                        got_o_q = _normalize_qty_token("油" + m_oq.group(2))
                        if re.search(r"大さじ|小さじ", got_o_q) and not (got_o_q.endswith("杯") or got_o_q.endswith("杯半")):
                            got_o_q += "杯"
                        if got_o_q != _normalize_qty_token(wo_snip["o_word"]):
                            return False, f"{lbl_q_wo} の油分量が根拠原文（{wo_snip['o_word']}）と一致しません。"
                        pre_o_q = bool(m_oq.group(1))
                        af_oq = af_o[m_oq.end():]
                    else:
                        if re.match(r"\s*(?:を\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])", af_o):
                            return False, f"{lbl_q_wo} に根拠原文にない油分量が指定されています。"
                        af_oq = af_o
                    if pre_o_q:
                        ok_o_act = (
                            re.match(r"^\s*(?:ひい|引い)(?:て|てる|ている)|^\s*(?:ひく|引く)", af_oq)
                            or (allow_oil_pour_act and re.match(r"^\s*(?:入れ|加え)(?:て|てる|ている|る|ます)", af_oq))
                        )
                    else:
                        ok_o_act = (
                            re.match(r"^\s*を?(?:ひい|引い)(?:て|てる|ている)|^\s*を?(?:ひく|引く)", af_oq)
                            or (wo_snip["needs_water"] and re.match(r"^\s*と\s*(?:お?水|水[0-9０-９])", af_oq))
                            or (allow_oil_pour_act and re.match(r"^\s*を?(?:入れ|加え)(?:て|てる|ている|る|ます)", af_oq))
                        )
                    if not ok_o_act:
                        return False, f"{lbl_q_wo} の油に対する調理動作が根拠原文と一致しません。"
                elif wo_snip["oil_free"]:
                    if not re.search(r"油なし(?!では)|水も油も使わず|油を?(?:ひかずに?|引かずに?|使わず)|油不要", sc_q_wo):
                        return False, f"{lbl_q_wo} の油に関する記載が『油なし（油不要）』根拠と一致しません。"
                else:
                    return False, f"{lbl_q_wo} に根拠原文にない油の言及が含まれています。"
            return True, ""

        def _verify_cooking_wo_completeness(txt_cook: str, lbl_cook: str) -> tuple[bool, str]:
            return _verify_cooking_wo_completeness_core(txt_cook, lbl_cook, wo_snip, allow_steam_act, allow_oil_pour_act)

        if (canon_builtin_lines is None or str(lines[0]).strip() not in canon_builtin_lines[0]) and not is_builtin_sku:
            c1_wo_s = str(lines[0]).strip()
            if len(re.findall(r"加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)", c1_wo_s)) > 1 or len(re.findall(r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油", c1_wo_s)) > 1:
                return False, "Clip 1 に水または油の重複記載が含まれています。"
            c1_wo_rem = _strip_pure_wo_meta_phrases_core(c1_wo_s, prod, formal)
            if WO_OR_FRY_PROC_MENTION_RE.search(c1_wo_rem):
                c1_wo_sents = [x.strip() for x in re.findall(r"[^。！？!?]+[。！？!?]*", c1_wo_s) if x.strip()]
                c1_proc_sents = [ch for ch in c1_wo_sents if WO_OR_FRY_PROC_MENTION_RE.search(_strip_pure_wo_meta_phrases_core(ch, prod, formal))]
                is_pure_habit_question = bool(c1_proc_sents) and all(
                    bool(re.search(r"(?:加え|入れ|足し|注い|ひい|引い)(?:てる|ている|てますか)[?？\s]*$", ch))
                    and not re.search(r"^(?:これ|この|本品)[はがも]", ch)
                    and not re.search(r"だけ|のみ", ch)
                    for ch in c1_proc_sents
                )
                if not is_pure_habit_question:
                    ok_cw1, err_cw1 = _verify_cooking_wo_completeness(c1_wo_s, "Clip 1")
                    if not ok_cw1:
                        return False, err_cw1
                else:
                    ok_qw1, err_qw1 = _verify_mentioned_wo_action_qty_only(c1_wo_s, "Clip 1")
                    if not ok_qw1:
                        return False, err_qw1
        if (canon_builtin_lines is None or str(lines[1]).strip() not in canon_builtin_lines[1]) and not is_builtin_sku:
            ok_cw2, err_cw2 = _verify_cooking_wo_completeness(str(lines[1]), "Clip 2")
            if not ok_cw2:
                return False, err_cw2
        if (canon_builtin_lines is None or str(lines[2]).strip() not in canon_builtin_lines[2]) and not is_builtin_sku:
            c3_wo_sc = str(lines[2])
            for nm_c3 in (formal, prod):
                if nm_c3:
                    c3_wo_sc = c3_wo_sc.replace(nm_c3, " ")
            if WO_OR_FRY_PROC_MENTION_RE.search(c3_wo_sc):
                return False, "Clip 3（CTA）に追加または省略された調理指示を含めることはできません。"
        if ep_meta is not None and not is_builtin_sku and canon_builtin_lines is None:
            for mk_hd in ("title", "demand_vs"):
                mv_hd = str(ep_meta.get(mk_hd) or "")
                wh_hd = len(re.findall(r"加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)", mv_hd))
                oh_hd = len(re.findall(r"(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油", mv_hd))
                if wh_hd > 1 or oh_hd > 1:
                    return False, f"エピソードメタデータ（{mk_hd}）に水または油の重複記載が含まれています。"
                mv_wo_rem = _strip_pure_wo_meta_phrases_core(mv_hd, prod, formal)
                if WO_OR_FRY_PROC_MENTION_RE.search(mv_wo_rem):
                    ok_mhd, err_mhd = _verify_cooking_wo_completeness(mv_hd, f"エピソードメタデータ（{mk_hd}）")
                    if not ok_mhd:
                        return False, err_mhd
            for mk_cw in ("benefit_core", "scene_summary"):
                if ep_meta.get(mk_cw):
                    ok_mcw, err_mcw = _verify_cooking_wo_completeness(str(ep_meta[mk_cw]), f"エピソードメタデータ（{mk_cw}）")
                    if not ok_mcw:
                        return False, err_mcw

    # Extract non-packaging functional claim tokens from Clip 2 and verify >= 50% match against snippets
    claim_src = str(lines[1])
    for ignore_w in (prod, brand):
        for part in re.split(r"[\s　/／・]+", ignore_w or ""):
            if len(part) >= 2 and not LONGEST_UNIT_QTY_RE.fullmatch(part):
                claim_src = claim_src.replace(part, " ")

    raw_tokens = re.findall(
        r"(?:大さじ|小さじ)\s*(?:[0-9０-９]+\s*と\s*[0-9０-９]+\s*[/／]\s*[0-9０-９]+|[0-9０-９一二三]+(?:\.[0-9０-９]+|\s*[/／]\s*[0-9０-９]+)?)\s*(?:杯半|杯)?|"
        r"(?:[0-9０-９]+\s*と\s*[0-9０-９]+\s*[/／]\s*[0-9０-９]+|[0-9０-９]+(?:\.[0-9０-９]+|\s*[/／]\s*[0-9０-９]+)?)\s*(?:ml|mL|cc|カップ半|カップ|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間半|時間|秒|分|本|杯半|杯)|"
        r"ピンセット|ひと拭き|ベタつか|べたつか|ペタつか|ベタつきにく|よれにく|よれない|下地|ファンデ|洗顔|"
        r"スポイト|乳白色|無香料|におわ|におい|ふわっと|練り香水|丸缶|スパチュラ|濡れた手|白い泡|泡切れ|"
        r"とろっ|なじんだ|もっちり|しっとり|ピリピリ|ツンと|つけすぎ|飛び散り|"
        r"水も油も使わず|油をひかず|水なし|油なし|お水|油をひいて|油と|蒸し焼き|電子レンジ|レンジ|お弁当|一口サイズ|解凍|食洗機|"
        r"折りたたみ|端子|コード|寝返り|ベッド|枕元|編み込み|シリコン|ナイロン|断線しにく|"
        r"洗濯機|シワ|透けにく|毛玉|くもり|曇り|自立|保温|保冷|結露|溶かし|溶け|小粒|飲みやす|なめらか|濃厚|"
        r"[一-龠]{2,6}|[ァ-ヶー]{2,8}",
        claim_src,
    )
    cand_tokens = [
        t.strip() for t in raw_tokens
        if len(t.strip()) >= 2 and t.strip() not in GENERIC_CLAIM_STOP_TOKENS
    ]
    if not cand_tokens:
        return False, "Clip 2の台詞に具体的な使用特徴・ベネフィット主張が含まれていません（箱の色や容器外観のみでは登録できません）。"

    target_for_tokens = snip_corr if (is_honest_night_split or is_honest_short_cable_split) else usable_snip
    norm_snip = _normalize_qty_token(target_for_tokens)

    def _tok_backed(tk: str) -> bool:
        nt = _normalize_qty_token(tk)
        if nt in snip_qty_set:
            return True
        if not re.search(r"[0-9]", nt) and nt in norm_snip:
            return True
        for syn_re in CLAIM_SYNONYM_GROUPS:
            if syn_re.search(tk) and syn_re.search(target_for_tokens):
                return True
        return False

    matched = [tk for tk in cand_tokens if _tok_backed(tk)]
    if not matched or (len(matched) / len(cand_tokens)) < 0.5:
        return False, f"台詞の主張（{', '.join(cand_tokens[:5])}）に対し evidence_snippets の裏付けが不足しています。"

    # Universal 100% Per-Token & Per-Sentence Allowlist Entailment across Clip 1, Clip 2, Clip 3 (CTA), and Episode Metadata
    is_short_cable_ev = bool(re.search(r"[1-6]0\s*(?:cm|センチ)|0\.[1-6]\s*(?:m|メートル)", snip_corr, re.I))
    has_slack_ev = _has_bound_bedroom_cable_slack(usable_sents, snip_raw)
    ok_pb_ev, _ = _has_bound_direct_plug_powerbank(usable_sents, snip_raw)
    norm_snip_corr = _normalize_qty_token(snip_corr)

    def _pre_scrub_structural(txt: str) -> str:
        out = str(txt or "")
        if is_sale and verified_offer:
            out = out.replace(verified_offer, " ").replace(verified_offer[:18], " ").replace(verified_offer[:16], " ")
            out = out.replace("確定特典・セール決着編", " ").replace("今チェック", "チェック")
        out = SAFE_STRUCTURAL_COMPOUNDS_RE.sub(" ", out)
        if has_slack_ev:
            out = out.replace("余裕が残る", " ").replace("たるみの余裕が残る", " ").replace("引っ張られ", " ")
        if ok_pb_ev:
            out = out.replace("コード無しで", " ").replace("挿すだけで", " ")
        if is_honest_thick_case_caveat and "干渉" in snip_corr:
            out = out.replace("ケースは当たる", "ケース ").replace("厚いと当たる", "厚い ")
        if is_short_cable_ev:
            out = out.replace("確認せず買うと", " ").replace("ベッド周りでは届かない", " ").replace("手元で余らず", " ")
        if has_every_morning_ev:
            out = out.replace("毎朝助かっ", " ").replace("毎朝", " ")
        if has_daily_ev:
            out = out.replace("毎日出番", " ").replace("毎日", " ")
        for w in (formal, prod, brand):
            for pt in re.split(r"[\s　/／・()（）]+", w or ""):
                if len(pt) >= 2 and not LONGEST_UNIT_QTY_RE.fullmatch(pt):
                    out = out.replace(pt, " ")
        return out

    def _pure_tok_backed(tk: str, use_corr: bool = False, allow_cat: bool = False) -> bool:
        nt = _normalize_qty_token(tk)
        if nt in snip_qty_set:
            return True
        src_txt = snip_corr if use_corr else target_for_tokens
        src_norm = norm_snip_corr if use_corr else norm_snip
        if re.search(r"[0-9]", nt):
            return nt in src_norm
        if tk in src_txt or nt in src_norm:
            return True
        if allow_cat and cat_label and tk in cat_label:
            return True
        return any(syn_re.search(tk) and syn_re.search(src_txt) for syn_re in CLAIM_SYNONYM_GROUPS)

    def _line_is_unchanged_builtin(idx_l: int) -> bool:
        if canon_builtin_lines is not None:
            return str(lines[idx_l]).strip() in canon_builtin_lines[idx_l]
        return is_builtin_sku

    if not _line_is_unchanged_builtin(2):
        if not CTA_CART_CUE_RE.search(str(lines[2])):
            return False, "Clip 3（CTA）には確認済み商品への購入導線（左下・カート・詳細チェック等）のみを記載してください。"
        c3_body = str(lines[2]).replace(verified_offer, "") if (is_sale and verified_offer) else str(lines[2])
        c3_sents = [x.strip() for x in re.split(r"[。！？!?]+", c3_body) if x.strip()]
        if len(c3_sents) != 1:
            return False, "Clip 3（CTA）は商品提示と購入先誘導の1文のみで構成してください（未確認の追加文は記載できません）。"
        if not is_sale:
            c3_name_parts = [pt for w in (formal, prod, brand) for pt in re.split(r"[\s　/／・()（）]+", w or "") if len(pt) >= 2]
            if c3_name_parts and not any(pt in str(lines[2]) for pt in c3_name_parts):
                return False, "Clip 3（CTA）に対象商品名が含まれていません。"

    for idx_ob in range(3):
        if not _line_is_unchanged_builtin(idx_ob):
            if SPACED_KANA_OBFUSC_RE.search(str(lines[idx_ob])):
                return False, f"Clip {idx_ob + 1} に不自然な1文字分割かな表記が含まれています。"
            if BAD_ROLE_INVERSION_RE.search(str(lines[idx_ob])):
                return False, f"Clip {idx_ob + 1} に根拠原文の主語・対象・道具関係を反転させた表現が含まれています。"
            if idx_ob in (1, 2) and AFFIRM_INTERROGATIVE_RE.search(str(lines[idx_ob])):
                return False, f"Clip {idx_ob + 1}（実証・CTA）に疑問形（？・〜ですか等）は使用できません。"

    if not _line_is_unchanged_builtin(0) and not is_honest_night_split:
        if re.search(r"(?:これ|この商品|この[一-龠ァ-ヶー]{1,12}|本品)[はがも][^。！？!?]{0,18}(?:でき(?:ない|ません)|使え(?:ない|ません)|壊れ|こわれ|付いて(?:ない|いない)|ついて(?:ない|いない)|不良|欠陥)", str(lines[0])):
            return False, "Clip 1 に根拠と矛盾する商品機能否定・欠陥主張が含まれています。"

    # Clause-level Polarity, Un-Negated Defect Ban, and General Negation-Anchor Verification on Clip 2 & Clip 3
    for idx_pol in (1, 2):
        if _line_is_unchanged_builtin(idx_pol):
            continue
        ln_pol = str(lines[idx_pol]).replace(verified_offer, "") if (is_sale and verified_offer) else str(lines[idx_pol])
        for cl_pol in [x.strip() for x in re.split(r"[。！？!?、，]+", ln_pol) if x.strip()]:
            if is_honest_night_split and re.search(r"朝は(?:避け|使えない)", cl_pol):
                continue
            if is_honest_night_split and "ベタつきが残" in snip_raw and "ベタつきが残るから" in cl_pol:
                continue
            if is_honest_short_cable_split and re.search(r"ベッドには使わず", cl_pol):
                continue
            if UNNEGATED_DEFECT_PRED_RE.search(cl_pol):
                return False, f"Clip {idx_pol + 1} に根拠と矛盾する欠陥・不具合主張（『{cl_pol}』）が含まれています。"
            if SPOKEN_INABILITY_OR_ABSENCE_RE.search(cl_pol) or PROHIBITION_SENT_RE.search(cl_pol):
                return False, f"Clip {idx_pol + 1} に根拠と矛盾する機能否定・非対応主張（『{cl_pol}』）が含まれています。"
            neg_scrub = cl_pol
            if wo_snip["water_free"]:
                neg_scrub = re.sub(r"水も油も使わず|水なし|水を?入れず|水を?使わず", " ", neg_scrub)
            if wo_snip["oil_free"]:
                neg_scrub = re.sub(r"水も油も使わず|油なし|油を?ひかずに?|油を?引かずに?|油を?使わず", " ", neg_scrub)
            if ok_pb_ev:
                neg_scrub = re.sub(r"コードが垂れない|コード無しで", " ", neg_scrub)
            if has_slack_ev:
                neg_scrub = re.sub(r"張らない|引っ張られない", " ", neg_scrub)
            if re.search(r"ベタつか|べたつか|ペタつか|さらっと|サラッと", usable_snip):
                neg_scrub = re.sub(r"(?:ベタ|べた|ペタ)つか(?:ない|ず)", " ", neg_scrub)
            if re.search(r"よれにく|よれない|よれず|ヨレ|崩れにく|(?:ノリ|のり)が良", usable_snip):
                neg_scrub = re.sub(r"(?:よれ|ヨレ|崩れ)(?:ない|ず)", " ", neg_scrub)
            if re.search(r"ダマにな|溶け", usable_snip):
                neg_scrub = re.sub(r"ダマになら(?:ない|ず)", " ", neg_scrub)
            if re.search(r"無香料|無臭|におい|匂い", usable_snip):
                neg_scrub = re.sub(r"におわ(?:ない|ず)|においが気になら(?:ない|ず)", " ", neg_scrub)
            if re.search(r"ふわっと|控えめ|強すぎな|つけすぎ|練り香水|バーム", usable_snip):
                neg_scrub = re.sub(r"つけすぎ(?:ない|ず)", " ", neg_scrub)
            if re.search(r"小さいバッグ|コンパクト|軽量|軽くて|持ち運び|シリコン|絡まら", snip_corr):
                neg_scrub = re.sub(r"かさばら(?:ない|ず)|絡まら(?:ない|ず)", " ", neg_scrub)
            if "ピンセット" in usable_snip:
                neg_scrub = re.sub(r"指先で触れずに?", " ", neg_scrub)
            if is_honest_short_cable_split:
                neg_scrub = re.sub(r"手元で余らず", " ", neg_scrub)
            for exact_neg in ("結露しない", "断線しない", "漏れない", "焦げない", "くっつかない", "ピリピリせず", "ツンとせず", "飛び散らず"):
                if exact_neg in usable_snip:
                    neg_scrub = neg_scrub.replace(exact_neg, " ")
            neg_scrub = re.sub(r"迷わず|迷わない|気兼ねなく", " ", neg_scrub)
            if AFFIRM_CLIP_NEG_MORPH_RE.search(neg_scrub):
                return False, f"Clip {idx_pol + 1} に根拠原文で裏付けられない否定表現（『{cl_pol}』）が含まれています。"

    if not _line_is_unchanged_builtin(1):
        c2_sents = [x.strip() for x in re.split(r"[。！？!?]+", str(lines[1])) if x.strip()]
        if not c2_sents:
            return False, "Clip 2の台詞が空です。"
        c2_bare_stops = {"これ", "仕様", "普段", "普段使", "生活", "使", "扱", "商品", "本体", "専用", "自分", "私"}
        for c2s in c2_sents:
            sc_c2s = _pre_scrub_structural(c2s)
            s_toks = [t for t in PURE_CONTENT_TOK_RE.findall(sc_c2s) if t not in c2_bare_stops]
            if not any(_pure_tok_backed(t, use_corr=(is_honest_night_split or is_honest_short_cable_split), allow_cat=False) for t in s_toks):
                if not ((has_slack_ev and "余裕が残る" in c2s) or (has_every_morning_ev and "毎朝" in c2s)):
                    return False, f"Clip 2の文『{c2s}』に根拠原文で裏付けられた商品特徴が含まれていません。"

    clip_allow_specs = (
        (0, HOOK_STRUCTURAL_ALLOW_TOKENS, True, True),
        (1, PROOF_STRUCTURAL_ALLOW_TOKENS, (is_honest_night_split or is_honest_short_cable_split), False),
        (2, CTA_STRUCTURAL_ALLOW_TOKENS, True, True),
    )
    for idx_c, allow_set, use_corr_flag, allow_cat_flag in clip_allow_specs:
        if _line_is_unchanged_builtin(idx_c):
            continue
        sc_ln = _pre_scrub_structural(str(lines[idx_c]))
        for tk in PURE_CONTENT_TOK_RE.findall(sc_ln):
            if tk not in allow_set and not _pure_tok_backed(tk, use_corr=use_corr_flag, allow_cat=allow_cat_flag):
                return False, f"Clip {idx_c + 1} に根拠原文で確認できない主張語（『{tk}』）が含まれています。"

    def _scrub_for_hira_check(txt: str) -> str:
        out = str(txt or "")
        if is_sale and verified_offer:
            out = out.replace(verified_offer, " ").replace(verified_offer[:18], " ").replace(verified_offer[:16], " ")
            out = out.replace("確定特典・セール決着編", " ")
        for w in (formal, prod, brand):
            for pt in re.split(r"[\s　/／・()（）]+", w or ""):
                if len(pt) >= 2:
                    out = out.replace(pt, " ")
        out = out.replace("迷わず", " ").replace("迷わない", " ").replace("気兼ねなく", " ")
        if wo_snip["water_free"]:
            out = out.replace("水も油も使わず", " ").replace("なしでお", " ").replace("なしで", " ")
        if wo_snip["oil_free"]:
            out = out.replace("油をひかずに", " ").replace("油をひかず", " ").replace("なしで", " ")
        if ok_pb_ev:
            out = out.replace("コードが垂れない", " ")
        if re.search(r"ベタつか|べたつか|ペタつか|さらっと|サラッと", usable_snip):
            out = out.replace("つかずすぐ", " ").replace("つかず", " ").replace("つかない", " ").replace("べたつかない", " ")
        if re.search(r"よれにく|よれない|よれず|ヨレ|崩れにく|(?:ノリ|のり)が良", usable_snip):
            out = out.replace("よれない", " ")
        if re.search(r"小さいバッグ|コンパクト|軽量|軽くて|持ち運び|シリコン|絡まら", snip_corr):
            out = out.replace("でかさばらないから", " ").replace("かさばらない", " ").replace("絡まらず", " ")
        if "ピンセット" in usable_snip:
            out = out.replace("触れずに", " ")
        if is_honest_thick_case_caveat and "干渉" in snip_corr:
            out = out.replace("は当たることもある", " ")
        return out

    hira_clip_specs = (
        (0, HOOK_HIRA_ALLOW_RUNS, snip_corr),
        (1, PROOF_HIRA_ALLOW_RUNS, snip_corr if (is_honest_night_split or is_honest_short_cable_split) else usable_snip),
        (2, CTA_HIRA_ALLOW_RUNS, usable_snip),
    )
    for idx_h, h_allow_set, h_src_txt in hira_clip_specs:
        if _line_is_unchanged_builtin(idx_h):
            continue
        for h_run in HIRA_RUN_RE.findall(_scrub_for_hira_check(str(lines[idx_h]))):
            if h_run not in h_allow_set and h_run not in h_src_txt:
                return False, f"Clip {idx_h + 1} に根拠原文で確認できないひらがな主張（『{h_run}』）が含まれています。"

    # Syntactic Case-Particle & Same-Sentence Predicate Role-Binding Entailment (Blocks same-vocabulary subject/object/instrument/quantity swaps)
    _, is_fold_ev_np = _has_bound_direct_plug_powerbank(usable_sents, snip_raw)

    def _norm_np_str(s_np: str) -> str:
        return re.sub(r"\s+", "", str(s_np or "").translate(str.maketrans("０１２３４５６７８９／．", "0123456789/.")))

    def _scrub_verified_intact_clauses(txt_np: str, is_cta_np: bool = False, is_meta_np: bool = False) -> str:
        out_np = str(txt_np or "")
        if is_cta_np:
            out_np = CTA_VALUE_CUE_RE.sub(" ", out_np)
        if is_sale and verified_offer:
            out_np = out_np.replace(verified_offer, " ").replace(verified_offer[:18], " ").replace(verified_offer[:16], " ")
            out_np = out_np.replace("確定特典・セール決着編", " ")
        if is_fold_ev_np:
            out_np = out_np.replace("折りたたみ端子が本体に付いてる", " ")
        if ok_pb_ev:
            out_np = (
                out_np.replace("端子が本体に付いてる", " ")
                .replace("挿すだけでコードが垂れない", " ")
                .replace("充電中もコードが垂れず片手でスマホを持てる", " ")
                .replace("コード無しで片手充電できる", " ")
            )
        if has_slack_ev:
            out_np = (
                out_np.replace("ベッドで動かしても余裕が残る", " ")
                .replace("ベッドの上でスマホを動かしてもたるみの余裕が残る", " ")
                .replace("枕元でもコードが引っ張られない", " ")
            )
            out_np = re.sub(r"長さが[0-9０-９]+(?:\.[0-9０-９]+)?(?:メートル|m|センチ|cm)ある", " ", out_np)
        if not wo_snip.get("ambiguous"):
            if wo_snip["water_free"] and wo_snip["oil_free"]:
                out_np = out_np.replace("水も油も使わず", " ")
            if wo_snip["oil_free"]:
                out_np = out_np.replace("油をひかずに", " ").replace("油なしで", " ")
            if wo_snip["water_free"]:
                out_np = out_np.replace("水なしで", " ")
            if wo_snip["needs_oil"]:
                ow_np = wo_snip["o_word"]
                out_np = out_np.replace(f"{ow_np}をひいて", " ").replace(f"{ow_np}と", " ")
            if wo_snip["needs_water"]:
                ww_np = wo_snip["w_word"]
                out_np = out_np.replace(f"{ww_np}を加えて", " ").replace(f"{ww_np}で蒸し焼き", " ")
            if (mech_id == "skillet_steam_food" or re.search(r"焼く|焼け|焼き", snip_corr)) and (
                wo_snip["water_free"] or wo_snip["oil_free"] or wo_snip["needs_water"] or wo_snip["needs_oil"]
            ):
                out_np = out_np.replace("フライパンに並べて焼く", " ").replace("フライパンへ並べて焼く", " ").replace("フライパンに", " ")
        if "パリパリ" in usable_snip and "ジューシー" in usable_snip:
            out_np = out_np.replace("皮パリパリで中ジューシー", " ")
        if not morning_ban and re.search(r"メイク前|朝の洗顔|下地", usable_snip):
            out_np = (
                out_np.replace("メイク前に1枚でひと拭きすると", "1枚でひと拭きすると")
                .replace("メイク前に使っても", " ")
                .replace("メイク前でも", " ")
                .replace("メイク前に使って", " ")
                .replace("ベースメイクへ進みやすい", " ")
                .replace("スムーズに次のベースメイクへ進める", " ")
            )
        if is_honest_night_split:
            out_np = (
                out_np.replace("私は夜だけ使ってる", " ")
                .replace("朝を避けて夜のケア専用として", " ")
                .replace("朝のメイク前を避けて夜のケア時間だけに", " ")
                .replace("朝のメイク前を避けて夜だけ使っている", " ")
                .replace("夜のケアとして", " ")
                .replace("寝る前のケアとして", " ")
                .replace("夜にピンセットで", "ピンセットで")
            )
        if re.search(r"ピンセット(?:で|付き|付属|を?使(?:っ|い|う))", snip_corr if is_honest_night_split else usable_snip) and re.search(
            r"1枚(?:で|取って)?ひと拭き|ひと拭き", snip_corr if is_honest_night_split else usable_snip
        ):
            out_np = out_np.replace("ピンセットで1枚取って", " ")
        if re.search(r"1枚(?:で|取って)?ひと拭き", usable_snip) and "ピンセット" not in txt_np:
            out_np = out_np.replace("1枚でひと拭きすると", " ")
        if re.search(r"スポイト(?:式|から)", snip_corr):
            out_np = out_np.replace("スポイトで出る", " ")
        if re.search(r"スパチュラで取る白いバーム", usable_snip):
            out_np = (
                out_np.replace("スパチュラで白いバームを清潔に取れて", " ")
                .replace("スパチュラで白いバームを清潔にすくい", " ")
                .replace("ぬるま湯ですっきり洗い流す", " ")
            )
        if "ポンプ式" in usable_snip:
            out_np = out_np.replace("ポンプを押して", " ")
        if "白い泡" in usable_snip and "片手" in usable_snip:
            out_np = out_np.replace("洗面所で子どもでも片手で押すだけで白い泡が出て", "片手で押すだけで白い泡が出て")
        if is_short_cable_ev or mech_id == "cable_organizer":
            for mat_np in ("シリコン", "ナイロン", "編み込み"):
                if mat_np in snip_corr:
                    out_np = out_np.replace(f"{mat_np}素材で", " ")
        if is_honest_short_cable_split:
            out_np = out_np.replace("ベッドには使わず", " ").replace("手元充電用として", " ").replace("短めサイズで", " ")
        if re.search(r"(?:電子)?レンジに対応|レンジで(?:そのまま)?温め", usable_snip):
            out_np = out_np.replace("レンジで温められる", " ")
        if "食洗機" in usable_snip and "レンジ" in usable_snip:
            out_np = out_np.replace("食洗機にもレンジにも使える", " ")
        if "一口サイズ" in usable_snip and "弁当" in usable_snip:
            out_np = out_np.replace("お弁当に入れやすい一口サイズで", " ")
        if is_meta_np and "弁当" in usable_snip and "レンジ" in usable_snip:
            out_np = out_np.replace("お皿やお弁当にすぐ出せる", " ")
        if is_cta_np:
            if mech_id == "tableware_mug_kitchen" or "食洗機" in usable_snip:
                out_np = out_np.replace("キッチンで扱いやすい", " ")
            if mech_id in {"skillet_steam_food", "microwave_ready_food"} or wo_snip["water_free"] or wo_snip["oil_free"] or wo_snip["needs_water"] or wo_snip["needs_oil"]:
                out_np = out_np.replace("冷凍庫に置いておきたい", " ").replace("冷凍庫に常備したい", " ")
            if ok_pb_ev:
                out_np = out_np.replace("外出用ポーチに入れやすい", " ")
            if mech_id == "chilled_sweets_bakery" or "解凍" in usable_snip:
                out_np = out_np.replace("おうち時間用に置きたい", " ")
            if not morning_ban and re.search(r"朝|メイク前|下地|ファンデ", usable_snip):
                out_np = out_np.replace("メイク前用に探してるなら", " ")
            if is_honest_night_split or re.search(r"夜|寝る前", snip_corr):
                out_np = out_np.replace("夜用のケアで探してる人は", " ").replace("夜用ケアで探してる人は", " ")
        return out_np

    def _verify_np_role_binding(txt_np: str, use_corr_np: bool, is_cta_np: bool = False, is_meta_np: bool = False) -> tuple[bool, str]:
        m_wq = re.search(
            r"(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水\s*((?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?|[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))",
            txt_np,
        )
        if m_wq:
            got_w = _normalize_qty_token("水" + m_wq.group(1))
            exp_w = _normalize_qty_token(wo_snip["w_word"])
            if not wo_snip["needs_water"] or got_w != exp_w:
                return False, f"水の分量指定（{m_wq.group(0)}）が根拠原文の水分量と一致しません。"
        m_oq = re.search(
            r"(?<!醤)(?<!しょう)油\s*((?:大さじ|小さじ)\s*[0-9０-９./／と一二三]+\s*(?:杯半|杯)?|[0-9０-９./／と]+\s*(?:ml|mL|cc|カップ半|カップ))",
            txt_np,
        )
        if m_oq:
            got_o = _normalize_qty_token("油" + m_oq.group(1))
            if re.search(r"大さじ|小さじ", got_o) and not (got_o.endswith("杯") or got_o.endswith("杯半")):
                got_o += "杯"
            exp_o = _normalize_qty_token(wo_snip["o_word"])
            if not wo_snip["needs_oil"] or got_o != exp_o:
                return False, f"油の分量指定（{m_oq.group(0)}）が根拠原文の油分量と一致しません。"

        sc_np = _scrub_verified_intact_clauses(txt_np, is_cta_np=is_cta_np, is_meta_np=is_meta_np)
        for w_np in (formal, prod, brand):
            for pt_np in re.split(r"[\s　/／・()（）]+", w_np or ""):
                if len(pt_np) >= 2:
                    sc_np = sc_np.replace(pt_np, " ")
        src_base_np = snip_corr if use_corr_np else usable_snip
        src_norm_np = _norm_np_str(src_base_np)
        src_sents_np = [_norm_np_str(s) for s in re.split(r"[。！？!?\n\r]+", src_base_np) if s.strip()]
        for cl_np in [x.strip() for x in MICRO_CLAUSE_SPLIT_RE.split(sc_np) if x.strip()]:
            for m_np in NP_PAIR_RE.finditer(cl_np):
                noun_np, part_np = m_np.group(1), m_np.group(2)
                if noun_np in STRUCTURAL_NP_NOUNS:
                    continue
                nn_np = _norm_np_str(noun_np)
                pn_np = _norm_np_str(part_np)
                n_vars = {nn_np}
                if nn_np.startswith("お水"):
                    n_vars.add("水" + nn_np[2:])
                elif nn_np.startswith("水"):
                    n_vars.add("お" + nn_np)
                if nn_np.startswith("三本"):
                    n_vars.add("3本" + nn_np[2:])
                elif nn_np.startswith("3本"):
                    n_vars.add("三本" + nn_np[2:])
                coord_rxs = [
                    re.compile(rf"{re.escape(nv)}(?:(?:や|と|・)[0-9A-Za-z一-龠ァ-ヶー]{{1,14}})?{re.escape(pn_np)}")
                    for nv in n_vars
                ]
                if not any(rx.search(src_norm_np) for rx in coord_rxs):
                    return False, f"主語・対象・助詞の結びつき（『{noun_np}{part_np}』）が根拠原文で確認できません。"
                if not is_cta_np:
                    tail_np = cl_np[m_np.end():]
                    t_heads = [
                        th for th in re.findall(r"[0-9０-９]+(?:滴|枚|本|粒|時間半|時間|分|秒|ml|mL|g|kg|cm|m)|[一-龠]{1,6}|[ァ-ヶー]{2,8}", tail_np)
                        if th not in STRUCTURAL_NP_NOUNS and th not in {"進", "進め", "取", "使", "焼", "温", "出", "入", "洗", "見", "置", "味", "流"}
                    ]
                    if t_heads:
                        th0 = _norm_np_str(t_heads[0])
                        ok_co = False
                        for s_n in src_sents_np:
                            for rx in coord_rxs:
                                m_s = rx.search(s_n)
                                if m_s:
                                    after_s = s_n[m_s.end():]
                                    if th0 in after_s or (th0 == "3本" and "三本" in after_s) or (th0 == "三本" and "3本" in after_s):
                                        ok_co = True
                                        break
                                    if any(syn_re.search(th0) and syn_re.search(after_s) for syn_re in CLAIM_SYNONYM_GROUPS):
                                        ok_co = True
                                        break
                            if ok_co:
                                break
                        if not ok_co:
                            return False, f"動作対象と述語の組み合わせ（『{noun_np}{part_np}…{t_heads[0]}』）が根拠原文と一致しません。"
        return True, ""

    for idx_np, is_cta_f, use_corr_np in (
        (1, False, (is_honest_night_split or is_honest_short_cable_split)),
        (2, True, True),
    ):
        if _line_is_unchanged_builtin(idx_np):
            continue
        ok_np, err_np = _verify_np_role_binding(str(lines[idx_np]), use_corr_np=use_corr_np, is_cta_np=is_cta_f)
        if not ok_np:
            return False, f"Clip {idx_np + 1}: {err_np}"

    if ep_meta is not None and not is_builtin_sku and canon_builtin_lines is None:
        for mk in ("title", "demand_vs", "scene_summary", "benefit_core"):
            mv = str(ep_meta.get(mk) or "")
            if SPACED_KANA_OBFUSC_RE.search(mv):
                return False, f"エピソードメタデータ（{mk}）に不自然な1文字分割かな表記が含まれています。"
            if BAD_ROLE_INVERSION_RE.search(mv):
                return False, f"エピソードメタデータ（{mk}）に根拠原文の主語・対象関係を反転させた記述が含まれています。"
            if mk in {"scene_summary", "benefit_core"} and AFFIRM_INTERROGATIVE_RE.search(mv):
                return False, f"エピソードメタデータ（{mk}）に疑問形は使用できません。"
            if morning_ban:
                if mk in {"scene_summary", "benefit_core"}:
                    mm_sc = re.sub(r"朝(?:のメイク前)?(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))", " ", mv)
                else:
                    mm_sc = re.sub(
                        r"(?:朝|メイク前|化粧前)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)",
                        " ",
                        mv,
                    )
                if re.search(r"朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中", mm_sc):
                    return False, f"エピソードメタデータ（{mk}）の使用時間帯が朝使用NG・夜限定根拠と矛盾しています。"
            if night_ban:
                if mk in {"scene_summary", "benefit_core"}:
                    nn_sc = re.sub(r"夜(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))", " ", mv)
                else:
                    nn_sc = re.sub(
                        r"(?:夜|寝る前|就寝)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|困)",
                        " ",
                        mv,
                    )
                if re.search(r"夜|毎晩|寝る前|就寝", nn_sc):
                    return False, f"エピソードメタデータ（{mk}）の使用時間帯が夜使用NG・朝限定根拠と矛盾しています。"
            if bed_short_ban:
                if mk in {"scene_summary", "benefit_core"}:
                    bb_m = re.sub(r"(?:ベッド|枕元|寝室)(?:には|では|は|周りでは)(?:使わず|使えない|使わない|届かない|短すぎ|短い)", " ", mv)
                else:
                    bb_m = re.sub(
                        r"(?:ベッド|枕元|枕|寝室)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|短すぎ|短い|届かな|不向き|不便|無理)",
                        " ",
                        mv,
                    )
                if re.search(r"ベッド|枕元|枕|寝室|寝返り", bb_m):
                    return False, f"エピソードメタデータ（{mk}）の利用場面が短距離ケーブル制約と矛盾しています。"
            if mk in {"scene_summary", "benefit_core"}:
                ok_mnp, err_mnp = _verify_np_role_binding(mv, use_corr_np=True, is_cta_np=False, is_meta_np=True)
                if not ok_mnp:
                    return False, f"エピソードメタデータ（{mk}）: {err_mnp}"
            mv_pol = mv.replace(verified_offer, "") if (is_sale and verified_offer) else mv
            if mk in {"title", "scene_summary", "benefit_core"}:
                if not (is_honest_night_split and re.search(r"朝|夜", mv_pol)) and not (is_honest_short_cable_split and re.search(r"ベッド|手元", mv_pol)):
                    if UNNEGATED_DEFECT_PRED_RE.search(mv_pol) or SPOKEN_INABILITY_OR_ABSENCE_RE.search(mv_pol):
                        return False, f"エピソードメタデータ（{mk}）に根拠と矛盾する否定・欠陥表現が含まれています。"
            sc_meta = _pre_scrub_structural(mv)
            if REPEATED_ACTION_PHRASE_RE.search(sc_meta):
                return False, f"エピソードメタデータ（{mk}）に同一動作または対象語の重複が含まれています。"
            meta_q_counts: dict[str, int] = {}
            for qm in qty_token_re.finditer(sc_meta):
                if not qm.group("spoon"):
                    num_n = (qm.group("num") or "").translate(str.maketrans("０１２３４５６７８９一二三／．", "0123456789123/."))
                    if not (not qm.group("pre") and not qm.group("umod") and num_n == "1" and qm.group("unit") in {"枚", "滴", "本"}):
                        if _normalize_qty_token(qm.group(0)) not in snip_qty_set:
                            return False, f"エピソードメタデータ（{mk}）に根拠原文にない数値（{qm.group(0).strip()}）が含まれています。"
                elif _normalize_qty_token(qm.group(0)) not in snip_qty_set:
                    return False, f"エピソードメタデータ（{mk}）に根拠原文にない数値（{qm.group(0).strip()}）が含まれています。"
                ck_mm = _canon_qty_count_key(qm)
                meta_q_counts[ck_mm] = meta_q_counts.get(ck_mm, 0) + 1
                allow_mm = snip_qty_counts.get(ck_mm, 0)
                if allow_mm == 0 and ck_mm in {"1枚", "1滴", "1本"}:
                    allow_mm = 1
                if meta_q_counts[ck_mm] > allow_mm:
                    return False, f"エピソードメタデータ（{mk}）で分量・数量（{qm.group(0).strip()}）が重複しています。"
            for tk in PURE_CONTENT_TOK_RE.findall(sc_meta):
                if tk not in META_STRUCTURAL_ALLOW_TOKENS and not _pure_tok_backed(tk, use_corr=True, allow_cat=True):
                    return False, f"エピソードメタデータ（{mk}）に根拠原文で確認できない主張語（『{tk}』）が含まれています。"
            for h_run in HIRA_RUN_RE.findall(_scrub_for_hira_check(mv)):
                if h_run not in META_HIRA_ALLOW_RUNS and h_run not in snip_corr:
                    return False, f"エピソードメタデータ（{mk}）に根拠原文で確認できないひらがな主張（『{h_run}』）が含まれています。"

    return True, ""


def is_verified_offer_grounded(
    offer_txt: str,
    clean_snips: list[str],
    builtin_id: str,
    builtin_map: dict[str, dict[str, Any]],
    case_banned_terms: list[str] | None = None,
    target_prod_ctx: str = "",
) -> bool:
    ot = (offer_txt or "").strip()
    if len(ot) < 4 or "<" in ot or ">" in ot:
        return False
    if PHARMA_NG_RE.search(ot) or DISCLAIMER_NG_RE.search(ot):
        return False
    for bt in (case_banned_terms or []):
        c_bt = str(bt).split("（")[0].strip()
        if c_bt and c_bt in ot:
            return False
    if builtin_id in builtin_map:
        b_vo = str(((builtin_map[builtin_id].get("confirmed_facts") or {}).get("verified_offer_text")) or "").strip()
        return bool(b_vo) and ot == b_vo
    raw_stripped = [_strip_snippet_label_prefix(s) for s in (clean_snips or [])]
    snip_raw = "\n".join(x for x in raw_stripped if x)
    if not snip_raw or META_IGNORANCE_RE.search(snip_raw):
        return False
    norm_ot = re.sub(r"\s+", "", ot)
    neg_tail_re = re.compile(r"^(?:では(?:ない|ありません|なく)|じゃ(?:ない|ありません|なく)|なし|無し|対象外|終了|不可|でき(?:ません|ない)|付きません|つきません|ありません)")
    for st in re.split(r"[。！？!?\n\r]+", snip_raw):
        st_c = st.strip()
        if not st_c or _has_foreign_named_subject(st_c, target_prod_ctx) or THIRD_PERSON_EXPERIENCER_RE.search(st_c):
            continue
        if classify_sentence_polarity(st_c, target_prod_ctx) in {"pos", "fact"}:
            aff = re.sub(r"\s+", "", extract_affirmed_clause(st_c))
            pos = aff.find(norm_ot)
            if pos != -1 and not neg_tail_re.search(aff[pos + len(norm_ot):]):
                return True
    return False


def _collect_nested_strings(val: Any) -> list[str]:
    out: list[str] = []
    if isinstance(val, str):
        if val.strip():
            out.append(val)
    elif isinstance(val, list):
        for item in val:
            out.extend(_collect_nested_strings(item))
    elif isinstance(val, dict):
        for v in val.values():
            out.extend(_collect_nested_strings(v))
    return out


def verify_visual_prompts_consistent_with_evidence(
    visual_en_text: str,
    clean_snips: list[str],
    mech_id: str,
    target_prod_ctx: str = "",
) -> tuple[bool, str]:
    """
    Independent Visual-to-Evidence Consistency Verifier (v7.4 — Zero Builtin Exemption):
    Ensures compiled or imported English Muse Image 2 / Video 2 visual prompts & overrides NEVER depict
    unbacked electronic port insertion, reverse charging / laptop-or-earbud targets, unfolding connectors,
    contradicting cable lengths / tautness, tweezers, bedroom cable slack, mug accessory care, or daylight on night-only SKUs.
    """
    vis_en = (visual_en_text or "").strip()
    if not vis_en:
        return True, ""
    raw_stripped = [_strip_snippet_label_prefix(s) for s in (clean_snips or [])]
    snip_raw = "\n".join(x for x in raw_stripped if x)
    if not snip_raw:
        return False, "映像プロンプトに対応する evidence_snippets が空です。"

    usable_sents: list[str] = []
    for st in re.split(r"[。！？!?\n\r]+", snip_raw):
        st_c = st.strip()
        if not st_c:
            continue
        pol = classify_sentence_polarity(st_c, target_prod_ctx)
        if pol in {"pos", "fact"}:
            usable_sents.append(extract_affirmed_clause(st_c))

    # 1) Cross-mechanic physical impossibility: non-powerbank/non-cable items MUST NEVER plug/insert into phone/laptop/USB ports
    if mech_id not in {"plug_in_powerbank", "cable_organizer"}:
        if re.search(
            r"\b(?:plug(?:s|ged|ging)?|insert(?:s|ed|ing)?|connect(?:s|ed|ing)?)\b[^.\n]{0,80}\b(?:port|usb(?:[\s\-]*c)?|lightning|smartphone|phone|laptop|pc|computer|charger)\b|"
            r"\b(?:charging\s+port|bottom\s+port|usb[\s\-]*c\s+(?:port|plug|connector)|laptop\s+usb)\b",
            vis_en,
            re.I | re.ASCII,
        ):
            return False, f"容器構造（{mech_id}）と矛盾する電子機器ポート接続・挿し込み描写が映像指示に含まれています。"

    # 2) Direct-plug powerbank: connection target (smartphone only), charging direction (output to phone only), & folding connector state
    has_direct_plug_vis = bool(
        mech_id == "plug_in_powerbank"
        or re.search(
            r"\bbuilt[\s\-]*in\s+(?:usb[\s\-]*c\s+)?(?:connector|plug)\b|"
            r"plug(?:s|ged)\s+(?:cleanly\s+)?into\s+(?:the\s+)?(?:bottom\s+port|charging\s+port|smartphone|laptop|usb)",
            vis_en,
            re.I | re.ASCII,
        )
    )
    if has_direct_plug_vis:
        ok_pb, is_fold = _has_bound_direct_plug_powerbank(usable_sents, snip_raw)
        if not ok_pb:
            return False, "映像指示が『端子直挿し給電』を描写していますが、根拠原文でスマホへの直挿し出力が確認できません（別機器接続または本体蓄電の可能性があります）。"
        if re.search(
            r"\b(?:laptop|notebook\s+pc|macbook|desktop\s+pc|pc|computer|earbuds?|earphones?|airpods|headphones?|tablets?|ipad|smartwatch|wall\s+outlet|wall\s+socket|wall\s+charger|ac\s+adapter|power\s+strip)\b",
            vis_en,
            re.I | re.ASCII,
        ) or re.search(
            r"パソコン|ノートPC|デスクトップ|MacBook|マックブック|イヤホン|ヘッドホン|AirPods|タブレット|iPad|スマートウォッチ|(?:充電器|コンセント|ACアダプタ|アダプター?|電源タップ)に(?:挿|差|接続|つな|繋)",
            vis_en,
            re.I,
        ):
            return False, "映像指示にスマホ以外の接続先（laptop/PC/イヤホン/充電器/コンセント等）が含まれており根拠と矛盾しています。"
        if re.search(
            r"\b(?:to\s+charge\s+the\s+(?:power\s*bank|battery|charger|unit|device\s+itself)|"
            r"recharge(?:s|d|ing)?\s+the\s+(?:power\s*bank|battery|charger)|"
            r"draws?\s+power\s+from|receiv(?:e|es|ing)\s+power\s+from|"
            r"charg(?:e|es|ing)\s+(?:the\s+(?:power\s*bank|battery)|from\s+(?:a\s+|the\s+)?(?:laptop|pc|computer|phone|smartphone|wall)))\b",
            vis_en,
            re.I | re.ASCII,
        ) or re.search(
            r"(?:モバイルバッテリー|バッテリー|本体|本品|本製品)(?:を|へ|への)充電|(?:スマホ|パソコン|(?<![A-Za-z0-9_])PC(?![A-Za-z0-9_]))から.{0,14}(?:給電|充電)",
            vis_en,
            re.I,
        ):
            return False, "映像指示の給電方向が『バッテリー本体への充電（逆方向給電）』になっておりスマホ給電根拠と矛盾しています。"
        if not is_fold and re.search(
            r"\b(?:unfold(?:s|ed|ing)?|fold(?:s|ed|ing|able)?|flip(?:s|ped|ping)?\s+(?:open|out|down|up)|swivel(?:s|ed|ing)?\s+(?:open|out)|swing(?:s|ing)?\s+(?:open|out)|hinge(?:d|s)?)\b",
            vis_en,
            re.I | re.ASCII,
        ):
            return False, "映像指示が『折りたたみ・展開式端子（folding/unfolded/flips open）』を描写していますが、根拠原文に折りたたみ端子仕様が確認できません。"

    # 3) Charging cable: exact length consistency, tautness/shortness contradiction, & bedroom locus
    if mech_id == "cable_organizer":
        norm_jp = snip_raw.translate(str.maketrans("０１２３４５６７８９／．", "0123456789/."))
        jp_cm = [float(x) / 100.0 for x in re.findall(r"([1-9][0-9]{1,2})\s*(?:cm|センチ)(?![A-Za-z])", norm_jp, re.I)]
        jp_m = [float(x) for x in re.findall(r"([1-9](?:\.[0-9])?)\s*(?:メートル|m(?![A-Za-z]))", norm_jp, re.I)]
        jp_lens = {round(v, 3) for v in (jp_cm + jp_m)}
        for em in re.finditer(r"\b([0-9]+(?:\.[0-9]+)?)\s*(cm|centimeters?|centimetres?|meters?|metres?|m)\b", vis_en, re.I | re.ASCII):
            val_num = float(em.group(1))
            u_low = em.group(2).lower()
            en_m = round((val_num / 100.0) if u_low.startswith("c") else val_num, 3)
            if not jp_lens or all(abs(en_m - jl) > 0.01 for jl in jp_lens):
                return False, f"映像指示のケーブル長（{em.group(0)}）が根拠原文の長さ仕様と矛盾しています。"
        has_bed_slack = _has_bound_bedroom_cable_slack(usable_sents, snip_raw)
        if re.search(r"\b(?:bedroom|bedsheet|nightstand)\b", vis_en, re.I | re.ASCII) and not has_bed_slack:
            return False, "映像指示が『寝室・枕元のベッドサイド配線』を描写していますが、根拠原文で単一ケーブルの寝室余裕が確認できません。"
        if has_bed_slack and re.search(
            r"\b(?:pulls?\s+taut|pulled\s+taut|pulling\s+taut|strains?\s+tight|too\s+short|barely\s+reaches|before\s+reaching|fails?\s+to\s+reach|cannot\s+reach|does\s+not\s+reach|doesn't\s+reach)\b",
            vis_en,
            re.I | re.ASCII,
        ):
            return False, "寝室での余裕根拠に対し、映像指示が『コードがピンと張る・届かない（pulls taut / before reaching）』と矛盾しています。"

    # 4) Toner pad / sheet mask: tweezers / tongs
    if mech_id == "sheet_mask_pad" and re.search(r"\b(?:tweezers?|tongs?|forceps)\b", vis_en, re.I | re.ASCII):
        if not re.search(r"ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)", snip_raw) or re.search(r"ピンセット[はをがも]?\s*(?:使わ|使いません|不要|なし|ない)", snip_raw):
            return False, "映像指示が『ピンセット（tweezers）』を描写していますが、根拠原文でピンセット仕様が確認できません。"

    # 5) Tableware / mug: accessory or non-target care topic pollution
    if mech_id == "tableware_mug_kitchen" and _has_non_target_mug_appliance_subject(usable_sents, snip_raw):
        return False, "マグカップの映像・台本に対し、根拠原文に付属品・別パーツまたは未確認話題が混在しています。"

    # 6) Night-only / morning-prohibited cases MUST NOT contain daylight/morning lighting
    if (
        re.search(r"夜しか使え|(?:朝|メイク前).{0,24}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|禁止|不可|よれ(?:ます|てしま|まし|た))", snip_raw)
        and re.search(r"夜(?:しか|は|に|用|の|だけ)|寝る前", snip_raw)
        and re.search(r"\b(?:daylight|sunlit|morning\s+window|morning\s+light|morning\s+sunlight)\b", vis_en, re.I | re.ASCII)
    ):
        return False, "朝使用NG・夜限定案件に対し、映像プロンプトに朝・日中の自然光（daylight/sunlit）が混入しています。"

    return True, ""


def derive_canonical_visual_state(
    builtin_id: str,
    prod: str,
    brand: str,
    formal: str,
    raw_formal_before_enrich: str,
    mech_id: str,
    clean_snips: list[str],
    r_brain: dict[str, Any],
    builtin_map: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], str, str, bool]:
    """
    Deterministically re-derives canonical (visual_overrides, keyframe_overrides, shot_overrides, lighting_override, target_actor, is_bundle)
    strictly from verified evidence_snippets (or immutable builtin flagship definition) so untrusted external overrides NEVER survive import!
    """
    if builtin_id in builtin_map:
        b_rec = builtin_map[builtin_id]
        return (
            json.loads(json.dumps(b_rec.get("visual_overrides") or {})),
            json.loads(json.dumps(b_rec.get("keyframe_overrides") or {})),
            json.loads(json.dumps(b_rec.get("shot_overrides") or {})),
            str(b_rec.get("lighting_override") or ""),
            str(b_rec.get("target_actor") or "neutral_hand"),
            bool(b_rec.get("is_bundle_set", False)),
        )
    snips_raw = "\n".join(_strip_snippet_label_prefix(s) for s in (clean_snips or []) if _strip_snippet_label_prefix(s))
    tax = classify_product_taxonomy(f"{brand} {raw_formal_before_enrich} {formal} {prod}".strip(), snips_raw, r_brain)
    t_actor = "pet_owner" if mech_id == "pet_care_goods" else tax["target_actor"]
    is_bundle = bool(tax["is_bundle"])
    mech_obj = r_brain["container_mechanics"][mech_id]
    full_n = f"{brand}の{prod}" if brand and brand.lower() not in prod.lower() else prod
    ev = analyze_evidence_polarity_and_episodes(
        snips_raw,
        spoken_product=prod,
        full_name=full_n,
        mech_id=mech_id,
        mech_label=mech_obj["label"],
        is_bundle=is_bundle,
        title_ctx=f"{brand} {raw_formal_before_enrich} {formal} {prod}".strip(),
    )
    hand_map = {
        "male_hand": "an adult Japanese man's clean hand",
        "pet_owner": "a pet owner's clean hand",
        "neutral_hand": "a clean natural Japanese hand",
    }
    vis_ov: dict[str, Any] = {"hand_actor": hand_map.get(t_actor, "a clean natural Japanese hand")}
    vis_ov.update(ev["visual_overrides"])
    return (
        vis_ov,
        ev.get("keyframe_overrides") or {},
        ev.get("shot_overrides") or {},
        ev.get("lighting_override") or "",
        t_actor,
        is_bundle,
    )


# One fixed look per persona so every keyframe and every clip of a single pack describes the exact same person in words,
# in addition to the KF1 image reference. Avoid any container forbidden word (e.g. pocket, makeup, wristwatch) here.
CREATOR_IDENTITY_CARDS: dict[str, tuple[str, str]] = {
    "male_hand": (
        "a real Japanese man in his late 20s with short natural black hair in a loose side part, wearing a faded navy crew-neck sweatshirt with no accessories, "
        "with unretouched natural skin micro-grain, natural hair strands, authentic blinking, and candid unposed micro-expressions",
        "his",
    ),
    "female_hand": (
        "a real Japanese woman in her mid-20s with shoulder-length straight black hair tucked behind one ear, wearing an oatmeal-beige ribbed knit cardigan over a plain white T-shirt with no jewelry, "
        "with unretouched natural skin micro-grain, wispy flyaway hair strands moving naturally, authentic blinking, and candid unposed micro-expressions",
        "her",
    ),
}
DEFAULT_CREATOR_IDENTITY_CARD: tuple[str, str] = (
    "a real Japanese adult in their mid-20s with chin-length straight black hair, wearing an oatmeal-beige ribbed knit sweater with no accessories, "
    "with unretouched natural skin micro-grain, natural hair movement, authentic blinking, and candid unposed micro-expressions",
    "their",
)


def resolve_creator_persona_description(target_actor: str, hand_actor: str, persona: str) -> str:
    if persona == "faceless_hand":
        return (
            f"first-person downward handheld mobile POV filmed one-handed at chest height by the person actually using it, "
            f"featuring {hand_actor} with unretouched natural skin micro-grain, subtle knuckle creases, short natural unpolished nails, no rings, "
            f"and a plain oatmeal-beige knit sleeve cuff at the wrist (strictly neck-down POV, zero face in frame, no other person's hand)"
        )
    creator_desc, pron = CREATOR_IDENTITY_CARDS.get(target_actor, DEFAULT_CREATOR_IDENTITY_CARD)
    return (
        f"candid arm's-length handheld mobile camera framing featuring {creator_desc}, as the only person in frame, "
        f"{pron} own hand ({hand_actor}) being the only hand that touches the product, subtle organic camera bobbing and natural weight shift"
    )


def resolve_voice_profile(target_actor: str, persona: str) -> str:
    """The same voice for every clip of one pack, matched to the person on screen."""
    tail = (
        "recorded on a close mobile mic in an untreated lived-in room, natural breath intake, "
        "unscripted everyday conversational pace with zero announcer polish"
    )
    if target_actor == "female_hand":
        who = "the same young Japanese woman's own soft, calm, mid-pitched voice in every shot"
    elif target_actor == "male_hand":
        who = "the same young Japanese man's own relaxed, mid-low voice in every shot"
    elif persona == "faceless_hand":
        who = "one single young Japanese adult voice with an identical timbre in every shot"
    else:
        who = "the on-camera person's own voice matching the apparent gender and age of the person in @Image2, with an identical timbre in every shot"
    return f"{who}, {tail}"


def clip_identity_lock_clause(persona: str) -> str:
    """Multi-shot clips drift at hard cuts; pin the person (or hand) from @Image2 across every shot."""
    if persona == "faceless_hand":
        return (
            " Identity lock: the same single hand from @Image2 (identical skin tone, nail shape, and sleeve cuff) appears in every shot, "
            "including after each hard cut; when both hands are visible they belong to this one person, and no face or other person's hand ever appears."
        )
    return (
        " Identity lock: the same single person from @Image2 (identical face, hairstyle, outfit, and skin tone) appears in every shot, "
        "including after each hard cut; every hand in frame is this person's own hand, and no other person, face, or extra hand ever appears."
    )


KF1_ANCHOR_ID = "KF1_hook_anchor"


def keyframe_reference_inputs(kf_id: str) -> list[str]:
    """KF1 uses only the product photo; KF2/KF3 also attach the generated KF1 so person, hands and room stay identical."""
    if kf_id == KF1_ANCHOR_ID:
        return ["@Image1 (商品実物写真)"]
    return ["@Image1 (商品実物写真)", f"@Image2 (STEP 1の{KF1_ANCHOR_ID})"]


def keyframe_continuity_clause(kf_id: str, persona: str) -> str:
    if kf_id == KF1_ANCHOR_ID:
        return ""
    if persona == "faceless_hand":
        return (
            " Continuity with @Image2 (the KF1 frame from Step 1): the same hand, skin tone, nail shape, sleeve cuff, "
            "room, and lighting; only the action and camera distance change."
        )
    return (
        " Continuity with @Image2 (the KF1 frame from Step 1): the exact same person with identical face, hairstyle, "
        "and outfit, in the same room and lighting; only the action and camera distance change."
    )


def build_canonical_pack_prompts_for_validation(
    case_rec: dict[str, Any],
    ep: dict[str, Any],
    angle_id: str,
    mode: str,
    persona: str,
    offer: str,
    active_offer_text: str,
    active_repair_ids: list[str],
    cps_cap: float,
    learning_revision: int,
    r_brain: dict[str, Any],
    p_brain: dict[str, Any],
) -> dict[str, Any]:
    """
    Reconstructs the exact canonical Muse Image 2 keyframes, Muse Video 2 clips (both Python-cased and Web-cased),
    timed_shots, dialogues, and master paste prompts for a validated case record to defeat 100% of Pack prompt tampering.
    """
    product = case_rec["product"]
    brand = case_rec.get("brand") or ""
    mech_id = case_rec["container_mechanics"]
    bp = r_brain["container_mechanics"][mech_id]
    proof_id, proof_obj = detect_proof_profile(
        product,
        case_rec.get("category_label", ""),
        case_rec.get("proof_profile", bp["proof_profile"]),
    )
    angle = ANGLE_ARCHETYPES.get(angle_id, ANGLE_ARCHETYPES["skeptic_flip"])

    ops = p_brain["repair_operators"]
    img_patches: list[str] = []
    vid_patches: list[str] = []
    symptom_human_label = {
        "label_warped": "商品の文字やロゴが崩れた",
        "product_shape_drift": "途中で容器の形が変わった",
        "cut_morphed": "場面の切り替わりがぐにゃっと変形した",
        "hand_finger_artifact": "指や手の動きが不自然",
        "liquid_physics_fake": "質感が作り物っぽい",
        "voice_cut_off": "セリフの最後が途切れた",
        "voice_too_slow_or_flat": "話し方がゆっくりで平坦",
        "unwanted_bgm_or_noise": "勝手に音楽や雑音が入った",
        "stray_text_artifact": "画面に不要な文字が出た",
        "low_hook_stop_rate": "2日たっても再生が伸びない",
        "low_save_or_watch_rate": "途中で離脱されやすい",
        "low_cart_ctr_or_gmv": "再生されるが購入につながらない",
    }
    applied_notes_py: list[str] = []
    applied_labels_web: list[str] = []
    n_shots_clip = 3
    for sid in active_repair_ids:
        op = ops[sid]
        if op.get("image2_patch"):
            img_patches.append(op["image2_patch"])
        if op.get("video2_patch"):
            vid_patches.append(op["video2_patch"])
        if op.get("max_shots_per_clip_override"):
            n_shots_clip = min(n_shots_clip, int(op["max_shots_per_clip_override"]))
        applied_notes_py.append(f"[{sid}] {op['label']}対策を自動注入")
        applied_labels_web.append(symptom_human_label.get(sid, op["label"]))

    max_chars_6s = min(40, int(round(4.9 * cps_cap)))
    raw_3lines = [str(ln).replace("{offer_text}", active_offer_text) for ln in ep["lines_3clip"]]
    dialogues = [compress_japanese_to_budget(ln, max_chars_6s) for ln in raw_3lines]

    vis_ov = case_rec.get("visual_overrides") or {}
    kf_ov = case_rec.get("keyframe_overrides") or {}
    shot_ov = case_rec.get("shot_overrides") or {}
    lighting_str = case_rec.get("lighting_override") or angle["lighting"]
    is_evening_mode = bool(case_rec.get("lighting_override")) and bool(re.search(r"\b(?:evening|night)\b", lighting_str, re.I))
    hand_actor = vis_ov.get("hand_actor") or "a clean natural Japanese hand"
    pkg_detail = vis_ov.get("package_visual") or ""
    tex_detail = vis_ov.get("texture_visual") or ""
    cable_note = vis_ov.get("cable_behavior") or ""

    persona_clause = resolve_creator_persona_description(case_rec.get("target_actor") or "neutral_hand", hand_actor, persona)
    label_lock_clause = "Preserve all printed label typography, emblem geometry, and colors exactly as shown in @Image1 without inventing or altering any characters."
    pkg_clause = f" Exact package appearance: {pkg_detail}." if pkg_detail else ""
    tex_clause = f" Physical material texture: {tex_detail}." if tex_detail else ""
    cable_clause = f" {cable_note}" if cable_note else ""
    img_extra = (" " + " ".join(img_patches)) if img_patches else ""
    vid_extra = (" " + " ".join(vid_patches)) if vid_patches else ""

    shot_genre_str = kf_ov.get("shot_genre") or bp["shot_genre"]
    ctx_rest_str = kf_ov.get("context_rest") or bp["context_rest"]
    u_brain = load_ugc_structure_brain()
    storyboard = compose_ugc_storyboard(
        ep,
        dialogues,
        mech_id,
        persona,
        case_rec.get("target_actor") or "neutral_hand",
        [
            shot_ov.get("clip1_shots_3") or bp["clip1_shots_3"],
            shot_ov.get("clip2_shots_3") or bp["clip2_shots_3"],
            shot_ov.get("clip3_shots_3") or bp["clip3_shots_3"],
        ],
        n_shots_clip,
        mode,
        bp.get("forbidden_words") or [],
        u_brain,
        cps_cap,
        ugc_product_terms(case_rec),
    )
    sb_kf1 = storyboard["kf1"]
    sb_kf2 = storyboard["kf2"]
    kf_defs = [
        (
            "KF1_hook_anchor",
            sb_kf1[0] if sb_kf1 else (kf_ov.get("kf1_subject") or bp["kf1_subject"]),
            sb_kf1[1] if sb_kf1 else (kf_ov.get("kf1_evidence") or tex_detail or bp["kf1_evidence"]),
        ),
        (
            "KF2_proof_peak",
            sb_kf2[0] if sb_kf2 else (kf_ov.get("kf2_subject") or bp["kf2_subject"]),
            sb_kf2[1] if sb_kf2 else (kf_ov.get("kf2_evidence") or tex_detail or bp["kf2_evidence"]),
        ),
        ("KF3_hero_cta", kf_ov.get("kf3_subject") or bp["kf3_subject"], kf_ov.get("kf3_evidence") or bp["kf3_evidence"]),
    ]
    kf_objs: list[dict[str, Any]] = []
    for kf_id, subj, evid in kf_defs:
        raw_kf = (
            f"{shot_genre_str} featuring {subj}, {persona_clause}.{keyframe_continuity_clause(kf_id, persona)} "
            f"{label_lock_clause}{pkg_clause} "
            f"Physical details show {evid}. "
            f"Grounded in {ctx_rest_str}. "
            f"{lighting_str}, ungraded smartphone auto-exposure, fine raw mobile sensor grain, zero beauty-filter smoothing, no floating text overlays, no watermarks.{img_extra}"
        )
        if is_evening_mode:
            raw_kf = sanitize_daylight_for_evening(raw_kf)
        kf_objs.append({"id": kf_id, "reference_inputs": keyframe_reference_inputs(kf_id), "prompt": strip_slop_buzzwords(raw_kf)})

    voice_profile = resolve_voice_profile(case_rec.get("target_actor") or "neutral_hand", persona)
    delivery_tag = (
        f"accompanied by a natural close-mic off-screen Japanese voice ({voice_profile}) saying"
        if persona == "faceless_hand"
        else f"with natural on-camera / close-mic Japanese vocal delivery and authentic lip-sync ({voice_profile}) saying"
    )
    composed_clips = polish_storyboard_shots(storyboard["clips"], tex_detail, mech_id, is_evening_mode)

    def _render_clip(timed_shots: list[dict[str, Any]], anchor_kf: str, web_case: bool) -> str:
        shot_blocks: list[str] = []
        foley_list: list[str] = []
        for st in timed_shots:
            i_s = st["index"]
            t0, t1 = st["t0"], st["t1"]
            cam_scale = st["camera"]
            cam_head = cam_scale[:1].upper() + cam_scale[1:]  # keep @Image tags intact (no full-string capitalize)
            prefix = f"Shot {i_s} ({t0:.1f}–{t1:.1f}s): {cam_head}," if i_s == 1 else f"Shot {i_s} ({t0:.1f}–{t1:.1f}s): Hard cut to {cam_scale},"
            cl = st["clause"]
            dlg_part = f', {delivery_tag}: "{cl}"' if cl else " (continuous natural handheld micro-sway and tactile contact Foley hold, zero speech)"
            shot_blocks.append(f"{prefix} {st['action']}{dlg_part}.")
            foley_list.append(st["foley"])
        p_head = (persona_clause[:1].upper() + persona_clause[1:]) if web_case else persona_clause.capitalize()
        header = (
            f"Raw unedited vertical 9:16 handheld mobile video (24mm native wide-angle lens, deep natural room focus without artificial portrait blur, organic wrist micro-sway and subtle breathing drift) "
            f"referencing @Image1 (the exact physical product package, keeping its geometry, lid/cap, color, and printed typography untouched across every cut) "
            f"and @Image2 (the generated 2K keyframe {anchor_kf} from Step 1 as the identity, room, lighting, and framing anchor). "
            f"{p_head}.{clip_identity_lock_clause(persona)}{pkg_clause}{tex_clause}{cable_clause} {lighting_str}."
        )
        audio_tail = (
            f"Audio: {', '.join(foley_list)}, raw close-mic untreated room acoustics, natural Japanese vocal track, "
            f"no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.{vid_extra}"
        )
        raw_full = header + "\n\n" + "\n".join(shot_blocks) + "\n\n" + audio_tail
        return raw_full if web_case else strip_slop_buzzwords(raw_full)

    timed_list: list[list[dict[str, Any]]] = []
    spoken_list: list[str] = []
    clips_py: list[dict[str, Any]] = []
    clips_web: list[dict[str, Any]] = []

    if mode == "fast_1clip":
        fast_raw = composed_clips[0]
        fast_clauses = [dialogues[i_p] if i_p >= 0 else "" for i_p in storyboard["fast_clause_plan"]]
        fast_silent_idx = fast_clauses.index("") if "" in fast_clauses else 3
        c_counts = [count_jp_chars(d) for d in fast_clauses]
        cap_f = cps_cap
        safe_cps = max(5.6, cap_f - 0.5)
        reqs = [max(1.8, round(math.ceil((c / safe_cps) * 10.0) / 10.0, 1)) if c > 0 else 1.2 for c in c_counts]
        if sum(reqs) <= 16.0:
            rem_f = round(16.0 - sum(reqs), 2)
            weights_f = [1.0 if c == 0 else float(c + 4.0) for c in c_counts]
            ws_f = sum(weights_f) or 1.0
            durs = [round(reqs[i] + rem_f * (weights_f[i] / ws_f), 1) for i in range(4)]
        else:
            hard_f = [max(1.6, round(math.ceil((c / cap_f) * 10.0) / 10.0, 1)) if c > 0 else 1.0 for c in c_counts]
            rem_f = max(0.0, round(16.0 - sum(hard_f), 2))
            weights_f = [0.2 if c == 0 else float(c) for c in c_counts]
            ws_f = sum(weights_f) or 1.0
            durs = [round(hard_f[i] + rem_f * (weights_f[i] / ws_f), 1) for i in range(4)]
        diff_t = int(round((16.0 - sum(durs)) * 10))
        for _ in range(abs(diff_t)):
            if diff_t > 0:
                bi = max(range(4), key=lambda k: (c_counts[k] / durs[k]) if c_counts[k] > 0 else 0.01)
                durs[bi] = round(durs[bi] + 0.1, 1)
            else:
                cands = [k for k in range(4) if (c_counts[k] == 0 and durs[k] - 0.1 >= 1.0 - 1e-6) or (c_counts[k] > 0 and (c_counts[k] / (durs[k] - 0.1)) <= cap_f)]
                pk = min(cands, key=lambda k: (c_counts[k] / durs[k]) if c_counts[k] > 0 else -1.0) if cands else fast_silent_idx
                durs[pk] = max(1.0, round(durs[pk] - 0.1, 1))
        timed_fast: list[dict[str, Any]] = []
        cur = 0.0
        for idx_f, ((cam, act, foley), cl, dur) in enumerate(zip(fast_raw, fast_clauses, durs), start=1):
            t0 = round(cur, 1)
            t1 = round(16.0 if idx_f == 4 else cur + dur, 1)
            ad = max(1.0, round(t1 - t0, 1))
            ch = count_jp_chars(cl)
            timed_fast.append({
                "index": idx_f, "t0": t0, "t1": t1, "duration": ad,
                "camera": cam, "action": act, "foley": foley,
                "clause": cl, "chars": ch, "cps": round(ch / ad, 2) if ch > 0 else 0.0,
            })
            cur = t1
        refs = ["@Image1 (商品実物写真)", "@Image2 (STEP 1のKF1_hook_anchor)"]
        timed_list.append(timed_fast)
        spoken_list.append(" ".join(dialogues))
        clips_py.append({
            "id": "CLIP_ALL_16S",
            "title": "16秒一発マルチショット（4カット比例尺配分・reference_images一貫性ロック）",
            "duration": 16,
            "reference_inputs": refs,
            "timed_shots": timed_fast,
            "prompt": _render_clip(timed_fast, "KF1_hook_anchor", False),
        })
        clips_web.append({
            "id": "CLIP_ALL_16S",
            "title": "16秒一発マルチショット（4カット比例配分 · reference_images一貫性ロック）",
            "duration": 16,
            "reference_inputs": refs,
            "timed_shots": timed_fast,
            "prompt": _render_clip(timed_fast, "KF1_hook_anchor", True),
        })
    else:
        c_specs = [
            ("CLIP1_HOOK_6S", f"Scene 1（0〜6秒）：冒頭2秒アンカー＆導入（{n_shots_clip}カット比例配分）", "KF1_hook_anchor", composed_clips[0], dialogues[0]),
            ("CLIP2_PROOF_6S", f"Scene 2（6〜12秒）：物理変化マクロ＆体験実証（{n_shots_clip}カット比例配分）", "KF2_proof_peak", composed_clips[1], dialogues[1]),
            ("CLIP3_CTA_6S", f"Scene 3（12〜18秒）：商品提示＆左下カート誘導（{n_shots_clip}カット比例配分）", "KF3_hero_cta", composed_clips[2], dialogues[2]),
        ]
        for c_i, (cid, ctitle, kf_id, r_shots, dlg) in enumerate(c_specs):
            t_shots = allocate_timed_shots(r_shots, dlg, n_shots_clip, 6.0, cps_cap, silent_tail=(c_i == storyboard["silent_peak_clip"]))
            refs = ["@Image1 (商品実物写真)", f"@Image2 (STEP 1の{kf_id})"]
            timed_list.append(t_shots)
            spoken_list.append(dlg)
            clips_py.append({
                "id": cid, "title": ctitle, "duration": 6,
                "reference_inputs": refs, "timed_shots": t_shots,
                "prompt": _render_clip(t_shots, kf_id, False),
            })
            clips_web.append({
                "id": cid, "title": ctitle, "duration": 6,
                "reference_inputs": refs, "timed_shots": t_shots,
                "prompt": _render_clip(t_shots, kf_id, True),
            })

    db_matches = match_winning_db(product, proof_id, proof_obj, offer=offer)
    same_prod_matches = [m for m in db_matches if m["same_product"]]
    if same_prod_matches:
        ref_structure_for_muse = "同一商材の上位構成（0.0-2.0s 実物提示 → 核心テクスチャ実演 → 正面ラベル＆左下余白ホールド）"
    elif db_matches:
        roles_chain = " → ".join(db_matches[0]["transfer_roles"][:4])
        ref_structure_for_muse = f"252本DB構造移植（撮影進行骨格のみ転用: {roles_chain}）"
    else:
        ref_structure_for_muse = f"汎用勝ち骨格 {angle['universal_pattern']} × {proof_obj['label']}"

    clean_prod_tag = re.sub(r"[^\wァ-ヶー一-龠々]+", "", product)
    clean_brand_tag = re.sub(r"[^\wァ-ヶー一-龠々]+", "", brand) if brand else ""
    caption_line = f"#PR #{clean_prod_tag}" + (f" #{clean_brand_tag}" if clean_brand_tag else "")
    learned_banner_py = (
        "\n".join(f"  - {nt}" for nt in applied_notes_py)
        if applied_notes_py else "  - 初期実測コーパス R01〜R08（8原則）＋案件DB容器・極性ロックを標準適用"
    )
    learned_banner_web = (
        "\n".join(f"  - {lb}" for lb in applied_labels_web)
        if applied_labels_web else "  - 実物写真の形と文字を保ち、セリフの長さに合わせて秒数を配分（BGM・字幕なし）"
    )
    disp_prod_web = case_rec.get("formal_name") or product
    master_py = (
        f"あなたはTikTok Shop特化の『案件DB連動・自己進化型 Muse 2 クリエイティブディレクター（Learn Rev #{learning_revision}）』です。\n"
        f"ユーザーが添付した商品実物写真1枚を厳密に大文字タグ `@Image1` としてロックし、"
        f"案件DB設計（案件ID: `{case_rec['case_id']}` / 容器構造: `{bp['label']}` / エピソード: 『{ep['title']}』 / 撮影進行骨格: {ref_structure_for_muse}）に従って、"
        f"① STEP 1で Muse Image 2（9:16・2K）キーフレーム3枚を生成（KF1は `@Image1` のみ参照、KF2・KF3は `@Image1` と生成済みKF1（`@Image2`）を参照して同じ人物・手元・部屋を保つ） → ② STEP 2で `@Image1`（実物写真）と `@Image2`（STEP 1で生成した対応キーフレーム）の2枚を `reference_images` に渡して Muse Video 2（9:16・720p・音声同期）を生成（カットが切り替わっても `@Image2` と同じ人物・同じ手元のまま） → ③ STEP 3の検品基準で出力映像・音声を確認し、崩れがあれば最大2回リテイクしてから提出してください。\n\n"
        f"【案件DBリサーチ要約（自動適用済み・未確認仕様や他ジャンル要素の混入厳禁）】\n"
        f"  - 比較需要: {ep['demand_vs']}\n"
        f"  - 切り取る1場面: {ep['scene_summary']}\n"
        f"  - 案件NG・注意事項: {(case_rec.get('ng_boundaries') or {}).get('caution_note', '')}\n\n"
        f"【適用中の学習メモリー（発話密度上限 {cps_cap}字/秒）】\n"
        f"{learned_banner_py}\n\n"
        f"---\n"
        f"### STEP 1: Muse Image 2 キーフレーム生成（9:16 / 2K / KF1は `@Image1` のみ、KF2・KF3は `@Image1` + 生成済みKF1を `@Image2` として参照）\n\n"
        + "\n\n".join(f"#### {kf['id']}\n```text\n{kf['prompt']}\n```" for kf in kf_objs)
        + "\n\n---\n"
        f"### STEP 2: Muse Video 2 マルチショット動画生成（9:16 / 720p / `reference_images`: `@Image1` + `@Image2`）\n"
        f"※各クリップの `@Image2` には、上の STEP 1 で生成した対応キーフレーム画像を割り当ててください。\n\n"
        + "\n\n".join(
            f"#### {vc['title']}（duration: {vc['duration']}s / refs: {', '.join(vc['reference_inputs'])}）\n```text\n{vc['prompt']}\n```"
            for vc in clips_py
        )
        + "\n\n---\n"
        f"### STEP 3: 提出前のマルチモーダル検品＆リテイク基準\n"
        f"1. 容器形状・印字が `@Image1`（{bp['label']}）から変形・文字化けした → 容器回転を止めレンズ正対（10度以内）＋直線push-inへ修正して再生成\n"
        f"2. Hard cut が溶けた（モーフ） → 前後ショットのカメラ距離と角度の差を `胸の高さの手持ち引き → 手のひら距離の手持ちアップ` に広げて再生成\n"
        f"3. 指・手元が不自然 → 1ショット1動作（指1本の直線動作）に単純化して再生成\n"
        f"4. セリフ語尾切れ / BGM混入 → 末尾無言ホールド尺を0.6秒広げ `no background music, zero musical score` を強めて再生成\n"
        f"5. 検品結果（リテイク回数と確認項目）を1行添え、以下のTikTok投稿用テキストを一緒に出力する：\n"
        + "\n".join(f"   - Clip {i}: 「{d}」" for i, d in enumerate(dialogues, start=1))
        + f"\n   - キャプション先頭: `#PR #{clean_prod_tag}`"
    )
    master_web = (
        f"あなたは TikTok Shop の商品紹介動画をつくる制作アシスタントです。\n"
        f"添付した商品の実物写真1枚を大文字タグ `@Image1` として固定し、商品の形やラベル文字を変えずに、次の順番で画像と動画を作成してください（商品: {disp_prod_web} / 容器・種類: {bp['label']} / 切り口: 『{ep['title']}』）。\n"
        f"① STEP 1 で Muse Image 2（9:16・2K）の基準画像を3枚作る（画像1は `@Image1` だけを参照、画像2・3は `@Image1` と出来上がった画像1を `@Image2` として参照し、同じ人物・手元・部屋のまま作る） → ② STEP 2 で `@Image1`（実物写真）と `@Image2`（STEP 1で作った対応画像）を reference_images に渡して Muse Video 2（9:16・720p・音声つき）の動画を作る（カットが切り替わっても `@Image2` と同じ人物・同じ手元のまま） → ③ STEP 3 のチェック項目で映像と音声を確認し、崩れがあれば最大2回まで作り直してから出してください。\n\n"
        f"【動画の内容と注意点（書かれていない効果や別商品の要素は入れないこと）】\n"
        f"  - 買う前の迷い: {ep['demand_vs']}\n"
        f"  - 見せる場面: {ep['scene_summary']}\n"
        f"  - 気をつけること: {(case_rec.get('ng_boundaries') or {}).get('caution_note', '')}\n\n"
        f"【反映中の調整ルール（話す速さの目安: 1秒あたり{cps_cap}文字以内）】\n{learned_banner_web}\n\n"
        f"---\n### STEP 1: Muse Image 2 で基準画像を3枚作る（9:16 / 2K / 画像1は実物写真 @Image1 だけを添付、画像2・3は実物写真と出来上がった画像1を @Image2 として添付）\n\n"
        + "\n\n".join(f"#### {kf['id']}\n```text\n{kf['prompt']}\n```" for kf in kf_objs)
        + "\n\n---\n### STEP 2: Muse Video 2 で動画を作る（9:16 / 720p / reference_images: @Image1 + @Image2）\n"
        f"※各動画の `@Image2` には、上の STEP 1 で作った対応する基準画像を割り当ててください。\n\n"
        + "\n\n".join(
            f"#### {vc['title']}（duration: {vc['duration']}s / refs: {', '.join(vc['reference_inputs'])}）\n```text\n{vc['prompt']}\n```"
            for vc in clips_web
        )
        + "\n\n---\n### STEP 3: 提出前の仕上がりチェックと作り直しルール\n"
        f"1. 容器の形や文字が `@Image1`（{bp['label']}）から崩れたとき → 容器を回す動きをやめ、正面に向けたままゆっくり寄るカメラにして作り直す\n"
        f"2. カット切り替えがぐにゃっと変形してつながったとき → 前後のカットで引きとアップの差を大きく広げて作り直す\n"
        f"3. 指や手の動きが不自然なとき → 1カットにつきシンプルな1つの動きだけに減らして作り直す\n"
        f"4. セリフの最後が途切れた／勝手なBGMが入ったとき → 最後に0.6秒ほど無言の間を足し、BGMなしの指定を強めて作り直す\n"
        f"5. 確認した結果（作り直したかどうか）を1行添えて、次のTikTok投稿用テキストを一緒に出す：\n"
        + "\n".join(f"   - 動画{i}: 「{d}」" for i, d in enumerate(dialogues, start=1))
        + f"\n   - 投稿文の先頭タグ: `{caption_line}`"
    )
    full_n_c = f"{brand}の{product}" if brand and brand.lower() not in product.lower() else product
    telops_c = build_telops_for_lines(dialogues, full_n_c)
    total_chars_c = sum(count_jp_chars(d) for d in dialogues)
    max_shot_cps_c = max((float(st.get("cps", 0.0)) for ts_c in timed_list for st in ts_c), default=0.0)
    structure_audit_c = audit_ugc_structure(
        dialogues,
        timed_list,
        storyboard,
        cps_cap,
        bool(shot_ov.get("clip2_shots_3")),
        u_brain,
        " ".join([brand, str(case_rec.get("formal_name") or ""), product, str(case_rec.get("category_label") or "")]),
    )
    return {
        "storyboard": storyboard,
        "structure_audit": structure_audit_c,
        "keyframes": kf_objs,
        "clips_py": clips_py,
        "clips_web": clips_web,
        "timed_shots": timed_list,
        "spoken_list": spoken_list,
        "dialogues": dialogues,
        "caption_line": caption_line,
        "telops": telops_c,
        "n_shots_clip": n_shots_clip,
        "total_chars": total_chars_c,
        "max_shot_cps": max_shot_cps_c,
        "img_patches": img_patches,
        "vid_patches": vid_patches,
        "is_evening_mode": is_evening_mode,
        "forbidden_words": bp.get("forbidden_words") or [],
        "master_py": master_py,
        "master_web": master_web,
    }


def validate_imported_case(case_rec: dict[str, Any], r_brain: dict[str, Any] | None = None) -> tuple[bool, str, dict[str, Any]]:
    """
    Re-verifies imported case OR compiled pack JSON so pending/placeholder/contradictory/unbacked/tampered records
    NEVER bypass readiness gate!
    Enforces:
      1) Zero builtin exemption on visual-evidence & override verification.
      2) Canonical re-derivation of visual_overrides / keyframe_overrides / shot_overrides / lighting_override
         (rejecting any non-canonical caller-supplied override, while populating canonical overrides on clean Packs/Cases).
      3) Exact canonical keyframe, clip, timed_shots, & master-prompt verification on compiled Packs.
    """
    brain = r_brain or load_research_brain()
    p_brain = load_prompt_brain()
    if not isinstance(case_rec, dict):
        return False, "JSONオブジェクト形式ではありません。", {}

    rec = json.loads(json.dumps(case_rec))

    # Capture raw incoming overrides & compiled pack artifacts BEFORE normalization!
    has_in_vis_ov = "visual_overrides" in case_rec and case_rec["visual_overrides"] is not None
    has_in_kf_ov = "keyframe_overrides" in case_rec and case_rec["keyframe_overrides"] is not None
    has_in_shot_ov = "shot_overrides" in case_rec and case_rec["shot_overrides"] is not None
    has_in_light_ov = "lighting_override" in case_rec and case_rec["lighting_override"] is not None
    raw_in_vis_ov = json.loads(json.dumps(case_rec["visual_overrides"])) if has_in_vis_ov else None
    raw_in_kf_ov = json.loads(json.dumps(case_rec["keyframe_overrides"])) if has_in_kf_ov else None
    raw_in_shot_ov = json.loads(json.dumps(case_rec["shot_overrides"])) if has_in_shot_ov else None
    raw_in_light_ov = case_rec["lighting_override"] if has_in_light_ov else None

    schema_tag = str(case_rec.get("schema") or "")
    pack_keys_present = any(
        k in case_rec
        for k in (
            "muse_image_2_keyframes",
            "muse_video_2_clips",
            "muse_image_2_requests",
            "muse_video_2_requests",
            "muse_chat_one_paste_prompt",
            "tiktok_post_copy",
            "selected_episode",
            "deliverable_audit_18pt",
            "pack_sha256",
        )
    )
    is_pack_payload = schema_tag.startswith(("muse2.prompt_pack.", "muse2.api_bundle.")) or pack_keys_present
    raw_pack_snapshot = {
        "schema": schema_tag,
        "has_rev": "learning_revision" in case_rec,
        "learning_revision": case_rec.get("learning_revision"),
        "has_mode": "mode" in case_rec,
        "mode": case_rec.get("mode"),
        "has_persona": "persona" in case_rec,
        "persona": case_rec.get("persona"),
        "has_offer": "offer" in case_rec,
        "offer": case_rec.get("offer"),
        "has_vo_txt": "verified_offer_text" in case_rec,
        "verified_offer_text": case_rec.get("verified_offer_text"),
        "has_sel_ep": "selected_episode" in case_rec,
        "selected_episode": json.loads(json.dumps(case_rec.get("selected_episode"))) if "selected_episode" in case_rec else None,
        "has_angle_obj": "angle" in case_rec,
        "angle": json.loads(json.dumps(case_rec.get("angle"))) if "angle" in case_rec else None,
        "has_ep_angle": "episode_angle" in case_rec,
        "episode_angle": case_rec.get("episode_angle"),
        "has_copy": "tiktok_post_copy" in case_rec,
        "tiktok_post_copy": json.loads(json.dumps(case_rec.get("tiktok_post_copy"))) if "tiktok_post_copy" in case_rec else None,
        "has_learned": "learned_state_applied" in case_rec,
        "learned_state_applied": json.loads(json.dumps(case_rec.get("learned_state_applied"))) if "learned_state_applied" in case_rec else None,
        "has_tot_dur": "total_duration_sec" in case_rec,
        "total_duration_sec": case_rec.get("total_duration_sec"),
        "has_tot_shots": "total_visual_shots" in case_rec,
        "total_visual_shots": case_rec.get("total_visual_shots"),
        "has_tot_chars": "total_spoken_chars" in case_rec,
        "total_spoken_chars": case_rec.get("total_spoken_chars"),
        "has_target_cps": "target_chars_per_sec" in case_rec,
        "target_chars_per_sec": case_rec.get("target_chars_per_sec"),
        "has_audit_18": "deliverable_audit_18pt" in case_rec,
        "deliverable_audit_18pt": json.loads(json.dumps(case_rec.get("deliverable_audit_18pt"))) if "deliverable_audit_18pt" in case_rec else None,
        "has_p_aud": "prompt_quality_audit" in case_rec,
        "prompt_quality_audit": json.loads(json.dumps(case_rec.get("prompt_quality_audit"))) if "prompt_quality_audit" in case_rec else None,
        "has_s_aud": "script_quality_audit" in case_rec,
        "script_quality_audit": json.loads(json.dumps(case_rec.get("script_quality_audit"))) if "script_quality_audit" in case_rec else None,
        "has_pack_sha": "pack_sha256" in case_rec,
        "pack_sha256": case_rec.get("pack_sha256"),
        "has_max_cps": "max_shot_chars_per_sec" in case_rec,
        "max_shot_chars_per_sec": case_rec.get("max_shot_chars_per_sec"),
        "muse_image_2_keyframes": json.loads(json.dumps(case_rec.get("muse_image_2_keyframes"))) if "muse_image_2_keyframes" in case_rec else None,
        "muse_video_2_clips": json.loads(json.dumps(case_rec.get("muse_video_2_clips"))) if "muse_video_2_clips" in case_rec else None,
        "muse_image_2_requests": json.loads(json.dumps(case_rec.get("muse_image_2_requests"))) if "muse_image_2_requests" in case_rec else None,
        "muse_video_2_requests": json.loads(json.dumps(case_rec.get("muse_video_2_requests"))) if "muse_video_2_requests" in case_rec else None,
        "muse_chat_one_paste_prompt": case_rec.get("muse_chat_one_paste_prompt") if "muse_chat_one_paste_prompt" in case_rec else None,
    }

    imported_visual_chunks: list[str] = []
    for ov_k in ("visual_overrides", "keyframe_overrides", "shot_overrides", "lighting_override"):
        if ov_k in rec and rec[ov_k] is not None:
            imported_visual_chunks.extend(_collect_nested_strings(rec[ov_k]))
    for vk in ("muse_image_2_keyframes", "muse_video_2_clips", "muse_image_2_requests", "muse_video_2_requests"):
        v_arr = rec.get(vk)
        if isinstance(v_arr, list):
            for item in v_arr:
                if isinstance(item, dict):
                    if isinstance(item.get("prompt"), str):
                        imported_visual_chunks.append(item["prompt"])
                    if isinstance(item.get("timed_shots"), list):
                        imported_visual_chunks.extend(_collect_nested_strings(item["timed_shots"]))
    if isinstance(rec.get("muse_chat_one_paste_prompt"), str):
        imported_visual_chunks.append(rec["muse_chat_one_paste_prompt"])
    imported_visual_blob = "\n".join(imported_visual_chunks)

    # Support re-importing compiled muse2.prompt_pack.* / muse2.api_bundle.* deliverables by normalizing to case_record structure first (still subject to 100% validation below)
    if is_pack_payload and not isinstance(rec.get("episodes"), dict):
        sel_ep = rec.get("selected_episode") if isinstance(rec.get("selected_episode"), dict) else {}
        spoken_lns = ((rec.get("tiktok_post_copy") or {}).get("spoken_lines")) if isinstance(rec.get("tiktok_post_copy"), dict) else None
        if sel_ep and isinstance(spoken_lns, list) and len(spoken_lns) == 3:
            aid_p = str(sel_ep.get("angle_id") or "skeptic_flip")
            rec["episodes"] = {aid_p: {**sel_ep, "angle_id": aid_p, "lines_3clip": spoken_lns}}
        if not rec.get("legal_class"):
            mech_p = str(rec.get("container_mechanics") or "")
            mech_to_legal_fallback = {
                "pet_care_goods": "pet_goods", "apparel_wear": "apparel_bag", "pouch_bag": "apparel_bag",
                "beauty_hair_appliance": "gadget", "plug_in_powerbank": "gadget", "cable_organizer": "gadget",
                "tablet_capsule_supplement": "drink_supplement", "drink_powder_cup": "drink_supplement",
                "chilled_sweets_bakery": "food", "skillet_steam_food": "food",
                "fabric_trimmer": "household", "wipe_cloth_cleaner": "household", "tableware_mug_kitchen": "household",
            }
            if mech_p in brain["container_mechanics"]:
                rec["legal_class"] = mech_to_legal_fallback.get(mech_p, "cosmetic")
    for drop_k in ("schema", "pack_sha256", "learning_revision", "muse_image_2_keyframes", "muse_video_2_clips", "muse_image_2_requests", "muse_video_2_requests", "muse_chat_one_paste_prompt", "deliverable_audit_18pt", "prompt_quality_audit", "script_quality_audit", "matched_winning_db_analytics_only", "selected_episode", "episode_angle", "max_shot_chars_per_sec", "tiktok_post_copy", "learned_state_applied", "angle", "angle_selection_reason", "mode", "persona", "offer", "verified_offer_text", "total_duration_sec", "total_visual_shots", "total_spoken_chars", "target_chars_per_sec", "container_mechanics_label", "proof_profile_label", "muse_deep_research_prompt", "ugc_storyboard", "ugc_structure_audit"):
        rec.pop(drop_k, None)

    def _reject(msg: str) -> tuple[bool, str, dict[str, Any]]:
        rec["readiness"] = "needs_evidence"
        rec["episodes"] = {}
        for ov_clear in ("visual_overrides", "keyframe_overrides", "shot_overrides", "lighting_override"):
            rec.pop(ov_clear, None)
        if isinstance(rec.get("confirmed_facts"), dict):
            rec["confirmed_facts"]["price_display"] = "未確認（本文使用禁止）"
            rec["confirmed_facts"]["capacity_display"] = "未確認"
            rec["confirmed_facts"]["verified_offer_text"] = ""
        if isinstance(rec.get("product"), str) and rec["product"].strip():
            rec["formal_name"] = scrub_urls_from_raw_text(rec["product"]).strip()
        if str(rec.get("container_mechanics") or "") not in brain["container_mechanics"]:
            rec["container_mechanics"] = "unknown"
        return False, msg, rec

    allowed_case_keys = {
        "case_id", "sku_key", "readiness", "product", "formal_name", "printed_label_keep",
        "brand", "category_label", "legal_class", "proof_profile", "container_mechanics",
        "rinse_mode", "target_actor", "is_bundle_set", "recommended_angle",
        "visual_overrides", "keyframe_overrides", "shot_overrides", "lighting_override",
        "research_provenance", "confirmed_facts", "ng_boundaries", "buying_objections", "episodes",
    }
    if any(k not in allowed_case_keys for k in rec.keys()):
        return _reject("案件レコードに未定義のトップレベルフィールドが含まれています。")

    if (has_in_vis_ov and not isinstance(raw_in_vis_ov, dict)) or (has_in_kf_ov and not isinstance(raw_in_kf_ov, dict)) or (has_in_shot_ov and not isinstance(raw_in_shot_ov, dict)) or (has_in_light_ov and not isinstance(raw_in_light_ov, str)):
        return _reject("visual_overrides / keyframe_overrides / shot_overrides / lighting_override の型が不正です。")

    if "research_provenance" in rec and rec["research_provenance"] is not None and not isinstance(rec["research_provenance"], dict):
        return _reject("research_provenance の型が不正です。")
    if "confirmed_facts" in rec and rec["confirmed_facts"] is not None and not isinstance(rec["confirmed_facts"], dict):
        return _reject("confirmed_facts の型が不正です。")
    if "ng_boundaries" in rec and rec["ng_boundaries"] is not None and not isinstance(rec["ng_boundaries"], dict):
        return _reject("ng_boundaries の型が不正です。")
    if "buying_objections" in rec and rec["buying_objections"] is not None:
        if not isinstance(rec["buying_objections"], list) or len(rec["buying_objections"]) > 12 or any(not isinstance(x, str) or not x.strip() or "<" in x or ">" in x for x in rec["buying_objections"]):
            return _reject("buying_objections の形式が不正または未置換文字列を含んでいます。")

    prod_raw_in = str(rec.get("product") or "")
    formal_raw_in = str(rec.get("formal_name") or prod_raw_in)
    brand_raw_in = str(rec.get("brand") or "")
    if any(re.search(r"[\r\n\u2028\u2029\v\f]", x_hdr) for x_hdr in (prod_raw_in, formal_raw_in, brand_raw_in)):
        return _reject("product / formal_name / brand に改行を含めることはできません。")
    prod = scrub_urls_from_raw_text(prod_raw_in).strip()
    if not prod or "<" in prod or ">" in prod:
        rec["product"] = ""
        return _reject("product（商品名）が未入力またはテンプレート未置換です。")
    rec["product"] = prod

    formal = scrub_urls_from_raw_text(str(rec.get("formal_name") or prod)).strip()
    if "<" in formal or ">" in formal or not formal:
        formal = prod
    brand = scrub_urls_from_raw_text(str(rec.get("brand") or "")).strip()
    if "<" in brand or ">" in brand:
        brand = ""
    rec["brand"] = brand

    prov = rec.get("research_provenance") if isinstance(rec.get("research_provenance"), dict) else {}
    if any(pk not in {"status", "status_label", "researched_at", "sources", "evidence_snippets"} for pk in prov.keys()):
        return _reject("research_provenance に未定義のフィールドが含まれています。")
    if ("sources" in prov and prov["sources"] is not None and (not isinstance(prov["sources"], list) or any(not isinstance(x, str) for x in prov["sources"]))) or (
        "evidence_snippets" in prov and prov["evidence_snippets"] is not None and (not isinstance(prov["evidence_snippets"], list) or any(not isinstance(x, str) for x in prov["evidence_snippets"]))
    ):
        return _reject("research_provenance.sources / evidence_snippets の形式が不正です。")
    for pk_str in ("status", "status_label", "researched_at"):
        if pk_str in prov and prov[pk_str] is not None and not isinstance(prov[pk_str], str):
            return _reject(f"research_provenance.{pk_str} の型が不正です。")
    clean_sources: list[str] = []
    for src in (prov.get("sources") or []):
        s_str = str(src or "").strip()
        if not s_str or "<" in s_str or ">" in s_str:
            continue
        if re.match(r"^https?://", s_str, re.I) and not is_safe_public_url(s_str)[0]:
            continue
        if s_str not in {"商品名のみ", "未特定"}:
            clean_sources.append(s_str)
    prov["sources"] = clean_sources

    clean_snips: list[str] = []
    for sn in (prov.get("evidence_snippets") or []):
        sn_str = scrub_urls_from_raw_text(str(sn or "")).strip()
        if not sn_str or "<" in sn_str or ">" in sn_str:
            continue
        if "特定できませんでした" in sn_str or "停止しています" in sn_str or "保留しています" in sn_str:
            continue
        clean_snips.append(sn_str)
    prov["evidence_snippets"] = clean_snips
    rec["research_provenance"] = prov

    facts_in = rec.get("confirmed_facts") if isinstance(rec.get("confirmed_facts"), dict) else {}
    allowed_fact_keys = {"price_display", "capacity_display", "technical_spec", "appearance_note", "verified_offer_text", "backing_specs"}
    if any(fk not in allowed_fact_keys for fk in facts_in.keys()):
        return _reject("confirmed_facts に未定義のフィールドが含まれています。")
    for fk in allowed_fact_keys:
        if fk in facts_in and facts_in[fk] is not None:
            if not isinstance(facts_in[fk], str):
                return _reject(f"confirmed_facts.{fk} の型が不正です。")
            if fk in {"price_display", "capacity_display"} and re.search(r"[\r\n\u2028\u2029\v\f]", facts_in[fk]):
                return _reject(f"confirmed_facts.{fk} に改行を含めることはできません。")
            facts_in[fk] = scrub_urls_from_raw_text(facts_in[fk]).strip()
            if "<" in facts_in[fk] or ">" in facts_in[fk]:
                if fk == "capacity_display":
                    facts_in[fk] = "未確認"
                elif fk == "price_display":
                    facts_in[fk] = "未確認（本文使用禁止）"
                else:
                    return _reject(f"confirmed_facts.{fk} に未置換のテンプレート文字列が含まれています。")
    if isinstance(rec.get("ng_boundaries"), dict):
        if any(nk not in {"banned_terms", "caution_note"} for nk in rec["ng_boundaries"].keys()):
            return _reject("ng_boundaries に未定義のフィールドが含まれています。")
        if "caution_note" in rec["ng_boundaries"] and rec["ng_boundaries"]["caution_note"] is not None:
            if not isinstance(rec["ng_boundaries"]["caution_note"], str):
                return _reject("ng_boundaries.caution_note の型が不正です。")
            rec["ng_boundaries"]["caution_note"] = scrub_urls_from_raw_text(rec["ng_boundaries"]["caution_note"]).strip()
        if "banned_terms" in rec["ng_boundaries"] and rec["ng_boundaries"]["banned_terms"] is not None:
            if not isinstance(rec["ng_boundaries"]["banned_terms"], list) or any(not isinstance(x, str) for x in rec["ng_boundaries"]["banned_terms"]):
                return _reject("ng_boundaries.banned_terms の形式が不正です。")

    raw_formal_before_enrich = formal
    base_title_ctx = f"{brand} {prod}".strip()
    mech_id = str(rec.get("container_mechanics") or "").strip()
    legal_id = str(rec.get("legal_class") or "").strip()

    snips_raw_early = "\n".join(_strip_snippet_label_prefix(s) for s in clean_snips)
    cap_in = str(facts_in.get("capacity_display") or "").strip()
    if "<" in cap_in or ">" in cap_in:
        cap_in = "未確認"
    if not cap_in or cap_in == "未確認":
        _, cap_extracted, _ = extract_price_and_specs(f"{formal}\n{snips_raw_early}", title_ctx=base_title_ctx)
        cap_extracted = filter_cap_disp_by_mechanics(cap_extracted, mech_id)
        if cap_extracted != "未確認":
            cap_in = cap_extracted
            facts_in["capacity_display"] = cap_in
    rec["confirmed_facts"] = facts_in

    # Probe immutable built-in flagship cases BEFORE variant enrichment (and with unit-stripping) so 'KINUI カームセブン 50ml' NEVER slips past!
    builtin_map = load_builtin_cases_map()
    builtin_probe_id = probe_builtin_flagship_id(
        prod,
        brand,
        raw_formal_before_enrich,
        explicit_case_id=str(rec.get("case_id") or "").strip(),
        builtin_map=builtin_map,
        r_brain=brain,
    )
    if builtin_probe_id in builtin_map:
        conflict_err = check_builtin_spec_conflict(
            builtin_probe_id,
            builtin_map[builtin_probe_id],
            brand,
            raw_formal_before_enrich,
            snips_raw_early,
            {"identity_confident": mech_id in brain["container_mechanics"], "container_mechanics": mech_id},
            cap_in or "未確認",
            legal_class=legal_id,
        )
        if conflict_err:
            rec["case_id"] = ""
            rec["product"] = ""
            return _reject(f"[BUILTIN_SPEC_CONFLICT] {conflict_err}")

    formal = enrich_formal_name_with_sku_variants(raw_formal_before_enrich, snips_raw_early, cap_in)
    rec["formal_name"] = formal
    rec["case_id"] = builtin_probe_id if builtin_probe_id in builtin_map else compute_sku_case_id(prod, brand, formal, allow_builtin_alias=False)

    incoming_readiness = str(rec.get("readiness") or "").strip()
    eps = rec.get("episodes") if isinstance(rec.get("episodes"), dict) else {}

    if (
        incoming_readiness in {"needs_evidence", "needs_identity", "locked"}
        or "<" in incoming_readiness
        or mech_id not in brain["container_mechanics"]
        or legal_id not in brain["legal_classes"]
        or not clean_sources
        or not clean_snips
        or not eps
    ):
        return _reject("根拠（sources / evidence_snippets）、法務区分、または物理メカニックが未確定（または保留状態）のため ready 解除を拒否しました。")

    mech_bp_ref = brain["container_mechanics"][mech_id]
    if "proof_profile" in case_rec and case_rec["proof_profile"] not in {None, "", mech_bp_ref["proof_profile"]}:
        return _reject("proof_profile が容器メカニックと矛盾しています。")
    if "rinse_mode" in case_rec and case_rec["rinse_mode"] not in {None, "", mech_bp_ref.get("rinse_mode", "n/a")}:
        return _reject("rinse_mode が容器メカニックと矛盾しています。")
    rec["proof_profile"] = mech_bp_ref["proof_profile"]
    rec["rinse_mode"] = mech_bp_ref.get("rinse_mode", "n/a")

    prov_st = str(prov.get("status") or "").strip()
    if prov_st not in {"", "text_researched", "url_researched", "url_and_reviews_researched", "muse_web_researched", "verified_primary"}:
        return _reject("research_provenance.status が不正です。")
    prov_ra = str(prov.get("researched_at") or "").strip()
    if prov_ra and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[ T][0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]+)?Z?)?)?", prov_ra):
        return _reject("research_provenance.researched_at の日時形式が不正です。")

    target_prod_ctx = f"{brand} {formal} {prod}".strip()
    legal_obj_ref = brain["legal_classes"][legal_id]
    canon_cat_label = f"{legal_obj_ref['label']} / {mech_bp_ref['label'].split('（')[0]}"
    caution_note_str = str((rec.get("ng_boundaries") or {}).get("caution_note") or "")
    caution_blob = "。\n".join(clean_snips) + "。\n" + caution_note_str
    banned = (rec.get("ng_boundaries") or {}).get("banned_terms") or []
    verified_offer = str(facts_in.get("verified_offer_text") or "").strip()
    price_in = str(facts_in.get("price_display") or "").strip()

    if builtin_probe_id in builtin_map:
        b_rec_ref = builtin_map[builtin_probe_id]
        b_cf = b_rec_ref.get("confirmed_facts") or {}
        b_vo_expected = str(b_cf.get("verified_offer_text") or "").strip()
        if verified_offer not in {"", b_vo_expected}:
            return _reject("内蔵一次検証案件の verified_offer_text が改ざんされています。")
        b_price_expected = str(b_cf.get("price_display") or "").strip()
        if price_in and price_in not in {b_price_expected, "未確認", "未確認（本文使用禁止）", "未確認（価格言及NG）"}:
            return _reject("内蔵一次検証案件の price_display が改ざんされています。")
        b_cap_expected = str(b_cf.get("capacity_display") or "").strip()
        if cap_in and cap_in not in {b_cap_expected, "未確認", "未確認（本文言及なし）"}:
            return _reject("内蔵一次検証案件の capacity_display が改ざんされています。")
        if str(facts_in.get("technical_spec") or "").strip() != str(b_cf.get("technical_spec") or "").strip():
            return _reject("内蔵一次検証案件の confirmed_facts.technical_spec が改ざんされています。")
        b_ng = b_rec_ref.get("ng_boundaries") or {}
        if caution_note_str and caution_note_str != str(b_ng.get("caution_note") or ""):
            return _reject("内蔵一次検証案件の ng_boundaries.caution_note が改ざんされています。")
        if banned and list(banned) != list(b_ng.get("banned_terms") or []):
            return _reject("内蔵一次検証案件の ng_boundaries.banned_terms が改ざんされています。")
        if facts_in.get("backing_specs") and str(facts_in.get("backing_specs")).strip() != str(b_cf.get("backing_specs") or "").strip():
            return _reject("内蔵一次検証案件の confirmed_facts.backing_specs が改ざんされています。")
        if facts_in.get("appearance_note") and str(facts_in.get("appearance_note")).strip() != str(b_cf.get("appearance_note") or "").strip():
            return _reject("内蔵一次検証案件の confirmed_facts.appearance_note が改ざんされています。")
        if rec.get("buying_objections") and list(rec.get("buying_objections")) != list(b_rec_ref.get("buying_objections") or []):
            return _reject("内蔵一次検証案件の buying_objections が改ざんされています。")
        b_prov_sl = str((b_rec_ref.get("research_provenance") or {}).get("status_label") or "").strip()
        if prov.get("status_label") and str(prov["status_label"]).strip() not in {
            b_prov_sl, "商品説明・口コミ原文リサーチ済", "Muse Web検索リサーチ済", "Muse Web検索リサーチ済（公式＋口コミ横断）"
        }:
            return _reject("内蔵一次検証案件の research_provenance.status_label が改ざんされています。")
        if rec.get("printed_label_keep") and str(rec["printed_label_keep"]).strip() != str(b_rec_ref.get("printed_label_keep") or "").strip():
            return _reject("内蔵一次検証案件の printed_label_keep が改ざんされています。")
        if rec.get("sku_key") and str(rec["sku_key"]).strip() != str(b_rec_ref.get("sku_key") or "").strip():
            return _reject("内蔵一次検証案件の sku_key が改ざんされています。")
        rec.setdefault("ng_boundaries", {})["caution_note"] = str(b_ng.get("caution_note") or "")
        rec["category_label"] = str(b_rec_ref.get("category_label") or canon_cat_label)
        if b_rec_ref.get("printed_label_keep"):
            rec["printed_label_keep"] = str(b_rec_ref["printed_label_keep"])
        if b_rec_ref.get("sku_key"):
            rec["sku_key"] = str(b_rec_ref["sku_key"])
    else:
        prov_sl = str(prov.get("status_label") or "").strip()
        if prov_sl and not re.fullmatch(r"(?:商品説明・口コミ原文リサーチ済|Muse Web検索リサーチ済(?:（公式＋口コミ横断）)?|URL(?:＋原文|自動)リサーチ済(?:（(?:direct_html|jina_reader)）)?)", prov_sl):
            return _reject("research_provenance.status_label が不正です。")
        allowed_bt_set: set[str] = {"第1位", "ランキング1位", "No.1", "治る", "消える", "絶対", "必ず"}
        for lo_bt in brain["legal_classes"].values():
            allowed_bt_set.update(lo_bt.get("banned_terms") or [])
        for bc_bt in builtin_map.values():
            allowed_bt_set.update(((bc_bt.get("ng_boundaries") or {}).get("banned_terms")) or [])
        for bt_it in banned:
            bts = str(bt_it or "").strip()
            if not bts or "<" in bts or ">" in bts:
                return _reject("ng_boundaries.banned_terms に空または未置換文字列が含まれています。")
            if bts not in allowed_bt_set:
                if len(bts) > 14 or re.search(r"[。！？!?0-9０-９]", bts) or OFFER_WORD_RE.search(bts) or re.search(r"水|油|解凍|朝|夜", bts):
                    return _reject("ng_boundaries.banned_terms に不正な説明文または条件が混入しています。")

        if verified_offer and not is_verified_offer_grounded(verified_offer, clean_snips, "", builtin_map, banned, target_prod_ctx):
            return _reject("confirmed_facts.verified_offer_text が根拠原文で確認できません。")

        snips_raw_caut = "\n".join(_strip_snippet_label_prefix(s) for s in clean_snips)
        snips_corr_caut = strip_negated_correction_spans(snips_raw_caut)
        srcs_in_list = [str(x or "") for x in (prov.get("sources") or [])]
        m_src_chars = re.search(r"原文\((\d+)字\)", " ".join(srcs_in_list))
        if m_src_chars and len(clean_snips) < 8:
            rec_src_len = int(m_src_chars.group(1))
            stripped_sn_list = [_strip_snippet_label_prefix(s) for s in clean_snips if _strip_snippet_label_prefix(s)]
            sn_accounted_len = sum(len(x) for x in stripped_sn_list) + len(stripped_sn_list)
            has_snip_derived_spec = (
                (price_in and not price_in.startswith("未確認"))
                or (
                    cap_in
                    and not cap_in.startswith("未確認")
                    and (cap_in in snips_raw_caut or cap_in in _norm_cap_numeric_str(snips_raw_caut))
                )
            )
            if has_snip_derived_spec and (rec_src_len - sn_accounted_len) >= 7:
                return _reject("根拠原文の文字数記録に対し見出し・帰属文が欠落した不完全な根拠データのため受理できません。")
        if (
            REFILL_VARIANT_WORD_RE.search(raw_formal_before_enrich)
            and not REFILL_VARIANT_WORD_RE.search(prod)
            and not _evidence_identifies_target_as_refill(snips_corr_caut)
        ):
            return _reject("formal_name に根拠原文で本品と確定できない『詰め替え・レフィル』表記が混入しています。")

        ex_price_caut, ex_cap_caut_raw, _ = extract_price_and_specs(
            f"{raw_formal_before_enrich}\n{snips_raw_caut}",
            title_ctx=base_title_ctx,
        )
        _, cap_conflict_caut, _ = extract_target_product_capacity(
            f"{raw_formal_before_enrich}\n{snips_corr_caut}",
            has_title_head=True,
            title_ctx=base_title_ctx,
        )
        if cap_conflict_caut:
            return _reject("商品名・formal_name の容量と根拠原文の本品内容量が矛盾しています。")
        ex_cap_caut = filter_cap_disp_by_mechanics(ex_cap_caut_raw, mech_id)
        allowed_cap_toks = {_normalize_qty_token(pt.strip()) for pt in ex_cap_caut.split("/") if pt.strip() and pt.strip() != "未確認"}

        if price_in and price_in not in {"未確認", "未確認（本文使用禁止）", "未確認（価格言及NG）"}:
            if PHARMA_NG_RE.search(price_in) or re.search(r"無料|むりょう|タダ|ただ|無償|(?<![0-9０-９,，.])[0０]\s*円|一銭|お代|代金|半額|はんがく|半値|分の|割引|わりびき|値引き|値下げ|返金|へんきん|お戻し|返品|交換|新品|保証|ほしょう|セール|特典|プレゼント|クーポン|締め切り|締切|今夜|今晩|在庫|ラスト|残り|終了", price_in):
                return _reject("confirmed_facts.price_display に未確認の無料・割引・保証等の販売条件が含まれています。")
            if not re.fullmatch(r"[1-9][0-9]{0,2}(?:,[0-9]{3})*円(?:（税込）)?", price_in):
                return _reject("confirmed_facts.price_display の価格形式が不正です。")
            if ex_price_caut.startswith("未確認") or price_in.replace("（税込）", "") != ex_price_caut.replace("（税込）", ""):
                return _reject("confirmed_facts.price_display が根拠原文・商品名で確認できる価格と一致しません。")

        # P0-1: Prevent cooking water/oil, outer-box/shipping/unit weights, refill/sample/accessory capacities, or appliance/box dimensions from leaking into product, formal_name, or capacity_display
        m_trail_bare_int = re.search(r"[\s　]([0-9]+)$", raw_formal_before_enrich)
        if m_trail_bare_int:
            tb_int = m_trail_bare_int.group(1)
            if not re.search(rf"(?<![0-9.]){re.escape(tb_int)}(?![0-9.])", f"{prod}\n{brand}\n{snips_raw_caut}"):
                return _reject(f"formal_name 末尾に根拠および product で確認できない端数・欠損数値（{tb_int}）が残存しています。")
        cap_tok_scan_re = re.compile(
            r"(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱∶×✕✖\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉万千百十億])(?:[1-9][0-9]{0,5}(?:\.[0-9]+)?|0\.[0-9]*[1-9][0-9]*)\s*(?:mAh|ml|mL|L|cc|mg|g|kg|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本セット|個セット|点セット|袋セット|cm|センチ|mm|メートル|m)(?![A-Za-z])",
            re.I,
        )
        snips_num_norm = _norm_cap_numeric_str(snips_corr_caut)
        snips_scrubbed_cap = scrub_text_for_product_capacity(snips_corr_caut, has_title_head=False, title_ctx=base_title_ctx)
        raw_snip_cap_toks = {_normalize_qty_token(m.group(0)) for m in cap_tok_scan_re.finditer(snips_num_norm)}
        kept_snip_cap_toks = {_normalize_qty_token(m.group(0)) for m in cap_tok_scan_re.finditer(snips_scrubbed_cap)}
        non_prod_only_qtys = raw_snip_cap_toks - kept_snip_cap_toks
        incompat_cap_rx = INCOMPAT_MECH_CAP_RE.get(mech_id)

        for nm_lbl, nm_val in (("product", prod), ("formal_name", raw_formal_before_enrich)):
            nm_val_norm = _norm_cap_numeric_str(nm_val)
            if _has_malformed_sep_cap(nm_val_norm):
                return _reject(f"{nm_lbl} に桁区切り形式が不正な容量・寸法表記が含まれています。")
            for fm_cap_m in cap_tok_scan_re.finditer(nm_val_norm):
                fm_tok_n = _normalize_qty_token(fm_cap_m.group(0))
                if fm_tok_n in non_prod_only_qtys:
                    return _reject(f"{nm_lbl} に調理分量または非商品重量・寸法（{fm_cap_m.group(0)}）が混入しています。")
                if incompat_cap_rx and incompat_cap_rx.search(fm_tok_n):
                    return _reject(f"{nm_lbl} の容量・寸法単位（{fm_cap_m.group(0)}）が容器メカニックと不整合です。")
                if nm_lbl == "formal_name" and fm_tok_n not in allowed_cap_toks:
                    return _reject(f"formal_name の容量・寸法（{fm_cap_m.group(0)}）が根拠原文・商品名で確認できません。")

        if cap_in and cap_in not in {"未確認", "未確認（本文言及なし）"}:
            if _has_malformed_sep_cap(_norm_cap_numeric_str(cap_in)):
                return _reject(f"confirmed_facts.capacity_display（{cap_in}）の数値形式が不正です。")
            cap_parts = [pt.strip() for pt in cap_in.split("/") if pt.strip()]
            if not cap_parts:
                return _reject("confirmed_facts.capacity_display が空または不正です。")
            for cpt in cap_parts:
                cpt_n = _normalize_qty_token(cpt)
                if cpt_n in non_prod_only_qtys or cpt_n not in allowed_cap_toks:
                    return _reject(f"confirmed_facts.capacity_display（{cpt}）が根拠原文・商品名で確認できる商品内容量と一致しません。")
                if incompat_cap_rx and incompat_cap_rx.search(cpt_n):
                    return _reject(f"confirmed_facts.capacity_display（{cpt}）の単位が商品種別と不整合です。")

        exp_plk = f"Keep exact printed typography on @Image1 unaltered (do not substitute spoken shorthand '{prod}')"
        if rec.get("printed_label_keep") and str(rec["printed_label_keep"]).strip() != exp_plk:
            return _reject("printed_label_keep が正規定義と一致しません。")
        exp_sku_key = f"{brand.lower()}::{formal.lower()}::{(cap_in or '未確認').lower()}"
        if rec.get("sku_key") and str(rec["sku_key"]).strip() != exp_sku_key:
            return _reject("sku_key が商品仕様・内容量と一致しません。")
        rec["printed_label_keep"] = exp_plk
        rec["sku_key"] = exp_sku_key

        wo_caut = parse_skillet_water_oil_rules(snips_raw_caut)
        allow_steam_caut = bool(re.search(r"蒸し焼き|蓋|フタ|ふた", snips_corr_caut))
        allow_oil_pour_caut = bool(re.search(rf"{COOKING_OIL_TOK_PAT}[^。、]*?(?:入れ|加え)", snips_corr_caut))
        has_active_wo_caut = (not wo_caut.get("ambiguous")) and (
            wo_caut["needs_water"] or wo_caut["water_free"] or wo_caut["needs_oil"] or wo_caut["oil_free"]
        )
        caut_qty_re = re.compile(
            r"(?P<spoon>大さじ|小さじ)\s*(?P<snum>[0-9０-９一二三./／\sと]+)\s*(?P<scup>杯)?(?P<smod>半)?|"
            r"(?P<pre>約|およそ)?\s*(?P<num>[0-9０-９./／\sと]+)\s*(?P<unit>ml|mL|cc|カップ半|カップ|g|kg|秒|分|時間|杯|滴)(?P<umod>半)?",
            re.I,
        )
        morning_ban_c = bool(
            re.search(
                r"(?:朝|メイク前|日中|ファンデ)[^。！？!?\n]{0,48}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|(?:使う|使用する)ことは?でき|避けて|禁止|不可|不向き|向きません|向かない|向いてい|おすすめしません|推奨しません|よれ(?:ます|てしま|まし|た|る)|ベタつ(?:きが残|きます|きまし|いた))|夜しか使え|夜専用|夜のみ(?:使|使用)",
                snips_raw_caut,
            )
        )
        night_ban_c = bool(
            re.search(
                r"(?:夜|寝る前|就寝前)[^。！？!?\n]{0,36}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|避けて|禁止|不可|不向き)|朝しか使え|朝専用|朝のみ(?:使|使用)",
                snips_raw_caut,
            )
        )
        bed_short_ban_c = bool(
            re.search(
                r"(?:ベッド|枕元|寝室)[^。！？!?\n]{0,28}(?:届か(?:ない|ず)|届きません|短(?:い|く|すぎ)|使え(?:ない|ません)|不向き|無理)",
                snips_raw_caut,
            )
        )
        snips_join_caut = "\n".join(clean_snips)

        # Grounded quantity set & multiplicity map for 5-pillar verification of confirmed_facts & buying_objections
        aux_qty_mod_tail = r"(?:半|(?:と|の)?(?:半分|半量)|弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|近く|ちょっと|ちょい|ずつ|(?:を)?[0-9０-９一二三]+回|(?:と|＋|\+)(?:少々|少し)|に満たない|を超えない|まで|より(?:少な|多|控え)|の?[0-9０-９一二三]+倍)"
        aux_qty_num_core = (
            r"[0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+(?:\.[0-9０-９]+)?|"
            r"[0-9０-９]+(?:\s*と\s*|[^\S\r\n]+)[0-9０-９,，]+\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，]+|"
            r"[0-9０-９一二三\u00bc-\u00be\u2150-\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]+(?:\.[0-9０-９]+|\s*[/／⁄∕÷⧸╱]\s*[0-9０-９,，₀₁₂₃₄₅₆₇₈₉]+)?"
        )
        aux_fact_qty_re = re.compile(
            rf"(?P<spoon>大さじ|小さじ)\s*(?P<snum>{aux_qty_num_core})\s*(?P<scup>杯)?(?P<smod>{aux_qty_mod_tail})?|"
            rf"(?P<pre>約|およそ|最大|最小|最低|上限|下限)?\s*(?P<num>{aux_qty_num_core})\s*(?P<unit>ml|mL|L(?![A-Za-z])|cc|カップ|mg(?![A-Za-z])|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間|秒|分|本|杯|滴|mAh|Wh|W(?![A-Za-z])|円|日間|日(?!の終わり|中|常|頃|本)|ヶ月|か月|カ月|年間|年|[%％]|倍|割)(?P<umod>{aux_qty_mod_tail})?",
            re.I,
        )

        def _aux_canon_qkey(qm_a: re.Match[str]) -> str:
            qka = _normalize_qty_token(qm_a.group(0))
            if qm_a.group("spoon") and not qm_a.group("smod") and not (qka.endswith("杯") or qka.endswith("杯半")):
                qka += "杯"
            return qka

        verified_price_str = price_in if (price_in and not price_in.startswith("未確認")) else ""
        fact_qty_src = _norm_cap_numeric_str(
            strip_negated_correction_spans(
                "\n".join([prod, raw_formal_before_enrich, brand, snips_raw_caut, verified_offer, verified_price_str])
            )
        )
        fact_qty_set: set[str] = set()
        fact_qty_counts: dict[str, int] = {}
        for sqm_f in aux_fact_qty_re.finditer(fact_qty_src):
            qf0 = _normalize_qty_token(sqm_f.group(0))
            fact_qty_set.add(qf0)
            if sqm_f.group("spoon") and not sqm_f.group("smod"):
                bsp_f = re.sub(r"杯$", "", qf0)
                fact_qty_set.add(bsp_f)
                fact_qty_set.add(bsp_f + "杯")
            ck_f0 = _aux_canon_qkey(sqm_f)
            fact_qty_counts[ck_f0] = fact_qty_counts.get(ck_f0, 0) + 1

        aux_hard_neg_re = re.compile(r"ない|ません|ず(?!つ)|ぬ|なくて|ないで|じゃな|ではな|不要|不必要|禁止|不可|非対応")
        sn_after_relief = NEGATED_DEFECT_RELIEF_RE.sub(" ", snips_raw_caut)
        sn_has_hard_neg = bool(aux_hard_neg_re.search(sn_after_relief))
        sn_has_defect = bool(UNNEGATED_DEFECT_PRED_RE.search(sn_after_relief))
        aux_ground_str = "\n".join([
            prod, raw_formal_before_enrich, formal, _norm_cap_numeric_str(formal),
            brand, snips_join_caut, _norm_cap_numeric_str(snips_join_caut),
            canon_cat_label, cap_in,
            verified_price_str, verified_price_str.replace("（税込）", "").replace(",", ""), verified_offer,
        ])
        aux_allow_toks = {
            "税込", "税抜", "定価", "通常価格", "販売価格", "価格", "内容量", "容量",
            "公式", "正規品", "仕様", "特徴", "口コミ", "レビュー", "説明", "未確認", "未特定",
        }
        aux_allow_hira = {
            "です", "ます", "ました", "てい", "ている", "ていま", "ています", "くださ", "ください",
            "でき", "できる", "できます", "から", "ので", "ため", "だけ", "のみ", "など",
            "について", "として", "による", "および", "または",
        }

        def _verify_aux_fact_field(
            f_raw: str,
            fld_name: str,
            require_wo_if_active: bool = False,
            allow_anker_225w: bool = False,
        ) -> tuple[bool, str]:
            if allow_anker_225w and f_raw == "22.5W" and mech_id == "plug_in_powerbank" and "Anker Nano Power Bank" in formal:
                return True, ""
            f_norm_in = _norm_cap_numeric_str(f_raw)
            for mf_str_aux in _find_malformed_sep_caps(f_norm_in):
                if mf_str_aux not in fact_qty_src:
                    return False, f"フィールド '{fld_name}' に桁区切り形式が不正な数値（{mf_str_aux}）が含まれています。"
            f_s = f_norm_in.replace(verified_offer, " ") if verified_offer else f_norm_in
            if verified_price_str:
                p_base_s = verified_price_str.replace("（税込）", "")
                f_s = f_s.replace(verified_price_str, " ").replace(p_base_s, " ").replace(p_base_s.replace(",", ""), " ")
            f_corr = strip_negated_correction_spans(f_s)

            # Pillar 1: Grounded quantity set & multiplicity check (runs BEFORE offer-word scrub so every yen/weight/volume token is verified!)
            seen_q_cnt: dict[str, int] = {}
            for qm_f in aux_fact_qty_re.finditer(f_corr):
                if qm_f.group("spoon"):
                    if _normalize_qty_token(qm_f.group(0)) not in fact_qty_set:
                        return False, f"フィールド '{fld_name}' の数値・分量（{qm_f.group(0).strip()}）が根拠原文で確認できません。"
                else:
                    nn_f = qm_f.group("num").translate(str.maketrans("０１２３４５６７８９一二三／．", "0123456789123/."))
                    un_f = qm_f.group("unit")
                    if not (not qm_f.group("pre") and not qm_f.group("umod") and nn_f == "1" and un_f in {"枚", "滴", "本", "回", "日", "個"}):
                        if _normalize_qty_token(qm_f.group(0)) not in fact_qty_set:
                            return False, f"フィールド '{fld_name}' の数値・分量（{qm_f.group(0).strip()}）が根拠原文で確認できません。"
                ck_f = _aux_canon_qkey(qm_f)
                seen_q_cnt[ck_f] = seen_q_cnt.get(ck_f, 0) + 1
                allow_qf = fact_qty_counts.get(ck_f, 0)
                if allow_qf == 0 and ck_f in {"1枚", "1滴", "1本", "1回", "1日", "1個"}:
                    allow_qf = 1
                if seen_q_cnt[ck_f] > allow_qf:
                    return False, f"フィールド '{fld_name}' の分量・数量（{qm_f.group(0).strip()}）が根拠原文の出現回数を超えて重複しています。"

            f_s_offer = f_s
            if fld_name == "confirmed_facts.backing_specs":
                f_s_offer = re.sub(
                    r"(?:販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|参考価格|希望小売価格|メーカー希望小売価格|価格|お値段|送料(?:別|別途)?|配送料|郵送料|発送料|クール便|冷凍便|冷蔵便|代引き?手数料|手数料|単価)\s*[0-9,，.\s]*[。、\n]+\s*([1-9][0-9,，]*\s*円)",
                    lambda m_y0: " " if _normalize_qty_token(m_y0.group(1)) in fact_qty_set else m_y0.group(0),
                    f_s_offer,
                )
                f_s_offer = re.sub(
                    r"(?:販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|参考価格|希望小売価格|メーカー希望小売価格|価格|送料(?:別|別途)?|配送料|郵送料|発送料|クール便|冷凍便|冷蔵便|代引き?手数料|手数料|単価)?\s*(?:は|が|も|別途|:|：|、|，)?\s*(?:税込\s*|税抜\s*|約\s*|およそ\s*)?([1-9１-９][0-9０-９,，]*\s*円)(?:\s*[（(]税込[)）])?",
                    lambda m_y: " " if _normalize_qty_token(m_y.group(1)) in fact_qty_set else m_y.group(0),
                    f_s_offer,
                )
                for gw_p in ("販売価格", "通常価格", "定価", "参考価格", "希望小売価格", "メーカー希望小売価格", "送料無料", "送料込み"):
                    if gw_p in snips_raw_caut:
                        f_s_offer = f_s_offer.replace(gw_p, " ")
            f_ph = f_s.replace("必ず", " ") if "必ず" in snips_raw_caut else f_s
            if (
                PHARMA_NG_RE.search(f_ph)
                or DISCLAIMER_NG_RE.search(f_s)
                or OFFER_WORD_RE.search(f_s_offer)
                or SPACED_KANA_OBFUSC_RE.search(f_s)
                or BAD_ROLE_INVERSION_RE.search(f_s)
                or MISMATCHED_DIM_QTY_RE.search(f_s)
            ):
                return False, f"フィールド '{fld_name}' に未確認の販売条件・主語反転・単位不整合または規約NG表現が含まれています。"

            # Pillar 2: Quantity-owner & dimension-unit binding (scrub already-verified non-cooking product/packaging/unit/nutrition weights first)
            f_own = re.sub(r"加水量?|差し水", "水", _norm_cap_numeric_str(f_corr))
            if cap_in and not cap_in.startswith("未確認"):
                for cpt_o in cap_in.split("/"):
                    cpt_os = cpt_o.strip()
                    if cpt_os:
                        f_own = re.sub(rf"(?:内容量|総重量|正味量|正味重量|内容重量)\s*[:：はがも]?\s*{re.escape(cpt_os)}", " ", f_own)
            f_own = re.sub(
                r"(?:梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|空き?瓶|空き?容器|空き?ボトル|空き?缶|空き?箱|容器|ボトル|瓶|缶|箱|"
                r"内容量|正味量|正味重量|内容重量|総重量|本体重量|商品重量|製品重量|本品|この商品|当商品|商品|本体|現品|"
                r"通常(?:サイズ|品)?|標準サイズ|レギュラー(?:サイズ|品)?|大容量(?:サイズ)?|お試し(?:サイズ)?|トライアル(?:サイズ)?|"
                r"詰め替え(?:用)?|詰替(?:用)?|レフィル|リフィル|サンプル|試供品|おまけ|特典|付属(?:品)?|同梱(?:品)?|別売(?:り)?|"
                r"(?:1|一)(?:個|粒|枚|本|包|袋|切れ|切|食|人前)|栄養成分(?:表示)?|"
                r"たんぱく質|タンパク質|蛋白質|脂質|炭水化物|糖質|糖類|食物繊維|食塩相当量|塩分(?:相当量)?|ナトリウム|鉄分|カルシウム)"
                r"[^。、！？!?\n]{0,20}?[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:kg|g|mg)(?![A-Za-z])|"
                r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*(?:kg|g|mg)(?![A-Za-z])\s*(?:[（(]\s*(?:梱包|発送|配送|外箱|化粧箱|パッケージ|容器|風袋|詰め替え|サンプル)[^）)]*[）)]|[）)]*\s*(?:あたり|当たり|につき|単価|入り|入))",
                " ",
                f_own,
                flags=re.I,
            )
            ok_fo, err_fo = _verify_fail_closed_wo_qty_ownership_core(f_own, wo_caut, caut_qty_re, mech_id, fld_name)
            if not ok_fo:
                return False, err_fo

            # Pillar 3: Cooking action verb compatibility + domain restrictions + polarity guards
            ok_fa, err_fa = _verify_cooking_action_polarity_core(f_corr, wo_caut, allow_oil_pour_caut, fld_name, check_polarity=False)
            if not ok_fa:
                return False, err_fa
            if (wo_caut["needs_water"] or wo_caut["needs_oil"]) and re.search(r"(?:並べて|そのまま|フライパン(?:で|に|へ)|家で)\s*焼くだけ|(?:^|[、。！？!?\s]|[はがも])焼くだけ", f_corr):
                return False, f"フィールド '{fld_name}' が必須の加水・油工程に対し『焼くだけ』と矛盾しています。"
            if morning_ban_c:
                mc_f = re.sub(
                    r"(?:朝|メイク前|化粧前|日中)[^。！？!?]{0,48}(?:使用しないで|使わないで|(?<!しか)使え(?:ない|ず|ません)|使わ(?:ない|ず)|使用でき(?:ない|ず|ません)|(?:使う|使用する)ことは?でき(?:ない|ず|ません)|避け|禁止|不可|NG|不向き|向きません|向かない|向いてい(?:ません|ない)|おすすめしません|推奨しません|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)|朝訴求(?:と昼光演出)?(?:を|と)?(?:禁止|全面遮断|遮断)|昼光演出(?:を|も)?(?:禁止|全面遮断|遮断)",
                    " ",
                    f_corr,
                )
                if re.search(r"朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中|いつでも|一日中|24時間", mc_f):
                    return False, f"フィールド '{fld_name}' の使用時間帯が朝使用NG・夜限定根拠と矛盾しています。"
            if night_ban_c and re.search(r"夜|寝る前|就寝前|毎晩", f_corr):
                nc_f = re.sub(r"(?:夜|寝る前|就寝前)[^。！？!?]{0,36}(?:使用しないで|使わないで|(?<!しか)使え(?:ない|ず|ません)|使わ(?:ない|ず)|使用でき(?:ない|ず|ません)|(?:使う|使用する)ことは?でき(?:ない|ず|ません)|避け|禁止|不可|NG|不向き)", " ", f_corr)
                if re.search(r"夜|寝る前|就寝前|毎晩", nc_f):
                    return False, f"フィールド '{fld_name}' の使用時間帯が夜使用NG・朝限定根拠と矛盾しています。"
            if bed_short_ban_c and re.search(r"ベッド|枕元|寝返り|寝室", f_corr):
                for bs_sent in [x.strip() for x in re.split(r"[。！？!?\n]+", f_corr) if x.strip()]:
                    if re.search(r"ベッド|枕元|寝返り|寝室", bs_sent) and not re.search(r"届か|届きません|短|使え(?:ない|ず|ません)|避け|使わず|不向き|無理", bs_sent):
                        return False, f"フィールド '{fld_name}' が短いケーブルの寝室不使用制約と矛盾しています。"
            if "極端に厚い" in snips_raw_caut:
                if re.search(r"ケース.{0,14}(?:当たる|干渉)|厚い.{0,12}(?:当たる|干渉)", f_corr) and "極端に厚い" not in f_corr:
                    return False, f"フィールド '{fld_name}' でケース干渉条件（『極端に厚い』）が省略・拡大されています。"
                if re.search(r"干渉(?:し(?:ない|ません)|せず|なし)", f_corr):
                    return False, f"フィールド '{fld_name}' がケース干渉の注意根拠と矛盾しています。"
            if mech_id == "plug_in_powerbank" and re.search(r"(?:パソコン|PC|充電器|コンセント|アダプタ)に挿|(?:スマホ|スマートフォン|iPhone)から|(?:スマホ|スマートフォン|iPhone)を[^。、]{0,12}(?:端子|本体|モバイルバッテリー|充電器)に挿|入力専用|(?:本体|バッテリー)を充電", f_corr):
                return False, f"フィールド '{fld_name}' の給電方向が直挿しモバイルバッテリー根拠と矛盾しています。"
            for loc_f in ("冷蔵庫", "冷蔵室", "常温", "室温", "自然解凍"):
                if (loc_f + "で") in f_corr and loc_f not in snips_corr_caut:
                    return False, f"フィールド '{fld_name}' の場所条件（{loc_f}で）が根拠原文と一致しません。"
            if "解凍" in snips_corr_caut:
                if re.search(r"解凍(?:せず|しないで|なし|不要|いらず)", f_corr):
                    return False, f"フィールド '{fld_name}' が必須の解凍工程を否定しています。"
                if "解凍" not in f_corr and (require_wo_if_active or re.search(r"(?:お皿に出|切り分け|袋から出|箱から出|そのまま食べ)", f_corr)):
                    return False, f"フィールド '{fld_name}' に必須の解凍工程が欠落しています。"
            if "解凍" in f_corr:
                if len(re.findall(r"解凍", f_corr)) > 1:
                    return False, f"フィールド '{fld_name}' に解凍工程の重複記載が含まれています。"
                m_thd_f = re.search(r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*時間(?:半)?", snips_corr_caut)
                if m_thd_f and _normalize_qty_token(m_thd_f.group(0)) not in _normalize_qty_token(f_corr):
                    return False, f"フィールド '{fld_name}' に解凍時間の指定が根拠原文から欠落しています。"
                m_thl_f = re.search(r"(冷蔵庫|冷蔵室|常温|室温|自然解凍)で", snips_corr_caut)
                if m_thl_f and (m_thl_f.group(1) + "で") not in f_corr:
                    return False, f"フィールド '{fld_name}' に解凍場所の指定が根拠原文から欠落しています。"
            f_after_rel = NEGATED_DEFECT_RELIEF_RE.sub(" ", f_corr)
            if not sn_has_hard_neg and aux_hard_neg_re.search(f_after_rel):
                return False, f"フィールド '{fld_name}' に根拠原文にない否定・不使用・非対応条件が含まれています。"
            if not sn_has_defect and UNNEGATED_DEFECT_PRED_RE.search(f_after_rel):
                return False, f"フィールド '{fld_name}' に根拠原文にない欠陥・不具合主張が含まれています。"

            # Pillar 4: Mandatory cooking step completeness via full clause-aware rule equivalence
            if (require_wo_if_active and has_active_wo_caut) or (
                has_active_wo_caut
                and (
                    WO_OR_FRY_PROC_MENTION_RE.search(_strip_pure_wo_meta_phrases_core(f_corr, prod, formal))
                    or bool(re.search(r"水も油も|(?:お?水|加水|油)[^。！？!?]{0,16}(?:不要|不必要|なし|無し|いらず|使わ)", f_corr))
                )
            ):
                wo_f = parse_skillet_water_oil_rules(f_raw)
                if not _wo_rules_equal(wo_f, wo_caut):
                    return False, f"フィールド '{fld_name}' の加水・油条件が根拠原文の必須調理条件と一致しません。"

            # Pillar 5: 100% content-token & hiragana-run grounding
            for ctk_f in PURE_CONTENT_TOK_RE.findall(f_s):
                if ctk_f not in aux_allow_toks and _normalize_qty_token(ctk_f) not in fact_qty_set and ctk_f not in aux_ground_str:
                    return False, f"フィールド '{fld_name}' に根拠原文で確認できない記述（『{ctk_f}』）が含まれています。"
            for hr_f in HIRA_RUN_RE.findall(f_s):
                if hr_f not in aux_allow_hira and hr_f not in aux_ground_str:
                    return False, f"フィールド '{fld_name}' に根拠原文で確認できないひらがな記述（『{hr_f}』）が含まれています。"
            return True, ""

        for fld_name, fld_val in (
            ("product", prod),
            ("brand", brand),
            ("formal_name", formal),
            ("category_label", str(rec.get("category_label") or "")),
            ("capacity_display", str(facts_in.get("capacity_display") or "")),
        ):
            fv_s = fld_val.replace(verified_offer, " ") if verified_offer else fld_val
            if (
                PHARMA_NG_RE.search(fv_s)
                or DISCLAIMER_NG_RE.search(fv_s)
                or OFFER_WORD_RE.search(fv_s)
                or SPACED_KANA_OBFUSC_RE.search(fv_s)
                or BAD_ROLE_INVERSION_RE.search(fv_s)
                or MISMATCHED_DIM_QTY_RE.search(fv_s)
            ):
                return _reject(f"フィールド '{fld_name}' に未確認の販売条件・主語反転・単位不整合または規約NG表現が含まれています。")
            ok_f_ap, err_f_ap = _verify_cooking_action_polarity_core(
                fv_s,
                wo_caut,
                allow_oil_pour_caut,
                fld_name,
                check_polarity=fld_name in {"product", "brand", "formal_name"},
            )
            if not ok_f_ap:
                return _reject(err_f_ap)

        bs_val = str(facts_in.get("backing_specs") or "").strip()
        if bs_val and bs_val not in {"未確認", "未確認（仕様暗唱禁止）"}:
            ok_bs, err_bs = _verify_aux_fact_field(bs_val, "confirmed_facts.backing_specs", require_wo_if_active=True)
            if not ok_bs:
                return _reject(err_bs)
            bs_sents_check = [x.strip() for x in re.split(r"[。！？!?\n\r]+", bs_val) if x.strip()]
            if _has_sequential_claim_retraction(bs_sents_check, target_prod_ctx):
                return _reject("confirmed_facts.backing_specs 内の特徴・口コミが誤り・撤回・他商品情報として否定されています。")

        ts_val = str(facts_in.get("technical_spec") or "").strip()
        if ts_val:
            ok_ts, err_ts = _verify_aux_fact_field(ts_val, "confirmed_facts.technical_spec", require_wo_if_active=False, allow_anker_225w=True)
            if not ok_ts:
                return _reject(err_ts)

        ap_val = str(facts_in.get("appearance_note") or "").strip()
        canon_ap_full = f"{mech_bp_ref['label']}（@Image1 実物写真の形状・印字を不変ロック）"
        ap_rem_val = ap_val.replace(canon_ap_full, "").replace(mech_bp_ref["label"], "").strip()
        if ap_rem_val and ap_rem_val not in {"未特定"}:
            ok_ap_v, err_ap_v = _verify_aux_fact_field(ap_rem_val, "confirmed_facts.appearance_note", require_wo_if_active=False)
            if not ok_ap_v:
                return _reject(err_ap_v)

        canon_bo_set = set(mech_bp_ref.get("buying_objections") or [])
        if isinstance(rec.get("buying_objections"), list):
            for idx_bo, bo_val in enumerate(rec["buying_objections"]):
                bo_str = str(bo_val or "").strip()
                if bo_str not in canon_bo_set:
                    ok_bo, err_bo = _verify_aux_fact_field(bo_str, f"buying_objections[{idx_bo}]", require_wo_if_active=False)
                    if not ok_bo:
                        return _reject(err_bo)

        caut_scrub = caution_note_str.replace(verified_offer, " ") if verified_offer else caution_note_str
        if DISCLAIMER_NG_RE.search(caut_scrub) or OFFER_WORD_RE.search(caut_scrub) or SPACED_KANA_OBFUSC_RE.search(caut_scrub) or BAD_ROLE_INVERSION_RE.search(caut_scrub) or MISMATCHED_DIM_QTY_RE.search(caut_scrub):
            return _reject("ng_boundaries.caution_note に未確認の販売条件・主語反転・単位不整合または防御注記が含まれています。")
        dc_str = str(legal_obj_ref.get("default_caution") or "")
        caut_wo_check = caut_scrub.replace(dc_str, " ").strip()
        ok_cown, err_cown = _verify_fail_closed_wo_qty_ownership_core(caut_wo_check, wo_caut, caut_qty_re, mech_id, "ng_boundaries.caution_note")
        if not ok_cown:
            return _reject(err_cown)
        ok_cap, err_cap = _verify_cooking_action_polarity_core(caut_wo_check, wo_caut, allow_oil_pour_caut, "ng_boundaries.caution_note", check_polarity=True)
        if not ok_cap:
            return _reject(err_cap)
        if has_active_wo_caut and caut_wo_check and WO_OR_FRY_PROC_MENTION_RE.search(_strip_pure_wo_meta_phrases_core(caut_wo_check, prod, formal)):
            ok_ccomp, err_ccomp = _verify_cooking_wo_completeness_core(
                caut_wo_check,
                "ng_boundaries.caution_note",
                wo_caut,
                allow_steam_caut,
                allow_oil_pour_caut,
            )
            if not ok_ccomp:
                return _reject(err_ccomp)
        if caut_wo_check:
            for loc_c in ("冷蔵庫", "冷蔵室", "常温", "室温", "自然解凍"):
                if (loc_c + "で") in caut_wo_check and loc_c not in snips_corr_caut:
                    return _reject(f"ng_boundaries.caution_note の場所条件（{loc_c}で）が根拠原文と一致しません。")
            if "解凍" in snips_corr_caut:
                if re.search(r"解凍(?:せず|しないで|なし|不要|いらず)", caut_wo_check):
                    return _reject("ng_boundaries.caution_note が必須の解凍工程を否定しています。")
                if "解凍" not in caut_wo_check and re.search(r"(?:お皿に出す|切り分ける|袋から出す|箱から出す|そのまま食べ(?:る|られる))だけ", caut_wo_check):
                    return _reject("ng_boundaries.caution_note に必須の解凍工程が欠落しています。")
            if "解凍" in caut_wo_check:
                if len(re.findall(r"解凍", caut_wo_check)) > 1:
                    return _reject("ng_boundaries.caution_note に解凍工程の重複記載が含まれています。")
                m_th_dur_c = re.search(r"[0-9０-９]+(?:\.[0-9０-９]+)?\s*時間(?:半)?", snips_corr_caut)
                if m_th_dur_c and _normalize_qty_token(m_th_dur_c.group(0)) not in _normalize_qty_token(caut_wo_check):
                    return _reject("ng_boundaries.caution_note に解凍時間の指定が根拠原文から欠落しています。")
                m_th_loc_c = re.search(r"(冷蔵庫|冷蔵室|常温|室温|自然解凍)で", snips_corr_caut)
                if m_th_loc_c and (m_th_loc_c.group(1) + "で") not in caut_wo_check:
                    return _reject("ng_boundaries.caution_note に解凍場所の指定が根拠原文から欠落しています。")
            if morning_ban_c:
                mc_sc = re.sub(
                    r"(?:朝|メイク前|化粧前|日中)[^。！？!?]{0,48}(?:使用しないで|使わないで|(?<!しか)使え(?:ない|ず|ません)|使わ(?:ない|ず)|使用でき(?:ない|ず|ません)|(?:使う|使用する)ことは?でき(?:ない|ず|ません)|避け|禁止|不可|NG|不向き|向きません|向かない|向いてい(?:ません|ない)|おすすめしません|推奨しません|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)|朝訴求(?:と昼光演出)?(?:を|と)?(?:禁止|全面遮断|遮断)|昼光演出(?:を|も)?(?:禁止|全面遮断|遮断)",
                    " ",
                    caut_wo_check,
                )
                if re.search(r"朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中", mc_sc):
                    return _reject("ng_boundaries.caution_note の使用時間帯が朝使用NG・夜限定根拠と矛盾しています。")
            if "極端に厚い" in snips_raw_caut and re.search(r"ケース.{0,14}(?:当たる|干渉)|厚い.{0,12}(?:当たる|干渉)", caut_wo_check) and "極端に厚い" not in caut_wo_check:
                return _reject("ng_boundaries.caution_note でケース干渉条件（『極端に厚い』）が省略・拡大されています。")
        caut_rem = caut_scrub.replace(dc_str, " ").replace("口コミ", " ").replace("賛否が割れる", " ").replace("に限定", " ")
        for ctk in PURE_CONTENT_TOK_RE.findall(caut_rem):
            if ctk not in CAUTION_STRUCTURAL_ALLOW_TOKENS and ctk not in dc_str and ctk not in snips_join_caut and ctk not in canon_cat_label:
                return _reject(f"ng_boundaries.caution_note に根拠原文で確認できない記述（『{ctk}』）が含まれています。")
        for ch_run in HIRA_RUN_RE.findall(caut_scrub.replace(dc_str, " ")):
            if ch_run not in CAUTION_HIRA_ALLOW_RUNS and ch_run not in dc_str and ch_run not in snips_corr_caut:
                return _reject(f"ng_boundaries.caution_note に根拠原文で確認できないひらがな記述（『{ch_run}』）が含まれています。")
        rec["category_label"] = canon_cat_label

    # Semantic visual-evidence check across ALL imported visual prompts & overrides (ZERO builtin exemption!)
    if imported_visual_blob:
        vis_ok, vis_err = verify_visual_prompts_consistent_with_evidence(
            imported_visual_blob,
            clean_snips,
            mech_id,
            target_prod_ctx,
        )
        if not vis_ok:
            return _reject(f"映像プロンプトと根拠原文の不整合: {vis_err}")

    # Deterministically derive canonical visual overrides from evidence_snippets (or builtin record) and reject any non-canonical caller overrides!
    canon_vis_ov, canon_kf_ov, canon_shot_ov, canon_light_ov, canon_actor, canon_bundle = derive_canonical_visual_state(
        builtin_probe_id if builtin_probe_id in builtin_map else "",
        prod,
        brand,
        formal,
        raw_formal_before_enrich,
        mech_id,
        clean_snips,
        brain,
        builtin_map,
    )
    if has_in_shot_ov and raw_in_shot_ov != canon_shot_ov:
        return _reject("shot_overrides が根拠原文から導出される正規映像指示と一致しません（改ざんまたは根拠不整合）。")
    if has_in_kf_ov and raw_in_kf_ov != canon_kf_ov:
        return _reject("keyframe_overrides が根拠原文から導出される正規キーフレーム指示と一致しません（改ざんまたは根拠不整合）。")
    if has_in_light_ov and raw_in_light_ov != canon_light_ov:
        return _reject("lighting_override が根拠原文から導出される正規照明設定と一致しません。")
    if has_in_vis_ov and raw_in_vis_ov != canon_vis_ov:
        return _reject("visual_overrides が根拠原文から導出される正規視覚設定と一致しません。")
    if "target_actor" in case_rec and case_rec["target_actor"] not in {None, "", canon_actor}:
        return _reject("target_actor が根拠原文の対象者と一致しません。")
    if "is_bundle_set" in case_rec and case_rec["is_bundle_set"] is not None and bool(case_rec["is_bundle_set"]) != canon_bundle:
        return _reject("is_bundle_set が商品仕様と一致しません。")

    rec["visual_overrides"] = canon_vis_ov
    rec["keyframe_overrides"] = canon_kf_ov
    rec["shot_overrides"] = canon_shot_ov
    rec["lighting_override"] = canon_light_ov
    rec["target_actor"] = canon_actor
    rec["is_bundle_set"] = canon_bundle

    validated_eps: dict[str, Any] = {}
    full_n = f"{brand}の{prod}" if brand and brand.lower() not in prod.lower() else prod
    for aid, ep in eps.items():
        if not isinstance(ep, dict):
            return _reject(f"episode '{aid}' の形式が不正です。")
        if ep.get("evidence_backed") is False:
            return _reject(f"episode '{aid}' は evidence_backed=false のため承認できません。")
        lines = ep.get("lines_3clip") or []
        if not isinstance(lines, list) or len(lines) != 3:
            return _reject(f"episode '{aid}' には3本の台詞（lines_3clip）が必要です。")
        str_lines = [str(x).strip() for x in lines]
        if any(not x for x in str_lines):
            return _reject(f"episode '{aid}' に空の台詞が含まれています。")
        joined_ln = " ".join(str_lines)
        if "<" in joined_ln or ">" in joined_ln:
            return _reject(f"episode '{aid}' に未置換のテンプレート文字列（<...>）が残っています。")

        for mk in ("title", "demand_vs", "scene_summary", "benefit_core"):
            mv = str(ep.get(mk) or "").strip()
            if not mv or "<" in mv or ">" in mv:
                return _reject(f"episode '{aid}' の必須メタデータ '{mk}' が欠落または未置換です。")

        if builtin_probe_id in builtin_map:
            b_eps = builtin_map[builtin_probe_id].get("episodes") or {}
            if aid not in b_eps:
                return _reject(f"内蔵一次検証案件に未定義のエピソード '{aid}' が追加されています。")
            b_ep = b_eps[aid]
            b_vo_canon = str((builtin_map[builtin_probe_id].get("confirmed_facts") or {}).get("verified_offer_text") or "").strip()
            for mk in ("title", "demand_vs", "scene_summary", "benefit_core"):
                if str(ep.get(mk) or "").strip() != str(b_ep.get(mk) or "").strip():
                    return _reject(f"内蔵一次検証案件の episode '{aid}.{mk}' が改ざんされています。")
            for idx_l, s_ln in enumerate(str_lines):
                b_ln = str(b_ep["lines_3clip"][idx_l]).strip()
                allowed_lns = {
                    b_ln,
                    compress_japanese_to_budget(b_ln, 40),
                    compress_japanese_to_budget(b_ln, 38),
                }
                if aid == "sale_urgency" and b_vo_canon:
                    b_ln_sub = b_ln.replace("{offer_text}", b_vo_canon)
                    allowed_lns.update({
                        b_ln_sub,
                        compress_japanese_to_budget(b_ln_sub, 40),
                        compress_japanese_to_budget(b_ln_sub, 38),
                    })
                if s_ln not in allowed_lns:
                    return _reject(f"内蔵一次検証案件の episode '{aid}.lines_3clip[{idx_l}]' が改ざんされています。")

        if aid == "sale_urgency" and not verified_offer:
            return _reject("sale_urgency エピソードには根拠検証済みの verified_offer_text が必須です。")

        ep_meta_txt = " ".join(str(ep.get(mk) or "") for mk in ("title", "demand_vs", "scene_summary", "benefit_core"))
        ep_meta_scrub = ep_meta_txt.replace(verified_offer, "") if (aid == "sale_urgency" and verified_offer) else ep_meta_txt
        if PHARMA_NG_RE.search(ep_meta_txt) or DISCLAIMER_NG_RE.search(ep_meta_txt) or THIRD_PERSON_REVIEW_RE.search(ep_meta_txt) or EC_SEO_SPAM_RE.search(ep_meta_txt) or "【" in ep_meta_txt or "】" in ep_meta_txt:
            return _reject(f"episode '{aid}' メタデータに薬機法NG・伝聞・ECノイズが含まれています。")
        if aid != "sale_urgency" and OFFER_WORD_RE.search(ep_meta_scrub) is not None:
            return _reject(f"episode '{aid}' メタデータに未確認の価格・特典・セール条件が含まれています。")
        for bt in banned:
            c_bt = str(bt).split("（")[0].strip()
            if c_bt and c_bt in ep_meta_scrub:
                return _reject(f"episode '{aid}' メタデータに案件禁止語 '{c_bt}' が含まれています。")

        meta_vis_ok, meta_vis_err = verify_visual_prompts_consistent_with_evidence(
            f"{joined_ln}\n{ep_meta_txt}",
            clean_snips,
            mech_id,
            target_prod_ctx,
        )
        if not meta_vis_ok:
            return _reject(f"episode '{aid}' 台詞・メタデータの映像整合違反: {meta_vis_err}")

        canon_b_lns_import: list[set[str]] | None = None
        if builtin_probe_id in builtin_map:
            b_ep_ref = (builtin_map[builtin_probe_id].get("episodes") or {})[aid]
            b_vo_ref = str((builtin_map[builtin_probe_id].get("confirmed_facts") or {}).get("verified_offer_text") or "").strip()
            canon_b_lns_import = []
            for idx_cb in range(3):
                b_raw_l = str(b_ep_ref["lines_3clip"][idx_cb]).strip()
                s_set = {b_raw_l, compress_japanese_to_budget(b_raw_l, 40), compress_japanese_to_budget(b_raw_l, 38)}
                if aid == "sale_urgency" and b_vo_ref:
                    b_sub_l = b_raw_l.replace("{offer_text}", b_vo_ref)
                    s_set.update({b_sub_l, compress_japanese_to_budget(b_sub_l, 40), compress_japanese_to_budget(b_sub_l, 38)})
                canon_b_lns_import.append(s_set)

        grounded_ok, grounded_err = verify_episode_grounded_in_snippets(
            str_lines,
            clean_snips,
            prod,
            brand,
            formal,
            caution_blob,
            cat_label=rec.get("category_label") or canon_cat_label,
            ep_meta=ep,
            verified_offer=verified_offer,
            is_sale=(aid == "sale_urgency" and bool(verified_offer)),
            canon_builtin_lines=canon_b_lns_import,
            mech_id=mech_id,
        )
        if not grounded_ok:
            return _reject(f"episode '{aid}' の根拠不整合: {grounded_err}")

        eff_offer_mode = "verified_sale" if (aid == "sale_urgency" and verified_offer) else "none"
        lines_check = [compress_japanese_to_budget(ln.replace("{offer_text}", verified_offer or "公式案内"), 40) for ln in str_lines]
        aud = audit_script_quality(
            lines_check,
            offer=eff_offer_mode,
            case_banned_terms=banned,
            verified_offer_text=verified_offer if eff_offer_mode == "verified_sale" else "",
        )
        if not aud["audit_pass"]:
            return _reject(f"台本8ゲート監査NG ({aid}): {'; '.join(aud['errors'])}")
        if "telops" in ep and ep["telops"] is not None:
            valid_telops_a = build_telops_for_lines(lines_check, full_n)
            valid_telops_b = build_telops_for_lines([compress_japanese_to_budget(ln, 40) for ln in str_lines], full_n)
            if ep["telops"] != valid_telops_a and ep["telops"] != valid_telops_b:
                return _reject(f"episode '{aid}.telops' が正規テロップと一致しません（改ざん検出）。")
        if any(ek not in {"angle_id", "evidence_backed", "title", "demand_vs", "scene_summary", "benefit_core", "lines_3clip", "telops"} for ek in ep.keys()):
            return _reject(f"episode '{aid}' に未定義のフィールドが含まれています。")
        ep_clean = dict(ep)
        ep_clean["angle_id"] = aid
        ep_clean["evidence_backed"] = True
        ep_clean["lines_3clip"] = [compress_japanese_to_budget(ln, 40) for ln in str_lines]
        ep_clean["telops"] = build_telops_for_lines(lines_check, full_n)
        validated_eps[aid] = ep_clean

    rec["episodes"] = validated_eps

    # Verify compiled Pack / API-bundle fields (BOTH missing keys AND modified values!) against canonical prompts
    if is_pack_payload:
        p_schema = raw_pack_snapshot["schema"]
        is_prompt_pack = p_schema.startswith("muse2.prompt_pack.")
        is_api_bundle = p_schema.startswith("muse2.api_bundle.")
        if not (is_prompt_pack or is_api_bundle):
            return _reject("Pack / APIバンドルの schema が不正または欠落しています。")

        in_kfs = raw_pack_snapshot["muse_image_2_keyframes"]
        in_clips = raw_pack_snapshot["muse_video_2_clips"]
        in_img_reqs = raw_pack_snapshot["muse_image_2_requests"]
        in_vid_reqs = raw_pack_snapshot["muse_video_2_requests"]
        in_master = raw_pack_snapshot["muse_chat_one_paste_prompt"]

        if is_prompt_pack and (not isinstance(in_kfs, list) or not isinstance(in_clips, list) or not isinstance(in_master, str) or not in_master.strip()):
            return _reject("コンパイル済Pack JSONに必須のキーフレーム・動画クリップ・一括プロンプトが欠落しています。")
        if is_api_bundle and (not isinstance(in_img_reqs, list) or not isinstance(in_vid_reqs, list)):
            return _reject("APIバンドルJSONに必須のリクエスト配列が欠落しています。")

        if not raw_pack_snapshot["has_mode"] or str(raw_pack_snapshot["mode"] or "") not in {"pro_3clip", "fast_1clip"}:
            return _reject("Packの必須フィールド mode が欠落または不正です。")
        pack_mode = str(raw_pack_snapshot["mode"])

        if not raw_pack_snapshot["has_persona"] or str(raw_pack_snapshot["persona"] or "") not in {"faceless_hand", "ugc_creator"}:
            return _reject("Packの必須フィールド persona が欠落または不正です。")
        pack_persona = str(raw_pack_snapshot["persona"])

        if not raw_pack_snapshot["has_offer"] or str(raw_pack_snapshot["offer"] or "") not in {"none", "verified_sale"}:
            return _reject("Packの必須フィールド offer が欠落または不正です。")
        pack_offer = str(raw_pack_snapshot["offer"])
        if not raw_pack_snapshot["has_vo_txt"] or not isinstance(raw_pack_snapshot["verified_offer_text"], str):
            return _reject("Packの必須フィールド verified_offer_text が欠落または文字列ではありません。")
        raw_pack_vo = raw_pack_snapshot["verified_offer_text"].strip()
        if pack_offer == "none":
            if raw_pack_vo != "":
                return _reject("offer='none' のPackに verified_offer_text が設定されています。")
            pack_offer_txt = ""
        else:
            if not raw_pack_vo or not is_verified_offer_grounded(raw_pack_vo, clean_snips, builtin_probe_id if builtin_probe_id in builtin_map else "", builtin_map, banned, target_prod_ctx):
                return _reject("offer='verified_sale' の verified_offer_text が根拠原文で確認できません。")
            if verified_offer and raw_pack_vo != verified_offer:
                return _reject("Packの verified_offer_text が confirmed_facts と一致しません。")
            pack_offer_txt = raw_pack_vo

        if not raw_pack_snapshot["has_rev"] or isinstance(raw_pack_snapshot["learning_revision"], bool) or not isinstance(raw_pack_snapshot["learning_revision"], int) or raw_pack_snapshot["learning_revision"] < 1:
            return _reject("Packの必須フィールド learning_revision が欠落または正の整数ではありません。")
        rev_int = int(raw_pack_snapshot["learning_revision"])

        if not raw_pack_snapshot["has_sel_ep"] or not isinstance(raw_pack_snapshot["selected_episode"], dict):
            return _reject("Packの必須フィールド selected_episode が欠落しています。")
        sel_ep_in = raw_pack_snapshot["selected_episode"]
        pack_angle_id = str(sel_ep_in.get("angle_id") or "")
        if not pack_angle_id or pack_angle_id not in validated_eps or sel_ep_in.get("evidence_backed") is not True:
            return _reject(f"Packの selected_episode '{pack_angle_id}' が検証済エピソードと一致しません。")
        val_ep_ref = validated_eps[pack_angle_id]
        for mk in ("title", "demand_vs", "scene_summary", "benefit_core"):
            if str(sel_ep_in.get(mk) or "") != str(val_ep_ref.get(mk) or ""):
                return _reject(f"Packの selected_episode.{mk} が検証済エピソードと一致しません（改ざん検出）。")

        if is_api_bundle:
            if not raw_pack_snapshot["has_ep_angle"] or raw_pack_snapshot["episode_angle"] != pack_angle_id:
                return _reject("APIバンドルの必須フィールド episode_angle が欠落または selected_episode と不一致です。")
            if not raw_pack_snapshot["has_audit_18"] or raw_pack_snapshot["deliverable_audit_18pt"] != "18/18":
                return _reject("APIバンドルの必須フィールド deliverable_audit_18pt が '18/18' ではありません。")

        if is_prompt_pack:
            if not raw_pack_snapshot["has_angle_obj"] or not isinstance(raw_pack_snapshot["angle"], dict) or raw_pack_snapshot["angle"].get("id") != pack_angle_id:
                return _reject("Packの必須フィールド angle が欠落または選択エピソードと不一致です。")
            aud18 = raw_pack_snapshot["deliverable_audit_18pt"]
            if not raw_pack_snapshot["has_audit_18"] or not isinstance(aud18, dict) or aud18.get("audit_pass") is not True or aud18.get("evidence_backed") is not True or aud18.get("score") != "18/18":
                return _reject("Packの必須フィールド deliverable_audit_18pt が欠落または合格状態ではありません。")
            p_aud_in = raw_pack_snapshot["prompt_quality_audit"]
            if not raw_pack_snapshot["has_p_aud"] or not isinstance(p_aud_in, dict) or p_aud_in.get("audit_pass") is not True or p_aud_in.get("score") != "10/10":
                return _reject("Packの必須フィールド prompt_quality_audit が欠落または合格状態ではありません。")
            s_aud_in = raw_pack_snapshot["script_quality_audit"]
            if not raw_pack_snapshot["has_s_aud"] or not isinstance(s_aud_in, dict) or s_aud_in.get("audit_pass") is not True or s_aud_in.get("score") != "8/8":
                return _reject("Packの必須フィールド script_quality_audit が欠落または合格状態ではありません。")
            if not raw_pack_snapshot["has_pack_sha"] or not isinstance(raw_pack_snapshot["pack_sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", raw_pack_snapshot["pack_sha256"]):
                return _reject("Packの必須フィールド pack_sha256 が欠落または形式不正です。")

        if not raw_pack_snapshot["has_learned"] or not isinstance(raw_pack_snapshot["learned_state_applied"], dict):
            return _reject("Packの必須フィールド learned_state_applied が欠落しています。")
        learned_in = raw_pack_snapshot["learned_state_applied"]
        if "active_repair_ids" not in learned_in or not isinstance(learned_in["active_repair_ids"], list) or any(not isinstance(x, str) or x not in p_brain["repair_operators"] for x in learned_in["active_repair_ids"]):
            return _reject("learned_state_applied.active_repair_ids が欠落または未定義の修復IDを含んでいます。")
        active_rep_ids = list(learned_in["active_repair_ids"])
        if "chars_per_sec_cap" not in learned_in or isinstance(learned_in["chars_per_sec_cap"], bool) or not isinstance(learned_in["chars_per_sec_cap"], (int, float)) or not (6.2 <= float(learned_in["chars_per_sec_cap"]) <= 9.2):
            return _reject("learned_state_applied.chars_per_sec_cap が欠落または許容範囲外です。")
        cps_cap_val = round(float(learned_in["chars_per_sec_cap"]), 2)
        if learned_in.get("winning_exemplars_matched"):
            return _reject("外部取込Packに未検証の winning_exemplars_matched パッチを含めることはできません。")

        canon_pack = build_canonical_pack_prompts_for_validation(
            rec,
            val_ep_ref,
            pack_angle_id,
            pack_mode,
            pack_persona,
            pack_offer,
            pack_offer_txt,
            active_rep_ids,
            cps_cap_val,
            rev_int,
            brain,
            p_brain,
        )
        if "max_shots_per_clip" not in learned_in or isinstance(learned_in["max_shots_per_clip"], bool) or learned_in["max_shots_per_clip"] != canon_pack["n_shots_clip"]:
            return _reject("learned_state_applied.max_shots_per_clip が正規値と一致しません。")
        if "image2_patches" in learned_in and learned_in["image2_patches"] != canon_pack["img_patches"]:
            return _reject("learned_state_applied.image2_patches が正規オペレータ定義と一致しません。")
        if "video2_patches" in learned_in and learned_in["video2_patches"] != canon_pack["vid_patches"]:
            return _reject("learned_state_applied.video2_patches が正規オペレータ定義と一致しません。")

        if not raw_pack_snapshot["has_copy"] or not isinstance(raw_pack_snapshot["tiktok_post_copy"], dict):
            return _reject("Packの必須フィールド tiktok_post_copy が欠落しています。")
        copy_in = raw_pack_snapshot["tiktok_post_copy"]
        if "spoken_lines" not in copy_in or copy_in["spoken_lines"] != canon_pack["dialogues"]:
            return _reject("tiktok_post_copy.spoken_lines が欠落または正規台詞と一致しません（改ざん検出）。")
        if "caption" not in copy_in or not isinstance(copy_in["caption"], str) or copy_in["caption"] != canon_pack["caption_line"] or OFFER_WORD_RE.search(copy_in["caption"]) is not None or PHARMA_NG_RE.search(copy_in["caption"]) is not None:
            return _reject("tiktok_post_copy.caption が欠落または正規キャプションと一致しません（改ざん検出）。")
        if is_prompt_pack or "telop_suggestions" in copy_in:
            if "telop_suggestions" not in copy_in or copy_in["telop_suggestions"] != canon_pack["telops"]:
                return _reject("tiktok_post_copy.telop_suggestions が欠落または正規テロップと一致しません（改ざん検出）。")

        if is_prompt_pack:
            exp_tot_dur = 16 if pack_mode == "fast_1clip" else 18
            exp_tot_shots = 4 if pack_mode == "fast_1clip" else (3 * canon_pack["n_shots_clip"])
            if not raw_pack_snapshot["has_tot_dur"] or isinstance(raw_pack_snapshot["total_duration_sec"], bool) or raw_pack_snapshot["total_duration_sec"] != exp_tot_dur:
                return _reject("Packの必須フィールド total_duration_sec が欠落または正規尺と一致しません。")
            if not raw_pack_snapshot["has_tot_shots"] or isinstance(raw_pack_snapshot["total_visual_shots"], bool) or raw_pack_snapshot["total_visual_shots"] != exp_tot_shots:
                return _reject("Packの必須フィールド total_visual_shots が欠落または正規カット数と一致しません。")
            if not raw_pack_snapshot["has_tot_chars"] or isinstance(raw_pack_snapshot["total_spoken_chars"], bool) or raw_pack_snapshot["total_spoken_chars"] != canon_pack["total_chars"]:
                return _reject("Packの必須フィールド total_spoken_chars が欠落または正規文字数と一致しません。")
            tcps = raw_pack_snapshot["target_chars_per_sec"]
            exp_tcps = round(canon_pack["total_chars"] / exp_tot_dur, 2)
            if not raw_pack_snapshot["has_target_cps"] or isinstance(tcps, bool) or not isinstance(tcps, (int, float)) or abs(float(tcps) - exp_tcps) > 0.01:
                return _reject("Packの必須フィールド target_chars_per_sec が欠落または正規値と一致しません。")
        if is_api_bundle:
            mcps = raw_pack_snapshot["max_shot_chars_per_sec"]
            if not raw_pack_snapshot["has_max_cps"] or isinstance(mcps, bool) or not isinstance(mcps, (int, float)) or abs(float(mcps) - canon_pack["max_shot_cps"]) > 0.01:
                return _reject("APIバンドルの必須フィールド max_shot_chars_per_sec が欠落または正規値と一致しません。")

        expected_clip_len = 1 if pack_mode == "fast_1clip" else 3

        if in_kfs is not None:
            if not isinstance(in_kfs, list) or len(in_kfs) != 3:
                return _reject("muse_image_2_keyframes の件数が不正です。")
            for idx_k, k_item in enumerate(in_kfs):
                ck = canon_pack["keyframes"][idx_k]
                if (
                    not isinstance(k_item, dict)
                    or k_item.get("id") != ck["id"]
                    or k_item.get("model") != "muse-image-2"
                    or k_item.get("aspect_ratio") != "9:16"
                    or k_item.get("resolution") != "2k"
                    or k_item.get("reference_inputs") != keyframe_reference_inputs(ck["id"])
                    or k_item.get("prompt") != ck["prompt"]
                ):
                    return _reject(f"muse_image_2_keyframes[{idx_k}] の必須属性またはプロンプトが正規定義と一致しません（改ざん検出）。")

        if in_img_reqs is not None:
            if not isinstance(in_img_reqs, list) or len(in_img_reqs) != 3:
                return _reject("muse_image_2_requests の件数が不正です。")
            for idx_k, ir_item in enumerate(in_img_reqs):
                ck = canon_pack["keyframes"][idx_k]
                if (
                    not isinstance(ir_item, dict)
                    or ir_item.get("id") != ck["id"]
                    or ir_item.get("model") != "muse-image-2"
                    or ir_item.get("aspect_ratio") != "9:16"
                    or ir_item.get("resolution") != "2k"
                    or ir_item.get("reference_images") != [r.split(" ")[0] for r in keyframe_reference_inputs(ck["id"])]
                    or ir_item.get("prompt") != ck["prompt"]
                ):
                    return _reject(f"muse_image_2_requests[{idx_k}] の必須属性・参照画像・プロンプトが正規定義と一致しません（改ざん検出）。")

        if in_clips is not None:
            if not isinstance(in_clips, list) or len(in_clips) != expected_clip_len:
                return _reject("muse_video_2_clips の件数が不正です。")
            for idx_c, c_item in enumerate(in_clips):
                if not isinstance(c_item, dict):
                    return _reject("muse_video_2_clips の要素形式が不正です。")
                cc_py = canon_pack["clips_py"][idx_c]
                cc_web = canon_pack["clips_web"][idx_c]
                c_dur = c_item.get("duration")
                if (
                    c_item.get("id") != cc_py["id"]
                    or c_item.get("title") not in {cc_py["title"], cc_web["title"]}
                    or c_item.get("model") != "muse-video-2"
                    or c_item.get("conditioning_mode") != "reference_images"
                    or "duration" not in c_item
                    or isinstance(c_dur, bool)
                    or not isinstance(c_dur, int)
                    or c_dur != cc_py["duration"]
                    or c_item.get("aspect_ratio") != "9:16"
                    or c_item.get("resolution") != "720p"
                    or "reference_inputs" not in c_item
                    or c_item["reference_inputs"] != cc_py["reference_inputs"]
                ):
                    return _reject(f"muse_video_2_clips[{idx_c}] の必須属性（duration / reference_inputs / model / resolution 等）が欠落または改ざんされています。")
                if "spoken_japanese" not in c_item or c_item["spoken_japanese"] != canon_pack["spoken_list"][idx_c]:
                    return _reject(f"muse_video_2_clips[{idx_c}].spoken_japanese が欠落または正規台詞と一致しません。")
                if "timed_shots" not in c_item or c_item["timed_shots"] != canon_pack["timed_shots"][idx_c]:
                    return _reject(f"muse_video_2_clips[{idx_c}].timed_shots が欠落または正規ショット割当と一致しません。")
                if c_item.get("prompt") not in {cc_py["prompt"], cc_web["prompt"]}:
                    return _reject(f"muse_video_2_clips[{idx_c}].prompt が根拠原文から生成される正規映像指示と一致しません（改ざん検出）。")

        if in_vid_reqs is not None:
            if not isinstance(in_vid_reqs, list) or len(in_vid_reqs) != expected_clip_len:
                return _reject("muse_video_2_requests の件数が不正です。")
            for idx_c, r_item in enumerate(in_vid_reqs):
                if not isinstance(r_item, dict):
                    return _reject("muse_video_2_requests の要素形式が不正です。")
                cc_py = canon_pack["clips_py"][idx_c]
                cc_web = canon_pack["clips_web"][idx_c]
                r_dur = r_item.get("duration")
                if (
                    r_item.get("id") != cc_py["id"]
                    or r_item.get("model") != "muse-video-2"
                    or r_item.get("conditioning_mode") != "reference_images"
                    or "duration" not in r_item
                    or isinstance(r_dur, bool)
                    or not isinstance(r_dur, int)
                    or r_dur != cc_py["duration"]
                    or r_item.get("aspect_ratio") != "9:16"
                    or r_item.get("resolution") != "720p"
                    or "reference_image_urls" not in r_item
                    or r_item["reference_image_urls"] != cc_py["reference_inputs"]
                ):
                    return _reject(f"muse_video_2_requests[{idx_c}] の必須属性（duration / reference_image_urls / model 等）が欠落または改ざんされています。")
                if r_item.get("prompt") not in {cc_py["prompt"], cc_web["prompt"]}:
                    return _reject(f"muse_video_2_requests[{idx_c}].prompt が正規映像指示と一致しません（改ざん検出）。")

        if in_master is not None:
            if not isinstance(in_master, str) or in_master not in {canon_pack["master_py"], canon_pack["master_web"]}:
                return _reject("muse_chat_one_paste_prompt が正規マスタープロンプトと一致しません（改ざん検出）。")

    # Verify that EVERY validated episode renders clean 10/10 prompts AND passes visual-evidence consistency (ZERO builtin exemption!)
    for aid_chk, ep_chk in validated_eps.items():
        chk_offer = "verified_sale" if (aid_chk == "sale_urgency" and verified_offer) else "none"
        canon_chk = build_canonical_pack_prompts_for_validation(
            rec,
            ep_chk,
            aid_chk,
            "pro_3clip",
            "faceless_hand",
            chk_offer,
            verified_offer if chk_offer == "verified_sale" else "",
            [],
            8.6,
            1,
            brain,
            p_brain,
        )
        p_aud_chk = audit_compiled_prompts(
            [{"prompt": k["prompt"], "reference_inputs": k["reference_inputs"]} for k in canon_chk["keyframes"]],
            [{"prompt": c["prompt"], "timed_shots": c["timed_shots"], "reference_inputs": c["reference_inputs"]} for c in canon_chk["clips_py"]],
            cps_cap=8.6,
            forbidden_container_words=canon_chk["forbidden_words"],
            is_evening_mode=canon_chk["is_evening_mode"],
        )
        if not p_aud_chk["audit_pass"]:
            return _reject(f"再コンパイル時プロンプト10原則監査NG ({aid_chk})")
        rendered_vis_txt = " ".join(k["prompt"] for k in canon_chk["keyframes"]) + " " + " ".join(c["prompt"] for c in canon_chk["clips_py"])
        r_vis_ok, r_vis_err = verify_visual_prompts_consistent_with_evidence(
            rendered_vis_txt,
            clean_snips,
            mech_id,
            target_prod_ctx,
        )
        if not r_vis_ok:
            return _reject(f"再コンパイル時映像・根拠不整合 ({aid_chk}): {r_vis_err}")

    rec["readiness"] = "ready"
    return True, "", rec


def research_and_build_case(
    product_input: str,
    brand_input: str = "",
    url: str = "",
    raw_text: str = "",
    verified_offer_text: str = "",
) -> dict[str, Any]:
    p_in = re.sub(r"[\r\n\u2028\u2029\v\f\t]+", " ", _preprocess_multiline_spec_body(scrub_urls_from_raw_text(product_input or ""))).strip()
    u_in_raw = (url or "").strip()
    r_in = (raw_text or "").strip()

    if not p_in and not u_in_raw and not r_in:
        raise ValueError("[EMPTY_INPUT] 商品名、公開URL、または商品説明テキストのいずれかを入力してください（空欄での仮登録は禁止されています）。")

    url_ok, url_err = is_safe_public_url(u_in_raw) if u_in_raw else (False, "")
    safe_url = u_in_raw if url_ok else ""

    r_brain = load_research_brain()
    fetched = (
        fetch_url_evidence(safe_url)
        if safe_url
        else {"ok": False, "title": "", "brand": "", "price": "", "description": "", "reviews": [], "body_text": "", "error": url_err}
    )

    cleaned_raw = strip_ec_nav_noise(r_in, r_brain)
    cleaned_body = strip_ec_nav_noise(fetched.get("body_text", ""), r_brain)

    if not p_in and not cleaned_raw and not fetched.get("ok"):
        err_detail = fetched.get("error") or ("URL文字列のみでは商品を特定できません" if r_in else "URLから商品情報を取得できませんでした")
        raise ValueError(f"[URL_FETCH_FAILED] {err_detail}。商品名を1つ添えるか、商品ページのテキストを貼り付けてください。")

    raw_first_line = ""
    if not p_in and not fetched.get("title") and cleaned_raw:
        for ln in scrub_urls_from_raw_text(r_in).splitlines():
            if len(ln.strip()) >= 2:
                raw_first_line = ln.strip()
                break

    title_seed = p_in or fetched.get("title", "").strip() or raw_first_line
    if not title_seed:
        raise ValueError("[NEEDS_IDENTITY] 商品名を特定できませんでした。商品名を入力してください。")

    brand, spoken_product, formal_initial = clean_ec_product_title(
        title_seed,
        explicit_brand=brand_input or fetched.get("brand", ""),
        r_brain=r_brain,
    )
    if not brand and fetched.get("title"):
        b2, _, f2 = clean_ec_product_title(fetched["title"], r_brain=r_brain)
        if b2:
            brand = b2
        if len(formal_initial) < len(f2) <= 52:
            formal_initial = f2

    has_custom_input = bool(cleaned_raw or fetched.get("ok") or u_in_raw)
    builtin_map = load_builtin_cases_map()
    builtin_probe_id = probe_builtin_flagship_id(
        spoken_product,
        brand,
        formal_initial,
        builtin_map=builtin_map,
        r_brain=r_brain,
    )

    evidence_pool = "\n".join(
        x for x in [
            scrub_urls_from_raw_text(fetched.get("description", "")),
            "\n".join(scrub_urls_from_raw_text(rv) for rv in (fetched.get("reviews") or [])),
            cleaned_raw,
            cleaned_body,
        ] if x
    ).strip()

    init_title_ctx = f"{brand} {formal_initial}".strip()
    init_spec_blob = f"{title_seed}\n{evidence_pool}" if evidence_pool else title_seed
    price_disp, cap_disp_raw, tech_spec = extract_price_and_specs(
        init_spec_blob,
        fetched.get("price", ""),
        title_ctx=init_title_ctx,
    )
    _, has_init_cap_conflict, head_init_cap = extract_target_product_capacity(
        strip_negated_correction_spans(init_spec_blob),
        has_title_head=True,
        title_ctx=init_title_ctx,
    )
    tax = classify_product_taxonomy(f"{title_seed} {formal_initial}", evidence_pool, r_brain)
    if tax.get("identity_confident") and tax.get("legal_class") == "food":
        tech_spec = ""

    # Always check built-in flagship specification conflicts (even when conflicting capacity/mechanics were typed directly in title_seed!)
    if builtin_probe_id in builtin_map:
        cap_for_builtin = head_init_cap if (has_init_cap_conflict and head_init_cap != "未確認") else cap_disp_raw
        conflict_reason = check_builtin_spec_conflict(
            builtin_probe_id,
            builtin_map[builtin_probe_id],
            brand,
            title_seed,
            evidence_pool,
            tax,
            cap_for_builtin,
            legal_class=tax.get("legal_class", "") if tax.get("identity_confident") else "",
        )
        if conflict_reason:
            raise ValueError(f"[BUILTIN_SPEC_CONFLICT] {conflict_reason}")

    # Pure canonical lookup with no custom text/URL preserves primary verified flagship record
    if builtin_probe_id in builtin_map and not has_custom_input:
        preserved = json.loads(json.dumps(builtin_map[builtin_probe_id]))
        if verified_offer_text.strip():
            vo_clean = verified_offer_text.strip()
            if not is_verified_offer_grounded(
                vo_clean,
                ((preserved.get("research_provenance") or {}).get("evidence_snippets")) or [],
                builtin_probe_id,
                builtin_map,
                ((preserved.get("ng_boundaries") or {}).get("banned_terms")) or [],
                f"{brand} {formal_initial} {spoken_product}".strip(),
            ):
                raise ValueError("[UNVERIFIED_OFFER] 指定された特典・販売条件が一次検証案件の確定事実で確認できないため登録を拒否しました。")
            preserved.setdefault("confirmed_facts", {})["verified_offer_text"] = vo_clean
        return preserved

    cap_disp = filter_cap_disp_by_mechanics(cap_disp_raw, tax["container_mechanics"] if tax["identity_confident"] else "")
    formal_name = enrich_formal_name_with_sku_variants(formal_initial, evidence_pool, cap_disp)
    case_id = compute_sku_case_id(spoken_product, brand, formal_name, allow_builtin_alias=not has_custom_input)
    cleaned_for_src_cnt = re.sub(r"[ \t]{2,}", " ", EC_SEO_SPAM_RE.sub(" ", cleaned_raw)).strip() if cleaned_raw else ""
    safe_sources = [x for x in [safe_url, f"原文({len(cleaned_for_src_cnt)}字)" if cleaned_for_src_cnt else ""] if x] or ["商品名のみ"]

    if not tax["identity_confident"]:
        prov_status = "needs_identity" if (u_in_raw and not p_in) else "needs_evidence"
        return {
            "case_id": case_id,
            "sku_key": f"{brand.lower()}::{formal_name.lower()}",
            "readiness": prov_status,
            "product": spoken_product,
            "formal_name": formal_name,
            "brand": brand,
            "category_label": "未特定（商品種別または特徴の追加が必要）",
            "legal_class": "unknown",
            "proof_profile": "skincare_serum",
            "container_mechanics": "unknown",
            "recommended_angle": "skeptic_flip",
            "research_provenance": {
                "status": prov_status,
                "status_label": "要追加情報（商品名だけでは種別未特定・捏造防止のため生成保留）",
                "researched_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "sources": safe_sources,
                "evidence_snippets": [
                    "商品名またはURLから商品種別を特定できませんでした。",
                    "誤った商品の台本を捏造しないよう停止しています。特徴を1行足すか Muse Web検索で深掘りしてください。",
                ],
            },
            "confirmed_facts": {
                "price_display": "未確認（本文使用禁止）",
                "capacity_display": cap_disp,
                "technical_spec": tech_spec,
                "appearance_note": "未特定（@Image1 実物写真と1行説明を追加してください）",
                "verified_offer_text": "",
                "backing_specs": "未確認",
            },
            "ng_boundaries": {
                "banned_terms": ["治る", "消える", "絶対", "必ず", "第1位"],
                "caution_note": "商品種別と根拠が確定するまで台本・映像プロンプトの本番出力はロックされています。",
            },
            "buying_objections": [],
            "episodes": {},
            "muse_deep_research_prompt": build_muse_deep_research_prompt(formal_name, brand, safe_url),
        }

    legal_class = tax["legal_class"]
    mech_id = tax["container_mechanics"]
    proof_profile = tax["proof_profile"]
    legal_obj = r_brain["legal_classes"][legal_class]
    mech_obj = r_brain["container_mechanics"][mech_id]

    full_name = f"{brand}の{spoken_product}" if brand and brand.lower() not in spoken_product.lower() else spoken_product
    ev_analysis = analyze_evidence_polarity_and_episodes(
        evidence_pool,
        spoken_product=spoken_product,
        full_name=full_name,
        mech_id=mech_id,
        mech_label=mech_obj["label"],
        is_bundle=tax["is_bundle"],
        title_ctx=init_title_ctx,
    )

    banned_terms = list(legal_obj["banned_terms"])
    if re.search(r"1位|No\.1|ナンバーワン", f"{title_seed}\n{evidence_pool}", re.I):
        for rk in ("第1位", "ランキング1位", "No.1"):
            if rk not in banned_terms:
                banned_terms.append(rk)

    hand_map = {
        "male_hand": "an adult Japanese man's clean hand",
        "pet_owner": "a pet owner's clean hand",
        "neutral_hand": "a clean natural Japanese hand",
    }
    vis_overrides = {"hand_actor": hand_map.get(tax["target_actor"], "a clean natural Japanese hand")}
    vis_overrides.update(ev_analysis["visual_overrides"])

    caution_note_merged = " ".join([legal_obj["default_caution"]] + ev_analysis["cautions"]).strip()
    caution_blob_gate = "。\n".join(ev_analysis["snippets"]) + "。\n" + caution_note_merged

    episodes: dict[str, dict[str, Any]] = {}
    for aid, ce in ev_analysis["custom_episodes"].items():
        if aid in ev_analysis["contraindicated_angles"] and not ce.get("evidence_backed"):
            continue
        lines = [compress_japanese_to_budget(ln, 38) for ln in ce["lines_3clip"]]
        g_ok, _ = verify_episode_grounded_in_snippets(
            lines,
            ev_analysis["snippets"],
            spoken_product,
            brand,
            formal_name,
            caution_blob_gate,
            cat_label=f"{legal_obj['label']} / {mech_obj['label'].split('（')[0]}",
            ep_meta=ce,
            mech_id=mech_id,
        )
        if not g_ok:
            continue
        episodes[aid] = {
            "angle_id": aid,
            "evidence_backed": True,
            "title": ce["title"],
            "demand_vs": ce["demand_vs"],
            "scene_summary": ce["scene_summary"],
            "benefit_core": ce["benefit_core"],
            "lines_3clip": lines,
            "telops": build_telops_for_lines(lines, full_name),
        }

    # Gate 2: Require genuine SKU evidence & verified round-trip entailment!
    if has_init_cap_conflict or not ev_analysis["has_meaningful_evidence"] or ev_analysis["prohibition_only"] or not episodes:
        hold_reason = (
            "商品名（タイトル）の容量表記と商品説明文の本品内容量が食い違っているため、誤った規格での出力を防止し保留しています。"
            if has_init_cap_conflict
            else (
                "禁止事項・否定条件・未確認記述・苦情、または容量/容器のみの記述で肯定的な使用根拠が未確認のため、未確認の台本を捏造せず保留しています。"
                if (ev_analysis["prohibition_only"] or ev_analysis["has_meaningful_evidence"])
                else (
                    f"URL読取未完了（{url_err or fetched.get('error')}）かつ商品説明文が未入力のため、未確認の仕様・体験を捏造しないよう台本出力を保留しています。"
                    if u_in_raw and not fetched.get("ok")
                    else "商品名のみ（またはECナビ文字列のみ）で具体的特徴・口コミ根拠が未入力のため、未確認の台本を出力せず保留しています。商品説明・口コミを1行以上足すか Muse Web検索JSONを取り込んでください。"
                )
            )
        )
        return {
            "case_id": case_id,
            "sku_key": f"{brand.lower()}::{formal_name.lower()}::{cap_disp.lower()}",
            "readiness": "needs_evidence",
            "product": spoken_product,
            "formal_name": formal_name,
            "brand": brand,
            "category_label": f"{legal_obj['label']} / {mech_obj['label'].split('（')[0]}",
            "legal_class": legal_class,
            "proof_profile": proof_profile,
            "container_mechanics": mech_id,
            "rinse_mode": tax["rinse_mode"],
            "target_actor": tax["target_actor"],
            "is_bundle_set": tax["is_bundle"],
            "recommended_angle": "skeptic_flip",
            "visual_overrides": vis_overrides,
            "keyframe_overrides": ev_analysis.get("keyframe_overrides") or {},
            "research_provenance": {
                "status": "needs_evidence",
                "status_label": "要根拠追加（未確認スペック捏造防止のため出力ロック中）",
                "researched_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "sources": safe_sources,
                "evidence_snippets": ev_analysis["snippets"] + [hold_reason],
            },
            "confirmed_facts": {
                "price_display": price_disp,
                "capacity_display": cap_disp,
                "technical_spec": tech_spec,
                "appearance_note": f"{mech_obj['label']}（@Image1 実物写真の形状・印字を不変ロック）",
                "verified_offer_text": "",
                "backing_specs": (cleaned_raw[:160] or "未確認（仕様暗唱禁止）").strip()[:180] if cleaned_raw else "未確認（仕様暗唱禁止）",
            },
            "ng_boundaries": {
                "banned_terms": banned_terms,
                "caution_note": caution_note_merged,
            },
            "buying_objections": mech_obj["buying_objections"],
            "episodes": {},
            "muse_deep_research_prompt": build_muse_deep_research_prompt(formal_name, brand, safe_url),
        }

    rec_angle = ev_analysis["recommended_angle"] if ev_analysis["recommended_angle"] in episodes else next(iter(episodes.keys()))

    if verified_offer_text.strip():
        ot = verified_offer_text.strip()
        if not is_verified_offer_grounded(
            ot,
            ev_analysis["snippets"],
            "",
            builtin_map,
            banned_terms,
            f"{brand} {formal_name} {spoken_product}".strip(),
        ):
            raise ValueError("[UNVERIFIED_OFFER] 指定された特典・販売条件が根拠原文（商品説明・公開URL）で確認できないため登録を拒否しました。")
        anchor_ep = episodes[rec_angle]
        sale_lines = [
            compress_japanese_to_budget(f"{full_name}気になってた人、今チェックしてほしい。", 38),
            anchor_ep["lines_3clip"][1],
            "{offer_text}。左下のカートから見てみて。",
        ]
        episodes["sale_urgency"] = {
            "angle_id": "sale_urgency",
            "evidence_backed": True,
            "title": f"確定特典・セール決着編（{ot[:16]}）",
            "demand_vs": anchor_ep["demand_vs"],
            "scene_summary": anchor_ep["scene_summary"],
            "benefit_core": anchor_ep["benefit_core"],
            "lines_3clip": sale_lines,
            "telops": build_telops_for_lines([ln.replace("{offer_text}", ot) for ln in sale_lines], full_name),
        }

    if fetched.get("ok") and cleaned_raw:
        prov_status = "url_and_reviews_researched"
        prov_label = f"URL＋原文リサーチ済（{fetched['method']}）"
    elif fetched.get("ok"):
        prov_status = "url_researched"
        prov_label = f"URL自動リサーチ済（{fetched['method']}）"
    else:
        prov_status = "text_researched"
        prov_label = "商品説明・口コミ原文リサーチ済"

    # Synchronize price_disp, cap_disp, formal_name, and backing_specs strictly with formal_initial + stored evidence_snippets so every ready case is 100% self-reimportable!
    verified_snips_list = [_strip_snippet_label_prefix(sn) for sn in ev_analysis["snippets"] if _strip_snippet_label_prefix(sn)]
    verified_snips_raw = "\n".join(verified_snips_list)
    snips_price, snips_cap_raw, snips_tech = extract_price_and_specs(
        f"{formal_initial}\n{verified_snips_raw}",
        title_ctx=init_title_ctx,
    )
    snips_cap = filter_cap_disp_by_mechanics(snips_cap_raw, mech_id)
    price_disp = snips_price
    cap_disp = snips_cap
    if legal_class == "food":
        tech_spec = ""
    elif not (tech_spec == "22.5W" and mech_id == "plug_in_powerbank" and "Anker Nano Power Bank" in formal_name):
        tech_spec = snips_tech
    formal_name = enrich_formal_name_with_sku_variants(formal_initial, verified_snips_raw, cap_disp)
    case_id = compute_sku_case_id(spoken_product, brand, formal_name, allow_builtin_alias=not has_custom_input)

    bs_sents: list[str] = []
    for sn_item in verified_snips_list:
        cand_bs = ("。".join(bs_sents + [sn_item]) + "。")
        if len(cand_bs) <= 180:
            bs_sents.append(sn_item)
        else:
            break
    auto_backing_specs = ("。".join(bs_sents) + "。") if bs_sents else "未確認（仕様暗唱禁止）"

    built_rec: dict[str, Any] = {
        "case_id": case_id,
        "sku_key": f"{brand.lower()}::{formal_name.lower()}::{cap_disp.lower()}",
        "readiness": "ready",
        "product": spoken_product,
        "formal_name": formal_name,
        "printed_label_keep": f"Keep exact printed typography on @Image1 unaltered (do not substitute spoken shorthand '{spoken_product}')",
        "brand": brand,
        "category_label": f"{legal_obj['label']} / {mech_obj['label'].split('（')[0]}",
        "legal_class": legal_class,
        "proof_profile": proof_profile,
        "container_mechanics": mech_id,
        "rinse_mode": tax["rinse_mode"],
        "target_actor": tax["target_actor"],
        "is_bundle_set": tax["is_bundle"],
        "recommended_angle": rec_angle,
        "visual_overrides": vis_overrides,
        "keyframe_overrides": ev_analysis.get("keyframe_overrides") or {},
        "shot_overrides": ev_analysis["shot_overrides"],
        "lighting_override": ev_analysis["lighting_override"],
        "research_provenance": {
            "status": prov_status,
            "status_label": prov_label,
            "researched_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "sources": safe_sources,
            "evidence_snippets": ev_analysis["snippets"],
        },
        "confirmed_facts": {
            "price_display": price_disp,
            "capacity_display": cap_disp,
            "technical_spec": tech_spec,
            "appearance_note": f"{mech_obj['label']}（@Image1 実物写真の形状・印字を不変ロック）",
            "verified_offer_text": verified_offer_text.strip(),
            "backing_specs": auto_backing_specs,
        },
        "ng_boundaries": {
            "banned_terms": banned_terms,
            "caution_note": " ".join([legal_obj["default_caution"]] + ev_analysis["cautions"]),
        },
        "buying_objections": mech_obj["buying_objections"],
        "episodes": episodes,
        "muse_deep_research_prompt": build_muse_deep_research_prompt(formal_name, brand, safe_url),
    }

    # Self-reimport invariance gate: if backing_specs had unverified promo tokens, strip to "未確認（仕様暗唱禁止）"; if still not reimportable, fail closed!
    self_ok, self_err, _ = validate_imported_case(built_rec, r_brain=r_brain)
    if not self_ok and built_rec["confirmed_facts"]["backing_specs"] != "未確認（仕様暗唱禁止）":
        built_rec["confirmed_facts"]["backing_specs"] = "未確認（仕様暗唱禁止）"
        self_ok, self_err, _ = validate_imported_case(built_rec, r_brain=r_brain)
    if not self_ok:
        built_rec["readiness"] = "needs_evidence"
        built_rec["episodes"] = {}
        built_rec.pop("shot_overrides", None)
        built_rec.pop("lighting_override", None)
        built_rec["research_provenance"]["status"] = "needs_evidence"
        built_rec["research_provenance"]["status_label"] = "要根拠追加（自己再取込整合性チェックで保留中）"
        built_rec["research_provenance"]["evidence_snippets"] = list(ev_analysis["snippets"]) + [
            f"仕様・容量整合性チェックにより保留しています（{self_err}）。"
        ]
    return built_rec


# ============================================================================
# LEARNING MEMORY, 18-POINT DELIVERABLE AUDITOR & COMPILER
# ============================================================================

def empty_memory() -> dict[str, Any]:
    return {
        "schema": "muse2.prompt_memory.v2",
        "generation_count": 0,
        "learning_events_count": 0,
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
        same_prod = any(
            len(prod_low) >= 3 and (prod_low in t.lower() or (len(t) >= 3 and t.lower() in prod_low))
            for t in (s_row.get("product_tags") or [])
        )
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
            "transfer_roles": list(dict.fromkeys(matched_roles or ev_roles))[:5],
        })
    matches.sort(key=lambda x: (-int(x["same_product"]), -x["score"], -x["views_per_day"]))
    return matches[:5]


def audit_script_quality(
    lines: list[str],
    offer: str,
    case_banned_terms: list[str] | None = None,
    verified_offer_text: str = "",
    stale_offer_text: str = "",
) -> dict[str, Any]:
    joined = "\n".join(lines)
    scrubbed_for_offer = joined.replace(verified_offer_text, "") if (offer == "verified_sale" and verified_offer_text) else joined

    banned_hits: list[str] = []
    for bt in (case_banned_terms or []):
        clean_bt = bt.split("（")[0].strip()
        if clean_bt and clean_bt in scrubbed_for_offer:
            banned_hits.append(clean_bt)

    has_stale_offer = bool(
        offer == "verified_sale"
        and stale_offer_text
        and verified_offer_text
        and stale_offer_text != verified_offer_text
        and stale_offer_text in joined
    )

    checks: dict[str, bool] = {
        "no_pharma_or_exaggeration_ng": PHARMA_NG_RE.search(joined) is None,
        "no_defensive_disclaimer": DISCLAIMER_NG_RE.search(joined) is None,
        "no_unverified_or_stale_sale_claim": (not has_stale_offer) and (OFFER_WORD_RE.search(scrubbed_for_offer) is None),
        "no_case_specific_banned_terms": len(banned_hits) == 0,
        "no_spec_or_brochure_recitation": (SPEC_RECITATION_RE.search(joined) is None) and (BROCHURE_ADDON_RE.search(joined) is None),
        "no_third_person_review_hearsay": THIRD_PERSON_REVIEW_RE.search(joined) is None,
        "no_weak_hook_or_action_narration": all(WEAK_HOOK_OR_NARRATION_RE.search(ln) is None and AI_CLICHE_ENDING_RE.search(ln) is None for ln in lines),
        "no_ec_seo_title_spam": EC_SEO_SPAM_RE.search(joined) is None and ("【" not in joined) and ("】" not in joined) and ("{offer_text}" not in joined),
    }
    errors: list[str] = []
    if not checks["no_pharma_or_exaggeration_ng"]:
        m = PHARMA_NG_RE.search(joined)
        errors.append(f"[PHARMA_NG] 薬機法/景表法NG語 '{m.group(0) if m else ''}' を検出")
    if not checks["no_defensive_disclaimer"]:
        errors.append("[DISCLAIMER_NG] '※個人の感想です' 等の防御注記は禁止")
    if not checks["no_unverified_or_stale_sale_claim"]:
        errors.append("[OFFER_INVALID] 未確認または更新前の古い特典・セール文言が残っています")
    if not checks["no_case_specific_banned_terms"]:
        errors.append(f"[CASE_BANNED_TERM] 案件固有の禁止語 {banned_hits} を検出")
    if not checks["no_spec_or_brochure_recitation"]:
        errors.append("[BROCHURE_COPY_NG] 成分数・フリー処方の暗唱、または『〜なのも嬉しい』等のカタログ説明調を検出")
    if not checks["no_third_person_review_hearsay"]:
        errors.append("[HEARSAY_NG] 『口コミで〜』等の伝聞表現は禁止")
    if not checks["no_weak_hook_or_action_narration"]:
        errors.append("[WEAK_HOOK_OR_CLICHE_NG] 動作実況または『〜なの。』語尾を検出")
    if not checks["no_ec_seo_title_spam"]:
        errors.append("[EC_SPAM_NG] ECモールSEOタイトルノイズまたは未置換タグが残っています")

    passed = sum(1 for v in checks.values() if v)
    return {
        "audit_pass": passed == len(checks),
        "score": f"{passed}/{len(checks)}",
        "checks": checks,
        "errors": errors,
    }


def strip_slop_buzzwords(prompt: str) -> str:
    out = prompt
    for bw in BANNED_SLOP_BUZZWORDS:
        out = re.sub(rf"\b{re.escape(bw)}\b", "", out, flags=re.I)
    return re.sub(r"[ \t]{2,}", " ", out).strip()


def select_evolved_angle(
    requested_angle: str,
    available_episodes: dict[str, Any],
    product: str,
    offer: str,
    memory: dict[str, Any],
    recommended_angle: str = "skeptic_flip",
    auto_select: bool = False,
) -> tuple[str, str]:
    prod_key = product.strip().lower()
    retired = set((memory.get("product_retired_angles") or {}).get(prod_key, []))
    winners = (memory.get("product_winning_angles") or {}).get(prod_key, [])
    avail_keys = list(available_episodes.keys())
    if not avail_keys:
        raise ValueError("[NO_VALID_EPISODES] この案件で利用可能なエピソードがありません。")

    effective_req = recommended_angle if requested_angle in {"", "auto"} else requested_angle
    if effective_req == "sale_urgency" and offer != "verified_sale":
        effective_req = recommended_angle if recommended_angle in avail_keys else avail_keys[0]
    if effective_req not in avail_keys:
        effective_req = recommended_angle if recommended_angle in avail_keys else avail_keys[0]

    if auto_select or effective_req in retired:
        base_order = [recommended_angle] + [k for k in avail_keys if k != "sale_urgency"]
        if offer == "verified_sale" and "sale_urgency" in avail_keys:
            base_order.insert(0, "sale_urgency")
        order = list(dict.fromkeys(a for a in base_order if a in avail_keys))

        # First explore untested angles; once tested or if requested, exploit proven winner
        for cand in order:
            if cand not in retired and cand not in winners:
                reason = (
                    f"前回 '{effective_req}' が低再生退役のため未テストの '{cand}' へ自動ローテーション"
                    if effective_req in retired else f"案件リサーチ推奨の未テスト切り口 '{cand}' を自動選定"
                )
                return cand, reason
        for w in winners:
            if w in avail_keys and w not in retired:
                return w, f"過去WIN実績のある勝ち切り口 '{w}' を優先適用"

    reason_str = "案件リサーチ最優先エピソードを採用" if requested_angle in {"", "auto"} else "指定エピソードを採用"
    return effective_req, reason_str


def collect_active_learnings(
    product: str,
    proof_id: str,
    angle_id: str,
    memory: dict[str, Any],
    brain: dict[str, Any],
) -> dict[str, Any]:
    prod_key = product.strip().lower()
    ops = brain["repair_operators"]

    active_ids: list[str] = []
    # Note: initial repairs stay product-scoped unless seen >= 2 times in genre (prevents 1 noisy run polluting whole genre!)
    for sym_id, count in ((memory.get("product_repairs") or {}).get(prod_key) or {}).items():
        if count > 0 and sym_id in ops and sym_id not in active_ids:
            active_ids.append(sym_id)
    for sym_id, count in ((memory.get("genre_repairs") or {}).get(proof_id) or {}).items():
        if count >= 2 and sym_id in ops and sym_id not in active_ids:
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

    # Unified custom_rules schema supporting both CLI (image2_rule / video2_rule) and Web (rule)
    for cr in (memory.get("custom_rules") or []):
        cr_prod = (cr.get("product") or "").strip().lower()
        cr_genre = cr.get("genre") or ""
        if (not cr_prod and not cr_genre) or cr_prod == prod_key or (not cr_prod and cr_genre == proof_id):
            ir = cr.get("image2_rule") or ""
            vr = cr.get("video2_rule") or cr.get("rule") or ""
            if ir:
                img_patches.append(ir)
            if vr:
                vid_patches.append(vr)
            applied_notes.append(f"[custom] {cr.get('note') or vr or ir}")

    # Concrete WIN exemplar mutation (actually locks winning cadence & framing into generated prompt!)
    win_ex = [
        w for w in (memory.get("winning_exemplars") or [])
        if w.get("genre") == proof_id or (w.get("product") or "").lower() == prod_key
    ]
    if win_ex:
        same_angle_wins = [w for w in win_ex if w.get("angle_id") == angle_id or w.get("angle") == angle_id]
        lw = same_angle_wins[-1] if same_angle_wins else win_ex[-1]
        win_cps = lw.get("observed_cps") or lw.get("suggested_cps_cap") or lw.get("winning_cps") or 7.6
        win_patch = (
            f"Lock proven high-converting visual cadence from verified WIN run ({lw.get('product')} / {lw.get('angle_id') or lw.get('angle')}, target {win_cps} chars/s): "
            f"open immediately on active tactile motion at t=0.0s with crisp foreground contrast and hold the final product frame steady for clean cart eye-flow."
        )
        vid_patches.append(win_patch)
        img_patches.append("Apply proven WIN anchor framing: high-contrast tactile foreground clarity in the upper-center safe zone with clean uncluttered lower 35% cart margin.")
        applied_notes.append(
            f"[WIN構成ロック注入] {lw.get('product')}×{lw.get('angle_id') or lw.get('angle')} "
            f"(再生{lw.get('views', 0):,} / 注文{lw.get('orders', 0)}) の初動0.0sアクション＆終盤ホールド構造をプロンプトへ反映"
        )

    chars_per_sec_cap = round(max(6.2, min(9.2, 8.6 + pacing_delta)), 2)
    return {
        "active_repair_ids": active_ids,
        "image2_patches": img_patches,
        "video2_patches": vid_patches,
        "max_shots_per_clip": max_shots_per_clip,
        "chars_per_sec_cap": chars_per_sec_cap,
        "applied_notes": applied_notes,
        "winning_exemplars_matched": win_ex[-2:],
    }


def sanitize_daylight_for_evening(text: str) -> str:
    """Replaces residual daytime/morning/window-light phrases when a case is locked to evening indoor lamp lighting."""
    out = text
    replacements = [
        (r"\bnatural-light\b", "indoor-lamp"),
        (r"\bsunlit\b", "warm-lit"),
        (r"\bmorning\s+side-window\s+daylight\b", "warm evening bedside lamp light"),
        (r"\bmorning\s+window\s+daylight\b", "warm evening indoor lamp light"),
        (r"\bmorning\s+window\s+sunlight\b", "warm evening indoor lamp light"),
        (r"\bmorning\s+daylight\b", "warm evening indoor lamp light"),
        (r"\bafternoon\s+daylight\b", "warm evening indoor lamp light"),
        (r"\bnatural\s+window\s+daylight\b", "warm evening indoor lamp light"),
        (r"\bwindow\s+daylight\b", "warm evening indoor lamp light"),
        (r"\bnatural\s+daylight\b", "warm evening indoor lamp"),
        (r"\bdaylight\b", "warm evening lamp light"),
        (r"\bmorning\s+window\s+light\b", "warm evening indoor lamp light"),
        (r"\bafternoon\s+window\s+light\b", "warm evening indoor lamp light"),
        (r"\bside[- ]window\s+light\b", "warm bedside lamp light"),
        (r"\bwindow\s+highlights\b", "warm lamp highlights"),
        (r"\bwindow\s+highlight\b", "warm lamp highlight"),
        (r"\bwindow\s+light\b", "warm evening indoor lamp light"),
        (r"\bmorning\s+light\b", "warm evening lamp light"),
        (r"\bmorning\s+room\s+tone\b", "quiet evening room tone"),
    ]
    for pat, rep in replacements:
        out = re.sub(pat, rep, out, flags=re.I)
    return out


def audit_compiled_prompts(
    keyframes: list[dict[str, Any]],
    clips: list[dict[str, Any]],
    cps_cap: float,
    forbidden_container_words: list[str] | None = None,
    is_evening_mode: bool = False,
) -> dict[str, Any]:
    """10-Point Mechanical Prompt Quality Audit including per-shot speech density, evening lighting coherence, and Step-1 @Image1-only asset hygiene."""
    all_kf_text = " ".join(k["prompt"] for k in keyframes)
    all_clip_text = " ".join(c["prompt"] for c in clips)
    all_prompt_text = all_kf_text + " " + all_clip_text
    forbidden = forbidden_container_words or []

    container_clean = all(
        not re.search(rf"\b{re.escape(fw)}\b", all_prompt_text, re.I)
        for fw in forbidden
    )
    evening_clean = (
        not re.search(r"\b(?:daylight|sunlit|morning\s+window|morning\s+light|morning\s+room|8:00\s*am)\b", all_prompt_text, re.I)
        if is_evening_mode else True
    )
    # Check per-shot speech density <= cps_cap and zero leading comma in quotes
    shot_pacing_ok = True
    for c in clips:
        for st in c.get("timed_shots") or []:
            cl = st.get("clause") or ""
            if cl.startswith(("、", "。", "！", "？")):
                shot_pacing_ok = False
            if st.get("cps", 0.0) > cps_cap:
                shot_pacing_ok = False

    safe_zone_re = re.compile(r"lower[\s\-](?:35%|third|foreground)|upper[\s\-]center", re.I)

    checks: dict[str, bool] = {
        "case_sensitive_Image1_bound_and_no_unattached_Image2_in_step1": (
            all(
                "@Image1" in k["prompt"]
                and ("@Image2" in k["prompt"]) == any(str(r).startswith("@Image2") for r in (k.get("reference_inputs") or []))
                for k in keyframes
            )
            and all("@Image1" in c["prompt"] and "@Image2" in c["prompt"] for c in clips)
        ),
        "no_lowercase_image_tag_bug": "@image" not in all_prompt_text,
        "five_beat_single_paragraph_image2": all("\n" not in k["prompt"].strip() and len(k["prompt"]) >= 220 for k in keyframes),
        "inline_quoted_dialogue_and_per_shot_density_ok": (
            shot_pacing_ok and all("Shot 1" in c["prompt"] and 'saying: "' in c["prompt"] for c in clips)
        ),
        "hard_cut_explicit_scale_jump": all("Hard cut to " in c["prompt"] and "including after each hard cut" in c["prompt"] for c in clips),
        "no_background_music_enforced": all("no background music" in c["prompt"].lower() for c in clips),
        "no_onscreen_text_enforced": all("no burned-in" in c["prompt"].lower() or "no on-screen text" in c["prompt"].lower() for c in clips),
        "safe_zone_occupancy_specified": all(bool(safe_zone_re.search(k["prompt"])) for k in keyframes),
        "zero_banned_slop_buzzwords": all(
            not re.search(rf"\b{re.escape(bw)}\b", all_prompt_text, re.I)
            for bw in BANNED_SLOP_BUZZWORDS
        ),
        "container_mechanics_physically_consistent": container_clean and evening_clean and all("@Image1" in c["reference_inputs"][0] for c in clips),
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "audit_pass": passed == len(checks),
        "score": f"{passed}/{len(checks)}",
        "checks": checks,
    }


def compile_muse2_pack(
    case_id: str = "",
    product: str = "",
    brand: str = "",
    category: str = "",
    url: str = "",
    raw_text: str = "",
    proof_profile: str = "",
    container_mechanics: str = "",
    custom_lines: list[str] | None = None,
    angle_id: str = "auto",
    auto_angle: bool = False,
    mode: str = "pro_3clip",
    persona: str = "faceless_hand",
    offer: str = "none",
    offer_text: str = "",
    memory_path: Path | None = None,
    cases_db_path: Path | None = None,
    auto_register_if_missing: bool = True,
) -> dict[str, Any]:
    brain = load_prompt_brain()
    r_brain = load_research_brain()
    memory = load_memory(memory_path)
    local_cases_p = cases_db_path or DEFAULT_LOCAL_CASES_DB_PATH
    cases_map = load_merged_cases_db(local_cases_p)

    case_rec = None if (raw_text.strip() or url.strip()) else find_case_in_db(cases_map, case_id=case_id, product=product, brand=brand)
    if case_rec is None:
        if not product and not url and not raw_text:
            raise ValueError("[EMPTY_INPUT] --case-id または --product（または --url / --raw-text）を指定してください。")
        case_rec = research_and_build_case(
            product_input=product,
            brand_input=brand,
            url=url,
            raw_text=raw_text,
            verified_offer_text=offer_text if offer == "verified_sale" else "",
        )
        if auto_register_if_missing:
            upsert_case_to_db(case_rec, local_cases_p)

    # HARD READINESS & EVIDENCE GATE: Never compile fake/ungrounded prompts for unverified SKUs!
    if (
        case_rec.get("readiness", "ready") != "ready"
        or case_rec.get("container_mechanics") == "unknown"
        or not (case_rec.get("episodes") or {})
    ):
        raise ValueError(
            f"[CASE_NOT_READY:{case_rec.get('readiness')}] 「{case_rec.get('formal_name') or case_rec.get('product')}」は商品仕様・根拠が未確定のため、捏造防止ゲートにより本番プロンプト出力を停止しました。"
            f"商品特徴・口コミを1行以上追加して再researchするか、検証済みMuse Web検索JSONを取り込んでください。"
        )

    product = case_rec["product"]
    brand = brand or case_rec.get("brand") or ""
    mech_id = container_mechanics or case_rec.get("container_mechanics") or "dropper_bottle"
    if mech_id not in r_brain["container_mechanics"]:
        raise ValueError(f"[INVALID_MECHANIC] 未対応の容器メカニック: {mech_id}")
    bp = r_brain["container_mechanics"][mech_id]
    proof_id, proof_obj = detect_proof_profile(
        product,
        category or case_rec.get("category_label", ""),
        proof_profile or case_rec.get("proof_profile", bp["proof_profile"]),
    )

    stored_offer = (case_rec.get("confirmed_facts") or {}).get("verified_offer_text") or ""
    active_offer_text = offer_text.strip() if offer_text.strip() else stored_offer
    if offer == "verified_sale" and not active_offer_text:
        offer = "none"
    builtin_map_c = load_builtin_cases_map()
    builtin_id_c = case_rec.get("case_id") if case_rec.get("case_id") in builtin_map_c else ""
    prov_snips_c = ((case_rec.get("research_provenance") or {}).get("evidence_snippets")) or []
    case_banned_c = ((case_rec.get("ng_boundaries") or {}).get("banned_terms")) or []
    target_ctx_c = f"{brand} {case_rec.get('formal_name') or product} {product}".strip()
    if offer == "verified_sale" and active_offer_text:
        if not is_verified_offer_grounded(active_offer_text, prov_snips_c, builtin_id_c, builtin_map_c, case_banned_c, target_ctx_c):
            raise ValueError("[UNVERIFIED_OFFER] 指定された特典・セール条件が案件DBの根拠原文で確認できないため出力を停止しました。")

    eps = dict(case_rec.get("episodes") or {})
    rec_angle = case_rec.get("recommended_angle") or "skeptic_flip"

    # Dynamic sale_urgency rebuild whenever verified_sale + offer_text is supplied/updated!
    if offer == "verified_sale" and active_offer_text:
        full_n = f"{brand}の{product}" if brand and brand.lower() not in product.lower() else product
        base_ep = eps.get(rec_angle) or next(iter(eps.values()))
        if "sale_urgency" in eps and "{offer_text}" in "\n".join(eps["sale_urgency"]["lines_3clip"]):
            s_template = eps["sale_urgency"]
            rebuilt_lines = [ln.replace("{offer_text}", active_offer_text) for ln in s_template["lines_3clip"]]
            eps["sale_urgency"] = {**s_template, "lines_3clip": rebuilt_lines}
        else:
            rebuilt_lines = [
                f"{full_n}気になってた人、今チェックしてほしい。",
                base_ep["lines_3clip"][1],
                f"{active_offer_text}。左下のカートから見てみて。",
            ]
            eps["sale_urgency"] = {
                "angle_id": "sale_urgency",
                "evidence_backed": True,
                "title": f"確定特典・セール決着編（{active_offer_text[:18]}）",
                "demand_vs": base_ep["demand_vs"],
                "scene_summary": base_ep["scene_summary"],
                "benefit_core": base_ep["benefit_core"],
                "lines_3clip": rebuilt_lines,
            }

    chosen_angle_id, angle_reason = select_evolved_angle(
        angle_id, eps, product, offer, memory, recommended_angle=rec_angle, auto_select=auto_angle
    )
    angle = ANGLE_ARCHETYPES.get(chosen_angle_id, ANGLE_ARCHETYPES["skeptic_flip"])
    learned = collect_active_learnings(product, proof_id, chosen_angle_id, memory, brain)
    db_matches = match_winning_db(product, proof_id, proof_obj, offer=offer)

    ep = eps[chosen_angle_id]
    if not custom_lines and not ep.get("evidence_backed", False):
        raise ValueError(f"[UNGROUNDED_EPISODE] 選択されたエピソード '{chosen_angle_id}' はSKU別根拠が未確認（evidence_backed=false）のため出力を停止しました。")
    # Budget per 6s clip leaves breathing room so every individual shot stays <= chars_per_sec_cap
    max_chars_6s = min(40, int(round(4.9 * learned["chars_per_sec_cap"])))

    if custom_lines is not None:
        if not isinstance(custom_lines, list) or len(custom_lines) != 3 or any(not isinstance(x, str) for x in custom_lines):
            raise ValueError("[INVALID_CUSTOM_LINES] custom_lines は3本の文字列配列で指定してください。")
        if any(x.strip() for x in custom_lines):
            ep_base_lns = [ln.replace("{offer_text}", active_offer_text) for ln in ep["lines_3clip"]]
            raw_3lines = [
                custom_lines[idx_cl].strip() if custom_lines[idx_cl].strip() else ep_base_lns[idx_cl]
                for idx_cl in range(3)
            ]
            caution_blob_c = "。\n".join(prov_snips_c) + "。\n" + str(((case_rec.get("ng_boundaries") or {}).get("caution_note")) or "")
            canon_b_lns_custom: list[set[str]] | None = None
            if builtin_id_c and builtin_id_c in builtin_map_c:
                canon_b_lns_custom = [
                    {
                        ep_base_lns[idx_cb],
                        compress_japanese_to_budget(ep_base_lns[idx_cb], max_chars_6s),
                        compress_japanese_to_budget(ep_base_lns[idx_cb], 40),
                        compress_japanese_to_budget(ep_base_lns[idx_cb], 38),
                    }
                    for idx_cb in range(3)
                ]
            g_ok_c, g_err_c = verify_episode_grounded_in_snippets(
                raw_3lines,
                prov_snips_c,
                product,
                brand,
                case_rec.get("formal_name") or product,
                caution_blob_c,
                cat_label=case_rec.get("category_label") or "",
                verified_offer=active_offer_text if offer == "verified_sale" else "",
                is_sale=(offer == "verified_sale" and bool(active_offer_text)),
                canon_builtin_lines=canon_b_lns_custom,
                mech_id=mech_id,
            )
            if not g_ok_c:
                raise ValueError(f"[UNGROUNDED_CUSTOM_LINES] {g_err_c}")
            v_ok_c, v_err_c = verify_visual_prompts_consistent_with_evidence("\n".join(raw_3lines), prov_snips_c, mech_id, target_ctx_c)
            if not v_ok_c:
                raise ValueError(f"[UNGROUNDED_CUSTOM_LINES] {v_err_c}")
        else:
            raw_3lines = [ln.replace("{offer_text}", active_offer_text) for ln in ep["lines_3clip"]]
    else:
        raw_3lines = [ln.replace("{offer_text}", active_offer_text) for ln in ep["lines_3clip"]]

    dialogues = [compress_japanese_to_budget(ln, max_chars_6s) for ln in raw_3lines]
    full_name = f"{brand}の{product}" if brand and brand.lower() not in product.lower() else product
    telops = build_telops_for_lines(dialogues, full_name)

    case_banned = (case_rec.get("ng_boundaries") or {}).get("banned_terms") or []
    script_audit = audit_script_quality(
        dialogues,
        offer=offer,
        case_banned_terms=case_banned,
        verified_offer_text=active_offer_text,
        stale_offer_text=stored_offer,
    )
    if not script_audit["audit_pass"]:
        raise ValueError("\n".join(script_audit["errors"]))

    vis_ov = case_rec.get("visual_overrides") or {}
    kf_ov = case_rec.get("keyframe_overrides") or {}
    shot_ov = case_rec.get("shot_overrides") or {}
    lighting_str = case_rec.get("lighting_override") or angle["lighting"]
    is_evening_mode = bool(case_rec.get("lighting_override")) and bool(re.search(r"\b(?:evening|night)\b", lighting_str, re.I))
    hand_actor = vis_ov.get("hand_actor") or "a clean natural Japanese hand"
    pkg_detail = vis_ov.get("package_visual") or ""
    tex_detail = vis_ov.get("texture_visual") or ""
    cable_note = vis_ov.get("cable_behavior") or ""

    persona_clause = resolve_creator_persona_description(case_rec.get("target_actor") or "neutral_hand", hand_actor, persona)
    label_lock_clause = "Preserve all printed label typography, emblem geometry, and colors exactly as shown in @Image1 without inventing or altering any characters."
    pkg_clause = f" Exact package appearance: {pkg_detail}." if pkg_detail else ""
    tex_clause = f" Physical material texture: {tex_detail}." if tex_detail else ""
    cable_clause = f" {cable_note}" if cable_note else ""
    img_extra = (" " + " ".join(learned["image2_patches"])) if learned["image2_patches"] else ""
    vid_extra = (" " + " ".join(learned["video2_patches"])) if learned["video2_patches"] else ""

    # Storyboard: the script decides the role of every shot, and each role gets the visual that proves that line.
    u_brain = load_ugc_structure_brain()
    storyboard = compose_ugc_storyboard(
        ep,
        dialogues,
        mech_id,
        persona,
        case_rec.get("target_actor") or "neutral_hand",
        [
            shot_ov.get("clip1_shots_3") or bp["clip1_shots_3"],
            shot_ov.get("clip2_shots_3") or bp["clip2_shots_3"],
            shot_ov.get("clip3_shots_3") or bp["clip3_shots_3"],
        ],
        learned["max_shots_per_clip"],
        mode,
        bp.get("forbidden_words") or [],
        u_brain,
        learned["chars_per_sec_cap"],
        ugc_product_terms(case_rec),
    )
    sb_kf1 = storyboard["kf1"]
    sb_kf2 = storyboard["kf2"]

    # Step 1: Muse Image 2 Keyframes (KF1 = @Image1 only; KF2/KF3 also attach the generated KF1 as @Image2 for identity/room continuity)
    shot_genre_str = kf_ov.get("shot_genre") or bp["shot_genre"]
    ctx_rest_str = kf_ov.get("context_rest") or bp["context_rest"]
    kf_defs = [
        (
            "KF1_hook_anchor",
            keyframe_reference_inputs("KF1_hook_anchor"),
            sb_kf1[0] if sb_kf1 else (kf_ov.get("kf1_subject") or bp["kf1_subject"]),
            sb_kf1[1] if sb_kf1 else (kf_ov.get("kf1_evidence") or tex_detail or bp["kf1_evidence"]),
        ),
        (
            "KF2_proof_peak",
            keyframe_reference_inputs("KF2_proof_peak"),
            sb_kf2[0] if sb_kf2 else (kf_ov.get("kf2_subject") or bp["kf2_subject"]),
            sb_kf2[1] if sb_kf2 else (kf_ov.get("kf2_evidence") or tex_detail or bp["kf2_evidence"]),
        ),
        ("KF3_hero_cta", keyframe_reference_inputs("KF3_hero_cta"), kf_ov.get("kf3_subject") or bp["kf3_subject"], kf_ov.get("kf3_evidence") or bp["kf3_evidence"]),
    ]
    image2_keyframes: list[dict[str, Any]] = []
    for kf_id, refs, subj, evid in kf_defs:
        raw_kf = (
            f"{shot_genre_str} featuring {subj}, {persona_clause}.{keyframe_continuity_clause(kf_id, persona)} "
            f"{label_lock_clause}{pkg_clause} "
            f"Physical details show {evid}. "
            f"Grounded in {ctx_rest_str}. "
            f"{lighting_str}, ungraded smartphone auto-exposure, fine raw mobile sensor grain, zero beauty-filter smoothing, no floating text overlays, no watermarks.{img_extra}"
        )
        if is_evening_mode:
            raw_kf = sanitize_daylight_for_evening(raw_kf)
        p_5beat = strip_slop_buzzwords(raw_kf)
        image2_keyframes.append({
            "id": kf_id,
            "model": "muse-image-2",
            "aspect_ratio": "9:16",
            "resolution": "2k",
            "reference_inputs": refs,
            "prompt": p_5beat,
        })

    # Step 2: Muse Video 2 Multi-Shot Director Prompts (Clause-safe + Proportional timing)
    n_shots_clip = learned["max_shots_per_clip"]
    voice_profile = resolve_voice_profile(case_rec.get("target_actor") or "neutral_hand", persona)
    delivery_tag = (
        f"accompanied by a natural close-mic off-screen Japanese voice ({voice_profile}) saying"
        if persona == "faceless_hand"
        else f"with natural on-camera / close-mic Japanese vocal delivery and authentic lip-sync ({voice_profile}) saying"
    )

    composed_clips = polish_storyboard_shots(storyboard["clips"], tex_detail, mech_id, is_evening_mode)

    def render_clip_from_timed(timed_shots: list[dict[str, Any]], anchor_kf: str) -> str:
        shot_blocks: list[str] = []
        foley_list: list[str] = []
        for st in timed_shots:
            i_s = st["index"]
            t0, t1 = st["t0"], st["t1"]
            cam_scale = st["camera"]
            phys_act = st["action"]
            cl = st["clause"]
            prefix = f"Shot {i_s} ({t0:.1f}–{t1:.1f}s): {cam_scale[:1].upper() + cam_scale[1:]}," if i_s == 1 else f"Shot {i_s} ({t0:.1f}–{t1:.1f}s): Hard cut to {cam_scale},"
            dlg_part = f', {delivery_tag}: "{cl}"' if cl else " (continuous natural handheld micro-sway and tactile contact Foley hold, zero speech)"
            shot_blocks.append(f"{prefix} {phys_act}{dlg_part}.")
            foley_list.append(st["foley"])

        header = (
            f"Raw unedited vertical 9:16 handheld mobile video (24mm native wide-angle lens, deep natural room focus without artificial portrait blur, organic wrist micro-sway and subtle breathing drift) "
            f"referencing @Image1 (the exact physical product package, keeping its geometry, lid/cap, color, and printed typography untouched across every cut) "
            f"and @Image2 (the generated 2K keyframe {anchor_kf} from Step 1 as the identity, room, lighting, and framing anchor). "
            f"{persona_clause.capitalize()}.{clip_identity_lock_clause(persona)}{pkg_clause}{tex_clause}{cable_clause} {lighting_str}."
        )
        audio_tail = (
            f"Audio: {', '.join(foley_list)}, raw close-mic untreated room acoustics, natural Japanese vocal track, "
            f"no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.{vid_extra}"
        )
        return strip_slop_buzzwords(header + "\n\n" + "\n".join(shot_blocks) + "\n\n" + audio_tail)

    if mode == "fast_1clip":
        fast_raw = composed_clips[0]
        fast_clauses = [dialogues[i_p] if i_p >= 0 else "" for i_p in storyboard["fast_clause_plan"]]
        fast_silent_idx = fast_clauses.index("") if "" in fast_clauses else 3
        c_counts = [count_jp_chars(d) for d in fast_clauses]
        cap_f = learned["chars_per_sec_cap"]
        safe_cps = max(5.6, cap_f - 0.5)
        min_silent_f = 1.2
        reqs = [max(1.8, round(math.ceil((c / safe_cps) * 10.0) / 10.0, 1)) if c > 0 else min_silent_f for c in c_counts]
        if sum(reqs) <= 16.0:
            rem_f = round(16.0 - sum(reqs), 2)
            weights_f = [1.0 if c == 0 else float(c + 4.0) for c in c_counts]
            ws_f = sum(weights_f) or 1.0
            durs = [round(reqs[i] + rem_f * (weights_f[i] / ws_f), 1) for i in range(4)]
        else:
            hard_f = [max(1.6, round(math.ceil((c / cap_f) * 10.0) / 10.0, 1)) if c > 0 else 1.0 for c in c_counts]
            rem_f = max(0.0, round(16.0 - sum(hard_f), 2))
            weights_f = [0.2 if c == 0 else float(c) for c in c_counts]
            ws_f = sum(weights_f) or 1.0
            durs = [round(hard_f[i] + rem_f * (weights_f[i] / ws_f), 1) for i in range(4)]
        diff_t = int(round((16.0 - sum(durs)) * 10))
        for _ in range(abs(diff_t)):
            if diff_t > 0:
                bi = max(range(4), key=lambda k: (c_counts[k] / durs[k]) if c_counts[k] > 0 else 0.01)
                durs[bi] = round(durs[bi] + 0.1, 1)
            else:
                cands = [k for k in range(4) if (c_counts[k] == 0 and durs[k] - 0.1 >= 1.0 - 1e-6) or (c_counts[k] > 0 and (c_counts[k] / (durs[k] - 0.1)) <= cap_f)]
                pk = min(cands, key=lambda k: (c_counts[k] / durs[k]) if c_counts[k] > 0 else -1.0) if cands else fast_silent_idx
                durs[pk] = max(1.0, round(durs[pk] - 0.1, 1))
        timed_fast: list[dict[str, Any]] = []
        cur = 0.0
        for idx_f, ((cam, act, foley), cl, dur) in enumerate(zip(fast_raw, fast_clauses, durs), start=1):
            t0 = round(cur, 1)
            t1 = round(16.0 if idx_f == 4 else cur + dur, 1)
            ad = max(1.0, round(t1 - t0, 1))
            ch = count_jp_chars(cl)
            timed_fast.append({
                "index": idx_f, "t0": t0, "t1": t1, "duration": ad,
                "camera": cam, "action": act, "foley": foley,
                "clause": cl, "chars": ch, "cps": round(ch / ad, 2) if ch > 0 else 0.0,
            })
            cur = t1
        video2_clips = [{
            "id": "CLIP_ALL_16S",
            "title": "16秒一発マルチショット（4カット比例尺配分・reference_images一貫性ロック）",
            "model": "muse-video-2",
            "conditioning_mode": "reference_images",
            "duration": 16,
            "aspect_ratio": "9:16",
            "resolution": "720p",
            "reference_inputs": ["@Image1 (商品実物写真)", "@Image2 (STEP 1のKF1_hook_anchor)"],
            "spoken_japanese": " ".join(dialogues),
            "timed_shots": timed_fast,
            "prompt": render_clip_from_timed(timed_fast, "KF1_hook_anchor"),
        }]
    else:
        c_specs = [
            ("CLIP1_HOOK_6S", f"Scene 1（0〜6秒）：冒頭2秒アンカー＆導入（{n_shots_clip}カット比例配分）", "KF1_hook_anchor", composed_clips[0], dialogues[0]),
            ("CLIP2_PROOF_6S", f"Scene 2（6〜12秒）：物理変化マクロ＆体験実証（{n_shots_clip}カット比例配分）", "KF2_proof_peak", composed_clips[1], dialogues[1]),
            ("CLIP3_CTA_6S", f"Scene 3（12〜18秒）：商品提示＆左下カート誘導（{n_shots_clip}カット比例配分）", "KF3_hero_cta", composed_clips[2], dialogues[2]),
        ]
        video2_clips = []
        for c_i, (cid, ctitle, kf_id, r_shots, dlg) in enumerate(c_specs):
            t_shots = allocate_timed_shots(r_shots, dlg, n_shots_clip, 6.0, learned["chars_per_sec_cap"], silent_tail=(c_i == storyboard["silent_peak_clip"]))
            video2_clips.append({
                "id": cid,
                "title": ctitle,
                "model": "muse-video-2",
                "conditioning_mode": "reference_images",
                "duration": 6,
                "aspect_ratio": "9:16",
                "resolution": "720p",
                "reference_inputs": ["@Image1 (商品実物写真)", f"@Image2 (STEP 1の{kf_id})"],
                "spoken_japanese": dlg,
                "timed_shots": t_shots,
                "prompt": render_clip_from_timed(t_shots, kf_id),
            })

    prompt_audit = audit_compiled_prompts(
        image2_keyframes,
        video2_clips,
        cps_cap=learned["chars_per_sec_cap"],
        forbidden_container_words=bp.get("forbidden_words") or [],
        is_evening_mode=is_evening_mode,
    )
    p_pass = sum(1 for v in prompt_audit["checks"].values() if v)
    s_pass = sum(1 for v in script_audit["checks"].values() if v)
    combined_audit = {
        "audit_pass": prompt_audit["audit_pass"] and script_audit["audit_pass"],
        "audit_scope": "format_safety_and_pacing_18pt",
        "evidence_backed": bool(ep.get("evidence_backed", False)),
        "score": f"{p_pass + s_pass}/18",
        "prompt_score": prompt_audit["score"],
        "script_score": script_audit["score"],
        "prompt_checks": prompt_audit["checks"],
        "script_checks": script_audit["checks"],
    }
    if not combined_audit["audit_pass"]:
        failed_p = [k for k, v in prompt_audit["checks"].items() if not v]
        raise ValueError(f"[PROMPT_AUDIT_FAIL] プロンプト機械監査に失敗しました: {failed_p}")

    all_vis_txt = " ".join(k["prompt"] for k in image2_keyframes) + " " + " ".join(c["prompt"] for c in video2_clips)
    prov_snips = ((case_rec.get("research_provenance") or {}).get("evidence_snippets")) or []
    vis_ok_c, vis_err_c = verify_visual_prompts_consistent_with_evidence(
        all_vis_txt,
        prov_snips,
        mech_id,
        f"{brand} {case_rec.get('formal_name') or product} {product}".strip(),
    )
    if not vis_ok_c:
        raise ValueError(f"[VISUAL_EVIDENCE_MISMATCH] {vis_err_c}")

    structure_audit = audit_ugc_structure(
        dialogues,
        [c["timed_shots"] for c in video2_clips],
        storyboard,
        learned["chars_per_sec_cap"],
        bool(shot_ov.get("clip2_shots_3")),
        u_brain,
        " ".join([brand, str(case_rec.get("formal_name") or ""), product, str(case_rec.get("category_label") or "")]),
    )

    total_chars = sum(count_jp_chars(d) for d in dialogues)
    total_sec = 16 if mode == "fast_1clip" else 18
    total_cuts = 4 if mode == "fast_1clip" else (3 * n_shots_clip)
    gen_num = int(memory.get("learning_events_count", memory.get("generation_count", 0))) + 1

    # Do NOT leak skincare account @handles into cross-genre Muse instructions!
    same_prod_matches = [m for m in db_matches if m["same_product"]]
    if same_prod_matches:
        ref_structure_for_muse = "同一商材の上位構成（0.0-2.0s 実物提示 → 核心テクスチャ実演 → 正面ラベル＆左下余白ホールド）"
    elif db_matches:
        roles_chain = " → ".join(db_matches[0]["transfer_roles"][:4])
        ref_structure_for_muse = f"252本DB構造移植（撮影進行骨格のみ転用: {roles_chain}）"
    else:
        ref_structure_for_muse = f"汎用勝ち骨格 {angle['universal_pattern']} × {proof_obj['label']}"

    clean_prod_tag = re.sub(r"[^\wァ-ヶー一-龠々]+", "", product)
    clean_brand_tag = re.sub(r"[^\wァ-ヶー一-龠々]+", "", brand) if brand else ""
    learned_banner = (
        "\n".join(f"  - {nt}" for nt in learned["applied_notes"])
        if learned["applied_notes"] else "  - 初期実測コーパス R01〜R08（8原則）＋案件DB容器・極性ロックを標準適用"
    )

    muse_agent_master_prompt = (
        f"あなたはTikTok Shop特化の『案件DB連動・自己進化型 Muse 2 クリエイティブディレクター（Learn Rev #{gen_num}）』です。\n"
        f"ユーザーが添付した商品実物写真1枚を厳密に大文字タグ `@Image1` としてロックし、"
        f"案件DB設計（案件ID: `{case_rec['case_id']}` / 容器構造: `{bp['label']}` / エピソード: 『{ep['title']}』 / 撮影進行骨格: {ref_structure_for_muse}）に従って、"
        f"① STEP 1で Muse Image 2（9:16・2K）キーフレーム3枚を生成（KF1は `@Image1` のみ参照、KF2・KF3は `@Image1` と生成済みKF1（`@Image2`）を参照して同じ人物・手元・部屋を保つ） → ② STEP 2で `@Image1`（実物写真）と `@Image2`（STEP 1で生成した対応キーフレーム）の2枚を `reference_images` に渡して Muse Video 2（9:16・720p・音声同期）を生成（カットが切り替わっても `@Image2` と同じ人物・同じ手元のまま） → ③ STEP 3の検品基準で出力映像・音声を確認し、崩れがあれば最大2回リテイクしてから提出してください。\n\n"
        f"【案件DBリサーチ要約（自動適用済み・未確認仕様や他ジャンル要素の混入厳禁）】\n"
        f"  - 比較需要: {ep['demand_vs']}\n"
        f"  - 切り取る1場面: {ep['scene_summary']}\n"
        f"  - 案件NG・注意事項: {(case_rec.get('ng_boundaries') or {}).get('caution_note', '')}\n\n"
        f"【適用中の学習メモリー（発話密度上限 {learned['chars_per_sec_cap']}字/秒）】\n"
        f"{learned_banner}\n\n"
        f"---\n"
        f"### STEP 1: Muse Image 2 キーフレーム生成（9:16 / 2K / KF1は `@Image1` のみ、KF2・KF3は `@Image1` + 生成済みKF1を `@Image2` として参照）\n\n"
        + "\n\n".join(f"#### {kf['id']}\n```text\n{kf['prompt']}\n```" for kf in image2_keyframes)
        + "\n\n---\n"
        f"### STEP 2: Muse Video 2 マルチショット動画生成（9:16 / 720p / `reference_images`: `@Image1` + `@Image2`）\n"
        f"※各クリップの `@Image2` には、上の STEP 1 で生成した対応キーフレーム画像を割り当ててください。\n\n"
        + "\n\n".join(
            f"#### {vc['title']}（duration: {vc['duration']}s / refs: {', '.join(vc['reference_inputs'])}）\n```text\n{vc['prompt']}\n```"
            for vc in video2_clips
        )
        + "\n\n---\n"
        f"### STEP 3: 提出前のマルチモーダル検品＆リテイク基準\n"
        f"1. 容器形状・印字が `@Image1`（{bp['label']}）から変形・文字化けした → 容器回転を止めレンズ正対（10度以内）＋直線push-inへ修正して再生成\n"
        f"2. Hard cut が溶けた（モーフ） → 前後ショットのカメラ距離と角度の差を `胸の高さの手持ち引き → 手のひら距離の手持ちアップ` に広げて再生成\n"
        f"3. 指・手元が不自然 → 1ショット1動作（指1本の直線動作）に単純化して再生成\n"
        f"4. セリフ語尾切れ / BGM混入 → 末尾無言ホールド尺を0.6秒広げ `no background music, zero musical score` を強めて再生成\n"
        f"5. 検品結果（リテイク回数と確認項目）を1行添え、以下のTikTok投稿用テキストを一緒に出力する：\n"
        + "\n".join(f"   - Clip {i}: 「{d}」" for i, d in enumerate(dialogues, start=1))
        + f"\n   - キャプション先頭: `#PR #{clean_prod_tag}`"
    )

    payload = {
        "schema": "muse2.prompt_pack.v7.4",
        "learning_revision": gen_num,
        "case_id": case_rec["case_id"],
        "readiness": case_rec.get("readiness", "ready"),
        "product": product,
        "formal_name": case_rec.get("formal_name") or product,
        "brand": brand,
        "legal_class": case_rec.get("legal_class", "cosmetic"),
        "container_mechanics": mech_id,
        "container_mechanics_label": bp["label"],
        "rinse_mode": case_rec.get("rinse_mode", bp.get("rinse_mode", "n/a")),
        "proof_profile": proof_id,
        "proof_profile_label": proof_obj["label"],
        "target_actor": case_rec.get("target_actor", "neutral_hand"),
        "is_bundle_set": bool(case_rec.get("is_bundle_set", False)),
        "visual_overrides": vis_ov,
        "keyframe_overrides": kf_ov,
        "shot_overrides": shot_ov,
        "lighting_override": case_rec.get("lighting_override") or "",
        "research_provenance": case_rec.get("research_provenance"),
        "confirmed_facts": case_rec.get("confirmed_facts") or {},
        "ng_boundaries": case_rec.get("ng_boundaries") or {},
        "buying_objections": case_rec.get("buying_objections") or [],
        "selected_episode": {
            "angle_id": angle["id"],
            "evidence_backed": bool(ep.get("evidence_backed", False)),
            "title": ep["title"],
            "demand_vs": ep["demand_vs"],
            "scene_summary": ep["scene_summary"],
            "benefit_core": ep["benefit_core"],
        },
        "angle": angle,
        "angle_selection_reason": angle_reason,
        "mode": mode,
        "persona": persona,
        "offer": offer,
        "verified_offer_text": active_offer_text if offer == "verified_sale" else "",
        "total_duration_sec": total_sec,
        "total_visual_shots": total_cuts,
        "total_spoken_chars": total_chars,
        "target_chars_per_sec": round(total_chars / total_sec, 2),
        "learned_state_applied": learned,
        "deliverable_audit_18pt": combined_audit,
        "prompt_quality_audit": prompt_audit,
        "script_quality_audit": script_audit,
        "ugc_storyboard": {
            "hook_mode": storyboard["hook_mode"],
            "claim_id": storyboard["claim_id"],
            "claim_label": storyboard["claim_label"],
            "hook_from_claim": storyboard["hook_from_claim"],
            "roles": storyboard["roles"],
            "role_labels": storyboard["role_labels"],
        },
        "ugc_structure_audit": structure_audit,
        "matched_winning_db_analytics_only": db_matches,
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
    """
    Predicate-Stem Negation-Safe Symptom Detector (v7.4).
      - '語尾が切れなかった' / '語尾が切れず最後まで聞こえた' / 'ロゴ崩れなし' -> []
      - '語尾が切れて聞き取れない' / '文字が読めない' / '尺が足りない' -> ['voice_cut_off'] / ['label_warped']
    """
    if not note.strip():
        return []
    found: list[str] = []
    clauses = [c.strip() for c in re.split(r"[。！？!?\n\r、／/]+", note) if c.strip()]
    for clause in clauses:
        for sym_id, op in brain["repair_operators"].items():
            for kw in op.get("keywords", []):
                pos = clause.find(kw)
                if pos == -1:
                    continue
                immediate_tail = clause[pos + len(kw): pos + len(kw) + 8]
                head = clause[max(0, pos - 6): pos]
                kw_is_already_negative = any(neg_tok in kw for neg_tok in ("ない", "にくい", "不足", "ゼロ", "押されない", "されない"))
                if not kw_is_already_negative and (STEM_IMMEDIATE_NEGATION_RE.search(immediate_tail) or "問題な" in head):
                    continue
                if sym_id not in found:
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
    cases_db_path: Path | None = None,
) -> dict[str, Any]:
    brain = load_prompt_brain()
    ops = brain["repair_operators"]
    mem = load_memory(memory_path)
    cases_map = load_merged_cases_db(cases_db_path or DEFAULT_LOCAL_CASES_DB_PATH)
    c_rec = find_case_in_db(cases_map, product=product)
    inferred_profile = c_rec["proof_profile"] if c_rec and c_rec.get("proof_profile") else genre
    proof_id, _ = detect_proof_profile(product, genre, inferred_profile)
    canonical_prod = c_rec["product"] if c_rec else product
    prod_key = canonical_prod.strip().lower()

    explicit_syms = [s for s in (symptoms or []) if s in ops]
    inferred_syms = [s for s in infer_symptoms_from_note(note, brain) if s in ops]
    detected = list(dict.fromkeys(explicit_syms + inferred_syms))

    # 3-Stage 48h / GMV PDCA auto-diagnosis with Minimum Observation Threshold (Fixes 0-views premature retirement!)
    pdca_verdict = "OBSERVATION_NOTE_LOGGED"
    if views is not None:
        v = max(0, int(views))
        lk = max(0, int(likes or 0))
        sv = max(0, int(saves or 0))
        od = max(0, int(orders or 0))
        roi = (gmv_roi or "").strip().lower()
        like_rate = (lk / v) if v > 0 else 0.0
        save_rate = (sv / v) if v > 0 else 0.0

        if roi == "ok" or (od >= 2 and roi != "ng" and v >= 200):
            pdca_verdict = "WIN"
            mark_win = True
        elif v < 200 and od == 0 and roi != "ng":
            # Not enough impressions yet (e.g. 0 views right after posting): DO NOT retire angle or mutate pacing!
            pdca_verdict = "OBSERVING_INSUFFICIENT_VIEWS"
        elif od == 1 and roi == "":
            pdca_verdict = "INSUFFICIENT_DATA_NEED_ROI"
        elif roi == "ng":
            pdca_verdict = "LOSE_ROI_NG"
            if "low_cart_ctr_or_gmv" not in detected:
                detected.append("low_cart_ctr_or_gmv")
        elif 200 <= v < 1000 and od == 0:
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

    mutated = bool(detected or custom_image_rule.strip() or custom_video_rule.strip() or mark_win)
    if mutated:
        mem["learning_events_count"] = int(mem.get("learning_events_count", mem.get("generation_count", 0))) + 1
        mem["generation_count"] = mem["learning_events_count"]
    mem["updated_at"] = dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    pacing_shift = 0.0
    for sym_id in detected:
        op = ops[sym_id]
        # Only shift pacing downward on genuine cut-off/fast defects; never raise cap on 0-view or unverified runs
        p_delta = float(op.get("pacing_delta", 0.0))
        if sym_id in {"voice_cut_off", "voice_too_slow_or_flat"}:
            pacing_shift += p_delta
        p_map = mem.setdefault("product_repairs", {}).setdefault(prod_key, {})
        p_map[sym_id] = int(p_map.get(sym_id, 0)) + 1
        if sym_id in GLOBAL_PHYSICS_SYMPTOMS:
            g_map = mem.setdefault("genre_repairs", {}).setdefault(proof_id, {})
            g_map[sym_id] = int(g_map.get(sym_id, 0)) + 1

        if op.get("rotate_angle") and angle_id:
            ret_list = mem.setdefault("product_retired_angles", {}).setdefault(prod_key, [])
            if angle_id not in ret_list:
                ret_list.append(angle_id)

    if abs(pacing_shift) > 1e-6:
        gp = mem.setdefault("genre_pacing_delta", {})
        gp[proof_id] = round(max(-2.4, min(0.6, float(gp.get(proof_id, 0.0)) + pacing_shift)), 2)

    if custom_image_rule.strip() or custom_video_rule.strip():
        mem.setdefault("custom_rules", []).append({
            "added_at": mem["updated_at"],
            "product": canonical_prod,
            "genre": proof_id,
            "note": note.strip(),
            "image2_rule": custom_image_rule.strip(),
            "video2_rule": custom_video_rule.strip(),
            "rule": custom_video_rule.strip() or custom_image_rule.strip(),
        })

    if mark_win:
        pdca_verdict = "WIN"
        w_angles = mem.setdefault("product_winning_angles", {}).setdefault(prod_key, [])
        if angle_id and angle_id not in w_angles:
            w_angles.append(angle_id)
        cur_cps = round(max(6.2, min(9.2, 8.6 + float(mem.get("genre_pacing_delta", {}).get(proof_id, 0.0)))), 2)
        roi_recorded = (gmv_roi or "").strip().lower() or "unmeasured"
        mem.setdefault("winning_exemplars", []).append({
            "recorded_at": mem["updated_at"],
            "product": canonical_prod,
            "genre": proof_id,
            "angle_id": angle_id,
            "angle": angle_id,
            "views": views if views is not None else None,
            "orders": orders if orders is not None else None,
            "gmv_roi": roi_recorded,
            "observed_cps": None,
            "suggested_cps_cap": round(min(8.2, cur_cps - 0.4), 2),
            "note": note.strip(),
        })

    event_summary = {
        "learning_revision": mem.get("learning_events_count", 0),
        "mutated_prompt_state": mutated,
        "timestamp": mem["updated_at"],
        "product": canonical_prod,
        "genre": proof_id,
        "angle_id": angle_id,
        "verdict": pdca_verdict,
        "detected_symptoms": detected,
        "mutations_activated": [ops[s]["label"] for s in detected] + (["WIN勝ち構成ロック登録"] if mark_win else []),
        "new_genre_chars_per_sec_cap": round(max(6.2, min(9.2, 8.6 + float(mem.get("genre_pacing_delta", {}).get(proof_id, 0.0)))), 2),
        "note": note.strip(),
    }
    mem.setdefault("history", []).append(event_summary)
    save_json(memory_path, mem)
    return {
        "status": "LEARNED_AND_SAVED" if mutated else "LOGGED_NO_MUTATION",
        "memory_path": str(memory_path.resolve()),
        "event": event_summary,
    }


# ============================================================================
# CLI SUBCOMMANDS
# ============================================================================

def cmd_research(args: argparse.Namespace) -> int:
    raw_txt = args.raw_text or ""
    if args.raw_file:
        raw_txt = (raw_txt + "\n" + Path(args.raw_file).read_text(encoding="utf-8")).strip()

    try:
        case_rec = research_and_build_case(
            product_input=args.product,
            brand_input=args.brand,
            url=args.url,
            raw_text=raw_txt,
            verified_offer_text=args.offer_text,
        )
    except ValueError as exc:
        print(json.dumps({"verdict": "FAIL_INPUT", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    ep_audits: dict[str, Any] = {}
    if case_rec.get("readiness") == "ready":
        banned = (case_rec.get("ng_boundaries") or {}).get("banned_terms") or []
        for aid, ep in (case_rec.get("episodes") or {}).items():
            eff_vo = (args.offer_text or ((case_rec.get("confirmed_facts") or {}).get("verified_offer_text")) or "").strip()
            offer_m = "verified_sale" if (aid == "sale_urgency" and eff_vo) else "none"
            lines_check = [ln.replace("{offer_text}", eff_vo or "公式案内") for ln in ep["lines_3clip"]]
            aud = audit_script_quality(
                lines_check,
                offer=offer_m,
                case_banned_terms=banned,
                verified_offer_text=eff_vo if offer_m == "verified_sale" else "",
            )
            ep_audits[aid] = aud
            if not aud["audit_pass"]:
                print(json.dumps({"verdict": "FAIL_SCRIPT_AUDIT", "angle": aid, "errors": aud["errors"]}, ensure_ascii=False, indent=2), file=sys.stderr)
                return 1

    saved_to = ""
    if args.register:
        db_p = Path(args.cases_db)
        try:
            upsert_case_to_db(case_rec, db_p)
            saved_to = str(db_p.resolve())
        except OSError as exc:
            print(json.dumps({"verdict": "FAIL_IO", "error": f"案件DB保存エラー（既存DBは保護されました）: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
            return 1

    status_tag = (
        "CASE_SAVED_NEEDS_EVIDENCE"
        if case_rec.get("readiness") != "ready"
        else ("CASE_RESEARCHED_AND_REGISTERED" if saved_to else "CASE_RESEARCHED_PREVIEW")
    )
    print(json.dumps({
        "status": status_tag,
        "readiness": case_rec.get("readiness"),
        "saved_cases_db": saved_to,
        "episode_script_audits": {k: v["score"] for k, v in ep_audits.items()},
        "case": case_rec,
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_import_case(args: argparse.Namespace) -> int:
    raw = Path(args.json_file).read_text(encoding="utf-8")
    raw_stripped = raw.strip()
    parsed_json: Any = None
    try:
        parsed_json = json.loads(raw_stripped)
    except Exception:
        fence_m = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", raw_stripped)
        if fence_m:
            try:
                parsed_json = json.loads(fence_m.group(1))
            except Exception as exc:
                print(json.dumps({"verdict": "FAIL_JSON", "error": f"JSON解析エラー: {exc}"}, ensure_ascii=False), file=sys.stderr)
                return 1
        else:
            print(json.dumps({"verdict": "FAIL_JSON", "error": "JSON解析エラー: 有効なJSONオブジェクトが見つかりません"}, ensure_ascii=False), file=sys.stderr)
            return 1

    records: list[Any]
    if isinstance(parsed_json, list):
        records = parsed_json
    elif isinstance(parsed_json, dict) and isinstance(parsed_json.get("cases"), list):
        records = parsed_json["cases"]
    else:
        records = [parsed_json]

    if not records:
        print(json.dumps({"verdict": "FAIL_EMPTY", "error": "取込対象に有効な案件データが含まれていません（0件）"}, ensure_ascii=False), file=sys.stderr)
        return 1

    db_p = Path(args.cases_db)
    builtin_map = load_builtin_cases_map()
    existing_map = load_merged_cases_db(db_p)
    imported_ids: list[str] = []
    last_err = ""
    any_preserved = False

    for item in records:
        ok, err_msg, checked_rec = validate_imported_case(item)
        cid = str(checked_rec.get("case_id") or "")
        if not ok:
            last_err = err_msg
            existing_ready = bool(cid and cid in existing_map and existing_map[cid].get("readiness") == "ready")
            if existing_ready:
                any_preserved = True
            elif checked_rec.get("product") and cid and cid not in builtin_map:
                try:
                    upsert_case_to_db(checked_rec, db_p)
                except OSError as exc:
                    print(json.dumps({"verdict": "FAIL_IO", "error": f"案件DB保存エラー（既存DBは保護されました）: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
                    return 1
            continue

        if cid not in builtin_map:
            try:
                upsert_case_to_db(checked_rec, db_p)
                existing_map[cid] = checked_rec
            except OSError as exc:
                print(json.dumps({"verdict": "FAIL_IO", "error": f"案件DB保存エラー（既存DBは保護されました）: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
                return 1
        imported_ids.append(cid)

    if not imported_ids:
        print(json.dumps({
            "verdict": "REJECTED_EXISTING_READY_PRESERVED" if any_preserved else "REJECTED_KEPT_LOCKED",
            "readiness": "needs_evidence",
            "preserved_existing_ready": any_preserved,
            "error": last_err or "有効な確定済（ready）案件が0件のため拒否しました。",
        }, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    print(json.dumps({
        "status": "IMPORTED_TO_CASES_DB",
        "readiness": "ready",
        "case_id": imported_ids[-1],
        "imported_count": len(imported_ids),
        "saved_cases_db": str(db_p.resolve()),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_cases(args: argparse.Namespace) -> int:
    cases_map = load_merged_cases_db(Path(args.cases_db))
    summary = [
        {
            "case_id": cid,
            "readiness": c.get("readiness", "ready"),
            "product": c["product"],
            "formal_name": c.get("formal_name", c["product"]),
            "brand": c.get("brand", ""),
            "category": c.get("category_label", ""),
            "container_mechanics": c.get("container_mechanics", ""),
            "research_status": (c.get("research_provenance") or {}).get("status_label", ""),
            "price": (c.get("confirmed_facts") or {}).get("price_display", ""),
            "recommended_angle": c.get("recommended_angle", "skeptic_flip"),
            "episodes": {aid: ep["title"] for aid, ep in (c.get("episodes") or {}).items()},
        }
        for cid, c in cases_map.items()
    ]
    print(json.dumps({"total_cases": len(summary), "cases": summary}, ensure_ascii=False, indent=2))
    return 0


def cmd_angles(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    cases_map = load_merged_cases_db(Path(args.cases_db))
    c_rec = find_case_in_db(cases_map, product=args.product)
    proof_id, proof_obj = detect_proof_profile(args.product, args.category, c_rec["proof_profile"] if c_rec else "")
    mem = load_memory(mem_p)
    prod_key = (c_rec["product"] if c_rec else args.product).strip().lower()
    retired = set((mem.get("product_retired_angles") or {}).get(prod_key, []))
    winners = set((mem.get("product_winning_angles") or {}).get(prod_key, []))
    db_matches = match_winning_db(args.product, proof_id, proof_obj, offer=args.offer)
    eps = (c_rec.get("episodes") if c_rec else {}) or {}
    angles = [
        {
            "angle_id": aid,
            "label": a["label"],
            "episode_title": (eps.get(aid) or {}).get("title", ""),
            "universal_pattern": a["universal_pattern"],
            "status": "WIN_PROVEN" if aid in winners else ("RETIRED_LOW_HOOK" if aid in retired else "AVAILABLE"),
            "enabled": (aid in eps if eps else True) and (aid != "sale_urgency" or args.offer == "verified_sale") and (aid not in retired),
        }
        for aid, a in ANGLE_ARCHETYPES.items()
    ]
    print(json.dumps({
        "product": args.product,
        "in_cases_db": c_rec is not None,
        "case_id": c_rec["case_id"] if c_rec else None,
        "readiness": c_rec.get("readiness", "ready") if c_rec else "unregistered",
        "learning_revision": mem.get("learning_events_count", 0),
        "proof_profile": proof_id,
        "matched_winning_db": db_matches,
        "available_angles": angles,
    }, ensure_ascii=False, indent=2))
    return 0


def _parse_cli_custom_lines(raw_cl: list[str] | None, line1: str, line2: str, line3: str) -> list[str] | None:
    parsed: list[str] | None = None
    if raw_cl is not None:
        if len(raw_cl) == 1:
            try:
                arr = json.loads(raw_cl[0])
            except Exception as exc:
                raise ValueError('[INVALID_CUSTOM_LINES] --custom-lines は JSON配列 \'["Clip1","Clip2","Clip3"]\' または3引数で指定してください。') from exc
            if not isinstance(arr, list) or len(arr) != 3 or any(not isinstance(x, str) for x in arr):
                raise ValueError("[INVALID_CUSTOM_LINES] --custom-lines のJSON配列は3本の文字列要素で指定してください。")
            parsed = [str(x) for x in arr]
        elif len(raw_cl) == 3:
            parsed = [str(x) for x in raw_cl]
        else:
            raise ValueError("[INVALID_CUSTOM_LINES] --custom-lines は3本（またはJSON配列1つ）で指定してください。")
    if any(x.strip() for x in (line1, line2, line3)):
        base = parsed if parsed is not None else ["", "", ""]
        if line1.strip():
            base[0] = line1.strip()
        if line2.strip():
            base[1] = line2.strip()
        if line3.strip():
            base[2] = line3.strip()
        parsed = base
    return parsed


def cmd_compile(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    cases_p = Path(args.cases_db) if args.cases_db else DEFAULT_LOCAL_CASES_DB_PATH
    try:
        cli_custom_lines = _parse_cli_custom_lines(
            getattr(args, "custom_lines", None),
            getattr(args, "line1", ""),
            getattr(args, "line2", ""),
            getattr(args, "line3", ""),
        )
        pack = compile_muse2_pack(
            case_id=args.case_id,
            product=args.product,
            brand=args.brand,
            category=args.category,
            url=args.url,
            raw_text=args.raw_text,
            proof_profile=args.proof_profile,
            container_mechanics=args.container_mechanics,
            custom_lines=cli_custom_lines,
            angle_id=args.angle_id,
            auto_angle=args.auto_angle,
            mode=args.mode,
            persona=args.persona,
            offer=args.offer,
            offer_text=args.offer_text,
            memory_path=mem_p,
            cases_db_path=cases_p,
        )
    except ValueError as exc:
        print(json.dumps({"verdict": "FAIL", "error": str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    except OSError as exc:
        print(json.dumps({"verdict": "FAIL_IO", "error": f"ファイル書込エラー（既存DBは保護されました）: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    if args.out_dir:
        try:
            od = Path(args.out_dir).resolve()
            od.mkdir(parents=True, exist_ok=True)
            atomic_write_text(od / "muse2_prompt_pack.json", json.dumps(pack, ensure_ascii=False, indent=2) + "\n")
            atomic_write_text(od / "MUSE_PASTE_PROMPT.md", pack["muse_chat_one_paste_prompt"] + "\n")
        except OSError as exc:
            print(json.dumps({"verdict": "FAIL_IO", "error": f"出力先書込エラー: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
            return 1
    print(json.dumps(pack, ensure_ascii=False, indent=2))
    return 0


def cmd_learn(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    cases_p = Path(args.cases_db) if args.cases_db else DEFAULT_LOCAL_CASES_DB_PATH
    sym_list = [x.strip() for x in (args.symptoms or "").split(",") if x.strip()]
    try:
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
            cases_db_path=cases_p,
        )
    except OSError as exc:
        print(json.dumps({"verdict": "FAIL_IO", "error": f"学習メモリー保存エラー（既存ファイルは保護されました）: {exc}"}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    mem_p = Path(args.memory) if args.memory else DEFAULT_MEMORY_PATH
    mem = load_memory(mem_p)
    print(json.dumps({"memory_path": str(mem_p.resolve()), **mem}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop × Meta Muse 2 Auto-Research & Self-Improving Prompt Engine (v7.4)")
    sub = p.add_subparsers(dest="cmd", required=True)

    pr = sub.add_parser("research", help="Auto-research a new product and register into Cases DB")
    pr.add_argument("--product", default="")
    pr.add_argument("--brand", default="")
    pr.add_argument("--url", default="")
    pr.add_argument("--raw-file", default="")
    pr.add_argument("--raw-text", default="")
    pr.add_argument("--offer-text", default="")
    pr.add_argument("--cases-db", default=str(DEFAULT_LOCAL_CASES_DB_PATH))
    pr.add_argument("--register", action="store_true")
    pr.set_defaults(func=cmd_research)

    pi = sub.add_parser("import-case", help="Validate & import a Muse Web-Search researched case JSON")
    pi.add_argument("--json-file", required=True)
    pi.add_argument("--cases-db", default=str(DEFAULT_LOCAL_CASES_DB_PATH))
    pi.set_defaults(func=cmd_import_case)

    pl_c = sub.add_parser("cases", help="List all registered cases in built-in + local Cases DB")
    pl_c.add_argument("--cases-db", default=str(DEFAULT_LOCAL_CASES_DB_PATH))
    pl_c.set_defaults(func=cmd_cases)

    pa = sub.add_parser("angles", help="List angles & researched episodes for a product")
    pa.add_argument("--product", required=True)
    pa.add_argument("--category", default="")
    pa.add_argument("--offer", choices=["none", "verified_sale"], default="none")
    pa.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    pa.add_argument("--cases-db", default=str(DEFAULT_LOCAL_CASES_DB_PATH))
    pa.set_defaults(func=cmd_angles)

    pc = sub.add_parser("compile", help="Compile Muse Image 2 + Muse Video 2 prompts directly from Case DB")
    pc.add_argument("--case-id", default="")
    pc.add_argument("--product", default="")
    pc.add_argument("--brand", default="")
    pc.add_argument("--category", default="")
    pc.add_argument("--url", default="")
    pc.add_argument("--raw-text", default="")
    pc.add_argument("--proof-profile", default="")
    pc.add_argument("--container-mechanics", default="")
    pc.add_argument("--angle-id", choices=["auto"] + list(ANGLE_ARCHETYPES.keys()), default="auto")
    pc.add_argument("--auto-angle", action="store_true")
    pc.add_argument("--mode", choices=["pro_3clip", "fast_1clip"], default="pro_3clip")
    pc.add_argument("--persona", choices=["faceless_hand", "ugc_creator"], default="faceless_hand")
    pc.add_argument("--offer", choices=["none", "verified_sale"], default="none")
    pc.add_argument("--offer-text", default="")
    pc.add_argument("--custom-lines", nargs="+", default=None, help='Override spoken lines (JSON \'["c1","c2","c3"]\' or 3 strings; strictly evidence-verified)')
    pc.add_argument("--line1", default="", help="Override Clip 1 spoken line (strictly evidence-verified)")
    pc.add_argument("--line2", default="", help="Override Clip 2 spoken line (strictly evidence-verified)")
    pc.add_argument("--line3", default="", help="Override Clip 3 spoken line (strictly evidence-verified)")
    pc.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    pc.add_argument("--cases-db", default=str(DEFAULT_LOCAL_CASES_DB_PATH))
    pc.add_argument("--out-dir", default="")
    pc.set_defaults(func=cmd_compile)

    pl = sub.add_parser("learn", help="Record generation defects, discovered prompt tricks, or 48h/GMV metrics")
    pl.add_argument("--product", required=True)
    pl.add_argument("--genre", default="")
    pl.add_argument("--angle-id", default="skeptic_flip")
    pl.add_argument("--symptoms", default="")
    pl.add_argument("--note", default="")
    pl.add_argument("--custom-image-rule", default="")
    pl.add_argument("--custom-video-rule", default="")
    pl.add_argument("--views", type=int, default=None)
    pl.add_argument("--likes", type=int, default=None)
    pl.add_argument("--saves", type=int, default=None)
    pl.add_argument("--orders", type=int, default=None)
    pl.add_argument("--gmv-roi", choices=["", "ok", "ng"], default="")
    pl.add_argument("--win", action="store_true")
    pl.add_argument("--memory", default=str(DEFAULT_MEMORY_PATH))
    pl.add_argument("--cases-db", default=str(DEFAULT_LOCAL_CASES_DB_PATH))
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
