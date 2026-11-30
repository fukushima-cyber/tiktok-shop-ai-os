# 左下の猫矢印（縦動画オーバーレイ）

1080×1920 の縦動画で、最初から最後まで左下に置く猫の矢印 GIF です。ショップボタンの方を指します。8種あり、動画ごとに1つ選びます。

GIF は公開して使う前提で、このディレクトリにそのまま入っています。1本あたり約2.4〜2.9MB、合計約21MBです。このリポジトリは Git LFS を使っておらず、各ファイルは GitHub の 50MB 警告より小さいので、LFS にはしていません。ポインタファイルにすると GitHub Pages から実体を取れなくなるためです。

## 置き方（1080×1920）

キャンバスは全種とも 640×1138、120フレーム、1フレーム 100ms、ループです。拡大しても比率は同じです。

| 項目 | 値 |
|---|---|
| 拡大後のサイズ | 742×1318 |
| 重ね位置 | `x=-244`, `y=845` |
| 見える猫の高さ | 約285px |
| 下端 | y1650 前後 |
| 値段 | かぶせない。値段以外の商品画像には少しかぶせてよい |

左にはみ出す分は `x=-244` で画面外に出します。猫の本体が左下に残り、矢印がショップボタン側を指します。

```bash
ffmpeg -i input.mp4 -stream_loop -1 -i cat.gif -filter_complex \
"[1:v]scale=742:1318:flags=lanczos[cat];[0:v][cat]overlay=-244:845:shortest=1[v]" \
-map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy output.mp4
```

## 選び方

```bash
python3 content/scripts/cat_arrow/pick_cat.py
python3 content/scripts/cat_arrow/pick_cat.py --seed 02
python3 content/scripts/cat_arrow/pick_cat.py --id silver
python3 content/scripts/cat_arrow/pick_cat.py --list
python3 content/scripts/cat_arrow/pick_cat.py --seed 02 --json
```

`--seed` は文字列のまま使うので、`02` と `2` は別の結果になります。同じ動画 id なら同じ GIF です。

```python
import sys
from pathlib import Path
sys.path.insert(0, "content/scripts/cat_arrow")
import pick_cat

chosen = pick_cat.pick(seed="02")          # 再現
# chosen = pick_cat.pick()                 # 動画ごとにランダム
# chosen = pick_cat.pick(variant_id="silver")
print(chosen["path"])  # .../content/scripts/cat_arrow/0N_*.gif
```

| id | ファイル | 内容 |
|---|---|---|
| `original` | `01_original.gif` | もともとの茶トラ。やわらかく左右に揺れる |
| `silver` | `02_silver.gif` | シルバーのサバトラ風。動きはオリジナルと同じ |
| `cream` | `03_cream.gif` | クリームがかった薄い毛色 |
| `chocolate` | `04_chocolate.gif` | 少し赤みのあるチョコ／さび色 |
| `bob` | `05_bob.gif` | 大きめに上下へ跳ねる |
| `wiggle` | `06_wiggle.gif` | 左右に首を振るように揺れる |
| `point_right` | `07_point_right.gif` | 黄色の手が右下（ショップボタン側）を指す |
| `hands_tap` | `08_hands_tap.gif` | 黄色の手が左右交互にトントンと下を指す |

## 作り直し

`build_variants.py` は同梱の `01_original.gif` から残り7種を再生成します。OpenCV、NumPy、Pillow、ffmpeg が必要です。通常の編集では実行しません。

```bash
python3 content/scripts/cat_arrow/build_variants.py --source content/scripts/cat_arrow/01_original.gif
```
