# マイ素材ドライブ自動構築 ＆ 同梱スターター素材一覧（OSS v20.0）

> **各ユーザー独立環境（未登録案件0件スタート）**：
> このOSSは他人の案件データを一切初期表示しません。Web画面の「ドライブ自動設定」またはローカルコマンド `npm run setup:drive` を実行すると、あなた専用の Google Drive フォルダ **`TikTok Shop Studio（マイ素材ドライブ）`** が自動作成され、下の汎用スターター素材一式が最初から格納されます。

## 1. 自動構築されるマイ素材ドライブのフォルダ構造

```text
TikTok Shop Studio（マイ素材ドライブ）/
├── workspace_config.v1.json               # Web画面と自動同期・1クリック読込できる設定ファイル
├── 01_案件素材/
│   ├── _案件フォルダ作成見本.md            # 案件フォルダの作り方ガイド
│   ├── _案件メモ_テンプレート.txt          # 商品名・確定事実・NG語を自動読込させる雛形
│   └── <あなたが登録した案件名>/           # 写真（@Image1）・実写動画・案件メモを配置
└── 02_動画素材共通/
    ├── フォント/                          # SIL OFL 1.1 日本語フォント5種＋ライセンス文書4種
    ├── 矢印・ガイドパーツ/                # 透過PNG/アニメーションGIFの案内矢印パーツ4種
    ├── 効果音（CC0汎用SE）/               # 再配布自由なCC0オリジナル合成WAV効果音6種
    └── 汎用背景クリップ/                  # 1080x1920 30fps bt709 汎用スタジオ背景MP4 2本
```

- 個別ファイル直DL形式（Google Drive）：`https://drive.google.com/uc?export=download&id=<ファイルID>`
- スターター素材マニフェスト：`./starter-kit/manifest.json`
- Google Apps Script 自動構築コード：`./starter-kit/google_drive_auto_setup.gs`

## 2. 最初から自動格納される共通スターター素材（計23ファイル）

### 2-1. 日本語テロップ用フォント（SIL OFL 1.1・`02_動画素材共通/フォント/`）

| フォントファイル | プリセット | 用途 | ソースパス |
|---|---|---|---|
| `MPLUSRounded1c-Black.ttf` | `rounded_black` | 標準テロップ本命（丸太字・高視認・同梱） | `fonts/MPLUSRounded1c-Black.ttf` |
| `MPLUSRounded1c-ExtraBold.ttf` | `rounded_extrabold` | 漢字過密時の代替太字（丸太字・同梱） | `fonts/MPLUSRounded1c-ExtraBold.ttf` |
| `MPLUSRounded1c-Bold.ttf` | `rounded_bold` | 法務注記・補足用（22px・同梱） | `fonts/MPLUSRounded1c-Bold.ttf` |
| `ZenMaruGothic-Black.ttf` | `maru_black` | 柔らか丸ゴシック比較用（同梱） | `fonts/ZenMaruGothic-Black.ttf` |
| `KleeOne-SemiBold.ttf` | `klee_semibold` | 手書き風補足用（細線のため標準字幕非推奨・同梱） | `fonts/KleeOne-SemiBold.ttf` |

### 2-2. 矢印・ガイドパーツ（MIT/CC0・`02_動画素材共通/矢印・ガイドパーツ/`）
- `arrow_red_straight_down.png`（`starter-kit/arrows/arrow_red_straight_down.png`）：標準・真っ直ぐ下向き赤矢印（白フチ透過PNG）
- `arrow_red_bl_diagonal.png`（`starter-kit/arrows/arrow_red_bl_diagonal.png`）：左下向き斜め赤矢印（白フチ透過PNG）
- `arrow_white_bounce_bl.gif`（`starter-kit/arrows/arrow_white_bounce_bl.gif`）：上下バウンス白矢印（透過アニメーションGIF）
- `cta_guide_pill.png`（`starter-kit/arrows/cta_guide_pill.png`）：「ここから買えるよ」＋赤下矢印セット（透過PNG）

### 2-3. 汎用効果音（CC0オリジナル合成WAV・`02_動画素材共通/効果音（CC0汎用SE）/`）
- `whip_flash.wav`（`starter-kit/sfx/whip_flash.wav`）：場面巻き戻し・高速切替スウィープ音（CC0合成WAV）
- `pa_pop.wav`（`starter-kit/sfx/pa_pop.wav`）：軽快なポップ出現音（CC0合成WAV）
- `pikon_point.wav`（`starter-kit/sfx/pikon_point.wav`）：要点・気づきピコン音（CC0合成WAV）
- `don_impact.wav`（`starter-kit/sfx/don_impact.wav`）：衝撃フック・結論ドン音（CC0合成WAV）
- `shakin_reveal.wav`（`starter-kit/sfx/shakin_reveal.wav`）：商品登場・仕上がりキラキラ音（CC0合成WAV）
- `cta_chime.wav`（`starter-kit/sfx/cta_chime.wav`）：終盤リンク案内チャイム音（CC0合成WAV）

### 2-4. 汎用背景クリップ（1080x1920 30fps bt709・`02_動画素材共通/汎用背景クリップ/`）
- `studio_clean_light_9x16.mp4`（`starter-kit/broll/studio_clean_light_9x16.mp4`）：クリーンライト背景見本クリップ（1080x1920 30fps 3秒・仕上げ器テスト＆背景用）
- `studio_warm_morning_9x16.mp4`（`starter-kit/broll/studio_warm_morning_9x16.mp4`）：朝の自然光風背景見本クリップ（1080x1920 30fps 3秒・仕上げ器テスト＆背景用）
