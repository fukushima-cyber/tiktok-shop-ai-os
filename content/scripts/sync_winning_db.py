#!/usr/bin/env python3
"""
Sync live Monid TikTok Shop winning videos DB + 0.1s watched frame analysis + A/B pairs
into content/data/winning_hooks_live.v1.json for Muse & Public Field Guide.

Sources (read-only):
  1. ~/VaultData/tiktok-shop-beauty-daily/videos.json, creators.json, state.json, latest-mirror.md
  2. ~/VaultData/tiktok-shop-beauty-daily/script_db.sqlite
  3. ~/Documents/Obsidian Vault/outputs/2026-12-17_tiktok100_analysis/master_100.jsonl, astra_ab_pairs.json
  4. content/data/script_pairs.v1.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DATA_DIR = REPO_ROOT / "content" / "data"
OUTPUT_JSON_PATH = CONTENT_DATA_DIR / "winning_hooks_live.v1.json"

VAULT_DATA_DIR = Path.home() / "VaultData" / "tiktok-shop-beauty-daily"
ANALYSIS_DIR = (
    Path.home()
    / "Documents"
    / "Obsidian Vault"
    / "outputs"
    / "2026-12-17_tiktok100_analysis"
)

EXCLUDED_HANDLES = {"naaaaako1227", "littlegirl59363"}

VESSELS: list[dict[str, Any]] = [
    {
        "id": "V0_SILENT_DEMO",
        "code": "V0",
        "name": "無発話・物理デモ＆感謝締め",
        "duration_guide": "15〜19秒（実測S+A勝率 79〜93% / 1.0〜1.6秒刻み）",
        "best_for": "液のとろみ・シート密着・色残り・端子の直挿し・Day経過など、映像の物理変化だけで直感理解できる商材（AI音声の違和感をゼロにしたい時に最強）",
        "opening_rule": "発話ゼロ。0〜2秒で強い事件テロップまたは悩み部位・散らかった比較相手のドアップを見せ、すぐ物理実演の連続カットへ入る。",
        "flow_beats": [
            "0.0–2.0s [無言ショック・事件テロップ] 悩み部位または従来の不便場面の超接写＋画面中央の短文テロップ（商品名はまだ出さない）",
            "2.0–12.0s [高速物理デモ・経過] 1.0〜1.6秒刻みで塗布・密着・直挿し・Day1→3→7等の物理変化を連続提示（生活音FoleyまたはTikTokトレンド曲同期）",
            "12.0–15.0s [結果の落差] 完了状態のクローズアップ（必要に応じ0.5秒だけ冒頭Beforeを再掲して落差を強調）",
            "15.0–18.0s [感謝締め＋左下矢印] 売り込み文句は言わず『ありがとう [商品名]』の短文テロップと商品パッケージ＋左下矢印で締める",
        ],
        "anti_pattern": "変化のない同じ画を23秒以上ダラダラ流すこと、0秒目から商品と左下矢印を出して広告バレすること。",
    },
    {
        "id": "V1_CONCLUSION_SHATTER",
        "code": "V1",
        "name": "結論ぶち抜き・常識破壊",
        "duration_guide": "15〜20秒（目安 8〜11カット / 1.5〜2.0秒刻み）",
        "best_for": "使った直後の見た目・時短・色残り・ツヤなど、1動作で結果の落差を見せられる商材",
        "opening_rule": "0〜1.8秒で『欲しい結果の言い切り』または『常識外れの完了場面』から入る（例：寝坊した朝これ1本でベース終わり／麻辣湯食べても色が残ってる／二度と美容院行きません）。挨拶・属性呼びかけ・前置き禁止。",
        "flow_beats": [
            "0.0–1.8s [結論フック] 完了状態の映像または強い結論言い切り（片手自撮り or 仕上がり接写）",
            "1.8–6.0s [常識との落差] なぜ今まで無理だったか・何が省けたかを1文で言いながら手元POVへ切り替え",
            "6.0–12.5s [無言ピーク実証] 塗布・密着・色残りの超接写マクロ（証明の瞬間は1.2〜1.8秒声を止め、生活音Foleyのみ）",
            "12.5–17.5s [余韻と自然な誘導] 普段の動線に戻り、気になった人だけ左下のリンクで色・値段を見られることを自然に添える",
        ],
        "anti_pattern": "『芋っぽさ卒業』のような抽象印象語から入ること、仕様・成分数を並べること、画面で見えている動作を口で実況すること。",
    },
    {
        "id": "V2_SWITCH_PROOF",
        "code": "V2",
        "name": "既存手段からの乗り換え実証",
        "duration_guide": "18〜25秒（目安 9〜13カット / 1.5〜2.2秒刻み）",
        "best_for": "買い手が既に別の道具・習慣（ハサミ、普通のクレンジング、毎朝のアイロン、サロン通い等）で我慢・妥協している無名〜中堅商材",
        "opening_rule": "0〜2.2秒で『前のやり方の具体的なストレス場面』または『もっと早く変えればよかった』と既存手段を名指しする。",
        "flow_beats": [
            "0.0–2.5s [既存手段の摩擦] 今まで使っていた手段（ハサミ・既存美容液・アイロン等）で手が止まる生々しい1場面",
            "2.5–8.5s [乗り換えの転換] この商材に変えた1動作を手元POVで見せ、前の手段で取れなかった不満がどう消えたかを語る",
            "8.5–15.5s [比較・無言マクロ証明] 質感・断面・密着のアップ（1.5秒声を一拍切って画と物理音だけで納得させる）",
            "15.5–22.0s [行動変化と誘導] 『今は雨の日も下ろせる』『そのまま布団に入れる』など可能になった行動で締め、同じ不満の人へ左下を案内",
        ],
        "anti_pattern": "比較相手を名指しせず『神アイテム』『天才すぎる』と誰にでも言える褒め言葉で済ませること。",
    },
    {
        "id": "V3_FILTER_FORBIDDEN",
        "code": "V3",
        "name": "対人事件・行動ピンポイント選別",
        "duration_guide": "18〜22秒（目安 9〜12カット / 1.5〜2.0秒刻み）",
        "best_for": "刺さる生活場面が明確な商材（香り、乾燥ケア、出先の身だしなみ、充電・デスク・キッチン動線等）",
        "opening_rule": "年代や身体的悩みの二人称名指し（『〜で困っている人』『〜な人これ塗って』）は使わず、『自分が恥をかいた対人事件・日常の焦り場面（会議室で匂いを聞かれた冷や汗、改札前で充電5%）』の一人称告白か、規約OK商材での遊びのある禁止で0〜2秒に当事者をロックする。",
        "flow_beats": [
            "0.0–2.2s [一人称の対人事件・行動場面] 当事者だけが『自分のことだ』と指を止める一人称の失敗場面（または規約OK時の遊びの禁止）",
            "2.2–9.0s [自分目線POV実演] ポケット・洗面台・デスクなど実際の置き場所から取り出し、1動作で使う",
            "9.0–15.0s [五感・他者距離の翻訳] 香りや質感を『近づいた時だけふわっと』など距離と場面で翻訳＋無言接写",
            "15.0–21.0s [余韻と自然な誘導] ありがとう感謝締め、または仕様確認の一言で左下の詳細へつなぐ",
        ],
        "anti_pattern": "『30代のあなたへ』『肌荒れで悩む人へ』『雪降ってる人これ塗って』のような属性・身体的悩みの二人称名指し（媒体審査リスク大）、使う瞬間がない抽象紹介。",
    },
    {
        "id": "V4_SKEPTIC_VERIFICATION",
        "code": "V4",
        "name": "疑い先回り・ガチ検証",
        "duration_guide": "20〜30秒（目安 10〜15カット / 1.5〜2.2秒刻み）",
        "best_for": "見た目が独特な商材、低評価レビューに明確な懸念（しみる？ベタつく？すぐ落ちる？小さい？）がある商材、新興ブランドの初見突破",
        "opening_rule": "売り手の『安心してください』ではなく、買い手が買う前に一番疑う本音（『正直これベタつくと思ってた』『見た目がゾワッとするけど』『本当にしみないか試す』）を0〜2.5秒で代弁する。",
        "flow_beats": [
            "0.0–2.5s [最大の疑いの代弁] 口コミの星1〜2や初見で誰もが疑うポイントを率直に口に出す＋一番怪しく見える接写",
            "2.5–11.0s [同条件ガチ検証] 手の甲・ティッシュ・時間経過・食事後など、疑いを画で確かめられる検証アクションへ即移行",
            "11.0–18.5s [無言の証拠ホールド＋本音リアクション] 結果が見える瞬間は声を止め、確認した事実（完璧すぎない正直な留保も含む）を伝える",
            "18.5–26.0s [判断材料の手渡し] 合う人・合わない条件を正直に添え、左下のレビューや価格を確認させる",
        ],
        "anti_pattern": "悪い口コミを無かったことにして満点評価に捏造すること、検証の画が出るまで8秒以上喋り続けること。",
    },
    {
        "id": "V5_BRAND_PRICE_AUTH",
        "code": "V5",
        "name": "指名×価格衝撃×正規品証明",
        "duration_guide": "15〜20秒（目安 9〜13カット / 1.2〜1.7秒高速刻み）",
        "best_for": "既にSNSや店頭で指名検索されている有名商材で、かつ『確認済みの割引・セット価格・公式認定根拠』が案件事実にある場合のみ（※未確認オファー時は使用禁止）",
        "opening_rule": "0〜2.0秒で『指名商品名＋定価との確認済みギャップ』を実物パッケージ正面とともに直撃する。",
        "flow_beats": [
            "0.0–2.0s [指名×確認済み価格差] 認知度の高いパッケージを0秒提示し、確認済みの価格差・特典を単刀直入に伝える",
            "2.0–7.5s [偽物・訳あり不安の先回り解消] 『安すぎて正規品か心配になるけど、公式ショップ／認定店だから安心』と最大のブレーキを即解除",
            "7.5–13.0s [1カット実物証明] 外箱刻印・テクスチャ1動作だけを短く見せ、余計な機能説明を足さない",
            "13.0–17.5s [確認済み条件での誘導] 確認済みの在庫・セール条件の範囲内で左下のショップ枠へ一直線に誘導",
        ],
        "anti_pattern": "無名商材なのに安さだけを叫ぶこと（指が止まらない）、未確認の割引率や『間もなく終了』『過去最安』を捏造すること、使い方や成分まで欲張って尺を伸ばすこと。",
        "verified_offer_only": True,
    },
]

RISKY_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"消しゴム|消える|治る|治す|完治|再生|若返|抜け毛.*減|乾燥知らずの肌になれる|肌になれる"),
        "効能断定・医薬品的/保証表現（薬機法NG）",
    ),
    (
        re.compile(r"雪降ってる人|毛が生える人|悩んでる人|困ってる人|[0-9]{2}歳のあなた|そこの君|(?:てる|ない|しい)人(?:は)?これ"),
        "身体的悩み・属性の二人称名指し（一人称の体験描写へ変換必須）",
    ),
    (
        re.compile(r"半額|[0-9０-９]{2}[%％]\s*(?:OFF|オフ|off|引き)|特大セール|バグセール|バグsale|最安|間もなく終了|[0-9０-９,，]{3,}\s*円"),
        "価格・割引・期限訴求（確認済みオファー時以外は捏造厳禁）",
    ),
    (re.compile(r"\d{2,3}\s*[%％]の人が|最短\d+日で実感"), "出典未確認のアンケート・期間保証数値（景表法NG）"),
    (re.compile(r"検索しても出てこない|二度と出ない動画"), "根拠なき希少性・限定煽り（媒体規約NG）"),
    (re.compile(r"モテ香水|フェロモン|異性が|彼女いる人は使用禁止"), "異性・挑発訴求（案件規約で許可された商材以外は禁止）"),
]

KNOWN_BRAND_KEYWORDS = (
    "ラッシュアディクト",
    "エレキリフト",
    "エレッキリフト",
    "ウォンジョンヨ",
    "ミルクタッチ",
    "milktouch",
    "tfit",
    "メディキューブ",
    "medicube",
    "ダルバ",
    "アヌア",
    "anua",
    "バイユア",
    "リファ",
    "サロニア",
    "ヨメック",
)

ASR_FIXES: list[tuple[str, str]] = [
    ("沿っても沿ってもすぐに怪我入る", "剃っても剃ってもすぐに毛が生える"),
    ("今バズル巻くってる80新作", "今バズりまくってるYETE新作"),
    ("バグセル", "バグセール"),
    ("経過だと", "定価だと"),
    ("経過で買ってる", "定価で買ってる"),
    ("エスすぎて正気品か", "安すぎて正規品か"),
    ("生路は間もなく", "セールは間もなく"),
    ("タコウカンコンペ", "多幸感ほっぺ"),
    ("ツヤバッタンチーク", "ツヤ爆誕チーク"),
    ("特大生育たー", "特大セールきたー"),
    ("エレッキリフト", "エレキリフト"),
    ("4万2000円をオフクレンジング", "4万2000円オフ！クレンジング"),
    ("主導 鼻毛カッタ", "手動鼻毛カッター"),
]


def normalize_asr_text(text: str) -> str:
    if not text:
        return ""
    out = text
    for wrong, right in ASR_FIXES:
        out = out.replace(wrong, right)
    return out


def clean_ocr_noise(text: str) -> str:
    if not text:
        return ""
    s = text.replace("[テロップOCR]", "").strip()
    parts = [p.strip() for p in re.split(r"\s*/\s*|\n+", s) if p.strip()]
    filtered: list[str] = []
    seen: set[str] = set()
    for p in parts:
        if "個人の感想" in p or "効果を保証" in p or len(p) <= 1:
            continue
        norm = re.sub(r"\s+", "", p.lower())
        if norm in seen:
            continue
        seen.add(norm)
        filtered.append(p)
    return " / ".join(filtered[:8])


def detect_compliance_note(blob: str, existing_caution: str = "") -> str:
    hits: list[str] = []
    for pat, label in RISKY_PATTERNS:
        if pat.search(blob):
            hits.append(label)
    if existing_caution and existing_caution.strip() and existing_caution.strip() != "特になし":
        hits.append(existing_caution.strip())
    if not hits:
        return ""
    uniq = list(dict.fromkeys(hits))
    return "※実物の秒割り・見せ方のみ参照（模倣禁止: " + " / ".join(uniq[:2]) + "）"


def classify_vessel(
    blob: str,
    brand_tier: str,
    features: dict[str, Any],
    duration_sec: float,
) -> str:
    low = blob.lower()
    is_known = brand_tier == "既知・指名商材" or any(k in low for k in KNOWN_BRAND_KEYWORDS)
    has_offer = bool(
        features.get("f_price_offer")
        or re.search(r"半額|[0-9０-９]{2}[%％]\s*(?:off|オフ)|定価|破格|バグセール|バグsale|最安|特大セール", low)
    )
    if is_known and has_offer:
        return "V5_BRAND_PRICE_AUTH"

    if features.get("f_no_voice_music_only") or (
        features.get("f_has_voice") is False and duration_sec and duration_sec <= 22
    ) or re.search(r"day\s*1|1日目|before\s*/\s*day", low):
        return "V0_SILENT_DEMO"

    if re.search(
        r"使用禁止|見ないで|人はこれ|てる人これ|ない人これ|スーツの肩|剃っても剃っても|沿っても沿っても|前髪うねり|迷子さん|そこの君|清潔感がほしい人",
        blob,
    ):
        return "V3_FILTER_FORBIDDEN"

    if re.search(
        r"前は|今まで|ハサミで|クレンジングしても|サロンに行かんで|美容院|アイロンして|何しても良くなら|変えてから|乗り換え",
        blob,
    ):
        return "V2_SWITCH_PROOF"

    if (
        features.get("f_objection_handled")
        or features.get("f_ba_compare")
        or re.search(
            r"しみない|ゾワッと|心配になるけど|ガチ|検証|実験|day\s*1|before|マチアプで|面接落とされた|正直",
            low,
        )
    ):
        return "V4_SKEPTIC_VERIFICATION"

    return "V1_CONCLUSION_SHATTER"


def parse_mirror_timestamp(mirror_path: Path) -> str:
    if mirror_path.exists():
        head = mirror_path.read_text(encoding="utf-8", errors="ignore")[:500]
        m = re.search(r"最終更新:\s*([0-9\-: ]+JST)", head)
        if m:
            return m.group(1).strip()
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S JST")


def load_sqlite_map(sqlite_path: Path) -> dict[str, dict[str, Any]]:
    if not sqlite_path.exists():
        return {}
    conn = sqlite3.connect(str(sqlite_path))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    out: dict[str, dict[str, Any]] = {}
    for row in cur.execute("SELECT * FROM videos"):
        d = dict(row)
        out[str(d["id"])] = d
    conn.close()
    return out


def load_master_map(jsonl_path: Path, fallback_json_path: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if fallback_json_path.exists():
        fb = json.loads(fallback_json_path.read_text(encoding="utf-8"))
        for obj in fb.get("videos", []):
            out[str(obj["id"])] = obj
    if jsonl_path.exists():
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                out[str(obj["id"])] = obj
    return out


def parse_brief_pairs(brief_path: Path, pairs_json_path: Path) -> list[dict[str, Any]]:
    if not pairs_json_path.exists():
        return []
    pairs = json.loads(pairs_json_path.read_text(encoding="utf-8"))
    brief_text = brief_path.read_text(encoding="utf-8") if brief_path.exists() else ""

    sections: dict[int, str] = {}
    for m in re.finditer(r"## ペア(\d+):([\s\S]*?)(?=\n## ペア\d+:|\Z)", brief_text):
        sections[int(m.group(1))] = m.group(2)

    enriched: list[dict[str, Any]] = []
    for p in pairs:
        pno = int(p["pair_no"])
        sec = sections.get(pno, "")
        win_hook = ""
        lose_hook = ""
        diff_note = ""
        wh = re.search(r"勝ち動画[\s\S]*?- フック:\s*(.+)", sec)
        lh = re.search(r"負け/弱動画[\s\S]*?- フック:\s*(.+)", sec)
        dn = re.search(r"- \*\*事前確認の注目差分\*\*:\s*(.+)", sec)
        if wh:
            win_hook = wh.group(1).strip()
        if lh:
            lose_hook = lh.group(1).strip()
        if dn:
            diff_note = dn.group(1).strip()

        enriched.append(
            {
                "pair_no": pno,
                "handle": p["handle"],
                "vpd_ratio": round(float(p["vpd_ratio"]), 1),
                "win": {
                    "id": p["win_id"],
                    "url": f"https://www.tiktok.com/@{p['handle']}/video/{p['win_id']}",
                    "views_per_day": round(float(p["win_vpd"])),
                    "like_rate_pct": p["win_lr"],
                    "traffic": p["win_traffic"],
                    "hook": win_hook,
                },
                "lose": {
                    "id": p["lose_id"],
                    "url": f"https://www.tiktok.com/@{p['handle']}/video/{p['lose_id']}",
                    "views_per_day": round(float(p["lose_vpd"])),
                    "like_rate_pct": p["lose_lr"],
                    "traffic": p["lose_traffic"],
                    "hook": lose_hook,
                },
                "key_diff": diff_note,
            }
        )
    return enriched


def build_live_payload() -> dict[str, Any]:
    videos_path = VAULT_DATA_DIR / "videos.json"
    creators_path = VAULT_DATA_DIR / "creators.json"
    state_path = VAULT_DATA_DIR / "state.json"
    mirror_path = VAULT_DATA_DIR / "latest-mirror.md"
    sqlite_path = VAULT_DATA_DIR / "script_db.sqlite"
    master_jsonl = ANALYSIS_DIR / "master_100.jsonl"
    ab_pairs_json = ANALYSIS_DIR / "astra_ab_pairs.json"
    ab_brief_md = ANALYSIS_DIR / "astra_ab_brief.md"
    script_pairs_path = CONTENT_DATA_DIR / "script_pairs.v1.json"

    if not videos_path.exists():
        raise FileNotFoundError(f"Monid videos.json not found at {videos_path}")

    raw_videos: dict[str, dict[str, Any]] = json.loads(videos_path.read_text(encoding="utf-8"))
    creators: dict[str, Any] = (
        json.loads(creators_path.read_text(encoding="utf-8")) if creators_path.exists() else {}
    )
    state: dict[str, Any] = (
        json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    )
    sqlite_map = load_sqlite_map(sqlite_path)
    master_map = load_master_map(master_jsonl, CONTENT_DATA_DIR / "winning_videos_100.json")
    script_pairs = (
        json.loads(script_pairs_path.read_text(encoding="utf-8"))
        if script_pairs_path.exists()
        else {}
    )

    synced_at = parse_mirror_timestamp(mirror_path)

    vids_1m = [
        v
        for v in raw_videos.values()
        if (v.get("metrics") or {}).get("is_good")
        and (v.get("metrics") or {}).get("period") == "直近1ヶ月"
    ]
    vids_3m = [
        v
        for v in raw_videos.values()
        if (v.get("metrics") or {}).get("is_good")
        and (v.get("metrics") or {}).get("period") in ("直近1ヶ月", "直近2〜3ヶ月")
    ]

    # Merge candidates across videos.json (3m active) + master_100 + sqlite ai_analyzed
    candidate_ids: set[str] = set()
    for v in vids_3m:
        candidate_ids.add(str(v["id"]))
    for vid in master_map:
        candidate_ids.add(vid)
    for vid, srow in sqlite_map.items():
        if srow.get("ai_analyzed") or srow.get("transcript"):
            candidate_ids.add(vid)

    merged_rows: list[dict[str, Any]] = []
    today_date = dt.date(2026, 12, 22)

    for vid in candidate_ids:
        v = raw_videos.get(vid, {})
        s = sqlite_map.get(vid, {})
        m = master_map.get(vid, {})

        handle = (
            ((v.get("author") or {}).get("handle"))
            or m.get("handle")
            or s.get("handle")
            or ""
        ).lstrip("@")
        if not handle or handle in EXCLUDED_HANDLES:
            continue
        if s.get("ai_is_beauty_valid") == 0:
            continue

        views = int(v.get("views") or m.get("views") or s.get("views") or 0)
        likes = int(v.get("likes") or m.get("likes") or s.get("likes") or 0)
        comments = int(v.get("comments") or m.get("comments") or s.get("comments") or 0)
        shares = int(v.get("shares") or m.get("shares") or s.get("shares") or 0)
        if views < 150000:
            continue

        posted_raw = str(v.get("postedAt") or m.get("posted_at") or s.get("posted_at") or "")[:10]
        age_days = float(m.get("age_days") or 0)
        if posted_raw and re.match(r"^\d{4}-\d{2}-\d{2}$", posted_raw):
            try:
                pdate = dt.date.fromisoformat(posted_raw)
                age_days = max(1.0, float((today_date - pdate).days))
            except ValueError:
                age_days = max(1.0, age_days or 14.0)
        else:
            age_days = max(1.0, age_days or 14.0)

        vpd = round(float(s.get("views_per_day") or m.get("views_per_day") or (views / age_days)))
        er_pct = round(
            float(
                ((v.get("metrics") or {}).get("er_pct"))
                or m.get("like_rate_pct")
                or s.get("like_rate_pct")
                or ((likes + comments + shares) / max(1, views) * 100.0)
            ),
            2,
        )
        duration_sec = round(
            float(v.get("durationSeconds") or m.get("duration_sec") or s.get("duration_sec") or 0),
            1,
        )
        category = (
            v.get("category")
            or m.get("category")
            or s.get("category")
            or "美容全般"
        )
        period = (v.get("metrics") or {}).get("period") or (
            "直近1ヶ月" if age_days <= 31 else "直近2〜3ヶ月"
        )

        caption = str(v.get("text") or m.get("caption") or s.get("caption") or "").strip()
        raw_tx = normalize_asr_text(
            str(s.get("transcript") or v.get("transcript") or m.get("auto_sub") or "").strip()
        )
        cleaned_tx = clean_ocr_noise(raw_tx)

        hook_speech = clean_ocr_noise(normalize_asr_text(str(s.get("hook_speech") or "").strip()))
        if hook_speech and re.fullmatch(r"[A-Za-z0-9\s/!！?？.,\-]+", hook_speech):
            hook_speech = ""
        hook_telop = clean_ocr_noise(normalize_asr_text(str(s.get("hook_telop") or "")))
        frame_hook = str(m.get("hook_text") or "").strip()

        # Primary hook line shown in catalog & Muse feed
        primary_hook = (
            hook_speech
            or frame_hook
            or hook_telop
            or (cleaned_tx[:90] if cleaned_tx else "")
            or (caption.split("\n")[0][:85] if caption else "")
        )
        hook_source = (
            "音声文字起こし"
            if hook_speech
            else "0.1秒実視聴観察"
            if frame_hook
            else "画面テロップOCR"
            if hook_telop
            else "音声/OCR抜粋"
            if cleaned_tx
            else "投稿キャプション"
        )

        features = {
            k: m.get(k)
            for k in (
                "f_has_voice",
                "f_closeup_hook",
                "f_problem_visual",
                "f_ba_compare",
                "f_demo_usage",
                "f_dialogue_or_story",
                "f_price_offer",
                "f_objection_handled",
                "f_visual_cta",
            )
            if k in m
        }
        if not features and m.get("features"):
            features = m["features"]

        brand_tier = str(m.get("brand_tier") or "")
        if not brand_tier:
            low_all = (caption + " " + primary_hook + " " + str(s.get("ai_product_name") or "")).lower()
            brand_tier = (
                "既知・指名商材"
                if any(k in low_all for k in KNOWN_BRAND_KEYWORDS)
                else "無名・新興商材"
            )

        traffic_class = str(
            m.get("traffic_class")
            or s.get("ai_traffic_verdict")
            or s.get("traffic_signal")
            or ("Shop明記" if str(v.get("shop_confidence", "")).startswith("A") else "Shop実績垢")
        )

        blob = " ".join(
            [
                primary_hook,
                cleaned_tx,
                caption,
                str(s.get("ai_hook_mechanism") or ""),
                str(s.get("ai_why_it_worked") or ""),
                str(m.get("observation") or ""),
            ]
        )
        vessel_id = classify_vessel(blob, brand_tier, features, duration_sec)
        compliance_note = detect_compliance_note(blob, str(s.get("ai_compliance_caution") or ""))

        blueprint = (
            str(s.get("ai_reusable_blueprint") or "").strip()
            or str(m.get("hypothesis") or "").strip()
        )
        why_worked = (
            str(s.get("ai_why_it_worked") or "").strip()
            or str(m.get("observation") or "").strip()
        )
        objection_note = str(s.get("ai_objection_handling") or "").strip()
        product_guess = str(s.get("ai_product_name") or "").strip()

        shot_med_sec = m.get("shot_med_sec") or s.get("avg_cut_sec")
        if shot_med_sec is not None:
            try:
                shot_med_sec = round(float(shot_med_sec), 2)
            except (TypeError, ValueError):
                shot_med_sec = None

        prod_timing = str(m.get("prod_timing") or "").strip()

        # Priority score so videos with real spoken hooks / frame observations / recent 30d spikes surface well
        richness_bonus = (
            (1.35 if (hook_speech or frame_hook) else 1.0)
            * (1.25 if blueprint else 1.0)
            * (1.2 if period == "直近1ヶ月" else 1.0)
        )

        merged_rows.append(
            {
                "id": vid,
                "url": v.get("url") or m.get("url") or s.get("url") or f"https://www.tiktok.com/@{handle}/video/{vid}",
                "handle": handle,
                "posted_at": posted_raw,
                "period": period,
                "category": category,
                "vessel_id": vessel_id,
                "brand_tier": brand_tier,
                "traffic_class": traffic_class,
                "product_hint": product_guess,
                "views": views,
                "views_per_day": vpd,
                "likes": likes,
                "er_pct": er_pct,
                "duration_sec": duration_sec if duration_sec > 0 else None,
                "shot_med_sec": shot_med_sec,
                "prod_timing": prod_timing,
                "hook_text": primary_hook,
                "hook_source": hook_source,
                "transcript_excerpt": cleaned_tx[:240] if cleaned_tx else "",
                "caption_excerpt": caption.replace("\n", " ")[:140],
                "why_it_worked": why_worked[:260] if why_worked else "",
                "objection_handling": objection_note[:200] if objection_note else "",
                "reusable_blueprint": blueprint[:260] if blueprint else "",
                "compliance_note": compliance_note,
                "_rank_key": vpd * richness_bonus,
            }
        )

    merged_rows.sort(key=lambda r: -r["_rank_key"])

    # Ensure balanced coverage across all 5 vessels (at least 16 per vessel if available) + top overall up to 120
    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    for vessel in VESSELS:
        vid_key = vessel["id"]
        v_matches = [r for r in merged_rows if r["vessel_id"] == vid_key]
        for r in v_matches[:18]:
            if r["id"] not in selected_ids:
                selected_ids.add(r["id"])
                selected.append(r)

    for r in merged_rows:
        if len(selected) >= 120:
            break
        if r["id"] not in selected_ids:
            selected_ids.add(r["id"])
            selected.append(r)

    selected.sort(key=lambda r: (-r["views_per_day"], -r["views"]))
    for r in selected:
        r.pop("_rank_key", None)

    vessel_counts = {
        v["id"]: sum(1 for r in selected if r["vessel_id"] == v["id"]) for v in VESSELS
    }

    tx_total = sum(
        1
        for vid in {str(x["id"]) for x in vids_3m}
        if (raw_videos.get(vid, {}).get("transcript"))
        or (sqlite_map.get(vid, {}).get("transcript"))
        or (vid in master_map)
    )

    payload: dict[str, Any] = {
        "schema": "tiktok_shop_ai_os.winning_hooks_live.v1",
        "version": "8.0.0",
        "synced_at": synced_at,
        "source_provenance": {
            "monid_daily_collector": "~/VaultData/tiktok-shop-beauty-daily/videos.json",
            "monid_spreadsheet_url": state.get("spreadsheet_url")
            or "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/edit",
            "frame_level_watched_analysis": "outputs/2026-12-17_tiktok100_analysis/master_100.jsonl (0.1s実視聴252本)",
            "natural_ab_pairs": "outputs/2026-12-17_tiktok100_analysis/astra_ab_pairs.json (同一アカウント天然A/B 10組)",
        },
        "stats": {
            "total_collected_videos": len(raw_videos),
            "active_30d_winners": len(vids_1m),
            "active_90d_winners": len(vids_3m),
            "watched_frame_analyzed": 252,
            "transcribed_or_observed_in_pool": tx_total,
            "monitored_creators": len(creators),
            "curated_catalog_count": len(selected),
            "monid_daily_calls_used": (state.get("quota") or {}).get("daily_calls", 0),
            "vessel_distribution": vessel_counts,
        },
        "vessels": VESSELS,
        "controlled_script_pairs": script_pairs.get("pairs", []),
        "spoken_exemplars": script_pairs.get("exemplars", []),
        "same_account_ab_pairs": parse_brief_pairs(ab_brief_md, ab_pairs_json),
        "do_not_copy": script_pairs.get("do_not_copy", []),
        "entries": selected,
    }
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Monid winning DB to content/data/winning_hooks_live.v1.json")
    parser.add_argument("--out", type=Path, default=OUTPUT_JSON_PATH, help="Output JSON path")
    parser.add_argument(
        "--if-source-exists",
        action="store_true",
        help="Exit 0 quietly without overwriting if ~/VaultData source does not exist (e.g. GitHub Actions CI)",
    )
    args = parser.parse_args()

    if not (VAULT_DATA_DIR / "videos.json").exists():
        if args.if_source_exists and args.out.exists():
            print(f"[sync_winning_db] Local VaultData absent; keeping existing {args.out}")
            return 0
        raise SystemExit(f"[sync_winning_db] Missing {VAULT_DATA_DIR / 'videos.json'}")

    payload = build_live_payload()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    st = payload["stats"]
    print(
        f"[sync_winning_db] Wrote {args.out} "
        f"(synced_at={payload['synced_at']}, total={st['total_collected_videos']}, "
        f"30d={st['active_30d_winners']}, 90d={st['active_90d_winners']}, "
        f"catalog={st['curated_catalog_count']}, vessels={st['vessel_distribution']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
