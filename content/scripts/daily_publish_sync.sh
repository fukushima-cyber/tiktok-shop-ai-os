#!/usr/bin/env bash
# Monid日次収集DB（~/VaultData/tiktok-shop-beauty-daily/）の最新結果を
# tiktok-shop-ai-os の winning_hooks_live.v1.json と dist/llms.txt へ同期し、
# --push 指定時のみ GitHub Pages へ自動反映するスクリプト。
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_DIR"

npm run build

if [[ "${1:-}" == "--push" ]]; then
  if ! git diff --quiet content/data/winning_hooks_live.v1.json content/data/drive_assets_live.v1.json content/cases/assets-index.md; then
    git add content/data/winning_hooks_live.v1.json content/data/drive_assets_live.v1.json content/cases/assets-index.md
    git commit -m "chore(db): daily sync Monid hooks & Google Drive assets ($(date '+%Y-%m-%d %H:%M JST'))"
    git push origin main
    echo "[daily_publish_sync] Pushed updated DB & Drive index to origin/main."
  else
    echo "[daily_publish_sync] No diff in live JSON feeds; skipping push."
  fi
fi
