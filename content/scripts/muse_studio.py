#!/usr/bin/env python3
"""
TikTok Shop × Meta Muse 2 OS v9.0 CLI (`muse_studio.py`)

Provides:
  1. `sync`   — Sync selected Monid winning videos (dropping ones that match listed risk terms) into winning_hooks_live.v1.json
  2. `hooks`  — Query clean live winning hooks by Fukushima's 4 Clean Formats (T1..T4), category, or keyword
  3. `prompt` — Build ready-to-paste Meta Muse v9 prompts (Space / Quick Chat / Clean Format-anchored)
  4. `pdca`   — Diagnose 48h post metrics via MOL->Plot->MOA hypothesis cycle and emit 1-variable surgical swap prompt
  5. `audit`  — Listed-term match ONLY (unverified offer/stats, Yakujiho/Keihyoho/platform/callout terms, case banned terms).
                 No match does not mean the script is legally safe; a person still has to review it.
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
CASES_PATH = DATA_DIR / "cases_db.v1.json"
SYNC_SCRIPT = CONTENT_DIR / "scripts" / "sync_winning_db.py"

DEFAULT_BASE_URL = "https://fukushima-cyber.github.io/tiktok-shop-ai-os"

UNVERIFIED_OFFER_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"[0-9０-９,，]+\s*円"), "未確認の価格数値（価格が確認済みの場合は --offer-verified を指定）"),
    (re.compile(r"[0-9０-９]+\s*[%％]\s*(?:OFF|オフ|引き)|半額"), "未確認の割引率・半額表現"),
    (re.compile(r"今日まで|本日まで|残り[0-9０-９]+|間もなく終了|[0-9０-９]+日まで"), "未確認のセール終了期限"),
    (re.compile(r"累計[0-9０-９]+万|No\.?\s*1|第1位|ランキング1位"), "未確認の販売実績・No.1表記"),
]

HARD_LEGAL_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"治る|治す|完治|消える|毛穴消しゴム|シミが消|ニキビが治|肌荒れが治|若返る|体臭が消|加齢臭が消|痩せる"),
        "薬機法・効能断定リスク（治療・消失・身体変化の断定）",
    ),
    (
        re.compile(r"(?:シワ|しわ|小じわ|小ジワ)[^。！？\n]{0,6}(?:改善|消え)"),
        "薬機法・効能断定リスク（シワ改善は、その効能で承認された医薬部外品以外では言えない）",
    ),
    (
        re.compile(
            r"(?:アトピー|アレルギー|湿疹|皮膚炎|乾癬|じんましん|蕁麻疹|水虫|花粉症|ニキビ|にきび|不眠症|うつ病|糖尿病|高血圧|癌)"
            r"[^。！？\n]{0,8}(?:効く|効いた|効い|効果|改善|良くな|よくな|治)"
        ),
        "薬機法・効能断定リスク（病名・症状への効果）",
    ),
    (
        re.compile(r"発毛|(?:髪|まつ毛|まつげ|眉毛)[^。！？\n]{0,8}(?:生え(?!際|ぎわ)|はえて)"),
        "薬機法・効能断定リスク（発毛・毛が生える表現）",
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

    print(f"# クリーンMonid勝ち動画フィード (synced: {data.get('synced_at')} / hit: {len(entries)}本 / 登録語句に一致した動画は除外・適法性は未確認)")
    for e in entries[: args.limit]:
        v_code = e["vessel_id"].split("_")[0]
        dur = f"{e['duration_sec']}s" if e.get("duration_sec") else "-"
        print(f"- [{v_code}] @{e['handle']} ({e['views_per_day']:,}/日 | {e['views']:,}再生 | {dur} | {e['category']})")
        print(f"  フック({e['hook_source']}): {e['hook_text']}")
        if e.get("reusable_blueprint"):
            print(f"  骨格: {e['reusable_blueprint']}")
        print(f"  URL: {e['url']}")
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    base = args.base_url.rstrip("/")
    audio_map = {
        "auto_best": "商材に合う方式をMuseに選ばせる（視覚変化が強い商材では『型T4：無発話・物理デモ＆ありがとう感謝締め』を3案に含める）",
        "muse_voice": "モードA：Muse肉声入り（標準引用符 \"...\" でリップシンク発話＋生活音Foley・BGMなし）",
        "foley_tiktok_tts": "モードB：生活音Foleyのみ＋無言マクロピーク前後2分割のTikTok読み上げ原稿",
        "silent_demo_t4": "モードC：型T4 無発話・物理デモ＆ありがとう感謝締め（声ゼロ・接触Foley音のみ＋息継ぎ中央テロップ）",
        "silent_beat_v0": "モードC：型T4 無発話・物理デモ＆ありがとう感謝締め（声ゼロ・接触Foley音のみ＋息継ぎ中央テロップ）",
    }
    audio_label = audio_map.get(args.audio, audio_map["auto_best"])
    persona_label = (
        "同一人物ロック（KF1で人物固有名詞・髪・服・生活空間を固定し、全クリップ1行目で @Image2＝KF1 を宣言して保持）"
        if args.persona == "face_lock"
        else "顔なし袖口・手元POVロック（KF1で同一袖口・手元・部屋卓上を固定し、全クリップで @Image2＝KF1 を保持）"
    )
    offer_line = args.offer if args.offer else "未確認（価格数字や割引率・期限は捏造せず感謝締めまたは左下のリンク案内のみ）"
    vessel_hint = f"・優先して含めたい型：{args.vessel}（他2案は別の型で対比）\n" if args.vessel else ""
    persona_video_rule = (
        "1行目に @Image1〜@Image4 の役割宣言と出演者に合う固有名詞（女性なら Yui from @Image2、男性なら Ken from @Image2）を置いて全クリップで @Image2＝KF1 固定保持"
        if args.persona == "face_lock"
        else "1行目に @Image1〜@Image4 の役割宣言（@Image2＝同一の袖口・手元・生活卓上マスター）を置いて全クリップで @Image2＝KF1 固定保持"
    )
    benchmark_hint = (
        f"・構造ベンチマーク動画：{args.ref_video}（※構成と感情動線のみスワイプし、商品名だけ差し替える横転は禁止）\n"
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
        f"【厳守手順（福島式4段階エンジン）】\n"
        f"1. 通販レビューとSNSから要約前の生口コミ20件（★4〜5＋★1〜2）を集め、「①前の手段での停止場面（比較相手）」「②買う直前の最大の疑い」「③使った瞬間の身体感覚とできるようになった行動」を抽出してください（5件未満の新商品は捏造せず2択を確認）。\n"
        f"2. いきなりセリフを書かず、①MOL×1シーン目の仕事（STOP/PAYOFF/CHOOSE）×クリーン4型（T1〜T4） → ②疑問の会話順プロット（ネガ/ニュートラル/ポジ起伏＆アイロニー） → ③要素1点化・当事者独り言・★1〜2弱点の正直開示原稿 → ④内部10案から敵対的N1の4問（機能裏返し・競合名差し替え・複数メリット詰め込み・動作実況）で7本処刑を実行し、独立変数が異なる3案（各案のMOL・会話順プロット・秒割り台本付き）を提示してください。\n"
        f"3. 推奨1案について、公式仕様通り Muse Image 2（KF1〜KF3、開眼ニュートラル表情・普通の生活感と欠点・不要な引用符ゼロ・KF1持ち物とShot 1一致・小物接写時は @Image1b 追加）と Muse Video 2（{persona_video_rule}・非演技＆遅延追従/AF1回迷い・部屋の生活音3〜4種＆BGMなし・引用符内限定発話・生活途中ぶつ切り終了・2クリップ分割時は `Continue seamlessly from the previous video.` 付与・1.5秒無言マクロ証明ピーク入り）を直接生成し、最後に完成動画仕上げJSON（元動画秒数そのまま）を出力してください（Muse Secure VM上で ffmpeg が使える場合は `{base}/scripts/frame_sheet.py --review` で顔・商品ブレ検品後、`{base}/scripts/muse_vm_finisher.py` で完成MP4まで書き出してください）。"
    )
    print(text)
    return 0


def hold_need_metrics(missing: list[str]) -> tuple[str, str, str]:
    names = "と".join(missing)
    return (
        "HOLD_NEED_METRICS",
        f"{names}が未入力のため、どこを直すべきか判定できない",
        f"動画はまだ作り直さない。TikTokの分析画面で{names}を確認し、数字を入れてから判定し直す。",
    )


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
            if retention_2s is None:
                return hold_need_metrics(["2秒維持率"])
            return (
                "CLOSING_SWAP",
                "視聴維持（MOL〜中盤）は成功したがMOA（商品リンクCTR）が弱い",
                "冒頭〜中盤は固定し、ラスト3秒だけを『ありがとう[商品名]（感謝締め）＋左下矢印』または『購入直前の残り摩擦1つの確認案内』へ差し替える。",
            )
        if cliff_sec is not None and cliff_sec >= 3.0:
            return (
                "MID_CLIFF_SWAP",
                f"中盤 {cliff_sec:.1f}秒付近でのプロット会話順離脱崖",
                f"冒頭と終盤は固定し、{cliff_sec:.1f}秒付近の区間だけをセリフ抜きの『1.5秒無言超接写物理デモ』へ差し替える。",
            )
        missing = [
            name for name, value in (("2秒維持率", retention_2s), ("商品リンクCTR", product_ctr)) if value is None
        ]
        if missing and not (retention_2s is not None and retention_2s < 35.0):
            return hold_need_metrics(missing)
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

    weak_hook = views < 1000 or (retention_2s is not None and retention_2s < 35.0)
    if not weak_hook and orders >= 1:
        return (
            "WINNER_SCALE_3",
            "有機勝ちプロット確定（再生1,000以上＋注文発生）",
            "中盤プロット〜終盤MOAを勝ち骨格として完全ロックし、同じ中盤へ接続する『別型の冒頭2秒フック3案』を横展開生成する。",
        )
    if weak_hook:
        if retention_2s is None:
            return hold_need_metrics(["2秒維持率"])
        return (
            "HOOK_SWAP_3",
            "冒頭0〜2秒のMOL接続負け（中盤の物理デモまで届いていない）",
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
    missing = [name for name, value in (("2秒維持率", retention_2s), ("商品リンクCTR", product_ctr)) if value is None]
    if missing:
        return hold_need_metrics(missing)
    return (
        "CLOSING_SWAP",
        "MOL（冒頭〜中盤）は突破したがMOA（商品クリック〜注文）に至っていない",
        "当たった冒頭〜中盤は完全固定し、ラスト3秒のMOAだけを『ありがとう[商品名]（感謝締め）＋左下矢印』または『購入直前の残り摩擦1つの確認案内』へ差し替える。",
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
    if code.startswith("HOLD_"):
        print("差し替え用のプロンプトは出していません。")
        return 0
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
        "status": "NO_LISTED_TERM_MATCH" if not violations else "BLOCKED_OUTER_LOCK",
        "note": "登録した語句との一致だけを確認しています。一致なしでも適法性や安全性は保証しません。公開前に人の目で確認してください。",
        "checked_locks": [
            "Lock1: 未確認オファー・実績",
            "Lock2: 薬機法・景表法・媒体規約・二人称名指し・案件NG語",
            "Lock3/4: 物理仕様・口コミ整合（文字単位の言い換え検閲は廃止済み）",
        ],
        "violations": violations,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not violations else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop × Meta Muse 2 OS v9.0 CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sync", help="Sync selected Monid winning DB into content/data/winning_hooks_live.v1.json")

    p_hooks = sub.add_parser("hooks", help="Query clean live Monid winning hooks")
    p_hooks.add_argument("--vessel", help="Filter by clean format code (T1..T4)")
    p_hooks.add_argument("--category", help="Filter by category substring")
    p_hooks.add_argument("--query", help="Keyword search")
    p_hooks.add_argument("--limit", type=int, default=10)

    p_prompt = sub.add_parser("prompt", help="Generate ready-to-paste Muse v9 prompt")
    p_prompt.add_argument("--product", required=True, help="Product name or URL")
    p_prompt.add_argument("--offer", default="", help="Verified price/discount/offer if any")
    p_prompt.add_argument(
        "--audio",
        choices=["auto_best", "muse_voice", "foley_tiktok_tts", "silent_demo_t4", "silent_beat_v0"],
        default="auto_best",
    )
    p_prompt.add_argument("--persona", choices=["face_lock", "faceless_pov"], default="face_lock")
    p_prompt.add_argument("--vessel", default="", help="Optional preferred format (T1..T4)")
    p_prompt.add_argument("--ref-video", default="", help="Optional clean winning video URL/hook reference")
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
