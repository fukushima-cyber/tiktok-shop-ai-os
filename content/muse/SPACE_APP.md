# Meta Muse 内ミニアプリ（Spaces）構築ブループリント：`TikTok Shop × Muse 2 Auto-Research & Self-Learning Studio`（v7.4）

> **用途**：Meta Muse のチャットに下の1文を渡すと、**商品名やURLを入れるだけで自動リサーチして案件データベースへ登録し、ど素人が選ぶだけで売れる台本＋`Muse Image 2` / `Muse Video 2` 動画を生成・学習進化させる専用ミニアプリ（Space）** がサイドバーに常駐します。

---

## 1. Muse に貼る案件DB＆自動リサーチ内蔵ミニアプリ（Space）構築プロンプト

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/cases_db.v1.json と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/auto_research_brain.v1.json と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/muse2_prompt_brain.v1.json を読み、私のMuse内にピン留めできる専用ミニアプリ（Space）『TikTok Shop Muse 2 Studio v7.4』を作成してください。使う人はマーケティング素人のため「悩み・ベネフィット」の手入力欄は作らず、①【新規案件登録】商品名または公開URLを入れるだけでWeb検索リサーチ（公式仕様・21種の物理メカニック＆洗い流し区分ロック・薬機法/使用禁止/留保否定/口コミ極性境界・確認済み根拠から逆算した『1比較需要×1日常場面』の口語エピソード）を自動実行して案件データベース（cases_db）へ容量/香り別SKU固有IDで保存し、根拠未確認時は捏造せず追加入力を促す機能、②【ワンクリック制作】案件DBから商品と根拠確認済みエピソードを選び実物写真（大文字 @Image1）を添えるだけで形式18項目監査済みのMuse Image 2（2K 5-Beatキーフレーム・@Image1単独参照）＋Muse Video 2（reference_images・文節境界×文字数比例尺セリフ・画角2段階ジャンプHard cut・BGMオフ）を生成し提出前に自動検品リテイクする機能、③【プロンプト学習メモリー】語幹直結否定判定を備えた症状記録や200再生以上の実績から次回プロンプトが自動進化する機能を備えたワークベンチUIにしてください。
```

---

## 2. Space 内の2大永続データベース（`cases_db` × `prompt_memory`）

1. **`cases_db`（案件データベース：ど素人の思考負荷をゼロにする）**：
   - 新規案件が登録された瞬間にWeb検索で公式LPと口コミを調査し、`container_mechanics`（丸缶バーム・スポイト瓶・洗い流すクレンジング・冷菓スイーツ・加熱惣菜・錠剤サプリ・アパレル・ペット用品・直挿し充電器等21種）、`confirmed_facts`、`ng_boundaries`（薬機法NG語＋使用禁止・否定口コミの反転防止）、および確認済み根拠に基づく `EX-01〜EX-10` 合格エピソードを容量・香り別のSKU固有IDで保存する。
   - 次回からはプルダウンで案件を選ぶだけで、誰でも同じ品質の企画・台本・プロンプトを呼び出せる。
2. **`prompt_memory`（生成・配信フィードバック学習メモリー）**：
   - 制作ごとの症状チップ（ロゴ崩れ・後半の容器変形・モーフ・指崩れ・語尾切れ・BGM混入・フック未達・ROI適合WIN）を記録し、次回 `Generation #N` の発話文字/秒キャップ、1クリップ内カット数、光学パッチ、アングル自動ローテーションへ即時反映する。
