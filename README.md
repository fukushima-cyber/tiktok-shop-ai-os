# TikTok Shop アフィリエイト AI運用OS（v5.0：実素材×252本DB構造照合・映像先行 `storyboard.json`）

Muse / GrokBot / Claude / Codex / Gemini などのどのAIモデルでも、**URLを1行貼るだけでスプシ実視聴DB（252本）と手持ち実素材に忠実な構成台本・動画セット**を一貫生成するための運用OSです。

## v5.0 のコア設計（2コマンド・単一 `storyboard.json`）
1. **実素材シート検品 ＋ 252本DBの物理イベント照合（`content/scripts/shop.py prepare`）**：
   実素材のSHA256と0.5〜1秒刻み検品シート（`sheets/*_sheet.jpg`）を生成し、252本実視聴DB（`structure_index.v1.json`）から撮影条件（卓上・顔なし等）に合う物理実演イベント構造だけを抽出します。必須実演カットが未撮影の案件（袋だけの冷凍餃子・箱回しだけのモバイルバッテリー等）は別映像で捏造せず `NEEDS_SHOOT` と3行の撮影依頼を返します。
2. **映像先行の単一正本 `storyboard.json`（version 2）**：
   物理動作（スポイト引き抜き・滴下〜塗り広げ〜ツヤ変化など）を途中で切らずに30fpsフレーム（等速1.0x）で先に `shots[]` としてロックし、その上に独立した発話・字幕トラック（`lines[]`）を配置します。音声尺による勝手な映像伸縮を廃止しています。
3. **台帳・イベント区間・制約改変の内部監査 ＋ TikTok投稿用2本同時出力（`content/scripts/shop.py build`）**：
   - `02_tiktok_tts.mp4`：無音・字幕焼き込みなし（TikTokアプリ内の「テキスト読み上げ」専用・二重字幕ゼロ）
   - `03_tiktok_text.txt`：TikTokテキスト読み上げ貼り付け用の秒数付きセリフ一覧＆`#PR`キャプション
   - `01_voice_effect.mp4`：ガイド音声＋下部字幕（`y=1280`）つき（確認用・TikTok「音声効果」用）
   - `04_contact_sheet.jpg` / `05_inspection.json`：目視検品シート＆実フレーム数・ラウドネス検証レシート

## 使い方（1行貼るだけ）
```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt を制作ガイドとして参照し、v5.0の2コマンド方式（shop.py prepare で実素材シート検品＆252本DB構造照合 → 単一正本 storyboard.json で物理動作完了を固定した映像に発話を乗せる → shop.py build でハード監査＆TikTok読み上げ用/ボイス変更用の2本同時書き出し）に沿って進めてください。無関係な外部フリー素材の混入や未確認セール表現は禁止です。
```

## ローカルビルド
```bash
npm run build
```
