# TikTok Shop × Meta Muse 2 外部脳 ＆ クリーン勝ち動画図鑑（OS v9.0）

知識ゼロの第三者が「自分の売りたい未知の商材（非美容・DB未登録商材を含む）」の商品名/URLと実物写真（`@Image1`）を **Meta Muse（Muse Spark + Muse Image 2 + Muse Video 2）** に渡すだけで、外部の有料LLM APIやサーバーを一切使わずに **生口コミ20件N1抽出 → 福島式4段階構成＆台本（MOL×STOP/PAYOFF/CHOOSE → 疑問会話順プロット＆アイロニー → 当事者独り言原稿 → 敵対的N1選抜）→ 同一人物ロック×1.5〜2秒マルチアングル直接生成 → ブラウザ1クリック完成動画仕上げ → 投稿48時間後のMOL→MOA仮説検証1変数PDCA** までを一貫実行できる外部脳＆クリーン勝ち動画DB母艦です。

- **公開ポータル（STEP 1: 30秒Muse起動 ＋ STEP 2: 1クリック完成動画フィニッシャー ＋ クリーン勝ち動画図鑑）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/
- **Muse 直読・1URL自己完結マスター外部脳（福島式エンジン＋クリーンMonid抜粋内蔵）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt
- **クリーンMonid勝ち動画図鑑＆クリーンA/BペアJSON（解析済みなどから選んだ動画。登録語句との一致で除外しただけで適法性は未確認）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/winning_hooks_live.v1.json
- **福島式4段階エンジン・クリーン4型（T1〜T4）・仕上げJSON・仮説検証PDCA定義**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/vessels_and_prompts.v1.json
- **Muse Space / 単発チャット / 48hスクショPDCA 起動プロンプト集**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md
- **福島式・短尺構成＆台本プレイブック**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SCRIPT_HANDBOOK.md

## v9.0 の設計5本柱

1. **禁止型・違反リスクの登録語句を含む動画をDBから除外**：挑発禁止フック、未確認時に事故を起こすセール価格煽り型、AI偽ビフォーアフター経過型、および薬機法・景表法NG・属性名指し・バグセール煽りの登録語句を含む動画を `sync_winning_db.py` の同期時点で外し、クリーン4型（`T1`〜`T4`）に分けて配信。語句の一致だけを見ているため適法性や安全性は保証せず、公開前に人の確認が必要。
2. **福島式・短尺構成＆台本4段階エンジンの完全移植**：いきなりセリフを書かせず、①`MOL（視聴直前の頭の中）× 1シーン目の仕事（STOP/PAYOFF/CHOOSE）× クリーン4型（型と構成の分離）` → ②`20字×4〜5行の疑問会話順プロット（アイロニー＆ポジ・ネガ・ニュートラル感情起伏4ルール）` → ③`EX-005（要素1点化・圧縮禁止・売り手語ゼロ）× 当事者独り言 × EX-011（温度感×有益×物理デモ画面火力＋★1〜2弱点の正直開示）× 画音字幕の重複禁止 × EX-007/008（タメ読点ゼロ・中央息継ぎ改行）× EC専用MOA` → ④`敵対的N1の4問（機能裏返し・競合名差し替え処刑）＆独立変数A/B契約` で3案を設計。
3. **100% Meta Muse 脳 × 1URL自己完結 `llms.txt` ＋ ブラウザ完結動画フィニッシャー**：最新クリーン勝ちフックを約33KBの `llms.txt` 1ファイルへ自動凝縮し、Museが生成した素のクリップは公開サイトの `#finisher`（ブラウザ内 `<canvas>` + WebAudio + `MediaRecorder`、外部送信ゼロ）で無音トリム・中央息継ぎテロップ・強調帯・左下矢印入りの完成MP4/WebMへ1クリック書き出し可能。
4. **AI顔の偽ビフォーアフター禁止 × `Muse 2` 同一人物ロック**：顔は冒頭0〜2秒の日常リアクションと生活動線のみに使い、納得証拠は手元・容器・質感の超接写物理デモ（1.5秒無言＋接触Foley音）で証明。全クリップで `@Image1`＝商品実物・`@Image2`＝`KF1`（顔・服装・部屋マスター）を固定保持し、`KF2`/`KF3` は `@Image3` 以降に追加添付（単一生成時は `@Image3`＝KF2・`@Image4`＝KF3）して途中別人化を防止。
5. **投稿48h後の「MOL→MOA仮説検証・スクショ2枚貼り1変数PDCA」**：いいね率0.5%基準の誤判定を排し、維持率グラフとShop商品CTR・注文数から「MOL未達（冒頭2秒3案差し替え）／プロット崩れ（中盤の崖差し替え）／MOA不足（ラスト3秒差し替え）／商品ページ断絶（動画維持）」の1手だけを返す。2秒維持率や商品CTRが無く判断できない時は保留にする。

## ローカルコマンド

```bash
# 1. Monid日次収集DBから登録語句を含む動画を除外してクリーンJSON＋llms.txtを同期ビルド
npm run build

# 2. 日次自動同期ヘルパー（--push を付けた時のみ git commit & push）
bash content/scripts/daily_publish_sync.sh

# 3. クリーン勝ちフックを型別（T1〜T4）にCLI検索
python3 content/scripts/muse_studio.py hooks --vessel T4 --limit 5

# 4. 未知商材のMuse起動プロンプトを生成
python3 content/scripts/muse_studio.py prompt --product "黒豚肉汁 羽根つき冷凍生餃子" --audio silent_demo_t4

# 5. 投稿48時間後の実売数字からMOL→MOA 1変数PDCA処方箋とプロンプトを出力
python3 content/scripts/muse_studio.py pdca --product "カームセブン" --views 8500 --product-ctr 2.4 --orders 0

# 6. Muse Secure VM 内への常駐スキル＆FFmpeg自動フィニッシャー導入
bash content/scripts/install_muse_skill.sh

# 7. 公式 Meta OSS（meta-models/meta-oss-cookbook: Muse Spark Open）または Meta Model API（api.meta.ai/v1）での一気通貫実行
python3 content/scripts/muse_oss_runner.py --product "黒豚肉汁 羽根つき冷凍生餃子" --dry-run --out-dir /tmp/muse_dry

# 8. クリーンDBの登録語句チェック＋福島式エンジン＋Secure VMフィニッシャー＋OSSランナー＋Hallmark検証テストの実行
npm test
```
