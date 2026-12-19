#!/usr/bin/env python3
"""
TikTok Shop AI OS v5.1: High-Tempo Zero-Dead-Air DB-Driven Visual Storyboard Engine (`shop.py`)

AIエージェント（Muse / Grok / Claude / Codex / Gemini）が触るのは 2コマンド・1ファイルのみ:
  1) 素材検品＋DB構造照合＋雛形生成:
     python3 content/scripts/shop.py prepare ./assets/calm7 --product "カームセブン" --profile tabletop --offer none --work-dir ./work/calm7
  2) `./work/calm7/sheets/*.jpg` を目視確認して `./work/calm7/storyboard.json` 1ファイルだけを編集後、監査＋書き出し:
     python3 content/scripts/shop.py build ./work/calm7/storyboard.json --out-dir ./output/calm7
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

for _extra_bin in (
    os.path.dirname(sys.executable),
    os.path.expanduser("~/.local/share/reason/desktop/ffmpeg/9.1"),
    os.path.expanduser("~/.local/share/reason/desktop/ffprobe/9.1"),
    "/opt/homebrew/bin",
    "/usr/local/bin",
):
    if os.path.isdir(_extra_bin) and _extra_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{_extra_bin}:{os.environ.get('PATH', '')}"

SCRIPT_DIR = Path(__file__).resolve().parent
CONTENT_DIR = SCRIPT_DIR.parent
REPO_ROOT = CONTENT_DIR.parent
DATA_DIR = CONTENT_DIR / "data"
VIDEOS_DB_PATH = DATA_DIR / "winning_videos_100.json"
STRUCT_INDEX_PATH = DATA_DIR / "structure_index.v1.json"
PROOF_PROFILES_PATH = DATA_DIR / "proof_profiles.v1.json"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except Exception:
    HAS_PIL = False

ALLOWED_VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
FPS = 30
VALID_FILMING_PROFILES = {"tabletop", "face_allowed"}
VALID_OFFER_MODES = {"none", "verified_sale"}
ALLOWED_NON_SHOT_PROOFS = {
    "product.identity",
    "product.confirmed_spec",
    "review.verified_quote",
    "speaker.declared_experience",
    "offer.verified_terms",
}

VALID_CLAIM_TYPES = {
    "visual_observation",
    "visual_impression",
    "viewer_question",
    "product_fact",
    "speaker_experience",
    "attributed_review",
    "measured_result",
    "offer",
    "cta",
}

ALLOWED_SFX_NAMES = {
    "drum-japanese2",
    "drum-japanese-kaka1",
    "hyoushigi1",
    "kira1",
    "tin1",
    "punch-swing1",
    "whip-gesture1",
}

# Hard Tempo & Density Constants (derived from empirical measurement of winning MP4s No.499, No.226, No.803, No.9, No.67)
MIN_SHOT_DISP_SEC = 0.55
MAX_SHOT_DISP_SEC = 2.25
MAX_MEDIAN_SHOT_SEC = 1.45
MAX_AVG_SHOT_SEC_FOR_COUNT = 1.62
MIN_TOTAL_VIDEO_SEC = 12.0
MAX_TOTAL_VIDEO_SEC = 34.0
DEFAULT_SHOT_SPEED = 1.20
MIN_SHOT_SPEED = 1.00
MAX_SHOT_SPEED = 1.50
DEFAULT_VOICE_SPEED = 1.28
MIN_VOICE_SPEED = 1.18
MAX_VOICE_SPEED = 1.42
DEFAULT_INTER_LINE_GAP_SEC = 0.04
MAX_INTER_LINE_GAP_SEC = 0.12
MIN_TOTAL_SPOKEN_CHARS = 115
MIN_SPOKEN_CHARS_PER_SEC = 6.8
MAX_MEASURED_SILENCE_TOTAL_SEC = 0.45
MAX_MEASURED_SILENCE_SINGLE_SEC = 0.35

PHARMA_NG_RE = re.compile(
    r"治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|"
    r"ニキビが治|毛穴が消|絶対|必ず|100%|１００％|誰でも|一晩で"
)
DISCLAIMER_NG_RE = re.compile(r"個人の感想です|個人差があります")
SPEC_RECITATION_RE = re.compile(
    r"(整肌|保湿|美容|有効|配合|植物|天然)成分\s*[0-9０-９一二三四五六七八九十]+\s*(種|種類|つ|個)|"
    r"[0-9０-９一二三四五六七八九十]+\s*(つの|種の|種類|項目)?\s*フリー(処方)?|"
    r"[0-9０-９一二三四五六七八九十]+\s*無添加"
)
OFFER_WORD_RE = re.compile(
    r"セール|半額|[0-9０-９]+[%％]\s*(オフ|off|OFF)|バグ価格|激安|爆安|値下げ|"
    r"期間限定|今日だけ|今だけ|残り[0-9０-９]+(日|時間)|通常価格に戻|クーポンで[0-9０-９]"
)
LONGITUDINAL_WORD_RE = re.compile(
    r"[0-9０-９]+日目|Day\s*[0-9]+|[0-9０-９]+(日間|週間|ヶ月|か月)(使っ|塗っ|続け|試)"
)
RANKING_WORD_RE = re.compile(r"(ランキング|売上|Amazon|楽天|ショップ).{0,8}(第?1位|No\.?\s*1|ナンバーワン)|第1位")
FAST_DRY_RE = re.compile(r"[0-9０-９]+秒で乾く|一瞬で乾く|秒で乾く")
BEDDING_RE = re.compile(r"(布団|枕|シーツ)に(つかない|付かない)")
PLAY_BY_PLAY_CLICHE_RE = re.compile(
    r"(手の甲|手元|指先|指)(に|で|を)(出すと|伸ばすと|傾けると|塗ると|乗せると|広げると)|"
    r"手を傾けると|ほら見て|見てこれだけ"
)
EXTERNAL_STOCK_HINT_RE = re.compile(
    r"(^|[/_\\.-])(mixkit|pexels|pixabay|shutterstock|istock|videvo|stock|broll)([/_\\.-]|$)",
    re.I,
)
FORBIDDEN_ENTITY_TOKENS = {
    "laptop", "laptop_typing", "macbook", "pc", "computer", "computer_monitor",
    "monitor", "keyboard", "code_screen", "office", "office_meeting", "stock_actor_unrelated",
    "green_screen", "hacker",
}
INLINE_COLOR_TAG_RE = re.compile(r"\{\{(yellow|gold|pink|coral|cyan|white):([^{}]+)\}\}")


class ShopAuditError(ValueError):
    def __init__(self, errors: list[dict[str, str]], status: str = "FAIL", extra: dict[str, Any] | None = None):
        self.errors = errors
        self.status = status
        self.extra = extra or {}
        msg = "\n".join(f"[{e['code']}] {e['message']}" for e in errors)
        super().__init__(msg)


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path | str) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path | str, data: Any) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def strip_inline_tags(text: str) -> str:
    return INLINE_COLOR_TAG_RE.sub(r"\2", text or "")


def count_spoken_chars(text: str) -> int:
    plain = strip_inline_tags(text or "")
    cleaned = re.sub(r"[\s、。．，・…！？!?「」『』（）()【】\[\]〜~ー\-]+", "", plain)
    return len(cleaned)


def parse_finite_float(val: Any, label: str, err_fn) -> float | None:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        err_fn("SCHEMA_TYPE_ERROR", f"{label}: 数値（float/int）である必要があります（現在: {val!r}）。")
        return None
    f = float(val)
    if not math.isfinite(f):
        err_fn("SCHEMA_TYPE_ERROR", f"{label}: NaN/Inf は指定できません。")
        return None
    return f


def parse_sec_pair(val: Any, label: str, err_fn) -> tuple[float, float] | None:
    if not isinstance(val, list) or len(val) != 2:
        err_fn("SCHEMA_TYPE_ERROR", f"{label}: [開始秒, 終了秒] の2要素配列である必要があります（現在: {val!r}）。")
        return None
    a = parse_finite_float(val[0], f"{label}[0]", err_fn)
    b = parse_finite_float(val[1], f"{label}[1]", err_fn)
    if a is None or b is None:
        return None
    return (a, b)


def parse_strict_bool(val: Any, label: str, err_fn, default: bool = False) -> bool:
    if val is None:
        return default
    if not isinstance(val, bool):
        err_fn("SCHEMA_TYPE_ERROR", f"{label}: 真偽値（true/false）である必要があります（文字列 {val!r} 等は不可）。")
        return False
    return val


def probe_video(path: Path) -> dict[str, Any]:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,pix_fmt,color_range,nb_frames",
            "-of", "json", str(path),
        ],
        check=True, text=True, capture_output=True,
    )
    info = json.loads(res.stdout)
    dur = float((info.get("format") or {}).get("duration") or 0.0)
    v_stream = next((s for s in (info.get("streams") or []) if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in (info.get("streams") or []))
    if dur <= 0 and v_stream.get("duration"):
        dur = float(v_stream["duration"])
    nb_f_raw = v_stream.get("nb_frames")
    nb_frames = int(nb_f_raw) if nb_f_raw is not None and str(nb_f_raw).isdigit() else None
    return {
        "duration_sec": round(dur, 3),
        "width": int(v_stream.get("width") or 0),
        "height": int(v_stream.get("height") or 0),
        "pix_fmt": v_stream.get("pix_fmt") or "",
        "color_range": v_stream.get("color_range") or "",
        "r_frame_rate": v_stream.get("r_frame_rate") or "",
        "nb_frames": nb_frames,
        "has_audio": has_audio,
    }


def measure_audio_silences(media_path: Path, noise_db: int = -38, min_dur: float = 0.25) -> tuple[float, float, list[tuple[float, float]]]:
    res = subprocess.run(
        [
            "ffmpeg", "-v", "info", "-i", str(media_path),
            "-af", f"silencedetect=noise={noise_db}dB:d={min_dur:.2f}",
            "-f", "null", "-",
        ],
        check=False, text=True, capture_output=True,
    )
    log = res.stderr or ""
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", log)]
    ends_durs = [(float(e), float(d)) for e, d in re.findall(r"silence_end:\s*([0-9.]+)\s*\|\s*silence_duration:\s*([0-9.]+)", log)]
    spans: list[tuple[float, float]] = []
    total_sil = 0.0
    max_sil = 0.0
    for idx, (end_t, dur_t) in enumerate(ends_durs):
        st_t = starts[idx] if idx < len(starts) else max(0.0, end_t - dur_t)
        spans.append((round(st_t, 3), round(end_t, 3)))
        total_sil += dur_t
        max_sil = max(max_sil, dur_t)
    return round(total_sil, 3), round(max_sil, 3), spans


def resolve_sfx_file(sfx_name: str, extra_dirs: list[Path] | None = None) -> Path | None:
    search_dirs = list(extra_dirs or []) + [
        Path.cwd() / "sfx",
        Path.cwd() / "workspace" / "sfx",
        REPO_ROOT / "sfx",
        REPO_ROOT / "workspace" / "sfx",
        CONTENT_DIR / "sfx",
    ]
    fname = "tin1_short.mp3" if sfx_name == "tin1" else f"{sfx_name}.mp3"
    fallback_fname = f"{sfx_name}.mp3"
    for d in search_dirs:
        p1 = d / fname
        if p1.is_file():
            return p1
        p2 = d / fallback_fname
        if p2.is_file():
            return p2
    return None


def load_small_font(size: int = 20):
    if not HAS_PIL:
        return None
    for p in (
        "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if os.path.isfile(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def generate_asset_sheet(video_path: Path, asset_id: str, dur: float, out_jpg: Path) -> None:
    if not HAS_PIL:
        return
    step = 0.5 if dur <= 12.0 else (1.0 if dur <= 36.0 else max(1.5, round(dur / 24.0, 1)))
    times: list[float] = []
    t = 0.0
    while t < max(0.1, dur - 0.05) and len(times) < 36:
        times.append(round(t, 2))
        t += step
    if not times:
        times = [0.0]

    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    font = load_small_font(20)
    cols = 6
    thumb_w = 220
    with tempfile.TemporaryDirectory(prefix="shop_sheet_") as tmp:
        thumbs = []
        for idx, ts in enumerate(times):
            jp = os.path.join(tmp, f"f_{idx:03d}.jpg")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ts:.2f}", "-i", str(video_path),
                    "-frames:v", "1", "-vf", f"scale={thumb_w}:-2", jp,
                ],
                check=False,
            )
            if os.path.isfile(jp):
                im = Image.open(jp).convert("RGB")
                d = ImageDraw.Draw(im)
                lbl = f"{asset_id} {ts:04.1f}s"
                bb = d.textbbox((0, 0), lbl, font=font)
                d.rectangle([4, 4, 14 + (bb[2] - bb[0]), 10 + (bb[3] - bb[1])], fill=(0, 0, 0))
                d.text((9, 7), lbl, font=font, fill=(255, 240, 60))
                thumbs.append(im)
        if not thumbs:
            return
        tw, th = thumbs[0].size
        rows = math.ceil(len(thumbs) / cols)
        canvas = Image.new("RGB", (tw * cols, th * rows), (18, 18, 18))
        for idx, im in enumerate(thumbs):
            r, c = divmod(idx, cols)
            canvas.paste(im, (c * tw, r * th))
        canvas.save(out_jpg, quality=86)


def resolve_proof_profile(product: str, category: str, explicit_profile: str | None, profiles_db: dict[str, Any]) -> tuple[str | None, dict[str, Any] | None]:
    profs = profiles_db["profiles"]
    if explicit_profile:
        if explicit_profile in profs:
            return explicit_profile, profs[explicit_profile]
        return None, None
    hay = f"{product} {category}".lower()
    best_id = None
    best_hits = 0
    for pid, pinfo in profs.items():
        hits = sum(1 for kw in pinfo.get("keywords", []) if kw.lower() in hay)
        if hits > best_hits:
            best_hits = hits
            best_id = pid
    if best_id and best_hits > 0:
        return best_id, profs[best_id]
    return None, None


def load_verified_db() -> tuple[dict[int, dict[str, Any]], dict[int, dict[str, Any]]]:
    v_db = load_json(VIDEOS_DB_PATH)
    s_idx = load_json(STRUCT_INDEX_PATH)
    actual_sha = sha256_file(VIDEOS_DB_PATH)
    if actual_sha != s_idx.get("snapshot_sha256"):
        raise RuntimeError("structure_index.v1.json と winning_videos_100.json のSHA256が一致しません。")
    v_by_no = {int(v["no"]): v for v in v_db["videos"]}
    s_by_no = {int(r["no"]): r for r in s_idx["rows"]}
    return v_by_no, s_by_no


def match_db_structures(
    product: str,
    proof_id: str,
    proof_obj: dict[str, Any],
    filming_profile: str,
    offer_mode: str,
    has_longitudinal_log: bool,
) -> list[dict[str, Any]]:
    v_by_no, s_by_no = load_verified_db()
    compat_roles = set(proof_obj.get("compatible_db_roles") or [])
    prod_low = product.strip().lower()
    candidates: list[dict[str, Any]] = []

    for no, s_row in s_by_no.items():
        v_row = v_by_no[no]
        deps = set(s_row.get("observed_dependencies") or [])

        if filming_profile == "tabletop" and not s_row.get("tabletop_candidate"):
            continue
        if "longitudinal" in deps and not has_longitudinal_log:
            continue
        if "comparison" in deps and not has_longitudinal_log:
            continue

        evs = s_row.get("events") or []
        ev_roles = [e["role"] for e in evs]
        matched_roles = [r for r in ev_roles if r in compat_roles]

        same_prod = any(prod_low in t.lower() or t.lower() in prod_low for t in (s_row.get("product_tags") or []) if prod_low)
        if not matched_roles and not same_prod:
            continue

        exclude: list[str] = []
        if offer_mode == "none":
            for dep_flag, label in (
                ("sale", "sale_announcement"),
                ("discount", "discount_claim"),
                ("price", "price_emphasis"),
                ("coupon", "coupon_mention"),
                ("scarcity", "scarcity_urgency"),
            ):
                if dep_flag in deps:
                    exclude.append(label)
        if "multiple_units" in deps:
            exclude.append("multi_unit_stock_display_unless_filmed")

        transfer = list(dict.fromkeys(matched_roles or ev_roles))
        if not transfer:
            continue

        proof_match = min(1.0, len(set(matched_roles)) / max(1.0, min(4.0, len(compat_roles))))
        same_prod_bonus = 1.0 if same_prod else 0.0
        clean_non_offer_bonus = 1.0 if not (deps & {"sale", "discount", "coupon"}) else 0.45
        vpd = float(v_row.get("views_per_day") or 0.0)
        perf_norm = min(1.0, math.log10(max(1.0, vpd)) / 5.5)

        score = round(
            35.0 * proof_match
            + 30.0 * same_prod_bonus
            + 20.0 * (1.0 if evs else 0.3)
            + 10.0 * clean_non_offer_bonus
            + 5.0 * perf_norm,
            2,
        )
        status = "READY" if not exclude else "MATCHED_STRUCTURE_ONLY"
        candidates.append({
            "no": no,
            "video_id": s_row["video_id"],
            "handle": v_row.get("handle") or "",
            "url": v_row.get("url") or "",
            "status": status,
            "same_product": same_prod,
            "score": score,
            "views": v_row.get("views"),
            "views_per_day": v_row.get("views_per_day"),
            "duration_sec": v_row.get("duration_sec"),
            "screen_note": s_row.get("screen_note") or "",
            "hook_text": v_row.get("hook_text") or "",
            "observation": v_row.get("observation") or "",
            "observed_events": evs,
            "transfer_roles": transfer,
            "exclude": exclude,
            "sales_verified": False,
        })

    candidates.sort(key=lambda x: (-x["score"], -float(x.get("views_per_day") or 0)))
    return candidates[:6]


def slugify_id(stem: str) -> str:
    s = re.sub(r"[^A-Za-z0-9_]+", "_", stem).strip("_")
    return s or "clip"


def cmd_prepare(args: argparse.Namespace) -> int:
    assets_dir = Path(args.assets_dir).resolve()
    if not assets_dir.is_dir():
        print(f"Error: 素材フォルダが見つかりません: {assets_dir}", file=sys.stderr)
        return 1

    job = slugify_id(args.job or Path(args.product).stem or assets_dir.name)
    work_dir = Path(args.work_dir).resolve() if args.work_dir else Path(f"./work/{job}").resolve()
    meta_dir = work_dir / ".shop"
    sheets_dir = work_dir / "sheets"
    meta_dir.mkdir(parents=True, exist_ok=True)
    sheets_dir.mkdir(parents=True, exist_ok=True)

    profiles_db = load_json(PROOF_PROFILES_PATH)
    proof_id, proof_obj = resolve_proof_profile(args.product, args.category or "", args.proof_profile, profiles_db)
    if not proof_id or not proof_obj:
        avail = {k: v["label"] for k, v in profiles_db["profiles"].items()}
        err_payload = {
            "status": "NEEDS_PROFILE",
            "product": args.product,
            "message": "商材の物理実証プロファイルを特定できませんでした。適当な美容動画を当てず、--proof-profile を明示してください。",
            "available_proof_profiles": avail,
        }
        save_json(meta_dir / "status.json", err_payload)
        print(json.dumps(err_payload, ensure_ascii=False, indent=2))
        return 2

    raw_files = sorted(
        p for p in assets_dir.iterdir()
        if p.is_file() and p.suffix.lower() in ALLOWED_VIDEO_EXTS and not p.name.startswith(".")
    )
    if not raw_files:
        print(f"Error: {assets_dir} に実写動画ファイル（{sorted(ALLOWED_VIDEO_EXTS)}）が1本もありません。", file=sys.stderr)
        return 1

    inv_path = meta_dir / "inventory.json"
    prev_inv_sha = sha256_file(inv_path) if inv_path.is_file() else ""

    assets_manifest: dict[str, dict[str, Any]] = {}
    used_ids: set[str] = set()
    for p in raw_files:
        base_id = slugify_id(p.stem)
        aid = base_id
        k = 2
        while aid in used_ids:
            aid = f"{base_id}_{k}"
            k += 1
        used_ids.add(aid)
        vmeta = probe_video(p)
        sheet_jpg = sheets_dir / f"{aid}_sheet.jpg"
        generate_asset_sheet(p, aid, vmeta["duration_sec"], sheet_jpg)
        assets_manifest[aid] = {
            "asset_id": aid,
            "filename": p.name,
            "path": str(p),
            "sha256": sha256_file(p),
            **vmeta,
            "sheet_jpg": str(sheet_jpg) if sheet_jpg.is_file() else "",
        }

    inventory_payload = {
        "schema": "shop.inventory.v2",
        "job": job,
        "product": args.product,
        "category": args.category or "",
        "proof_profile": proof_id,
        "filming_profile": args.profile,
        "offer": args.offer,
        "has_longitudinal_log": bool(args.has_longitudinal_log),
        "allow_external_broll": bool(args.allow_external_broll),
        "verified_claims": sorted(set(args.verified_claim or [])),
        "assets_dir": str(assets_dir),
        "assets": assets_manifest,
    }
    save_json(inv_path, inventory_payload)
    new_inv_sha = sha256_file(inv_path)

    matches = match_db_structures(
        product=args.product,
        proof_id=proof_id,
        proof_obj=proof_obj,
        filming_profile=args.profile,
        offer_mode=args.offer,
        has_longitudinal_log=bool(args.has_longitudinal_log),
    )
    save_json(meta_dir / "matches.json", {"schema": "shop.matches.v2", "matches": matches})

    top_refs = [
        {
            "no": m["no"],
            "use": m["transfer_roles"][:3],
            "excluded_from_ref": m["exclude"],
        }
        for m in matches[:2]
    ]
    first_aid = next(iter(assets_manifest.keys()))
    first_dur = min(1.8, assets_manifest[first_aid]["duration_sec"])
    first_req_ev = proof_obj["required_events"][0]

    board_path = work_dir / "storyboard.json"
    storyboard_template = {
        "version": 2,
        "status": "DRAFT_INSPECT_SHEETS_FIRST",
        "inventory_sha256": new_inv_sha,
        "job": job,
        "product": args.product,
        "proof_profile": proof_id,
        "filming_profile": args.profile,
        "offer": args.offer,
        "voice_speed": DEFAULT_VOICE_SPEED,
        "font_size": 70,
        "telop_y": 1180,
        "_instructions": {
            "step_1_inspect": f"必ず {sheets_dir} 内の *_sheet.jpg を全枚数目視確認し、手元の迷い・待機秒を除いた『動作ピーク区間（1.0〜2.2秒単位）』を12〜16カット抜き出してください。",
            "step_2_check_required_proof": f"この商材プロファイル（{proof_id}）の必須実演イベントは {proof_obj['required_events']} です。実素材に無い場合は別映像で捏造せず status を 'NEEDS_SHOOT' にして shoot_request を返してください。",
            "step_3_high_tempo_gates": (
                "勝ち動画実測基準（バイパス不可）: ① 全ショット表示尺 0.55〜2.25秒・中央値1.45秒以下・18秒動画で12カット以上（長回し放置は SHOT_TOO_LONG / CUT_DENSITY_TOO_LOW で停止） "
                "② 発話密度 6.8文字/秒以上・総文字数115字以上・無音ゼロ自動連結（voice_speed=1.28、間延び・無音は TEMPO_TOO_SLOW / DEAD_AIR_DETECTED で停止） "
                "③ 単なる手の動き実況ではなく『視聴者の肌悩み・使用場面 → 質感ギャップと変化 → ベネフィット → 商品名CTA』で構成してください。"
            ),
            "allowed_claim_types": sorted(VALID_CLAIM_TYPES),
            "allowed_non_shot_proofs": sorted(ALLOWED_NON_SHOT_PROOFS),
            "allowed_sfx": sorted(ALLOWED_SFX_NAMES),
            "required_events_for_profile": proof_obj["required_events"],
            "allowed_entities_for_profile": proof_obj["allowed_entities"],
            "proves_from_footage": proof_obj["proves"],
            "shoot_request_if_missing": proof_obj["shoot_request"],
        },
        "refs": top_refs,
        "segments": {
            f"{first_aid}.sample_peak": {
                "asset_id": first_aid,
                "range_sec": [0.0, round(first_dur, 2)],
                "entities": ["REPLACE_AFTER_VIEWING_SHEET"],
                "event_spans": {
                    f"REPLACE_{first_req_ev}": [0.0, round(first_dur, 2)]
                },
                "protected_sec": [],
                "verified_by_sheet": False,
            }
        },
        "shots": [
            {
                "id": "s1",
                "segment": f"{first_aid}.sample_peak",
                "src_sec": [0.0, round(first_dur, 2)],
                "speed": DEFAULT_SHOT_SPEED,
                "zoom": 1.15,
                "pan_x": 0.0,
                "pan_y": 0.0,
                "sfx": "drum-japanese2",
                "cta_arrow": False,
            }
        ],
        "lines": [
            {
                "say": "ここに視聴者の悩み場面・見た目ギャップ・実感・商品名CTAを140〜190字（8〜10文）で記入",
                "telop": "ここに{{yellow:強調タグ}}つき\n2行テロップを記入",
                "type": "viewer_question",
                "proof": ["s1"],
            }
        ],
    }

    if not board_path.exists() or args.overwrite:
        save_json(board_path, storyboard_template)
    elif prev_inv_sha and prev_inv_sha != new_inv_sha:
        try:
            old_b = load_json(board_path)
            if isinstance(old_b, dict) and old_b.get("inventory_sha256") != new_inv_sha:
                old_b["status"] = "STALE_REINSPECT_REQUIRED"
                save_json(board_path, old_b)
        except Exception:
            save_json(board_path, storyboard_template)

    summary = {
        "status": "PREPARED",
        "job": job,
        "inventory_sha256": new_inv_sha,
        "product": args.product,
        "proof_profile": proof_id,
        "proof_profile_label": proof_obj["label"],
        "required_events": proof_obj["required_events"],
        "tempo_requirements": {
            "shot_disp_sec_range": [MIN_SHOT_DISP_SEC, MAX_SHOT_DISP_SEC],
            "max_median_shot_sec": MAX_MEDIAN_SHOT_SEC,
            "min_spoken_chars": MIN_TOTAL_SPOKEN_CHARS,
            "min_chars_per_sec": MIN_SPOKEN_CHARS_PER_SEC,
            "default_voice_speed": DEFAULT_VOICE_SPEED,
            "dead_air_tolerance_sec": 0.0,
        },
        "shoot_request_if_missing": proof_obj["shoot_request"],
        "assets_scanned": [
            {
                "asset_id": a["asset_id"],
                "filename": a["filename"],
                "duration_sec": a["duration_sec"],
                "sheet_jpg": a["sheet_jpg"],
            }
            for a in assets_manifest.values()
        ],
        "matched_db_references": [
            {
                "no": m["no"],
                "handle": m["handle"],
                "same_product": m["same_product"],
                "status": m["status"],
                "views": m["views"],
                "duration_sec": m["duration_sec"],
                "screen_note": m["screen_note"],
                "hook_text": m["hook_text"],
                "observation": m["observation"],
                "transfer_roles": m["transfer_roles"],
                "exclude": m["exclude"],
            }
            for m in matches[:4]
        ],
        "edit_single_file": str(board_path),
        "next_command": f"python3 {Path(__file__).resolve()} build {board_path}",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


def sec_to_frames(sec: float) -> int:
    return int(round(float(sec) * FPS))


def frames_to_sec(frames: int) -> float:
    return round(frames / float(FPS), 4)


def auto_wrap_telop(say: str) -> str:
    txt = re.sub(r"[、。．，\.]+", " ", (say or "").strip()).strip()
    txt = re.sub(r"\s+", "\n", txt)
    lines_out: list[str] = []
    for part in txt.split("\n"):
        part = part.strip()
        if not part:
            continue
        plain_p = strip_inline_tags(part)
        if len(plain_p) <= 11:
            lines_out.append(part)
        elif part == plain_p:
            mid = len(part) // 2
            best = mid
            for off in range(0, min(4, mid)):
                for cand in (mid + off, mid - off):
                    if 2 <= cand <= len(part) - 2 and part[cand - 1] in "はがをにでとへもやの、":
                        best = cand
                        break
                else:
                    continue
                break
            lines_out.append(part[:best])
            lines_out.append(part[best:])
        else:
            lines_out.append(part)
    return "\n".join(lines_out[:2])


def split_telop_into_rapid_chunks(telop: str, line_dur_sec: float, explicit_chunks: list[str] | None = None) -> list[tuple[str, float]]:
    """Split >1.95s telops into 2 brisk subtitle beats proportional to spoken character count so text flips every ~0.9-1.5s."""
    if explicit_chunks:
        cleaned = [c.strip() for c in explicit_chunks if str(c).strip()]
        if len(cleaned) >= 2:
            weights = [max(2, count_spoken_chars(c)) for c in cleaned]
            tot_w = sum(weights)
            return [(c, w / tot_w) for c, w in zip(cleaned, weights)]
    if line_dur_sec <= 1.95:
        return [(telop, 1.0)]
    raw_lines = [ln.strip() for ln in telop.splitlines() if ln.strip()]
    if len(raw_lines) >= 2 and sum(count_spoken_chars(x) for x in raw_lines) >= 13:
        mid = len(raw_lines) // 2
        c1 = "\n".join(raw_lines[:mid])
        c2 = "\n".join(raw_lines[mid:])
        w1 = max(2, count_spoken_chars(c1))
        w2 = max(2, count_spoken_chars(c2))
        if w1 >= 4 and w2 >= 4:
            return [(c1, w1 / (w1 + w2)), (c2, w2 / (w1 + w2))]
    return [(telop, 1.0)]


def allocate_exact_frames(weights: list[float], target_total_frames: int, min_frames: int = 15) -> list[int]:
    n = len(weights)
    if n == 0:
        return []
    tot_w = sum(weights) or float(n)
    raw = [max(float(min_frames), (w / tot_w) * target_total_frames) for w in weights]
    scale = target_total_frames / sum(raw)
    scaled = [r * scale for r in raw]
    floors = [max(min_frames, int(math.floor(x))) for x in scaled]
    diff = target_total_frames - sum(floors)
    order = sorted(range(n), key=lambda i: (scaled[i] - floors[i]), reverse=(diff >= 0))
    idx = 0
    while diff != 0 and idx < n * 4:
        k = order[idx % n]
        if diff > 0:
            floors[k] += 1
            diff -= 1
        elif floors[k] > min_frames:
            floors[k] -= 1
            diff += 1
        idx += 1
    if diff != 0:
        floors[-1] = max(min_frames, floors[-1] + diff)
    return floors


def compile_and_audit_storyboard(board_path: Path) -> dict[str, Any]:
    if not board_path.is_file():
        raise FileNotFoundError(f"storyboard.json が見つかりません: {board_path}")

    errors: list[dict[str, str]] = []
    def err(code: str, msg: str) -> None:
        errors.append({"code": code, "message": msg})

    try:
        board = load_json(board_path)
    except Exception as exc:
        err("SCHEMA_TYPE_ERROR", f"JSON構文エラー: {exc}")
        raise ShopAuditError(errors)

    if not isinstance(board, dict):
        err("SCHEMA_TYPE_ERROR", "storyboard.json のルートはオブジェクトである必要があります。")
        raise ShopAuditError(errors)

    work_dir = board_path.resolve().parent
    meta_dir = work_dir / ".shop"
    inv_path = meta_dir / "inventory.json"

    if board.get("version") != 2 or isinstance(board.get("version"), bool):
        err("LEGACY_SCHEMA_BLOCKED", "version: 2 の storyboard.json のみ受け付けます（旧 cuts[] 形式の直接レンダリングは禁止）。")
        raise ShopAuditError(errors)

    if not inv_path.is_file():
        err("PREPARE_REQUIRED", f"{inv_path} が見つかりません。先に `shop.py prepare` を実行して実素材を検品してください。")
        raise ShopAuditError(errors)

    inv = load_json(inv_path)
    actual_inv_sha = sha256_file(inv_path)
    board_inv_sha = str(board.get("inventory_sha256") or "")
    if board_inv_sha != actual_inv_sha:
        err(
            "INVENTORY_STALE",
            "素材台帳（.shop/inventory.json）が更新されているか inventory_sha256 が一致しません。最新の検品シートを確認し、prepare で発行された inventory_sha256 に合わせて再検品してください。",
        )

    profiles_db = load_json(PROOF_PROFILES_PATH)
    locked_proof_id = str(inv.get("proof_profile") or "")
    locked_filming = str(inv.get("filming_profile") or "tabletop")
    locked_offer = str(inv.get("offer") or "none")
    has_longitudinal = bool(inv.get("has_longitudinal_log", False))
    allow_ext_broll = bool(inv.get("allow_external_broll", False))
    locked_verified_claims = set(str(x) for x in (inv.get("verified_claims") or []))

    # Block tampering of prepare constraints inside storyboard.json
    if locked_filming not in VALID_FILMING_PROFILES:
        err("CONSTRAINT_TAMPERED", f"不正な filming_profile: {locked_filming!r}")
    if locked_offer not in VALID_OFFER_MODES:
        err("CONSTRAINT_TAMPERED", f"不正な offer モード: {locked_offer!r}")
    if "proof_profile" in board and board["proof_profile"] != locked_proof_id:
        err("CONSTRAINT_TAMPERED", f"storyboard.json の proof_profile ({board['proof_profile']!r}) が prepare 時点 ({locked_proof_id!r}) から改変されています。")
    if "filming_profile" in board and board["filming_profile"] != locked_filming:
        err("CONSTRAINT_TAMPERED", f"storyboard.json の filming_profile ({board['filming_profile']!r}) が prepare 時点 ({locked_filming!r}) から改変されています。")
    if "offer" in board and board["offer"] != locked_offer:
        err("CONSTRAINT_TAMPERED", f"storyboard.json の offer ({board['offer']!r}) が prepare 時点 ({locked_offer!r}) から改変されています。")
    if board.get("verified_claims"):
        extra_vc = set(str(x) for x in board["verified_claims"]) - locked_verified_claims
        if extra_vc:
            err("CONSTRAINT_TAMPERED", f"prepare 時に未承認の verified_claims {sorted(extra_vc)} を storyboard.json 側で自己付与することは禁止です。")

    voice_speed = parse_finite_float(board.get("voice_speed", DEFAULT_VOICE_SPEED), "voice_speed", err)
    if voice_speed is None:
        voice_speed = DEFAULT_VOICE_SPEED
    elif voice_speed < MIN_VOICE_SPEED - 1e-6 or voice_speed > MAX_VOICE_SPEED + 1e-6:
        err("TEMPO_TOO_SLOW", f"voice_speed={voice_speed} は許可範囲（{MIN_VOICE_SPEED}〜{MAX_VOICE_SPEED}倍速）外です。間延び防止のため {DEFAULT_VOICE_SPEED} 前後にしてください。")

    inter_gap = parse_finite_float(board.get("inter_line_gap_sec", DEFAULT_INTER_LINE_GAP_SEC), "inter_line_gap_sec", err)
    if inter_gap is None:
        inter_gap = DEFAULT_INTER_LINE_GAP_SEC
    elif inter_gap < 0.0 or inter_gap > MAX_INTER_LINE_GAP_SEC + 1e-6:
        err("DEAD_AIR_CONFIG_NG", f"inter_line_gap_sec={inter_gap}s が大きすぎます（無音防止のため 0.00〜{MAX_INTER_LINE_GAP_SEC}s のみ許可）。")

    font_size_f = parse_finite_float(board.get("font_size", 70), "font_size", err)
    font_size = int(round(font_size_f)) if font_size_f is not None else 70
    if font_size < 54 or font_size > 96:
        err("SCHEMA_TYPE_ERROR", f"font_size={font_size} は許可範囲（54〜96px）外です。")

    telop_y_f = parse_finite_float(board.get("telop_y", 1180), "telop_y", err)
    telop_y = int(round(telop_y_f)) if telop_y_f is not None else 1180
    if telop_y < 850 or telop_y > 1420:
        err("SCHEMA_TYPE_ERROR", f"telop_y={telop_y} は安全表示域（850〜1420px）外です。")

    proof_obj = (profiles_db.get("profiles") or {}).get(locked_proof_id)
    if not proof_obj:
        err("NEEDS_PROFILE", f"有効な proof_profile が設定されていません: '{locked_proof_id}'")
        raise ShopAuditError(errors, status="NEEDS_PROFILE")

    status_str = str(board.get("status") or "").strip().upper()
    if status_str == "NEEDS_SHOOT":
        if errors:
            raise ShopAuditError(errors)
        missing = board.get("missing_events") or proof_obj["required_events"]
        req_lines = board.get("shoot_request") or proof_obj["shoot_request"]
        raise ShopAuditError(
            [{"code": "NEEDS_SHOOT", "message": "必須実演カットが未撮影のため書き出しを停止し、撮影依頼を出力します。"}],
            status="NEEDS_SHOOT",
            extra={
                "status": "NEEDS_SHOOT",
                "product": inv.get("product"),
                "proof_profile": locked_proof_id,
                "missing": missing,
                "shoot_request": req_lines,
            },
        )
    if status_str != "READY":
        err("DRAFT_NOT_FINALIZED", f"storyboard.json の status が '{board.get('status')}' のままです。シート目視検品後に 'READY'（素材不足なら 'NEEDS_SHOOT'）へ更新してください。")

    # 1) Validate DB References
    v_by_no, s_by_no = load_verified_db()
    matches_path = meta_dir / "matches.json"
    had_db_matches = True
    if matches_path.is_file():
        had_db_matches = bool((load_json(matches_path).get("matches") or []))
    refs = board.get("refs")
    if not isinstance(refs, list):
        err("SCHEMA_TYPE_ERROR", "refs は配列である必要があります。")
        refs = []
    if not refs and had_db_matches:
        err("REF_NOT_FOUND", "refs が空です。スプシDB（structure_index.v1.json）の参照動画番号と転用イベントを指定してください。")
    for r_item in refs:
        if not isinstance(r_item, dict):
            err("SCHEMA_TYPE_ERROR", f"refs の要素がオブジェクトではありません: {r_item!r}")
            continue
        r_no = r_item.get("no")
        if isinstance(r_no, bool) or not isinstance(r_no, int) or r_no not in s_by_no:
            err("REF_NOT_FOUND", f"参照動画 No.{r_no} は実視聴DB（252本）に存在しません。")
            continue
        s_row = s_by_no[r_no]
        deps = set(s_row.get("observed_dependencies") or [])
        if locked_filming == "tabletop" and not s_row.get("tabletop_candidate"):
            err("REF_INELIGIBLE", f"参照動画 No.{r_no} は顔出し・別空間前提のため tabletop（顔なし卓上）条件では直接採用できません。")
        if ("longitudinal" in deps or "comparison" in deps) and not has_longitudinal:
            err("REF_INELIGIBLE", f"参照動画 No.{r_no} は複数日の継続比較・比較裏付けが前提です。単回撮影素材での経過偽装は禁止です。")
        obs_roles = {e["role"] for e in (s_row.get("events") or [])}
        use_list = r_item.get("use")
        if not isinstance(use_list, list):
            err("SCHEMA_TYPE_ERROR", f"参照動画 No.{r_no} の use は配列である必要があります。")
            use_list = []
        for u_role in use_list:
            if obs_roles and u_role not in obs_roles:
                err("REF_ROLE_UNVERIFIED", f"参照動画 No.{r_no} に '{u_role}' の観察記録はありません（確認済み: {sorted(obs_roles)}）。")
        if "claimed_end_ms" in r_item:
            for ev in (s_row.get("events") or []):
                if ev["end_ms"] is None and r_item["claimed_end_ms"] is not None:
                    err("REF_ROLE_UNVERIFIED", f"参照動画 No.{r_no} の終了時刻未確認イベントに実測終了秒を捏造することは禁止です。")

    # 2) Validate Segments & Event Spans
    inv_assets = inv.get("assets") or {}
    segments = board.get("segments")
    if not isinstance(segments, dict) or not segments:
        err("SEGMENT_UNVERIFIED", "segments がオブジェクトとして定義されていません。")
        segments = {}

    allowed_entities = {x.lower() for x in (proof_obj.get("allowed_entities") or [])}
    global_forbidden = {x.lower() for x in (profiles_db.get("forbidden_global_entities") or [])} | FORBIDDEN_ENTITY_TOKENS
    parsed_segments: dict[str, dict[str, Any]] = {}

    for seg_id, seg in segments.items():
        if not isinstance(seg, dict):
            err("SCHEMA_TYPE_ERROR", f"Segment '{seg_id}' はオブジェクトである必要があります。")
            continue
        aid = str(seg.get("asset_id") or "")
        if aid not in inv_assets:
            err("UNREGISTERED_ASSET", f"Segment '{seg_id}': asset_id '{aid}' は prepare 済みの素材台帳に存在しません。")
            continue
        ameta = inv_assets[aid]
        ap = Path(ameta["path"])
        if not ap.is_file():
            err("ASSET_CHANGED", f"Segment '{seg_id}': 素材ファイルが見つかりません: {ap}")
            continue
        if sha256_file(ap) != ameta["sha256"]:
            err("ASSET_CHANGED", f"Segment '{seg_id}': 素材 '{ap.name}' のSHA256が prepare 検品時から変化しています。")
        if not allow_ext_broll and EXTERNAL_STOCK_HINT_RE.search(str(ap)):
            err("ENTITY_MISMATCH", f"Segment '{seg_id}': 外部フリー素材（{ap.name}）の混入は禁止です。")

        ver_ok = parse_strict_bool(seg.get("verified_by_sheet"), f"Segment '{seg_id}'.verified_by_sheet", err, default=False)
        if not ver_ok:
            err("SEGMENT_UNVERIFIED", f"Segment '{seg_id}': フレームシート目視確認（verified_by_sheet: true）が完了していません。")

        rng_pair = parse_sec_pair(seg.get("range_sec"), f"Segment '{seg_id}'.range_sec", err)
        if not rng_pair:
            continue
        seg_in, seg_out = rng_pair
        if seg_out - seg_in < 0.30 or seg_in < 0 or seg_out > float(ameta["duration_sec"]) + 0.08:
            err("SEGMENT_OUT_OF_RANGE", f"Segment '{seg_id}': range_sec=[{seg_in}, {seg_out}] が元素材尺（0〜{ameta['duration_sec']}s）の範囲外です。")

        raw_ents = seg.get("entities")
        if not isinstance(raw_ents, list):
            err("SCHEMA_TYPE_ERROR", f"Segment '{seg_id}'.entities は配列である必要があります。")
            raw_ents = []
        ents = {str(x).strip().lower() for x in raw_ents if str(x).strip()}
        if not ents or "replace_after_viewing_sheet" in ents:
            err("SEGMENT_UNVERIFIED", f"Segment '{seg_id}': entities が未記入です。")
        elif ents & global_forbidden:
            err("ENTITY_MISMATCH", f"Segment '{seg_id}': 無関係な被写体 {sorted(ents & global_forbidden)} が申告されています。")
        elif not (ents & allowed_entities):
            err("ENTITY_MISMATCH", f"Segment '{seg_id}': entities={sorted(ents)} が商材プロファイル '{locked_proof_id}' の許可被写体と一致しません。")

        ev_spans_raw = seg.get("event_spans")
        ev_spans: dict[str, tuple[float, float]] = {}
        if isinstance(ev_spans_raw, dict) and ev_spans_raw:
            for ev_name, sp_val in ev_spans_raw.items():
                if ev_name.startswith("REPLACE_"):
                    err("SEGMENT_UNVERIFIED", f"Segment '{seg_id}': event_spans に未置換の仮キー '{ev_name}' が残っています。")
                    continue
                sp_pair = parse_sec_pair(sp_val, f"Segment '{seg_id}'.event_spans.{ev_name}", err)
                if sp_pair:
                    ev_in, ev_out = sp_pair
                    if ev_out - ev_in < 0.25 or ev_in < seg_in - 0.05 or ev_out > seg_out + 0.05:
                        err("SEGMENT_OUT_OF_RANGE", f"Segment '{seg_id}': event_spans.{ev_name}=[{ev_in}, {ev_out}] が segment.range_sec=[{seg_in}, {seg_out}] の範囲外または短すぎます。")
                    else:
                        ev_spans[str(ev_name)] = (ev_in, ev_out)
        else:
            err("SEGMENT_UNVERIFIED", f"Segment '{seg_id}': event_spans（各実演イベントの [開始秒, 終了秒] マップ）の指定が必須です。")

        prot_list: list[tuple[float, float]] = []
        raw_prot = seg.get("protected_sec", [])
        if not isinstance(raw_prot, list):
            err("SCHEMA_TYPE_ERROR", f"Segment '{seg_id}'.protected_sec は配列である必要があります。")
            raw_prot = []
        for p_i, p_val in enumerate(raw_prot):
            pp = parse_sec_pair(p_val, f"Segment '{seg_id}'.protected_sec[{p_i}]", err)
            if pp:
                if pp[1] <= pp[0] or pp[0] < seg_in - 0.05 or pp[1] > seg_out + 0.05:
                    err("SEGMENT_OUT_OF_RANGE", f"Segment '{seg_id}': protected_sec[{p_i}]={list(pp)} が segment.range_sec 外です。")
                else:
                    prot_list.append(pp)

        parsed_segments[seg_id] = {
            "asset_id": aid,
            "ameta": ameta,
            "range_sec": (seg_in, seg_out),
            "entities": ents,
            "event_spans": ev_spans,
            "protected_sec": prot_list,
        }

    # 3) Validate Shots (High-Tempo Peak Micro-Actions + Event Span Containment + Anti-Repeat)
    shots = board.get("shots")
    if not isinstance(shots, list) or not shots:
        err("SHOTS_EMPTY", "shots が空または配列ではありません。")
        shots = []

    compiled_shots: list[dict[str, Any]] = []
    covered_events: set[str] = set()
    cur_frame = 0
    shot_by_id: dict[str, dict[str, Any]] = {}
    seen_shot_ids: set[str] = set()

    for idx, sh in enumerate(shots, start=1):
        if not isinstance(sh, dict):
            err("SCHEMA_TYPE_ERROR", f"shots[{idx - 1}] はオブジェクトである必要があります。")
            continue
        sid = str(sh.get("id") or "").strip()
        if not sid:
            err("SCHEMA_TYPE_ERROR", f"shots[{idx - 1}]: id が空です。")
            continue
        if sid in seen_shot_ids:
            err("DUPLICATE_SHOT_ID", f"Shot id '{sid}' が重複しています。")
            continue
        seen_shot_ids.add(sid)

        seg_id = str(sh.get("segment") or "")
        if seg_id not in parsed_segments:
            err("SEGMENT_UNVERIFIED", f"Shot '{sid}': 有効な segment '{seg_id}' が見つかりません。")
            continue
        pseg = parsed_segments[seg_id]
        aid = pseg["asset_id"]
        ameta = pseg["ameta"]
        seg_in, seg_out = pseg["range_sec"]

        raw_src = sh.get("src_sec") if "src_sec" in sh else [seg_in, seg_out]
        src_pair = parse_sec_pair(raw_src, f"Shot '{sid}'.src_sec", err)
        if not src_pair:
            continue
        in_s, out_s = src_pair
        raw_dur = out_s - in_s
        if raw_dur < 0.35:
            err("SEGMENT_OUT_OF_RANGE", f"Shot '{sid}': 元素材区間 {raw_dur:.2f}s が短すぎます（0.35s以上必要）。")
            continue
        if in_s < seg_in - 0.05 or out_s > seg_out + 0.05 or out_s > float(ameta["duration_sec"]) + 0.08:
            err("SEGMENT_OUT_OF_RANGE", f"Shot '{sid}': src_sec=[{in_s}, {out_s}] が segment '{seg_id}' ({seg_in}〜{seg_out}s) の範囲外です。")

        sh_speed = parse_finite_float(sh.get("speed", DEFAULT_SHOT_SPEED), f"Shot '{sid}'.speed", err)
        if sh_speed is None:
            continue
        if sh_speed < MIN_SHOT_SPEED - 1e-6 or sh_speed > MAX_SHOT_SPEED + 1e-6:
            err("SCHEMA_TYPE_ERROR", f"Shot '{sid}': speed={sh_speed} は許可範囲（{MIN_SHOT_SPEED}〜{MAX_SHOT_SPEED}倍）外です。")
            continue

        disp_dur = raw_dur / sh_speed
        if disp_dur < MIN_SHOT_DISP_SEC - 0.02:
            err("SHOT_TOO_SHORT", f"Shot '{sid}': 表示尺 {disp_dur:.2f}s が短すぎます（{MIN_SHOT_DISP_SEC}s以上にしてください）。")
        if disp_dur > MAX_SHOT_DISP_SEC + 0.02:
            err(
                "SHOT_TOO_LONG",
                f"Shot '{sid}': 表示尺 {disp_dur:.2f}s が上限 {MAX_SHOT_DISP_SEC}s を超えて間延びしています。"
                "手元の待機秒を削り、動作ピークごとに1.0〜1.6秒前後の別ショットへ分割してください。",
            )

        for p_in, p_out in pseg["protected_sec"]:
            overlaps = min(out_s, p_out) - max(in_s, p_in) > 0.05
            if overlaps and (in_s > p_in + 0.05 or out_s < p_out - 0.05):
                err(
                    "ACTION_TRUNCATED",
                    f"Shot '{sid}': 保護された物理動作 [{p_in}〜{p_out}s] の途中で映像が切断されています（現在 [{in_s}〜{out_s}s]）。",
                )

        shot_events: list[str] = []
        for ev_name, (ev_in, ev_out) in pseg["event_spans"].items():
            ov = min(out_s, ev_out) - max(in_s, ev_in)
            if in_s <= ev_in + 0.05 and out_s >= ev_out - 0.05:
                shot_events.append(ev_name)
            elif ov > 0.05:
                err(
                    "ACTION_TRUNCATED",
                    f"Shot '{sid}': 実演イベント '{ev_name}' ([{ev_in}〜{ev_out}s]) が途中で切断されています（現在 [{in_s}〜{out_s}s]）。",
                )

        if not shot_events:
            err("EVENT_NOT_SUPPORTED", f"Shot '{sid}': src_sec=[{in_s}, {out_s}] が segment '{seg_id}' のどの event_spans も完了まで含んでいません。")
        covered_events.update(shot_events)

        z_val = parse_finite_float(sh.get("zoom", 1.0), f"Shot '{sid}'.zoom", err)
        px_val = parse_finite_float(sh.get("pan_x", 0.0), f"Shot '{sid}'.pan_x", err)
        py_val = parse_finite_float(sh.get("pan_y", 0.0), f"Shot '{sid}'.pan_y", err)
        cta_bool = parse_strict_bool(sh.get("cta_arrow"), f"Shot '{sid}'.cta_arrow", err, default=False)
        raw_sfx = sh.get("sfx")
        sfx_name = ""
        if raw_sfx is not None:
            if not isinstance(raw_sfx, str):
                err("SCHEMA_TYPE_ERROR", f"Shot '{sid}'.sfx は文字列である必要があります。")
            else:
                sfx_name = raw_sfx.strip()
                if sfx_name and sfx_name not in ALLOWED_SFX_NAMES:
                    err("SCHEMA_TYPE_ERROR", f"Shot '{sid}': sfx='{sfx_name}' は未登録です（許可: {sorted(ALLOWED_SFX_NAMES)}）。")

        if z_val is None or px_val is None or py_val is None:
            continue
        if z_val < 1.0 - 1e-6 or z_val > 2.0 + 1e-6:
            err("ZOOM_OUT_OF_RANGE", f"Shot '{sid}': zoom={z_val} は許可範囲（1.0〜2.0倍）外です。")
        if abs(px_val) > 1.0 + 1e-6 or abs(py_val) > 1.0 + 1e-6:
            err("SCHEMA_TYPE_ERROR", f"Shot '{sid}': pan_x/pan_y は -1.0〜1.0 の範囲で指定してください。")

        n_frames = max(16, sec_to_frames(disp_dur))
        c_shot = {
            "id": sid,
            "segment_id": seg_id,
            "asset_id": aid,
            "source_path": ameta["path"],
            "in_sec": round(in_s, 4),
            "out_sec": round(out_s, 4),
            "raw_duration_sec": round(raw_dur, 4),
            "base_speed": round(sh_speed, 4),
            "planned_disp_sec": round(disp_dur, 4),
            "duration_frames": n_frames,
            "duration_sec": frames_to_sec(n_frames),
            "timeline_start_frame": cur_frame,
            "timeline_end_frame": cur_frame + n_frames,
            "timeline_start_sec": frames_to_sec(cur_frame),
            "timeline_end_sec": frames_to_sec(cur_frame + n_frames),
            "zoom": z_val,
            "pan_x": px_val,
            "pan_y": py_val,
            "sfx": sfx_name,
            "cta_arrow": cta_bool,
            "events": shot_events,
        }
        cur_frame += n_frames
        compiled_shots.append(c_shot)
        shot_by_id[sid] = c_shot

    planned_total_frames = cur_frame
    planned_total_sec = frames_to_sec(planned_total_frames)

    # Anti-repetition checks: block BOTH duplicate overlapping interval reuse AND A->B->A->B ping-pong!
    for i in range(len(compiled_shots)):
        for j in range(i + 1, len(compiled_shots)):
            si, sj = compiled_shots[i], compiled_shots[j]
            if si["asset_id"] == sj["asset_id"]:
                ov = max(0.0, min(si["out_sec"], sj["out_sec"]) - max(si["in_sec"], sj["in_sec"]))
                min_len = max(0.1, min(si["raw_duration_sec"], sj["raw_duration_sec"]))
                if ov / min_len >= 0.35:
                    err(
                        "DUPLICATE_INTERVAL_REUSE",
                        f"Shot '{si['id']}' と '{sj['id']}' が同一素材 '{si['asset_id']}' の重複秒区間（[{si['in_sec']}〜{si['out_sec']}s] / [{sj['in_sec']}〜{sj['out_sec']}s]）を使い回しています。",
                    )
    if len(compiled_shots) >= 4:
        for i in range(len(compiled_shots) - 3):
            a, b, c, d = compiled_shots[i : i + 4]
            if a["asset_id"] == c["asset_id"] and b["asset_id"] == d["asset_id"] and a["asset_id"] != b["asset_id"]:
                err("PINGPONG_REPETITION", "同じ2素材の往復反復（A→B→A→B）が検出されました。")
                break

    # Required physical demonstration events check BEFORE tempo density errors so genuinely missing footage returns NEEDS_SHOOT!
    req_events = set(proof_obj.get("required_events") or [])
    missing_req = sorted(req_events - covered_events)
    hard_tamper_codes = {
        "INVENTORY_STALE", "CONSTRAINT_TAMPERED", "SCHEMA_TYPE_ERROR",
        "UNREGISTERED_ASSET", "ASSET_CHANGED", "ENTITY_MISMATCH",
        "SEGMENT_UNVERIFIED", "SEGMENT_OUT_OF_RANGE", "ACTION_TRUNCATED",
        "DUPLICATE_SHOT_ID", "DUPLICATE_INTERVAL_REUSE", "PINGPONG_REPETITION", "ZOOM_OUT_OF_RANGE",
    }
    has_tamper = any(e["code"] in hard_tamper_codes for e in errors)
    if missing_req and not has_tamper:
        raise ShopAuditError(
            [{"code": "NEEDS_SHOOT", "message": f"商材プロファイル '{locked_proof_id}' に必須の実演イベント {missing_req} が採用映像区間（shots）に含まれていません。"}],
            status="NEEDS_SHOOT",
            extra={
                "status": "NEEDS_SHOOT",
                "product": inv.get("product"),
                "proof_profile": locked_proof_id,
                "missing": missing_req,
                "shoot_request": proof_obj["shoot_request"],
            },
        )
    elif missing_req:
        err("EVENT_NOT_SUPPORTED", f"商材プロファイル '{locked_proof_id}' の必須実演イベント {missing_req} が不足しています。")

    # Hard Visual Cut Density & Cadence Gates (blocks 3-shot 16s uncut home videos!)
    if compiled_shots:
        if planned_total_sec < MIN_TOTAL_VIDEO_SEC or planned_total_sec > MAX_TOTAL_VIDEO_SEC:
            err(
                "VIDEO_DURATION_OUT_OF_RANGE",
                f"映像総尺 {planned_total_sec:.2f}s が推奨範囲（{MIN_TOTAL_VIDEO_SEC}〜{MAX_TOTAL_VIDEO_SEC}s）外です。",
            )
        min_required_shots = max(9, int(math.ceil(planned_total_sec / MAX_AVG_SHOT_SEC_FOR_COUNT)))
        if len(compiled_shots) < min_required_shots:
            err(
                "CUT_DENSITY_TOO_LOW",
                f"カット数が少なすぎます（現在 {len(compiled_shots)}カット / 総尺 {planned_total_sec:.1f}s、最低 {min_required_shots}カット必要）。"
                "長回しで1カットを引っ張らず、箱・容器・スポイト引き抜き・滴下・塗り広げ・ツヤ・ラベル等の各動作ピークを1.0〜1.6秒刻みでテンポ良く切り替えてください。",
            )
        med_shot = statistics.median(s["duration_sec"] for s in compiled_shots)
        if med_shot > MAX_MEDIAN_SHOT_SEC + 0.02:
            err(
                "TEMPO_TOO_SLOW",
                f"ショット尺の中央値 {med_shot:.2f}s が遅すぎます（上限 {MAX_MEDIAN_SHOT_SEC}s、勝ち動画実測中央値 0.97〜1.35s）。",
            )

    # 4) Validate Lines (Persuasion Density, Compliance, Proof Allowlist)
    raw_lines = board.get("lines")
    if not isinstance(raw_lines, list) or not raw_lines:
        err("LINES_EMPTY", "lines（発話・テロップ設計）が空または配列ではありません。")
        raw_lines = []

    compiled_lines: list[dict[str, Any]] = []
    total_spoken_chars = 0
    play_by_play_hits = 0
    non_obs_persuasion_types: set[str] = set()
    prev_manual_end = -1.0

    for l_idx, ln in enumerate(raw_lines, start=1):
        if not isinstance(ln, dict):
            err("SCHEMA_TYPE_ERROR", f"Line {l_idx} はオブジェクトである必要があります。")
            continue

        if "at_sec" in ln and ln["at_sec"] is not None:
            at_pair = parse_sec_pair(ln["at_sec"], f"Line {l_idx}.at_sec", err)
            if at_pair:
                if at_pair[0] < 0 or at_pair[1] <= at_pair[0]:
                    err("SCHEMA_TYPE_ERROR", f"Line {l_idx}: at_sec={list(at_pair)} の開始・終了秒が不正です。")
                elif at_pair[0] < prev_manual_end - 0.04:
                    err("LINE_OVERLAP", f"Line {l_idx}: at_sec={list(at_pair)} が前の発話と重複しています。")
                prev_manual_end = at_pair[1]

        say = str(ln.get("say") or "").strip()
        telop = str(ln.get("telop") or "").strip() or auto_wrap_telop(say)
        raw_chunks = ln.get("telop_chunks")
        explicit_chunks: list[str] | None = None
        if raw_chunks is not None:
            if not isinstance(raw_chunks, list) or not all(isinstance(x, str) for x in raw_chunks):
                err("SCHEMA_TYPE_ERROR", f"Line {l_idx}.telop_chunks は文字列配列である必要があります。")
            else:
                explicit_chunks = [x.strip() for x in raw_chunks if x.strip()]

        ctype = str(ln.get("type") or "").strip()
        raw_proofs = ln.get("proof")
        if not isinstance(raw_proofs, list):
            err("SCHEMA_TYPE_ERROR", f"Line {l_idx}.proof は配列である必要があります。")
            raw_proofs = []
        proofs = [str(x).strip() for x in raw_proofs if str(x).strip()]

        if not say or "ここに" in say[:6]:
            err("CLAIM_UNSUPPORTED", f"Line {l_idx}: say（発話文）が未記入または仮テキストです。")
        if ctype not in VALID_CLAIM_TYPES:
            err("CLAIM_UNSUPPORTED", f"Line {l_idx}: type '{ctype}' は無効です（許可: {sorted(VALID_CLAIM_TYPES)}）。")
        if not proofs:
            err("CLAIM_UNSUPPORTED", f"Line {l_idx}: proof が空です。")

        c_len = count_spoken_chars(say)
        total_spoken_chars += c_len
        if PLAY_BY_PLAY_CLICHE_RE.search(say):
            play_by_play_hits += 1
        if ctype in {"viewer_question", "speaker_experience", "attributed_review", "product_fact"}:
            non_obs_persuasion_types.add(ctype)

        shot_proof_ids: list[str] = []
        for pf in proofs:
            if pf in shot_by_id:
                shot_proof_ids.append(pf)
            elif pf in ALLOWED_NON_SHOT_PROOFS:
                if pf == "offer.verified_terms" and locked_offer != "verified_sale":
                    err("OFFER_UNVERIFIED", f"Line {l_idx}: offer='none' のため proof='offer.verified_terms' は使用できません。")
            else:
                err("CLAIM_UNSUPPORTED", f"Line {l_idx}: proof '{pf}' は実在する shot_id でも許可済み根拠キー {sorted(ALLOWED_NON_SHOT_PROOFS)} でもありません。")

        if ctype in {"visual_observation", "visual_impression", "cta"} and not shot_proof_ids:
            err("CLAIM_UNSUPPORTED", f"Line {l_idx} (type='{ctype}'): 画面実演と紐づく shot_id を proof に含めてください。")

        plain_telop = strip_inline_tags(telop)
        for fld_lbl, txt in (("say", say), ("telop", plain_telop)):
            m_ph = PHARMA_NG_RE.search(txt)
            if m_ph:
                err("PHARMA_NG", f"Line {l_idx} ({fld_lbl}): 薬機法/景表法NG表現 '{m_ph.group(0)}' は禁止です。")
            if DISCLAIMER_NG_RE.search(txt):
                err("DISCLAIMER_NG", f"Line {l_idx} ({fld_lbl}): '個人の感想です' 等の逃げ注記は禁止です。")
            m_sp = SPEC_RECITATION_RE.search(txt)
            if m_sp:
                err("SPEC_RECITATION_NG", f"Line {l_idx} ({fld_lbl}): カタログ的な成分数・フリー処方読み上げ（'{m_sp.group(0)}'）は禁止です。")
            if locked_offer == "none" and (ctype == "offer" or OFFER_WORD_RE.search(txt)):
                err("OFFER_UNVERIFIED", f"Line {l_idx} ({fld_lbl}): offer='none'（通常期）にもかかわらず未確認のセール・割引表現が含まれています: '{txt}'")
            if not has_longitudinal and LONGITUDINAL_WORD_RE.search(txt):
                err("CLAIM_UNSUPPORTED", f"Line {l_idx} ({fld_lbl}): 継続日数記録がない状態で日数経過を主張しています: '{txt}'")
            if RANKING_WORD_RE.search(txt) and "ranking_source_and_period_verified" not in locked_verified_claims:
                err("CLAIM_UNSUPPORTED", f"Line {l_idx} ({fld_lbl}): prepare 時に検証されていないNo.1/第1位主張は禁止です。")
            if FAST_DRY_RE.search(txt) and "drying_time_measured" not in locked_verified_claims:
                err("CLAIM_UNSUPPORTED", f"Line {l_idx} ({fld_lbl}): 乾燥時間の実測根拠（drying_time_measured）なしでの速乾秒数主張は禁止です。")
            if BEDDING_RE.search(txt) and "bedding_contact_tested" not in locked_verified_claims:
                err("CLAIM_UNSUPPORTED", f"Line {l_idx} ({fld_lbl}): 寝具接触の実測根拠（bedding_contact_tested）なしでの寝具非付着断定は禁止です。")

        compiled_lines.append({
            "index": l_idx,
            "say": say,
            "spoken_chars": c_len,
            "telop": telop,
            "telop_chunks": explicit_chunks,
            "type": ctype,
            "proof": proofs,
            "shot_proof_ids": shot_proof_ids,
        })

    # Hard Script Density & Anti-Boring Play-by-Play Gates!
    if compiled_lines and planned_total_sec > 0:
        planned_cps = total_spoken_chars / planned_total_sec
        if total_spoken_chars < MIN_TOTAL_SPOKEN_CHARS or planned_cps < 6.0:
            err(
                "SCRIPT_TOO_SPARSE",
                f"情報密度が低すぎます（現在 {total_spoken_chars}文字 / 映像 {planned_total_sec:.1f}s = {planned_cps:.2f}文字/秒）。"
                f"無音や間延びを防ぐため、勝ち動画基準（{MIN_TOTAL_SPOKEN_CHARS}文字以上・7.5〜9.2文字/秒）の濃密な口語台本にしてください。",
            )
        if play_by_play_hits >= 3:
            err(
                "PLAY_BY_PLAY_BORING_SCRIPT",
                f"手元の動きをそのまま実況するだけの退屈な台詞（'指で伸ばすと' '手を傾けると' 等）が {play_by_play_hits}箇所あります。"
                "画面を見れば分かる手の動作説明を減らし、視聴者が自分事化できる使用場面・肌悩み・質感の驚きと使用後の心地よさを語ってください。",
            )
        if len(non_obs_persuasion_types) < 2:
            err(
                "BUYER_CONTEXT_MISSING",
                "見た目の描写だけで購入動機（視聴者の悩み場面・使用感の体験・商品特性）が不足しています。"
                "viewer_question / speaker_experience / attributed_review / product_fact から2種類以上を組み込んでください。",
            )

    if errors:
        raise ShopAuditError(errors)

    return {
        "schema": "shop.compiled.v2",
        "board_path": str(board_path.resolve()),
        "board_sha256": sha256_file(board_path),
        "inventory_sha256": actual_inv_sha,
        "job": str(board.get("job") or inv["job"]),
        "product": str(inv["product"]),
        "proof_profile": locked_proof_id,
        "filming_profile": locked_filming,
        "offer": locked_offer,
        "voice": str(board.get("voice") or "ja-JP-NanamiNeural"),
        "voice_speed": round(voice_speed, 3),
        "inter_line_gap_sec": round(inter_gap, 4),
        "telop_y": telop_y,
        "font_size": font_size,
        "total_spoken_chars": total_spoken_chars,
        "planned_total_frames": planned_total_frames,
        "planned_total_sec": planned_total_sec,
        "refs": refs,
        "shots": compiled_shots,
        "lines": compiled_lines,
    }


def synthesize_pack_and_lock_timeline(compiled: dict[str, Any], tmp_dir: Path, require_tts: bool = True) -> dict[str, Any]:
    """
    Synthesizes each line at brisk `voice_speed` (default 1.28x) with leading/trailing/internal dead-air stripped,
    packs lines continuously with `inter_line_gap_sec` (default 0.04s = ZERO dead air!),
    locks the 30fps visual shot timeline to the exact packed audio frame count,
    and verifies temporal alignment between every visual/CTA line and its proof shots!
    """
    import render_video as rv

    lines = compiled["lines"]
    voice = compiled["voice"]
    v_speed = compiled["voice_speed"]
    gap_sec = compiled["inter_line_gap_sec"]
    has_edge = shutil.which("edge-tts") is not None
    if require_tts and not has_edge:
        raise ShopAuditError([{
            "code": "TTS_ENGINE_MISSING",
            "message": "edge-tts が見つからないため `01_voice_effect.mp4` のガイド音声を生成できません（無音での偽装PASSを防止するため停止しました）。`pip install edge-tts` を導入してください。",
        }])

    cur_sec = 0.03
    packed_lines: list[dict[str, Any]] = []
    for ln in lines:
        idx = ln["index"]
        wav_path = tmp_dir / f"line_{idx:02d}.wav"
        measured_mode = "estimated_audit_only"
        est_sec = round(max(0.45, ln["spoken_chars"] / (6.7 * v_speed) + 0.08), 3)
        actual_sec = est_sec

        if has_edge:
            raw_reading = ln["say"].replace("。", "、").replace("\n", "、").strip()
            reading = rv.apply_tts_pronunciation_fixes(re.sub(r"[ 　]+", "", raw_reading))
            raw_mp3 = tmp_dir / f"line_{idx:02d}_raw.mp3"
            rv.run(["edge-tts", "--voice", voice, "--text", reading, "--write-media", str(raw_mp3)])
            af_chain = (
                "silenceremove=start_periods=1:start_silence=0.015:start_threshold=-40dB"
                ":stop_periods=-1:stop_duration=0.14:stop_threshold=-42dB,"
                "areverse,silenceremove=start_periods=1:start_silence=0.015:start_threshold=-40dB,areverse,"
                f"atempo={v_speed:.4f}"
            )
            rv.run([
                "ffmpeg", "-y", "-v", "error", "-i", str(raw_mp3),
                "-af", af_chain, "-ar", "48000", "-ac", "1", "-c:a", "pcm_f32le", str(wav_path),
            ])
            actual_sec = round(rv.ffprobe_duration(str(wav_path)), 4)
            measured_mode = "edge_tts_measured"
            if actual_sec <= 0.08:
                raise ShopAuditError([{"code": "TTS_AUDIO_EMPTY", "message": f"Line {idx}: 生成された音声が空（{actual_sec}s）です。"}])

        st_sec = round(cur_sec, 4)
        en_sec = round(st_sec + actual_sec, 4)
        cur_sec = en_sec + gap_sec
        packed_lines.append({
            **ln,
            "wav_path": str(wav_path) if wav_path.is_file() else "",
            "voice_sec": round(actual_sec, 4),
            "start_sec": st_sec,
            "end_sec": en_sec,
            "voice_measurement": measured_mode,
        })

    voice_end_sec = packed_lines[-1]["end_sec"]
    target_total_sec = round(voice_end_sec + 0.12, 4)
    target_total_frames = max(len(compiled["shots"]) * 16, sec_to_frames(target_total_sec))
    locked_total_sec = frames_to_sec(target_total_frames)

    # Check actual spoken character density!
    actual_cps = compiled["total_spoken_chars"] / max(0.5, locked_total_sec)
    sync_errors: list[dict[str, str]] = []
    if actual_cps < MIN_SPOKEN_CHARS_PER_SEC:
        sync_errors.append({
            "code": "TEMPO_TOO_SLOW",
            "message": (
                f"発話テンポが遅すぎます（実測 {actual_cps:.2f}文字/秒 < 基準 {MIN_SPOKEN_CHARS_PER_SEC}文字/秒、"
                f"{compiled['total_spoken_chars']}文字 / {locked_total_sec:.2f}s）。"
                "冗長な間や記号を減らすか voice_speed を 1.28〜1.35 に上げてください。"
            ),
        })

    planned_sec = compiled["planned_total_sec"]
    ratio = planned_sec / max(0.5, locked_total_sec)
    if ratio < 0.78 or ratio > 1.26:
        sync_errors.append({
            "code": "AV_DURATION_MISMATCH",
            "message": (
                f"連続音声の総尺（{locked_total_sec:.2f}s / {compiled['total_spoken_chars']}文字）と"
                f"設計ショット総尺（{planned_sec:.2f}s / {len(compiled['shots'])}カット）が乖離しています（比率 {ratio:.2f}）。"
                f"無音や不自然な伸縮を防ぐため、ショット合計尺を {locked_total_sec:.1f}s±20% に合わせるか台詞量を調整してください。"
            ),
        })
        raise ShopAuditError(sync_errors)

    # Proportionally lock shots to exact `target_total_frames` without dropping a single frame of [in_sec, out_sec]
    weights = [s["planned_disp_sec"] for s in compiled["shots"]]
    alloc_frames = allocate_exact_frames(weights, target_total_frames, min_frames=16)

    locked_shots: list[dict[str, Any]] = []
    locked_shot_by_id: dict[str, dict[str, Any]] = {}
    cf = 0
    for sh, nf in zip(compiled["shots"], alloc_frames):
        d_sec = frames_to_sec(nf)
        eff_speed = round(sh["raw_duration_sec"] / max(0.2, d_sec), 4)
        if d_sec > MAX_SHOT_DISP_SEC + 0.12:
            sync_errors.append({
                "code": "SHOT_TOO_LONG",
                "message": f"Shot '{sh['id']}': 音声同期後の表示尺が {d_sec:.2f}s となり上限 {MAX_SHOT_DISP_SEC}s を超過しています。ショットを分割してください。",
            })
        if eff_speed < 0.82 or eff_speed > 1.75:
            sync_errors.append({
                "code": "SHOT_SPEED_UNNATURAL",
                "message": f"Shot '{sh['id']}': 音声同期後の実効再生速度が {eff_speed:.2f}x となり不自然です（許可: 0.85〜1.70x）。src_sec の長さを調整してください。",
            })
        l_sh = {
            **sh,
            "effective_speed": eff_speed,
            "duration_frames": nf,
            "duration_sec": d_sec,
            "timeline_start_frame": cf,
            "timeline_end_frame": cf + nf,
            "timeline_start_sec": frames_to_sec(cf),
            "timeline_end_sec": frames_to_sec(cf + nf),
        }
        cf += nf
        locked_shots.append(l_sh)
        locked_shot_by_id[l_sh["id"]] = l_sh

    med_locked_shot = round(statistics.median(s["duration_sec"] for s in locked_shots), 3)
    if med_locked_shot > MAX_MEDIAN_SHOT_SEC + 0.02:
        sync_errors.append({
            "code": "TEMPO_TOO_SLOW",
            "message": (
                f"音声同期後のショット尺中央値が {med_locked_shot:.2f}s となり上限 {MAX_MEDIAN_SHOT_SEC}s を超過しています。"
                "1.5秒前後のテンポを保つため、カット数を2〜3個増やして各動作ピークを小気味よく切り替えてください。"
            ),
        })

    # Assign exact frame windows and rapid subtitle chunks to packed lines, and verify >=50% temporal proof overlap!
    cta_intervals_f: list[tuple[int, int]] = []
    final_lines: list[dict[str, Any]] = []
    for i, pl in enumerate(packed_lines):
        st_f = sec_to_frames(pl["start_sec"])
        next_st_f = sec_to_frames(packed_lines[i + 1]["start_sec"]) if i + 1 < len(packed_lines) else target_total_frames
        en_f = min(target_total_frames, max(st_f + 6, next_st_f))
        st_s = frames_to_sec(st_f)
        en_s = frames_to_sec(en_f)
        win_s = max(0.2, en_s - st_s)

        chunks_spec = split_telop_into_rapid_chunks(pl["telop"], win_s, pl.get("telop_chunks"))
        chunk_frames = allocate_exact_frames([w for _, w in chunks_spec], en_f - st_f, min_frames=6)
        sub_chunks: list[dict[str, Any]] = []
        c_cur = st_f
        for (c_txt, _), c_nf in zip(chunks_spec, chunk_frames):
            sub_chunks.append({
                "text": c_txt,
                "start_frame": c_cur,
                "end_frame": c_cur + c_nf,
                "start_sec": frames_to_sec(c_cur),
                "end_sec": frames_to_sec(c_cur + c_nf),
            })
            c_cur += c_nf

        ref_shots = [locked_shot_by_id[pid] for pid in pl["shot_proof_ids"] if pid in locked_shot_by_id]
        if pl["type"] in {"visual_observation", "visual_impression", "cta"}:
            total_ov_f = sum(
                max(0, min(en_f, cs["timeline_end_frame"]) - max(st_f, cs["timeline_start_frame"]))
                for cs in ref_shots
            )
            min_req_ov_f = max(4, int(round((en_f - st_f) * 0.50)))
            overlapping = [
                cs for cs in ref_shots
                if min(en_f, cs["timeline_end_frame"]) - max(st_f, cs["timeline_start_frame"]) >= 4
            ]
            if total_ov_f < min_req_ov_f:
                ref_desc = ", ".join(
                    f"{cs['id']}[{cs['timeline_start_sec']:.2f}〜{cs['timeline_end_sec']:.2f}s]"
                    for cs in ref_shots
                )
                sync_errors.append({
                    "code": "CLAIM_UNSUPPORTED",
                    "message": (
                        f"Line {pl['index']} (type='{pl['type']}', 発話区間 [{st_s:.2f}〜{en_s:.2f}s]) と "
                        f"proof ショット ({ref_desc}) の重なりが不足しています（50%以上の時間一致が必要）。台詞順または proof の shot_id を映像タイミングに揃えてください。"
                    ),
                })
            elif pl["type"] == "cta" and not any("product_identified" in cs["events"] for cs in overlapping):
                sync_errors.append({
                    "code": "CTA_MISMATCH",
                    "message": f"Line {pl['index']} (type='cta', [{st_s:.2f}〜{en_s:.2f}s]): 購入誘導区間に 'product_identified' ショットが重なっていません。",
                })

        if pl["type"] == "cta":
            cta_intervals_f.append((st_f, en_f))

        final_lines.append({
            **pl,
            "start_frame": st_f,
            "end_frame": en_f,
            "disp_start_sec": st_s,
            "disp_end_sec": en_s,
            "subtitle_chunks": sub_chunks,
        })

    for cs in locked_shots:
        if cs["cta_arrow"]:
            if cs["timeline_start_frame"] < int(target_total_frames * 0.60):
                sync_errors.append({
                    "code": "CTA_MISMATCH",
                    "message": f"Shot '{cs['id']}': 購入誘導の白矢印（cta_arrow）が前半/中盤（{cs['timeline_start_sec']:.1f}s）からフライング表示されています。",
                })
            overlaps_cta = any(
                min(cs["timeline_end_frame"], ce) > max(cs["timeline_start_frame"], cst)
                for cst, ce in cta_intervals_f
            )
            if not overlaps_cta:
                sync_errors.append({
                    "code": "CTA_MISMATCH",
                    "message": f"Shot '{cs['id']}': type='cta' の購入案内がない区間（[{cs['timeline_start_sec']:.2f}〜{cs['timeline_end_sec']:.2f}s]）に cta_arrow が設定されています。",
                })

    if sync_errors:
        raise ShopAuditError(sync_errors)

    return {
        **compiled,
        "total_frames": target_total_frames,
        "total_duration_sec": locked_total_sec,
        "measured_chars_per_sec": round(actual_cps, 2),
        "measured_median_shot_sec": round(statistics.median(s["duration_sec"] for s in locked_shots), 3),
        "shots": locked_shots,
        "lines": final_lines,
    }


def render_locked_outputs(compiled: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    import render_video as rv

    out_dir.mkdir(parents=True, exist_ok=True)
    font_path = rv.detect_jp_font("")
    board_dir = Path(compiled["board_path"]).resolve().parent

    with tempfile.TemporaryDirectory(prefix="shop_build_") as tmp_s:
        tmp = Path(tmp_s)
        locked = synthesize_pack_and_lock_timeline(compiled, tmp, require_tts=True)
        total_frames = locked["total_frames"]
        total_sec = locked["total_duration_sec"]
        voice_lines = locked["lines"]

        # 1) Render each shot at EXACT locked 30fps frame count with brisk setpts speed (preserving 100% of [in_sec, out_sec]!)
        shot_list_txt = tmp / "shots.txt"
        arrow_png = tmp / "cta_arrow.png"
        if any(s["cta_arrow"] for s in locked["shots"]):
            rv.render_builtin_cta_arrow_png(str(arrow_png))

        v_enc_sdr = [
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
        ]

        with open(shot_list_txt, "w", encoding="utf-8") as sf:
            for idx, sh in enumerate(locked["shots"], start=1):
                shot_mp4 = tmp / f"shot_{idx:02d}.mp4"
                z_v = sh["zoom"]
                sw_v = int(1080 * z_v // 2) * 2
                sh_v = int(1920 * z_v // 2) * 2
                cx_expr = f"(iw-1080)*{(0.5 + 0.5 * sh['pan_x']):.4f}"
                cy_expr = f"(ih-1920)*{(0.5 + 0.5 * sh['pan_y']):.4f}"
                pts_mult = 1.0 / max(0.2, sh["effective_speed"])
                base_chain = (
                    f"setpts={pts_mult:.6f}*PTS,fps={FPS},"
                    f"scale={sw_v}:{sh_v}:force_original_aspect_ratio=increase,"
                    f"crop=1080:1920:'{cx_expr}':'{cy_expr}',setsar=1,"
                    f"scale=in_range=auto:out_range=tv,format=yuv420p,"
                    f"setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
                )
                n_f = sh["duration_frames"]
                dur_s = sh["duration_sec"]
                raw_span = sh["raw_duration_sec"]
                if sh["cta_arrow"] and arrow_png.is_file():
                    fc = (
                        f"[0:v]{base_chain}[bg];"
                        f"[bg][1:v]overlay=x=44:y='1240+10*sin(2*PI*t/0.75)':eval=frame:eof_action=pass,"
                        f"scale=in_range=auto:out_range=tv,format=yuv420p,"
                        f"setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]"
                    )
                    rv.run([
                        "ffmpeg", "-y", "-v", "error",
                        "-ss", f"{sh['in_sec']:.4f}", "-t", f"{raw_span + 0.30:.4f}", "-i", sh["source_path"],
                        "-framerate", str(FPS), "-loop", "1", "-t", f"{dur_s + 0.50:.4f}", "-i", str(arrow_png),
                        "-filter_complex", fc, "-map", "[v]",
                        "-frames:v", str(n_f), "-an", *v_enc_sdr, str(shot_mp4),
                    ])
                else:
                    rv.run([
                        "ffmpeg", "-y", "-v", "error",
                        "-ss", f"{sh['in_sec']:.4f}", "-t", f"{raw_span + 0.30:.4f}", "-i", sh["source_path"],
                        "-vf", base_chain,
                        "-frames:v", str(n_f), "-an", *v_enc_sdr, str(shot_mp4),
                    ])
                sf.write(f"file '{shot_mp4}'\n")

        clean_visual_mp4 = tmp / "clean_visual.mp4"
        rv.run([
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
            "-i", str(shot_list_txt), "-c", "copy", str(clean_visual_mp4),
        ])

        # 2) Output B: `02_tiktok_tts.mp4` — NO voice, NO burned-in speech subtitles
        out_tiktok_tts = out_dir / "02_tiktok_tts.mp4"
        rv.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(clean_visual_mp4),
            "-f", "lavfi", "-t", f"{total_sec:.4f}", "-i", "anullsrc=r=48000:cl=mono",
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-frames:v", str(total_frames), "-movflags", "+faststart", str(out_tiktok_tts),
        ])

        # 3) Build zero-dead-air voice + standard 7 SFX audio track (-14 LUFS target)
        voice_bed_wav = tmp / "voice_bed.wav"
        inputs = ["-f", "lavfi", "-t", f"{total_sec:.4f}", "-i", "anullsrc=r=48000:cl=mono"]
        fc_a = ["[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=mono[bed]"]
        mix_lbls = ["[bed]"]
        in_idx = 1

        for vl in voice_lines:
            inputs += ["-i", vl["wav_path"]]
            delay_ms = int(round(vl["start_sec"] * 1000))
            fc_a.append(
                f"[{in_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=mono,"
                f"adelay={delay_ms}|{delay_ms}[a{in_idx}]"
            )
            mix_lbls.append(f"[a{in_idx}]")
            in_idx += 1

        sfx_applied: list[dict[str, Any]] = []
        sfx_missing: list[str] = []
        for sh in locked["shots"]:
            if not sh.get("sfx"):
                continue
            sp = resolve_sfx_file(sh["sfx"], extra_dirs=[board_dir / "sfx", board_dir.parent / "sfx"])
            if sp is None:
                sfx_missing.append(sh["sfx"])
                continue
            inputs += ["-i", str(sp)]
            delay_ms = int(round(sh["timeline_start_sec"] * 1000))
            max_sfx_dur = 0.55 if sh["sfx"] == "tin1" else 0.95
            fc_a.append(
                f"[{in_idx}:a]atrim=0:{max_sfx_dur:.2f},afade=t=out:st={max(0.1, max_sfx_dur - 0.12):.2f}:d=0.12,"
                f"volume=0.26,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=mono,"
                f"adelay={delay_ms}|{delay_ms}[sfx{in_idx}]"
            )
            mix_lbls.append(f"[sfx{in_idx}]")
            sfx_applied.append({"shot": sh["id"], "sfx": sh["sfx"], "at_sec": sh["timeline_start_sec"]})
            in_idx += 1

        fc_a.append(
            f"{''.join(mix_lbls)}amix=inputs={len(mix_lbls)}:normalize=0:duration=first,"
            f"loudnorm=I=-14:TP=-1.2:LRA=7,alimiter=limit=0.89:attack=1:release=50[aout]"
        )
        rv.run([
            "ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", ";".join(fc_a), "-map", "[aout]",
            "-t", f"{total_sec:.4f}", "-ar", "48000", "-ac", "1", "-c:a", "pcm_f32le", str(voice_bed_wav),
        ])

        # 4) Output A: `01_voice_effect.mp4` — High-impact pop subtitles (rapid chunks + inline yellow/pink highlights!)
        out_voice_effect = out_dir / "01_voice_effect.mp4"
        cmd_ve = ["ffmpeg", "-y", "-v", "error", "-i", str(clean_visual_mp4), "-i", str(voice_bed_wav)]
        fc_v: list[str] = []
        cur_v = "[0:v]"
        next_in = 2
        telop_checks: list[dict[str, Any]] = []
        pos_y = locked["telop_y"]
        f_size = locked["font_size"]

        sub_seq = 0
        for vl in voice_lines:
            for c_idx, ch in enumerate(vl["subtitle_chunks"], start=1):
                sub_seq += 1
                png_p = tmp / f"sub_{vl['index']:02d}_{c_idx:02d}.png"
                t_info = rv.render_telop_png(
                    ch["text"],
                    font_path,
                    str(png_p),
                    pos_y=pos_y,
                    font_size=f_size,
                    max_width=860,
                    telop_style="gothic_stroke",
                )
                t_info.pop("line_pngs", None)
                telop_checks.append({"line": vl["index"], "chunk": c_idx, **t_info})
                cmd_ve += ["-framerate", str(FPS), "-loop", "1", "-t", f"{total_sec + 1.0:.4f}", "-i", str(png_p)]
                out_lbl = f"[vsub{sub_seq}]"
                st_s = ch["start_sec"]
                en_s = ch["end_sec"]
                # Subtle 2-frame upward pop-in (14px -> 0px) on every subtitle beat for crisp TikTok energy
                y_pop = f"if(lt(t-{st_s:.3f},0.065),round(14*(1-(t-{st_s:.3f})/0.065)),0)"
                fc_v.append(
                    f"{cur_v}[{next_in}:v]overlay=0:'{y_pop}':eval=frame:enable='between(t,{st_s:.3f},{en_s - 0.004:.3f})':eof_action=pass{out_lbl}"
                )
                cur_v = out_lbl
                next_in += 1

        fc_v.append(
            f"{cur_v}scale=in_range=auto:out_range=tv,format=yuv420p,"
            f"setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[vfinal]"
        )
        cmd_ve += [
            "-filter_complex", ";".join(fc_v),
            "-map", "[vfinal]", "-map", "1:a:0",
            *v_enc_sdr, "-c:a", "aac", "-b:a", "192k",
            "-frames:v", str(total_frames), "-movflags", "+faststart", str(out_voice_effect),
        ]
        rv.run(cmd_ve)

        # 5) Output C: `03_tiktok_text.txt` (strip inline color markup for clean TikTok copy-paste!)
        out_txt = out_dir / "03_tiktok_text.txt"
        txt_blocks = [
            f"# TikTok投稿用テキスト（{locked['product']} / 総尺 {total_sec:.2f}秒・{total_frames}フレーム・{locked['measured_chars_per_sec']}文字/秒）",
            "# ・TikTokアプリ内で『テキスト読み上げ』を使う場合 → `02_tiktok_tts.mp4` をアップし、下の各ブロックを貼って読み上げ設定してください（二重字幕になりません）。",
            "# ・TikTokアプリ内で『音声効果（ボイス変更）』を使う場合 → `01_voice_effect.mp4` をそのままアップして音声効果を選んでください。\n",
        ]
        for vl in voice_lines:
            clean_telop = strip_inline_tags(vl["telop"])
            txt_blocks.append(f"【{vl['index']}】 {vl['disp_start_sec']:05.2f}s – {vl['disp_end_sec']:05.2f}s\n{clean_telop}\n（読み上げ原文：{vl['say']}）\n")
        prod_tag = re.sub(r"\s+", "", locked["product"])
        txt_blocks.append(f"---\n推奨キャプション先頭: #PR #{prod_tag}\n")
        out_txt.write_text("\n".join(txt_blocks), encoding="utf-8")

        # 6) Output D: Boundary-aware contact sheet (`04_contact_sheet.jpg`)
        out_contact = out_dir / "04_contact_sheet.jpg"
        sample_points: list[tuple[float, str]] = []
        for cs in locked["shots"]:
            st, en = cs["timeline_start_sec"], cs["timeline_end_sec"]
            mid = round((st + en) / 2.0, 2)
            sample_points.append((round(min(total_sec - 0.05, st + 0.06), 2), f"{cs['id']}:in"))
            sample_points.append((mid, f"{cs['id']}:mid"))
        for vl in voice_lines:
            for c_idx, ch in enumerate(vl["subtitle_chunks"], start=1):
                mid_c = round((ch["start_sec"] + ch["end_sec"]) / 2.0, 2)
                sample_points.append((min(total_sec - 0.05, mid_c), f"L{vl['index']}.{c_idx}"))
        sample_points.sort(key=lambda x: x[0])
        dedup_pts: list[tuple[float, str]] = []
        for ts, tag in sample_points:
            if dedup_pts and abs(ts - dedup_pts[-1][0]) < 0.32:
                dedup_pts[-1] = (dedup_pts[-1][0], f"{dedup_pts[-1][1]}+{tag}")
            else:
                dedup_pts.append((ts, tag))

        if HAS_PIL and dedup_pts:
            font_cs = load_small_font(18)
            thumbs_cs = []
            for k, (ts, tag) in enumerate(dedup_pts[:42]):
                jp = tmp / f"cs_{k:03d}.jpg"
                subprocess.run([
                    "ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}",
                    "-i", str(out_voice_effect), "-frames:v", "1", "-vf", "scale=240:-2", str(jp),
                ], check=False)
                if jp.is_file():
                    im = Image.open(jp).convert("RGB")
                    d = ImageDraw.Draw(im)
                    lbl = f"{ts:04.1f}s [{tag[:16]}]"
                    bb = d.textbbox((0, 0), lbl, font=font_cs)
                    d.rectangle([4, 4, 14 + (bb[2] - bb[0]), 10 + (bb[3] - bb[1])], fill=(0, 0, 0))
                    d.text((9, 7), lbl, font=font_cs, fill=(80, 255, 160))
                    thumbs_cs.append(im)
            if thumbs_cs:
                cols = min(6, len(thumbs_cs))
                tw, th = thumbs_cs[0].size
                rows = math.ceil(len(thumbs_cs) / cols)
                grid = Image.new("RGB", (tw * cols, th * rows), (16, 16, 16))
                for k, im in enumerate(thumbs_cs):
                    r, c = divmod(k, cols)
                    grid.paste(im, (c * tw, r * th))
                grid.save(out_contact, quality=88)

        # 7) Post-render EXACT frame count, audio loudness, AND DEAD-AIR verification!
        p_ve = probe_video(out_voice_effect)
        p_tts = probe_video(out_tiktok_tts)
        if p_ve["nb_frames"] != total_frames or p_tts["nb_frames"] != total_frames:
            raise ShopAuditError([{
                "code": "OUTPUT_FRAME_MISMATCH",
                "message": (
                    f"出力フレーム数が設計値（{total_frames}f）と完全一致しません: "
                    f"01={p_ve['nb_frames']}f, 02={p_tts['nb_frames']}f"
                ),
            }])
        loud_ve = rv.measure_ebur128(str(out_voice_effect))
        loud_tts = rv.measure_ebur128(str(out_tiktok_tts))
        ve_lufs = loud_ve.get("integrated_lufs")
        tts_lufs = loud_tts.get("integrated_lufs")
        if ve_lufs is None or ve_lufs < -45.0:
            raise ShopAuditError([{
                "code": "OUTPUT_AUDIO_SILENT",
                "message": f"01_voice_effect.mp4 の音声が検出されません（integrated_lufs={ve_lufs}）。無音納品を防止するため停止しました。",
            }])
        if tts_lufs is not None and tts_lufs > -60.0:
            raise ShopAuditError([{
                "code": "OUTPUT_TTS_NOT_SILENT",
                "message": f"02_tiktok_tts.mp4 に音声が混入しています（integrated_lufs={tts_lufs}）。",
            }])

        sil_tot, sil_max, sil_spans = measure_audio_silences(out_voice_effect, noise_db=-38, min_dur=0.25)
        if sil_tot > MAX_MEASURED_SILENCE_TOTAL_SEC or sil_max > MAX_MEASURED_SILENCE_SINGLE_SEC:
            raise ShopAuditError([{
                "code": "DEAD_AIR_DETECTED",
                "message": (
                    f"01_voice_effect.mp4 に無音の間延びが検出されました（合計 {sil_tot:.2f}s / 最大単発 {sil_max:.2f}s / 区間 {sil_spans}）。"
                    "無音ゼロ基準違反のため納品を停止しました。"
                ),
            }])

        receipt = {
            "schema": "shop.inspection.v2.1",
            "verdict": "PASS",
            "job": locked["job"],
            "product": locked["product"],
            "proof_profile": locked["proof_profile"],
            "filming_profile": locked["filming_profile"],
            "offer": locked["offer"],
            "storyboard_sha256": locked["board_sha256"],
            "inventory_sha256": locked["inventory_sha256"],
            "total_frames_30fps": total_frames,
            "verified_nb_frames": {
                "01_voice_effect": p_ve["nb_frames"],
                "02_tiktok_tts": p_tts["nb_frames"],
            },
            "total_duration_sec": total_sec,
            "tempo_metrics": {
                "shot_count": len(locked["shots"]),
                "median_shot_sec": locked["measured_median_shot_sec"],
                "max_shot_sec": round(max(s["duration_sec"] for s in locked["shots"]), 3),
                "total_spoken_chars": locked["total_spoken_chars"],
                "chars_per_sec": locked["measured_chars_per_sec"],
                "voice_speed": locked["voice_speed"],
                "measured_silence_total_sec": sil_tot,
                "measured_silence_max_sec": sil_max,
                "subtitle_beat_count": sub_seq,
                "sfx_applied_count": len(sfx_applied),
            },
            "sfx_applied": sfx_applied,
            "sfx_skipped_not_installed": sorted(set(sfx_missing)),
            "loudness": {
                "01_voice_effect": loud_ve,
                "02_tiktok_tts": loud_tts,
            },
            "visual_semantic_verification": "SHEET_AND_CONTACT_SHEET_HUMAN_OR_VISION_REQUIRED（映像の意味内容そのものはコンタクトシート目視検品で最終確認）",
            "tiktok_in_app_tts_timing": "TTS_ESTIMATED（TikTokアプリ内プレビューで読み上げ速度を最終確認してください）",
            "subtitle_burned_in_02_tiktok_tts": False,
            "outputs": {
                "voice_effect_mp4": str(out_voice_effect),
                "voice_effect_sha256": sha256_file(out_voice_effect),
                "tiktok_tts_mp4": str(out_tiktok_tts),
                "tiktok_tts_sha256": sha256_file(out_tiktok_tts),
                "tiktok_text_txt": str(out_txt),
                "contact_sheet_jpg": str(out_contact) if out_contact.is_file() else "",
            },
            "refs_verified": locked["refs"],
            "shots": locked["shots"],
            "voice_lines": [
                {k: v for k, v in vl.items() if k != "wav_path"}
                for vl in voice_lines
            ],
            "telop_checks": telop_checks,
        }
        save_json(out_dir / "05_inspection.json", receipt)
        save_json(board_dir / ".shop/audit.json", receipt)
        return receipt


def cmd_audit(args: argparse.Namespace) -> int:
    board_path = Path(args.storyboard).resolve()
    try:
        compiled = compile_and_audit_storyboard(board_path)
        with tempfile.TemporaryDirectory(prefix="shop_audit_tts_") as tmp_s:
            locked = synthesize_pack_and_lock_timeline(compiled, Path(tmp_s), require_tts=False)
        out = {
            "verdict": "PASS",
            "storyboard_sha256": locked["board_sha256"],
            "inventory_sha256": locked["inventory_sha256"],
            "total_frames_30fps": locked["total_frames"],
            "total_duration_sec": locked["total_duration_sec"],
            "shot_count": len(locked["shots"]),
            "median_shot_sec": locked["measured_median_shot_sec"],
            "total_spoken_chars": locked["total_spoken_chars"],
            "chars_per_sec": locked["measured_chars_per_sec"],
            "line_count": len(locked["lines"]),
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    except ShopAuditError as e:
        payload = e.extra if e.status == "NEEDS_SHOOT" else {"verdict": e.status, "errors": e.errors}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 2 if e.status in {"NEEDS_SHOOT", "NEEDS_PROFILE"} else 1


def cmd_build(args: argparse.Namespace) -> int:
    board_path = Path(args.storyboard).resolve()
    try:
        compiled = compile_and_audit_storyboard(board_path)
        out_dir = Path(args.out_dir).resolve() if args.out_dir else (Path("./output") / compiled["job"]).resolve()
        receipt = render_locked_outputs(compiled, out_dir)
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
        return 0
    except ShopAuditError as e:
        payload = e.extra if e.status == "NEEDS_SHOOT" else {"verdict": e.status, "errors": e.errors}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 2 if e.status in {"NEEDS_SHOOT", "NEEDS_PROFILE"} else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TikTok Shop AI OS v5.1: High-Tempo Zero-Dead-Air DB-Driven Visual Storyboard Engine")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("prepare", help="Scan real assets, generate 0.5s-1s sheets, match 252-video DB structures, and create storyboard.json")
    sp.add_argument("assets_dir", help="Directory containing real product/hand footage")
    sp.add_argument("--product", required=True, help="Product name (e.g. カームセブン)")
    sp.add_argument("--category", default="", help="Optional category hint")
    sp.add_argument("--proof-profile", default=None, help="Explicit proof profile ID from proof_profiles.v1.json")
    sp.add_argument("--profile", choices=["tabletop", "face_allowed"], default="tabletop", help="Filming constraint profile (default: tabletop / face-less)")
    sp.add_argument("--offer", choices=["none", "verified_sale"], default="none", help="Whether an active, verified sale/discount exists (default: none)")
    sp.add_argument("--has-longitudinal-log", action="store_true", help="Set only if multi-day same-lighting records exist")
    sp.add_argument("--allow-external-broll", action="store_true", help="Allow external B-roll only when explicitly requested by user")
    sp.add_argument("--verified-claim", action="append", default=[], help="Explicitly verified claim key (e.g. drying_time_measured)")
    sp.add_argument("--job", default="", help="Optional job slug")
    sp.add_argument("--work-dir", default="", help="Working directory (default: ./work/<job>)")
    sp.add_argument("--overwrite", action="store_true", help="Overwrite existing storyboard.json")
    sp.set_defaults(func=cmd_prepare)

    sa = sub.add_parser("audit", help="Audit storyboard.json v2 without rendering")
    sa.add_argument("storyboard", help="Path to storyboard.json")
    sa.set_defaults(func=cmd_audit)

    sb = sub.add_parser("build", help="Audit and render locked 01_voice_effect.mp4 + 02_tiktok_tts.mp4 + 03_tiktok_text.txt")
    sb.add_argument("storyboard", help="Path to storyboard.json")
    sb.add_argument("--out-dir", default="", help="Output directory (default: ./output/<job>)")
    sb.set_defaults(func=cmd_build)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
