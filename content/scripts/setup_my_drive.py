#!/usr/bin/env python3
"""
Local CLI Automatic Google Drive Provisioner (`setup_my_drive.py`) for TikTok Shop AI OS v20.0.

Auto-detects a mounted Google Drive Desktop folder (or uses --target-dir / workspace/my_drive),
creates the full `TikTok Shop Studio（マイ素材ドライブ）` hierarchy, idempotently copies all 23
starter assets (SIL OFL 1.1 fonts, arrows, CC0 SFX, generic 9:16 backdrop clips, templates),
scans `01_案件素材/*`, and writes `workspace_config.v1.json` (1-click importable into the Web UI).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DIR = REPO_ROOT / "content"
MANIFEST_PATH = CONTENT_DIR / "starter-kit" / "manifest.json"
DEFAULT_ROOT_NAME = "TikTok Shop Studio（マイ素材ドライブ）"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm"}
EXCLUDE_RE = re.compile(r"参考|ScreenRecording", re.I)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_google_drive_desktop_dir() -> Path | None:
    """Detect mounted Google Drive Desktop My Drive on macOS or Windows."""
    home = Path.home()
    candidates: list[Path] = []
    cloud_storage = home / "Library" / "CloudStorage"
    if cloud_storage.is_dir():
        for gd in sorted(cloud_storage.glob("GoogleDrive-*")):
            for sub in ("マイドライブ", "My Drive"):
                p = gd / sub
                if p.is_dir():
                    candidates.append(p)
    for rel in (
        home / "Google Drive" / "マイドライブ",
        home / "Google Drive" / "My Drive",
        Path("G:/マイドライブ"),
        Path("G:/My Drive"),
    ):
        if rel.is_dir():
            candidates.append(rel)
    return candidates[0] if candidates else None


def make_slug_key(folder_name: str) -> str:
    ascii_slug = re.sub(r"[^a-z0-9]+", "_", folder_name.lower()).strip("_")
    if len(ascii_slug) >= 2:
        return ascii_slug[:32]
    digest = hashlib.sha1(folder_name.encode("utf-8")).hexdigest()[:10]
    return f"case_{digest}"


def parse_case_memo_text(raw_text: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    current_list_key: str | None = None
    for line in raw_text.splitlines():
        m = re.match(r"^\s*([^:：]+)\s*[:：]\s*(.*?)\s*$", line)
        if not m:
            cont = line.strip().lstrip("-・* ").strip()
            if cont and current_list_key in ("confirmed_facts", "ng_words"):
                out.setdefault(current_list_key, []).append(cont)
            elif cont and current_list_key == "required_legal_note":
                prev = str(out.get("required_legal_note") or "")
                out["required_legal_note"] = (prev + "\n" + cont).strip()
            continue
        k, v = m.group(1).strip(), m.group(2).strip()
        current_list_key = None
        if k in ("商品名", "案件名"):
            if v:
                out["display_name"] = v
        elif k in ("カテゴリ", "ジャンル"):
            if v:
                out["category"] = v
        elif k in ("前後比較", "使用前後比較"):
            if v:
                out["before_after_eligible"] = bool(re.match(r"^(ok|true|yes|あり|可|使える)$", v, re.I))
        elif k in ("確定事実", "特徴"):
            current_list_key = "confirmed_facts"
            if v:
                out["confirmed_facts"] = [s.strip() for s in re.split(r"[/／|｜]", v) if s.strip()]
        elif k in ("NGワード", "NG", "注意点"):
            current_list_key = "ng_words"
            if v:
                out["ng_words"] = [s.strip() for s in re.split(r"[,、/／]", v) if s.strip()]
        elif k in ("常時注記",):
            current_list_key = "required_legal_note"
            if v:
                out["required_legal_note"] = v.replace("\\n", "\n")
    return out


def collect_case_media(folder: Path, source_group: str, root_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    images: list[dict[str, Any]] = []
    videos: list[dict[str, Any]] = []
    if not folder.is_dir():
        return images, videos
    for child in sorted(folder.iterdir()):
        if not child.is_file() or child.name.startswith(".") or EXCLUDE_RE.search(child.name):
            continue
        ext = child.suffix.lower()
        rel_posix = child.relative_to(root_dir).as_posix()
        fid = hashlib.sha1(rel_posix.encode("utf-8")).hexdigest()[:12]
        if ext in IMAGE_EXTS:
            images.append(
                {
                    "name": child.name,
                    "id": f"local_{fid}",
                    "kind": "image",
                    "source_group": source_group,
                    "rel_path": rel_posix,
                    "download_url": "",
                }
            )
        elif ext in VIDEO_EXTS:
            videos.append(
                {
                    "name": child.name,
                    "id": f"local_{fid}",
                    "kind": "video",
                    "source_group": source_group,
                    "rel_path": rel_posix,
                    "download_url": "",
                }
            )
    return images, videos


def scan_cases_dir(root_dir: Path) -> list[dict[str, Any]]:
    cases_dir = root_dir / "01_案件素材"
    if not cases_dir.is_dir():
        return []
    cases: list[dict[str, Any]] = []
    for sub in sorted(cases_dir.iterdir()):
        if not sub.is_dir() or sub.name.startswith("_") or sub.name.startswith(".") or "参考" in sub.name:
            continue

        meta: dict[str, Any] = {}
        memo_path = sub / "案件メモ.txt"
        if memo_path.is_file():
            meta.update(parse_case_memo_text(memo_path.read_text(encoding="utf-8", errors="replace")))
        meta_json_path = sub / "case_meta.json"
        if meta_json_path.is_file():
            try:
                loaded = json.loads(meta_json_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    meta.update(loaded)
            except Exception:
                pass

        images, videos = collect_case_media(sub, "直下素材", root_dir)
        for nested in sorted(sub.iterdir()):
            if not nested.is_dir() or nested.name.startswith(".") or "参考" in nested.name or nested.name.upper() == "RED":
                continue
            n_imgs, n_vids = collect_case_media(nested, nested.name, root_dir)
            images.extend(n_imgs)
            videos.extend(n_vids)

        display_name = str(meta.get("display_name") or sub.name).strip()
        short_label = str(meta.get("short_label") or display_name).strip()
        pkey = str(meta.get("product_key") or make_slug_key(sub.name)).strip()
        ng_words = list(meta.get("ng_words") or [])
        ng_summary = str(
            meta.get("ng_summary")
            or (
                "避けたい表現：" + "・".join(ng_words)
                if ng_words
                else "未確認の価格・割引率・効能断定を避け、確認済み事実と実物素材で見せる。"
            )
        )
        primary_anchor = images[0] if images else (videos[0] if videos else None)

        cases.append(
            {
                "product_key": pkey,
                "case_id": str(meta.get("case_id") or pkey),
                "folder_name": sub.name,
                "display_name": display_name,
                "short_label": short_label,
                "category": str(meta.get("category") or "その他"),
                "before_after_eligible": bool(meta.get("before_after_eligible", False)),
                "confirmed_facts": list(meta.get("confirmed_facts") or []),
                "ng_words": ng_words,
                "ng_summary": ng_summary,
                "required_legal_note": str(meta.get("required_legal_note") or ""),
                "folder_id": "",
                "folder_url": "",
                "image_count": len(images),
                "first_party_video_count": len(videos),
                "red_video_count": 0,
                "total_usable_count": len(images) + len(videos),
                "primary_anchor_asset": primary_anchor,
                "images": images,
                "videos": videos,
            }
        )
    return cases


def provision_local_drive(
    target_dir: Path,
    root_name: str = DEFAULT_ROOT_NAME,
    scan_only: bool = False,
) -> dict[str, Any]:
    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Starter kit manifest not found at {MANIFEST_PATH}. Run python3 content/scripts/build_starter_kit.py first."
        )
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    root_dir = target_dir / root_name

    copied = 0
    skipped = 0
    if not scan_only:
        for rel_folder in manifest.get("drive_folders") or []:
            (root_dir / rel_folder).mkdir(parents=True, exist_ok=True)
        for asset in manifest.get("assets") or []:
            src = CONTENT_DIR / asset["source_rel_url"]
            dst = root_dir / asset["drive_subfolder"] / asset["name"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.is_file() and dst.stat().st_size == src.stat().st_size:
                if sha256_file(dst) == asset["sha256"]:
                    skipped += 1
                    continue
            shutil.copy2(src, dst)
            copied += 1

    cases = scan_cases_dir(root_dir)
    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    workspace_cfg = {
        "schema": "tiktok_shop_ai_os.user_workspace.v1",
        "version": "20.0.0",
        "synced_at": now_iso,
        "drive_connection": {
            "mode": "local_sync",
            "root_folder_id": "",
            "root_folder_name": root_name,
            "root_folder_url": "",
            "starter_assets_count": len(manifest.get("assets") or []),
        },
        "cases": cases,
    }
    root_dir.mkdir(parents=True, exist_ok=True)
    config_path = root_dir / "workspace_config.v1.json"
    config_path.write_text(json.dumps(workspace_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "ok": True,
        "root_dir": str(root_dir),
        "config_path": str(config_path),
        "copied_assets": copied,
        "skipped_assets": skipped,
        "starter_assets_total": len(manifest.get("assets") or []),
        "cases_discovered": len(cases),
        "workspace_config": workspace_cfg,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Automatically provision personal Google Drive / local workspace with starter assets"
    )
    parser.add_argument(
        "--target-dir",
        type=Path,
        default=None,
        help="Base directory where the root folder is created (auto-detects Google Drive Desktop if omitted)",
    )
    parser.add_argument("--root-name", default=DEFAULT_ROOT_NAME, help="Root Drive folder name")
    parser.add_argument("--scan-only", action="store_true", help="Only scan 01_案件素材/* and refresh workspace_config.v1.json")
    parser.add_argument("--json", action="store_true", help="Print JSON summary")
    args = parser.parse_args()

    if args.target_dir is not None:
        base_dir = args.target_dir.expanduser().resolve()
        source_mode = "explicit_target_dir"
    else:
        detected = detect_google_drive_desktop_dir()
        if detected is not None:
            base_dir = detected
            source_mode = "google_drive_desktop"
        else:
            base_dir = REPO_ROOT / "workspace" / "my_drive"
            source_mode = "local_fallback"

    result = provision_local_drive(target_dir=base_dir, root_name=args.root_name, scan_only=args.scan_only)
    result["detection_mode"] = source_mode

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"[setup_my_drive] Provisioned ({source_mode}): {result['root_dir']}")
        print(
            f"  - Starter assets: {result['starter_assets_total']} total "
            f"(copied={result['copied_assets']}, already_present={result['skipped_assets']})"
        )
        print(f"  - User cases discovered in 01_案件素材/: {result['cases_discovered']}")
        print(f"  - Importable Web UI config written to: {result['config_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
