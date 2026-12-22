#!/usr/bin/env python3
"""
TikTok Shop × Meta Muse 2 OS v8.0 CLI (`muse_studio.py`)

Clean v8 CLI replacing the legacy 14,220-line regex word-censorship engine.
Provides:
  1. `sync`   — Sync live Monid winning videos + 0.1s watched analysis into winning_hooks_live.v1.json
  2. `hooks`  — Query live winning hooks by vessel (V1..V5), category, or keyword
  3. `prompt` — Build ready-to-paste Meta Muse v8 prompts (Space / Quick Chat / Vessel-anchored)
  4. `pdca`   — Diagnose 48h post metrics and emit 1-variable surgical swap prompt (never full rewrite)
  5. `audit`  — Outer 4-Point Hard Guard ONLY (unverified offer/stats, Yakujiho/Keihyoho/platform bans,
                case banned terms). Zero regex word-whitelisting, zero 3-sentence/38-char format lock.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DIR = REPO_ROOT / "content"
DATA_DIR = CONTENT_DIR / "data"
LIVE_HOOKS_PATH = DATA_DIR / "winning_hooks_live.v1.json"
VESSELS_PATH = DATA_DIR / "vessels_and_prompts.v1.json"
CASES_PATH = DATA_DIR / "cases_db.v1.json"
SYNC_SCRIPT = CONTENT_DIR / "scripts" / "sync_winning_db.py"

DEFAULT_BASE_URL = "https://fukushima-cyber.github.io/tiktok-shop-ai-os"

# Outer Lock #1: Unverified price / discount / deadline / ranking claims (checked only when offer is NOT verified)
UNVERIFIED_OFFER_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"[0-9０-９,，]+\s*円"), "未確認の価格数値（価格が確認済みの場合は --offer-verified を指定）"),
    (re.compile(r"[0-9０-９]+\s*[%％]\s*(?:OFF|オフ|引き)|半額"), "未確認の割引率・半額表現"),
    (re.compile(r"今日まで|本日まで|残り[0-9０-９]+|間もなく終了|[0-9０-９]+日まで"), "未確認のセール終了期限"),
    (re.compile(r"累計[0-9０-９]+万|No\.?\s*1|第1位|ランキング1位"), "未確認の販売実績・No.1表記"),
]

# Outer Lock #2: Yakujiho / Keihyoho / Platform policy hard bans (always checked)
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
        "媒体審査制限リスク（個人属性・悩みの名指し決めつけ・劣等感喚起）",
    ),
]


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
        entries = [
            e for e in entries if e["vessel_id"].upper().startswith(v_up)
        ]
    if args.category:
        entries = [e for e in entries if args.category in e.get("category", "")]
    if args.query:
        q = args.query.lower()
        entries = [
            e
            for e in entries
            if q in (e.get("hook_text", "") + " " + e.get("caption_excerpt", "") + " " + e.get("product_hint", "")).lower()
        ]

    print(
        f"# Monid 勝ち動画フィード (synced: {data.get('synced_at')} / hit: {len(entries)}本)"
    )
    for e in entries[: args.limit]:
        v_code = e["vessel_id"].split("_")[0]
        dur = f"{e['duration_sec']}s" if e.get("duration_sec") else "-"
        print(
            f"- [{v_code}] @{e['handle']} ({e['views_per_day']:,}/日 | {e['views']:,}再生 | {dur} | {e['category']})"
        )
        print(f"  フック({e['hook_source']}): {e['hook_text']}")
        if e.get("reusable_blueprint"):
            print(f"  骨格: {e['reusable_blueprint']}")
        if e.get("compliance_note"):
            print(f"  注意: {e['compliance_note']}")
        print(f"  URL: {e['url']}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    base = args.base_url.rstrip("/")
    audio_map = {
        "muse_voice": "A: Muse肉声入り（自然な日本語口語＋生活音Foley・BGMなし）",
        "foley_tiktok_tts": "B: 生活音Foleyのみ＋TikTokテキスト読み上げ原稿＆息継ぎ改行テロップカンペ",
        "silent_beat_v0": "C: 無発話ビート物理デモ（器V0・声ゼロ＋接触Foley音のみ＋息継ぎテロップ＆ありがとう感謝締め）",
    }
    audio_label = audio_map.get(args.audio, audio_map["muse_voice"])
    persona_label = (
        "同一人物ロック（KF1で顔・髪・部屋着・生活空間を固定して全カット @Image2 継承）"
        if args.persona == "face_lock"
        else "顔なし袖口・手元POVロック（KF1で同一袖口・手元・部屋卓上を固定して全カット @Image2 継承）"
    )
    offer_line = args.offer if args.offer else "未確認（価格数字や割引率・期限は捏造せず左下のリンク案内のみ）"
    vessel_hint = (
        f"・優先して試したい器：{args.vessel}（他2案は別の器で対比）\n" if args.vessel else ""
    )
    benchmark_hint = (
        f"・構造を参考にする実測勝ち動画：{args.ref_video}（※秒割りと見せ方のみ参照し、商材の中身は今回の生口コミ100%で組む）\n"
        if args.ref_video
        else ""
    )

    text = (
        f"{base}/llms.txt を最後まで読み、"
        f"添付した商品の実物写真を大文字 @Image1 として固定して TikTok Shop 用の売れる動画を制作してください。\n\n"
        f"・売りたい商品：{args.product}\n"
        f"・確認済みの価格／特典：{offer_line}\n"
        f"・出演スタイル：{persona_label}\n"
        f"・音声スタイル：{audio_label}\n"
        f"{vessel_hint}{benchmark_hint}\n"
        f"【厳守手順】\n"
        f"1. 通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSから要約前の生口コミ20件（★4〜5＋★1〜2の不満）を集め、"
        f"「①前の手段での失敗（比較相手）」「②買う前の最大の疑い」「③使った瞬間の身体感覚」を抽出してください"
        f"（生口コミが5件未満の新商品は捏造せず、雑コピペ追加か既存品乗り換え物理デモかの2択を確認してください）。\n"
        f"2. 内部で10案発散した上で、「機能の機械的裏返し」「1本にメリット2個以上の詰め込み」「動作実況」の70点案を7本処刑し、実測6つの器（V0〜V5）から生き残った異角度の3案を提示してください。\n"
        f"3. 推奨1案についてプロンプト文字列だけで終わらせず、Muse Image 2（KF1〜KF3）と Muse Video 2（全クリップで @Image2＝KF1 固定保持・KF2/KF3は @Image3 以降に追加添付［単一生成時は @Image3＝KF2・@Image4＝KF3］・1.5〜2秒刻みマルチアングル・1.5秒無言マクロ証明ピーク入り）を直接生成し、最後に公開サイトの完成動画フィニッシャー用の「仕上げテロップ＆#PRキャプションJSON」を出力してください。"
    )
    print(text)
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
    """Diagnose 48h TikTok Shop bottlenecks WITHOUT using like-rate 0.5% (winning Shop videos have 0.08-0.43% ER)."""
    if channel == "ad":
        if orders >= 1 and gmv_roi == "ok":
            return (
                "WINNER_SCALE_3",
                "GMV勝ちCR確定（注文発生＋ROI適合）",
                "中盤〜終盤とKF1（@Image2）は完全固定し、広告摩耗を防ぐ『別角度の冒頭2秒フック3本（Clip 1のみ）』を横展開生成する。",
            )
        if product_ctr is not None and product_ctr >= 1.5 and orders == 0:
            return (
                "PAGE_MISMATCH_STOP",
                "商品リンクCTRは良好だが注文0（飛び先商品ページの価格・送料・レビューとの期待ズレ）",
                "動画は作り直さない。キャプションでの価格帯事前明示または商品ページ側の条件点検を行う。",
            )
        if views >= 1000 and (product_ctr is not None and product_ctr < 1.0) and cliff_sec is None:
            return (
                "CLOSING_SWAP",
                "視聴されているが商品リンクCTRが低い（ラスト3秒の誘導・購入理由不足）",
                "冒頭〜中盤は固定し、ラスト3秒だけを『ありがとう[商品名]（感謝締め）＋左下矢印』または『公式ショップで買う理由』へ差し替える。",
            )
        if cliff_sec is not None and cliff_sec >= 3.0:
            return (
                "MID_CLIFF_SWAP",
                f"中盤 {cliff_sec:.1f}秒付近での離脱崖",
                f"冒頭と終盤は固定し、{cliff_sec:.1f}秒付近のクリップだけを説明抜きの『1.5秒無言超接写物理デモ』へ差し替える。",
            )
        return (
            "HOOK_SWAP_3",
            "広告冒頭2秒のスクロール停止力不足",
            "中盤の物理デモ〜誘導は固定し、別々の器を使った『冒頭0〜2.5秒フック3案（Clip 1のみ）』を差し替え生成する。",
        )

    if views < 200 and orders == 0:
        return (
            "HOLD_OBSERVE",
            "母数不足（有機再生200未満・初期配信中）",
            "早合点で切り口を捨てず48h経過まで観察継続。ショップリンク紐付けと投稿時間帯のみ確認する。",
        )

    weak_hook = views < 1000 or (retention_2s is not None and retention_2s < 35.0)
    if not weak_hook and orders >= 1:
        return (
            "WINNER_SCALE_3",
            "有機勝ち構造確定（再生1,000以上＋注文発生）",
            "中盤〜終盤を勝ち骨格として完全ロックし、同じ中盤へ接続する『別角度の冒頭2秒フック3案』を横展開生成する。",
        )
    if weak_hook:
        return (
            "HOOK_SWAP_3",
            "冒頭0〜2秒のスクロール停止負け（中盤の物理デモまで届いていない）",
            "中盤〜終盤（Clip 2以降）とKF1は一切触らず、別々の器（人間事件フック／過酷テスト結論／無発話ショック）で『冒頭0〜2.5秒（Clip 1）3案』だけ差し替える。",
        )
    if product_ctr is not None and product_ctr >= 1.5 and orders == 0:
        return (
            "PAGE_MISMATCH_STOP",
            "動画から商品リンクは押されている（CTR良好）が注文0（商品ページ側の価格・レビュー負け）",
            "動画は成功しているため作り直さない。キャプションで価格帯を事前明示するか商品ページ側を見直す。",
        )
    if cliff_sec is not None and cliff_sec >= 3.0:
        return (
            "MID_CLIFF_SWAP",
            f"中盤 {cliff_sec:.1f}秒付近での維持率急落",
            f"当たった冒頭0〜2.5秒は完全固定し、{cliff_sec:.1f}秒付近のカットだけを『1.5秒無言の超接写物理デモ』へ差し替える。",
        )
    return (
        "CLOSING_SWAP",
        "冒頭は突破したが商品リンククリック〜注文に至っていない（実証ピークまたはラスト3秒の誘導不足）",
        "当たった冒頭0〜2.5秒は完全固定し、中盤の『1.5秒無言物理マクロ』とラスト3秒の『ありがとう[商品名]（感謝締め）＋左下矢印』だけ差し替える。",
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
        f"{base}/llms.txt の「STEP D：投稿48時間後のスクショ2枚貼り 1変数PDCA」に従い、"
        f"いいね率に惑わされず全体を作り直さずに【{code}：{diag}】の1変数差し替えだけを実行・生成してください。\n"
        f"・対象商品：{args.product}\n"
        f"・48h実測：再生 {args.views:,}回 ／ 2秒維持率 {ret_str} ／ 離脱崖 {cliff_str} ／ 商品リンクCTR {ctr_str} ／ 注文 {args.orders}件（{args.channel}）\n"
        f"・前回の台本／仕上げJSON：{args.prev_script or '（ここに前回の台本またはJSONを貼り付け）'}\n"
        f"・指示：{prescription}（基準画像KF1＝@Image2 および当たっている固定パートは変えずに再利用してください）"
    )
    return 0


def cmd_audit(args: argparse.Namespace) -> int:
    text = args.text
    violations: list[str] = []

    if not args.offer_verified:
        for pat, msg in UNVERIFIED_OFFER_PATTERNS:
            m = pat.search(text)
            if m:
                violations.append(f"[Lock1:未確認オファー/実績] '{m.group(0)}' — {msg}")

    for pat, msg in HARD_LEGAL_PATTERNS:
        m = pat.search(text)
        if m:
            violations.append(f"[Lock2:法務/媒体規約NG] '{m.group(0)}' — {msg}")

    if args.case_id and CASES_PATH.exists():
        cases = load_json(CASES_PATH).get("cases", [])
        case = next((c for c in cases if c.get("case_id") == args.case_id), None)
        if case:
            for term in (case.get("ng_boundaries") or {}).get("banned_terms", []):
                if term and term in text:
                    violations.append(f"[Lock2:案件禁止語({args.case_id})] '{term}' が含まれています")

    result = {
        "status": "PASS" if not violations else "BLOCKED_OUTER_LOCK",
        "checked_locks": [
            "Lock1: 未確認オファー・実績",
            "Lock2: 薬機法・景表法・媒体規約・案件NG語",
            "Lock3/4: 物理仕様・口コミ整合はMuseリサーチドシエと照合（文字単位の言い換え検閲は廃止済み）",
        ],
        "violations": violations,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not violations else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop × Meta Muse 2 OS v8.0 CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sync", help="Sync live Monid winning DB into content/data/winning_hooks_live.v1.json")

    p_hooks = sub.add_parser("hooks", help="Query live Monid winning hooks")
    p_hooks.add_argument("--vessel", help="Filter by vessel code (V0..V5)")
    p_hooks.add_argument("--category", help="Filter by category substring")
    p_hooks.add_argument("--query", help="Keyword search")
    p_hooks.add_argument("--limit", type=int, default=10)

    p_prompt = sub.add_parser("prompt", help="Generate ready-to-paste Muse v8 prompt")
    p_prompt.add_argument("--product", required=True, help="Product name or URL")
    p_prompt.add_argument("--offer", default="", help="Verified price/discount/offer if any")
    p_prompt.add_argument("--audio", choices=["muse_voice", "foley_tiktok_tts", "silent_beat_v0"], default="muse_voice")
    p_prompt.add_argument("--persona", choices=["face_lock", "faceless_pov"], default="face_lock")
    p_prompt.add_argument("--vessel", default="", help="Optional preferred vessel (V0..V5)")
    p_prompt.add_argument("--ref-video", default="", help="Optional winning video URL/hook reference")
    p_prompt.add_argument("--base-url", default=DEFAULT_BASE_URL)

    p_pdca = sub.add_parser("pdca", help="Run 48h 1-variable PDCA diagnosis (retention + Shop CTR/orders)")
    p_pdca.add_argument("--product", required=True)
    p_pdca.add_argument("--views", type=int, required=True)
    p_pdca.add_argument("--likes", type=int, default=0, help="Kept for CLI backward compatibility (not used as failure gate)")
    p_pdca.add_argument("--saves", type=int, default=0, help="Kept for CLI backward compatibility")
    p_pdca.add_argument("--orders", type=int, default=0)
    p_pdca.add_argument("--retention-2s", type=float, default=None)
    p_pdca.add_argument("--cliff-sec", type=float, default=None, help="Drop-off cliff second on retention graph")
    p_pdca.add_argument("--product-ctr", type=float, default=None, help="TikTok Shop product card CTR %")
    p_pdca.add_argument("--channel", choices=["organic", "ad"], default="organic")
    p_pdca.add_argument("--gmv-roi", choices=["ok", "ng", "unknown"], default="unknown")
    p_pdca.add_argument("--prev-script", default="")
    p_pdca.add_argument("--base-url", default=DEFAULT_BASE_URL)

    p_audit = sub.add_parser("audit", help="Run Outer 4-Point Hard Guard check (no inner word-censorship)")
    p_audit.add_argument("--text", required=True)
    p_audit.add_argument("--case-id", default="")
    p_audit.add_argument("--offer-verified", action="store_true")

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    dispatch = {
        "sync": cmd_sync,
        "hooks": cmd_hooks,
        "prompt": cmd_prompt,
        "pdca": cmd_pdca,
        "audit": cmd_audit,
    }
    return dispatch[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
