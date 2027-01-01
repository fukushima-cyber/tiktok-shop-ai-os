#!/usr/bin/env python3
"""
Google Drive Asset Sync (`sync_drive_assets.py`) for TikTok Shop AI OS v20.0 (OSS Per-User Mode).

Default OSS mode (no `--folder-id` and no `TIKTOK_STUDIO_DRIVE_FOLDER_ID`):
  - Outputs a clean, zero-case OSS `content/data/drive_assets_live.v1.json` (`mode: "oss_per_user"`,
    `usable_products: []`, `parent_folder_id: ""`) with `common_assets` deterministically populated
    from `content/starter-kit/manifest.json` (bundled OFL fonts, MIT/CC0 arrows, CC0 SFX, generic B-roll).
  - Outputs a clean OSS `content/cases/assets-index.md` describing the auto-provisioned
    `TikTok Shop Studio（マイ素材ドライブ）` structure (zero private Drive IDs or unregistered cases).

Optional self-hosted folder crawl mode (`--folder-id <ID>` or `TIKTOK_STUDIO_DRIVE_FOLDER_ID=<ID>`):
  - Crawls a public Google Drive folder via `embeddedfolderview` generically, collecting images/videos
    from both direct product folders and non-`参考` subfolders while excluding `参考` / `ScreenRecording`.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DIR = REPO_ROOT / "content"
OUT_JSON_PATH = CONTENT_DIR / "data" / "drive_assets_live.v1.json"
ASSETS_INDEX_MD_PATH = CONTENT_DIR / "cases" / "assets-index.md"
STARTER_MANIFEST_PATH = CONTENT_DIR / "starter-kit" / "manifest.json"
BUNDLED_FONTS_DIR = CONTENT_DIR / "fonts"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm"}
FONT_EXTS = {".ttf", ".otf"}

FONT_USAGE_NOTES: dict[str, tuple[str, str]] = {
    "MPLUSRounded1c-Black.ttf": ("rounded_black", "標準テロップ本命（丸太字・高視認・同梱）"),
    "MPLUSRounded1c-ExtraBold.ttf": ("rounded_extrabold", "漢字過密時の代替太字（丸太字・同梱）"),
    "MPLUSRounded1c-Bold.ttf": ("rounded_bold", "法務注記・補足用（22px・同梱）"),
    "ZenMaruGothic-Black.ttf": ("maru_black", "柔らか丸ゴシック比較用（同梱）"),
    "KleeOne-SemiBold.ttf": ("klee_semibold", "手書き風補足用（細線のため標準字幕非推奨・同梱）"),
}

DRIVE_LOGIN_OR_ERROR_RE = re.compile(
    r"<title[^>]*>[^<]*(?:Sign\s*in|Google\s*Accounts|Error\s*\d{3}|Access\s*Denied)"
    r"|accounts\.google\.com/ServiceLogin"
    r"|ServiceLogin"
    r"|That[’']s an error",
    re.I,
)
DRIVE_FOLDER_HTML_MARKERS = (
    "flip-contents",
    "flip-entries",
    "flip-entry",
    "flip-folder-empty",
    "flip-empty",
    "embeddedfolderview",
)


def uc_download_url(file_id: str) -> str:
    return f"https://drive.google.com/uc?export=download&id={file_id}"


def folder_view_url(folder_id: str) -> str:
    return f"https://drive.google.com/drive/folders/{folder_id}"


def list_public_drive_folder(folder_id: str, timeout: int = 15) -> list[dict[str, str]]:
    """Parse Google Drive's public embeddedfolderview HTML without requiring API keys or OAuth."""
    url = f"https://drive.google.com/embeddedfolderview?id={folder_id}#list"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = getattr(resp, "status", None)
        if status is not None and int(status) >= 400:
            raise RuntimeError(f"HTTP {status} reading Google Drive folder {folder_id}")
        final_url = ""
        geturl_fn = getattr(resp, "geturl", None)
        if callable(geturl_fn):
            final_url = str(geturl_fn() or "")
        if "accounts.google.com" in final_url.lower() or "servicelogin" in final_url.lower():
            raise RuntimeError(f"Google Drive redirected to sign-in page for folder {folder_id}: {final_url}")
        raw_html = resp.read().decode("utf-8", errors="replace")

    if DRIVE_LOGIN_OR_ERROR_RE.search(raw_html):
        raise RuntimeError(f"Google Drive returned sign-in or error HTML for folder {folder_id}")

    entries: list[dict[str, str]] = []
    pattern = re.compile(
        r'<div class="flip-entry" id="entry-([^"]+)"[\s\S]*?<a href="([^"]+)"[\s\S]*?<div class="flip-entry-title">([^<]+)</div>',
        re.I,
    )
    for m in pattern.finditer(raw_html):
        fid = m.group(1).strip()
        href = html.unescape(m.group(2).strip())
        title = html.unescape(m.group(3).strip())
        kind = "folder" if "/folders/" in href else "file"
        entries.append({"id": fid, "title": title, "kind": kind, "href": href})

    if not entries:
        if re.search(r"\bSign\s*in\b", raw_html, re.I) or not any(
            mk in raw_html for mk in DRIVE_FOLDER_HTML_MARKERS
        ):
            raise RuntimeError(
                f"Google Drive response for folder {folder_id} did not contain expected Drive folder markers"
            )
    return entries


def classify_media_file(title: str) -> str:
    ext = Path(title).suffix.lower()
    if ext in IMAGE_EXTS:
        return "image"
    if ext in VIDEO_EXTS:
        return "video"
    if ext in FONT_EXTS:
        return "font"
    if ext == ".gif":
        return "gif"
    if ext == ".wav":
        return "audio"
    if ext == ".md":
        return "markdown"
    return "other"


def _load_starter_common_assets() -> dict[str, Any]:
    fonts_list: list[dict[str, Any]] = []
    arrows_list: list[dict[str, Any]] = []
    sfx_list: list[dict[str, Any]] = []
    sample_files: list[dict[str, Any]] = []

    if STARTER_MANIFEST_PATH.is_file():
        manifest = json.loads(STARTER_MANIFEST_PATH.read_text(encoding="utf-8"))
        for asset in manifest.get("assets") or []:
            cat = asset.get("category")
            name = asset.get("name", "")
            rel = asset.get("source_rel_url", "")
            aid = asset.get("id", "")
            if cat == "font":
                preset_key, usage_note = FONT_USAGE_NOTES.get(name, ("", asset.get("description", "")))
                fonts_list.append(
                    {
                        "name": name,
                        "preset_key": preset_key,
                        "id": aid,
                        "download_url": rel,
                        "drive_subfolder": asset.get("drive_subfolder", "02_動画素材共通/フォント"),
                        "usage": usage_note,
                        "bundled": (BUNDLED_FONTS_DIR / name).is_file(),
                    }
                )
            elif cat == "arrow":
                arrows_list.append(
                    {
                        "name": name,
                        "id": aid,
                        "download_url": rel,
                        "drive_subfolder": asset.get("drive_subfolder", "02_動画素材共通/矢印・ガイドパーツ"),
                        "description": asset.get("description", ""),
                    }
                )
            elif cat == "sfx":
                sfx_list.append(
                    {
                        "name": name,
                        "id": aid,
                        "download_url": rel,
                        "drive_subfolder": asset.get("drive_subfolder", "02_動画素材共通/効果音（CC0汎用SE）"),
                        "description": asset.get("description", ""),
                    }
                )
            elif cat == "broll":
                sample_files.append(
                    {
                        "name": name,
                        "id": aid,
                        "download_url": rel,
                        "drive_subfolder": asset.get("drive_subfolder", "02_動画素材共通/汎用背景クリップ"),
                        "description": asset.get("description", ""),
                    }
                )

    return {
        "folder_id": "",
        "folder_url": "",
        "free_broll_folder_url": "",
        "free_broll_count": len(sample_files),
        "sample_files": sample_files,
        "fonts_folder_id": "",
        "fonts_folder_url": "fonts/manifest.json",
        "fonts": fonts_list,
        "arrows": arrows_list,
        "sfx": sfx_list,
    }


def build_oss_default_payload() -> dict[str, Any]:
    now_jst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S JST")
    return {
        "schema": "tiktok_shop_ai_os.drive_assets_live.v1",
        "version": "20.0.0",
        "mode": "oss_per_user",
        "synced_at": now_jst,
        "parent_folder_id": "",
        "parent_folder_url": "",
        "master_index_file_id": "",
        "master_index_download_url": "",
        "direct_download_template": "https://drive.google.com/uc?export=download&id=<FILE_ID>",
        "starter_manifest_rel_url": "starter-kit/manifest.json",
        "policy": "OSS各ユーザー独立環境のため、初期状態では未登録案件を一切表示しません。各ユーザーが自身のGoogleドライブ（TikTok Shop Studio（マイ素材ドライブ））を自動構築し、『01_案件素材/<案件名>/』に格納した実物写真・自社実写動画のみを使用します。『参考』フォルダや画面録画の映像流用は厳禁。HDR HLG素材はSDR（bt709）へ色変換してから結合します。",
        "usable_products": [],
        "common_assets": _load_starter_common_assets(),
        "reference_only_folders": [],
    }


def _slug_from_title(title: str, fid: str) -> str:
    ascii_part = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    if len(ascii_part) >= 2:
        return ascii_part[:32]
    return f"case_{hashlib.sha1((title + fid).encode('utf-8')).hexdigest()[:10]}"


def build_drive_payload(folder_id: str = "") -> dict[str, Any]:
    target_fid = str(folder_id or "").strip()
    if not target_fid:
        return build_oss_default_payload()

    top_items = list_public_drive_folder(target_fid)
    if not top_items:
        raise RuntimeError(f"Could not read items from public Google Drive folder {target_fid}")

    usable_products: list[dict[str, Any]] = []
    reference_only: list[dict[str, Any]] = []
    common_assets = _load_starter_common_assets()
    exclude_re = re.compile(r"参考|ScreenRecording", re.I)

    # Support either root folder containing `01_案件素材` or direct product folders
    scan_items = top_items
    for item in top_items:
        if item["kind"] == "folder" and item["title"] == "01_案件素材":
            scan_items = list_public_drive_folder(item["id"])
            break

    for item in scan_items:
        title = item["title"]
        fid = item["id"]
        if item["kind"] != "folder":
            continue
        if title.startswith("_") or title in ("02_動画素材共通", "動画素材共通"):
            continue
        if "参考" in title:
            reference_only.append(
                {
                    "folder_name": title,
                    "folder_id": fid,
                    "folder_url": folder_view_url(fid),
                    "usable_for_video": False,
                    "rule": "研究参考専用（映像素材としての流用厳禁）",
                }
            )
            continue

        children = list_public_drive_folder(fid)
        collected_images: list[dict[str, str]] = []
        collected_videos: list[dict[str, str]] = []
        usable_folder_urls: list[str] = [folder_view_url(fid)]

        for c in children:
            if c["kind"] == "file":
                if exclude_re.search(c["title"]):
                    continue
                mtype = classify_media_file(c["title"])
                entry = {
                    "name": c["title"],
                    "id": c["id"],
                    "kind": mtype,
                    "source_group": "直下素材",
                    "download_url": uc_download_url(c["id"]),
                }
                if mtype == "image":
                    collected_images.append(entry)
                elif mtype == "video":
                    collected_videos.append(entry)
            elif c["kind"] == "folder":
                if "参考" in c["title"] or c["title"].upper() == "RED":
                    reference_only.append(
                        {
                            "folder_name": f"{title}/{c['title']}",
                            "folder_id": c["id"],
                            "folder_url": folder_view_url(c["id"]),
                            "usable_for_video": False,
                            "rule": "第三者投稿・参考素材のため自動流用対象外",
                        }
                    )
                    continue
                usable_folder_urls.append(folder_view_url(c["id"]))
                for sf in list_public_drive_folder(c["id"]):
                    if sf["kind"] != "file" or exclude_re.search(sf["title"]):
                        continue
                    mtype = classify_media_file(sf["title"])
                    entry = {
                        "name": sf["title"],
                        "id": sf["id"],
                        "kind": mtype,
                        "source_group": c["title"],
                        "download_url": uc_download_url(sf["id"]),
                    }
                    if mtype == "image":
                        collected_images.append(entry)
                    elif mtype == "video":
                        collected_videos.append(entry)

        if not collected_images and not collected_videos:
            reference_only.append(
                {
                    "folder_name": title,
                    "folder_id": fid,
                    "folder_url": folder_view_url(fid),
                    "usable_for_video": False,
                    "rule": "実素材未検出",
                }
            )
            continue

        pkey = _slug_from_title(title, fid)
        primary_anchor = collected_images[0] if collected_images else collected_videos[0]
        usable_products.append(
            {
                "product_key": pkey,
                "case_id": pkey,
                "folder_name": title,
                "display_name": title,
                "short_label": title,
                "category": "その他",
                "before_after_eligible": False,
                "folder_id": fid,
                "folder_url": folder_view_url(fid),
                "usable_subfolder_urls": usable_folder_urls,
                "image_count": len(collected_images),
                "first_party_video_count": len(collected_videos),
                "red_video_count": 0,
                "total_usable_count": len(collected_images) + len(collected_videos),
                "primary_anchor_asset": primary_anchor,
                "color_note": "マイドライブ直結素材（参考動画フォルダがある場合は流用禁止）",
                "ng_summary": "未確認の価格・割引率・効能断定を避け、実物素材と確認済み事実のみで見せる。",
                "images": collected_images,
                "videos": collected_videos[:24],
            }
        )

    now_jst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S JST")
    return {
        "schema": "tiktok_shop_ai_os.drive_assets_live.v1",
        "version": "20.0.0",
        "mode": "custom_public_folder",
        "synced_at": now_jst,
        "parent_folder_id": target_fid,
        "parent_folder_url": folder_view_url(target_fid),
        "master_index_file_id": "",
        "master_index_download_url": "",
        "direct_download_template": "https://drive.google.com/uc?export=download&id=<FILE_ID>",
        "starter_manifest_rel_url": "starter-kit/manifest.json",
        "policy": "『01_案件素材』配下の自社撮影・商品基準写真のみを @Image1 または実写Bロールとして使用します。『参考』フォルダ内の第三者映像流用は厳禁です。",
        "usable_products": usable_products,
        "common_assets": common_assets,
        "reference_only_folders": reference_only,
    }


def render_assets_index_markdown(payload: dict[str, Any]) -> str:
    ca = payload.get("common_assets") or {}
    lines = [
        "# マイ素材ドライブ自動構築 ＆ 同梱スターター素材一覧（OSS v20.0）",
        "",
        "> **各ユーザー独立環境（未登録案件0件スタート）**：",
        "> このOSSは他人の案件データを一切初期表示しません。Web画面の「ドライブ自動設定」またはローカルコマンド `npm run setup:drive` を実行すると、あなた専用の Google Drive フォルダ **`TikTok Shop Studio（マイ素材ドライブ）`** が自動作成され、下の汎用スターター素材一式が最初から格納されます。",
        "",
        "## 1. 自動構築されるマイ素材ドライブのフォルダ構造",
        "",
        "```text",
        "TikTok Shop Studio（マイ素材ドライブ）/",
        "├── workspace_config.v1.json               # Web画面と自動同期・1クリック読込できる設定ファイル",
        "├── 01_案件素材/",
        "│   ├── _案件フォルダ作成見本.md            # 案件フォルダの作り方ガイド",
        "│   ├── _案件メモ_テンプレート.txt          # 商品名・確定事実・NG語を自動読込させる雛形",
        "│   └── <あなたが登録した案件名>/           # 写真（@Image1）・実写動画・案件メモを配置",
        "└── 02_動画素材共通/",
        "    ├── フォント/                          # SIL OFL 1.1 日本語フォント5種＋ライセンス文書4種",
        "    ├── 矢印・ガイドパーツ/                # 透過PNG/アニメーションGIFの案内矢印パーツ4種",
        "    ├── 効果音（CC0汎用SE）/               # 再配布自由なCC0オリジナル合成WAV効果音6種",
        "    └── 汎用背景クリップ/                  # 1080x1920 30fps bt709 汎用スタジオ背景MP4 2本",
        "```",
        "",
        "- 個別ファイル直DL形式（Google Drive）：`https://drive.google.com/uc?export=download&id=<ファイルID>`",
        "- スターター素材マニフェスト：`./starter-kit/manifest.json`",
        "- Google Apps Script 自動構築コード：`./starter-kit/google_drive_auto_setup.gs`",
        "",
        "## 2. 最初から自動格納される共通スターター素材（計23ファイル）",
        "",
        "### 2-1. 日本語テロップ用フォント（SIL OFL 1.1・`02_動画素材共通/フォント/`）",
        "",
        "| フォントファイル | プリセット | 用途 | ソースパス |",
        "|---|---|---|---|",
    ]
    for fn in ca.get("fonts") or []:
        pkey = f"`{fn['preset_key']}`" if fn.get("preset_key") else "—"
        lines.append(f"| `{fn['name']}` | {pkey} | {fn.get('usage', '')} | `{fn.get('download_url', '')}` |")

    lines.extend(
        [
            "",
            "### 2-2. 矢印・ガイドパーツ（MIT/CC0・`02_動画素材共通/矢印・ガイドパーツ/`）",
        ]
    )
    for ar in ca.get("arrows") or []:
        lines.append(f"- `{ar['name']}`（`{ar.get('download_url', '')}`）：{ar.get('description', '')}")

    lines.extend(
        [
            "",
            "### 2-3. 汎用効果音（CC0オリジナル合成WAV・`02_動画素材共通/効果音（CC0汎用SE）/`）",
        ]
    )
    for sx in ca.get("sfx") or []:
        lines.append(f"- `{sx['name']}`（`{sx.get('download_url', '')}`）：{sx.get('description', '')}")

    lines.extend(
        [
            "",
            "### 2-4. 汎用背景クリップ（1080x1920 30fps bt709・`02_動画素材共通/汎用背景クリップ/`）",
        ]
    )
    for br in ca.get("sample_files") or []:
        lines.append(f"- `{br['name']}`（`{br.get('download_url', '')}`）：{br.get('description', '')}")

    usable = payload.get("usable_products") or []
    if usable:
        lines.extend(
            [
                "",
                "## 3. カスタム連携フォルダで検出された案件",
                "",
                "| 案件名 | 素材数 | フォルダ |",
                "|---|---|---|",
            ]
        )
        for p in usable:
            lines.append(f"| **{p['display_name']}** | {p['total_usable_count']}件 | [フォルダ]({p['folder_url']}) |")

    lines.append("")
    return "\n".join(lines)


def _write_if_changed(out_path: Path, payload: dict[str, Any]) -> bool:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.is_file():
        try:
            existing = json.loads(out_path.read_text(encoding="utf-8"))
            if isinstance(existing, dict):
                ex_cmp = {k: v for k, v in existing.items() if k != "synced_at"}
                new_cmp = {k: v for k, v in payload.items() if k != "synced_at"}
                if ex_cmp == new_cmp and existing.get("synced_at"):
                    payload["synced_at"] = existing["synced_at"]
                    return False
        except Exception:
            pass
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate OSS starter drive_assets_live.v1.json or sync a custom public Google Drive folder")
    parser.add_argument("--out", type=Path, default=OUT_JSON_PATH)
    parser.add_argument(
        "--folder-id",
        default=os.environ.get("TIKTOK_STUDIO_DRIVE_FOLDER_ID", ""),
        help="Optional public Google Drive folder ID for self-hosted folder crawl (empty = OSS per-user mode)",
    )
    parser.add_argument(
        "--if-offline-keep",
        action="store_true",
        help="Keep existing JSON quietly if offline or Google Drive is unreachable",
    )
    args = parser.parse_args()

    target_folder_id = str(args.folder_id or "").strip()

    try:
        payload = build_drive_payload(folder_id=target_folder_id)
    except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
        if args.if_offline_keep and args.out.exists():
            print(f"[sync_drive_assets] Offline/unreachable ({exc}); keeping existing {args.out}")
            return 0
        raise

    if target_folder_id and args.if_offline_keep and args.out.exists() and len(payload.get("usable_products") or []) == 0:
        try:
            existing = json.loads(args.out.read_text(encoding="utf-8"))
            if isinstance(existing, dict) and len(existing.get("usable_products") or []) > 0:
                print(
                    f"[sync_drive_assets] Fetch returned 0 usable_products while existing {args.out} "
                    f"has {len(existing['usable_products'])}; preserving existing files"
                )
                return 0
        except Exception:
            pass

    changed = _write_if_changed(args.out, payload)
    md_text = render_assets_index_markdown(payload)
    if not ASSETS_INDEX_MD_PATH.is_file() or ASSETS_INDEX_MD_PATH.read_text(encoding="utf-8") != md_text:
        ASSETS_INDEX_MD_PATH.write_text(md_text, encoding="utf-8")
    status_label = "Wrote" if changed else "Unchanged"
    print(
        f"[sync_drive_assets] {status_label} {args.out} "
        f"(mode={payload.get('mode')}, usable_products={len(payload['usable_products'])}, "
        f"common_fonts={len((payload.get('common_assets') or {}).get('fonts') or [])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
