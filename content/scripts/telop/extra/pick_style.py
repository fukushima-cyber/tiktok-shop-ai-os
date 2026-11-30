#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pick a telop style for telop.py.

    import sys
    from pathlib import Path
    pack = Path(__file__).resolve().parents[1]   # content/scripts/telop
    sys.path.insert(0, str(pack / "extra"))
    sys.path.insert(0, str(pack / "base"))
    import telop, pick_style

    st = pick_style.pick()            # random from curated pool
    st = pick_style.pick(seed=42)     # reproducible
    st = pick_style.get("dela_kiiro") # by id or Japanese name
    img = telop.render(st, "黄色いカバンの\\nマークから買えるよ", size=101, max_width=932)

CLI (repo root):
    python3 content/scripts/telop/extra/pick_style.py
    python3 content/scripts/telop/extra/pick_style.py --seed 42
    python3 content/scripts/telop/extra/pick_style.py --list
    python3 content/scripts/telop/extra/pick_style.py --get デラ_黄オレンジ
"""
from __future__ import annotations
import argparse, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK_ROOT = os.path.dirname(HERE)
BASE_DIR = os.path.join(PACK_ROOT, "base")
ORIGINAL_STYLES = os.path.join(BASE_DIR, "styles.json")
EXTRA_STYLES = os.path.join(HERE, "styles.json")
REGISTRY = os.path.join(HERE, "registry.json")
TELOP_DIR = BASE_DIR


def _read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_registry():
    return _read_json(REGISTRY)


def load_original_styles():
    data = _read_json(ORIGINAL_STYLES)
    return data["styles"] if isinstance(data, dict) else data


def load_extra_styles():
    data = _read_json(EXTRA_STYLES)
    styles = data["styles"] if isinstance(data, dict) else data
    return styles


def load_all_styles():
    """Original 32 + extra. Extra ids come first so find() prefers them on clash (none expected)."""
    return list(load_extra_styles()) + list(load_original_styles())


def find_style(styles, key):
    key = str(key).strip()
    for s in styles:
        if key in (s["id"], s["name"]):
            return s
    cands = [s for s in styles if key in s["id"] or key in s["name"]]
    if len(cands) == 1:
        return cands[0]
    raise KeyError(f"style not found: {key}")


def get(key):
    """Return a style dict usable with telop.render()."""
    return find_style(load_all_styles(), key)


def curated_ids():
    reg = load_registry()
    return [s["id"] for s in reg["styles"] if s.get("pool", True)]


def list_pool():
    """Return style dicts in the curated random pool (favorite + new pool styles)."""
    ids = curated_ids()
    all_st = {s["id"]: s for s in load_all_styles()}
    out = []
    for i in ids:
        if i not in all_st:
            raise KeyError(f"registry id missing from styles: {i}")
        out.append(all_st[i])
    return out


def pick(seed=None, pool="curated"):
    """
    Pick one style dict at random.

    seed: int, str, or None. If set, the choice is deterministic.
    pool: "curated" (default; favorite + new styles) or "extra" (new styles only)
          or "all" (original 32 + extra).
    """
    if pool == "curated":
        styles = list_pool()
    elif pool == "extra":
        styles = [s for s in load_extra_styles() if s.get("pool", True)]
    elif pool == "all":
        styles = load_all_styles()
    else:
        raise ValueError(f"unknown pool: {pool}")
    if not styles:
        raise RuntimeError("style pool is empty")
    rng = random.Random(seed)
    return rng.choice(styles)


def _cli():
    ap = argparse.ArgumentParser(description="Pick a telop style for telop.render()")
    ap.add_argument("--seed", default=None, help="optional seed for a reproducible pick")
    ap.add_argument("--pool", default="curated", choices=["curated", "extra", "all"])
    ap.add_argument("--list", action="store_true", help="list the chosen pool")
    ap.add_argument("--get", help="look up one style by id or Japanese name")
    a = ap.parse_args()
    seed = a.seed
    if seed is not None and str(seed).lstrip("-").isdigit():
        seed = int(seed)
    if a.list:
        if a.pool == "curated":
            styles = list_pool()
        elif a.pool == "extra":
            styles = load_extra_styles()
        else:
            styles = load_all_styles()
        for i, s in enumerate(styles, 1):
            flag = "pool" if s.get("pool", s["id"] in curated_ids()) else "    "
            print(f"{i:02d}  {s['id']:<22} {s['name']:<16} {s.get('font_name','')}  {flag}")
        return
    if a.get:
        st = get(a.get)
    else:
        st = pick(seed=seed, pool=a.pool)
    print(f"{st['id']}\t{st['name']}\t{st.get('font_name','')}")
    return st


if __name__ == "__main__":
    _cli()
