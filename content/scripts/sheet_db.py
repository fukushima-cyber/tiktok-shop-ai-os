#!/usr/bin/env python3
"""
TikTok Shop AI OS: Live Spreadsheet DB Query, Cross-Genre Structure Matcher,
Closed-Loop 48h PDCA Decision Brain (`next-brief`), Plan Ledger (`register-plan`),
plan.json Scaffolder & Pre-Render Empirical Auditor.

Zero external dependencies (Python 3.9+ stdlib only) so Muse / Grok / Claude /
Codex / Antigravity can run it in any sandbox.

Usage:
  # 1) 実測PDCA＋未登録ジャンル自動対応の次回企画ブリーフ生成（推奨メイン入口）
  python3 sheet_db.py next-brief --product "カームセブン" --category "スキンケア" --goal gmv --no-face --state ./ledger/account_state.json
  python3 sheet_db.py next-brief --product "マグネット充電ケーブル" --category "ガジェット" --proof-type action_ease --goal gmv --no-face --state ./ledger/account_state.json

  # 2) ライブDB検索（同カテゴリ0件時は自動で異業種構造移植 Mode B へフォールバック）
  python3 sheet_db.py query --category スキンケア --brand-tier emerging --goal gmv --no-face

  # 3) 6大ブループリント詳細
  python3 sheet_db.py blueprints [--id BP02]

  # 4) plan.json 雛形生成 ＆ 事前監査 ＆ 台帳への自動登録
  python3 sheet_db.py scaffold-plan --blueprint BP02 --product "カームセブン" --angle A1_visual_shock --title calm7_test --assets-dir ./assets --out ./plan.json
  python3 sheet_db.py audit-plan --plan ./plan.json --goal gmv --product-name "カームセブン" --state ./ledger/account_state.json
  python3 sheet_db.py register-plan --plan ./plan.json --product "カームセブン" --category "スキンケア" --state ./ledger/account_state.json
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
CONTENT_DIR = SCRIPT_DIR.parent
DATA_DIR = CONTENT_DIR / "data"
BLUEPRINTS_PATH = DATA_DIR / "winning_blueprints.json"
VIDEOS_100_PATH = DATA_DIR / "winning_videos_100.json"
STRUCT_INDEX_PATH = DATA_DIR / "structure_index.v1.json"

COLLECTOR_STATE_PATH = Path.home() / "VaultData" / "tiktok-shop-beauty-daily" / "state.json"


def default_sheet_id() -> str:
    """参照シートのIDを環境変数か手元の収集設定から読む。無ければ空文字（内蔵DBだけを使う）。"""
    env_id = os.environ.get("TIKTOK_SHOP_SHEET_ID", "").strip()
    if env_id:
        return env_id
    if COLLECTOR_STATE_PATH.exists():
        return str(load_json(COLLECTOR_STATE_PATH).get("spreadsheet_id") or "")
    return ""


LIVE_GIDS = {"1m": 102, "3m": 103, "watched": 201, "blueprints": 202}
JST = dt.timezone(dt.timedelta(hours=9))

PHARMA_NG_RE = re.compile(
    r"治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|"
    r"ニキビが治|毛穴が消|絶対|必ず|100%|１００％|誰でも|一晩で"
)
DEFENSIVE_DISCLAIMER_RE = re.compile(r"個人の感想です|個人差があります")
THIRD_PERSON_REVIEW_RE = re.compile(r"口コミ[でがは]|評判[でのが]|という声|って声|らしいです|みんな使って")
PLACEHOLDER_RE = re.compile(r"要確認|未確認|TODO|TBD|ここに|仮テキスト|＜.*＞|<.*>")
COLOR_TAG_RE = re.compile(r"\{\{[a-zA-Z_]+:(.*?)\}\}")

# Hard Script-Quality Gates (blocks 45-point brochure/pamphlet scripts before render across all models)
SPEC_RECITATION_RE = re.compile(
    r"(整肌|保湿|美容|有効|配合|植物|天然)成分\s*[0-9０-９一二三四五六七八九十]+\s*(種|種類|つ|個)|"
    r"[0-9０-９一二三四五六七八九十]+\s*(つの|種の|種類|項目)?\s*フリー(処方)?|"
    r"[0-9０-９一二三四五六七八九十]+\s*無添加|"
    r"(香料|着色料|アルコール|パラベン|鉱物油|界面活性剤)など\s*[0-9０-９]|"
    r"特許(取得|構造|技術).{0,10}(配合|採用)|独自開発の.{0,10}処方"
)
WEAK_HOOK_RE = re.compile(
    r"^(この|これ|ちょっと|まず|今日は|見て).{0,16}(ちょっと見て|見てみて|見て[。！!？?\s]*$|開けてみ|使ってみ|紹介し|レビューし)"
)
ACTION_NARRATION_RE = re.compile(
    r"キャップを外して|箱を開けて|箱から出して|スポイトから落ちる|手に出して伸ばすと.{0,12}(広がる|伸びる)"
)
AI_CLICHE_ENDING_RE = re.compile(
    r"((処方|設計|仕様|構造|成分|タイプ|特徴|理由|魅力)なの|(広がるの|なじむの|伸びるの|使えるの|できるの|落ちるの|切れるの|入るの|すごいの|助かるの|てみたの|ってみたの)|じゃん)[。！!\s]*$"
)
BROCHURE_ADDON_RE = re.compile(
    r"なのも.{0,12}(理由|ポイント|魅力|特徴|嬉しい)|(夜にも|朝にも|外出先にも)(入れやすく|使いやすく|使えて)|さらに.{0,16}(配合|搭載|採用)|兼ね備え"
)
DUAL_SCENE_MORNING_RE = re.compile(r"朝.{0,8}(メイク|支度)|メイク前")
DUAL_SCENE_NIGHT_ADDON_RE = re.compile(r"(無臭|香り).{0,14}夜|夜にも|朝も夜も|朝晩どっちも")
PAST_COMPLAINT_RE = re.compile(r"(前使ってた|前のは|前のやつ|前の美容液|前のアイテム|今までは|使う前は).{0,28}(ペタ|ベタ|乾く|待っ|焦っ|重く|嫌|ダメ|無理|絡ま|面倒)")
VALID_CLIP_ROLES = {"broll", "demo", "label", "pack"}


def default_roles_for_beat(bp_id: str, beat_idx: int, total_beats: int) -> tuple[str, str]:
    """各ビートに推奨される2枚のサブクリップ役割タグ（アルファベット仮当ての代わりに役割だけを指示する）"""
    if beat_idx == total_beats:
        return ("pack", "pack")
    if beat_idx == total_beats - 1:
        return ("label", "pack")
    if bp_id.upper() in {"BP01", "BP06"} and beat_idx == 1:
        return ("label", "demo")
    if bp_id.upper() in {"BP03", "BP05"} and beat_idx == 1:
        return ("broll", "demo")
    if beat_idx == 1:
        return ("demo", "broll")
    if beat_idx == 2:
        return ("broll", "broll")
    if beat_idx == 3:
        return ("demo", "demo")
    return ("broll", "demo")

PROOF_TYPES: dict[str, dict[str, str]] = {
    "visual_change": {
        "label": "変化可視型",
        "desc": "汚れ落ち・ツヤ・シワ伸び・整頓など、使用前後の見た目変化が一目で伝わる商材（掃除・補修・衣類ケア・美容等）",
    },
    "action_ease": {
        "label": "動作時短・ストレス解消型",
        "desc": "1動作でラクになる・絡まない・すぐ開く・片手で終わる商材（キッチン用品・ガジェット・収納・便利グッズ等）",
    },
    "sensory_detail": {
        "label": "五感・質感没入型",
        "desc": "音・食感・とろみ・手触り・発色・香りなど五感の気持ちよさで惹きつける商材（食品・アパレル・香り・スキンケア等）",
    },
    "comparison_test": {
        "label": "比較・耐久実証型",
        "desc": "従来品との同時比較・容量・防水・耐久テストで納得させる商材（日用品・小型家電・バッグ・ツール等）",
    },
    "story_pain": {
        "label": "日常痛み・体験ストーリー型",
        "desc": "日常のイライラや他人の一言、失敗からの乗り換え体験で共感を作る商材（全ジャンル対応）",
    },
}

UNIVERSAL_ANGLES: list[dict[str, Any]] = [
    {
        "id": "A1_visual_shock",
        "name": "違和感・質感インパクト→2秒即実演",
        "proof_types": ["sensory_detail", "visual_change", "action_ease"],
        "bp_no_face": "BP02",
        "bp_with_face": "BP02",
        "os_patterns": ["G01", "G03", "G04", "S02"],
        "universal_mechanism": "0.0〜1.8秒で見た目・動きの強い接写と短い疑問を置き、2.0秒前後で必ず『使う量・動かす手元』へ切り替える（AV01/AV07）。商品名は12〜16秒以降まで伏せて離脱を防ぐ。",
        "cue_re": r"接写|粒|液|一筆|ツヤ|マスクを下げ|光",
    },
    {
        "id": "A2_regret_switch",
        "name": "失敗・後悔からの乗り換え本音",
        "proof_types": ["story_pain", "action_ease", "visual_change"],
        "bp_no_face": "BP03",
        "bp_with_face": "BP06",
        "os_patterns": ["G05", "G13", "G14", "S04", "S09"],
        "universal_mechanism": "冒頭1.5秒で『もっと早く変えればよかった／前のやり方で損してた』と過去の不便を1場面だけ出し、6秒前後からこの商品の実演で解決を見せ、終盤で商品名を種明かしする。",
        "cue_re": r"早く買|後悔|今まで|やめて|二度と|損",
    },
    {
        "id": "A3_compare_pause",
        "name": "従来品との同時比較・実験の一拍無音",
        "proof_types": ["comparison_test", "action_ease", "sensory_detail", "visual_change"],
        "bp_no_face": "BP02",
        "bp_with_face": "BP06",
        "os_patterns": ["G09", "G10", "G04", "S03"],
        "universal_mechanism": "冒頭1.3〜2.0秒以内に主張と同じ条件の比較・テスト画面へ入り（AV07）、一番差が出る決定瞬間だけ説明声を1拍切って画の証拠を見せ、直後に短い本音反応を置く（AV08）。",
        "cue_re": r"比較|4色|二層|色移り|倍|実験|左右",
    },
    {
        "id": "A4_story_late_reveal",
        "name": "日常ストレス事件→終盤種明かしストーリー",
        "proof_types": ["story_pain", "sensory_detail", "action_ease"],
        "bp_no_face": "BP03",
        "bp_with_face": "BP05",
        "os_patterns": ["G13", "G16", "G20", "S09", "S11"],
        "universal_mechanism": "冒頭は商品色をゼロにして日常の具体的な困り場面や予定前の焦りから入り、変化した生活場面を見せてから16秒以降に初めて商品を登場させる（U字カーブ最上位ゾーン）。",
        "cue_re": r"面接|朝|夜|外出|鏡|スマホ|日常|ストーリー",
    },
    {
        "id": "A5_reverse_filter",
        "name": "逆絞り込み・弱点/疑問先出し本音",
        "proof_types": ["story_pain", "comparison_test", "visual_change"],
        "bp_no_face": "BP03",
        "bp_with_face": "BP06",
        "os_patterns": ["G06", "G07", "G08", "S05", "S08"],
        "universal_mechanism": "冒頭で『〇〇に困っていない人は見ないで』『最初は正直どうかなと思った』と対象を絞るか懸念を先出しし、購入前に迷うサイズ・端子・中身を1カット接写（AV05）で潰す。",
        "cue_re": r"見ないで|正直|最初は|ゾワッと|痛い|しみ",
    },
    {
        "id": "A6_interpersonal",
        "name": "第三者の一言・身内リアクション起点",
        "proof_types": ["story_pain", "visual_change", "sensory_detail"],
        "bp_no_face": "BP03",
        "bp_with_face": "BP05",
        "os_patterns": ["G17", "G18", "S10", "S16"],
        "universal_mechanism": "家族・友人・職場でのリアルな一言や『それどこの？』を起点にする。顔出しありなら反応前に一拍の間を残し（AV03）、顔出しなしなら言われた場面の手元再現B-rollから入る。",
        "cue_re": r"妹|旦那|彼氏|友達|扉越し|何使ったの|聞かれ",
    },
    {
        "id": "A7_offer_flash",
        "name": "買い時・複数展開0.5秒連続切替＆即証明",
        "proof_types": ["comparison_test", "action_ease", "sensory_detail", "visual_change"],
        "bp_no_face": "BP01",
        "bp_with_face": "BP01",
        "os_patterns": ["G21", "G23", "S06", "S18"],
        "universal_mechanism": "認知がある商材・公式セール期・複数カラー/大容量展開向け。0〜4秒で0.5〜1.0秒刻みの連続開封/色切替（AV09）＋即使用画を出し、用途を見せてから確定価格と左下CTAへ繋ぐ（NG06回避）。",
        "cue_re": r"連続開封|3本セット|限定|オフ|OFF|セール|バグ価格",
    },
]


def load_json(path: Path, default: dict[str, Any] | None = None) -> dict[str, Any]:
    if not path.is_file():
        return dict(default) if default is not None else {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, obj: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_num(val: Any) -> float:
    if val is None:
        return 0.0
    s = re.sub(r"[,%\s円回日倍]", "", str(val))
    try:
        return float(s)
    except ValueError:
        return 0.0


def infer_proof_type(category: str, product: str, explicit: str = "auto") -> str:
    if explicit and explicit in PROOF_TYPES:
        return explicit
    blob = f"{category} {product}".lower()
    if re.search(r"キッチン|ガジェット|充電|ケーブル|収納|ホルダー|スタンド|時短|便利|家電|ツール|ハサミ|カッター", blob):
        return "action_ease"
    if re.search(r"掃除|洗剤|洗濯|汚れ|シミ|カビ|補修|クリーナー|ホワイトニング|毛穴|くせ毛", blob):
        return "visual_change"
    if re.search(r"食品|グルメ|お菓子|スイーツ|飲料|コーヒー|お茶|香り|香水|コスメ|リップ|スキンケア|美容液|アパレル|服|タオル|寝具", blob):
        return "sensory_detail"
    if re.search(r"バッグ|財布|ケース|防水|耐久|バッテリー|比較|日用品|傘", blob):
        return "comparison_test"
    return "story_pain"


def abstract_structure_note(v: dict[str, Any]) -> str:
    """美容固有の単語に依存しない『秒割り・テンポ・証明構造』の骨格要約を返す（異業種移植用）"""
    dur = v.get("duration_sec") or "-"
    shot = f"{v['shot_med_sec']}s" if v.get("shot_med_sec") else "1.2s前後"
    pt = v.get("prod_timing") or "終盤または冒頭"
    vr = v.get("voice_ratio")
    voice_desc = f"発話率{vr}" if vr is not None else "発話＋BGM併用"
    lane = v.get("traffic_class") or v.get("traffic_group") or ""
    return (
        f"総尺{dur}s ／ 1カット中央値{shot} ／ 商品初出:{pt} ／ {voice_desc} ／ {lane}。"
        "0〜2秒で視覚変化または疑問を提示し、直後の2〜5秒で『実際に動かす・使う手元証拠』へ進め、ラスト2カットで左下リンクへ誘導する骨格。"
    )


def bigram_jaccard(a: str, b: str) -> float:
    ca = re.sub(r"[\s、。！？!?\n]", "", a or "")
    cb = re.sub(r"[\s、。！？!?\n]", "", b or "")
    if len(ca) < 4 or len(cb) < 4:
        return 0.0
    sa = {ca[i : i + 2] for i in range(len(ca) - 1)}
    sb = {cb[i : i + 2] for i in range(len(cb) - 1)}
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def evaluate_post_pdca(post: dict[str, Any], now_ts: float) -> tuple[str, str, str]:
    """
    Returns (code, label, action) for unified Organic 48h + GMV Ad ROI evaluation.
    codes: WIN, FIX_HOOK, FIX_BODY, FIX_CV, RETIRE, IN_FLIGHT
    """
    created = float(post.get("created_at_ts") or 0)
    age_h = (now_ts - created) / 3600.0 if created else 0.0
    channel = post.get("channel") or ("ad" if post.get("is_ad") else "organic")
    plays = int(post.get("play_count") or 0)
    likes = int(post.get("digg_count") or 0)
    saves = int(post.get("collect_count") or 0)
    orders = post.get("orders")
    gmv_roi = (post.get("gmv_roi") or "").strip().lower()
    manual_eval = bool(post.get("manual_evaluated"))

    if channel == "ad":
        if gmv_roi == "ok":
            return ("WIN", "① GMV勝ちCR（ROI適合）", "実演〜CTA構造を固定し、冒頭フックだけ変えて横展開")
        if gmv_roi == "ng":
            if plays >= 3000 and (orders is None or orders == 0):
                return ("FIX_CV", "④ GMV_CV導線不足", "冒頭・中盤固定。実演の完了確認と購入導線の1変数だけ改修")
            return ("RETIRE", "⑤ GMV撤退（ROI未達）", "この構成は撤退。未検証の別構造へピボット")
        return ("INSUFFICIENT_DATA", "広告計測中（ROI未確定）", "注文数のみでは採算判定不可。orders と gmv_roi(ok/ng) を記録")

    if post.get("status") == "draft" and plays == 0 and orders is None:
        return ("IN_FLIGHT", "制作済（投稿・48h計測待ち）", "48h実測後に判定")
    if created and age_h < 48.0 and not manual_eval:
        return ("IN_FLIGHT", f"計測中（経過{age_h:.1f}h）", "48h到達後に判定")
    if not created and plays == 0 and orders is None:
        return ("IN_FLIGHT", "計測中（未同期）", "48h実測後に判定")

    lr = (likes / plays * 100.0) if plays > 0 else 0.0
    sr = (saves / plays * 100.0) if plays > 0 else 0.0
    hook_ok = plays >= 1000
    body_ok = (lr >= 0.5) or (sr >= 0.15)
    cv_ok = orders is not None and orders > 0

    if hook_ok and (body_ok or cv_ok):
        if orders == 0:
            return ("FIX_CV", "④ CV導線不足", "冒頭・中盤は当たっているので固定。商品パートの選択接写(AV05)・不安解消・CTAだけ1変数改修")
        return ("WIN", "① 勝ち型（横展開）", "中盤の実演構造を固定し、冒頭フック1変数違いで横展開＋GMV配信候補")
    if (not hook_ok) and (body_ok or cv_ok):
        return ("FIX_HOOK", "② フック不足", "中身とCV力は合格。中盤〜CTAを完全固定し、冒頭0〜3秒の画と一言だけ差し替え")
    if hook_ok and (not body_ok) and (not cv_ok):
        return ("FIX_BODY", "③ 中盤・訴求不足", "冒頭フックは合格なので固定。主張→映像証明ラグ(AV07)・比較の一拍無音(AV08)・1.5秒カット切替だけ改修")
    return ("RETIRE", "⑤ 全面未達（撤退）", "この型×アングルは撤退（再提案禁止）。別系統のアングルへ転換")


def fetch_live_sheet_csv(sheet_id: str, gid: int, timeout: int = 12) -> list[dict[str, str]]:
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
    req = urllib.request.Request(url, headers={"User-Agent": "tiktok-shop-ai-os/4.3"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(raw))
    return [dict(row) for row in reader]


def normalize_watched_row(row: dict[str, str]) -> dict[str, Any] | None:
    url = (row.get("動画URL") or "").strip()
    if not url:
        return None
    t_lbl = (row.get("配信タイプ") or "").strip()
    if "GMV" in t_lbl:
        t_grp = "gmv"
    elif "オーガニック" in t_lbl:
        t_grp = "organic"
    else:
        t_grp = "hybrid"
    no_val = int(parse_num(row.get("番号"))) or None
    return {
        "source": "watched_live_sheet",
        "no": no_val,
        "id": (row.get("動画ID") or "").strip(),
        "handle": (row.get("アカウント") or "").lstrip("@"),
        "followers": int(parse_num(row.get("フォロワー数"))),
        "posted_at": (row.get("投稿日") or "").strip(),
        "category": (row.get("サブカテゴリ") or "").strip(),
        "traffic_class": t_lbl,
        "traffic_group": t_grp,
        "brand_tier": (row.get("商材認知度") or "").strip() or None,
        "views": int(parse_num(row.get("再生数"))),
        "views_per_day": round(parse_num(row.get("1日平均再生")), 1),
        "like_rate_pct": parse_num(row.get("いいね率(%)")),
        "duration_sec": parse_num(row.get("尺(秒)")),
        "shot_med_sec": parse_num(row.get("ショット中央値(秒)")) or None,
        "voice_ratio": parse_num(row.get("発話率")),
        "prod_timing": (row.get("商品初出タイミング") or "").strip(),
        "hook_text": (row.get("0-3秒フック") or "").strip(),
        "observation": (row.get("実動画観察メモ") or "").strip(),
        "hypothesis": (row.get("転用ルール仮説") or "").strip(),
        "caption": "",
        "url": url,
    }


def normalize_live_row(row: dict[str, str]) -> dict[str, Any] | None:
    url = (row.get("動画URL") or "").strip()
    if not url:
        return None
    views = int(parse_num(row.get("再生数")))
    vpd = parse_num(row.get("1日平均再生"))
    likes = int(parse_num(row.get("いいね数")))
    lr = round(likes / views * 100.0, 3) if views > 0 else parse_num(row.get("ER(%)"))
    traffic_raw = (row.get("配信判定(GMV/自然)") or "").strip()
    if "非美容" in traffic_raw:
        return None
    if "GMV" in traffic_raw or (views >= 50_000 and lr < 0.25):
        t_grp = "gmv"
        t_lbl = "GMV広告濃厚"
    elif "オーガニック" in traffic_raw or lr >= 0.50:
        t_grp = "organic"
        t_lbl = "オーガニック好調"
    else:
        t_grp = "hybrid"
        t_lbl = "ハイブリッド/広告併用"

    return {
        "source": "live_sheet",
        "no": None,
        "handle": (row.get("アカウント") or "").lstrip("@"),
        "category": (row.get("サブカテゴリ") or "").strip(),
        "traffic_class": t_lbl,
        "traffic_group": t_grp,
        "views": views,
        "views_per_day": round(vpd, 1),
        "like_rate_pct": lr,
        "duration_sec": parse_num(row.get("秒数")),
        "shot_med_sec": parse_num(row.get("カット間隔の中央値（秒・推定）")) or None,
        "hook_text": (row.get("フック候補の開始〜最初の区切り（秒）") or row.get("冒頭フック(5秒)") or "").strip(),
        "observation": (row.get("声と映像の分析・撮影のヒント") or row.get("AI伸び・売れ要因") or "").strip(),
        "hypothesis": (row.get("台本と撮影に転用する条件（仮説）") or row.get("AI再現台本骨子") or "").strip(),
        "caption": (row.get("キャプション") or "").strip()[:160],
        "url": url,
    }


def load_reference_pool(sheet_id: str, window: str, offline: bool) -> tuple[list[dict[str, Any]], str]:
    v100_db = load_json(VIDEOS_100_PATH)
    live_status_parts: list[str] = []
    watched_live_rows: list[dict[str, Any]] = []
    live_rows: list[dict[str, Any]] = []

    if not offline and sheet_id:
        try:
            raw_w = fetch_live_sheet_csv(sheet_id, LIVE_GIDS["watched"])
            for rr in raw_w:
                norm = normalize_watched_row(rr)
                if norm:
                    watched_live_rows.append(norm)
            if watched_live_rows:
                live_status_parts.append(f"実視聴DB live (gid=201, {len(watched_live_rows)}本)")
        except (urllib.error.URLError, TimeoutError, OSError):
            pass

        gid = LIVE_GIDS.get(window, 102)
        try:
            raw_rows = fetch_live_sheet_csv(sheet_id, gid)
            for rr in raw_rows:
                norm = normalize_live_row(rr)
                if norm:
                    live_rows.append(norm)
            if live_rows:
                live_status_parts.append(f"日次収集 live (gid={gid}, {len(live_rows)}本)")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            live_status_parts.append(f"live fallback ({exc})")

    live_status = " + ".join(live_status_parts) if live_status_parts else f"offline内蔵DB ({len(v100_db.get('videos', []))}本)"

    # Merge local feature flags into watched_live_rows by id/no so structural scoring always has rich booleans
    local_by_id = {str(v.get("id")): v for v in v100_db.get("videos", []) if v.get("id")}
    pool: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for wv in watched_live_rows:
        loc = local_by_id.get(str(wv.get("id")))
        if loc and "features" in loc:
            wv["features"] = loc["features"]
        if wv["url"] not in seen_urls:
            pool.append(wv)
            seen_urls.add(wv["url"])
    for v in v100_db.get("videos", []):
        u = v.get("url") or ""
        if u and u in seen_urls:
            continue
        item = dict(v)
        item["source"] = "watched_100"
        pool.append(item)
        if u:
            seen_urls.add(u)
    for lv in live_rows:
        if lv["url"] not in seen_urls:
            pool.append(lv)
            seen_urls.add(lv["url"])
    return pool, live_status


def dedup_by_handle(videos: list[dict[str, Any]], limit: int, max_per_handle: int = 1, exclude_nos: set[int] | None = None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    used_urls: set[str] = set()
    excl = exclude_nos or set()
    for v in videos:
        no_val = v.get("no")
        if no_val is not None and int(no_val) in excl:
            continue
        u = v.get("url") or str(no_val)
        if u in used_urls:
            continue
        h = (v.get("handle") or "").lower()
        if h and max_per_handle > 0 and counts.get(h, 0) >= max_per_handle:
            continue
        out.append(v)
        used_urls.add(u)
        if h:
            counts[h] = counts.get(h, 0) + 1
        if len(out) >= limit:
            break
    return out


def score_video_for_angle(v: dict[str, Any], angle: dict[str, Any], cat_q: str, goal: str, direct_domain: bool) -> float:
    is_watched = v.get("source") in {"watched_live_sheet", "watched_100"}
    vpd = float(v.get("views_per_day") or 0.0)
    base = min(45.0, vpd / 5000.0) + (20.0 if is_watched else 0.0)
    blob = f"{v.get('hook_text','')} {v.get('observation','')} {v.get('hypothesis','')} {v.get('caption','')}"
    if re.search(angle["cue_re"], blob, re.IGNORECASE):
        base += 75.0
    if float(v.get("voice_ratio") or 0.0) >= 0.20:
        base += 15.0
    feats = v.get("features") or {}
    aid = angle["id"]
    if aid == "A1_visual_shock" and (feats.get("f_closeup_hook") or feats.get("f_demo_usage")):
        base += 20.0
    elif aid == "A2_regret_switch" and (feats.get("f_strong_hook_verbal") or feats.get("f_problem_visual")):
        base += 20.0
    elif aid == "A3_compare_pause" and (feats.get("f_ba_compare") or feats.get("f_demo_usage")):
        base += 22.0
    elif aid == "A4_story_late_reveal" and ("終盤" in str(v.get("prod_timing", "")) or feats.get("f_dialogue_or_story")):
        base += 25.0
    elif aid == "A5_reverse_filter" and (feats.get("f_objection_handled") or feats.get("f_problem_visual")):
        base += 20.0
    elif aid == "A6_interpersonal" and feats.get("f_dialogue_or_story"):
        base += 30.0
    elif aid == "A7_offer_flash" and (feats.get("f_price_offer") or feats.get("f_fast_pacing")):
        base += 25.0

    if goal in ("gmv", "organic") and v.get("traffic_group") == goal:
        base += 18.0
    if direct_domain and cat_q and cat_q in (v.get("category") or "").lower():
        base += 12.0
    return base


def score_blueprint(bp: dict[str, Any], brand_tier: str, goal: str, no_face: bool) -> int:
    if no_face and bp.get("requires_face"):
        return -100
    score = 50
    if brand_tier != "any":
        if bp.get("brand_tier") == brand_tier:
            score += 30
        else:
            score -= 10
    if goal != "any":
        lane = bp.get("target_lane")
        if lane == goal:
            score += 30
        elif lane == "both":
            score += 20
        else:
            score -= 10
    return score


def cmd_query(args: argparse.Namespace) -> int:
    bp_db = load_json(BLUEPRINTS_PATH)
    pool, live_status = load_reference_pool(args.sheet_id, args.window, args.offline)

    scored_bps = []
    for bp in bp_db["blueprints"]:
        sc = score_blueprint(bp, args.brand_tier, args.goal, args.no_face)
        if sc > 0:
            scored_bps.append((sc, bp))
    scored_bps.sort(key=lambda x: -x[0])
    top_bps = [bp for _, bp in scored_bps[:3]]

    cat_q = (args.category or "").strip().lower()
    kw_q = (args.keyword or "").strip().lower()

    struct_by_no: dict[int, dict[str, Any]] = {}
    if STRUCT_INDEX_PATH.is_file():
        for sr in (load_json(STRUCT_INDEX_PATH).get("rows") or []):
            struct_by_no[int(sr["no"])] = sr

    def match_pool(ignore_category: bool) -> list[dict[str, Any]]:
        out = []
        for v in pool:
            v_no = int(v["no"]) if v.get("no") is not None and str(v.get("no")).isdigit() else -1
            sr = struct_by_no.get(v_no)
            if args.no_face and sr and not sr.get("tabletop_candidate"):
                continue
            if sr and "longitudinal" in (sr.get("observed_dependencies") or []):
                continue
            if not ignore_category and cat_q and cat_q not in (v.get("category") or "").lower():
                continue
            if args.goal in ("gmv", "organic") and v.get("traffic_group") != args.goal:
                continue
            if args.brand_tier == "known" and v.get("brand_tier") not in (None, "既知・指名商材"):
                continue
            if args.brand_tier == "emerging" and v.get("brand_tier") not in (None, "無名・新興商材"):
                continue
            if kw_q and not ignore_category:
                blob = " ".join(str(v.get(k) or "") for k in ("caption", "hook_text", "observation", "category", "handle")).lower()
                if kw_q not in blob:
                    continue
            out.append(v)
        return out

    filtered = match_pool(ignore_category=False)
    cross_genre_mode = False
    proof_type = infer_proof_type(args.category, args.keyword, getattr(args, "proof_type", "auto"))
    if not filtered and (cat_q or kw_q):
        cross_genre_mode = True
        filtered = match_pool(ignore_category=True)

    watched_sources = {"watched_live_sheet", "watched_100"}
    watched_sorted = sorted(
        [x for x in filtered if x.get("source") in watched_sources],
        key=lambda x: -float(x.get("views_per_day") or 0),
    )
    all_sorted = sorted(filtered, key=lambda x: -float(x.get("views_per_day") or 0))
    max_per_h = int(getattr(args, "max_per_handle", 1))
    picked_watched = dedup_by_handle(watched_sorted, max(3, args.limit // 2 + 1), max_per_handle=max_per_h)
    merged_top = dedup_by_handle(picked_watched + all_sorted, args.limit, max_per_handle=max_per_h)

    result = {
        "query": {
            "category": args.category,
            "brand_tier": args.brand_tier,
            "goal": args.goal,
            "no_face": args.no_face,
            "keyword": args.keyword,
            "window": args.window,
            "mode": "Mode_B_cross_genre_structure" if cross_genre_mode else "Mode_A_direct_domain",
            "inferred_proof_type": proof_type,
        },
        "data_source_status": live_status,
        "matched_count": len(filtered),
        "recommended_blueprints": [
            {
                "id": b["id"],
                "name": b["name"],
                "target_lane": b["target_lane"],
                "brand_tier": b["brand_tier"],
                "product_reveal_window_sec": b["product_reveal_window_sec"],
                "target_shot_sec": b["target_shot_sec"],
                "recommended_layout": b["recommended_layout"],
                "when_to_use": b["when_to_use"],
                "compatible_os_patterns": b["compatible_os_patterns"],
            }
            for b in top_bps
        ],
        "top_reference_videos": merged_top,
        "audiovisual_rules": bp_db["audiovisual_rules"],
        "instant_kill_ngs": bp_db["instant_kill_ngs"],
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    mode_banner = (
        f"Mode B：異業種・DB未登録ジャンル構造移植（物理タイプ: `{proof_type}` / {PROOF_TYPES[proof_type]['label']}）"
        if cross_genre_mode
        else "Mode A：同領域DB直接参照（同一アカウント重複排除済）"
    )
    print(f"# スプシDB検索結果（{live_status} / {mode_banner}）\n")
    if cross_genre_mode:
        print("> **【重要：異業種構造移植ガードレール】**")
        print("> 対象カテゴリは現在の実視聴DBに未登録のため、**物理構造が近い実測勝ち動画から『秒割り・証明タイミング・間・カット密度』の骨格のみ**を抽出しました。")
        print("> **参照動画の商材ワード（美容・肌・髪など）は一切台本に混ぜず**、悩み・比較相手・言葉は必ず `research_brief.md` の対象商材一次口コミ100%で埋めてください。\n")

    print("## 推奨勝ちブループリント TOP3")
    for idx, b in enumerate(top_bps, 1):
        pr = b["product_reveal_window_sec"]
        ts = b["target_shot_sec"]
        print(f"{idx}. **{b['id']}：{b['name']}**（レーン:{b['target_lane']} / 商品初出:{pr[0]}-{pr[1]}秒 / カット目安:{ts[0]}-{ts[1]}s / レイアウト:`{b['recommended_layout']}`）")
        print(f"   - 適性: {b['when_to_use']}")
        print(f"   - 対応OS型: {', '.join(b['compatible_os_patterns'])}")

    print(f"\n## 参考にする実測勝ち構造 TOP{len(merged_top)}（1アカウント最大{max_per_h}本）")
    for idx, v in enumerate(merged_top, 1):
        src_tag = f"実視聴No.{v['no']}" if v.get("no") else "ライブスプシ"
        shot_s = f"{v['shot_med_sec']}s" if v.get("shot_med_sec") else "-"
        print(
            f"{idx}. [{src_tag}] @{v.get('handle')} | {int(v.get('views') or 0):,}再生 "
            f"(**{int(v.get('views_per_day') or 0):,}/日**, LR {v.get('like_rate_pct')}%) | "
            f"{v.get('traffic_class')} | 尺{v.get('duration_sec')}s / ショット{shot_s}"
        )
        if cross_genre_mode:
            print(f"   - 抽象移植する骨格: {abstract_structure_note(v)}")
        else:
            if v.get("hook_text"):
                print(f"   - 冒頭フック: {v['hook_text'][:120]}")
            if v.get("observation"):
                print(f"   - 実動画観察: {v['observation'][:160]}")
        if v.get("hypothesis"):
            print(f"   - 転用ルール: {v['hypothesis'][:140]}")
        print(f"   - URL: {v.get('url')}")

    print("\n## 全ジャンル共通の視聴覚ルール（アストラA/B13組）")
    for r in bp_db["audiovisual_rules"]:
        print(f"- **{r['id']}**: {r['title']} — {r['production_rule']}")
    return 0


def cmd_next_brief(args: argparse.Namespace) -> int:
    """
    Closed-loop Empirical PDCA + Cross-Genre Decision Brain.
    Inspects past posts for `--product` in `--state`, decides whether to:
      - FIX_1VAR (1-variable bottleneck repair when hook/body/CV partially succeeded)
      - SCALE_WINNER (keep proven body & scale hooks 70% + explore 1 new pillar 30%)
      - EXPLORE_NEW (initial multi-angle test or pivot away from retired flops)
    """
    bp_db = load_json(BLUEPRINTS_PATH)
    bp_by_id = {b["id"]: b for b in bp_db["blueprints"]}
    pool, live_status = load_reference_pool(args.sheet_id, args.window, args.offline)
    watched_pool = [v for v in pool if v.get("source") in {"watched_live_sheet", "watched_100"}]
    struct_by_no: dict[int, dict[str, Any]] = {}
    if STRUCT_INDEX_PATH.is_file():
        for sr in (load_json(STRUCT_INDEX_PATH).get("rows") or []):
            struct_by_no[int(sr["no"])] = sr
    if args.no_face and struct_by_no:
        watched_pool = [
            v for v in watched_pool
            if v.get("no") is not None
            and struct_by_no.get(int(v["no"]), {}).get("tabletop_candidate")
            and "longitudinal" not in (struct_by_no.get(int(v["no"]), {}).get("observed_dependencies") or [])
        ]

    state_path = Path(args.state)
    patterns_path = Path(args.patterns)
    state = load_json(state_path, {"handle": "", "posts": {}, "retired_patterns": [], "winning_patterns": []})
    local_pats = load_json(patterns_path, {"patterns": {}})

    prod_q = args.product.strip()
    cat_q = (args.category or "").strip().lower()
    proof_type = infer_proof_type(args.category, prod_q, args.proof_type)
    direct_matches = [v for v in watched_pool if cat_q and cat_q in (v.get("category") or "").lower()]
    direct_domain = len(direct_matches) > 0

    now_ts = dt.datetime.now(tz=JST).timestamp()
    prod_posts: list[dict[str, Any]] = []
    for vid, p in (state.get("posts") or {}).items():
        p_prod = str(p.get("product") or p.get("title") or "")
        if prod_q.lower() in p_prod.lower():
            code, lbl, act = evaluate_post_pdca(p, now_ts)
            entry = dict(p)
            entry["video_id"] = vid
            entry["_pdca_code"] = code
            entry["_pdca_label"] = lbl
            entry["_pdca_action"] = act
            prod_posts.append(entry)
    prod_posts.sort(key=lambda x: float(x.get("created_at_ts") or 0), reverse=True)

    winners = [p for p in prod_posts if p["_pdca_code"] == "WIN"]
    bottlenecks = [p for p in prod_posts if p["_pdca_code"] in {"FIX_HOOK", "FIX_BODY", "FIX_CV"}]
    retired_posts = [p for p in prod_posts if p["_pdca_code"] == "RETIRE"]
    in_flight = [p for p in prod_posts if p["_pdca_code"] == "IN_FLIGHT"]

    retired_angles = {str(p.get("angle")) for p in retired_posts if p.get("angle")}
    retired_patterns = set(state.get("retired_patterns") or []) | {str(p.get("pattern")) for p in retired_posts if p.get("pattern")}
    used_angles = {str(p.get("angle")) for p in prod_posts if p.get("angle")}
    used_ref_nos = {int(p["ref_no"]) for p in prod_posts if p.get("ref_no") is not None and str(p.get("ref_no")).isdigit()}

    # Matching verified/candidate local patterns for this genre
    genre_local_verified = []
    genre_local_candidates = []
    for pid, info in (local_pats.get("patterns") or {}).items():
        g = str(info.get("genre") or "").lower()
        if not cat_q or cat_q in g or g in cat_q:
            if info.get("status") == "verified":
                genre_local_verified.append(info)
            elif info.get("status") != "retired":
                genre_local_candidates.append(info)

    def pick_ref_for_angle(angle: dict[str, Any], exclude_nos: set[int], used_handles: set[str]) -> dict[str, Any] | None:
        def _rank_key(v: dict[str, Any]) -> float:
            sc = score_video_for_angle(v, angle, cat_q, args.goal, direct_domain)
            v_no = int(v["no"]) if v.get("no") is not None else -1
            sr = struct_by_no.get(v_no) or {}
            if prod_q and any(prod_q.lower() in t.lower() or t.lower() in prod_q.lower() for t in (sr.get("product_tags") or [])):
                sc += 180.0
            if sr.get("events"):
                sc += 35.0
            return -sc
        scored = sorted(watched_pool, key=_rank_key)
        for v in scored:
            no_val = int(v["no"]) if v.get("no") is not None else -1
            h = (v.get("handle") or "").lower()
            if no_val in exclude_nos or (h and h in used_handles):
                continue
            return v
        return scored[0] if scored else None

    # Determine PDCA mode:
    # 1. If latest evaluated post is a partial bottleneck (FIX_HOOK / FIX_BODY / FIX_CV) and no newer winner superseded that exact angle -> FIX_1VAR
    # 2. Else if winners exist -> SCALE_WINNER (70% winner hook scaling + 30% new angle exploration)
    # 3. Else -> EXPLORE_NEW (initial test or post-retire pivot)
    evaluated_posts = [p for p in prod_posts if p["_pdca_code"] != "IN_FLIGHT"]
    latest_eval = evaluated_posts[0] if evaluated_posts else None

    recommendations: list[dict[str, Any]] = []
    pdca_mode = "EXPLORE_NEW"
    pdca_reason = ""

    if latest_eval and latest_eval["_pdca_code"] in {"FIX_HOOK", "FIX_BODY", "FIX_CV"}:
        pdca_mode = "FIX_1VAR"
        b_code = latest_eval["_pdca_code"]
        base_bp = str(latest_eval.get("blueprint") or ("BP02" if args.no_face else "BP06"))
        base_angle = str(latest_eval.get("angle") or "A1_visual_shock")
        plays = int(latest_eval.get("play_count") or 0)
        likes = int(latest_eval.get("digg_count") or 0)
        lr = round(likes / plays * 100.0, 2) if plays else 0.0
        orders = latest_eval.get("orders")
        pdca_reason = (
            f"直近実測（ID:`{latest_eval['video_id']}` / 再生:{plays:,} / ER:{lr}% / 注文:{orders if orders is not None else '未確認'}）が "
            f"**{latest_eval['_pdca_label']}** のため、型や全体を毎回作り直さず **ボトルネック1変数だけ** を改修します。"
        )

        if b_code == "FIX_HOOK":
            used_h: set[str] = set()
            excl_n = set(used_ref_nos)
            hook_angles = [a for a in UNIVERSAL_ANGLES if a["id"] != base_angle and a["id"] not in retired_angles][:3]
            for idx, ang in enumerate(hook_angles, 1):
                ref_v = pick_ref_for_angle(ang, excl_n, used_h)
                if ref_v and ref_v.get("no"):
                    excl_n.add(int(ref_v["no"]))
                    used_h.add((ref_v.get("handle") or "").lower())
                recommendations.append({
                    "slot": f"改修案{idx}（冒頭0〜3秒のみ差替）",
                    "action_type": "FIX_HOOK_ONLY",
                    "blueprint_id": base_bp,
                    "angle_id": ang["id"],
                    "angle_name": ang["name"],
                    "lock_instruction": f"前回（`{latest_eval['video_id']}`）の中盤実演〜商品パート〜左下CTAはそのまま固定する（中身は既にER {lr}%で合格）。",
                    "change_1var": f"Cut 1（0〜3秒）の入り方だけを『{ang['name']}』へ差し替える。{ang['universal_mechanism']}",
                    "reference_video": ref_v,
                })
        elif b_code == "FIX_BODY":
            ref_v = pick_ref_for_angle(UNIVERSAL_ANGLES[2], used_ref_nos, set())
            recommendations.append({
                "slot": "改修案1（中盤の証明ラグ＆1.5秒カット改修）",
                "action_type": "FIX_BODY_ONLY",
                "blueprint_id": base_bp,
                "angle_id": base_angle,
                "angle_name": "冒頭固定 × 中盤視覚証明・一拍無音改修",
                "lock_instruction": f"前回（`{latest_eval['video_id']}`）の冒頭0〜3秒フックは再生{plays:,}回で止まっているので完全固定する。",
                "change_1var": "①主張から1.3〜2.0秒以内に同部位の証拠画を出す（AV07）、②一番見せたい比較・変化の瞬間だけ声を1拍切る（AV08）、③全発話に clips[] を2〜3枚当てて映像切替を1.5秒以内にする。",
                "reference_video": ref_v,
            })
        else:  # FIX_CV
            ref_v = pick_ref_for_angle(UNIVERSAL_ANGLES[4], used_ref_nos, set())
            recommendations.append({
                "slot": "改修案1（終盤の選択接写＆不安先回り改修）",
                "action_type": "FIX_CV_ONLY",
                "blueprint_id": base_bp,
                "angle_id": base_angle,
                "angle_name": "冒頭・中盤固定 × 購入直前の迷い解消改修",
                "lock_instruction": f"前回（`{latest_eval['video_id']}`）の冒頭〜中盤（再生{plays:,}・反応合格）は完全固定する。",
                "change_1var": "終盤（B4〜B6）のみ改修：①買う直前に迷う対象（色・サイズ・容量・操作部・同梱物）を1カット接写（AV05）、②低評価口コミ由来の買わない理由を1文だけ先回り解消、③商品初出が3〜8秒の死の谷なら14秒以降へ移しラスト2カットに左下白矢印を置く。",
                "reference_video": ref_v,
            })

    elif winners:
        pdca_mode = "SCALE_WINNER"
        best_w = sorted(winners, key=lambda x: (int(x.get("orders") or 0), int(x.get("play_count") or 0)), reverse=True)[0]
        win_bp = str(best_w.get("blueprint") or ("BP02" if args.no_face else "BP05"))
        win_angle = str(best_w.get("angle") or "A1_visual_shock")
        pdca_reason = (
            f"実測で勝ち型（ID:`{best_w['video_id']}` / {best_w['_pdca_label']} / 再生:{int(best_w.get('play_count') or 0):,} / "
            f"注文:{best_w.get('orders') if best_w.get('orders') is not None else '適合'}）が確認されています。"
            "勝ち筋を捨てて毎回別物に散らすのではなく、**7割は勝ち構造の中盤固定×冒頭フック横展開、3割（1本）だけ次世代の未検証アングル探索**に配分します。"
        )
        used_h = set()
        excl_n = set(used_ref_nos)
        hook_candidates = [a for a in UNIVERSAL_ANGLES if a["id"] != win_angle and a["id"] not in retired_angles]
        for idx, ang in enumerate(hook_candidates[:2], 1):
            ref_v = pick_ref_for_angle(ang, excl_n, used_h)
            if ref_v and ref_v.get("no"):
                excl_n.add(int(ref_v["no"]))
                used_h.add((ref_v.get("handle") or "").lower())
            recommendations.append({
                "slot": f"主力横展開{idx}（勝ち型の中盤固定 × 新規フック）",
                "action_type": "SCALE_WINNER_HOOK",
                "blueprint_id": win_bp,
                "angle_id": ang["id"],
                "angle_name": f"勝ち構造({win_bp}) × 冒頭『{ang['name']}』",
                "lock_instruction": f"勝ち動画 `{best_w['video_id']}` の中盤実演〜商品種明かし〜CTAの秒割りを維持する。",
                "change_1var": f"冒頭0〜3秒のフックのみ『{ang['name']}』に変えてリーチ層を広げる。{ang['universal_mechanism']}",
                "reference_video": ref_v,
            })
        # Add 1 exploration candidate
        unexplored = [a for a in UNIVERSAL_ANGLES if a["id"] not in used_angles and a["id"] not in retired_angles]
        exp_ang = unexplored[0] if unexplored else hook_candidates[-1]
        exp_bp = exp_ang["bp_no_face"] if args.no_face else exp_ang["bp_with_face"]
        ref_v = pick_ref_for_angle(exp_ang, excl_n, used_h)
        recommendations.append({
            "slot": "副案3（摩耗予防の新規柱テスト）",
            "action_type": "EXPLORE_SECOND_PILLAR",
            "blueprint_id": exp_bp,
            "angle_id": exp_ang["id"],
            "angle_name": exp_ang["name"],
            "lock_instruction": "既存勝ち型とは別の需要・場面で第2の勝ち柱をテストする。",
            "change_1var": exp_ang["universal_mechanism"],
            "reference_video": ref_v,
        })

    else:
        pdca_mode = "EXPLORE_NEW"
        if retired_posts:
            pdca_reason = (
                f"過去{len(retired_posts)}本が撤退判定（除外アングル: {', '.join(sorted(retired_angles)) or '記録なし'}）のため、"
                "撤退済みと計測待ちの切り口を除外し、物理タイプに合う未検証の別構造3軸で探索します。"
            )
        elif in_flight:
            pdca_reason = (
                f"現在 {len(in_flight)}本が制作済・48h計測待ち（既出アングル: {', '.join(sorted(used_angles)) or '記録なし'}）です。"
                "実測が出る前の初期テスト同士が同じ台本に被らないよう、既出アングルと参照アカウントを除外して別構造を割り当てます。"
            )
        else:
            pdca_reason = "この商材の初回制作です。同じような優等生台本に収束しないよう、物理タイプに合う互いに独立した3つの勝ち構造で初期テストを組んで48h実測にかけます。"

        # Rank angles: matching proof_type first, non-retired, non-used first
        ranked_angles = sorted(
            [a for a in UNIVERSAL_ANGLES if a["id"] not in retired_angles],
            key=lambda a: (
                0 if a["id"] not in used_angles else 1,
                0 if proof_type in a["proof_types"] else 1,
                0 if (args.brand_tier == "known" and a["id"] == "A7_offer_flash") else (1 if a["id"] == "A7_offer_flash" and args.brand_tier == "emerging" else 0),
            ),
        )
        if not ranked_angles:
            ranked_angles = list(UNIVERSAL_ANGLES)

        used_h = set()
        excl_n = set(used_ref_nos)
        for idx, ang in enumerate(ranked_angles[: args.count], 1):
            bp_id = ang["bp_no_face"] if args.no_face else ang["bp_with_face"]
            if args.brand_tier == "known" and idx == 1:
                bp_id = "BP01"
            ref_v = pick_ref_for_angle(ang, excl_n, used_h)
            if ref_v and ref_v.get("no"):
                excl_n.add(int(ref_v["no"]))
                used_h.add((ref_v.get("handle") or "").lower())
            bp_obj = bp_by_id.get(bp_id, bp_db["blueprints"][0])
            recommendations.append({
                "slot": f"初期テスト候補{idx}",
                "action_type": "EXPLORE_DISTINCT_ANGLE",
                "blueprint_id": bp_id,
                "blueprint_name": bp_obj["name"],
                "angle_id": ang["id"],
                "angle_name": ang["name"],
                "os_patterns": ang["os_patterns"],
                "lock_instruction": "1案＝1人物像×1需要×1場面に絞り、他候補と言い回し違いにしない。",
                "change_1var": ang["universal_mechanism"],
                "reference_video": ref_v,
            })

    payload = {
        "product": prod_q,
        "category": args.category,
        "domain_mode": "Mode_A_direct_domain" if direct_domain else "Mode_B_cross_genre_structure",
        "proof_type": proof_type,
        "proof_type_label": PROOF_TYPES[proof_type]["label"],
        "pdca_mode": pdca_mode,
        "pdca_reason": pdca_reason,
        "history_counts": {
            "total": len(prod_posts),
            "winners": len(winners),
            "bottlenecks": len(bottlenecks),
            "retired": len(retired_posts),
            "in_flight": len(in_flight),
        },
        "retired_angles": sorted(retired_angles),
        "retired_patterns": sorted(retired_patterns),
        "local_verified_patterns": genre_local_verified,
        "local_candidate_patterns": genre_local_candidates,
        "recommendations": recommendations,
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    domain_str = (
        "Mode A：同領域DB直接参照"
        if direct_domain
        else f"Mode B：異業種・DB未登録ジャンル構造移植（物理タイプ `{proof_type}`：{PROOF_TYPES[proof_type]['label']}）"
    )
    print(f"# 次回制作PDCAブリーフ：【{prod_q}】（{domain_str}）")
    print(f"- データソース: {live_status}")
    print(f"- **PDCA自動判定**: **`{pdca_mode}`**（過去履歴 {len(prod_posts)}件：勝ち{len(winners)} / 部分課題{len(bottlenecks)} / 撤退{len(retired_posts)} / 計測待ち{len(in_flight)}）")
    print(f"- **判定根拠**: {pdca_reason}")
    if retired_angles or retired_patterns:
        print(f"- **再提案禁止（撤退済）**: アングル={', '.join(sorted(retired_angles)) or 'なし'} ／ 型={', '.join(sorted(retired_patterns)) or 'なし'}")
    if genre_local_verified:
        vp_str = ", ".join(f"`{p['id']}`({p['name']}: 最高{int(p.get('best_plays') or 0):,}再生)" for p in genre_local_verified)
        print(f"- **自アカウント検証済のローカル勝ち型（最優先で併用可）**: {vp_str}")

    if not direct_domain:
        print("\n> **【異業種構造移植ルール（ちんぷんかんぷん防止）】**")
        print("> この商材は美容DB外のジャンルです。下の参考動画からは **『秒割り・証明ラグ(1.3〜2.0秒)・一拍の間・1.5秒カット密度』の物理構造だけ** を借りてください。")
        print("> **美容の単語・悩み・例文は1語たりとも混ぜず**、台本の中身は必ず `brief/research_brief.md` で調べたこの商材自身の一次口コミと使用場面100%で書いてください。")

    print("\n## 今回作成・提示するべき処方箋")
    for rec in recommendations:
        print(f"\n### {rec['slot']}：`{rec['blueprint_id']}` × `{rec['angle_id']}`（{rec['angle_name']}）")
        print(f"- **固定する要素**: {rec['lock_instruction']}")
        print(f"- **今回の設計・1変数**: {rec['change_1var']}")
        rv = rec.get("reference_video")
        if rv:
            tag = f"実視聴No.{rv['no']}" if rv.get("no") else "ライブDB"
            print(f"- **構造の転用元**: [{tag}] @{rv.get('handle')}（{int(rv.get('views_per_day') or 0):,}/日・{rv.get('traffic_class')}・尺{rv.get('duration_sec')}s・ショット{rv.get('shot_med_sec') or '-'}s）")
            if direct_domain:
                if rv.get("hook_text"):
                    print(f"  - 元動画の0-3秒: {rv['hook_text']}")
                if rv.get("observation"):
                    print(f"  - 実動画の秒別観察: {rv['observation']}")
                if rv.get("hypothesis"):
                    print(f"  - 転用ルール: {rv['hypothesis']}")
            else:
                print(f"  - 移植する物理タイムライン: {abstract_structure_note(rv)}")
    print("\n---")
    print("👉 v5.0 本番制作コマンド（2コマンド・単一 storyboard.json 方式）:")
    print(f"  1) python3 content/scripts/shop.py prepare <素材フォルダ> --product \"{prod_q}\" --profile {'tabletop' if args.no_face else 'face_allowed'} --offer none")
    print("  2) 生成された sheets/*.jpg を目視確認し、storyboard.json の segments / shots / lines を記入して `python3 content/scripts/shop.py build <storyboard.json>` を実行")
    return 0


def cmd_blueprints(args: argparse.Namespace) -> int:
    bp_db = load_json(BLUEPRINTS_PATH)
    bps = bp_db["blueprints"]
    if args.id:
        bps = [b for b in bps if b["id"].upper() == args.id.upper()]
        if not bps:
            print(f"Error: blueprint '{args.id}' not found.", file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps(bps[0] if args.id else bps, ensure_ascii=False, indent=2))
        return 0
    for b in bps:
        print(f"## {b['id']}：{b['name']}")
        print(f"- レーン: {b['target_lane']} ｜ 認知度: {b['brand_tier']} ｜ 顔出し: {'必要' if b['requires_face'] else '不要'}")
        print(f"- 商品初出: {b['product_reveal_window_sec'][0]}〜{b['product_reveal_window_sec'][1]}秒 ｜ 目標尺: {b['target_duration_sec'][0]}〜{b['target_duration_sec'][1]}秒 ｜ ショット目安: {b['target_shot_sec'][0]}〜{b['target_shot_sec'][1]}秒")
        print(f"- 推奨レイアウト: `{b['recommended_layout']}` ｜ 対応OS型: {', '.join(b['compatible_os_patterns'])}")
        print(f"- 使いどころ: {b['when_to_use']}")
        print("- 秒割りビート設計:")
        for bt in b["beats"]:
            ar = f" ｜ 台詞ルール: {bt['audio_rule']}" if bt.get("audio_rule") else ""
            print(f"  - **{bt['beat']} ({bt['sec']}s)**: {bt['role']} ｜ 画: {bt['visual']}{ar} ｜ 演出: `{bt['palette']}` ｜ SE: `{bt['sfx']}`")
        print()
    return 0


def discover_video_assets(assets_dir: str | None) -> list[str]:
    if not assets_dir or not os.path.isdir(assets_dir):
        return []
    exts = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
    files = []
    for root, _, names in os.walk(assets_dir):
        for n in sorted(names):
            if Path(n).suffix.lower() in exts and not n.startswith("."):
                files.append(os.path.join(root, n))
    return files


def cmd_scaffold_plan(args: argparse.Namespace) -> int:
    bp_db = load_json(BLUEPRINTS_PATH)
    bp = next((b for b in bp_db["blueprints"] if b["id"].upper() == args.blueprint.upper()), None)
    if not bp:
        print(f"Error: blueprint '{args.blueprint}' not found.", file=sys.stderr)
        return 1

    assets = discover_video_assets(args.assets_dir)
    sfx_dir = args.sfx_dir or "./sfx"
    cuts = []
    total_beats = len(bp["beats"])
    for idx, bt in enumerate(bp["beats"], start=1):
        r1, r2 = default_roles_for_beat(bp["id"], idx, total_beats)
        # 重要：実素材の中身を frame_sheet.py で確認せずにアルファベット順で仮当てする事故を防ぐため、source は明示プレースホルダーにする
        clip1: dict[str, Any] = {"source": f"ASSIGN_{r1.upper()}_CLIP_{idx:02d}_A.mp4", "start_sec": 0.0, "weight": 1.0, "role": r1}
        clip2: dict[str, Any] = {"source": f"ASSIGN_{r2.upper()}_CLIP_{idx:02d}_B.mp4", "start_sec": 3.5, "weight": 1.0, "role": r2}
        pal = bt.get("palette", "")
        if "punch_in" in pal:
            clip1["camera_motion"] = "punch_in"
        cut: dict[str, Any] = {
            "id": idx,
            "beat": bt["beat"],
            "role_guide": bt["role"],
            "visual_guide": bt["visual"],
            "audio_rule": bt.get("audio_rule", "画面の動作を言葉でなぞらず、1場面・1ベネフィットの一人称体験だけを書く（成分数・◯フリー読み上げ禁止）"),
            "target_sec": bt["sec"],
            "clips": [clip1, clip2],
            "telop": f"ここに{bt['beat']}テロップ\n1行10字以内で記入",
            "reading": f"ここに{bt['beat']}の自然な話し言葉の読み上げ原稿を記入してください。",
            "telop_y": "center" if bp["recommended_layout"] != "headline" else 1280,
        }
        if "whip" in pal:
            cut["cut_in"] = "whip"
        if "bg_focus" in pal:
            cut["bg_focus"] = True
        if "mincho_shadow" in pal:
            cut["font_family"] = "mincho"
            cut["telop_style"] = "mincho_shadow"
            cut["font_size"] = 108
            cut["telop_angle"] = 4
            cut["telop_anim"] = "streak"
        elif "price" in pal:
            cut["telop_style"] = "price"
            cut["font_size"] = 72
            cut["telop_anim"] = "pop"
        elif "grad_cyan" in pal:
            cut["telop_style"] = "grad_cyan"
            cut["telop_anim"] = "glint"

        sfx_name = bt.get("sfx", "none")
        if sfx_name and sfx_name != "none":
            cand = os.path.join(sfx_dir, f"{sfx_name}.mp3")
            cut["sfx_path"] = cand if os.path.isfile(cand) else ""
            cut["sfx_recommended"] = sfx_name
            cut["sfx_gain_db"] = -9.0

        if "arrow_overlay" in pal:
            cut["cta_arrow"] = True
            cut["overlay_note"] = "内蔵の左下白矢印（cta_arrow: true で x=44, y=1240→矢先y≈1415 に自動描画。ラスト2カット連続表示推奨）"

        cuts.append(cut)

    plan = {
        "_meta": {
            "product": args.product,
            "blueprint_id": bp["id"],
            "blueprint_name": bp["name"],
            "angle_id": args.angle,
            "reference_no": args.ref_no,
            "pdca_mode": args.pdca_mode,
            "hypothesis": args.hypothesis,
            "target_lane": bp["target_lane"],
            "brand_tier": bp["brand_tier"],
            "product_reveal_window_sec": bp["product_reveal_window_sec"],
            "target_shot_sec": bp["target_shot_sec"],
            "discovered_assets_inspect_first": assets[:30],
            "clip_role_definitions": {
                "broll": "生活・悩み風景の実写B-roll（洗面台・鏡前・デスク等。商品物撮りと同じ背景フォルダは不可）",
                "demo": "実際に塗る・使う・動かす手元/質感の実演（種明かし前はラベル正面を見せない区間を選ぶ）",
                "label": "商品名ラベル・本体正面をはっきり見せる種明かしカット（終盤出し型では種明かし秒まで使用禁止）",
                "pack": "箱＋本体・置き撮りなどの締めCTAカット",
            },
            "editing_rules": [
                "必ず frame_sheet.py または素材一覧で何秒目に何が映っているか確認してから clips[].source と start_sec と role を埋める（アルファベット順の機械割り当て厳禁）",
                "台本(reading)は自然な話し言葉で書き、1.5秒制限のためにぶつ切りにしない",
                "1.5秒以内の画の切替は編集側(clips[])で2〜3枚の実写クリップを並べて実現し、同一ファイルの近い秒数(2.8秒未満)を連続させない",
                "前半パートに生活B-roll(role='broll')を必ず2クリップ以上混ぜ、全編同じ物撮り背景にしない",
                "※個人の感想です は入れない（薬機法に違反しない範囲では保守的にならず攻める）",
            ],
            "audiovisual_checklist": [f"{r['id']}: {r['title']}" for r in bp_db["audiovisual_rules"]],
        },
        "title": args.title,
        "voice": "ja-JP-NanamiNeural",
        "speed": 1.2,
        "max_cut_sec": 1.5,
        "color_mode": args.color_mode,
        "font_size": 68,
        "telop_style": "mincho_shadow" if bp["recommended_layout"] == "chunks" else "gothic_stroke",
        "export_silent": True,
        "cuts": cuts,
        "hook_variants": [
            {
                "label": "hookA_visual_shock",
                "cut1": {
                    "telop": "冒頭フックA\n1行10字以内",
                    "reading": "冒頭フックAの話し言葉をここに記入。",
                },
            },
            {
                "label": "hookB_pain_scene",
                "cut1": {
                    "telop": "冒頭フックB\n1行10字以内",
                    "reading": "冒頭フックBの話し言葉をここに記入。",
                },
            },
            {
                "label": "hookC_contrarian",
                "cut1": {
                    "telop": "冒頭フックC\n1行10字以内",
                    "reading": "冒頭フックCの話し言葉をここに記入。",
                },
            },
        ],
    }

    out_path = Path(args.out)
    save_json(out_path, plan)
    print(f"Generated plan.json scaffold: {out_path} (blueprint={bp['id']}, angle={args.angle or '-'}, cuts={len(cuts)}, assets_found={len(assets)})")
    print("Next: 実素材と台本を埋めたら `python3 sheet_db.py audit-plan --plan " + str(out_path) + "` で事前監査してください。")
    return 0


def cmd_register_plan(args: argparse.Namespace) -> int:
    plan_path = Path(args.plan)
    if not plan_path.is_file():
        print(f"Error: plan file not found: {plan_path}", file=sys.stderr)
        return 1
    plan = load_json(plan_path)
    plan_sha = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    is_v2 = int(plan.get("version") or 0) == 2
    if is_v2:
        lines_v2 = plan.get("lines") or []
        refs_v2 = plan.get("refs") or []
        first_hook = str((lines_v2[0].get("say") or lines_v2[0].get("telop") or "") if lines_v2 else "").replace("\n", " ").strip()
        job_slug = re.sub(r"[^A-Za-z0-9_\-]+", "_", str(plan.get("job") or plan.get("product") or plan_path.parent.name)).strip("_") or "job"
        default_vid = f"plan:{job_slug}:{plan_sha[:8]}"
        meta = {
            "product": plan.get("product"),
            "blueprint_id": plan.get("proof_profile") or "v2_storyboard",
            "angle_id": plan.get("filming_profile") or "tabletop",
            "reference_no": refs_v2[0].get("no") if refs_v2 else None,
            "target_lane": "gmv",
        }
    else:
        meta = plan.get("_meta") or {}
        cuts = plan.get("cuts") or []
        first_hook = str((cuts[0].get("reading") or cuts[0].get("telop") or "") if cuts else "").replace("\n", " ").strip()
        t_slug = re.sub(r"[^A-Za-z0-9_\-]+", "_", str(plan.get("title") or meta.get("product") or plan_path.stem)).strip("_") or "plan"
        default_vid = f"plan:{t_slug}:{plan_sha[:8]}"

    state_path = Path(args.state)
    now = dt.datetime.now(tz=JST)
    now_str = now.strftime("%Y-%m-%d %H:%M JST")
    state = load_json(state_path, {"handle": "", "updated_at_jst": now_str, "posts": {}, "retired_patterns": [], "winning_patterns": []})

    vid = args.video_id or default_vid
    prod = args.product or meta.get("product") or plan.get("title") or plan_path.stem
    bp_id = args.blueprint or meta.get("blueprint_id") or ""
    ang_id = args.angle or meta.get("angle_id") or ""
    ref_no = args.ref_no if args.ref_no is not None else meta.get("reference_no")
    pat = args.pattern or (f"{bp_id}x{ang_id}".strip("x") if (bp_id or ang_id) else "未設定")
    lane = meta.get("target_lane") or "gmv"

    prev = (state.get("posts") or {}).get(vid, {})
    if prev and not getattr(args, "overwrite", False):
        prev_sha = prev.get("plan_sha256")
        prev_path = prev.get("plan_path")
        if (prev_sha and prev_sha != plan_sha) or (prev_path and os.path.abspath(prev_path) != os.path.abspath(str(plan_path))):
            print(
                f"Error: 台帳ID '{vid}' は既に別案件（{prev_path}）で登録されています。上書きする場合は別 --video-id または --overwrite を指定してください。",
                file=sys.stderr,
            )
            return 1

    state.setdefault("posts", {})[vid] = {
        **prev,
        "video_id": vid,
        "product": prod,
        "title": plan.get("title") or plan.get("job") or prod,
        "genre": args.category or prev.get("genre") or "",
        "blueprint": bp_id,
        "angle": ang_id,
        "ref_no": ref_no,
        "pattern": pat,
        "hook_text": first_hook[:160],
        "hypothesis": args.hypothesis or meta.get("hypothesis") or prev.get("hypothesis") or "",
        "changed": meta.get("pdca_mode") or prev.get("changed") or "新規/構造テスト",
        "channel": "ad" if lane == "gmv" and args.channel == "auto" else ( prev.get("channel") or ("organic" if args.channel == "auto" else args.channel) ),
        "plan_path": str(plan_path.resolve()),
        "plan_sha256": plan_sha,
        "status": prev.get("status") or "draft",
        "created_at_ts": prev.get("created_at_ts") or int(now.timestamp()),
        "created_at_jst": prev.get("created_at_jst") or now.isoformat(),
    }
    state["updated_at_jst"] = now_str
    save_json(state_path, state)
    print(f"Registered plan '{vid}' (product={prod}, blueprint={bp_id}, angle={ang_id}) -> {state_path}")
    return 0


def visual_len_jp(line: str) -> float:
    clean = COLOR_TAG_RE.sub(r"\1", line)
    total = 0.0
    for ch in clean:
        total += 0.5 if ord(ch) < 128 else 1.0
    return total


def cmd_audit_plan(args: argparse.Namespace) -> int:
    plan_path = Path(args.plan)
    if not plan_path.is_file():
        print(f"Error: plan file not found: {plan_path}", file=sys.stderr)
        return 1
    plan = load_json(plan_path)
    if int(plan.get("version") or 0) == 2:
        import shop
        return shop.cmd_audit(argparse.Namespace(storyboard=str(plan_path)))
    err_out = {
        "verdict": "FAIL",
        "fails": [
            "[LEGACY_SCHEMA_BLOCKED] 旧 plan.json (cuts[]) 形式は廃止されました。`python3 content/scripts/shop.py prepare` で version: 2 の storyboard.json を生成し、`shop.py audit` / `shop.py build` を使用してください。"
        ],
        "warnings": [],
    }
    if args.json:
        print(json.dumps(err_out, ensure_ascii=False, indent=2))
    else:
        print(err_out["fails"][0], file=sys.stderr)
    return 1
    meta = plan.get("_meta") or {}
    cuts = plan.get("cuts") or []
    speed = float(plan.get("speed", 1.2))
    prod_kw = (args.product_name or meta.get("product") or "").strip()

    fails: list[str] = []
    warns: list[str] = []
    passes: list[str] = []

    if not cuts:
        fails.append("cuts が空です。")

    chars_per_sec = 6.8 * (speed / 1.2)
    max_cut_sec = float(args.max_cut_sec)
    t_cursor = 0.0
    est_durs: list[float] = []
    est_visual_durs: list[float] = []
    first_product_t: float | None = None
    sfx_count = 0
    bg_focus_count = 0

    for i, c in enumerate(cuts):
        cid = c.get("id", i + 1)
        raw_clips = c.get("clips")
        sub_clips = list(raw_clips) if isinstance(raw_clips, list) and raw_clips else [c]
        src = str(sub_clips[0].get("source") or "")
        telop = str(c.get("telop") or "")
        reading = str(c.get("reading") or "")

        for s_idx, sc in enumerate(sub_clips, start=1):
            sc_lbl = f"Cut {cid}.{s_idx}" if len(sub_clips) > 1 else f"Cut {cid}"
            sc_src = str(sc.get("source") or "")
            sc_role = str(sc.get("role") or c.get("role") or "").strip().lower()
            sc_zoom = float(sc.get("zoom", c.get("zoom", 1.0)))
            sc_slow = float(sc.get("slow_pts", c.get("slow_pts", 1.0)))
            if not sc_src or "REAL_CLIP_" in sc_src or "ASSIGN_" in sc_src:
                fails.append(f"{sc_lbl}: 実写素材パスが未設定（仮プレースホルダー '{sc_src}'）です。frame_sheet.py で中身を確認して割り当ててください")
            elif Path(sc_src).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                fails.append(f"{sc_lbl}: 静止画ファイルがベース映像に指定されています（実写動画のみ許可）: {sc_src}")
            elif not args.allow_missing_files and not os.path.isfile(sc_src):
                warns.append(f"{sc_lbl}: 素材ファイルがローカルに存在しません: {sc_src}")
            if sc_role not in VALID_CLIP_ROLES:
                fails.append(
                    f"{sc_lbl}: クリップに有効な role タグ（{sorted(VALID_CLIP_ROLES)} のいずれか）がありません（現在: '{sc_role or '未設定'}'）。"
                    "映像と台詞のズレ・ネタバレ防止のため各クリップに broll / demo / label / pack を明記してください"
                )
            if sc_zoom > 2.0 + 1e-6:
                fails.append(f"{sc_lbl}: zoom={sc_zoom} が上限 2.0 倍を超えています。")
            if sc_slow > 1.1 + 1e-6:
                fails.append(f"{sc_lbl}: slow_pts={sc_slow} が上限 1.1 倍を超えています。")

        caption_txt = str(c.get("caption") or "")
        chunks = c.get("telop_chunks") if isinstance(c.get("telop_chunks"), list) else []
        text_targets: list[tuple[str, str]] = [("telop", telop), ("reading", reading), ("caption", caption_txt)]
        for ch_i, ch in enumerate(chunks, start=1):
            text_targets.append((f"chunk{ch_i}", str(ch.get("text") or "")))

        for fld_name, txt in text_targets:
            if not txt:
                continue
            if PLACEHOLDER_RE.search(txt):
                fails.append(f"Cut {cid} ({fld_name}): 仮テキスト・要確認表記が残っています: {txt[:40]}")
            m_ng = PHARMA_NG_RE.search(txt)
            if m_ng:
                fails.append(f"Cut {cid} ({fld_name}): 薬機法/景表法NG語 '{m_ng.group(0)}' を検出")
            if DEFENSIVE_DISCLAIMER_RE.search(txt):
                fails.append(f"Cut {cid} ({fld_name}): 広告臭くなる注記 '{txt[:30]}' は入れないでください（薬機法に違反しない範囲では攻める）")
            m_spec = SPEC_RECITATION_RE.search(txt)
            if m_spec and fld_name == "reading":
                fails.append(
                    f"Cut {cid} (reading): 成分数・フリー処方・仕様のパンフレット読み上げ '{m_spec.group(0)}' を検出（EX-01/NG07違反）。"
                    "成分や仕様は箱ラベルが画面に映るだけに留め、台詞は『使った本人の1場面での体感』に書き換えてください"
                )
            if fld_name == "reading":
                if i == 0 and WEAK_HOOK_RE.search(txt.strip()):
                    fails.append(
                        f"Cut {cid} (reading): 冒頭フックが画面の質感・動作案内（'{txt.strip()}'）になっており即スワイプされます（原理1/EX-08/AV10違反）。"
                        "映像で質感や動きを見せつつ、台詞は『過去の思い込みの否定・前の手段での失敗・強い違和感』から入ってください"
                    )
                if i <= 1 and ACTION_NARRATION_RE.search(txt):
                    fails.append(
                        f"Cut {cid} (reading): 画面を見れば分かる動作の実況（'{txt[:36]}'）になっています（Skill 04/AV10違反）。"
                        "動作は映像に任せ、台詞では『比べていた前の手段での困り場面』を話してください"
                    )
                m_end = AI_CLICHE_ENDING_RE.search(txt.strip())
                if m_end:
                    fails.append(
                        f"Cut {cid} (reading): AI特有のテンプレ語尾 '{m_end.group(0).strip()}' を検出（Skill 04違反）。"
                        "自然な一人称の話し言葉（〜だった／〜なんだよね／〜する）に直してください"
                    )
                m_bro = BROCHURE_ADDON_RE.search(txt)
                if m_bro:
                    fails.append(
                        f"Cut {cid} (reading): パンフレット的な要素継ぎ足し表現 '{m_bro.group(0)}' を検出（1本＝1場面1ベネフィット違反：EX-03/NG07）。"
                        "別時間帯や2つ目のメリットを足さず、冒頭で選んだ1場面の体験だけに絞ってください"
                    )
            if fld_name == "reading" and THIRD_PERSON_REVIEW_RE.search(txt):
                warns.append(f"Cut {cid} (reading): 第三者レビュー調の表現を検出。語り手本人の一人称体験として言い換えてください: '{txt[:40]}'")

        telop_items = [(f"Cut {cid}", telop)] if telop else []
        for ch_i, ch in enumerate(chunks, start=1):
            telop_items.append((f"Cut {cid} chunk {ch_i}", str(ch.get("text") or "")))
        for t_lbl, t_txt in telop_items:
            if not t_txt:
                continue
            clean_t = COLOR_TAG_RE.sub(r"\1", t_txt)
            if "、" in clean_t or "。" in clean_t:
                fails.append(f"{t_lbl}: テロップに句読点（、。）が残っています: {clean_t}")
            t_lines = [ln for ln in clean_t.splitlines() if ln.strip()]
            if len(t_lines) > 2:
                fails.append(f"{t_lbl}: テロップが {len(t_lines)} 行あります（最大2行）")
            for ln in t_lines:
                vlen = visual_len_jp(ln)
                if vlen > 10.5:
                    warns.append(f"{t_lbl}: テロップ1行が10字超（約{vlen:.1f}字）: '{ln}'")

        read_clean = re.sub(r"[、。！？!?\s　]", "", reading or telop)
        est_d = max(0.55, round(len(read_clean) / max(1.0, chars_per_sec) + 0.12, 2))
        est_durs.append(est_d)
        weights = [max(0.05, float(sc.get("weight", 1.0))) for sc in sub_clips]
        w_sum = sum(weights)
        for w in weights:
            sc_est = round(est_d * w / w_sum, 2)
            est_visual_durs.append(sc_est)
            sc_lbl = f"Cut {cid}"
            if sc_est > max_cut_sec + 0.05:
                fails.append(
                    f"{sc_lbl}: 映像クリップ推定尺 {sc_est}s が編集上限 {max_cut_sec}s を超えています。"
                    "台本（reading）は削らず、編集側で clips[] を2枚以上に分けて1.5秒以内に画を切り替えてください"
                )

        if i == 1 and len(cuts[0].get("clips") or []) <= 1:
            prev_clips = cuts[0].get("clips") or [cuts[0]]
            prev_last = prev_clips[-1]
            if src and src == str(prev_last.get("source") or "") and abs(float(sub_clips[0].get("start_sec", 0)) - float(prev_last.get("start_sec", 0))) < 0.5:
                warns.append("AV01/NG01: 冒頭と次の映像クリップが同一素材・同一位置です。2秒前後で必ず手元・量・実演カットへ切り替えてください。")

        if c.get("sfx_path") or (c.get("sfx_recommended") and c.get("sfx_recommended") != "none"):
            sfx_count += 1
            if i > 0:
                prev_clips = cuts[i - 1].get("clips") or [cuts[i - 1]]
                prev_last = prev_clips[-1]
                if src and src == str(prev_last.get("source") or "") and abs(float(sub_clips[0].get("start_sec", 0)) - float(prev_last.get("start_sec", 0))) < 0.3:
                    warns.append(f"NG02 (Cut {cid}): 効果音を鳴らしていますが直前の映像クリップと同じ画・同じ開始位置です。効果音ごとに視覚情報を1段進めてください。")

        if c.get("bg_focus") or any(sc.get("bg_focus") for sc in sub_clips):
            bg_focus_count += 1

        if first_product_t is None and prod_kw and (prod_kw in reading or prod_kw in telop):
            first_product_t = round(t_cursor, 2)

        t_cursor += est_d

    avg_visual = round(sum(est_visual_durs) / len(est_visual_durs), 2) if est_visual_durs else 0.0
    max_visual = max(est_visual_durs, default=0.0)
    total_sec = round(t_cursor, 1)

    full_reading = " ".join(str(c.get("reading") or "") for c in cuts)
    if DUAL_SCENE_MORNING_RE.search(full_reading) and DUAL_SCENE_NIGHT_ADDON_RE.search(full_reading):
        fails.append(
            "全体構成（1本＝1場面・1ベネフィット違反 / EX-03）: 『朝のメイク・支度場面』と『夜のケア・無臭などの別場面』が1本に混在しています。"
            "朝か夜のどちらか1場面だけに絞り、もう一方は別動画の企画に分けてください"
        )

    # 6b. Role-vs-Beat Semantic Alignment, Premature Reveal, B-roll Mix & Adjacent Fake-Cut Checks
    flat_clips: list[dict[str, Any]] = []
    t_walk = 0.0
    for i, c in enumerate(cuts):
        cid = c.get("id", i + 1)
        raw_clips = c.get("clips")
        sub_clips = list(raw_clips) if isinstance(raw_clips, list) and raw_clips else [c]
        est_d = est_durs[i] if i < len(est_durs) else 1.5
        weights = [max(0.05, float(sc.get("weight", 1.0))) for sc in sub_clips]
        w_sum = sum(weights)
        reading_txt = str(c.get("reading") or "")
        is_past_complaint = bool(PAST_COMPLAINT_RE.search(reading_txt))
        for s_idx, (sc, w) in enumerate(zip(sub_clips, weights), start=1):
            sc_dur = round(est_d * w / w_sum, 2)
            sc_role = str(sc.get("role") or c.get("role") or "").strip().lower()
            sc_src = str(sc.get("source") or "")
            sc_start = float(sc.get("start_sec", c.get("start_sec", 0.0)))
            sc_zoom = float(sc.get("zoom", c.get("zoom", 1.0)))
            flat_clips.append({
                "lbl": f"Cut {cid}.{s_idx}" if len(sub_clips) > 1 else f"Cut {cid}",
                "cut_idx": i,
                "cid": cid,
                "t_start": round(t_walk, 2),
                "dur": sc_dur,
                "role": sc_role,
                "src": sc_src,
                "start_sec": sc_start,
                "zoom": sc_zoom,
                "is_past_complaint": is_past_complaint,
            })
            t_walk += sc_dur

    reveal_win = meta.get("product_reveal_window_sec")
    late_reveal_sec = float(reveal_win[0]) if isinstance(reveal_win, list) and len(reveal_win) >= 1 else (first_product_t or 0.0)
    if first_product_t is not None and first_product_t >= 10.0:
        late_reveal_sec = max(late_reveal_sec, first_product_t)

    if late_reveal_sec >= 10.0:
        min_label_t = max(8.5, late_reveal_sec - 3.0)
        for fc in flat_clips:
            if fc["t_start"] < min_label_t and fc["role"] in {"label", "pack"}:
                fails.append(
                    f"{fc['lbl']} (t={fc['t_start']}s): 商品種明かし（{late_reveal_sec:.1f}s以降）より前の前半で role='{fc['role']}' が使われており冒頭ネタバレになります。"
                    "前半は role='demo'（ラベル正面でない手元・質感）と role='broll'（生活風景）のみで構成してください"
                )

    for fc in flat_clips:
        if fc["is_past_complaint"] and fc["role"] in {"demo", "label", "pack"} and str(meta.get("angle_id") or "") != "A3_compare_pause":
            fails.append(
                f"{fc['lbl']}: 過去の別商品の不満を語っているカットに自社商品の '{fc['role']}' 映像が当たっており映像と台詞が逆転しています。"
                "過去の不満パートには生活・悩み風景の role='broll'（必要なら bg_focus: true）を当て、自社実演 demo は褒めパートに温存してください"
            )

    # Mid-body positive benefit cuts must actually show 'demo' (application/usage), not just holding a closed bottle
    mid_end_t = late_reveal_sec if late_reveal_sec >= 10.0 else max(10.0, total_sec * 0.72)
    mid_positive_demos = [fc for fc in flat_clips if 3.0 <= fc["t_start"] <= mid_end_t and not fc["is_past_complaint"] and fc["role"] == "demo"]
    if len(cuts) >= 4 and len(mid_positive_demos) == 0:
        fails.append(
            "中盤の実演抜け: 商品の良さ・使用感を語る中盤パートに role='demo'（実際に塗る・使う・動かす映像）が1枚もありません（閉じた容器の持ち替えだけはNG）。"
        )

    # Lifestyle B-roll mix check
    if not bool(meta.get("allow_no_broll")) and len(cuts) >= 4:
        broll_clips = [fc for fc in flat_clips if fc["role"] == "broll"]
        prod_dirs = {
            str(Path(fc["src"]).parent)
            for fc in flat_clips
            if fc["role"] in {"label", "pack"} and fc["src"] and "ASSIGN_" not in fc["src"]
        }
        if len(broll_clips) < 2:
            fails.append(
                f"生活B-roll不足: role='broll' が {len(broll_clips)} 枚しかありません（最低2枚必須）。"
                "全編同じ物撮り背景だと単調になるため、broll_hunter.py（Mixkit/Pexels/Pinterest）や共通素材から日常風景B-rollを混ぜてください"
            )
        for bc in broll_clips:
            b_src = bc["src"]
            if b_src and str(Path(b_src).parent) in prod_dirs and not re.search(r"broll|mixkit|pexels|pinterest|scene|life", Path(b_src).name, re.I):
                fails.append(
                    f"{bc['lbl']}: role='broll' に商品物撮りと同じフォルダの素材（{b_src}）が指定されています。別ロケーションの生活B-roll素材を指定してください"
                )

    if flat_clips and flat_clips[-1]["role"] == "broll":
        fails.append(f"{flat_clips[-1]['lbl']}: ラストCTAの最終クリップが role='broll' です。最後は商品・箱を見せる role='pack' または 'label' で締めてください")

    # Adjacent same-file near-timestamp check (prevents 2.57s visually-unbroken fake cuts)
    for k in range(len(flat_clips) - 1):
        a, b = flat_clips[k], flat_clips[k + 1]
        if a["src"] and a["src"] == b["src"] and "ASSIGN_" not in a["src"]:
            if abs(b["start_sec"] - a["start_sec"]) < 2.8 and abs(b["zoom"] - a["zoom"]) < 0.22:
                fails.append(
                    f"{a['lbl']} → {b['lbl']}: 同一ファイル（{Path(a['src']).name}）の近い秒数（{a['start_sec']}s → {b['start_sec']}s）がズーム差なしで連続しており、"
                    "見かけ上カットが切り替わらず1.5秒ルールを破ります。間に別素材を挟むか start_sec を3秒以上離すか zoom 差を0.25以上つけてください"
                )

    # Legacy arrow y=1130 check
    for c in cuts:
        ov_p = str(c.get("overlay_path") or "")
        if "arrow" in ov_p.lower() and int(c.get("overlay_y", 1230)) < 1190 and not c.get("cta_arrow"):
            warns.append(
                f"Cut {c.get('id')}: 矢印 overlay_y={c.get('overlay_y')} は高すぎて商品中央に刺さります。`\"cta_arrow\": true` を使うか overlay_y=1230 にしてください"
            )

    if avg_visual > max_cut_sec:
        fails.append(f"平均映像カット超過: 平均 {avg_visual}s（上限 {max_cut_sec}s / GMV売れるCR中央値は 1.14s）")
    else:
        passes.append(
            f"編集テンポ基準OK: 映像カット {len(est_visual_durs)}枚（平均 {avg_visual}s ／ 最大 {max_visual}s）｜発話ブロック {len(cuts)}件 ｜ 推定総尺 {total_sec}s"
        )

    if bg_focus_count > 2:
        fails.append(f"bg_focus が {bg_focus_count} か所あります（上限2か所）")
    if sfx_count > 6:
        warns.append(f"効果音が {sfx_count} か所あります（目安4〜6か所）")

    if first_product_t is not None:
        if 3.0 < first_product_t < 8.5:
            warns.append(
                f"AV06/U字カーブ警告: 商品名 '{prod_kw}' の初出が推定 {first_product_t}s（3〜8秒の中途半端出しゾーン）に入っています。"
                "0〜3秒即出しか12秒以降の種明かしへ寄せることを推奨します。"
            )
        else:
            passes.append(f"商品初出タイミングOK: 推定 {first_product_t}s")

    # 7. PDCA ledger check (retired pattern block & duplicate hook warning)
    state_file = Path(args.state) if args.state else None
    if state_file and state_file.is_file() and cuts:
        state_obj = load_json(state_file)
        now_ts = dt.datetime.now(tz=JST).timestamp()
        cur_hook = str(cuts[0].get("reading") or cuts[0].get("telop") or "")
        cur_angle = str(meta.get("angle_id") or "")
        cur_pdca_mode = str(meta.get("pdca_mode") or "")
        for vid, p in (state_obj.get("posts") or {}).items():
            p_prod = str(p.get("product") or p.get("title") or "")
            if prod_kw and prod_kw.lower() not in p_prod.lower():
                continue
            code, _, _ = evaluate_post_pdca(p, now_ts)
            if code == "RETIRE" and cur_angle and cur_angle == str(p.get("angle") or ""):
                fails.append(f"PDCA撤退違反: アングル '{cur_angle}' は過去動画 `{vid}` で撤退判定済みです。`sheet_db.py next-brief` で別アングルを選んでください。")
            prev_hook = str(p.get("hook_text") or "")
            sim = bigram_jaccard(cur_hook, prev_hook)
            if sim >= 0.60 and cur_pdca_mode not in {"FIX_BODY", "FIX_CV"}:
                warns.append(f"冒頭フック重複警告: 過去動画 `{vid}` の冒頭と類似度 {int(sim*100)}% です（中盤/CV改修モード以外では冒頭フックを変えてください）。")
        passes.append(f"PDCA台帳照合完了: {state_file}")

    verdict = "FAIL" if fails else ("WARN" if warns else "PASS")
    report = {
        "plan": str(plan_path),
        "verdict": verdict,
        "estimated_total_sec": total_sec,
        "estimated_avg_visual_clip_sec": avg_visual,
        "estimated_max_visual_clip_sec": max_visual,
        "visual_clip_count": len(est_visual_durs),
        "cut_count": len(cuts),
        "sfx_count": sfx_count,
        "first_product_sec": first_product_t,
        "fails": fails,
        "warnings": warns,
        "passes": passes,
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"# plan.json 事前監査レポート：[{verdict}]")
        print(f"- 対象: {plan_path} ｜ 発話ブロック: {len(cuts)} ｜ 映像カット: {len(est_visual_durs)}枚 ｜ 推定総尺: {total_sec}s ｜ 平均映像カット: {avg_visual}s（最大 {max_visual}s）")
        if fails:
            print("\n## ❌ FAIL（レンダリング前に修正必須）")
            for x in fails:
                print(f"- {x}")
        if warns:
            print("\n## ⚠️ WARNING（実測202本・アストラA/B・PDCA台帳からの改善推奨）")
            for x in warns:
                print(f"- {x}")
        if passes:
            print("\n## ✅ PASS")
            for x in passes:
                print(f"- {x}")
    return 2 if fails else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop AI OS: Empirical DB, Cross-Genre Matcher & Closed-Loop PDCA Engine")
    sub = p.add_subparsers(dest="cmd", required=True)

    pn = sub.add_parser("next-brief", help="Decide next video prescription from 48h empirical PDCA + live/cross-genre DB")
    pn.add_argument("--product", required=True, help="商材名（例: カームセブン / マグネット充電ケーブル）")
    pn.add_argument("--category", default="", help="カテゴリ名（DB未登録のキッチン・ガジェット・食品等も可）")
    pn.add_argument("--proof-type", choices=["auto", *PROOF_TYPES.keys()], default="auto", help="商品の魅力が伝わる物理タイプ（autoで自動推定）")
    pn.add_argument("--brand-tier", choices=["known", "emerging", "any"], default="emerging")
    pn.add_argument("--goal", choices=["gmv", "organic", "both", "any"], default="gmv")
    pn.add_argument("--no-face", action="store_true")
    pn.add_argument("--count", type=int, default=3, help="EXPLORE_NEW 時に出す構造候補数（デフォルト3）")
    pn.add_argument("--state", default="./ledger/account_state.json", help="自アカウント・商材PDCA台帳パス")
    pn.add_argument("--patterns", default="./ledger/local_patterns.json", help="ローカル学習済み型ファイルパス")
    pn.add_argument("--window", choices=["1m", "3m"], default="1m")
    pn.add_argument("--sheet-id", default=default_sheet_id())
    pn.add_argument("--offline", action="store_true")
    pn.add_argument("--json", action="store_true")
    pn.set_defaults(func=cmd_next_brief)

    pq = sub.add_parser("query", help="Query live spreadsheet DB + 202-video empirical snapshot (with Mode B cross-genre fallback)")
    pq.add_argument("--category", default="", help="サブカテゴリ部分一致（DB未登録カテゴリなら自動で異業種構造移植 Mode B に切替）")
    pq.add_argument("--proof-type", choices=["auto", *PROOF_TYPES.keys()], default="auto")
    pq.add_argument("--brand-tier", choices=["known", "emerging", "any"], default="emerging")
    pq.add_argument("--goal", choices=["gmv", "organic", "both", "any"], default="gmv")
    pq.add_argument("--no-face", action="store_true")
    pq.add_argument("--keyword", default="")
    pq.add_argument("--window", choices=["1m", "3m"], default="1m")
    pq.add_argument("--limit", type=int, default=5)
    pq.add_argument("--max-per-handle", type=int, default=1, help="同一アカウントの最大表示本数（デフォルト1）")
    pq.add_argument("--sheet-id", default=default_sheet_id())
    pq.add_argument("--offline", action="store_true")
    pq.add_argument("--json", action="store_true")
    pq.set_defaults(func=cmd_query)

    pb = sub.add_parser("blueprints", help="Show 6 empirical winning blueprints (BP01-BP06)")
    pb.add_argument("--id", default="")
    pb.add_argument("--json", action="store_true")
    pb.set_defaults(func=cmd_blueprints)

    ps = sub.add_parser("scaffold-plan", help="Generate render_video.py plan.json scaffold from a blueprint")
    ps.add_argument("--blueprint", required=True, help="BP01〜BP06")
    ps.add_argument("--product", default="", help="商材名（PDCA台帳連携用）")
    ps.add_argument("--angle", default="", help="採用アングルID（A1_visual_shock〜A7_offer_flash）")
    ps.add_argument("--ref-no", type=int, default=None, help="構造転用元の実視聴動画No")
    ps.add_argument("--pdca-mode", default="", help="EXPLORE_NEW / FIX_HOOK / FIX_BODY / FIX_CV / SCALE_WINNER")
    ps.add_argument("--hypothesis", default="", help="この動画で検証する1行仮説")
    ps.add_argument("--title", default="tiktok_video_01")
    ps.add_argument("--assets-dir", default="")
    ps.add_argument("--sfx-dir", default="./sfx")
    ps.add_argument("--color-mode", choices=["sdr", "hlg"], default="sdr")
    ps.add_argument("--out", required=True)
    ps.set_defaults(func=cmd_scaffold_plan)

    pr = sub.add_parser("register-plan", help="Register a created plan.json into ledger/account_state.json for closed-loop PDCA")
    pr.add_argument("--plan", required=True)
    pr.add_argument("--product", default="")
    pr.add_argument("--category", default="")
    pr.add_argument("--video-id", default="", help="TikTok投稿済みの場合は動画ID（未投稿時は plan:<title> で自動採番）")
    pr.add_argument("--blueprint", default="")
    pr.add_argument("--angle", default="")
    pr.add_argument("--ref-no", type=int, default=None)
    pr.add_argument("--pattern", default="")
    pr.add_argument("--hypothesis", default="")
    pr.add_argument("--channel", choices=["auto", "organic", "ad"], default="auto")
    pr.add_argument("--state", default="./ledger/account_state.json")
    pr.add_argument("--overwrite", action="store_true", help="同一IDの既存エントリを明示的に上書きする場合のみ指定")
    pr.set_defaults(func=cmd_register_plan)

    pa = sub.add_parser("audit-plan", help="Audit plan.json against 202-video stats, Astra A/B rules & PDCA ledger before render")
    pa.add_argument("--plan", required=True)
    pa.add_argument("--goal", choices=["gmv", "organic", "both", ""], default="")
    pa.add_argument("--product-name", default="")
    pa.add_argument("--state", default="", help="PDCA台帳パス（指定すると撤退型再使用や冒頭重複を自動検知）")
    pa.add_argument("--max-cut-sec", type=float, default=1.5)
    pa.add_argument("--allow-missing-files", action="store_true")
    pa.add_argument("--json", action="store_true")
    pa.set_defaults(func=cmd_audit_plan)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
