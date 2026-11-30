#!/usr/bin/env python3
"""Build cat-arrow overlay variants from the original 猫矢印.gif.

Does not modify the source file or Google Drive. Outputs same-canvas
(640x1138) animated GIFs so existing placement (scale 742x1318, overlay
-244:845) keeps working.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
SRC = HERE / "01_original.gif"
OUT = HERE
WORK = Path("/tmp/cat_arrow_build")
CANVAS = (640, 1138)  # w, h
DURATION_MS = 100
# Visual centre of the sticker (from the source bbox), used for motion.
CX, CY = 330.0, 561.0

VARIANTS = [
    {
        "id": "original",
        "file": "01_original.gif",
        "title": "オリジナル",
        "description": "もともとの茶トラ。やわらかく左右に揺れる",
        "motion": "original sway",
        "recolor": None,
        "source_copy": True,
    },
    {
        "id": "silver",
        "file": "02_silver.gif",
        "title": "シルバー",
        "description": "シルバーのサバトラ風。動きはオリジナルと同じ",
        "motion": "original sway",
        "recolor": "silver",
    },
    {
        "id": "cream",
        "file": "03_cream.gif",
        "title": "クリーム",
        "description": "クリームがかった薄い毛色。動きはオリジナルと同じ",
        "motion": "original sway",
        "recolor": "cream",
    },
    {
        "id": "chocolate",
        "file": "04_chocolate.gif",
        "title": "チョコレート",
        "description": "少し赤みのあるチョコ／さび色。動きはオリジナルと同じ",
        "motion": "original sway",
        "recolor": "chocolate",
    },
    {
        "id": "bob",
        "file": "05_bob.gif",
        "title": "ボビング",
        "description": "もともとの毛色で、大きめに上下へ跳ねる",
        "motion": "exaggerated vertical bob",
        "recolor": None,
        "anim": "bob",
    },
    {
        "id": "wiggle",
        "file": "06_wiggle.gif",
        "title": "ウィグル",
        "description": "もともとの毛色で、左右に首を振るように揺れる",
        "motion": "rotation wiggle",
        "recolor": None,
        "anim": "wiggle",
    },
    {
        "id": "point_right",
        "file": "07_point_right.gif",
        "title": "右下指し",
        "description": "黄色の手が右下（ショップボタン側）を指すように少し傾く",
        "motion": "hands tilted down-right plus gentle bob",
        "recolor": None,
        "anim": "point_right",
    },
    {
        "id": "hands_tap",
        "file": "08_hands_tap.gif",
        "title": "トントン",
        "description": "黄色の手が左右交互にトントンと下を指す",
        "motion": "alternating hand taps",
        "recolor": None,
        "anim": "hands_tap",
    },
]


def load_frames(path: Path) -> list[np.ndarray]:
    im = Image.open(path)
    frames = []
    for fr in ImageSequence.Iterator(im):
        arr = np.array(fr.convert("RGBA"))
        # Keep alpha; zero out RGB of fully transparent pixels so no green key leaks.
        a = arr[:, :, 3]
        arr[a == 0] = (0, 0, 0, 0)
        frames.append(arr)
    return frames


def hand_mask(rgba: np.ndarray, tight: bool = False) -> np.ndarray:
    rgb = rgba[:, :, :3]
    a = rgba[:, :, 3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    visible = a >= 128
    # Strict yellow for the emoji hands; orange fur is H ~10-18 and must be excluded.
    core = visible & (h >= 22) & (h <= 36) & (s >= 70) & (v >= 140)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core.astype(np.uint8), 8)
    items = sorted(((st[i, cv2.CC_STAT_AREA], i) for i in range(1, n)), reverse=True)
    keep = np.zeros(a.shape, dtype=bool)
    taken = 0
    # Tight: yellow + nearby white outline only, so chest fur is not excluded from recolor.
    ksz = 9 if tight else 17
    white = visible & (s <= 55) & (v >= 180)
    for area, i in items:
        if area < 200:
            continue
        if taken >= 2:
            break
        m = lab == i
        d = cv2.dilate(m.astype(np.uint8), np.ones((ksz, ksz), np.uint8), iterations=1).astype(bool)
        if tight:
            m2 = (d & core) | (d & white)
        else:
            m2 = d & visible
        m2 = cv2.morphologyEx(m2.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(bool)
        keep |= m2
        taken += 1
    # Attach the original sticker's small motion-dash marks so they travel with the hand.
    vis = visible
    leftover = (vis & ~keep).astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(leftover, 8)
    near = cv2.dilate(keep.astype(np.uint8), np.ones((41, 41), np.uint8), 1).astype(bool)
    for j in range(1, n2):
        if st2[j, cv2.CC_STAT_AREA] > 800:
            continue
        msk = lab2 == j
        if (msk & near).any():
            keep |= msk
    return keep


def split_hands(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    items = sorted(((st[i, cv2.CC_STAT_AREA], i) for i in range(1, n)), reverse=True)
    comps = []
    for area, i in items[:2]:
        if area < 200:
            continue
        m = lab == i
        ys, xs = np.where(m)
        comps.append((xs.mean(), m))
    comps.sort(key=lambda t: t[0])  # left, right
    if len(comps) == 0:
        z = np.zeros_like(mask)
        return z, z
    if len(comps) == 1:
        return comps[0][1], np.zeros_like(mask)
    return comps[0][1], comps[1][1]


def layers(rgba: np.ndarray, hands: np.ndarray) -> dict[str, np.ndarray]:
    rgb = rgba[:, :, :3]
    a = rgba[:, :, 3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    visible = a >= 128
    whites = visible & ~hands & (s <= 45) & (v >= 185)
    pink = visible & ~hands & (s >= 40) & (v >= 50) & ((h <= 8) | (h >= 150))
    dark = visible & ~hands & (v <= 45)
    fur = visible & ~hands & ~pink & (
        ((h >= 5) & (h <= 27) & (s >= 20) & (v >= 35))
        | ((s >= 15) & (s < 50) & (v >= 40) & (v < 200) & (h >= 5) & (h <= 30))
    )
    other = visible & ~hands & ~fur & ~whites & ~pink & ~dark
    # Absorb leftover edge / ear-tip pixels into fur so recolors don't leave orange patches.
    fur = fur | other
    return dict(hands=hands, fur=fur, whites=whites, pink=pink, dark=dark, visible=visible)


def recolor_fur(rgba: np.ndarray, fur_mask: np.ndarray, mode: str) -> np.ndarray:
    out = rgba.copy()
    hsv = cv2.cvtColor(out[:, :, :3], cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    m = fur_mask
    if mode == "silver":
        s[m] = np.clip(s[m] * 0.18 + 12, 0, 255)
        h[m] = 12
        v[m] = np.clip(v[m] * 1.05 + 8, 0, 255)
    elif mode == "cream":
        s[m] = np.clip(s[m] * 0.55, 0, 255)
        h[m] = np.clip(h[m] * 0.6 + 12, 0, 179)
        v[m] = np.clip(v[m] * 1.12 + 18, 0, 255)
    elif mode == "chocolate":
        s[m] = np.clip(s[m] * 1.15 + 8, 0, 255)
        h[m] = np.clip(h[m] * 0.55 + 4, 0, 179)
        v[m] = np.clip(v[m] * 0.72, 0, 255)
    else:
        raise ValueError(mode)
    hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2] = h, s, v
    new = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    out[m, :3] = new[m]
    out[out[:, :, 3] == 0] = (0, 0, 0, 0)
    return out


def warp(arr: np.ndarray, angle: float = 0.0, dx: float = 0.0, dy: float = 0.0,
         cx: float = CX, cy: float = CY) -> np.ndarray:
    h, w = arr.shape[:2]
    M = cv2.getRotationMatrix2D((cx, cy), angle, 1.0)
    M[0, 2] += dx
    M[1, 2] += dy
    out = cv2.warpAffine(
        arr, M, (w, h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )
    # Clean almost-transparent crumbs from interpolation.
    out[out[:, :, 3] < 12] = (0, 0, 0, 0)
    return out


def clean_crumbs(arr: np.ndarray, min_area: int = 40) -> np.ndarray:
    """Drop tiny isolated blobs left by rotation interpolation."""
    vis = (arr[:, :, 3] >= 12).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(vis, 8)
    out = arr.copy()
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < min_area:
            out[lab == i] = (0, 0, 0, 0)
    return out


def extract_sprite(arr: np.ndarray, mask: np.ndarray) -> np.ndarray:
    spr = arr.copy()
    spr[~mask] = (0, 0, 0, 0)
    return spr


def build_cat_atlas(frames: list[np.ndarray], hand_masks: list[np.ndarray]) -> np.ndarray:
    atlas = np.zeros_like(frames[0])
    filled = np.zeros(frames[0].shape[:2], dtype=bool)
    for fr, hm in zip(frames, hand_masks):
        vis = fr[:, :, 3] >= 128
        take = vis & ~hm & ~filled
        atlas[take] = fr[take]
        filled |= take
    return atlas


def cat_layer(fr: np.ndarray, hm: np.ndarray, atlas: np.ndarray) -> np.ndarray:
    cat = fr.copy()
    holes = hm
    cat[holes] = (0, 0, 0, 0)
    fill = holes & (atlas[:, :, 3] >= 128)
    cat[fill] = atlas[fill]
    return cat


def compose(base: np.ndarray, *layers_rgba: np.ndarray) -> np.ndarray:
    out = base.copy()
    for lay in layers_rgba:
        a = lay[:, :, 3].astype(np.float32) / 255.0
        if a.max() == 0:
            continue
        alpha = a[:, :, None]
        out[:, :, :3] = (out[:, :, :3] * (1 - alpha) + lay[:, :, :3] * alpha).astype(np.uint8)
        out[:, :, 3] = np.clip(out[:, :, 3].astype(np.float32) * (1 - a) + lay[:, :, 3] * a, 0, 255).astype(np.uint8)
    out[out[:, :, 3] == 0] = (0, 0, 0, 0)
    return out


def animate(frames, hand_masks, atlas, kind, index, recolored=None):
    src = recolored if recolored is not None else frames[index]
    n = len(frames)
    t = index / n
    if kind is None:
        return src
    if kind == "bob":
        # ~1.2s period, noticeable bounce but stays below the price.
        dy = 18.0 * math.sin(2 * math.pi * index / 12.0)
        return warp(src, dy=dy)
    if kind == "wiggle":
        angle = 8.0 * math.sin(2 * math.pi * index / 16.0)
        dx = 6.0 * math.sin(2 * math.pi * index / 16.0)
        return warp(src, angle=angle, dx=dx)
    if kind == "point_right":
        # Rotate each hand around its own wrist so fingers point more down-right
        # (toward the shop-button / centre) without the whole sticker swinging out.
        # Head stays put for price safety. Gentle bob keeps it alive.
        cat = cat_layer(src, hand_masks[index], atlas)
        left_m, right_m = split_hands(hand_masks[index])
        bob = 8.0 * math.sin(2 * math.pi * index / 16.0)
        ang = 22.0 + 3.0 * math.sin(2 * math.pi * index / 20.0)
        layers = [cat]
        for mask in (left_m, right_m):
            if mask.sum() < 50:
                continue
            spr = extract_sprite(src, mask)
            ys, xs = np.where(mask)
            py = float(np.percentile(ys, 8))
            top = xs[ys <= np.percentile(ys, 20)]
            px = float(top.mean()) if len(top) else float(xs.mean())
            layers.append(warp(spr, angle=ang, dy=bob, cx=px, cy=py))
        return clean_crumbs(compose(*layers))
    if kind == "hands_tap":
        cat = cat_layer(src, hand_masks[index], atlas)
        left_m, right_m = split_hands(hand_masks[index])
        left = extract_sprite(src, left_m)
        right = extract_sprite(src, right_m)
        # Alternating taps, ~1.0s period.
        dy_l = 18.0 * math.sin(2 * math.pi * index / 10.0)
        dy_r = 18.0 * math.sin(2 * math.pi * index / 10.0 + math.pi)
        left_w = warp(left, dy=dy_l)
        right_w = warp(right, dy=dy_r)
        return clean_crumbs(compose(cat, left_w, right_w))
    raise ValueError(kind)


def write_png_sequence(frames_out: list[np.ndarray], d: Path) -> None:
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for i, fr in enumerate(frames_out):
        Image.fromarray(fr).save(d / f"{i:04d}.png", optimize=False)


def encode_gif(png_dir: Path, dest: Path, fps: float = 10.0) -> None:
    pal = png_dir / "_palette.png"
    seq = str(png_dir / "%04d.png")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(fps), "-i", seq,
            "-vf", "palettegen=max_colors=255:reserve_transparent=1:stats_mode=full",
            str(pal),
        ],
        check=True,
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp.gif")
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(fps), "-i", seq, "-i", str(pal),
            "-lavfi", "paletteuse=dither=sierra2_4a:alpha_threshold=64",
            "-loop", "0",
            str(tmp),
        ],
        check=True,
    )
    tmp.replace(dest)


def main(argv: list[str] | None = None) -> None:
    global SRC, OUT, WORK
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, default=HERE / "01_original.gif",
                    help="元の猫矢印 GIF。既定は同梱の 01_original.gif")
    ap.add_argument("--out", type=Path, default=HERE,
                    help="書き出し先。既定はこのディレクトリ")
    ap.add_argument("--work", type=Path, default=Path("/tmp/cat_arrow_build"))
    args = ap.parse_args(argv)
    SRC = args.source.expanduser().resolve()
    OUT = args.out.expanduser().resolve()
    WORK = args.work.expanduser().resolve()
    if not SRC.is_file():
        raise SystemExit(f"元GIFがありません: {SRC}")
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    print("loading", SRC)
    frames = load_frames(SRC)
    print("frames", len(frames), frames[0].shape)
    print("computing hand masks")
    hand_masks = [hand_mask(fr) for fr in frames]
    atlas = build_cat_atlas(frames, hand_masks)
    Image.fromarray(atlas).save(WORK / "cat_atlas.png")

    # Still previews of each variant (frame 0 and a mid-motion frame) for QA.
    qa = WORK / "qa_stills"
    qa.mkdir(exist_ok=True)
    box = (200, 400, 450, 730)

    for v in VARIANTS:
        dest = OUT / v["file"]
        print("===", v["id"], "->", dest)
        if v.get("source_copy"):
            if dest.resolve() != SRC:
                shutil.copy2(SRC, dest)
            else:
                print("  source already at", dest)
            # QA still
            Image.fromarray(frames[0]).crop(box).save(qa / f"{v['id']}_000.png")
            Image.fromarray(frames[40]).crop(box).save(qa / f"{v['id']}_040.png")
            print("  source bytes", dest.stat().st_size)
            continue

        rec_mode = v.get("recolor")
        kind = v.get("anim")
        out_frames = []
        # Precompute recolor per frame when needed
        rec_cache = None
        if rec_mode:
            rec_cache = []
            for fr in frames:
                hm_t = hand_mask(fr, tight=True)
                L = layers(fr, hm_t)
                rec_cache.append(recolor_fur(fr, L["fur"], rec_mode))

        for i in range(len(frames)):
            rec = rec_cache[i] if rec_cache is not None else None
            out_frames.append(animate(frames, hand_masks, atlas, kind, i, recolored=rec))

        Image.fromarray(out_frames[0]).crop(box).save(qa / f"{v['id']}_000.png")
        Image.fromarray(out_frames[40]).crop(box).save(qa / f"{v['id']}_040.png")

        png_dir = WORK / f"png_{v['id']}"
        write_png_sequence(out_frames, png_dir)
        encode_gif(png_dir, dest)
        print("  wrote", dest, "bytes", dest.stat().st_size)
        # Free PNG sequence to save disk.
        shutil.rmtree(png_dir, ignore_errors=True)

    print("done variants")


if __name__ == "__main__":
    main()
