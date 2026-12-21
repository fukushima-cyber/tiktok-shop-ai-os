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
- **後半（12〜18秒）**：「朝のベタつきが嫌で美容液を飛ばしてる人は、左下から値段を見てみて。」

#### セリフに合わせて決まる各カットの役割（18秒・9カット）
| 時間 | 1カット目 | 2カット目 | 3カット目 |
|---|---|---|---|
| 0〜6秒 | 困っている場面（乾くのを待つ手元） | 前の悩み | 使い始める |
| 6〜12秒 | 質感を見せる | 言ったことを画で証明（美容液の上にファンデを重ねる） | 証明の結果（声を止めて仕上がりだけ映す） |
| 12〜18秒 | 使ったあとの行動 | 商品のラベル | 左下を指す |

2文目で「なじんだらすぐ下地に進める」と言ったら、次のカットで実際にファンデーションを重ねて見せます。
セリフで言ったことと画面がずれないように、映像は台本の内容から決めています。

#### `Muse Image 2` 用の画像指示文（画像1・冒頭の場面・縦長 9:16・商品の実物写真 `@Image1` のみ添付）
```text
Raw unedited vertical 9:16 mobile camera-roll frame (24mm native wide-angle lens, deep natural room focus with zero artificial portrait blur) featuring chest-height downward first-person mobile view of fingertips hovering just above the back of the hand in the upper-center frame, a liquid foundation bottle waiting unopened beside the exact product from @Image1 on the counter, first-person downward handheld mobile POV filmed one-handed at chest height by the person actually using it, featuring a clean adult Japanese woman's hand with unretouched natural skin micro-grain, subtle knuckle creases, short natural unpolished nails, no rings, and a plain oatmeal-beige knit sleeve cuff at the wrist (strictly neck-down POV, zero face in frame, no other person's hand). Preserve all printed label typography, emblem geometry, and colors exactly as shown in @Image1 without inventing or altering any characters. Exact package appearance: frosted matte dropper bottle and green outer box locked to @Image1. Physical details show natural skin micro-grain, a held-off pause before the next step, and honest mobile auto-exposure. Grounded in a lived-in Japanese apartment washstand with mirror edge, ceramic basin, and toothbrush tumbler recognizably in deep natural focus behind, camera angled slightly downward leaving bare counter space across the lower third of the frame. Natural morning side-window daylight with slight mobile auto-exposure highlight roll-off on the sheer curtain edge, mixed with cool indoor apartment room bounce and honest ungraded color, ungraded smartphone auto-exposure, fine raw mobile sensor grain, zero beauty-filter smoothing, no floating text overlays, no watermarks.
```

#### `Muse Video 2` 用の動画指示文（中盤 6〜12秒・実物写真 `@Image1` と基準画像 `@Image2` を添付）
```text
Raw unedited vertical 9:16 handheld mobile video (24mm native wide-angle lens, deep natural room focus without artificial portrait blur, organic wrist micro-sway and subtle breathing drift) referencing @Image1 (the exact physical product package, keeping its geometry, lid/cap, color, and printed typography untouched across every cut) and @Image2 (the generated 2K keyframe KF2_proof_peak from Step 1 as the identity, room, lighting, and framing anchor). First-person downward handheld mobile POV filmed one-handed at chest height by the person actually using it, featuring a clean adult Japanese woman's hand with unretouched natural skin micro-grain, subtle knuckle creases, short natural unpolished nails, no rings, and a plain oatmeal-beige knit sleeve cuff at the wrist (strictly neck-down POV, zero face in frame, no other person's hand). Identity lock: the same single hand from @Image2 (identical skin tone, nail shape, and sleeve cuff) appears in every shot, including after each hard cut; when both hands are visible they belong to this one person, and no face or other person's hand ever appears. Exact package appearance: frosted matte dropper bottle and green outer box locked to @Image1. Physical material texture: milky-white translucent viscous serum drop matching actual formula appearance. Natural morning side-window daylight with slight mobile auto-exposure highlight roll-off on the sheer curtain edge, mixed with cool indoor apartment room bounce and honest ungraded color.

Shot 1 (0.0–2.7s): Close palm-distance 24mm handheld mobile view with organic finger micro-tremor, starting mid-touch as one index fingertip glides in one relaxed stroke across the milky-white drop, spreading it into a thin sheer layer over real natural skin micro-grain, accompanied by a natural close-mic off-screen Japanese voice (the same young Japanese woman's own soft, calm, mid-pitched voice in every shot, recorded on a close mobile mic in an untreated lived-in room, natural breath intake, unscripted everyday conversational pace with zero announcer polish) saying: "カームセブンはとろっとしてるのに、".
Shot 2 (2.7–5.0s): Hard cut to close palm-distance 24mm handheld mobile view with organic finger micro-tremor, a single dot of liquid foundation placed over the absorbed layer on the back of the hand glides out evenly in one relaxed fingertip stroke without dragging, accompanied by a natural close-mic off-screen Japanese voice (the same young Japanese woman's own soft, calm, mid-pitched voice in every shot, recorded on a close mobile mic in an untreated lived-in room, natural breath intake, unscripted everyday conversational pace with zero announcer polish) saying: "なじんだらすぐ下地に進める。".
Shot 3 (5.0–6.0s): Hard cut to close handheld mobile inspection angle with subtle breathing motion, the hand tilts toward the window light, showing the foundation layer sitting smooth and even (continuous natural handheld micro-sway and tactile contact Foley hold, zero speech).

Audio: soft wet serum glide across bare skin, soft fingertip glide across skin, quiet room air hold, raw close-mic untreated room acoustics, natural Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.
```
- **うまくいく理由**：
  1. 作り物っぽくなる望遠マクロ（`85mm`・`f/2.0`背景ボケ）や三脚固定・直線スライダーを避け、スマホ広角レンズ（`24mm`・生活感のある部屋が奥まで自然に見える深いピント・手持ちの微細な揺れ）を指定している。
  2. 大文字の `@Image1` で実物写真の形とラベル文字を固定し、カメラを少し下向きに構えることで画面下3分の1（購入ボタンの位置）に自然なカウンターの余白を残している。
  3. 0.0秒から動きの途中で始め、カットごとに物理的な接触音（液の伸びる音、指先が肌をすべる音、部屋の静かな空気音）と未加工のスマホマイク音声を合わせ、勝手なBGMや文字化け字幕を止めている。
  4. 2文目で言ったこと（すぐ下地に進める）を、次のカットで美容液の上にファンデーションを重ねる動きで見せ、最後の1秒は声を止めて仕上がりだけを映している。言葉だけで終わらず、画面で確かめられる。
  5. 画像2と画像3を作るときは、出来上がった画像1も `@Image2` として添付し、同じ手元（人物ありの場合は同じ顔・髪型・服）と同じ部屋のまま場面だけを変えている。動画の指示文にも、カットが切り替わった後まで同じ手（人物ありなら同じ人）だけが映り、別の人や別の手は出さないと書き、声も画面の人物に合う同じ声に固定している。3本の動画をつないでも、途中で別人や別の部屋に変わらない。

---

## 2. 容器の形に合わせた動きの自動切り替え（練り香水の例）

たとえば丸い缶に入った練り香水「センスウェア ホワイトムスク」を選んだ場合は、容器の種類に合わせて映像の動きが自動で切り替わります。スプレーを吹きかけるような間違った映像や、ルール上使えない価格・誇張表現を自動で防ぎ、「黒い丸缶のふたを開ける → 指先でバームをすくう → 手首になじませる → 近くにいるときだけふわっと香る体験を話す」という自然な構成がすぐに出力されます。
