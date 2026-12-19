---
name: tiktok-shop-muse2-os
description: Meta Muse専用（Muse Image 2 + Muse Video 2 + Muse Spaces特化）の自己進化型TikTok Shop動画生成スキル。実測プロンプト工学8原則（R01〜R08）、生成後のマルチモーダル自己検品＆自動リテイク、制作ごとの学習メモリー蓄積で毎回プロンプト精度を進化させる。
compatibility: Meta Muse (Muse Spark + Muse Image 2 + Muse Video 2 + Muse Spaces / Muse Code)
metadata:
  version: "6.1"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  studio_app_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/"
  prompt_brain_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/muse2_prompt_brain.v1.json"
  space_blueprint_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md"
---

# TikTok Shop × Meta Muse 2 自己進化型プロンプトスキル（v6.1）

制作を始める時は `https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt` と `data/muse2_prompt_brain.v1.json` に従い、**①実測8原則でのプロンプトコンパイル → ②生成後のマルチモーダル自己検品＆自動修正リテイク → ③学習台帳（`prompt_memory.json`）への記録** を必ず回します。

---

## 1. 推測プロンプトを排除する実測8原則（R01〜R08）

1. **`reference_images` 一貫性ロック（R01/R02）**：マルチショット動画では `first_frame` 単独ではなく `reference_images` に大文字 `@Image1`（商品正面実写）と `@Image2`（`Muse Image 2` で生成した2Kシーンアンカー）を渡し、容器形状・キャップ比率・印字の不変条件を明記する。
2. **`Muse Image 2` 公式 5-Beat 単一段落（R03/R07）**：Shot & Genre → Subject & `@Image1`（主役占有率38〜48%・水平中央80%×縦18〜64%）→ Physical Evidence（接触影・メニスカス・反射）→ Grounded Context（下部35%は自然なボケ余白）→ Directional Exposure & CMOS Grain を1段落で書く。
3. **1ショット1動作1カメラ ＋ 画角2段階ジャンプの `Hard cut to`（R04/R05）**：モーフと指崩れを防ぐため、1ショットに1動作1カメラのみを書き、カット切替は `28mm Medium` → `Hard cut to extreme 85mm macro` のように焦点距離を2段階以上変えて音響も切り替える。
4. **ショット内セリフ帰属 ＋ BGM・焼き込み文字の完全排除（R06/R08）**：セリフ `"..."` は末尾一括ではなく各 `Shot N` ブロック内部に割り当て、`no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks` を必ず明記する。`8K` `hyper-realistic` `masterpiece` 等のバズワードは一切使わない。
5. **攻めの薬機法・景表法基準**：`※個人の感想です` は一切入れない。明確なNG（`治る` `消える` `絶対` `誰でも` `一晩で`、通常期の架空セール）だけを外して強い口語で言い切る。

---

## 2. 制作のたびに進化させる必須運用

1. **提出前の自己検品＆リテイク**：生成した画像・動画をそのまま出さず、ラベル文字崩れ・後半の容器変形・カットのモーフ・指の違和感・語尾切れ・BGM混入の6点をMuse自身が確認し、崩れていれば該当パッチを注入して最大2回再生成してからユーザーへ提出する。
2. **学習メモリーへの蓄積**：上手くいったプロンプトの発見、発生した崩れ、および48h/GMV配信結果を `scripts/muse_studio.py learn`（またはSpace内の学習メモリー）へ保存し、次回の `compile` で発話文字数上限・1クリップ内カット数・光学パッチ・訴求アングルが自動進化する状態を保つ。
