# `Muse Image 2` × `Muse Video 2` 実測対照ペア＆学習進化プロンプト実例集（OS v6.1）

> **目的**：推測で書いた失敗プロンプトと、実測8原則（`R01〜R08`）＋制作後フィードバック学習で進化したプロンプトの対照実例です。

---

## 1. Bad vs Good 対照ペア（なぜ普通のプロンプトだと失敗するか）

### ❌ Bad（推測で書いた典型的な失敗プロンプト）
```text
8K hyper-realistic TikTok UGC video of @image1 serum. Fast 1.5s cuts showing bottle spin, dropping serum, rubbing hands, glowing skin, Japanese subtitles on screen. Dialogue at the end: "朝のメイク前に塗ってもベタつかずニキビが治るカームセブン！"
```
- **実際に起きる5つの失敗**：
  1. `@image1` が小文字のため参照が無視され、**架空の別ボトル** になる（`R02` 違反）。
  2. `8K hyper-realistic` で肌と液体に **プラスチックのようなCGテカリ** が出る。
  3. ボトルを回転（`bottle spin`）させた瞬間にラベル印字が溶けて文字化けする。
  4. セリフを末尾にまとめているためどのカットで何を喋るかズレ、さらに **勝手なBGM** と **文字化けした謎の漢字字幕** がピクセルに焼き込まれる（`R06` 違反）。
  5. `ニキビが治る` で薬機法違反。

---

### ✅ Good（Generation #1：実測8原則 R01〜R08 でコンパイルした初期プロンプト）

#### `Muse Image 2` キーフレーム `KF1_hook_anchor`（`9:16` / `2k` / 公式5-Beat単一段落）
```text
Vertical 9:16 candid iPhone 16 Pro UGC product photograph featuring a clean Japanese woman's hand lifting the glass dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched, occupying 44% of the upper-center safe zone) beside its open box on a pale travertine washbasin, strictly face-less Japanese creator POV where only clean natural hands and wrists enter the frame. Exact printed brand mark "KINUI カームセブン" locked to @Image1. Physical details show thick glistening serum coating the glass pipette tip with a defined liquid meniscus, real contact shadows beneath the bottle base, and natural glass refraction. Grounded in a lived-in minimalist Japanese washroom background softly out of focus at f/2.0, leaving deliberate uncluttered surface space across the lower 35% for TikTok Shop UI. Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment, subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.
```

#### `Muse Video 2` `CLIP2_PROOF_6S`（`9:16` / `720p` / `reference_images: [@Image1, @Image2 (KF2_proof_peak)]`）
```text
Vertical 9:16 UGC product video referencing @Image1 (the exact カームセブン package, keeping its geometry, cap, color, and front label untouched across every cut) and @Image2 (KF2_proof_peak lighting and scene layout anchor). Strictly face-less japanese creator pov where only clean natural hands and wrists enter the frame. Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment.

Shot 1 (0.0–2.0s): Extreme 85mm macro close-up, one index fingertip glides in a single smooth straight stroke across the drop, melting the opaque texture into a sheer watery film, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "乳液みたいに真っ白で濃厚なのに".
Shot 2 (2.0–4.0s): Hard cut to medium-tight 50mm hand view, the hydrated hand tilts gently toward side window daylight, revealing a fresh dewy sheen with zero white residue, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "広げると水みたいにほどけるし、".
Shot 3 (4.0–6.0s): Hard cut to 85mm macro static close-up, one clean fingertip taps the hydrated skin surface once and lifts cleanly away with zero sticky stringing, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "ツヤが出るのにペタつかずすぐ化粧できるの。".

Audio: soft silky wet serum glide on skin, subtle natural skin movement, light clean finger tap, crisp close-mic Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.
```

---

## 2. Generation #1 → #2 への学習進化実例（制作後フィードバック反映後）

1回目の生成後に **「ラベルが少し斜めで甘くなった」「最後の語尾がギリギリだった」** と学習記録（`muse_studio.py learn` または Webスタジオの1クリック学習）を入れると、**Generation #2** では自動的に以下が書き換わります：
- セリフ文字数が `8.6字/秒 → 7.5字/秒` 上限へ自動圧縮され、末尾に `Finish spoken Japanese dialogue 0.6 seconds before the end of the clip, leaving a clean 0.6-second natural room-tone breath at the tail so the final syllable never clips.` が自動注入される。
- ボトルショットすべてに `Keep @Image1 upright and facing the lens squarely (under 12 degrees rotation); use a gentle camera push-in instead of rotating or spinning the bottle in hand so the label typography stays locked.` が自動注入され、2回目以降の文字崩れが構造的に消える。
