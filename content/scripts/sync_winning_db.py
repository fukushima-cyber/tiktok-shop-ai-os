#!/usr/bin/env python3
"""
Monid Daily TikTok Shop Winning DB -> Clean-Only Live Feed Sync (`sync_winning_db.py` / v9.0)

Core Rule (Fukushima-san 2026-12-23):
  - 「禁止する型があるくらいならデータベースから消した方が負担減る」
  - Do NOT include banned types (provocative forbidden hooks, unverified bug-sale price hype,
    miraculous Day1->28 skin/teeth fake Before/After) and slap `模倣禁止` disclaimers on them.
  - Drop every video that matches the registered NG phrases BEFORE writing
    `winning_hooks_live.v1.json` (and `winning_videos_100.json`), and organize the rest by
    Fukushima-san's 4 Clean Creative Formats (`T1`..`T4`).
  - This is phrase matching only. It does not judge legality, so scripts still need a human check.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_DATA_DIR = REPO_ROOT / "content" / "data"
OUTPUT_JSON_PATH = CONTENT_DATA_DIR / "winning_hooks_live.v1.json"
WINNING_100_PATH = CONTENT_DATA_DIR / "winning_videos_100.json"

VAULT_DATA_DIR = Path.home() / "VaultData" / "tiktok-shop-beauty-daily"
ANALYSIS_DIR = (
    Path.home()
    / "Documents"
    / "Obsidian Vault"
    / "outputs"
    / "2026-12-17_tiktok100_analysis"
)

EXCLUDED_HANDLES = {"naaaaako1227", "littlegirl59363", "52retzsv8yp", "kiritampo"}

# Fukushima-san's 4 Clean Creative Formats (zero banned/conditional-ban types!)
CLEAN_FORMATS: list[dict[str, Any]] = [
    {
        "id": "T1_PAYOFF_VLOG",
        "code": "T1",
        "name": "体験・結論先出し型（PAYOFF起点・Vlog形式）",
        "duration_guide": "16〜20秒（8〜11カット / 1.5〜2.0秒刻み）",
        "best_for": "課題を自覚済みで『どう変われるか』を欲しがっている層（MOL）。完了後の見た目・時短・できるようになった行動が一発で伝わる商材",
        "opening_rule": "0〜1.8秒で完了後の状態を見せながら『欲しい結果・できるようになった行動』を一人称で言い切る（挨拶・スペック列挙・抽象印象語は禁止）。",
        "flow_beats": [
            "Beat 1 [PAYOFF・ポジ] 完了状態の画＋手に入った行動変化を1文目で言い切る",
            "Beat 2 [過去摩擦・ネガ→ニュートラル] 自分目線POVで1動作だけ使いながら、今まで何に時間や手間を奪われていたかを振り返る",
            "Beat 3 [物理証拠・ニュートラル] 手のひら距離の超接写マクロ（1.2〜1.8秒は声もテロップも止め、接触Foley音と画だけで納得させる）",
            "Beat 4 [MOA・ポジ] 日常の生活動線に戻し、『ありがとう[商品名]』感謝締めまたは仕様確認の軽い一言で左下へ流す",
        ],
    },
    {
        "id": "T2_STOP_SWITCH",
        "code": "T2",
        "name": "体験・乗り換え物語型（STOP起点・状態/行動指定）",
        "duration_guide": "18〜22秒（9〜12カット / 1.5〜2.0秒刻み）",
        "best_for": "違和感はあるがまだ答えが出ていない層（MOL）。買い手が既に別の道具・習慣（ハサミ、液体ボトル、毎朝のアイロン、水溶き片栗粉等）で我慢している新商品・無名商材の王道",
        "opening_rule": "属性（『30代女性へ』）ではなく、直近の具体的行動と手が止まった失敗1場面（状態・行動指定）を一人称の独り言で0〜2.2秒に置き、『まさに自分のことだ』と止める。",
        "flow_beats": [
            "Beat 1 [STOP・ネガ] 比較相手（従来の道具・やり方）を名指しし、誰もが経験した失敗1場面から入る",
            "Beat 2 [アイロニー転換・ニュートラル] 本商品へ持ち替えた手元POVへ切り替え、固定観念が覆る構造の違いを1動作で見せる",
            "Beat 3 [物理証拠・ニュートラル] 断面・液面・密着・剥がれる瞬間の1.5秒無言マクロ証明",
            "Beat 4 [行動変化MOA・ポジ] 『気分』ではなく『前はできなかったが今はできるようになった行動』で締め、左下へ案内",
        ],
    },
    {
        "id": "T3_CHOOSE_VERIFY",
        "code": "T3",
        "name": "本音検証・対話Q&A型（CHOOSE起点・最大の疑い突破）",
        "duration_guide": "19〜22秒 または フルファネル34〜38秒",
        "best_for": "比較検討中・疑いがある層（MOL）。★1〜2レビューに明確な懸念（ヨレる？焦げる？ケースに当たる？すぐ落ちる？）がある商材や、身近な2人の掛け合いで広告臭を消したい商材",
        "opening_rule": "売り手の『安心してください』ではなく、買い手が決済直前に抱く最大の疑念または身近な相手からの率直なツッコミを0〜2.5秒でそのまま代弁する。",
        "flow_beats": [
            "Beat 1 [CHOOSE・ネガ/疑問] 買い手の一番の疑い（『正直これ〜だと思ってた』）を代弁＋一番気になる箇所の接写",
            "Beat 2 [即検証アイロニー・ニュートラル] 言い訳せず2.5秒以内に同条件テストの映像へ入り、予想を覆す事実を見せる",
            "Beat 3 [無言証拠＋正直な留保・ニュートラル] 1.5秒無言マクロの後、★1〜2にある非対応条件や弱点も隠さず開示して警戒（リアクタンス）を解除する",
            "Beat 4 [納得MOA・ポジ] どういう条件の人なら手放せないかを率直に渡し、左下の仕様・色・確認済み条件へ案内",
        ],
    },
    {
        "id": "T4_SILENT_DEMO",
        "code": "T4",
        "name": "無発話・物理デモ没入型（視覚STOP×PAYOFF・感謝締め）",
        "duration_guide": "15〜19秒（1.0〜1.6秒刻み）",
        "best_for": "液のとろみ・シート密着・固形バーム塗布・羽根つき餃子が剥がれる瞬間・端子の直挿しなど、実物の物理現象だけで一目で凄さが伝わる商材（AI音声の違和感を避けたい時に向く）",
        "opening_rule": "ナレーション音声ゼロ。0〜2秒は一人称の失敗場面テロップ＋手元の初動アップから即スタートする（AIによる肌や歯の偽ビフォーアフター経過は厳禁）。",
        "flow_beats": [
            "Beat 1 [無言事件フック・ネガ] 従来の不便場面の手元アップ＋画面中央の息継ぎ改行テロップ（商品名はまだ出さない）",
            "Beat 2 [高速物理デモ・ニュートラル] 1.2〜1.6秒刻みで開封・塗布・密着・調理等の物理現象をリアルな接触Foley音だけで連続提示（ピーク区間はテロップも空ける）",
            "Beat 3 [完了クローズアップ・ポジ] 仕上がった物理状態の接写",
            "Beat 4 [感謝締めMOA・ポジ] 売り込み文句は一切書かず『ありがとう [商品名]』テロップ＋商品実物＋左下矢印で切る",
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
    r"雪降ってる|悩んでる人|困ってる人|困ってるなら|気になる人|気になってる(?:人|子|方)|大変な人はこれ|うねる人この|[0-9]{2}歳のあなた|[0-9]{2}代でショーパン|そこの君|"
    r"(?:てる|ない|しい|たい)人(?:は|、)?(?:これ|絶対|まじで)|これ使え|絶対使え|絶対使って|これ使ってみて|全員これ使え|全員見て|これ狙ってた人|これだけは絶対見て|絶対見て|これ塗って|みんな使ってほしい|"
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
    r"(?:寝坊した日|麻辣湯|隣でふわっと|サロンで買ってた|不器用な私も|横にライン引くだけで|油のみ取ってくれて)",
)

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
]


def normalize_asr_text(text: str) -> str:
    if not text:
        return ""
    out = text
    for wrong, right in ASR_FIXES:
        out = out.replace(wrong, right)
    return out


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
        return out.strip()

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
        out = sub[:best_idx].strip()
        out = re.sub(r"(?:[0-9]+\)|[①-⑨]|[0-9]+)$", "", out).rstrip(" 、,／/|→").strip()
        return out if keep_delim else (out + "…" if out else "")

    out = re.sub(r"(?:[0-9]+\)|[①-⑨]|[0-9]+)$", "", sub).rstrip(" 、,／/|→").strip()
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
        r"前は|今まで|ハサミで|クレンジングしても|サロンで買ってた|美容院|アイロンして|変えてから|乗り換え|うねり|カミソリで|立ってるだけで|損してた|無くなっちゃう|不器用な私も|リペア|乾燥しやすい",
        blob,
    ):
        return "T2_STOP_SWITCH"

    # T3: Skeptic doubt verification / Q&A / 2-person dialogue (CHOOSE)
    if (
        features.get("f_objection_handled")
        or features.get("f_dialogue_or_story")
        or re.search(
            r"しみない|ゾワッと|本当に良いのかな|本当に変わるの|メリット・デメリット|正直|なんでみんな|練習しないと|半顔で試して|どーゆー構造|ボタンは何をするの|鏡越しに二人|嘘です|コメントが|検証|実験|試してみたい",
            low,
        )
    ):
        return "T3_CHOOSE_VERIFY"

    # T1: Result-first / Vlog payoff (PAYOFF)
    return "T1_PAYOFF_VLOG"


def views_per_day_as_of(views: int, posted_at: str, today: dt.date) -> int | None:
    """最後に確認した再生数を、投稿日から today までの日数で割る。投稿日が読めなければ None。"""
    try:
        posted = dt.date.fromisoformat(posted_at[:10])
    except ValueError:
        return None
    return round(views / max(1, (today - posted).days))


def refresh_script_pair_metrics(
    script_pairs: dict[str, Any], raw_videos: dict[str, dict[str, Any]], today: dt.date
) -> None:
    """対照ペアの1日平均再生を、掲載一覧と同じ数え方で計算して書き込む。"""
    items = list(script_pairs.get("exemplars", []))
    for pair in script_pairs.get("pairs", []):
        items.extend([pair["higher"], *pair["lower"]])
    for item in items:
        v = raw_videos.get(str(item["url"]).rstrip("/").rsplit("/", 1)[-1])
        if not v:
            continue
        vpd = views_per_day_as_of(int(v.get("views") or 0), str(v.get("postedAt") or ""), today)
        if vpd is not None:
            item["views_per_day"] = vpd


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
    today_date: dt.date,
) -> list[dict[str, Any]]:
    """Return same-account A/B pairs whose winning side is in our catalog."""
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
            "handle": "kai_mensbeauty",
            "win_id": "7718053982320528692",
            "lose_id": "7716846641403235591",
            "win_hook_override": "香水って、隣でふわっと香るくらいがちょうどいい。",
            "lose_hook_override": "「いい店」の基準、彼は味と値段、彼女は話しやすさ。香水も、つける側と隣にいる側じゃ、感じ方が違うんよね。",
            "key_diff": "同一商品・3日違いの投稿。商材から遠い一般論・比喩（「いい店の基準…」）から入ると離脱され、「隣の距離でふわっと香る」という1場面のPAYOFFだけを1文目で言い切った側が伸びた。",
        },
        {
            "handle": "m_kyna",
            "win_id": "7711908340363758868",
            "lose_id": "7720599156204588309",
            "win_hook_override": "横にライン引くだけで簡単にぷっくり涙袋爆誕するから忙しい朝とか重宝してる",
            "lose_hook_override": "コラボリップ4種類もあって正直選べなかった",
            "key_diff": "4種類を並べて結論が定まらないカタログ紹介よりも、「忙しい朝に横に1本ラインを引くだけ」と1動作×1場面の行動変化に絞った構成の側が伸びた。",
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
        vpd = max(1, views_per_day_as_of(views, pdate, today_date) or round(views / 14.0))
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
        win_vpd, win_er, win_tc = calc_metrics(wid)
        lose_vpd, lose_er, lose_tc = calc_metrics(lid)
        enriched.append(
            {
                "pair_no": len(enriched) + 1,
                "handle": spec["handle"],
                "vpd_ratio": round(win_vpd / max(1, lose_vpd), 1),
                "win": {
                    "id": wid,
                    "url": clean_entry_map[wid].get("url") or f"https://www.tiktok.com/@{spec['handle']}/video/{wid}",
                    "views_per_day": win_vpd,
                    "like_rate_pct": win_er,
                    "traffic": win_tc,
                    "hook": spec["win_hook_override"],
                },
                "lose": {
                    "id": lid,
                    "url": (raw_videos.get(lid) or {}).get("url") or f"https://www.tiktok.com/@{spec['handle']}/video/{lid}",
                    "views_per_day": lose_vpd,
                    "like_rate_pct": lose_er,
                    "traffic": lose_tc,
                    "hook": spec["lose_hook_override"],
                },
                "key_diff": spec["key_diff"],
            }
        )
    return enriched


def build_live_payload(today_date: dt.date | None = None) -> dict[str, Any]:
    today_date = today_date or dt.date.today()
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

    refresh_script_pair_metrics(script_pairs, raw_videos, today_date)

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

    candidate_ids: set[str] = set()
    for v in vids_3m:
        candidate_ids.add(str(v["id"]))
    for vid, v in raw_videos.items():
        if int(v.get("views") or 0) >= 80000:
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
        min_views = 3000 if vid in master_map else 9000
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
        if not has_video_analysis:
            cap_clean = re.sub(r"#\S+", "", caption).strip()
            if not CLEAN_CAPTION_WHITELIST_RE.search(cap_clean):
                continue
            primary_hook = trim_sentence_boundary(cap_clean.replace("\n", " "), 110)
            hook_source = "確認済み投稿文"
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

        vpd = round(views / age_days)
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
            brand_tier = "有名・定番商材"
        else:
            brand_tier = "新興・D2C商材"

        traffic_class = str(
            m.get("traffic_class")
            or s.get("ai_traffic_verdict")
            or s.get("traffic_signal")
            or ("Shop明記" if str(v.get("shop_confidence", "")).startswith("A") else "Shop実績垢")
        )
        product_guess = str(s.get("ai_product_name") or "").strip()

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
            * (1.2 if period == "直近1ヶ月" else 1.0)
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
                "views_checked_at": str(v.get("last_seen_at") or "")[:10],
                "views_per_day": vpd,
                "likes": likes,
                "er_pct": er_pct,
                "duration_sec": duration_sec if duration_sec > 0 else None,
                "shot_med_sec": shot_med_sec,
                "prod_timing": prod_timing,
                "hook_text": primary_hook,
                "hook_source": hook_source,
                "transcript_excerpt": trim_sentence_boundary(cleaned_tx, 220) if cleaned_tx else "",
                "caption_excerpt": trim_sentence_boundary(re.sub(r"#\S+", "", caption).replace("\n", " "), 130),
                "why_it_worked": trim_sentence_boundary(why_worked, 230) if why_worked else "",
                "objection_handling": trim_sentence_boundary(objection_note, 190) if objection_note else "",
                "reusable_blueprint": trim_sentence_boundary(blueprint, 230) if blueprint else "",
                "_rank_key": vpd * richness_bonus,
            }
        )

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
                clean_w100.append(item)
        w100["videos"] = clean_w100
        w100["valid_count"] = len(clean_w100)
        w100["purged_non_compliant"] = True
        w100.pop("source_spreadsheet_id", None)
        WINNING_100_PATH.write_text(
            json.dumps(w100, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    clean_entry_map = {r["id"]: r for r in selected}
    clean_ab_pairs = parse_clean_ab_pairs(raw_videos, sqlite_map, master_map, clean_entry_map, today_date)

    payload: dict[str, Any] = {
        "schema": "tiktok_shop_ai_os.winning_hooks_live.v1",
        "version": "9.0.0",
        "synced_at": synced_at,
        "clean_db_policy": "薬機法・景表法リスク、AI偽ビフォーアフター（Day経過の肌/歯消失）、身体的悩みの二人称名指し、挑発禁止フック、根拠不明セール煽りに当たる登録語句を含む動画は、同期時に掲載から外しています。語句の一致だけを見ているため、適法性や安全性は保証しません。使う前に人の目で確認してください。",
        "source_provenance": {
            "daily_collector": "日次収集した公開動画の一覧（非公開）",
            "frame_level_watched_analysis": "動画の実視聴分析（2026-12-17）",
            "natural_ab_pairs": "同じ投稿者の動画比較（登録語句に当たらない組だけを採用）",
        },
        "stats": {
            "total_collected_videos": len(raw_videos),
            "active_30d_winners": len(vids_1m),
            "active_90d_winners": len(vids_3m),
            "watched_frame_analyzed": 252,
            "purged_non_compliant_candidates": purged_non_compliant_count,
            "monitored_creators": len(creators),
            "curated_catalog_count": len(selected),
            "latest_entry_posted_at": max((r["posted_at"] for r in selected), default=""),
            "monid_daily_calls_used": (state.get("quota") or {}).get("daily_calls", 0),
            "vessel_distribution": vessel_counts,
        },
        "vessels": CLEAN_FORMATS,
        "controlled_script_pairs": script_pairs.get("pairs", []),
        "spoken_exemplars": script_pairs.get("exemplars", []),
        "same_account_ab_pairs": clean_ab_pairs,
        "entries": selected,
    }
    return payload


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
    args = parser.parse_args()

    if not (VAULT_DATA_DIR / "videos.json").exists():
        if args.if_source_exists and args.out.exists():
            print(f"[sync_winning_db] Local VaultData absent; keeping existing {args.out}")
            return 0
        raise SystemExit(f"[sync_winning_db] Missing {VAULT_DATA_DIR / 'videos.json'}")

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
