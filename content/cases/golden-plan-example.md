# `Muse Image 2` × `Muse Video 2` 実測対照ペア＆案件自動リサーチ実例集（OS v7.4）

> **目的**：ど素人が陥る「カタログ説明台本＋推測プロンプト」の失敗と、OS v7.4 の **案件自動リサーチ（`cases_db.v1.json`）× 実測8原則（`R01〜R08`）× 根拠照合ゲート × 文節比例尺配分 × 学習メモリー** が出力する合格プロンプトの対照実例です。

---

## 1. 台本＆プロンプトの Bad vs Good 対照ペア

### ❌ Bad（素人の手入力＋推測プロンプトで起きる典型的な失敗）
```text
8K hyper-realistic TikTok UGC video of @image1 serum. Fast 1.5s cuts showing bottle spin, dropping serum, glowing skin, Japanese subtitles on screen. Dialogue at the end: "このとろみちょっと見て。整肌成分7種類、8つのフリー処方なのも嬉しいの。ニキビが治るカームセブン！"
```
- **実際に起きる6つの失敗**：
  1. **台本がパンフレット暗唱**：`ちょっと見て`（弱い冒頭）、`整肌成分7種類・8フリー`（カタログ読み上げ）、`〜なのも嬉しいの。`（AI定型説明調）で即スワイプされる。
  2. **薬機法違反**：`ニキビが治る` が混入。
  3. **小文字 `@image1` バグ**：参照が無視され架空の別ボトルに変形する（`R02` 違反）。
  4. **容器の不一致リスク**：丸缶の練り香水（センスウェア等）でも汎用テンプレのままスプレー噴射映像を出してしまう。
  5. **`bottle spin` で印字崩壊**：ボトルを回した瞬間にラベル文字が溶ける。
  6. **末尾一括セリフ＆BGM暴走**：カットと発話がズレ、勝手なBGMと文字化け字幕が焼き込まれる（`R06` 違反）。

---

### ✅ Good（案件DB自動リサーチ × 実測8原則 R01〜R08 コンパイル出力：18/18 PASS）

#### 自動リサーチで案件DBから選ばれたエピソード（`calm7` / `skeptic_flip`）
- **比較需要**：表面がペタついて乾くまでファンデが塗れない前のとろみ美容液との比較
- **切り取る1場面**：バタバタする朝の洗面台。濃そうな液なのに伸ばした瞬間すっと落ち着き、そのまま下地へ進める体験
- **Clip 1（0–6s）**：「正直、とろみがある美容液って朝は使えないと思ってた。前のは表面がペタついて乾くまでファンデ塗れなかったんだよね。」
- **Clip 2（6–12s）**：「でもこれ、こんなに濃そうなのに伸ばした瞬間すっと落ち着く。塗ったすぐあとにそのまま下地へ進める。」
- **Clip 3（12–18s）**：「最近ずっと朝こればっかり使ってる、キヌユイのカームセブン。朝のベタつきが嫌な人は左下から見てみて。」

#### `Muse Image 2` キーフレーム `KF1_hook_anchor`（`9:16` / `2k` / 公式5-Beat単一段落）
```text
Vertical 9:16 candid iPhone 16 Pro UGC product photograph featuring a clean Japanese woman's hand lifting the glass dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched, occupying 44% of the upper-center safe zone) beside its box on a pale stone washbasin, strictly face-less Japanese creator POV where only clean natural hands and wrists enter the frame. Exact printed brand mark "KINUI カームセブン" locked to @Image1. Physical details show glistening serum coating the glass pipette tip with a defined liquid meniscus, real contact shadows beneath the bottle base, and natural glass refraction. Grounded in a lived-in minimalist Japanese washroom softly out of focus at f/2.0, leaving deliberate uncluttered surface space across the lower 35% for TikTok Shop UI. Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment, subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.
```

#### `Muse Video 2` `CLIP2_PROOF_6S`（`9:16` / `720p` / `reference_images: [@Image1, @Image2 (KF2_proof_peak)]`）
```text
Vertical 9:16 UGC product video referencing @Image1 (the exact カームセブン package, keeping its container geometry, lid/cap, color, and front label untouched across every cut) and @Image2 (KF2_proof_peak lighting and scene layout anchor). Strictly face-less japanese creator pov where only clean natural hands and wrists enter the frame. Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment.

Shot 1 (0.0–2.0s): Extreme 85mm macro close-up, one index fingertip glides in a single smooth straight stroke across the drop, melting the dense texture into a sheer watery film, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "でもこれ、".
Shot 2 (2.0–4.0s): Hard cut to medium-tight 50mm hand view, the hydrated hand tilts gently toward side window daylight, revealing a fresh dewy sheen with zero residue, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "こんなに濃そうなのに伸ばした瞬間すっと落ち着く。".
Shot 3 (4.0–6.0s): Hard cut to 85mm macro static close-up, one clean fingertip taps the hydrated skin surface once and lifts cleanly away with zero sticky stringing, accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying: "塗ったすぐあとにそのまま下地へ進める。".

Audio: soft silky wet serum glide on skin, subtle natural skin movement, light clean finger tap, crisp close-mic Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.
```

---

## 2. 容器メカニック自動切替の実例（`senseware_whitemusk`：丸缶バーム `jar_balm_tin`）

練り香水「センスウェア ホワイトムスク」を案件DBから選んだ場合、`container_mechanics: "jar_balm_tin"` が自動適用されるため、**スプレー噴射（`spray` / `mist`）や価格・モテ表現が機械監査で完全遮断** され、「黒い平たい丸缶のふたを開ける → 指先でバームをすくう → 手首になじませる → 近くにいるときだけふわっと香る口語セリフ」が1クリックで出力されます。
