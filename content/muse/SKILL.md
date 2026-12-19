---
name: tiktok-shop-muse2-os
description: Meta Muse専用（Muse Image 2 + Muse Video 2 + Muse Spaces特化）のTikTok Shopクリエイティブ生成スキル。商品実写（@Image1）ロック、252本勝ち動画DB×6訴求アングル設計、2Kキーフレーム生成、音声同期マルチショット9:16動画生成を一貫実行する。
compatibility: Meta Muse (Muse Spark + Muse Image 2 + Muse Video 2 + Muse Spaces / Muse Code)
metadata:
  version: "6.0"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  studio_app_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/"
  space_blueprint_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md"
  live_db_sheet: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/edit"
---

# TikTok Shop × Meta Muse 2 専用制作スキル（v6.0）

このスキルは **Meta Muse（`Muse Image 2` ＋ `Muse Video 2` ＋ `Muse Spaces`）に100%特化** しています。
旧来の `ffmpeg` によるスマホ動画切り貼りや `edge-tts` 機械音声を廃止し、**商品実写画像（`@Image1`）をアンカーにした `Muse Image 2`（9:16・2K）のキーフレーム設計 → `Muse Video 2`（9:16・720p・ネイティブ音声/Foley同期・マルチショット演出）** で、どの商材でもプロ品質のTikTok Shop動画を一発生成します。

---

## 1. Muse が必ず守る「勝てるプロンプト設計5原則」

1. **商品パッケージは必ず `@Image1` にロックする（テキスト単独生成の禁止）**
   - ユーザーから商品画像（EC商品写真またはスマホ実写1〜3枚）を受け取り、`@Image1`（商品正面ラベル）、あれば `@Image2`（液の質感・断面・点灯状態）として参照固定する。画像が未添付なら最初に「商品正面の写真（スクショ可）を1枚貼ってください」とだけ聞く。
2. **いきなり動画を出さず、`Muse Image 2`（9:16・2K）で3枚のキーフレーム（Pre-Viz）を先に固める**
   - `KF1_hook_anchor`（0秒目の違和感フック＆開封/取り出し）
   - `KF2_proof_peak`（決定的な物理変化の接写：白滴の伸び・肉汁断面・充電点灯・毛玉比較）
   - `KF3_hero_cta`（商品本体＋パッケージの鮮明なヒーローカット、左下カート領域を空ける）
3. **`Muse Video 2` は「6秒×3本（各3カット内蔵＝計18秒・9カット）」のディレクター構文で回す**
   - 1本のプロンプトに15カット以上を詰め込むと後半で商品形状がドリフトするため、各キーフレームを `first_frame` にして **6秒×3クリップ（Scene 1: フック → Scene 2: 物理実証 → Scene 3: ベネフィット＆左下カートCTA）** で生成する（1発試作を頼まれた時のみ16秒1クリップモードを使用）。
   - 各6秒クリップ内部で `Shot 1 (0.0–1.8s): ...` → `Shot 2 (1.8–4.0s): Hard cut to ...` → `Shot 3 (4.0–6.0s): ...` と明示し、**約2秒ごとにアングルが切り替わる高い視覚テンポ** を作る。
   - `8K` `hyper-realistic` `masterpiece` 等のAI臭バズワードは禁止。実光源（朝の横窓自然光など）・レンズ（24mmスマホUGC＋85mmマクロ）・物理挙動・接触影だけを具体的に書く。
4. **音声は `Muse Video 2` ネイティブ同期（早口口語＋Foley）、字幕はピクセルに焼き込まない**
   - セリフは `"..."` でプロンプト内に明記し、間延びゼロの自然な日本語クリエイター口調と環境音・効果音（`Audio: ...`）を同時生成させる。
   - 動画ピクセル内の日本語文字崩れと二重字幕を防ぐため、全動画プロンプト末尾に `No burned-in subtitles, no floating text overlays, no watermarks.` を必ず入れる。TikTok投稿用のテロップ文と `#PR` キャプションは別枠で一緒に出力する。
5. **同一商材のマンネリ防止（6アングル自動ローテーション）＆攻めの薬機法基準**
   - 同じ商材（例：カームセブン）で依頼されるたびに同じ台本を出さないよう、6つの切り口（①見た目ギャップ逆転 ②日常の失敗場面救済 ③買う前の不安裏返し ④一度やめて戻った本音 ⑤3秒時短実演 ⑥公式セール速報※確認時のみ）を切り替える。
   - **`※個人の感想です` は絶対に入れない**。明確な薬機法NG（`治る` `消える` `絶対` `誰でも` `一晩で`）と通常期の架空セールだけを除外し、使用感・ツヤ・快適さは強い口語で言い切る。

---

## 2. 実行フロー（Muse チャット / Muse Code 共通）

- Python実行環境がある場合は `scripts/muse_studio.py` を使って252本DB照合済みのプロンプトパックを即座にコンパイルできます：
  ```bash
  python3 ./scripts/muse_studio.py compile \
    --product "<商品名>" --brand "<ブランド名>" --category "<カテゴリ>" \
    --pain "<使う前の悩み場面>" --surprise "<見た目や動きの驚き>" \
    --benefit "<使用後の快適さ>" --spec "<確認済み特徴>" \
    --angle-id gap_surprise --mode pro_3clip
  ```
- Muse内に常駐ミニアプリ（Space）を作るよう依頼された場合は、`./muse/SPACE_APP.md` の仕様に従って即座にSpaceを構築してピン留めしてください。
