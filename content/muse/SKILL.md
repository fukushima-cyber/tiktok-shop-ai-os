---
name: tiktok-shop-muse2-os
description: 商品名やURLを渡すだけで商品の特徴整理から台本作成、Muse Image 2 / Muse Video 2 による画像・動画生成、仕上がりチェックまで進める Meta Muse 用スキル。
compatibility: Meta Muse (Muse Spark + Muse Image 2 + Muse Video 2 + Muse Spaces / Muse Code)
metadata:
  version: "7.4"
  guide_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt"
  studio_app_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/"
  cases_db_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/cases_db.v1.json"
  research_brain_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/auto_research_brain.v1.json"
  prompt_brain_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/muse2_prompt_brain.v1.json"
  ugc_structure_brain_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/ugc_structure_brain.v1.json"
  space_blueprint_url: "https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md"
---

# Meta Muse での自動チェックと作り直しの仕組み

使う人に「どんな悩みがあるか」「どうアピールするか」を一から考えさせず、商品名またはURLが渡されたら次の3ステップで動画を作成します。

1. **商品情報の整理と確認（わからないことは想像で作らない）**：
   - まだ登録されていない商品は、公式ページや通販サイトのレビューを調べ、①容器の形や使い方（スポイト瓶、洗い流すクレンジング、食品、充電器、衣類、ペット用品など21種類）②確認できた価格や容量、薬機法などの注意点（否定的な口コミや禁止事項を逆の意味に書き換えない）③実際の口コミに沿った1場面の会話セリフを整理して保存します。
   - 商品名だけでは何の商品かわからない時は、勝手に美容液などの台本を作らず、説明文の追加を案内します。
2. **自然な話し言葉と崩れにくい映像指示での作成**：
   - セリフには「成分〇種」「〇フリー」「〜なのも嬉しい」「口コミで〜」「ちょっと見て」「〜なの。」「※個人の感想です」といった不自然な宣伝文句を入れず、実際に使った1つの場面を話し言葉で伝えます。セリフを自然な区切りで分け、文字数に合わせて各カットの秒数を配分するため、言葉の途中で切れたり早口になったりしません。
   - セリフが決まったら、各カットの役割を先に決めます。役割と見せ方は `ugc_structure_brain_url` の辞書に従います。冒頭は困りごとか出来事、2文目で言ったことは次のカットの画で見せ、中盤の最後の1カットは声を止めて結果だけを映し、最後のカットで画面の左下を指します。購入の案内は最後に1回だけ、「左下から値段を見てみて」のように押した先で分かることを入れて言います。冒頭で出した困りごとには、同じ動画の中で答えます。言ったことに合う専用カットがない時は、構成チェックに「見直し」と表示します。
   - 映像は、まず `Muse Image 2` で基準画像を3枚（縦長 9:16・画面の下3分の1は購入ボタン用に何もない台の面）作ります。画像1は商品の実物写真（`@Image1`）だけを参照し、画像2・3は出来上がった画像1も `@Image2` として添付して、同じ人物・手元・部屋のまま作ります。次に `Muse Video 2` で `@Image1` と基準画像 `@Image2` を `reference_images` に渡し、引きとアップをはっきり切り替えるカット割りとBGMなしの音声設定で動画を作ります。
3. **提出前の仕上がりチェックと作り直し**：
   - 台本は書き終えてから出す前に、冷めた視聴者の目で次の4つを確かめます（書いている途中には使いません）。1つでも引っかかったら、その文を書き直します。
     1. 最初の一言で「自分の話だ」と思えるか。年代や性別、商品の分類名から入っていないか。
     2. 商品名をほかの商品名に入れ替えても通じる褒め言葉になっていないか。
     3. 今のままでいい理由を崩す具体的な場面があり、買う前に一番気にすること（値段や自分に合うか）に答えているか。値段は、見られる場所を言えば足りる。数字を言うのは確認できた時だけ。
     4. 一息で聞けるか。普段口にしない言葉や、助詞を削って詰めた言い方がないか。
   - 出来上がった画像と動画を確認し、ラベル文字の崩れ、容器の変形、カット切り替えの歪み、指の不自然な動き、セリフの途切れ、勝手なBGMの混入があれば、最大2回まで条件を調整して作り直してから提出します。
