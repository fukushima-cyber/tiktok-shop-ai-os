# Skill 03：映像先行の構成台本設計（`storyboard.json` v2）

> **使うタイミング**：`python3 ./scripts/shop.py prepare <素材フォルダ> --product "<商品名>" --profile tabletop --offer none` を実行し、`sheets/*_sheet.jpg` と `matched_db_references` を確認した直後。
> **絶対原則**：**「話の流れを先に書いて、あとから実素材を当てる」のは厳禁** です。必ず **①実素材で完了まで映っている物理実演（`segments` / `shots`）を先に固定し → ②その実演で答えられる購入前の疑問から発話・テロップ（`lines`）を乗せる** 順序で単一ファイル `storyboard.json` を設計します。

---

## 1. 映像先行の設計3ステップ

1. **実素材シート（`sheets/*_sheet.jpg`）から「使える物理動作の完了区間」を抜き出す**：
   - `proof_profiles.v1.json` が定める必須実演イベント（例：`skincare_serum` なら `liquid_or_dispense_visible` → `spread_on_skin` → `finish_or_gloss_visible` → `product_identified`）が、実素材の何秒〜何秒に映っているかを確認する。
   - **必須実演が1つでも欠けている場合**（袋だけの冷凍餃子、箱回しだけのモバイルバッテリー等）：別映像やフリー素材で絶対に穴埋めせず、`storyboard.json` の `"status": "NEEDS_SHOOT"` を設定して3行の撮影依頼をユーザーへ返す。
   - **保護区間（`protected_sec`）の設定**：スポイトが瓶から抜ける（例：`3.3〜5.2s`）、白い液が指で伸びて消える（例：`9.0〜13.8s`）など、途中で切ると意味が壊れる物理動作は `protected_sec` に指定して寸断を防ぐ。
2. **スプシDB参照動画（`refs[]`）から「物理イベントの順序」だけを借りる**：
   - `shop.py prepare` が出力した `matched_db_references`（例：カームセブン卓上なら `No.499`・`No.668`・`No.131`）の `transfer_roles` を確認する。
   - `exclude` に入っている要素（通常期の `sale_announcement` / `discount_claim` / `price_emphasis` 等）は台詞にも字幕にも一切入れない。
   - 画面内で動作・変化が進行している連続ショット（例：白い液→塗り広げ→指が離れる→手を傾けてツヤが見える12秒間）は、1.5秒刻みで無意味に切らず1ショットのまま見せる。同じ2素材の往復（`A→B→A→B`）は `PINGPONG_REPETITION` で不合格になる。
3. **固定した映像タイムライン（`shots[]`）の上に、購入前の疑問を回収する発話（`lines[]`）を配置する**：
   - 映像尺は30fpsフレームで完全固定され、発話の長さで映像が勝手に伸び縮みすることはない。
   - 各発話（`lines[]`）には `at_sec: [開始秒, 終了秒]` と `type`・`proof` を明記する：
     - `visual_impression`：映像の見た目から視聴者が抱く疑問・第一印象（例：「これ、乳液に見えない？」）
     - `product_fact`：確認済みの商品事実（例：「実は美容液なんだけど」）
     - `visual_observation`：今まさに画面で起きている変化への注目誘導（例：「指で伸ばすと、ほら」「手を傾けるとこのツヤ」）
     - `speaker_experience` / `attributed_review`：使用者の実体験または一次口コミ原文に根拠がある内容のみ
     - `cta`：商品名ラベルのショット（`product_identified`）と合わせたカート誘導（例：「カームセブン、カートから見てみて」）。白矢印（`"cta_arrow": true`）はこの終盤CTAショットにだけ付ける。

---

## 2. 事前セルフチェック

- [ ] `sheets/*_sheet.jpg` を全枚数自分の目で確認し、`verified_by_sheet: true` にした区間に嘘がない
- [ ] 無関係な外部フリー素材（PC作業・オフィス等）を1枚も混ぜていない
- [ ] スポイト引き抜きや滴下・塗布などの物理動作が途中で切れていない
- [ ] 通常期（`offer: "none"`）にセール・半額・期限・未確認ランキングNo.1を言っていない
- [ ] 完成見本 `./cases/golden-plan-example.md` と同じ `version: 2` スキーマになっている
