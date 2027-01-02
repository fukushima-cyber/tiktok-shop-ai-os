#!/usr/bin/env python3
"""
Monid Daily TikTok Shop Winning DB -> Clean-Only Live Feed Sync (`sync_winning_db.py` / v9.0)

Core Rule (Fukushima-san 2026-12-23):
  - 「禁止する型があるくらいならデータベースから消した方が負担減る」
  - Do NOT include banned types (provocative forbidden hooks, unverified bug-sale price hype,
    miraculous Day1->28 skin/teeth fake Before/After) and slap `模倣禁止` disclaimers on them.
  - Hard-purge every non-compliant / legally grey / attribute-shaming / price-hype video BEFORE
    writing `winning_hooks_live.v1.json` (and clean `winning_videos_100.json`), so 100% of
    entries in the database are clean, compliant, zero-disclaimer exemplars organized by
    Fukushima-san's 4 Clean Creative Formats (`T1`..`T4`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DATA_DIR = REPO_ROOT / "content" / "data"
OUTPUT_JSON_PATH = CONTENT_DATA_DIR / "winning_hooks_live.v1.json"
WINNING_100_PATH = CONTENT_DATA_DIR / "winning_videos_100.json"
BENCHMARKS_JSON_PATH = CONTENT_DATA_DIR / "win_loss_benchmarks.v1.json"

_ENV_VAULT_DATA = os.environ.get("TIKTOK_VAULT_DATA_DIR", "").strip()
_ENV_OBSIDIAN_VAULT = os.environ.get("TIKTOK_OBSIDIAN_VAULT_DIR", "").strip()
VAULT_DATA_DIR = Path(_ENV_VAULT_DATA).expanduser() if _ENV_VAULT_DATA else Path("__UNSET_VAULT_DATA_DIR__")
AI_WATCHED_300_PATH = (
    Path(_ENV_OBSIDIAN_VAULT).expanduser()
    / "outputs"
    / "2026-12-16_tiktok1038"
    / "AI詳細確認済.jsonl"
    if _ENV_OBSIDIAN_VAULT
    else Path("__UNSET_AI_WATCHED_300__")
)
ANALYSIS_DIR = (
    Path(_ENV_OBSIDIAN_VAULT).expanduser()
    / "outputs"
    / "2026-12-17_tiktok100_analysis"
    if _ENV_OBSIDIAN_VAULT
    else Path("__UNSET_ANALYSIS_DIR__")
)

EXCLUDED_HANDLES = {"naaaaako1227", "littlegirl59363", "52retzsv8yp", "kiritampo"}

# Fukushima-san's 4 Clean Creative Formats (zero banned/conditional-ban types!)
CLEAN_FORMATS: list[dict[str, Any]] = [
    {
        "id": "T1_PAYOFF_VLOG",
        "code": "T1",
        "name": "体験・結論先出し型（PAYOFF起点・Vlog形式）",
        "duration_guide": "16〜20秒（8〜11カット / 1.5〜2.0秒刻み）",
        "best_for": "課題を自覚済みで『どう変われるか』を欲しがっている層（MOL）。完了後の見た目・時短・できるようになった行動が一発で伝わる商品",
        "opening_rule": "0〜1.8秒で使用瞬間・完了状態を見せながら『欲しい結果・できるようになった行動』を一人称で言い切る（挨拶・カテゴリ名詞ラベル・スペック列挙は禁止）。開始3.5秒以内に肌・手元・実物の使用実演へ入る。",
        "flow_beats": [
            "Beat 1 [PAYOFF・ポジ] 0秒使用瞬間＋手に入った行動変化を1文目で言い切る",
            "Beat 2 [過去摩擦・ネガ→ニュートラル] 開始3.5秒以内の使用・物理実演POVを見せながら、今まで何に時間や手間を奪われていたかを振り返る",
            "Beat 3 [物理証拠・ニュートラル] 手のひら距離の超接写マクロ（T1〜T3はマクロ接写中も声を止めず0.9〜1.4秒の短句ジェットカットで体感ワードを畳みかける）",
            "Beat 4 [王道MOA・ポジ] 日常の生活動線に戻し、本編不満の1息呼び戻し→左下の公式リンクからカートに追加してみて＋オレンジ枠真上（y<1420）の水平『ここから買えるよ』＋真っ直ぐ赤下矢印",
        ],
    },
    {
        "id": "T2_STOP_SWITCH",
        "code": "T2",
        "name": "体験・乗り換え物語型（STOP起点・状態/行動指定）",
        "duration_guide": "18〜22秒（9〜12カット / 1.5〜2.0秒刻み）",
        "best_for": "違和感はあるがまだ答えが出ていない層（MOL）。買い手が既に別の道具・習慣（ハサミ、液体ボトル、毎朝のアイロン、水溶き片栗粉等）で我慢している新商品・無名商品の王道",
        "opening_rule": "属性（『30代女性へ』）やカテゴリ名詞ラベルではなく、直近の具体的行動と手が止まった失敗1場面・後悔を一人称の独り言で0〜2.2秒に置き、開始3.5秒以内に乗り換え実演へ直行する。",
        "flow_beats": [
            "Beat 1 [STOP・ネガ] 比較相手（従来の道具・やり方）を名指しし、誰もが経験した失敗1場面・後悔から入る",
            "Beat 2 [アイロニー転換・ニュートラル] 開始3.5秒以内に本商品へ持ち替えた手元・使用実演POVへ切り替え、固定観念が覆る構造の違いを1動作で見せる",
            "Beat 3 [物理証拠・ニュートラル] 断面・液面・密着・剥がれる瞬間の超接写マクロ（声を止めず0.9〜1.4秒の短句ジェットカットで体感ワードと★1〜2正直条件を畳みかける）",
            "Beat 4 [行動変化MOA・ポジ] 前はできなかった行動変化で締め、本編不満の1息呼び戻し→左下の公式リンクからカートに追加してみて＋オレンジ枠真上（y<1420）の水平『ここから買えるよ』＋真っ直ぐ赤下矢印",
        ],
    },
    {
        "id": "T3_CHOOSE_VERIFY",
        "code": "T3",
        "name": "本音検証・対話Q&A型（CHOOSE起点・最大の疑い突破）",
        "duration_guide": "19〜22秒 または フルファネル34〜38秒",
        "best_for": "比較検討中・疑いがある層（MOL）。★1〜2レビューに明確な懸念（ヨレる？焦げる？ケースに当たる？すぐ落ちる？）がある商品や、身近な2人の掛け合いで広告臭を消したい商品",
        "opening_rule": "売り手の『安心してください』ではなく、0秒質感アップを見せながら買い手が決済直前に抱く最大の疑念（または身近な2人の掛け合い）を0〜2.5秒で代弁し、開始3.5秒以内に同条件実演へ入る。",
        "flow_beats": [
            "Beat 1 [CHOOSE・ネガ/疑問] 0秒質感アップ＋買い手の一番の疑い（『正直これ〜だと思ってた』）を代弁または2人掛け合いで開始",
            "Beat 2 [即検証アイロニー・ニュートラル] 言い訳せず開始3.5秒以内に同条件の使用・物理実演へ入り、予想を覆す事実を見せる",
            "Beat 3 [物理証拠＋正直な留保・ニュートラル] マクロ実証を0.9〜1.4秒の短句ジェットカットで見せた後、★1〜2にある非対応条件や弱点も隠さず開示して警戒を解除する",
            "Beat 4 [納得MOA・ポジ] どういう条件の人なら手放せないかを率直に渡し、本編不満の1息呼び戻し→左下の公式リンクからカートに追加してみて＋オレンジ枠真上（y<1420）の水平『ここから買えるよ』＋真っ直ぐ赤下矢印",
        ],
    },
    {
        "id": "T4_SILENT_DEMO",
        "code": "T4",
        "name": "無発話・物理デモ没入型（視覚STOP×PAYOFF・無言矢印ホールド）",
        "duration_guide": "15〜19秒（実測S+A勝率79% / 1.0〜1.6秒刻み）",
        "best_for": "液のとろみ・シート密着・固形バーム塗布・羽根つき餃子が剥がれる瞬間・端子の直挿しなど、実物の物理現象だけで一目で凄さが伝わる商品（AI音声の違和感をゼロにして量産したい時に最強）",
        "opening_rule": "ナレーション音声ゼロ。0.0秒から一番気持ちいい物理現象の接写＋1息状況テロップから即スタートする（AIによる肌や歯の偽ビフォーアフター経過は厳禁）。",
        "flow_beats": [
            "Beat 1 [無言事件フック・ネガ] 0.0秒から物理現象・手元初動アップ＋画面中央の1息状況テロップ（商品名はまだ出さない）",
            "Beat 2 [高速物理デモ・ニュートラル] 1.2〜1.6秒刻みで開封・塗布・密着・調理等の物理現象をリアルな接触Foley音だけで連続提示（ピーク区間はテロップも空ける）",
            "Beat 3 [完了クローズアップ・ポジ] 仕上がった物理状態の接写",
            "Beat 4 [無言矢印MOA・ポジ] 売り込み声を入れず商品実物正面（ロゴがy<1420に収まる上寄り配置）＋オレンジ枠真上（y<1420）の水平『ここから買えるよ』＋真っ直ぐ赤下矢印2.5秒ホールドで切る（T4-Bは2カット強ビフォー😢→4.2s曲ドロップrgb_flash After😎→ラスト2sボトル正面＋上部白1行文字＋真っ直ぐ赤下矢印）",
        ],
    },
]

KNOWN_BRAND_KEYWORDS = (
    "ラッシュアディクト",
    "エレキリフト",
    "ウォンジョンヨ",
    "ミルクタッチ",
    "milktouch",
    "tfit",
    "メディキューブ",
    "medicube",
    "ダルバ",
    "アヌア",
    "anua",
    "バイユア",
    "リファ",
    "サロニア",
    "クオリティファースト",
    "v3ファンデーション",
)

# Hard-purge patterns: ANY video matching these is EXCLUDED from the database (zero `模倣禁止` notes!)
HARD_PURGE_TEXT_RE = re.compile(
    r"消しゴム|消える|消えた|無くなる|治る|治す|完治|(?:細胞|肌|皮膚|毛根)再生|若返|20代の時みたい|シワと|痩せ|ダイエットサプリ|抜け毛|毛が生える|鎮静|捻転毛.*サラサラ|"
    r"乾燥知らずの肌になれる|肌になれる|肌綺麗になってきた|肌トラブル全部|全部これで解決|最強|神チーク|神ファンデ|神アイテム|ネ申|コスパも神|効果えぐい|天才美顔器|おじさんでも可愛くなれる|"
    r"1回で(?:真っ白|めっちゃ白|白く)|めっちゃ白い|歯を白く|歯黄色すぎ|歯黄ばみ|歯の色|歯にムラシャ|黄色く見える歯|上下で色の違う歯|前歯を画面いっぱい|歯のシートを見せる|白くない\?|めっちゃ白くなって|使用前後の変化|"
    r"(?<![A-Za-z])before(?![A-Za-z])|(?<![A-Za-z])after(?![A-Za-z])|ビフォー|アフター|日付を進め|"
    r"モテ|メロがる|フェロモン|TWICE|芸能人.*愛用|アイドル.*愛用|1番売れて|一番売れて|今までで1番|第1位|No\.?\s*1|ランキング1位|楽天1位|Amazon1位|"
    r"[0-9]+ヶ月チャレンジ|Day\s*!?\s*[0-9]|[0-9]+日目|1ヶ月.*自分磨き|面接落とされ|"
    r"雪降ってる|悩んでる人|困ってる人|困ってるなら|大変な人はこれ|うねる人この|[0-9]{2}歳のあなた|[0-9]{2}代でショーパン|そこの君|"
    r"これ使え|絶対使え|絶対使って|全員これ使え|全員見て|これだけは絶対見て|絶対見て|これ塗って|"
    r"キモい|ブス|デブ|ハゲ|肌汚|肌きたない|肌荒れ|毛穴撲滅|黒ずみ毛穴|毛穴の黒ずみ|日数字幕|経過を撮る|角栓崩壊|毛性角化症|ニキビ跡|ニキビには|殺菌|制汗|引き締め効果|ちぎれちゃう|腐ったチーズ|除毛|毛がなくなって|自まつ毛.*盛れる|ホワイトニング|脱色|"
    r"おばさんって呼ばれて|おばあちゃんみたい|手がおばあちゃん|黄色い彼女のプレゼント|女として見れない|ニキビ潰して|美容医療|断定は避ける|商品表示に合わせる|"
    r"使用禁止|見ないで|買わないで|検索しても出てこない|二度と出ない|ぶっかけ|生理|スクイーズ|squeeze|"
    r"浮気され|告白したので|5年も一緒の親友|5年も付き合った彼|夜中に彼女を突撃|同棲初日の彼女|もしも世界中の|もしも｢|情熱大陸|合法ですか|最後ヤバい|Award|頂点に立ちました|"
    r"\b0%|95%|300%活用|バグ|過去1最安|過去一安|過去最安|最安きた|最安値|破格|激安|バカ安|めっちゃ安|お安く|こんなに安く|安い今のうちに|安くなって|安くGET|安い#|安さに触れ|この価格|お得|おトク|お値打ち|男に買いちゃい|期間限定|特典|コスパいいのに.*安い|"
    r"コスパ崩壊|効果も凄|ありえない価格|半額以下|半額の特大|特大セール|1円で買える|買わなきゃ損|大盤振る舞い|福袋|[0-9]日間限定|在庫切れ|買い占めて|チャンス逃すな|割引率|"
    r"[0-9０-９]{1,3}\s*[%％]\s*(?:以上)?\s*(?:OFF|オフ|off|引き)|[一二三四五六七八九十百]+パーセント(?:オフ|引き)|パーオフ|半額|"
    r"[0-9０-９,，]+\s*円|相当がなんと|ブラックフライデー|セール|(?<![A-Za-z])SALE(?![A-Za-z])|クーポン|"
    r"あそまらずキュン|どう考えても君に夢中|ギュルギュルギュン|fuckin|どうか元気でいて|THROW LA|HYDRO SKIN|9点目代わり|化石ケア|トングモネード|アマギャル|怪しいカラコン|白い波線を描いた|馬刺し|激ヤバ商品|PORN",
    re.I,
)

HARD_PURGE_CAUTION_RE = re.compile(
    r"効能範囲を超え|効能範囲外|効能逸脱|最重要リスク|高リスク|表示できない|医療的効果の誤認|直接言及はNG|NGラインに触れ|二重価格|58%OFF|ほぼ半額|身体変化を商品効果に直接",
    re.I,
)

CLEAN_CAPTION_WHITELIST_RE = re.compile(
    r"(?:寝坊した日|麻辣湯|サロンで買ってた|不器用な私も|横にライン引くだけで|油のみ取ってくれて)",
)

# Extra hygiene gate for fresh caption-only recent TikTok Shop videos (last 16 days)
FRESH_CAPTION_EXTRA_NG_RE = re.compile(
    r"カームセブン|calm7|センスウェア|senseware|ダーマユー|derma:?u|tymo|"
    r"値下げ|やすくなってる|安くなってる|安すぎ|毛穴|いちご鼻|引き締め|フケ|痒|かゆ|ダイエット|美肌爆誕|肌だけどうにか|"
    r"1ヶ月頑張って|一ヶ月頑張って|1ケ月頑張って|エイジングケア|縦ジワ|シワ|たるみ|くすみ|美白|シミ|ニキビ|肌トラブル|赤み|"
    r"PR案件|鬼バズり|二度と買わへん|リピなし|神、|神すぎ|神アイテム|ヤバい|やばい|えぐい|最強|激アツ|"
    r"おすすめだよ|めっちゃいい匂い|ネイルカチカチ|福袋|今がチャンス|買わなきゃ|見ろ|買いに行こ|"
    r"バズってる.*おすすめ|TikTokショップに❣️|みんなにも教えてあげなきゃ|おすすめをご紹介|おすすめの.*をご紹介|これ試してみて|このタイミングで試してみて|"
    r"過去一|女として見られない|振られた|黄ぐすみ|医師監修|裏技|髪質改善|ブラショーツ|公式LIVE|ここから買えます|ずっと探してた|"
    r"マルチ修復|この値段|企業努力|早めにぽち|盛れるのに.*自まつ毛|自まつ毛.*盛れる|容姿イジり|腸活サプリ",
    re.I,
)

FRESH_CONCRETE_SIGNAL_RE = re.compile(
    r"タオル|ドライヤー|使ってみた|試してみた|検証|比べて|比べた|比較|朝|夜|外出|旅行|仕事|休日|不器用|時短|崩れ|塗った|塗って|つける|つけ方|仕込|とかす|巻け|香り|紅茶|ポーチ|乾燥|潤|ツヤ|束感|ベタ|べた|スティック|ブラシ|ミスト|ミルク|オイル|クリーム|セラム|リップ|ファンデ|マスカラ|パレット|アイロン|カール|ハンドクリーム|寝ぐせ|眉カラー",
    re.I,
)

FOREIGN_SCRIPT_RE = re.compile(r"[\u0900-\u097F\u0E00-\u0E7F\u0400-\u04FF\u0600-\u06FF\uAC00-\uD7AF]")

LOW_SIGNAL_HOOK_RE = re.compile(
    r"^(?:この\S+(?:めっちゃいい|凄すぎ|今までで一番|今までで1番)|これめっちゃえぐい|よく質問もらう|とさらで可愛すぎる|商品は本当にきちんと使えます|えっ\?\s*ないないない)"
)

ASR_FIXES: list[tuple[str, str]] = [
    ("主導 鼻毛カッタ", "手動鼻毛カッター"),
    ("ビーガン機", "美顔器"),
    ("美顔機", "美顔器"),
    ("鼻線用のEMS", "鼻専用のEMS"),
    ("肩に当たる部分は柔らかいシリコン", "肌に当たる部分は柔らかいシリコン"),
    ("両手が開くから", "両手が空くから"),
    ("バツエク", "マツエク"),
    ("紙そり", "カミソリ"),
    ("コリキーファンストのウクルクル", "クオリティファーストの大容量マスク"),
    ("エラゲカッター", "枝毛カッター"),
    ("メイッドデミリットを利用して", "メリットとデメリットを正直に"),
    ("経過だと", "定価だと"),
    ("タコウカンコンペ", "多幸感ほっぺ"),
    ("ツヤバッタンチーク", "ツヤ感チーク"),
    ("エレッキリフト", "エレキリフト"),
    ("束縛、ブライト", "速報！ブライト"),
    ("フォンの声に応えて", "ファンの声に応えて"),
    ("何? 引き上げた", "買ってあげた"),
    ("タイヤー前、オイルとか出てますか?", "ドライヤー前、オイルとかつけてますか？"),
    ("若干痛みが出てる", "若干傷みが出てる"),
    ("○○が痛んでいる", "○○が傷んでいる"),
    ("たまに入るくそがリペアで、今日の朝、写真を送っておらって", "たまに入るお客様のリペアで、今日の朝、写真を送ってもらって"),
    ("ここはブラウンなんだけど", "ココアブラウンなんだけど"),
    ("使いやそう", "使いやすそう"),
    ("グロースが苦手な人のために尽くなれた処方", "グロスが苦手な人のために作られた処方"),
    ("しっかり揺るおうのに", "しっかり潤うのに"),
    ("デイリー図解に", "デイリー使いに"),
    ("グルオレンジ", "グロウオレンジ"),
    ("青熊や茶熊をカバーする色素勢力が とにかくAVファンデの前に これ仕込むだけ", "青クマや茶クマをカバーする補正力がとにかく高くてファンデの前にこれ仕込むだけ"),
    ("小鼻の赤身や光角", "小鼻の赤みや口角"),
    ("干渉小島を目立たなくする 高能", "乾燥による小ジワを目立たなくする効能評価試験済み"),
    ("セダウンのクッションファンド", "セザンヌのクッションファンデ"),
    ("ツイヤバーあります", "ツヤ感あります"),
    ("カバー力もままあります", "カバー力もまあまああります"),
    ("ツイヤツイヤ", "ツヤツヤ"),
    ("新らしいDM", "辛辣なDM"),
    ("めっちゃ気も入ってってくる", "めっちゃ気合入ってる"),
    ("深い思いさせてしまいました", "不快な思いさせてしまいました"),
    ("今的には", "個人的には"),
    ("今も乾燥肌なんだけど", "自分も乾燥肌なんだけど"),
    ("【CTA】商品リンク誘導", "【購入案内】左下の商品リンクへ誘導"),
    ("CTAとして", "購入案内として"),
    ("で即フック", "で最初から目を止める"),
    ("即フック", "最初から目を止める"),
    ("商材", "商品"),
]


def normalize_asr_text(text: str) -> str:
    if not text:
        return ""
    out = text
    for wrong, right in ASR_FIXES:
        out = out.replace(wrong, right)
    return out.replace("商材", "商品")


def replace_shouzai_recursive(obj: Any) -> Any:
    if isinstance(obj, str):
        return obj.replace("商材", "商品")
    if isinstance(obj, list):
        return [replace_shouzai_recursive(item) for item in obj]
    if isinstance(obj, dict):
        return {k: replace_shouzai_recursive(v) for k, v in obj.items()}
    return obj


def clean_ocr_noise(text: str) -> str:
    if not text:
        return ""
    s = text.replace("[テロップOCR]", "").strip()
    if s in ("未検出", "なし", "不明"):
        return ""
    parts = [p.strip() for p in re.split(r"\s*/\s*|\n+|\|", s) if p.strip()]
    filtered: list[str] = []
    seen: set[str] = set()
    for p in parts:
        if "個人の感想" in p or "効果を保証" in p or len(p) <= 2:
            continue
        if re.search(r"[※●▶«»]|W{4,}|w{5,}", p):
            continue
        if re.fullmatch(r"[A-Za-z0-9\s.•_\-®]+", p):
            continue
        norm = re.sub(r"\s+", "", p.lower())
        if norm in seen:
            continue
        seen.add(norm)
        filtered.append(p)
    joined = " / ".join(filtered[:8])
    # Drop short garbled single-fragment transcripts that lack coherent Japanese words
    if len(joined) < 12 and not re.search(r"[ぁ-んァ-ヶ一-龠]{4,}", joined):
        return ""
    return joined


def trim_sentence_boundary(text: str, max_len: int) -> str:
    """Trim cleanly at a natural Japanese sentence/clause boundary without mid-word cutoffs."""
    s = re.sub(r"\s+", " ", (text or "")).strip()
    # Remove noisy disclaimer parentheticals or trailing bare 'pr' tokens from captions
    s = re.sub(r"[（(][^）)]*(?:個人の感想|使用感の感想|効果を保証)[^）)]*[）)]", "", s)
    s = re.sub(r"\s+\bpr\b$", "", s, flags=re.I).strip()
    if not s:
        return ""

    bracket_pairs = [("「", "」"), ("『", "』"), ("（", "）"), ("(", ")"), ("【", "】"), ("[", "]")]

    def strip_unclosed(val: str) -> str:
        out = val
        for op, cl in bracket_pairs:
            lo = out.rfind(op)
            lc = out.rfind(cl)
            if lo > lc and lo >= int(len(out) * 0.35):
                out = out[:lo].rstrip(" 、,／/|→")
        return out.rstrip("「『（([【").strip()

    if len(s) <= max_len:
        return strip_unclosed(s)

    sub = strip_unclosed(s[:max_len])
    min_cut = int(max_len * 0.5)
    closers = ("。", "！", "!", "？", "?", "」", "』", "）", ")", "】", "]")
    dividers = (" / ", "／", "→", "、", " ")

    best_idx = -1
    keep_delim = False
    for i in range(len(sub) - 1, min_cut - 1, -1):
        ch = sub[i]
        if ch in closers:
            # Avoid cutting right at decimal digits like '1.5' (only '.' has decimals; '。' is safe)
            best_idx = i + 1
            keep_delim = True
            break
    if best_idx < 0:
        for i in range(len(sub) - 1, min_cut - 1, -1):
            if sub[i] in dividers:
                best_idx = i
                keep_delim = False
                break

    if best_idx > 0:
        out = strip_unclosed(sub[:best_idx].strip())
        out = re.sub(r"(?:[0-9]+\)|[①-⑨]|[0-9]+)$", "", out).rstrip(" 、,／/|→「『（([【").strip()
        if not out:
            return ""
        ends_clean = keep_delim and out.endswith(closers)
        return out if ends_clean else (out + "…")

    out = strip_unclosed(sub)
    out = re.sub(r"(?:[0-9]+\)|[①-⑨]|[0-9]+)$", "", out).rstrip(" 、,／/|→「『（([【").strip()
    return out + "…" if out else ""


def is_clean_compliant_record(blob: str, caution: str = "") -> bool:
    if caution and HARD_PURGE_CAUTION_RE.search(caution):
        return False
    if HARD_PURGE_TEXT_RE.search(blob):
        return False
    return True


def classify_clean_format(
    blob: str,
    hook_speech: str,
    frame_hook: str,
    cleaned_tx: str,
    why_worked: str,
    blueprint: str,
    features: dict[str, Any],
    voice_ratio: float | None,
    duration_sec: float,
) -> str:
    low = blob.lower()
    # T4: Genuinely non-spoken short physical/visual demo (<= 25s, zero speech/narration in observation/transcript)
    voice_cue_blob = " ".join([frame_hook, why_worked])
    is_silent = (
        features.get("f_no_voice_music_only") is True
        or features.get("f_has_voice") is False
        or (voice_ratio is not None and voice_ratio == 0.0)
        or "説明声なし" in voice_cue_blob
        or "全編セリフなし" in voice_cue_blob
    )
    has_real_spoken_hook = bool(hook_speech) and not (
        features.get("f_has_voice") is False
        or (voice_ratio is not None and voice_ratio == 0.0)
        or "説明声なし" in voice_cue_blob
    )
    voice_cue_clean = re.sub(
        r"(?:説明声|説明の声|購入案内|購入先案内|音声での購入案内|明確な購入案内|話し声|会話や反応待ち)[^。、]*?(?:なし|ない)|説明はない",
        "",
        voice_cue_blob,
    )
    if (
        is_silent
        and (duration_sec <= 26.0 or duration_sec == 0.0)
        and not has_real_spoken_hook
        and not re.search(
            r"男性の声|女性の声|男性声|女性声|男性調|女性調|早口|語り|ナレ|喋|しゃべ|声を張|声を伸ば|驚き声|笑い声|読み上げ|問いながら|呼びかける|紹介|案内|告知|ささやく|話し|話す",
            voice_cue_clean,
        )
    ):
        return "T4_SILENT_DEMO"

    # T2: Prior-method friction / daily stopping incident -> switch story (STOP)
    if re.search(
        r"前は|今まで|ハサミで|クレンジングしても|サロンで買ってた|美容院|アイロンして|変えてから|乗り換え|うねり|カミソリで|立ってるだけで|損してた|無くなっちゃう|不器用な私も|リペア|乾燥しやすい|寝ぐせ直し|外出先で",
        blob,
    ):
        return "T2_STOP_SWITCH"

    # T3: Skeptic doubt verification / Q&A / 2-person dialogue (CHOOSE)
    if (
        features.get("f_objection_handled")
        or features.get("f_dialogue_or_story")
        or re.search(
            r"しみない|ゾワッと|本当に良いのかな|本当に変わるの|メリット・デメリット|正直|なんでみんな|練習しないと|半顔で試して|どーゆー構造|ボタンは何をするの|鏡越しに二人|嘘です|コメントが|検証|実験|試してみたい|比べてみました|どっちを選ぶ|思っていませんか|半信半疑",
            low,
        )
    ):
        return "T3_CHOOSE_VERIFY"

    # T1: Result-first / Vlog payoff (PAYOFF)
    return "T1_PAYOFF_VLOG"


def parse_mirror_timestamp(mirror_path: Path) -> str:
    if mirror_path.exists():
        head = mirror_path.read_text(encoding="utf-8", errors="ignore")[:500]
        m = re.search(r"最終更新:\s*([0-9\-: ]+JST)", head)
        if m:
            return m.group(1).strip()
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S JST")


def load_sqlite_map(sqlite_path: Path) -> dict[str, dict[str, Any]]:
    if not sqlite_path.exists():
        return {}
    conn = sqlite3.connect(str(sqlite_path))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    out: dict[str, dict[str, Any]] = {}
    for row in cur.execute("SELECT * FROM videos"):
        d = dict(row)
        out[str(d["id"])] = d
    conn.close()
    return out


def load_master_map(jsonl_path: Path, fallback_json_path: Path) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    if fallback_json_path.exists():
        fb = json.loads(fallback_json_path.read_text(encoding="utf-8"))
        for obj in fb.get("videos", []):
            out[str(obj["id"])] = obj
    if jsonl_path.exists():
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                out[str(obj["id"])] = obj
    return out


def parse_clean_ab_pairs(
    raw_videos: dict[str, dict[str, Any]],
    sqlite_map: dict[str, dict[str, Any]],
    master_map: dict[str, dict[str, Any]],
    clean_entry_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Return 100% clean, verified same-account A/B pairs whose winning side is in our clean catalog."""
    today_date = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date()
    verified_specs = [
        {
            "handle": "by_hana7",
            "win_id": "7715027594617441554",
            "lose_id": "7718000168267894023",
            "win_hook_override": "0〜2秒 手に塗ったツヤのある茶色と唇の小窓を重ね「可愛いブラウンリップ出てた新色18番、シアーな発色だから重たくなりすぎない」",
            "lose_hook_override": "保湿力めっちゃあるのに発色良くて最高すぎる！！",
            "key_diff": "他社品に入れ替えても成立する抽象絶賛（「保湿力あって発色最高」）を捨て、0秒で手と唇の実物色見せを出しながら「ブラウンは重く見える」という購入前の不安を先回り解消している。",
        },
        {
            "handle": "saki0507live",
            "win_id": "7715342771606916359",
            "lose_id": "7709292411838647559",
            "win_hook_override": "0〜3.2秒 開封しながら「クリームだけで済ませてたの損してた」",
            "lose_hook_override": "とにかくツヤ感がすごい美容液！海外で大バズりしていてやっとTikTokショップにも上陸",
            "key_diff": "同じスキンケア動画（28秒 vs 25秒）でも、「海外で大バズり」「とにかくツヤ感がすごい」の売り手紹介は16再生/日で止まる一方、開封しながら「クリームだけで済ませてたの損してた」と今の習慣の盲点から入ると日次再生が413.5倍に伸びる。",
        },
        {
            "handle": "m_kyna",
            "win_id": "7711908340363758868",
            "lose_id": "7720599156204588309",
            "win_hook_override": "横にライン引くだけで簡単にぷっくり涙袋爆誕するから忙しい朝とか重宝してる",
            "lose_hook_override": "コラボリップ4種類もあって正直選べなかった",
            "key_diff": "4種類を並べて結論が定まらないカタログ紹介よりも、「忙しい朝に横に1本ラインを引くだけ」と1動作×1場面の行動変化に絞った構成が日次再生27.4倍を獲得。",
        },
    ]

    def calc_metrics(vid: str) -> tuple[int, float, str]:
        if vid in clean_entry_map:
            ce = clean_entry_map[vid]
            return int(ce["views_per_day"]), float(ce["er_pct"]), str(ce["traffic_class"])
        v = raw_videos.get(vid, {})
        s = sqlite_map.get(vid, {})
        m = master_map.get(vid, {})
        views = int(v.get("views") or m.get("views") or s.get("views") or 0)
        likes = int(v.get("likes") or m.get("likes") or s.get("likes") or 0)
        comments = int(v.get("comments") or m.get("comments") or s.get("comments") or 0)
        shares = int(v.get("shares") or m.get("shares") or s.get("shares") or 0)
        pdate = str(v.get("postedAt") or m.get("posted_at") or s.get("posted_at") or "")[:10]
        age = max(1.0, float((today_date - dt.date.fromisoformat(pdate)).days)) if pdate else 14.0
        vpd = max(1, round(float(s.get("views_per_day") or m.get("views_per_day") or (views / age))))
        er = round(
            float(
                ((v.get("metrics") or {}).get("er_pct"))
                or m.get("like_rate_pct")
                or s.get("like_rate_pct")
                or ((likes + comments + shares) / max(1, views) * 100.0)
            ),
            2,
        )
        tc = str(m.get("traffic_class") or s.get("ai_traffic_verdict") or "Shop実績垢")
        return vpd, er, tc

    enriched: list[dict[str, Any]] = []
    for spec in verified_specs:
        wid = spec["win_id"]
        lid = spec["lose_id"]
        if wid not in clean_entry_map or lid not in raw_videos:
            continue
        win_url = clean_entry_map[wid].get("url") or f"https://www.tiktok.com/@{spec['handle']}/video/{wid}"
        lose_raw = raw_videos.get(lid) or {}
        lose_url = lose_raw.get("url") or f"https://www.tiktok.com/@{spec['handle']}/video/{lid}"
        win_dur = clean_entry_map[wid].get("duration_sec")
        lose_dur = float(lose_raw.get("durationSeconds") or 0)
        if "/photo/" in win_url or "/photo/" in lose_url or not win_dur or lose_dur <= 0:
            continue
        win_vpd, win_er, win_tc = calc_metrics(wid)
        lose_vpd, lose_er, lose_tc = calc_metrics(lid)
        enriched.append(
            {
                "pair_no": len(enriched) + 1,
                "handle": spec["handle"],
                "vpd_ratio": round(win_vpd / max(1, lose_vpd), 1),
                "win": {
                    "id": wid,
                    "url": win_url,
                    "views_per_day": win_vpd,
                    "like_rate_pct": win_er,
                    "traffic": win_tc,
                    "hook": normalize_asr_text(spec["win_hook_override"]).replace("商材", "商品"),
                },
                "lose": {
                    "id": lid,
                    "url": lose_url,
                    "views_per_day": lose_vpd,
                    "like_rate_pct": lose_er,
                    "traffic": lose_tc,
                    "hook": normalize_asr_text(spec["lose_hook_override"]).replace("商材", "商品"),
                },
                "key_diff": normalize_asr_text(spec["key_diff"]).replace("商材", "商品"),
            }
        )
    return enriched


def build_live_payload() -> dict[str, Any]:
    videos_path = VAULT_DATA_DIR / "videos.json"
    creators_path = VAULT_DATA_DIR / "creators.json"
    state_path = VAULT_DATA_DIR / "state.json"
    mirror_path = VAULT_DATA_DIR / "latest-mirror.md"
    sqlite_path = VAULT_DATA_DIR / "script_db.sqlite"
    master_jsonl = ANALYSIS_DIR / "master_100.jsonl"
    ab_pairs_json = ANALYSIS_DIR / "astra_ab_pairs.json"
    ab_brief_md = ANALYSIS_DIR / "astra_ab_brief.md"
    script_pairs_path = CONTENT_DATA_DIR / "script_pairs.v1.json"

    if not videos_path.exists():
        raise FileNotFoundError(f"Monid videos.json not found at {videos_path}")

    raw_videos: dict[str, dict[str, Any]] = json.loads(videos_path.read_text(encoding="utf-8"))
    creators: dict[str, Any] = (
        json.loads(creators_path.read_text(encoding="utf-8")) if creators_path.exists() else {}
    )
    state: dict[str, Any] = (
        json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    )
    sqlite_map = load_sqlite_map(sqlite_path)
    master_map = load_master_map(master_jsonl, WINNING_100_PATH)
    script_pairs = (
        json.loads(script_pairs_path.read_text(encoding="utf-8"))
        if script_pairs_path.exists()
        else {}
    )

    synced_at = parse_mirror_timestamp(mirror_path)

    vids_1m = [
        v
        for v in raw_videos.values()
        if (v.get("metrics") or {}).get("is_good")
        and (v.get("metrics") or {}).get("period") == "直近1ヶ月"
    ]
    vids_3m = [
        v
        for v in raw_videos.values()
        if (v.get("metrics") or {}).get("is_good")
        and (v.get("metrics") or {}).get("period") in ("直近1ヶ月", "直近2〜3ヶ月")
    ]

    today_date = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date()
    fresh_cutoff_str = (today_date - dt.timedelta(days=16)).isoformat()

    candidate_ids: set[str] = set()
    for v in vids_3m:
        candidate_ids.add(str(v["id"]))
    for vid, v in raw_videos.items():
        if int(v.get("views") or 0) >= 80000:
            candidate_ids.add(str(vid))
        elif str(v.get("postedAt") or "")[:10] >= fresh_cutoff_str and int(v.get("views") or 0) >= 1500:
            candidate_ids.add(str(vid))
    for vid in master_map:
        candidate_ids.add(vid)
    for vid, srow in sqlite_map.items():
        if srow.get("ai_analyzed") or srow.get("transcript"):
            candidate_ids.add(vid)

    merged_rows: list[dict[str, Any]] = []
    purged_non_compliant_count = 0

    for vid in candidate_ids:
        v = raw_videos.get(vid, {})
        s = sqlite_map.get(vid, {})
        m = master_map.get(vid, {})

        handle = (
            ((v.get("author") or {}).get("handle"))
            or m.get("handle")
            or s.get("handle")
            or ""
        ).lstrip("@")
        if not handle or handle in EXCLUDED_HANDLES:
            continue
        if s.get("ai_is_beauty_valid") == 0:
            continue

        views = int(v.get("views") or m.get("views") or s.get("views") or 0)
        likes = int(v.get("likes") or m.get("likes") or s.get("likes") or 0)
        comments = int(v.get("comments") or m.get("comments") or s.get("comments") or 0)
        shares = int(v.get("shares") or m.get("shares") or s.get("shares") or 0)
        posted_early = str(v.get("postedAt") or m.get("posted_at") or s.get("posted_at") or "")[:10]
        is_fresh_window = bool(posted_early and posted_early >= fresh_cutoff_str)
        min_views = 1500 if (is_fresh_window and vid not in master_map) else (3000 if vid in master_map else 9000)
        if views < min_views:
            continue

        caption = str(v.get("text") or m.get("caption") or s.get("caption") or "").strip()
        raw_tx_src = str(s.get("transcript") or v.get("transcript") or m.get("auto_sub") or "").strip()
        raw_tx = normalize_asr_text(raw_tx_src)
        cleaned_tx = clean_ocr_noise(raw_tx)
        frame_hook_early = normalize_asr_text(str(m.get("hook_text") or "").strip())
        if frame_hook_early and ("[テロップOCR]" in raw_tx_src or not s.get("transcript") or len(cleaned_tx) < 55):
            cleaned_tx = ""

        raw_hs = str(s.get("hook_speech") or "").strip()
        hook_speech = "" if "[テロップOCR]" in raw_hs else clean_ocr_noise(normalize_asr_text(raw_hs))
        if hook_speech and (
            len(hook_speech) < 12
            or "/" in hook_speech
            or re.fullmatch(r"[A-Za-z0-9\s/!！?？.,\-]+", hook_speech)
        ):
            hook_speech = ""
        hook_telop = clean_ocr_noise(normalize_asr_text(str(s.get("hook_telop") or "")))
        frame_hook = normalize_asr_text(str(m.get("hook_text") or "").strip())

        has_video_analysis = bool(frame_hook or hook_speech or hook_telop or cleaned_tx)
        is_fresh_caption_intake = False
        if not has_video_analysis:
            cap_clean = re.sub(r"#\S+", "", caption)
            cap_clean = re.sub(r"@\S+", "", cap_clean)
            cap_clean = re.sub(r"\s+", " ", cap_clean).strip()
            if CLEAN_CAPTION_WHITELIST_RE.search(cap_clean):
                primary_hook = trim_sentence_boundary(cap_clean.replace("\n", " "), 110)
                hook_source = "確認済み投稿文"
            else:
                dur_early = float(v.get("durationSeconds") or 0)
                jp_chars = len(re.findall(r"[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9fff]", cap_clean))
                if (
                    not is_fresh_window
                    or dur_early < 8
                    or dur_early > 65
                    or jp_chars < 16
                    or FOREIGN_SCRIPT_RE.search(caption)
                    or FRESH_CAPTION_EXTRA_NG_RE.search(caption)
                    or not FRESH_CONCRETE_SIGNAL_RE.search(cap_clean)
                ):
                    continue
                try:
                    age_early = max(1, (today_date - dt.date.fromisoformat(posted_early)).days)
                except ValueError:
                    continue
                vpd_early = views / age_early
                passes_fresh_bar = (
                    (age_early <= 2 and views >= 1500)
                    or (age_early <= 8 and views >= 4000 and vpd_early >= 800)
                    or (age_early <= 16 and views >= 12000 and vpd_early >= 1500)
                )
                if not passes_fresh_bar:
                    continue
                primary_hook = trim_sentence_boundary(cap_clean.replace("\n", " "), 110)
                hook_source = "最新確認済み投稿文"
                is_fresh_caption_intake = True
        else:
            primary_hook = trim_sentence_boundary(
                frame_hook
                or hook_speech
                or hook_telop
                or (cleaned_tx if cleaned_tx else ""),
                110,
            )
            hook_source = (
                "0.1秒実視聴観察"
                if (frame_hook and primary_hook.startswith(frame_hook[:15]))
                else "音声文字起こし"
                if hook_speech
                else "画面テロップOCR"
                if hook_telop
                else "音声/OCR抜粋"
            )

        if not primary_hook or len(primary_hook) < 10 or LOW_SIGNAL_HOOK_RE.search(primary_hook):
            continue

        blueprint = normalize_asr_text(
            str(s.get("ai_reusable_blueprint") or "").strip()
            or str(m.get("hypothesis") or "").strip()
        )
        why_worked = normalize_asr_text(
            str(s.get("ai_why_it_worked") or "").strip()
            or str(m.get("observation") or "").strip()
        )
        objection_note = normalize_asr_text(str(s.get("ai_objection_handling") or "").strip())

        full_blob = " ".join(
            [
                primary_hook,
                raw_tx_src,
                cleaned_tx,
                caption,
                why_worked,
                blueprint,
                objection_note,
                str(m.get("observation") or ""),
            ]
        )
        caution_raw = str(s.get("ai_compliance_caution") or "")
        if not is_clean_compliant_record(full_blob, caution_raw):
            purged_non_compliant_count += 1
            continue

        posted_raw = str(v.get("postedAt") or m.get("posted_at") or s.get("posted_at") or "")[:10]
        age_days = float(m.get("age_days") or 0)
        if posted_raw and re.match(r"^\d{4}-\d{2}-\d{2}$", posted_raw):
            try:
                pdate = dt.date.fromisoformat(posted_raw)
                age_days = max(1.0, float((today_date - pdate).days))
            except ValueError:
                age_days = max(1.0, age_days or 14.0)
        else:
            age_days = max(1.0, age_days or 14.0)

        vpd = round(float(s.get("views_per_day") or m.get("views_per_day") or (views / age_days)))
        er_pct = round(
            float(
                ((v.get("metrics") or {}).get("er_pct"))
                or m.get("like_rate_pct")
                or s.get("like_rate_pct")
                or ((likes + comments + shares) / max(1, views) * 100.0)
            ),
            2,
        )
        duration_sec = round(
            float(v.get("durationSeconds") or m.get("duration_sec") or s.get("duration_sec") or 0),
            1,
        )
        resolved_url = str(v.get("url") or m.get("url") or s.get("url") or f"https://www.tiktok.com/@{handle}/video/{vid}")
        # Hard-exclude /photo/ static carousels (duration_sec == 0 / None) from video benchmarks (FLOP_03)
        if "/photo/" in resolved_url or duration_sec <= 0:
            continue
        category = v.get("category") or m.get("category") or s.get("category") or "美容全般"
        period = (v.get("metrics") or {}).get("period") or (
            "直近1ヶ月" if age_days <= 31 else "直近2〜3ヶ月"
        )

        features = {
            k: m.get(k)
            for k in (
                "f_has_voice",
                "f_no_voice_music_only",
                "f_closeup_hook",
                "f_problem_visual",
                "f_ba_compare",
                "f_demo_usage",
                "f_dialogue_or_story",
                "f_price_offer",
                "f_objection_handled",
                "f_visual_cta",
            )
            if k in m
        }
        if not features and m.get("features"):
            features = m["features"]

        voice_ratio = m.get("voice_ratio")
        if voice_ratio is not None:
            try:
                voice_ratio = float(voice_ratio)
            except (TypeError, ValueError):
                voice_ratio = None

        vessel_id = classify_clean_format(
            full_blob,
            hook_speech,
            frame_hook,
            cleaned_tx,
            why_worked,
            blueprint,
            features,
            voice_ratio,
            duration_sec,
        )

        low_brand_blob = (caption + " " + primary_hook + " " + str(s.get("ai_product_name") or "")).lower()
        raw_bt = str(m.get("brand_tier") or "")
        if raw_bt == "既知・指名商材" or any(k in low_brand_blob for k in KNOWN_BRAND_KEYWORDS):
            brand_tier = "有名・定番商品"
        else:
            brand_tier = "新興・D2C商品"

        traffic_class = str(
            m.get("traffic_class")
            or s.get("ai_traffic_verdict")
            or s.get("traffic_signal")
            or ("Shop明記" if str(v.get("shop_confidence", "")).startswith("A") else "Shop実績垢")
        )
        product_guess = normalize_asr_text(str(s.get("ai_product_name") or "").strip()).replace("商材", "商品")

        shot_med_sec = m.get("shot_med_sec") or s.get("avg_cut_sec")
        if shot_med_sec is not None:
            try:
                shot_med_sec = round(float(shot_med_sec), 2)
            except (TypeError, ValueError):
                shot_med_sec = None

        prod_timing = str(m.get("prod_timing") or "").strip()

        richness_bonus = (
            (1.6 if (hook_speech or frame_hook) else 1.0)
            * (1.3 if blueprint else 1.0)
            * (1.35 if age_days <= 14 else (1.2 if period == "直近1ヶ月" else 1.0))
        )

        merged_rows.append(
            {
                "id": vid,
                "url": v.get("url") or m.get("url") or s.get("url") or f"https://www.tiktok.com/@{handle}/video/{vid}",
                "handle": handle,
                "posted_at": posted_raw,
                "period": period,
                "category": category,
                "vessel_id": vessel_id,
                "brand_tier": brand_tier,
                "traffic_class": traffic_class,
                "product_hint": product_guess,
                "views": views,
                "views_per_day": vpd,
                "likes": likes,
                "er_pct": er_pct,
                "duration_sec": duration_sec if duration_sec > 0 else None,
                "shot_med_sec": shot_med_sec,
                "prod_timing": prod_timing,
                "hook_text": normalize_asr_text(primary_hook).replace("商材", "商品"),
                "hook_source": hook_source,
                "transcript_excerpt": normalize_asr_text(trim_sentence_boundary(cleaned_tx, 220)).replace("商材", "商品") if cleaned_tx else "",
                "caption_excerpt": normalize_asr_text(trim_sentence_boundary(re.sub(r"#\S+", "", caption).replace("\n", " "), 130)).replace("商材", "商品"),
                "why_it_worked": normalize_asr_text(trim_sentence_boundary(why_worked, 230)).replace("商材", "商品") if why_worked else "",
                "objection_handling": normalize_asr_text(trim_sentence_boundary(objection_note, 190)).replace("商材", "商品") if objection_note else "",
                "reusable_blueprint": normalize_asr_text(trim_sentence_boundary(blueprint, 230)).replace("商材", "商品") if blueprint else "",
                "_rank_key": vpd * richness_bonus,
                "_is_fresh_caption": is_fresh_caption_intake,
            }
        )

    # Deduplicate near-identical fresh caption reposts (same handle + first 20 chars) and cap max 2 fresh caption entries per handle
    merged_rows.sort(key=lambda r: (0 if not r["_is_fresh_caption"] else 1, -r["_rank_key"], r["posted_at"]))
    deduped_rows: list[dict[str, Any]] = []
    seen_fresh_sig: set[tuple[str, str]] = set()
    fresh_handle_counts: dict[str, int] = {}
    for r in merged_rows:
        if r["_is_fresh_caption"]:
            sig = (r["handle"], re.sub(r"\s+", "", r["hook_text"])[:20])
            if sig in seen_fresh_sig:
                continue
            if fresh_handle_counts.get(r["handle"], 0) >= 2:
                continue
            seen_fresh_sig.add(sig)
            fresh_handle_counts[r["handle"]] = fresh_handle_counts.get(r["handle"], 0) + 1
        deduped_rows.append(r)
    merged_rows = deduped_rows
    merged_rows.sort(key=lambda r: -r["_rank_key"])

    # Balanced clean selection across T1..T4 up to 100 ultra-clean entries
    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    for fmt in CLEAN_FORMATS:
        fid = fmt["id"]
        f_matches = [r for r in merged_rows if r["vessel_id"] == fid]
        for r in f_matches[:22]:
            if r["id"] not in selected_ids:
                selected_ids.add(r["id"])
                selected.append(r)

    for r in merged_rows:
        if len(selected) >= 100:
            break
        if r["id"] not in selected_ids:
            selected_ids.add(r["id"])
            selected.append(r)

    selected.sort(key=lambda r: (-r["views_per_day"], -r["views"]))
    for r in selected:
        r.pop("_rank_key", None)
        r.pop("_is_fresh_caption", None)

    recent_14d_cutoff = (today_date - dt.timedelta(days=14)).isoformat()
    latest_entry_posted_at = max((str(r.get("posted_at") or "") for r in selected), default="")
    recent_14d_curated_count = sum(1 for r in selected if str(r.get("posted_at") or "") >= recent_14d_cutoff)

    vessel_counts = {
        f["id"]: sum(1 for r in selected if r["vessel_id"] == f["id"]) for f in CLEAN_FORMATS
    }

    # Also sanitize legacy winning_videos_100.json joining master_map + sqlite_map + raw_videos so zero hidden violations remain
    if WINNING_100_PATH.exists():
        w100 = json.loads(WINNING_100_PATH.read_text(encoding="utf-8"))
        orig_vids = w100.get("videos", [])
        clean_w100 = []
        for item in orig_vids:
            ivid = str(item.get("id") or "")
            ihandle = str(item.get("handle") or "").lstrip("@")
            if ihandle in EXCLUDED_HANDLES:
                continue
            sv = sqlite_map.get(ivid, {})
            rv = raw_videos.get(ivid, {})
            mv = master_map.get(ivid, {})
            joined_blob = " ".join(
                [
                    json.dumps(item, ensure_ascii=False),
                    str(mv.get("auto_sub") or ""),
                    str(mv.get("observation") or ""),
                    str(sv.get("transcript") or ""),
                    str(sv.get("hook_speech") or ""),
                    str(sv.get("hook_telop") or ""),
                    str(rv.get("text") or ""),
                ]
            )
            if is_clean_compliant_record(joined_blob, str(sv.get("ai_compliance_caution") or "")):
                sanitized_item = dict(item)
                for text_field in ("hook_text", "caption", "observation", "hypothesis", "auto_sub"):
                    if isinstance(sanitized_item.get(text_field), str):
                        sanitized_item[text_field] = normalize_asr_text(sanitized_item[text_field]).replace("商材", "商品")
                clean_w100.append(sanitized_item)
        w100["videos"] = clean_w100
        w100["valid_count"] = len(clean_w100)
        w100["purged_non_compliant"] = True
        WINNING_100_PATH.write_text(
            json.dumps(w100, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    clean_entry_map = {r["id"]: r for r in selected}
    clean_entry_by_url = {r["url"]: r for r in selected}
    clean_ab_pairs = parse_clean_ab_pairs(raw_videos, sqlite_map, master_map, clean_entry_map)

    # Keep script_pairs.v1.json views_per_day & fetched_at synchronized with live entries
    if script_pairs and script_pairs_path.exists():
        sp_changed = False
        if (script_pairs.get("source") or {}).get("fetched_at") != today_date.isoformat():
            script_pairs.setdefault("source", {})["fetched_at"] = today_date.isoformat()
            sp_changed = True
        for p in script_pairs.get("pairs", []):
            hu = str((p.get("higher") or {}).get("url") or "")
            if hu in clean_entry_by_url:
                live_vpd = int(clean_entry_by_url[hu]["views_per_day"])
                if p["higher"].get("views_per_day") != live_vpd:
                    p["higher"]["views_per_day"] = live_vpd
                    sp_changed = True
        for ex in script_pairs.get("exemplars", []):
            eu = str(ex.get("url") or "")
            if eu in clean_entry_by_url:
                live_vpd = int(clean_entry_by_url[eu]["views_per_day"])
                if ex.get("views_per_day") != live_vpd:
                    ex["views_per_day"] = live_vpd
                    sp_changed = True
        if sp_changed:
            script_pairs_path.write_text(
                json.dumps(script_pairs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )

    payload: dict[str, Any] = {
        "schema": "tiktok_shop_ai_os.winning_hooks_live.v1",
        "version": "9.0.0",
        "synced_at": synced_at,
        "clean_db_policy": "薬機法・景表法リスク、AI偽ビフォーアフター（Day経過の肌/歯消失）、身体的悩みの二人称名指し、挑発禁止フック、根拠不明セール煽りを含む動画および禁止型は同期時点でDBから完全除外済み（模倣禁止注記が必要なノイズ動画 0件）。",
        "source_provenance": {
            "monid_daily_collector": "~/VaultData/tiktok-shop-beauty-daily/videos.json",
            "monid_spreadsheet_url": state.get("spreadsheet_url")
            or "https://docs.google.com/spreadsheets/d/1__ps-1BpqcdVjVMiYTdsH6PtIDyJTfFc7SzkoZLgpaE/edit",
            "frame_level_watched_analysis": "outputs/2026-12-17_tiktok100_analysis/master_100.jsonl",
            "natural_ab_pairs": "outputs/2026-12-17_tiktok100_analysis/astra_ab_pairs.json（クリーン組のみ採用）",
        },
        "stats": {
            "total_collected_videos": len(raw_videos),
            "active_30d_winners": len(vids_1m),
            "active_90d_winners": len(vids_3m),
            "watched_frame_analyzed": 252,
            "purged_non_compliant_candidates": purged_non_compliant_count,
            "monitored_creators": len(creators),
            "curated_catalog_count": len(selected),
            "latest_entry_posted_at": latest_entry_posted_at,
            "recent_14d_curated_count": recent_14d_curated_count,
            "monid_daily_calls_used": (state.get("quota") or {}).get("daily_calls", 0),
            "vessel_distribution": vessel_counts,
        },
        "vessels": CLEAN_FORMATS,
        "controlled_script_pairs": replace_shouzai_recursive(
            [
                p
                for p in script_pairs.get("pairs", [])
                if "/photo/" not in str((p.get("higher") or {}).get("url") or "")
                and all("/photo/" not in str(l.get("url") or "") for l in (p.get("lower") or []))
            ]
        ),
        "spoken_exemplars": replace_shouzai_recursive(
            [
                ex
                for ex in script_pairs.get("exemplars", [])
                if "/photo/" not in str(ex.get("url") or "")
            ]
        ),
        "same_account_ab_pairs": replace_shouzai_recursive(clean_ab_pairs),
        "entries": selected,
    }
    return payload


def _extract_handle_from_row(row: dict[str, Any]) -> str:
    url = str(row.get("url") or "")
    m = re.search(r"/@([^/]+)/", url)
    if m:
        return m.group(1)
    author = row.get("author")
    if isinstance(author, dict):
        return str(author.get("uniqueId") or author.get("name") or "").lstrip("@")
    return str(author or "").lstrip("@")


def _extract_media_type(row: dict[str, Any]) -> str:
    url = str(row.get("url") or "")
    dur = int(row.get("durationSeconds") or 0)
    if "/photo/" in url or dur == 0:
        return "photo"
    return "video"


def build_win_loss_benchmarks_payload() -> dict[str, Any]:
    """Mine empirical >=100k winners vs <=300 dead flops separating /video/ from /photo/."""
    synced_at = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M JST")
    raw_path = VAULT_DATA_DIR / "videos.json"
    raw_videos: dict[str, dict[str, Any]] = {}
    if raw_path.exists():
        loaded = json.loads(raw_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            raw_videos = loaded

    ai_watched_map: dict[str, dict[str, Any]] = {}
    if AI_WATCHED_300_PATH.exists():
        for line in AI_WATCHED_300_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                vid = str(obj.get("動画ID") or "")
                if vid:
                    ai_watched_map[vid] = obj
            except Exception:
                continue

    rows = list(raw_videos.values())
    video_rows = [r for r in rows if _extract_media_type(r) == "video"]
    photo_rows = [r for r in rows if _extract_media_type(r) == "photo"]

    def enrich(vid: str, fallback: dict[str, Any]) -> dict[str, Any]:
        item = dict(fallback)
        rv = raw_videos.get(vid)
        if rv:
            item["id"] = vid
            item["handle"] = _extract_handle_from_row(rv) or item.get("handle", "")
            item["url"] = str(rv.get("url") or item.get("url") or "")
            item["views"] = int(rv.get("views") or item.get("views") or 0)
            item["duration_sec"] = int(rv.get("durationSeconds") or 0)
            item["media_type"] = _extract_media_type(rv)
            if not item.get("hook_or_caption"):
                item["hook_or_caption"] = str(rv.get("text") or "").replace("\n", " ").strip()[:140]
        ai_rec = ai_watched_map.get(vid)
        if ai_rec:
            item["ai_watched_observation"] = trim_sentence_boundary(str(ai_rec.get("観察") or ""), 180)
        return item

    four_winning_engines = [
        {
            "id": "E1_OFFER_SHOCK",
            "name": "確認済み特典・1個買うともう1個・セール衝撃直撃型",
            "duration_range_sec": [12, 16],
            "target_views": ">= 100,000〜250,000+ views",
            "when_to_use": "クライアント確認済みの公式特典（例：期間限定で1個の値段でもう1個ついてくる）や明確な価格ギャップがある場合。0.0秒から実物2個を映し12〜16秒で一気に切る。",
            "required_beats": [
                "0〜2s: 特典・お得感の驚愕1フレーズ＋実物2個/セットの視覚提示",
                "2〜5s: 確認済み公式特典の正確な提示（捏造・期限創作・禁止語ゼロ）",
                "5〜11s: 使用感の1動作実演＋本能的メリット＆2個使い分けの生活情景",
                "11〜15s: 期間限定の今動く理由＋左下公式リンクCTA",
            ],
            "empirical_examples": [
                enrich(
                    "7706070910213623046",
                    {
                        "id": "7706070910213623046",
                        "handle": "kai_mensbeauty",
                        "views": 212139,
                        "duration_sec": 13,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@kai_mensbeauty/video/7706070910213623046",
                        "hook_or_caption": "え、1個買うともう1個もらえるの？ さりげなく香るセンスウェアの練り香水。",
                        "structural_takeaway": "13秒超高速で1個購入→もう1個特典の衝撃を0秒直撃。余計な講釈を排して完視聴とCTRを両立。",
                    },
                ),
                enrich(
                    "7711989270088584500",
                    {
                        "id": "7711989270088584500",
                        "handle": "luuuna_beauty",
                        "views": 236709,
                        "duration_sec": 16,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@luuuna_beauty/video/7711989270088584500",
                        "hook_or_caption": "期間限定で1個買うと1個貰えるキャンペーン（16秒・構造参照のみ／禁止語は案件規約で除外）",
                        "structural_takeaway": "16秒尺で期間限定1+1オファーに1点集中。表現は必ず案件の公式表記・禁止語ルールへクリーン翻訳する。",
                    },
                ),
            ],
        },
        {
            "id": "E2_RIVAL_RANKING_1ST",
            "name": "複数比較・大量試用の末の1本指名型",
            "duration_range_sec": [18, 35],
            "target_views": ">= 100,000〜845,000+ views",
            "when_to_use": "単品スペックを語るより、複数本並べた比較棚・ランキング・従来品引退から『結局これ1本だけ残った』と指名できる場合。",
            "required_beats": [
                "0〜2.5s: 複数本並べた洗面所・棚の視覚フック⑰またはランキング比較導入",
                "2.5〜9s: 既存品を重ね塗り・使い分けしていた不満→この1本で済む新認知",
                "9〜16s: 実演＋正直な小不満1つで信頼ロック",
                "16〜24s: 本能が欲しがる仕上がり＋買う言い訳→左下公式リンク",
            ],
            "empirical_examples": [
                enrich(
                    "7717623917279497479",
                    {
                        "id": "7717623917279497479",
                        "handle": "kananananana777",
                        "views": 845752,
                        "duration_sec": 45,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@kananananana777/video/7717623917279497479",
                        "hook_or_caption": "みんなが使ってる香水はある？ 複数香水比較の中で練り香水センスウェアを指名",
                        "structural_takeaway": "複数品比較の文脈に置くことで『なぜこの1本か』の説得力とコメント議論を生む。",
                    },
                ),
                enrich(
                    "7713848256664587526",
                    {
                        "id": "7713848256664587526",
                        "handle": "yukintre",
                        "views": 835976,
                        "duration_sec": 35,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@yukintre/video/7713848256664587526",
                        "hook_or_caption": "1位は練り香水のセンスウェア 指でちょっと取って手首にのばすだけ",
                        "structural_takeaway": "ランキング比較の1位着地で単品紹介の広告臭を消し、83.5万再生を獲得。",
                    },
                ),
            ],
        },
        {
            "id": "E3_HUMAN_STORY_GAP",
            "name": "人間キャラの自虐・日常失敗ドラマ逆転Vlog型",
            "duration_range_sec": [20, 45],
            "target_views": ">= 500,000〜1,060,000+ views",
            "when_to_use": "手元・容器だけの商品カタログでは勝てない時。リアルな人物の自虐・育児や朝の詰み場面・生活空間のドラマから商品へ接続する。",
            "required_beats": [
                "0〜3s: 人物・生活空間のリアルな詰み場面や自虐の一言で物語へ引き込む",
                "3〜12s: 日常のリアルな摩擦を生活映像のまま見せて共感形成",
                "12〜22s: 商品導入で生活動作が変わった瞬間を実演",
                "22s〜: 本人の等身大の感想と左下公式リンク",
            ],
            "empirical_examples": [
                enrich(
                    "7698380647643024661",
                    {
                        "id": "7698380647643024661",
                        "handle": "kavkinman",
                        "views": 1060032,
                        "duration_sec": 44,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@kavkinman/video/7698380647643024661",
                        "hook_or_caption": "はじめて香水つけてみました。8年ぶりにお母さん以外の女性と話しました。",
                        "structural_takeaway": "圧倒的な人間味・自虐ストーリーで106万再生。商品スペック先行の業者感を完全払拭。",
                    },
                ),
                enrich(
                    "7717593028575202581",
                    {
                        "id": "7717593028575202581",
                        "handle": "atrise_no_kurashi",
                        "views": 557180,
                        "duration_sec": 24,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@atrise_no_kurashi/video/7717593028575202581",
                        "hook_or_caption": "立ってるだけで髪乾かせる時代きた。お風呂終わっても終わらない髪の毛問題",
                        "structural_takeaway": "お風呂後の育児リアル場面＋一発で生活が変わる画で55.7万再生。",
                    },
                ),
            ],
        },
        {
            "id": "E4_VISCERAL_PHYSICAL_DROP",
            "name": "言葉不要の極端な視覚ギャップ・本能シズル型（T4-B / T4-A）",
            "duration_range_sec": [11, 19],
            "target_views": ">= 100,000〜1,620,000+ views（または10万/日超）",
            "when_to_use": "ヘアケア・美容家電・メイク発色・掃除・食品など、説明ゼロで0.5秒の画と音（曲ドロップや物理シズル）だけで本能に刺さる商材。",
            "required_beats": [
                "0〜4.2s: 2カット強ビフォー（ホウキ毛先接写＋クシ引っかかり後ろ姿）＋😢、または0秒物理シズル",
                "4.2〜9.4s: 曲ドロップ＋rgb_flashで同一空間の圧倒的After＋😎、または無発話マクロ連続",
                "9.4〜11.4s: 商品ボトル正面＋上部白1行＋左下赤矢印2秒ホールド（条件注記常時表示）",
            ],
            "empirical_examples": [
                enrich(
                    "7716511382186888456",
                    {
                        "id": "7716511382186888456",
                        "handle": "chi_pu_pu",
                        "views": 39199,
                        "duration_sec": 12,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@chi_pu_pu/video/7716511382186888456",
                        "hook_or_caption": "T4-Bモデル：12秒・強Before→曲ドロップAfterの極端な視覚ギャップ",
                        "structural_takeaway": "12秒の短尺で説明を削ぎ落とし、強いBeforeとAfterの落差だけで完視聴とCTRを取る。",
                    },
                ),
                enrich(
                    "7713137227752164629",
                    {
                        "id": "7713137227752164629",
                        "handle": "tamukun_36",
                        "views": 1628618,
                        "duration_sec": 17,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@tamukun_36/video/7713137227752164629",
                        "hook_or_caption": "0〜2.1秒 視覚フック直撃の無発話・物理ビジュアル実演（10.3万/日）",
                        "structural_takeaway": "17秒・10.3万/日。説明より先に視覚変化のインパクトを置くT4-A/ビジュアル先行型。",
                    },
                ),
            ],
        },
    ]

    dead_flop_traps = [
        {
            "id": "FLOP_01_MINUS_ZERO_PASSIVE",
            "name": "マイナスゼロの守り訴求単独（買わなければ0円で解決する罠）",
            "empirical_views_range": "76〜155 views",
            "trigger_signals": [
                "どれくらいつけるのが正解",
                "つけすぎにならない",
                "つけすぎる失敗ない",
                "職場で思ったより匂って",
                "気まずくなって",
                "迷惑にならない",
                "邪魔にならない",
                "相手にはキツいかも",
            ],
            "why_it_dies": "『匂いすぎない・邪魔にならない・迷惑にならない』はそもそも買わなければ0円で解決するマイナスゼロの防御訴求。本能のプラス欲求・複数比較1位・確認済み特典衝撃のいずれも乗っていないと、初見FYPで財布も指も動かず100再生前後で即死する。",
            "remedy": "E1（確認済み1+1特典衝撃12〜15秒）・E2（複数比較1位指名）・E3（人間キャラ日常ドラマ）・E4（視覚ギャップ）のいずれかを主エンジンに据え、防御メリットは中盤の補足1行だけに落とす。",
            "empirical_examples": [
                enrich(
                    "7723170508547689749",
                    {
                        "id": "7723170508547689749",
                        "handle": "shiba_sele",
                        "views": 87,
                        "duration_sec": 19,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@shiba_sele/video/7723170508547689749",
                        "hook_or_caption": "出かける前の香水、何プッシュしてる？ その量、隣の人にはちょっとキツいかも",
                        "why_it_died": "『隣にキツいかも→調整しやすい』の守り訴求単独＋19秒パーツ動画で87再生即死。",
                    },
                ),
                enrich(
                    "7721680943387266356",
                    {
                        "id": "7721680943387266356",
                        "handle": "shiba_sele",
                        "views": 155,
                        "duration_sec": 17,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@shiba_sele/video/7721680943387266356",
                        "hook_or_caption": "香水って、どれくらいつけるのが正解かわからなくない？ つけすぎにならない。",
                        "why_it_died": "『つけすぎにならない』だけでは新規購入の強い理由にならず155再生で停止。",
                    },
                ),
            ],
        },
        {
            "id": "FLOP_02_PARTS_ONLY_MONOTONY_OVER_16S",
            "name": "手元・容器の単調接写のみで16秒超（業者カタログ離脱の罠）",
            "empirical_views_range": "76〜295 views",
            "trigger_signals": [
                "total_duration > 16.5s",
                "high_zoom_closeup_count >= 4 (zoom >= 1.8)",
                "zero lifestyle / human / multi-item comparison scene",
            ],
            "why_it_dies": "手元と単一容器のアップ（特に2倍超の無理な拡大クロップ）だけを人間・生活空間・複数品比較・前後変化なしで16.5秒超ダラダラ続けると、初見2秒で『アフィ業者のカタログ動画』と判定されてスワイプされる。",
            "remedy": "自社手元素材だけで勝負する場合は12〜16秒のE1高速オファー型（2缶フルフレーム提示・拡大クロップ最小限）へ圧縮するか、冒頭に生活空間・比較棚・人間ドラマカットをハイブリッド補完する。",
            "empirical_examples": [
                enrich(
                    "7723168661971750165",
                    {
                        "id": "7723168661971750165",
                        "handle": "shiba_sele",
                        "views": 109,
                        "duration_sec": 25,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@shiba_sele/video/7723168661971750165",
                        "hook_or_caption": "1個買ったのに、なぜか2個ある（25秒・手元説明長尺で失速）",
                        "why_it_died": "特典ネタがあっても手元説明だけで25秒に引き伸ばすと109再生で失速（対照：@kai_mensbeauty は同じ特典を13秒に圧縮して21.2万再生）。",
                    },
                ),
            ],
        },
        {
            "id": "FLOP_03_PHOTO_POEM_ON_VIDEO",
            "name": "写真スワイプ投稿（/photo/）の静かな1行コピーを動画へ誤流用",
            "empirical_views_range": "photo=131万再生 vs video誤流用=87〜155 views",
            "trigger_signals": [
                "url contains /photo/ or durationSeconds == 0",
                "static poetic 1-line copy reused as >18s video voiceover",
            ],
            "why_it_dies": "TikTokの `/photo/` カルーセル（例：`@kai_mensbeauty` 131.1万再生「香水って、隣でふわっと香るくらいがちょうどいい。」）は静止画スワイプ専用アルゴリズムで伸びている。その静かな1行ポエムをそのまま20秒超の手元動画ナレーションへ流用すると、動画フィードの2秒離脱テストで即死する。",
            "remedy": "ベンチマーク抽出時に `/video/`（`dur > 0`）と `/photo/`（`dur == 0`）を必ず分離し、動画制作では `/video/` の勝ち尺と勝ちエンジン（E1〜E4）だけを参照する。",
            "empirical_examples": [
                enrich(
                    "7718053982320528692",
                    {
                        "id": "7718053982320528692",
                        "handle": "kai_mensbeauty",
                        "views": 1311034,
                        "duration_sec": 0,
                        "media_type": "photo",
                        "url": "https://www.tiktok.com/@kai_mensbeauty/photo/7718053982320528692",
                        "hook_or_caption": "香水って、隣でふわっと香るくらいがちょうどいい。（※/photo/写真カルーセル・動画尺参考外）",
                        "why_it_died": "写真投稿としては131万再生だが、動画制作のベンチマークへ誤混入させると『静かなふわっと訴求動画』の量産事故を起こす。",
                    },
                ),
            ],
        },
        {
            "id": "FLOP_04_GENERIC_LECTURE_OPENING",
            "name": "手も人も動かない静止物撮り放置＋売り手の抽象挨拶導入（冒頭3.5秒実演ゼロの罠）",
            "empirical_views_range": "2〜106 views",
            "trigger_signals": [
                "opening_0_to_3_5s_all_handless_static_product_shots",
                "opening_5s_cuts < 3",
                "公式でのお買い物はコチラから",
                "絶対Tiktokshopで買うのがおすすめ",
                "〜でお困りの方も多いのではないでしょうか",
            ],
            "why_it_dies": "冒頭3.5秒間、手元実演も開封も人物アクションもなく静止した箱や瓶をダラダラ映し続けながら、売り手目線の抽象挨拶や解説調コピーを流すと初見0.5秒で広告判定され2〜106再生で即死する（※一方『もっと早く買っとけばよかった』『単品で買うのちょっと待って』『知らないと普通に損する』『バズり散らかしてるこれ気になってた人』等の口語フック自体は300万〜1,200万再生の勝ち動画で実稼働しており禁止しない）。",
            "remedy": "0.0秒から手元実演・両手提示・開封・肌塗布・比較棚・人物アクションのいずれかで動き出し、冒頭5.0秒以内に3カット以上（1.0〜1.4秒刻み）を切り替えて実視聴上位のタイムライン構造（TRACE_BP_01〜04）へ1:1準拠させる。",
            "empirical_examples": [
                enrich(
                    "7723444770135166229",
                    {
                        "id": "7723444770135166229",
                        "handle": "biyou.yano",
                        "views": 4,
                        "duration_sec": 23,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@biyou.yano/video/7723444770135166229",
                        "hook_or_caption": "過去一レベルの安さ！抽象売り手煽り＋23秒低テンポ（4再生）",
                        "why_it_died": "中身の実演驚きもカット密度もない23秒の抽象売り手テンプレで4再生即死。",
                    },
                ),
                enrich(
                    "7718940578033061140",
                    {
                        "id": "7718940578033061140",
                        "handle": "junko_uruoi_life",
                        "views": 2,
                        "duration_sec": 23,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@junko_uruoi_life/video/7718940578033061140",
                        "hook_or_caption": "カームセブン、TikTok Shopでセール中。お得なうちにチェックしてみてね。",
                        "why_it_died": "冒頭3.5秒の視覚実演も本音フックもない23秒お知らせ動画で2再生即死。",
                    },
                ),
                enrich(
                    "7723819041789529352",
                    {
                        "id": "7723819041789529352",
                        "handle": "sho.p.88",
                        "views": 3,
                        "duration_sec": 17,
                        "media_type": "video",
                        "url": "https://www.tiktok.com/@sho.p.88/video/7723819041789529352",
                        "hook_or_caption": "公式でのお買い物はコチラから。この商品はTiktokの推し商品にもなっています。",
                        "why_it_died": "手も人も動かない静止物撮り＋売り手定型案内のみで3再生即死。",
                    },
                ),
            ],
        },
    ]

    timeline_trace_blueprints = [
        {
            "id": "TRACE_BP_01_FAST_OFFER_15S",
            "name": "15秒高速オファー衝撃 1:1構造トレース（E1直撃・12〜14カット）",
            "winning_engine": "E1_OFFER_SHOCK",
            "duration_range_sec": [14.0, 16.5],
            "cuts_range": [12, 14],
            "median_shot_sec": [1.0, 1.2],
            "opening_5s_min_cuts": 4,
            "opening_0_to_3_5s_rule": "0.0秒から両手2個提示・開封・手元初動で動き出し、静止箱放置をゼロにする（0〜5秒に4カット以上）。",
            "second_by_second_skeleton": [
                "0.0–2.4s (2 cuts): 0.0秒から両手で実物2個を提示しながら強い口語フック（例：『単品で買うのちょっと待って』『これ知らないと普通に損する』）",
                "2.4–5.0s (2 cuts): 確認済み公式特典（1個の値段でもう1個等）を実物2個→フタ開封の連打で見せる",
                "5.0–10.2s (5 cuts): 生活身支度カット＋指すくい・塗布の1動作実演＋本音の弱点1行（★1〜2正直条件）",
                "10.2–13.0s (2 cuts): 外出前の生活動線＋2分割画面（layout:split_h）で2個使い分けの本能的ベネフィットを爆発させる",
                "13.0–15.5s (2 cuts): 2種セット正面→左下公式リンクからカート追加＋水平『ここから買えるよ』真っ直ぐ赤下矢印",
            ],
            "watched_references": [
                {
                    "id": "7713135509593148690",
                    "handle": "asu_kurashi",
                    "views_label": "513.8万再生 / 16s / 14カット / med 1.13s",
                    "url": "https://www.tiktok.com/@asu_kurashi/video/7713135509593148690",
                    "role": "16秒・14カット・中央値1.13秒の高速オファー＆疑問先回り回収のタイムライン母型",
                },
                {
                    "id": "7706070910213623046",
                    "handle": "kai_mensbeauty",
                    "views_label": "21.2万再生 / 13s",
                    "url": "https://www.tiktok.com/@kai_mensbeauty/video/7706070910213623046",
                    "role": "センスウェア1+1特典を13秒超高速で切った実測勝者",
                },
                {
                    "id": "7717288391649332488",
                    "handle": "gadget_king01",
                    "views_label": "med 0.765s / 冒頭5秒に6カット",
                    "url": "https://www.tiktok.com/@gadget_king01/video/7717288391649332488",
                    "role": "0秒ふた正面→1s手首塗布→1.6sつまみ→2.3s箱→3s取出→3.8s開封の練り香水系超高速カット母型",
                },
            ],
        },
        {
            "id": "TRACE_BP_02_SWITCH_REGRET_20S",
            "name": "20秒後悔乗り換え・1本指名 1:1構造トレース（E2直撃・13〜16カット）",
            "winning_engine": "E2_RIVAL_RANKING_1ST",
            "duration_range_sec": [18.0, 21.5],
            "cuts_range": [13, 16],
            "median_shot_sec": [1.1, 1.4],
            "opening_5s_min_cuts": 4,
            "opening_0_to_3_5s_rule": "0.0秒から肌への滴下・塗布など生きた質感アクション＋『もっと早く買っとけばよかった』の本音後悔で即停止し、3.5秒以内に比較棚・乗り換え実演へ直結する。",
            "second_by_second_skeleton": [
                "0.0–5.0s (4 cuts): 0.0秒生質感アップ＋『正直もっと早く買っとけばよかった』→バズ商品への本音警戒→大量並べ比較棚→『これ1本で大正解だった』",
                "5.0–11.8s (5 cuts): 濃厚ドロップ接写→肌なじみ触感反転→朝すぐメイクいける行動変化→ボトルラベル接写で成分同居の新認知→無臭で手が伸びる納得",
                "11.8–16.6s (3 cuts): ★1〜2の正直な小不満（スポイト・出しすぎ）→夜2滴・朝1滴のリアル運用→翌朝もっちりの本能ベネフィット",
                "16.6–20.5s (3 cuts): 公式実績への本音納得→active肌カットで間延び防止→ボトル正面＋左下公式リンクからカート追加",
            ],
            "watched_references": [
                {
                    "id": "7697468444173733141",
                    "handle": "urayari492",
                    "views_label": "852.3万再生 / med 1.4s",
                    "url": "https://www.tiktok.com/@urayari492/video/7697468444173733141",
                    "role": "従来品後悔→『大正解』着地→実演→洗面台→左下カート案内の852万再生母型",
                },
                {
                    "id": "7717262861323570433",
                    "handle": "hapiko_beauty",
                    "views_label": "363.8万再生 / med 1.0s / 冒頭5秒に6カット",
                    "url": "https://www.tiktok.com/@hapiko_beauty/video/7717262861323570433",
                    "role": "0.0秒塗布開始→0.6s2本持ち→1.6s実演の0秒実演×1.0秒刻み母型",
                },
                {
                    "id": "7717223270948277511",
                    "handle": "sana_bihada",
                    "views_label": "8.8万再生（Calm-7）/ med 0.93s",
                    "url": "https://www.tiktok.com/@sana_bihada/video/7717223270948277511",
                    "role": "カームセブン実測勝ち動画：0〜0.9s瓶傾け→0.9〜1.6s箱瓶→1.6〜3.6sスポイト→3.6〜4.5s滴下→4.5〜5.8s塗り広げ",
                },
            ],
        },
        {
            "id": "TRACE_BP_03_TWO_PERSON_BANTER_22S",
            "name": "22秒2人掛け合い・距離感リアリズム 1:1構造トレース（E3直撃・13〜17カット）",
            "winning_engine": "E3_HUMAN_STORY_GAP",
            "duration_range_sec": [18.0, 25.0],
            "cuts_range": [13, 17],
            "median_shot_sec": [1.2, 1.7],
            "opening_5s_min_cuts": 3,
            "opening_0_to_3_5s_rule": "0.0〜2.7秒でオフスクリーンの身近な相手のツッコミ声が被り、マイク距離差（撮影側近く・被写体やや遠く）で広告臭を完全に消す。",
            "second_by_second_skeleton": [
                "0.0–4.5s (3 cuts): オフスクリーン相手の素のツッコミ被せ＋被写体の無防備な反応から即開始",
                "4.5–13.5s (6 cuts): 生活空間（洗面台・食卓）で2人の掛け合いを続けながら実演検証と体感ギャップを見せる",
                "13.5–19.0s (4 cuts): 効果音で会話を切り替え、本音の弱点と使いやすさを率直に共有",
                "19.0–23.0s (3 cuts): 容器を手渡す日常の余韻→曲と左下赤下矢印で自然に切る",
            ],
            "watched_references": [
                {
                    "id": "7716438728054410503",
                    "handle": "hachimichi59",
                    "views_label": "565.8万再生 / 2人掛け合い母型",
                    "url": "https://www.tiktok.com/@hachimichi59/video/7716438728054410503",
                    "role": "2.7秒で身内の声が被る距離感リアリズム＋洗面台会話＋手渡し余韻の565万再生母型",
                },
            ],
        },
        {
            "id": "TRACE_BP_04_BEAT_DROP_BA_12S",
            "name": "12秒2カット強ビフォー×曲ドロップBA 1:1構造トレース（E4直撃・5カット）",
            "winning_engine": "E4_VISCERAL_PHYSICAL_DROP",
            "duration_range_sec": [11.0, 14.0],
            "cuts_range": [5, 6],
            "median_shot_sec": [2.0, 2.5],
            "opening_5s_min_cuts": 2,
            "opening_0_to_3_5s_rule": "ナレーション声ゼロ。0〜2.1s超接写強Before＋2.1〜4.2s全体Beforeの2カット＋中央😢で落差を最大化し、4.2s曲ドロップ＋rgb_flashでAfter＋😎へ反転させる。",
            "second_by_second_skeleton": [
                "0.0–2.1s (Cut 1): 対象部位を画面65%以上に寄せた赤裸々Before超接写＋中央😢＋左上3行legal_note",
                "2.1–4.2s (Cut 2): 全体・動作（クシ引っかかり等）の2カット目強Before＋中央😢継続",
                "4.2–9.4s (Cuts 3–4): 曲ドロップ同期 rgb_flash で同一空間の水光まとまりAfter2カット＋中央😎",
                "9.4–11.4s (Cut 5): 商品ボトル正面＋上部水平1行白文字＋真っ直ぐ赤下矢印2秒無言ホールド",
            ],
            "watched_references": [
                {
                    "id": "7716511382186888456",
                    "handle": "chi_pu_pu",
                    "views_label": "3.9万再生 / 12s / 曲ドロップBA母型",
                    "url": "https://www.tiktok.com/@chi_pu_pu/video/7716511382186888456",
                    "role": "12秒・強Before→曲ドロップAfterのT4-B基本タイムライン",
                },
                {
                    "id": "7713137227752164629",
                    "handle": "tamukun_36",
                    "views_label": "162.8万再生 / 17s / med 1.07s",
                    "url": "https://www.tiktok.com/@tamukun_36/video/7713137227752164629",
                    "role": "4.4秒の歌声転換に映像変化を同期する曲ドロップビジュアル母型",
                },
            ],
        },
    ]

    category_benchmarks = {
        "fragrance_body": {
            "label": "香水・練り香水・ボディケア",
            "keywords": ["センスウェア", "MAGINA", "練り香水", "香水", "ホワイトムスク", "ベルガモット", "ボディ"],
            "viable_engines": ["E1_OFFER_SHOCK", "E2_RIVAL_RANKING_1ST", "E3_HUMAN_STORY_GAP"],
            "top_winners": [
                enrich(
                    "7698380647643024661",
                    {
                        "id": "7698380647643024661",
                        "handle": "kavkinman",
                        "views": 1060032,
                        "duration_sec": 44,
                        "media_type": "video",
                        "winning_engine": "E3_HUMAN_STORY_GAP",
                        "url": "https://www.tiktok.com/@kavkinman/video/7698380647643024661",
                        "hook_or_caption": "はじめて香水つけてみました。8年ぶりにお母さん以外の女性と話しました。",
                        "structural_takeaway": "自虐人間ドラマVlog。香りという不可視商材を人間キャラの変化物語で106万再生。",
                    },
                ),
                enrich(
                    "7717623917279497479",
                    {
                        "id": "7717623917279497479",
                        "handle": "kananananana777",
                        "views": 845752,
                        "duration_sec": 45,
                        "media_type": "video",
                        "winning_engine": "E2_RIVAL_RANKING_1ST",
                        "url": "https://www.tiktok.com/@kananananana777/video/7717623917279497479",
                        "hook_or_caption": "みんなが使ってる香水はある？ 複数香水比較でセンスウェア指名",
                        "structural_takeaway": "複数香水の比較文脈で84.5万再生。",
                    },
                ),
                enrich(
                    "7713848256664587526",
                    {
                        "id": "7713848256664587526",
                        "handle": "yukintre",
                        "views": 835976,
                        "duration_sec": 35,
                        "media_type": "video",
                        "winning_engine": "E2_RIVAL_RANKING_1ST",
                        "url": "https://www.tiktok.com/@yukintre/video/7713848256664587526",
                        "hook_or_caption": "1位は練り香水のセンスウェア 指でちょっと取って手首にのばすだけ",
                        "structural_takeaway": "ランキング1位指名で83.5万再生。",
                    },
                ),
                enrich(
                    "7711989270088584500",
                    {
                        "id": "7711989270088584500",
                        "handle": "luuuna_beauty",
                        "views": 236709,
                        "duration_sec": 16,
                        "media_type": "video",
                        "winning_engine": "E1_OFFER_SHOCK",
                        "url": "https://www.tiktok.com/@luuuna_beauty/video/7711989270088584500",
                        "hook_or_caption": "期間限定で1個買うともう1個もらえる特典衝撃（16秒・禁止語除外して構造のみ参照）",
                        "structural_takeaway": "16秒高速オファー衝撃で23.6万再生。",
                    },
                ),
                enrich(
                    "7706070910213623046",
                    {
                        "id": "7706070910213623046",
                        "handle": "kai_mensbeauty",
                        "views": 212139,
                        "duration_sec": 13,
                        "media_type": "video",
                        "winning_engine": "E1_OFFER_SHOCK",
                        "url": "https://www.tiktok.com/@kai_mensbeauty/video/7706070910213623046",
                        "hook_or_caption": "え、1個買うともう1個もらえるの？ さりげなく香るセンスウェアの練り香水。",
                        "structural_takeaway": "自社手元素材で最再現性が高い13秒オファー直撃モデル（21.2万再生）。",
                    },
                ),
            ],
            "photo_carousels_excluded_from_video_pacing": [
                enrich(
                    "7718053982320528692",
                    {
                        "id": "7718053982320528692",
                        "handle": "kai_mensbeauty",
                        "views": 1311034,
                        "duration_sec": 0,
                        "media_type": "photo",
                        "url": "https://www.tiktok.com/@kai_mensbeauty/photo/7718053982320528692",
                        "hook_or_caption": "香水って、隣でふわっと香るくらいがちょうどいい。",
                        "structural_takeaway": "写真カルーセル（/photo/）専用ヒット。動画尺・動画ナレーションには流用禁止。",
                    },
                ),
            ],
            "dead_flops": [
                enrich(
                    "7723444770135166229",
                    {
                        "id": "7723444770135166229",
                        "handle": "biyou.yano",
                        "views": 4,
                        "duration_sec": 23,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@biyou.yano/video/7723444770135166229",
                        "hook_or_caption": "過去一レベルの安さ！今バズりまくってる練り香水のセンスウェア",
                        "why_it_died": "抽象煽りテンプレ＋23秒長尺で4再生。",
                    },
                ),
                enrich(
                    "7723170508547689749",
                    {
                        "id": "7723170508547689749",
                        "handle": "shiba_sele",
                        "views": 87,
                        "duration_sec": 19,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_01_MINUS_ZERO_PASSIVE",
                        "url": "https://www.tiktok.com/@shiba_sele/video/7723170508547689749",
                        "hook_or_caption": "出かける前の香水、何プッシュしてる？ その量、隣の人にはちょっとキツいかも",
                        "why_it_died": "マイナスゼロの守り訴求単独＋19秒パーツ接写で87再生。",
                    },
                ),
                enrich(
                    "7723157575881067784",
                    {
                        "id": "7723157575881067784",
                        "handle": "oneone_life0",
                        "views": 88,
                        "duration_sec": 17,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@oneone_life0/video/7723157575881067784",
                        "hook_or_caption": "人に会う前に香水つけてる人、ちょっと待って そのシュッ、相手にはキツいかも",
                        "why_it_died": "『ちょっと待って』説教＋守り訴求で88再生。",
                    },
                ),
                enrich(
                    "7723166619861536020",
                    {
                        "id": "7723166619861536020",
                        "handle": "shiba_sele",
                        "views": 106,
                        "duration_sec": 17,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@shiba_sele/video/7723166619861536020",
                        "hook_or_caption": "香水、まだシュッてしてるの？ これからの匂わせ方は「塗る」！",
                        "why_it_died": "売り手説教フックで106再生。",
                    },
                ),
                enrich(
                    "7721680943387266356",
                    {
                        "id": "7721680943387266356",
                        "handle": "shiba_sele",
                        "views": 155,
                        "duration_sec": 17,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_01_MINUS_ZERO_PASSIVE",
                        "url": "https://www.tiktok.com/@shiba_sele/video/7721680943387266356",
                        "hook_or_caption": "香水って、どれくらいつけるのが正解かわからなくない？ つけすぎにならない。",
                        "why_it_died": "買わなければ0円で解決する『つけすぎにならない』守り訴求単独で155再生。",
                    },
                ),
            ],
        },
        "skincare_serum": {
            "label": "スキンケア・美容液",
            "keywords": ["カームセブン", "KINUI", "美容液", "スキンケア", "化粧水", "クリーム", "PDRN"],
            "viable_engines": ["E2_RIVAL_RANKING_1ST", "E3_HUMAN_STORY_GAP", "E1_OFFER_SHOCK"],
            "top_winners": [
                enrich(
                    "7715387462675139846",
                    {
                        "id": "7715387462675139846",
                        "handle": "aisa.1029",
                        "views": 5528953,
                        "duration_sec": 51,
                        "media_type": "video",
                        "winning_engine": "E3_HUMAN_STORY_GAP",
                        "url": "https://www.tiktok.com/@aisa.1029/video/7715387462675139846",
                        "hook_or_caption": "寝坊した日もスキンケアのあとこれ塗るだけでベース終わるの助かりすぎる",
                        "structural_takeaway": "朝の寝坊というリアル生活場面×1本完了の行動変化で552万再生。",
                    },
                ),
                enrich(
                    "7710073762946747656",
                    {
                        "id": "7710073762946747656",
                        "handle": "kota_cosme",
                        "views": 704026,
                        "duration_sec": 24,
                        "media_type": "video",
                        "winning_engine": "E2_RIVAL_RANKING_1ST",
                        "url": "https://www.tiktok.com/@kota_cosme/video/7710073762946747656",
                        "hook_or_caption": "従来2色パレットの不満を解決する1本指名・新認知型",
                        "structural_takeaway": "比較相手へのリアル不満から新構造へ転換して70.4万再生。",
                    },
                ),
            ],
            "photo_carousels_excluded_from_video_pacing": [],
            "dead_flops": [
                enrich(
                    "7718940578033061140",
                    {
                        "id": "7718940578033061140",
                        "handle": "junko_uruoi_life",
                        "views": 2,
                        "duration_sec": 23,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_02_PARTS_ONLY_MONOTONY_OVER_16S",
                        "url": "https://www.tiktok.com/@junko_uruoi_life/video/7718940578033061140",
                        "hook_or_caption": "カームセブン、TikTok Shopでセール中。お得なうちにチェックしてみてね。",
                        "why_it_died": "感情フックも比較も実演驚きもない23秒お知らせ動画で2再生即死。",
                    },
                ),
                enrich(
                    "7715467344344026374",
                    {
                        "id": "7715467344344026374",
                        "handle": "soi_beautysalon",
                        "views": 4,
                        "duration_sec": 21,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@soi_beautysalon/video/7715467344344026374",
                        "hook_or_caption": "絶対Tiktokshopで買うのがおすすめ！",
                        "why_it_died": "理由ゼロの売り手おすすめ連呼＋21秒で4再生即死。",
                    },
                ),
            ],
        },
        "haircare_appliance": {
            "label": "ヘアケア・美容家電",
            "keywords": ["ダーマユー", "Derma:U", "TYMO", "シャンプー", "ヘアケア", "ドライヤー", "アイロン"],
            "viable_engines": ["E4_VISCERAL_PHYSICAL_DROP", "E3_HUMAN_STORY_GAP", "E2_RIVAL_RANKING_1ST"],
            "top_winners": [
                enrich(
                    "7707562353516088583",
                    {
                        "id": "7707562353516088583",
                        "handle": "remi...chan",
                        "views": 3089712,
                        "duration_sec": 13,
                        "media_type": "video",
                        "winning_engine": "E4_VISCERAL_PHYSICAL_DROP",
                        "url": "https://www.tiktok.com/@remi...chan/video/7707562353516088583",
                        "hook_or_caption": "Derma:U 美容液シャンプー＆トリートメント Before→曲ドロップ水光ツヤ髪After（T4-B 13秒）",
                        "structural_takeaway": "13秒・曲ドロップ同期の前後視覚落差（T4-B）で308.9万再生。必ずブロー併用注記を添える。",
                    },
                ),
                enrich(
                    "7713137227752164629",
                    {
                        "id": "7713137227752164629",
                        "handle": "tamukun_36",
                        "views": 1628618,
                        "duration_sec": 17,
                        "media_type": "video",
                        "winning_engine": "E4_VISCERAL_PHYSICAL_DROP",
                        "url": "https://www.tiktok.com/@tamukun_36/video/7713137227752164629",
                        "hook_or_caption": "4.4秒の歌声転換に視覚変化を同期する曲ドロップビジュアル（162.8万再生 / 17秒）",
                        "structural_takeaway": "曲ドロップ転換と強い視覚変化の同期で162.8万再生。",
                    },
                ),
                enrich(
                    "7717593028575202581",
                    {
                        "id": "7717593028575202581",
                        "handle": "atrise_no_kurashi",
                        "views": 557180,
                        "duration_sec": 24,
                        "media_type": "video",
                        "winning_engine": "E3_HUMAN_STORY_GAP",
                        "url": "https://www.tiktok.com/@atrise_no_kurashi/video/7717593028575202581",
                        "hook_or_caption": "立ってるだけで髪乾かせる時代きた。お風呂後の子どもの髪問題",
                        "structural_takeaway": "人間・育児生活のリアル困りごと＋両手解放の画で55.7万再生。",
                    },
                ),
            ],
            "photo_carousels_excluded_from_video_pacing": [],
            "dead_flops": [
                enrich(
                    "7718640174116179206",
                    {
                        "id": "7718640174116179206",
                        "handle": "kansaiburarisanpo",
                        "views": 3,
                        "duration_sec": 30,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@kansaiburarisanpo/video/7718640174116179206",
                        "hook_or_caption": "コテを使うとき、首や耳を火傷しそうになってヒヤッとしたことありませんか？",
                        "why_it_died": "『〜ありませんか？』の外野パンフレット導入＋30秒長尺で3再生即死。",
                    },
                ),
                enrich(
                    "7723786455394290965",
                    {
                        "id": "7723786455394290965",
                        "handle": "mikity_beauty",
                        "views": 16,
                        "duration_sec": 26,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@mikity_beauty/video/7723786455394290965",
                        "hook_or_caption": "ストレートヘアにしたいけどアイロン苦手な人に超おすすめ！",
                        "why_it_died": "『〜な人に超おすすめ』の業者テンプレ＋26秒で16再生即死。",
                    },
                ),
            ],
        },
        "makeup_color": {
            "label": "メイク・リップ・チーク",
            "keywords": ["リップ", "チーク", "ファンデ", "メイク", "ティント", "涙袋", "コンシーラー"],
            "viable_engines": ["E4_VISCERAL_PHYSICAL_DROP", "E1_OFFER_SHOCK", "E2_RIVAL_RANKING_1ST"],
            "top_winners": [
                enrich(
                    "7713137227752164629",
                    {
                        "id": "7713137227752164629",
                        "handle": "tamukun_36",
                        "views": 1628618,
                        "duration_sec": 17,
                        "media_type": "video",
                        "winning_engine": "E4_VISCERAL_PHYSICAL_DROP",
                        "url": "https://www.tiktok.com/@tamukun_36/video/7713137227752164629",
                        "hook_or_caption": "0秒視覚インパクト実演（162.8万再生 / 10.3万/日 / 17秒）",
                        "structural_takeaway": "視覚の引きの強さ一点突破で162.8万再生。",
                    },
                ),
                enrich(
                    "7699498244698688789",
                    {
                        "id": "7699498244698688789",
                        "handle": "_2ji_shinmamanichijo_",
                        "views": 1491144,
                        "duration_sec": 20,
                        "media_type": "video",
                        "winning_engine": "E4_VISCERAL_PHYSICAL_DROP",
                        "url": "https://www.tiktok.com/@_2ji_shinmamanichijo_/video/7699498244698688789",
                        "hook_or_caption": "油のみ取ってくれて水分は残してくれるの優秀すぎるしどーゆー構造？？",
                        "structural_takeaway": "一目で分かる物理現象×素人本音の驚きで149万再生。",
                    },
                ),
            ],
            "photo_carousels_excluded_from_video_pacing": [],
            "dead_flops": [
                enrich(
                    "7718941231316847890",
                    {
                        "id": "7718941231316847890",
                        "handle": "biyou_patrol",
                        "views": 2,
                        "duration_sec": 24,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@biyou_patrol/video/7718941231316847890",
                        "hook_or_caption": "まつ毛美容液買うなら今 ブラシの形状が塗りやすい 激推し！",
                        "why_it_died": "『買うなら今・激推し』の売り手連呼＋24秒で2再生。",
                    },
                ),
            ],
        },
        "gadget_daily_food": {
            "label": "ガジェット・日用品・食品・キッチン",
            "keywords": ["ガジェット", "日用品", "鼻毛", "充電器", "モバイルバッテリー", "餃子", "食品", "キッチン"],
            "viable_engines": ["E2_RIVAL_RANKING_1ST", "E4_VISCERAL_PHYSICAL_DROP", "E3_HUMAN_STORY_GAP"],
            "top_winners": [
                enrich(
                    "7697468444173733141",
                    {
                        "id": "7697468444173733141",
                        "handle": "urayari492",
                        "views": 8523404,
                        "duration_sec": 26,
                        "media_type": "video",
                        "winning_engine": "E2_RIVAL_RANKING_1ST",
                        "url": "https://www.tiktok.com/@urayari492/video/7697468444173733141",
                        "hook_or_caption": "前はハサミで鼻毛を切ってたんですけど危険だし綺麗に切れない→手動カッターで解決",
                        "structural_takeaway": "従来手段（ハサミ）のリアルな危険・不便からの乗り換え1動作実演で852万再生。",
                    },
                ),
            ],
            "photo_carousels_excluded_from_video_pacing": [],
            "dead_flops": [
                enrich(
                    "7723819041789529352",
                    {
                        "id": "7723819041789529352",
                        "handle": "sho.p.88",
                        "views": 3,
                        "duration_sec": 17,
                        "media_type": "video",
                        "flop_trap_id": "FLOP_04_GENERIC_LECTURE_OPENING",
                        "url": "https://www.tiktok.com/@sho.p.88/video/7723819041789529352",
                        "hook_or_caption": "公式でのお買い物はコチラから。この商品はTiktokの推し商品にもなっています。",
                        "why_it_died": "業者案内定型文のみで3再生即死。",
                    },
                ),
            ],
        },
    }

    for _cat_val in category_benchmarks.values():
        _cat_val["top_winners"] = [
            w for w in (_cat_val.get("top_winners") or []) if int(w.get("views") or 0) >= 100000
        ]

    return {
        "schema": "tiktok_shop_ai_os.win_loss_benchmarks.v1",
        "version": "14.0.0",
        "synced_at": synced_at,
        "dataset_stats": {
            "total_records_mined": len(rows),
            "video_records": len(video_rows),
            "photo_carousel_records": len(photo_rows),
            "ai_watched_300_records": len(ai_watched_map),
            "source_videos_json": "~/VaultData/tiktok-shop-beauty-daily/videos.json",
            "source_ai_watched_jsonl": "~/Documents/Obsidian Vault/outputs/2026-12-16_tiktok1038/AI詳細確認済.jsonl",
        },
        "media_type_separation_rule": "TikTokの /photo/ 写真スワイプ投稿（durationSeconds==0）は静止画アルゴリズムで伸びており動画尺・動画台本の参考外。必ず /video/（durationSeconds>0）と分離して分析する。",
        "four_winning_engines": four_winning_engines,
        "dead_flop_traps": dead_flop_traps,
        "timeline_trace_blueprints": timeline_trace_blueprints,
        "category_benchmarks": category_benchmarks,
    }


def _has_non_empty_videos_source(videos_path: Path) -> bool:
    if not videos_path.exists():
        return False
    try:
        loaded = json.loads(videos_path.read_text(encoding="utf-8"))
    except Exception:
        return False
    return isinstance(loaded, (dict, list)) and len(loaded) > 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync clean-only Monid winning DB to content/data/winning_hooks_live.v1.json"
    )
    parser.add_argument("--out", type=Path, default=OUTPUT_JSON_PATH, help="Output JSON path")
    parser.add_argument(
        "--if-source-exists",
        action="store_true",
        help="Exit 0 quietly without overwriting if ~/VaultData source does not exist (e.g. GitHub Actions CI)",
    )
    parser.add_argument(
        "--sync-benchmarks",
        action="store_true",
        help="Mine ~/VaultData/videos.json + AI詳細確認済.jsonl into content/data/win_loss_benchmarks.v1.json",
    )
    parser.add_argument(
        "--benchmarks-only",
        action="store_true",
        help="Write only win_loss_benchmarks.v1.json and exit without rewriting winning_hooks_live.v1.json",
    )
    args = parser.parse_args()

    videos_path = VAULT_DATA_DIR / "videos.json"
    source_available = _has_non_empty_videos_source(videos_path)

    if args.sync_benchmarks or args.benchmarks_only:
        if args.if_source_exists and not source_available:
            if BENCHMARKS_JSON_PATH.exists():
                print(
                    f"[sync_winning_db] Local VaultData absent/empty; keeping existing {BENCHMARKS_JSON_PATH}"
                )
            else:
                print("[sync_winning_db] Local VaultData absent/empty; skipping benchmark write")
            if args.benchmarks_only:
                return 0
        else:
            bm_payload = build_win_loss_benchmarks_payload()
            BENCHMARKS_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
            BENCHMARKS_JSON_PATH.write_text(
                json.dumps(bm_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            ds = bm_payload["dataset_stats"]
            print(
                f"[sync_winning_db] Wrote {BENCHMARKS_JSON_PATH} "
                f"(total={ds['total_records_mined']}, video={ds['video_records']}, "
                f"photo={ds['photo_carousel_records']}, ai_watched={ds['ai_watched_300_records']})"
            )
            if args.benchmarks_only or not source_available:
                return 0

    if not source_available:
        if args.if_source_exists and args.out.exists():
            print(f"[sync_winning_db] Local VaultData absent/empty; keeping existing {args.out}")
            return 0
        raise SystemExit(f"[sync_winning_db] Missing or empty {videos_path}")

    payload = build_live_payload()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    st = payload["stats"]
    print(
        f"[sync_winning_db] Wrote {args.out} "
        f"(synced_at={payload['synced_at']}, total={st['total_collected_videos']}, "
        f"30d={st['active_30d_winners']}, purged={st['purged_non_compliant_candidates']}, "
        f"clean_catalog={st['curated_catalog_count']}, clean_ab={len(payload['same_account_ab_pairs'])}, "
        f"formats={st['vessel_distribution']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
