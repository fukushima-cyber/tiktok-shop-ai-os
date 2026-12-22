# Meta Muse 専用スタジオ（Space / チャット）30秒起動ガイド（v8.0）

> **使い方**：下の3つのプロンプトから目的に合うものを1クリックでコピーし、Meta Muse に貼り付けるだけで起動します。未知の商材（DB未登録の新商品・美容・日用品・食品・ガジェット等）でもそのまま使えます。

---

## 1. Muse のサイドバーに専用アプリ（Space）を固定する（初回のみ・30秒）

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/vessels_and_prompts.v1.json と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/winning_hooks_live.v1.json と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/muse2_prompt_brain.v1.json を読み、私の Muse 内に固定して使える専用スタジオ（Space）『TikTok Shop 勝ち動画スタジオ v8』を作成してください。使う人に「悩み・ベネフィット」を考えさせたり、3文固定の穴埋め台本を出したりせず、次の3タブを備えた画面にしてください。
①【新規リサーチ＆3案企画】商品名または商品URLを入れるだけで、通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSから要約前の生口コミ20件（高評価＋星1〜2の不満）を自動収集し、「前の手段の不満（比較相手）」「買う前の最大の疑い」「使った瞬間の身体感覚・他人の反応」を抽出する（生口コミが5件未満の新商品は捏造せず「レビュー雑コピペ追加」か「既存品との乗り換え実証型」を選ばせる）。その上で winning_hooks_live.v1.json の最新勝ち動画を参照し、5つの器（結論ぶち抜き／乗り換え実証／ターゲット選別・禁止／疑い先回り検証／確認済みオファー時のみの指名×価格×正規品証明）から切り口の全く違う3案を提示する（動作実況禁止・外枠4点ロックのみ厳守）。
②【Muse 2 マルチアングル生成】選んだ1案と商品の実物写真（大文字 @Image1）、音声モード（A: Muse肉声入り / B: 生活音Foleyのみ＋TikTok読み上げ＆息継ぎテロップカンペ）、出演モード（同一人物ロック / 顔なし袖口・手元POV）を選ぶだけで、洗面台棒立ちを排し、KF1で人物・服装・部屋を完全固定してKF2以降へ @Image2 継承する Muse Image 2 基準画像と、全クリップで @Image2＝KF1 を固定保持（Clip 2以降はKF2/KF3を @Image3 追加添付）しながら1.5〜2秒刻みで片手自撮り・自分目線POV・無言の超接写マクロFoleyを切り替える Muse Video 2 動画を生成・検品する。
③【48時間後の1変数PDCA】投稿48h後の再生数・維持率（任意）・いいね/保存・注文数を入れるだけで、全体を作り直さず「冒頭2秒フックだけ3案差し替え」または「中盤実証〜左下誘導だけ差し替え」のプロンプトだけを即座に返す。
```

---

## 2. Spaceを作らず「今すぐ1本」チャットで作る（未知商材ワンショット用）

商品の実物写真を1枚添付（`@Image1`）して、次を貼り付けます。

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/vessels_and_prompts.v1.json と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/winning_hooks_live.v1.json と https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SCRIPT_HANDBOOK.md を読み、添付した実物写真を大文字 @Image1 として固定して TikTok Shop 用の売れる動画を作ってください。
・売りたい商品：【ここに商品名または商品URL】
・確認済みの価格／特典（なければ「未確認」のままでOK）：【未確認】
・出演スタイル：【同一人物ロック（顔あり生活動線） または 顔なし袖口・手元POV】
・音声スタイル：【A: Muse肉声入り または B: 生活音Foleyのみ＋TikTok読み上げ＆テロップカンペ】

最初に通販・SNSから要約前の生口コミ20件（高評価＋星1〜2の不満）を調べて「①前の手段の不満（比較相手）」「②買う前の最大の疑い」「③使った瞬間の身体感覚」を抽出し（口コミが薄い新商品の場合は捏造せず2択で確認してください）、実測5つの器から切り口が全く違う台本を3案出してください。続けて一番おすすめの1案について、KF1で人物（または袖口）と部屋をロックして @Image2 で全カットへ引き継ぐ Muse Image 2 基準画像プロンプトと、全クリップで @Image2＝KF1 を固定保持（Clip 2以降はKF2/KF3を @Image3 追加添付）する1.5〜2秒刻みマルチアングル（自撮り/鏡→自分目線POV→無言の超接写マクロ＋生活音Foley→余韻と左下誘導）の Muse Video 2 プロンプト一式を出力してください。
```

---

## 3. 投稿48時間後の「1変数PDCA」を回す（全体を作り直さない外科手術用）

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/vessels_and_prompts.v1.json の「STEP D：投稿48時間後の1変数PDCA」に従い、次の投稿動画のボトルネックを診断して差し替えパートだけを出力してください（全体を作り直さず、基準画像KF1と当たっているパートは完全固定してください）。
・商品名：【商品名】
・前回使った台本（または器）：【前回のセリフや構成を貼る】
・48時間後の実測数字：再生数【　】回 ／ 2秒突破率または平均維持率【未計測でもOK】 ／ いいね【　】件・保存【　】件 ／ 注文数【　】件（配信区分：オーガニック または GMV広告）
```
