# TikTok Shop AI OS（OSS Self-Service Workbench × Meta Muse 2）

各自が自分の案件だけを使って運用できる、オープンソース（MIT）の **TikTok Shop × Meta Muse 2 動画制作ワークベンチ** です。

初期状態では他人の案件や共有ドライブIDを一切表示せず（**未登録案件 0 件スタート**）、利用者が自分専用の Google ドライブ（`TikTok Shop Studio（マイ素材ドライブ）`）を自動構築して、フォント・矢印・効果音・汎用背景クリップを最初から揃えた状態で制作を始められます。

---

## 主な特徴（v20.0 OSS セルフサービス設計）

1. **未登録案件の完全非表示（ユーザー単位の厳格分離）**
   - 初回アクセス時の案件一覧は 0 件です。各利用者が自分で登録した案件だけがブラウザ（`localStorage`）および自分専用の Google ドライブ（`workspace_config.v1.json`）に保存・表示されます。
2. **Google ドライブの自動構築（3つのエンジンを1つのマニフェストで統一）**
   - **方法1（設定不要・Google Apps Script）**：Web画面の「ドライブ自動設定」から自動構築コードをコピーし、`https://script.new` に貼って `setupMyDrive()` を1回実行するだけ。ウェブアプリ公開した専用接続URLを貼れば、Web画面からの案件登録・写真/動画アップロード・最新同期まで自動化されます。
   - **方法2（ブラウザ1クリック Google OAuth `drive.file`）**：独自またはリポジトリ設定（`GOOGLE_CLIENT_ID`）のクライアントIDでログインするだけで、ブラウザから直接マイドライブを構築し全スターター素材を格納します。
   - **方法3（ローカル1コマンド CLI）**：`npm run setup:drive` で Google Drive Desktop（または任意フォルダ）へ一括構築し、Web画面へ1クリック読込できる `workspace_config.v1.json` を自動生成します。
3. **フォント・汎用素材の初期自動格納（計23ファイル）**
   - 自動作成される `TikTok Shop Studio（マイ素材ドライブ）/` には最初から以下がすべて格納されます：
     - `02_動画素材共通/フォント/`：SIL OFL 1.1 日本語フォント5種（`MPLUSRounded1c-Black.ttf`, `MPLUSRounded1c-ExtraBold.ttf`, `MPLUSRounded1c-Bold.ttf`, `ZenMaruGothic-Black.ttf`, `KleeOne-SemiBold.ttf`）＋公式ライセンス文書4種
     - `02_動画素材共通/矢印・ガイドパーツ/`：MIT/CC0 透過PNG/アニメGIF 4種（`arrow_red_straight_down.png`, `arrow_red_bl_diagonal.png`, `arrow_white_bounce_bl.gif`, `cta_guide_pill.png`）
     - `02_動画素材共通/効果音（CC0汎用SE）/`：オリジナル合成WAV 6種（`whip_flash.wav`, `pa_pop.wav`, `pikon_point.wav`, `don_impact.wav`, `shakin_reveal.wav`, `cta_chime.wav`）
     - `02_動画素材共通/汎用背景クリップ/`：1080×1920 30fps bt709 MP4 2本（`studio_clean_light_9x16.mp4`, `studio_warm_morning_9x16.mp4`）
     - `01_案件素材/`：`_案件フォルダ作成見本.md` と `_案件メモ_テンプレート.txt`
4. **1画面スプリットワークベンチ ＋ ブラウザ完結動画仕上げ器 ＋ 48時間1変数改善**
   - 登録した自分の案件 × 動画の型（`T1 / T2 / T3 / T4-A / T4-B / おまかせ3案`）× 秒割り解剖済みの参考動画から、Meta Muse へそのまま貼れる高精度プロンプトをリアルタイム生成します。
   - 生成された動画と返答テキストは、ブラウザ内 `<canvas>` + WebAudio + `MediaRecorder` の動画仕上げ器（外部送信ゼロ）でテロップ・赤下矢印入り動画へ書き出せます。

---

## クイックスタート

### 1. Fork ＆ GitHub Pages で自分専用サイトを公開（推奨）

1. このリポジトリを GitHub で **Fork** します。
2. リポジトリの **Settings → Pages → Source** で **GitHub Actions** を選びます。
3. （任意・方法2のOAuth 1クリック構築を使う場合のみ）**Settings → Secrets and variables → Actions → Variables** に `GOOGLE_CLIENT_ID` を登録します。
4. `main` ブランチへの push または Actions の手動実行で、自分専用の `https://<your-username>.github.io/tiktok-shop-ai-os/` が自動公開されます。

### 2. ローカルでの起動・マイドライブ自動構築

```bash
# 1. スターター素材の準備 ＆ 静的サイトビルド
npm run build

# 2. 自分のPC（Google Drive Desktop または workspace/my_drive）へマイ素材ドライブを自動構築
npm run setup:drive
# 任意のフォルダへ構築したい場合:
python3 content/scripts/setup_my_drive.py --target-dir ~/Documents/MyTikTokStudio

# 3. ローカルプレビュー起動 (http://localhost:8790)
npm run serve

# 4. 全テストスイート実行
npm test
```

> **スターター素材バイナリを再生成する場合（`python3 content/scripts/build_starter_kit.py --force`）**：
> リポジトリには生成済みスターター素材23点が同梱済みのため通常ビルドには追加依存不要ですが、`--force` で矢印PNG・背景MP4を再生成する場合は Python 3.12+・`Pillow`・`ffmpeg` が必要です。
> また `sync_winning_db.py` は環境変数 `TIKTOK_VAULT_DATA_DIR` が未設定の場合、同梱のクリーンDBをそのまま安全に維持します。

### 3. CLI で自分の案件JSON（`workspace_config.v1.json`）からプロンプト生成・提出前検査

```bash
# マイドライブから生成された workspace_config.v1.json を使ってMuse用プロンプトを生成
python3 content/scripts/muse_studio.py prompt \
  --case-json "workspace/my_drive/TikTok Shop Studio（マイ素材ドライブ）/workspace_config.v1.json" \
  --vessel T2 --climax-first

# 未知の商品名を1行で渡して生成
python3 content/scripts/muse_studio.py prompt \
  --product "黒豚肉汁 羽根つき冷凍生餃子" --vessel T4-A

# 48時間後の実測数字から1変数改善案を出力
python3 content/scripts/muse_studio.py pdca \
  --product "マイ独自セラム" --views 8500 --product-ctr 2.4 --orders 0

# 完成プランJSONの6段ゲート自動検査
python3 content/scripts/muse_studio.py preflight \
  --plan path/to/plan.json \
  --case-json path/to/workspace_config.v1.json
```

---

## ライセンス

- ソフトウェア本体：[MIT License](./LICENSE)
- 同梱日本語フォント（`content/fonts/`）：SIL Open Font License 1.1（詳細は `content/fonts/ライセンス.md` および各 `OFL_*.txt` を参照）
- 同梱スターター素材（`content/starter-kit/`）：CC0 / MIT（再配布自由）
