# tiktok-shop-ai-os 制作フロー＆エージェント行動規約（v16.0）

このリポジトリで TikTok Shop 動画を企画・台本作成・編集・納品する全エージェントは、**「4モデル非対称アーキテクチャ × 3ラウンド相互クロスレビュー × 6関門機械プリフライト」** を例外なく実行し、福島さんに指摘される前に自分で落とす。

## 4モデル非対称アーキテクチャ（v15.0）

| 担当 | モデル / プロバイダ | 専任役割 |
|---|---|---|
| **Carbon** | `gemini-4-carbon`（`antigravity`） | オーケストレーター・折衷禁止の強み接ぎ木裁定（Asymmetric Graft Judge）・初見FYP全フレーム/全音声冷徹検品 |
| **Fable** | `claude-fable-5-2`（`claudeAgent` / Anthropic） | 消費者本音フック・感情アイロニー・カード転換・自然な話し言葉火力の極大化（丸め込み監視） |
| **Astra** | `gpt-6.3-astra`（`codex` / OpenAI） | 実測9,291本・視聴300本タイムライン整合・発話モーラ密度（二重倍速防止）・映像と発話の1:1一致・外枠Tier 1法務/案件NG監査 |
| **Neon** | `gemini-4-neon`（`antigravity`） | コード実装・FFmpeg/TTSレンダリング・6関門機械プリフライト（`--require-cross-review`）＆テスト実行 |

## 3ラウンド相互クロスレビュー・フロー（折衷禁止）

1. **Round 1：Fable & Astra 履歴遮断並列提案**
   - `python3 content/scripts/muse_studio.py cross-review --mode packet --case-id <CASE_ID> [--plan <BASELINE_JSON>] --json` で履歴遮断パケットを生成し、`Fable (claude-fable-5-2)` と `Astra (gpt-6.3-astra)` へ独立並列起動する（同一ベンダ自己レビュー禁止）。
2. **Round 2：Fable → Astra / Astra → Fable 相互クロスレビュー**
   - `Fable → Astra`：正確だが退屈な優等生表現・丸め込み・弱いフックを斬り、口語火力とカード転換を引き上げる。
   - `Astra → Fable`：熱量を丸めずに、Tier 1法務・案件NG・発話モーラ密度（`<= 15.5 moras/s`）・カット尺・Drive実写との1:1物理一致だけを厳密監査する。
3. **Round 3：Carbon 折衷禁止接ぎ木統合 → Neon 書き出し＆Gate 1〜6検証 → `marketing-reviewer`**
   - **Asymmetric Graft 裁定則（折衷禁止）**：Tier 1法務・案件NG・実測破綻（FLOP・モーラ過密・映像矛盾）は **Astra が絶対拒否権**、表現火力・口語フック・感情アイロニーは **Fable の最高温度を優先接ぎ木**し、両者の平均で薄めない。
   - 統合プランJSONの `cross_review` に統括・両モデル完全一致・独立スレッドID・凍結R1 `fable_draft_sha256` / `astra_draft_sha256`・構造化相互レビュー配列・`base_selected`（`"fable"` または `"astra"` のみ、`hybrid_graft` 禁止）・`grafts`・`preserved_spikes`（尖りフック研磨防止）を記録し、Neon がレンダリング（`.render_receipt.json` 同時出力）＋Gate 1〜6検証（`exit 0`）を完了させる。

## 必須制作フロー（1段でも未通過なら次工程へ進まない）

### Step 1：実測勝敗ベンチマーク照合（`benchmark` ＋ スワイプ調査）
企画・台本を1文字も書く前に、必ず以下2つを実行する。
1. `python3 content/scripts/muse_studio.py benchmark --query "<商品名>" --category "<分類>"`
   - `/video/`（`dur > 0`）と `/photo/`（`dur == 0`：写真カルーセル＝動画尺参考外）を必ず分離し、**10万再生超の勝ちエンジン（`E1〜E4`）** と **300再生以下の即死トラップ（`FLOP_01〜FLOP_04`）** を確認する。
2. Vault側スワイプシート調査（`npm run swipe:search`）で最新の広告・UGC勝ち切り口を確認する。

### Step 2：4大勝ちエンジン × 1:1 タイムライン構造トレース ＋ 3ラウンド相互クロスレビュー
次の4大勝ちエンジンと実在勝ち動画タイムライン構造（`TRACE_BP_01〜04`）を1対1で選び、仕上げJSONの `winning_engine`・`trace_blueprint`・`trace_source_url`・`cross_review` に明記する。
- **`E1_OFFER_SHOCK` × `TRACE_BP_01_FAST_OFFER_15S`**（14〜16.5秒・12〜14カット・中央値1.0〜1.2s）：クライアント確認済み特典・1個買うともう1個・価格ギャップを0.0秒の両手実物提示から直撃（`@asu_kurashi` 513.8万 × `@kai_mensbeauty` 21.2万 × `@gadget_king01` med 0.765s）。
- **`E2_RIVAL_RANKING_1ST` × `TRACE_BP_02_SWITCH_REGRET_20S`**（18〜21.5秒・13〜16カット・中央値1.1〜1.4s）：0.0秒生質感アクション＋「もっと早く買っとけばよかった」→複数比較・大量試用の末の「これ1本で大正解」指名（`@urayari492` 852.3万 × `@hapiko_beauty` 363.8万 × `@sana_bihada` med 0.93s）。
- **`E3_HUMAN_STORY_GAP` × `TRACE_BP_03_TWO_PERSON_BANTER_22S`**（18〜25秒・13〜17カット）：人間キャラの自虐・2人掛け合い（マイク距離感差）・生活空間ドラマからの逆転Vlog（`@hachimichi59` 565.8万）。
- **`E4_VISCERAL_PHYSICAL_DROP` × `TRACE_BP_04_BEAT_DROP_BA_12S`**（11〜14秒・5カット）：言葉不要の2カット強ビフォー `😢` × `4.2s` 曲ドロップ `rgb_flash` After `😎`（`T4-B`）または0秒物理シズル（`T4-A`）。

**プロット段階での自動ボツ基準と口語フック全面解禁**：
- **ボツにするもの**：①買わなければ0円で解決する「マイナスゼロの守り訴求」単独、②手元・容器の単調接写だけで人間・生活空間・複数比較なしに16.5秒を超える構成、③写真スワイプ投稿（`/photo/`）ポエムの動画流用、④冒頭0〜3.5秒間、手元実演も人物アクションもない静止箱・物撮り放置（`FLOP_04_HANDLESS_STATIC_OPENING`）、⑤口頭で言わない書き言葉の業者臭（`無臭ノンシリコン`、`白い練乳`、`11万本売れのこれ1本`、`最適なアプローチ`、`〜な方も多いのではないでしょうか`）。
- **全面解禁・必須化する口語フック**：外枠4点（薬機・景表・未確認数字・案件NG語）を守った上で、`「正直もっと早く買っとけばよかった」`、`「これ知らないと普通に損する」`、`「単品で買うのちょっと待って」`、`「バズり散らかしてるこれ気になってた人」`、`「これに変えて大正解」`、`「マジで助かる」` のような本音の熱量を丸めず使う。

### Step 3：Neon レンダリング ＆ 6関門機械プリフライト（`preflight --require-cross-review` / `cross-review --mode verify`）
`content/scripts/muse_vm_finisher.py` で完成MP4を書き出した直後に、必ず以下を実行し **`exit code 0`（全6関門PASS）** を確認する。
```bash
python3 content/scripts/muse_studio.py cross-review \
  --mode verify \
  --plan <PLAN_JSON> \
  --video <OUTPUT_MP4> \
  --case-id <CASE_ID>
```
（同等コマンド：`python3 content/scripts/muse_studio.py preflight --plan <PLAN_JSON> --video <OUTPUT_MP4> --case-id <CASE_ID> --require-cross-review`）
- **Gate 1**：外枠法務・未確認オファー・案件禁止語チェック
- **Gate 2**：素人UGC品質（書き言葉の業者臭ゼロ・絵文字連打ゼロ・素の白文字比率65%以上・水平`0°`）＋ TTS誤読危険漢字ガード ＋ **v16対ドパガキ超低認知負荷ロック（全字幕 `(540, 960)` 完全中央固定 × Drive丸太字フォント `MPLUSRounded1c-Black.ttf`［注記 `MPLUSRounded1c-Bold.ttf`］ × `hook_tag` / `split_v` 廃止 × 1行10文字以内・最大2行 × T3話者色識別［`camera`=アイスシアン / `subject`=純白］）**
- **Gate 3**：実測バイラル＆即死防止ゲート（`FLOP_01` 守り訴求単独 / `FLOP_02` 16.5秒超手元単調接写 / `FLOP_04_HANDLESS_STATIC_OPENING` 冒頭3.5秒手なし静止物撮り放置の自動却下）
- **Gate 4**：実視聴上位ショットテンポ ＆ 発話モーラ密度（発話 `T1〜T3`：平均 `<= 1.85s`・最長 `<= 2.80s`・冒頭5秒カット数 `>= 3`・発話モーラ密度 `<= 15.5 moras/s`［二重倍速防止］ ／ 無発話 `T4`：平均 `<= 2.60s`・最長 `<= 5.50s`）
- **Gate 5**：書き出しMP4技術検品（`1080x1920`・`~30fps`・SDR変換済み・AVズレ `<= 0.20s`・`freezedetect == 0`・v16 `.render_receipt.json` の同梱DriveフォントSHA一致・`subtitle_anchor_y == 960`・`hook_tag_rendered == false`・`position_jump_count == 0`・`max_rendered_card_width_px <= 720`・`blank_transition_frames == 0`）
- **Gate 6**：Carbon 統括 × `Fable (claude-fable-5-2)` ⇄ `Astra (gpt-6.3-astra)` 相互クロスレビュー証跡検証（モデル完全一致・独立実行ID・凍結R1 SHA-256・構造化指摘配列・`base_selected: "fable" | "astra"` のみ［`hybrid_graft` 禁止］・`grafts`・`preserved_spikes` 残存照合による `SANDED_HARD` 防止）

### Step 4：初見FYP冷徹検品（Carbon 担当）
機械プリフライト通過後、初見の一般視聴者としてFYPをスワイプする目線で全フレーム・全音声を確認する。
- `0.5s` 視覚停止力 → `3.5s` 実演突入 → `8s` カード転換（飽き防止） → 終盤の財布トリガーを冷徹に点検する。
- 退屈さ、弱いビフォー、絵文字ノイズ、TTS読み間違い、単調クロップが1点でもあれば **福島さんへ見せる前に自分でボツにして切り直す**。

### Step 5：独立レビュー役（`marketing-reviewer`）最終確認
提出前に独立レビュー役 `marketing-reviewer` へ実測勝敗コンテキスト・案件規約・`natural-japanese`（J1〜J5）観点で最終監査を通し、合格後のみ福島さんへ共有する。
