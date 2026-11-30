#!/usr/bin/env python3
"""Pick a cat-arrow overlay variant at random for the vertical-video render pipeline.

Usage:
  path=$(python3 pick_cat.py)                  # random
  path=$(python3 pick_cat.py --seed 02)        # reproducible per video id
  path=$(python3 pick_cat.py --id silver)      # specific variant
  python3 pick_cat.py --list
  python3 pick_cat.py --seed 02 --json

The returned file uses the same canvas (640x1138) as the original cat arrow, so
placement on a 1080x1920 video stays: scale 742x1318, overlay x=-244, y=845.
Paths are resolved next to this file (content/scripts/cat_arrow/).
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
MANIFEST = DIR / "manifest.json"


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def list_variants() -> list[dict]:
    return list(load_manifest()["variants"])


def resolve(variant: dict) -> dict:
    out = dict(variant)
    out["path"] = str(DIR / variant["file"])
    return out


def pick(seed=None, variant_id: str | None = None) -> dict:
    """Return one variant dict including an absolute 'path'.

    seed: any hashable value (int, str, ...). Same seed -> same variant.
    variant_id: pick this id instead of random (e.g. 'silver', '01_original').
    """
    variants = list_variants()
    if variant_id:
        key = str(variant_id).strip()
        for v in variants:
            if key in {v["id"], v["file"], Path(v["file"]).stem}:
                return resolve(v)
        known = ", ".join(v["id"] for v in variants)
        raise KeyError(f"unknown variant {variant_id!r}; expected one of: {known}")
    rng = random.Random(seed)
    return resolve(rng.choice(variants))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", default=None, help="reproducible seed (video id, integer, etc.)")
    p.add_argument("--id", dest="variant_id", default=None, help="pick a specific variant id")
    p.add_argument("--list", action="store_true", help="list variants and exit")
    p.add_argument("--json", action="store_true", dest="as_json", help="print full JSON instead of the path")
    args = p.parse_args(argv)

    if args.list:
        if args.as_json:
            json.dump(list_variants(), sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
        else:
            for v in list_variants():
                sys.stdout.write(f"{v['id']:14s}  {v['file']:22s}  {v['description']}\n")
        return 0

    # Allow numeric seeds to stay ints so --seed 02 and --seed 2 differ if passed as strings;
    # argparse gives a string; keep it as-is for stability ("02" != 2).
    seed = args.seed
    chosen = pick(seed=seed, variant_id=args.variant_id)
    if args.as_json:
        json.dump(chosen, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(chosen["path"] + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
