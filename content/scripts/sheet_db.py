#!/usr/bin/env python3
"""
TikTok Shop AI OS: Live Spreadsheet DB Query, Blueprint Recommender,
plan.json Scaffolder & Pre-Render Empirical Auditor.

Zero external dependencies (Python 3.9+ stdlib only) so Muse / Grok / Claude /
Codex / Antigravity can run it in any sandbox.

Usage:
  python3 sheet_db.py query --category スキンケア --brand-tier emerging --goal gmv --no-face
  python3 sheet_db.py blueprints [--id BP02]
  python3 sheet_db.py scaffold-plan --blueprint BP02 --title calm7_test --assets-dir ./assets --out ./plan.json
  python3 sheet_db.py audit-plan --plan ./plan.json --goal gmv [--product-name カームセブン]
"""

from __future__ import annotations

import argparse
import csv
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

DEFAULT_SHEET_ID = "1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE"
LIVE_GIDS = {"1m": 102, "3m": 103, "watched": 201, "blueprints": 202}

PHARMA_NG_RE = re.compile(
    r"治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|"
    r"ニキビが治|毛穴が消|絶対|必ず|100%|１００％|誰でも|一晩で"
)
DEFENSIVE_DISCLAIMER_RE = re.compile(r"個人の感想です|個人差があります")
THIRD_PERSON_REVIEW_RE = re.compile(r"口コミ[でがは]|評判[でのが]|という声|って声|らしいです|みんな使って")
PLACEHOLDER_RE = re.compile(r"要確認|未確認|TODO|TBD|ここに|仮テキスト|＜.*＞|<.*>")
COLOR_TAG_RE = re.compile(r"\{\{[a-zA-Z_]+:(.*?)\}\}")


def load_json(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parse_num(val: Any) -> float:
    if val is None:
        return 0.0
    s = re.sub(r"[,%\s円回日倍]", "", str(val))
    try:
        return float(s)
    except ValueError:
        return 0.0


def fetch_live_sheet_csv(sheet_id: str, gid: int, timeout: int = 12) -> list[dict[str, str]]:
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
    req = urllib.request.Request(url, headers={"User-Agent": "tiktok-shop-ai-os/4.0"})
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
    v100_db = load_json(VIDEOS_100_PATH)

    # 1. Rank blueprints
    scored_bps = []
    for bp in bp_db["blueprints"]:
        sc = score_blueprint(bp, args.brand_tier, args.goal, args.no_face)
        if sc > 0:
            scored_bps.append((sc, bp))
    scored_bps.sort(key=lambda x: -x[0])
    top_bps = [bp for _, bp in scored_bps[:3]]

    # 2. Fetch live watched DB (gid=201, grows as Astra adds more!) + daily live sheet (gid=102/103)
    live_status_parts: list[str] = []
    watched_live_rows: list[dict[str, Any]] = []
    live_rows: list[dict[str, Any]] = []
    if not args.offline:
        try:
            raw_w = fetch_live_sheet_csv(args.sheet_id, LIVE_GIDS["watched"])
            for rr in raw_w:
                norm = normalize_watched_row(rr)
                if norm:
                    watched_live_rows.append(norm)
            if watched_live_rows:
                live_status_parts.append(f"実視聴DB live (gid=201, {len(watched_live_rows)}本)")
        except (urllib.error.URLError, TimeoutError, OSError):
            pass

        gid = LIVE_GIDS.get(args.window, 102)
        try:
            raw_rows = fetch_live_sheet_csv(args.sheet_id, gid)
            for rr in raw_rows:
                norm = normalize_live_row(rr)
                if norm:
                    live_rows.append(norm)
            live_status_parts.append(f"日次収集 live (gid={gid}, {len(live_rows)}本)")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            live_status_parts.append(f"live fallback ({exc})")
    live_status = " + ".join(live_status_parts) if live_status_parts else "offline local snapshot"

    # Combine live watched DB (gid=201) -> local watched snapshot -> live daily sheet
    pool: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for wv in watched_live_rows:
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

    # Filter pool
    cat_q = (args.category or "").strip().lower()
    kw_q = (args.keyword or "").strip().lower()
    filtered = []
    for v in pool:
        if cat_q and cat_q not in (v.get("category") or "").lower():
            continue
        if args.goal in ("gmv", "organic") and v.get("traffic_group") != args.goal:
            continue
        if args.brand_tier == "known" and v.get("brand_tier") not in (None, "既知・指名商材"):
            continue
        if args.brand_tier == "emerging" and v.get("brand_tier") not in (None, "無名・新興商材"):
            continue
        if kw_q:
            blob = " ".join(str(v.get(k) or "") for k in ("caption", "hook_text", "observation", "category", "handle")).lower()
            if kw_q not in blob:
                continue
        filtered.append(v)

    # Sort: watched (live gid=201 or local 100) with rich observation prioritized alongside top velocity
    watched_sources = {"watched_live_sheet", "watched_100"}
    filtered.sort(key=lambda x: (1 if x.get("source") in watched_sources else 0, float(x.get("views_per_day") or 0)), reverse=True)
    top_videos = sorted(filtered, key=lambda x: -float(x.get("views_per_day") or 0))[: args.limit]
    watched_top = [x for x in filtered if x.get("source") in watched_sources]
    watched_top.sort(key=lambda x: -float(x.get("views_per_day") or 0))
    # Ensure at least half are deeply watched videos when available
    merged_top: list[dict[str, Any]] = []
    used_u: set[str] = set()
    for x in watched_top[: max(3, args.limit // 2)] + top_videos:
        u = x.get("url") or str(x.get("no"))
        if u not in used_u:
            merged_top.append(x)
            used_u.add(u)
        if len(merged_top) >= args.limit:
            break

    result = {
        "query": {
            "category": args.category,
            "brand_tier": args.brand_tier,
            "goal": args.goal,
            "no_face": args.no_face,
            "keyword": args.keyword,
            "window": args.window,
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

    print(f"# スプシDB＋実測100本 検索結果（{live_status} / 一致 {len(filtered)}件）\n")
    print("## 推奨勝ちブループリント TOP3")
    for idx, b in enumerate(top_bps, 1):
        pr = b["product_reveal_window_sec"]
        ts = b["target_shot_sec"]
        print(f"{idx}. **{b['id']}：{b['name']}**（レーン:{b['target_lane']} / 商品初出:{pr[0]}-{pr[1]}秒 / カット目安:{ts[0]}-{ts[1]}s / レイアウト:`{b['recommended_layout']}`）")
        print(f"   - 適性: {b['when_to_use']}")
        print(f"   - 対応OS型: {', '.join(b['compatible_os_patterns'])}")

    print(f"\n## 実在の勝ち参考動画 TOP{len(merged_top)}")
    for idx, v in enumerate(merged_top, 1):
        src_tag = f"実視聴No.{v['no']}" if v.get("no") else "ライブスプシ"
        shot_s = f"{v['shot_med_sec']}s" if v.get("shot_med_sec") else "-"
        print(
            f"{idx}. [{src_tag}] @{v.get('handle')} | {int(v.get('views') or 0):,}再生 "
            f"(**{int(v.get('views_per_day') or 0):,}/日**, LR {v.get('like_rate_pct')}%) | "
            f"{v.get('traffic_class')} | 尺{v.get('duration_sec')}s / ショット{shot_s}"
        )
        if v.get("hook_text"):
            print(f"   - 冒頭フック: {v['hook_text'][:120]}")
        if v.get("observation"):
            print(f"   - 実動画観察: {v['observation'][:160]}")
        if v.get("hypothesis"):
            print(f"   - 転用ルール: {v['hypothesis'][:140]}")
        print(f"   - URL: {v.get('url')}")

    print("\n## 絶対に外さない視聴覚ルール（アストラA/B10組）")
    for r in bp_db["audiovisual_rules"]:
        print(f"- **{r['id']}**: {r['title']} — {r['production_rule']}")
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
            print(f"  - **{bt['beat']} ({bt['sec']}s)**: {bt['role']} ｜ 画: {bt['visual']} ｜ 演出: `{bt['palette']}` ｜ SE: `{bt['sfx']}`")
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
    for idx, bt in enumerate(bp["beats"], start=1):
        src1 = assets[(idx * 2 - 2) % len(assets)] if assets else f"./assets/REAL_CLIP_{idx:02d}_A.mp4"
        src2 = assets[(idx * 2 - 1) % len(assets)] if assets else f"./assets/REAL_CLIP_{idx:02d}_B.mp4"
        clip1: dict[str, Any] = {"source": src1, "start_sec": 0.0, "weight": 1.0}
        clip2: dict[str, Any] = {"source": src2, "start_sec": 2.0, "weight": 1.0}
        pal = bt.get("palette", "")
        if "punch_in" in pal:
            clip1["camera_motion"] = "punch_in"
        cut: dict[str, Any] = {
            "id": idx,
            "beat": bt["beat"],
            "role_guide": bt["role"],
            "visual_guide": bt["visual"],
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
            cut["overlay_note"] = "左下白矢印オーバーレイ（x=80-380, y=1130-1410、ラスト2カット連続表示）"

        cuts.append(cut)

    plan = {
        "_meta": {
            "blueprint_id": bp["id"],
            "blueprint_name": bp["name"],
            "target_lane": bp["target_lane"],
            "brand_tier": bp["brand_tier"],
            "product_reveal_window_sec": bp["product_reveal_window_sec"],
            "target_shot_sec": bp["target_shot_sec"],
            "editing_rules": [
                "台本(reading)は自然な話し言葉で書き、1.5秒制限のためにぶつ切りにしない",
                "1.5秒以内の画の切替は編集側(clips[])で2〜3枚の実写クリップを並べて実現する",
                "※個人の感想です は入れない（薬機法に違反しない範囲では保守的にならず攻める）",
            ],
            "audiovisual_checklist": [f"{r['id']}: {r['title']}" for r in bp_db["audiovisual_rules"]],
        },
        "title": args.title,
        "voice": "ja-JP-NanamiNeural",
        "speed": 1.2,
        "max_cut_sec": 1.5,
        "color_mode": args.color_mode,
        "font_size": 58,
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
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated plan.json scaffold: {out_path} (blueprint={bp['id']}, cuts={len(cuts)}, assets_found={len(assets)})")
    print("Next: 実素材と台本を埋めたら `python3 sheet_db.py audit-plan --plan " + str(out_path) + "` で事前監査してください。")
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
    cuts = plan.get("cuts") or []
    speed = float(plan.get("speed", 1.2))
    goal = args.goal or (plan.get("_meta") or {}).get("target_lane") or "gmv"
    prod_kw = (args.product_name or "").strip()

    fails: list[str] = []
    warns: list[str] = []
    passes: list[str] = []

    if not cuts:
        fails.append("cuts が空です。")

    # Estimate cut durations at final speed (calibrated to edge-tts Nanami at 1.2x: ~6.8 chars/sec + 0.12s cadence)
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

        # 1. Footage & technical constraints (supports multi-clip editing via clips[])
        for s_idx, sc in enumerate(sub_clips, start=1):
            sc_lbl = f"Cut {cid}.{s_idx}" if len(sub_clips) > 1 else f"Cut {cid}"
            sc_src = str(sc.get("source") or "")
            sc_zoom = float(sc.get("zoom", c.get("zoom", 1.0)))
            sc_slow = float(sc.get("slow_pts", c.get("slow_pts", 1.0)))
            if not sc_src or "REAL_CLIP_" in sc_src:
                fails.append(f"{sc_lbl}: 実写素材パスが未設定（または仮プレースホルダー）です: '{sc_src}'")
            elif Path(sc_src).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                fails.append(f"{sc_lbl}: 静止画ファイルがベース映像に指定されています（実写動画のみ許可）: {sc_src}")
            elif not args.allow_missing_files and not os.path.isfile(sc_src):
                warns.append(f"{sc_lbl}: 素材ファイルがローカルに存在しません: {sc_src}")
            if sc_zoom > 2.0 + 1e-6:
                fails.append(f"{sc_lbl}: zoom={sc_zoom} が上限 2.0 倍を超えています。")
            if sc_slow > 1.1 + 1e-6:
                fails.append(f"{sc_lbl}: slow_pts={sc_slow} が上限 1.1 倍を超えています。")

        # 2. Text / placeholder / pharma NG / defensive disclaimer / third-person check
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
            if fld_name == "reading" and THIRD_PERSON_REVIEW_RE.search(txt):
                warns.append(f"Cut {cid} (reading): 第三者レビュー調の表現を検出。語り手本人の一人称体験として言い換えてください: '{txt[:40]}'")

        # 3. Telop rules (Skill 04) — checks both telop and telop_chunks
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

        # 4. Duration estimate & Editing rule: visual clip <= 1.5s (without chopping natural speech!)
        read_clean = re.sub(r"[、。！？!?\s　]", "", reading or telop)
        est_d = max(0.55, round(len(read_clean) / max(1.0, chars_per_sec) + 0.12, 2))
        est_durs.append(est_d)
        weights = [max(0.05, float(sc.get("weight", 1.0))) for sc in sub_clips]
        w_sum = sum(weights)
        for s_idx, w in enumerate(weights, start=1):
            sc_est = round(est_d * w / w_sum, 2)
            est_visual_durs.append(sc_est)
            sc_lbl = f"Cut {cid}.{s_idx}" if len(sub_clips) > 1 else f"Cut {cid}"
            if sc_est > max_cut_sec + 0.05:
                fails.append(
                    f"{sc_lbl}: 映像クリップ推定尺 {sc_est}s が編集上限 {max_cut_sec}s を超えています。"
                    "台本（reading）は削らず、編集側で clips[] を2枚以上に分けて1.5秒以内に画を切り替えてください"
                )

        # 5. AV01 (Cut 1 -> Cut 2 progression) & NG02 (SFX without visual change)
        if i == 1 and len(cuts[0].get("clips") or []) <= 1:
            prev_clips = cuts[0].get("clips") or [cuts[0]]
            prev_last = prev_clips[-1]
            if src and src == str(prev_last.get("source") or "") and abs(float(sub_clips[0].get("start_sec", 0)) - float(prev_last.get("start_sec", 0))) < 0.5:
                warns.append("AV01/NG01: 冒頭と次の映像クリップが同一素材・同一位置です。2秒前後で必ず手元・量・実演カットへ切り替えてください（103.3倍差の決定因）。")

        if c.get("sfx_path") or (c.get("sfx_recommended") and c.get("sfx_recommended") != "none"):
            sfx_count += 1
            if i > 0:
                prev_clips = cuts[i - 1].get("clips") or [cuts[i - 1]]
                prev_last = prev_clips[-1]
                if src and src == str(prev_last.get("source") or "") and abs(float(sub_clips[0].get("start_sec", 0)) - float(prev_last.get("start_sec", 0))) < 0.3:
                    warns.append(f"NG02 (Cut {cid}): 効果音を鳴らしていますが直前の映像クリップと同じ画・同じ開始位置です。効果音ごとに視覚情報を1段進めてください。")

        if c.get("bg_focus") or any(sc.get("bg_focus") for sc in sub_clips):
            bg_focus_count += 1

        # 6. Product reveal timing (U-curve death valley check)
        if first_product_t is None and prod_kw and (prod_kw in reading or prod_kw in telop):
            first_product_t = round(t_cursor, 2)

        t_cursor += est_d

    avg_visual = round(sum(est_visual_durs) / len(est_visual_durs), 2) if est_visual_durs else 0.0
    max_visual = max(est_visual_durs, default=0.0)
    total_sec = round(t_cursor, 1)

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
                f"AV06/U字カーブ警告: 商品名 '{prod_kw}' の初出が推定 {first_product_t}s（3〜8秒の死の谷：中央値6,043/日）に入っています。"
                "0〜3秒即出しか12秒以降の種明かしへ寄せることを推奨します。"
            )
        else:
            passes.append(f"商品初出タイミングOK: 推定 {first_product_t}s（3〜8秒の死の谷を回避）")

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
            print("\n## ⚠️ WARNING（実測100本・アストラA/B基準からの改善推奨）")
            for x in warns:
                print(f"- {x}")
        if passes:
            print("\n## ✅ PASS")
            for x in passes:
                print(f"- {x}")
    return 2 if fails else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop AI OS: Spreadsheet DB & plan.json bridge")
    sub = p.add_subparsers(dest="cmd", required=True)

    pq = sub.add_parser("query", help="Query live spreadsheet DB + 100-video empirical snapshot")
    pq.add_argument("--category", default="", help="サブカテゴリ部分一致（例: スキンケア / ヘアケア / メイク / 美容家電）")
    pq.add_argument("--brand-tier", choices=["known", "emerging", "any"], default="emerging", help="既知・指名商材(known) / 無名・新興(emerging)")
    pq.add_argument("--goal", choices=["gmv", "organic", "both", "any"], default="gmv", help="狙う配信レーン")
    pq.add_argument("--no-face", action="store_true", help="顔出し不可（標準プリセット）でフィルタ")
    pq.add_argument("--keyword", default="", help="キャプション・観察のフリーワード絞込")
    pq.add_argument("--window", choices=["1m", "3m"], default="1m", help="ライブスプシ参照タブ")
    pq.add_argument("--limit", type=int, default=5, help="表示する参考動画数")
    pq.add_argument("--sheet-id", default=DEFAULT_SHEET_ID)
    pq.add_argument("--offline", action="store_true", help="ライブスプシ取得をスキップし内蔵100本DBのみ使用")
    pq.add_argument("--json", action="store_true")
    pq.set_defaults(func=cmd_query)

    pb = sub.add_parser("blueprints", help="Show 6 empirical winning blueprints (BP01-BP06)")
    pb.add_argument("--id", default="", help="ブループリントID（例: BP02）")
    pb.add_argument("--json", action="store_true")
    pb.set_defaults(func=cmd_blueprints)

    ps = sub.add_parser("scaffold-plan", help="Generate render_video.py plan.json scaffold from a blueprint")
    ps.add_argument("--blueprint", required=True, help="BP01〜BP06")
    ps.add_argument("--title", default="tiktok_video_01")
    ps.add_argument("--assets-dir", default="", help="手持ち実写素材フォルダ（自動割当）")
    ps.add_argument("--sfx-dir", default="./sfx")
    ps.add_argument("--color-mode", choices=["sdr", "hlg"], default="sdr")
    ps.add_argument("--out", required=True, help="出力先 plan.json パス")
    ps.set_defaults(func=cmd_scaffold_plan)

    pa = sub.add_parser("audit-plan", help="Audit plan.json against 100-video stats & Astra A/B rules before render")
    pa.add_argument("--plan", required=True)
    pa.add_argument("--goal", choices=["gmv", "organic", "both", ""], default="")
    pa.add_argument("--product-name", default="", help="商品名（初出タイミングの死の谷3-8秒検査に使用）")
    pa.add_argument("--max-cut-sec", type=float, default=1.5, help="1カットあたりの上限秒数（デフォルト1.5秒）")
    pa.add_argument("--allow-missing-files", action="store_true", help="素材ファイル未配置でもパス存在警告を抑制")
    pa.add_argument("--json", action="store_true")
    pa.set_defaults(func=cmd_audit_plan)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
