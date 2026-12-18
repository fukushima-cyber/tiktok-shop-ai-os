---
name: tiktok-shop-os
description: TikTok Shop向けショート動画の商材リサーチ、企画、設計、執筆、独立レビュー、動画編集、投稿後の48h振り返りを一貫して進めるための環境設定と参照先。制作ルールは公開ページを読む。
compatibility: Meta Muse / GrokBot / Claude / Codex. Python 3.10+, ffmpeg recommended.
metadata:
  version: "4.5"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  live_db_sheet: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/edit"
  live_db_watched_csv: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/export?format=csv&gid=201"
  live_db_blueprints_csv: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/export?format=csv&gid=202"
  live_db_csv_1m: "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/export?format=csv&gid=102"
  golden_plan_example: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/cases/golden-plan-example.md"
---

# TikTok Shop 制作運用ガイド（エージェント設定リファレンス）

ユーザーがローカル環境やカスタムスキルとしてこの制作フローを運用する際の推奨設定と、制作ルールの参照先をまとめています。

---

## 1. 最新仕様の参照方針（ローカル設定と制作基準の分離）

- **ローカル設定（環境固有の情報）**：共有Drive設定、ナレ音声（Nanami）、1.2倍速、-14 LUFS、日本語フォントパスなど環境設定のみローカルに保持します。
- **制作ルール（常に公開版を読む）**：このファイルに制作ルールは書いていません。制作を始める時は `https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt` を開き、共通ルール（`core/00-os-principles.md`）と、これから行う工程のページ（`skills/01〜07`）を必ず読んでから進めます。ローカルに残った古い要約で作業しません。

---

## 2. 推奨する初期設定（ユーザーの依頼に応じて構成）

1. **作業フォルダ構成（任意の作業ディレクトリ配下）**：
   - `brief/`（`research_brief.md`・`asset_inventory.md`）、`assets/`（素材一時保存）、`sfx/`（効果音）、`work/`（中間ファイル・0.5秒フレームシート）、`output/`（完成mp4・コンタクトシート）、`ledger/`（アカウント実績・ローカル型記録・`exemplars.md` Good/Bad対照ペア）
2. **環境確認（`scripts/preflight_muse.sh`）**：
   - `ffmpeg` / `ffprobe` / `python3` / `pillow` / `edge-tts` / 日本語ゴシックフォントの有無を事前に確認します。
   - 日本語フォントが未導入の環境ではテロップが文字化けするため、利用可能な日本語ゴシックフォントのパスを控えておきます。
3. **共有Google Driveと素材管理**：
   - デフォルトの共有素材置き場は Google Drive「TTSオートフロー」（`https://drive.google.com/drive/folders/1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW`）です。
   - まず `素材一覧_全商品.md`（`https://drive.google.com/uc?export=download&id=1ypjOJlJQbRdsYdpx1JzLuTinDahbXFbI`）とDrive内の対象商材フォルダを確認します。
   - 共有フォルダ内のファイル移動・削除・共有設定変更は、依頼者の明示的な承認なしに行いません。
   - Google Drive Connector が連携されている環境では、大容量動画の読み書きや完成mp4の共有にコネクタを使うと安定します。
4. **効果音の扱い**：
   - 効果音ラボの標準7種（`core/00-os-principles.md` 参照）を使用する場合は、ローカル作業フォルダの `sfx/` に保存して再利用します（再配布は不可）。外部サイトから直接取得できない環境では、依頼者にGoogle Driveの `sfx` フォルダへ配置してもらいます。

---

## 3. 運用上の注意点と代替手段

### 実写素材が足りない時（必要素材リクエスト＋代替案セット）
素材の決まりは `core/00-os-principles.md` の基本方針4のとおりです。足りない時は単に停止せず、**①スマホ1台で撮れる具体的な必要カット（秒数・撮り方・狙い）** と、**②無理な時の即進行代替案（A：Pinterest動画ピン／商用無料 Mixkit・Pexels でのB-roll補完、B：手持ち素材の別タイムコード＋寄せ切替、C：手持ちだけで成立する型へ変更）** を必ずセットで提示して選んでもらいます。

### Pinterest からの B-roll 運用
- 生活・悩み・雰囲気カットは `scripts/broll_hunter.py search-pinterest` / `fetch-pinterest` で取得・9:16検品します（ログイン壁が出る場合は検索URLとキーワードを依頼者へ渡し、動画ピンURLを貼ってもらう）。
- 静止画ピン・顔映り（顔出し不可時）・他社ロゴ・文字残りカットは不採用とし、GMV広告配信や権利厳格案件ではPinterestを撮影見本に留めて自社撮影＋Mixkit/Pexelsを優先します。

### 外部サイト・ツール制限時の代替手順

| 状況 | 避けること | 推奨する代替手順 |
|---|---|---|
| **外部動画サイトが開けない・取得制限がある** | 認証情報の不正利用やアクセス制限の回避、AI映像での代用 | Google Drive内素材または実写フリー素材（Pexels / Mixkit）を使い、不足分は依頼者へ共有を依頼する。 |
| **公開データからアカウント数値が取得できない** | 再生数やいいね数を推測で記入する | 依頼者へTikTokインサイトやTikTok Shop管理画面のスクリーンショット共有を依頼し、画像から読み取って記録する。 |
| **指定の音声合成ツールが使えない** | 無音のまま納品する、別言語の音声へ勝手に切り替える | 状況をそのまま報告し、代替音声またはナレーション提供を相談する。 |
| **完成動画の容量が大きくチャット送信できない** | ローカルに置いたまま終了する | Google Drive等の共有先へ保存し、確認用リンクとコンタクトシート画像を添えて渡す。 |
| **ffmpegのコマンド引数で日本語や記号エラーが出る** | 長大なワンライナーを手組みする | `scripts/render_video.py` に `plan.json` を渡して実行する（Pillow透過PNG合成により `drawtext` 不在環境や記号でも安定動作）。 |

---

## 4. 各工程の参照先（ベースURL：`https://fukushima-cyber.github.io/tiktok-shop-ai-os/`）

1. 共通ガイド：`core/00-os-principles.md` ＋ 実測勝ち動画DB＆6大ブループリント：`index/winning-db-guide.md` ＋ 共有素材案内：`cases/assets-index.md`
2. 商材リサーチ & 実素材インベントリ：`skills/01-onboarding.md` ＋ 実測PDCA＆異業種対応ブリーフ：`scripts/sheet_db.py next-brief`（一覧検索：`query`）
3. 企画発散・選別（ゲートA）：`skills/02-planning.md`（`FIX_1VAR` / `SCALE_WINNER` / `EXPLORE_NEW` 自動分岐） ＋ 型インデックス：`index/patterns.md`
4. 設計（カートに追加する直前の気持ちから逆算）：`skills/03-beat-sheet.md`
5. 執筆（口語の通し原稿 → テロップ）：`skills/04-script-tts.md` ＋ 見本：`templates/exemplars-template.md`
6. 独立レビュー（ゲートB）：`skills/05-red-team.md`
7. 素材検品・編集・事前監査・台帳登録（ゲートC）：`skills/06-editing.md` ＋ 完成見本：`cases/golden-plan-example.md` ＋ `scripts/sheet_db.py scaffold-plan / audit-plan / register-plan` ＋ `scripts/render_video.py`（`clips[]` マルチクリップで1.5秒以内切替）
8. 投稿準備・48h＆GMV実測PDCA：`skills/07-post-pdca.md` ＋ `scripts/account_tracker_ref.py`（次回の `sheet_db.py next-brief` へ自動還流）
9. 縦型ショート動画の編集ルール（TikTok・リール・ショート・広告 / 1080×1920）：`skills/vertical-video-edit.md`
