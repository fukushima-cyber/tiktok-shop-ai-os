# Skill 06：監査つき動画ビルド & TikTok投稿用納品（ゲートC）

> **使うタイミング**：`./work/<商材>/storyboard.json`（version 2）の編集が終わった直後。
> **ゴール**：`scripts/shop.py build` で12項目のハード監査を通過させ、TikTokアプリ内の「テキスト読み上げ」と「音声効果（ボイス変更）」の両方にそのまま使える納品セットを書き出し、コンタクトシートを目視検品して提出する。

---

## Step 1：2コマンド統合エンジン（`shop.py`）の実行

旧 `plan.json`（`cuts[]`）や手組みの `ffmpeg` ワンライナーによる直接書き出しは禁止です。

```bash
# 1. 未実行なら先に素材検品＋DB構造照合を実行
python3 ./scripts/shop.py prepare ./assets/<商材> \
  --product "<商品名>" \
  --profile tabletop \
  --offer none \
  --work-dir ./work/<商材>

# 2. storyboard.json (version: 2) を編集後、ハード監査＋書き出しを実行
python3 ./scripts/shop.py build ./work/<商材>/storyboard.json --out-dir ./output/<商材>
```

### 自動ハード監査で停止したときの直し方（バイパス不可）
- `NEEDS_SHOOT`：必須実演カットが実素材にありません。別の映像で捏造せず、出力された `shoot_request`（3行の撮影依頼）をそのままユーザーへ返してください。
- `REF_NOT_FOUND` / `REF_INELIGIBLE` / `REF_ROLE_UNVERIFIED`：`prepare` が出した `matched_db_references` に含まれる適格な参照動画番号と `transfer_roles` に修正してください。
- `ENTITY_MISMATCH` / `UNREGISTERED_ASSET`：無関係なフリー素材や `prepare` 外の動画が混ざっています。実商品の検品済み素材のみにしてください。
- `ACTION_TRUNCATED`：保護された物理動作（`protected_sec`）の途中でショットが切れています。動作完了秒まで `src_sec` を広げてください。
- `PINGPONG_REPETITION`：同じ2素材の機械的な往復（`A→B→A→B`）になっています。連続動作を1ショットで見せる構成に直してください。
- `VOICE_OVERFLOW`：発話が許可時間窓を超えています。**映像ショット尺はいじらず**、`say` の文言を数文字短く削って再ビルドしてください。
- `OFFER_UNVERIFIED` / `CLAIM_UNSUPPORTED`：未確認のセール・割引・経過日数・速乾断定を削除してください。

---

## Step 2：書き出し後の目視検品（ゲートC前の必須確認）

`./output/<商材>/04_contact_sheet.jpg` と `05_inspection.json` を開き、以下を確認してからユーザーへ渡します。

- [ ] `05_inspection.json` の `verdict` が `"PASS"` であり、`01_voice_effect.mp4` と `02_tiktok_tts.mp4` の両方が同一尺で出力されている
- [ ] `04_contact_sheet.jpg` の全フレームで、無関係な映像の混入がなく、スポイト引き抜き・滴下・塗り広げ・ツヤ・ラベル提示などの物理変化が自然につながっている
- [ ] `01_voice_effect.mp4` の下部字幕（`y=1280`）が中央の手元実演や商品ラベルを隠していない
- [ ] `02_tiktok_tts.mp4` に字幕が焼き込まれていない（`subtitle_burned_in_02_tiktok_tts: false`、TikTok内テキスト読み上げ使用時の二重字幕防止）
- [ ] 白矢印（`cta_arrow`）が終盤のCTAショットだけに表示され、左下リンク直上を指している
- [ ] `python3 ./scripts/sheet_db.py register-plan --plan ./work/<商材>/storyboard.json --product "<商品名>" --state ./ledger/account_state.json` でPDCA台帳へ登録済み

---

## Step 3：標準納品物（この5点を案内する）

1. **`02_tiktok_tts.mp4`**：TikTokアプリ内の「テキスト読み上げ」機能を使う本番アップロード用（無音・字幕焼き込みなし）
2. **`03_tiktok_text.txt`**：TikTokテキスト読み上げにコピペする秒数付きセリフ一覧＆`#PR`キャプション
3. **`01_voice_effect.mp4`**：仕上がりプレビュー確認用、またはTikTokの「音声効果（ボイス変更）」を使うアップロード用（ガイド音声＋下部字幕つき）
4. **`04_contact_sheet.jpg`**：ショット境界＆字幕タイミング確認シート
5. **`05_inspection.json`**：SHA256署名つき監査レシート
