---
name: tiktok-shop-os
description: TikTok Shop向けショート動画の実素材検品、スプシ実視聴DB（252本）構造照合、1.5秒高速カット×無音ゼロの映像先行構成台本（storyboard.json v2）、監査つき書き出し、48h/GMV振り返りを一貫実行する環境設定と参照先。
compatibility: Meta Muse / GrokBot / Claude / Codex / Gemini. Python 3.9+, ffmpeg, Pillow, edge-tts.
metadata:
  version: "5.1"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  live_db_sheet: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/edit"
  live_db_watched_csv: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/export?format=csv&gid=201"
  golden_plan_example: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/cases/golden-plan-example.md"
---

# TikTok Shop 制作運用ガイド（エージェント設定リファレンス v5.1）

制作を始める時は必ず最新の公開版 `https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt` を読み、`scripts/shop.py` の2コマンド・単一 `storyboard.json`（v2）フローで進めます。

---

## 1. 最重要ルール（実商品100% × 1.5秒高速カット × 無音0.00秒）

- **無関係な外部フリー素材（Mixkit / Pexels のPC作業・オフィス・別人物など）の混入は禁止** です。100%実商品の撮影素材のみで構成します。
- **10〜16秒の長回し放置と無音の間延びは機械遮断** されます。実素材から迷い・待機秒をすべて削り、**1カット表示尺 `0.55〜2.25秒`・中央値 `1.45秒以下`（18〜24秒で14〜18カット）** の動作ピークをつなぎ、`voice_speed: 1.28〜1.32`（`>=6.8文字/秒`・140〜195字・無音0.00秒自動連結）で購入動機を語ります。
- **手の動きを実況するだけの退屈な台本や見本の丸写しは禁止** です。必ず口コミと実素材から「視聴者の悩み場面 → 見た目ギャップ → 肌の上での変化と使用後の快適さ → 商品名＋左下カート誘導」を新しい切り口で設計します。
- **必須実演カットが素材フォルダに無い場合**（袋しかない冷凍餃子、箱回ししかないモバイルバッテリー等）は別映像で捏造せず、`storyboard.json` を `"status": "NEEDS_SHOOT"` にして3行の撮影依頼を依頼者へ伝えます。

---

## 2. 標準実行コマンド（2ステップのみ）

1. **素材検品シート生成 ＋ 252本DB構造照合 ＋ 雛形生成**：
   ```bash
   python3 ./scripts/shop.py prepare ./assets/<商材> --product "<商品名>" --profile tabletop --offer none --work-dir ./work/<商材>
   ```
   生成された `./work/<商材>/sheets/*_sheet.jpg` を全枚数目視確認してから `./work/<商材>/storyboard.json` を編集します。

2. **ハード監査 ＋ 投稿用2本同時ビルド**：
   ```bash
   python3 ./scripts/shop.py build ./work/<商材>/storyboard.json --out-dir ./output/<商材>
   ```
   - `01_voice_effect.mp4`：無音ゼロ早口ガイド音声＋効果音＋2色強調ポップ字幕つき（仕上がり確認・TikTokボイス変更用）
   - `02_tiktok_tts.mp4`：無音＋字幕焼き込みなし（TikTokアプリ内「テキスト読み上げ」専用・二重字幕防止）
   - `03_tiktok_text.txt`：TikTokテキスト読み上げ貼り付け用テキスト（色タグ自動除去済み）
   - `04_contact_sheet.jpg` / `05_inspection.json`：目視検品シート＆SHA256・テンポ実測監査レシート

---

## 3. 共有Google DriveとPDCA台帳

- 共有素材置き場：Google Drive「TTSオートフロー」（`https://drive.google.com/drive/folders/1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW`）および `素材一覧_全商品.md`（`https://drive.google.com/uc?export=download&id=1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI`）。共有フォルダの移動・削除・権限変更は無断で行いません。
- 制作完了後は `python3 ./scripts/sheet_db.py register-plan --plan ./work/<商材>/storyboard.json --product "<商品名>" --state ./ledger/account_state.json` で台帳登録し、広告配信は注文数だけでなく `--gmv-roi ok|ng` が確定してから勝ち判定します。
