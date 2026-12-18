---
name: tiktok-shop-os
description: TikTok Shop向けショート動画の実素材検品、スプシ実視聴DB（252本）構造照合、映像先行の構成台本（storyboard.json v2）、監査つき書き出し、48h/GMV振り返りを一貫実行する環境設定と参照先。
compatibility: Meta Muse / GrokBot / Claude / Codex / Gemini. Python 3.9+, ffmpeg, Pillow recommended.
metadata:
  version: "5.0"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  live_db_sheet: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/edit"
  live_db_watched_csv: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/export?format=csv&gid=201"
  golden_plan_example: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/cases/golden-plan-example.md"
---

# TikTok Shop 制作運用ガイド（エージェント設定リファレンス v5.0）

制作を始める時は必ず最新の公開版 `https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt` を読み、`scripts/shop.py` の2コマンド・単一 `storyboard.json`（v2）フローで進めます。

---

## 1. 最重要ルール（旧ルールの廃止事項）

- **無関係な外部フリー素材（Mixkit / Pexels のPC作業・オフィス・別人物など）で尺を埋める運用は廃止・禁止** されました。実商品の撮影素材のみで構成します。
- **「全カット1.5秒以内強制」や「音声尺に合わせた映像尺の再配分」は廃止** されました。スポイト引き抜きや塗布〜ツヤ変化などの物理動作は完了まで切らずに `shots[]` の秒数を先に固定し、その上に `lines[]`（発話・字幕）を乗せます。
- **必須実演カットが素材フォルダに無い場合**（例：袋しかない冷凍餃子、箱回ししかないモバイルバッテリー）は別映像で捏造せず、`storyboard.json` を `"status": "NEEDS_SHOOT"` にして `shop.py` が返す3行の撮影依頼をそのまま依頼者へ伝えます。

---

## 2. 標準実行コマンド（2ステップのみ）

1. **素材検品シート生成 ＋ 252本DB構造照合 ＋ 雛形生成**：
   ```bash
   python3 ./scripts/shop.py prepare ./assets/<商材> --product "<商品名>" --profile tabletop --offer none --work-dir ./work/<商材>
   ```
   生成された `./work/<商材>/sheets/*_sheet.jpg` を必ず目視確認してから `./work/<商材>/storyboard.json` を編集します。

2. **ハード監査 ＋ 投稿用2本同時ビルド**：
   ```bash
   python3 ./scripts/shop.py build ./work/<商材>/storyboard.json --out-dir ./output/<商材>
   ```
   - `01_voice_effect.mp4`：ガイド音声＋下部字幕つき（仕上がり確認・TikTokボイス変更用）
   - `02_tiktok_tts.mp4`：無音＋字幕焼き込みなし（TikTokアプリ内「テキスト読み上げ」専用・二重字幕防止）
   - `03_tiktok_text.txt`：TikTokテキスト読み上げ貼り付け用テキスト
   - `04_contact_sheet.jpg` / `05_inspection.json`：目視検品シート＆SHA256監査レシート

---

## 3. 共有Google DriveとPDCA台帳

- 共有素材置き場：Google Drive「TTSオートフロー」（`https://drive.google.com/drive/folders/1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW`）および `素材一覧_全商品.md`（`https://drive.google.com/uc?export=download&id=1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI`）。共有フォルダの移動・削除・権限変更は無断で行いません。
- 制作完了後は `python3 ./scripts/sheet_db.py register-plan --plan ./work/<商材>/storyboard.json --product "<商品名>" --state ./ledger/account_state.json` で台帳登録し、広告配信は注文数だけでなく `--gmv-roi ok|ng` が確定してから勝ち判定します。
