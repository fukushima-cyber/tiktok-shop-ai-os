#!/usr/bin/env python3
"""
Official Meta Muse OSS & Meta Model API End-to-End Runner (`muse_oss_runner.py` / v9.0)

Compatible with:
  1. Meta's official Open-Weight inference recipe (`meta-models/meta-oss-cookbook`:
     `Muse Spark Open` / `Muse Glimmer` served via SGLang or vLLM OpenAI-compatible `/v1/chat/completions`)
  2. Meta's official `Meta Model API` (`meta-models/meta-model-cookbook`:
     `https://api.meta.ai/v1` unifying `muse-spark`, `muse-image-2`, and `muse-video-2`)

Zero external Python package dependencies (uses Python stdlib `urllib.request`).
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DIST_LLMS = REPO_ROOT / "dist" / "llms.txt"
CONTENT_LLMS = REPO_ROOT / "content" / "llms.txt"

DEFAULT_META_API_BASE = "https://api.meta.ai/v1"


def load_master_llms_brain() -> str:
    if DIST_LLMS.exists():
        return DIST_LLMS.read_text(encoding="utf-8")
    return CONTENT_LLMS.read_text(encoding="utf-8")


def encode_image_data_url(image_path: Path) -> str:
    mime, _ = mimetypes.guess_type(str(image_path))
    mime = mime or "image/jpeg"
    b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_spark_chat_payload(
    product: str,
    model: str,
    offer: str = "",
    audio_mode: str = "auto_best",
    raw_reviews_file: Path | None = None,
    product_image: Path | None = None,
) -> dict[str, Any]:
    """Build OpenAI-compatible payload for `muse-spark` or self-hosted `muse-spark-open` (SGLang/vLLM)."""
    brain_md = load_master_llms_brain()
    reviews_block = ""
    if raw_reviews_file and raw_reviews_file.exists():
        reviews_block = (
            "\n\n【手元の生口コミデータ（要約前）】\n"
            + raw_reviews_file.read_text(encoding="utf-8").strip()
        )

    user_instruction = (
        f"対象商品：{product}\n"
        f"確認済みオファー・価格条件：{offer or '未確認（価格・割引・期限の捏造厳禁）'}\n"
        f"希望音声モード：{audio_mode}\n"
        f"{reviews_block}\n\n"
        "システム指示（福島式・短尺構成＆台本エンジン v9.0）に従い、以下を順番に出力してください：\n"
        "1. 生口コミから抽出したN1の3軸（①前の手段での停止場面、②買う直前の最大の疑い、③身体感覚とできるようになった行動）\n"
        "2. 福島式4段階エンジンによる異角度3案（各案の【MOL×STOP/PAYOFF/CHOOSE×クリーン4型(T1〜T4)】、【20字×4〜5行の疑問会話順プロット（ネガ/ニュートラル/ポジ起伏）】、【完成秒割り台本】、および敵対的N1の4問で処刑した代表ボツ案）\n"
        "3. 推奨1案の公式仕様準拠 `Muse Image 2`（KF1〜KF3、引用符混入ゼロ、KF1の持ち物はShot 1と厳密一致）および `Muse Video 2` プロンプト（1行目に `@Image1..@Image4` の役割宣言と、顔あり時は性別・商材に合う人物固有名詞［例：`Yui from @Image2` または `Ken from @Image2`］、顔なし時は `@Image2 is the creator's hands and sleeve cuffs` を置き、発話は標準 `\"...\"` で囲み、10秒超の2クリップ分割時は2本目先頭に `Continue seamlessly from the previous video.` を付与）\n"
        "4. 末尾に `#finisher` / `muse_vm_finisher.py` 共通の仕上げJSONコードブロック（````json ... ``` `、元動画秒数そのまま）"
    )

    user_content: Any
    if product_image and product_image.exists():
        user_content = [
            {"type": "text", "text": user_instruction},
            {
                "type": "image_url",
                "image_url": {"url": encode_image_data_url(product_image)},
            },
        ]
    else:
        user_content = user_instruction

    return {
        "model": model,
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": brain_md},
            {"role": "user", "content": user_content},
        ],
    }


def build_muse_image2_payload(
    prompt: str,
    reference_images: list[str] | None = None,
    model: str = "muse-image-2.0",
    size: str = "1080x1920",
) -> dict[str, Any]:
    """Build Meta Model API (`POST https://api.meta.ai/v1/images/generations`) payload for `muse-image-2.0`."""
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "n": 1,
    }
    if reference_images:
        payload["reference_images"] = reference_images[:10]
    return payload


def build_muse_video2_payload(
    prompt: str,
    reference_images: list[str],
    duration_sec: int = 18,
    aspect_ratio: str = "9:16",
    resolution: str = "720p",
    previous_video: str | None = None,
    model: str = "muse-video-2.0",
) -> dict[str, Any]:
    """Build Meta Model API (`POST https://api.meta.ai/v1/videos`, poll `GET /v1/videos/{video_id}`) payload for `muse-video-2.0`."""
    clamped_dur = max(4, min(30, int(duration_sec)))
    payload: dict[str, Any] = {
        "model": model,
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,
        "resolution": resolution,
        "duration": clamped_dur,
        "generate_audio": True,
        "reference_images": reference_images[:20],
    }
    if previous_video:
        payload["previous_video"] = previous_video
    return payload


def post_json(url: str, payload: dict[str, Any], api_key: str) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def extract_finisher_json(markdown_text: str) -> dict[str, Any] | None:
    for m in re.finditer(r"```(?:json)?\s*([\s\S]*?)```", markdown_text, re.I):
        candidate = m.group(1).strip()
        if '"subtitles"' in candidate:
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                continue
    return None


def main() -> int:
    p = argparse.ArgumentParser(
        description="Meta Muse OSS (`meta-oss-cookbook` SGLang/vLLM) & Meta Model API (`api.meta.ai/v1`) Runner"
    )
    p.add_argument("--product", required=True, help="Product name or URL")
    p.add_argument("--offer", default="", help="Verified price/offer if any")
    p.add_argument("--audio", default="auto_best", help="Audio mode (auto_best / muse_voice / foley_tiktok_tts / silent_demo_t4)")
    p.add_argument("--reviews-file", type=Path, default=None, help="Optional raw reviews text file")
    p.add_argument("--image", type=Path, default=None, help="Optional @Image1 product photo path")
    p.add_argument(
        "--api-base",
        default=os.environ.get("META_API_BASE", DEFAULT_META_API_BASE),
        help="https://api.meta.ai/v1 or local SGLang/vLLM http://localhost:8000/v1 (`Muse Spark Open`)",
    )
    p.add_argument(
        "--spark-model",
        default=os.environ.get("MUSE_SPARK_MODEL", "muse-spark"),
        help="`muse-spark` (Meta Model API) or `meta-models/Muse-Spark-Open` (self-hosted OSS)",
    )
    p.add_argument("--out-dir", type=Path, default=Path("muse_run_out"), help="Output directory")
    p.add_argument("--dry-run", action="store_true", help="Write API request bundle without making network calls")
    args = p.parse_args()

    chat_payload = build_spark_chat_payload(
        product=args.product,
        model=args.spark_model,
        offer=args.offer,
        audio_mode=args.audio,
        raw_reviews_file=args.reviews_file,
        product_image=args.image,
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.dry_run:
        sample_img_payload = build_muse_image2_payload(
            prompt="9:16 vertical smartphone photo in a lived-in Japanese apartment kitchen, creator Yui holding the exact product package from @Image1...",
            reference_images=["@Image1"],
        )
        sample_vid_payload = build_muse_video2_payload(
            prompt="@Image1 is the exact product package. @Image2 is the Japanese creator Yui in her lived-in kitchen. Shot 1: Yui from @Image2...",
            reference_images=["@Image1", "@Image2", "@Image3", "@Image4"],
            duration_sec=18,
        )
        bundle_path = args.out_dir / "meta_oss_request_bundle.json"
        bundle_path.write_text(
            json.dumps(
                {
                    "api_base": args.api_base,
                    "endpoints": {
                        "chat": f"{args.api_base.rstrip('/')}/chat/completions",
                        "image": f"{args.api_base.rstrip('/')}/images/generations",
                        "video_create": f"{args.api_base.rstrip('/')}/videos",
                        "video_status": f"{args.api_base.rstrip('/')}/videos/{{video_id}}",
                    },
                    "spark_chat_payload_preview": {
                        "model": chat_payload["model"],
                        "system_brain_chars": len(chat_payload["messages"][0]["content"]),
                        "user_message": chat_payload["messages"][1]["content"]
                        if isinstance(chat_payload["messages"][1]["content"], str)
                        else "[multimodal text + @Image1]",
                    },
                    "muse_image_2_payload_template": sample_img_payload,
                    "muse_video_2_payload_template": sample_vid_payload,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"[muse_oss_runner] Dry-run bundle written to {bundle_path}")
        return 0

    api_key = os.environ.get("META_API_KEY", "")
    if "api.meta.ai" in args.api_base and not api_key:
        raise SystemExit(
            "[muse_oss_runner] META_API_KEY が未設定です（ローカルSGLang/vLLMで `Muse Spark Open` を動かす場合は --api-base http://localhost:8000/v1 を指定してください）。"
        )

    chat_url = f"{args.api_base.rstrip('/')}/chat/completions"
    resp = post_json(chat_url, chat_payload, api_key)
    content = resp["choices"][0]["message"]["content"]
    md_out = args.out_dir / "spark_plan_and_script.md"
    md_out.write_text(content, encoding="utf-8")
    print(f"[muse_oss_runner] Wrote {md_out}")

    finisher = extract_finisher_json(content)
    if finisher:
        fin_path = args.out_dir / "finisher_plan.json"
        fin_path.write_text(json.dumps(finisher, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[muse_oss_runner] Extracted finisher JSON to {fin_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
