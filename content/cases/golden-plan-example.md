# 完成見本：モデル非依存 `plan.json` ゴールデンサンプル（実測PASS済）

> **目的**：どのAIモデル（Muse / Grok / Flash / GPT / Claude / Gemini）でも同じ品質の台本・構成・動画を出せるよう、**`sheet_db.py audit-plan` と `render_video.py` を警告0で通過した実測 `plan.json` の完成見本**をここに固定します。
> 新しい商材で作るときは、この構造（`clips[]` マルチクリップ編集・明朝チャンク演出・`※個人の感想です` なし・商品終盤種明かし）を骨格にして中身だけを案件ファクトと手持ち実写へ差し替えてください。

---

## 1. 実測スペック（通過済みの完成基準）

- **ブループリント**：`BP03`（無名・日常体験ストーリー→終盤種明かし型）
- **発話と映像の分離**：自然な **12発話**（ぶつ切りゼロ）の裏で、編集側の `clips[]` により **27映像カット** を自動切替
- **実測テンポ**：完成尺 `27.63秒`（1.2倍速）／**平均映像カット `0.97秒`／最大 `1.17秒`**（全27カットが1.5秒以内）
- **商品初出タイミング**：`23.89秒`（3〜8秒の死の谷を完全回避）
- **検査ログ**：`audit-plan` ＝ `PASS` ／ `render_video.py` ＝ `warnings: 0件`・全チャンク `break_issues: 0件`
- **表現方針**：`※個人の感想です` なし。薬機法に違反しない使用感・手応えは保守的に丸めず言い切る。

---

## 2. 通し原稿（台本執筆は自然な日本語で書く）

> これ一度やめて、本気で後悔した。
> 化粧水と乳液だけでもいいかなって、数日だけ塗らずに過ごしてみたんだよね。
> そしたら翌朝起きたとき、触った感じが全然違ってびっくりした。
> その夜すぐまた洗顔後に戻したんだよね。
> とろっとしてるのに、伸ばした瞬間すっとなじむ。
> 寝る前に塗ってもベタつかないからストレスゼロ。
> 翌朝のもっちり感がやみつきで、もう手放せない。
> 結局戻ってきたのが、カームセブン。
> 朝までもっちりさせたい人は、今すぐ左下からチェックしてね。

---

## 3. そのまま構造を真似できる `plan.json` 完成見本

```json
{
  "title": "example_bp03_pro",
  "voice": "ja-JP-NanamiNeural",
  "speed": 1.2,
  "max_cut_sec": 1.5,
  "color_mode": "sdr",
  "font_family": "mincho",
  "font_size": 68,
  "telop_style": "mincho_shadow",
  "export_silent": true,
  "cuts": [
    {
      "id": 1,
      "reading": "これ一度やめて、本気で後悔した。",
      "telop_chunks": [
        { "text": "これ一度やめて", "size": 64 },
        { "text": "本気で{{yellow:後悔}}した", "size": 92, "angle": 4, "anim": "streak" }
      ],
      "telop_y": "center",
      "sfx_path": "./sfx/drum-japanese2.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 16.5, "weight": 1.0, "camera_motion": "punch_in", "role": "demo" },
        { "source": "./assets/I_apply.mov", "start_sec": 11.0, "weight": 1.0, "role": "demo" }
      ]
    },
    {
      "id": 2,
      "reading": "化粧水と乳液だけでもいいかなって、",
      "telop_chunks": [
        { "text": "化粧水と乳液\nだけでも", "size": 62 },
        { "text": "いいかなって", "size": 66 }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/broll/sink.mp4", "start_sec": 0.8, "weight": 1.0, "role": "broll" },
        { "source": "./assets/broll/sink.mp4", "start_sec": 5.2, "weight": 1.0, "role": "broll" }
      ]
    },
    {
      "id": 3,
      "reading": "数日だけ塗らずに過ごしてみたんだよね。",
      "telop_chunks": [
        { "text": "数日だけ塗らずに", "size": 62 },
        { "text": "過ごしてみた", "size": 66, "anim": "rise" }
      ],
      "telop_y": "center",
      "bg_focus": true,
      "clips": [
        { "source": "./assets/broll/sink.mp4", "start_sec": 8.6, "weight": 1.0, "role": "broll" },
        { "source": "./assets/broll/vanity.mp4", "start_sec": 0.8, "weight": 1.0, "role": "broll" }
      ]
    },
    {
      "id": 4,
      "reading": "そしたら翌朝起きたとき、",
      "telop_chunks": [
        { "text": "そしたら\n翌朝起きたとき", "size": 64 }
      ],
      "telop_y": "center",
      "bg_focus": true,
      "clips": [
        { "source": "./assets/broll/vanity.mp4", "start_sec": 4.2, "weight": 1.0, "role": "broll" },
        { "source": "./assets/broll/brushes.mp4", "start_sec": 0.2, "weight": 1.0, "role": "broll" }
      ]
    },
    {
      "id": 5,
      "reading": "触った感じが全然違ってびっくりした。",
      "telop_chunks": [
        { "text": "触った感じが", "size": 62 },
        { "text": "{{pink:全然違って}}びっくり", "size": 78, "anim": "pop" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/broll/brushes.mp4", "start_sec": 3.4, "weight": 1.0, "role": "broll" },
        { "source": "./assets/broll/vanity.mp4", "start_sec": 7.6, "weight": 1.0, "role": "broll" }
      ]
    },
    {
      "id": 6,
      "reading": "その夜すぐまた洗顔後に戻したんだよね。",
      "telop_chunks": [
        { "text": "その夜すぐ", "size": 62 },
        { "text": "洗顔後に戻した", "size": 70, "anim": "rise" }
      ],
      "telop_y": "center",
      "cut_in": "whip",
      "sfx_path": "./sfx/whip-gesture1.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/D_dropper.mov", "start_sec": 5.2, "weight": 1.0, "role": "demo" },
        { "source": "./assets/D_dropper.mov", "start_sec": 14.2, "weight": 1.0, "role": "demo" }
      ]
    },
    {
      "id": 7,
      "reading": "とろっとしてるのに、伸ばした瞬間すっとなじむ。",
      "telop_chunks": [
        { "text": "とろっと\nしてるのに", "size": 62 },
        { "text": "伸ばした瞬間\n{{pink:すっとなじむ}}", "size": 78, "anim": "pop" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 3.2, "weight": 1.0, "role": "demo" },
        { "source": "./assets/I_apply.mov", "start_sec": 10.2, "weight": 1.0, "role": "demo" },
        { "source": "./assets/I_apply.mov", "start_sec": 13.8, "weight": 1.0, "role": "demo" }
      ]
    },
    {
      "id": 8,
      "reading": "寝る前に塗ってもベタつかないからストレスゼロ。",
      "telop_chunks": [
        { "text": "寝る前に塗っても\nベタつかない", "size": 62 },
        { "text": "{{yellow:ストレスゼロ}}", "size": 80, "anim": "pop" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 22.0, "weight": 1.0, "role": "demo" },
        { "source": "./assets/broll/vanity.mp4", "start_sec": 1.8, "weight": 1.0, "role": "broll" },
        { "source": "./assets/I_apply.mov", "start_sec": 18.0, "weight": 1.0, "role": "demo" }
      ]
    },
    {
      "id": 9,
      "reading": "翌朝のもっちり感がやみつきで、もう手放せない。",
      "telop_chunks": [
        { "text": "翌朝の\nもっちり感が最高", "size": 62 },
        { "text": "もう{{pink:手放せない}}", "size": 78, "anim": "rise" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 24.0, "weight": 1.0, "role": "demo" },
        { "source": "./assets/G_label.mov", "start_sec": 9.4, "weight": 1.0, "role": "label" },
        { "source": "./assets/E_open.mov", "start_sec": 2.4, "weight": 1.0, "role": "pack" }
      ]
    },
    {
      "id": 10,
      "reading": "結局戻ってきたのが、カームセブン。",
      "telop_chunks": [
        { "text": "結局戻ってきたのが", "size": 62 },
        { "text": "{{yellow:カームセブン}}", "size": 94, "angle": 4, "anim": "streak" }
      ],
      "telop_y": "center",
      "sfx_path": "./sfx/kira1.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/C_bottle.mov", "start_sec": 19.2, "weight": 1.0, "role": "label" },
        { "source": "./assets/C_bottle.mov", "start_sec": 21.0, "zoom": 1.28, "weight": 1.0, "role": "label" }
      ]
    },
    {
      "id": 11,
      "reading": "朝までもっちりさせたい人は、",
      "telop_chunks": [
        { "text": "朝までもっちり\nさせたい人は", "size": 64 }
      ],
      "telop_y": "center",
      "cta_arrow": true,
      "clips": [
        { "source": "./assets/E_open.mov", "start_sec": 7.8, "weight": 1.0, "role": "pack" },
        { "source": "./assets/B_cta.mov", "start_sec": 1.2, "weight": 1.0, "role": "pack" }
      ]
    },
    {
      "id": 12,
      "reading": "今すぐ左下からチェックしてね。",
      "telop_chunks": [
        { "text": "今すぐ{{yellow:左下}}から\nチェックしてね", "size": 74, "anim": "pop" }
      ],
      "telop_y": "center",
      "cta_arrow": true,
      "sfx_path": "./sfx/punch-swing1.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/B_cta.mov", "start_sec": 4.2, "weight": 1.0, "role": "pack" },
        { "source": "./assets/B_cta.mov", "start_sec": 6.0, "zoom": 1.26, "weight": 1.0, "role": "pack" }
      ]
    }
  ]
}
```

---

## 4. `BP02`（6発話・手元実演型）の合格見本（映像と言葉の役割分離）

`BP02` で組むときも、**画面に映っている動作（「このとろみ見て」「伸ばすと広がる」）を口で説明しない**ことと、**1場面（下の例では朝メイク前のみ）に絞って別場面（夜・無臭）や成分数（7種・8フリー）を一切足さない**ことを徹底してください（違反すると `audit-plan` と `render_video.py` が機械エラーで停止します）。

| Cut | 映像（`clips[]` で1.5秒以内切替） | ❌ 機械FAILになる台詞（実況・全部盛り） | ✅ 1発合格する台詞（視覚ギャップ・1場面集中） |
|---|---|---|---|
| 1 | とろみのある1滴が落ちる接写 | このとろみ、ちょっと見て。 | 正直、とろみがある美容液って朝は使えないと思ってた。 |
| 2 | 2秒で手の甲に出して伸ばし始める | 手に出して伸ばすと、すっと広がるの。 | 前使ってたのは表面がペタついて、乾くまでファンデ塗れなかったんだよね。 |
| 3 | 伸ばし終わりの落ち着いたツヤ接写 | 朝メイク前に使っても、支度が止まらないのが助かる。 | でもこれ、こんなに濃そうなのに伸ばした瞬間すっと落ち着く。 |
| 4 | 朝メイク支度の生活B-roll→手元 | ほぼ無臭だから夜にも入れやすくて、気になる所だけ重ねられる。 | 塗ったすぐあとにそのまま下地へ進めるから、バタバタする朝でも手が止まらない。 |
| 5 | ボトル正面ラベル初出（14秒以降） | キヌユイのカームセブン。整肌成分7種類、香料など8フリーなのも続けやすい理由。 | 最近ずっと朝こればっかり使ってる、キヌユイのカームセブン。 |
| 6 | 箱＋ボトル＋左下白矢印 | ベタつく美容液が苦手な人は、左下から見てみて。 | 朝のベタつきが嫌で美容液サボりがちな人は、左下から見てみて。 |
