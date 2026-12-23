#!/usr/bin/env bash
# Meta Muse Secure VM (`~/workspace/custom-skills/`) 用 1コマンド常駐スキル導入スクリプト
set -euo pipefail

BASE_URL="${MUSE_OS_BASE_URL:-https://fukushima-cyber.github.io/tiktok-shop-ai-os}"
SKILL_DIR="${MUSE_SKILL_DIR:-$HOME/workspace/custom-skills/tiktok-shop-muse2-os}"

mkdir -p "$SKILL_DIR"

curl -fsSL "$BASE_URL/muse/SKILL.md" -o "$SKILL_DIR/SKILL.md"
curl -fsSL "$BASE_URL/llms.txt" -o "$SKILL_DIR/llms.txt"
curl -fsSL "$BASE_URL/data/drive_assets_live.v1.json" -o "$SKILL_DIR/drive_assets_live.v1.json"
curl -fsSL "$BASE_URL/data/muse2_prompt_brain.v1.json" -o "$SKILL_DIR/muse2_prompt_brain.v1.json"
curl -fsSL "$BASE_URL/scripts/muse_vm_finisher.py" -o "$SKILL_DIR/muse_vm_finisher.py"
curl -fsSL "$BASE_URL/scripts/muse_oss_runner.py" -o "$SKILL_DIR/muse_oss_runner.py"
curl -fsSL "$BASE_URL/scripts/frame_sheet.py" -o "$SKILL_DIR/frame_sheet.py"
chmod +x "$SKILL_DIR/muse_vm_finisher.py" "$SKILL_DIR/muse_oss_runner.py" "$SKILL_DIR/frame_sheet.py"

echo "[OK] Installed tiktok-shop-muse2-os v9.4 into $SKILL_DIR"
echo "  - Brain & Clean DB: $SKILL_DIR/llms.txt"
echo "  - Prompt Brain (R01-R14 + 16 Repairs): $SKILL_DIR/muse2_prompt_brain.v1.json"
echo "  - Shared Google Drive Catalog: $SKILL_DIR/drive_assets_live.v1.json"
echo "  - Master/Product Review Sheet: python3 $SKILL_DIR/frame_sheet.py --review --master kf1.png --product prod.png --clips clip1.mp4 --out review.png"
echo "  - Secure VM FFmpeg Finisher: python3 $SKILL_DIR/muse_vm_finisher.py --clips clip1.mp4 --plan finisher.json --out finished.mp4"
