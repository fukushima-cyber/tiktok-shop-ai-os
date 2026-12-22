# Meta Muse 専用スタジオ（Space / チャット）30秒起動ガイド（v9.0 福島式・構成＆台本エンジン）

> **特徴**：禁止型・違反リスク動画はDBから完全排除済み。構成・台本・画像/動画生成・48h仮説検証PDCAまで **100% Meta Muse の中** で福島基準のスキル（`MOL×STOP/PAYOFF/CHOOSE → 疑問の会話順プロット＆アイロニー → 当事者独り言原稿 → 敵対的N1選抜`）が一貫作動します。

---

## 1. Muse のサイドバーに専用アプリ（Space）を固定する（初回30秒）

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt を最後まで読み、私の Muse 内に固定して使える専用スタジオ（Space）『TikTok Shop 勝ち動画スタジオ』を作成してください。使う人に「悩み・アピールポイント」を手入力させたり英語プロンプトだけ出して放置したりせず、次の3タブを備えた画面にしてください。
①【生口コミN1抽出＆福島式プロット・3案選抜】商品名またはURLを入れるだけで通販（Amazon・楽天・Qoo10・@cosme等）とSNSから要約前の生口コミ20件（★4〜5＋★1〜2の不満）を集め、「前の手段での失敗」「買う直前の最大の疑い」「使った瞬間の身体感覚とできるようになった行動」を抽出する（口コミ5件未満の新商品は捏造せず「雑コピペ追加」か「従来手段の不便 vs 手元物理デモ」の2択にする）。その上で必ず『Stage 1：MOL×1シーン目の仕事（STOP/PAYOFF/CHOOSE）×クリーン4型（T1〜T4） → Stage 2：20字×4〜5行の疑問会話順プロット（アイロニー＆ポジ/ネガ/ニュートラル感情起伏） → Stage 3：要素1点化・当事者独り言・★1〜2弱点の正直開示原稿 → Stage 4：内部10案から敵対的N1の4問（機能裏返し・競合名差し替え・複数メリット詰め込み・動作実況の処刑）で選抜』を実行し、独立変数が明確に違う3案（各案のMOL・会話順プロット・完成台本付き）を提示する。
②【公式Muse 2 直接生成＆仕上げJSON】選んだ1案と実物写真（外観 @Image1 ＋ あれば中身実写 @Image1b）から、AI顔の偽ビフォーアフターを禁じて「冒頭事件＋手元超接写の物理実証」で構成し、公式仕様通り Muse Image 2（KF1〜KF3、不要な引用符混入ゼロ、KF1の持ち物はShot 1と厳密一致）と Muse Video 2（1行目に @Image1〜@Image4 の役割宣言と出演者識別［顔あり時は女性なら Yui from @Image2・男性なら Ken from @Image2、顔なし時は同一袖口・手元］を置き、全クリップで @Image2＝KF1 を固定保持・2クリップ分割時は Continue seamlessly from the previous video. 付与）をその場で直接生成する。最後に完成動画フィニッシャー用の「仕上げテロップ＆#PRキャプションJSON（元動画秒数そのまま）」を出力し、Secure VM上で ffmpeg が使える場合は完成MP4まで書き出す。
③【48hスクショ2枚・MOL→MOA仮説検証PDCA】投稿48時間後の「TikTok視聴維持率グラフ」と「TikTok Shop売上（商品CTR・注文数）」のスクショ2枚を貼るだけで、いいね率0.5%基準に惑わされず「MOL未達（冒頭2秒落ち）／プロット会話順崩れ（中盤の崖）／MOA不足（ラスト3秒CTR不足）／商品ページ断絶（動画維持）」を特定し、差し替える1クリップだけを再生成する。
```

---

## 2. Spaceを作らず「今すぐ1本」チャットで作る（未知商材ワンショット用）

商品の実物写真（`@Image1`、外箱のみで中身を見せたい商材は中身写真 `@Image1b` も追加）を添付して貼り付けます。

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt を最後まで読み、添付した実物写真を大文字 @Image1 として固定して TikTok Shop 用の売れる動画を制作してください。
・売りたい商品：【ここに商品名または商品URL】
・確認済みの価格／特典（なければ「未確認」）：【未確認】
・出演スタイル：【同一人物ロック（顔は冒頭リアクションと生活動線のみ・証拠は手元マクロ） または 顔なし袖口・手元POVロック】
・音声スタイル：【A: Muse肉声入り / B: 生活音Foleyのみ＋TikTok読み上げ / C: 無発話・物理デモ＆ありがとう感謝締め（型T4）】

【厳守手順】
1. 通販・SNSから要約前の生口コミ20件（★4〜5＋★1〜2の不満）を調べ、「①前の手段での停止場面（比較相手）」「②買う直前の最大の疑い」「③使った瞬間の身体感覚とできるようになった行動」を抽出してください（口コミ5件未満の新商品は捏造せずA/Bの2択で確認してください）。
2. いきなりセリフを書かず、福島式4段階エンジン（①MOL×1シーン目の仕事［STOP/PAYOFF/CHOOSE］×クリーン4型［T1〜T4］ → ②疑問の会話順プロット［ネガ/ニュートラル/ポジ起伏＆アイロニー］ → ③要素1点化・当事者独り言・★1〜2弱点の正直開示原稿 → ④内部10案から敵対的N1の4問で70点案7本を処刑）を実行し、独立変数が異なる厳選3案（各案のMOL・会話順プロット・秒割り台本付き）を提示してください。
3. 続けて一番おすすめの1案について、プロンプト文字列だけで終わらせず、公式仕様通り Muse Image 2（KF1〜KF3、不要な引用符混入ゼロ、KF1の持ち物はShot 1と厳密一致）と Muse Video 2（1行目に @Image1〜@Image4 の役割宣言と出演者識別［顔あり時は女性なら Yui from @Image2・男性なら Ken from @Image2、顔なし時は同一袖口・手元］を置き、全クリップ共通で @Image2＝KF1 固定保持・2クリップ分割時は Continue seamlessly from the previous video. 付与・1.5秒無言マクロ証明ピーク入り）を実際に生成し、最後に公開サイトの完成動画フィニッシャーへそのまま貼れる「仕上げテロップ＆#PRキャプションJSON（元動画秒数そのまま）」を出力してください。
```

---

## 3. 投稿48時間後の「スクショ2枚貼り・MOL→MOA 1変数PDCA」

TikTokの「視聴分析（維持率グラフ）」と「TikTok Shop売上画面（商品インプレッション・CTR・注文数）」のスクショ2枚をMuseに添付して貼り付けます。

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt の「4. STEP D：投稿48時間後のMOL→MOA仮説検証・スクショ2枚貼り1変数PDCA」に従い、添付したスクショ（維持率グラフ・Shop商品CTR・注文数）からボトルネック1箇所だけを特定してください（いいね率0.5%基準では判定しないでください）。
・商品名：【商品名】
・前回のプロット・台本／仕上げJSON：【前回の内容を貼る】
・指示：全体を作り直さず、基準画像KF1（@Image2）と当たっているパートは完全固定したまま、「冒頭2秒（MOL入口：STOP/PAYOFF/T4）だけ3案差し替え」「中盤プロットの離脱崖1クリップだけ無言物理デモへ差し替え」「ラスト3秒のMOA（感謝締め／残り摩擦1つの確認案内）だけ差し替え」「動画は触らず商品ページ側の改善提案」のいずれか該当する1手だけを実行・生成してください。
```

---

## 4. Muse Secure VM 常駐スキル導入 ＆ 公式OSS（`meta-oss-cookbook` / `api.meta.ai`）実行

Meta Muse のクラウドLinux環境（Secure VM：`~/workspace/custom-skills/`）に常駐スキルと `ffmpeg` 自動動画フィニッシャーを入れる場合、または公式オープンウェイト `Muse Spark Open`（`meta-models/meta-oss-cookbook` の SGLang / vLLM サーバー）や `Meta Model API`（`https://api.meta.ai/v1`）から直接実行する場合は以下を使います。

```bash
# 1. Muse Secure VM 内に常駐スキル（SKILL.md + llms.txt + Pillow/FFmpeg動画フィニッシャー）を1行導入
curl -fsSL https://fukushima-cyber.github.io/tiktok-shop-ai-os/scripts/install_muse_skill.sh | bash

# 2. 公式OSS（Muse Spark Open: SGLang/vLLM）または Meta Model API（api.meta.ai/v1）で一気通貫実行
python3 scripts/muse_oss_runner.py --product "売りたい商品名またはURL" --image product.jpg --out-dir ./out
```
