# TikTok Shop アフィリエイト AI運用OS（v4.1：モデル非依存・ライブスプシDB直結）

Muse / GrokBot / Claude / Codex / Gemini などのどのAIモデルでも、**URLを1行貼るだけで同じ精度の売れる台本・構成・動画**を一貫生成するための運用OSサイトです。

## モデルに依存せず精度を固定する4つの機械ゲート
1. **ライブスプシDB検索（`content/scripts/sheet_db.py query`）**：毎日自動収集される美容TikTok Shopスプレッドシート（実視聴DB `gid=201` ＋日次収集 `gid=102`）から、GMV売れるCRとオーガニックを分けて最適ブループリント（`BP01〜BP06`）と参考動画TOP5を自動抽出。
2. **完成見本＋雛形生成（`content/cases/golden-plan-example.md` / `sheet_db.py scaffold-plan`）**：自然12発話×27映像カット（平均0.97s・最大1.17s・注記なし）の実測PASS済み `plan.json` をFew-Shot基準として固定。
3. **レンダリング前自動監査（`sheet_db.py audit-plan`）**：3〜8秒の死の谷・1.5秒超の単一映像クリップ・`※個人の感想です`・薬機法NG・第三者紹介・テロップ破綻を0/1で自動ブロック。
4. **編集レイヤー `clips[]` マルチクリップ合成（`content/scripts/render_video.py`）**：台本を細切れにせず、自然な発話の裏で映像だけを1.5秒以内に自動切替し、`inspect.json` で全クリップ実測尺・音量を検証。

## 使い方（人間がやることは1行貼るだけ）
AIに次の1文を貼るだけで、目次から各工程と機械ゲートを辿って進行します。
```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt を制作ガイドとして参照し、4つの機械ゲート（sheet_db.py query → golden-plan-example.md → audit-plan PASS → render_video.py clips[] 1.5秒以内編集）に沿ってTikTok Shop動画の制作を進めてください。
```

## ローカルビルド・確認
```bash
npm run build
npm run serve
```

## ディレクトリ構成
- `content/llms.txt` : AIが最初に読む入口（目次と必須4ゲート）
- `content/core/00-os-principles.md` : 全工程共通のルール（良い台本の定義・伸びる原理・注記なし攻め方針・標準設定）
- `content/index/winning-db-guide.md` : 実測100本×A/B10組の6大勝ちブループリント（`BP01〜BP06`）＆ライブスプシDB参照ガイド
- `content/data/winning_blueprints.json` / `winning_videos_100.json` : ブループリント正本＆オフラインフォールバックDB
- `content/skills/01〜07.md` : 工程別の7 Skill
- `content/skills/vertical-video-edit.md` : TikTok・リール・ショート・広告の縦型（1080×1920）編集ルール
- `content/index/patterns.md` : 企画21型×台本20型×カームセブン固有型の1枚軽量インデックス
- `content/patterns/S01〜S20.md` : 個別台本型の詳細
- `content/cases/golden-plan-example.md` : モデル非依存の完成 `plan.json` 見本（実測PASS済）
- `content/cases/` : 実例リファレンス（練り香水・美容液のリサーチ/お手本台本/素材管理の見本）
- `content/templates/` : 別商材・上書き設定用の任意テンプレート
- `content/scripts/sheet_db.py` : ライブスプシDB検索・ブループリント選定・`clips[]` 雛形生成・レンダリング前自動監査
- `content/scripts/render_video.py` : `clips[]` マルチクリップ1.5秒以内切替・テロップ・効果音・1.2x自動レンダリング＆実測検査
- `content/scripts/edit_pipeline_ref.sh` : Google Drive/RED素材収集・自動検品・カット・寄せ・テロップ・1.2x・音量検査コマンド集
- `content/scripts/account_tracker_ref.py` : 自アカウントの公開投稿自動集計・24h/48hスナップ・3段階PDCA台帳スクリプト
