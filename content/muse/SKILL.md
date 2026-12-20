---
name: tiktok-shop-muse2-os
description: ど素人が商品名・URLを渡すだけで自動リサーチ→案件データベース登録（根拠必須ゲートつき）→形式18項目監査＆SKU根拠照合済み台本・Muse Image 2 / Muse Video 2実測プロンプト生成→自己検品リテイク→学習進化まで全自動で回すMeta Muse特化スキル（v7.4）。
compatibility: Meta Muse (Muse Spark + Muse Image 2 + Muse Video 2 + Muse Spaces / Muse Code)
metadata:
  version: "7.4"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  studio_app_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/"
  cases_db_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/cases_db.v1.json"
  research_brain_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/auto_research_brain.v1.json"
  prompt_brain_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/muse2_prompt_brain.v1.json"
  space_blueprint_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md"
---

# TikTok Shop × Meta Muse 2 案件自動リサーチ＆自己進化スキル（v7.4）

ユーザーに「悩み」や「ベネフィット」を考えさせてはいけません。商品名またはURLが渡されたら、即座に以下を実行します。

1. **案件DB確認または自動Webリサーチ登録（根拠必須ゲートつき）**：
   - `data/cases_db.v1.json` に未登録の商材は、公式LPとEC口コミ（Amazon・楽天・@cosme・LIPS・Qoo10等）をWeb検索し、**①21種の物理メカニック（冷菓スイーツと加熱調理食品の分離・洗い流すオイル/バーム/泡ソープ・直挿し充電器・ケーブル・アパレル・ペット用品等）と対象者 ②確定価格・容量・香り別SKUと薬機法/使用禁止・口コミ極性（肯定・否定・禁止を絶対に反転させない） ③確認済み根拠に基づく1比較需要×1日常場面の口語エピソード** を作って案件DBへ登録する。根拠が未確認の時は `readiness: "needs_evidence"` で出力を停止し、未確認の仕様や体験を捏造しない。
2. **18項目監査（プロンプト10原則＋台本8ゲート・全ショット発話密度キャップ）準拠で生成**：
   - 台本は `成分〇種` `〇フリー` `〜なのも嬉しい` `口コミで〜` `ちょっと見て` `〜なの。` `※個人の感想です` を一切排除し、語り手本人の1場面体験で書く。文節境界で区切り、発話文字数に比例してショット尺を配分することで単語途中切断や早口語尾切れをゼロにする。
   - 映像は `Muse Image 2` 公式5-Beat単一段落（2K・9:16・`@Image1`のみ参照・下部35%UI余白）でキーフレームを作り、`Muse Video 2` の `reference_images`（大文字 `@Image1` + `@Image2`）・画角2段階ジャンプ `Hard cut to`・ショット内セリフ帰属・`no background music` で生成する。
3. **提出前マルチモーダル自己検品＆学習蓄積**：
   - 生成した画像・動画を自分の目と耳で検品し、ロゴ崩れ・容器変形・モーフ・指崩れ・語尾切れ・BGM混入があれば最大2回自動リテイクしてから提出し、発見を学習メモリーへ蓄積する。
