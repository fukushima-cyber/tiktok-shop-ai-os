# Meta Muse 専用スタジオ（Shared Space / 初心者プロンプトゼロ運用ガイド / v9.1）

> **方針**：初心者に長いプロンプトを考えさせたり、専門設定（出演ロック・音声モード等）を選ばせたりしません。
> 共有Google Drive素材置き場（**TTSオートフロー**：`https://drive.google.com/drive/folders/1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW`）とも自動連携しており、ドライブ登録商材なら写真添付すら不要で実物素材を直DLして動きます。

---

## 1. 一番おすすめの配り方：管理者が初回1回だけ「Shared Space（共有スペース）」を作ってリンクを配る

福島さん（管理者）が最初に1回だけ下の文を Meta Muse に貼って専用Spaceを作り、右上の **「…」メニュー →「共有（Shared Space）」** から共有リンクを発行します。
**受け取った第三者（初心者）はプロンプトを1文字も書かず、画面の「商品ボタンを押す」か「商品名・URLを1行入れるだけ」** で動画が作れます。

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt と https://fukushima-cyber.github.io/tiktok-shop-ai-os/data/drive_assets_live.v1.json を読み込み、初心者でもプロンプトを1文字も書かずに使える共有アプリ（Space）『TikTok Shop かんたん勝ち動画メーカー』を作成してください。
画面には専門用語や英語プロンプトを出さず、次のシンプルなかんたん画面にしてください。
①【ワンタップ素材ドライブ棚】共有Google Drive（TTSオートフロー）に実素材がある商品（カームセブン・センスウェア練り香水・ダーマユー・TYMOカールアイロン等）のワンタップボタンを並べ、押されたら写真添付を求めず drive_assets_live.v1.json の uc?export=download 直DLリンク（またはGoogle Drive Connector）から基準画像・自社撮影素材と案件NG規則を自動取得して制作を開始する（※参考動画フォルダは映像流用厳禁）。
②【新しい商品の1行入力箱】ドライブにない未知商材は「商品名 または Amazon/楽天/TikTok ShopのURL」を1行入れる（＋手元に写真があれば1枚貼る）だけで、出演方式や音声モード等の難しい質問は一切せず、生口コミ20件の3軸抽出 → 福島式4段階エンジン（MOL×STOP/PAYOFF/CHOOSE → 疑問会話順プロット＆感情起伏 → EX-005/007/011当事者独り言＆★1〜2弱点正直開示 → 敵対的N1選抜）→ 独立変数が違う台本3案 → 推奨1案の公式Muse Image 2（引用符禁止・KF1持ち物一致）＆ Muse Video 2（1行目役割宣言＋Yui/Kenまたは手元固定・2本目 Continue seamlessly from the previous video.）直接生成 → 完成動画仕上げJSON（Secure VM内なら muse_vm_finisher.py で完成MP4書き出し）まで全自動で実行する。
③【48時間後のスクショ2枚改善箱】投稿48時間後の「維持率グラフ」と「Shop売上」のスクショ2枚を貼るだけで、いいね率0.5%基準に惑わされず差し替えるべき1箇所だけを再生成する。
```

---

## 2. Spaceを使わず通常の Muse チャットで使う場合（初心者用・たった2行のおまかせ文）

公開サイト（`https://fukushima-cyber.github.io/tiktok-shop-ai-os/`）で商品を選ぶか商品名を入れてボタンを押すと、初心者向けに次の短い「おまかせ指示文」だけがコピーされます（細かい構成・映像規則はすべて `llms.txt` 側から自動適用されます）。

### 素材ドライブ登録商材の場合（写真添付も不要）
```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt の全自動おまかせモードで「ダーマユー」の売れるTikTok Shop動画を作ってください。
共有素材ドライブ（drive_assets_live.v1.json）の実物素材（https://drive.google.com/uc?export=download&id=1OmRiLuLgxcBcq_vmpyjJgki_UJjepwxh ほか）と案件ルールを自動取得し、生口コミ調査から台本3案・Muse 2画像/動画生成・仕上げJSONまで全自動で進めてください。
```

### ドライブにない新しい商材の場合（実物写真を1枚貼って送信するだけ）
```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt の全自動おまかせモードで「【商品名またはURL】」の売れるTikTok Shop動画を作ってください（写真を添付した場合は @Image1 として固定してください）。
設定の質問はせず、商材に一番売れる型・出演・音声を自動で選んで、生口コミ調査から台本3案・Muse 2画像/動画生成・仕上げJSONまで全自動で進めてください。
```

---

## 3. 投稿48時間後の「スクショ2枚貼るだけ改善」

TikTokの「視聴分析（維持率グラフ）」と「TikTok Shop売上画面」のスクショ2枚をMuseに貼って、次の1文を送るだけです。

```text
https://fukushima-cyber.github.io/tiktok-shop-ai-os/llms.txt のSTEP Dに従い、添付したスクショ2枚から直すべき1箇所だけを特定して、そのパートだけ差し替え動画を生成してください（商品名：【商品名】）。
```

---

## 4. Muse Secure VM 常駐スキル ＆ 素材ドライブ直DL動画合成

```bash
# 1. Muse Secure VM 内に常駐スキル（SKILL.md + llms.txt + 素材ドライブ目録 + FFmpegフィニッシャー）を1行導入
curl -fsSL https://fukushima-cyber.github.io/tiktok-shop-ai-os/scripts/install_muse_skill.sh | bash

# 2. 共有素材ドライブのファイルIDを直接渡してテロップ＆左下矢印入り完成MP4を書き出す例
python3 ~/workspace/custom-skills/tiktok-shop-muse2-os/muse_vm_finisher.py \
  --drive-ids 1LmjqseWpnB3RG1WdVdkFGLuAIjEpaoFP --plan finisher.json --out finished.mp4
```
