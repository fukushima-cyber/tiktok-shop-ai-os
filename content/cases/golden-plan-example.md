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
> 化粧水と乳液だけでもいいかなって、数日だけ塗らずに過ごしてみたの。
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
  "font_size": 56,
  "telop_style": "mincho_shadow",
  "export_silent": true,
  "cuts": [
    {
      "id": 1,
      "reading": "これ一度やめて、本気で後悔した。",
      "telop_chunks": [
        { "text": "これ一度やめて", "size": 56 },
        { "text": "本気で{{yellow:後悔}}した", "size": 88, "angle": 4, "anim": "streak" }
      ],
      "telop_y": "center",
      "sfx_path": "./sfx/drum-japanese2.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 16.5, "weight": 1.0, "camera_motion": "punch_in" },
        { "source": "./assets/I_apply.mov", "start_sec": 11.0, "weight": 1.0 }
      ]
    },
    {
      "id": 2,
      "reading": "化粧水と乳液だけでもいいかなって、",
      "telop_chunks": [
        { "text": "化粧水と乳液\nだけでも", "size": 54 },
        { "text": "いいかなって", "size": 58 }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/broll/sink.mp4", "start_sec": 0.8, "weight": 1.0 },
        { "source": "./assets/broll/sink.mp4", "start_sec": 5.2, "weight": 1.0 }
      ]
    },
    {
      "id": 3,
      "reading": "数日だけ塗らずに過ごしてみたの。",
      "telop_chunks": [
        { "text": "数日だけ塗らずに", "size": 54 },
        { "text": "過ごしてみたの", "size": 58, "anim": "rise" }
      ],
      "telop_y": "center",
      "bg_focus": true,
      "clips": [
        { "source": "./assets/broll/sink.mp4", "start_sec": 8.6, "weight": 1.0 },
        { "source": "./assets/broll/vanity.mp4", "start_sec": 0.8, "weight": 1.0 }
      ]
    },
    {
      "id": 4,
      "reading": "そしたら翌朝起きたとき、",
      "telop_chunks": [
        { "text": "そしたら\n翌朝起きたとき", "size": 56 }
      ],
      "telop_y": "center",
      "bg_focus": true,
      "clips": [
        { "source": "./assets/broll/vanity.mp4", "start_sec": 3.5, "weight": 1.0 },
        { "source": "./assets/broll/brushes.mp4", "start_sec": 0.2, "weight": 1.0 }
      ]
    },
    {
      "id": 5,
      "reading": "触った感じが全然違ってびっくりした。",
      "telop_chunks": [
        { "text": "触った感じが", "size": 54 },
        { "text": "{{pink:全然違って}}びっくり", "size": 72, "anim": "pop" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/broll/brushes.mp4", "start_sec": 1.4, "weight": 1.0 },
        { "source": "./assets/A_box.mov", "start_sec": 1.8, "weight": 1.0 }
      ]
    },
    {
      "id": 6,
      "reading": "その夜すぐまた洗顔後に戻したんだよね。",
      "telop_chunks": [
        { "text": "その夜すぐ", "size": 54 },
        { "text": "洗顔後に戻した", "size": 64, "anim": "rise" }
      ],
      "telop_y": "center",
      "cut_in": "whip",
      "sfx_path": "./sfx/whip-gesture1.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/D_dropper.mov", "start_sec": 5.2, "weight": 1.0 },
        { "source": "./assets/D_dropper.mov", "start_sec": 14.2, "weight": 1.0 }
      ]
    },
    {
      "id": 7,
      "reading": "とろっとしてるのに、伸ばした瞬間すっとなじむ。",
      "telop_chunks": [
        { "text": "とろっと\nしてるのに", "size": 54 },
        { "text": "伸ばした瞬間\n{{pink:すっとなじむ}}", "size": 72, "anim": "pop" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 3.2, "weight": 1.0 },
        { "source": "./assets/I_apply.mov", "start_sec": 10.5, "weight": 1.0 },
        { "source": "./assets/I_apply.mov", "start_sec": 13.5, "weight": 1.0 }
      ]
    },
    {
      "id": 8,
      "reading": "寝る前に塗ってもベタつかないからストレスゼロ。",
      "telop_chunks": [
        { "text": "寝る前に塗っても\nベタつかない", "size": 54 },
        { "text": "{{yellow:ストレスゼロ}}", "size": 74, "anim": "pop" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/I_apply.mov", "start_sec": 30.8, "weight": 1.0 },
        { "source": "./assets/F_rotate.mov", "start_sec": 4.2, "weight": 1.0 },
        { "source": "./assets/I_apply.mov", "start_sec": 18.0, "weight": 1.0 }
      ]
    },
    {
      "id": 9,
      "reading": "翌朝のもっちり感がやみつきで、もう手放せない。",
      "telop_chunks": [
        { "text": "翌朝の\nもっちり感が最高", "size": 54 },
        { "text": "もう{{pink:手放せない}}", "size": 72, "anim": "rise" }
      ],
      "telop_y": "center",
      "clips": [
        { "source": "./assets/G_label.mov", "start_sec": 7.4, "weight": 1.0 },
        { "source": "./assets/H_angle.mov", "start_sec": 3.0, "weight": 1.0 },
        { "source": "./assets/E_open.mov", "start_sec": 2.2, "weight": 1.0 }
      ]
    },
    {
      "id": 10,
      "reading": "結局戻ってきたのが、カームセブン。",
      "telop_chunks": [
        { "text": "結局戻ってきたのが", "size": 54 },
        { "text": "{{yellow:カームセブン}}", "size": 92, "angle": 4, "anim": "streak" }
      ],
      "telop_y": "center",
      "sfx_path": "./sfx/kira1.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/C_bottle.mov", "start_sec": 19.2, "weight": 1.0 },
        { "source": "./assets/C_bottle.mov", "start_sec": 20.8, "weight": 1.0 }
      ]
    },
    {
      "id": 11,
      "reading": "朝までもっちりさせたい人は、",
      "telop_chunks": [
        { "text": "朝までもっちり\nさせたい人は", "size": 56 }
      ],
      "telop_y": "center",
      "overlay_path": "./overlays/arrow_white_bl.gif",
      "overlay_x": 80,
      "overlay_y": 1130,
      "clips": [
        { "source": "./assets/E_open.mov", "start_sec": 7.8, "weight": 1.0 },
        { "source": "./assets/B_cta.mov", "start_sec": 2.4, "weight": 1.0 }
      ]
    },
    {
      "id": 12,
      "reading": "今すぐ左下からチェックしてね。",
      "telop_chunks": [
        { "text": "今すぐ{{yellow:左下}}から\nチェックしてね", "size": 66, "anim": "pop" }
      ],
      "telop_y": "center",
      "overlay_path": "./overlays/arrow_white_bl.gif",
      "overlay_x": 80,
      "overlay_y": 1130,
      "sfx_path": "./sfx/punch-swing1.mp3",
      "sfx_gain_db": -9.0,
      "clips": [
        { "source": "./assets/B_cta.mov", "start_sec": 4.2, "weight": 1.0 },
        { "source": "./assets/B_cta.mov", "start_sec": 5.8, "weight": 1.0 }
      ]
    }
  ]
}
```
