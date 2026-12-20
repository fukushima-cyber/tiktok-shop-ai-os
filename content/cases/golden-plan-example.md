# 良い指示文と悪い指示文の比較・実例集

> **このページの目的**：初めて動画を作るときに起きがちな「説明書のようなセリフ＋あいまいな映像指示」の失敗例と、このツールが自動で作る「商品の実物写真をもとにした自然な台本・映像指示」の違いを実例で見比べられます。

---

## 1. うまくいかない例と、良い指示文の比較

### 悪い例（よくある失敗パターン）
```text
8K hyper-realistic TikTok UGC video of @image1 serum. Fast 1.5s cuts showing bottle spin, dropping serum, glowing skin, Japanese subtitles on screen. Dialogue at the end: "このとろみちょっと見て。整肌成分7種類、8つのフリー処方なのも嬉しいの。ニキビが治るカームセブン！"
```
- **実際に起きる6つの問題**：
  1. **セリフが宣伝パンフレットの棒読みになる**：「ちょっと見て」という弱い出だしや、「整肌成分7種類・8つのフリー処方」「〜なのも嬉しいの。」といった説明文では、すぐ次にスクロールされてしまいます。
  2. **薬機法に触れる表現が入る**：「ニキビが治る」のような効果の断定は規約違反になります。
  3. **小文字の `@image1` で別物の容器になる**：先頭を大文字の `@Image1` にしないと実物写真が無視され、架空のボトルが作られます。
  4. **容器と合わない動きが出る**：丸い缶に入った練り香水なのに、スプレーを吹きかける映像が出てしまうなどの食い違いが起きます。
  5. **容器を回す指示でラベル文字が崩れる**：`bottle spin`（ボトルを回す動き）を入れると、印字された商品名が歪んで読めなくなります。
  6. **セリフのタイミングがずれ、勝手な音楽や文字化け字幕が入る**：セリフを最後にまとめて書くと映像と口の動きが合わず、指定していないBGMや崩れた日本語字幕が入ります。

---

### 良い例（このツールが出力する指示文）

#### 商品の特徴と口コミから整理された台本（カームセブンの例）
- **買う前の迷い**：表面がペタついて、乾くまでファンデーションに進めなかった以前のとろみ美容液
- **動画で見せる場面**：忙しい朝の洗面台で、濃そうな液なのに伸ばした瞬間すっと落ち着き、すぐ下地へ進める場面
- **前半（0〜6秒）**：「朝のメイク前に美容液が乾くのを待ってると、もう家を出る時間になっちゃうよね。」
- **中盤（6〜12秒）**：「カームセブンはとろっとしてるのに、なじんだらすぐ下地に進める。」
- **後半（12〜18秒）**：「朝のベタつきが嫌で美容液を飛ばしてる人は、左下から見てみて。」

#### `Muse Image 2` 用の画像指示文（縦長 9:16・商品の実物写真 `@Image1` のみ添付）
```text
Vertical 9:16 candid iPhone 16 Pro UGC product photograph featuring a clean Japanese woman's hand lifting the glass dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched, occupying 44% of the upper-center safe zone) beside its box on a pale stone washbasin, strictly face-less Japanese creator POV where only clean natural hands and wrists enter the frame. Exact printed brand mark "KINUI カームセブン" locked to @Image1. Physical details show glistening serum coating the glass pipette tip with a defined liquid meniscus, real contact shadows beneath the bottle base, and natural glass refraction. Grounded in a lived-in minimalist Japanese washroom softly out of focus at f/2.0, leaving deliberate uncluttered surface space across the lower 35% for TikTok Shop UI. Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment, subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.
```

#### `Muse Video 2` 用の動画指示文（中盤 6〜12秒・実物写真 `@Image1` と基準画像 `@Image2` を添付）
```text
Vertical 9:16 UGC product video referencing @Image1 (the exact カームセブン package, keeping its container geometry, lid/cap, color, and front label untouched across every cut) and @Image2 (KF2_proof_peak lighting and scene layout anchor). Strictly face-less japanese creator pov where only clean natural hands and wrists enter the frame. Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment.

Shot 1 (0.0–2.0s): Extreme 85mm macro close-up, one index fingertip glides in a single smooth straight stroke across the drop, melting the dense texture into a sheer watery film, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "カームセブンは".
Shot 2 (2.0–4.0s): Hard cut to medium-tight 50mm hand view, the hydrated hand tilts gently toward side window daylight, revealing a fresh dewy sheen with zero residue, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "とろっとしてるのに、".
Shot 3 (4.0–6.0s): Hard cut to 85mm macro static close-up, one clean fingertip taps the hydrated skin surface once and lifts cleanly away with zero sticky stringing, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "なじんだらすぐ下地に進める。".

Audio: soft silky wet serum glide on skin, subtle natural skin movement, light clean finger tap, crisp close-mic Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.
```
- **うまくいく理由**：
  1. 大文字の `@Image1` で実物写真の形とラベル文字を固定し、商品の位置を画面の上寄り中央（下の購入リンクと重ならない位置）に収めている。
  2. カットを切り替えるたびに「引き」と「手元のアップ」の差をつけ、場面がぐにゃっと変形するのを防いでいる。
  3. セリフをカットごとに自然な区切りで割り振り、6秒の中に無理なく収まる長さで秒数を配分している。
  4. 「BGMなし・画面内の文字入れなし」を明記し、勝手な音楽や文字化けを防いでいる。

---

## 2. 容器の形に合わせた動きの自動切り替え（練り香水の例）

たとえば丸い缶に入った練り香水「センスウェア ホワイトムスク」を選んだ場合は、容器の種類に合わせて映像の動きが自動で切り替わります。スプレーを吹きかけるような間違った映像や、ルール上使えない価格・誇張表現を自動で防ぎ、「黒い丸缶のふたを開ける → 指先でバームをすくう → 手首になじませる → 近くにいるときだけふわっと香る体験を話す」という自然な構成がすぐに出力されます。
