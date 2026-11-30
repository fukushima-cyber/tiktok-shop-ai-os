# テロップ スタイルパック（designer_telop）

バラエティ番組風の日本語テロップを、**透過PNG**として1コマンドで書き出すためのスタイルパックです。
ffmpeg / Python で編集する人向け。全32スタイル。

> 参考：@morisuku_kazi さんのX投稿（https://x.com/morisuku_kazi/status/2114643201701114032 ）にある「バラエティ系テロップ30種」の**カテゴリ分け**（グラデ塗り・二重/三重フチ・外光・ドロップシャドウ・炎・白黒明朝・小コメントなど）を参考にした**オリジナルの再設計**です。元の素材ファイルではありません。

このチェックアウトに base 側の一覧画像（`preview.png`）は含まれていません。追加パックの黒背景グリッドは `../extra/preview_grid_send.jpg` です。

## 中身

| パス | 内容 |
|---|---|
| `telop.py` | レンダラー本体（CLI / Python から import 可） |
| `styles.json` | 全スタイル定義（フォント・サイズ・塗り・フチ・グロー・影・字間） |
| `../fetch_fonts.py` | スタイルが参照する TTF を google/fonts から `../fonts/` へ取得 |
| `../fonts/` | 取得した TTF（gitignore。コミットしない） |

必要なもの：Python3 + Pillow（必須）、numpy + scipy（推奨：フチの継ぎ目・ゴミ取りに使用。無い場合は Pillow の縁取りにフォールバック）。

```bash
python3 -m pip install -r content/scripts/telop/requirements.txt
python3 content/scripts/telop/fetch_fonts.py
```

## 使い方

```bash
# リポジトリのルートで実行

# スタイル一覧
python3 content/scripts/telop/base/telop.py --list

# id で指定
python3 content/scripts/telop/base/telop.py --style kyouchou_yellow --text 'まさかの展開！' --out out.png

# 日本語名・番号でもOK
python3 content/scripts/telop/base/telop.py --style 恐怖_紫 --text 'まさかの\n結末…' --out out.png
python3 content/scripts/telop/base/telop.py --style 11 --text '熱い試合を' --out out.png

# サイズ指定（フチ・影・グローも比例して拡縮）＋最大幅で自動改行（禁則処理あり）
python3 content/scripts/telop/base/telop.py --style narration_box --text 'ここから先は、誰も予想していなかった展開が待っていた。' \
    --size 56 --max-width 1500 --out narr.png
```

| オプション | 説明 |
|---|---|
| `--style/-s` | id・日本語名・番号（1〜32）。部分一致で1つに絞れればそれも可 |
| `--text/-t` | テキスト。`\n` で改行 |
| `--out/-o` | 出力PNG（透過・自動トリミング） |
| `--size` | 文字サイズ px（省略時はスタイルの既定値） |
| `--max-width` | 出力の最大幅 px。超える行は自動で折り返し（行頭の「、。っー」等は前の行にぶら下げ） |
| `--align` | 複数行の揃え `center`(既定) / `left` / `right` |
| `--line-spacing` | 行送り（文字サイズ比、既定 1.18） |
| `--pad` | トリミング後の透明余白 px（既定 12） |
| `--ss` | 内部スーパーサンプリング倍率（既定 2。3 にするとさらに滑らか・少し遅い） |

Python から：

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("content/scripts/telop/base")))
import telop
styles = telop.load_styles()
img = telop.render(telop.find_style(styles, "感動_緑光"), "至福の瞬間", size=110, max_width=1600)
img.save("t.png")   # PIL.Image (RGBA)
```

出力PNGは **余白込みでトリミング済み**。グロー・影も含めて切れないサイズで出るので、そのまま overlay できます。

## ffmpeg で重ねる

### 横動画 1920x1080：下中央、1.0〜4.5秒、0.3秒フェードイン/アウト

```bash
python3 content/scripts/telop/base/telop.py -s kyouchou_yellow -t 'まさかの展開！' --size 110 --max-width 1600 -o telop.png

ffmpeg -i input.mp4 -loop 1 -t 6 -i telop.png -filter_complex \
"[1:v]format=rgba,fade=t=in:st=1.0:d=0.3:alpha=1,fade=t=out:st=4.2:d=0.3:alpha=1[t]; \
 [0:v][t]overlay=x=(W-w)/2:y=H-h-80:enable='between(t,1.0,4.5)':shortest=0[v]" \
-map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy output.mp4
```

- `-loop 1 -t 6`：静止画を6秒の映像ストリームにする（表示終了時刻より長くしておく）
- `fade ... alpha=1`：透明度だけをフェード（色は変えない）
- `enable='between(t,a,b)'`：a〜b秒だけ表示
- 位置：下中央 `x=(W-w)/2:y=H-h-80` ／ 上中央 `y=60` ／ 中央 `y=(H-h)/2`

### 縦動画 1080x1920（ショート/リール）：画面やや下、2〜5秒

```bash
python3 content/scripts/telop/base/telop.py -s nazo_pink -t '謎の\nふたり' --size 100 --max-width 960 -o telop_v.png

ffmpeg -i input_v.mp4 -loop 1 -t 6 -i telop_v.png -filter_complex \
"[1:v]format=rgba,fade=t=in:st=2:d=0.25:alpha=1,fade=t=out:st=4.75:d=0.25:alpha=1[t]; \
 [0:v][t]overlay=x=(W-w)/2:y=H*0.66-h/2:enable='between(t,2,5)'[v]" \
-map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy output_v.mp4
```

### 複数テロップを一気に

```bash
ffmpeg -i input.mp4 -loop 1 -t 20 -i a.png -loop 1 -t 20 -i b.png -filter_complex \
"[0:v][1:v]overlay=(W-w)/2:H-h-80:enable='between(t,1,3.5)'[v1]; \
 [v1][2:v]overlay=(W-w)/2:H-h-80:enable='between(t,4,7)'[v]" \
-map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy out.mp4
```

### ポンッと出る（拡大バウンス）例

```bash
ffmpeg -i input.mp4 -loop 1 -t 6 -i telop.png -filter_complex \
"[1:v]format=rgba,scale=w='iw*clip(0.6+2*(t-1),0.6,1)':h=-1:eval=frame[t]; \
 [0:v][t]overlay=x=(W-w)/2:y=H-h-80:enable='between(t,1,4.5)':eval=frame[v]" \
-map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p out.mp4
```
（scale を毎フレーム評価するので重め。気になる場合はフェードだけで十分です）

## 推奨サイズ

| 用途 | 横 1920x1080 | 縦 1080x1920 |
|---|---|---|
| メイン強調（強調・展開・恐怖など大見出し） | `--size 100〜130` / `--max-width 1600` | `--size 90〜120` / `--max-width 960` |
| 通常テロップ・ツッコミ | `--size 72〜90` | `--size 70〜90` / `--max-width 960` |
| 小コメント（comment_*） | `--size 48〜64` | `--size 50〜64` |
| ナレーション帯（narration_box） | `--size 50〜60` / `--max-width 1500` | `--size 46〜56` / `--max-width 940` |

- 1行は **横で12〜14文字、縦で8〜10文字** くらいまでが読みやすい。それ以上は `--max-width` で2行に。
- 横動画の下テロップは下端から 60〜100px 上。縦動画は SNS のUI（下部のキャプション・右側のボタン）に被らないよう、**下から 300px と右端 140px は避け**、`y = H*0.6〜0.7` か上部 `y = 220〜300` が安全。
- 同じ場面で使うのは 2〜3 スタイルまでにすると「番組っぽく」まとまります（例：メイン=強調_黄オレンジ、ツッコミ=ツッコミ_白黒、補足=コメント_白緑）。

## スタイル一覧

| # | id | 名前 | 使いどころ | フォント | 既定size | サンプル |
|---|---|---|---|---|---|---|
| 01 | `kyouchou_yellow` | 強調_黄オレンジ | 一番言いたいポイント・特集タイトルの強調 | Rounded Mplus 1c Black | 96 | `samples/01_kyouchou_yellow.png` |
| 02 | `tenkai_blue` | 展開_青 | まさかの展開・場面転換・冷静な驚き | Rounded Mplus 1c Black | 96 | `samples/02_tenkai_blue.png` |
| 03 | `kyoufu_purple` | 恐怖_紫 | 恐怖・不穏・心霊系の見出し | Rounded Mplus 1c Black | 96 | `samples/03_kyoufu_purple.png` |
| 04 | `comment_green` | コメント_緑 | 小さめの補足・ワイプ横のひと言 | Rounded Mplus 1c ExtraBold | 56 | `samples/04_comment_green.png` |
| 05 | `teiban_red` | 定番_赤オレンジ | 番組ロゴ風の定番見出し・タイトルコール | Rounded Mplus 1c Black | 96 | `samples/05_teiban_red.png` |
| 06 | `neon_blue` | ネオン_青 | 夜・クール・テック系の演出 | Rounded Mplus 1c Black | 96 | `samples/06_neon_blue.png` |
| 07 | `kekka_purple` | 結果_紫グロー | 結果発表・意味深な間・ミステリアス | Rounded Mplus 1c Black | 96 | `samples/07_kekka_purple.png` |
| 08 | `katsuyaku_orange` | 活躍_白オレンジ | 大活躍・元気・ポジティブな盛り上げ | Rounded Mplus 1c Black | 96 | `samples/08_katsuyaku_orange.png` |
| 09 | `entame_silver` | エンタメ_銀 | 豪華・特番感（金ほど派手にしたくない時） | Rounded Mplus 1c Black | 96 | `samples/09_entame_silver.png` |
| 10 | `nazo_pink` | 謎_ピンク | かわいい・恋愛・謎めいた人物紹介 | Rounded Mplus 1c Black | 96 | `samples/10_nazo_pink.png` |
| 11 | `honoo` | 炎 | 熱い勝負・白熱・闘志 | Rounded Mplus 1c Black | 96 | `samples/11_honoo.png` |
| 12 | `kowai_lavender` | 怖い_薄紫 | じわっと怖い・ゾッとする一言 | Noto Sans CJK JP Bold | 96 | `samples/12_kowai_lavender.png` |
| 13 | `toshidensetsu_navy` | 都市伝説_紺 | 都市伝説・ナレーション見出し・知的な謎 | Rounded Mplus 1c Black | 96 | `samples/13_toshidensetsu_navy.png` |
| 14 | `kaisetsu_yamabuki` | 解説_山吹 | YouTube解説・ポイント提示・数字強調 | Rounded Mplus 1c Black | 96 | `samples/14_kaisetsu_yamabuki.png` |
| 15 | `momo_pink` | 桃色_ふんわり | ほっこり・癒やし・かわいい空気 | Rounded Mplus 1c Black | 96 | `samples/15_momo_pink.png` |
| 16 | `comment_white` | コメント_白緑 | 汎用の小コメント・出演者の発言 | Rounded Mplus 1c ExtraBold | 56 | `samples/16_comment_white.png` |
| 17 | `kandou_green` | 感動_緑光 | 感動・至福・成功の瞬間 | Rounded Mplus 1c Black | 96 | `samples/17_kandou_green.png` |
| 18 | `koukyuu_gold` | 高級_金 | 高級・贅沢・グルメの決め台詞 | Noto Serif CJK JP Bold | 96 | `samples/18_koukyuu_gold.png` |
| 19 | `kiai_white` | 気合_白黒明朝 | 気合・決意・シリアスな一言 | BIZ UDPMincho Bold | 96 | `samples/19_kiai_white.png` |
| 20 | `sawayaka_aqua` | 爽やか_水色 | 爽やか・夏・リフレッシュ | Rounded Mplus 1c Black | 96 | `samples/20_sawayaka_aqua.png` |
| 21 | `manten_yellow` | 満点_黄 | ドーン！と決まる結論・点数・ランキング | Noto Sans CJK JP Bold | 96 | `samples/21_manten_yellow.png` |
| 22 | `zetsubou_purple` | 絶望_紫明朝 | 絶望・ガーン・シリアスな落ち | Noto Serif CJK JP Bold | 96 | `samples/22_zetsubou_purple.png` |
| 23 | `teiban_yellowgreen` | 定番_黄緑 | 定番・安心感・おすすめ紹介 | Rounded Mplus 1c Black | 96 | `samples/23_teiban_yellowgreen.png` |
| 24 | `comment_pink` | コメント_ピンク | 小さめのかわいいツッコミ・心の声 | Rounded Mplus 1c ExtraBold | 56 | `samples/24_comment_pink.png` |
| 25 | `moeagaru` | 燃え上がり_赤橙 | テンション最高潮・激アツ・怒り | Rounded Mplus 1c Black | 96 | `samples/25_moeagaru.png` |
| 26 | `bangumi_cream` | 番組風_クリーム | テレビ番組のサブタイトル・落ち着いた見出し | Rounded Mplus 1c Black | 96 | `samples/26_bangumi_cream.png` |
| 27 | `pop_sky` | ポップ_空色 | ポップ・明るい・子ども向けの楽しさ | Rounded Mplus 1c Black | 96 | `samples/27_pop_sky.png` |
| 28 | `tsukkomi_white` | ツッコミ_白黒 | ツッコミ・ボソッとひと言・汎用字幕 | Noto Sans CJK JP Bold | 72 | `samples/28_tsukkomi_white.png` |
| 29 | `kire_red` | キレ_赤 | 怒り・キレ芸・警告 | Rounded Mplus 1c Black | 96 | `samples/29_kire_red.png` |
| 30 | `nanisore_green` | 何それ_緑丸 | 驚き・ハテナ・ゆるいリアクション | Rounded Mplus 1c Black | 96 | `samples/30_nanisore_green.png` |
| 31 | `game_dot` | ゲーム_ドット | ゲーム実況・レトロ・ステータス表示 | DotGothic16 | 96 | `samples/31_game_dot.png` |
| 32 | `narration_box` | ナレーション_黒帯 | ナレーション・説明文・長めの字幕 | Noto Sans CJK JP Bold | 60 | `samples/32_narration_box.png` |

## styles.json の書式（スタイル追加・調整）

```jsonc
{
  "id": "kyouchou_yellow",          // ASCII の識別子
  "name": "強調_黄オレンジ",          // 日本語名（--style でも指定可）
  "use": "一番言いたいポイント…",     // 使いどころ（1行）
  "sample": "2時間特集！",           // samples/ に使う文言
  "font": "MPLUSRounded1c-Black.ttf",
  "font_index": 0,                  // .ttc の場合のフェイス番号（Noto CJK JP は 0）
  "size": 96,                       // 既定の文字サイズ px（以下の px 値はこの size 基準）
  "letter_spacing": -2,             // 字間 px（マイナスで詰める）
  "fill": {"type": "linear", "stops": [[0, "#FFF46A"], [0.5, "#FFC21A"], [1, "#FF8400"]]},  // 単色なら "#RRGGBB"
  "strokes": [{"color": "#3B1800", "width": 6}, {"color": "#FFFFFF", "width": 10}],      // 外→内。width は各フチの太さ。color にグラデ指定も可
  "glow":   [{"color": "#7A2CFF", "radius": 14, "strength": 1.1}],                      // 外光（複数可）
  "shadow": [{"offset": [0, 5], "blur": 6, "color": "#00000088"}],                      // 影（複数可）。"steps": N で押し出し（立体）影、"spread" で太らせ
  "box": {"color": "#000000B8", "pad": [26, 12], "radius": 10}                           // 任意：背景の帯
}
```

- グラデーションは **各行ごとに上→下**（行の em 枠基準）で掛かるので、2行にしても色の出方が揃います。
- 基本32種の `styles.json` はこのディレクトリのファイルを直接編集します（生成スクリプトは同梱していません）。追加27種は `../extra/tools/build_styles.py` を編集して再生成します。

## 品質まわりの仕組み

- 内部で2倍（`--ss`）で描画 → プリマルチプライドアルファで縮小。フチの外側に黒っぽいにじみが出ません。
- フチは「塗りからの距離」で作る方式（丸ジョイン）。文字と文字の継ぎ目や、フチの重なり部分にスジが出ません。
- 内側フチにできる小さな抜け穴は自動で埋めるので、「想」「像」などの画数が多い字でも外フチ色の点々が残りません。

## 制限・注意

- 縦書きテロップには未対応（横書きのみ）。ルビ・1文字ずつ色を変える装飾・文字ごとの回転/傾きも未対応。
- 書体は google/fonts の無料フォント（Rounded M+ 1c / M PLUS 1p / Noto Sans JP・Noto Serif JP / BIZ UDP明朝 / DotGothic16 など。OFL、Kosugi Maru のみ Apache 2.0）です。TTF は同梱せず、`python3 content/scripts/telop/fetch_fonts.py` で取得します。テレビでよく使われる極太の有料ゴシック・筆文字は入っていないので、「筆文字」系は明朝体で代用しています。
- `styles.json` の `font` はファイル名です。`telop.py` が `content/scripts/telop/fonts/`（または環境変数 `TELOP_FONT_DIR`）から解決します。Noto Sans CJK Bold / Noto Serif CJK Bold だったスタイルは、日本語サブセットの可変フォントを `font_weight: 700` で描きます。
- 自動改行は1文字単位（単語区切りなし）。きれいに切りたい場合は `\n` で手動改行がおすすめ。禁則文字をぶら下げた行は `--max-width` を少しだけ超えることがあります。
- アニメーション（ポップ・揺れ等）は PNG 自体には入っていません。ffmpeg 側の fade / scale / overlay 式で付けてください。
