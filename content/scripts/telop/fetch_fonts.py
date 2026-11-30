#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Download telop fonts from the official google/fonts GitHub repository.

TTF files are not committed. The faces this pack actually renders are about
80MB (static Japanese families plus two Noto JP variable fonts). This repo
does not use Git LFS, and `content/` is copied wholesale into the GitHub Pages
artifact, so vendoring the binaries would bloat every clone and every deploy.
Run this once per checkout. Licenses already shipped with the extra pack stay
in extra/font_licenses/; this script also saves the upstream OFL / Apache
text next to the downloaded files.

Cherry Bomb One is intentionally omitted: the extra pack does not use it
(its kanji coverage is too thin for these captions).

The 32 base styles also need faces that were not in the extra-pack font list:
M PLUS Rounded 1c ExtraBold, DotGothic16, BIZ UDPMincho Bold, and Noto Sans /
Serif JP Bold. google/fonts ships Noto Sans JP and Noto Serif JP as variable
fonts only; telop.py sets the wght axis to 700 (Bold) when a style has
font_weight.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import urllib.error
import urllib.request
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
LICENSE_DIR = os.path.join(FONT_DIR, "licenses")
RAW = "https://raw.githubusercontent.com/google/fonts/main/"

# (path inside google/fonts, filename written under fonts/)
FONTS = [
    ("ofl/mplusrounded1c/MPLUSRounded1c-Black.ttf", "MPLUSRounded1c-Black.ttf"),
    ("ofl/mplusrounded1c/MPLUSRounded1c-ExtraBold.ttf", "MPLUSRounded1c-ExtraBold.ttf"),
    ("ofl/mplus1p/MPLUS1p-Black.ttf", "MPLUS1p-Black.ttf"),
    ("ofl/delagothicone/DelaGothicOne-Regular.ttf", "DelaGothicOne-Regular.ttf"),
    ("ofl/rocknrollone/RocknRollOne-Regular.ttf", "RocknRollOne-Regular.ttf"),
    ("ofl/reggaeone/ReggaeOne-Regular.ttf", "ReggaeOne-Regular.ttf"),
    ("ofl/yuseimagic/YuseiMagic-Regular.ttf", "YuseiMagic-Regular.ttf"),
    ("ofl/zenmarugothic/ZenMaruGothic-Black.ttf", "ZenMaruGothic-Black.ttf"),
    ("ofl/mochiypopone/MochiyPopOne-Regular.ttf", "MochiyPopOne-Regular.ttf"),
    ("ofl/hachimarupop/HachiMaruPop-Regular.ttf", "HachiMaruPop-Regular.ttf"),
    ("ofl/pottaone/PottaOne-Regular.ttf", "PottaOne-Regular.ttf"),
    ("ofl/rampartone/RampartOne-Regular.ttf", "RampartOne-Regular.ttf"),
    ("ofl/kiwimaru/KiwiMaru-Medium.ttf", "KiwiMaru-Medium.ttf"),
    ("ofl/kaiseidecol/KaiseiDecol-Bold.ttf", "KaiseiDecol-Bold.ttf"),
    ("apache/kosugimaru/KosugiMaru-Regular.ttf", "KosugiMaru-Regular.ttf"),
    ("ofl/dotgothic16/DotGothic16-Regular.ttf", "DotGothic16-Regular.ttf"),
    ("ofl/bizudpmincho/BIZUDPMincho-Bold.ttf", "BIZUDPMincho-Bold.ttf"),
    ("ofl/notosansjp/NotoSansJP[wght].ttf", "NotoSansJP[wght].ttf"),
    ("ofl/notoserifjp/NotoSerifJP[wght].ttf", "NotoSerifJP[wght].ttf"),
]

# google/fonts の ofl/mplusrounded1c には OFL.txt が無い。同梱の本文を使う。
BUNDLED_LICENSES = {
    "OFL-mplusrounded1c.txt": os.path.join(HERE, "extra", "font_licenses", "OFL_MPLUSRounded1c.txt"),
}

LICENSES = [
    ("ofl/mplusrounded1c/OFL.txt", "OFL-mplusrounded1c.txt"),
    ("ofl/mplus1p/OFL.txt", "OFL-mplus1p.txt"),
    ("ofl/delagothicone/OFL.txt", "OFL-delagothicone.txt"),
    ("ofl/rocknrollone/OFL.txt", "OFL-rocknrollone.txt"),
    ("ofl/reggaeone/OFL.txt", "OFL-reggaeone.txt"),
    ("ofl/yuseimagic/OFL.txt", "OFL-yuseimagic.txt"),
    ("ofl/zenmarugothic/OFL.txt", "OFL-zenmarugothic.txt"),
    ("ofl/mochiypopone/OFL.txt", "OFL-mochiypopone.txt"),
    ("ofl/hachimarupop/OFL.txt", "OFL-hachimarupop.txt"),
    ("ofl/pottaone/OFL.txt", "OFL-pottaone.txt"),
    ("ofl/rampartone/OFL.txt", "OFL-rampartone.txt"),
    ("ofl/kiwimaru/OFL.txt", "OFL-kiwimaru.txt"),
    ("ofl/kaiseidecol/OFL.txt", "OFL-kaiseidecol.txt"),
    ("apache/kosugimaru/LICENSE.txt", "LICENSE-kosugimaru.txt"),
    ("ofl/dotgothic16/OFL.txt", "OFL-dotgothic16.txt"),
    ("ofl/bizudpmincho/OFL.txt", "OFL-bizudpmincho.txt"),
    ("ofl/notosansjp/OFL.txt", "OFL-notosansjp.txt"),
    ("ofl/notoserifjp/OFL.txt", "OFL-notoserifjp.txt"),
]


def _url(repo_path: str) -> str:
    return RAW + "/".join(quote(part) for part in repo_path.split("/"))


def _looks_like_font(path: str) -> bool:
    try:
        with open(path, "rb") as f:
            magic = f.read(4)
    except OSError:
        return False
    return magic in (b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1") or magic[:4] == b"\x00\x01\x00\x00"


def _download(repo_path: str, dest: str, min_bytes: int, force: bool) -> str:
    if not force and os.path.isfile(dest) and os.path.getsize(dest) >= min_bytes:
        if min_bytes > 10_000 and not _looks_like_font(dest):
            pass
        else:
            print(f"skip  {os.path.basename(dest)}")
            return "skip"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    url = _url(repo_path)
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": "tiktok-shop-ai-os-telop-fetch"})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp, open(tmp, "wb") as out:
            while True:
                chunk = resp.read(1024 * 256)
                if not chunk:
                    break
                out.write(chunk)
    except urllib.error.HTTPError as exc:
        if os.path.exists(tmp):
            os.remove(tmp)
        if exc.code == 404:
            return "missing"
        raise SystemExit(f"download failed: {url}\n{exc}")
    except Exception as exc:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise SystemExit(f"download failed: {url}\n{exc}")
    size = os.path.getsize(tmp)
    if size < min_bytes:
        os.remove(tmp)
        raise SystemExit(f"download too small ({size} bytes): {url}")
    os.replace(tmp, dest)
    print(f"got   {os.path.basename(dest)}  {size / 1024 / 1024:.2f} MB")
    return "got"


def main():
    ap = argparse.ArgumentParser(description="google/fonts からテロップ用 TTF を取得する")
    ap.add_argument("--force", action="store_true", help="既存ファイルも取り直す")
    ap.add_argument("--dir", default=FONT_DIR, help="保存先（既定: content/scripts/telop/fonts）")
    args = ap.parse_args()
    font_dir = os.path.abspath(args.dir)
    license_dir = os.path.join(font_dir, "licenses")
    os.makedirs(license_dir, exist_ok=True)
    got = skipped = 0
    for repo_path, name in FONTS:
        status = _download(repo_path, os.path.join(font_dir, name), 100_000, args.force)
        if not _looks_like_font(os.path.join(font_dir, name)):
            raise SystemExit(f"not a font file: {name}")
        got += status == "got"
        skipped += status == "skip"
    for repo_path, name in LICENSES:
        dest = os.path.join(license_dir, name)
        status = _download(repo_path, dest, 400, args.force)
        if status == "missing":
            bundled = BUNDLED_LICENSES.get(name)
            if not bundled or not os.path.isfile(bundled):
                raise SystemExit(f"license not on google/fonts and no bundled copy: {name}")
            shutil.copyfile(bundled, dest)
            print(f"copy  {name}  (bundled; upstream OFL.txt is absent)")
            status = "got"
        got += status == "got"
        skipped += status == "skip"
    print(f"fonts: {font_dir}")
    print(f"downloaded {got}, already present {skipped}")


if __name__ == "__main__":
    sys.exit(main() or 0)
