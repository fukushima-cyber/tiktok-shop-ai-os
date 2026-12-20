# TikTok Shop × Meta Muse 2 Auto-Research & Self-Learning Studio（OS v7.4）

ど素人が「悩み」や「ベネフィット」を自分で考えなくても、**案件（商品名・公開URL・ページ原文・検証済みMuse Web検索JSON）を登録するだけで自動リサーチが走り、案件データベース（`cases_db.v1.json` / ローカル案件DB）に容量・香り・色別のSKU単位で登録され、根拠照合＋形式18項目監査済みの売れる台本と `Muse Image 2` / `Muse Video 2` 実測プロンプトが出力・学習進化するOS** です（根拠未確認時は `needs_evidence` ロックで未確認スペックや架空台本の捏造を自動遮断します）。

- **公開Webスタジオ（案件DB＆自動リサーチ＋学習メモリー内蔵）**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/
- **Muse 直読マスターOS**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt
- **Muse Spaces ミニアプリ構築書**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/muse/SPACE_APP.md
- **案件データベース初期正本**: https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/cases_db.v1.json

## CLI クイックスタート（Python 3.9+ 標準ライブラリのみ）

```bash
# 1. 新規案件を自動リサーチしてローカル案件DBへ登録（最長単位ノイズ除去・21種物理メカニック・述語極性/禁止解析・根拠必須ゲートつき）
python3 content/scripts/muse_studio.py research \
  --product "メディキューブ ゼロ毛穴パッド" \
  --raw-text "ピンセット付きトナーパッド。朝の洗顔後やメイク前にサッとひと拭きで角質ケア、ベタつかずファンデのノリが良い" \
  --register

# 2. 案件データベース登録一覧を確認
python3 content/scripts/muse_studio.py cases

# 3. 案件DBから選ぶだけで Muse Image 2 + Muse Video 2 プロンプト＆台本を生成（悩み・ベネフィット手入力ゼロ！）
python3 content/scripts/muse_studio.py compile --case-id calm7 --auto-angle

# 4. 生成時の崩れや48h/GMV配信実績を学習記録（次回 Generation #N のプロンプトが自動進化）
python3 content/scripts/muse_studio.py learn \
  --product "カームセブン" --angle-id skeptic_flip \
  --note "セリフ末尾が少し急ぎ気味。ボトルは正面固定が一番ラベル鮮明"

# 5. 静的Webスタジオのビルド（dist/ 生成）
node build.mjs
```
