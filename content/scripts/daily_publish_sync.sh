#!/usr/bin/env bash
# Monid日次収集DB（~/VaultData/tiktok-shop-beauty-daily/）の最新結果を
# tiktok-shop-ai-os の winning_hooks_live.v1.json と dist/llms.txt へ同期し、
# --push 指定時のみ GitHub Pages へ自動反映するスクリプト。
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_DIR"

npm run build

if [[ "${1:-}" == "--push" ]]; then
  if ! git diff --quiet content/data/winning_hooks_live.v1.json; then
    git add content/data/winning_hooks_live.v1.json
    git commit -m "chore(db): daily sync Monid winning hooks ($(date '+%Y-%m-%d %H:%M JST'))"
    git push origin main
    echo "[daily_publish_sync] Pushed updated winning_hooks_live.v1.json to origin/main."
  else
    echo "[daily_publish_sync] No diff in winning_hooks_live.v1.json; skipping push."
  fi
fi
