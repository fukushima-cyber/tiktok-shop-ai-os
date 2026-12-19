# Skill 06：監査つき動画ビルド & TikTok投稿用納品（ゲートC / OS v5.1）

> **使うタイミング**：`./work/<商材>/storyboard.json`（version 2）の編集が終わった直後。
> **ゴール**：`scripts/shop.py build` でテンポ・密度・無音ゼロ・実演整合のハード監査を通過させ、TikTokアプリ内の「テキスト読み上げ」と「音声効果（ボイス変更）」の両方にそのまま使える納品セットを書き出し、コンタクトシートを目視検品して提出する。

---

## Step 1：2コマンド統合エンジン（`shop.py` v5.1）の実行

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
- `SHOT_TOO_LONG` / `CUT_DENSITY_TOO_LOW`：1カットが2.25秒を超えて長回しになっているか、総カット数が不足しています。手元の待機秒を削り、1.0〜1.6秒前後の動作ピークごとに12〜18カットへ分割してください。
- `SCRIPT_TOO_SPARSE` / `TEMPO_TOO_SLOW` / `DEAD_AIR_DETECTED`：台詞が短すぎる（115字未満または6.8文字/秒未満）か、`voice_speed` が遅い、または無音区間が発生しています。140〜195字の濃密な口語台本にし、`voice_speed: 1.28〜1.32` にしてください。
- `PLAY_BY_PLAY_BORING_SCRIPT` / `BUYER_CONTEXT_MISSING`：「指で伸ばすと」「手を傾けると」等の手の動き実況に偏っています。視聴者の悩み場面（`viewer_question`）と使用後のベネフィット（`speaker_experience` / `product_fact`）を組み込んでください。
- `AV_DURATION_MISMATCH`：連続音声の総尺とショット合計尺が25%以上乖離しています。ショット数を増減するか台詞文字数を調整して尺を揃えてください。
- `CLAIM_UNSUPPORTED`（時間一致不足）：`visual_observation` / `visual_impression` / `cta` の発話時間帯と `proof` ショットの表示時間帯が50%以上重なっていません。台詞順と映像順を一致させてください。
- `ACTION_TRUNCATED` / `DUPLICATE_INTERVAL_REUSE` / `PINGPONG_REPETITION`：物理動作の途中切断、同一秒区間の使い回し、または2素材の往復反復が発生しています。別アングル・別動作区間を使ってください。
- `OFFER_UNVERIFIED` / `DISCLAIMER_NG` / `PHARMA_NG`：未確認のセール表現、`※個人の感想です`、薬機法NG語を削除してください。

---

## Step 2：書き出し後の目視検品（ゲートC前の必須確認）

`./output/<商材>/04_contact_sheet.jpg` と `05_inspection.json` を開き、以下を確認してからユーザーへ渡します。

- [ ] `05_inspection.json` の `verdict` が `"PASS"` であり、`01_voice_effect.mp4` と `02_tiktok_tts.mp4` の実フレーム数（`verified_nb_frames`）が完全一致している
- [ ] `tempo_metrics` で `median_shot_sec <= 1.45`、`chars_per_sec >= 6.8`、`measured_silence_total_sec == 0.0` を満たしている
- [ ] `04_contact_sheet.jpg` の全フレームで無関係な映像の混入がなく、各セリフの内容と画面の物理変化（白滴→塗り広げ→ツヤ→成分ラベル→カート矢印）がぴったり同期している
- [ ] `01_voice_effect.mp4` の2色強調ポップ字幕（`y=1180`・`70px`）が手元実演や商品ラベルを隠していない
- [ ] `02_tiktok_tts.mp4` に字幕が焼き込まれていない（`subtitle_burned_in_02_tiktok_tts: false`、TikTok内テキスト読み上げ使用時の二重字幕防止）
- [ ] `python3 ./scripts/sheet_db.py register-plan --plan ./work/<商材>/storyboard.json --product "<商品名>" --state ./ledger/account_state.json` でPDCA台帳へ登録済み

---

## Step 3：標準納品物（この5点を案内する）

1. **`02_tiktok_tts.mp4`**：TikTokアプリ内の「テキスト読み上げ」機能を使う本番アップロード用（無音・字幕焼き込みなし）
2. **`03_tiktok_text.txt`**：TikTokテキスト読み上げにコピペする色タグ除去済みセリフ一覧＆`#PR`キャプション
3. **`01_voice_effect.mp4`**：仕上がりプレビュー確認用、またはTikTokの「音声効果（ボイス変更）」を使うアップロード用（無音ゼロ早口音声＋効果音＋2色ポップ字幕つき）
4. **`04_contact_sheet.jpg`**：全ショット＆字幕チャンク切替の目視検品シート
5. **`05_inspection.json`**：SHA256署名・テンポ実測値つき監査レシート
