# TikTok Shop × Meta Muse 2 外部脳 ＆ 最新勝ち動画図鑑（OS v8.2）

知識ゼロの第三者が「自分の売りたい未知の商材（非美容・DB未登録商材を含む）」の商品名/URLと実物写真（`@Image1`）を **Meta Muse（Muse Spark + Muse Image 2 + Muse Video 2）** に渡すだけで、外部の有料LLM APIやサーバーを一切使わずに **生口コミ20件リサーチ → 内部10案発散＆70点案7本処刑 → 実測6つの器（V0〜V5）による異角度3案 → 同一人物ロック×1.5〜2秒マルチアングル動画の直接生成 → ブラウザ1クリック完成動画仕上げ → 投稿48時間後のスクショ1変数PDCA** までを一貫実行できる外部脳＆日次勝ち動画DB母艦です。

- **公開ポータル（STEP 1: 30秒Muse起動 ＋ STEP 2: 1クリック完成動画フィニッシャー ＋ 毎日更新・勝ち動画図鑑）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/
- **Muse 直読・1URL自己完結マスター外部脳（33KB・最新Monid勝ちフック自動内蔵）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt
- **日次Monid勝ち動画＆天然A/Bペア配信JSON**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/winning_hooks_live.v1.json
- **6つの器・マルチアングル映像設計・48h実売PDCA構造定義**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/vessels_and_prompts.v1.json
- **Muse Space / 単発チャット / 48hスクショPDCA 起動プロンプト集**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md
- **Muse用 台本＆マルチアングル設計プレイブック**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SCRIPT_HANDBOOK.md

## v8.2 の設計5本柱

1. **100% Meta Muse 脳 × 1URL自己完結 `llms.txt` ＋ ブラウザ完結動画フィニッシャー**：旧来の正規表現検閲や静的穴埋め台本フォームを全廃。最新Monid好調フックとA/B法則を33KBの `llms.txt` 1ファイルにビルド時自動凝縮してMuseの読み飛ばしを防ぎ、Museが生成した素のクリップは公開サイトの `#finisher`（ブラウザ内 `<canvas>` + WebAudio + `MediaRecorder`、外部送信ゼロ）で無音トリム・中央息継ぎテロップ・左下矢印入りの完成MP4/WebMへ1クリック書き出し可能。
2. **生口コミ20件リサーチ**：3行要約を廃止し、通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSの生の声（高評価＋星1〜2の不満）から「①前の手段での失敗（比較相手）」「②買う前の最大の疑い」「③使った瞬間の身体感覚・対人反応」を抽出。口コミ5件未満の新商品は捏造せず2択（雑コピペ追加 or 既存品乗り換え物理デモ）へ分岐。
3. **内部10案発散→7案処刑 × 実測「6つの器（V0〜V5）」**：いきなり3案を出さず、「機能の機械的裏返し」「1本にメリット2個以上の詰め込み（1動画＝1事件×1変化）」「23〜30秒の中途半端尺・動作実況」に当たる70点案を7本処刑。実測S+A勝率79〜93%の **V0（無発話・物理デモ＆`ありがとう[商品名]`感謝締め）** を加えた6つの器（V0〜V5）で異角度3案を提案。
4. **AI顔の偽ビフォーアフター禁止 × `Muse 2` 同一人物ロック**：顔は冒頭0〜2秒の日常リアクションと生活動線のみに使い、納得証拠は手元・容器・質感の超接写物理デモ（1.5秒無言＋接触Foley音）で証明。全クリップで `@Image1`＝商品実物・`@Image2`＝`KF1`（顔・服装・部屋マスター）を固定保持し、`KF2`/`KF3` は `@Image3` 以降に追加添付（単一生成時は `@Image3`＝KF2・`@Image4`＝KF3）して途中別人化を防止。
5. **外枠4点ロック ＋ 投稿48h後のスクショ2枚貼り1変数PDCA**：厳格に止めるのは外枠4点（未確認オファー/実績捏造・薬機法/景表法/属性名指しNG・物理仕様ミス・口コミ矛盾）のみ。投稿48h後はいいね率0.5%基準の誤判定を排し、維持率グラフとShop商品CTR・注文数から「冒頭2秒3案差し替え／中盤の崖差し替え／ラスト3秒感謝締め差し替え／動画維持＋商品ページ改善」の1手だけを返す。

## ローカルコマンド

```bash
# 1. Monid日次収集DB（~/VaultData/tiktok-shop-beauty-daily/）と実視聴分析を最新JSON＋llms.txtへ同期して静的サイトをビルド
npm run build

# 2. 日次自動同期ヘルパー（--push を付けた時のみ git commit & push）
bash content/scripts/daily_publish_sync.sh

# 3. 最新勝ちフックを器別（V0〜V5）にCLI検索
python3 content/scripts/muse_studio.py hooks --vessel V0 --limit 5

# 4. 未知商材のMuse起動プロンプトを生成
python3 content/scripts/muse_studio.py prompt --product "黒豚肉汁 羽根つき冷凍生餃子" --audio silent_beat_v0

# 5. 投稿48時間後の実売数字から1変数PDCA処方箋とプロンプトを出力
python3 content/scripts/muse_studio.py pdca --product "カームセブン" --views 8500 --likes 9 --product-ctr 2.4 --orders 0

# 6. 外枠4点ハードガード＋1URLサイズ上限＋フィニッシャー＋Hallmark検証テストの実行
npm test
```
