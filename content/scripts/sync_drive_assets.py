#!/usr/bin/env python3
"""
Google Drive Shared Asset Hub (`TTSオートフロー`) -> Live JSON & Markdown Index Sync (`sync_drive_assets.py`)

Crawls the login-free public shared Google Drive folder:
  Parent: https://drive.google.com/drive/folders/1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW
  Master Index MD: https://drive.google.com/uc?export=download&id=1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI

Strictly separates:
  1. `usable_products`: First-party raw footage & product reference photos (`@Image1` direct download ready)
  2. `common_assets`: Shared free B-roll (`Mixkit/Pexels`), fonts, and neutral arrows
  3. `reference_only_folders`: Third-party TikTok reference videos (NEVER used as video footage)
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUT_JSON_PATH = REPO_ROOT / "content" / "data" / "drive_assets_live.v1.json"
ASSETS_INDEX_MD_PATH = REPO_ROOT / "content" / "cases" / "assets-index.md"

PARENT_FOLDER_ID = "1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW"
PARENT_FOLDER_URL = f"https://drive.google.com/drive/folders/{PARENT_FOLDER_ID}"
MASTER_MD_FILE_ID = "1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI"
MASTER_MD_DOWNLOAD_URL = f"https://drive.google.com/uc?export=download&id={MASTER_MD_FILE_ID}"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm"}
FONT_EXTS = {".ttf", ".otf"}

FONT_USAGE_NOTES: dict[str, tuple[str, str]] = {
    "MPLUSRounded1c-Black.ttf": ("rounded_black", "標準テロップ本命（丸太字・高視認・同梱）"),
    "MPLUSRounded1c-ExtraBold.ttf": ("rounded_extrabold", "漢字過密時の代替太字（丸太字・同梱）"),
    "MPLUSRounded1c-Bold.ttf": ("rounded_bold", "法務注記・補足用（22px・同梱）"),
    "ZenMaruGothic-Black.ttf": ("maru_black", "柔らか丸ゴシック比較用（同梱）"),
    "KleeOne-SemiBold.ttf": ("klee_semibold", "手書き風補足用（細線のため標準字幕非推奨・同梱）"),
    "NotoSansJP.ttf": ("noto_sans_thin", "Thinウェイトのため動画字幕非推奨（索引収録のみ・非同梱）"),
}
BUNDLED_FONTS_DIR = REPO_ROOT / "content" / "fonts"

# Known product metadata & case_id linkage (new folders discovered on Drive are also added automatically)
KNOWN_PRODUCT_META: dict[str, dict[str, Any]] = {
    "カームセブン素材": {
        "product_key": "calm7",
        "case_id": "calm7",
        "display_name": "カームセブン（KINUI スージングセラム）",
        "short_label": "カームセブン",
        "category": "スキンケア・美容液",
        "before_after_eligible": False,
        "usable_mode": "direct_files",
        "preferred_anchor_id": "1tL9qS6JcAtMoSYblupRa7hoEfn_TqXOa",
        "color_note": "自社撮影SDR 5本のみ収録（背景の外箱に未確認「第1位」シールが映り込む13本は自動除外済み）",
        "ng_summary": "未確認の累計100万本・第1位・ニキビや毛穴が治る/消える断定・AIによる肌変化の前後比較は禁止（公式11.4万個販売・7大整肌成分・濃密1滴のなじみは使用可）。",
        "exclude_filename_re": r"ScreenRecording|参考",
        "exclude_file_ids": {
            "1aJayS3VBlWruh4xjQ6vmpJg0MDElau6F": "外箱の未確認「第1位」シール映り込み除外",
            "1_oZj6timmQCpozv-hNvgeaycYPOZ6fR5": "外箱の未確認「第1位」シール映り込み除外",
            "1S7Tv37_dhVSZxPckJo0I1vC7uXph_lnC": "外箱の未確認「第1位」シール映り込み除外",
            "1_x0hHtYmowqe4T3mD7XO2PN60CxNtoZV": "外箱の未確認「第1位」シール映り込み除外",
            "1dahYD2vkQL-RRcHbxVeR__R7e141DGBB": "外箱の未確認「第1位」シール映り込み除外",
            "1IS6z1PSV_gd_qoRJ40kY1eFtwvLNnqgL": "外箱の未確認「第1位」シール映り込み除外",
            "10B2tjv1OOtiCv0mMQWx06S5ziKNNohHN": "外箱の未確認「第1位」シール映り込み除外",
            "1EBk9Lfqm0rTOX3-anA1K501Cv6fvGCFz": "外箱の未確認「第1位」シール映り込み除外",
            "1aQbjpo13kfcGoHsFHH8Hr4ukrdr0rfrF": "外箱の未確認「第1位」シール映り込み除外",
            "1kY0yXQelJRcXBIEPxTq5AQjC6eIGUrG6": "外箱の未確認「第1位」シール映り込み除外",
            "1Y1z8okmT2XdAR03j5FkZxrf8YnBONoj5": "外箱の未確認「第1位」シール映り込み除外",
            "1TC_J25bJbtLXy23jsV3MN_z2edojzFSW": "外箱の未確認「第1位」シール映り込み除外",
            "1lIsZeldor_YWLRA6weLbiJLlMCfqjtkE": "外箱の未確認「第1位」シール映り込み除外",
        },
    },
    "センスウェア香水": {
        "product_key": "senseware_whitemusk",
        "case_id": "senseware_whitemusk",
        "display_name": "MAGINA センスウェア 練り香水 ホワイトムスク",
        "short_label": "センスウェア 練り香水",
        "category": "ボディ・香り・オーラル",
        "before_after_eligible": False,
        "usable_mode": "subfolders",
        "usable_subfolders": {"自社素材": "自社撮影（HDR HLG→SDR変換して使用）"},
        "color_note": "自社素材13本はHDR HLG（SDRとつなぐ時はbt709へ色変換必須。ベルガモット単独缶08とRED転載フォルダは除外済み）",
        "ng_summary": "価格（円・半額・お得）・無料単独・モテ・フェロモン・体臭が消える断定は厳禁。黒い平缶の白い固形バーム（スプレー描写厳禁）。",
        "exclude_filename_re": r"参考|ScreenRecording|08_can_rotate_logo",
    },
    "ダーマユー": {
        "product_key": "derma_u",
        "case_id": "",
        "display_name": "Derma:U（ダーマユー）美容液シャンプー＆トリートメント",
        "short_label": "ダーマユー ヘアケア",
        "category": "ヘアケア",
        "before_after_eligible": True,
        "usable_mode": "subfolders",
        "usable_subfolders": {"素材": "商品基準写真（IMG_8009.jpg）＋実写動画クリップ"},
        "color_note": "IMG_8009.jpg を @Image1 基準画像に直結利用可。参考動画サブフォルダは映像流用禁止。",
        "ng_summary": "髪質改善・うねりが治る等の薬機法効能断定や未確認セール煽りを避け、指通り・まとまり・朝の扱いやすさを見せる。",
        "exclude_filename_re": r"参考",
    },
    "TYMO": {
        "product_key": "tymo_curl",
        "case_id": "",
        "display_name": "TYMO 自動巻きカールアイロン",
        "short_label": "TYMO カールアイロン",
        "category": "美容家電・ツール",
        "before_after_eligible": True,
        "usable_mode": "subfolders",
        "usable_subfolders": {"素材": "商品基準写真（IMG_8010.jpg）"},
        "color_note": "IMG_8010.jpg を @Image1 基準画像に直結利用可。参考動画および第三者YouTube動画ファイルは映像流用禁止として除外済み。",
        "ng_summary": "未確認の割引率やランキングを捏造せず、不器用でも片手で巻ける構造・朝のセット時短の手元実演で見せる。",
        "exclude_filename_re": r"参考|ScreenRecording|とうあや|YouTube",
    },
}

REFERENCE_ONLY_FOLDERS = {
    "AHRES香水",
    "イトシルクリーム",
    "コレオロジー カットゼリー",
    "ビオルチア まつ毛美容液",
    "相互フォロー参考動画",
}


def uc_download_url(file_id: str) -> str:
    return f"https://drive.google.com/uc?export=download&id={file_id}"


def folder_view_url(folder_id: str) -> str:
    return f"https://drive.google.com/drive/folders/{folder_id}"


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
    if ext == ".md":
        return "markdown"
    return "other"


def build_drive_payload() -> dict[str, Any]:
    top_items = list_public_drive_folder(PARENT_FOLDER_ID)
    if not top_items:
        raise RuntimeError("Could not read items from public Google Drive folder")

    usable_products: list[dict[str, Any]] = []
    reference_only: list[dict[str, Any]] = []
    common_assets: dict[str, Any] = {
        "folder_id": "",
        "folder_url": "",
        "free_broll_folder_url": "",
        "free_broll_count": 0,
        "sample_files": [],
        "fonts_folder_id": "",
        "fonts_folder_url": "",
        "fonts": [],
        "arrows": [],
    }

    for item in top_items:
        title = item["title"]
        fid = item["id"]
        if item["kind"] != "folder":
            continue

        if title == "動画素材共通":
            sub_items = list_public_drive_folder(fid)
            free_count = 0
            free_url = ""
            samples: list[dict[str, str]] = []
            fonts_folder_id = ""
            fonts_folder_url = ""
            fonts_list: list[dict[str, Any]] = []
            arrows_list: list[dict[str, str]] = []
            for sf in sub_items:
                if sf["kind"] == "folder" and "フリー素材" in sf["title"]:
                    free_url = folder_view_url(sf["id"])
                    free_files = [
                        x for x in list_public_drive_folder(sf["id"])
                        if classify_media_file(x["title"]) in ("video", "image")
                    ]
                    free_count = len(free_files)
                    for ff in free_files[:5]:
                        samples.append(
                            {
                                "name": ff["title"],
                                "id": ff["id"],
                                "download_url": uc_download_url(ff["id"]),
                            }
                        )
                elif sf["kind"] == "folder" and "フォント" in sf["title"]:
                    fonts_folder_id = sf["id"]
                    fonts_folder_url = folder_view_url(sf["id"])
                    for ff in list_public_drive_folder(sf["id"]):
                        if ff["kind"] != "file" or classify_media_file(ff["title"]) != "font":
                            continue
                        preset_key, usage_note = FONT_USAGE_NOTES.get(
                            ff["title"], ("", "共有ドライブ収録フォント")
                        )
                        bundled = (BUNDLED_FONTS_DIR / ff["title"]).exists()
                        fonts_list.append(
                            {
                                "name": ff["title"],
                                "preset_key": preset_key,
                                "id": ff["id"],
                                "download_url": uc_download_url(ff["id"]),
                                "usage": usage_note,
                                "bundled": bundled,
                            }
                        )
                elif sf["kind"] == "file" and (
                    classify_media_file(sf["title"]) == "gif" or "矢印" in sf["title"]
                ):
                    arrows_list.append(
                        {
                            "name": sf["title"],
                            "id": sf["id"],
                            "download_url": uc_download_url(sf["id"]),
                        }
                    )
            fonts_list.sort(key=lambda x: (0 if x["bundled"] else 1, x["name"]))
            common_assets = {
                "folder_id": fid,
                "folder_url": folder_view_url(fid),
                "free_broll_folder_url": free_url,
                "free_broll_count": free_count,
                "sample_files": samples,
                "fonts_folder_id": fonts_folder_id,
                "fonts_folder_url": fonts_folder_url,
                "fonts": fonts_list,
                "arrows": arrows_list,
            }
            continue

        if title in REFERENCE_ONLY_FOLDERS or "参考" in title:
            reference_only.append(
                {
                    "folder_name": title,
                    "folder_id": fid,
                    "folder_url": folder_view_url(fid),
                    "usable_for_video": False,
                    "rule": "他人のTikTok投稿・研究参考のみ（映像素材としての流用厳禁）",
                }
            )
            continue

        meta = KNOWN_PRODUCT_META.get(title)
        children = list_public_drive_folder(fid)

        # Auto-detect unknown future product folders if they contain `素材` / `自社素材` or direct media files
        if meta is None:
            child_folders = {c["title"]: c["id"] for c in children if c["kind"] == "folder"}
            usable_sub_map = {
                k: "実素材"
                for k in child_folders
                if ("素材" in k and "参考" not in k)
            }
            meta = {
                "product_key": re.sub(r"\W+", "_", title.lower()).strip("_") or fid[:8],
                "case_id": "",
                "display_name": title,
                "short_label": title,
                "category": "共有ドライブ登録商材",
                "before_after_eligible": False,
                "usable_mode": "subfolders" if usable_sub_map else "direct_files",
                "usable_subfolders": usable_sub_map,
                "color_note": "共有ドライブ直結素材（参考動画フォルダがある場合は流用禁止）",
                "ng_summary": "未確認の価格・割引率・効能断定を避け、実物素材と口コミの事実のみで見せる。",
                "exclude_filename_re": r"参考|ScreenRecording",
            }

        exclude_re = re.compile(meta.get("exclude_filename_re", r"参考|ScreenRecording"), re.I)
        exclude_file_ids: dict[str, str] = dict(meta.get("exclude_file_ids") or {})
        collected_images: list[dict[str, str]] = []
        collected_videos: list[dict[str, str]] = []
        usable_folder_urls: list[str] = []

        if meta["usable_mode"] == "direct_files":
            usable_folder_urls.append(folder_view_url(fid))
            for c in children:
                if c["kind"] != "file" or exclude_re.search(c["title"]) or c["id"] in exclude_file_ids:
                    continue
                mtype = classify_media_file(c["title"])
                entry = {
                    "name": c["title"],
                    "id": c["id"],
                    "kind": mtype,
                    "source_group": "自社撮影",
                    "download_url": uc_download_url(c["id"]),
                }
                if mtype == "image":
                    collected_images.append(entry)
                elif mtype == "video":
                    collected_videos.append(entry)
        else:
            wanted_subs: dict[str, str] = meta.get("usable_subfolders", {})
            for c in children:
                if c["kind"] == "folder" and c["title"] in wanted_subs:
                    usable_folder_urls.append(folder_view_url(c["id"]))
                    sub_files = list_public_drive_folder(c["id"])
                    for sf in sub_files:
                        if sf["kind"] != "file" or exclude_re.search(sf["title"]) or sf["id"] in exclude_file_ids:
                            continue
                        mtype = classify_media_file(sf["title"])
                        entry = {
                            "name": sf["title"],
                            "id": sf["id"],
                            "kind": mtype,
                            "source_group": c["title"],
                            "usage_note": wanted_subs[c["title"]],
                            "download_url": uc_download_url(sf["id"]),
                        }
                        if mtype == "image":
                            collected_images.append(entry)
                        elif mtype == "video":
                            collected_videos.append(entry)
                elif c["kind"] == "folder" and ("参考" in c["title"] or c["title"] == "RED"):
                    reference_only.append(
                        {
                            "folder_name": f"{title}/{c['title']}",
                            "folder_id": c["id"],
                            "folder_url": folder_view_url(c["id"]),
                            "usable_for_video": False,
                            "rule": "第三者投稿・転載または参考素材のため自動流用対象外（映像生成には自社素材＋Muse 2を使用）",
                        }
                    )

        if not collected_images and not collected_videos:
            reference_only.append(
                {
                    "folder_name": title,
                    "folder_id": fid,
                    "folder_url": folder_view_url(fid),
                    "usable_for_video": False,
                    "rule": "実素材未検出（参考動画のみのため映像流用禁止）",
                }
            )
            continue

        primary_image = collected_images[0] if collected_images else None
        first_party_videos = [v for v in collected_videos if v.get("source_group") != "RED"]
        red_videos = [v for v in collected_videos if v.get("source_group") == "RED"]
        preferred_anchor_id = str(meta.get("preferred_anchor_id") or "")
        preferred_anchor = next(
            (a for a in (collected_images + first_party_videos + red_videos) if a["id"] == preferred_anchor_id),
            None,
        )
        primary_anchor = preferred_anchor or primary_image or (first_party_videos[0] if first_party_videos else collected_videos[0])

        usable_products.append(
            {
                "product_key": meta["product_key"],
                "case_id": meta["case_id"],
                "folder_name": title,
                "display_name": meta["display_name"],
                "short_label": meta["short_label"],
                "category": meta["category"],
                "before_after_eligible": bool(meta.get("before_after_eligible", False)),
                "folder_id": fid,
                "folder_url": folder_view_url(fid),
                "usable_subfolder_urls": usable_folder_urls,
                "image_count": len(collected_images),
                "first_party_video_count": len(first_party_videos),
                "red_video_count": len(red_videos),
                "total_usable_count": len(collected_images) + len(collected_videos),
                "primary_anchor_asset": primary_anchor,
                "color_note": meta["color_note"],
                "ng_summary": meta["ng_summary"],
                "images": collected_images,
                "videos": first_party_videos[:18] + red_videos[:8],
            }
        )

    order_keys = {"calm7": 0, "senseware_whitemusk": 1, "derma_u": 2, "tymo_curl": 3}
    usable_products.sort(key=lambda p: (order_keys.get(p["product_key"], 99), p["display_name"]))

    now_jst = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).strftime("%Y-%m-%d %H:%M:%S JST")
    return {
        "schema": "tiktok_shop_ai_os.drive_assets_live.v1",
        "version": "9.1.0",
        "synced_at": now_jst,
        "parent_folder_id": PARENT_FOLDER_ID,
        "parent_folder_url": PARENT_FOLDER_URL,
        "master_index_file_id": MASTER_MD_FILE_ID,
        "master_index_download_url": MASTER_MD_DOWNLOAD_URL,
        "direct_download_template": "https://drive.google.com/uc?export=download&id=<FILE_ID>",
        "policy": "『使用可（自社撮影・商品基準写真・素材サブフォルダ）』のファイルのみを @Image1 または実写Bロールとして使用する。『参考動画』フォルダ内の他人のTikTok投稿や画面録画を映像素材として流用することは厳禁。HDR HLG素材はSDR（bt709）へ色変換してから結合する。",
        "usable_products": usable_products,
        "common_assets": common_assets,
        "reference_only_folders": reference_only,
    }


def render_assets_index_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# 標準の共有素材置き場（Google Drive：TTSオートフロー / 自動同期）",
        "",
        f"> **全利用者共通のデフォルト素材ドライブ（ログイン不要・最終同期 {payload['synced_at']}）**：",
        f"> `{payload['parent_folder_url']}`",
        ">",
        "> - 全商品の詳細一覧（直DL）：`" + payload["master_index_download_url"] + "`",
        "> - 構造化JSONカタログ（Muse自動参照用）：`https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/drive_assets_live.v1.json`",
        "> - 個別ファイル直DL形式：`https://drive.google.com/uc?export=download&id=<ファイルID>`（閲覧ページURLではなく必ず `uc?export=download` を使う）",
        "",
        "---",
        "",
        "## 1. そのまま使える実素材登録済み商材（写真添付不要で自動取得可）",
        "",
        "| 商材名 | 使える実素材数 | 代表基準ファイル（`@Image1` / 実写直DL） | 色・案件注意点 |",
        "|---|---|---|---|",
    ]
    for p in payload["usable_products"]:
        cnt_parts = []
        if p["image_count"]:
            cnt_parts.append(f"静止画{p['image_count']}枚")
        if p["first_party_video_count"]:
            cnt_parts.append(f"自社動画{p['first_party_video_count']}本")
        if p["red_video_count"]:
            cnt_parts.append(f"RED条件付{p['red_video_count']}本")
        anchor = p["primary_anchor_asset"]
        lines.append(
            f"| **{p['display_name']}** ([フォルダ]({p['folder_url']})) | {'＋'.join(cnt_parts)} | "
            f"`{anchor['name']}` ([直DL]({anchor['download_url']})) | {p['color_note']} ／ {p['ng_summary']} |"
        )

    ca = payload["common_assets"]
    if ca.get("folder_url"):
        lines.extend(
            [
                "",
                "## 2. 共通補助素材（フリーBロール・共有フォント・矢印）",
                f"- **動画素材共通**：`{ca['folder_url']}`（フリー素材 {ca['free_broll_count']}本：`{ca['free_broll_folder_url']}`）",
            ]
        )
        if ca.get("fonts_folder_url"):
            lines.append(
                f"- **共有フォントフォルダ（SIL OFL 1.1）**：`{ca['fonts_folder_url']}`（標準：`MPLUSRounded1c-Black.ttf` ／ 注記：`MPLUSRounded1c-Bold.ttf`、`content/fonts/` に同梱済み）"
            )
            if ca.get("fonts"):
                lines.extend(
                    [
                        "",
                        "| フォントファイル | プリセット | 用途 | 同梱 | 直DL |",
                        "|---|---|---|---|---|",
                    ]
                )
                for fn in ca["fonts"]:
                    b_label = "同梱済" if fn.get("bundled") else "索引のみ"
                    pkey = f"`{fn['preset_key']}`" if fn.get("preset_key") else "—"
                    lines.append(
                        f"| `{fn['name']}` | {pkey} | {fn.get('usage', '')} | {b_label} | [直DL]({fn['download_url']}) |"
                    )
        if ca.get("arrows"):
            arrow_txt = " ／ ".join(
                f"`{ar['name']}` ([直DL]({ar['download_url']}))" for ar in ca["arrows"]
            )
            lines.append(f"- **矢印素材**：{arrow_txt}")

    lines.extend(
        [
            "",
            "## 3. 映像流用禁止フォルダ（他人のTikTok参考動画・研究のみ）",
            "- 以下のフォルダ内の動画は構成・訴求の研究用であり、映像素材として切り貼り・流用することは厳禁です：",
            "  " + " ／ ".join(f"`{r['folder_name']}`" for r in payload["reference_only_folders"]),
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync shared Google Drive TTS assets to drive_assets_live.v1.json")
    parser.add_argument("--out", type=Path, default=OUT_JSON_PATH)
    parser.add_argument(
        "--if-offline-keep",
        action="store_true",
        help="Keep existing JSON quietly if offline or Google Drive is unreachable",
    )
    args = parser.parse_args()

    try:
        payload = build_drive_payload()
    except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
        if args.if_offline_keep and args.out.exists():
            print(f"[sync_drive_assets] Offline/unreachable ({exc}); keeping existing {args.out}")
            return 0
        raise

    if args.if_offline_keep and args.out.exists() and len(payload.get("usable_products") or []) == 0:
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

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ASSETS_INDEX_MD_PATH.write_text(render_assets_index_markdown(payload), encoding="utf-8")
    print(
        f"[sync_drive_assets] Wrote {args.out} "
        f"(usable_products={len(payload['usable_products'])}, "
        f"reference_only={len(payload['reference_only_folders'])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
