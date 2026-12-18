# `storyboard.json`（v2）ゴールデンサンプル（実測PASS済み・通常期卓上構成）

> **目的**：`shop.py prepare` の後に編集する単一正本 `storyboard.json`（version 2）の完成形です。
> - `inventory_sha256` は `shop.py prepare` が自動発行した値をそのまま保持します（素材変更や制約改変があると `INVENTORY_STALE` / `CONSTRAINT_TAMPERED` で停止）。
> - 各 `segments` には、イベントごとの実際の開始〜終了秒（`event_spans`）を明記します。採用した `shots[].src_sec` が `event_spans` を完了まで含んでいない場合は `ACTION_TRUNCATED` / `NEEDS_SHOOT` で停止するため、実演の途中切断や未表示イベントの偽装を防ぎます。

```json
{
  "version": 2,
  "status": "READY",
  "inventory_sha256": "<shop.py prepare が自動記入した64文字SHA256をそのまま残す>",
  "job": "calm7_v5_non_sale",
  "product": "カームセブン",
  "proof_profile": "skincare_serum",
  "filming_profile": "tabletop",
  "offer": "none",
  "refs": [
    {
      "no": 131,
      "use": ["texture_close", "spread_hand"],
      "excluded_from_ref": ["price_emphasis"]
    },
    {
      "no": 499,
      "use": ["withdraw", "dispense_hand", "spread_hand", "shop_cue"],
      "excluded_from_ref": ["sale_announcement"]
    }
  ],
  "segments": {
    "D.withdraw_dropper": {
      "asset_id": "D_dropper",
      "range_sec": [3.2, 5.4],
      "entities": ["bottle", "dropper", "hand", "serum"],
      "event_spans": {
        "liquid_or_dispense_visible": [3.3, 5.2]
      },
      "protected_sec": [[3.3, 5.2]],
      "verified_by_sheet": true
    },
    "I.milky_to_gloss": {
      "asset_id": "I_apply",
      "range_sec": [6.6, 18.6],
      "entities": ["hand", "serum", "skin"],
      "event_spans": {
        "liquid_or_dispense_visible": [6.6, 9.0],
        "spread_on_skin": [9.0, 13.8],
        "finish_or_gloss_visible": [13.8, 18.4]
      },
      "protected_sec": [[9.0, 13.8]],
      "verified_by_sheet": true
    },
    "G.label_cta": {
      "asset_id": "G_label",
      "range_sec": [5.0, 8.2],
      "entities": ["bottle", "label", "hand"],
      "event_spans": {
        "product_identified": [5.2, 8.0]
      },
      "protected_sec": [],
      "verified_by_sheet": true
    }
  },
  "shots": [
    {
      "id": "s1",
      "segment": "D.withdraw_dropper",
      "src_sec": [3.2, 5.4],
      "zoom": 1.18,
      "pan_y": 0.45
    },
    {
      "id": "s2",
      "segment": "I.milky_to_gloss",
      "src_sec": [6.6, 18.6],
      "zoom": 1.36,
      "pan_y": 0.88
    },
    {
      "id": "s3",
      "segment": "G.label_cta",
      "src_sec": [5.0, 8.2],
      "zoom": 1.05,
      "cta_arrow": true
    }
  ],
  "lines": [
    {
      "at_sec": [0.0, 2.4],
      "say": "これ、乳液に見えない？",
      "telop": "これ\n乳液に見えない？",
      "type": "visual_impression",
      "proof": ["s1", "s2"]
    },
    {
      "at_sec": [2.5, 5.5],
      "say": "実は美容液なんだけど",
      "telop": "実は美容液なんだけど",
      "type": "product_fact",
      "proof": ["product.identity"]
    },
    {
      "at_sec": [5.6, 8.2],
      "say": "指で伸ばすと、ほら",
      "telop": "指で伸ばすと\nほら",
      "type": "visual_observation",
      "proof": ["s2"]
    },
    {
      "at_sec": [8.4, 11.4],
      "say": "白い塊がなじんで",
      "telop": "白い塊がなじんで",
      "type": "visual_observation",
      "proof": ["s2"]
    },
    {
      "at_sec": [11.5, 14.1],
      "say": "手を傾けるとこのツヤ",
      "telop": "手を傾けると\nこのツヤ",
      "type": "visual_observation",
      "proof": ["s2"]
    },
    {
      "at_sec": [14.2, 17.4],
      "say": "カームセブン、カートから見てみて",
      "telop": "カームセブン\nカートから見てみて",
      "type": "cta",
      "proof": ["s3"]
    }
  ]
}
```
