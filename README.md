# MUSE 2 SHOP STUDIO — 自己進化型 TikTok Shop × Meta Muse 2 特化OS（v6.1）

**推測プロンプトを排除した実測8原則（`muse2_prompt_brain.v1.json`）をベースに、制作のたび・配信のたびにプロンプト自体が学習して進化する Meta Muse（`Muse Image 2` ＋ `Muse Video 2` ＋ `Muse Spaces`）専用OS** です。

## v6.1 のコア機能

1. **実測プロンプト工学コーパス 8原則（`content/data/muse2_prompt_brain.v1.json`）**
   - `Muse Image 2` 公式 5-Beat 単一段落スキャフォールド ＋ 大文字 `@Image1` 不変要素ロック ＋ 9:16 スマートズーム安全領域（主役占有率38〜48%・下部35%UI余白）
   - `Muse Video 2` `reference_images` 一貫性ロック（ハードカット後の容器変形防止）＋ ショット内セリフ帰属 ＋ 画角2段階ジャンプ `Hard cut to` ＋ `no background music` / `no burned-in subtitles` ＋ 10項目プロンプト品質自動監査
2. **制作ごとに賢くなる閉ループ学習エンジン（Webスタジオ ＆ `muse_studio.py learn` ＆ Muse自己検品）**
   - 生成時の崩れ（ラベル文字崩れ・容器変形・モーフ・指の違和感・CG臭・語尾切れ・BGM混入）や自然文メモ、48h/GMV実績をワンクリックで学習。
   - 次回生成（`Generation #2, #3...`）から、**1クリップ内カット数・発話文字/秒キャップ・光学/音響修正パッチ・独自プロンプトルール・勝ち訴求アングルが自動反映** され、物理系の学びは同ジャンルの新規商材にも自動継承されます。
3. **公開Webスタジオ ＆ Muse内ミニアプリ（`Spaces`）両対応**
   - 公開Webスタジオ：`https://fukushima-cyber.github.io/tiktok-shop-ai-os/`（ブラウザ永続学習メモリー＋チーム共有用JSON書き出し/読み込み搭載）
   - Museチャット直接起動：`https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt`
   - Muse内ミニアプリ構築：`https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md`

## ローカルビルド
```bash
npm run build
```
