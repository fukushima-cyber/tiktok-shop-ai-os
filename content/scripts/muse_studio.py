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
        re.compile(r"[0-9]{2}歳のあなたへ|肌が汚いあなた|デブ|ハゲ"),
        "媒体審査制限リスク（個人属性の決めつけ・劣等感喚起）",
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
    audio_label = (
        "A: Muse肉声入り（自然な日本語口語＋生活音Foley・BGMなし）"
        if args.audio == "muse_voice"
        else "B: 生活音Foleyのみ＋TikTokテキスト読み上げ原稿＆息継ぎ改行テロップカンペ"
    )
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
        f"{base}/llms.txt と {base}/data/vessels_and_prompts.v1.json と "
        f"{base}/data/winning_hooks_live.v1.json と {base}/muse/SCRIPT_HANDBOOK.md を読み、"
        f"添付した商品の実物写真を大文字 @Image1 として固定して TikTok Shop 用の売れる動画を作ってください。\n\n"
        f"・売りたい商品：{args.product}\n"
        f"・確認済みの価格／特典：{offer_line}\n"
        f"・出演スタイル：{persona_label}\n"
        f"・音声スタイル：{audio_label}\n"
        f"{vessel_hint}{benchmark_hint}\n"
        f"【実行手順】\n"
        f"1. 通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSから要約前の生口コミ20件（★4〜5＋★1〜2の不満）を集め、"
        f"「①前の手段の不満（比較相手）」「②買う前の最大の疑い」「③使った瞬間の身体感覚・他人の反応」を抽出してください"
        f"（生口コミが5件未満の新商品は捏造せず、レビュー雑コピペ追加か既存品乗り換え実証型V2かの2択を確認してください）。\n"
        f"2. 3文固定枠や動作実況を排し、実測5つの器から切り口が全く違う3案を提示してください（外枠4点ロックのみ厳守）。\n"
        f"3. 一番刺さる推奨1案について、STEP 1（KF1は @Image1 のみ、KF2以降は @Image1＋生成済みKF1＝@Image2 参照の Muse Image 2 基準画像）と、"
        f"STEP 2（全クリップ共通で @Image2＝KF1 を固定保持し、Clip 2以降はKF2/KF3を @Image3 追加添付しながら、1.5〜2秒刻みで自撮り/鏡→自分目線POV→1.5秒無言の超接写マクロFoley→生活動線と左下誘導を切り替える Muse Video 2 プロンプト一式）を出力してください。"
    )
    print(text)
    return 0


def diagnose_48h(
    views: int,
    likes: int,
    saves: int,
    orders: int,
    retention_2s: float | None,
    channel: str,
    gmv_roi: str,
) -> tuple[str, str, str]:
    if channel == "ad":
        if orders >= 1 and gmv_roi == "ok":
            return (
                "WINNER_SCALE_3",
                "GMV勝ちCR確定（注文発生＋ROI適合）",
                "中盤の実証〜左下誘導（Clip 2以降）とKF1は完全固定し、広告摩耗を防ぐ『別角度の冒頭2秒フック3本（Clip 1のみ）』を横展開出力する。",
            )
        if views >= 1000 and orders == 0:
            return (
                "PROOF_CTA_SWAP",
                "広告冒頭は通過しているが、実証の納得または購入直前の疑い解消が不足",
                "冒頭0〜2.5秒（Clip 1前半）は固定し、中盤の『比較相手との差を見せる無言マクロ証明〜最大の疑い回答＆左下誘導（Clip 2以降）』だけ差し替える。",
            )
        return (
            "HOOK_SWAP_3",
            "広告冒頭2秒のスクロール停止力または採算未達",
            "中盤の実証〜誘導は固定し、別々の器を使った『冒頭0〜2.5秒フック3案（Clip 1のみ）』を差し替えテストする。",
        )

    if views < 200 and orders == 0:
        return (
            "HOLD_OBSERVE",
            "母数不足（有機再生200未満・初期配信中）",
            "台本を早合点で捨てず48h経過まで観察継続。ショップリンク紐付けと投稿時間帯だけ確認する。",
        )

    like_rate = (likes / max(1, views)) * 100.0
    save_rate = (saves / max(1, views)) * 100.0
    good_engagement = like_rate >= 0.5 or save_rate >= 0.15
    weak_hook = views < 1000 or (retention_2s is not None and retention_2s < 35.0)

    if not weak_hook and orders >= 1:
        return (
            "WINNER_SCALE_3",
            "有機勝ち構造確定（再生1,000以上＋注文発生）",
            "中盤の実証〜左下誘導を勝ち骨格として完全ロックし、同じ中盤へ接続する『別角度の冒頭2秒フック3案』を横展開する。",
        )
    if weak_hook and good_engagement:
        return (
            "HOOK_SWAP_3",
            "中身は刺さっているが冒頭0〜2秒で止まっていない（フック不足）",
            "中盤〜左下誘導（Clip 2以降）は1秒も触らず、別々の器（結論ぶち抜き／禁止・選別／最大の疑い代弁）で『冒頭0〜2.5秒フック3案＋Clip 1プロンプト』だけ差し替える。",
        )
    if not weak_hook and orders == 0:
        return (
            "PROOF_CTA_SWAP",
            "冒頭は突破したが、中盤の視覚証明または購入前の疑い解消で離脱（実証〜誘導不足）",
            "当たった冒頭0〜2.5秒は完全固定し、『比較相手との差を見せる1.5秒無言マクロ証明〜買う前の最大の疑い解消＆左下誘導（Clip 2以降）』だけ差し替える。",
        )
    return (
        "VESSEL_PIVOT",
        "器×比較需要のミスマッチ（再生・反応・注文すべて未達）",
        "今回の器を撤退とし、生口コミ20件の『まだ試していない別の不満/疑い軸 × 別の器』で新3案へ切り替える。",
    )


def cmd_pdca(args: argparse.Namespace) -> int:
    code, diag, prescription = diagnose_48h(
        views=args.views,
        likes=args.likes,
        saves=args.saves,
        orders=args.orders,
        retention_2s=args.retention_2s,
        channel=args.channel,
        gmv_roi=args.gmv_roi,
    )
    base = args.base_url.rstrip("/")
    ret_str = f"{args.retention_2s}%" if args.retention_2s is not None else "未計測"
    print(f"判定コード: {code}")
    print(f"診断: {diag}")
    print(f"処方箋: {prescription}\n")
    print("--- Muse 貼り付け用 1変数PDCAプロンプト ---")
    print(
        f"{base}/llms.txt と {base}/data/vessels_and_prompts.v1.json の「STEP D：投稿48時間後の1変数PDCA」に従い、"
        f"全体を作り直さず【{code}：{diag}】の1変数差し替えだけを出力してください。\n"
        f"・対象商品：{args.product}\n"
        f"・48h実測：再生 {args.views:,}回 ／ 2秒維持率 {ret_str} ／ いいね {args.likes}件 ／ 保存 {args.saves}件 ／ 注文 {args.orders}件（{args.channel}）\n"
        f"・前回の台本／構成：{args.prev_script or '（ここに前回の台本を貼り付け）'}\n"
        f"・指示：{prescription}（基準画像KF1および固定パートはそのまま維持してください）"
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
    p_hooks.add_argument("--vessel", help="Filter by vessel code (V1..V5)")
    p_hooks.add_argument("--category", help="Filter by category substring")
    p_hooks.add_argument("--query", help="Keyword search")
    p_hooks.add_argument("--limit", type=int, default=10)

    p_prompt = sub.add_parser("prompt", help="Generate ready-to-paste Muse v8 prompt")
    p_prompt.add_argument("--product", required=True, help="Product name or URL")
    p_prompt.add_argument("--offer", default="", help="Verified price/discount/offer if any")
    p_prompt.add_argument("--audio", choices=["muse_voice", "foley_tiktok_tts"], default="muse_voice")
    p_prompt.add_argument("--persona", choices=["face_lock", "faceless_pov"], default="face_lock")
    p_prompt.add_argument("--vessel", default="", help="Optional preferred vessel (V1..V5)")
    p_prompt.add_argument("--ref-video", default="", help="Optional winning video URL/hook reference")
    p_prompt.add_argument("--base-url", default=DEFAULT_BASE_URL)

    p_pdca = sub.add_parser("pdca", help="Run 48h 1-variable PDCA diagnosis and emit Muse prompt")
    p_pdca.add_argument("--product", required=True)
    p_pdca.add_argument("--views", type=int, required=True)
    p_pdca.add_argument("--likes", type=int, default=0)
    p_pdca.add_argument("--saves", type=int, default=0)
    p_pdca.add_argument("--orders", type=int, default=0)
    p_pdca.add_argument("--retention-2s", type=float, default=None)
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
