# `Muse Image 2` × `Muse Video 2` ゴールデンプロンプト実例集（OS v6.0）

> **目的**：`@Image1`（商品実写1〜2枚）をアンカーにして、`Muse Image 2`（9:16・2Kキーフレーム）→ `Muse Video 2`（9:16・720p・マルチショット＋ネイティブ音声/Foley同期）でプロ品質のTikTok Shop動画を生成する完成プロンプト見本です。
> - **丸写し禁止**：同じ商材でも毎回6つの訴求アングル（`gap_surprise` / `morning_pain` / `skeptic_flip` / `stop_regret` / `time_saving_hack` / `sale_urgency`）を切り替え、新しい場面と口語セリフを生成してください。

---

## 実例1：美容・スキンケア（KINUI カームセブン｜アングル：`skeptic_flip` 買う前の不安裏返し型）
- **参照勝ちDB構造**：`No.499 @sana_bihada`（スポイト引き抜き→滴下→塗り広げ→ツヤ→左下誘導）、`No.131 @mayomayo5515`（見た目質感ギャップ→肌なじみ）
- **入力リファレンス**：`@Image1`＝カームセブンのフロスト瓶正面写真、`@Image2`＝白い美容液テクスチャ写真

### STEP 1：`Muse Image 2` キーフレーム3枚（`aspect_ratio: "9:16"`, `resolution: "2k"`）
- **`KF1_hook_anchor`**：
  ```text
  Vertical 9:16 editorial UGC still photograph. The exact frosted serum bottle from @Image1 resting on a clean sunlit Japanese washbasin counter beside its green open box; a manicured feminine hand twists open the white cap and lifts the glass dropper so the milky-white serum glistens at the tip. Exact brand typography "KINUI Calm-7 Soothing Serum" preserved from @Image1. Clean neutral morning daylight entering from a side window in a minimalist Japanese apartment, realistic contact shadows, shallow depth of field. Face-less Japanese creator POV aesthetic. No floating text overlays, no watermarks.
  ```
- **`KF2_proof_peak`**：
  ```text
  Vertical 9:16 macro commercial-UGC still photograph. Macro close-up of the back of a healthy Japanese woman's hand under soft side window daylight, a plump milky-white drop of serum matching @Image2 poised on bare skin with crisp specular highlight and fine skin micro-texture. Face-less Japanese creator POV. No burned-in text, no watermarks.
  ```
- **`KF3_hero_cta`**：
  ```text
  Vertical 9:16 hero product still photograph. Hero two-shot of the exact frosted glass bottle and green package from @Image1 held cleanly in a Japanese woman's hand at chest level in a bright sunlit washroom, sharp legible label geometry locked to @Image1, clean uncluttered lower-left quadrant reserved for TikTok Shop cart card. No text overlays.
  ```

### STEP 2：`Muse Video 2` マルチショット動画3本（各6秒×3カット＝計18秒・9カット / `9:16` / `720p`）
- **`CLIP1_HOOK_6S`（`first_frame: KF1_hook_anchor`, `duration: 6`）**：
  ```text
  [Identity & Asset Lock]: Start from KF1_hook_anchor and strictly preserve the exact frosted bottle, dropper, and label from @Image1. Face-less Japanese creator POV: only clean natural hands enter the frame. Camera: iPhone 16 Pro vertical 9:16 UGC framing + 85mm macro f/2.8 close-ups. Lighting: Clean morning window daylight on travertine vanity.

  [Multi-Shot Breakdown (6s, 9:16, 3 brisk cuts)]:
  - Shot 1 (0.0–1.8s): Tight vertical close-up of @Image1 on the sunlit vanity; fingers briskly twist the cap and pull the glass dropper upward, revealing thick milky-white serum coating the pipette.
  - Shot 2 (1.8–4.0s): Hard cut to macro angle as the pipette releases one plump milky-white drop onto the back of a clean hand.
  - Shot 3 (4.0–6.0s): Subtle push-in as the hand tilts slightly, showing the rich乳液-like viscosity of the white drop before spreading.

  [Dialogue & Audio]: Conversational, brisk 1.25x-tempo Japanese female creator voiceover, zero dead pauses: "正直これ買う前は、朝のメイク前に塗ったら重くてヨレるんじゃないかって半信半疑だったの。でも試してイメージがひっくり返った。"
  Audio: Crisp glass cap twist, subtle liquid pipette drop sound, natural quiet morning room tone. No burned-in subtitles, no floating text overlays, no watermarks.
  ```
- **`CLIP2_PROOF_6S`（`first_frame: KF2_proof_peak`, `duration: 6`）**：
  ```text
  [Identity & Asset Lock]: Start from KF2_proof_peak anchored to @Image1 and @Image2. Face-less Japanese creator hand macro. Camera: 85mm macro f/2.8 under side window daylight.

  [Multi-Shot Breakdown (6s, 9:16, 3 brisk cuts)]:
  - Shot 1 (0.0–2.2s): Macro close-up as index and middle fingers glide smoothly across the milky-white drop in one fluid sweep, melting the opaque drop into a sheer watery veil.
  - Shot 2 (2.2–4.2s): Hard cut to a slightly wider hand angle tilting toward the window light, revealing a fresh hydrated dewy glow with zero white residue.
  - Shot 3 (4.2–6.0s): Crisp close-up of fingertips lightly tapping the hydrated skin surface and lifting cleanly away with zero sticky stringiness.

  [Dialogue & Audio]: Brisk 1.25x-tempo Japanese female creator voiceover: "出した瞬間は乳液みたいに真っ白なのに、広げるとスッと水みたいにほどけて、しっとりツヤが出るのに表面がペタつかずすぐ化粧できるの。"
  Audio: Soft silky skin glide sound, light clean finger tap, natural room acoustics. No burned-in subtitles, no floating text overlays, no watermarks.
  ```
- **`CLIP3_CTA_6S`（`first_frame: KF3_hero_cta`, `duration: 6`）**：
  ```text
  [Identity & Asset Lock]: Start from KF3_hero_cta strictly preserving the exact bottle and box geometry and typography from @Image1.

  [Multi-Shot Breakdown (6s, 9:16, 3 brisk cuts)]:
  - Shot 1 (0.0–2.0s): Medium close-up picking up @Image1 cleanly from the sunlit vanity shelf, showing the hygienic glass dropper.
  - Shot 2 (2.0–4.0s): Hard cut to macro rack-focus across the front label of @Image1 ("Calm-7 Soothing Serum / KINUI") catching natural daylight.
  - Shot 3 (4.0–6.0s): Steady hero two-shot holding @Image1 and its box cleanly while the other hand gestures subtly toward the bottom-left shopping cart area.

  [Dialogue & Audio]: Brisk 1.25x-tempo Japanese female creator voiceover: "無香料でシカやナイアシンアミド入りなのも毎日手に取りやすい。気になってた人はキヌユイのカームセブン、左下のカートから見てみて。"
  Audio: Gentle glass bottle pick-up click, warm conversational room tone. No burned-in subtitles, no floating text overlays, no watermarks.
  ```

---

## 実例2：DB外の他ジャンル（黒豚大粒冷凍餃子｜`food_cooking` × `time_saving_hack`）
- **入力リファレンス**：`@Image1`＝餃子パッケージ袋の実写、`@Image2`＝焼き目・断面の写真（任意）
- **`CLIP1_HOOK_6S`（抜粋）**：
  `Shot 1 (0.0–1.8s)` 箸で持ち上げたパリパリ羽根つき餃子から湯気が立つ接写 → `Shot 2 (1.8–3.8s)` `@Image1` のチャック袋から水なし油なしでフライパンへ並べる手元 → `Shot 3 (3.8–6.0s)` フタを開けた瞬間に白い湯気が一気に広がるシズル音（`Audio: Lively pan sizzle, lid lift steam whoosh`）＋早口セリフ `"仕事帰りに冷凍餃子を焼いて皮が破れるの、もう終わりにしない？これ水なし油なしで並べるだけで一気にラクになる。"`
- **`CLIP2_PROOF_6S`（抜粋）**：
  `Shot 1 (0.0–2.2s)` 箸でパリッと割った瞬間、国産黒豚の肉汁があふれる65mmマクロ断面（`Audio: Crisp crunch as chopsticks split the golden crust`）→ `Shot 2–3` 食卓の大皿盛り付け＋早口セリフ `"フタを開けたらパリッパリの羽根つきで、割った瞬間に肉汁がじゅわっとあふれて包丁いらず5分で専門店の味が出せるの。"`
