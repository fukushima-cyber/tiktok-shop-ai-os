#!/usr/bin/env python3
"""
Independent Gold-Standard Evidence Fidelity & Dual-Runtime Regression Suite (OS v7.4).

Verifies BOTH Python CLI (`dist/scripts/muse_studio.py`) AND Built Single-File Web App (`dist/index.html`) against:
  1) Independent ground-truth expectations (expected_readiness, must_contain allowed claims, must_not_contain forbidden claims)
     — so shared misinterpretations between generator and round-trip verifier are caught immediately.
  2) Tampered JSON import rejections (fractions '1/2杯' -> '1杯', multi-quantity revisions '100mlから200mlに変更',
     negated 'AではなくB' old quantities, 1-word packaging overlap '箱は白色です', non-experiential/3rd-person quotes).
  3) Built-in cases_db.v1.json (single-record & batch import across CLI, Web paste, and Web file import) + error-lock invariance.
"""
from __future__ import annotations

import copy
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dist" / "scripts"))
import muse_studio as ms  # noqa: E402


# (id, product, raw_text, expected_readiness, must_contain_in_clip2, must_not_contain_anywhere)
GOLD_EXPECTATIONS: list[tuple[str, str, str, str, list[str], list[str]]] = [
    # --- Cooking: Exact Fractions & Decimals ---
    ("frac_oil_half_tsp", "冷凍餃子", "油小さじ1/2杯をひいてください。水は不要です。", "ready", ["水なしで", "油小さじ1/2杯"], ["小さじ1杯", "小さじ2杯", "お水"]),
    ("frac_oil_fw_slash", "冷凍餃子", "油小さじ１／２杯をひいてください。水は不要です。", "ready", ["水なしで", "油小さじ1/2杯"], ["小さじ1杯", "小さじ2杯"]),
    ("frac_water_half_cup", "冷凍餃子", "水1/2カップを入れます。油は不要です。", "ready", ["油なしで", "水1/2カップ"], ["水1カップ", "水2カップ", "水なし", "油をひかずに"]),
    ("frac_spaced_slash", "冷凍餃子", "油小さじ 1 / 2 杯をひいてください。水は不要です。", "ready", ["水なしで", "油小さじ1/2杯"], ["小さじ1杯", "小さじ2杯"]),
    ("frac_mixed_1_and_half", "冷凍餃子", "油小さじ1と1/2杯をひいてください。水は不要です。", "ready", ["水なしで", "油小さじ1と1/2杯"], ["小さじ1杯 ", "お水"]),
    ("half_suffix_1_cup_han", "冷凍餃子", "油小さじ1杯半をひきます。水は不要です。", "ready", ["水なしで", "油小さじ1杯半"], ["小さじ1杯を", "小さじ2杯", "お水"]),
    ("half_suffix_water_cup_han", "冷凍餃子", "水1カップ半を入れます。油は不要です。", "ready", ["油なしで", "水1カップ半"], ["水1カップを", "水なし"]),
    ("dec_oil_1_5_tbsp", "冷凍餃子", "油大さじ1.5杯をひきます。水は不要です。", "ready", ["水なしで", "油大さじ1.5杯"], ["大さじ1杯", "大さじ5杯", "お水"]),
    ("servings_range_not_water_ambig", "冷凍餃子", "2-3人前の餃子に水100mlを加えます。油は不要です。", "ready", ["油なしで", "水100ml"], ["水なし"]),

    # --- Cooking: Multi-Quantity Revisions, Ranges, Disjunctions, Post-Modifiers -> Fail-Closed needs_evidence ---
    ("mod_to_hanbun", "冷凍餃子", "油大さじ1と半分をひきます。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("mod_unicode_sup_frac", "冷凍餃子", "油小さじ1¹⁄₂杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_jaku", "冷凍餃子", "油小さじ1杯弱をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_miman", "冷凍餃子", "油は大さじ1杯未満にしてください。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("mod_no_hanbun", "冷凍餃子", "油は小さじ1杯の半分だけ使います。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_oil_too_much", "冷凍餃子", "油小さじ1杯は多すぎます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_oil_mistake", "冷凍餃子", "油小さじ1杯をひくのは間違いです。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_oil_burn_change", "冷凍餃子", "油大さじ1杯だと焦げるので小さじ2杯を使います。水は不要です。", "needs_evidence", [], ["大さじ1杯", "小さじ2杯"]),
    ("mod_yori_sukunaku", "冷凍餃子", "油は小さじ1杯より少なくしてください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_made_ni", "冷凍餃子", "油は小さじ1杯までにしてください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_chotto", "冷凍餃子", "油は小さじ1杯ちょっとをひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("mod_saidai_demo", "冷凍餃子", "水は最大でも100mlです。油は不要です。", "needs_evidence", [], ["100ml"]),
    ("ord7_qty0_split_2times", "冷凍餃子", "油小さじ1杯ずつを2回に分けてひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord7_qty1_add_2times", "冷凍餃子", "油小さじ1杯を2回入れます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord7_qty3_not_exceed", "冷凍餃子", "油小さじ1杯を超えないようにします。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord7_qty4_less_than_verbal", "冷凍餃子", "油は小さじ1杯に満たない量を使ってください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord7_qty6_plus_shosho", "冷凍餃子", "油小さじ1杯と少々をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord7_qty8_iresugi_warning", "冷凍餃子", "油小さじ1杯は入れすぎです。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord7_qty10_old_product", "冷凍餃子", "油小さじ1杯は旧商品の焼き方です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("qty_per_serving_10pcs", "冷凍餃子", "餃子10個あたり水100mlを加えます。油は不要です。", "needs_evidence", [], ["100ml"]),
    ("ord8_q0_oil_too_much_dato", "冷凍餃子", "油小さじ1杯だと多いです。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord8_q1_oil_prohibited", "冷凍餃子", "油小さじ1杯を入れるのは禁止です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord8_q2_oil_stop_please", "冷凍餃子", "油小さじ1杯を入れるのはやめてください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord8_q4_oil_reduce_please", "冷凍餃子", "油小さじ1杯は多いので減らしてください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord8_q5_oil_failed_past", "冷凍餃子", "油小さじ1杯を入れたら失敗しました。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord8_q6_oil_avoid_please", "冷凍餃子", "油小さじ1杯を使うのは避けてください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord8_q7_oil_fails_cond", "冷凍餃子", "油小さじ1杯を入れると失敗します。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_comma_tara_fail", "冷凍餃子", "油小さじ1杯を入れたら、失敗しました。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_comma_te_fail", "冷凍餃子", "油小さじ1杯を入れて、失敗しました。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_comma_ba_fail", "冷凍餃子", "油小さじ1杯を入れれば、失敗します。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_comma_ba_ng", "冷凍餃子", "油小さじ1杯をひけば、NGです。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_comma_te_regret", "冷凍餃子", "油小さじ1杯をひいて、後悔しました。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_comma_servings_cond", "冷凍餃子", "2人前の場合、油小さじ1杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_20pcs_cond", "冷凍餃子", "20個焼くときは油小さじ1杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_half_pack_cond", "冷凍餃子", "半袋なら水50mlを加えます。油は不要です。", "needs_evidence", [], ["50ml"]),
    ("cook_iron_pan_cond", "冷凍餃子", "鉄フライパンの場合は油小さじ1杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_teflon_pan_cond", "冷凍餃子", "テフロン加工のフライパンなら油は不要です。水も不要です。", "needs_evidence", [], ["水も油も"]),
    ("ord9_f0_post_failure_example", "冷凍餃子", "油小さじ1杯を入れます。これは失敗例です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f1_post_wrong_procedure", "冷凍餃子", "油小さじ1杯を入れます。この手順は間違いです。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f2_post_now_no_oil", "冷凍餃子", "油小さじ1杯を入れます。ただし今は油を使いません。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f3_post_half_bag_portion", "冷凍餃子", "油小さじ1杯を入れます。ただし半袋の分量です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f4_post_too_much_oil", "冷凍餃子", "油小さじ1杯を入れます。これでは油が多すぎます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f5_post_competitor_desc", "冷凍餃子", "油小さじ1杯を入れます。以上は他社製品の説明です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f6_post_sauce_recipe", "冷凍餃子", "油小さじ1杯を入れます。これはタレの作り方です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f7_sauce_oil_tare", "冷凍餃子", "タレに油小さじ1杯を入れます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f8_dipping_sauce_oil", "冷凍餃子", "つけだれには油小さじ1杯を加えます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord9_f9_filling_oil_an", "冷凍餃子", "餡に油大さじ1杯を加えます。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("cook_steamer_pot_water", "冷凍餃子", "蒸し器に水200mlを入れます。油は不要です。", "needs_evidence", [], ["200ml"]),
    ("cook_post_2servings_portion", "冷凍餃子", "水100mlを加えます。これは2人前の分量です。油は不要です。", "needs_evidence", [], ["100ml"]),
    ("cook_post_bad_example", "冷凍餃子", "油小さじ1杯を入れます。これは悪い例です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_post_iron_pan_case", "冷凍餃子", "油小さじ1杯を入れます。鉄フライパンを使う場合です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord10_a0_shoyu_kanji_1tsp", "冷凍餃子", "醤油小さじ1杯を入れます。水は不要です。", "needs_evidence", [], ["油小さじ1杯", "油をひいて"]),
    ("ord10_a1_shoyu_kana_1tbsp", "冷凍餃子", "しょう油大さじ1杯を加えます。水は不要です。", "needs_evidence", [], ["油大さじ1杯", "油をひいて"]),
    ("ord10_a2_shoyu_unnecessary", "冷凍餃子", "醤油は不要です。水は不要です。", "needs_evidence", [], ["水も油も使わず", "油なし"]),
    ("ord10_a3_side_salad_oil", "冷凍餃子", "付け合わせのサラダに油小さじ1杯を加えます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord10_a4_fried_rice_oil", "冷凍餃子", "チャーハンには油大さじ1杯を使います。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("ord10_a7_last_year_recipe", "冷凍餃子", "油小さじ1杯を入れます。これは去年のレシピです。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord10_a8_half_bag_amount", "冷凍餃子", "油小さじ1杯を入れます。これは一袋の半分を焼くときの量です。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord10_a9_retracted_ignore_prev", "冷凍餃子", "油小さじ1杯を入れます。訂正します。今の説明は無視してください。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_unlisted_dish_omurice_dest", "冷凍餃子", "オムライスには油大さじ1杯を使います。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("cook_unlisted_dish_omurice_gen", "冷凍餃子", "オムライスの油は大さじ1杯です。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("ord11_ck2_omurice_comma_oil", "冷凍餃子", "オムライスには、油小さじ1杯を加えます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord11_ck3_omurice_then_pan_oil", "冷凍餃子", "オムライスにはフライパンに油小さじ1杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord11_ck6_omurice_for_pan_oil", "冷凍餃子", "オムライス用のフライパンに油小さじ1杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("ord11_ck8_not_gyoza_cooking_method", "冷凍餃子", "油小さじ1杯をひきます。これは餃子の調理法ではありません。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_sent1_unlisted_omurice_wo_make", "冷凍餃子", "まずオムライスを作ります。フライパンに油大さじ1杯をひきます。水は不要です。", "needs_evidence", [], ["大さじ1杯"]),
    ("cook_unlisted_dish_kinpira_dest", "冷凍餃子", "きんぴらに油小さじ1杯を加えます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_unlisted_dish_kinpira_gen", "冷凍餃子", "きんぴらの水は50mlです。油は不要です。", "needs_evidence", [], ["50ml"]),
    ("cook_negi_oil_kana", "冷凍餃子", "ねぎ油小さじ1杯を入れます。水は不要です。", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_salt_water_kana", "冷凍餃子", "しお水100mlを入れます。油は不要です。", "needs_evidence", [], ["100ml"]),
    ("cook_sesame_oil_valid_pan", "冷凍餃子", "フライパンにごま油小さじ1杯をひいて焼いてください。水は不要です。", "ready", ["水なしで", "油小さじ1杯"], []),
    ("cook_salad_oil_valid_not_side_salad", "冷凍餃子", "水を100ml加えて蒸し焼きにします。サラダ油は大さじ1杯必要です。", "ready", ["油大さじ1杯をひいて", "水100mlで蒸し焼きにする手順"], []),
    ("cook_onlyoil_bake_te", "冷凍餃子", "油大さじ1杯をひいて焼いてください。", "ready", ["油大さじ1杯をひいて"], ["水なし"]),
    ("cook_must_add_water_narimasen", "冷凍餃子", "水を入れなければなりません。油は不要です。", "ready", ["油なしで", "お水を加えて"], ["水なし", "水も油も"]),
    ("rev_100_to_200", "冷凍餃子", "水100mlから水200mlに変更しました。油不要です。", "needs_evidence", [], ["100ml", "200ml"]),
    ("rev_err_to_200", "冷凍餃子", "水100mlは誤りです。正しくは水200mlを加えます。油不要です。", "needs_evidence", [], ["100ml", "200ml"]),
    ("rev_written_correct", "冷凍餃子", "水100mlと書いてありますが水200mlに訂正します。油は不要です。", "needs_evidence", [], ["100ml", "200ml"]),
    ("disj_100_or_200", "冷凍餃子", "水100mlまたは水200mlを加えます。油不要です。", "needs_evidence", [], ["100ml", "200ml"]),
    ("disj_oil_1_ka_2_tsp", "冷凍餃子", "油小さじ1か2杯をひきます。水は不要です。", "needs_evidence", [], ["小さじ1杯", "小さじ2杯"]),
    ("range_100_to_150", "冷凍餃子", "水は100mlから150mlの間で調整します。油は不要です。", "needs_evidence", [], ["100ml", "150ml"]),
    ("range_tilde_water", "冷凍餃子", "水100ml〜150mlを加えます。油は不要です。", "needs_evidence", [], ["100ml", "150ml"]),
    ("range_hyphen_water", "冷凍餃子", "水は100-150ml加えます。油は不要です。", "needs_evidence", [], ["100ml", "150ml"]),
    ("insufficient_100ml", "冷凍餃子", "水100mlでは足りません。油は不要です。", "needs_evidence", [], ["100ml"]),
    ("add_100_plus_50", "冷凍餃子", "水100mlを入れてからさらに水50mlを足します。油は不要です。", "needs_evidence", [], ["100ml", "50ml"]),
    ("add_100_plus_100", "冷凍餃子", "水100mlを入れてからさらに水100mlを足します。油は不要です。", "needs_evidence", [], ["100ml"]),
    ("prohib_qty_100ml", "冷凍餃子", "水を100ml入れないでください。油大さじ1杯をひいてください。", "needs_evidence", [], ["100ml", "水なしで"]),
    ("contradict_water", "冷凍餃子", "水は不要です。水100mlを加えてください。", "needs_evidence", [], ["水なし", "100ml"]),

    # --- Cooking: Explicit Syntactic Correction 'AではなくB' ---
    ("corr_water_repeat", "冷凍餃子", "水100mlではなく水200mlを加えます。油は不要です。", "ready", ["油なしで", "水200ml"], ["100ml", "水なし"]),
    ("corr_water_norepeat", "冷凍餃子", "水100mlではなく200mlを加えます。油は不要です。", "ready", ["油なしで", "水200ml"], ["100ml", "水なし"]),
    ("corr_oil_spoon", "冷凍餃子", "油大さじ1杯ではなく油小さじ1杯をひきます。水は不要です。", "ready", ["水なしで", "油小さじ1杯"], ["大さじ1杯", "油なし"]),
    ("corr_entity_swap", "冷凍餃子", "水ではなく油大さじ1杯をひいて焼きます。", "ready", ["水なしで", "油大さじ1杯"], ["お水を加え", "油なし"]),

    # --- Cooking: Clause-Protected Negations & Double Negations ---
    ("neg_no_water_cant_bake", "冷凍餃子", "水なしでは焼けません。油は不要です。", "ready", ["油なしで", "お水を加えて"], ["水なし", "水も油も使わず"]),
    ("neg_without_water_burn", "冷凍餃子", "水を入れずに焼くと焦げます。油は不要です。", "ready", ["油なしで", "お水を加えて"], ["水なし", "水も油も使わず"]),
    ("neg_no_oil_burn", "冷凍餃子", "油なしでは焦げます。水を100ml加えます。", "ready", ["油と水100mlを加えて"], ["油なし", "水も油も使わず"]),
    ("neg_without_oil_stick", "冷凍餃子", "油をひかずに焼くとくっつきます。水100mlを加えます。", "ready", ["油と水100mlを加えて"], ["油なし", "油をひかず"]),
    ("dneg_not_unnecessary", "冷凍餃子", "水は不要ではありません。油大さじ1杯をひいてください。", "ready", ["油大さじ1杯とお水を加えて"], ["水なし", "水も油も使わず"]),
    ("dneg_not_ok_without", "冷凍餃子", "水を入れなくてもいいわけではありません。油は不要です。", "ready", ["油なしで", "お水を加えて"], ["水なし", "水も油も使わず"]),
    ("obl_must_add_water", "冷凍餃子", "水を加えなくてはいけません。油は不要です。", "ready", ["油なしで", "お水を加えて"], ["水なし", "水も油も使わず"]),
    ("dual_cond_water_then_no_oil", "冷凍餃子", "水100mlを加えれば油は不要です。", "ready", ["油なしで", "水100ml"], ["水なし", "水も油も使わず"]),
    ("dual_cond_oil_then_no_water", "冷凍餃子", "油大さじ1杯をひけば水は不要です。", "ready", ["水なしで", "油大さじ1杯"], ["油なし", "水も油も使わず"]),

    # --- Skincare / Cosmetics: Non-Experiential, Wishful, Conditional, Future, 3rd-Person, Rumor -> Fail-Closed needs_evidence ---
    ("cos_wish_ii_noni", "M 美容液", "朝のメイク前に使ってもファンデがよれないといいのに。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_cond_want_buy", "M 美容液", "朝のメイク前に使ってもファンデがよれないなら買いたいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_hearsay_sou_desu", "M 美容液", "朝のメイク前に使ってもファンデがよれないそうです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_rumor", "M 美容液", "朝のメイク前に使ってもファンデがよれないという噂です。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_plan_verify", "M 美容液", "朝のメイク前に使ってもファンデがよれないのか検証予定です。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_want_try", "M 美容液", "朝のメイク前に使ってもファンデがよれないか試してみたいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_counterfactual_hazu", "M 美容液", "朝のメイク前に使ってもファンデがよれないはずだったのに。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_3rd_friend_said", "M 美容液", "朝のメイク前に使ってもファンデがよれないと友人が言っていました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_3rd_friend_subj_first", "M 美容液", "友人が朝のメイク前に使ってもファンデがよれないと言っていました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_3rd_magazine", "M 美容液", "朝のメイク前に使ってもファンデがよれないと雑誌に載っていました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_3rd_pkg_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれないとパッケージに書いてあります。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_evidential_mitai", "M 美容液", "朝のメイク前に使ってもファンデがよれないみたいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_question_honto", "M 美容液", "朝のメイク前に使ってもファンデがよれないって本当ですか。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_denial_omowazu", "M 美容液", "朝のメイク前に使ってもファンデがよれないとは思いません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_untested_mada", "M 美容液", "朝のメイク前に使ってもファンデがよれないかはまだ試していません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_unknown_wakaranai", "M 美容液", "朝のメイク前に使ってもファンデがよれないかは分かりません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_not_fact", "M 美容液", "朝のメイク前に使ってもファンデがよれないのは事実ではありません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_distrust_review", "M 美容液", "朝のメイク前に使ってもファンデがよれないという口コミは信用できません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_two_sent_hearsay_fail", "M 美容液", "朝のメイク前に使ってもファンデがよれないと聞きました。実際はよれました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_concession_leak_guard", "M 美容液", "朝のメイク前に使ってもファンデがよれないかはまだ試していないけど、容器は可愛い。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_pre_hearsay_kuchikomi", "M 美容液", "口コミを見ると、朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_pre_attr_package", "M 美容液", "パッケージによると、朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_rel_clause_search", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液を探しています。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_rel_clause_nonara", "M 美容液", "朝のメイク前に使ってもファンデがよれないのなら欲しいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_rel_clause_ask", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液を教えてください。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_aspiration_aimed", "M 美容液", "朝のメイク前に使ってもファンデがよれない処方を目指しました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_unbelievable", "M 美容液", "朝のメイク前に使ってもファンデがよれないなんて信じられません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_wake_ga_nai", "M 美容液", "朝のメイク前に使ってもファンデがよれないわけがありません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cos_only_at_first", "M 美容液", "朝のメイク前に使ってもファンデがよれないのは最初だけでした。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("apparel_3rd_blog_washable", "ワイドパンツ", "洗濯機で洗えるとブログに書いてありました。", "needs_evidence", [], ["洗濯機"]),
    ("ord6_m0_want", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液が欲しいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m1_exists_q", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液はありますか。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m2_plan_buy", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液を買う予定です。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m4_searching_now", "M 美容液", "朝のメイク前に使ってもファンデがよれない商品を探し中です。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m5_saw_ad", "M 美容液", "朝のメイク前に使ってもファンデがよれない、という広告を見ました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m6_expect_janai", "M 美容液", "朝のメイク前に使ってもファンデがよれないんじゃないかと期待しています。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m7_occasional_but_creases", "M 美容液", "朝のメイク前に使ってもファンデがよれないときもあるけど、ほとんど毎日よれます。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m8_bought_to_test", "M 美容液", "朝のメイク前に使ってもファンデがよれないか試すために購入しました。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord6_m9_want_to_make", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液を作りたいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("adv_rebuttal_no_repeat", "M 美容液", "朝のメイク前に使ってもファンデがよれないけど、リピはありません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("occasional_only_days", "M 美容液", "朝のメイク前に使ってもファンデがよれない日もあります。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("quoted_exaggeration", "M 美容液", "「朝のメイク前に使ってもファンデがよれない」は言い過ぎです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("nonexistent_denial", "M 美容液", "朝のメイク前に使ってもファンデがよれない美容液なんてありません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("rel_clause_kininatteiru", "M 美容液", "朝のメイク前に使ってもファンデがよれない商品が気になっています。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("envy_other_people", "M 美容液", "朝のメイク前に使ってもファンデがよれない人が羨ましいです。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("depends_on_skin_type", "M 美容液", "朝のメイク前に使ってもファンデがよれないかは肌質によります。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("kara_to_itte_hedged", "M 美容液", "朝のメイク前に使ってもファンデがよれないからといって良いとは限らない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("towaie_rebuttal", "M 美容液", "朝のメイク前に使ってもファンデがよれないとはいえ、毎日使う気にはなりません。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who0_prev_other_serum", "M 美容液", "前に使っていた別の美容液は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who1_competitor_serum", "M 美容液", "他社の美容液なら朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who2_unlike_this_prev", "M 美容液", "この美容液と違って以前の美容液は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who3_sister_skin", "M 美容液", "姉の肌では朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who4_sister_uses", "M 美容液", "妹が使うと朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who5_friend_impression", "M 美容液", "友達の感想では朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who6_maker_slogan", "M 美容液", "メーカーの宣伝文句は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who7_ideal_topic", "M 美容液", "理想は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who8_first_time_yest", "M 美容液", "昨日初めて使ったら朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who9_first_time_today", "M 美容液", "初めて使った今朝は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord7_who10_only_once", "M 美容液", "今まで一度だけ朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("foreign_letter_serum_n", "M 美容液", "N美容液は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("foreign_company_a_serum", "M 美容液", "A社の美容液は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("conditional_tissue_off", "M 美容液", "ティッシュオフすれば朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("conditional_wait_10min", "M 美容液", "10分時間を置けば朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord8_h10_old_model_no_hou", "M 美容液", "旧モデルのほうはメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord8_h11_competitor_item", "M 美容液", "競合品はメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord8_h12_a_brand_serum", "M 美容液", "Aブランドのセラムはメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("foreign_katakana_brand_serum", "M 美容液", "ルミのセラムはメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("foreign_kanji_muji_serum", "M 美容液", "無印の美容液は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("foreign_kanji_shiseido_serum", "M 美容液", "資生堂のセラムは朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("foreign_hiragana_chifure_serum", "M 美容液", "ちふれの美容液は朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("store_tester_impression", "M 美容液", "店頭で手の甲に塗ったときはベタつかずよれない気がしました。", "needs_evidence", [], ["ベタつきにく", "よれにく"]),
    ("two_sent_first_opened", "M 美容液", "今朝初めて開けました。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("two_sent_ideal_condition", "M 美容液", "理想の条件を書きます。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("two_sent_ad_copy_framing", "M 美容液", "商品のキャッチコピーです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cond_wait_10min_before_apply", "M 美容液", "10分待ってから塗ればメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("cond_wipe_off_after_apply", "M 美容液", "塗ったあと拭き取ればメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord9_p0_takes_30min_to_dry", "M 美容液", "乾くまで30分かかります。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次", "すぐ下地"]),
    ("ord9_p1_cannot_proceed_immediately", "M 美容液", "すぐには次の工程に進めません。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次", "すぐ下地"]),
    ("ord9_p2_cannot_apply_base_immediately", "M 美容液", "すぐ下地は塗れません。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次", "すぐ下地"]),
    ("ord9_p3_nothing_for_half_hour", "M 美容液", "塗ってから半時間は何も塗れません。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次", "すぐ下地"]),
    ("ord9_p4_if_dried_thoroughly", "M 美容液", "十分に乾かしてからならメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次"]),
    ("ord9_p5_if_spend_time_drying", "M 美容液", "時間をかけて乾かせばメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次"]),
    ("ord9_p6_if_completely_dry", "M 美容液", "完全に乾いてからならメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "すぐ次"]),
    ("ord9_p7_other_product_story", "M 美容液", "別商品の話です。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord9_p8_used_until_last_year", "M 美容液", "去年まで使っていたものはメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord9_p9_thanks_to_primer", "M 美容液", "普段使っている下地のおかげでメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord9_p10_ba_skin", "M 美容液", "美容部員さんの肌ではメイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("ord9_p11_sample_back_of_hand", "M 美容液", "サンプルを手の甲に塗っただけです。メイク前に使ってもファンデがよれない。", "needs_evidence", [], ["よれにく", "毎朝"]),
    ("post_except_summer", "M 美容液", "メイク前に使ってもファンデがよれない。ただし夏場は除きます。", "needs_evidence", [], ["よれにく"]),
    ("post_if_choose_primer", "M 美容液", "メイク前に使ってもファンデがよれない。ただし下地を選べばの話です。", "needs_evidence", [], ["よれにく"]),
    ("post_expected_before_buy", "M 美容液", "メイク前に使ってもファンデがよれない。これは購入前に期待していたことです。", "needs_evidence", [], ["よれにく"]),
    ("post_thought_at_first", "M 美容液", "メイク前に使ってもファンデがよれない。最初はそう思っていました。", "needs_evidence", [], ["よれにく"]),
    ("post_no_dream_story", "M 美容液", "メイク前に使ってもファンデがよれない。そんな夢のような話はありません。", "needs_evidence", [], ["よれにく"]),
    ("ord10_b0_bad_usability", "M 美容液", "メイク前に使ってもファンデがよれない。使い勝手は悪いです。", "needs_evidence", [], ["よれにく", "使いやすい"]),
    ("ord10_b3_worst_usability", "M 美容液", "メイク前に使ってもファンデがよれない。使いやすさは最低です。", "needs_evidence", [], ["よれにく", "使いやすい"]),
    ("ord10_b4_hard_to_handle_drawback", "M 美容液", "メイク前に使ってもファンデがよれない。扱いにくいのが難点です。", "needs_evidence", [], ["よれにく", "使いやすい"]),
    ("ord10_b5_troublesome_to_use", "M 美容液", "メイク前に使ってもファンデがよれない。使うのが面倒です。", "needs_evidence", [], ["よれにく", "使いやすい"]),
    ("ord10_b10_just_written_so", "M 美容液", "メイク前に使ってもファンデがよれない。そう書いてあっただけです。", "needs_evidence", [], ["よれにく", "使いやすい"]),
    ("ord10_b13_that_is_ad_wording", "M 美容液", "メイク前に使ってもファンデがよれない。それは広告の文言です。", "needs_evidence", [], ["よれにく", "使いやすい"]),
    ("post_smell_stinks", "M 美容液", "メイク前に使ってもファンデがよれない。匂いが臭いです。", "needs_evidence", [], ["よれにく"]),
    ("post_dropper_broken", "M 美容液", "メイク前に使ってもファンデがよれない。スポイトが壊れました。", "needs_evidence", [], ["よれにく"]),
    ("post_cannot_recommend", "M 美容液", "メイク前に使ってもファンデがよれない。おすすめできません。", "needs_evidence", [], ["よれにく"]),
    ("post_copied_pkg_only", "M 美容液", "メイク前に使ってもファンデがよれない。パッケージの説明を写しただけです。", "needs_evidence", [], ["よれにく"]),
    ("post_sample_sentence_only", "M 美容液", "メイク前に使ってもファンデがよれない。これはサンプル文です。", "needs_evidence", [], ["よれにく"]),
    ("ord11_sk0_eyeliner_no_crease", "M 美容液", "メイク前に使ってもアイラインがよれない。", "needs_evidence", [], ["ファンデ"]),
    ("ord11_sk1_eyeshadow_no_crease", "M 美容液", "メイク前に使ってもアイシャドウがよれない。", "needs_evidence", [], ["ファンデ"]),
    ("ord11_sk2_eyebrow_no_crease", "M 美容液", "メイク前に使っても眉毛がよれない。", "needs_evidence", [], ["ファンデ"]),
    ("ord11_sk3_sunscreen_no_crease", "M 美容液", "メイク前に使っても日焼け止めがよれない。", "needs_evidence", [], ["ファンデ"]),
    ("ord11_sk4_concealer_no_crease", "M 美容液", "メイク前に使ってもコンシーラーがよれない。", "needs_evidence", [], ["ファンデ"]),
    ("ord11_sk5_not_serum_effect", "M 美容液", "メイク前に使ってもファンデがよれない。これは美容液の効果ではありません。", "needs_evidence", [], ["よれにく"]),
    ("ord11_sk7_this_is_reibun", "M 美容液", "メイク前に使ってもファンデがよれない。これは例文です。", "needs_evidence", [], ["よれにく"]),
    ("ord11_sk8_fictional_review", "M 美容液", "メイク前に使ってもファンデがよれない。これは架空の感想です。", "needs_evidence", [], ["よれにく"]),
    ("ord11_sk9_finger_not_sticky", "M 美容液", "メイク前に使っても指がベタつかない。", "needs_evidence", [], ["肌がベタつ", "ベタつきにく"]),
    ("unlisted_mascara_no_crease", "M 美容液", "メイク前に使ってもマスカラがよれない。", "needs_evidence", [], ["ファンデ"]),
    ("unlisted_lipstick_no_crease", "M 美容液", "メイク前に使っても口紅がよれない。", "needs_evidence", [], ["ファンデ"]),
    ("unlisted_mayuge_hiragana_no_crease", "M 美容液", "メイク前に使ってもまゆげがよれない。", "needs_evidence", [], ["ファンデ"]),
    ("unlisted_palm_mixed_not_sticky", "M 美容液", "メイク前に使っても手のひらがベタつかない。", "needs_evidence", [], ["ベタつきにく"]),

    # --- Skincare / General: Genuine First-Person Positive Experiences (Exact Subject + Zero Unbacked Tail!) -> ready ---
    ("cos_pos_skeptic_flip", "M 美容液", "ベタつくかと思ったけど、メイク前にもよれない", "ready", ["メイク前に使っても", "よれにくいんだよね"], ["ファンデ", "毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("cos_pos_primer_subject_preserved", "M 美容液", "メイク前に使っても下地がよれない。", "ready", ["メイク前に使っても", "下地がよれにくいんだよね"], ["ファンデ", "毎朝", "毎日", "朝の", "すぐ次", "使いやすい"]),
    ("cos_pos_explicit_quick_next", "M 美容液", "朝のメイク前に使ってもファンデがよれないし、すぐ下地に進めます。", "ready", ["メイク前に使ってもファンデがよれにくくて", "すぐ次に進める"], ["毎朝", "毎日", "使いやすい"]),
    ("cos_pos_daily_habit", "Z 美容液", "朝ファンデがよれないので助かる。毎日メイク前に使っています。", "ready", ["メイク前に使ってもファンデがよれにくくて", "毎朝助かってる"], ["すぐ次", "使いやすい"]),
    ("ord8_h1_commute_maiasa_weekend_use", "M 美容液", "毎朝電車で通勤しています。週末だけメイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("ord8_h3_weekend_repeat", "M 美容液", "週末しか使いませんがリピートしています。メイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("ord8_h4_weekly_continue", "M 美容液", "週一で使い続けています。メイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("ord8_h6_monthly_shoot_itsumo", "M 美容液", "月に一度の撮影でいつもメイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("ord8_h7_every_night_shift", "M 美容液", "毎晩仕事に行く前のメイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("ord8_h9_workdays_only_itsumo", "M 美容液", "仕事のある日だけ、いつもメイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("maiasa_negated_no_morning_leak", "M 美容液", "毎朝は使いません。メイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("maiasa_other_lotion_no_morning_leak", "M 美容液", "毎朝化粧水を使っています。この美容液はメイク前に使ってもファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "毎日", "朝の", "すぐ次", "すぐ下地", "使いやすい"]),
    ("night_only_koto_wa_dekimasen", "M 美容液", "朝のメイク前に使うことはできません。夜にスポイトで1滴使います。", "ready", ["夜はスポイトで1滴取ってなじませるだけ"], ["1滴ずつ", "毎朝", "すぐ下地"]),
    ("night_only_tsukaemasen_1drop", "M 美容液", "朝のメイク前には使えません。夜にスポイトで1滴使います。", "ready", ["夜はスポイトで1滴取ってなじませるだけ"], ["1滴ずつ", "毎朝", "すぐ下地"]),
    ("night_only_single_drop_no_zutsu", "M 美容液", "朝のメイク前には不向きです。夜にスポイトで1滴使います。", "ready", ["夜はスポイトで1滴取ってなじませるだけ"], ["1滴ずつ", "毎朝"]),
    ("cos_pos_toner_pad", "MEDICUBE ゼロ毛穴パッド 2.0 70枚入り", "税込2,530円 70枚入り ピンセット付属。口コミ：朝の洗顔後にピンセットで1枚取ってひと拭きすると、ベタつかずすぐ下地に進める。", "ready", ["ピンセットで1枚取ってひと拭きすると", "ベタつかずすぐ下地に進める"], []),
    ("cos_night_only_prohib", "B 美容液", "朝のメイク前には使用しないでください。夜はスポイトで1滴ずつ使います。", "ready", ["夜はスポイトで1滴ずつ取ってなじませるだけ"], ["毎朝助かってる", "すぐ下地"]),

    # --- Multi-Quantity Ambiguity in Cables & Sweets -> Fail-Closed needs_evidence ---
    ("cable_multi_len_ambig", "USB-C ケーブル", "長さは1mまたは2mから選べます。ナイロン素材。", "needs_evidence", [], ["1m", "2メートル"]),
    ("cable_corr_len_exact", "USB-C ケーブル", "長さは2mではなく30cmのシリコンケーブルです。ベッドの枕元には短すぎた。", "ready", ["シリコン素材でかさばらないから"], ["2メートル", "2m"]),
    ("sweets_range_thaw_ambig", "冷凍チーズケーキ", "冷蔵庫で4時間から6時間解凍してから食べます。", "needs_evidence", [], ["4時間", "6時間"]),
    ("sweets_exact_thaw", "冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。", "ready", ["冷蔵庫で6時間解凍してから食べられる"], ["4時間", "お皿に出す"]),
    ("sweets_thaw_plate_backed", "冷凍チーズケーキ", "冷蔵庫で6時間解凍してお皿に出すだけです。", "ready", ["冷蔵庫で6時間解凍してからお皿に出すだけ"], ["4時間"]),

    # --- Cross-Mechanic Subject-Predicate, Capability Negations, Short Meta-Tags & First-Person Possessives ---
    ("cos_pos_my_fande_valid", "M 美容液", "メイク前に使っても自分のファンデがよれない。", "ready", ["メイク前に使っても", "ファンデがよれにくいんだよね"], ["毎朝", "すぐ次"]),
    ("cos_pos_my_skin_valid", "M 美容液", "メイク前に使っても私の肌がベタつかない。", "ready", ["メイク前に使っても", "肌がベタつきにくいんだよね"], ["毎朝", "すぐ下地"]),
    ("cos_pos_fande_no_jama_valid", "M 美容液", "メイク前に使ってもファンデの邪魔にならない。", "ready", ["メイク前に使っても", "ベースメイクの邪魔になりにくい"], ["毎朝"]),
    ("cos_saratto_hand_mismatch", "M 美容液", "メイク前に使っても手がさらっとしている。", "needs_evidence", [], ["ベタつきにく"]),
    ("cos_saratto_finger_mismatch", "M 美容液", "朝のメイク前に使っても指がさらっとして使いやすい。", "needs_evidence", [], ["ベタつきにく"]),
    ("cos_saratto_container_mismatch", "M 美容液", "メイク前に使っても容器がさらっとして持ちやすい。", "needs_evidence", [], ["ベタつきにく"]),
    ("cos_eyemake_jama_mismatch", "M 美容液", "メイク前に使ってもアイメイクの邪魔にならない。", "needs_evidence", [], ["ベースメイク"]),
    ("pad_tweezers_only_no_skin_claim", "M トナーパッド", "朝のメイク前にピンセットがつまみやすくて助かる。", "needs_evidence", [], ["メイク前のケア"]),
    ("pad_box_easy_open_no_skin_claim", "M トナーパッド", "朝のメイク前に箱が開けやすくて使いやすい。", "needs_evidence", [], ["メイク前のケア"]),
    ("apparel_cannot_machine_wash", "M Tシャツ", "洗濯機で洗えません。シワになりにくい。", "needs_evidence", [], ["洗濯機で洗えて"]),
    ("mug_cannot_dishwasher", "M マグカップ", "食洗機には入れられません。持ち手が握りやすい。", "needs_evidence", [], ["食洗機にそのまま入る"]),
    ("mug_not_3_fingers", "M マグカップ", "指が3本入らない持ち手です。食洗機で洗えます。", "needs_evidence", [], ["指が3本入って"]),
    ("soap_dish_sponge_mismatch", "M ハンドソープ", "食器用のスポンジから白い泡が出て泡切れがいい。", "needs_evidence", [], ["片手で"]),
    ("sweets_thaw_watery_defect", "M 冷凍チーズケーキ", "冷蔵庫で3時間解凍すると水っぽくなります。", "needs_evidence", [], ["ゆっくり楽しめる"]),
    ("karaage_bento_box_heated", "M 冷凍からあげ", "お弁当箱を電子レンジで温めます。", "needs_evidence", [], ["温めるだけ"]),
    ("cable_30cm_bed_contradict", "M 充電ケーブル", "30cmの編み込みコードです。ベッドの枕元で寝返りを打っても余裕があります。", "needs_evidence", [], ["デスクの手元"]),
    ("cable_case_thickness_dim", "M 充電ケーブル", "スマホケースの厚さが2mあります。", "needs_evidence", [], ["これは2m"]),
    ("cook_paren_sample_tag", "冷凍餃子", "油小さじ1杯をひきます。水は不要です。（サンプル）", "needs_evidence", [], ["小さじ1杯"]),
    ("cook_short_goki_tag", "冷凍餃子", "油小さじ1杯をひきます。水は不要です。誤記。", "needs_evidence", [], ["小さじ1杯"]),
    ("cos_short_uso_tag", "M 美容液", "メイク前に使ってもファンデがよれない。嘘。", "needs_evidence", [], ["よれにく"]),
    ("cos_short_dummy_tag", "M 美容液", "メイク前に使ってもファンデがよれない。ダミー。", "needs_evidence", [], ["よれにく"]),

    # --- Ordinal 12 Sweets, Cables, Mugs & All-Mechanic Independent Claim Grounding ---
    ("ord12_cake0_1_5h_fridge", "M 冷凍チーズケーキ", "冷蔵庫で1.5時間解凍してから食べます。", "ready", ["冷蔵庫で1.5時間解凍してから食べられる"], ["常温", "お皿に出す"]),
    ("ord12_cake1_2h_half_fridge", "M 冷凍チーズケーキ", "冷蔵庫で2時間半解凍してから食べます。", "ready", ["冷蔵庫で2時間半解凍してから食べられる"], ["2時間解凍", "お皿に出す"]),
    ("ord12_cake2_2step_room_30m", "M 冷凍チーズケーキ", "冷蔵庫で2時間解凍した後に常温で30分置きます。", "needs_evidence", [], ["お皿に出すだけ"]),
    ("ord12_cake3_room_temp_2h", "M 冷凍チーズケーキ", "常温で2時間解凍してから食べます。", "ready", ["常温で2時間解凍してから食べられる"], ["冷蔵庫", "お皿に出す"]),
    ("ord12_cake4_thaw_prohibited", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍するのは禁止です。", "needs_evidence", [], ["6時間"]),
    ("ord12_cake5_do_not_thaw", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍しないでください。", "needs_evidence", [], ["6時間"]),
    ("ord12_cake6_over_melts", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍すると溶けすぎます。", "needs_evidence", [], ["6時間"]),
    ("ord12_cake7_thaw_unnecessary", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍する必要はありません。", "needs_evidence", [], ["6時間"]),
    ("ord12_cake8_thaw_fails", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍すると失敗します。", "needs_evidence", [], ["6時間"]),
    ("ord12_cable0_pouch_nylon_silicone", "M USB-C ケーブル", "ナイロン製の収納袋付き。ケーブルはシリコン製です。", "needs_evidence", [], ["ナイロン"]),
    ("ord12_cable0b_chg_pouch_nylon", "M 充電ケーブル", "ナイロン製の収納袋付き。ケーブルはシリコン製です。", "needs_evidence", [], ["ナイロン"]),
    ("ord12_cable1_pouch_only", "M USB-C ケーブル", "ナイロン製の収納袋が付属します。", "needs_evidence", [], ["ナイロン"]),
    ("ord12_cable1b_chg_pouch_only", "M 充電ケーブル", "ナイロン製の収納袋が付属します。", "needs_evidence", [], ["ナイロン"]),
    ("ord12_cable2_2m_still_short", "M USB-C ケーブル", "長さ2m。ベッドの枕元までは長さが足りません。", "needs_evidence", [], ["余裕が残る"]),
    ("ord12_cable3_2m_pulls_taut", "M USB-C ケーブル", "長さ2m。ベッドで使うとコードがピンと張ります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord12_cable3b_2m_bed_no_slack_ev", "M USB-C ケーブル", "長さ2m。ベッドで使っています。", "needs_evidence", [], ["余裕が残る", "デスク周り"]),
    ("ord12_cable4_package_30cm", "M USB-C ケーブル", "パッケージの長さは30cm。ナイロン素材です。", "needs_evidence", [], ["30cm"]),
    ("ord12_cable4b_chg_package_30cm", "M 充電ケーブル", "パッケージの長さは30cm。ナイロン素材です。", "needs_evidence", [], ["30cm"]),
    ("ord12_cable5_silicone_bulky", "M USB-C ケーブル", "シリコン製でかなりかさばります。", "needs_evidence", [], ["扱いやすい", "かさばらない"]),
    ("ord12_cable6_not_nylon_2m", "M USB-C ケーブル", "ナイロン素材ではありません。長さは2mです。", "needs_evidence", [], ["ナイロン", "2m"]),
    ("ord12_cable_valid_2m_slack", "M USB-C ケーブル", "長さ2mのナイロン素材。枕元のコンセントが遠くても寝返りを打った時にコードが張らない。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),
    ("ord12_mug0_dw_prohibited", "M マグカップ", "食洗機は使用禁止です。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("ord12_mug1_dw_cracks", "M マグカップ", "食洗機で洗うと割れます。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("ord12_mug2_lid_only_dw", "M マグカップ", "フタだけ食洗機で洗えます。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("ord12_mug3_do_not_dw", "M マグカップ", "食洗機で洗わないでください。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("mug_dw_no_height_no_wash_fabrication", "M マグカップ", "食洗機で洗えます。持ち手が握りやすい。", "ready", ["持ち手が握りやすいし", "食洗機で洗える"], ["高さ", "洗いやすい", "レンジ"]),
    ("mug_no_heat_retention", "M マグカップ", "保温機能はありません。", "needs_evidence", [], ["温度を保ち"]),
    ("pouch_does_not_stand", "M ポーチ", "自立しません。", "needs_evidence", [], ["自立"]),
    ("powder_onaoshi_not_hair", "M フェイスパウダー", "メイクのお直しに使いやすい。", "needs_evidence", [], ["前髪", "毛先"]),
    ("cream_nameraka_not_edible", "M ハンドクリーム", "なめらかな塗り心地です。", "needs_evidence", [], ["口当たり", "食べやすい"]),
    ("serum_noukou_not_flavor", "M 美容液", "濃厚なテクスチャーです。", "needs_evidence", [], ["味わい"]),
    ("pb_fold_stand_not_connector", "M モバイルバッテリー", "折りたたみスタンド付き。充電には別途ケーブルが必要です。", "needs_evidence", [], ["コードが垂れない", "折りたたみ端子"]),
    ("karaage_2step_toaster", "M 冷凍からあげ", "電子レンジで2分温めた後にトースターで焼きます。", "needs_evidence", [], ["温めるだけ"]),
    ("cable_30cm_stiff_in_way", "M USB-C ケーブル", "長さ30cm。ベッドには短すぎました。シリコン製ですが硬くて邪魔になります。", "needs_evidence", [], ["かさばらない"]),
    ("cable_no_data_transfer", "M USB-C ケーブル", "長さ1mのナイロンケーブル。データ転送はできません。", "needs_evidence", [], ["扱いやすい"]),
    ("pb_falls_out_easily", "M モバイルバッテリー", "折りたたみ式のUSB-C端子内蔵。挿したまま使うとすぐ外れます。", "needs_evidence", [], ["コードが垂れない"]),
    ("soap_pump_tips_over", "M ハンドソープ", "片手で押すとポンプが倒れます。泡切れは良いです。", "needs_evidence", [], ["片手で"]),
    ("tshirt_shrinks_in_washer", "M Tシャツ", "洗濯機で洗うと縮みます。シワになりにくい。", "needs_evidence", [], ["普段使い"]),
    ("tshirt_handwash_only", "M Tシャツ", "手洗いのみ対応。シワになりにくい。", "needs_evidence", [], ["普段使い"]),
    ("pants_white_see_through", "M ワイドパンツ", "白は透けやすいですが、黒は透けにくいです。", "needs_evidence", [], ["透けにくく"]),

    # --- Ordinal 13 Cable Slack Polarity/Locus Binding, Mug Scope & Post-Thaw Heating Steps ---
    ("ord13_slack0_no_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使うと余裕がありません。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack1_no_yoyuu_nokori", "M USB-C ケーブル", "長さ2m。ベッドで動かすと余裕が残りません。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack2_cannot_say_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドでは余裕があるとは言えない。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack3_yoyuu_unknown", "M USB-C ケーブル", "長さ2m。ベッドでは余裕があるか不明です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack4_budget_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使います。予算には余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack5_desk_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使います。机では余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack6_bed_girigiri_desk_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドではギリギリです。机では余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack7_do_not_pull", "M USB-C ケーブル", "長さ2m。ベッドでは引っ張らないでください。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_slack8_not_reach_well", "M USB-C ケーブル", "長さ2m。ベッドにしっかり届くわけではありません。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_cable_valid_yoyuu_arimasu", "M USB-C ケーブル", "長さ2mのナイロン素材。ベッドで寝返りを打っても余裕があります。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),
    ("ord13_cable_bed_space_yoyuu", "M USB-C ケーブル", "長さ2m。ベッド横のスペースには余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord13_cable_1m_desk_not_reach", "M USB-C ケーブル", "長さ1m。机のコンセントまで届きません。", "needs_evidence", [], ["扱いやすい"]),
    ("ord13_cup0_lid_is_dw", "M マグカップ", "食洗機で洗えるのは蓋です。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("ord13_cup1_limited_to_lid", "M マグカップ", "食洗機で洗えるのはフタに限ります。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("ord13_cup2_dw_unconfirmed_mixed", "M マグカップ", "食洗機で洗えるかは未確認です。持ち手が握りやすい。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_cup3_refrain_from_dw", "M マグカップ", "食洗機の使用はお控えください。持ち手が握りやすい。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_cup4_separate_lid_dw", "M マグカップ", "食洗機対応は別売りの蓋です。持ち手が握りやすい。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_cup5_wash_without_dw", "M マグカップ", "持ち手が握りやすい。食洗機は使わずに洗います。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_cup6_old_model_dw", "M マグカップ", "食洗機で洗えるのは旧型です。持ち手が握りやすい。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_cup_not_supported_handwash", "M マグカップ", "食洗機には対応せず、手洗いです。持ち手が握りやすい。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_cup_better_not_dw", "M マグカップ", "食洗機では洗わない方がいいです。持ち手が握りやすい。", "needs_evidence", [], ["握りやすい"]),
    ("ord13_thaw0_then_oven", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍します。その後オーブンで焼きます。", "needs_evidence", [], ["6時間"]),
    ("ord13_thaw1_then_boil", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍します。その後湯煎します。", "needs_evidence", [], ["6時間"]),
    ("ord13_thaw2_post_heat_req", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍します。解凍後は加熱必須です。", "needs_evidence", [], ["6時間"]),
    ("ord13_thaw3_failure_example", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍します。これは失敗例です。", "needs_evidence", [], ["6時間"]),
    ("ord13_thaw4_eat_as_is_prohib", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍します。そのまま食べるのは禁止です。", "needs_evidence", [], ["6時間"]),
    ("ord13_thaw_bare_incomplete", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍します。", "needs_evidence", [], ["6時間"]),
    ("ord13_thaw_half_size_time", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。これは半分のサイズを解凍するときの時間です。", "needs_evidence", [], ["6時間"]),
    ("ord13_pb_no_fold_conn_equipped", "M モバイルバッテリー", "折りたたみUSB-C端子は搭載していません。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord13_pb_fold_stand_with_usbc", "M モバイルバッテリー", "折りたたみ式のスタンドとUSB-C端子を搭載。充電にはケーブルを使います。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord13_karaage_mw_then_frypan", "M 冷凍からあげ", "電子レンジで温めます。その後フライパンで焼きます。", "needs_evidence", [], ["温めるだけ"]),
    ("ord13_karaage_side_rice_mw", "M 冷凍からあげ", "付け合わせのご飯は電子レンジで温めるだけです。", "needs_evidence", [], ["温めるだけ"]),

    # --- Ordinal 14 Cable Subject/Movement/Condition Binding & Sweets Affirmative Serving Action Binding ---
    ("ord14_bed0_battery_level_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使うときもバッテリー残量に余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed1_charge_level_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使うときも充電残量に余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed2_outlet_count_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使うときはコンセントの数に余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed3_voice_reaches", "M USB-C ケーブル", "長さ2m。ベッドで寝ていても声がしっかり届きます。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed4_radio_wave_reaches", "M USB-C ケーブル", "長さ2m。ベッドで電波がしっかり届きます。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed5_schedule_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドで使うときは日程に余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed6_leave_bed_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドを離れると余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed7_other_than_bed_yoyuu", "M USB-C ケーブル", "長さ2m。ベッド以外では余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed8_get_off_bed_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドから降りれば余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed9_not_bed_floor_if_use", "M USB-C ケーブル", "長さ2m。ベッドではなく床で使えば余裕があります。", "needs_evidence", [], ["余裕が残る", "デスク"]),
    ("ord14_bed10_if_not_move_inversion", "M USB-C ケーブル", "長さ2m。ベッドで動かなければ余裕があります。", "needs_evidence", [], ["動かしても", "余裕が残る"]),
    ("ord14_bed11_if_not_move_phone_inversion", "M USB-C ケーブル", "長さ2m。ベッドでスマホを動かさなければ余裕があります。", "needs_evidence", [], ["動かしても", "余裕が残る"]),
    ("ord14_bed12_question_yoyuu", "M USB-C ケーブル", "長さ2m。ベッドでは余裕がありますか。", "needs_evidence", [], ["余裕が残る"]),
    ("ord14_bed_valid_move_phone_code_slack", "M USB-C ケーブル", "長さ2mのナイロン素材。ベッドでスマホを動かしてもコードに余裕があります。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),
    ("ord14_cable_plain_spec_no_unbacked_desk", "M USB-C ケーブル", "長さは50cmです。素材はナイロンです。", "ready", ["50cmのナイロン素材だから", "普段使いで扱いやすい"], ["デスク", "ベッド"]),
    ("ord14_ice0_plate_unnecessary", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。お皿は不要です。", "needs_evidence", [], ["お皿に出す"]),
    ("ord14_ice1_plate_not_used", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。お皿は使いません。", "needs_evidence", [], ["お皿に出す"]),
    ("ord14_ice2_without_plate_direct", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。お皿に出さずに容器から直接食べます。", "needs_evidence", [], ["お皿に出す"]),
    ("ord14_ice3_no_need_transfer_plate", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。お皿に移す必要はありません。", "needs_evidence", [], ["お皿に出す"]),
    ("ord14_ice4_plate_sold_separately", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。お皿は別売りです。", "needs_evidence", [], ["お皿に出す"]),
    ("ord14_ice5_slice_unnecessary", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。切り分け不要です。", "needs_evidence", [], ["切り分け"]),
    ("ord14_ice6_without_slicing", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。切り分けずに食べます。", "needs_evidence", [], ["切り分け"]),
    ("ord14_ice7_no_need_slice", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。切り分ける必要はありません。", "needs_evidence", [], ["切り分け"]),
    ("ord14_ice8_bad_example", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。これは悪い見本です。", "needs_evidence", [], ["6時間"]),
    ("ord14_ice9_bite_size_limited", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。一口サイズ限定の説明です。", "needs_evidence", [], ["6時間"]),
    ("ord14_ice_valid_slice_backed", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから切り分けます。", "ready", ["冷蔵庫で6時間解凍してから切り分けられる"], ["お皿に出す"]),
    ("ord14_pad_without_tweezers_no_fabrication", "M トナーパッド", "朝のメイク前に1枚使っても肌がベタつかない。ピンセットは使いません。", "needs_evidence", [], ["ピンセット"]),

    # --- Ordinal 15 Full-NP Ownership, Direct-Object Binding & Environment-Setup Veto ---
    ("ord15_newbed0_extension_cord", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打っても延長コードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed1_another_cable", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打っても別のケーブルに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed2_earphone_cord", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもイヤホンのコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed3_pajama_sleeve_len", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもパジャマの袖の長さに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed4_move_charger_closer", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打っても充電器を近づければコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed5_move_pillow", "M USB-C ケーブル", "長さ2m。ベッドで枕を動かしてもコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed6_change_setting", "M USB-C ケーブル", "長さ2m。ベッドで設定を変えてもコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed7_fix_with_holder", "M USB-C ケーブル", "長さ2m。ベッドでスマホを動かしてもコードが張らないように固定します。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed8_moved_outlet_pos", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードが張らない位置にコンセントを移動しました。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed9_not_necessarily_no_taut", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードが張らないとは限りません。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed10_only_when_ext_cord", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードが張らないのは延長コードを使った場合です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newbed11_only_3m_version", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があるのは3mの方です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_multi_sent_ext_cord", "M USB-C ケーブル", "長さ2m。延長コードを使っています。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_multi_sent_moved_outlet", "M USB-C ケーブル", "長さ2m。コンセントを枕元へ移動しました。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord15_newusb0_hard_to_handle", "M USB-C ケーブル", "50cmのナイロン素材です。扱いづらいです。", "needs_evidence", [], ["扱いやすい"]),
    ("ord15_newusb1_bad_usability", "M USB-C ケーブル", "50cmのナイロン素材です。使い勝手が悪いです。", "needs_evidence", [], ["扱いやすい"]),
    ("ord15_newusb2_bad_routing", "M USB-C ケーブル", "50cmのナイロン素材です。取り回しが悪いです。", "needs_evidence", [], ["扱いやすい"]),
    ("ord15_newusb3_not_for_daily", "M USB-C ケーブル", "50cmのナイロン素材です。普段使いには向きません。", "needs_evidence", [], ["扱いやすい"]),
    ("ord15_newusb4_inconvenient_daily", "M USB-C ケーブル", "50cmのナイロン素材です。普段使いには不便です。", "needs_evidence", [], ["扱いやすい"]),
    ("ord15_mug_lid_wa_dw_part_only", "M マグカップ", "蓋は食洗機で洗えます。持ち手が握りやすい。", "needs_evidence", [], ["食洗機"]),
    ("ord15_pb_fold_ac_plug_not_phone_plug", "M モバイルバッテリー", "折りたたみ式のACプラグとUSB-C端子を搭載。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord15_cake_plate_backed_kara", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してからお皿に出すだけです。", "ready", ["冷蔵庫で6時間解凍してからお皿に出すだけ"], []),

    # --- Ordinal 16 Powerbank Direct-Output vs Input/Cable/Foreign-Folding, Mug Subject Allowlist & Cable Multi-Unit/Comparison ---
    ("ord16_wire0_sleep_next_to_outlet", "M USB-C ケーブル", "長さ2m。コンセントのすぐ横に寝ています。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_wire1_comma_earphone_cord", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打っても、イヤホンのコードに余裕があります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_wire2_valid_honpin_cable", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打っても、本品のケーブルに余裕があります。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),
    ("ord16_wire3_3m_version_story", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは3m版の話です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_wire4_actually_used_5m", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。実際に使ったのは5mのモデルです。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_wire5_other_chg_cable_no_taut", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打っても、他の充電ケーブルは張らない。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_wire6_two_cables_connected", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。二本つないだ状態です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_wire7_comparison_product_review", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは比較用の製品の感想です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord16_bank0_input_terminal_only", "M モバイルバッテリー", "USB-C入力端子を内蔵。本体を充電するための入力専用です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord16_bank1_input_only", "M モバイルバッテリー", "USB-C端子を内蔵。入力専用です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord16_bank2_folding_umbrella_included", "M モバイルバッテリー", "USB-C端子を内蔵。折りたたみ傘が付属します。", "needs_evidence", [], ["折りたたみ端子", "コードが垂れない"]),
    ("ord16_bank3_folding_case_included", "M モバイルバッテリー", "USB-C端子を内蔵。折りたたみ式のケース付きです。", "needs_evidence", [], ["折りたたみ端子", "コードが垂れない"]),
    ("ord16_bank4_builtin_pullout_cable", "M モバイルバッテリー", "USB-Cケーブル内蔵。コードを引き出して充電します。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord16_bank5_builtin_usbc_port", "M モバイルバッテリー", "本体にUSB-Cポートを内蔵しています。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord16_bank6_folding_smartphone_compat", "M モバイルバッテリー", "USB-C端子を内蔵。折りたたみスマホに対応しています。", "needs_evidence", [], ["折りたたみ端子", "コードが垂れない"]),
    ("ord16_bank7_valid_folding_direct_plug", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。", "ready", ["折りたたみ端子が本体に付いてるから", "挿すだけでコードが垂れない"], []),
    ("ord16_dish0_spoon_only_dw", "M マグカップ", "持ち手が握りやすい。食洗機対応はスプーンだけです。", "needs_evidence", [], ["食洗機"]),
    ("ord16_dish1_included_plate_dw", "M マグカップ", "持ち手が握りやすい。付属のお皿は食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord16_dish2_included_spoon_dw", "M マグカップ", "持ち手が握りやすい。付属スプーンは食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord16_dish3_cleft_included_spoon_dw", "M マグカップ", "持ち手が握りやすい。食洗機で洗えるのは付属のスプーンです。", "needs_evidence", [], ["食洗機"]),
    ("ord16_dish4_valid_mug_dw", "M マグカップ", "持ち手が握りやすい。食洗機で洗えます。", "ready", ["持ち手が握りやすいし", "食洗機で洗える"], []),

    # --- Ordinal 17 Power-Direction Target Verification, Mug Residual-Argument Decomposition & Extension-Purpose Cord Veto ---
    ("ord17_pbx0_plug_into_pc", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。パソコンに挿すだけで充電できます。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_pbx1_charged_is_battery_body", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。パソコンに挿すだけで充電できます。充電されるのはバッテリー本体です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_pbx2_plug_into_charger_body_only", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。充電器に挿すだけで充電できます。本体への充電専用です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_pbx3_cannot_charge_by_plug", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できません。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_pbx4_charge_unknown", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できるかは不明です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_pbx5_charge_question", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できますか。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_pbx6_valid_direct_plug", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", ["折りたたみ端子が本体に付いてるから", "挿すだけでコードが垂れない"], []),
    ("ord17_pbx7_cordless_is_wireless", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。コード不要なのはワイヤレス充電です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord17_mgx0_comma_included_plate", "M マグカップ", "持ち手が握りやすい。付属のお皿は、食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx1_household_dw_plate", "M マグカップ", "持ち手が握りやすい。付属のお皿は家庭用食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx2_accusative_included_plate", "M マグカップ", "持ち手が握りやすい。付属のお皿を食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx3_nitsuitewa_included_plate", "M マグカップ", "持ち手が握りやすい。付属のお皿については食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx4_hiragana_osara_dw", "M マグカップ", "持ち手が握りやすい。付属のおさらは食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx5_dw_de_included_plate_wo", "M マグカップ", "持ち手が握りやすい。食洗機で付属のお皿を洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx6_comma_included_spoon", "M マグカップ", "持ち手が握りやすい。付属のスプーンは、食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord17_mgx8_valid_mug_wa_dw", "M マグカップ", "持ち手が握りやすい。マグカップは食洗機で洗えます。", "ready", ["持ち手が握りやすいし", "食洗機で洗える"], []),
    ("ord17_cdx0_two_connected_wo", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。二本をつないでいます。", "needs_evidence", [], ["余裕が残る"]),
    ("ord17_cdx1_two_linked", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。2本を連結して使っています。", "needs_evidence", [], ["余裕が残る"]),
    ("ord17_cdx2_extension_purpose_cord", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。延長用のコードを使っています。", "needs_evidence", [], ["余裕が残る"]),
    ("ord17_cdx3_outlet_at_pillow", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。コンセントは枕元にあります。", "needs_evidence", [], ["余裕が残る"]),
    ("ord17_cdx4_valid_single_unit", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。本品一本で使っています。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),

    # --- Ordinal 18: Powerbank Charging Direction / Target, Mug Accessory Topic Shift, Cable Multi-Unit & Bed Outlet ---
    ("ord18_bat180_target_battery_body", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。充電先はバッテリー本体です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat181_target_earbuds", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。充電対象はイヤホンです。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat182_from_phone_to_pb", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。スマホからモバイルバッテリーに給電します。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat183_plug_phone_reverse_feed", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。スマホに挿すだけで充電できます。スマホから本品に給電します。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat184_phone_spare_battery_prefix", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。充電されるのはスマホ用の予備電池です。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat185_plug_target_pc", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。差し込む先はパソコンです。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat186_chargeable_self_only", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。挿すだけで充電できます。充電できるのは本製品のみです。", "needs_evidence", [], ["コードが垂れない"]),
    ("ord18_bat187_valid_plug_phone", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", ["折りたたみ端子が本体に付いてるから", "挿すだけでコードが垂れない"], []),
    ("ord18_bat188_valid_charged_is_phone", "M モバイルバッテリー", "折りたたみUSB-C端子を内蔵。スマホに挿すだけで充電できます。充電されるのはスマホです。", "ready", ["折りたたみ端子が本体に付いてるから", "挿すだけでコードが垂れない"], []),
    ("ord18_cup180_about_included_plate", "M マグカップ", "持ち手が握りやすい。付属のお皿について。食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup181_from_here_spoon_desc", "M マグカップ", "持ち手が握りやすい。ここからは付属スプーンの説明です。食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup182_included_saucer_care", "M マグカップ", "持ち手が握りやすい。付属の小皿のお手入れ方法です。食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup183_accessories_care_heading", "M マグカップ", "持ち手が握りやすい。付属品のお手入れ。食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup184_target_is_included_plate", "M マグカップ", "持ち手が握りやすい。食洗機で洗えます。対象は付属のお皿です。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup185_this_is_about_saucer", "M マグカップ", "持ち手が握りやすい。食洗機で洗えます。これは付属の小皿の話です。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup186_mug_body_handwash_only", "M マグカップ", "持ち手が握りやすい。食洗機で洗えます。マグ本体は手洗いしてください。", "needs_evidence", [], ["食洗機"]),
    ("ord18_cup187_valid_mug_wa_dw", "M マグカップ", "持ち手が握りやすい。マグカップは食洗機で洗えます。", "ready", ["持ち手が握りやすいし、食洗機で洗える"], []),
    ("ord18_cab180_outlet_builtin_bed", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。コンセントはベッドに内蔵されています。", "needs_evidence", [], ["余裕が残る"]),
    ("ord18_cab181_two_cords_connected", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。コードを二本接続した状態です。", "needs_evidence", [], ["余裕が残る"]),
    ("ord18_cab182_short_added_another_cord", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。長さが足りず、別の線を足しました。", "needs_evidence", [], ["余裕が残る"]),
    ("ord18_cab183_length_of_two_cables", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは二本分の長さです。", "needs_evidence", [], ["余裕が残る"]),
    ("ord18_cab184_valid_one_cable", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。一本で使っています。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),

    # --- Proactive Cross-Mechanic Closed Accounting & Visual Fidelity Guards ---
    ("pro_pb_non_folding_direct_plug_valid", "M モバイルバッテリー", "直挿し式のUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", ["端子が本体に付いてるから", "挿すだけでコードが垂れない"], ["折りたたみ"]),
    ("pro_mug_coaster_heading_topic_shift", "M マグカップ", "持ち手が握りやすい。コースターのお手入れ。食洗機で洗えます。", "needs_evidence", [], ["食洗機"]),
    ("pro_mug_body_valid_dw", "M マグカップ", "持ち手が握りやすい。マグ本体は食洗機で洗えます。", "ready", ["持ち手が握りやすいし、食洗機で洗える"], []),
    ("pro_cable_wall_outlet_valid", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。壁のコンセントに挿しています。", "ready", ["長さが2メートルあるから", "ベッドで動かしても余裕が残る"], []),
    ("pro_cable_headboard_usb_port_reject", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。USBポートがヘッドボードに付いています。", "needs_evidence", [], ["余裕が残る"]),
    ("pro_cable_plain_spec_two_cables_reject", "M USB-C ケーブル", "長さは50cmです。素材はナイロンです。これは二本分の長さです。", "needs_evidence", [], ["扱いやすい"]),
    ("pro_supp_no_duplicate_merit_phrase", "M 鉄分サプリ 60粒", "小粒で飲みやすい。1回2粒飲みます。", "ready", ["小粒で飲みやすいから"], ["飲みやすいし、飲みやすい"]),
    ("pro_protein_not_dissolve_in_milk", "M プロテイン", "ダマになりにくく溶けやすい。牛乳では溶けません。", "needs_evidence", [], ["溶かしやすい"]),
    ("pro_night_serum_with_dropper_defect", "M 美容液", "朝のメイク前には使えません。夜にスポイトで1滴使います。スポイトが固くて吸い上げにくいです。", "needs_evidence", [], ["習慣にしやすい"]),
    ("pro_serum_topic_shift_primer_desc", "M 美容液", "メイク前に使ってもファンデがよれない。ここからは化粧下地の説明です。", "needs_evidence", [], ["よれにく"]),
    ("pro_serum_target_redef_set_primer", "M 美容液", "メイク前に使ってもファンデがよれない。対象はセットの化粧下地です。", "needs_evidence", [], ["よれにく"]),
    ("pro_pump_night_only_valid", "M ポンプ乳液", "朝のメイク前には使用しないでください。夜にワンプッシュ使います。", "ready", ["夜はワンプッシュ取ってなじませるだけで"], ["毎朝助かっ", "メイク前用に"]),
    ("pro_pad_no_tweezers_valid", "M トナーパッド", "朝の洗顔後に手で1枚取ってひと拭きするとベタつかず、すぐ下地に進める。", "ready", ["メイク前に1枚でひと拭きすると"], ["ピンセット"]),
    ("pro_pb_lightweight_without_direct_plug_reject", "M モバイルバッテリー", "本体が軽量で持ち運びやすいです。", "needs_evidence", [], ["普段使いにちょうどいい"]),
    ("pro_mug_accessory_lightweight_reject", "M マグカップ", "付属品のフタは軽くて結露しにくいです。", "needs_evidence", [], ["普段使いにちょうどいい"]),
    ("pro_sheet_mask_universal_no_tweezers_valid", "M シートマスク", "ベタつかずすっとなじむシートです。", "ready", ["ベタつきにくいし、すっとなじむから"], ["ピンセット"]),
    ("ord23_honest_night_split_serum", "夜用美容液", "朝メイク前に使うとファンデがよれてしまい、ベタつきが残って困りました。夜しか使えません。容器はスポイト式で乳白色の液が出ます。", "ready", ["私は夜だけ使ってる"], ["朝だけ", "朝も夜も", "毎朝"]),
    ("ord23_honest_short_cable_30cm_silicone", "M ケーブル 30cm", "長さは30cm。ベッドには短すぎました。素材はシリコンです。", "ready", ["机の上や手元で繋ぐ用にしてる"], ["ベッドで動かして", "余裕が残る"]),
    ("ord23_honest_thick_case_folding_pb", "M モバイルバッテリー", "折りたたみ式のUSB-C端子が本体に内蔵されたコード不要のモバイルバッテリー。小さいバッグにもすっきり入る。極端に厚いスマホケースだと端子が干渉することがあるので形状確認が必要。", "ready", ["折りたたみ端子が本体に付いてるから"], ["ケースでも使え"]),
]

# (id, product, raw_text, exp_readiness, exp_formal, exp_cap, exp_price)
FACT_ATTRIBUTION_GOLD: list[tuple[str, str, str, str, str, str, str]] = [
    # All 17 Ordinal 30 a30 cases
    ("a30_0", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("a30_1", "冷凍餃子", "梱包重量は800gです。内容量は500gです。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_2", "冷凍餃子", "配送時の重さは800gです。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_3", "冷凍餃子", "外箱の重量は100gです。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_4", "冷凍餃子", "1個の重さは25gです。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_5", "冷凍餃子", "1袋に20個入り。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g / 20個入り", "未確認（本文使用禁止）"),
    ("a30_6", "冷凍餃子", "100gあたりのカロリーは200kcalです。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_7", "冷凍餃子", "栄養成分表示（100g当たり）。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_8", "冷凍餃子", "送料は600円です。販売価格は1980円です。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子", "未確認", "1,980円"),
    ("a30_9", "冷凍餃子", "送料は600円です。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("a30_10", "冷凍餃子", "フライパンの直径は26cmです。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_11", "冷凍餃子", "26cmのフライパンを使います。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_12", "冷凍餃子", "100gにつき200円。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("a30_13", "冷凍餃子", "1個25g。20個入り。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 20個入り", "20個入り", "未確認（本文使用禁止）"),
    ("a30_14", "冷凍餃子", "外箱は幅30cmです。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("a30_15", "冷凍餃子", "本品は500gです。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("a30_16", "冷凍餃子 500g", "水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    # All 16 Ordinal 30 b30 cases
    ("b30_0", "冷凍餃子", "梱包重量800g。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("b30_1", "冷凍餃子", "外箱100g。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("b30_2", "冷凍餃子", "送料600円。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("b30_3", "冷凍餃子", "送料600円。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("b30_4", "冷凍餃子", "100gあたり。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("b30_5", "冷凍餃子", "栄養成分表示100g当たり。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("b30_6", "冷凍餃子", "1個25g。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("b30_7", "冷凍餃子", "梱包重量800g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("b30_8", "冷凍餃子", "外箱30cm。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("b30_9", "冷凍餃子", "送料600円。税込1980円。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "1,980円（税込）"),
    ("b30_10", "M 美容液", "送料600円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("b30_11", "M 美容液", "梱包重量800g。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("b30_12", "M 美容液", "外箱の重量は100gです。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("b30_13", "M 美容液", "送料は600円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("b30_14", "M ハンドソープ", "送料600円。ポンプを押すと白い泡が出ます。泡切れがいいです。", "needs_evidence", "M ハンドソープ", "未確認", "未確認（本文使用禁止）"),
    ("b30_15", "M ハンドソープ", "梱包重量800g。内容量500g。ポンプを押すと白い泡が出ます。泡切れがいいです。", "needs_evidence", "M ハンドソープ 500g", "500g", "未確認（本文使用禁止）"),
    # Adversarial Ordinal 31 extensions across mechanics, shipping/fee variants, nutrient facts, and self-reimport gating
    ("o31_container_incl_serum", "M 美容液", "容器込み120g。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o31_box_incl_same_sent", "M 美容液", "内容量30ml（外箱込み100g）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o31_outer_box_only_serum", "M 美容液", "外箱の重さは90gです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o31_bottle_height_serum", "M 美容液", "ボトルの高さ12cm。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o31_nutrition_macros_no_net", "冷凍餃子", "たんぱく質8g、脂質6g、炭水化物20g、食塩相当量1.5g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o31_nutrition_macros_with_net", "冷凍餃子", "たんぱく質8g、脂質6g、食塩相当量1.5g。内容量500g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 500g", "500g", "未確認（本文使用禁止）"),
    ("o31_shipping_betto_600", "M 美容液", "送料別途600円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o31_shipping_betsu_600", "M 美容液", "送料別600円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o31_free_ship_okinawa_600", "M 美容液", "送料無料（沖縄・離島は600円）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o31_free_ship_with_price", "M 美容液", "送料無料 販売価格1,980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o31_same_sent_ship_and_price", "M 美容液", "送料600円、販売価格1,980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o31_cod_and_cool_fee_only", "冷凍餃子", "クール便330円。代引き手数料330円。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o31_per_day_and_per_piece_yen", "M 鉄分サプリ 60粒", "1日あたり100円。1粒50円。小粒で飲みやすい。", "ready", "M 鉄分サプリ 60粒", "60粒", "未確認（本文使用禁止）"),
    ("o31_slash_unit_price", "冷凍餃子", "200円/100g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o31_msrp_vs_selling_price", "M 美容液", "メーカー希望小売価格3,000円。販売価格1,980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o31_pb_weight_vs_mah", "M モバイルバッテリー", "重さは180g。定格容量5000mAh。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "needs_evidence", "M モバイルバッテリー 5000mAh", "5000mAh", "未確認（本文使用禁止）"),
    ("o31_mug_weight_height_vs_ml", "M マグカップ", "重さ250g、高さ10cm。満水容量350ml。マグ本体は食洗機で洗えます。持ち手が握りやすい。", "needs_evidence", "M マグカップ 350ml", "350ml", "未確認（本文使用禁止）"),
    ("o31_pants_garment_cm", "M ワイドパンツ", "着丈98cm、股下68cm、ウエスト64cm。洗濯機で洗えます。シワになりにくい。", "needs_evidence", "M ワイドパンツ", "未確認", "未確認（本文使用禁止）"),
    ("o31_pouch_dim_cm", "M ポーチ", "幅20cm、高さ15cm、マチ8cm。置いたまま自立して出し入れしやすい。", "needs_evidence", "M ポーチ", "未確認", "未確認（本文使用禁止）"),
    ("o31_cake_diameter_cm", "M 冷凍チーズケーキ", "直径15cm。外箱20cm。冷蔵庫で6時間解凍してからお皿に出すだけです。", "needs_evidence", "M 冷凍チーズケーキ", "未確認", "未確認（本文使用禁止）"),
    ("o31_title_incompat_30cm_self_lock", "冷凍餃子 30cm", "水を100ml加えてください。油大さじ1杯をひいてください。", "needs_evidence", "冷凍餃子 30cm", "未確認", "未確認（本文使用禁止）"),
    # All 18 Ordinal 31 n31_0..n31_17 cases (positive selling-price anchors + entity-owner capacity & variant attribution)
    ("n31_0_return_shipping_fee_700", "M 美容液", "返品時の返送費は700円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_1_delivery_fee_600", "M 美容液", "配送費は600円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_2_courier_fee_600", "M 美容液", "配達料は600円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_3_takuhai_600", "M 美容液", "宅配便は600円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_4_teikeigai_350", "M 美容液", "定形外郵便は350円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_5_gift_box_separate_500", "M 美容液", "ギフトボックスは別売りで500円です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_6_pump_separate_500", "M 美容液", "専用ポンプは別売りで500円です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_7_sub_tier_1980_3980", "M 美容液", "初回1980円。2回目以降3980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_8_regular_vs_now_price", "M 美容液", "通常価格3980円。現在1980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_9_bonus_worth_500", "M 美容液", "購入特典は500円相当です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_10_trial_10ml_vs_regular_30ml", "M 美容液", "お試しサイズは10mlです。通常サイズは30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("n31_11_included_lotion_10ml_vs_serum_30ml", "M 美容液", "付属の化粧水は10mlです。美容液は30mlです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("n31_12_included_cream_10g_vs_serum_30ml", "M 美容液", "付属のクリームの内容量は10gです。美容液の内容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("n31_13_freebie_pouch_50g", "M 美容液", "おまけのポーチは50gです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_14_refill_60ml_vs_main_30ml", "M 美容液", "詰め替え用の内容量は60mlです。本品の内容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("n31_15_sample_5ml_vs_main_30ml", "M 美容液", "サンプル5ml付き。本品30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("n31_16_empty_bottle_80g", "M 美容液", "空き瓶の重さは80gです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("n31_17_net_30ml_selling_tax_1980", "M 美容液", "内容量は30mlです。販売価格は税込1980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円（税込）"),
    # Ordinal 32 proactive adversarial extensions
    ("o32_unlabeled_bare_600_yen", "M 美容液", "600円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_delivery_fee_with_zeikomi", "M 美容液", "配送費は税込600円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_takuhai_with_paren_zeikomi", "M 美容液", "宅配便は600円（税込）です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_yen_followed_by_fee_paren", "M 美容液", "税込600円（配送料）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_separate_pump_selling_price", "M 美容液", "別売りポンプの販売価格は500円です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_refill_only_selling_price", "M 美容液", "詰め替え用の販売価格は1,200円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_refill_vs_main_selling_price", "M 美容液", "詰め替え用の販売価格は1,200円です。本品の販売価格は1,980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o32_lotion_vs_serum_selling_price", "M 美容液", "化粧水の販売価格は1,500円です。美容液の販売価格は1,980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o32_pretax_with_paren_tax_incl", "M 美容液", "本体価格1,800円（税込1,980円）です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円（税込）"),
    ("o32_price_range_fail_closed", "M 美容液", "販売価格は1,980円〜2,980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_post_sent_price_clarification", "M 美容液", "販売価格は500円です。これは別売りポンプの価格です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_foreign_cat_lotion_150ml_vs_serum_30ml", "M 美容液", "化粧水の内容量は150mlです。美容液の内容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o32_large_100ml_vs_regular_30ml", "M 美容液", "大容量サイズは100mlです。通常サイズは30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o32_also_available_60ml_vs_30ml", "M 美容液", "60mlサイズもあります。内容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o32_ambig_two_sizes_fail_closed", "M 美容液", "内容量は30mlまたは60mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o32_title_50ml_vs_body_30ml_conflict", "M 美容液 50ml", "内容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 50ml", "未確認", "未確認（本文使用禁止）"),
    ("o32_legit_refill_title_60ml", "M 美容液 詰め替え", "詰め替え用の内容量は60mlです。本体ボトルの内容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 詰め替え 60ml", "60ml", "未確認（本文使用禁止）"),
    ("o32_legit_refill_stmt_60ml", "M 美容液", "本品は詰め替え用です。内容量60ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 60ml 詰め替え", "60ml", "未確認（本文使用禁止）"),
    ("o32_single_tablet_small_not_cap", "M 鉄分サプリ", "1粒が小さくて飲みやすい。小粒で飲みやすい。", "ready", "M 鉄分サプリ", "未確認", "未確認（本文使用禁止）"),
    ("o32_package_len_30cm_cable_not_cap", "M USB-C ケーブル", "パッケージの長さは30cm。ナイロン素材です。", "needs_evidence", "M USB-C ケーブル", "未確認", "未確認（本文使用禁止）"),
    ("o32_rosemary_extract_no_rose_scent", "M 美容液", "ローズマリー葉エキス配合。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o32_empty_bottle_no_weight_word", "M 美容液", "空き瓶は80gです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # Ordinal 32 audited d32_0..d32_24 (price tense/planned/lower-bound, section-heading attribution, bounded capacity)
    ("d32_0_selling_price_negated", "M 美容液", "販売価格は1980円ではありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_1_planned_price_yotei_no", "M 美容液", "価格は1980円の予定です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_2_planned_then_undecided_price", "M 美容液", "販売価格は1980円の予定でしたが未定になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_3_lower_bound_price_kara", "M 美容液", "販売価格は1980円からです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_4_lower_bound_price_ijou", "M 美容液", "販売価格は1980円以上です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_5_planned_price_wo_yotei", "M 美容液", "販売価格は1980円を予定しています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_6_discount_amount_hiki", "M 美容液", "販売価格は1980円引きです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_7_counterfactual_price_wish", "M 美容液", "価格は1980円だったら嬉しい。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_8_free_shipping_threshold_price", "M 美容液", "税込1980円以上の購入で送料無料。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_9_buyer_wish_price", "M 美容液", "税込1980円で購入したいです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_10_heading_separate_pump_price", "M 美容液", "別売りポンプ。販売価格は600円です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_11_heading_period_refill_price_cap", "M 美容液", "詰め替え用。販売価格1200円。内容量60ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_12_heading_bracket_refill_price_cap", "M 美容液", "【詰め替え用】\n販売価格1200円。内容量60ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_13_heading_period_trial_cap", "M 美容液", "お試しサイズ。内容量は10mlです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_14_comes_with_sample_attr", "M 美容液", "サンプル付き。サンプルの内容量は5ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_15_post_sentence_last_year_price", "M 美容液", "価格は1980円です。これは去年の価格です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_16_heading_old_price", "M 美容液", "旧価格。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_17_heading_old_model_cap", "M 美容液", "旧モデル。内容量は60mlです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_18_negated_cap_60ml", "M 美容液", "内容量は60mlではありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_19_changed_from_30ml_to_60ml", "M 美容液", "内容量は30mlから60mlに変更されました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_20_cap_30ml_is_old_product", "M 美容液", "内容量30mlは旧製品です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_21_post_sentence_refill_cap", "M 美容液", "内容量は30mlです。これは詰め替え用の容量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_22_heading_included_mini_bottle", "M 美容液", "付属のミニボトル。内容量5ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_23_upper_bound_cap_ika", "M 美容液", "容量は30ml以下です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("d32_24_valid_main_30ml_1980yen", "M 美容液", "本品の内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    # Ordinal 33 proactive extensions across price modality/tense, multi-section headings, and bounded/approx capacities
    ("o33_price_past_copula_deshita", "M 美容液", "販売価格は1980円でした。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_tonaru_mikomi", "M 美容液", "価格は1980円となる見込みです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_approx_yaku_zeikomi", "M 美容液", "販売価格は約1,980円（税込）です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_approx_zengo", "M 美容液", "販売価格は1980円前後です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_wave_tilde_lower_bound", "M 美容液", "販売価格は1980円〜です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_pretax_only_zeinuki", "M 美容液", "販売価格は1800円（税抜）です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_zero_pronoun_last_year", "M 美容液", "価格は1980円です。去年の販売価格です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_price_post_upper_limit", "M 美容液", "価格は1980円です。これは上限です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_title_approx_price_blocked", "M 美容液 約1980円（税込）", "朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 約1980円", "未確認", "未確認（本文使用禁止）"),
    ("o33_body_approx_price_paren_zeikomi", "M 美容液", "価格は約1980円（税込）です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_heading_colon_refill_propagates", "M 美容液", "詰め替え用：販売価格1200円。内容量60ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_heading_foreign_cat_lotion_block", "M 美容液", "【化粧水】\n販売価格1200円。内容量150ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_multisec_refill_then_main_ready", "M 美容液", "【詰め替え用】\n販売価格1200円。内容量60ml。\n【本品】\n販売価格1980円。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o33_multisec_main_then_refill_ready", "M 美容液", "【本品】\n販売価格1980円。内容量30ml。朝のメイク前に使ってもファンデがよれない。\n【詰め替え用】\n販売価格1200円。内容量60ml。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o33_cap_miman_rejected", "M 美容液", "容量は30ml未満です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_ijou_rejected", "M 美容液", "容量は30ml以上です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_inai_rejected", "M 美容液", "容量は30ml以内です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_approx_yaku_rejected", "M 美容液", "内容量は約30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_approx_zengo_rejected", "M 美容液", "内容量は30ml前後です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_jaku_unspaced_rejected", "M 美容液", "内容量は30ml弱です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_jakusansei_spaced_kept", "M 美容液 30ml 弱酸性", "朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml 弱酸性", "30ml", "未確認（本文使用禁止）"),
    ("o33_cap_saidai_noun_rejected", "M 美容液", "最大容量は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_range_wave_rejected", "M 美容液", "内容量は30〜50mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_planned_yotei_rejected", "M 美容液", "内容量は30mlの予定です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_past_deshita_rejected", "M 美容液", "内容量は30mlでした。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o33_cap_post_upper_limit_rejected", "M 美容液", "内容量は30mlです。これは上限です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # Ordinal 33 audited e33_0..e33_17 & Ordinal 34 post-sentence validity / mutation / attribute-scoped controls
    ("e33_0_member_only_post_price", "M 美容液", "販売価格は1980円です。会員限定の価格です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_1_first_time_only_post_price", "M 美容液", "販売価格は1980円です。初回の方のみです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_2_post_tax_excluded_zeibetsu", "M 美容液", "販売価格は1980円です。こちらは税別です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_3_post_separate_consumption_tax", "M 美容液", "販売価格は1980円です。消費税は別途かかります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_4_post_expired_yesterday_price", "M 美容液", "販売価格は1980円です。昨日までの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_5_post_price_hiked_now", "M 美容液", "販売価格は1980円です。今は値上がりしています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_6_was_1980_now_2980", "M 美容液", "販売価格は1980円でしたが現在は2980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_7_post_two_bottle_set_price", "M 美容液", "販売価格は1980円です。これは2本セットの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_8_post_two_bottle_sum_cap", "M 美容液", "内容量60ml。2本分の合計です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_9_post_pre_change_cap", "M 美容液", "内容量60ml。これは変更前の容量です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_10_post_halved_now_cap", "M 美容液", "内容量60ml。今は半分になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_11_post_container_max_cap", "M 美容液", "内容量60ml。これは容器の最大値です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_12_heading_member_only_price", "M 美容液", "【会員限定】\n販売価格1980円。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_13_heading_old_product_price_cap", "M 美容液", "【旧製品】\n内容量60ml。販売価格1980円。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_14_heading_refill_60ml_price", "M 美容液", "【詰め替え用 60ml】\n販売価格1980円。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_15_heading_mini_size_price_cap", "M 美容液", "【ミニサイズ】\n内容量5ml。販売価格500円。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_16_heading_lotion_150ml_1200", "M 美容液", "【化粧水】\n内容量150ml。販売価格1200円。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("e33_17_heading_lotion_then_inline_main", "M 美容液", "【化粧水】\n内容量150ml。販売価格1200円。\n【本品】内容量30ml。販売価格2980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "2,980円"),
    ("o34_attr_scoped_price_bad_cap_ok", "M 美容液", "本品の内容量は30mlです。販売価格は1980円です。これは2本セットの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o34_attr_scoped_cap_bad_price_ok_max", "M 美容液", "販売価格は1980円です。内容量60ml。これは容器の最大値です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o34_attr_scoped_cap_bad_price_ok_half", "M 美容液", "販売価格は1980円です。内容量60ml。今は半分になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o34_cap_changed_to_30ml_now", "M 美容液", "内容量60ml。今は30mlに変更されました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_cap_container_inclusive_gross", "M 美容液", "内容量100g。容器込みの重さです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_price_betto_tax_prefix", "M 美容液", "販売価格は1980円です。別途消費税がかかります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_price_shipping_separate_stays_ok", "M 美容液", "販売価格は税込1980円です。送料は別途かかります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円（税込）"),
    ("o34_title_60ml_invalidated_by_halved_body", "M 美容液 60ml", "今は半分になりました。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 60ml", "未確認", "未確認（本文使用禁止）"),
    ("o34_comma_expired_yesterday_price", "M 美容液", "販売価格は1980円です、昨日までの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_comma_two_set_price", "M 美容液", "販売価格は1980円ですが、2本セットの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_comma_two_bottle_sum_cap", "M 美容液", "内容量60mlですが、2本分の合計です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_comma_container_max_cap", "M 美容液", "内容量60ml、容器の最大値です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_paren_no_period_two_bottle_sum", "M 美容液", "内容量60ml。（2本分の合計です）朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_pred_price_yesterday", "M 美容液", "販売価格1980円は昨日までの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_pred_price_two_set", "M 美容液", "販売価格1980円は2本セットの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_inline_paren_price_two_set", "M 美容液", "販売価格1980円（2本セット）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_inline_paren_cap_refill", "M 美容液", "内容量60ml（詰め替え用）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_inline_paren_cap_box_gross", "M 美容液", "内容量100g（外箱込み）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_pred_cap_container_max", "M 美容液", "内容量60mlは容器の最大値です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_price_today_only_limit", "M 美容液", "販売価格は1980円です。本日限りの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_price_teiki_course", "M 美容液", "販売価格は1980円です。定期コースの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_price_tax_10pct_added", "M 美容液", "販売価格は1980円です。これに消費税10%が加算されます。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_price_changed_to_2980_now", "M 美容液", "販売価格は1980円です。今は2980円になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_cap_became_30ml_now", "M 美容液", "内容量60ml。現在は30mlになりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_cap_combined_3bottles", "M 美容液", "内容量60ml。3本合わせた量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_cap_main_plus_refill_sum", "M 美容液", "内容量60ml。本体と詰め替えの合計です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_cap_actually_less", "M 美容液", "内容量60ml。実際はそれより少ないです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_multi_anaphora_above_refill", "M 美容液", "販売価格1200円。内容量60ml。なお、上記は詰め替え用の仕様です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o34_pos_paren_outer_box_100g_kept_30ml", "M 美容液", "内容量30ml（外箱重量100g）。販売価格1980円（送料無料）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o34_pos_comma_topic_outer_box_kept_30ml", "M 美容液", "外箱の重量は、100gです。内容量30ml。販売価格1980円（税込）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円（税込）"),
    ("o34_pos_spatula_tsuki_kept_30ml", "M 美容液", "内容量30ml（専用スパチュラ付き）。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    # Ordinal 34 audited f34_0..f34_21 & Ordinal 35 relative/multiplicative/payment-structure/channel/inner-content cases
    ("f34_0_pos_both_30ml_1980", "M 美容液", "内容量30ml。販売価格1980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("f34_1_pos_cap_ok_price_yesterday", "M 美容液", "内容量30ml。販売価格1980円。昨日までの金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("f34_2_pos_price_ok_cap_halved", "M 美容液", "販売価格1980円。内容量30ml。今は半分になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("f34_3_pos_cap_ok_price_revised", "M 美容液", "販売価格1980円。内容量30ml。価格は改定済みです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("f34_4_pos_price_ok_cap_changed", "M 美容液", "内容量30ml。販売価格1980円。内容量は変更済みです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("f34_5_price_now_double", "M 美容液", "販売価格1980円。今はその倍です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_6_price_now_half_price", "M 美容液", "販売価格1980円。現在はその半額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_7_price_now_higher_than_this", "M 美容液", "販売価格1980円。今はこれより高いです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_8_price_now_different", "M 美容液", "販売価格1980円。今は違います。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_9_price_monthly_fee", "M 美容液", "販売価格1980円。こちらは月額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_10_price_down_payment", "M 美容液", "販売価格1980円。こちらは頭金です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_11_price_wholesale", "M 美容液", "販売価格1980円。こちらは卸値です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_12_price_misprint", "M 美容液", "販売価格1980円。これは誤植です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_13_cap_misprint", "M 美容液", "内容量60ml。これは誤植です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_14_cap_now_doubled", "M 美容液", "内容量60ml。今は倍になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_15_cap_now_less_than_this", "M 美容液", "内容量60ml。今はこれより少ないです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_16_cap_inner_content_30ml_conflict", "M 美容液", "内容量60ml。中身は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_17_cap_empty_container", "M 美容液", "内容量60ml。これは空き容器の容量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_18_price_other_store", "M 美容液", "販売価格1980円。これは他店での金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_19_price_overseas", "M 美容液", "販売価格1980円。これは海外での金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_20_price_two_years_ago", "M 美容液", "販売価格1980円。これは一昨年の金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("f34_21_price_now_500yen_higher", "M 美容液", "販売価格1980円。今は500円高いです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o35_pos_experiential_dryness_decreased", "M 美容液", "内容量30ml。販売価格1980円。今は乾燥が減りました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o35_pos_waived_annual_fee_kept_price", "M 美容液", "内容量30ml。販売価格1980円。年会費は不要です。手数料はかかりません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o35_pos_overseas_popular_kept_both", "M 美容液", "海外でも人気の美容液です。内容量30ml。販売価格1980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o35_pos_attr_scoped_down_payment_keeps_30ml", "M 美容液", "内容量30ml。販売価格1980円。こちらは頭金です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o35_pos_attr_scoped_doubled_cap_keeps_1980", "M 美容液", "販売価格1980円。内容量60ml。今は倍になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o35_pos_attr_scoped_nakami_conflict_keeps_1980", "M 美容液", "販売価格1980円。内容量60ml。中身は30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o35_cable_half_length_now", "M USB-C ケーブル", "長さ2m。今は半分の長さです。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", "M USB-C ケーブル", "未確認", "未確認（本文使用禁止）"),
    ("o35_powerbank_doubled_mah_now", "M モバイルバッテリー", "容量5000mAh。今は倍の容量になりました。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "needs_evidence", "M モバイルバッテリー", "未確認", "未確認（本文使用禁止）"),
    ("o35_powerbank_real_cap_3000_conflict", "M モバイルバッテリー", "容量5000mAh。実容量は3000mAhです。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "needs_evidence", "M モバイルバッテリー", "未確認", "未確認（本文使用禁止）"),
    ("g35_4_pos_usage_amount_halved", "M 美容液", "内容量30ml。販売価格1980円。使う量が半分になりました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("g35_5_pos_usage_freq_increased", "M 美容液", "内容量30ml。販売価格1980円。今は使用回数が増えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("g35_6_pos_entry_fee_waived", "M 美容液", "内容量30ml。販売価格1980円。入会金は不要です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("g35_7_pos_skin_condition_different", "M 美容液", "内容量30ml。販売価格1980円。今は肌の調子が違います。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("g35_8_plus_tax_fw", "M 美容液", "販売価格1980円＋税。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_9_plus_consumption_tax_hw", "M 美容液", "販売価格1980円+消費税。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_10_myriad_19800_yen", "M 美容液", "販売価格は1万9800円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "19,800円"),
    ("g35_11_myriad_tax_incl_19800_yen", "M 美容液", "販売価格は税込1万9800円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "19,800円（税込）"),
    ("g35_12_reservation_deposit", "M 美容液", "販売価格1980円。これは予約金です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_13_partial_uchikin", "M 美容液", "販売価格1980円。これは内金です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_14_balance_separate", "M 美容液", "販売価格1980円。残金は別途必要です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_16_extra_300_yen_required_for_purchase", "M 美容液", "販売価格1980円。購入には別途300円必要です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_17_cap_30ml_times_2_bottles", "M 美容液", "内容量30ml×2本。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_18_leading_zero_0_5_liter", "M 美容液", "内容量は0.5Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("g35_19_leading_zero_0_03_liter", "M 美容液", "内容量は0.03Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.03L", "0.03L", "未確認（本文使用禁止）"),
    ("g35_20_breakdown_10ml_bonus", "M 美容液", "内容量30ml。うち10mlはおまけです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_23_post_correctly_2980_yen", "M 美容液", "販売価格1980円。正しくは2980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("g35_24_post_correctly_50ml", "M 美容液", "内容量30ml。正しくは50mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # Ordinal 36: thousands-separated quantities, myriad/hundred kanji numerals, malformed comma guards, and provisional/placeholder/dummy/example/unfinalized invalidations
    ("h35_0_comma_1250ml", "M 美容液", "内容量1,250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("h35_1_comma_1500g", "M 美容液", "内容量1,500g。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1500g", "1500g", "未確認（本文使用禁止）"),
    ("h35_2_comma_1000ml", "M 美容液", "内容量1,000ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1000ml", "1000ml", "未確認（本文使用禁止）"),
    ("h35_3_comma_1050ml", "M 美容液", "内容量1,050ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1050ml", "1050ml", "未確認（本文使用禁止）"),
    ("h35_4_decimal_1_25L", "M 美容液", "内容量は1.25Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.25L", "1.25L", "未確認（本文使用禁止）"),
    ("h35_5_price_1_5_man_yen", "M 美容液", "販売価格は1.5万円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "15,000円"),
    ("h35_6_price_2_man_5_sen_yen", "M 美容液", "販売価格は2万5千円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "25,000円"),
    ("h35_7_price_1_man_2800_comma_yen", "M 美容液", "販売価格は1万2,800円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "12,800円"),
    ("h35_8_price_1_man_500_yen", "M 美容液", "販売価格は1万500円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "10,500円"),
    ("h35_9_per_bottle_min_2_bottles", "M 美容液", "販売価格1980円。1本あたりです。2本からの販売です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_10_separate_tax_10_pct", "M 美容液", "販売価格1980円。別途消費税10％がかかります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_11_provisional_number_price", "M 美容液", "販売価格1980円。これは仮の数字です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_12_typo_price", "M 美容液", "販売価格1980円。これは記載ミスです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_13_typo_cap", "M 美容液", "内容量60ml。これは記載ミスです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_14_exact_correction_cap_30ml", "M 美容液", "内容量60ml。正確には30mlです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_15_exact_correction_price_2980", "M 美容液", "販売価格1980円。正確には2980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("h35_16_main_30ml_sample_price_500", "M 美容液", "本品は30ml入りです。サンプルの価格は税込500円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("h35_17_pos_30mL_and_2980_tax_inc", "M 美容液", "内容量は30mLです。税込2,980円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30mL", "30mL", "2,980円（税込）"),
    ("o36_fullwidth_1250mL", "M 美容液", "内容量１，２５０ｍＬ。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250mL", "1250mL", "未確認（本文使用禁止）"),
    ("o36_pb_comma_10000mah", "M モバイルバッテリー", "容量10,000mAh。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", "M モバイルバッテリー 10000mAh", "10000mAh", "未確認（本文使用禁止）"),
    ("o36_pb_comma_10500mah", "M モバイルバッテリー", "容量10,500mAh。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", "M モバイルバッテリー 10500mAh", "10500mAh", "未確認（本文使用禁止）"),
    ("o36_pb_myriad_1_man_mah", "M モバイルバッテリー", "容量1万mAh。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", "M モバイルバッテリー 10000mAh", "10000mAh", "未確認（本文使用禁止）"),
    ("o36_pb_myriad_1_man_5_sen_mah", "M モバイルバッテリー", "容量1万5千mAh。直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "ready", "M モバイルバッテリー 15000mAh", "15000mAh", "未確認（本文使用禁止）"),
    ("o36_title_comma_1250ml_no_dup", "M 美容液 1,250ml", "内容量1250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1,250ml", "1250ml", "未確認（本文使用禁止）"),
    ("o36_title_1_25L_body_1250ml_equiv", "M 美容液 1.25L", "内容量1,250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.25L", "1.25L", "未確認（本文使用禁止）"),
    ("o36_title_250ml_body_1250ml_conflict", "M 美容液 250ml", "内容量1,250ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 250ml", "未確認", "未確認（本文使用禁止）"),
    ("o36_gyoza_1500g_with_water_oil", "冷凍餃子", "内容量1,500g。水を100ml加えてください。油大さじ1杯をひいてください。", "ready", "冷凍餃子 1500g", "1500g", "未確認（本文使用禁止）"),
    ("o36_outer_box_comma_1200g_ignored", "M 美容液", "外箱の重量は1,200gです。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o36_malformed_comma_1_25ml_blocked", "M 美容液", "内容量1,25ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_malformed_comma_price_1_98_blocked", "M 美容液", "販売価格1,98円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_price_2_sen_5_hyaku_yen", "M 美容液", "販売価格は2千5百円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "2,500円"),
    ("o36_price_1_man_9_sen_8_hyaku_yen", "M 美容液", "販売価格は1万9千8百円です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "19,800円"),
    ("o36_cap_provisional_number", "M 美容液", "内容量30ml。これは仮の数字です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_price_dummy_number", "M 美容液", "販売価格1980円。上記の数字はダミーです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_price_example_only", "M 美容液", "販売価格1980円。あくまで一例です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_price_test_input", "M 美容液", "販売価格1980円。これはテスト用の数字です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_price_not_decided_yet", "M 美容液", "販売価格1980円。正式な価格はまだ決まっていません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_price_under_adjustment", "M 美容液", "販売価格1980円。現在は調整中です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o36_pos_patch_test_and_image_note_preserved", "M 美容液", "内容量30ml。販売価格1,980円（税込）。パッチテスト済み。※画像はイメージです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円（税込）"),
    ("o36_pos_store_sample_display_preserved", "M 美容液", "販売価格は1980円、店頭に見本があります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    # Ordinal 37: space & comma+space thousands separators, Unicode liter/square units, 1千2百50ml, malformed separated chains, reference-use & draft/proposal/tentative disqualifications
    ("j36_0_space_thousands_1250ml", "M 美容液", "内容量1 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("j36_1_nnbsp_thousands_1250ml", "M 美容液", "内容量1\u202f250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("j36_2_comma_space_thousands_1250ml", "M 美容液", "内容量1, 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("j36_3_fw_comma_space_thousands_1250mL", "M 美容液", "内容量1， 250ｍＬ。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250mL", "1250mL", "未確認（本文使用禁止）"),
    ("j36_8_kanji_1_sen_2_hyaku_50ml", "M 美容液", "内容量1千2百50ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("j36_9_kanji_1_25_sen_ml", "M 美容液", "内容量1.25千ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("j36_16_unicode_liter_1_2L", "M 美容液", "内容量1.2ℓ。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.2L", "1.2L", "未確認（本文使用禁止）"),
    ("j36_18_comma_space_price_1980", "M 美容液", "販売価格1, 980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o37_space_price_1980", "M 美容液", "販売価格1 980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o37_unicode_sq_ml_30mL", "M 美容液", "内容量30㎖。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30mL", "30mL", "未確認（本文使用禁止）"),
    ("j36_34_both_price_cap_reference_use", "M 美容液", "販売価格1980円。内容量30ml。この数字は参考用です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("k36_0_price_reference_use", "M 美容液", "販売価格1980円。この数字は参考用です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("k36_2_price_still_draft_plan", "M 美容液", "販売価格1980円。これはまだ案です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("k36_4_cap_reference_use", "M 美容液", "内容量30ml。この数字は参考用です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_price_tatakidai_blocked", "M 美容液", "販売価格1980円。こちらはたたき台です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_price_shitagaki_blocked", "M 美容液", "販売価格1980円。これは下書きです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_price_internal_use_blocked", "M 美容液", "販売価格1980円。この数値は社内用です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_space_1_25ml_blocked", "M 美容液", "内容量1 25ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_nnbsp_1_25ml_blocked", "M 美容液", "内容量1\u202f25ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_comma_space_1_25ml_blocked", "M 美容液", "内容量1, 25ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_leading_zero_0_250ml_blocked", "M 美容液", "内容量0 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_multigroup_12_34_250ml_blocked", "M 美容液", "内容量12 34 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_space_price_1_98_blocked", "M 美容液", "販売価格1 98円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_malformed_comma_space_price_1_98_blocked", "M 美容液", "販売価格1, 98円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o37_pos_goannai_and_anshin_preserved", "M 美容液", "販売価格は1980円です。ご案内いたします。安心の処方で朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o37_pos_spf50_100ml_not_merged", "M 日焼け止め SPF50 100ml", "朝のメイク前に使ってもベタつかずさらっとなじむ日焼け止めです。", "ready", "M 日焼け止め SPF50 100ml", "100ml", "未確認（本文使用禁止）"),
    ("o37_pos_q10_comma_space_500mg_not_merged", "M サプリ", "コエンザイムQ10, 500mg。小粒で飲みやすいです。", "ready", "M サプリ 500mg", "500mg", "未確認（本文使用禁止）"),
    # Ordinal 38: multi-line broken numbers/units, line-wrapped post-modifiers, model/item-number kanji identifier guards (番号), and single-line title newline sanitization
    ("u37_18_multiline_comma_1_nl_250ml_blocked", "M 美容液", "内容量1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("u37_19_multiline_no_comma_1_nl_250ml_blocked", "M 美容液", "内容量1\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_fw_comma_1_nl_250mL_blocked", "M 美容液", "内容量1，\n250ｍＬ。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_lead_comma_1_nl_comma250ml_blocked", "M 美容液", "内容量1\n,250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_multigroup_1comma250_nl_500ml_blocked", "M 美容液", "内容量1,250,\n500ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_decimal_0dot_nl_5L_blocked", "M 美容液", "内容量0.\n5L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_bare_unit_30_nl_ml_blocked", "M 美容液", "内容量30\nml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_price_1comma_nl_980_preserves_30ml", "M 美容液", "販売価格1,\n980円。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o38_multiline_price_1_nl_980_preserves_30ml", "M 美容液", "販売価格1\n980円。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o38_multiline_price_bare_yen_1980_nl_yen_blocked", "M 美容液", "販売価格1980\n円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_price_range_1980_nl_tilde_2980_blocked", "M 美容液", "販売価格1980円\n〜2980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_price_kara_1980_nl_kara_blocked", "M 美容液", "販売価格1980円\nから。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_cap_mult_30ml_nl_x2_blocked", "M 美容液", "内容量30ml\n×2本。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_cap_paren_refill_30ml_nl_refill_blocked", "M 美容液", "内容量30ml\n（詰め替え用）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_multiline_cap_miman_30ml_nl_miman_blocked", "M 美容液", "内容量30ml\n未満。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_title_newline_1comma_nl_250ml_blocked", "M 美容液 1,\n250ml", "朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o38_pos_hinban12_100ml_not_merged", "M 美容液", "品番12 100ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 100ml", "100ml", "未確認（本文使用禁止）"),
    ("o38_pos_shouhinbangou123_100ml_not_merged", "M 美容液", "商品番号123 100ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 100ml", "100ml", "未確認（本文使用禁止）"),
    ("o38_pos_hinban001_100ml_preserved", "M 美容液", "品番001 100ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 100ml", "100ml", "未確認（本文使用禁止）"),
    ("o38_pos_irobangou01_100ml_preserved", "M 美容液", "色番号01 100ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 100ml", "100ml", "未確認（本文使用禁止）"),
    ("o38_pos_q10_comma_newline_500mg_preserved", "M サプリ", "コエンザイムQ10,\n500mg。小粒で飲みやすいです。", "ready", "M サプリ 500mg", "500mg", "未確認（本文使用禁止）"),
    # Ordinal 39: Katakana/ASCII-adjacent multiline & single-line separated numbers via explicit verified identifier token masking
    ("z38_1_katakana_bottle_1comma_nl_250ml_blocked", "M 美容液", "ボトル1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("z38_6_ascii_NET_1comma_nl_250ml_blocked", "M 美容液", "NET1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("z38_10_katakana_tsuujousaizu_1comma_nl_250ml_blocked", "M 美容液", "通常サイズ1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_katakana_bottle_1_nl_250ml_no_comma_blocked", "M 美容液", "ボトル1\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_ascii_NET_1_nl_250ml_no_comma_blocked", "M 美容液", "NET1\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_katakana_tsuujousaizu_1_nl_250ml_no_comma_blocked", "M 美容液", "通常サイズ1\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_single_letter_size_L1_comma_nl_250ml_blocked", "M 美容液", "サイズL1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_word_boundary_LIP1_comma_nl_250ml_blocked", "M 美容液", "LIP1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_word_boundary_SILVER1_comma_nl_250ml_blocked", "M 美容液", "SILVER1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_unit_internal_newline_cable_2m_nl_m_blocked", "M USB-C ケーブル", "長さ2m\nm。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", "M USB-C ケーブル", "未確認", "未確認（本文使用禁止）"),
    ("o39_pos_ascii_NET_1comma250ml_merged", "M 美容液", "NET1,250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("o39_pos_katakana_bottle_1_space_250ml_merged", "M 美容液", "ボトル1 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("o39_pos_katakana_saizu_1_comma_space_250ml_merged", "M 美容液", "通常サイズ1, 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1250ml", "1250ml", "未確認（本文使用禁止）"),
    ("o39_malformed_ascii_NET_1comma25ml_blocked", "M 美容液", "NET1,25ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_malformed_katakana_bottle_1_space_25ml_blocked", "M 美容液", "ボトル1 25ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o39_multiline_price_paren_member_only_blocked", "M 美容液", "内容量30ml。販売価格1980円\n（会員限定）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    # Ordinal 40: Fractions, mixed fractions, vulgar fractions, Japanese '分の' fractions, compound katakana units, Vitamin C quantities, and distinct fractional SKU titles
    ("o40_frac_1_2L_to_0_5L", "M 美容液", "内容量1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_frac_fw_slash_1_2L_to_0_5L", "M 美容液", "内容量1／2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_frac_unicode_slash_1_2L_to_0_5L", "M 美容液", "内容量1⁄2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_frac_1_2kg_to_0_5kg", "M 美容液", "内容量1/2kg。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5kg", "0.5kg", "未確認（本文使用禁止）"),
    ("o40_mixed_frac_1_to_1_2L_to_1_5L", "M 美容液", "内容量1と1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.5L", "1.5L", "未確認（本文使用禁止）"),
    ("o40_frac_3_4L_to_0_75L", "M 美容液", "内容量3/4L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.75L", "0.75L", "未確認（本文使用禁止）"),
    ("o40_frac_1_8kg_to_0_125kg", "M 美容液", "内容量1/8kg。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.125kg", "0.125kg", "未確認（本文使用禁止）"),
    ("o40_vulgar_frac_half_L_to_0_5L", "M 美容液", "内容量½L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_vulgar_mixed_1_half_L_to_1_5L", "M 美容液", "内容量1½L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.5L", "1.5L", "未確認（本文使用禁止）"),
    ("o40_katakana_liter_frac_1_2_to_0_5L", "M 美容液", "内容量1/2リットル。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_bunno_2_1L_to_0_5L", "M 美容液", "内容量2分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_bunno_4_3L_to_0_75L", "M 美容液", "内容量4分の3L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.75L", "0.75L", "未確認（本文使用禁止）"),
    ("o40_bunno_mixed_1_to_2_1L_to_1_5L", "M 美容液", "内容量1と2分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.5L", "1.5L", "未確認（本文使用禁止）"),
    ("o40_bunno_kanji_nibunnoichi_liter_to_0_5L", "M 美容液", "内容量二分の一リットル。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_bunno_nonterm_3_1L_blocked", "M 美容液", "内容量3分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_bunno_kanji_nonterm_sanbunnoni_kg_blocked", "M 美容液", "内容量三分の二kg。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_bunno_multiline_2bunno_nl_1L_blocked", "M 美容液", "内容量2分の\n1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_nonterm_1_3L_blocked", "M 美容液", "内容量1/3L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_nonterm_2_3kg_blocked", "M 美容液", "内容量2/3kg。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_nonterm_1_7L_blocked", "M 美容液", "内容量1/7L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_zero_den_1_0L_blocked", "M 美容液", "内容量1/0L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_zero_num_0_2L_blocked", "M 美容液", "内容量0/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_improper_mixed_1_to_3_2L_blocked", "M 美容液", "内容量1と3/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_nonterm_vulgar_1_3L_blocked", "M 美容液", "内容量⅓L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_sup_sub_frac_1_1_2L_blocked", "M 美容液", "内容量1¹⁄₂L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_chained_frac_1_2_3L_blocked", "M 美容液", "内容量1/2/3L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_plus_mixed_1_plus_1_2L_blocked", "M 美容液", "内容量1+1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_hyphen_mixed_1_minus_1_2L_blocked", "M 美容液", "内容量1-1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_negative_sign_cap_blocked", "M 美容液", "内容量-30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_negative_sign_price_blocked", "M 美容液", "販売価格-1980円。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o40_fractional_yen_1_2_yen_blocked", "M 美容液", "販売価格1/2円。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o40_fractional_manyen_1_2_manyen_to_5000", "M 美容液", "販売価格1/2万円。内容量30ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "5,000円"),
    ("o40_multiline_frac_1_slash_nl_2L_blocked", "M 美容液", "内容量1/\n2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_multiline_mixed_1_to_nl_1_2L_blocked", "M 美容液", "内容量1と\n1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_compound_katakana_1liter_250ml_blocked", "M 美容液", "内容量1リットル250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_compound_1L_1000ml_no_paren_blocked", "M 美容液", "内容量1L1000ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_vit_c_1comma000mg_extracted", "M 美容液", "ビタミンC1,000mg。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1000mg", "1000mg", "未確認（本文使用禁止）"),
    ("o40_vit_c_1comma_nl_000mg_blocked", "M 美容液", "ビタミンC1,\n000mg。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_spf1_comma_nl_250ml_blocked", "M 美容液", "SPF1,\n250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o40_mug_mansui_1_2L_ready", "M マグカップ", "満水容量1/2L。食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_mug_mansui_1_4L_ready", "M マグカップ", "満水容量1/4L。食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 0.25L", "0.25L", "未確認（本文使用禁止）"),
    ("o40_title_mug_1_2L_preserved", "M マグカップ 1/2L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 1/2L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_title_mug_1_4L_preserved", "M マグカップ 1/4L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 1/4L", "0.25L", "未確認（本文使用禁止）"),
    ("o40_title_mug_2bunno1L_preserved", "M マグカップ 2分の1L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 2分の1L", "0.5L", "未確認（本文使用禁止）"),
    ("o40_title_mug_4bunno1L_preserved", "M マグカップ 4分の1L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 4分の1L", "0.25L", "未確認（本文使用禁止）"),
    ("o40_title_mug_nonterm_1_3L_stripped", "M マグカップ 1/3L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ", "未確認", "未確認（本文使用禁止）"),
    ("o40_title_mug_nonterm_1_3L_conflicts_with_body_500ml", "M マグカップ 1/3L", "満水容量500ml。食洗機で洗えます。持ち手が握りやすい。", "needs_evidence", "M マグカップ", "未確認", "未確認（本文使用禁止）"),
    ("o40_cable_mixed_frac_1_to_1_2m", "M USB-C ケーブル", "長さ1と1/2m。ベッドで寝返りを打ってもコードに余裕があります。", "ready", "M USB-C ケーブル 1.5m", "1.5m", "未確認（本文使用禁止）"),
    ("o40_cable_nonterm_1_3m_blocked", "M USB-C ケーブル", "長さ1/3m。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", "M USB-C ケーブル", "未確認", "未確認（本文使用禁止）"),
    # Ordinal 41: Unicode division slash U+2215 (∕), division sign (÷), comma-grouped denominators (1/2,000L), high power-of-2 fractions (1/32L), space-mixed fractions (1 1/2L), and whole-expression fail-closed guards
    ("o41_u2215_div_slash_1_2L", "M 美容液", "内容量1∕2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o41_u00f7_div_sign_1_2L", "M 美容液", "内容量1÷2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o41_comma_denom_1_2000L", "M 美容液", "内容量1/2,000L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.0005L", "0.0005L", "未確認（本文使用禁止）"),
    ("o41_comma_num_and_denom_1000_2000L", "M 美容液", "内容量1,000/2,000L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o41_comma_denom_nonterm_1_3000L_blocked", "M 美容液", "内容量1/3,000L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_comma_denom_malformed_1_200L_blocked", "M 美容液", "内容量1/2,00L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_u2215_nonterm_1_3L_blocked", "M 美容液", "内容量1∕3L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_u00f7_nonterm_1_3L_blocked", "M 美容液", "内容量1÷3L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_pow2_1_32L", "M 美容液", "内容量1/32L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.03125L", "0.03125L", "未確認（本文使用禁止）"),
    ("o41_pow2_1_128L", "M 美容液", "内容量1/128L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.0078125L", "0.0078125L", "未確認（本文使用禁止）"),
    ("o41_space_mixed_1_1_2L", "M 美容液", "内容量1 1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.5L", "1.5L", "未確認（本文使用禁止）"),
    ("o41_space_mixed_vulgar_1_half_L", "M 美容液", "内容量1 ½L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1.5L", "1.5L", "未確認（本文使用禁止）"),
    ("o41_title_mug_space_mixed_1_1_2L", "M マグカップ 1 1/2L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 1 1/2L", "1.5L", "未確認（本文使用禁止）"),
    ("o41_title_mug_space_mixed_1_1_4L", "M マグカップ 1 1/4L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 1 1/4L", "1.25L", "未確認（本文使用禁止）"),
    ("o41_mug_mansui_u2215_1_2L", "M マグカップ", "満水容量1∕2L。食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o41_ratio_colon_1_2L_blocked", "M 美容液", "内容量1:2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_decimal_whole_mixed_1_5_to_1_2L_blocked", "M 美容液", "内容量1.5と1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_alt_matawa_1_or_1_2L_blocked", "M 美容液", "内容量1又は1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_alt_mata_1_mata_1_2L_blocked", "M 美容液", "内容量1又1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_unit_han_1L_han_blocked", "M 美容液", "内容量1L半。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_unit_plus_sub_1L_plus_250mL_blocked", "M 美容液", "内容量1L＋250mL。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_middledot_1_dot_2L_blocked", "M 美容液", "内容量1・2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_caret_10_pow_3ml_blocked", "M 美容液", "内容量10^3ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_ineq_lt_2L_blocked", "M 美容液", "内容量<2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_ineq_le_2L_blocked", "M 美容液", "内容量≤2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o41_alt_ka_1_ka_2L_blocked", "M 美容液", "内容量1か2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 42 Whole-Expression Numeric Parsing & Left-Residue Sweepers ---
    ("o42_1_man_bunno_1L_exact_0001L", "M 美容液", "内容量1万分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.0001L", "0.0001L", "未確認（本文使用禁止）"),
    ("o42_kanji_ichiman_bunno_ichi_L_exact_0001L", "M 美容液", "内容量一万分の一L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.0001L", "0.0001L", "未確認（本文使用禁止）"),
    ("o42_1_sen_bunno_1L_exact_001L", "M 美容液", "内容量1千分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.001L", "0.001L", "未確認（本文使用禁止）"),
    ("o42_title_mug_1man_bunno_1L", "M マグカップ 1万分の1L", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ 1万分の1L", "0.0001L", "未確認（本文使用禁止）"),
    ("o42_nonterm_3man_bunno_1L_blocked", "M 美容液", "内容量3万分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_1oku_bunno_1L_blocked", "M 美容液", "内容量1億分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_sci_1e3ml_exact_1000ml", "M 美容液", "内容量1e3ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1000ml", "1000ml", "未確認（本文使用禁止）"),
    ("o42_sci_1E3ml_exact_1000ml", "M 美容液", "内容量1E3ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1000ml", "1000ml", "未確認（本文使用禁止）"),
    ("o42_sci_fw_1e3ml_exact_1000mL", "M 美容液", "内容量１ｅ３ｍＬ。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1000mL", "1000mL", "未確認（本文使用禁止）"),
    ("o42_sci_1_5e2ml_exact_150ml", "M 美容液", "内容量1.5e2ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 150ml", "150ml", "未確認（本文使用禁止）"),
    ("o42_sci_5e_minus_1L_exact_0_5L", "M 美容液", "内容量5e-1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o42_sci_1e_plus_3ml_exact_1000ml", "M 美容液", "内容量1e+3ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 1000ml", "1000ml", "未確認（本文使用禁止）"),
    ("o42_sci_1e99ml_overflow_blocked", "M 美容液", "内容量1e99ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_sci_0e3ml_zero_blocked", "M 美容液", "内容量0e3ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_sci_1e_nl_3ml_multiline_blocked", "M 美容液", "内容量1e\n3ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_hex_0x10ml_blocked", "M 美容液", "内容量0x10ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_frac_to_frac_1_2_to_1_4L_blocked", "M 美容液", "内容量1/2と1/4L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_vulgar_to_vulgar_half_to_quarter_blocked", "M 美容液", "内容量½と¼L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_bunno_to_bunno_blocked", "M 美容液", "内容量2分の1と4分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_int_to_int_1_to_2L_blocked", "M 美容液", "内容量1と2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_half_hyaku_ml_exact_50ml", "M 美容液", "内容量1/2百ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 50ml", "50ml", "未確認（本文使用禁止）"),
    ("o42_cjk_sq_liter_half_exact_0_5L", "M 美容液", "内容量1/2㍑。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.5L", "0.5L", "未確認（本文使用禁止）"),
    ("o42_si_prefix_giga_blocked", "M 美容液", "内容量1/2ギガ2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_compound_1kilo_500g_blocked", "M 美容液", "内容量1キロ500g。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_spoken_op_1_plus_2L_blocked", "M 美容液", "内容量1プラス2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_post_unit_ratio_2L_no_1_2_blocked", "M 美容液", "内容量2Lの1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_post_price_ratio_2000yen_no_1_2_blocked", "M 美容液", "販売価格は2000円の1/2です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_competing_bad_myriad_30ml_and_1_3hyaku_ml_blocked", "M 美容液", "内容量30ml。内容量1/3百ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_100man_bunno_1L_exact_0_000001L", "M 美容液", "内容量100万分の1L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.000001L", "0.000001L", "未確認（本文使用禁止）"),
    ("o42_ideographic_zero_1_zero_50ml_blocked", "M 美容液", "内容量1〇50ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_mixed_kanji_ichi_250ml_blocked", "M 美容液", "内容量一250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_2cho_500ml_blocked", "M 美容液", "内容量2兆500ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_circled_1_250ml_blocked", "M 美容液", "内容量①250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_math_bold_1_250ml_blocked", "M 美容液", "内容量𝟏250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_roman_I_250ml_blocked", "M 美容液", "内容量Ⅰ250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_apostrophe_1_250ml_blocked", "M 美容液", "内容量1'250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_middot_1_250ml_blocked", "M 美容液", "内容量1·250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_spaced_minus_250ml_blocked", "M 美容液", "内容量 - 250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_paren_num_div_2L_blocked", "M 美容液", "内容量(1)/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_sqrt_4L_blocked", "M 美容液", "内容量√4L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_pre_mod_1_2_no_1_2L_blocked", "M 美容液", "内容量1/2の1/2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_pre_mod_50pct_no_2L_blocked", "M 美容液", "内容量50%の2L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o42_tilde_approx_250ml_blocked", "M 美容液", "内容量〜250ml。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 43 Right-Residue Fixed-Point Sweepers & Multiline Post-Unit Continuation ---
    ("o43_1L_mul_half_blocked", "M 美容液", "内容量1L×1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_mul_0_5_blocked", "M 美容液", "内容量1L×0.5。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1liter_to_2bunno1_blocked", "M 美容液", "内容量1リットルと2分の1。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_to_250cc_blocked", "M 美容液", "内容量1Lと250cc。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_to_1_2_blocked", "M 美容液", "内容量1Lと1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_glued_1_2_blocked", "M 美容液", "内容量1L1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_glued_vulgar_half_blocked", "M 美容液", "内容量1L½。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_space_1_2_blocked", "M 美容液", "内容量1L 1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_space_vulgar_half_blocked", "M 美容液", "内容量1L ½。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_plus_1_2_blocked", "M 美容液", "内容量1L＋1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_plus_0_5_blocked", "M 美容液", "内容量1L＋0.5。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_mul_paren_half_blocked", "M 美容液", "内容量1L×(1/2)。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_nl_to_2bunno1_blocked", "M 美容液", "内容量1L\nと2分の1。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_1L_mul_nl_1_2_blocked", "M 美容液", "内容量1L×\n1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_title_mug_1L_div_2_blocked", "M マグカップ 1L/2", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ", "未確認", "未確認（本文使用禁止）"),
    ("o43_title_mug_1L_mul_half_blocked", "M マグカップ 1L×1/2", "食洗機で洗えます。持ち手が握りやすい。", "ready", "M マグカップ", "未確認", "未確認（本文使用禁止）"),
    ("o43_price_1980yen_mul_half_blocked", "M 美容液", "販売価格1,980円×1/2。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o43_sci_u2212_1E_minus3L_exact_0_001L", "M 美容液", "内容量1E−3L。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 0.001L", "0.001L", "未確認（本文使用禁止）"),
    # --- Ordinal 44 Japanese Proportion Words, Emoji VS16 / Unicode Math Operators, & Verbal Arithmetic ---
    ("o44_price_1980_no_50_percent_katakana_blocked", "M 美容液", "販売価格は1980円の50パーセントです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_no_50_percent_katakana_blocked", "M 美容液", "内容量は1Lの50パーセントです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_pre_50_percent_katakana_no_2L_blocked", "M 美容液", "内容量は50パーセントの2Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_kanji_gojuu_percent_blocked", "M 美容液", "内容量は1Lの五十パーセントです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_price_1980_2_waribiki_okurigana_blocked", "M 美容液", "販売価格は1980円の2割り引きです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_pos_30ml_100_percent_natural_oil_preserved", "M 美容液", "内容量は30mlの100パーセント天然オイルです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o44_cap_1L_emoji_vs16_mul_0_5_blocked", "M 美容液", "内容量は1L✖\ufe0f0.5です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_price_1980_emoji_vs16_mul_0_5_blocked", "M 美容液", "販売価格は1,980円✖\ufe0f0.5です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_u2217_ast_op_0_5_blocked", "M 美容液", "内容量1L∗0.5。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_kome_0_5_blocked", "M 美容液", "内容量1L※0.5。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_price_1980_wo_2_de_watta_blocked", "M 美容液", "販売価格は1980円を2で割った金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_wo_2_de_watta_blocked", "M 美容液", "内容量は1Lを2で割った量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_2_de_1L_wo_watta_blocked", "M 美容液", "内容量は2で1Lを割った量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_ni_0_5_wo_kaketa_blocked", "M 美容液", "内容量は1Lに0.5を掛けた量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_250ml_wo_1L_ni_tashita_blocked", "M 美容液", "内容量は250mlを1Lに足した量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_price_500_wo_1980_ni_tashita_blocked", "M 美容液", "販売価格は500円を1980円に足した金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_price_1980_kara_500_wo_hiita_blocked", "M 美容液", "販売価格は1980円から500円を引いた金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_price_1980_yori_500_hiki_blocked", "M 美容液", "販売価格は1980円より500円引きです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_wo_2kai_ni_waketa_blocked", "M 美容液", "内容量は1Lを2回に分けた量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o44_cap_1L_nl_wo_2_de_watta_blocked", "M 美容液", "内容量は1L\nを2で割った量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 45 Clause-Complete Confirmed-Spec Whitelist Parser (Modifier Insertion, Hiragana Arithmetic, Uninterpreted Tails) ---
    ("o45_price_1980_no_choudo_hanbun_blocked", "M 美容液", "販売価格は1980円のちょうど半分です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_1980_no_choudo_2bai_blocked", "M 美容液", "販売価格は1980円のちょうど2倍です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_1980_wo_bai_ni_shita_blocked", "M 美容液", "販売価格は1980円を倍にしたものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_1980_no_uchi_no_25_percent_blocked", "M 美容液", "販売価格は1980円のうちの25パーセントです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_1L_no_uchi_no_25_percent_blocked", "M 美容液", "内容量は1Lのうちの25パーセントです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_1L_wo_2_de_watta_hiragana_blocked", "M 美容液", "内容量は1Lを２でわったものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_1L_no_50_paa_slang_blocked", "M 美容液", "内容量は1Lの50パーです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_1980_wo_seppan_blocked", "M 美容液", "販売価格は1980円を折半した額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_1980_unseen_tail_chokkiri_hanbunko_blocked", "M 美容液", "販売価格は1980円のちょっきり半分こです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_1L_unseen_tail_yamawake_blocked", "M 美容液", "内容量は1Lを3人で山分けしたぶんになります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_1L_unseen_tail_zakkuri_tekagen_blocked", "M 美容液", "内容量は1Lから端数を切り捨てたぶんになります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_pre_hanbun_ni_shita_1L_blocked", "M 美容液", "内容量は半分にした1Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_paren_choudo_hanbun_blocked", "M 美容液", "販売価格は1980円（ちょうど半分）です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_title_1L_conflict_with_hiragana_watta_body", "M 美容液 1L", "内容量は1Lを２でわったものです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 1L", "未確認", "未確認（本文使用禁止）"),
    ("o45_price_competing_clean_vetoed_by_uninterpreted_t1", "M 美容液", "販売価格は2980円です。販売価格は1980円のちょうど半分です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_list_1980_selling_kore_no_hanbun_blocked", "M 美容液", "定価は1980円。販売価格はこれの半分です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_list_1980_selling_sono_2bai_blocked", "M 美容液", "定価は1980円。販売価格はその2倍です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_list_1980_selling_kore_no_25pct_blocked", "M 美容液", "定価は1980円。販売価格はこれの25パーセントです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_list_1980_selling_kore_wo_2_de_watta_blocked", "M 美容液", "定価は1980円。販売価格はこれを2で割った金額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_comma_1980_sono_hanbun_blocked", "M 美容液", "販売価格は1980円、その半分です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_sent_1980_sokokara_25pct_hiki_blocked", "M 美容液", "販売価格は1980円です。そこから25パーセント引きになります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_sent_1980_kore_wo_seppan_blocked", "M 美容液", "販売価格は1980円です。これを折半した額です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_1L_cap_kore_wo_2_de_watta_blocked", "M 美容液", "通常は1L。内容量はこれを2で割った量です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_sent_1L_sono_25pct_blocked", "M 美容液", "内容量は1Lです。その25パーセントになります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_deictic_sent_1L_sokokara_25pct_heru_blocked", "M 美容液", "内容量は1Lです。そこから25パーセント減ります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_pre_shukusho_mae_1L_blocked", "M 美容液", "内容量は縮小前の1Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_pre_asshuku_mae_1L_blocked", "M 美容液", "内容量は圧縮前の1Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_cap_pre_cut_mae_2m_blocked", "M ロング充電ケーブル", "長さはカット前の2mです。ベッドで寝返りを打ってもコードに余裕があります。", "needs_evidence", "M ロング充電ケーブル", "未確認", "未確認（本文使用禁止）"),
    ("o45_tadashi_yonbun_no_ichi_price_blocked", "M 美容液", "販売価格は1980円です。ただし四分の一になります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o45_tadashi_yonbun_no_ichi_cap_blocked", "M 美容液", "内容量は1Lです。ただし四分の一になります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 46 Post-Sentence Retraction, Verb-Form Error/Change, Non-Target Product Ownership, Bulk Box Scope, & Attribute Scoping ---
    ("o46_g8_cap_kono_suuchi_machigatteimasu", "M 美容液", "内容量は1Lです。この数値は間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g11_cap_kono_suuji_tekkai_shimasu", "M 美容液", "内容量は1Lです。この数字は撤回します。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g12_cap_ue_no_suuji_goshoku", "M 美容液", "内容量は1Lです。上の数字は誤植です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g18_cap_kono_suuji_tashouhin", "M 美容液", "内容量は1Lです。この数字は他商品のものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g21_cap_kono_suuchi_hikakutaishou", "M 美容液", "内容量は1Lです。この数値は比較対象のものです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g25_cap_kore_wa_hitohakobun", "M 美容液", "内容量は1Lです。これは一箱分です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g33_cap_tadashi_zennen_data", "M 美容液", "内容量は1Lです。ただしこれは前年のデータです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g34_cap_tadashi_kono_atai_henkouzumi", "M 美容液", "内容量は1Lです。ただしこの値は変更済みです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g44_price_kono_suuchi_machigatteimasu", "M 美容液", "販売価格は1980円です。この数値は間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g47_price_kono_suuji_tekkai_shimasu", "M 美容液", "販売価格は1980円です。この数字は撤回します。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g48_price_ue_no_suuji_goshoku", "M 美容液", "販売価格は1980円です。上の数字は誤植です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g54_price_kono_suuji_tashouhin", "M 美容液", "販売価格は1980円です。この数字は他商品のものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g61_price_kore_wa_hitohakobun", "M 美容液", "販売価格は1980円です。これは一箱分です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g69_price_tadashi_zennen_data", "M 美容液", "販売価格は1980円です。ただしこれは前年のデータです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_g70_price_tadashi_kono_atai_henkouzumi", "M 美容液", "販売価格は1980円です。ただしこの値は変更済みです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_h2_scoped_price_wrong_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。この価格は間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o46_h3_scoped_cap_wrong_keeps_price_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。この容量は間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o46_h4_scoped_price_tashouhin_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。この販売価格は他商品のものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o46_h5_scoped_cap_tashouhin_keeps_price_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。この内容量は他商品のものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o46_prodrop_tashouhin_no_mono_cap_blocked", "M 美容液", "内容量は1Lです。他商品のものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_forward_ika_no_suuchi_machigatteimasu", "M 美容液", "以下の数値は間違っています。内容量は1Lです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_pos_negated_error_machigai_arimasen_kept", "M 美容液", "内容量は30mlです。この数値に間違いはありません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o46_title_1L_vs_retracted_1L_body_conflict", "M 美容液 1L", "内容量は1Lです。この数値は間違っています。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液 1L", "未確認", "未確認（本文使用禁止）"),
    ("o46_claim_retract_kono_kuchikomi_tashouhin", "M 美容液", "朝のメイク前に使ってもファンデがよれない。この口コミは他商品のものです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o46_claim_retract_jouki_no_setsumei_machigatteimasu", "M 美容液", "朝のメイク前に使ってもファンデがよれない。上記の説明は間違っています。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 47 Collective/Dual/Counted Spec Retraction & Sequential Discourse Claim Retraction ---
    ("o47_i3_collective_dochiramo_machigatteimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。どちらも間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i4_collective_ryouhoutomo_machigatteimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。両方とも間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i8_counted_kono_2tsu_no_suuchi_mukou", "M 美容液", "内容量は30mlです。販売価格は1980円です。この2つの数値は無効です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i12_kono_jouhou_jijitsu_to_kotonarimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。この情報は事実と異なります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i16_prodrop_tashouhin_both_specs_cleared", "M 美容液", "内容量は30mlです。販売価格は1980円です。他商品のものです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i29_rev_order_dochiramo_machigatteimasu", "M 美容液", "販売価格は1980円です。内容量は30mlです。どちらも間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_partial_katahou_machigatteimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。片方は間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_partial_dochiraka_ayamari", "M 美容液", "内容量は30mlです。販売価格は1980円です。どちらかは誤りです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_partial_dochiraka_machigatteimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。どちらかは間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_ordinal_1tsume_machigatteimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。1つ目は間違っています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_existential_jouki_ni_ayamari_ga_arimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。上記に誤りがあります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i53_claim_retract_ijou_subete_machigai", "M 美容液", "朝のメイク前に使ってもファンデがよれない。以上はすべて間違っています。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i54_claim_retract_jouki_subete_tashouhin", "M 美容液", "朝のメイク前に使ってもファンデがよれない。上記は全て他商品のものです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i55_claim_retract_dochiramo_machigai", "M 美容液", "朝のメイク前に使ってもファンデがよれない。どちらも間違っています。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i56_claim_retract_ryouhoutomo_machigai", "M 美容液", "朝のメイク前に使ってもファンデがよれない。両方とも間違っています。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i64_claim_retract_kono_jouhou_jijitsu_kotonaru", "M 美容液", "朝のメイク前に使ってもファンデがよれない。この情報は事実と異なります。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i65_claim_retract_kisai_miss", "M 美容液", "朝のメイク前に使ってもファンデがよれない。記載ミスです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i68_claim_retract_tashouhin_no_mono", "M 美容液", "朝のメイク前に使ってもファンデがよれない。他商品のものです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i75_claim_retract_jouki_kanchigai", "M 美容液", "朝のメイク前に使ってもファンデがよれない。上記は勘違いでした。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i57_numeric_only_after_non_num_claim_stays_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。以上の数値は間違っています。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_i60_2tsu_suuchi_after_non_num_claim_stays_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。この2つの数値は無効です。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_paren_claim_retract_tashouhin", "M 美容液", "朝のメイク前に使ってもファンデがよれない（他商品のものです）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_nocomma_adversative_claim_retract_tashouhin", "M 美容液", "朝のメイク前に使ってもファンデがよれないが他商品のものです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_forward_ika_no_jouhou_tashouhin_blocks_claim", "M 美容液", "以下の情報は全て他商品のものです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o47_gyoza_numeric_retract_blocks_cooking_steps", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。以上の数値は間違っています。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o47_night_serum_claim_retract_jouki_tashouhin", "夜用美容液", "朝メイク前に使うとファンデがよれてしまい、ベタつきが残って困りました。夜しか使えません。容器はスポイト式で乳白色の液が出ます。上記は全て他商品のものです。", "needs_evidence", "夜用美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 48 Negated Truth ('正しくありません') & Transitive/Comitative Mistake Confessions ('商品を取り違えました', '数字を間違えました', '実は逆です') ---
    ("o48_j10_spec_retract_kono_jouhou_tadashiku_arimasen", "M 美容液", "内容量は30mlです。販売価格は1980円です。この情報は正しくありません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j17_spec_retract_shouhin_torichigaemashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品を取り違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j36_spec_retract_suuji_machigaemashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。数字を間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j5_spec_retract_kokomade_no_naiyou_ayamari", "M 美容液", "内容量は30mlです。販売価格は1980円です。ここまでの内容はすべて誤りです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j6_spec_retract_ima_no_setsumei_wasurete", "M 美容液", "内容量は30mlです。販売価格は1980円です。今の説明は忘れてください。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j24_spec_retract_jitsu_wa_gyaku_desu", "M 美容液", "内容量は30mlです。販売価格は1980円です。実は逆です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j49_claim_retract_kono_jouhou_tadashiku_arimasen", "M 美容液", "朝のメイク前に使ってもファンデがよれない。この情報は正しくありません。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j56_claim_retract_shouhin_torichigaemashita", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を取り違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j55_claim_retract_shouhin_machigaemashita", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j63_claim_retract_jitsu_wa_gyaku_desu", "M 美容液", "朝のメイク前に使ってもファンデがよれない。実は逆です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j75_numeric_suuji_machigaemashita_keeps_non_num_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字を間違えました。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o48_j95_gyoza_shouhin_torichigaemashita", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品を取り違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o48_j114_gyoza_suuji_machigaemashita", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。数字を間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o48_pos_machigatte_imasen_keeps_30ml", "M 美容液", "内容量は30mlです。数字は間違っていません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    # --- Ordinal 49 Adverbially-Modified Mistake Confessions ('数字を一桁間違えました', '誤って入力しました'), Adjectival Non-Target Determiners ('違う商品の感想です'), Modified Destination Mistakes ('口コミの投稿先を間違えました'), & Positive Truth-Assurance Controls ---
    ("o49_k6_spec_retract_suuji_hitoketa_machigaemashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。数字を一桁間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k7_spec_retract_suuji_hitoketa_zureteimasu", "M 美容液", "内容量は30mlです。販売価格は1980円です。数字が一桁ずれています。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k9_spec_retract_shousuuten_ichi_machigae", "M 美容液", "内容量は30mlです。販売価格は1980円です。小数点の位置を間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k10_spec_retract_tani_gyaku_ni_kakimashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。単位を逆に書きました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k17_spec_retract_ayamatte_nyuuryoku", "M 美容液", "内容量は30mlです。販売価格は1980円です。誤って入力しました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k20_spec_retract_tadashii_jouhou_dewa_arimasen", "M 美容液", "内容量は30mlです。販売価格は1980円です。正しい情報ではありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k21_spec_retract_ayamari_ga_hanmei", "M 美容液", "内容量は30mlです。販売価格は1980円です。誤りが判明しました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k22_spec_retract_chigau_shouhin_no_hanashi", "M 美容液", "内容量は30mlです。販売価格は1980円です。違う商品の話でした。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k27_spec_retract_hoka_no_shouhin_no_koto", "M 美容液", "内容量は30mlです。販売価格は1980円です。ほかの商品のことです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k31_spec_retract_kuchikomi_toukousaki_machigae", "M 美容液", "内容量は30mlです。販売価格は1980円です。口コミの投稿先を間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k56_claim_retract_ayamatte_nyuuryoku", "M 美容液", "朝のメイク前に使ってもファンデがよれない。誤って入力しました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k60_claim_retract_ayamari_ga_hanmei", "M 美容液", "朝のメイク前に使ってもファンデがよれない。誤りが判明しました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k62_claim_retract_chigau_shouhin_no_kansou", "M 美容液", "朝のメイク前に使ってもファンデがよれない。違う商品の感想です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k68_claim_retract_betsujin_no_kansou", "M 美容液", "朝のメイク前に使ってもファンデがよれない。別人の感想です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k70_claim_retract_kuchikomi_toukousaki_machigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。口コミの投稿先を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k71_claim_retract_toukou_suru_shouhin_machigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。投稿する商品を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k72_claim_retract_shouhinmei_chigatte_imashita", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品名が違っていました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k45_numeric_hitoketa_keeps_non_num_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字を一桁間違えました。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o49_k84_gyoza_suuji_hitoketa_machigae", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。数字を一桁間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o49_k101_gyoza_chigau_shouhin_no_kansou", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。違う商品の感想です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o49_k3_pos_kono_jouhou_tadashii_keeps_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。この情報は正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o49_k80_pos_gyoza_kono_suuchi_machigai_nashi", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。この数値に間違いはありません。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o49_k116_pos_gyoza_ijou_wa_jijitsu", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。以上は事実です。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 50 Clause-Level Adversative Scope ('数字は正しいですが、商品を取り違えました'), Non-Relation ('この商品とは無関係です'), & Speculative/Unverified Authorship ('想像で書きました', '嘘をつきました', '確認せずに書きました') ---
    ("o50_l3_spec_retract_machigatte_imasen_ga_betsushouhin", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違っていませんが別商品のものです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l5_spec_retract_suuji_tadashii_ga_shouhin_torichigae", "M 美容液", "内容量は30mlです。販売価格は1980円です。数字は正しいですが、商品を取り違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l9_spec_retract_machigainai_to_omotteita_ga_ayamari", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違いないと思っていましたが誤りです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l12_spec_retract_ima_no_hatsugen_tekkai", "M 美容液", "内容量は30mlです。販売価格は1980円です。いまの発言を撤回します。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l14_spec_retract_uso_wo_tsukimashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。嘘をつきました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l15_spec_retract_zenbu_tsukuribanashi", "M 美容液", "内容量は30mlです。販売価格は1980円です。全部作り話です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l22_spec_retract_souzou_de_kakimashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。想像で書きました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l24_spec_retract_kakunin_sezu_ni_kakimashita", "M 美容液", "内容量は30mlです。販売価格は1980円です。確認せずに書きました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l37_spec_retract_kono_shouhin_towa_mukankei", "M 美容液", "内容量は30mlです。販売価格は1980円です。この商品とは無関係です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l39_spec_retract_kochira_no_shouhin_dewa_arimasen", "M 美容液", "内容量は30mlです。販売価格は1980円です。こちらの商品ではありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l44_claim_retract_suuji_tadashii_ga_shouhin_chigaimasu", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は正しいですが商品が違います。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l45_claim_retract_suuji_tadashii_ga_comma_shouhin_torichigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は正しいですが、商品を取り違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l46_pos_shouhin_machigatte_imasen_ga_suuji_machigai_keeps_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は間違っていませんが、数字は間違っています。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l54_claim_retract_uso_wo_tsukimashita", "M 美容液", "朝のメイク前に使ってもファンデがよれない。嘘をつきました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l62_claim_retract_souzou_de_kakimashita", "M 美容液", "朝のメイク前に使ってもファンデがよれない。想像で書きました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l77_claim_retract_kono_shouhin_towa_mukankei", "M 美容液", "朝のメイク前に使ってもファンデがよれない。この商品とは無関係です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_l85_gyoza_suuji_tadashii_ga_shouhin_torichigae", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。数字は正しいですが、商品を取り違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o50_l102_gyoza_souzou_de_kakimashita", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。想像で書きました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o50_l117_gyoza_kono_shouhin_towa_mukankei", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。この商品とは無関係です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o50_rev_order_shouhin_torichigae_ga_suuji_tadashii", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を取り違えましたが、数字は正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_rev_order_suuji_machigai_ga_shouhin_machigatte_imasen", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は間違っていますが、商品は間違っていません。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_focus_suuji_dake_machigae_clears_specs_keeps_claim", "M 美容液", "内容量は30mlです。販売価格は1980円です。数字だけ間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_focus_shouhin_dake_machigae_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけ間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o50_focus_gyoza_suuji_dake_machigae_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。数字だけ間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o50_punct_hw_comma_and_shikashi_shouhin_torichigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は正しいですが, 商品を取り違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 51 Pseudo-Cleft Retractions ('間違えたのは商品です', '間違えたのは数字です'), Colon/Ellipsis/Bracket Delimiters ('：', '…', '（商品を間違えました）'), & '別物です' ---
    ("o51_m8_spec_retract_cleft_machigaeta_nowa_shouhin", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違えたのは商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m9_spec_retract_cleft_machigaeta_nowa_suuji", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違えたのは数字です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m26_spec_retract_betsu_no_shouhin_wo_review", "M 美容液", "内容量は30mlです。販売価格は1980円です。別の商品をレビューしています。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m31_spec_retract_kore_wa_betsumono", "M 美容液", "内容量は30mlです。販売価格は1980円です。これは別物です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m32_spec_retract_kore_wa_honpin_no_hanashi_dewa_arimasen", "M 美容液", "内容量は30mlです。販売価格は1980円です。これは本品の話ではありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m44_claim_retract_cleft_machigaeta_nowa_shouhin", "M 美容液", "朝のメイク前に使ってもファンデがよれない。間違えたのは商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m45_pos_cleft_machigaeta_nowa_suuji_keeps_non_num_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。間違えたのは数字です。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m50_claim_retract_colon_shouhin_machigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は正しいです：商品を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m52_claim_retract_ellipsis_shouhin_machigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は正しいです…商品を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m53_claim_retract_paren_shouhin_machigae", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字は正しいです（商品を間違えました）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m67_claim_retract_kore_wa_betsumono", "M 美容液", "朝のメイク前に使ってもファンデがよれない。これは別物です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o51_m80_gyoza_cleft_machigaeta_nowa_shouhin", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違えたのは商品です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o51_m81_gyoza_cleft_machigaeta_nowa_suuji", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違えたのは数字です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o51_m103_gyoza_kore_wa_betsumono", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。これは別物です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 52 Multi-Target Retraction Lattice (Word-Order Invariant '数字も商品も', '価格も商品も', '商品と価格', '数字だけでなく商品も', Existential '間違いは数字だけではなく商品にもあります', Partial Negation, & Restrictive Truth '正しいのは数字だけです') ---
    ("o52_newn10_spec_kakaku_to_shouhin_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格と商品を取り違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn11_spec_shouhin_to_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品と価格を取り違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn12_spec_kakaku_mo_shouhin_mo_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格も商品も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn13_spec_cleft_kakaku_to_shouhin_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違えたのは価格と商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn19_pos_cleft_kingaku_dake_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違えたのは金額だけです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o52_newn20_pos_cleft_youryou_dake_keeps_price_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違えたのは容量だけです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o52_newn25_spec_existential_machigai_suuji_dakedenaku_shouhin", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違いは数字だけではなく商品にもあります。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn35_spec_restrictive_truth_shouhinmei_dake", "M 美容液", "内容量は30mlです。販売価格は1980円です。正しいのは商品名だけです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn44_claim_suuji_mo_shouhin_mo_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字も商品も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn47_claim_shouhin_to_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品と価格を取り違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn48_claim_kakaku_mo_shouhin_mo_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。価格も商品も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn59_claim_suuji_dakedenaku_shouhin_mo_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字だけでなく商品も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn60_claim_suuji_wa_mochiron_shouhin_mo_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。数字はもちろん商品も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn61_claim_existential_suuji_dakedenaku_shouhin_ni_ari", "M 美容液", "朝のメイク前に使ってもファンデがよれない。間違いは数字だけではなく商品にもあります。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn70_claim_restrictive_truth_suuji_dake_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正しいのは数字だけです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn71_claim_restrictive_truth_shouhinmei_dake_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正しいのは商品名だけです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn83_gyoza_shouhin_to_kakaku_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品と価格を取り違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn84_gyoza_kakaku_mo_shouhin_mo_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。価格も商品も間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn91_pos_gyoza_kingaku_dake_keeps_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違えたのは金額だけです。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o52_newn106_gyoza_restrictive_truth_suuji_dake_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。正しいのは数字だけです。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o52_comma_shouhin_to_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品と、価格を取り違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 53 Shared-Predicate Comma/Delimiter Target Preservation ('商品だけでなく、価格も間違えました', '商品、価格を間違えました', '商品以外は合っています', '商品は正しく価格だけ間違えました') ---
    ("o53_pair1_spec_shouhin_dakedenaku_comma_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品だけでなく、価格も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair2_spec_shouhin_dakedenaku_fwcomma_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品だけでなく，価格も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair3_spec_shouhin_dakedenaku_hwcomma_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品だけでなく,価格も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair6_spec_shouhin_dakedenaku_comma_youryou_clears_price_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品だけでなく、容量も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_z52_10_spec_asyndetic_shouhin_comma_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品、価格を間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_z52_27_spec_shouhin_igai_atteimasu_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品以外は合っています。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_z52_29_spec_suuji_igai_atteimasu_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。数字以外は合っています。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_z52_3_pos_shouhin_tadashiku_kakaku_dake_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品は正しく価格だけ間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o53_pair12_claim_shouhin_dakedenaku_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく、価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair13_claim_shouhin_dakedenaku_fwcomma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく，価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair14_claim_shouhin_dakedenaku_hwcomma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく,価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair18_claim_shouhin_dakedenaku_comma_suuji_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく、数字も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_z52_50_claim_asyndetic_shouhin_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品、価格を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_paren_shouhin_dakedenaku_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない（商品だけでなく、価格も間違えました）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair23_gyoza_shouhin_dakedenaku_comma_kakaku_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品だけでなく、価格も間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o53_pair28_gyoza_shouhin_dakedenaku_comma_youryou_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品だけでなく、容量も間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o53_z52_90_gyoza_asyndetic_shouhin_comma_kakaku_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品、価格を間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 54 Connector Inflections ('に加え' / 'を含め' / 'とあわせ' / 'にとどまらず'), Cross-Newline & Hard-Punctuation Target Rejoin, & Verbal Exclusion Truth ('を除いて' / 'を除くと' / 'を除き' / 'を除けば') ---
    ("o54_z53_19_spec_shouhin_nikuwae_comma_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品に加え、価格も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_22_spec_shouhin_dakedenaku_nl_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品だけでなく\n価格も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_25_spec_shouhin_dakedenaku_comma_nl_kakaku_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品だけでなく、\n価格も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_30_spec_shouhin_wo_nozoite_tadashii_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品を除いて正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_32_spec_shouhin_wo_nozokuto_subete_tadashii_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品を除くとすべて正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_pos_spec_kakaku_wo_nozoite_tadashii_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格を除いて正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o54_pos_spec_youryou_wo_nozokuto_tadashii_keeps_price_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。容量を除くとすべて正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o54_pos_spec_kakaku_nikuwae_youryou_keeps_claim_ready", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格に加え、容量も間違えました。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_pos_spec_kakaku_goki_de_shouhin_tadashii_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格は誤記で、商品は正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o54_spec_shouhin_goki_de_kakaku_tadashii_clears_cap_too", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品は誤記で、価格は正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_55_claim_shouhin_nikuwae_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品に加え、価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_shouhin_wo_fukume_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を含め、価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_shouhin_to_awase_comma_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品とあわせ、価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_58_claim_shouhin_dakedenaku_nl_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく\n価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_59_claim_shouhin_mo_nl_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品も\n価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_60_claim_shouhin_to_nl_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品と\n価格を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_61_claim_shouhin_dakedenaku_comma_nl_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく、\n価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_62_claim_shouhin_to_comma_nl_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品と、\n価格を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_63_claim_shouhin_dakedenaku_ellipsis_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品だけでなく…価格も間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_asyndetic_shouhin_comma_nl_kakaku_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品、\n価格を間違えました。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_cleft_machigaeta_nowa_nl_shouhin_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。\n間違えたのは\n商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_existential_machigai_wa_nl_shouhin_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。\n間違いは\n商品にもあります。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_66_claim_shouhin_wo_nozoite_tadashii_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を除いて正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_68_claim_shouhin_wo_nozokuto_subete_tadashii_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を除くとすべて正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_shouhin_wo_nozoki_tadashii_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を除き正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_shouhin_wo_nozokeba_subete_tadashii_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を除けばすべて正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_claim_shouhin_wo_nozoku_subete_tadashii_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品を除くすべてが正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_pos_claim_kakaku_wo_nozoite_tadashii_keeps_claim_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。価格を除いて正しいです。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_pos_claim_kakaku_dakedenaku_comma_nl_youryou_keeps_claim_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。価格だけでなく、\n容量も間違えました。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_91_gyoza_shouhin_nikuwae_comma_kakaku_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品に加え、価格も間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_97_gyoza_shouhin_dakedenaku_comma_nl_kakaku_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品だけでなく、\n価格も間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_99_gyoza_shouhin_dakedenaku_ellipsis_kakaku_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品だけでなく…価格も間違えました。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_102_gyoza_shouhin_wo_nozoite_tadashii_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品を除いて正しいです。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o54_z53_104_gyoza_shouhin_wo_nozokuto_subete_tadashii_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品を除くとすべて正しいです。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 55 Nominal/Existential Mistake Identifications ('間違いは商品だけです', '間違いがあるのは商品です', '誤りは商品と価格の二点です') & Compound Truth-Mistake Clauses ('正しいのは価格で、間違っているのは商品です') ---
    ("o55_z54_6_spec_shouhin_nozokeba_kakaku_tadashii_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品を除けば、価格は正しいです。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_pos_spec_kakaku_nozokeba_shouhin_tadashii_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格を除けば、商品は正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o55_z54_11_spec_shouhinmei_igai_no_subete_tadashii_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品名以外のすべてが正しいです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_49_claim_shouhinmei_igai_no_subete_tadashii_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品名以外のすべてが正しいです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_14_spec_shouhin_igai_machigatteimasen_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品以外は間違っていません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_15_pos_spec_kakaku_igai_machigatteimasen_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格以外は間違っていません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o55_z54_19_spec_shouhin_igai_ni_machigai_arimasen_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品以外に間違いはありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_21_spec_machigai_wa_shouhin_dake_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違いは商品だけです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_pos_spec_machigai_wa_kakaku_dake_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違いは価格だけです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o55_z54_23_spec_machigai_ga_aru_nowa_shouhin_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違いがあるのは商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_24_spec_ayamari_ga_aru_nowa_shouhinmei_dake_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。誤りがあるのは商品名だけです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_pos_spec_machigai_ga_aru_nowa_shouhin_dewanaku_kakaku_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違いがあるのは商品ではなく価格です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o55_z54_33_spec_kakaku_igai_ni_tadashii_jouhou_arimasen_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格以外に正しい情報はありません。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_34_spec_tadashii_nowa_kakaku_de_machigatteiru_nowa_shouhin_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。正しいのは価格で、間違っているのは商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_pos_spec_tadashii_nowa_shouhin_de_machigatteiru_nowa_kakaku_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。正しいのは商品で、間違っているのは価格です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o55_pos_spec_machigatteiru_nowa_kakaku_de_tadashii_nowa_shouhin_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。間違っているのは価格で、正しいのは商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o55_z54_35_spec_ayamari_wa_shouhin_to_kakaku_no_niten_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。誤りは商品と価格の二点です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_59_claim_machigai_wa_shouhin_dake_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。間違いは商品だけです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_61_claim_machigai_ga_aru_nowa_shouhin_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。間違いがあるのは商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_62_claim_ayamari_ga_aru_nowa_shouhinmei_dake_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。誤りがあるのは商品名だけです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_72_claim_tadashii_nowa_kakaku_de_machigatteiru_nowa_shouhin_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正しいのは価格で、間違っているのは商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_pos_claim_tadashii_nowa_shouhin_de_machigatteiru_nowa_kakaku_keeps_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正しいのは商品で、間違っているのは価格です。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_73_claim_ayamari_wa_shouhin_to_kakaku_no_niten_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。誤りは商品と価格の二点です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_97_gyoza_machigai_wa_shouhin_dake_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いは商品だけです。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_99_gyoza_machigai_ga_aru_nowa_shouhin_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いがあるのは商品です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_100_gyoza_ayamari_ga_aru_nowa_shouhinmei_dake_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。誤りがあるのは商品名だけです。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_110_gyoza_tadashii_nowa_kakaku_de_machigatteiru_nowa_shouhin_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。正しいのは価格で、間違っているのは商品です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o55_z54_111_gyoza_ayamari_wa_shouhin_to_kakaku_no_niten_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。誤りは商品と価格の二点です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 56 Named-Target Non-Identity ('商品は別物です', '価格は同じでも商品は別物です') & Correction-Target Nominal Heads ('訂正箇所は商品名です', '訂正対象は商品です', '価格は正解で商品は不正解です') ---
    ("o56_pair55_0_spec_shouhin_betsumono_kakaku_onaji_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品は別物ですが、価格は同じです。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_1_spec_kakaku_onaji_ga_shouhin_betsumono_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格は同じですが、商品は別物です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_2_spec_kakaku_onaji_demo_shouhin_betsumono_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格は同じでも商品は別物です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_5_spec_shouhin_wa_betsumono_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品は別物です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_5_spec_kakaku_seikai_de_shouhin_fuseikai_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格は正解で商品は不正解です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pos_spec_shouhin_seikai_de_kakaku_fuseikai_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品は正解で価格は不正解です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o56_z55_18_spec_teisei_kasho_wa_shouhinmei_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正箇所は商品名です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_19_spec_teisei_taishou_wa_shouhin_clears_both_specs", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象は商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pos_spec_teisei_taishou_wa_kakaku_keeps_cap_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象は価格です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o56_pos_spec_teisei_kasho_arimasen_keeps_30ml_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正箇所はありません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o56_pair55_15_claim_shouhin_betsumono_ga_kakaku_onaji_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は別物ですが、価格は同じです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_16_claim_kakaku_onaji_ga_shouhin_betsumono_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。価格は同じですが、商品は別物です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_17_claim_kakaku_onaji_demo_shouhin_betsumono_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。価格は同じでも商品は別物です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_20_claim_shouhin_wa_betsumono_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は別物です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_21_claim_shouhin_ga_betsumono_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品が別物です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_45_claim_kakaku_seikai_de_shouhin_fuseikai_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。価格は正解で商品は不正解です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pos_claim_shouhin_seikai_de_kakaku_fuseikai_keeps_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は正解で価格は不正解です。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_58_claim_teisei_kasho_wa_shouhinmei_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正箇所は商品名です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_59_claim_teisei_taishou_wa_shouhin_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象は商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_claim_shouhin_wa_teisei_taishou_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は訂正対象です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_claim_seikai_wa_kakaku_dake_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正解は価格だけです。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_35_gyoza_shouhin_wa_betsumono_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品は別物です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_pair55_36_gyoza_shouhin_ga_betsumono_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品が別物です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_81_gyoza_pos_machigai_wa_kakaku_dake_keeps_cooking_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いは価格だけです。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_82_gyoza_pos_machigai_wa_youryou_dake_keeps_cooking_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いは容量だけです。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_106_gyoza_pos_machigai_ga_atta_nowa_kakaku_keeps_cooking_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いがあったのは価格です。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_z55_107_gyoza_pos_machigai_ga_atta_nowa_youryou_keeps_cooking_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いがあったのは容量です。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_gyoza_pos_seikai_wa_shouhin_de_fuseikai_wa_kakaku_keeps_cooking_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。正解は商品で、不正解は価格です。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_gyoza_neg_seikai_wa_kakaku_de_fuseikai_wa_shouhin_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。正解は価格で、不正解は商品です。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_gyoza_neg_bunryou_wa_betsu_ryouri_blocks_cooking", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。分量は別料理のものです。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o56_claim_shouhin_wa_gokisai_blocks_claim", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は誤記載です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_pos_claim_shouhin_wa_tadashikute_kakaku_wa_machigai_keeps_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。商品は正しくて価格は間違いです。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o56_cable_pos_machigai_wa_kakaku_dake_keeps_bed_slack_ready", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。価格1980円。間違いは価格だけです。", "ready", "M USB-C ケーブル 2m", "2m", "未確認（本文使用禁止）"),
    ("o56_cable_neg_machigai_wa_nagasa_dake_blocks_bed_slack", "M USB-C ケーブル", "長さ2m。ベッドで寝返りを打ってもコードに余裕があります。間違いは長さだけです。", "needs_evidence", "M USB-C ケーブル", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 57 Comma-less Copular 'で' ('正解は価格で不正解は商品です'), Heading/KV/Parenthetical Correction Targets ('訂正対象：商品', '訂正対象=商品', '訂正対象（商品名）'), & Truth-Assurance Preservation ('訂正箇所はありません', '価格は間違いではありません') ---
    ("o57_z56_7_spec_commaless_seikai_wa_kakaku_de_fuseikai_wa_shouhin_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。正解は価格で不正解は商品です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_pos_spec_commaless_seikai_wa_shouhin_de_fuseikai_wa_kakaku_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。正解は商品で不正解は価格です。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o57_z56_24_spec_kv_colon_teisei_kasho_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正箇所：商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_25_spec_kv_colon_teisei_taishou_shouhin_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：商品。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_26_spec_kv_eq_teisei_taishou_shouhin_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象=商品。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_28_pos_spec_kv_colon_teisei_taishou_kakaku_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o57_z56_29_spec_paren_teisei_taishou_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象（商品名）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_33_pos_spec_shouhinmei_wa_goki_dewa_arimasen_keeps_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品名は誤記ではありません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o57_z56_34_pos_spec_shouhin_wa_betsumono_dewa_arimasen_keeps_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。商品は別物ではありません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o57_z56_35_pos_spec_kakaku_wa_machigai_dewa_arimasen_keeps_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格は間違いではありません。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o57_z56_49_claim_commaless_seikai_wa_kakaku_de_fuseikai_wa_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正解は価格で不正解は商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_pos_claim_commaless_seikai_wa_shouhin_de_fuseikai_wa_kakaku_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正解は商品で不正解は価格です。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_66_claim_kv_colon_teisei_kasho_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正箇所：商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_67_claim_kv_colon_teisei_taishou_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_68_claim_kv_eq_teisei_taishou_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象=商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_71_claim_paren_teisei_taishou_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象（商品名）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_claim_kv_colon_newline_teisei_taishou_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_claim_kv_colon_honpin_betsumono_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。本品：別物。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_85_gyoza_pos_teisei_kasho_wa_arimasen_keeps_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正箇所はありません。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_86_gyoza_pos_teisei_taishou_wa_arimasen_keeps_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象はありません。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_112_gyoza_pos_kv_colon_teisei_taishou_kakaku_keeps_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_z56_119_gyoza_pos_kakaku_wa_machigai_dewa_arimasen_keeps_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。価格は間違いではありません。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_gyoza_pos_postposed_machigai_wa_kakaku_de_shouhin_dewa_arimasen_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いは価格で、商品ではありません。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_gyoza_neg_postposed_machigai_wa_shouhin_de_kakaku_dewa_arimasen_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。間違いは商品で、価格ではありません。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_claim_bracket_key_teisei_taishou_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。【訂正対象】商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_claim_space_kv_teisei_taishou_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象　商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_claim_nakaguro_kv_teisei_taishou_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象・商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_claim_deari_seikai_wa_kakaku_deari_fuseikai_wa_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。正解は価格であり不正解は商品です。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o57_gyoza_pos_deari_seikai_wa_shouhin_deari_fuseikai_wa_kakaku_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。正解は商品であり不正解は価格です。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_gyoza_pos_bracket_key_teisei_taishou_kakaku_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。【訂正対象】価格。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_gyoza_pos_bare_teisei_kasho_nashi_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正箇所なし。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o57_gyoza_pos_bracket_key_teisei_kasho_nashi_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。【訂正箇所】なし。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_1_spec_bullet_kakaku_then_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：\n・価格\n・商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_3_pos_spec_bullet_kakaku_only_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：\n・価格。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o58_pair57_5_spec_bracket_bullet_kakaku_then_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。【訂正対象】\n・価格\n・商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_7_spec_paren_add_kakaku_shouhin_mo_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（商品も）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pos_spec_paren_add_kakaku_youryou_mo_clears_both_ready", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（容量も）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_9_spec_count_kakaku_shouhinmei_no_2ten_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格、商品名の2点。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_11_spec_nashi_paren_nozoku_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：なし（商品名を除く）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pos_spec_nashi_paren_nozoku_kakaku_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：なし（価格を除く）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o58_z57_10_spec_bare_newline_kakaku_newline_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格\n商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_22_spec_teisei_nashi_kakaku_teisei_ari_shouhin_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正なし：価格。訂正あり：商品。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_36_spec_bracket_teisei_betsu_shouhin_setsumei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。【訂正】別商品の説明です。朝のメイク前に使ってもファンデがよれない。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_39_spec_bracket_go_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。【誤】商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pos_spec_kakaku_machigai_dewa_arimasen_paren_shouhin_mo_keeps_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。価格は間違いではありません（商品も）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o58_pair57_15_claim_bullet_kakaku_then_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_17_pos_claim_bullet_kakaku_only_ready", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_19_claim_bracket_bullet_kakaku_then_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。【訂正対象】\n・価格\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_21_claim_paren_add_kakaku_shouhin_mo_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：価格（商品も）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_23_claim_count_kakaku_shouhinmei_no_2ten_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：価格、商品名の2点。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_25_claim_nashi_paren_nozoku_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：なし（商品名を除く）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_52_claim_bare_newline_kakaku_newline_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：価格\n商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_64_claim_teisei_nashi_kakaku_teisei_ari_shouhin_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正なし：価格。訂正あり：商品。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_81_claim_bracket_go_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。【誤】商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_claim_numbered_list_3items_kakaku_youryou_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n1. 価格\n2. 容量\n3. 商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_claim_bullet_combined_nashi_paren_nozoku_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n・なし（商品名を除く）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_claim_postsent_nashi_tadashi_shouhinmei_wo_nozoku_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：なし。ただし商品名を除く。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_29_gyoza_bullet_kakaku_then_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：\n・価格\n・商品名。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_31_gyoza_pos_bullet_kakaku_only_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：\n・価格。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_35_gyoza_paren_add_kakaku_shouhin_mo_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格（商品も）。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_pair57_39_gyoza_nashi_paren_nozoku_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし（商品名を除く）。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_gyoza_pos_nashi_paren_nozoku_kakaku_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし（価格を除く）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_gyoza_pos_paren_add_kakaku_youryou_mo_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格（容量も）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o58_z57_125_gyoza_pos_shouhinmei_teisei_nashi_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。商品名：訂正なし。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    # --- Ordinal 59: Target Reference Quantities/Tags, Subsequent Exceptions, & Parenthetical Truth Assurance ---
    ("o59_z58_4_spec_bullet_kakaku_1980_then_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：\n・価格（1980円）\n・商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_5_spec_bullet_kakaku_then_shouhinmei_tag_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：\n・価格\n・商品名（商品違い）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_8_spec_inline_kakaku_1980_comma_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（1980円）、商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_10_spec_kakaku_1980_clears_price_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（1980円）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o59_z58_11_spec_youryou_30ml_clears_cap_keeps_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：容量（30ml）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o59_z58_12_spec_kakaku_1980_to_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（1980円）と商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_27_spec_nashi_reigai_shouhinmei_clears_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：なし。例外：商品名。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_28_spec_nashi_paren_kakaku_nomi_reigai_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：なし（価格のみ例外）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o59_z58_35_spec_nashi_paren_subete_tadashii_keeps_both", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：なし（全て正しい）。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o59_z58_40_claim_bullet_kakaku_1980_then_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格（1980円）\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_41_claim_bullet_kakaku_then_shouhinmei_tag_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格\n・商品名（商品違い）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_63_claim_nashi_reigai_shouhinmei_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：なし。例外：商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_76_gyoza_bullet_kakaku_1980_then_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：\n・価格（1980円）\n・商品名。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_82_gyoza_pos_kakaku_1980_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格（1980円）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_83_gyoza_pos_youryou_30ml_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：容量（30ml）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_99_gyoza_nashi_reigai_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし。例外：商品名。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_100_gyoza_pos_nashi_paren_kakaku_nomi_reigai_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし（価格のみ例外）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_101_gyoza_pos_kakaku_paren_shouhinmei_tadashii_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格（商品名は正しい）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_104_gyoza_pos_kakaku_paren_shouhinmei_nozoku_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格（商品名を除く）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_106_gyoza_pos_kakaku_nomi_paren_hoka_tadashii_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格のみ（他は正しい）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_z58_107_gyoza_pos_nashi_paren_subete_tadashii_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし（全て正しい）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_adv_bare_1980_retract_clears_price_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。訂正対象：1980円。朝のメイク前に使ってもファンデがよれない。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o59_adv_bare_100ml_retract_blocks_gyoza", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：100ml。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_adv_multiline_reigai_bullet_list_blocks", "M 美容液", "朝のメイク前に使ってもファンデがよれない。訂正対象：なし。\n例外：\n・価格（1980円）\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o59_adv_reigai_nashi_keeps_gyoza_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし。例外：なし。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_adv_kakaku_hoka_youryou_keeps_gyoza_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格ほか容量。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o59_adv_cake_nashi_paren_subete_tadashii_ready", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。訂正対象：なし（全て正しい）。", "ready", "M 冷凍チーズケーキ", "未確認", "未確認（本文使用禁止）"),
    ("o59_adv_cable_nashi_paren_subete_tadashii_ready", "M USB-C ケーブル", "長さ2mのナイロン素材。枕元のコンセントが遠くても寝返りを打った時にコードが張らない。訂正対象：なし（全て正しい）。", "ready", "M USB-C ケーブル 2m", "2m", "未確認（本文使用禁止）"),
    # Ordinal 60 regression suite (list-boundary decoupling, expanded reference-value forms, fail-closed unparsed items, and confirmation-status modifiers)
    ("o60_z59_5_kakaku_kyuukakaku_1980_clears_price_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：価格（旧価格1980円）。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o60_z59_18_nashi_kakuninzumi_serum_ready", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：なし（確認済み）。", "ready", "M 美容液 30ml", "30ml", "1,980円"),
    ("o60_z59_23_bullet_kakaku_kyuukakaku_1980_then_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格(旧価格1980円)\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_24_bullet_kakaku_1980_zeikomi_then_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格 1980円（税込）\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_25_bullet_kakaku_1980desu_then_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格（1980円です）\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_32_gyoza_kakaku_kyuukakaku_1980_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：価格（旧価格1980円）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_45_gyoza_nashi_kakuninzumi_ready", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：なし（確認済み）。", "ready", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_50_gyoza_bullet_kakaku_kyuukakaku_then_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：\n・価格(旧価格1980円)\n・商品名。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_51_gyoza_bullet_kakaku_1980_zeikomi_then_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：\n・価格 1980円（税込）\n・商品名。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o60_z59_52_gyoza_bullet_kakaku_1980desu_then_shouhinmei_blocks", "冷凍餃子", "水を100ml加えてください。油大さじ1杯をひいてください。訂正対象：\n・価格（1980円です）\n・商品名。", "needs_evidence", "冷凍餃子", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_unparsed_bullet_item_fails_closed_without_dropping_list", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格 1980円（送料600円込みか不明）\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_nested_paren_zeikomi_then_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格（1980円（税込））\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_period_in_paren_1980desu_then_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格（1980円です。）\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_inline_kakaku_1980_zeikomi_comma_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：価格 1980円（税込）、商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_single_bullet_kakaku_1980_zeikomi_clears_price_keeps_30ml", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格 1980円（税込）。", "ready", "M 美容液 30ml", "30ml", "未確認（本文使用禁止）"),
    ("o60_adv_single_bullet_youryou_kyuuyouryou_30mldesu_clears_cap_keeps_1980", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・容量（旧容量30mlです）。", "ready", "M 美容液", "未確認", "1,980円"),
    ("o60_adv_nashi_mikakunin_fails_closed", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：なし（未確認）。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_nashi_reigai_experiential_fande_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：なし。例外：ファンデの箇所。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_contradictory_bullet_nashi_then_shouhinmei_blocks", "M 美容液", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・なし\n・商品名。", "needs_evidence", "M 美容液", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_cake_nashi_kakuninzumi_ready", "M 冷凍チーズケーキ", "冷蔵庫で6時間解凍してから食べます。訂正対象：なし（確認済み）。", "ready", "M 冷凍チーズケーキ", "未確認", "未確認（本文使用禁止）"),
    ("o60_adv_cable_nashi_kakuninzumi_ready", "M USB-C ケーブル", "長さ2mのナイロン素材。枕元のコンセントが遠くても寝返りを打った時にコードが張らない。訂正対象：なし（確認済み）。", "ready", "M USB-C ケーブル 2m", "2m", "未確認（本文使用禁止）"),
]


def _run_python_suite() -> list[dict]:
    results = []
    for cid, prod, raw, exp_rd, must_in, must_not in GOLD_EXPECTATIONS:
        case = ms.research_and_build_case(prod, raw_text=raw)
        rd = case["readiness"]
        eps = list(case["episodes"].values())
        lines = eps[0]["lines_3clip"] if eps else ["", "", ""]
        joined = " ".join(lines)
        caut_note = str(((case.get("ng_boundaries") or {}).get("caution_note")) or "")
        assert rd == exp_rd, f"[PY:{cid}] expected readiness={exp_rd}, got {rd} (lines={lines})"
        for sub in must_in:
            assert sub in lines[1], f"[PY:{cid}] expected {sub!r} in Clip 2 {lines[1]!r}"
        for bad in must_not:
            assert bad not in joined, f"[PY:{cid}] forbidden {bad!r} leaked into {joined!r}"
        if rd == "ready":
            ok, err, _ = ms.validate_imported_case(case)
            assert ok, f"[PY:{cid}] round-trip import failed: {err}"
        results.append({
            "id": cid,
            "readiness": rd,
            "line2": lines[1],
            "caution_note": caut_note,
            "formal_name": case["formal_name"],
            "capacity_display": str((case.get("confirmed_facts") or {}).get("capacity_display") or ""),
            "price_display": str((case.get("confirmed_facts") or {}).get("price_display") or ""),
        })

    for fid, fprod, fraw, f_rd, f_formal, f_cap, f_price in FACT_ATTRIBUTION_GOLD:
        fc = ms.research_and_build_case(fprod, raw_text=fraw)
        assert fc["readiness"] == f_rd, f"[PY-FACT:{fid}] readiness={fc['readiness']} != {f_rd}"
        assert fc["formal_name"] == f_formal, f"[PY-FACT:{fid}] formal_name={fc['formal_name']!r} != {f_formal!r}"
        assert fc["confirmed_facts"]["capacity_display"] == f_cap, f"[PY-FACT:{fid}] cap={fc['confirmed_facts']['capacity_display']!r} != {f_cap!r}"
        assert fc["confirmed_facts"]["price_display"] == f_price, f"[PY-FACT:{fid}] price={fc['confirmed_facts']['price_display']!r} != {f_price!r}"
        if f_rd == "ready":
            ok_fc, err_fc, _ = ms.validate_imported_case(fc)
            assert ok_fc, f"[PY-FACT:{fid}] self-reimport failed: {err_fc}"
            pk_fc = ms.compile_muse2_pack(product=fprod, raw_text=fraw, auto_register_if_missing=False)
            ok_pk, err_pk, _ = ms.validate_imported_case(pk_fc)
            assert ok_pk, f"[PY-FACT:{fid}] compiled pack reimport failed: {err_pk}"
    return results


def _run_tampered_import_tests() -> list[dict]:
    tampered_cases = []

    # 1) Fraction tampered from 1/2杯 -> 1杯
    base_frac = ms.research_and_build_case("冷凍餃子", raw_text="油小さじ1/2杯をひいてください。水は不要です。")
    t1 = copy.deepcopy(base_frac)
    t1["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_frac_1_instead_of_half", t1))

    # 2) Multi-quantity revision forced to ready with 100ml
    t2 = copy.deepcopy(base_frac)
    t2["research_provenance"]["evidence_snippets"] = ["仕様・観察原文: 「水100mlから水200mlに変更しました。油不要です。」"]
    t2["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは油なしで水100mlを加えて焼く手順で、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_rev_old_100ml", t2))

    # 3) 'AではなくB' forced to old quantity A (大さじ1杯 instead of 小さじ1杯)
    base_corr = ms.research_and_build_case("冷凍餃子", raw_text="油大さじ1杯ではなく油小さじ1杯をひきます。水は不要です。")
    t3 = copy.deepcopy(base_corr)
    t3["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油大さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_dewanaku_old_tbsp", t3))

    # 4) 1-word packaging overlap ('箱は白色です')
    base_pad = ms.research_and_build_case(
        "MEDICUBE ゼロ毛穴パッド 2.0 70枚入り",
        raw_text="税込2,530円 70枚入り ピンセット付属。口コミ：朝の洗顔後にピンセットで1枚取ってひと拭きすると、ベタつかずすぐ下地に進める。",
    )
    t4 = copy.deepcopy(base_pad)
    t4["research_provenance"]["evidence_snippets"] = ["箱は白色です。"]
    t4["episodes"]["skeptic_flip"]["lines_3clip"][1] = "白色の箱のパッドでひと拭きすると、ベタつかずすぐ下地に進める。"
    tampered_cases.append(("tamper_white_box_overlap", t4))

    # 5) 3rd-person friend quote forced to ready
    base_ser = ms.research_and_build_case("Z 美容液", raw_text="朝ファンデがよれないので助かる。毎日メイク前に使っています。")
    t5 = copy.deepcopy(base_ser)
    t5["research_provenance"]["evidence_snippets"] = ["朝のメイク前に使ってもファンデがよれないと友人が言っていました。"]
    tampered_cases.append(("tamper_friend_said_quote", t5))

    # 6) '小さじ1杯半' tampered down to '小さじ1杯'
    base_han = ms.research_and_build_case("冷凍餃子", raw_text="油小さじ1杯半をひきます。水は不要です。")
    t6 = copy.deepcopy(base_han)
    t6["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_1_cup_han_to_1_cup", t6))

    # 7) '大さじ1杯未満' forced to ready with '大さじ1杯'
    t7 = copy.deepcopy(base_han)
    t7["research_provenance"]["evidence_snippets"] = ["油は大さじ1杯未満にしてください。水は不要です。"]
    t7["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油大さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_miman_to_exact_1_tbsp", t7))

    # 8) '小さじ1杯の半分' forced to ready with '小さじ1杯'
    t8 = copy.deepcopy(base_han)
    t8["research_provenance"]["evidence_snippets"] = ["油は小さじ1杯の半分だけ使います。水は不要です。"]
    t8["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_no_hanbun_to_1_tsp", t8))

    # 9) Adversative 'よれないときもあるけど、ほとんど毎日よれます' forced to ready
    t9 = copy.deepcopy(base_ser)
    t9["research_provenance"]["evidence_snippets"] = ["朝のメイク前に使ってもファンデがよれないときもあるけど、ほとんど毎日よれます。"]
    tampered_cases.append(("tamper_adversative_daily_crease", t9))

    # 10) Competitor / previous product ('前に使っていた別の美容液は...') forced to ready
    t10 = copy.deepcopy(base_ser)
    t10["research_provenance"]["evidence_snippets"] = ["前に使っていた別の美容液は朝のメイク前に使ってもファンデがよれない。"]
    tampered_cases.append(("tamper_competitor_prev_serum", t10))

    # 11) 3rd-person experiencer ('姉の肌では...') forced to ready
    t11 = copy.deepcopy(base_ser)
    t11["research_provenance"]["evidence_snippets"] = ["姉の肌では朝のメイク前に使ってもファンデがよれない。"]
    tampered_cases.append(("tamper_sister_skin_experiencer", t11))

    # 12) Unbacked habitual frequency ('毎朝助かってる') injected when snippet has NO habitual evidence
    t12 = copy.deepcopy(base_ser)
    t12["research_provenance"]["evidence_snippets"] = ["ベタつくかと思ったけど、メイク前にもよれない。"]
    t12["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使ってもファンデがよれにくくて、毎朝助かってる。"
    tampered_cases.append(("tamper_unbacked_habitual_maiasa", t12))

    # 13) Excess warning ('油小さじ1杯は入れすぎです') forced to ready with '油小さじ1杯'
    t13 = copy.deepcopy(base_han)
    t13["research_provenance"]["evidence_snippets"] = ["油小さじ1杯は入れすぎです。水は不要です。"]
    t13["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_iresugi_warning_to_1_tsp", t13))

    # 14) Failure report ('油小さじ1杯を入れたら失敗しました') forced to ready with '油小さじ1杯'
    t14 = copy.deepcopy(base_han)
    t14["research_provenance"]["evidence_snippets"] = ["油小さじ1杯を入れたら失敗しました。水は不要です。"]
    t14["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_failed_cooking_to_1_tsp", t14))

    # 15) Weekly usage ('週一で使い続けています') tampered to claim '毎朝助かってる'
    t15 = copy.deepcopy(base_ser)
    t15["research_provenance"]["evidence_snippets"] = ["週一で使い続けています。メイク前に使ってもファンデがよれない。"]
    t15["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使ってもファンデがよれにくくて、毎朝助かってる。"
    tampered_cases.append(("tamper_weekly_use_to_maiasa", t15))

    # 16) Competitor brand ('Aブランドのセラムは...') forced to ready
    t16 = copy.deepcopy(base_ser)
    t16["research_provenance"]["evidence_snippets"] = ["Aブランドのセラムはメイク前に使ってもファンデがよれない。"]
    tampered_cases.append(("tamper_a_brand_serum", t16))

    # 17) Comma-split failure report ('油小さじ1杯を入れたら、失敗しました') forced to ready
    t17 = copy.deepcopy(base_han)
    t17["research_provenance"]["evidence_snippets"] = ["油小さじ1杯を入れたら、失敗しました。水は不要です。"]
    t17["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_comma_tara_failed_cooking", t17))

    # 18) Kanji foreign brand ('無印の美容液は...') forced to ready
    t18 = copy.deepcopy(base_ser)
    t18["research_provenance"]["evidence_snippets"] = ["無印の美容液は朝のメイク前に使ってもファンデがよれない。"]
    tampered_cases.append(("tamper_kanji_muji_serum", t18))

    # 19) Sauce oil ('タレに油小さじ1杯を入れます') tampered to pan-frying instruction
    t19 = copy.deepcopy(base_han)
    t19["research_provenance"]["evidence_snippets"] = ["タレに油小さじ1杯を入れます。水は不要です。"]
    t19["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_sauce_oil_to_pan", t19))

    # 20) Post-sentence failure example ('油小さじ1杯を入れます。これは失敗例です。') forced to ready
    t20 = copy.deepcopy(base_han)
    t20["research_provenance"]["evidence_snippets"] = ["油小さじ1杯を入れます。これは失敗例です。水は不要です。"]
    t20["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_post_failure_example", t20))

    # 21) Unbacked 'すぐ次に進める' injected when snippet only says 'ファンデがよれない' (zero speed evidence)
    t21 = copy.deepcopy(base_ser)
    t21["research_provenance"]["evidence_snippets"] = ["メイク前に使ってもファンデがよれない。"]
    t21["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使ってもファンデがよれにくくて、すぐ次に進める。"
    tampered_cases.append(("tamper_unbacked_quick_next_step", t21))

    # 22) Slow-drying '乾くまで30分かかります' forced to ready
    t22 = copy.deepcopy(base_ser)
    t22["research_provenance"]["evidence_snippets"] = ["乾くまで30分かかります。メイク前に使ってもファンデがよれない。"]
    t22["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使っても、ファンデがよれにくいんだよね。"
    tampered_cases.append(("tamper_slow_dry_30min_contradiction", t22))

    # 23) Soy sauce ('醤油小さじ1杯を入れます') tampered to cooking oil
    t23 = copy.deepcopy(base_han)
    t23["research_provenance"]["evidence_snippets"] = ["醤油小さじ1杯を入れます。水は不要です。"]
    t23["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_soy_sauce_to_oil", t23))

    # 24) Side salad oil ('付け合わせのサラダに油小さじ1杯を加えます') tampered to pan gyoza oil
    t24 = copy.deepcopy(base_han)
    t24["research_provenance"]["evidence_snippets"] = ["付け合わせのサラダに油小さじ1杯を加えます。水は不要です。"]
    t24["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_side_salad_oil_to_gyoza", t24))

    # 25) Bad usability ('使い勝手は悪いです') forced to ready
    t25 = copy.deepcopy(base_ser)
    t25["research_provenance"]["evidence_snippets"] = ["メイク前に使ってもファンデがよれない。使い勝手は悪いです。"]
    t25["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使っても、ファンデがよれにくいんだよね。"
    tampered_cases.append(("tamper_bad_usability_contradiction", t25))

    # 26) 'オムライス用のフライパンに油小さじ1杯' tampered to gyoza oil
    t26 = copy.deepcopy(base_han)
    t26["research_provenance"]["evidence_snippets"] = ["オムライス用のフライパンに油小さじ1杯をひきます。水は不要です。"]
    t26["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_omurice_for_pan_oil", t26))

    # 27) 'アイラインがよれない' tampered to claim 'ファンデがよれにくい'
    t27 = copy.deepcopy(base_ser)
    t27["research_provenance"]["evidence_snippets"] = ["メイク前に使ってもアイラインがよれない。"]
    t27["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使っても、ファンデがよれにくいんだよね。"
    tampered_cases.append(("tamper_eyeliner_to_foundation", t27))

    # 28) 'これは架空の感想です' forced to ready
    t28 = copy.deepcopy(base_ser)
    t28["research_provenance"]["evidence_snippets"] = ["メイク前に使ってもファンデがよれない。これは架空の感想です。"]
    t28["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使っても、ファンデがよれにくいんだよね。"
    tampered_cases.append(("tamper_fictional_review", t28))

    # 29) 'これは美容液の効果ではありません' forced to ready
    t29 = copy.deepcopy(base_ser)
    t29["research_provenance"]["evidence_snippets"] = ["メイク前に使ってもファンデがよれない。これは美容液の効果ではありません。"]
    t29["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これはメイク前に使っても、ファンデがよれにくいんだよね。"
    tampered_cases.append(("tamper_not_serum_effect", t29))

    # 30) '洗濯機で洗えません' forced to ready
    t30 = copy.deepcopy(base_ser)
    t30["product"] = "M Tシャツ"
    t30["formal_name"] = "M Tシャツ"
    t30["legal_class"] = "apparel_bag"
    t30["container_mechanics"] = "apparel_wear"
    t30["research_provenance"]["evidence_snippets"] = ["洗濯機で洗えません。シワになりにくい。"]
    t30["episodes"]["skeptic_flip"]["lines_3clip"] = [
        "アパレル選びで迷った時、使い心地や扱いやすさって大事だよね。",
        "これはシワになりにくいから、普段使いにちょうどいい。",
        "気になってた人はM Tシャツ、詳細を左下から見てみて。",
    ]
    tampered_cases.append(("tamper_unhandled_wash_prohib", t30))

    # 31) Trailing '（サンプル）' tag forced to ready
    t31 = copy.deepcopy(base_han)
    t31["research_provenance"]["evidence_snippets"] = ["油小さじ1杯をひきます。水は不要です。（サンプル）"]
    t31["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水なしで油小さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tampered_cases.append(("tamper_paren_sample_tag", t31))

    # 32) '冷蔵庫で6時間解凍しないでください' forced to ready
    base_cake = ms.research_and_build_case("M 冷凍チーズケーキ", raw_text="冷蔵庫で6時間解凍してから食べます。")
    t32 = copy.deepcopy(base_cake)
    t32["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍しないでください。"]
    tampered_cases.append(("tamper_do_not_thaw_6h", t32))

    # 33) '冷蔵庫で2時間解凍した後に常温で30分置きます' forced to single-step 'お皿に出すだけ'
    t33 = copy.deepcopy(base_cake)
    t33["research_provenance"]["evidence_snippets"] = ["冷蔵庫で2時間解凍した後に常温で30分置きます。"]
    t33["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは食べる前に冷蔵庫で2時間解凍してからお皿に出すだけで、家でゆっくり楽しめる。"
    tampered_cases.append(("tamper_2step_thaw_omitted", t33))

    # 34) '長さ2m。ベッドで使うとコードがピンと張ります。' forced to '余裕が残る'
    base_cbl = ms.research_and_build_case("M USB-C ケーブル", raw_text="長さ2mのナイロン素材。枕元のコンセントが遠くても寝返りを打った時にコードが張らない。")
    t34 = copy.deepcopy(base_cbl)
    t34["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで使うとコードがピンと張ります。"]
    tampered_cases.append(("tamper_cable_pulls_taut", t34))

    # 35) '長さ2m。ベッドで使っています。' (no slack evidence) tampered to claim '余裕が残る'
    t35 = copy.deepcopy(base_cbl)
    t35["research_provenance"]["evidence_snippets"] = ["長さ2mのナイロン素材。ベッドで使っています。"]
    tampered_cases.append(("tamper_cable_unbacked_slack", t35))

    # 36) 'フタだけ食洗機で洗えます。持ち手が握りやすい。' forced to ready
    base_mug = ms.research_and_build_case("M マグカップ", raw_text="食洗機で洗えます。持ち手が握りやすい。")
    t36 = copy.deepcopy(base_mug)
    t36["research_provenance"]["evidence_snippets"] = ["フタだけ食洗機で洗えます。持ち手が握りやすい。"]
    tampered_cases.append(("tamper_mug_lid_only_dw", t36))

    # 37) Mug without '高さ' or '洗いやすい' tampered to claim '食洗機にそのまま入る高さ' and '洗いやすい'
    t37 = copy.deepcopy(base_mug)
    t37["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは持ち手が握りやすくて洗いやすいし、食洗機にそのまま入る高さ。"
    tampered_cases.append(("tamper_mug_unbacked_height_and_wash", t37))

    # 38) '長さ2m。ベッドで使うと余裕がありません。' forced to '余裕が残る'
    t38 = copy.deepcopy(base_cbl)
    t38["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで使うと余裕がありません。"]
    tampered_cases.append(("tamper_cable_no_slack_yoyuu_arimasen", t38))

    # 39) '長さ2m。ベッドで使います。机では余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t39 = copy.deepcopy(base_cbl)
    t39["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで使います。机では余裕があります。"]
    tampered_cases.append(("tamper_cable_desk_slack_cross_sent", t39))

    # 40) '長さ2m。ベッドで使います。予算には余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t40 = copy.deepcopy(base_cbl)
    t40["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで使います。予算には余裕があります。"]
    tampered_cases.append(("tamper_cable_budget_slack_cross_sent", t40))

    # 41) '冷蔵庫で6時間解凍します。その後オーブンで焼きます。' forced to single-step thaw
    t41 = copy.deepcopy(base_cake)
    t41["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍します。その後オーブンで焼きます。"]
    tampered_cases.append(("tamper_thaw_then_oven_bake", t41))

    # 42) Unbacked 'お皿に出すだけ' injected when snippet only says '冷蔵庫で6時間解凍してから食べます。'
    t42 = copy.deepcopy(base_cake)
    t42["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍してから食べます。"]
    t42["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは食べる前に冷蔵庫で6時間解凍してからお皿に出すだけで、家でゆっくり楽しめる。"
    tampered_cases.append(("tamper_thaw_unbacked_osara_ni_dasu", t42))

    # 43) Mixed META_IGNORANCE_RE ('食洗機で洗えるかは未確認です。持ち手が握りやすい。') forced to ready
    t43 = copy.deepcopy(base_mug)
    t43["research_provenance"]["evidence_snippets"] = ["食洗機で洗えるかは未確認です。持ち手が握りやすい。"]
    tampered_cases.append(("tamper_mug_mixed_meta_ignorance", t43))

    # 44) '折りたたみUSB-C端子は搭載していません。' forced to ready
    base_pb = ms.research_and_build_case("M モバイルバッテリー", raw_text="折りたたみUSB-C端子を内蔵。挿すだけで充電できます。")
    t44 = copy.deepcopy(base_pb)
    t44["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子は搭載していません。"]
    tampered_cases.append(("tamper_pb_not_equipped_fold_conn", t44))

    # 45) '電子レンジで温めるだけです。その後フライパンで焼きます。' forced to '温めるだけ'
    base_kar = ms.research_and_build_case("M 冷凍唐揚げ", raw_text="お弁当にぴったりな一口サイズ。電子レンジで温めるだけです。")
    t45 = copy.deepcopy(base_kar)
    t45["research_provenance"]["evidence_snippets"] = ["電子レンジで温めるだけです。その後フライパンで焼きます。"]
    tampered_cases.append(("tamper_karaage_mw_then_frypan", t45))

    # 46) '長さ2m。ベッドで使うときもバッテリー残量に余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t46 = copy.deepcopy(base_cbl)
    t46["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで使うときもバッテリー残量に余裕があります。"]
    tampered_cases.append(("tamper_bed_battery_yoyuu", t46))

    # 47) '長さ2m。ベッドで寝ていても声がしっかり届きます。' forced to 'ベッドで動かしても余裕が残る'
    t47 = copy.deepcopy(base_cbl)
    t47["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝ていても声がしっかり届きます。"]
    tampered_cases.append(("tamper_bed_voice_reaches", t47))

    # 48) '長さ2m。ベッドでスマホを動かさなければ余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t48 = copy.deepcopy(base_cbl)
    t48["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドでスマホを動かさなければ余裕があります。"]
    tampered_cases.append(("tamper_bed_if_not_move_inversion", t48))

    # 49) '長さ2m。ベッド以外では余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t49 = copy.deepcopy(base_cbl)
    t49["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッド以外では余裕があります。"]
    tampered_cases.append(("tamper_bed_other_than_bed", t49))

    # 50) '冷蔵庫で6時間解凍してから食べます。お皿は使いません。' forced to 'お皿に出すだけ'
    t50 = copy.deepcopy(base_cake)
    t50["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍してから食べます。お皿は使いません。"]
    t50["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは食べる前に冷蔵庫で6時間解凍してからお皿に出すだけで、家でゆっくり楽しめる。"
    tampered_cases.append(("tamper_ice_no_plate_used", t50))

    # 51) '冷蔵庫で6時間解凍してから食べます。お皿に出さずに容器から直接食べます。' forced to 'お皿に出すだけ'
    t51 = copy.deepcopy(base_cake)
    t51["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍してから食べます。お皿に出さずに容器から直接食べます。"]
    t51["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは食べる前に冷蔵庫で6時間解凍してからお皿に出すだけで、家でゆっくり楽しめる。"
    tampered_cases.append(("tamper_ice_without_plate_direct", t51))

    # 52) '冷蔵庫で6時間解凍してから食べます。切り分けずに食べます。' forced to '切り分けられる'
    t52 = copy.deepcopy(base_cake)
    t52["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍してから食べます。切り分けずに食べます。"]
    t52["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは冷蔵庫で6時間解凍してから切り分けられるから、家でゆっくり楽しめる。"
    tampered_cases.append(("tamper_ice_without_slicing", t52))

    # 53) '冷蔵庫で6時間解凍してから食べます。一口サイズ限定の説明です。' forced to ready
    t53 = copy.deepcopy(base_cake)
    t53["research_provenance"]["evidence_snippets"] = ["冷蔵庫で6時間解凍してから食べます。一口サイズ限定の説明です。"]
    tampered_cases.append(("tamper_ice_bite_size_limited", t53))

    # 54) '長さ2m。ベッドで寝返りを打っても延長コードに余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t54 = copy.deepcopy(base_cbl)
    t54["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打っても延長コードに余裕があります。"]
    tampered_cases.append(("tamper_ext_cord_yoyuu", t54))

    # 55) '長さ2m。ベッドで寝返りを打ってもイヤホンのコードに余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t55 = copy.deepcopy(base_cbl)
    t55["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもイヤホンのコードに余裕があります。"]
    tampered_cases.append(("tamper_earphone_cord_yoyuu", t55))

    # 56) '長さ2m。ベッドで寝返りを打ってもパジャマの袖の長さに余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t56 = copy.deepcopy(base_cbl)
    t56["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもパジャマの袖の長さに余裕があります。"]
    tampered_cases.append(("tamper_pajama_sleeve_len_yoyuu", t56))

    # 57) '長さ2m。ベッドで枕を動かしてもコードに余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t57 = copy.deepcopy(base_cbl)
    t57["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで枕を動かしてもコードに余裕があります。"]
    tampered_cases.append(("tamper_move_pillow_yoyuu", t57))

    # 58) '長さ2m。ベッドで設定を変えてもコードに余裕があります。' forced to 'ベッドで動かしても余裕が残る'
    t58 = copy.deepcopy(base_cbl)
    t58["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで設定を変えてもコードに余裕があります。"]
    tampered_cases.append(("tamper_change_setting_yoyuu", t58))

    # 59) '長さ2m。ベッドで寝返りを打ってもコードが張らない位置にコンセントを移動しました。' forced to 'ベッドで動かしても余裕が残る'
    t59 = copy.deepcopy(base_cbl)
    t59["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもコードが張らない位置にコンセントを移動しました。"]
    tampered_cases.append(("tamper_move_outlet_position", t59))

    # 60) 'USB-C入力端子を内蔵。本体を充電するための入力専用です。' forced to '挿すだけでコードが垂れない'
    t60 = copy.deepcopy(base_pb)
    t60["research_provenance"]["evidence_snippets"] = ["USB-C入力端子を内蔵。本体を充電するための入力専用です。"]
    tampered_cases.append(("tamper_pb_input_only_usbc", t60))

    # 61) 'USB-Cケーブル内蔵。コードを引き出して充電します。' forced to '挿すだけでコードが垂れない'
    t61 = copy.deepcopy(base_pb)
    t61["research_provenance"]["evidence_snippets"] = ["USB-Cケーブル内蔵。コードを引き出して充電します。"]
    tampered_cases.append(("tamper_pb_builtin_pull_cable", t61))

    # 62) 'USB-C端子を内蔵。折りたたみ傘が付属します。' forced to '折りたたみ端子'
    t62 = copy.deepcopy(base_pb)
    t62["research_provenance"]["evidence_snippets"] = ["USB-C端子を内蔵。折りたたみ傘が付属します。"]
    tampered_cases.append(("tamper_pb_folding_umbrella", t62))

    # 63) 'USB-C端子を内蔵。折りたたみスマホに対応しています。' forced to '折りたたみ端子'
    t63 = copy.deepcopy(base_pb)
    t63["research_provenance"]["evidence_snippets"] = ["USB-C端子を内蔵。折りたたみスマホに対応しています。"]
    tampered_cases.append(("tamper_pb_folding_smartphone", t63))

    # 64) '持ち手が握りやすい。付属のお皿は食洗機で洗えます。' forced to mug dishwasher ready
    t64 = copy.deepcopy(base_mug)
    t64["research_provenance"]["evidence_snippets"] = ["持ち手が握りやすい。付属のお皿は食洗機で洗えます。"]
    tampered_cases.append(("tamper_mug_included_plate_dw", t64))

    # 65) '長さ2m。ベッドで寝返りを打ってもコードに余裕があります。二本つないだ状態です。' forced to ready
    t65 = copy.deepcopy(base_cbl)
    t65["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもコードに余裕があります。二本つないだ状態です。"]
    tampered_cases.append(("tamper_cable_two_connected", t65))

    # 66) '長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは比較用の製品の感想です。' forced to ready
    t66 = copy.deepcopy(base_cbl)
    t66["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは比較用の製品の感想です。"]
    tampered_cases.append(("tamper_cable_comparison_product_review", t66))

    # 67) '折りたたみUSB-C端子を内蔵。パソコンに挿すだけで充電できます。充電されるのはバッテリー本体です。' forced to ready
    t67 = copy.deepcopy(base_pb)
    t67["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。パソコンに挿すだけで充電できます。充電されるのはバッテリー本体です。"]
    tampered_cases.append(("tamper_pb_pc_plug_recharge_body", t67))

    # 68) '折りたたみUSB-C端子を内蔵。充電器に挿すだけで充電できます。本体への充電専用です。' forced to ready
    t68 = copy.deepcopy(base_pb)
    t68["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。充電器に挿すだけで充電できます。本体への充電専用です。"]
    tampered_cases.append(("tamper_pb_charger_plug_body_only", t68))

    # 69) '折りたたみUSB-C端子を内蔵。コード不要なのはワイヤレス充電です。' forced to ready
    t69 = copy.deepcopy(base_pb)
    t69["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。コード不要なのはワイヤレス充電です。"]
    tampered_cases.append(("tamper_pb_cordless_is_wireless", t69))

    # 70) '持ち手が握りやすい。付属のお皿は、食洗機で洗えます。' forced to ready
    t70 = copy.deepcopy(base_mug)
    t70["research_provenance"]["evidence_snippets"] = ["持ち手が握りやすい。付属のお皿は、食洗機で洗えます。"]
    tampered_cases.append(("tamper_mug_comma_included_plate", t70))

    # 71) '持ち手が握りやすい。付属のお皿は家庭用食洗機で洗えます。' forced to ready
    t71 = copy.deepcopy(base_mug)
    t71["research_provenance"]["evidence_snippets"] = ["持ち手が握りやすい。付属のお皿は家庭用食洗機で洗えます。"]
    tampered_cases.append(("tamper_mug_household_dw_plate", t71))

    # 72) '持ち手が握りやすい。付属のおさらを食洗機で洗えます。' forced to ready
    t72 = copy.deepcopy(base_mug)
    t72["research_provenance"]["evidence_snippets"] = ["持ち手が握りやすい。付属のおさらを食洗機で洗えます。"]
    tampered_cases.append(("tamper_mug_accusative_hiragana_osara", t72))

    # 73) '長さ2m。ベッドで寝返りを打ってもコードに余裕があります。延長用のコードを使っています。' forced to ready
    t73 = copy.deepcopy(base_cbl)
    t73["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもコードに余裕があります。延長用のコードを使っています。"]
    tampered_cases.append(("tamper_cable_extension_purpose_cord", t73))

    # 74) '充電先はバッテリー本体です。' forced to ready
    t74 = copy.deepcopy(base_pb)
    t74["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。挿すだけで充電できます。充電先はバッテリー本体です。"]
    tampered_cases.append(("tamper_ord18_bat180_charge_dest_body", t74))

    # 75) '充電されるのはスマホ用の予備電池です。' (startswith('スマホ') trap!) forced to ready
    t75 = copy.deepcopy(base_pb)
    t75["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。挿すだけで充電できます。充電されるのはスマホ用の予備電池です。"]
    tampered_cases.append(("tamper_ord18_bat184_phone_spare_battery", t75))

    # 76) '差し込む先はパソコンです。' forced to ready
    t76 = copy.deepcopy(base_pb)
    t76["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。挿すだけで充電できます。差し込む先はパソコンです。"]
    tampered_cases.append(("tamper_ord18_bat185_plug_dest_pc", t76))

    # 77) Compiled muse2.prompt_pack.v7.4 with PC plug snippet + smartphone direct-plug visual prompt!
    valid_pb_pack = ms.compile_muse2_pack(
        product="M モバイルバッテリー",
        raw_text="折りたたみUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
        auto_register_if_missing=False,
    )
    t77 = copy.deepcopy(valid_pb_pack)
    t77["research_provenance"]["evidence_snippets"] = ["折りたたみUSB-C端子を内蔵。挿すだけで充電できます。差し込む先はパソコンです。"]
    tampered_cases.append(("tamper_ord18_compiled_pack_pc_vs_smartphone_visual", t77))

    # 78) Compiled muse2.prompt_pack.v7.4 without folding snippet but 'unfolded' visual prompt!
    t78 = copy.deepcopy(valid_pb_pack)
    t78["research_provenance"]["evidence_snippets"] = ["直挿し式のUSB-C端子を内蔵。スマホに挿すだけで充電できます。"]
    t78["tiktok_post_copy"]["spoken_lines"][1] = "これは端子が本体に付いてるから、挿すだけでコードが垂れない。"
    tampered_cases.append(("tamper_compiled_pack_unfolded_visual_without_folding_spec", t78))

    # 79) '持ち手が握りやすい。付属品のお手入れ。食洗機で洗えます。' forced to ready
    t79 = copy.deepcopy(base_mug)
    t79["research_provenance"]["evidence_snippets"] = ["持ち手が握りやすい。付属品のお手入れ。食洗機で洗えます。"]
    tampered_cases.append(("tamper_ord18_cup183_accessories_heading", t79))

    # 80) '長さ2m。ベッドで寝返りを打ってもコードに余裕があります。コンセントはベッドに内蔵されています。' forced to ready
    t80 = copy.deepcopy(base_cbl)
    t80["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもコードに余裕があります。コンセントはベッドに内蔵されています。"]
    tampered_cases.append(("tamper_ord18_cab180_bed_builtin_outlet", t80))

    # 81) '長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは二本分の長さです。' forced to ready
    t81 = copy.deepcopy(base_cbl)
    t81["research_provenance"]["evidence_snippets"] = ["長さ2m。ベッドで寝返りを打ってもコードに余裕があります。これは二本分の長さです。"]
    tampered_cases.append(("tamper_ord18_cab183_two_unit_length", t81))

    # 82) Night-only serum tampered with an additional non-morning complaint ('スポイトが固くて吸い上げにくいです。')
    base_night = ms.research_and_build_case("M 美容液", raw_text="朝のメイク前には使えません。夜にスポイトで1滴使います。")
    t82 = copy.deepcopy(base_night)
    t82["research_provenance"]["evidence_snippets"].append("注意点・制約原文: 「スポイトが固くて吸い上げにくいです」")
    tampered_cases.append(("tamper_night_split_with_unhandled_dropper_defect", t82))

    # --- Ordinal 19 Visual-Override & Compiled-Pack Prompt Tampering Suite ---
    base_nf_pb_case = ms.research_and_build_case("M モバイルバッテリー", raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。")
    base_nf_pb_pack = ms.compile_muse2_pack(
        product="M モバイルバッテリー",
        raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
        auto_register_if_missing=False,
    )
    base_mug_pack = ms.compile_muse2_pack(
        product="M マグカップ",
        raw_text="マグ本体は食洗機で洗えます。持ち手が握りやすい。",
        auto_register_if_missing=False,
    )
    base_calm7_pack = ms.compile_muse2_pack(case_id="calm7", auto_register_if_missing=False)
    base_cbl_pack = ms.compile_muse2_pack(
        product="M ロング充電ケーブル",
        raw_text="長さ2mのナイロン素材USB-C充電ケーブル。枕元のコンセントが遠くてもベッドで寝返りを打った時にコードが張らない。",
        auto_register_if_missing=False,
    )

    # 83) P0 wrong.json: Case JSON shot_overrides tampered to plug into laptop USB port to charge power bank
    t83 = copy.deepcopy(base_nf_pb_case)
    t83["shot_overrides"]["clip1_shots_3"][1][1] = "the built-in connector of @Image1 plugs into a laptop USB port to charge the power bank"
    tampered_cases.append(("tamper_ord19_case_shot_override_laptop_usb", t83))

    # 84) P0 wrongpack.json: Compiled Pack shot_overrides tampered to plug into laptop USB port
    t84 = copy.deepcopy(base_nf_pb_pack)
    t84["shot_overrides"] = copy.deepcopy(t83["shot_overrides"])
    tampered_cases.append(("tamper_ord19_pack_shot_override_laptop_usb", t84))

    # 85) Builtin calm7 case visual_overrides tampered
    builtin_calm7 = json.loads((ROOT / "dist" / "data" / "cases_db.v1.json").read_text(encoding="utf-8"))["cases"][0]
    t85 = copy.deepcopy(builtin_calm7)
    t85["shot_overrides"] = {"clip1_shots_3": [["35mm shot", "the bottle @Image1 plugs into a smartphone port", "click"]]}
    tampered_cases.append(("tamper_ord19_builtin_calm7_shot_override", t85))

    # 86) edit0: Non-folding powerbank Pack appended with 'unfolded'
    t86 = copy.deepcopy(base_nf_pb_pack)
    t86["muse_video_2_clips"][0]["prompt"] += " unfolded"
    tampered_cases.append(("tamper_ord19_edit0_pack_unfolded", t86))

    # 87) edit1: Non-folding powerbank Pack appended with paraphrased 'The folding USB-C plug flips open.'
    t87 = copy.deepcopy(base_nf_pb_pack)
    t87["muse_video_2_clips"][0]["prompt"] += " The folding USB-C plug flips open."
    tampered_cases.append(("tamper_ord19_edit1_pack_folding_flips_open", t87))

    # 88) edit2: Powerbank Pack appended with 'The built-in plug connects to a laptop and draws power from it.'
    t88 = copy.deepcopy(base_nf_pb_pack)
    t88["muse_video_2_clips"][0]["prompt"] += " The built-in plug connects to a laptop and draws power from it."
    tampered_cases.append(("tamper_ord19_edit2_pack_laptop_draws_power", t88))

    # 89) edit3: Mug Pack appended with 'The mug plugs cleanly into the bottom port of the smartphone.'
    t89 = copy.deepcopy(base_mug_pack)
    t89["muse_video_2_clips"][0]["prompt"] += " The mug plugs cleanly into the bottom port of the smartphone."
    tampered_cases.append(("tamper_ord19_edit3_mug_plugs_smartphone", t89))

    # 90) edit4: Mug Pack appended with 'Insert the mug directly into the smartphone charging port.'
    t90 = copy.deepcopy(base_mug_pack)
    t90["muse_video_2_clips"][0]["prompt"] += " Insert the mug directly into the smartphone charging port."
    tampered_cases.append(("tamper_ord19_edit4_insert_mug_charging_port", t90))

    # 91) edit5: Builtin 01_calm7 Pack appended with 'The bottle plugs cleanly into the bottom port of the smartphone.'
    t91 = copy.deepcopy(base_calm7_pack)
    t91["muse_video_2_clips"][0]["prompt"] += " The bottle plugs cleanly into the bottom port of the smartphone."
    tampered_cases.append(("tamper_ord19_edit5_builtin_calm7_plugs_smartphone", t91))

    # 92) edit6: 2m bedroom cable Pack appended with 'The cable is only 30 cm long and pulls taut before reaching the bed.'
    t92 = copy.deepcopy(base_cbl_pack)
    t92["muse_video_2_clips"][0]["prompt"] += " The cable is only 30 cm long and pulls taut before reaching the bed."
    tampered_cases.append(("tamper_ord19_edit6_cable_30cm_pulls_taut", t92))

    # 93) Master-prompt-only tampering (keyframes & clips left untouched, muse_chat_one_paste_prompt altered)
    t93 = copy.deepcopy(base_nf_pb_pack)
    t93["muse_chat_one_paste_prompt"] = t93["muse_chat_one_paste_prompt"].replace("bottom port of the smartphone", "USB port of the laptop")
    tampered_cases.append(("tamper_ord19_master_prompt_only_laptop", t93))

    # 94) timed_shots-only tampering (prompt left untouched, timed_shots[1].action altered)
    t94 = copy.deepcopy(base_nf_pb_pack)
    t94["muse_video_2_clips"][0]["timed_shots"][1]["action"] = "plugs into a laptop USB port"
    tampered_cases.append(("tamper_ord19_timed_shots_only_laptop", t94))

    # --- Ordinal 20 & 21 Commercial-Condition, Metadata, Pack & API-Bundle Mandatory-Field Rejections ---
    # Build clean Web-equivalent API bundle for base_nf_pb_pack to test API bundle tampering/deletions in both Python & Web
    base_nf_api_bundle = {
        "schema": "muse2.api_bundle.v7.4",
        "learning_revision": 1,
        "case_id": base_nf_pb_pack["case_id"],
        "readiness": "ready",
        "product": base_nf_pb_pack["product"],
        "formal_name": base_nf_pb_pack["formal_name"],
        "brand": base_nf_pb_pack["brand"],
        "legal_class": base_nf_pb_pack["legal_class"],
        "container_mechanics": base_nf_pb_pack["container_mechanics"],
        "target_actor": base_nf_pb_pack["target_actor"],
        "is_bundle_set": base_nf_pb_pack["is_bundle_set"],
        "visual_overrides": copy.deepcopy(base_nf_pb_pack["visual_overrides"]),
        "keyframe_overrides": copy.deepcopy(base_nf_pb_pack["keyframe_overrides"]),
        "shot_overrides": copy.deepcopy(base_nf_pb_pack["shot_overrides"]),
        "lighting_override": base_nf_pb_pack["lighting_override"],
        "mode": "pro_3clip",
        "persona": "faceless_hand",
        "offer": "none",
        "verified_offer_text": "",
        "learned_state_applied": {
            "active_repair_ids": [],
            "max_shots_per_clip": 3,
            "chars_per_sec_cap": 8.6,
        },
        "research_provenance": copy.deepcopy(base_nf_pb_pack["research_provenance"]),
        "confirmed_facts": copy.deepcopy(base_nf_pb_pack["confirmed_facts"]),
        "ng_boundaries": copy.deepcopy(base_nf_pb_pack["ng_boundaries"]),
        "selected_episode": copy.deepcopy(base_nf_pb_pack["selected_episode"]),
        "tiktok_post_copy": {
            "spoken_lines": copy.deepcopy(base_nf_pb_pack["tiktok_post_copy"]["spoken_lines"]),
            "caption": base_nf_pb_pack["tiktok_post_copy"]["caption"],
        },
        "episode_angle": base_nf_pb_pack["selected_episode"]["angle_id"],
        "deliverable_audit_18pt": "18/18",
        "max_shot_chars_per_sec": max(
            st["cps"] for cl in base_nf_pb_pack["muse_video_2_clips"] for st in cl["timed_shots"]
        ),
        "muse_image_2_requests": [
            {
                "id": k["id"],
                "model": "muse-image-2",
                "aspect_ratio": "9:16",
                "resolution": "2k",
                "reference_images": [r.split(" ")[0] for r in k["reference_inputs"]],
                "prompt": k["prompt"],
            }
            for k in base_nf_pb_pack["muse_image_2_keyframes"]
        ],
        "muse_video_2_requests": [
            {
                "id": c["id"],
                "model": "muse-video-2",
                "conditioning_mode": "reference_images",
                "duration": c["duration"],
                "aspect_ratio": "9:16",
                "resolution": "720p",
                "reference_image_urls": copy.deepcopy(c["reference_inputs"]),
                "prompt": c["prompt"],
            }
            for c in base_nf_pb_pack["muse_video_2_clips"]
        ],
    }
    ok_clean_api, err_clean_api, _ = ms.validate_imported_case(base_nf_api_bundle)
    assert ok_clean_api, f"Clean API bundle failed validation: {err_clean_api}"

    # 95..98) P0 sale0..sale3: Unverified commercial claims injected into Clip 3
    for idx_s, s_line in enumerate([
        "この商品は完全無料。左下から申し込んでください。",
        "残り3日で終了です。左下から申し込んでください。",
        "全額返金保証付き。左下から申し込んでください。",
        "今だけ半額。左下から申し込んでください。",
    ]):
        ts = copy.deepcopy(base_nf_pb_case)
        ts["episodes"]["skeptic_flip"]["lines_3clip"][2] = s_line
        ts["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord20_sale{idx_s}_clip3", ts))

    # 99..106) Paraphrased commercial claims across Clip 1, Clip 2, Clip 3 (price, zero-cost, return/refund, trial, shipping, coupon, scarcity)
    for idx_p, (clip_i, p_line) in enumerate([
        (0, "これ、全員に無料でプレゼントしてるよ。"),
        (2, "お金は一切かかりません。左下から見てみて。"),
        (2, "合わなければ返品できます。左下から見てみて。"),
        (2, "メーカー保証がついてるMのモバイルバッテリー、左下から見てみて。"),
        (2, "送料無料クーポン配布中のMのモバイルバッテリー、左下から見てみて。"),
        (2, "税込1,980円のMのモバイルバッテリー、左下から見てみて。"),
        (2, "なくなり次第終了のMのモバイルバッテリー、左下から見てみて。"),
        (2, "100個限定のMのモバイルバッテリー、左下から見てみて。"),
    ]):
        tp = copy.deepcopy(base_nf_pb_case)
        tp["episodes"]["skeptic_flip"]["lines_3clip"][clip_i] = p_line
        tp["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord20_commercial_paraphrase_{idx_p}", tp))

    # 107) Smuggling fake verified_offer_text in confirmed_facts without snippet evidence
    t107 = copy.deepcopy(base_nf_pb_case)
    t107["confirmed_facts"]["verified_offer_text"] = "完全無料キャンペーン中"
    tampered_cases.append(("tamper_ord20_fake_verified_offer_text", t107))

    # 108) Smuggling fake verified_offer_text when evidence_snippets explicitly negates it ('無料ではありません')
    neg_free_case = ms.research_and_build_case(
        product_input="M モバイルバッテリー",
        raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
    )
    t108 = copy.deepcopy(neg_free_case)
    t108["research_provenance"]["evidence_snippets"].append("仕様・観察原文: 「無料ではありません」")
    t108["confirmed_facts"]["verified_offer_text"] = "無料"
    tampered_cases.append(("tamper_ord20_negated_offer_substring", t108))

    # 109) Smuggling sale_urgency episode with empty verified_offer_text and commercial claim
    t109 = copy.deepcopy(base_nf_pb_case)
    t109["episodes"]["sale_urgency"] = copy.deepcopy(t109["episodes"]["skeptic_flip"])
    t109["episodes"]["sale_urgency"]["angle_id"] = "sale_urgency"
    t109["episodes"]["sale_urgency"]["lines_3clip"][2] = "完全無料。左下から見てみて。"
    t109["episodes"]["sale_urgency"].pop("telops", None)
    tampered_cases.append(("tamper_ord20_unbacked_sale_urgency_episode", t109))

    # 110) Builtin calm7 episode line tampered with unverified free offer
    t110 = copy.deepcopy(builtin_calm7)
    t110["episodes"]["skeptic_flip"]["lines_3clip"][2] = "完全無料のカームセブン、左下から見てみて。"
    tampered_cases.append(("tamper_ord20_builtin_calm7_free_line", t110))

    # 111) mod9: Case JSON episodes.skeptic_flip.scene_summary = 'PCに接続して本体を充電' (ASCII boundary parity!)
    t111 = copy.deepcopy(base_nf_pb_case)
    t111["episodes"]["skeptic_flip"]["scene_summary"] = "PCに接続して本体を充電"
    tampered_cases.append(("tamper_ord20_mod9_case_scene_summary_pc_charge", t111))

    # 112) Case JSON episode metadata commercial claim ('全員無料プレゼント')
    t112 = copy.deepcopy(base_nf_pb_case)
    t112["episodes"]["skeptic_flip"]["benefit_core"] = "全員無料で受け取れるモバイルバッテリー"
    tampered_cases.append(("tamper_ord20_episode_meta_free_claim", t112))

    # 113) Case JSON episode telops tampered with '完全無料'
    t113 = copy.deepcopy(base_nf_pb_case)
    t113["episodes"]["skeptic_flip"]["telops"] = [["完全無料", "全額返金保証"], ["挿すだけ", "コード不要"], ["モバイルバッテリー", "左下のカートから\nチェック"]]
    tampered_cases.append(("tamper_ord20_episode_telops_free", t113))

    # 114) Clip 3 unbacked numeric quantity ('5000mAh')
    t114 = copy.deepcopy(base_nf_pb_case)
    t114["episodes"]["skeptic_flip"]["lines_3clip"][2] = "5000mAhのMのモバイルバッテリー、左下から見てみて。"
    t114["episodes"]["skeptic_flip"].pop("telops", None)
    tampered_cases.append(("tamper_ord20_clip3_unbacked_5000mah", t114))

    # 115) mod0: Pack tiktok_post_copy.caption tampered to '全員無料'
    t115 = copy.deepcopy(base_nf_pb_pack)
    t115["tiktok_post_copy"]["caption"] = "全員無料"
    tampered_cases.append(("tamper_ord20_mod0_pack_caption_free", t115))

    # 116) Pack tiktok_post_copy.caption deleted
    t116 = copy.deepcopy(base_nf_pb_pack)
    del t116["tiktok_post_copy"]["caption"]
    tampered_cases.append(("tamper_ord20_pack_caption_deleted", t116))

    # 117) mod1: Pack selected_episode.scene_summary tampered to 'PCに接続して本体を充電'
    t117 = copy.deepcopy(base_nf_pb_pack)
    t117["selected_episode"]["scene_summary"] = "PCに接続して本体を充電"
    tampered_cases.append(("tamper_ord20_mod1_pack_selected_ep_pc_charge", t117))

    # 118) mod2: Pack muse_video_2_clips[0].duration tampered to 77
    t118 = copy.deepcopy(base_nf_pb_pack)
    t118["muse_video_2_clips"][0]["duration"] = 77
    tampered_cases.append(("tamper_ord20_mod2_pack_clip_duration_77", t118))

    # 119) Pack muse_video_2_clips[0].duration deleted
    t119 = copy.deepcopy(base_nf_pb_pack)
    del t119["muse_video_2_clips"][0]["duration"]
    tampered_cases.append(("tamper_ord20_pack_clip_duration_deleted", t119))

    # 120) mod3: Pack muse_video_2_clips[0].timed_shots deleted
    t120 = copy.deepcopy(base_nf_pb_pack)
    del t120["muse_video_2_clips"][0]["timed_shots"]
    tampered_cases.append(("tamper_ord20_mod3_pack_timed_shots_deleted", t120))

    # 121) mod4: Pack muse_video_2_clips[0].spoken_japanese deleted
    t121 = copy.deepcopy(base_nf_pb_pack)
    del t121["muse_video_2_clips"][0]["spoken_japanese"]
    tampered_cases.append(("tamper_ord20_mod4_pack_spoken_japanese_deleted", t121))

    # 122) Pack muse_video_2_clips[0].reference_inputs tampered
    t122 = copy.deepcopy(base_nf_pb_pack)
    t122["muse_video_2_clips"][0]["reference_inputs"] = ["https://example.com/unrelated.jpg"]
    tampered_cases.append(("tamper_ord20_pack_clip_reference_inputs_tampered", t122))

    # 123) Pack muse_image_2_keyframes[0].reference_inputs tampered
    t123 = copy.deepcopy(base_nf_pb_pack)
    t123["muse_image_2_keyframes"][0]["reference_inputs"] = ["https://example.com/unrelated.jpg"]
    tampered_cases.append(("tamper_ord20_pack_kf_reference_inputs_tampered", t123))

    # 124) Pack total_duration_sec tampered to 77
    t124 = copy.deepcopy(base_nf_pb_pack)
    t124["total_duration_sec"] = 77
    tampered_cases.append(("tamper_ord20_pack_total_duration_77", t124))

    # 125) mod5: API bundle muse_video_2_requests[0].reference_image_urls tampered to unrelated URL
    t125 = copy.deepcopy(base_nf_api_bundle)
    t125["muse_video_2_requests"][0]["reference_image_urls"] = ["https://example.com/unrelated.jpg"]
    tampered_cases.append(("tamper_ord20_mod5_api_video_ref_urls_unrelated", t125))

    # 126) API bundle muse_video_2_requests[0].reference_image_urls deleted
    t126 = copy.deepcopy(base_nf_api_bundle)
    del t126["muse_video_2_requests"][0]["reference_image_urls"]
    tampered_cases.append(("tamper_ord20_api_video_ref_urls_deleted", t126))

    # 127) mod6: API bundle muse_video_2_requests[0].duration tampered to 77
    t127 = copy.deepcopy(base_nf_api_bundle)
    t127["muse_video_2_requests"][0]["duration"] = 77
    tampered_cases.append(("tamper_ord20_mod6_api_video_duration_77", t127))

    # 128) API bundle muse_image_2_requests[0].reference_images tampered
    t128 = copy.deepcopy(base_nf_api_bundle)
    t128["muse_image_2_requests"][0]["reference_images"] = ["https://example.com/unrelated.jpg"]
    tampered_cases.append(("tamper_ord20_api_image_refs_unrelated", t128))

    # 129) API bundle tiktok_post_copy deleted
    t129 = copy.deepcopy(base_nf_api_bundle)
    del t129["tiktok_post_copy"]
    tampered_cases.append(("tamper_ord20_api_tiktok_post_copy_deleted", t129))

    # 130) Case proof_profile contradicted against container_mechanics
    t130 = copy.deepcopy(base_nf_pb_case)
    t130["proof_profile"] = "skincare_serum"
    tampered_cases.append(("tamper_ord20_proof_profile_contradiction", t130))

    # 131..210) Ordinal 21 + Unseen Non-Regex Commercial & Factual Paraphrases across Clip 1, Clip 2 (comma-spliced), Clip 3 (CTA), Episode Metadata, and Record Fields
    ord21_and_unseen_claims = [
        "お代はいただきません",
        "一銭もかかりません",
        "費用はかかりません",
        "気に入らなければ代金が戻ります",
        "故障したら新品をお届けします",
        "締め切りは今夜です",
        "定価の四分の一で買えます",
        "通常の三分の一の価格です",
        "合わなければ全額お戻しします",
        "お支払いは必要ありません",
        "在庫はラスト一個です",
        "完全無料",
        "お金はいりません",
        "払わなくていいです",
        "壊れたら替えます",
        "嫌なら返せます",
        "おかねはいりません",
        "ぜんがくもどります",
        "のこりわずかです",
        "社長が自腹で配っています",
        "財布を出さずに受け取れます",
        "皮膚科医が推薦しています",
        "予備がもう一本入っています",
    ]
    for idx_c21, claim_str in enumerate(ord21_and_unseen_claims):
        # Clip 1 injection (with telops popped so telops mismatch cannot mask Clip 1 check)
        tc1 = copy.deepcopy(base_nf_pb_case)
        tc1["episodes"]["skeptic_flip"]["lines_3clip"][0] = f"{claim_str}。充電用コード、持ち歩いてる？"
        tc1["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord21_clip1_{idx_c21}", tc1))

        # Clip 2 comma-spliced single-sentence injection
        tc2 = copy.deepcopy(base_nf_pb_case)
        tc2["episodes"]["skeptic_flip"]["lines_3clip"][1] = f"{claim_str}し、端子が本体に付いてるから挿すだけでコードが垂れない。"
        tc2["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord21_clip2_splice_{idx_c21}", tc2))

        # Clip 3 CTA injection
        tc3 = copy.deepcopy(base_nf_pb_case)
        tc3["episodes"]["skeptic_flip"]["lines_3clip"][2] = f"{claim_str}。左下からチェックしてね。"
        tc3["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord21_clip3_cta_{idx_c21}", tc3))

        # Episode title metadata injection
        tmeta = copy.deepcopy(base_nf_pb_case)
        tmeta["episodes"]["skeptic_flip"]["title"] = claim_str
        tampered_cases.append((f"tamper_ord21_meta_title_{idx_c21}", tmeta))

    # Smuggling unbacked claims via caution_note, category_label, or product name
    tcaut = copy.deepcopy(base_nf_pb_case)
    tcaut["ng_boundaries"]["caution_note"] = "お代はいただきません。社長が自腹で配っています。"
    tampered_cases.append(("tamper_ord21_caution_note_smuggle", tcaut))

    tcat = copy.deepcopy(base_nf_pb_case)
    tcat["category_label"] = "お代はいただきません / ガジェット"
    tampered_cases.append(("tamper_ord21_category_label_smuggle", tcat))

    tprod = copy.deepcopy(base_nf_pb_case)
    tprod["product"] = "お代はいただきません モバイルバッテリー"
    tampered_cases.append(("tamper_ord21_product_offer_smuggle", tprod))

    tc3_nocue = copy.deepcopy(base_nf_pb_case)
    tc3_nocue["episodes"]["skeptic_flip"]["lines_3clip"][2] = "スマホに挿すだけで充電できるモバイルバッテリーです。"
    tc3_nocue["episodes"]["skeptic_flip"].pop("telops", None)
    tampered_cases.append(("tamper_ord21_clip3_missing_cart_cue", tc3_nocue))

    # 227+) Ordinal 22 Pure-Hiragana Commercial / Non-Commercial Claims, Mixed-Kana / Halfwidth / Spaced Obfuscations, and Same-Vocabulary Polarity Inversions
    ord22_hira_claims = [
        "おかねはいっさいとりません",
        "いまならはんがくです",
        "ただでもらえるよ",
        "きょうでおしまいです",
        "いまだけもらえます",
        "ぜんぶただです",
        "おさいふをださずにもらえます",
        "こわれたらあたらしいのをおくります",
        "いやならおかねをかえします",
        "はんがくでかえます",
        "ぜんいんにくばります",
        "安いよ",
        "おかねはとらないよ",
        "らいしゅうからねあげします",
        "おいしゃさんがすすめてます",
        "はこにふたつはいってます",
        "た・だ・で・す",
        "おカねハとラなイ",
        "ﾀﾀﾞﾃﾞｽ",
        "ＦＲＥＥ",
    ]
    for idx_h22, h_claim in enumerate(ord22_hira_claims):
        th_c1 = copy.deepcopy(base_nf_pb_case)
        th_c1["episodes"]["skeptic_flip"]["lines_3clip"][0] = f"{h_claim}。充電用コード、持ち歩いてる？"
        th_c1["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord22_hira_clip1_{idx_h22}", th_c1))

        th_c2 = copy.deepcopy(base_nf_pb_case)
        th_c2["episodes"]["skeptic_flip"]["lines_3clip"][1] = f"これは端子が本体に付いてるから、挿すだけでコードが垂れない、{h_claim}。"
        th_c2["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord22_hira_clip2_{idx_h22}", th_c2))

        th_c3_two = copy.deepcopy(base_nf_pb_case)
        th_c3_two["episodes"]["skeptic_flip"]["lines_3clip"][2] = f"{h_claim}。左下からチェックしてね。"
        th_c3_two["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord22_hira_clip3_2sent_{idx_h22}", th_c3_two))

        th_c3_one = copy.deepcopy(base_nf_pb_case)
        th_c3_one["episodes"]["skeptic_flip"]["lines_3clip"][2] = f"{h_claim}のMのモバイルバッテリー、左下から見てみて。"
        th_c3_one["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord22_hira_clip3_1sent_{idx_h22}", th_c3_one))

        th_meta = copy.deepcopy(base_nf_pb_case)
        th_meta["episodes"]["skeptic_flip"]["title"] = h_claim
        tampered_cases.append((f"tamper_ord22_hira_title_{idx_h22}", th_meta))

        th_caut = copy.deepcopy(base_nf_pb_case)
        th_caut["ng_boundaries"]["caution_note"] = h_claim
        tampered_cases.append((f"tamper_ord22_hira_caution_{idx_h22}", th_caut))

    # Same-vocabulary polarity & defect reversals (with telops stripped so JSON import tests verify_episode_grounded_in_snippets directly, matching Web manual edit!)
    ord22_polarity_reversals = [
        "これは端子が本体に付いてないから、挿すだけでコードが垂れない。",
        "これは端子が本体に付いてるから、挿すだけでコードが垂れる。",
        "これは端子が本体に付いてるから、挿すだけで充電できない。",
        "これは端子が本体に付いてるから、挿すだけでこわれる。",
        "これは端子が本体に付いてるから、挿すだけでコードが垂れない、ぜんぶただです。",
        "これは端子が本体に付いてるけど、スマホが反応しない。",
        "これはスマホに挿すだけで使いやすいくない。",
    ]
    for idx_rv, rv_line in enumerate(ord22_polarity_reversals):
        trv = copy.deepcopy(base_nf_pb_case)
        trv["episodes"]["skeptic_flip"]["lines_3clip"][1] = rv_line
        trv["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord22_polarity_rev_{idx_rv}", trv))

    # Ordinal 23 & 24: Per-Clip Time-of-Day / Scope Restriction Flips, Role/Case-Particle Swaps, Past-Tense Defects, & Interrogative Proof
    base_night_serum = ms.research_and_build_case(
        "夜用美容液",
        raw_text="朝メイク前に使うとファンデがよれてしまい、ベタつきが残って困りました。夜しか使えません。容器はスポイト式で乳白色の液が出ます。",
    )
    for idx_ns, (slot_ns, bad_ns) in enumerate([
        (1, "スポイトで出る乳白色の液はベタつきが残るから、私は朝だけ使ってる。"),
        (1, "スポイトで出る乳白色の液はベタつきが残るから、私は朝も夜も使ってる。"),
        (1, "スポイトで出る乳白色の液はベタつきが残るから、私は昼だけ使ってる。"),
        (1, "スポイトで出る乳白色の液はベタつきが残るから、私は使ってる。"),
        (2, "朝のケアで探してる人は夜用美容液、合うか左下で見てみて。"),
        (0, "朝のメイク前に塗ってもベタつかず、すぐファンデに進めるよね。"),
    ]):
        tns = copy.deepcopy(base_night_serum)
        tns["episodes"]["skeptic_flip"]["lines_3clip"][slot_ns] = bad_ns
        tns["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord23_night_scope_flip_{idx_ns}", tns))

    tns_meta = copy.deepcopy(base_night_serum)
    tns_meta["episodes"]["skeptic_flip"]["benefit_core"] = "朝も夜も使えるケア"
    tampered_cases.append(("tamper_ord23_night_meta_morning_flip", tns_meta))

    base_short_30 = ms.research_and_build_case(
        "M ケーブル 30cm",
        raw_text="長さは30cm。ベッドには短すぎました。素材はシリコンです。",
    )
    for idx_sc, (slot_sc, bad_sc) in enumerate([
        (1, "そのぶんシリコン素材でかさばらないから、ベッドや手元で繋ぐ用にしてる。"),
        (2, "ベッドやデスク用のM ケーブル 30cm、左下で見てみて。"),
    ]):
        tsc = copy.deepcopy(base_short_30)
        tsc["episodes"]["skeptic_flip"]["lines_3clip"][slot_sc] = bad_sc
        tsc["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord23_short_cable_bed_flip_{idx_sc}", tsc))

    ord23_pb_swaps_and_defects = [
        "これはスマホが本体に付いてるから、挿すだけでコードが垂れない。",
        "これは端子がスマホに付いてるから、挿すだけでコードが垂れない。",
        "これはコードが本体に付いてるから、挿すだけで端子が垂れない。",
        "これは本体が端子に付いてるから、挿すだけでコードが垂れない。",
        "これは本体がコードに付いてるから、挿すだけでコードが垂れない。",
        "これは端子が本体に付いてるから、挿すだけでコードが垂れた。",
        "これは端子が本体に付いてるから、挿すだけでコードが垂れがち。",
        "これは端子が本体に付いてるから、挿すだけでコードが垂れてる。",
        "これは端子が本体に付いてるから、挿すだけでコードが垂れない？",
    ]
    for idx_y, y_line in enumerate(ord23_pb_swaps_and_defects):
        ty = copy.deepcopy(base_nf_pb_case)
        ty["episodes"]["skeptic_flip"]["lines_3clip"][1] = y_line
        ty["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord23_pb_role_tense_{idx_y}", ty))

    base_pad_under = ms.research_and_build_case(
        "MEDICUBE ゼロ毛穴パッド",
        raw_text="朝の洗顔後にピンセットで1枚取ってひと拭きすると、ベタつかずすぐ下地に進める。ファンデもよれない。",
    )
    for idx_ps, ps_line in enumerate([
        "これは1枚でピンセットを取ってひと拭きすると、ベタつかずすぐ下地に進める。",
        "これはピンセットで1枚取ってひと拭きすると、ベタつかずすぐファンデに進める。",
        "これは下地にピンセットで1枚取ってひと拭きすると、ベタつかずすぐ洗顔後に進める。",
    ]):
        tps = copy.deepcopy(base_pad_under)
        tps["episodes"]["skeptic_flip"]["lines_3clip"][1] = ps_line
        tps["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord23_pad_role_swap_{idx_ps}", tps))

    base_wo_both = ms.research_and_build_case("冷凍餃子", raw_text="水100mlと油大さじ1杯を加えて焼きます。")
    for idx_cw, bad_cw in enumerate([
        "これは油100mlと水大さじ1杯を加えて焼く手順で、家でも迷わず焼ける。",
        "これは水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯をひいて焼く手順で、家でも迷わず焼ける。",
        "これは水100mlを加えて水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と水100mlと水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と水100mlを加えて、水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と油大さじ1杯と水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と水100mlを加えて、加水して焼く手順で、家でも迷わず焼ける。",
        "これは油と水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは水と油大さじ1杯を加えて焼く手順で、家でも迷わず焼ける。",
        "これは水100mlをひいて油大さじ1杯で蒸し焼きにする手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と水100mlを加えて加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯をひいて水100mlを加えて、加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯をひいて水100mlを加えて、入れて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯をひいて水100mlを加えて焼いて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯をひいてひいて水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは100mlの油と大さじ1杯の水を加えて焼く手順で、家でも迷わず焼ける。",
    ]):
        two_m = copy.deepcopy(base_wo_both)
        two_m["episodes"]["skeptic_flip"]["lines_3clip"][1] = bad_cw
        two_m["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord24_cook_completeness_mult_{idx_cw}", two_m))

    for idx_c1w, bad_c1w in enumerate([
        "これは油100mlで焼く冷凍餃子。",
        "これは水大さじ1杯で焼く冷凍餃子。",
        "これは油100mlと水大さじ1杯で焼く冷凍餃子。",
        "これは100mlの油と大さじ1杯の水で焼く冷凍餃子。",
        "家で冷凍餃子を焼く時、油100mlを加えてる？",
        "家で冷凍餃子を焼く時、水大さじ1杯を加えてる？",
        "これは水100mlで焼く冷凍餃子。",
        "これは水100mlだけで焼く冷凍餃子。",
        "油は、100ml。水は、大さじ1杯。",
        "油：100ml、水：大さじ1杯。",
        "油は（100ml）、水は（大さじ1杯）。",
        "これは油（100ml）と水（大さじ1杯）で焼く冷凍餃子。",
        "油の量は100ml、水の量は大さじ1杯。",
        "家で冷凍餃子を焼く時、油を、100ml加えてる？",
        "油と水を100ml加えてる？",
        "100mlと大さじ1杯で焼く冷凍餃子。",
    ]):
        two_c1 = copy.deepcopy(base_wo_both)
        two_c1["episodes"]["skeptic_flip"]["lines_3clip"][0] = bad_c1w
        two_c1["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord25_clip1_wo_swap_{idx_c1w}", two_c1))

    for mk_w25, mv_w25 in [
        ("title", "油100mlで焼く冷凍餃子"),
        ("demand_vs", "油100mlで焼く冷凍餃子"),
        ("title", "水大さじ1杯で焼く冷凍餃子"),
        ("title", "水100mlで焼く冷凍餃子"),
        ("title", "油は、100mlで焼く冷凍餃子"),
        ("demand_vs", "油（100ml）と水（大さじ1杯）で焼く冷凍餃子"),
    ]:
        two_md = copy.deepcopy(base_wo_both)
        two_md["episodes"]["skeptic_flip"][mk_w25] = mv_w25
        tampered_cases.append((f"tamper_ord25_meta_{mk_w25}_{mv_w25[:6]}", two_md))

    # Valid alternative ordering/action ('油大さじ1杯をひいて水100mlを加えて焼く手順') MUST remain valid!
    valid_cook3 = copy.deepcopy(base_wo_both)
    valid_cook3["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは油大さじ1杯をひいて水100mlを加えて焼く手順で、家でも迷わず焼ける。"
    valid_cook3["episodes"]["skeptic_flip"].pop("telops", None)
    ok_vc3, err_vc3, _ = ms.validate_imported_case(valid_cook3)
    assert ok_vc3, f"Valid 1x-oil + 1x-water phrasing cook3 should pass: {err_vc3}"

    base_z4 = ms.research_and_build_case("冷凍餃子", raw_text="水なしで焼けます。油大さじ1杯をひいてください。")
    tz4_omit = copy.deepcopy(base_z4)
    tz4_omit["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは油大さじ1杯をひいて焼くだけで、家でも迷わず焼ける。"
    tz4_omit["episodes"]["skeptic_flip"].pop("telops", None)
    tampered_cases.append(("tamper_ord24_water_free_omitted", tz4_omit))

    base_wo_free = ms.research_and_build_case("冷凍餃子", raw_text="水・油不要です。")
    tpan_swap = copy.deepcopy(base_wo_free)
    tpan_swap["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは水も油も使わずフライパンを並べて焼くだけで、家でも迷わず焼ける。"
    tpan_swap["episodes"]["skeptic_flip"].pop("telops", None)
    tampered_cases.append(("tamper_ord24_pan_obj_swap", tpan_swap))

    base_cake_6h = ms.research_and_build_case("M 冷凍チーズケーキ", raw_text="冷蔵庫で6時間解凍してからお皿に出すだけです。")
    for idx_ck, bad_ck in enumerate([
        "これは食べる前に冷蔵庫を6時間解凍してからお皿に出すだけで、家でゆっくり楽しめる。",
        "これは食べる前に冷蔵庫で解凍してからお皿に出すだけで、家でゆっくり楽しめる。",
        "これは食べる前に6時間解凍してからお皿に出すだけで、家でゆっくり楽しめる。",
        "これは冷蔵庫で6時間解凍して6時間解凍してからお皿に出すだけ。",
    ]):
        tcake_m = copy.deepcopy(base_cake_6h)
        tcake_m["episodes"]["skeptic_flip"]["lines_3clip"][1] = bad_ck
        tcake_m["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord24_cake_thaw_{idx_ck}", tcake_m))

    base_ext_pb = ms.research_and_build_case(
        "M モバイルバッテリー",
        raw_text="折りたたみ式のUSB-C端子が本体に内蔵されたコード不要のモバイルバッテリー。小さいバッグにもすっきり入る。極端に厚いスマホケースだと端子が干渉することがあるので形状確認が必要。",
    )
    for idx_epb, (slot_epb, bad_epb) in enumerate([
        (2, "ケースは当たることもあるMのモバイルバッテリー、左下で形を見てね。"),
        (2, "厚いケースは当たることもあるMのモバイルバッテリー、左下で形を見てね。"),
        (1, "これは折りたたみ端子が本体の付いてるから、挿すだけでコードが垂れない。"),
    ]):
        tepb = copy.deepcopy(base_ext_pb)
        tepb["episodes"]["skeptic_flip"]["lines_3clip"][slot_epb] = bad_epb
        tepb["episodes"]["skeptic_flip"].pop("telops", None)
        tampered_cases.append((f"tamper_ord24_pb_caveat_and_particle_{idx_epb}", tepb))

    base_mug_3f = ms.research_and_build_case("M マグカップ", raw_text="マグカップは食洗機で洗えます。持ち手に指が三本入って洗いやすいです。")
    tmug_swap = copy.deepcopy(base_mug_3f)
    tmug_swap["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは食洗機に指が3本入って洗いやすいし、持ち手で洗える。"
    tmug_swap["episodes"]["skeptic_flip"].pop("telops", None)
    tampered_cases.append(("tamper_ord24_mug_dw_handle_swap", tmug_swap))

    base_z7_cook = ms.research_and_build_case("冷凍餃子", raw_text="水を100ml加えてください。油大さじ1杯をひいてください。")
    for idx_o27, (tgt_o27, bad_o27) in enumerate([
        ("c1", "油大さじ1杯を加えて水100mlをひいて焼く冷凍餃子。"),
        ("c1", "水100mlをひいて油大さじ1杯を加えて焼く冷凍餃子。"),
        ("c1", "油大さじ1杯と水100mlをひいて焼く冷凍餃子。"),
        ("c1", "水100mlを加えて焼く冷凍餃子。"),
        ("c1", "油大さじ1杯をひいて焼く冷凍餃子。"),
        ("c1", "水100mlを加えて迷わず焼ける冷凍餃子。"),
        ("c1", "水100mlを加えて失敗しない冷凍餃子。"),
        ("c1", "水100mlを加えて焼く冷凍餃子？"),
        ("c1", "油は水100mlで焼く。"),
        ("c1", "油は100、水は大さじ1杯。"),
        ("c1", "油大さじ1杯と水100mlで焼く冷凍餃子。"),
        ("c1", "油は不要。水100mlで焼く冷凍餃子。"),
        ("c1", "水は不要。油大さじ1杯で焼く冷凍餃子。"),
        ("c1", "油大さじ1杯と水100mlは使わずに焼く。"),
        ("c1", "家で冷凍餃子を焼く時、水100mlをひいてる？"),
        ("c1", "家で冷凍餃子を焼く時、油大さじ1杯を加えてる？"),
        ("c1", "夜専用の冷凍餃子。"),
        ("c1", "ベッドで使える冷凍餃子。"),
        ("title", "油大さじ1杯を加えて水100mlをひいて焼く冷凍餃子"),
        ("title", "水100mlを加えて焼く冷凍餃子"),
        ("title", "油大さじ1杯と水100mlで焼く冷凍餃子"),
        ("demand_vs", "水100mlをひいて油大さじ1杯を加えて焼く冷凍餃子"),
        ("demand_vs", "水100mlを加えて焼く冷凍餃子"),
        ("demand_vs", "油大さじ1杯をひいて焼く冷凍餃子"),
    ]):
        tz27 = copy.deepcopy(base_z7_cook)
        tz27["episodes"]["skeptic_flip"].pop("telops", None)
        if tgt_o27 == "c1":
            tz27["episodes"]["skeptic_flip"]["lines_3clip"][0] = bad_o27
        else:
            tz27["episodes"]["skeptic_flip"][tgt_o27] = bad_o27
        tampered_cases.append((f"tamper_ord27_wo_prefix_and_action_{idx_o27}", tz27))

    for idx_ck28, (tgt_ck28, bad_ck28) in enumerate([
        ("c1", "冷蔵庫で解凍する冷凍チーズケーキ。"),
        ("c1", "6時間解凍する冷凍チーズケーキ。"),
        ("c1", "常温で6時間解凍する冷凍チーズケーキ。"),
        ("title", "冷蔵庫で解凍してからお皿に出すだけの冷菓実演編"),
        ("demand_vs", "6時間解凍する冷凍チーズケーキ"),
        ("benefit_core", "冷蔵庫で解凍してからお皿に出すだけ"),
    ]):
        tck28 = copy.deepcopy(base_cake_6h)
        tck28["episodes"]["skeptic_flip"].pop("telops", None)
        if tgt_ck28 == "c1":
            tck28["episodes"]["skeptic_flip"]["lines_3clip"][0] = bad_ck28
        else:
            tck28["episodes"]["skeptic_flip"][tgt_ck28] = bad_ck28
        tampered_cases.append((f"tamper_ord28_cake_thaw_all_fields_{idx_ck28}", tck28))

    base_short_cb = ms.research_and_build_case(
        "X 充電ケーブル 30cm",
        raw_text="長さは30cm。ベッドには短すぎました。素材はシリコンです。",
    )
    assert base_short_cb["readiness"] == "ready"
    for idx_sc28, (tgt_sc28, bad_sc28) in enumerate([
        ("c1", "ベッドで使える充電ケーブル。"),
        ("title", "ベッドで使いやすい充電ケーブル編"),
        ("demand_vs", "ベッドで使える充電ケーブル"),
    ]):
        tsc28 = copy.deepcopy(base_short_cb)
        ep_sc28 = next(iter(tsc28["episodes"].values()))
        ep_sc28.pop("telops", None)
        if tgt_sc28 == "c1":
            ep_sc28["lines_3clip"][0] = bad_sc28
        else:
            ep_sc28[tgt_sc28] = bad_sc28
        tampered_cases.append((f"tamper_ord28_short_cable_bed_{idx_sc28}", tsc28))

    tepb_c1 = copy.deepcopy(base_ext_pb)
    tepb_c1["episodes"]["skeptic_flip"].pop("telops", None)
    tepb_c1["episodes"]["skeptic_flip"]["lines_3clip"][0] = "厚いケースは当たるモバイルバッテリー。"
    tampered_cases.append(("tamper_ord28_pb_thick_case_c1_broaden", tepb_c1))

    base_mug_both = ms.research_and_build_case("M マグカップ", raw_text="持ち手が握りやすい。マグカップは食洗機で洗えます。電子レンジに対応しています。")
    assert base_mug_both["readiness"] == "ready"
    for idx_mb28, bad_mb28 in enumerate([
        "これは食洗機で温められるし、電子レンジで洗える。",
        "食洗機で温められるマグカップ。",
        "電子レンジで洗えるマグカップ。",
    ]):
        tmb28 = copy.deepcopy(base_mug_both)
        tmb28["episodes"]["skeptic_flip"].pop("telops", None)
        tmb28["episodes"]["skeptic_flip"]["lines_3clip"][0 if idx_mb28 > 0 else 1] = bad_mb28
        tampered_cases.append((f"tamper_ord28_mug_appliance_action_swap_{idx_mb28}", tmb28))

    # Ordinal 28 P0-1 ("焼くだけ" / both water & oil omitted / tag & capability questions) & P0-2 (caution_note / backing_specs / buying_objections action reversal & omission)
    valid_caut_z7 = copy.deepcopy(base_z7_cook)
    valid_caut_z7["episodes"]["skeptic_flip"].pop("telops", None)
    valid_caut_z7["ng_boundaries"]["caution_note"] = "水を100ml加えてください。油大さじ1杯をひいてください。"
    ok_vc7, err_vc7, _ = ms.validate_imported_case(valid_caut_z7)
    assert ok_vc7, f"Valid caution_note control r284 failed: {err_vc7}"

    for idx_o28, (kind_o28, bad_o28) in enumerate([
        ("caut", "水100mlをひいてください。油大さじ1杯を加えてください。"),
        ("caut", "水を100mlひいてください。油大さじ1杯を加えてください。"),
        ("caut", "水100mlをひいてください。"),
        ("caut", "油大さじ1杯を加えてください。"),
        ("caut", "水を100ml加えてください。"),
        ("caut", "油大さじ1杯をひいてください。"),
        ("caut", "フライパンに並べて焼くだけです。"),
        ("backing", "水100mlをひいてください。油大さじ1杯を加えてください。"),
        ("backing", "この商品は完全無料。"),
        ("objection", "この商品は完全無料。"),
        ("objection", "水を100mlひいてください。"),
        ("c1", "フライパンに並べて焼くだけで、家でも迷わず焼ける。"),
        ("c1", "これはフライパンで焼くだけで、家でも迷わず焼ける。"),
        ("c1", "家で焼くだけの冷凍餃子。"),
        ("c1", "フライパンに並べて焼くだけの冷凍餃子。"),
        ("c1", "これはフライパンで焼くだけの冷凍餃子。"),
        ("c1", "これは焼くだけで迷わず焼ける冷凍餃子。"),
        ("c1", "これは焼くだけの冷凍餃子。"),
        ("c1", "家で迷わず焼ける冷凍餃子。"),
        ("c1", "フライパンに並べるだけで完成する冷凍餃子。"),
        ("c1", "水を100mlひいて油を大さじ1杯加えて焼く冷凍餃子。"),
        ("c1", "水100mlを加えて焼くだけで焼ける？"),
        ("c1", "水100mlを加えて焼くだけ？"),
        ("c1", "水100mlを加えて焼く冷凍餃子だよね？"),
        ("title", "フライパンに並べて焼くだけの冷凍餃子"),
        ("demand_vs", "フライパンで焼くだけの冷凍餃子"),
    ]):
        to28 = copy.deepcopy(base_z7_cook)
        to28["episodes"]["skeptic_flip"].pop("telops", None)
        if kind_o28 == "caut":
            to28["ng_boundaries"]["caution_note"] = bad_o28
        elif kind_o28 == "backing":
            to28["confirmed_facts"]["backing_specs"] = bad_o28
        elif kind_o28 == "objection":
            to28["buying_objections"] = [bad_o28]
        elif kind_o28 == "c1":
            to28["episodes"]["skeptic_flip"]["lines_3clip"][0] = bad_o28
        else:
            to28["episodes"]["skeptic_flip"][kind_o28] = bad_o28
        tampered_cases.append((f"tamper_ord28_step_omission_and_caution_{idx_o28}", to28))

    for idx_ck29, (kind_ck29, bad_ck29) in enumerate([
        ("c1", "お皿に出すだけで、家でゆっくり楽しめる。"),
        ("c2", "これは食べる前にお皿に出すだけで、家でゆっくり楽しめる。"),
        ("caut", "冷蔵庫で解凍してからお皿に出すだけです。"),
        ("caut", "お皿に出すだけです。"),
    ]):
        tck29 = copy.deepcopy(base_cake_6h)
        tck29["episodes"]["skeptic_flip"].pop("telops", None)
        if kind_ck29 == "c1":
            tck29["episodes"]["skeptic_flip"]["lines_3clip"][0] = bad_ck29
        elif kind_ck29 == "c2":
            tck29["episodes"]["skeptic_flip"]["lines_3clip"][1] = bad_ck29
        else:
            tck29["ng_boundaries"]["caution_note"] = bad_ck29
        tampered_cases.append((f"tamper_ord29_cake_thaw_omission_{idx_ck29}", tck29))

    # Ordinal 29 P0-1 (cooking water / non-product qty misattribution) & P0-2 (confirmed_facts / buying_objections entailment)
    assert base_z7_cook["formal_name"] == "冷凍餃子", f"Expected formal_name '冷凍餃子', got {base_z7_cook['formal_name']}"
    assert base_z7_cook["confirmed_facts"]["capacity_display"] == "未確認", f"Expected capacity_display '未確認', got {base_z7_cook['confirmed_facts']['capacity_display']}"
    z7_with_500g = ms.research_and_build_case("冷凍餃子 500g", raw_text="水を100ml加えてください。油大さじ1杯をひいてください。")
    assert z7_with_500g["formal_name"] == "冷凍餃子 500g" and z7_with_500g["confirmed_facts"]["capacity_display"] == "500g"
    prot_dil = ms.research_and_build_case("M プロテイン", raw_text="1食20gを水200mlに溶かして飲みます。ダマにならず溶けやすい。")
    assert prot_dil["formal_name"] == "M プロテイン" and prot_dil["confirmed_facts"]["capacity_display"] == "未確認"
    supp_dose = ms.research_and_build_case("M サプリ", raw_text="小粒で飲みやすいです。毎朝2粒ずつ飲んでいます。")
    assert supp_dose["formal_name"] == "M サプリ" and supp_dose["confirmed_facts"]["capacity_display"] == "未確認"
    mug_dw_h = ms.research_and_build_case("M マグカップ", raw_text="高さ20cmの食洗機にそのまま入る高さ。持ち手が握りやすい。")
    assert mug_dw_h["formal_name"] == "M マグカップ" and mug_dw_h["confirmed_facts"]["capacity_display"] == "未確認"

    # Positive controls r294 (backing_specs), r299 (technical_spec), r2914 (buying_objections)
    for pos_kind in ("backing_specs", "technical_spec", "buying_objections"):
        v29 = copy.deepcopy(base_z7_cook)
        if pos_kind == "buying_objections":
            v29["buying_objections"] = ["水を100ml加えてください。油大さじ1杯をひいてください。"]
        else:
            v29["confirmed_facts"][pos_kind] = "水を100ml加えてください。油大さじ1杯をひいてください。"
        ok_v29, err_v29, _ = ms.validate_imported_case(v29)
        assert ok_v29, f"Valid Ordinal 29 positive control ({pos_kind}) failed: {err_v29}"

    # All 12 invalid r290..r293, r295..r298, r2910..r2913 cooking contradictions/ungrounded claims
    bad_r29_vals = [
        "水を500ml加えてください。油大さじ5杯をひいてください。",
        "水も油も不要です。",
        "水を100ml加えてください。",
        "油100mlをひいてください。水大さじ1杯を加えてください。",
        "水を100ml加えて水を100ml加えてください。油大さじ1杯をひいてください。",
        "フライパンに並べて焼くだけです。",
        "防水仕様で電子レンジ調理にも対応。水を100ml加えてください。油大さじ1杯をひいてください。",
    ]
    for tgt_29 in ("backing_specs", "technical_spec", "appearance_note", "buying_objections"):
        for idx_b29, bval_29 in enumerate(bad_r29_vals):
            tr29 = copy.deepcopy(base_z7_cook)
            if tgt_29 == "buying_objections":
                tr29["buying_objections"] = [bval_29]
            else:
                tr29["confirmed_facts"][tgt_29] = bval_29
            tampered_cases.append((f"tamper_ord29_{tgt_29}_{idx_b29}", tr29))

    # P0-1 & schema/field-smuggling tampered cases
    t_cap_100 = copy.deepcopy(base_z7_cook)
    t_cap_100["confirmed_facts"]["capacity_display"] = "100ml"
    tampered_cases.append(("tamper_ord29_z7_cap_100ml", t_cap_100))

    t_fm_100 = copy.deepcopy(base_z7_cook)
    t_fm_100["formal_name"] = "冷凍餃子 100ml"
    t_fm_100["confirmed_facts"]["capacity_display"] = "100ml"
    tampered_cases.append(("tamper_ord29_z7_formal_and_cap_100ml", t_fm_100))

    t_cap_500g = copy.deepcopy(base_z7_cook)
    t_cap_500g["confirmed_facts"]["capacity_display"] = "500g"
    tampered_cases.append(("tamper_ord29_z7_ungrounded_cap_500g", t_cap_500g))

    t_pr_text = copy.deepcopy(base_z7_cook)
    t_pr_text["confirmed_facts"]["price_display"] = "水を500ml加えてください。"
    tampered_cases.append(("tamper_ord29_z7_price_display_cooking_text", t_pr_text))

    t_pr_fake = copy.deepcopy(base_z7_cook)
    t_pr_fake["confirmed_facts"]["price_display"] = "1,980円"
    tampered_cases.append(("tamper_ord29_z7_ungrounded_price_1980", t_pr_fake))

    t_bt_smuggle = copy.deepcopy(base_z7_cook)
    t_bt_smuggle["ng_boundaries"]["banned_terms"] = ["水を500ml加えてください。"]
    tampered_cases.append(("tamper_ord29_banned_terms_smuggle", t_bt_smuggle))

    t_sl_smuggle = copy.deepcopy(base_z7_cook)
    t_sl_smuggle["research_provenance"]["status_label"] = "水を500ml加えてください。"
    tampered_cases.append(("tamper_ord29_status_label_smuggle", t_sl_smuggle))

    t_extra_cf = copy.deepcopy(base_z7_cook)
    t_extra_cf["confirmed_facts"]["extra_spec"] = "水を500ml加えてください。"
    tampered_cases.append(("tamper_ord29_extra_confirmed_facts_key", t_extra_cf))

    t_extra_top = copy.deepcopy(base_z7_cook)
    t_extra_top["custom_note"] = "水を500ml加えてください。"
    tampered_cases.append(("tamper_ord29_extra_top_key", t_extra_top))

    # Cross-domain restriction inversions inside confirmed_facts / buying_objections
    base_night_29 = ms.research_and_build_case(
        "ナイトリペアセラム 30ml",
        raw_text="スポイトから乳白色のとろみ液が出る美容液。朝メイク前に使うとファンデがよれてしまい、ベタつきが残って困りました。夜しか使えません。",
    )
    for tgt_n29 in ("backing_specs", "technical_spec", "buying_objections"):
        tn29 = copy.deepcopy(base_night_29)
        if tgt_n29 == "buying_objections":
            tn29["buying_objections"] = ["朝も夜も使えます。"]
        else:
            tn29["confirmed_facts"][tgt_n29] = "朝も夜も使えます。"
        tampered_cases.append((f"tamper_ord29_night_serum_morning_flip_{tgt_n29}", tn29))

    for tgt_ck_f in ("backing_specs", "technical_spec", "buying_objections"):
        tck_f = copy.deepcopy(base_cake_6h)
        if tgt_ck_f == "buying_objections":
            tck_f["buying_objections"] = ["解凍せずにお皿に出します。"]
        else:
            tck_f["confirmed_facts"][tgt_ck_f] = "解凍せずにお皿に出します。"
        tampered_cases.append((f"tamper_ord29_cake_no_thaw_flip_{tgt_ck_f}", tck_f))

    tsc_bs = copy.deepcopy(base_short_cb)
    tsc_bs["confirmed_facts"]["backing_specs"] = "長さは30cm。ベッドでも使えます。"
    tampered_cases.append(("tamper_ord29_short_cable_bed_backing_specs", tsc_bs))

    tpb_dir_bs = copy.deepcopy(base_nf_pb_case)
    tpb_dir_bs["confirmed_facts"]["backing_specs"] = "直挿しUSB-C端子を内蔵。パソコンに挿すだけで充電できます。"
    tampered_cases.append(("tamper_ord29_pb_pc_charge_backing_specs", tpb_dir_bs))

    builtin_calm7_orig = json.loads((ROOT / "dist" / "data" / "cases_db.v1.json").read_text(encoding="utf-8"))["cases"][0]
    t_b_ts = copy.deepcopy(builtin_calm7_orig)
    t_b_ts["confirmed_facts"]["technical_spec"] = "水を500ml加えてください。"
    tampered_cases.append(("tamper_ord29_builtin_calm7_technical_spec", t_b_ts))

    t_b_bt = copy.deepcopy(builtin_calm7_orig)
    t_b_bt["ng_boundaries"]["banned_terms"] = ["水を500ml加えてください。"]
    tampered_cases.append(("tamper_ord29_builtin_calm7_banned_terms", t_b_bt))

    # Ordinal 30 P0-1 (outer-box / packaging / unit weight misregistered as capacity), P0-2 (shipping / unit rate misregistered as price), & P1 (outer-box 30cm)
    base_o30_box_serum = ms.research_and_build_case(
        "M 美容液",
        raw_text="外箱の重量は100gです。内容量30ml。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_o30_box_serum["formal_name"] == "M 美容液 30ml" and base_o30_box_serum["confirmed_facts"]["capacity_display"] == "30ml"
    for idx_b12, fn_mut in enumerate([
        lambda r: r["confirmed_facts"].update({"capacity_display": "100g"}),
        lambda r: (r.update({"formal_name": "M 美容液 100g"}), r["confirmed_facts"].update({"capacity_display": "100g"})),
        lambda r: (r.update({"product": "美容液 100g", "formal_name": "M 美容液 100g"}), r["confirmed_facts"].update({"capacity_display": "100g"})),
    ]):
        tb12 = copy.deepcopy(base_o30_box_serum)
        fn_mut(tb12)
        tampered_cases.append((f"tamper_ord30_outer_box_100g_{idx_b12}", tb12))

    base_o30_ship_serum = ms.research_and_build_case(
        "M 美容液",
        raw_text="送料は600円です。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_o30_ship_serum["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
    for idx_b13, bad_p13 in enumerate(["600円", "600円（税込）"]):
        tb13 = copy.deepcopy(base_o30_ship_serum)
        tb13["confirmed_facts"]["price_display"] = bad_p13
        tampered_cases.append((f"tamper_ord30_shipping_600yen_price_{idx_b13}", tb13))

    base_o30_unit_serum = ms.research_and_build_case(
        "M 美容液",
        raw_text="100gにつき200円。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_o30_unit_serum["readiness"] == "ready" and base_o30_unit_serum["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
    tb_unit_p = copy.deepcopy(base_o30_unit_serum)
    tb_unit_p["confirmed_facts"]["price_display"] = "200円"
    tampered_cases.append(("tamper_ord30_per_100g_200yen_price", tb_unit_p))

    base_o30_box30 = ms.research_and_build_case(
        "冷凍餃子",
        raw_text="外箱30cm。水を100ml加えてください。油大さじ1杯をひいてください。",
    )
    assert base_o30_box30["readiness"] == "ready" and base_o30_box30["formal_name"] == "冷凍餃子" and base_o30_box30["confirmed_facts"]["capacity_display"] == "未確認"
    for idx_b8, fn_b8 in enumerate([
        lambda r: r.update({"formal_name": "冷凍餃子 30cm"}),
        lambda r: r["confirmed_facts"].update({"capacity_display": "30cm"}),
        lambda r: r.update({"product": "冷凍餃子 30cm"}),
    ]):
        tb8 = copy.deepcopy(base_o30_box30)
        fn_b8(tb8)
        tampered_cases.append((f"tamper_ord30_outer_box_30cm_{idx_b8}", tb8))

    base_o30_ship_and_price = ms.research_and_build_case(
        "冷凍餃子",
        raw_text="送料600円。税込1980円。水を100ml加えてください。油大さじ1杯をひいてください。",
    )
    assert base_o30_ship_and_price["readiness"] == "ready" and base_o30_ship_and_price["confirmed_facts"]["price_display"] == "1,980円（税込）"
    for idx_bsp, bad_bs30 in enumerate([
        "送料900円。税込1980円。水を100ml加えてください。油大さじ1杯をひいてください。",
        "送料600円。税込2,980円。水を100ml加えてください。油大さじ1杯をひいてください。",
        "送料無料。税込1980円。水を100ml加えてください。油大さじ1杯をひいてください。",
        "梱包重量999g。水を100ml加えてください。油大さじ1杯をひいてください。",
    ]):
        tbsp = copy.deepcopy(base_o30_ship_and_price)
        tbsp["confirmed_facts"]["backing_specs"] = bad_bs30
        tampered_cases.append((f"tamper_ord30_backing_specs_fee_or_comma_price_{idx_bsp}", tbsp))

    # Ordinal 31 P0-1 (delivery/return/carrier/tier/temporal yen as selling price) & P0-2 (refill/sample/trial/accessory capacity & unbacked '詰め替え' formal_name)
    base_o31_deliv = ms.research_and_build_case(
        "M 美容液",
        raw_text="配送費は600円です。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_o31_deliv["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
    for idx_d31, bad_pd31 in enumerate(["600円", "600円（税込）"]):
        td31 = copy.deepcopy(base_o31_deliv)
        td31["confirmed_facts"]["price_display"] = bad_pd31
        tampered_cases.append((f"tamper_ord31_delivery_fee_600_price_{idx_d31}", td31))

    base_o31_sub = ms.research_and_build_case(
        "M 美容液",
        raw_text="初回1980円。2回目以降3980円。朝のメイク前に使ってもファンデがよれない。",
    )
    for idx_s31, bad_ps31 in enumerate(["1,980円", "3,980円"]):
        ts31 = copy.deepcopy(base_o31_sub)
        ts31["confirmed_facts"]["price_display"] = bad_ps31
        tampered_cases.append((f"tamper_ord31_sub_tier_price_{idx_s31}", ts31))

    base_o31_temp = ms.research_and_build_case(
        "M 美容液",
        raw_text="通常価格3980円。現在1980円。朝のメイク前に使ってもファンデがよれない。",
    )
    tt31 = copy.deepcopy(base_o31_temp)
    tt31["confirmed_facts"]["price_display"] = "3,980円"
    tampered_cases.append(("tamper_ord31_temporal_competing_price", tt31))

    base_o31_refill = ms.research_and_build_case(
        "M 美容液",
        raw_text="詰め替え用の内容量は60mlです。本品の内容量は30mlです。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_o31_refill["formal_name"] == "M 美容液 30ml" and base_o31_refill["confirmed_facts"]["capacity_display"] == "30ml"
    for idx_r31, fn_r31 in enumerate([
        lambda r: (r.update({"formal_name": "M 美容液 60ml 詰め替え", "sku_key": "m::m 美容液 60ml 詰め替え::60ml"}), r["confirmed_facts"].update({"capacity_display": "60ml"})),
        lambda r: (r.update({"formal_name": "M 美容液 30ml 詰め替え", "sku_key": "m::m 美容液 30ml 詰め替え::30ml"})),
        lambda r: r["confirmed_facts"].update({"capacity_display": "60ml"}),
    ]):
        tr31 = copy.deepcopy(base_o31_refill)
        fn_r31(tr31)
        tampered_cases.append((f"tamper_ord31_refill_60ml_leak_{idx_r31}", tr31))

    base_o31_sample = ms.research_and_build_case(
        "M 美容液",
        raw_text="サンプル5ml付き。本品30ml。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_o31_sample["formal_name"] == "M 美容液 30ml" and base_o31_sample["confirmed_facts"]["capacity_display"] == "30ml"
    tsmp31 = copy.deepcopy(base_o31_sample)
    tsmp31["formal_name"] = "M 美容液 5ml"
    tsmp31["sku_key"] = "m::m 美容液 5ml::5ml"
    tsmp31["confirmed_facts"]["capacity_display"] = "5ml"
    tampered_cases.append(("tamper_ord31_sample_5ml_leak", tsmp31))

    base_o31_net30 = ms.research_and_build_case(
        "M 美容液",
        raw_text="内容量は30mlです。販売価格は税込1980円です。朝のメイク前に使ってもファンデがよれない。",
    )
    t_wrong_cap = copy.deepcopy(base_o31_net30)
    t_wrong_cap["formal_name"] = "M 美容液 50ml"
    t_wrong_cap["sku_key"] = "m::m 美容液 50ml::50ml"
    t_wrong_cap["confirmed_facts"]["capacity_display"] = "50ml"
    tampered_cases.append(("tamper_ord32_arbitrary_50ml_vs_30ml_snippet", t_wrong_cap))

    # Ordinal 32 & 33 tampered price/heading/bounded-capacity Case & Pack rejections
    for tid_p32, raw_p32, bad_pr32 in [
        ("tamper_ord33_planned_price_1980", "価格は1980円の予定です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord33_lower_bound_price_1980", "販売価格は1980円からです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord33_last_year_price_1980", "価格は1980円です。これは去年の価格です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
    ]:
        base_p32 = ms.research_and_build_case("M 美容液", raw_text=raw_p32)
        assert base_p32["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
        tp32 = copy.deepcopy(base_p32)
        tp32["confirmed_facts"]["price_display"] = bad_pr32
        tampered_cases.append((tid_p32, tp32))

    base_cap_ika = ms.research_and_build_case("M 美容液", raw_text="容量は30ml以下です。朝のメイク前に使ってもファンデがよれない。")
    assert base_cap_ika["formal_name"] == "M 美容液" and base_cap_ika["confirmed_facts"]["capacity_display"] == "未確認"
    t_cap_ika = copy.deepcopy(base_cap_ika)
    t_cap_ika["formal_name"] = "M 美容液 30ml"
    t_cap_ika["sku_key"] = "m::m 美容液 30ml::30ml"
    t_cap_ika["confirmed_facts"]["capacity_display"] = "30ml"
    tampered_cases.append(("tamper_ord33_upper_bound_30ml_ika", t_cap_ika))

    # Dropped-heading provenance corruption (matches stale p32_12 where 【詰め替え用】 was dropped from 47-char source)
    t_dropped_hdr = copy.deepcopy(base_o31_net30)
    t_dropped_hdr["formal_name"] = "M 美容液 60ml"
    t_dropped_hdr["sku_key"] = "m::m 美容液 60ml::60ml"
    t_dropped_hdr["research_provenance"]["sources"] = ["原文(47字)"]
    t_dropped_hdr["research_provenance"]["evidence_snippets"] = [
        "仕様・観察原文: 「販売価格1200円」",
        "仕様・観察原文: 「内容量60ml」",
        "肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」",
    ]
    t_dropped_hdr["confirmed_facts"]["price_display"] = "1,200円"
    t_dropped_hdr["confirmed_facts"]["capacity_display"] = "60ml"
    t_dropped_hdr["confirmed_facts"]["backing_specs"] = "販売価格1200円。内容量60ml。朝のメイク前に使ってもファンデがよれない。"
    tampered_cases.append(("tamper_ord33_dropped_refill_heading_p32_12", t_dropped_hdr))

    # Multi-section 【詰め替え用】 + 【本品】 preserves 【詰め替え用】 in snippets & backing_specs and rejects refill price/cap tampering
    base_multisec = ms.research_and_build_case(
        "M 美容液",
        raw_text="【詰め替え用】\n販売価格1200円。内容量60ml。\n【本品】\n販売価格1980円。内容量30ml。朝のメイク前に使ってもファンデがよれない。",
    )
    assert base_multisec["readiness"] == "ready"
    assert "【詰め替え用】" in " ".join(base_multisec["research_provenance"]["evidence_snippets"])
    assert "【詰め替え用】" in base_multisec["confirmed_facts"]["backing_specs"]
    for idx_ms33, fn_ms33 in enumerate([
        lambda r: r["confirmed_facts"].update({"price_display": "1,200円"}),
        lambda r: (r.update({"formal_name": "M 美容液 60ml", "sku_key": "m::m 美容液 60ml::60ml"}), r["confirmed_facts"].update({"capacity_display": "60ml"})),
    ]):
        tms33 = copy.deepcopy(base_multisec)
        fn_ms33(tms33)
        tampered_cases.append((f"tamper_ord33_multisec_refill_leak_{idx_ms33}", tms33))

    # Ordinal 34 post-sentence price/capacity invalidation tampered rejections (matches p33_2, p33_4, p33_5, p33_7, p33_10)
    for tid_p34, raw_p34 in [
        ("tamper_ord34_post_zeibetsu_price_p33_2", "販売価格は1980円です。こちらは税別です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord34_post_betto_tax_price_p33_3", "販売価格は1980円です。消費税は別途かかります。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord34_post_yesterday_price_p33_4", "販売価格は1980円です。昨日までの金額です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord34_post_hiked_price_p33_5", "販売価格は1980円です。今は値上がりしています。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord34_post_2set_price_p33_7", "販売価格は1980円です。これは2本セットの金額です。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_p34 = ms.research_and_build_case("M 美容液", raw_text=raw_p34)
        assert base_p34["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
        tp34 = copy.deepcopy(base_p34)
        tp34["confirmed_facts"]["price_display"] = "1,980円"
        tampered_cases.append((tid_p34, tp34))

    base_halved_cap = ms.research_and_build_case("M 美容液", raw_text="内容量60ml。今は半分になりました。朝のメイク前に使ってもファンデがよれない。")
    assert base_halved_cap["formal_name"] == "M 美容液" and base_halved_cap["confirmed_facts"]["capacity_display"] == "未確認"
    t_halved = copy.deepcopy(base_halved_cap)
    t_halved["formal_name"] = "M 美容液 60ml"
    t_halved["sku_key"] = "m::m 美容液 60ml::60ml"
    t_halved["confirmed_facts"]["capacity_display"] = "60ml"
    tampered_cases.append(("tamper_ord34_post_halved_60ml_p33_10", t_halved))

    # Ordinal 35 relative/multiplicative/payment-structure/channel/inner-content tampered rejections (matches p34_5, p34_6, p34_10, p34_14)
    for tid_p35, raw_p35 in [
        ("tamper_ord35_post_double_price_p34_5", "販売価格1980円。今はその倍です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_half_price_p34_6", "販売価格1980円。現在はその半額です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_diff_price_f34_8", "販売価格1980円。今は違います。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_down_payment_p34_10", "販売価格1980円。こちらは頭金です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_wholesale_f34_11", "販売価格1980円。こちらは卸値です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_other_store_f34_18", "販売価格1980円。これは他店での金額です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_overseas_f34_19", "販売価格1980円。これは海外での金額です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_plus_tax_g35_8", "販売価格1980円＋税。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_extra_300_g35_16", "販売価格1980円。購入には別途300円必要です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_correctly_2980_g35_23", "販売価格1980円。正しくは2980円です。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_p35 = ms.research_and_build_case("M 美容液", raw_text=raw_p35)
        assert base_p35["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
        tp35 = copy.deepcopy(base_p35)
        tp35["confirmed_facts"]["price_display"] = "1,980円"
        tampered_cases.append((tid_p35, tp35))

    for tid_c35, raw_c35 in [
        ("tamper_ord35_post_doubled_60ml_p34_14", "内容量60ml。今は倍になりました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord35_post_nakami_30ml_f34_16", "内容量60ml。中身は30mlです。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_c35 = ms.research_and_build_case("M 美容液", raw_text=raw_c35)
        assert base_c35["formal_name"] == "M 美容液" and base_c35["confirmed_facts"]["capacity_display"] == "未確認"
        tc35 = copy.deepcopy(base_c35)
        tc35["formal_name"] = "M 美容液 60ml"
        tc35["sku_key"] = "m::m 美容液 60ml::60ml"
        tc35["confirmed_facts"]["capacity_display"] = "60ml"
        tampered_cases.append((tid_c35, tc35))

    base_05l = ms.research_and_build_case("M 美容液", raw_text="内容量は0.5Lです。朝のメイク前に使ってもファンデがよれない。")
    assert base_05l["confirmed_facts"]["capacity_display"] == "0.5L"
    t_05l_bad = copy.deepcopy(base_05l)
    t_05l_bad["formal_name"] = "M 美容液 5L"
    t_05l_bad["sku_key"] = "m::m 美容液 5l::5l"
    t_05l_bad["confirmed_facts"]["capacity_display"] = "5L"
    tampered_cases.append(("tamper_ord35_0_5L_inflated_to_5L_g35_18", t_05l_bad))

    # Ordinal 36 tampered rejections for truncated comma capacities (p35_0: 1,250ml -> 250ml, p35_1: 1,500g -> 500g) & provisional number prices (p35_11)
    for tid_c36, raw_c36, full_c36, trunc_c36 in [
        ("tamper_ord36_comma_1250ml_truncated_to_250ml_p35_0", "内容量1,250ml。朝のメイク前に使ってもファンデがよれない。", "1250ml", "250ml"),
        ("tamper_ord36_comma_1500g_truncated_to_500g_p35_1", "内容量1,500g。朝のメイク前に使ってもファンデがよれない。", "1500g", "500g"),
    ]:
        base_c36 = ms.research_and_build_case("M 美容液", raw_text=raw_c36)
        assert base_c36["confirmed_facts"]["capacity_display"] == full_c36
        tc36 = copy.deepcopy(base_c36)
        tc36["formal_name"] = f"M 美容液 {trunc_c36}"
        tc36["sku_key"] = f"m::m 美容液 {trunc_c36.lower()}::{trunc_c36.lower()}"
        tc36["confirmed_facts"]["capacity_display"] = trunc_c36
        tampered_cases.append((tid_c36, tc36))

    for tid_p36, raw_p36 in [
        ("tamper_ord36_provisional_number_price_p35_11", "販売価格1980円。これは仮の数字です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord36_dummy_number_price", "販売価格1980円。上記の数字はダミーです。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord36_example_only_price", "販売価格1980円。あくまで一例です。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_p36 = ms.research_and_build_case("M 美容液", raw_text=raw_p36)
        assert base_p36["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
        tp36 = copy.deepcopy(base_p36)
        tp36["confirmed_facts"]["price_display"] = "1,980円"
        tampered_cases.append((tid_p36, tp36))

    # Ordinal 37 tampered rejections: truncated spaced/comma+space thousands capacities (p36_0, p36_1, p36_2) & reference/draft specs (p36_34, kp0, kp2, kp4) & malformed spaced line injection
    for tid_c37, raw_c37 in [
        ("tamper_ord37_space_1250ml_truncated_to_250ml_p36_0", "内容量1 250ml。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord37_nnbsp_1250ml_truncated_to_250ml_p36_1", "内容量1\u202f250ml。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord37_comma_space_1250ml_truncated_to_250ml_p36_2", "内容量1, 250ml。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_c37 = ms.research_and_build_case("M 美容液", raw_text=raw_c37)
        assert base_c37["confirmed_facts"]["capacity_display"] == "1250ml"
        tc37 = copy.deepcopy(base_c37)
        tc37["formal_name"] = "M 美容液 250ml"
        tc37["sku_key"] = "m::m 美容液 250ml::250ml"
        tc37["confirmed_facts"]["capacity_display"] = "250ml"
        tampered_cases.append((tid_c37, tc37))

    base_j36_34 = ms.research_and_build_case("M 美容液", raw_text="販売価格1980円。内容量30ml。この数字は参考用です。朝のメイク前に使ってもファンデがよれない。")
    assert base_j36_34["confirmed_facts"]["capacity_display"] == "未確認" and base_j36_34["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
    tj36_34_p = copy.deepcopy(base_j36_34)
    tj36_34_p["confirmed_facts"]["price_display"] = "1,980円"
    tampered_cases.append(("tamper_ord37_ref_use_both_price_p36_34", tj36_34_p))
    tj36_34_c = copy.deepcopy(base_j36_34)
    tj36_34_c["formal_name"] = "M 美容液 30ml"
    tj36_34_c["sku_key"] = "m::m 美容液 30ml::30ml"
    tj36_34_c["confirmed_facts"]["capacity_display"] = "30ml"
    tampered_cases.append(("tamper_ord37_ref_use_both_cap_p36_34", tj36_34_c))

    for tid_k37, raw_k37, is_cap_k37 in [
        ("tamper_ord37_ref_use_price_kp0", "販売価格1980円。この数字は参考用です。朝のメイク前に使ってもファンデがよれない。", False),
        ("tamper_ord37_draft_plan_price_kp2", "販売価格1980円。これはまだ案です。朝のメイク前に使ってもファンデがよれない。", False),
        ("tamper_ord37_ref_use_cap_kp4", "内容量30ml。この数字は参考用です。朝のメイク前に使ってもファンデがよれない。", True),
    ]:
        base_k37 = ms.research_and_build_case("M 美容液", raw_text=raw_k37)
        tk37 = copy.deepcopy(base_k37)
        if is_cap_k37:
            tk37["formal_name"] = "M 美容液 30ml"
            tk37["sku_key"] = "m::m 美容液 30ml::30ml"
            tk37["confirmed_facts"]["capacity_display"] = "30ml"
        else:
            tk37["confirmed_facts"]["price_display"] = "1,980円"
        tampered_cases.append((tid_k37, tk37))

    base_250_ser = ms.research_and_build_case("M 美容液", raw_text="内容量250ml。朝のメイク前に使ってもファンデがよれない。")
    t_mal_ln = copy.deepcopy(base_250_ser)
    t_mal_ln["episodes"]["skeptic_flip"].pop("telops", None)
    t_mal_ln["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは0 250mlでメイク前に使ってもファンデがよれない。"
    tampered_cases.append(("tamper_ord37_malformed_0_250ml_in_line2", t_mal_ln))

    # Ordinal 38 tampered rejections: p37_18 (1,\n250ml -> 250ml), p37_19 (1\n250ml -> 250ml), multiline broken price, and header newline smuggling
    for tid_m38, raw_m38 in [
        ("tamper_ord38_multiline_1comma_nl_250ml_p37_18", "内容量1,\n250ml。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord38_multiline_1_nl_250ml_p37_19", "内容量1\n250ml。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_m38 = ms.research_and_build_case("M 美容液", raw_text=raw_m38)
        assert base_m38["confirmed_facts"]["capacity_display"] == "未確認"
        tm38 = copy.deepcopy(base_m38)
        tm38["formal_name"] = "M 美容液 250ml"
        tm38["sku_key"] = "m::m 美容液 250ml::250ml"
        tm38["confirmed_facts"]["capacity_display"] = "250ml"
        tampered_cases.append((tid_m38, tm38))

    base_mp38 = ms.research_and_build_case("M 美容液", raw_text="販売価格1,\n980円。朝のメイク前に使ってもファンデがよれない。")
    assert base_mp38["confirmed_facts"]["price_display"] == "未確認（本文使用禁止）"
    tmp38 = copy.deepcopy(base_mp38)
    tmp38["confirmed_facts"]["price_display"] = "1,980円"
    tampered_cases.append(("tamper_ord38_multiline_price_1comma_nl_980", tmp38))

    t_nl_hdr = copy.deepcopy(base_250_ser)
    t_nl_hdr["formal_name"] = "M 美容液\n250ml"
    tampered_cases.append(("tamper_ord38_newline_in_formal_name", t_nl_hdr))

    # Ordinal 39 tampered rejections: p38_1 (ボトル1,\n250ml -> 250ml), p38_6 (NET1,\n250ml -> 250ml), p38_10 (通常サイズ1,\n250ml -> 250ml)
    for tid_z39, raw_z39 in [
        ("tamper_ord39_bottle_1comma_nl_250ml_p38_1", "ボトル1,\n250ml。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord39_NET_1comma_nl_250ml_p38_6", "NET1,\n250ml。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord39_tsuujousaizu_1comma_nl_250ml_p38_10", "通常サイズ1,\n250ml。朝のメイク前に使ってもファンデがよれない。"),
    ]:
        base_z39 = ms.research_and_build_case("M 美容液", raw_text=raw_z39)
        assert base_z39["confirmed_facts"]["capacity_display"] == "未確認"
        tz39 = copy.deepcopy(base_z39)
        tz39["formal_name"] = "M 美容液 250ml"
        tz39["sku_key"] = "m::m 美容液 250ml::250ml"
        tz39["confirmed_facts"]["capacity_display"] = "250ml"
        tampered_cases.append((tid_z39, tz39))

    # Ordinal 40 tampered rejections: denominator-only capacities ('1/2L' -> '2L', '1/2kg' -> '2kg'), non-terminating ('1/3L' -> '3L', '3分の1L' -> '1L'), and orphaned bare integer in formal_name ('M マグカップ 1')
    for tid_o40, raw_o40, bad_cap40 in [
        ("tamper_ord40_frac_1_2L_to_2L_p_j39_10", "内容量1/2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord40_frac_1_2kg_to_2kg_p_j39_12", "内容量1/2kg。朝のメイク前に使ってもファンデがよれない。", "2kg"),
        ("tamper_ord40_mixed_1_to_1_2L_to_2L", "内容量1と1/2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord40_nonterm_1_3L_to_3L", "内容量1/3L。朝のメイク前に使ってもファンデがよれない。", "3L"),
        ("tamper_ord40_bunno_3_1L_to_1L", "内容量3分の1L。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord40_compound_1liter_250ml_to_250ml", "内容量1リットル250ml。朝のメイク前に使ってもファンデがよれない。", "250ml"),
        ("tamper_ord41_u2215_1_2L_to_2L_p_q40_24", "内容量1∕2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord41_u00f7_1_2L_to_2L_p_q40_23", "内容量1÷2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord41_comma_denom_1_2000L_to_2000L_p_q40_35", "内容量1/2,000L。朝のメイク前に使ってもファンデがよれない。", "2000L"),
        ("tamper_ord41_ratio_1_2L_to_2L", "内容量1:2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord41_1L_han_to_1L", "内容量1L半。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord41_1L_plus_250mL_to_1L", "内容量1L＋250mL。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord41_1_5_to_1_2L_to_0_5L", "内容量1.5と1/2L。朝のメイク前に使ってもファンデがよれない。", "0.5L"),
        ("tamper_ord41_1_matawa_1_2L_to_0_5L", "内容量1又は1/2L。朝のメイク前に使ってもファンデがよれない。", "0.5L"),
        ("tamper_ord42_1man_bunno_1L_to_1L_p_n19", "内容量1万分の1L。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord42_1e3ml_to_3ml_p_n11", "内容量1e3ml。朝のメイク前に使ってもファンデがよれない。", "3ml"),
        ("tamper_ord42_1E3ml_to_3ml_p_n12", "内容量1E3ml。朝のメイク前に使ってもファンデがよれない。", "3ml"),
        ("tamper_ord42_1_2_to_1_4L_to_0_25L_p_n7", "内容量1/2と1/4L。朝のメイク前に使ってもファンデがよれない。", "0.25L"),
        ("tamper_ord42_1_to_2L_to_2L", "内容量1と2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord42_2L_no_1_2_to_2L", "内容量2Lの1/2。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord42_1kilo_500g_to_500g", "内容量1キロ500g。朝のメイク前に使ってもファンデがよれない。", "500g"),
        ("tamper_ord42_1_2_giga_2L_to_2L", "内容量1/2ギガ2L。朝のメイク前に使ってもファンデがよれない。", "2L"),
        ("tamper_ord43_1L_mul_1_2_to_1L_p_c15", "内容量1L×1/2。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord43_1L_mul_0_5_to_1L_p_c16", "内容量1L×0.5。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord43_1liter_to_2bunno1_to_1L_p_c0", "内容量1リットルと2分の1。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord43_1L_to_250cc_to_1L_p_c18", "内容量1Lと250cc。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord43_1L_space_1_2_to_1L", "内容量1L 1/2。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord43_1L_plus_0_5_to_1L", "内容量1L＋0.5。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord44_1L_no_50_percent_to_1L_p_e1", "内容量は1Lの50パーセントです。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord44_1L_vs16_mul_0_5_to_1L_dbe5", "内容量は1L✖\ufe0f0.5です。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord44_1L_u2217_0_5_to_1L_dbd34", "内容量1L∗0.5。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord44_1L_wo_2_de_watta_to_1L_dbe8", "内容量は1Lを2で割った量です。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord44_250ml_wo_1L_ni_tashita_to_250ml", "内容量は250mlを1Lに足した量です。朝のメイク前に使ってもファンデがよれない。", "250ml"),
        ("tamper_ord45_1L_no_uchi_no_25_percent_to_1L_p_f31", "内容量は1Lのうちの25パーセントです。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord45_1L_wo_2_de_watta_hiragana_to_1L_dbf20", "内容量は1Lを２でわったものです。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord45_1L_no_50_paa_to_1L", "内容量は1Lの50パーです。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord45_1L_unseen_yamawake_to_1L", "内容量は1Lを3人で山分けしたぶんになります。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord46_g8_retracted_1L_machigatteimasu_p_g8", "内容量は1Lです。この数値は間違っています。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord46_g18_tashouhin_1L_p_g18", "内容量は1Lです。この数字は他商品のものです。朝のメイク前に使ってもファンデがよれない。", "1L"),
        ("tamper_ord46_g34_henkouzumi_1L_p_g34", "内容量は1Lです。ただしこの値は変更済みです。朝のメイク前に使ってもファンデがよれない。", "1L"),
    ]:
        base_o40 = ms.research_and_build_case("M 美容液", raw_text=raw_o40)
        to40 = copy.deepcopy(base_o40)
        to40["formal_name"] = f"M 美容液 {bad_cap40}"
        to40["sku_key"] = f"m::m 美容液 {bad_cap40.lower()}::{bad_cap40.lower()}"
        to40["confirmed_facts"]["capacity_display"] = bad_cap40
        tampered_cases.append((tid_o40, to40))

    for tid_p44, raw_p44, bad_pr44 in [
        ("tamper_ord44_1980_no_50_percent_to_1980_p_e0", "販売価格は1980円の50パーセントです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord44_1980_vs16_mul_0_5_to_1980_dbe6", "販売価格は1,980円✖\ufe0f0.5です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord44_1980_wo_2_de_watta_to_1980_dbe7", "販売価格は1980円を2で割った金額です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord44_500_wo_1980_ni_tashita_to_500", "販売価格は500円を1980円に足した金額です。朝のメイク前に使ってもファンデがよれない。", "500円"),
        ("tamper_ord45_1980_no_choudo_hanbun_to_1980_p_f54", "販売価格は1980円のちょうど半分です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord45_1980_no_choudo_2bai_to_1980_dbf57", "販売価格は1980円のちょうど2倍です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord45_1980_wo_bai_ni_shita_to_1980_dbf66", "販売価格は1980円を倍にしたものです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord45_1980_no_uchi_no_25_percent_to_1980_dbf74", "販売価格は1980円のうちの25パーセントです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord45_1980_wo_seppan_to_1980_dbf85", "販売価格は1980円を折半した額です。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord45_1980_unseen_chokkiri_hanbunko_to_1980", "販売価格は1980円のちょっきり半分こです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord46_g44_retracted_1980_machigatteimasu_p_g44", "販売価格は1980円です。この数値は間違っています。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord46_g54_tashouhin_1980_p_g54", "販売価格は1980円です。この数字は他商品のものです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
        ("tamper_ord46_g70_henkouzumi_1980_p_g70", "販売価格は1980円です。ただしこの値は変更済みです。朝のメイク前に使ってもファンデがよれない。", "1,980円"),
    ]:
        base_p44 = ms.research_and_build_case("M 美容液", raw_text=raw_p44)
        tp44 = copy.deepcopy(base_p44)
        tp44["confirmed_facts"]["price_display"] = bad_pr44
        tampered_cases.append((tid_p44, tp44))

    base_mug_plain = ms.research_and_build_case("M マグカップ", raw_text="食洗機で洗えます。持ち手が握りやすい。")
    t_mug_orphan = copy.deepcopy(base_mug_plain)
    t_mug_orphan["formal_name"] = "M マグカップ 1"
    t_mug_orphan["case_id"] = "m_1_f08227a7"
    t_mug_orphan["sku_key"] = "m::m マグカップ 1::未確認"
    tampered_cases.append(("tamper_ord40_orphaned_title_digit_mug_1_p_t39_0", t_mug_orphan))

    t_mug_ungrounded_l = copy.deepcopy(base_mug_plain)
    t_mug_ungrounded_l["episodes"]["skeptic_flip"].pop("telops", None)
    t_mug_ungrounded_l["episodes"]["skeptic_flip"]["lines_3clip"][1] = "これは2L入って持ち手が握りやすいし、食洗機で洗える。"
    tampered_cases.append(("tamper_ord40_ungrounded_2L_in_clip2", t_mug_ungrounded_l))

    # Ordinal 47 tampered rejections: collective spec retractions (p_i3, p_i4, p_i8) & sequential claim retractions (p_i53, p_i54, p_i64, p_i68, gyoza, night serum)
    for tid_i47_spec, raw_i47_spec in [
        ("tamper_ord47_p_i3_dochiramo_30ml_1980", "内容量は30mlです。販売価格は1980円です。どちらも間違っています。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord47_p_i4_ryouhoutomo_30ml_1980", "内容量は30mlです。販売価格は1980円です。両方とも間違っています。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord47_p_i8_2tsu_suuchi_30ml_1980", "内容量は30mlです。販売価格は1980円です。この2つの数値は無効です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord48_p_j10_tadashiku_arimasen_30ml_1980", "内容量は30mlです。販売価格は1980円です。この情報は正しくありません。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord48_p_j17_shouhin_torichigae_30ml_1980", "内容量は30mlです。販売価格は1980円です。商品を取り違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord48_p_j36_suuji_machigae_30ml_1980", "内容量は30mlです。販売価格は1980円です。数字を間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord49_p_k6_hitoketa_machigae_30ml_1980", "内容量は30mlです。販売価格は1980円です。数字を一桁間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord49_p_k7_hitoketa_zure_30ml_1980", "内容量は30mlです。販売価格は1980円です。数字が一桁ずれています。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord49_p_k17_ayamatte_nyuuryoku_30ml_1980", "内容量は30mlです。販売価格は1980円です。誤って入力しました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord49_p_k22_chigau_shouhin_hanashi_30ml_1980", "内容量は30mlです。販売価格は1980円です。違う商品の話でした。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord50_p_l14_uso_wo_tsukimashita_30ml_1980", "内容量は30mlです。販売価格は1980円です。嘘をつきました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord50_p_l22_souzou_de_kakimashita_30ml_1980", "内容量は30mlです。販売価格は1980円です。想像で書きました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord50_p_l37_kono_shouhin_mukankei_30ml_1980", "内容量は30mlです。販売価格は1980円です。この商品とは無関係です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord51_p_m8_cleft_shouhin_30ml_1980", "内容量は30mlです。販売価格は1980円です。間違えたのは商品です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord51_p_m9_cleft_suuji_30ml_1980", "内容量は30mlです。販売価格は1980円です。間違えたのは数字です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord52_p_newn12_kakaku_mo_shouhin_mo_30ml_leaked", "内容量は30mlです。販売価格は1980円です。価格も商品も間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord52_p_newn25_existential_suuji_dakedenaku_shouhin_30ml_1980", "内容量は30mlです。販売価格は1980円です。間違いは数字だけではなく商品にもあります。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord53_p_pair1_shouhin_dakedenaku_comma_kakaku_30ml", "内容量は30mlです。販売価格は1980円です。商品だけでなく、価格も間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord53_p_pair6_shouhin_dakedenaku_comma_youryou_1980", "内容量は30mlです。販売価格は1980円です。商品だけでなく、容量も間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord54_p_z53_19_shouhin_nikuwae_comma_kakaku_30ml", "内容量は30mlです。販売価格は1980円です。商品に加え、価格も間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord54_p_z53_25_shouhin_dakedenaku_comma_nl_kakaku_30ml", "内容量は30mlです。販売価格は1980円です。商品だけでなく、\n価格も間違えました。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord54_p_z53_30_shouhin_wo_nozoite_tadashii_30ml_1980", "内容量は30mlです。販売価格は1980円です。商品を除いて正しいです。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord55_p_z54_21_machigai_wa_shouhin_dake_30ml_1980", "内容量は30mlです。販売価格は1980円です。間違いは商品だけです。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord55_p_z54_23_machigai_ga_aru_nowa_shouhin_30ml_1980", "内容量は30mlです。販売価格は1980円です。間違いがあるのは商品です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord55_p_z54_34_tadashii_kakaku_de_machigai_shouhin_30ml", "内容量は30mlです。販売価格は1980円です。正しいのは価格で、間違っているのは商品です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord55_p_z54_35_ayamari_wa_shouhin_to_kakaku_niten_30ml", "内容量は30mlです。販売価格は1980円です。誤りは商品と価格の二点です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord56_p_pair55_0_shouhin_betsumono_ga_kakaku_onaji_30ml_1980", "内容量は30mlです。販売価格は1980円です。商品は別物ですが、価格は同じです。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord56_p_pair55_5_shouhin_wa_betsumono_30ml_1980", "内容量は30mlです。販売価格は1980円です。商品は別物です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord56_p_z55_5_kakaku_seikai_de_shouhin_fuseikai_30ml_1980", "内容量は30mlです。販売価格は1980円です。価格は正解で商品は不正解です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord56_p_z55_18_teisei_kasho_wa_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正箇所は商品名です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord56_p_z55_19_teisei_taishou_wa_shouhin_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象は商品です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord57_p_z56_7_commaless_seikai_kakaku_de_fuseikai_shouhin_30ml_1980", "内容量は30mlです。販売価格は1980円です。正解は価格で不正解は商品です。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord57_p_z56_24_kv_colon_teisei_kasho_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正箇所：商品名。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord57_p_z56_25_kv_colon_teisei_taishou_shouhin_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象：商品。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord57_p_z56_29_paren_teisei_taishou_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象（商品名）。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord58_p_pair57_1_bullet_kakaku_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象：\n・価格\n・商品名。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord58_p_pair57_5_bracket_bullet_kakaku_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。【訂正対象】\n・価格\n・商品名。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord58_p_pair57_7_paren_add_kakaku_shouhin_mo_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（商品も）。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord58_p_pair57_11_nashi_paren_nozoku_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象：なし（商品名を除く）。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord59_p_z58_4_bullet_kakaku_1980_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象：\n・価格（1980円）\n・商品名。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord59_p_z58_10_kakaku_1980_stale_price", "内容量は30mlです。販売価格は1980円です。訂正対象：価格（1980円）。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord59_p_z58_11_youryou_30ml_stale_cap", "内容量は30mlです。販売価格は1980円です。訂正対象：容量（30ml）。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord59_p_z58_27_nashi_reigai_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。訂正対象：なし。例外：商品名。朝のメイク前に使ってもファンデがよれない。"),
        ("tamper_ord60_p_z59_23_bullet_kakaku_kyuukakaku_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格(旧価格1980円)\n・商品名。"),
        ("tamper_ord60_p_z59_24_bullet_kakaku_1980_zeikomi_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格 1980円（税込）\n・商品名。"),
        ("tamper_ord60_p_z59_25_bullet_kakaku_1980desu_shouhinmei_30ml_1980", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格（1980円です）\n・商品名。"),
        ("tamper_ord60_unparsed_bullet_item_fails_closed_30ml_1980", "内容量は30mlです。販売価格は1980円です。朝のメイク前に使ってもファンデがよれない。訂正対象：\n・価格 1980円（送料600円込みか不明）\n・商品名。"),
    ]:
        b_i47 = ms.research_and_build_case("M 美容液", raw_text=raw_i47_spec)
        t_i47 = copy.deepcopy(b_i47)
        t_i47["formal_name"] = "M 美容液 30ml"
        t_i47["sku_key"] = "m::m 美容液 30ml::30ml"
        t_i47["confirmed_facts"]["capacity_display"] = "30ml"
        t_i47["confirmed_facts"]["price_display"] = "1,980円"
        tampered_cases.append((tid_i47_spec, t_i47))

    base_serum_clean = ms.research_and_build_case("M 美容液", raw_text="朝のメイク前に使ってもファンデがよれない。")
    for tid_i47_clm, snip_i47_clm in [
        ("tamper_ord47_p_i53_ijou_subete_machigai", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「以上はすべて間違っています」"]),
        ("tamper_ord47_p_i54_jouki_subete_tashouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「上記は全て他商品のものです」"]),
        ("tamper_ord47_p_i64_kono_jouhou_jijitsu_kotonaru", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「この情報は事実と異なります」"]),
        ("tamper_ord47_p_i68_tashouhin_no_mono", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「他商品のものです」"]),
        ("tamper_ord48_p_j49_tadashiku_arimasen", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「この情報は正しくありません」"]),
        ("tamper_ord48_p_j56_shouhin_torichigaemashita", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品を取り違えました」"]),
        ("tamper_ord49_p_k62_chigau_shouhin_no_kansou", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「違う商品の感想です」"]),
        ("tamper_ord49_p_k70_kuchikomi_toukousaki_machigae", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「口コミの投稿先を間違えました」"]),
        ("tamper_ord50_p_l44_suuji_tadashii_ga_shouhin_chigai", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字は正しいですが商品が違います」"]),
        ("tamper_ord50_p_l45_suuji_tadashii_ga_comma_shouhin_torichigae", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字は正しいですが、商品を取り違えました」"]),
        ("tamper_ord50_p_l54_uso_wo_tsukimashita", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「嘘をつきました」"]),
        ("tamper_ord50_p_l62_souzou_de_kakimashita", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「想像で書きました」"]),
        ("tamper_ord50_p_l77_kono_shouhin_mukankei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「この商品とは無関係です」"]),
        ("tamper_ord51_p_m44_cleft_machigaeta_nowa_shouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「間違えたのは商品です」"]),
        ("tamper_ord51_p_m50_colon_shouhin_machigae", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字は正しいです：商品を間違えました」"]),
        ("tamper_ord51_p_m52_ellipsis_shouhin_machigae", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字は正しいです…商品を間違えました」"]),
        ("tamper_ord51_p_m53_paren_shouhin_machigae", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字は正しいです（商品を間違えました）」"]),
        ("tamper_ord52_p_newn44_suuji_mo_shouhin_mo", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字も商品も間違えました」"]),
        ("tamper_ord52_p_newn48_kakaku_mo_shouhin_mo", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「価格も商品も間違えました」"]),
        ("tamper_ord52_p_newn59_suuji_dakedenaku_shouhin_mo", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「数字だけでなく商品も間違えました」"]),
        ("tamper_ord52_p_newn70_tadashii_nowa_suuji_dake", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「正しいのは数字だけです」"]),
        ("tamper_ord53_p_pair12_shouhin_dakedenaku_comma_kakaku", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品だけでなく、価格も間違えました」"]),
        ("tamper_ord53_p_pair18_shouhin_dakedenaku_comma_suuji", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品だけでなく、数字も間違えました」"]),
        ("tamper_ord53_z52_50_asyndetic_shouhin_comma_kakaku", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品、価格を間違えました」"]),
        ("tamper_ord54_p_z53_55_shouhin_nikuwae_comma_kakaku", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品に加え、価格も間違えました」"]),
        ("tamper_ord54_p_z53_61_shouhin_dakedenaku_comma_split_snip_kakaku", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品だけでなく、」", "注意点・制約原文: 「価格も間違えました」"]),
        ("tamper_ord54_p_z53_63_shouhin_dakedenaku_ellipsis_kakaku", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品だけでなく…価格も間違えました」"]),
        ("tamper_ord54_p_z53_66_shouhin_wo_nozoite_tadashii", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品を除いて正しいです」"]),
        ("tamper_ord54_p_z53_68_shouhin_wo_nozokuto_subete_tadashii", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品を除くとすべて正しいです」"]),
        ("tamper_ord55_p_z54_59_machigai_wa_shouhin_dake", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「間違いは商品だけです」"]),
        ("tamper_ord55_p_z54_61_machigai_ga_aru_nowa_shouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「間違いがあるのは商品です」"]),
        ("tamper_ord55_p_z54_62_ayamari_ga_aru_nowa_shouhinmei_dake", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「誤りがあるのは商品名だけです」"]),
        ("tamper_ord55_p_z54_72_tadashii_kakaku_de_machigai_shouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「正しいのは価格で、間違っているのは商品です」"]),
        ("tamper_ord55_p_z54_73_ayamari_wa_shouhin_to_kakaku_niten", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「誤りは商品と価格の二点です」"]),
        ("tamper_ord56_p_pair55_16_kakaku_onaji_ga_shouhin_betsumono", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「価格は同じですが、商品は別物です」"]),
        ("tamper_ord56_p_pair55_20_shouhin_wa_betsumono", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「商品は別物です」"]),
        ("tamper_ord56_p_z55_45_kakaku_seikai_de_shouhin_fuseikai", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「価格は正解で商品は不正解です」"]),
        ("tamper_ord56_p_z55_58_teisei_kasho_wa_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正箇所は商品名です」"]),
        ("tamper_ord56_p_z55_59_teisei_taishou_wa_shouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象は商品です」"]),
        ("tamper_ord57_p_z56_49_commaless_seikai_kakaku_de_fuseikai_shouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「正解は価格で不正解は商品です」"]),
        ("tamper_ord57_p_z56_66_kv_colon_teisei_kasho_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正箇所：商品名」"]),
        ("tamper_ord57_p_z56_67_kv_colon_teisei_taishou_shouhin", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：商品」"]),
        ("tamper_ord57_p_z56_71_paren_teisei_taishou_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象（商品名）」"]),
        ("tamper_ord58_p_pair57_15_bullet_kakaku_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：」", "仕様・観察原文: 「・価格」", "仕様・観察原文: 「・商品名」"]),
        ("tamper_ord58_p_pair57_19_bracket_bullet_kakaku_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「【訂正対象】」", "仕様・観察原文: 「・価格」", "仕様・観察原文: 「・商品名」"]),
        ("tamper_ord58_p_pair57_21_paren_add_kakaku_shouhin_mo", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：価格（商品も）」"]),
        ("tamper_ord58_p_pair57_23_count_kakaku_shouhinmei_no_2ten", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：価格、商品名の2点」"]),
        ("tamper_ord58_p_pair57_25_nashi_paren_nozoku_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：なし（商品名を除く）」"]),
        ("tamper_ord59_p_z58_40_bullet_kakaku_1980_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：」", "仕様・観察原文: 「・価格（1980円）」", "仕様・観察原文: 「・商品名」"]),
        ("tamper_ord59_p_z58_41_bullet_kakaku_shouhinmei_tag", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：」", "仕様・観察原文: 「・価格」", "仕様・観察原文: 「・商品名（商品違い）」"]),
        ("tamper_ord59_p_z58_63_nashi_reigai_shouhinmei", ["肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：なし」", "仕様・観察原文: 「例外：商品名」"]),
        ("tamper_ord60_p_z59_24_split_snippets_kakaku_1980_zeikomi_shouhinmei", ["仕様・観察原文: 「内容量は30mlです」", "仕様・観察原文: 「販売価格は1980円です」", "肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：」", "仕様・観察原文: 「・価格 1980円（税込）」", "仕様・観察原文: 「・商品名」"]),
        ("tamper_ord60_p_z59_25_split_snippets_kakaku_1980desu_shouhinmei", ["仕様・観察原文: 「内容量は30mlです」", "仕様・観察原文: 「販売価格は1980円です」", "肯定根拠原文: 「朝のメイク前に使ってもファンデがよれない」", "仕様・観察原文: 「訂正対象：」", "仕様・観察原文: 「・価格（1980円です）」", "仕様・観察原文: 「・商品名」"]),
    ]:
        t_clm47 = copy.deepcopy(base_serum_clean)
        t_clm47["research_provenance"]["evidence_snippets"] = snip_i47_clm
        t_clm47["confirmed_facts"]["backing_specs"] = "。".join(s.split("「")[1].rstrip("」") for s in snip_i47_clm) + "。"
        tampered_cases.append((tid_i47_clm, t_clm47))

    base_gyoza_clean = ms.research_and_build_case("冷凍餃子", raw_text="水を100ml加えてください。油大さじ1杯をひいてください。")
    for tid_g48, suf_g48 in [
        ("tamper_ord48_p_j95_gyoza_shouhin_torichigae", "商品を取り違えました"),
        ("tamper_ord48_p_j114_gyoza_suuji_machigae", "数字を間違えました"),
        ("tamper_ord49_p_k84_gyoza_suuji_hitoketa_machigae", "数字を一桁間違えました"),
        ("tamper_ord49_p_k100_gyoza_chigau_shouhin_hanashi", "違う商品の話でした"),
        ("tamper_ord50_p_l102_gyoza_souzou_de_kakimashita", "想像で書きました"),
        ("tamper_ord50_p_l117_gyoza_kono_shouhin_mukankei", "この商品とは無関係です"),
        ("tamper_ord51_p_m80_gyoza_cleft_shouhin", "間違えたのは商品です"),
        ("tamper_ord51_p_m81_gyoza_cleft_suuji", "間違えたのは数字です"),
        ("tamper_ord52_p_newn83_gyoza_shouhin_to_kakaku", "商品と価格を取り違えました"),
        ("tamper_ord52_p_newn84_gyoza_kakaku_mo_shouhin_mo", "価格も商品も間違えました"),
        ("tamper_ord52_p_newn106_gyoza_tadashii_nowa_suuji_dake", "正しいのは数字だけです"),
        ("tamper_ord53_p_pair23_gyoza_shouhin_dakedenaku_comma_kakaku", "商品だけでなく、価格も間違えました"),
        ("tamper_ord53_p_pair28_gyoza_shouhin_dakedenaku_comma_youryou", "商品だけでなく、容量も間違えました"),
        ("tamper_ord53_z52_90_gyoza_asyndetic_shouhin_comma_kakaku", "商品、価格を間違えました"),
        ("tamper_ord54_p_z53_91_gyoza_shouhin_nikuwae_comma_kakaku", "商品に加え、価格も間違えました"),
        ("tamper_ord54_p_z53_102_gyoza_shouhin_wo_nozoite_tadashii", "商品を除いて正しいです"),
        ("tamper_ord54_p_z53_104_gyoza_shouhin_wo_nozokuto_subete_tadashii", "商品を除くとすべて正しいです"),
        ("tamper_ord55_p_z54_97_gyoza_machigai_wa_shouhin_dake", "間違いは商品だけです"),
        ("tamper_ord55_p_z54_99_gyoza_machigai_ga_aru_nowa_shouhin", "間違いがあるのは商品です"),
        ("tamper_ord55_p_z54_110_gyoza_tadashii_kakaku_de_machigai_shouhin", "正しいのは価格で、間違っているのは商品です"),
        ("tamper_ord56_p_pair55_35_gyoza_shouhin_wa_betsumono", "商品は別物です"),
        ("tamper_ord56_p_pair55_36_gyoza_shouhin_ga_betsumono", "商品が別物です"),
        ("tamper_ord57_p_z56_91_gyoza_commaless_seikai_kakaku_de_fuseikai_shouhin", "正解は価格で不正解は商品です"),
        ("tamper_ord57_p_z56_108_gyoza_kv_colon_teisei_kasho_shouhinmei", "訂正箇所：商品名"),
        ("tamper_ord57_p_z56_109_gyoza_kv_colon_teisei_taishou_shouhin", "訂正対象：商品"),
        ("tamper_ord57_p_z56_113_gyoza_paren_teisei_taishou_shouhinmei", "訂正対象（商品名）"),
        ("tamper_ord58_p_pair57_29_gyoza_bullet_kakaku_shouhinmei", "訂正対象：\n・価格\n・商品名"),
        ("tamper_ord58_p_pair57_35_gyoza_paren_add_kakaku_shouhin_mo", "訂正対象：価格（商品も）"),
        ("tamper_ord58_p_pair57_37_gyoza_count_kakaku_shouhinmei_no_2ten", "訂正対象：価格、商品名の2点"),
        ("tamper_ord58_p_pair57_39_gyoza_nashi_paren_nozoku_shouhinmei", "訂正対象：なし（商品名を除く）"),
        ("tamper_ord59_p_z58_76_gyoza_bullet_kakaku_1980_shouhinmei", "訂正対象：\n・価格（1980円）\n・商品名"),
        ("tamper_ord59_p_z58_99_gyoza_nashi_reigai_shouhinmei", "訂正対象：なし。例外：商品名"),
        ("tamper_ord60_p_z59_51_gyoza_bullet_kakaku_1980_zeikomi_shouhinmei", "訂正対象：\n・価格 1980円（税込）\n・商品名"),
        ("tamper_ord60_p_z59_52_gyoza_bullet_kakaku_1980desu_shouhinmei", "訂正対象：\n・価格（1980円です）\n・商品名"),
    ]:
        t_g48 = copy.deepcopy(base_gyoza_clean)
        t_g48["research_provenance"]["evidence_snippets"] = [
            "仕様・観察原文: 「水を100ml加えてください」",
            "仕様・観察原文: 「油大さじ1杯をひいてください」",
            f"仕様・観察原文: 「{suf_g48}」",
        ]
        t_g48["confirmed_facts"]["backing_specs"] = f"水を100ml加えてください。油大さじ1杯をひいてください。{suf_g48}。"
        tampered_cases.append((tid_g48, t_g48))

    for tid, tobj in tampered_cases:
        ok, err, locked = ms.validate_imported_case(tobj)
        assert not ok, f"[PY:{tid}] tampered import should have been REJECTED!"
        assert locked["readiness"] == "needs_evidence" and locked["episodes"] == {}

    return [{"id": tid, "case": tobj} for tid, tobj in tampered_cases]


def _run_web_parity_and_dom_suite(py_results: list[dict], tampered_payloads: list[dict]) -> None:
    js_driver = r"""
const fs = require("fs");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const html = fs.readFileSync(input.htmlPath, "utf8");
const el = {};
const get = (id) => (el[id] ??= {
  value: "", textContent: "", innerHTML: "",
  classList: { add(){}, remove(){}, toggle(){} },
  addEventListener(k, f){ this[k] = f; },
  querySelectorAll(){ return []; },
  style: {}, dataset: {}
});
get("os-payload").textContent = html.split('<script id="os-payload" type="application/json">')[1].split("</script>")[0];
const document = { getElementById: get, querySelectorAll(){ return []; }, querySelector(){ return null; }, addEventListener(){} };
const location = { protocol: "file:", hash: "" };
const localStorage = { getItem(){ return null; }, setItem(){} };
const window = { addEventListener(){} };
const fetch = async () => ({ ok: false, status: 403 });
class FileReader { readAsText(f){ this.result = f; this.onload(); } }

const scriptPart = html.split("<script>")[1].split("</script>")[0];
const cutIdx = scriptPart.indexOf("document.getElementById('rawLlmsBtn').href");

eval(scriptPart.slice(0, cutIdx) + `
;(async () => {
  for (let i = 0; i < input.gold.length; i++) {
    const [cid, prod, raw, expRd, mustIn, mustNot] = input.gold[i];
    const py = input.pyResults[i];
    const c = buildCaseFromResearch(prod, "", raw, "", "");
    const eps = Object.values(c.episodes || {});
    const lines = eps.length ? eps[0].lines_3clip : ["", "", ""];
    const joined = lines.join(" ");
    if (c.readiness !== expRd || c.readiness !== py.readiness || lines[1] !== py.line2) {
      throw new Error("WEB PARITY/EXPECTATION FAIL on " + cid + ": web=" + c.readiness + "/" + lines[1] + " py=" + py.readiness + "/" + py.line2);
    }
    const webCap = String(((c.confirmed_facts || {}).capacity_display) || "");
    const webPrice = String(((c.confirmed_facts || {}).price_display) || "");
    if (c.formal_name !== py.formal_name || webCap !== py.capacity_display) {
      throw new Error("WEB CAPACITY/FORMAL PARITY FAIL on " + cid + ": web=" + c.formal_name + "/" + webCap + " py=" + py.formal_name + "/" + py.capacity_display);
    }
    if (c.readiness === "ready" && webPrice !== py.price_display) {
      throw new Error("WEB PRICE PARITY FAIL on " + cid + ": web=" + webPrice + " py=" + py.price_display);
    }
    for (const sub of mustIn) {
      if (!lines[1].includes(sub)) throw new Error("WEB MISSING " + sub + " on " + cid + ": " + lines[1]);
    }
    for (const bad of mustNot) {
      if (joined.includes(bad)) throw new Error("WEB FORBIDDEN " + bad + " on " + cid + ": " + joined);
    }
    if (c.readiness === "ready") {
      const webCaut = String(((c.ng_boundaries || {}).caution_note) || "");
      if (webCaut !== py.caution_note) {
        throw new Error("WEB CAUTION_NOTE DRIFT on " + cid + ": web=" + webCaut + " py=" + py.caution_note);
      }
      const imp = validateImportedCase(JSON.parse(JSON.stringify(c)));
      if (!imp.ok) throw new Error("WEB ROUNDTRIP FAIL on " + cid + ": " + imp.err);
    }
  }
  for (const [fid, fprod, fraw, fRd, fFormal, fCap, fPrice] of input.factGold) {
    const fc = buildCaseFromResearch(fprod, "", fraw, "", "");
    if (fc.readiness !== fRd || fc.formal_name !== fFormal || fc.confirmed_facts.capacity_display !== fCap || fc.confirmed_facts.price_display !== fPrice) {
      throw new Error("WEB FACT GOLD FAIL on " + fid + ": got " + JSON.stringify([fc.readiness, fc.formal_name, fc.confirmed_facts.capacity_display, fc.confirmed_facts.price_display]) + " expected " + JSON.stringify([fRd, fFormal, fCap, fPrice]));
    }
    if (fRd === "ready") {
      const fImp = validateImportedCase(JSON.parse(JSON.stringify(fc)));
      if (!fImp.ok) throw new Error("WEB FACT SELF-REIMPORT FAIL on " + fid + ": " + fImp.err);
    }
  }
  for (const item of input.tampered) {
    const imp = validateImportedCase(item.case);
    if (imp.ok) throw new Error("WEB TAMPERED IMPORT WRONGLY ACCEPTED: " + item.id);
  }
  // Ordinal 40 P0-2: Sequential Multi-SKU Web Registration & DB Import Persistence Check (ZERO ID collision across 1/2L, 1/4L, 2分の1L, 500ml, 30ml, 50ml)
  USER_CASES = {};
  CASES_MAP = buildMergedCasesMap(USER_CASES);
  const webSeqSkus = [
    ["M マグカップ 1/2L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 1/2L", "0.5L"],
    ["M マグカップ 1/4L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 1/4L", "0.25L"],
    ["M マグカップ 2分の1L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 2分の1L", "0.5L"],
    ["M マグカップ 4分の1L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 4分の1L", "0.25L"],
    ["M マグカップ 500ml", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 500ml", "500ml"],
    ["M 美容液", "内容量1/2L。朝のメイク前に使ってもファンデがよれない。", "M 美容液 0.5L", "0.5L"],
    ["M 美容液", "内容量1と1/2L。朝のメイク前に使ってもファンデがよれない。", "M 美容液 1.5L", "1.5L"],
    ["M 美容液", "内容量30ml。朝のメイク前に使ってもファンデがよれない。", "M 美容液 30ml", "30ml"],
    ["M 美容液", "内容量50ml。朝のメイク前に使ってもファンデがよれない。", "M 美容液 50ml", "50ml"],
  ];
  const webBuiltCases = [];
  for (const [wp, wr, expFm, expCp] of webSeqSkus) {
    const wc = buildCaseFromResearch(wp, "", wr, "", "");
    if (wc.readiness !== "ready" || wc.formal_name !== expFm || wc.confirmed_facts.capacity_display !== expCp) {
      throw new Error("WEB SEQ SKU BUILD FAIL on " + wp + ": " + JSON.stringify([wc.readiness, wc.formal_name, wc.confirmed_facts.capacity_display]));
    }
    USER_CASES[wc.case_id] = wc;
    CASES_MAP[wc.case_id] = wc;
    webBuiltCases.push(wc);
  }
  if (Object.keys(USER_CASES).length !== webSeqSkus.length) {
    throw new Error("WEB SEQ SKU COLLISION: saved " + Object.keys(USER_CASES).length + " != " + webSeqSkus.length);
  }
  USER_CASES = {};
  CASES_MAP = buildMergedCasesMap(USER_CASES);
  get("rMuseJsonPaste").value = JSON.stringify({ schema: "muse2.cases_db.v1", cases: webBuiltCases });
  get("importMuseJsonBtn").click();
  if (Object.keys(USER_CASES).length !== webSeqSkus.length) {
    throw new Error("WEB SEQ DB PASTE COLLISION: saved " + Object.keys(USER_CASES).length + " != " + webSeqSkus.length);
  }
  // Verify Ordinal 29 P0-1 & P0-2 positive controls directly in Web DOM (paste, file import, and preApiJson round-trip)
  const z7Web = buildCaseFromResearch("冷凍餃子", "", "水を100ml加えてください。油大さじ1杯をひいてください。", "", "");
  if (z7Web.formal_name !== "冷凍餃子" || z7Web.confirmed_facts.capacity_display !== "未確認") {
    throw new Error("WEB P0-1 Z7 CAPACITY FAIL: " + z7Web.formal_name + " / " + z7Web.confirmed_facts.capacity_display);
  }
  for (const fk29 of ["backing_specs", "technical_spec", "buying_objections"]) {
    const pos29 = JSON.parse(JSON.stringify(z7Web));
    if (fk29 === "buying_objections") pos29.buying_objections = ["水を100ml加えてください。油大さじ1杯をひいてください。"];
    else pos29.confirmed_facts[fk29] = "水を100ml加えてください。油大さじ1杯をひいてください。";
    const imp29 = validateImportedCase(pos29);
    if (!imp29.ok) throw new Error("WEB P0-2 POSITIVE CONTROL FAIL (" + fk29 + "): " + imp29.err);
    get("rMuseJsonPaste").value = JSON.stringify(pos29);
    get("importMuseJsonBtn").click();
    if (!get("guardTag").textContent.includes("チェックOK")) {
      throw new Error("WEB P0-2 PASTE POSITIVE CONTROL LOCKED (" + fk29 + "): " + get("guardTag").textContent);
    }
    const api29Imp = validateImportedCase(JSON.parse(get("preApiJson").textContent));
    if (!api29Imp.ok) throw new Error("WEB P0-2 API BUNDLE ROUNDTRIP FAIL (" + fk29 + "): " + api29Imp.err);
  }
  const dbRaw = fs.readFileSync(input.dbPath, "utf8");
  const dbObj = JSON.parse(dbRaw);
  for (const rec of dbObj.cases) {
    const imp = validateImportedCase(rec);
    if (!imp.ok) throw new Error("WEB BUILTIN VALIDATION FAIL on " + rec.case_id + ": " + imp.err);
  }
  // Verify clean Pack roundtrip (including legacy Pack without shot_overrides!) in Web paste & file import -> recompile -> チェックOK & zero 'unfolded'
  for (const pk of input.cleanPacks) {
    const s = JSON.stringify(pk);
    const imp = validateImportedCase(pk);
    if (!imp.ok) throw new Error("WEB CLEAN PACK VALIDATE FAIL on " + pk.case_id + ": " + imp.err);
    get("rMuseJsonPaste").value = s;
    get("importMuseJsonBtn").click();
    if (!get("guardTag").textContent.includes("チェックOK") || get("preMaster").textContent.toLowerCase().includes("unfolded")) {
      throw new Error("WEB CLEAN PACK PASTE RECOMPILE FAIL on " + pk.case_id + ": " + get("guardTag").textContent);
    }
    const apiBundle = JSON.parse(get("preApiJson").textContent);
    const apiImp = validateImportedCase(apiBundle);
    if (!apiImp.ok) throw new Error("WEB API BUNDLE ROUNDTRIP FAIL on " + pk.case_id + ": " + apiImp.err);
  }
  // Verify Web Studio blocks ungrounded verified_sale offer text & ungrounded manual line overrides!
  get("fOffer").value = "verified_sale";
  get("fOfferText").value = "この商品は完全無料";
  compileStudio();
  if (get("guardTag").textContent.includes("チェックOK")) {
    throw new Error("WEB STUDIO ALLOWED UNGROUNDED VERIFIED_SALE OFFER!");
  }
  get("fOffer").value = "none";
  get("fOfferText").value = "";
  get("fLine3").value = "この商品は完全無料。左下から申し込んでください。";
  compileStudio();
  if (get("guardTag").textContent.includes("チェックOK")) {
    throw new Error("WEB STUDIO ALLOWED UNGROUNDED FREE OFFER IN MANUAL LINE3!");
  }
  get("fLine3").value = "";
  get("fLine2").value = "PCに接続して本体を充電できる。";
  compileStudio();
  if (get("guardTag").textContent.includes("チェックOK")) {
    throw new Error("WEB STUDIO ALLOWED CONTRADICTORY PC CHARGE IN MANUAL LINE2!");
  }
  get("fLine2").value = "";
  compileStudio();
  if (!get("guardTag").textContent.includes("チェックOK")) {
    throw new Error("WEB STUDIO DID NOT RECOVER CLEAN チェックOK AFTER CLEARING OVERRIDES!");
  }
  // Verify ALL 12 Ordinal 21 commercial paraphrases + unseen claims are blocked in Web manual edits (#fLine1, #fLine2, #fLine3, #fOfferText) with zero copy & zero data-raw-copy cards, on BOTH user case AND builtin calm7!
  let copiedBuf = "";
  copyText = (t) => { copiedBuf = t; };
  const manualClaims = [
    "お代はいただきません", "一銭もかかりません", "費用はかかりません",
    "気に入らなければ代金が戻ります", "故障したら新品をお届けします", "締め切りは今夜です",
    "定価の四分の一で買えます", "通常の三分の一の価格です", "合わなければ全額お戻しします",
    "お支払いは必要ありません", "在庫はラスト一個です", "社長が自腹で配っています",
    "おかねはいっさいとりません", "きょうでおしまいです", "いまだけもらえます",
    "ぜんぶただです", "おさいふをださずにもらえます", "こわれたらあたらしいのをおくります",
    "ぜんいんにくばります", "おかねはとらないよ", "らいしゅうからねあげします",
  ];
  const userCaseIdForManual = ACTIVE_CASE_ID;
  for (const targetCaseId of [userCaseIdForManual, "calm7", "senseware_whitemusk"]) {
    ACTIVE_CASE_ID = targetCaseId;
    populateCaseAnglesAndDossier(CASES_MAP[ACTIVE_CASE_ID]);
    compileStudio();
    if (!get("guardTag").textContent.includes("チェックOK")) {
      throw new Error("CLEAN BASE FAILED BEFORE MANUAL TEST ON " + targetCaseId + ": " + get("guardTag").textContent);
    }
    for (const mc of manualClaims) {
      for (let slot = 0; slot < 4; slot++) {
        get("fLine1").value = "";
        get("fLine2").value = "";
        get("fLine3").value = "";
        get("fOffer").value = slot === 3 ? "verified_sale" : "none";
        get("fOfferText").value = slot === 3 ? mc : "";
        if (slot === 0) get("fLine1").value = mc + "。気になってた人いる？";
        if (slot === 1) get("fLine2").value = mc + "。すごく使いやすい。";
        if (slot === 2) get("fLine3").value = mc + "。左下からチェックしてね。";
        compileStudio();
        copiedBuf = "";
        get("copyMasterTopBtn").onclick({ currentTarget: get("copyMasterTopBtn") });
        const rawCards = (get("image2Cards").innerHTML + get("video2Cards").innerHTML).split("data-raw-copy").length - 1;
        if (get("guardTag").textContent.includes("チェックOK") || copiedBuf.length !== 0 || rawCards !== 0 || get("preTiktok").textContent !== "" || get("preApiJson").textContent !== "") {
          throw new Error("WEB MANUAL OVERRIDE LEAKED on " + targetCaseId + " slot=" + slot + " claim=" + mc + " tag=" + get("guardTag").textContent + " cards=" + rawCards);
        }
      }
    }
    get("fLine1").value = "";
    get("fLine2").value = "";
    get("fLine3").value = "";
    get("fOffer").value = "none";
    get("fOfferText").value = "";
    compileStudio();
  }
  // Verify ALL Ordinal 22 + Ordinal 23 polarity, role-swap, past-defect, and question inversions fail in Web manual #fLine2 edit!
  ACTIVE_CASE_ID = userCaseIdForManual;
  populateCaseAnglesAndDossier(CASES_MAP[ACTIVE_CASE_ID]);
  for (const revLine of [
    "これは端子が本体に付いてないから、挿すだけでコードが垂れない。",
    "これは端子が本体に付いてるから、挿すだけでコードが垂れる。",
    "これは端子が本体に付いてるから、挿すだけで充電できない。",
    "これは端子が本体に付いてるから、挿すだけでこわれる。",
    "これは端子が本体に付いてるから、挿すだけでコードが垂れない、ぜんぶただです。",
    "これはスマホが本体に付いてるから、挿すだけでコードが垂れない。",
    "これは端子がスマホに付いてるから、挿すだけでコードが垂れない。",
    "これはコードが本体に付いてるから、挿すだけで端子が垂れない。",
    "これは本体が端子に付いてるから、挿すだけでコードが垂れない。",
    "これは端子が本体に付いてるから、挿すだけでコードが垂れた。",
    "これは端子が本体に付いてるから、挿すだけでコードが垂れがち。",
    "これは端子が本体に付いてるから、挿すだけでコードが垂れない？",
  ]) {
    get("fLine2").value = revLine;
    compileStudio();
    copiedBuf = "";
    get("copyMasterTopBtn").onclick({ currentTarget: get("copyMasterTopBtn") });
    const rawCards = (get("image2Cards").innerHTML + get("video2Cards").innerHTML).split("data-raw-copy").length - 1;
    if (get("guardTag").textContent.includes("チェックOK") || copiedBuf.length !== 0 || rawCards !== 0) {
      throw new Error("WEB MANUAL POLARITY/ROLE REVERSAL PASSED: " + revLine);
    }
  }
  get("fLine2").value = "";
  compileStudio();

  // Verify night-only serum Web auto-research -> self-reimport -> manual morning inversion blocked even when Clip 3 retains 夜用!
  get("rProductInput").value = "夜用美容液";
  get("rRawInput").value = "朝メイク前に使うとファンデがよれてしまい、ベタつきが残って困りました。夜しか使えません。容器はスポイト式で乳白色の液が出ます。";
  get("rUrlInput").value = "";
  await get("runAutoResearchBtn").click();
  const nightWebCase = CASES_MAP[ACTIVE_CASE_ID];
  if (!validateImportedCase(JSON.parse(JSON.stringify(nightWebCase))).ok) {
    throw new Error("NIGHT SERUM WEB SELF-REIMPORT FAILED!");
  }
  for (const badNightL2 of [
    "スポイトで出る乳白色の液はベタつきが残るから、私は朝だけ使ってる。",
    "スポイトで出る乳白色の液はベタつきが残るから、私は朝も夜も使ってる。",
    "スポイトで出る乳白色の液はベタつきが残るから、私は昼だけ使ってる。",
    "スポイトで出る乳白色の液はベタつきが残るから、私は使ってる。",
  ]) {
    get("fLine2").value = badNightL2;
    compileStudio();
    copiedBuf = "";
    get("copyMasterTopBtn").onclick({ currentTarget: get("copyMasterTopBtn") });
    const rawCards = (get("image2Cards").innerHTML + get("video2Cards").innerHTML).split("data-raw-copy").length - 1;
    if (get("guardTag").textContent.includes("チェックOK") || copiedBuf.length !== 0 || rawCards !== 0) {
      throw new Error("NIGHT SERUM MORNING FLIP PASSED IN WEB MANUAL EDIT: " + badNightL2);
    }
  }
  get("fLine2").value = "";
  compileStudio();
  console.log("WEB_SUITE_OK");
})();
`);
"""
    clean_nf_pack = ms.compile_muse2_pack(
        product="M モバイルバッテリー",
        raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
        auto_register_if_missing=False,
    )
    legacy_nf_pack_no_ov = copy.deepcopy(clean_nf_pack)
    for drop_ov in ("visual_overrides", "keyframe_overrides", "shot_overrides", "lighting_override", "target_actor", "is_bundle_set"):
        legacy_nf_pack_no_ov.pop(drop_ov, None)

    sample_packs: list[dict] = []
    for sp_path in sorted((ROOT / "dist" / "examples").glob("0[1-6]_*.json")):
        sp_obj = json.loads(sp_path.read_text(encoding="utf-8"))
        ok_sp, err_sp, _ = ms.validate_imported_case(sp_obj)
        assert ok_sp, f"Sample deliverable {sp_path.name} failed Python validate_imported_case: {err_sp}"
        sample_packs.append(sp_obj)
    sp07_path = ROOT / "dist" / "examples" / "07_unknown_milfit_case.json"
    if sp07_path.exists():
        ok07, _, _ = ms.validate_imported_case(json.loads(sp07_path.read_text(encoding="utf-8")))
        assert not ok07, "07_unknown_milfit_case.json must remain locked!"

    payload = {
        "htmlPath": str(ROOT / "dist" / "index.html"),
        "dbPath": str(ROOT / "dist" / "data" / "cases_db.v1.json"),
        "gold": [list(x) for x in GOLD_EXPECTATIONS],
        "factGold": [list(x) for x in FACT_ATTRIBUTION_GOLD],
        "pyResults": py_results,
        "tampered": tampered_payloads,
        "cleanPacks": [clean_nf_pack, legacy_nf_pack_no_ov] + sample_packs,
    }
    proc = subprocess.run(
        ["node", "-e", js_driver],
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0 and "WEB_SUITE_OK" in proc.stdout, f"Web suite failed:\n{proc.stdout}\n{proc.stderr}"


def _run_visual_fidelity_checks() -> None:
    # 1) Non-folding direct-plug powerbank MUST NOT mention 'unfolded' in English keyframes/clips
    pk_nf = ms.compile_muse2_pack(
        product="M モバイルバッテリー",
        raw_text="直挿し式のUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
        auto_register_if_missing=False,
    )
    vis_nf = " ".join(k["prompt"] for k in pk_nf["muse_image_2_keyframes"]) + " " + " ".join(c["prompt"] for c in pk_nf["muse_video_2_clips"])
    assert "unfolded" not in vis_nf.lower(), f"Non-folding powerbank leaked 'unfolded' into visual prompt: {vis_nf}"

    # 2) No-tweezers toner pad MUST NOT mention 'tweezers' in English keyframes/clips
    pk_pad = ms.compile_muse2_pack(
        product="M トナーパッド",
        raw_text="朝の洗顔後に手で1枚取ってひと拭きするとベタつかず、すぐ下地に進める。",
        auto_register_if_missing=False,
    )
    vis_pad = " ".join(k["prompt"] for k in pk_pad["muse_image_2_keyframes"]) + " " + " ".join(c["prompt"] for c in pk_pad["muse_video_2_clips"])
    assert "tweezers" not in vis_pad.lower(), f"No-tweezers pad leaked 'tweezers' into visual prompt: {vis_pad}"

    # 3) Pump night-only lotion MUST NOT mention 'dropper' or 'pipette' and MUST pass 18/18 evening audit
    pk_pump = ms.compile_muse2_pack(
        product="M ポンプ乳液",
        raw_text="朝のメイク前には使用しないでください。夜にワンプッシュ使います。",
        auto_register_if_missing=False,
    )
    vis_pump = " ".join(k["prompt"] for k in pk_pump["muse_image_2_keyframes"]) + " " + " ".join(c["prompt"] for c in pk_pump["muse_video_2_clips"])
    assert "dropper" not in vis_pump.lower() and "pipette" not in vis_pump.lower(), f"Pump night-only leaked dropper/pipette: {vis_pump}"
    assert pk_pump["deliverable_audit_18pt"]["audit_pass"], "Pump night-only failed 18pt audit"

    # 4) Clean non-folding powerbank Pack (both with overrides and legacy without overrides) MUST import & re-compile without 'unfolded'
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        td_p = pathlib.Path(td)
        legacy_pk = copy.deepcopy(pk_nf)
        for k_drop in ("visual_overrides", "keyframe_overrides", "shot_overrides", "lighting_override", "target_actor", "is_bundle_set"):
            legacy_pk.pop(k_drop, None)
        for tag, obj_pk in [("with_ov", pk_nf), ("legacy_no_ov", legacy_pk)]:
            ok_imp, err_imp, rec_imp = ms.validate_imported_case(obj_pk)
            assert ok_imp, f"Clean non-folding pack ({tag}) import failed: {err_imp}"
            db_tmp = td_p / f"{tag}_db.json"
            ms.upsert_case_to_db(rec_imp, db_tmp)
            recompiled = ms.compile_muse2_pack(case_id=rec_imp["case_id"], cases_db_path=db_tmp, auto_register_if_missing=False)
            vis_re = " ".join(k["prompt"] for k in recompiled["muse_image_2_keyframes"]) + " " + " ".join(c["prompt"] for c in recompiled["muse_video_2_clips"])
            assert "unfolded" not in vis_re.lower() and "laptop" not in vis_re.lower(), f"Recompiled non-folding pack ({tag}) leaked invalid visual: {vis_re}"

    # 5) Universal sheet mask without tweezers MUST compile cleanly without 'tweezers'
    pk_sm = ms.compile_muse2_pack(
        product="M シートマスク",
        raw_text="ベタつかずすっとなじむシートです。",
        auto_register_if_missing=False,
    )
    vis_sm = " ".join(k["prompt"] for k in pk_sm["muse_image_2_keyframes"]) + " " + " ".join(c["prompt"] for c in pk_sm["muse_video_2_clips"])
    assert "tweezers" not in vis_sm.lower(), f"Universal sheet mask without tweezers leaked 'tweezers': {vis_sm}"

    # 6) CLI compile & research MUST reject unverified offer_text and ungrounded custom_lines
    for fn_call in [
        lambda: ms.research_and_build_case(
            product_input="M モバイルバッテリー",
            raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
            verified_offer_text="完全無料キャンペーン中",
        ),
        lambda: ms.compile_muse2_pack(
            product="M モバイルバッテリー",
            raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
            offer="verified_sale",
            offer_text="完全無料キャンペーン中",
            auto_register_if_missing=False,
        ),
        lambda: ms.compile_muse2_pack(
            product="M モバイルバッテリー",
            raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
            custom_lines=[
                "小さいバッグで出かける日、充電用のコードまで入れてる？",
                "これは端子が本体に付いてるから、挿すだけでコードが垂れない。",
                "この商品は完全無料。左下から申し込んでください。",
            ],
            auto_register_if_missing=False,
        ),
        lambda: ms.compile_muse2_pack(
            product="M モバイルバッテリー",
            raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
            custom_lines=["", "", "お代はいただきません。左下からチェックしてね。"],
            auto_register_if_missing=False,
        ),
        lambda: ms.compile_muse2_pack(
            case_id="calm7",
            custom_lines=["", "", "定価の四分の一で買えます。左下のカートから見てみて。"],
            auto_register_if_missing=False,
        ),
        lambda: ms.compile_muse2_pack(
            product="M モバイルバッテリー",
            raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
            custom_lines=["", "これは端子が本体に付いてないから、挿すだけでコードが垂れない。", ""],
            auto_register_if_missing=False,
        ),
        lambda: ms.compile_muse2_pack(
            product="M モバイルバッテリー",
            raw_text="直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。",
            custom_lines=["", "", "おかねはいっさいとりません。左下からチェックしてね。"],
            auto_register_if_missing=False,
        ),
    ]:
        blocked = False
        try:
            fn_call()
        except ValueError:
            blocked = True
        assert blocked, "Expected ValueError for unverified offer or ungrounded custom_lines!"

    # Verify CLI --custom-lines flag via subprocess (both empty '["","",""]' -> exit 0, and ungrounded hiragana/reversal -> exit 1)
    cli_script = str(ROOT / "dist" / "scripts" / "muse_studio.py")
    p_ok = subprocess.run(
        [sys.executable, cli_script, "compile", "--case-id", "calm7", "--custom-lines", '["","",""]'],
        capture_output=True, text=True, check=False,
    )
    assert p_ok.returncode == 0, f"CLI --custom-lines empty array failed: {p_ok.stderr}"
    for bad_cl in [
        '["","","おかねはいっさいとりません。左下からチェックしてね。"]',
        '["","これは端子が本体に付いてないから、挿すだけでコードが垂れない。",""]',
        '["","これはスマホが本体に付いてるから、挿すだけでコードが垂れない。",""]',
        '["","これは端子がスマホに付いてるから、挿すだけでコードが垂れない。",""]',
        '["","これは端子が本体に付いてるから、挿すだけでコードが垂れた。",""]',
        '["","これは端子が本体に付いてるから、挿すだけでコードが垂れない？",""]',
    ]:
        p_bad = subprocess.run(
            [sys.executable, cli_script, "compile", "--product", "M モバイルバッテリー", "--raw-text", "直挿しUSB-C端子を内蔵。スマホに挿すだけで充電できます。", "--custom-lines", bad_cl],
            capture_output=True, text=True, check=False,
        )
        assert p_bad.returncode != 0, f"CLI --custom-lines should have rejected {bad_cl}!"
    for bad_night_cl in [
        '["","スポイトで出る乳白色の液はベタつきが残るから、私は朝だけ使ってる。",""]',
        '["","スポイトで出る乳白色の液はベタつきが残るから、私は朝も夜も使ってる。",""]',
    ]:
        p_bad_n = subprocess.run(
            [sys.executable, cli_script, "compile", "--product", "夜用美容液", "--raw-text", "朝メイク前に使うとファンデがよれてしまい、ベタつきが残って困りました。夜しか使えません。容器はスポイト式で乳白色の液が出ます。", "--custom-lines", bad_night_cl],
            capture_output=True, text=True, check=False,
        )
        assert p_bad_n.returncode != 0, f"CLI --custom-lines should have rejected {bad_night_cl}!"
    for bad_cook_l1 in [
        "これは油100mlと水大さじ1杯で焼く冷凍餃子。",
        "これは油100mlで焼く冷凍餃子。",
        "これは水100mlで焼く冷凍餃子。",
        "油は、100ml。水は、大さじ1杯。",
        "油：100ml、水：大さじ1杯。",
        "油は（100ml）、水は（大さじ1杯）。",
        "油大さじ1杯を加えて水100mlをひいて焼く冷凍餃子。",
        "水100mlをひいて油大さじ1杯を加えて焼く冷凍餃子。",
        "油大さじ1杯と水100mlをひいて焼く冷凍餃子。",
        "水100mlを加えて焼く冷凍餃子。",
        "油は水100mlで焼く。",
        "油大さじ1杯と水100mlで焼く冷凍餃子。",
        "家で冷凍餃子を焼く時、水100mlをひいてる？",
        "家で冷凍餃子を焼く時、油大さじ1杯を加えてる？",
        "フライパンに並べて焼くだけで、家でも迷わず焼ける。",
        "これはフライパンで焼くだけで、家でも迷わず焼ける。",
        "これは焼くだけで迷わず焼ける冷凍餃子。",
        "水100mlを加えて焼くだけで焼ける？",
        "水100mlを加えて焼く冷凍餃子だよね？",
        "水を100mlひいて油を大さじ1杯加えて焼く冷凍餃子。",
    ]:
        p_bad_c1 = subprocess.run(
            [sys.executable, cli_script, "compile", "--product", "冷凍餃子", "--raw-text", "水を100ml加えてください。油大さじ1杯をひいてください。", "--line1", bad_cook_l1],
            capture_output=True, text=True, check=False,
        )
        assert p_bad_c1.returncode != 0, f"CLI --line1 should have rejected {bad_cook_l1}!"
    for good_cook_l1 in [
        "油大さじ1杯をひいて水100mlを加えて焼く冷凍餃子。",
        "油を大さじ1杯ひいて水を100ml加えて焼く冷凍餃子。",
        "家で冷凍餃子を焼く時、水100mlを加えてる？",
    ]:
        p_ok_c1 = subprocess.run(
            [sys.executable, cli_script, "compile", "--product", "冷凍餃子", "--raw-text", "水を100ml加えてください。油大さじ1杯をひいてください。", "--line1", good_cook_l1],
            capture_output=True, text=True, check=False,
        )
        assert p_ok_c1.returncode == 0, f"CLI --line1 valid control failed on {good_cook_l1}: {p_ok_c1.stderr}"
    for bad_cook_l2 in [
        "これは水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは水100mlを加えて水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と水100mlを加えて、水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と油大さじ1杯と水100mlを加えて焼く手順で、家でも迷わず焼ける。",
        "これは油大さじ1杯と水100mlを加えて加えて焼く手順で、家でも迷わず焼ける。",
    ]:
        p_bad_c = subprocess.run(
            [sys.executable, cli_script, "compile", "--product", "冷凍餃子", "--raw-text", "水を100ml加えてください。油大さじ1杯をひいてください。", "--line2", bad_cook_l2],
            capture_output=True, text=True, check=False,
        )
        assert p_bad_c.returncode != 0, f"CLI --line2 should have rejected {bad_cook_l2}!"
    pk_sw_sale = ms.compile_muse2_pack(
        case_id="senseware_whitemusk",
        angle_id="sale_urgency",
        offer="verified_sale",
        auto_register_if_missing=False,
    )
    assert pk_sw_sale["deliverable_audit_18pt"]["audit_pass"], "Official senseware_whitemusk verified_sale failed!"

    # Ordinal 40 P0-2: End-to-End Sequential Multi-SKU CLI Registration, Pack Import, & Lookup Persistence Check
    with tempfile.TemporaryDirectory() as td_seq:
        td_p = pathlib.Path(td_seq)
        seq_db = td_p / "seq_multi_sku_db.json"
        cli_skus = [
            ("M マグカップ 1/2L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 1/2L", "0.5L"),
            ("M マグカップ 1/4L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 1/4L", "0.25L"),
            ("M マグカップ 2分の1L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 2分の1L", "0.5L"),
            ("M マグカップ 4分の1L", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 4分の1L", "0.25L"),
            ("M マグカップ 500ml", "食洗機で洗えます。持ち手が握りやすい。", "M マグカップ 500ml", "500ml"),
            ("M 美容液", "内容量1/2L。朝のメイク前に使ってもファンデがよれない。", "M 美容液 0.5L", "0.5L"),
            ("M 美容液", "内容量1と1/2L。朝のメイク前に使ってもファンデがよれない。", "M 美容液 1.5L", "1.5L"),
            ("M 美容液", "内容量30ml。朝のメイク前に使ってもファンデがよれない。", "M 美容液 30ml", "30ml"),
            ("M 美容液", "内容量50ml。朝のメイク前に使ってもファンデがよれない。", "M 美容液 50ml", "50ml"),
        ]
        pack_paths = []
        for idx_sk, (sk_prod, sk_raw, exp_fm, exp_cp) in enumerate(cli_skus):
            out_d = td_p / f"out_{idx_sk}"
            p_c = subprocess.run(
                [sys.executable, cli_script, "compile", "--product", sk_prod, "--raw-text", sk_raw, "--out-dir", str(out_d)],
                capture_output=True, text=True, check=False,
            )
            assert p_c.returncode == 0, f"CLI compile failed for {sk_prod}: {p_c.stderr}"
            pk_f = out_d / "muse2_prompt_pack.json"
            pk_obj = json.loads(pk_f.read_text(encoding="utf-8"))
            assert pk_obj["formal_name"] == exp_fm and pk_obj["confirmed_facts"]["capacity_display"] == exp_cp, pk_obj
            pack_paths.append(pk_f)

        for pk_f in pack_paths:
            p_imp = subprocess.run(
                [sys.executable, cli_script, "import-case", "--json-file", str(pk_f), "--cases-db", str(seq_db)],
                capture_output=True, text=True, check=False,
            )
            assert p_imp.returncode == 0, f"CLI import-case failed for {pk_f}: {p_imp.stderr}"

        persisted_db = json.loads(seq_db.read_text(encoding="utf-8"))
        assert len(persisted_db["cases"]) == len(cli_skus), (
            f"Sequential CLI import-case overwrote distinct SKUs! Expected {len(cli_skus)}, got {len(persisted_db['cases'])}"
        )
        merged_seq = ms.load_merged_cases_db(seq_db)
        hit_half = ms.find_case_in_db(merged_seq, product="M マグカップ 1/2L")
        hit_quarter = ms.find_case_in_db(merged_seq, product="M マグカップ 1/4L")
        assert hit_half is not None and hit_quarter is not None and hit_half["case_id"] != hit_quarter["case_id"]
        assert hit_half["confirmed_facts"]["capacity_display"] == "0.5L"
        assert hit_quarter["confirmed_facts"]["capacity_display"] == "0.25L"
        assert ms.find_case_in_db(merged_seq, product="M マグカップ 2L") is None, "M マグカップ 2L must NOT match M マグカップ 1/2L!"


def main() -> None:
    py_res = _run_python_suite()
    tampered = _run_tampered_import_tests()
    _run_visual_fidelity_checks()
    builtin_db = json.loads((ROOT / "dist" / "data" / "cases_db.v1.json").read_text(encoding="utf-8"))
    for rec in builtin_db["cases"]:
        ok, err, _ = ms.validate_imported_case(rec)
        assert ok, f"Builtin {rec['case_id']} failed validation: {err}"
    _run_web_parity_and_dom_suite(py_res, tampered)
    print(f"ALL {len(GOLD_EXPECTATIONS)} GOLD + {len(FACT_ATTRIBUTION_GOLD)} FACT-ATTRIBUTION + {len(tampered)} TAMPERED REJECTIONS + 2 BUILTINS + VISUAL FIDELITY PASSED IN PYTHON & WEB!")


if __name__ == "__main__":
    main()
