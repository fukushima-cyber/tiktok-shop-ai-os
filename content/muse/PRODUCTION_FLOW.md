# TikTok Shop 提出前6関門ロック × 3ラウンド相互クロスレビュー制作フロー（PRODUCTION_FLOW / v17.0）

> **目的**：100再生前後で即死する「受け身・単調・冒頭手なし放置・業者臭・二重倍速TTS」動画を人間が指摘する前に、**4モデル非対称アーキテクチャ（Carbon 統括 × Fable ⇄ Astra 相互クロスレビュー × Neon 実装検証）** と 6関門機械プリフライトで自動却下し、10万〜850万再生の実測勝ちエンジン（`E1〜E4`）と **1:1 実在勝ち動画タイムライン構造トレース（`TRACE_BP_01〜04`）** に乗った動画だけを提出するための標準手順。チーム運用・Meta Muse Secure VM 共通。

---

## 0. 4モデル非対称アーキテクチャ ＆ 3ラウンド相互クロスレビュー（v15.0）

| 担当 | モデル / 実行基盤 | 専任役割 |
|---|---|---|
| **Carbon** | `gemini-4-carbon`（`antigravity`） | オーケストレーター・折衷禁止の強み接ぎ木裁定（Asymmetric Graft Judge）・初見FYP全フレーム/全音声冷徹検品 |
| **Fable** | `claude-fable-5-2`（`claudeAgent` / Anthropic） | 消費者本音フック・感情アイロニー・カード転換・自然な話し言葉火力の極大化（丸め込み監視） |
| **Astra** | `gpt-6.3-astra`（`codex` / OpenAI） | 実測9,291本・視聴300本タイムライン整合・発話モーラ密度（二重倍速防止）・映像と発話の1:1一致・外枠Tier 1法務/案件NG監査 |
| **Neon** | `gemini-4-neon`（`antigravity`） | コード実装・FFmpeg/TTSレンダリング・6関門機械プリフライト（`--require-cross-review`）＆テスト実行 |

### 3ラウンド相互クロスレビュー手順（折衷禁止）
1. **Round 1（履歴遮断並列提案）**：`muse_studio.py cross-review --mode packet` で隔離パケットを作り、`Fable (claude-fable-5-2)` と `Astra (gpt-6.3-astra)` が互いに相手の案を見ずに独立提案する（同一ベンダ自己レビュー禁止）。
2. **Round 2（Fable ⇄ Astra 相互クロスレビュー）**：`Fable → Astra` で退屈・優等生表現・弱いフックを斬り、`Astra → Fable` で Tier 1法務・案件NG・発話モーラ過密（`> 15.5 moras/s`）・カット尺・実写映像一致を厳密監査する。
3. **Round 3（Carbon 折衷禁止接ぎ木統合 → Neon 書き出し＆Gate 1〜6検証 → `marketing-reviewer`）**：Tier 1法務・実測破綻は **Astra の絶対拒否権**、表現火力・口語フックは **Fable の最高温度を優先接ぎ木**し、`plan.cross_review` に独立実行ID・凍結R1 SHA-256（`fable_draft_sha256` / `astra_draft_sha256`）・構造化相互レビュー・`base_selected`（`"fable"` | `"astra"` のみ、`hybrid_graft` 禁止）・`grafts`・`preserved_spikes` を記録して Gate 1〜6 を通過させる。

---

## 1. 実測9,291本から確定した「即死トラップ」「4大勝ちエンジン」「1:1 タイムライン構造トレース」

詳細データ：`../data/win_loss_benchmarks.v1.json`

### 即死トラップ（企画・プリフライトで自動却下）
1. **`FLOP_01` マイナスゼロの守り訴求単独（実測 76〜155再生）**：「つけすぎにならない」「職場で迷惑にならない」「邪魔にならない」など、買わなければ0円で解決する防御訴求だけでは指も財布も動かない。
2. **`FLOP_02` 手元・容器の単調接写だけで16.5秒超（実測 76〜295再生）**：2倍超の無理な拡大クロップや手元アップだけを人間・生活空間・複数比較なしで16.5秒超続けると、2秒で業者カタログ判定され離脱する。
3. **`FLOP_03` 写真投稿（`/photo/`）ポエムの動画流用 ＋ `FLOP_04` 冒頭3.5秒手なし静止物撮り放置（実測 2〜106再生）**：`/photo/`（`dur=0`）の静かな1行コピーは動画尺の参考外。冒頭0〜3.5秒間、手元実演も開封も人物アクションもなく静止した箱や瓶をダラダラ映し続ける構成は即スワイプされる（※一方、`もっと早く買っとけばよかった` / `これ知らないと普通に損する` / `単品で買うのちょっと待って` / `バズり散らかしてるこれ気になってた人` 等の強い口語フックは300万〜1,200万再生の勝ち動画で実稼働しており全面解禁・推奨する）。

### 必ず乗せる4大勝ちエンジン × 1:1 実在勝ち動画タイムライン構造トレース（`TRACE_BP_01〜04`）
| Trace ID | 勝ちエンジン | 目安尺 / カット数 / 中央値 | 0〜3.5秒の鉄則（実視聴上位1:1トレース） |
|---|---|---|---|
| **`TRACE_BP_01_FAST_OFFER_15S`** | `E1_OFFER_SHOCK` | 14〜16.5秒 / 12〜14カット / 1.0〜1.2s | 0.0秒から両手2個提示・開封で動き出し、冒頭5秒に4カット以上（`@asu_kurashi` 513.8万 × `@kai_mensbeauty` 21.2万 × `@gadget_king01` med 0.765s） |
| **`TRACE_BP_02_SWITCH_REGRET_20S`** | `E2_RIVAL_RANKING_1ST` | 18〜21.5秒 / 13〜16カット / 1.1〜1.4s | 0.0秒生質感アクション＋「もっと早く買っとけばよかった」→比較棚→1本指名（`@urayari492` 852.3万 × `@hapiko_beauty` 363.8万 × `@sana_bihada` med 0.93s） |
| **`TRACE_BP_03_TWO_PERSON_BANTER_22S`** | `E3_HUMAN_STORY_GAP` | 18〜25秒 / 13〜17カット / 1.2〜1.7s | オフスクリーン身内のツッコミ被せ＋マイク距離感差で広告臭ゼロ（`@hachimichi59` 565.8万） |
| **`TRACE_BP_04_BEAT_DROP_BA_12S`** | `E4_VISCERAL_PHYSICAL_DROP` | 11〜14秒 / 5〜6カット / 2.0〜2.5s | 2カット強Before `😢` → `4.2s` `rgb_flash` After `😎` → ラスト2sボトル正面＋赤矢印（`@chi_pu_pu` 12s / `@tamukun_36` 162.8万） |

---

## 2. 提出前 6関門ロック手順

| Stage | コマンド / 担当 | 合格条件（1つでも未達なら停止・やり直し） |
|---|---|---|
| **Step 1：実測ベンチマーク** | `python3 content/scripts/muse_studio.py benchmark --query "<商品>" --category "<分類>"` ＋ スワイプ調査 | `/video/` と `/photo/` を分離し、10万再生超の勝ちエンジン（`E1〜E4`）と300再生以下の死因を確認済み |
| **Step 2：3ラウンド相互クロスレビュー** | `python3 content/scripts/muse_studio.py cross-review --mode packet --case-id <id> --json` → Fable ⇄ Astra → Carbon 折衷禁止接ぎ木 | `winning_engine`（`E1〜E4`）・`trace_blueprint`（`TRACE_BP_01〜04`）・`cross_review` 証跡を確定。冒頭3.5秒手なし放置・守り訴求単独・16.5秒超手元単調クロップを企画段階で却下 |
| **Step 3：Neon 書き出し＆6関門プリフライト** | `muse_vm_finisher.py` → `python3 content/scripts/muse_studio.py cross-review --mode verify --plan <plan.json> --video <out.mp4> --case-id <id>` | `exit code 0`（Gate 1法務NG・案件固有規約 / Gate 2書き言葉業者臭・TTS誤読漢字・**v16低認知負荷ロック：全字幕 `(540, 960)` 完全中央固定 × Drive丸太字 `MPLUSRounded1c-Black.ttf`［注記 `Bold.ttf`］ × `hook_tag`/`split_v` 廃止 × 1行10文字以内・最大2行 × T3話者色識別** × **v17空虚繋ぎカード禁止・無根拠取説注意禁止（固定フレーム強制なし）** / Gate 3バイラル＆`FLOP_04_HANDLESS_STATIC_OPENING` / Gate 4実測レンダー証跡ベースの発話型平均`<=1.85s`・最長`<=2.80s`・冒頭5秒`>=3カット`・実効TTS倍率`<=1.45`・モーラ密度`<=15.5 moras/s`［T4は平均`<=2.6s`・最長`<=5.5s`］ / Gate 5 1080x1920・SDR・AV同期・フリーズ0・MP4＆同梱Driveフォントハッシュ・中央アンカー960・視線ジャンプ0・幅`<=720px`・空白0フレーム・`whip_flash`/`protected_source`証跡照合 / Gate 6 異ベンダ `Fable ⇄ Astra` 独立ID・凍結SHA-256・構造化指摘・`base_selected: fable|astra`・`grafts`・`preserved_spikes`［`strict_beat` 指定時は該当ビート一致］残存照合） |
| **Step 4：初見FYP冷徹検品** | Carbon（全フレーム視聴＋全音声試聴） | `0.5s`停止 → `3.5s`実演 → `8s`カード転換 → 終盤トリガーを確認。退屈・TTS誤読・弱い画があれば自己ボツで切り直し |
| **Step 5：独立レビュー最終確認** | `marketing-reviewer` | 実測勝敗コンテキスト＋案件規約・法務・`natural-japanese`（J1〜J5）合格後のみクライアント/福島さんへ提出 |

---

## 3. クイック実行コマンド例

```bash
# 1. 制作前の実測勝敗ベンチマーク照合 & 隔離クロスレビューパケット生成
python3 content/scripts/muse_studio.py benchmark --query "センスウェア"
python3 content/scripts/muse_studio.py cross-review --mode packet --case-id senseware_whitemusk --json

# 2. 書き出し（Neon / Secure VM / ローカル共通）
python3 content/scripts/muse_vm_finisher.py \
  --plan workspace/work/senseware_v15_plan.json \
  --out workspace/output/10_senseware_v15.mp4 \
  --auto-tts --voice ja-JP-KeitaNeural --voice-rate "+0%" --voice-speed 1.30 --inter-gap-sec 0.015 \
  --sfx-dir workspace/sfx --bgm-track ~/VaultData/video-edit/bgm/shizukanoumi.mp3 --bgm-volume 0.10

# 3. 提出前 6関門機械プリフライト（Gate 1..6、0以外は提出禁止）
python3 content/scripts/muse_studio.py cross-review \
  --mode verify \
  --plan workspace/work/senseware_v15_plan.json \
  --video workspace/output/10_senseware_v15.mp4 \
  --case-id senseware_whitemusk
```
