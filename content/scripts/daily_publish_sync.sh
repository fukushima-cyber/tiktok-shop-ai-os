#!/usr/bin/env bash
# Monid日次収集DB（~/VaultData/tiktok-shop-beauty-daily/）の最新結果を
# tiktok-shop-ai-os の winning_hooks_live.v1.json / prompt_selector_catalog.v1.json / dist/ へ同期し、
# --push 指定時のみ GitHub Pages へ自動反映するスクリプト。
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_DIR"

export TIKTOK_VAULT_DATA_DIR="${TIKTOK_VAULT_DATA_DIR:-$HOME/VaultData/tiktok-shop-beauty-daily}"
export TIKTOK_OBSIDIAN_VAULT_DIR="${TIKTOK_OBSIDIAN_VAULT_DIR:-$HOME/Documents/Obsidian Vault}"

if [[ -f "$TIKTOK_VAULT_DATA_DIR/videos.json" ]]; then
  python3 content/scripts/sync_winning_db.py
  python3 content/scripts/build_selector_catalog.py
fi

npm run build

if [[ "${1:-}" == "--push" ]]; then
  if ! git diff --quiet content/data/winning_hooks_live.v1.json content/data/winning_videos_100.json content/data/prompt_selector_catalog.v1.json content/data/script_pairs.v1.json; then
    git add content/data/winning_hooks_live.v1.json content/data/winning_videos_100.json content/data/prompt_selector_catalog.v1.json content/data/script_pairs.v1.json
    git commit -m "chore(db): daily sync fresh TikTok Shop winners ($(date '+%Y-%m-%d %H:%M JST'))"
    git push origin main
    echo "[daily_publish_sync] Pushed updated fresh TikTok DB to origin/main."
  else
    echo "[daily_publish_sync] No diff in live JSON feeds; skipping push."
  fi
fi
