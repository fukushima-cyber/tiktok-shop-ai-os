# テロップスタイル追加パック

基本32スタイル（`../base/`）の見た目の定義はそのままです。こちらは追加分です。レンダラーは同じ `../base/telop.py` を使います。

お気に入りの **強調_黄オレンジ（kyouchou_yellow）** と、新しい 27 スタイルを合わせた 28 個が、動画ごとにランダムで選べる curated プールです。

## 中身

| パス | 内容 |
|---|---|
| `styles.json` | 新しい 27 スタイルの定義 |
| `registry.json` | お気に入り＋新スタイルの一覧（プール指定、出典メモ付き） |
| `pick_style.py` | ランダム選定ヘルパー（seed 可）。既存の `telop.render()` に渡せる dict を返す |
| `../fonts/` | `fetch_fonts.py` が置く TTF（gitignore。コミットしない） |
| `font_licenses/` | 追加スタイルで使う OFL 1.1 / Apache 2.0 のライセンス本文 |
| `preview_grid_send.jpg` | 黒背景に「あア」と名前を並べた共有用グリッド |
| `tools/build_styles.py` | styles.json / registry.json の再生成 |
| `tools/make_preview.py` | プレビュー画像の再生成（`frame_tymo_clean.jpg` が無い場合、フレーム重ねはスキップ） |

## 使い方（既存パイプライン）

```python
import sys
from pathlib import Path
pack = Path("content/scripts/telop")
sys.path.insert(0, str(pack / "extra"))
sys.path.insert(0, str(pack / "base"))
import telop, pick_style

ST = pick_style.pick()            # 動画ごとにランダム
# ST = pick_style.pick(seed=42)   # 同じ seed なら同じスタイル
# ST = pick_style.get("dela_kiiro")

img = telop.render(ST, "黄色いカバンの\nマークから買えるよ", size=101, max_width=932)
```

CLI（リポジトリのルート）:

```bash
python3 content/scripts/telop/fetch_fonts.py
python3 content/scripts/telop/extra/pick_style.py
python3 content/scripts/telop/extra/pick_style.py --seed 42
python3 content/scripts/telop/extra/pick_style.py --list
python3 content/scripts/telop/extra/pick_style.py --get キャプカット_白黒縁
```

`telops_v7e.py` なら、スタイル指定の行をこう替えるだけで使えます。

```python
# 変更前: ST=telop.find_style(telop.load_styles(),'kyouchou_yellow')
ST = pick_style.pick(seed=None)
```

座布団スタイル（`zabuton_kuro` / `zabuton_pastel`）は、行ごとに別PNGへ分けず、`\\n` 入りのテキストを一度に `telop.render()` してください。帯が1枚になります。

長い行はこれまでどおり、縮小せず改行で収めてください。Dela / Zen Maru / Hachi Maru / 座布団はフチやグローの分だけ幅が広がりやすいです。

既定の置き方は元のルールのままです。サイズ 101px、帯 y560–1000、中央 y800、最大幅 約932px。

## フォントとライセンス

すべて商用利用できるライセンスです。有料フォント（新ゴ Pro、DF極太丸ゴシック、CapCut Pro フォントなど）は使っていません。

| フォント | ファイル | ライセンス |
|---|---|---|
| M PLUS Rounded 1c Black | `../fonts/MPLUSRounded1c-Black.ttf` | SIL OFL 1.1（Copyright 2016 The Rounded M+ Project Authors） |
| M PLUS 1p Black | `../fonts/MPLUS1p-Black.ttf` | SIL OFL 1.1（Copyright 2016 The M+ Project Authors） |
| Dela Gothic One | `../fonts/DelaGothicOne-Regular.ttf` | SIL OFL 1.1 |
| RocknRoll One | `../fonts/RocknRollOne-Regular.ttf` | SIL OFL 1.1 |
| Reggae One | `../fonts/ReggaeOne-Regular.ttf` | SIL OFL 1.1 |
| Yusei Magic | `../fonts/YuseiMagic-Regular.ttf` | SIL OFL 1.1 |
| Zen Maru Gothic Black | `../fonts/ZenMaruGothic-Black.ttf` | SIL OFL 1.1 |
| Mochiy Pop One | `../fonts/MochiyPopOne-Regular.ttf` | SIL OFL 1.1 |
| Hachi Maru Pop | `../fonts/HachiMaruPop-Regular.ttf` | SIL OFL 1.1 |
| Potta One | `../fonts/PottaOne-Regular.ttf` | SIL OFL 1.1 |
| Rampart One | `../fonts/RampartOne-Regular.ttf` | SIL OFL 1.1 |
| Kiwi Maru Medium | `../fonts/KiwiMaru-Medium.ttf` | SIL OFL 1.1 |
| Kaisei Decol Bold | `../fonts/KaiseiDecol-Bold.ttf` | SIL OFL 1.1 |
| Kosugi Maru Regular | `../fonts/KosugiMaru-Regular.ttf` | Apache License 2.0 |

TTF 自体はリポジトリに含まれません。`python3 content/scripts/telop/fetch_fonts.py` が公式 google/fonts から `../fonts/` へ取得し、上流のライセンス文を `../fonts/licenses/` に保存します。このディレクトリの `font_licenses/` は、追加スタイル分のライセンス本文です。

Cherry Bomb One は日常的な漢字（黄・買・自動・巻・愛・用・今 など）が足りないためスタイルに入れていません。フォントもライセンス文も同梱しません。

## 注意

- 基本32種の定義（`../base/styles.json`）は、フォント参照をファイル名にしたことと、Noto CJK Bold を google/fonts の Noto Sans/Serif JP 可変フォント（`font_weight` 700）に替えたこと以外は変えていません。
- スタイルはバラエティ番組風テロップと CapCut でよく見る見た目を参考にしたオリジナルです。参考画像や CapCut の素材そのものは使っていません。
- はち丸_桃色はかわいい反面、長い CTA だと読みにくいことがあります。短いフック向きです。
- ランパート_レモンは極太なので、短い言葉向きです。
