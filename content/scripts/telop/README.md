# 縦型テロップ スタイルパック

TikTok Shop の縦動画（1080×1920）向けに、バラエティ番組風の日本語テロップを透過 PNG で書き出すスタイル集です。動画ごとに1スタイルを選び、ナレーションの区切りごとに同じスタイルで切り替えます。

## 構成

- `base/` … レンダラー `telop.py` と基本32スタイル（`styles.json`）
- `extra/` … 追加27スタイル、お気に入り `kyouchou_yellow`（強調_黄オレンジ）を含む選定用 `pick_style.py`、`registry.json`、プレビュー `preview_grid_send.jpg`
- `extra/font_licenses/` … 追加スタイルで使う OFL 1.1 / Apache 2.0 のライセンス本文
- `extra/tools/` … `styles.json` の再生成とプレビュー画像の作り直し
- `fetch_fonts.py` … 必要な TTF を公式 google/fonts から取得する
- `fonts/` … 取得先（gitignore。コミットしない）

スタイルの全文一覧と ffmpeg の重ね方は `base/README.md` と `extra/README.md` にあります。

## フォントを同梱しない理由

必要な面は静的な日本語ファミリーだけで約50MB、基本32種が参照する ExtraBold・DotGothic16・BIZ UDP明朝 Bold と Noto Sans/Serif JP の可変フォントを足すと約80MBです。このリポジトリは Git LFS を使っておらず、`content/` は GitHub Pages にそのまま載ります。バイナリをベンダーすると、クローンも Pages の成果物も毎回その分重くなります。各ファイルは GitHub の 100MB 制限より小さいので LFS 必須ではありませんが、置き場所の慣習に合わせて取得スクリプトにしています。

Cherry Bomb One は追加スタイルから未使用（常用漢字が足りない）なので、フォントもライセンス文も入れていません。

基本32種のうち、もとの定義が Noto Sans CJK Bold / Noto Serif CJK Bold だったものは、google/fonts にある日本語サブセットの可変フォント `NotoSansJP[wght].ttf` と `NotoSerifJP[wght].ttf` を太さ 700（Bold）で描きます。`telop.py` が `font_weight` を見て軸を設定します。

## 使い方

```bash
python3 -m pip install -r content/scripts/telop/requirements.txt
python3 content/scripts/telop/fetch_fonts.py

python3 content/scripts/telop/base/telop.py --list
python3 content/scripts/telop/base/telop.py --style kyouchou_yellow --text 'まさかの展開！' --out telop.png

python3 content/scripts/telop/extra/pick_style.py --seed 42
python3 content/scripts/telop/extra/pick_style.py --list
```

```python
import sys
from pathlib import Path

pack = Path("content/scripts/telop")
sys.path.insert(0, str(pack / "extra"))
sys.path.insert(0, str(pack / "base"))
import telop, pick_style

st = pick_style.pick(seed=42)  # 同じ seed なら同じスタイル。省略すると動画ごとにランダム
img = telop.render(st, "黄色いカバンの\nマークから買えるよ", size=101, max_width=932)
img.save("telop.png")
```

縦動画での置き位置は編集ルールどおり、高さ30〜47%の帯（y560〜1000）、中央 y=800、最大幅 約932px、強調サイズ 101px です。座布団スタイル（`zabuton_kuro` / `zabuton_pastel`）は行を分けず、改行入りの文字列を1回で描いてください。

numpy と scipy があるとフチの継ぎ目処理が有効になります。無い場合は Pillow の縁取りにフォールバックします。
