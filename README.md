# TikTok Shop × Meta Muse 2 外部脳 ＆ 最新勝ち動画図鑑（OS v8.0）

知識のない第三者が「自分の売りたい未知の商材（DB未登録商材を含む）」の商品名/URLと実物写真（`@Image1`）を Meta Muse に渡すだけで、**生口コミ20件リサーチ → 実測で売れている「5つの器」による別角度3案台本 → Rino水準の同一人物ロック×1.5〜2秒マルチアングル映像生成（`Muse Image 2` + `Muse Video 2`）→ 投稿48時間後の1変数PDCA** までを一貫実行できる外部脳＆日次勝ち動画DB母艦です。

- **公開ポータル（30秒1クリック起動 ＋ 毎日更新・勝ち動画図鑑）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/
- **Muse 直読マスター外部脳**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt
- **日次Monid勝ち動画＆天然A/Bペア配信JSON**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/winning_hooks_live.v1.json
- **5つの器・マルチアングル映像設計・48h PDCA構造定義**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/vessels_and_prompts.v1.json
- **Muse Space / 単発チャット / 48h PDCA 起動プロンプト集**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md
- **Muse用 台本＆マルチアングル設計プレイブック**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SCRIPT_HANDBOOK.md

## v8.0 の5本柱

1. **JS穴埋め生成器の廃止 → Muse外部脳＋最新勝ち動画DB母艦への一本化**：正規表現による単語検閲やブラウザ側の静的テンプレ合成を廃止し、30秒でMuse専用スタジオを起動する入口と毎日更新の勝ち動画図鑑へ集約。
2. **生口コミ20件リサーチ**：3行要約を廃止し、通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSの生の声（高評価＋星1〜2の不満）から「①前の手段の不満（比較相手）」「②買う前の最大の疑い」「③使った瞬間の身体感覚・他人の反応」を抽出。口コミが薄い新商品は捏造せず2択（雑コピペ追加 or 既存品乗り換え実証型）へ分岐。
3. **3文固定の撤廃 → 実測「5つの器」× Monid最新勝ちフック直結**：V1結論ぶち抜き（15〜20秒）、V2乗り換え実証（18〜25秒）、V3ターゲット選別・禁止（18〜25秒）、V4疑い先回り検証（20〜30秒）、V5指名×価格衝撃×正規品証明（確認済みオファー時のみ）で別角度3案を生成。動作実況禁止。
4. **Muse 2 映像プロンプト引き上げ**：KF1で人物・服装・生活空間（顔なし時は同一袖口・手元POV）を完全ロックして `@Image2` で全カット継承し、1.5〜2秒刻みで自撮り・手元POV・1.5秒無言の超接写マクロ＋生活音Foleyを切り替え。「Muse肉声入り」と「生活音のみ＋TikTok読み上げ＆息継ぎテロップカンペ」の両対応。
5. **外枠4点ロック ＋ 投稿48h後の1変数PDCA**：厳格に止めるのは外枠4点（未確認オファー/実績捏造・薬機法/景表法NG・物理仕様ミス・口コミ矛盾）のみ。投稿48h後の数字から全体を作り直さず「冒頭2秒フックだけ3案差し替え」または「実証〜誘導だけ差し替え」を返す。

## ローカルコマンド

```bash
# 1. Monid日次収集DB（~/VaultData/tiktok-shop-beauty-daily/）と実視聴分析を最新JSONへ同期して静的サイトをビルド
npm run build

# 2. 最新勝ちフックを器別・カテゴリ別にCLI検索
python3 content/scripts/muse_studio.py hooks --vessel V2 --limit 5

# 3. 未知商材のMuse起動プロンプトを生成
python3 content/scripts/muse_studio.py prompt --product "Anker Nano Power Bank (22.5W, Built-In USB-C Connector)" --audio foley_tiktok_tts

# 4. 投稿48時間後の数字から1変数PDCA処方箋とプロンプトを出力
python3 content/scripts/muse_studio.py pdca --product "カームセブン" --views 640 --likes 8 --saves 3 --orders 0

# 5. 外枠4点ハードガード＋URL互換・スキーマ整合テストの実行
npm test
```
