#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render sample telops to prove telop.py and pick_style.py run in this checkout.

Fonts must already be present (python3 content/scripts/telop/fetch_fonts.py).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "base")
EXTRA = os.path.join(HERE, "extra")
TELOP = os.path.join(BASE, "telop.py")
PICK = os.path.join(EXTRA, "pick_style.py")


def run(cmd):
    print("+", " ".join(cmd))
    proc = subprocess.run(cmd, check=True, text=True, capture_output=True)
    if proc.stdout:
        print(proc.stdout, end="" if proc.stdout.endswith("\n") else "\n")
    return proc.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=os.path.join(HERE, "_smoke"))
    args = ap.parse_args()
    out = os.path.abspath(args.out_dir)
    os.makedirs(out, exist_ok=True)

    listed = run([sys.executable, TELOP, "--list"])
    ids = [line.split()[1] for line in listed.splitlines() if line.strip()[:1].isdigit()]
    if "kyouchou_yellow" not in ids or len(ids) < 32:
        raise SystemExit(f"base style list looks wrong ({len(ids)} ids)")

    fav_png = os.path.join(out, "kyouchou_yellow.png")
    run([
        sys.executable, TELOP,
        "--style", "kyouchou_yellow",
        "--text", "まさかの展開！",
        "--out", fav_png,
    ])

    picked_line = run([sys.executable, PICK, "--seed", "42"]).strip().splitlines()[-1]
    picked_id = picked_line.split("\t", 1)[0]
    pool = run([sys.executable, PICK, "--list"])
    pool_ids = [line.split()[1] for line in pool.splitlines() if line.strip()[:1].isdigit()]
    if len(pool_ids) != 28 or pool_ids[0] != "kyouchou_yellow":
        raise SystemExit(f"curated pool should be 28 styles starting with kyouchou_yellow, got {len(pool_ids)}")

    sys.path.insert(0, EXTRA)
    sys.path.insert(0, BASE)
    import telop
    import pick_style

    again = pick_style.pick(seed=42)
    if again["id"] != picked_id:
        raise SystemExit(f"CLI and import pick disagree: {picked_id} vs {again['id']}")
    picked_png = os.path.join(out, f"{again['id']}.png")
    img = telop.render(again, "黄色いカバンの\nマークから買えるよ", size=101, max_width=932)
    img.save(picked_png)
    print(f"picked {again['id']} {img.width}x{img.height} -> {picked_png}")

    favorite = pick_style.get("強調_黄オレンジ")
    if favorite["id"] != "kyouchou_yellow":
        raise SystemExit("favorite lookup failed")

    seen = set()
    for style in pick_style.load_all_styles():
        key = os.path.basename(style["font"])
        if key in seen:
            continue
        seen.add(key)
        sample = telop.render(style, "あア", size=64, ss=1, pad=4)
        if sample.mode != "RGBA" or sample.getbbox() is None or sample.width < 20:
            raise SystemExit(f"font render failed: {style['id']} {key}")
        print(f"font ok {key} via {style['id']} {sample.width}x{sample.height}")

    from PIL import Image
    fav = Image.open(fav_png)
    if fav.mode != "RGBA" or fav.width < 80 or fav.height < 40:
        raise SystemExit(f"favorite png looks empty: {fav.mode} {fav.size}")
    print(f"ok favorite {fav.size} picked={picked_id} fonts={len(seen)}")


if __name__ == "__main__":
    main()
