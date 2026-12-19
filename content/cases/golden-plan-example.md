# `storyboard.json`（v2 / OS v5.1）ゴールデンサンプル（18カット高速切替・無音0.00秒・実測PASS済）

> **目的**：`shop.py prepare` の後に編集する単一正本 `storyboard.json`（version 2）の完成形です。
> - **重要（丸写し禁止）**：下の台詞文面は「カームセブン×朝メイク前のヨレ不安」の1切り口の見本です。新しい動画や別切り口を作るときは見本の文言を丸写しせず、口コミや実素材の別アングルから新しい場面・言葉で書いてください。
> - **勝ち動画実測のハード基準（`shop.py` が機械強制）**：
>   1. **1.5秒前後の高速実演カット切替**：無関係な外部フリー素材は0枚のまま、実商品・手元動画の待機秒（蓋を開ける前の迷い・塗り終わった後の静止など）をすべてジャンプカットで削り、**1カット表示尺 `0.55〜2.25秒`・中央値 `1.45秒以下`・18〜24秒で `14〜18カット`** の動作ピークをつなぎます（16秒長回し等は `SHOT_TOO_LONG` / `CUT_DENSITY_TOO_LOW` で即停止）。
>   2. **無音ゼロの連続早口ナレーション**：`voice_speed: 1.28〜1.32` で前後の無音を自動トリミングして `0.04秒` 間隔で連続連結するため、`at_sec` を手書きして無音の隙間を作る必要はありません（発話密度 `6.8文字/秒以上`・総文字数 `115字以上`・実測無音 `0.45秒以下` を下回ると `TEMPO_TOO_SLOW` / `SCRIPT_TOO_SPARSE` / `DEAD_AIR_DETECTED` で即停止）。
>   3. **手の動き実況の禁止**：`指で伸ばすと〜` `手を傾けると〜` のような動作説明だけの台本は `PLAY_BY_PLAY_BORING_SCRIPT` / `BUYER_CONTEXT_MISSING` で遮断されます。必ず **「視聴者の悩み場面 → 見た目のギャップ → 肌の上での変化と使用後の快適さ → 商品特性 → 商品名＋左下カート誘導」** で構成します。
>   4. **2色強調ポップ字幕（`telop_chunks`）＆標準効果音7種（`sfx`）**：`{{yellow:...}}` `{{pink:...}}` `{{cyan:...}}` で重要語を色分けし、1文を2チャンクに分けて `1.0〜1.5秒` ごとに字幕を小気味よく切り替えます（`03_tiktok_text.txt` 出力時は色タグが自動除去されます）。

```json
{
  "version": 2,
  "status": "READY",
  "inventory_sha256": "<shop.py prepare が自動記入した64文字SHA256をそのまま残す>",
  "job": "calm7_v51_fast",
  "product": "カームセブン",
  "proof_profile": "skincare_serum",
  "filming_profile": "tabletop",
  "offer": "none",
  "voice_speed": 1.30,
  "font_size": 70,
  "telop_y": 1180,
  "refs": [
    {
      "no": 499,
      "use": ["withdraw", "dispense_hand", "spread_hand", "shop_cue"],
      "excluded_from_ref": ["sale_announcement"]
    },
    {
      "no": 131,
      "use": ["texture_close", "bottle", "spread_hand", "product_cta"],
      "excluded_from_ref": ["price_emphasis"]
    }
  ],
  "segments": {
    "A.table_drop": {
      "asset_id": "A_box",
      "range_sec": [1.4, 2.6],
      "entities": ["box", "bottle"],
      "event_spans": { "product_identified": [1.5, 2.5] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "E.unbox_pull": {
      "asset_id": "E_open",
      "range_sec": [1.6, 3.0],
      "entities": ["box", "bottle", "hand"],
      "event_spans": { "product_identified": [1.7, 2.9] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "D.pull_hook": {
      "asset_id": "D_dropper",
      "range_sec": [3.5, 5.0],
      "entities": ["bottle", "dropper", "hand", "serum"],
      "event_spans": { "liquid_or_dispense_visible": [3.6, 4.9] },
      "protected_sec": [[3.6, 4.9]],
      "verified_by_sheet": true
    },
    "D.white_pipette": {
      "asset_id": "D_dropper",
      "range_sec": [6.2, 7.7],
      "entities": ["bottle", "dropper", "serum", "hand"],
      "event_spans": { "liquid_or_dispense_visible": [6.3, 7.6] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "I.drop_land": {
      "asset_id": "I_apply",
      "range_sec": [2.4, 4.0],
      "entities": ["hand", "dropper", "serum", "skin"],
      "event_spans": { "liquid_or_dispense_visible": [2.5, 3.9] },
      "protected_sec": [[2.5, 3.9]],
      "verified_by_sheet": true
    },
    "I.drop_rich": {
      "asset_id": "I_apply",
      "range_sec": [6.8, 8.2],
      "entities": ["hand", "serum", "skin"],
      "event_spans": { "liquid_or_dispense_visible": [6.9, 8.1] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "I.spread_melt": {
      "asset_id": "I_apply",
      "range_sec": [9.7, 12.0],
      "entities": ["hand", "serum", "skin"],
      "event_spans": { "spread_on_skin": [9.8, 11.9] },
      "protected_sec": [[9.8, 11.9]],
      "verified_by_sheet": true
    },
    "I.spread_clear": {
      "asset_id": "I_apply",
      "range_sec": [14.0, 15.5],
      "entities": ["hand", "skin"],
      "event_spans": { "spread_on_skin": [14.1, 15.4] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "I.gloss_tilt": {
      "asset_id": "I_apply",
      "range_sec": [17.2, 18.8],
      "entities": ["hand", "skin"],
      "event_spans": { "finish_or_gloss_visible": [17.3, 18.7] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "I.tap_nonsticky": {
      "asset_id": "I_apply",
      "range_sec": [21.6, 23.1],
      "entities": ["hand", "skin"],
      "event_spans": { "finish_or_gloss_visible": [21.7, 23.0] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "I.moist_sheen": {
      "asset_id": "I_apply",
      "range_sec": [30.2, 31.7],
      "entities": ["hand", "skin"],
      "event_spans": { "finish_or_gloss_visible": [30.3, 31.6] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "C.bottle_front": {
      "asset_id": "C_bottle",
      "range_sec": [10.6, 12.1],
      "entities": ["bottle", "label", "hand"],
      "event_spans": { "product_identified": [10.7, 12.0] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "C.ingredients_macro": {
      "asset_id": "C_bottle",
      "range_sec": [21.6, 23.0],
      "entities": ["bottle", "label", "hand"],
      "event_spans": { "product_identified": [21.7, 22.9] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "H.overhead_tilt": {
      "asset_id": "H_angle",
      "range_sec": [2.6, 4.0],
      "entities": ["bottle", "box", "hand"],
      "event_spans": { "product_identified": [2.7, 3.9] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "D.clean_pipette": {
      "asset_id": "D_dropper",
      "range_sec": [14.1, 15.8],
      "entities": ["bottle", "dropper", "label", "hand"],
      "event_spans": {
        "liquid_or_dispense_visible": [14.2, 15.7],
        "product_identified": [14.2, 15.7]
      },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "F.thumb_good": {
      "asset_id": "F_rotate",
      "range_sec": [7.3, 8.7],
      "entities": ["bottle", "hand"],
      "event_spans": { "product_identified": [7.4, 8.6] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "G.label_macro": {
      "asset_id": "G_label",
      "range_sec": [8.4, 10.0],
      "entities": ["bottle", "label", "hand"],
      "event_spans": { "product_identified": [8.5, 9.9] },
      "protected_sec": [],
      "verified_by_sheet": true
    },
    "B.hero_cta": {
      "asset_id": "B_cta",
      "range_sec": [4.8, 6.5],
      "entities": ["box", "bottle", "label", "hand"],
      "event_spans": { "product_identified": [4.9, 6.4] },
      "protected_sec": [],
      "verified_by_sheet": true
    }
  },
  "shots": [
    { "id": "s1", "segment": "A.table_drop", "src_sec": [1.4, 2.6], "speed": 1.15, "zoom": 1.12, "sfx": "drum-japanese2" },
    { "id": "s2", "segment": "E.unbox_pull", "src_sec": [1.6, 3.0], "speed": 1.22, "zoom": 1.12, "pan_y": 0.15 },
    { "id": "s3", "segment": "D.pull_hook", "src_sec": [3.5, 5.0], "speed": 1.22, "zoom": 1.18, "pan_y": 0.35 },
    { "id": "s4", "segment": "D.white_pipette", "src_sec": [6.2, 7.7], "speed": 1.22, "zoom": 1.24, "pan_y": 0.42, "sfx": "drum-japanese-kaka1" },
    { "id": "s5", "segment": "I.drop_land", "src_sec": [2.4, 4.0], "speed": 1.25, "zoom": 1.28, "pan_y": 0.55 },
    { "id": "s6", "segment": "I.drop_rich", "src_sec": [6.8, 8.2], "speed": 1.22, "zoom": 1.36, "pan_y": 0.72 },
    { "id": "s7", "segment": "I.spread_melt", "src_sec": [9.7, 12.0], "speed": 1.35, "zoom": 1.30, "pan_y": 0.65, "sfx": "whip-gesture1" },
    { "id": "s8", "segment": "I.spread_clear", "src_sec": [14.0, 15.5], "speed": 1.20, "zoom": 1.26, "pan_y": 0.60 },
    { "id": "s9", "segment": "I.gloss_tilt", "src_sec": [17.2, 18.8], "speed": 1.22, "zoom": 1.32, "pan_y": 0.65, "sfx": "kira1" },
    { "id": "s10", "segment": "I.tap_nonsticky", "src_sec": [21.6, 23.1], "speed": 1.20, "zoom": 1.28, "pan_y": 0.62 },
    { "id": "s11", "segment": "I.moist_sheen", "src_sec": [30.2, 31.7], "speed": 1.20, "zoom": 1.28, "pan_y": 0.70 },
    { "id": "s12", "segment": "C.bottle_front", "src_sec": [10.6, 12.1], "speed": 1.22, "zoom": 1.16, "pan_y": 0.10, "sfx": "hyoushigi1" },
    { "id": "s13", "segment": "C.ingredients_macro", "src_sec": [21.6, 23.0], "speed": 1.20, "zoom": 1.08, "pan_y": 0.12 },
    { "id": "s14", "segment": "H.overhead_tilt", "src_sec": [2.6, 4.0], "speed": 1.20, "zoom": 1.14, "pan_y": 0.05 },
    { "id": "s15", "segment": "D.clean_pipette", "src_sec": [14.1, 15.8], "speed": 1.20, "zoom": 1.20, "pan_y": 0.10 },
    { "id": "s16", "segment": "F.thumb_good", "src_sec": [7.3, 8.7], "speed": 1.15, "zoom": 1.12, "pan_y": 0.15 },
    { "id": "s17", "segment": "G.label_macro", "src_sec": [8.4, 10.0], "speed": 1.20, "zoom": 1.10, "pan_y": 0.15, "sfx": "punch-swing1", "cta_arrow": true },
    { "id": "s18", "segment": "B.hero_cta", "src_sec": [4.8, 6.5], "speed": 1.20, "zoom": 1.06, "pan_y": 0.05, "cta_arrow": true }
  ],
  "lines": [
    {
      "say": "朝のメイク前、とろみ美容液がベタついてヨレたことない？",
      "telop": "朝のメイク前\n{{pink:ベタついて}}ヨレたことない？",
      "telop_chunks": ["朝のメイク前\nとろみ美容液で", "{{pink:ベタついて}}\nヨレたことない？"],
      "type": "viewer_question",
      "proof": ["speaker.declared_experience"]
    },
    {
      "say": "これ出した瞬間は乳液みたいに真っ白で濃厚なんだけど",
      "telop": "出した瞬間は\n{{yellow:乳液みたいに真っ白}}で濃厚",
      "telop_chunks": ["出した瞬間は\n{{yellow:乳液みたいに真っ白}}で", "かなり濃厚なんだけど"],
      "type": "visual_impression",
      "proof": ["s3", "s4", "s5", "s6"]
    },
    {
      "say": "肌に広げるとスッと水みたいにほどけて白残りしないの",
      "telop": "肌に広げると\n{{cyan:水みたいにほどけて}}白残りなし",
      "telop_chunks": ["肌に広げると\n{{cyan:水みたいにほどけて}}", "白残りしないの"],
      "type": "visual_observation",
      "proof": ["s6", "s7", "s8"]
    },
    {
      "say": "しっとりツヤが出るのに表面がペタつかないから朝すぐ化粧できるし",
      "telop": "しっとり{{yellow:ツヤが出る}}のに\nペタつかず{{yellow:すぐ化粧できる}}",
      "telop_chunks": ["しっとり{{yellow:ツヤが出る}}のに", "ペタつかず\n{{yellow:すぐ化粧できる}}し"],
      "type": "speaker_experience",
      "proof": ["s9", "s10", "s11", "speaker.declared_experience"]
    },
    {
      "say": "無香料で使いやすくてシカやナイアシンアミド配合なのも心強い",
      "telop": "{{cyan:無香料}}で使いやすくて\nCICA・{{yellow:ナイアシンアミド}}配合",
      "telop_chunks": ["{{cyan:無香料}}で使いやすくて", "CICAや\n{{yellow:ナイアシンアミド}}配合"],
      "type": "product_fact",
      "proof": ["s12", "s13", "s14", "product.confirmed_spec"]
    },
    {
      "say": "スポイトで清潔に出せてゆらぎやすい時期の毎日ケアにちょうどいい",
      "telop": "スポイトで清潔に出せて\nゆらぎ時期の{{yellow:毎日ケア}}に最適",
      "telop_chunks": ["スポイトで清潔に出せて", "ゆらぎやすい時期の\n{{yellow:毎日ケア}}にちょうどいい"],
      "type": "speaker_experience",
      "proof": ["s15", "s16", "speaker.declared_experience"]
    },
    {
      "say": "キヌユイのカームセブン、左下のカートからチェックしてみて",
      "telop": "KINUIの{{yellow:カームセブン}}\n{{pink:左下のカート}}から見てみて",
      "telop_chunks": ["KINUIの\n{{yellow:カームセブン}}", "{{pink:左下のカート}}から\nチェックしてみて"],
      "type": "cta",
      "proof": ["s17", "s18"]
    }
  ]
}
```
