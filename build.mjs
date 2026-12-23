import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CONTENT_DIR = path.join(__dirname, 'content');
const DIST_DIR = path.join(__dirname, 'dist');
const TOKENS_PATH = path.join(__dirname, '.hallmark', 'tokens.css');

const args = process.argv.slice(2);
const baseUrlIdx = args.indexOf('--base-url');
const BASE_URL = (baseUrlIdx !== -1 && args[baseUrlIdx + 1]
  ? args[baseUrlIdx + 1]
  : 'https://fukushima-cyber.github.io/tiktok-shop-ai-os'
).replace(/\/+$/, '');

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

function copyDir(src, dest) {
  ensureDir(dest);
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name === '__pycache__' || entry.name === '.DS_Store') continue;
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      copyDir(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

function readContent(relPath) {
  return fs.readFileSync(path.join(CONTENT_DIR, relPath), 'utf8');
}

function stripEmoji(str) {
  return String(str || '')
    .replace(/[\p{Extended_Pictographic}\p{Emoji_Modifier}\uFE0F\u200D]/gu, '')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

function cleanDigestText(str, maxLen) {
  let s = stripEmoji(str).replace(/\s+/g, ' ').trim();
  const pairs = [
    ['『', '』'],
    ['「', '」'],
    ['【', '】'],
    ['（', '）'],
    ['(', ')'],
    ['[', ']'],
  ];
  function stripUnclosedTail(txt, minRatio) {
    let out = txt;
    for (const [openCh, closeCh] of pairs) {
      const lastOpen = out.lastIndexOf(openCh);
      const lastClose = out.lastIndexOf(closeCh);
      if (lastOpen > lastClose && lastOpen >= Math.floor(out.length * minRatio)) {
        out = out.slice(0, lastOpen).replace(/[、,／/|→\s]+$/u, '').trim();
      }
    }
    return out;
  }

  if (s.length <= maxLen) {
    return stripUnclosedTail(s, 0.35);
  }
  let sub = stripUnclosedTail(s.slice(0, maxLen), 0.35);

  const minCut = Math.floor(maxLen * 0.55);
  let bestCut = -1;
  let keepChar = false;
  const closers = new Set(['。', '！', '!', '？', '?', '』', '」', '】', '）', ')', ']']);
  const dividers = new Set(['／', '/', '｜', '|', '→', '、', ',', ' ']);
  for (let i = sub.length - 1; i >= minCut; i--) {
    const ch = sub[i];
    if (closers.has(ch)) {
      bestCut = i + 1;
      keepChar = true;
      break;
    }
    if (dividers.has(ch)) {
      bestCut = i;
      keepChar = false;
      break;
    }
  }
  if (bestCut > 0) {
    sub = sub.slice(0, bestCut).replace(/\s+(?:[0-9]+\)|[①-⑨])$/u, '').trim();
    return keepChar ? sub : sub + '…';
  }
  return sub.replace(/\s+(?:[0-9]+\)|[①-⑨])$/u, '').replace(/[、,／/|→\s]+$/u, '') + '…';
}

// 1. Copy all content/ files to dist/ so every existing and new URL path stays 100% live
fs.rmSync(DIST_DIR, { recursive: true, force: true });
copyDir(CONTENT_DIR, DIST_DIR);
fs.writeFileSync(path.join(DIST_DIR, '.nojekyll'), '');

// 2. Load structured JSON brains, live Monid DB feed & live Google Drive asset catalog
const liveDb = JSON.parse(readContent('data/winning_hooks_live.v1.json'));
const driveAssets = JSON.parse(readContent('data/drive_assets_live.v1.json'));
const tokensCss = fs.readFileSync(TOKENS_PATH, 'utf8');

const cleanEntries = (liveDb.entries || []).map((e) => ({
  ...e,
  hook_text: cleanDigestText(e.hook_text, 140),
  caption_excerpt: cleanDigestText(e.caption_excerpt, 140),
  transcript_excerpt: cleanDigestText(e.transcript_excerpt, 220),
  why_it_worked: cleanDigestText(e.why_it_worked, 230),
  reusable_blueprint: cleanDigestText(e.reusable_blueprint, 230),
}));

// 3. Build compact Clean Live Monid Digest and inject directly into dist/llms.txt
function buildLiveMonidDigestMarkdown() {
  const ratios = (liveDb.same_account_ab_pairs || []).map((p) => Number(p.vpd_ratio || 0)).filter((n) => n > 0);
  const ratioSpan = ratios.length > 0
    ? `${Math.round(Math.min(...ratios))}倍〜${Math.round(Math.max(...ratios))}倍差`
    : '同一投稿者比較';

  const lines = [
    '',
    '---',
    '',
    `## 5. 本日同期の共有素材ドライブ ＆ クリーンMonid勝ち動画ダイジェスト（同期: ${liveDb.synced_at}）`,
    '',
    `### 5-0. 共有素材ドライブ（Google Drive：TTSオートフロー）直結カタログ（同期: ${driveAssets.synced_at}）`,
    `- 親フォルダ（ログイン不要）：\`${driveAssets.parent_folder_url}\` ／ 全商品一覧MD直DL：\`${driveAssets.master_index_download_url}\``,
    `- 構造化JSON：\`${BASE_URL}/data/drive_assets_live.v1.json\`（※『参考動画』フォルダ内の他人の投稿は映像流用厳禁。HDR HLG素材はSDR bt709へ色変換する）`,
  ];

  for (const dp of driveAssets.usable_products || []) {
    const cnts = [];
    if (dp.image_count) cnts.push(`基準静止画${dp.image_count}枚`);
    if (dp.first_party_video_count) cnts.push(`自社動画${dp.first_party_video_count}本`);
    if (dp.red_video_count) cnts.push(`RED条件付${dp.red_video_count}本`);
    const anchorUrl = (dp.primary_anchor_asset && dp.primary_anchor_asset.download_url) || dp.folder_url;
    lines.push(
      `- **${dp.display_name}**（${cnts.join('＋')}）：直DL \`${anchorUrl}\` ｜ 注意：${cleanDigestText(dp.ng_summary, 70)}`
    );
  }

  lines.push(
    '',
    `- Monid集計母数：累計収集 ${liveDb.stats.total_collected_videos.toLocaleString()}本 ／ 直近30日好調 ${liveDb.stats.active_30d_winners.toLocaleString()}本 ／ 掲載 ${cleanEntries.length}本（解析済みなどから選択・最新投稿 ${liveDb.stats.latest_entry_posted_at}・適法性は未確認）`,
    '- 使い方：商品名だけ差し替える「横転」は厳禁。下の実物から「1シーン目の役割（STOP/PAYOFF/CHOOSE）・感情の動かし方・秒割り密度」だけをスワイプして自商材の生口コミへ転写すること。',
    '',
    '### 5-1. 福島式クリーン4型（T1〜T4）の掲載実例'
  );

  for (const v of liveDb.vessels || []) {
    const topForVessel = cleanEntries.filter((e) => e.vessel_id === v.id).slice(0, 2);
    lines.push(`\n#### [${v.code}] ${v.name}（${v.duration_guide}）`);
    for (const item of topForVessel) {
      const dur = item.duration_sec ? `${item.duration_sec}s` : '-';
      const bp = item.reusable_blueprint ? ` ｜ 骨格: ${cleanDigestText(item.reusable_blueprint, 90)}` : '';
      lines.push(
        `- @${item.handle}（${Number(item.views_per_day).toLocaleString()}再生/日・${dur}・${item.category}）：「${cleanDigestText(item.hook_text || item.caption_excerpt, 85)}」${bp}`
      );
    }
  }

  lines.push(`\n### 5-2. 同一投稿者・クリーン天然A/Bペア（${ratioSpan}）の比較`);
  for (const p of (liveDb.same_account_ab_pairs || []).slice(0, 6)) {
    const winHook = cleanDigestText(p.win.hook || '0秒実演直撃', 72);
    lines.push(
      `- @${p.handle}（日次再生 ${p.vpd_ratio}倍差）：勝ち「${winHook}」（${Number(p.win.views_per_day).toLocaleString()}/日） vs 負け「${cleanDigestText(p.lose.hook || '説明・告知先行', 52)}」（${Number(p.lose.views_per_day).toLocaleString()}/日） → ${cleanDigestText(p.key_diff || '最初の主張を画で確かめられるまでの秒数差', 88)}`
    );
  }

  lines.push(
    '\n### 5-3. 詳細データ＆公式OSS/Secure VMツール参照先',
    `- 共有素材ドライブ（TTSオートフロー）直DLカタログJSON: \`${BASE_URL}/data/drive_assets_live.v1.json\``,
    `- クリーン勝ち動画${cleanEntries.length}本＆A/BペアJSON: \`${BASE_URL}/data/winning_hooks_live.v1.json\``,
    `- 福島式4段階エンジン＆クリーン4型JSON: \`${BASE_URL}/data/vessels_and_prompts.v1.json\``,
    `- Muse Secure VM 常駐スキル1行導入: \`${BASE_URL}/scripts/install_muse_skill.sh\``,
    `- Muse Secure VM FFmpeg動画フィニッシャー: \`${BASE_URL}/scripts/muse_vm_finisher.py\``,
    `- 公式 Meta OSS (Muse Spark Open) / Meta Model API ランナー: \`${BASE_URL}/scripts/muse_oss_runner.py\``,
    ''
  );
  return lines.join('\n');
}

const rawLlms = readContent('llms.txt');
const expandedLlms = rawLlms
  .replace(
    /`\.\/((?:core|skills|scripts|data|cases|index|templates|patterns|muse)\/[^`]+)`/g,
    (_, p) => `\`${BASE_URL}/${p}\``
  )
  .replace(
    /<!-- LIVE_MONID_DIGEST_START -->[\s\S]*?<!-- LIVE_MONID_DIGEST_END -->/,
    buildLiveMonidDigestMarkdown()
  );
fs.writeFileSync(path.join(DIST_DIR, 'llms.txt'), expandedLlms, 'utf8');

const SAMPLE_FINISHER_JSON = JSON.stringify(
  {
    product: '端子一体型モバイルバッテリー',
    format: 'T2',
    speed: 1.15,
    trim_tail_sec: 0.45,
    jet_cut: true,
    burn_subtitles: true,
    cta_arrow_from_sec: 10.6,
    tts_pronunciations: { Anker: 'アンカー' },
    caption: '#PR 駅の改札前でコード忘れた絶望がこれで終わった。薄めケースならそのまま直挿しできる #モバイルバッテリー #ガジェット #TikTokショップ',
    subtitles: [
      { start: 0.0, end: 1.3, text: '駅の改札前で\n充電2%', accent: '充電2%', accent_color: 'yellow' },
      { start: 1.3, end: 2.7, text: 'コードだけ忘れた\nあの絶望', accent: 'あの絶望', accent_color: 'pink', anim: 'stagger' },
      { start: 2.7, end: 3.9, text: '端子一体型に\n変えてから', accent: '端子一体型', accent_color: 'yellow' },
      { start: 3.9, end: 5.0, text: '一生終わった', accent: '一生終わった', accent_color: 'cyan' },
      { start: 5.0, end: 6.3, text: '薄めのケースなら\nそのまま直挿し', accent: 'そのまま', accent_color: 'cyan' },
      { start: 6.3, end: 7.5, text: '奥までカチッと\n気持ちよく挿さる', accent: 'カチッと', accent_color: 'yellow' },
      { start: 7.5, end: 8.9, text: '分厚いケースだけ\n正直きついけど', style: 'mincho_editorial', accent: '正直きつい', angle: -3.5 },
      { start: 8.9, end: 10.1, text: '普段の外出は\nカバンが激軽', accent: '激軽', accent_color: 'pink' },
      { start: 10.1, end: 11.8, text: 'ありがとうAnker', accent: 'Anker', accent_color: 'yellow', position: 'upper', tts_text: 'ありがとう アンカー' },
    ],
  },
  null,
  2
);

const abRatios = (liveDb.same_account_ab_pairs || []).map((p) => Number(p.vpd_ratio || 0)).filter((n) => n > 0);
const abMaxRatioLabel = abRatios.length > 0 ? `最大${Math.round(Math.max(...abRatios))}倍差` : '同一投稿者比較';
const abSpanLabel = abRatios.length > 0
  ? `${Math.round(Math.min(...abRatios))}倍〜${Math.round(Math.max(...abRatios))}倍`
  : '大きく';

const DOC_FEEDS = [
  {
    id: 'llms',
    title: '1URL自己完結マスター外部脳（llms.txt / v9.2 3手順ガイド＆素材ドライブ直結）',
    path: 'llms.txt',
    role: '初心者おまかせ自動運転、共有素材ドライブ直DL目録、福島式4段階台本エンジン、クリーン4型、48時間改善を1ファイルに集約',
    format: 'Plain Text / Markdown',
    raw: expandedLlms,
  },
  {
    id: 'drive-assets',
    title: `共有素材ドライブ（TTSオートフロー）自動同期カタログ（実素材${(driveAssets.usable_products || []).length}商材＋共通素材）`,
    path: 'data/drive_assets_live.v1.json',
    role: 'Google Drive親フォルダ（1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW）から使える自社素材と基準写真の直DLリンクを自動抽出（参考動画は除外）',
    format: 'JSON',
    raw: readContent('data/drive_assets_live.v1.json'),
  },
  {
    id: 'winning-hooks',
    title: `クリーンMonid勝ち動画図鑑${cleanEntries.length}本＆A/BペアJSON（適法性は未確認）`,
    path: 'data/winning_hooks_live.v1.json',
    role: `収集した動画のうち、解析済みなどから選んだ${cleanEntries.length}本（最新の投稿日 ${liveDb.stats.latest_entry_posted_at}）。登録語句に一致した${liveDb.stats.purged_non_compliant_candidates}件は掲載から外しています`,
    format: 'JSON',
    raw: JSON.stringify({ ...liveDb, entries: liveDb.entries.slice(0, 6) }, null, 2) + `\n// ... 全${cleanEntries.length}本収録（生ファイルを参照）`,
  },
  {
    id: 'vessels-spec',
    title: '福島式・構成＆台本4段階エンジン・クリーン4型・実売PDCA仕様',
    path: 'data/vessels_and_prompts.v1.json',
    role: '視聴直前の頭の中、疑問会話順プロットと感情起伏、原稿執筆規則、敵対的選抜の構造定義',
    format: 'JSON',
    raw: readContent('data/vessels_and_prompts.v1.json'),
  },
  {
    id: 'space-app',
    title: 'Muse Space固定アプリ＆単発起動・Secure VM導入ガイド',
    path: 'muse/SPACE_APP.md',
    role: '1URL起動プロンプト、Muse Secure VM常駐スキル導入、公式OSS（Muse Spark Open / api.meta.ai）連携手順',
    format: 'Markdown',
    raw: readContent('muse/SPACE_APP.md'),
  },
  {
    id: 'script-handbook',
    title: '福島式・短尺構成＆台本プレイブック（Muse用）',
    path: 'muse/SCRIPT_HANDBOOK.md',
    role: 'プロットと原稿の分離、クリーン4型、公式Muse Video 2人物名ロックと10秒連結、仕上げデータ秒数規則',
    format: 'Markdown',
    raw: readContent('muse/SCRIPT_HANDBOOK.md'),
  },
  {
    id: 'muse-vm-finisher',
    title: 'Muse Secure VM 用 Pillow＋FFmpeg 完成動画フィニッシャー',
    path: 'scripts/muse_vm_finisher.py',
    role: 'MuseクラウドLinux VM内で無音トリム、倍速、中央息継ぎテロップ、強調帯、左下矢印を合成しMP4を直接出力',
    format: 'Python (OSS Tool)',
    raw: readContent('scripts/muse_vm_finisher.py'),
  },
  {
    id: 'muse-oss-runner',
    title: '公式 Meta OSS (meta-oss-cookbook) / Meta Model API ランナー',
    path: 'scripts/muse_oss_runner.py',
    role: 'セルフホスト Muse Spark Open (SGLang/vLLM) および api.meta.ai/v1 (muse-spark / muse-image-2 / muse-video-2) 直結実行器',
    format: 'Python (OSS Tool)',
    raw: readContent('scripts/muse_oss_runner.py'),
  },
  {
    id: 'prompt-brain',
    title: 'Muse Image 2 / Video 2 光学10原則＆12症状リペア辞書',
    path: 'data/muse2_prompt_brain.v1.json',
    role: 'ラベル崩れ、容器変形、指破綻、モーフ、語尾切れ、BGM混入の修復オペレータ',
    format: 'JSON',
    raw: readContent('data/muse2_prompt_brain.v1.json'),
  },
  {
    id: 'cases-db',
    title: '検証済みサンプル案件ドシエ（クリーン4型・会話順プロット見本）',
    path: 'data/cases_db.v1.json',
    role: 'カームセブンとセンスウェアの口コミ3軸抽出から会話順プロット、完成台本までの実例',
    format: 'JSON',
    raw: readContent('data/cases_db.v1.json'),
  },
];

const clientPayload = {
  baseUrl: BASE_URL,
  builtAt: new Date().toISOString().slice(0, 10),
  syncedAt: liveDb.synced_at,
  driveAssets,
  stats: liveDb.stats,
  vessels: liveDb.vessels,
  entries: cleanEntries,
  sameAccountPairs: liveDb.same_account_ab_pairs || [],
  sampleFinisherJson: SAMPLE_FINISHER_JSON,
  feeds: DOC_FEEDS,
};

const safePayloadJson = JSON.stringify(clientPayload).replace(/</g, '\\u003c');

const html = `<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>TikTok Shop 動画メーカー（v9.2 はじめてでも3手順で完成・Meta Muse連携）</title>
  <meta name="description" content="知識ゼロでも説明不要の3手順。商品名を入れるだけで無料AIのMeta Museが口コミ調査から台本作成と動画生成まで自動実行し、この画面でテロップと矢印入りの完成動画をそのまま保存できます。">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700&family=Geist+Mono:wght@400;500&family=Geist:wght@400;600;700&display=swap" rel="stylesheet">
  <style>
${tokensCss}
    *, *::before, *::after { box-sizing: border-box; }
    html { overflow-x: clip; scroll-behavior: smooth; }
    body {
      overflow-x: clip;
      margin: 0;
      background-color: var(--color-paper);
      color: var(--color-ink);
      font-family: var(--font-body);
      font-size: var(--text-base);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
      padding-bottom: max(var(--space-2xl), env(safe-area-inset-bottom));
    }

    .tnum { font-variant-numeric: tabular-nums; }
    .mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }

    :focus { outline: none; }
    :focus-visible {
      outline: 2px solid var(--color-focus);
      outline-offset: 2px;
    }

    a {
      color: var(--color-ink);
      text-decoration-thickness: 1px;
      text-underline-offset: 3px;
    }
    @media (hover: hover) and (pointer: fine) {
      a:hover { color: var(--color-accent); }
    }

    .page-shell {
      max-width: 78rem;
      margin-inline: auto;
      padding-inline: var(--page-gutter);
    }

    /* N1b · Canonical SaaS three-section top bar */
    .top-nav {
      position: sticky;
      top: 0;
      z-index: var(--z-sticky);
      background-color: var(--color-surface);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .top-nav-inner {
      max-width: 78rem;
      margin-inline: auto;
      padding-inline: var(--page-gutter);
      min-height: 3.75rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
    }
    @media (min-width: 58rem) {
      .top-nav-inner {
        display: grid;
        grid-template-columns: 1fr auto 1fr;
      }
    }
    .nav-brand {
      justify-self: start;
      font-family: var(--font-wordmark);
      font-weight: 700;
      font-size: var(--text-base);
      letter-spacing: -0.015em;
      color: var(--color-ink);
      text-decoration: none;
      white-space: nowrap;
      min-height: 2.75rem;
      display: inline-flex;
      align-items: center;
    }
    @media (min-width: 40rem) {
      .nav-brand { font-size: var(--text-md); }
    }
    .nav-center {
      display: none;
      align-items: center;
      gap: var(--space-xs);
      justify-self: center;
    }
    @media (min-width: 58rem) {
      .nav-center { display: flex; }
    }
    .nav-link {
      display: inline-flex;
      align-items: center;
      min-height: 2.75rem;
      padding-inline: var(--space-sm);
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink-2);
      text-decoration: none;
      white-space: nowrap;
      border-radius: var(--radius-pill);
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .nav-link:hover {
        background-color: var(--color-paper-2);
        color: var(--color-ink);
      }
    }
    .nav-right {
      justify-self: end;
      display: flex;
      align-items: center;
      gap: var(--space-xs);
    }

    /* Buttons — single-line pill affordances (modern-minimal Coral) */
    .btn-primary, .btn-outline, .btn-accent {
      appearance: none;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: var(--space-xs);
      min-height: 2.75rem;
      padding-inline: var(--space-md);
      font-family: var(--font-body);
      font-size: var(--text-sm);
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      text-decoration: none;
      cursor: pointer;
      border-radius: var(--radius-pill);
      border: 1px solid var(--color-ink);
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out), transform var(--dur-micro) var(--ease-out);
    }
    @media (pointer: coarse) {
      .btn-primary, .btn-outline, .btn-accent { min-height: 3rem; }
    }
    .btn-primary {
      background-color: var(--color-ink);
      color: var(--color-paper);
      border-color: var(--color-ink);
    }
    .btn-accent {
      background-color: var(--color-accent);
      color: var(--color-accent-ink);
      border-color: var(--color-accent);
    }
    .btn-outline {
      background-color: var(--color-surface);
      color: var(--color-ink);
      border-color: var(--color-rule-2);
    }
    .btn-nav-compact {
      padding-inline: var(--space-sm);
      font-size: var(--text-xs);
    }
    @media (min-width: 26rem) {
      .btn-nav-compact {
        padding-inline: var(--space-md);
        font-size: var(--text-sm);
      }
    }
    @media (hover: hover) and (pointer: fine) {
      .btn-primary:hover:not(:disabled) {
        background-color: var(--color-ink-2);
        color: var(--color-paper);
        transform: translateY(-1px);
      }
      .btn-accent:hover:not(:disabled) {
        background-color: var(--color-accent-hover);
        color: var(--color-accent-ink);
        transform: translateY(-1px);
      }
      .btn-outline:hover:not(:disabled) {
        background-color: var(--color-paper-2);
        border-color: var(--color-ink);
        transform: translateY(-1px);
      }
    }
    .btn-primary:active, .btn-accent:active, .btn-outline:active {
      transform: translateY(0);
    }

    /* Two-column modern-minimal Hero + Live 3-Step Overview (padding-bottom >= 1.3x padding-top) */
    .hero-intro {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-lg);
      padding-top: var(--space-lg);
      padding-bottom: var(--space-xl);
    }
    @media (min-width: 58rem) {
      .hero-intro {
        grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
        gap: var(--space-2xl);
        align-items: end;
      }
    }
    .hero-title {
      margin: 0 0 var(--space-sm);
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-display);
      line-height: 1.18;
      letter-spacing: -0.025em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .hero-lede {
      margin: 0;
      max-width: 60ch;
      font-size: var(--text-base);
      color: var(--color-ink-2);
    }
    .hero-reassure {
      padding: var(--space-md);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      display: grid;
      gap: var(--space-xs);
    }
    .hero-reassure-title {
      margin: 0;
      font-size: var(--text-sm);
      font-weight: 700;
      color: var(--color-ink);
    }
    .hero-reassure-list {
      margin: 0;
      padding-left: var(--space-lg);
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      display: grid;
      gap: var(--space-3xs);
    }

    /* Mode Switcher (New Video vs 2-Day Improvement) */
    .mode-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      padding-block: var(--space-sm);
      margin-bottom: var(--space-md);
      border-top: var(--rule-hair) solid var(--color-rule);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .mode-tabs {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-2xs);
      padding: var(--space-3xs);
      background-color: var(--color-paper-2);
      border-radius: var(--radius-pill);
    }
    .tab-btn {
      appearance: none;
      background: transparent;
      color: var(--color-ink-2);
      border: 0;
      border-radius: var(--radius-pill);
      min-height: 2.75rem;
      padding-inline: var(--space-md);
      font-family: var(--font-body);
      font-size: var(--text-sm);
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
    }
    .tab-btn[aria-selected="true"] {
      background-color: var(--color-ink);
      color: var(--color-paper);
    }
    @media (hover: hover) and (pointer: fine) {
      .tab-btn:not([aria-selected="true"]):hover {
        color: var(--color-ink);
      }
    }
    .mode-bar-note {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-muted);
    }

    /* Digital Agency Step Navigation / Stepper */
    .stepper-nav {
      margin-bottom: var(--space-xl);
    }
    .stepper-list {
      list-style: none;
      margin: 0;
      padding: 0;
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xs);
    }
    @media (min-width: 50rem) {
      .stepper-list {
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: var(--space-sm);
      }
    }
    .stepper-link {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      min-height: 3.5rem;
      padding: var(--space-sm) var(--space-md);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      text-decoration: none;
      transition: border-color var(--dur-micro) var(--ease-out), background-color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .stepper-link:hover {
        border-color: var(--color-ink);
        color: var(--color-ink);
      }
    }
    .stepper-item[data-step-state="current"] .stepper-link {
      border-color: var(--color-ink);
      background-color: var(--color-surface);
    }
    .stepper-item[data-step-state="done"] .stepper-link {
      background-color: var(--color-ok-tint);
      border-color: var(--color-ok);
    }
    .stepper-left {
      display: flex;
      align-items: center;
      gap: var(--space-sm);
      min-width: 0;
    }
    .stepper-num {
      flex-shrink: 0;
      width: 2rem;
      height: 2rem;
      border-radius: var(--radius-pill);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      font-weight: 500;
      background-color: var(--color-paper-2);
      color: var(--color-ink);
    }
    .stepper-item[data-step-state="current"] .stepper-num {
      background-color: var(--color-accent);
      color: var(--color-accent-ink);
    }
    .stepper-item[data-step-state="done"] .stepper-num {
      background-color: var(--color-ok);
      color: var(--color-paper);
    }
    .stepper-label-group {
      display: grid;
      min-width: 0;
    }
    .stepper-title {
      font-size: var(--text-sm);
      font-weight: 700;
      color: var(--color-ink);
      line-height: 1.25;
    }
    .stepper-time {
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .stepper-badge {
      flex-shrink: 0;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      font-weight: 500;
      padding: var(--space-3xs) var(--space-xs);
      border-radius: var(--radius-pill);
      background-color: var(--color-paper-2);
      color: var(--color-ink-2);
      white-space: nowrap;
    }
    .stepper-item[data-step-state="current"] .stepper-badge {
      background-color: var(--color-accent-tint);
      color: var(--color-accent);
      font-weight: 600;
    }
    .stepper-item[data-step-state="done"] .stepper-badge {
      background-color: var(--color-ok);
      color: var(--color-paper);
    }

    /* F4 · Narrative Workflow Stage Sequence (vertical stack with connector line) */
    .workflow-stages {
      display: grid;
      gap: var(--space-xl);
      position: relative;
      margin-bottom: var(--space-2xl);
    }
    .stage-panel {
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      padding: var(--space-lg);
      transition: border-color var(--dur-short) var(--ease-out);
    }
    @media (min-width: 48rem) {
      .stage-panel {
        padding: var(--space-xl);
      }
    }
    .stage-panel.is-highlighted {
      border-color: var(--color-accent);
    }
    .stage-head {
      display: grid;
      gap: var(--space-xs);
      margin-bottom: var(--space-lg);
      max-width: 64ch;
    }
    .stage-kicker-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
    }
    .stage-pill {
      display: inline-flex;
      align-items: center;
      padding: var(--space-3xs) var(--space-sm);
      border-radius: var(--radius-pill);
      background-color: var(--color-ink);
      color: var(--color-paper);
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      font-weight: 500;
      white-space: nowrap;
    }
    .stage-panel.is-highlighted .stage-pill {
      background-color: var(--color-accent);
      color: var(--color-accent-ink);
    }
    .stage-duration {
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .stage-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-lg);
      line-height: 1.25;
      letter-spacing: -0.015em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    @media (min-width: 48rem) {
      .stage-title { font-size: var(--text-xl); }
    }
    .stage-desc {
      margin: 0;
      font-size: var(--text-base);
      color: var(--color-ink-2);
    }

    /* Step 1 Sub-blocks */
    .choice-group {
      display: grid;
      gap: var(--space-md);
      margin-bottom: var(--space-lg);
    }
    .choice-block {
      padding: var(--space-md);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
    }
    .choice-block-head {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: var(--space-xs);
      margin-bottom: var(--space-2xs);
    }
    .choice-block-title {
      margin: 0;
      font-size: var(--text-sm);
      font-weight: 700;
      color: var(--color-ink);
    }
    .drive-pills {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs);
      margin-top: var(--space-sm);
    }
    .drive-pill {
      appearance: none;
      display: inline-flex;
      align-items: center;
      gap: var(--space-2xs);
      min-height: 2.75rem;
      padding: var(--space-2xs) var(--space-md);
      background-color: var(--color-surface);
      color: var(--color-ink);
      border: 1px solid var(--color-rule-2);
      border-radius: var(--radius-pill);
      font-family: var(--font-body);
      font-size: var(--text-sm);
      font-weight: 600;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .drive-pill:not([aria-pressed="true"]):hover {
        background-color: var(--color-paper-2);
        border-color: var(--color-ink);
      }
    }
    .drive-pill[aria-pressed="true"] {
      background-color: var(--color-ink);
      color: var(--color-paper);
      border-color: var(--color-ink);
    }
    .drive-pill-badge {
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      font-weight: 400;
      opacity: 0.85;
    }

    .status-notice {
      margin-top: var(--space-sm);
      padding: var(--space-sm) var(--space-md);
      background-color: var(--color-ok-tint);
      border: var(--rule-hair) solid var(--color-ok);
      border-radius: var(--radius-input);
      font-size: var(--text-xs);
      color: var(--color-ink);
    }
    .status-notice--accent {
      background-color: var(--color-accent-tint);
      border-color: var(--color-accent);
    }

    /* Plain-Japanese Checkboxes */
    .quick-checks {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xs);
      margin-bottom: var(--space-md);
    }
    @media (min-width: 46rem) {
      .quick-checks {
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      }
    }
    .check-card {
      display: flex;
      align-items: center;
      gap: var(--space-sm);
      min-height: 3rem;
      padding: var(--space-xs) var(--space-md);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule-2);
      border-radius: var(--radius-input);
      cursor: pointer;
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink);
      transition: background-color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .check-card:hover { background-color: var(--color-paper-2); }
    }
    .check-input {
      width: 1.25rem;
      height: 1.25rem;
      margin: 0;
      flex-shrink: 0;
      accent-color: var(--color-accent);
      cursor: pointer;
    }

    /* Form Controls — constant 1px border, zero layout shift */
    .form-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-md);
      margin-bottom: var(--space-md);
    }
    @media (min-width: 44rem) {
      .form-grid-2 {
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
      }
      .form-grid-4 {
        grid-template-columns: repeat(4, minmax(0, 1fr));
      }
    }
    .field {
      display: grid;
      gap: var(--space-2xs);
      min-width: 0;
    }
    .field-label {
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink);
    }
    .field-hint {
      margin: 0;
      min-height: 1.5rem;
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .field-error {
      margin: 0;
      min-height: 1.5rem;
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-error);
    }
    .input-ctrl, .select-ctrl, .textarea-ctrl {
      width: 100%;
      min-height: 2.75rem;
      padding: var(--space-xs) var(--space-sm);
      font-family: var(--font-body);
      font-size: var(--text-base);
      color: var(--color-ink);
      background-color: var(--color-surface);
      border: 1px solid var(--color-rule-2);
      border-radius: var(--radius-input);
      outline: 2px solid transparent;
      outline-offset: 1px;
      transition: background-color var(--dur-micro) var(--ease-out);
    }
    .input-ctrl[aria-invalid="true"], .textarea-ctrl[aria-invalid="true"] {
      border-color: var(--color-error);
      background-color: var(--color-error-tint);
    }
    .textarea-ctrl {
      min-height: 8.5rem;
      resize: vertical;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      line-height: 1.55;
    }
    .file-label-wrap {
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 4.75rem;
      padding: var(--space-md);
      background-color: var(--color-paper);
      border: 1px dashed var(--color-rule-2);
      border-radius: var(--radius-card);
      cursor: pointer;
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink);
      text-align: center;
      transition: background-color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .input-ctrl:hover, .select-ctrl:hover, .textarea-ctrl:hover, .file-label-wrap:hover {
        background-color: var(--color-paper-2);
      }
    }
    .input-ctrl:focus-visible, .select-ctrl:focus-visible, .textarea-ctrl:focus-visible, .file-label-wrap:focus-within {
      outline: 2px solid var(--color-focus);
      border-color: var(--color-ink);
    }
    .sr-file-input {
      position: absolute;
      width: 1px;
      height: 1px;
      opacity: 0;
      overflow: hidden;
    }
    .input-ctrl:disabled, .select-ctrl:disabled, .textarea-ctrl:disabled,
    .btn-primary:disabled, .btn-outline:disabled, .btn-accent:disabled,
    .tab-btn:disabled, .chip-btn:disabled,
    [aria-disabled="true"] {
      opacity: 0.55;
      cursor: not-allowed;
    }

    .action-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-sm);
    }
    .btn-hero-action {
      min-height: 3.25rem;
      padding-inline: var(--space-lg);
      font-size: var(--text-base);
    }

    /* Step 2 Guide List */
    .step2-checklist {
      margin: var(--space-md) 0;
      padding-left: var(--space-lg);
      display: grid;
      gap: var(--space-xs);
      font-size: var(--text-base);
      color: var(--color-ink);
      max-width: 64ch;
    }
    .step2-expect-box {
      padding: var(--space-sm) var(--space-md);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-input);
      font-size: var(--text-sm);
      color: var(--color-ink-2);
      margin-bottom: var(--space-md);
      max-width: 64ch;
    }

    /* Step 3 Finisher Layout */
    .finisher-layout {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xl);
    }
    @media (min-width: 58rem) {
      .finisher-layout {
        grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
        align-items: start;
      }
    }
    .canvas-stage {
      display: grid;
      gap: var(--space-sm);
      justify-items: center;
      padding: var(--space-md);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
    }
    .finisher-canvas {
      width: 100%;
      max-width: 18.5rem;
      aspect-ratio: 9 / 16;
      background-color: var(--color-ink);
      border: var(--rule-hair) solid var(--color-rule-2);
      border-radius: var(--radius-input);
      display: block;
    }
    .finisher-status {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      text-align: center;
      min-height: 1.5rem;
    }
    .caption-copy-row {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xs);
    }
    @media (min-width: 38rem) {
      .caption-copy-row {
        grid-template-columns: minmax(0, 1fr) auto;
        align-items: center;
      }
    }

    /* Accordions & Disclosures (Digital Agency Design System <details>) */
    .disclosure-box {
      margin-top: var(--space-md);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      background-color: var(--color-surface);
    }
    .disclosure-summary {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      min-height: 3rem;
      padding: var(--space-xs) var(--space-md);
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink);
      cursor: pointer;
    }
    .disclosure-body {
      padding: var(--space-md);
      border-top: var(--rule-hair) solid var(--color-rule);
    }

    .faq-section {
      padding-top: var(--space-lg);
      padding-bottom: var(--space-2xl);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .faq-stack {
      display: grid;
      gap: var(--space-xs);
      max-width: 56rem;
    }
    .faq-stack .disclosure-box {
      margin-top: 0;
    }
    .faq-answer {
      margin: 0;
      font-size: var(--text-sm);
      color: var(--color-ink-2);
      max-width: 65ch;
    }

    /* Secondary Sections: Inspiration Catalog & Data/Admin Drawers */
    .section-block {
      padding-top: var(--space-2xl);
      padding-bottom: var(--space-2xl);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .section-head {
      display: grid;
      gap: var(--space-xs);
      margin-bottom: var(--space-lg);
      max-width: 64ch;
    }
    .section-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-xl);
      line-height: 1.22;
      letter-spacing: -0.02em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .section-desc {
      margin: 0;
      color: var(--color-ink-2);
      font-size: var(--text-base);
    }

    .link-action {
      appearance: none;
      background: none;
      border: 0;
      padding: var(--space-2xs) 0;
      min-height: 2.75rem;
      display: inline-flex;
      align-items: center;
      font-family: var(--font-body);
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-ink);
      text-decoration: underline;
      text-underline-offset: 3px;
      white-space: nowrap;
      cursor: pointer;
    }
    @media (hover: hover) and (pointer: fine) {
      .link-action:hover { color: var(--color-accent); }
    }

    .vessel-chips {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
      margin-bottom: var(--space-md);
    }
    .chip-btn {
      appearance: none;
      display: inline-flex;
      align-items: center;
      min-height: 2.75rem;
      padding-inline: var(--space-md);
      background-color: var(--color-surface);
      color: var(--color-ink-2);
      border: 1px solid var(--color-rule-2);
      border-radius: var(--radius-pill);
      font-family: var(--font-body);
      font-size: var(--text-xs);
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
    }
    .chip-btn[aria-pressed="true"] {
      background-color: var(--color-ink);
      color: var(--color-paper);
      border-color: var(--color-ink);
    }
    @media (hover: hover) and (pointer: fine) {
      .chip-btn:not([aria-pressed="true"]):hover {
        background-color: var(--color-paper-2);
        color: var(--color-ink);
      }
    }

    .filter-summary-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      padding-block: var(--space-xs);
      margin-bottom: var(--space-md);
      border-bottom: var(--rule-hair) solid var(--color-rule);
      font-size: var(--text-sm);
      color: var(--color-muted);
    }

    .catalog-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-md);
    }
    @media (min-width: 46rem) {
      .catalog-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }
    @media (min-width: 68rem) {
      .catalog-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }
    }
    .video-card {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: var(--space-sm);
      padding: var(--space-md);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      min-width: 0;
    }
    .card-meta-top {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .card-vessel-tag {
      color: var(--color-accent);
      font-weight: 600;
    }
    .card-hook {
      margin: var(--space-2xs) 0;
      font-size: var(--text-base);
      font-weight: 600;
      line-height: 1.45;
      color: var(--color-ink);
      overflow-wrap: anywhere;
    }
    .card-metrics {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs) var(--space-md);
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      font-variant-numeric: tabular-nums;
      padding-block: var(--space-2xs);
      border-top: var(--rule-hair) solid var(--color-rule);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .card-blueprint {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      line-height: 1.55;
    }
    .card-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
      padding-top: var(--space-2xs);
    }

    .empty-state {
      padding: var(--space-xl);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      max-width: 44rem;
    }
    .empty-state h3 {
      margin: 0 0 var(--space-xs);
      font-size: var(--text-md);
    }
    .empty-state p {
      margin: 0 0 var(--space-md);
      color: var(--color-ink-2);
      font-size: var(--text-sm);
    }

    .stat-strip {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: var(--space-md) var(--space-lg);
      padding-bottom: var(--space-lg);
      margin-bottom: var(--space-lg);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    @media (min-width: 52rem) {
      .stat-strip {
        grid-template-columns: repeat(4, minmax(0, 1fr));
      }
    }
    .stat-cell {
      display: grid;
      gap: var(--space-3xs);
    }
    .stat-num {
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-xl);
      line-height: 1.05;
      font-variant-numeric: tabular-nums;
      color: var(--color-ink);
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .stat-label {
      font-size: var(--text-xs);
      color: var(--color-muted);
    }

    .spec-table {
      width: 100%;
      border-collapse: collapse;
      font-size: var(--text-sm);
    }
    .spec-table th,
    .spec-table td {
      text-align: left;
      vertical-align: top;
      padding: var(--space-sm) var(--space-xs);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .spec-table thead th {
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      font-weight: 500;
      color: var(--color-muted);
      border-bottom: 2px solid var(--color-ink);
    }
    @media (max-width: 48rem) {
      .spec-table thead { display: none; }
      .spec-table, .spec-table tbody, .spec-table tr, .spec-table td {
        display: block;
        width: 100%;
      }
      .spec-table tr {
        padding-block: var(--space-sm);
        border-bottom: var(--rule-hair) solid var(--color-rule-2);
      }
      .spec-table td {
        border-bottom: 0;
        padding-block: var(--space-3xs);
      }
      .spec-table td::before {
        content: attr(data-label);
        display: block;
        font-family: var(--font-mono);
        font-size: var(--text-xs);
        color: var(--color-muted);
      }
    }

    .prompt-frame, .reader-panel {
      margin-top: var(--space-md);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      background-color: var(--color-paper);
      padding: var(--space-md);
    }
    .prompt-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      padding-bottom: var(--space-sm);
      border-bottom: var(--rule-hair) solid var(--color-rule);
      margin-bottom: var(--space-sm);
    }
    .prompt-caption {
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .prompt-pre, .reader-pre {
      margin: 0;
      max-height: 20rem;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      line-height: 1.6;
      color: var(--color-ink);
    }

    /* Ft1 · Mast-headed quiet footer */
    .foot-mast {
      padding-top: var(--space-2xl);
      display: grid;
      gap: var(--space-xs);
    }
    .foot-mast-top {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: var(--space-sm) var(--space-lg);
      padding-bottom: var(--space-sm);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .foot-wordmark {
      margin: 0;
      font-family: var(--font-wordmark);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-md);
      color: var(--color-ink);
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .foot-links {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs) var(--space-md);
    }
    .foot-links a {
      display: inline-flex;
      align-items: center;
      min-height: 2.75rem;
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-ink-2);
      text-decoration: none;
      white-space: nowrap;
    }
    .foot-tagline {
      margin: 0;
      font-size: var(--text-sm);
      color: var(--color-ink-2);
      max-width: 72ch;
    }
    .foot-meta {
      margin: 0;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      color: var(--color-muted);
      max-width: 90ch;
    }

    .toast {
      position: fixed;
      right: var(--page-gutter);
      bottom: max(var(--space-lg), env(safe-area-inset-bottom));
      z-index: var(--z-toast);
      background-color: var(--color-ink);
      color: var(--color-paper);
      padding: var(--space-sm) var(--space-md);
      border-radius: var(--radius-input);
      font-size: var(--text-sm);
      font-weight: 600;
      opacity: 0;
      transform: translateY(8px);
      pointer-events: none;
      transition: opacity var(--dur-short) var(--ease-out), transform var(--dur-short) var(--ease-out);
    }
    .toast.is-visible {
      opacity: 1;
      transform: translateY(0);
    }

    @media (prefers-reduced-motion: reduce) {
      html { scroll-behavior: auto; }
      *, *::before, *::after {
        animation-duration: 150ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 150ms !important;
      }
    }
  </style>
</head>
<body>
  <header class="top-nav">
    <div class="top-nav-inner">
      <a class="nav-brand" href="#launch">TikTok Shop 動画メーカー</a>
      <nav class="nav-center" aria-label="完成までの手順">
        <a class="nav-link" href="#step1">手順1 商品選択</a>
        <a class="nav-link" href="#step2">手順2 AI作成</a>
        <a class="nav-link" href="#finisher">手順3 動画仕上げ</a>
        <a class="nav-link" href="#catalog">お手本から選ぶ</a>
      </nav>
      <div class="nav-right">
        <a class="btn-outline btn-nav-compact" id="navOpenMuseLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Museを開く ↗</a>
      </div>
    </div>
  </header>

  <div class="page-shell">
    <main id="launch">
      <section class="hero-intro" aria-labelledby="heroHeading">
        <div>
          <h1 class="hero-title" id="heroHeading">商品の名前を入れるだけで、売れる縦型動画が完成します。</h1>
          <p class="hero-lede">難しい指示文（プロンプト）の入力も、動画編集アプリもいりません。この画面で自動作成される文章をMetaの無料AI「Meta Muse」に貼り付け、出てきた動画を下の仕上げ枠に入れるだけで、テロップと矢印入りの投稿用動画が手元に保存できます。</p>
        </div>
        <aside class="hero-reassure" aria-label="はじめての方への案内">
          <p class="hero-reassure-title">事前準備はこれだけ（所要時間：約3分）</p>
          <ul class="hero-reassure-list">
            <li>Metaアカウント（InstagramやFacebookと同じ無料ログイン）</li>
            <li>共有フォルダにある商品は写真の用意も不要（それ以外はスマホ写真1枚）</li>
            <li>動画の仕上げはこのブラウザ内で行うため、外部サーバーへ動画は送信されません</li>
          </ul>
        </aside>
      </section>

      <div class="mode-bar">
        <div class="mode-tabs" role="tablist" aria-label="やりたい作業を選ぶ">
          <button type="button" class="tab-btn" role="tab" id="tabQuick" aria-selected="true" data-mode="quick">新規動画を作る</button>
          <button type="button" class="tab-btn" role="tab" id="tabPdca" aria-selected="false" data-mode="pdca">投稿後の改善</button>
        </div>
        <p class="mode-bar-note" id="modeBarNote">まずは下の「手順1 → 手順2 → 手順3」の順に進めるだけで1本目が完成します。</p>
      </div>

      <div id="quickWorkflowWrap">
        <nav class="stepper-nav" aria-label="完成までの3手順">
          <ol class="stepper-list">
            <li class="stepper-item" id="stepperItem1" data-step-state="current">
              <a class="stepper-link" href="#step1">
                <span class="stepper-left">
                  <span class="stepper-num">01</span>
                  <span class="stepper-label-group">
                    <span class="stepper-title">商品を選んでコピー</span>
                    <span class="stepper-time">この画面・約10秒</span>
                  </span>
                </span>
                <span class="stepper-badge" id="stepperBadge1">いまここ</span>
              </a>
            </li>
            <li class="stepper-item" id="stepperItem2" data-step-state="pending">
              <a class="stepper-link" href="#step2">
                <span class="stepper-left">
                  <span class="stepper-num">02</span>
                  <span class="stepper-label-group">
                    <span class="stepper-title">Meta Museに貼り付け</span>
                    <span class="stepper-time">別タブ・約2分</span>
                  </span>
                </span>
                <span class="stepper-badge" id="stepperBadge2">つぎ</span>
              </a>
            </li>
            <li class="stepper-item" id="stepperItem3" data-step-state="pending">
              <a class="stepper-link" href="#finisher">
                <span class="stepper-left">
                  <span class="stepper-num">03</span>
                  <span class="stepper-label-group">
                    <span class="stepper-title">テロップを入れて保存</span>
                    <span class="stepper-time">この画面・約30秒</span>
                  </span>
                </span>
                <span class="stepper-badge" id="stepperBadge3">仕上げ</span>
              </a>
            </li>
          </ol>
        </nav>

        <div class="workflow-stages">
          <!-- STAGE 01 -->
          <section id="step1" class="stage-panel" aria-labelledby="step1Heading">
            <div class="stage-head">
              <div class="stage-kicker-row">
                <span class="stage-pill">手順 1 / 3</span>
                <span class="stage-duration">所要時間：約10秒</span>
              </div>
              <h2 class="stage-title" id="step1Heading">売りたい商品を選んで、指示文をコピーする</h2>
              <p class="stage-desc">下の「素材フォルダにある商品」からボタンを押すか、自分の売りたい商品名（またはページURL）を1行だけ入れてください。台本の構成やカメラ割りはAIが自動で組み立てます。</p>
            </div>

            <div class="choice-group">
              <div class="choice-block" aria-labelledby="driveShelfHeading">
                <div class="choice-block-head">
                  <h3 class="choice-block-title" id="driveShelfHeading">方法A：共有素材フォルダにある商品から1タップで選ぶ（写真の準備も不要）</h3>
                  <a class="link-action" href="${driveAssets.parent_folder_url}" target="_blank" rel="noopener">素材フォルダを見る ↗</a>
                </div>
                <p class="field-hint" style="min-height: 0;">ボタンを押すだけでGoogleドライブ上の実物写真と自社撮影動画が自動でセットされます。</p>
                <div class="drive-pills" id="driveProductPills" role="group" aria-label="共有素材ドライブ登録済み商品"></div>
                <div class="status-notice" id="driveSelectedCard" hidden aria-live="polite"></div>
              </div>

              <div class="choice-block">
                <div class="field">
                  <label class="field-label" for="inpProduct">方法B：自分の売りたい商品名 または 商品ページのURLを入力（全ジャンル対応）</label>
                  <input class="input-ctrl" id="inpProduct" type="text" aria-describedby="inpProductHint inpProductError" placeholder="例: マーナ 冷凍ごはん容器 / Anker直挿し充電器 / Amazonや楽天のURL">
                  <p class="field-error" id="inpProductError" hidden></p>
                  <p class="field-hint" id="inpProductHint">キッチン用品、家電、食品、日用雑貨、美容など、どの商品でも口コミを自動調査して台本から作成します。</p>
                </div>
              </div>
            </div>

            <div class="quick-checks" role="group" aria-label="出演と声の希望">
              <label class="check-card" for="chkFaceless">
                <input class="check-input" type="checkbox" id="chkFaceless">
                <span>自分の顔は出さない（手元と商品の映像だけで作る）</span>
              </label>
              <label class="check-card" for="chkSilent">
                <input class="check-input" type="checkbox" id="chkSilent">
                <span>ナレーション声なしで作る（文字テロップと生活音のみ）</span>
              </label>
            </div>

            <div class="status-notice status-notice--accent" id="activeStructureBanner" hidden style="margin-bottom: var(--space-md);"></div>

            <div class="action-row">
              <button type="button" class="btn-primary btn-hero-action" id="copyPromptBtn">指示文をコピーする</button>
              <button type="button" class="btn-outline" id="clearRefBtn" hidden>選択を解除</button>
            </div>

            <details class="disclosure-box">
              <summary class="disclosure-summary">セール価格が決まっている時・音声方式を細かく変えたい時だけ開く（任意）</summary>
              <div class="disclosure-body">
                <div class="form-grid form-grid-2">
                  <div class="field">
                    <label class="field-label" for="inpOffer">確認済みのセール価格・特典（任意）</label>
                    <input class="input-ctrl" id="inpOffer" type="text" placeholder="例: 公式ショップ20%OFF">
                    <p class="field-hint">空欄のままなら価格や割引率を勝手に作らず、事実だけの案内にします。</p>
                  </div>
                  <div class="field">
                    <label class="field-label" for="selPersona">出演スタイルの詳細設定</label>
                    <select class="select-ctrl" id="selPersona">
                      <option value="auto_persona" selected>商品に合わせてAIにおまかせ（推奨）</option>
                      <option value="face_lock">人物あり固定（冒頭リアクション＋手元アップ）</option>
                      <option value="faceless_pov">顔出しなし固定（全カット手元映像のみ）</option>
                    </select>
                  </div>
                </div>
                <div class="field">
                  <label class="field-label" for="selAudio">音声・ナレーションの詳細設定</label>
                  <select class="select-ctrl" id="selAudio">
                    <option value="auto_best" selected>商品に一番合う方式をAIにおまかせ（推奨）</option>
                    <option value="muse_voice">AIの話し声入り（日本語セリフ＋生活音）</option>
                    <option value="foley_tiktok_tts">生活音のみ＋TikTokアプリ読み上げ用の原稿を出力</option>
                    <option value="silent_t4">声なし・実演映像と生活音のみ</option>
                  </select>
                </div>
              </div>
            </details>
          </section>

          <!-- STAGE 02 -->
          <section id="step2" class="stage-panel" aria-labelledby="step2Heading">
            <div class="stage-head">
              <div class="stage-kicker-row">
                <span class="stage-pill" id="step2PillLabel">手順 2 / 3</span>
                <span class="stage-duration">所要時間：約2分（無料AI）</span>
              </div>
              <h2 class="stage-title" id="step2Heading">Meta Muse を開いて貼り付け、動画を作ってもらう</h2>
              <p class="stage-desc" id="step2StatusLead">手順1で「指示文をコピーする」を押したら、下のボタンから Meta Muse（meta.ai）を開いて貼り付けるだけです。</p>
            </div>

            <div class="action-row">
              <a class="btn-accent btn-hero-action" id="openMuseWebLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Muse を開く ↗</a>
              <a class="btn-primary btn-hero-action" id="openSharedSpaceLink" href="#" target="_blank" rel="noopener" hidden>専用Spaceを開く ↗</a>
              <a class="btn-outline" id="goToStep3Btn" href="#finisher">手順3（動画仕上げ）へ ↓</a>
            </div>

            <ol class="step2-checklist" id="nextStepGuide" aria-live="polite">
              <li>上の「Meta Muse を開く」を押して、InstagramやFacebookと同じ無料アカウントでログインします。</li>
              <li>チャット入力欄の「＋」から<strong>手元にある商品の写真を1枚添付</strong>し、コピーした文章を<strong>貼り付けて送信</strong>します（共有素材フォルダの商品を選んだ場合は写真の添付も不要です）。</li>
              <li>約1〜2分で台本と<strong>動画ファイル（1〜2本）</strong>、最後に<strong>仕上げ用データ</strong>が出てきます。動画を保存し、<strong>Museの最後の返事をコピー</strong>して下の手順3へ進んでください。</li>
            </ol>

            <div class="step2-expect-box">
              <strong>ポイント：</strong>動画が前半と後半の2本に分かれて出てきた場合もそのままで大丈夫です。次の手順3で2本まとめて選ぶと、自動で1本の動画につなぎます。
            </div>
          </section>

          <!-- STAGE 03 -->
          <section id="finisher" class="stage-panel" aria-labelledby="finisherHeading">
            <div class="stage-head">
              <div class="stage-kicker-row">
                <span class="stage-pill">手順 3 / 3</span>
                <span class="stage-duration">所要時間：約30秒・ブラウザ内完結</span>
              </div>
              <h2 class="stage-title" id="finisherHeading">保存した動画にテロップと左下矢印を入れて完成させる</h2>
              <p class="stage-desc">Museから保存した動画を選び、Museの最後の返事をそのまま貼り付けて「完成動画を書き出す」を押してください。つなぎ目の無音カット、読みやすい中央テロップ、商品リンクを指す左下矢印が自動で合成されます。</p>
            </div>

            <div class="finisher-layout">
              <div>
                <div class="field" style="margin-bottom: var(--space-md);">
                  <span class="field-label" id="clipFilesHeading">1. Museで保存した動画ファイルを選ぶ（2本以上ある時はまとめて選択）</span>
                  <label class="file-label-wrap" for="inpClipFiles">
                    <input class="sr-file-input" id="inpClipFiles" type="file" accept="video/mp4,video/webm,video/quicktime,video/*" multiple aria-labelledby="clipFilesHeading">
                    <span id="fileDropText">ここを押して保存した動画（MP4 / MOV / WebM）を選ぶ</span>
                  </label>
                  <p class="field-hint" id="clipListHint">複数選んだ場合はファイル順につなぎ、各クリップ末尾の無音も自動でカットします。</p>
                </div>

                <div class="field" style="margin-bottom: var(--space-md);">
                  <div class="choice-block-head">
                    <label class="field-label" for="inpFinisherJson">2. Museの最後の返事を貼り付ける（返事の全文丸ごとコピーでも自動認識します）</label>
                    <div class="action-row">
                      <button type="button" class="btn-outline" id="pasteFinisherBtn">コピーした返事を貼る</button>
                      <button type="button" class="btn-outline" id="loadSampleFinisherBtn">見本で動きを試す</button>
                    </div>
                  </div>
                  <textarea class="textarea-ctrl" id="inpFinisherJson" spellcheck="false" placeholder="Museの返事の下にあるコピーボタンを押して、ここにそのまま貼り付けてください（{ &quot;product&quot;: … } の部分だけを自動で抜き出します）"></textarea>
                  <p class="field-hint" id="jsonParseHint">まだ貼り付けられていません。先に動きを試したい時は「見本で動きを試す」を押してください。</p>
                </div>

                <div class="action-row" style="margin-bottom: var(--space-md);">
                  <button type="button" class="btn-primary btn-hero-action" id="exportVideoBtn">完成動画を書き出す</button>
                  <a class="btn-accent btn-hero-action" id="downloadVideoLink" hidden download="tiktok_shop_finished.mp4">完成動画を保存</a>
                  <button type="button" class="btn-outline" id="previewFinisherBtn">プレビュー再生</button>
                </div>

                <div class="field" style="margin-bottom: var(--space-sm);">
                  <label class="field-label" for="outCaptionPreview">3. TikTok投稿時に貼る説明文（#PR・ハッシュタグ付き）</label>
                  <div class="caption-copy-row">
                    <input class="input-ctrl" id="outCaptionPreview" type="text" readonly value="#PR 左下のリンクから詳細をチェックしてみてください #TikTokショップ">
                    <button type="button" class="btn-outline" id="copyCaptionBtn">投稿文をコピー</button>
                  </div>
                </div>

                <details class="disclosure-box">
                  <summary class="disclosure-summary">文字の表示や倍速を細かく調整する（通常はそのままでOK）</summary>
                  <div class="disclosure-body">
                    <div class="form-grid form-grid-4" style="margin-bottom: 0;">
                      <div class="field">
                        <label class="field-label" for="inpSpeed">テンポ倍速</label>
                        <select class="select-ctrl" id="inpSpeed">
                          <option value="1.0">1.00x（等速）</option>
                          <option value="1.15" selected>1.15x（標準推奨）</option>
                          <option value="1.25">1.25x（速め）</option>
                        </select>
                      </div>
                      <div class="field">
                        <label class="field-label" for="inpTrimTail">末尾カット秒数</label>
                        <input class="input-ctrl tnum" id="inpTrimTail" type="number" min="0" max="2" step="0.05" value="0.45">
                      </div>
                      <div class="field">
                        <label class="field-label" for="selBurnSubs">テロップ合成</label>
                        <select class="select-ctrl" id="selBurnSubs">
                          <option value="yes" selected>動画に入れる（推奨）</option>
                          <option value="no">入れない（アプリ側で入力）</option>
                        </select>
                      </div>
                      <div class="field">
                        <label class="field-label" for="inpArrowSec">左下矢印の開始秒</label>
                        <input class="input-ctrl tnum" id="inpArrowSec" type="number" min="0" max="60" step="0.5" value="14.5">
                      </div>
                    </div>
                  </div>
                </details>
              </div>

              <div class="canvas-stage">
                <canvas class="finisher-canvas" id="finisherCanvas" width="1080" height="1920" aria-label="縦型9:16完成動画プレビュー"></canvas>
                <p class="finisher-status mono" id="finisherStatus">縦型プレビュー待機中（動画と返事を入れると反映されます）</p>
              </div>
            </div>
          </section>
        </div>
      </div>

      <!-- 48-Hour PDCA Tab Panel -->
      <section id="pdcaFields" class="stage-panel" hidden aria-labelledby="pdcaHeading" style="margin-bottom: var(--space-2xl);">
        <div class="stage-head">
          <div class="stage-kicker-row">
            <span class="stage-pill">投稿から2日後の改善</span>
            <span class="stage-duration">スクショ2枚で1箇所だけ手直し</span>
          </div>
          <h2 class="stage-title" id="pdcaHeading">再生や売上が伸び悩んだら、動画全体を作り直さず1箇所だけ差し替える</h2>
          <p class="stage-desc">TikTokの「視聴維持率グラフ」と「TikTok Shop売上画面」のスクリーンショット2枚を撮って Meta Muse に貼るだけで、最初の2秒、途中の実演、最後の案内のうち直すべき1箇所だけを特定して作り直します。</p>
        </div>

        <div class="status-notice status-notice--accent" id="pdcaDiagnosisBox" style="margin-bottom: var(--space-md);"></div>

        <div class="form-grid form-grid-2">
          <div class="field">
            <label class="field-label" for="inpPdcaProduct">投稿した商品名</label>
            <input class="input-ctrl" id="inpPdcaProduct" type="text" aria-describedby="inpPdcaProductHint inpPdcaProductError" placeholder="例: マーナ 冷凍ごはん容器">
            <p class="field-error" id="inpPdcaProductError" hidden></p>
            <p class="field-hint" id="inpPdcaProductHint">数字を手入力しなくても、スクショ2枚をMuseに添付するだけで自動判定できます。</p>
          </div>
          <div class="field">
            <label class="field-label" for="selPdcaChannel">判定のやり方</label>
            <select class="select-ctrl" id="selPdcaChannel">
              <option value="screenshot_auto">かんたん：スクショ2枚をMuseに貼って自動判定（推奨）</option>
              <option value="organic">数字で入力：通常投稿（広告なし）</option>
              <option value="ad_ok">数字で入力：ショップ広告（採算クリア・横展開）</option>
              <option value="ad_ng">数字で入力：ショップ広告（注文不足の改善）</option>
            </select>
          </div>
        </div>

        <div class="form-grid form-grid-4" id="pdcaManualNums" hidden>
          <div class="field">
            <label class="field-label" for="inpViews">48時間再生数</label>
            <input class="input-ctrl tnum" id="inpViews" type="number" min="0" value="1400">
          </div>
          <div class="field">
            <label class="field-label" for="inpRet2s">2秒維持率%</label>
            <input class="input-ctrl tnum" id="inpRet2s" type="number" min="0" max="100" placeholder="42" aria-describedby="pdcaMetricsHint">
          </div>
          <div class="field">
            <label class="field-label" for="inpCliffSec">離脱が多い秒数（任意）</label>
            <input class="input-ctrl tnum" id="inpCliffSec" type="number" min="0" max="60" step="0.5" placeholder="7.5">
          </div>
          <div class="field">
            <label class="field-label" for="inpCtr">商品リンク押下率%</label>
            <input class="input-ctrl tnum" id="inpCtr" type="number" min="0" max="100" step="0.1" placeholder="0.6" aria-describedby="pdcaMetricsHint">
          </div>
          <div class="field">
            <label class="field-label" for="inpOrders">注文数</label>
            <input class="input-ctrl tnum" id="inpOrders" type="number" min="0" value="0">
          </div>
          <p class="field-hint" id="pdcaMetricsHint">2秒維持率か商品リンク押下率が空欄で直す場所を決められない時は、判定を保留します。</p>
        </div>

        <div class="action-row">
          <button type="button" class="btn-primary btn-hero-action" id="copyPdcaBtn">改善用の指示文をコピー</button>
          <a class="btn-accent btn-hero-action" id="openMusePdcaLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Muse を開く ↗</a>
        </div>
        <p class="field-hint" style="margin-top: var(--space-xs);">コピーしたら Meta Muse を開き、「維持率グラフ」と「Shop売上」のスクショ2枚を添付して貼り付けてください。</p>
      </section>

      <!-- Beginner FAQ Accordion Group -->
      <section class="faq-section" aria-labelledby="faqHeading">
        <div class="section-head">
          <h2 class="section-title" id="faqHeading">はじめての方のよくある質問</h2>
          <p class="section-desc">操作で迷いやすいポイントをまとめました。</p>
        </div>
        <div class="faq-stack">
          <details class="disclosure-box">
            <summary class="disclosure-summary">Meta Muse（meta.ai）とは何ですか？お金はかかりますか？</summary>
            <div class="disclosure-body">
              <p class="faq-answer">Meta社（InstagramやFacebookの運営会社）が提供している無料AIです。InstagramやFacebookのアカウントでログインするだけで、台本作成から画像や動画の生成までブラウザ上で使えます。このページの仕上げ機能もブラウザ内で動くため無料です。</p>
            </div>
          </details>
          <details class="disclosure-box">
            <summary class="disclosure-summary">手元に商品の写真がない時でも作れますか？</summary>
            <div class="disclosure-body">
              <p class="faq-answer">手順1の「共有素材フォルダにある商品」から選ぶ場合は、すでに実物写真と動画が連携されているため写真の用意は不要です。それ以外の新しい商品でも、写真なしで送信すれば先に口コミ調査と台本3案まで作ってくれます（パッケージそのままで動画にする時だけスマホ写真を1枚添付してください）。</p>
            </div>
          </details>
          <details class="disclosure-box">
            <summary class="disclosure-summary">Museの返事のどこからどこまでを手順3にコピーすればいいですか？</summary>
            <div class="disclosure-body">
              <p class="faq-answer">範囲を選んでコピーする必要はありません。Museの最後の返事の下にある「コピー」アイコンを押して、メッセージ全文をそのまま手順3の「コピーした返事を貼る」で貼り付けてください。必要なテロップと投稿文のデータだけを自動で抜き出します。</p>
            </div>
          </details>
          <details class="disclosure-box">
            <summary class="disclosure-summary">Museから動画が2本に分かれて出てきた時はどうすればいいですか？</summary>
            <div class="disclosure-body">
              <p class="faq-answer">18〜22秒の動画では、映像の品質を高めるために前半と後半の2本に分けて出力されることがあります。2本とも保存し、手順3の「動画ファイルを選ぶ」で2本まとめて選択すると、自動で1本の完成動画につながります。</p>
            </div>
          </details>
        </div>
      </section>

      <!-- Optional Inspiration Gallery -->
      <section id="catalog" class="section-block" aria-labelledby="catalogHeading">
        <div class="section-head">
          <h2 class="section-title" id="catalogHeading">売れ筋のお手本動画から構成を選ぶ（任意）</h2>
          <p class="section-desc">どんな切り口にするか迷った時は、実際にTikTok Shopで伸びている動画カードの「この構成で作る」を押してください。掲載しているのは、中身を解析した動画などから選んだ${cleanEntries.length}本です（いちばん新しい投稿は${liveDb.stats.latest_entry_posted_at}）。新しく伸びた動画が自動で増えるわけではありません。誇大表現などの登録語句を含む動画は外していますが、語句が一致するかを見ているだけです。できた台本は、投稿する前に必ずご自身で確認してください。</p>
        </div>

        <div class="vessel-chips" role="group" aria-label="動画の切り口で絞り込む" id="vesselChips"></div>

        <div class="form-grid form-grid-4">
          <div class="field">
            <label class="field-label" for="fltCategory">商品ジャンル</label>
            <select class="select-ctrl" id="fltCategory">
              <option value="">すべてのジャンル</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltBrand">商品の知名度</label>
            <select class="select-ctrl" id="fltBrand">
              <option value="">すべて（新商品＋定番）</option>
              <option value="新興・D2C商材">まだ知られていない新商品向け</option>
              <option value="有名・定番商材">すでに知られている定番商品向け</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltPeriod">集計期間</label>
            <select class="select-ctrl" id="fltPeriod">
              <option value="">掲載中のすべての期間</option>
              <option value="直近1ヶ月">直近1か月の動画のみ</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltSearch">キーワード検索</label>
            <input class="input-ctrl" id="fltSearch" type="search" placeholder="例: 麻辣湯 / リップ / 寝坊">
          </div>
        </div>

        <div class="filter-summary-bar">
          <span id="catalogCountLabel" class="mono">読み込み中…</span>
          <button type="button" class="link-action" id="resetFiltersBtn">絞り込みを解除</button>
        </div>

        <div class="catalog-grid" id="catalogGrid"></div>

        <div id="catalogEmpty" class="empty-state" hidden>
          <h3>条件に合うお手本動画が見つかりませんでした</h3>
          <p>検索ワードを短くするか、切り口やジャンルの絞り込みを解除すると他のお手本動画を表示できます。</p>
          <button type="button" class="btn-outline" id="emptyResetBtn">絞り込みをすべて解除</button>
        </div>

        <div style="margin-top: var(--space-lg);" id="loadMoreWrap">
          <button type="button" class="btn-outline" id="loadMoreBtn">さらに表示する</button>
        </div>
      </section>

      <!-- Advanced Data & Admin Accordion Group (Hidden from beginner main flow, 1-click accessible) -->
      <section class="section-block" aria-labelledby="advancedHeading" style="border-bottom: 0; padding-bottom: 0;">
        <div class="section-head">
          <h2 class="section-title" id="advancedHeading">参考データ・管理者向けメニュー</h2>
          <p class="section-desc">通常は開かなくて問題ありません。伸びた動画の比較データを確認したい方や、チーム配布用の専用リンクを発行する管理者の方だけ開いてください。</p>
        </div>

        <div class="faq-stack" style="max-width: none;">
          <details class="disclosure-box" id="pairsDisclosure">
            <summary class="disclosure-summary" id="pairs">集計データ根拠・同じ投稿者の伸びた動画／伸びなかった動画の比較（${abMaxRatioLabel}）</summary>
            <div class="disclosure-body">
              <div class="stat-strip tnum" aria-label="勝ち動画データベース集計状況">
                <div class="stat-cell">
                  <span class="stat-num">${liveDb.stats.total_collected_videos.toLocaleString()}</span>
                  <span class="stat-label">累計収集TikTok Shop動画</span>
                </div>
                <div class="stat-cell">
                  <span class="stat-num">${liveDb.stats.active_30d_winners.toLocaleString()}</span>
                  <span class="stat-label">うち直近30日の好調動画（未掲載を含む）</span>
                </div>
                <div class="stat-cell">
                  <span class="stat-num">${liveDb.stats.watched_frame_analyzed.toLocaleString()}</span>
                  <span class="stat-label">0.1秒単位の構造分析本数</span>
                </div>
                <div class="stat-cell">
                  <span class="stat-num">${liveDb.stats.monitored_creators.toLocaleString()}</span>
                  <span class="stat-label">日次集計中のShop投稿者</span>
                </div>
              </div>
              <p class="faq-answer" style="margin-bottom: var(--space-md);">同じ投稿者の動画どうしで、1日あたりの平均再生数に${abSpanLabel}の差があった組です。冒頭の見せ方のほかに投稿日なども違うため、差の原因は特定できていません。コピーされる指示文の参照データにも入っています。</p>
              <table class="spec-table tnum" aria-label="同一アカウント比較表">
                <thead>
                  <tr>
                    <th>投稿者 / 再生倍率</th>
                    <th>伸びた動画の冒頭</th>
                    <th>伸びなかった動画との違い</th>
                    <th>実物リンク</th>
                  </tr>
                </thead>
                <tbody id="abPairsBody"></tbody>
              </table>
            </div>
          </details>

          <details class="disclosure-box" id="adminDisclosure">
            <summary class="disclosure-summary" id="feeds">管理者・開発者メニュー（配布用 Shared Space 作成 ／ 裏で送信される指示文・配信データ一覧）</summary>
            <div class="disclosure-body">
              <p class="faq-answer" style="margin-bottom: var(--space-sm);">
                <strong>チームメンバーにコピペすらさせたくない場合（初回1回だけ）</strong>：下の「配布用Space作成文をコピー」を押して Meta Muse に貼り付け、作られた Space の右上メニュー「共有（Shared Space）」からリンクを発行して配ってください。また、このページのURL末尾に <code class="mono">?space=発行したURL</code> を付けて配ると、手順2に専用Spaceボタンが表示されます。
              </p>
              <div class="action-row" style="margin-bottom: var(--space-md);">
                <button type="button" class="btn-outline" id="copySpaceSetupBtn">配布用Space作成文をコピー</button>
              </div>

              <div class="prompt-frame" style="margin-bottom: var(--space-lg);">
                <div class="prompt-bar">
                  <span class="prompt-caption" id="promptFrameLabel">現在裏側でセットされている指示文（編集不要）</span>
                </div>
                <pre class="prompt-pre" id="promptPreview" tabindex="0"></pre>
              </div>

              <table class="spec-table" aria-label="外部脳配信ファイル一覧">
                <thead>
                  <tr>
                    <th>配信ファイル</th>
                    <th>役割と収録データ</th>
                    <th>形式</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody id="feedsTableBody"></tbody>
              </table>

              <div class="reader-panel" id="docReaderPanel">
                <div class="prompt-bar">
                  <span class="prompt-caption" id="readerTitleLabel">llms.txt</span>
                  <div class="action-row">
                    <button type="button" class="btn-outline" id="copyReaderUrlBtn">URLをコピー</button>
                    <a class="btn-outline" id="openReaderRawLink" href="${BASE_URL}/llms.txt" target="_blank" rel="noopener">生ファイルを開く</a>
                  </div>
                </div>
                <pre class="reader-pre" id="readerContentPre" tabindex="0"></pre>
              </div>
            </div>
          </details>
        </div>
      </section>
    </main>

    <footer class="foot-mast">
      <div class="foot-mast-top">
        <p class="foot-wordmark">TikTok Shop 動画メーカー</p>
        <div class="foot-links">
          <a href="#step1">手順1 商品選択</a>
          <a href="#finisher">手順3 動画仕上げ</a>
          <a href="#catalog">お手本から選ぶ</a>
          <a href="${driveAssets.parent_folder_url}" target="_blank" rel="noopener">共有素材フォルダ ↗</a>
        </div>
      </div>
      <p class="foot-tagline">商品名を1つ入れるだけで、Meta Muse による口コミ調査、台本作成、映像生成から、テロップと矢印入りの完成動画保存まで迷わず進められます。</p>
      <p class="foot-meta">TikTok Shop × Meta Muse 2 Studio (OS v9.2) · 100% Meta Muse Brain + Shared Drive Direct Sync · Clean DB Sync: ${liveDb.synced_at} · Active 30d Pool: ${liveDb.stats.active_30d_winners.toLocaleString()} videos (${liveDb.stats.purged_non_compliant_candidates} candidates dropped by listed-term match).</p>
    </footer>
  </div>

  <div class="toast" id="toastEl" role="status" aria-live="polite"></div>

  <script id="osPayload" type="application/json">${safePayloadJson}</script>
  <script>
    (function () {
      const DATA = JSON.parse(document.getElementById('osPayload').textContent);
      const BASE = DATA.baseUrl;

      let activeMode = 'quick';
      let selectedDriveProduct = null;
      let selectedVesselPrompt = '';
      let selectedRefVideo = null;

      const stepProgress = {
        step1Copied: false,
        step3Ready: false,
        step3Exported: false
      };

      let filterVessel = '';
      let filterCategory = '';
      let filterBrand = '';
      let filterPeriod = '';
      let filterQuery = '';
      let visibleLimit = 18;

      const VESSEL_SHORT = {
        T1_PAYOFF_VLOG: '結果から見せる（体験・結論先出し）',
        T2_STOP_SWITCH: '失敗からの乗り換え（従来品との違い）',
        T3_CHOOSE_VERIFY: '疑問を検証する（本音レビュー・実演）',
        T4_SILENT_DEMO: '声なし実演だけ（生活音とテロップ）'
      };

      const VESSEL_CHIP_LABEL = {
        T1_PAYOFF_VLOG: '結果から見せる',
        T2_STOP_SWITCH: '失敗からの乗り換え',
        T3_CHOOSE_VERIFY: '疑問を検証する',
        T4_SILENT_DEMO: '声なし実演だけ'
      };

      const VESSEL_PROMPT_CODE = {
        T1_PAYOFF_VLOG: 'T1 体験・結論先出し (PAYOFF)',
        T2_STOP_SWITCH: 'T2 体験・乗り換え物語 (STOP)',
        T3_CHOOSE_VERIFY: 'T3 本音検証・対話Q&A (CHOOSE)',
        T4_SILENT_DEMO: 'T4 無発話・物理デモ＆感謝締め'
      };

      function esc(s) {
        return String(s || '')
          .replace(/&/g, '&amp;')
          .replace(/</g, '&lt;')
          .replace(/>/g, '&gt;')
          .replace(/"/g, '&quot;');
      }

      let toastTimer = null;
      function showToast(msg) {
        const el = document.getElementById('toastEl');
        el.textContent = msg;
        el.classList.add('is-visible');
        if (toastTimer) clearTimeout(toastTimer);
        toastTimer = setTimeout(() => el.classList.remove('is-visible'), 3000);
      }

      function copyToClipboard(text, label, onDone) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(
            () => {
              if (label) showToast(label);
              if (onDone) onDone();
            },
            () => {
              fallbackSelectCopy(text);
              if (onDone) onDone();
            }
          );
        } else {
          fallbackSelectCopy(text);
          if (onDone) onDone();
        }
      }

      function fallbackSelectCopy(text) {
        const adminEl = document.getElementById('adminDisclosure');
        if (adminEl) adminEl.open = true;
        const pre = document.getElementById('promptPreview');
        pre.textContent = text;
        const range = document.createRange();
        range.selectNodeContents(pre);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        showToast('文章を選択しました（Cmd+C または Ctrl+C でコピーしてください）');
      }

      function updateStepperUi() {
        const item1 = document.getElementById('stepperItem1');
        const item2 = document.getElementById('stepperItem2');
        const item3 = document.getElementById('stepperItem3');
        const b1 = document.getElementById('stepperBadge1');
        const b2 = document.getElementById('stepperBadge2');
        const b3 = document.getElementById('stepperBadge3');
        const step2Section = document.getElementById('step2');
        const finisherSection = document.getElementById('finisher');

        step2Section.classList.remove('is-highlighted');
        finisherSection.classList.remove('is-highlighted');

        if (stepProgress.step3Exported) {
          item1.setAttribute('data-step-state', 'done');
          b1.textContent = '完了';
          item2.setAttribute('data-step-state', 'done');
          b2.textContent = '完了';
          item3.setAttribute('data-step-state', 'done');
          b3.textContent = '完成';
        } else if (stepProgress.step3Ready) {
          item1.setAttribute('data-step-state', 'done');
          b1.textContent = '完了';
          item2.setAttribute('data-step-state', 'done');
          b2.textContent = '完了';
          item3.setAttribute('data-step-state', 'current');
          b3.textContent = 'いまここ';
          finisherSection.classList.add('is-highlighted');
        } else if (stepProgress.step1Copied) {
          item1.setAttribute('data-step-state', 'done');
          b1.textContent = 'コピー済';
          item2.setAttribute('data-step-state', 'current');
          b2.textContent = 'いまここ';
          item3.setAttribute('data-step-state', 'pending');
          b3.textContent = '仕上げ';
          step2Section.classList.add('is-highlighted');
        } else {
          item1.setAttribute('data-step-state', 'current');
          b1.textContent = 'いまここ';
          item2.setAttribute('data-step-state', 'pending');
          b2.textContent = 'つぎ';
          item3.setAttribute('data-step-state', 'pending');
          b3.textContent = '仕上げ';
        }
      }

      function holdNeedMetrics(missing) {
        const names = missing.join('と');
        return {
          code: 'HOLD_NEED_METRICS',
          title: names + 'が空欄のため、直す場所をまだ決められない',
          action: '動画はまだ作り直しません。TikTokの分析画面で' + names + 'を確認し、数字を入れてから判定してください。'
        };
      }

      function diagnosePdca() {
        const channelVal = document.getElementById('selPdcaChannel').value;
        document.getElementById('pdcaManualNums').hidden = channelVal === 'screenshot_auto';

        if (channelVal === 'screenshot_auto') {
          return {
            code: 'VISION_2_SCREENSHOTS',
            title: 'スクショ2枚（維持率グラフ＋Shop売上）による自動診断',
            action: 'いいね率では判定しません。添付したスクショ2枚から「最初の2秒での離脱」「途中の離脱ポイント」「最後まで見られた後のリンク誘導不足」「商品ページ側の課題」をAIが直接読み取り、直すべき1箇所だけを再作成します。'
          };
        }

        const views = Number(document.getElementById('inpViews').value || 0);
        const retRaw = document.getElementById('inpRet2s').value.trim();
        const ret2s = retRaw === '' ? null : Number(retRaw);
        const cliffRaw = document.getElementById('inpCliffSec').value.trim();
        const cliffSec = cliffRaw === '' ? null : Number(cliffRaw);
        const ctrRaw = document.getElementById('inpCtr').value.trim();
        const ctr = ctrRaw === '' ? null : Number(ctrRaw);
        const orders = Number(document.getElementById('inpOrders').value || 0);

        if (channelVal === 'ad_ok' && orders >= 1) {
          return {
            code: 'WINNER_SCALE_3',
            title: '売れる構成が確定（注文発生＋採算クリア）',
            action: '中盤からラストの構成と人物はそのまま固定し、見飽きを防ぐために「最初の2秒だけ切り口を変えた3パターン」を追加作成します。'
          };
        }
        if (views < 200 && orders === 0 && channelVal === 'organic') {
          return {
            code: 'HOLD_OBSERVE',
            title: 'まだデータ不足（再生200回未満・配信初期）',
            action: 'すぐに作り直さず投稿から48時間経過まで様子を見ます。商品リンクが正しく付いているかだけ確認してください。'
          };
        }

        const weakHook = views < 1000 || (ret2s !== null && ret2s < 35);
        if (!weakHook && orders >= 1 && channelVal !== 'ad_ng') {
          return {
            code: 'WINNER_SCALE_3',
            title: '売れる構成が確定（再生1,000回以上＋注文発生）',
            action: '中盤からラストはそのまま残し、同じ本編につながる「別パターンの冒頭2秒（3案）」だけを追加作成します。'
          };
        }
        if (weakHook) {
          if (ret2s === null) return holdNeedMetrics(['2秒維持率']);
          return {
            code: 'HOOK_SWAP_3',
            title: '最初の2秒でスクロールされている（本編の実演まで届いていない）',
            action: '中盤以降は一切変えず、最初の2秒だけを「失敗場面」「結果の先出し」「声なし実演」に変えた3パターンを再作成します。'
          };
        }
        if (ctr !== null && ctr >= 1.5 && orders === 0) {
          return {
            code: 'PAGE_MISMATCH_STOP',
            title: '商品リンクは押されているが注文ゼロ（飛び先の商品ページ側の課題）',
            action: '動画自体はうまく機能しているため作り直しません。投稿文で価格や条件を事前に書くか、商品ページの送料や在庫、レビューを見直します。'
          };
        }
        if (cliffSec !== null && cliffSec >= 3.0) {
          return {
            code: 'MID_CLIFF_SWAP',
            title: '途中（' + cliffSec.toFixed(1) + '秒付近）で離脱が増えている',
            action: '当たっている最初の2秒とラストは固定し、' + cliffSec.toFixed(1) + '秒付近の1カットだけを説明抜きの「1.5秒アップ実演映像」へ差し替えます。'
          };
        }
        const missing = [];
        if (ret2s === null) missing.push('2秒維持率');
        if (ctr === null) missing.push('商品リンク押下率');
        if (missing.length > 0) return holdNeedMetrics(missing);
        return {
          code: 'CLOSING_SWAP',
          title: '最後まで見られているが商品リンクがあまり押されていない',
          action: '当たっている冒頭〜中盤は固定し、ラスト3秒だけを「ありがとう＋商品名（感謝締め）＋左下矢印」または「サイズや仕様の確認案内」へ差し替えます。'
        };
      }

      function buildSpaceSetupText() {
        const masterUrl = BASE + '/llms.txt';
        const driveUrl = BASE + '/data/drive_assets_live.v1.json';
        return (
          masterUrl + ' と ' + driveUrl + ' を読み込み、初心者でもプロンプトを1文字も書かずに使える共有アプリ（Space）『TikTok Shop かんたん勝ち動画メーカー』を作成してください。' +
          '画面には専門用語や英語プロンプトを出さず、次のシンプルなかんたん画面にしてください。\\n' +
          '①【ワンタップ素材ドライブ棚】共有Google Drive（TTSオートフロー）に実素材がある商品（カームセブン・センスウェア練り香水・ダーマユー・TYMOカールアイロン等）のワンタップボタンを並べ、押されたら写真添付を求めず drive_assets_live.v1.json の uc?export=download 直DLリンク（またはGoogle Drive Connector）から基準画像・自社撮影素材と案件NG規則を自動取得して制作を開始する（※参考動画フォルダは映像流用厳禁）。\\n' +
          '②【新しい商品の1行入力箱】ドライブにない未知商材は「商品名 または Amazon/楽天/TikTok ShopのURL」を1行入れる（＋手元に写真があれば1枚貼る）だけで、出演方式や音声モード等の難しい質問は一切せず、生口コミ20件の3軸抽出 → 福島式4段階エンジン（MOL×STOP/PAYOFF/CHOOSE → 疑問会話順プロット＆感情起伏 → EX-005/007/011当事者独り言＆★1〜2弱点正直開示 → 敵対的N1選抜）→ 独立変数が違う台本3案 → 推奨1案の公式Muse Image 2（引用符禁止・KF1持ち物一致）＆ Muse Video 2（1行目役割宣言＋Yui/Kenまたは手元固定・2本目 Continue seamlessly from the previous video.）直接生成 → 完成動画仕上げJSON（Secure VM内なら ' + BASE + '/scripts/muse_vm_finisher.py で完成MP4書き出し）まで全自動で実行する。\\n' +
          '③【48時間後のスクショ2枚改善箱】投稿48時間後の「維持率グラフ」と「Shop売上」のスクショ2枚を貼るだけで、いいね率0.5%基準に惑わされず差し替えるべき1箇所だけを再生成する。'
        );
      }

      function matchDriveProductByInput(rawVal) {
        const q = String(rawVal || '').trim().toLowerCase();
        if (!q) return null;
        const list = (DATA.driveAssets && DATA.driveAssets.usable_products) || [];
        return list.find((p) => {
          const hay = (p.short_label + ' ' + p.display_name + ' ' + p.folder_name + ' ' + p.product_key).toLowerCase();
          return hay.includes(q) || q.includes(p.short_label.toLowerCase()) || q.includes(p.folder_name.toLowerCase());
        }) || null;
      }

      function buildPromptText() {
        const masterUrl = BASE + '/llms.txt';
        const driveJsonUrl = BASE + '/data/drive_assets_live.v1.json';

        if (activeMode === 'pdca') {
          const prod = document.getElementById('inpPdcaProduct').value.trim() || '【商品名】';
          const channelVal = document.getElementById('selPdcaChannel').value;
          const d = diagnosePdca();
          const box = document.getElementById('pdcaDiagnosisBox');
          box.innerHTML = '<strong>診断方針：' + esc(d.title) + '</strong><br>' + esc(d.action);

          if (channelVal === 'screenshot_auto') {
            return (
              masterUrl + ' のSTEP Dに従い、添付したスクショ2枚（①TikTok視聴維持率グラフ、②TikTok Shop売上・商品CTR・注文数）からボトルネック1箇所だけを特定し、全体を作り直さず該当する1パートだけ差し替え動画を生成してください（いいね率0.5%基準では判定しないでください）。\\n' +
              '・対象商品：' + prod
            );
          }

          const views = Number(document.getElementById('inpViews').value || 0);
          const retRaw = document.getElementById('inpRet2s').value.trim();
          const cliffRaw = document.getElementById('inpCliffSec').value.trim();
          const ctrRaw = document.getElementById('inpCtr').value.trim();
          const orders = Number(document.getElementById('inpOrders').value || 0);

          const isHold = d.code.startsWith('HOLD_');
          return (
            (isHold
              ? masterUrl + ' のSTEP Dに従い、判定は【' + d.code + '：' + d.title + '】のため、動画の作り直しや差し替え生成はしないでください。次に確認する数字と、その見方だけを教えてください。\\n'
              : masterUrl + ' のSTEP Dに従い、全体を作り直さず【' + d.code + '：' + d.title + '】の1変数差し替えだけを実行・生成してください。\\n') +
            '・対象商品：' + prod + '\\n' +
            '・48h実測：再生 ' + views.toLocaleString() + '回 ／ 2秒維持率 ' + (retRaw ? retRaw + '%' : '未入力') +
            ' ／ 中盤離脱崖 ' + (cliffRaw ? cliffRaw + '秒付近' : '未入力') +
            ' ／ 商品リンクCTR ' + (ctrRaw ? ctrRaw + '%' : '未入力') + ' ／ 注文 ' + orders + '件\\n' +
            '・実行指示：' + d.action
          );
        }

        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        const prod = activeDrive ? activeDrive.display_name : (typedProd || '【売りたい商品名またはURL】');
        const offerRaw = document.getElementById('inpOffer').value.trim();
        const audioMode = document.getElementById('selAudio').value;
        const personaMode = document.getElementById('selPersona').value;

        const lines = [];
        if (activeDrive) {
          const anchorUrl = (activeDrive.primary_anchor_asset && activeDrive.primary_anchor_asset.download_url) || activeDrive.folder_url;
          const sampleClips = (activeDrive.videos || []).slice(0, 4).map((v) => v.download_url).join(' , ');
          lines.push(
            masterUrl + ' の全自動おまかせモードで「' + prod + '」の売れるTikTok Shop動画を制作してください（設定の質問や写真添付の要求はせず最後まで全自動で進めてください）。',
            '・共有素材ドライブ自動連携（' + driveJsonUrl + '）：基準素材直DL ' + anchorUrl + (sampleClips ? ' ／ 自社実写クリップ直DL ' + sampleClips : '') + ' ／ Driveフォルダ ' + activeDrive.folder_url,
            '・素材・案件ルール：' + activeDrive.color_note + ' ／ ' + activeDrive.ng_summary + '（※参考動画フォルダは映像流用厳禁）'
          );
        } else {
          lines.push(
            masterUrl + ' の全自動おまかせモードで「' + prod + '」の売れるTikTok Shop動画を制作してください（写真を添付した場合は大文字 @Image1 として固定し、難しい設定質問はせず商材に一番売れる構成・出演・音声を自動で選んで生口コミ調査→福島式4段階台本3案→公式Muse 2画像/動画直接生成→仕上げJSONまで一気に進めてください）。'
          );
        }

        if (offerRaw) {
          lines.push('・確認済みの価格／特典：' + offerRaw);
        }
        if (personaMode === 'face_lock') {
          lines.push('・出演指定：同一人物ロック（1行目に @Image1〜@Image4 役割宣言と商材に合う人物名 Yui from @Image2 / Ken from @Image2 を置き全クリップ @Image2＝KF1 固定）');
        } else if (personaMode === 'faceless_pov') {
          lines.push('・出演指定：顔出しなし手元POVロック（全クリップで同一の袖口・手元・生活卓上 @Image2＝KF1 を固定保持）');
        }
        if (audioMode === 'muse_voice') {
          lines.push('・音声指定：モードA（Muse肉声リップシンク口語セリフ＋生活音Foley・BGMなし）');
        } else if (audioMode === 'foley_tiktok_tts') {
          lines.push('・音声指定：モードB（生活音Foleyのみ＋TikTok読み上げ2分割原稿）');
        } else if (audioMode === 'silent_t4') {
          lines.push('・音声指定：モードC（型T4 無発話・物理デモ＆ありがとう感謝締め）');
        }
        if (selectedVesselPrompt) {
          lines.push('・優先して含めたい型：' + (VESSEL_PROMPT_CODE[selectedVesselPrompt] || selectedVesselPrompt) + '（残り2案は別の型で対比提案）');
        }
        if (selectedRefVideo) {
          lines.push('・構造スワイプ対象：@' + selectedRefVideo.handle + '（' + selectedRefVideo.views_per_day.toLocaleString() + '/日｜冒頭「' + selectedRefVideo.hook_text.slice(0, 48) + '」｜' + selectedRefVideo.url + '）※横転厳禁、1シーン目の役割と感情動線だけを今回の生口コミへ転写');
        }

        document.getElementById('clearRefBtn').hidden = !(selectedDriveProduct || selectedVesselPrompt || selectedRefVideo);
        return lines.join('\\n');
      }

      function updateDriveAndNextStepUi() {
        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        const card = document.getElementById('driveSelectedCard');
        const guide = document.getElementById('nextStepGuide');
        const step2Lead = document.getElementById('step2StatusLead');
        const structureBanner = document.getElementById('activeStructureBanner');

        document.querySelectorAll('[data-drive-key]').forEach((btn) => {
          const isMatch = activeDrive && btn.getAttribute('data-drive-key') === activeDrive.product_key;
          btn.setAttribute('aria-pressed', String(Boolean(isMatch)));
        });

        if (selectedRefVideo) {
          structureBanner.hidden = false;
          structureBanner.innerHTML =
            '<strong>お手本動画の構成をセット中：@' + esc(selectedRefVideo.handle) + '</strong>（「' + esc(selectedRefVideo.hook_text.slice(0, 38)) + '…」の流れをあなたの商品へ組み替えます）';
        } else if (selectedVesselPrompt) {
          structureBanner.hidden = false;
          structureBanner.innerHTML =
            '<strong>動画の切り口を指定中：' + esc(VESSEL_SHORT[selectedVesselPrompt] || selectedVesselPrompt) + '</strong>';
        } else {
          structureBanner.hidden = true;
          structureBanner.innerHTML = '';
        }

        if (activeDrive) {
          const anchor = activeDrive.primary_anchor_asset || {};
          const cntParts = [];
          if (activeDrive.image_count) cntParts.push('基準写真 ' + activeDrive.image_count + '枚');
          if (activeDrive.first_party_video_count) cntParts.push('自社動画 ' + activeDrive.first_party_video_count + '本');
          if (activeDrive.red_video_count) cntParts.push('補助素材 ' + activeDrive.red_video_count + '本');
          card.hidden = false;
          card.innerHTML =
            '<strong>選択中：' + esc(activeDrive.display_name) + '</strong>（' + esc(cntParts.join(' ＋ ')) + ' を自動連携・<strong>写真添付は不要</strong>です）<br>' +
            '<span>案件ルール：' + esc(activeDrive.ng_summary) + '</span> ' +
            '<span style="display:inline-flex;flex-wrap:wrap;gap:var(--space-sm);margin-left:var(--space-xs);">' +
              (anchor.download_url ? '<a href="' + esc(anchor.download_url) + '" target="_blank" rel="noopener">基準素材を確認</a>' : '') +
              '<a href="' + esc(activeDrive.folder_url) + '" target="_blank" rel="noopener">素材フォルダを開く ↗</a>' +
            '</span>';

          step2Lead.textContent = stepProgress.step1Copied
            ? '「' + activeDrive.short_label + '」の指示文をコピーしました。下の「Meta Muse を開く」を押して、そのまま貼り付けて送信してください（写真の添付は不要です）。'
            : '手順1で「指示文をコピーする」を押したら、下のボタンから Meta Muse を開いてそのまま貼り付けます（写真の添付は不要です）。';

          guide.innerHTML =
            '<li>上の「Meta Muse を開く」を押して、InstagramやFacebookと同じ無料アカウントでログインします。</li>' +
            '<li><strong>写真の準備や添付は不要です。</strong>チャット欄にそのまま貼り付けて送信するだけで、素材フォルダの実物データを使って作成が始まります。</li>' +
            '<li>出てきた<strong>動画（1〜2本）を保存</strong>し、Museの<strong>最後の返事の下にある「コピー」を押して</strong>下の手順3へ進んでください。</li>';
        } else {
          card.hidden = true;
          card.innerHTML = '';

          step2Lead.textContent = (stepProgress.step1Copied && typedProd)
            ? '「' + typedProd + '」の指示文をコピーしました。下の「Meta Muse を開く」を押し、商品の写真を1枚添えて貼り付けてください。'
            : '手順1で「指示文をコピーする」を押したら、下のボタンから Meta Muse（meta.ai）を開いて貼り付けるだけです。';

          guide.innerHTML =
            '<li>上の「Meta Muse を開く」を押して、InstagramやFacebookと同じ無料アカウントでログインします。</li>' +
            '<li>チャット欄の「＋」から<strong>商品の写真を1枚添付</strong>し、コピーした文章を<strong>貼り付けて送信</strong>します（手元に写真がない時は文章だけ送れば先に台本3案が出ます）。</li>' +
            '<li>出てきた<strong>動画（1〜2本）を保存</strong>し、Museの<strong>最後の返事の下にある「コピー」を押して</strong>下の手順3へ進んでください。</li>';
        }
      }

      function setProductError(msg) {
        const inp = document.getElementById('inpProduct');
        const err = document.getElementById('inpProductError');
        const hint = document.getElementById('inpProductHint');
        inp.setAttribute('aria-invalid', 'true');
        err.textContent = msg;
        err.hidden = false;
        hint.hidden = true;
      }

      function clearProductError() {
        const inp = document.getElementById('inpProduct');
        const err = document.getElementById('inpProductError');
        const hint = document.getElementById('inpProductHint');
        if (inp) inp.removeAttribute('aria-invalid');
        if (err) {
          err.hidden = true;
          err.textContent = '';
        }
        if (hint) hint.hidden = false;
      }

      function setPdcaProductError(msg) {
        const inp = document.getElementById('inpPdcaProduct');
        const err = document.getElementById('inpPdcaProductError');
        const hint = document.getElementById('inpPdcaProductHint');
        inp.setAttribute('aria-invalid', 'true');
        err.textContent = msg;
        err.hidden = false;
        hint.hidden = true;
      }

      function clearPdcaProductError() {
        const inp = document.getElementById('inpPdcaProduct');
        const err = document.getElementById('inpPdcaProductError');
        const hint = document.getElementById('inpPdcaProductHint');
        if (inp) inp.removeAttribute('aria-invalid');
        if (err) {
          err.hidden = true;
          err.textContent = '';
        }
        if (hint) hint.hidden = false;
      }

      function renderDrivePills() {
        const wrap = document.getElementById('driveProductPills');
        const list = (DATA.driveAssets && DATA.driveAssets.usable_products) || [];
        wrap.innerHTML = list.map((p) => {
          const totalAssets = (p.image_count || 0) + (p.first_party_video_count || 0) + (p.red_video_count || 0);
          return (
            '<button type="button" class="drive-pill" aria-pressed="false" data-drive-key="' + esc(p.product_key) + '">' +
              '<span>' + esc(p.short_label) + '</span>' +
              '<span class="drive-pill-badge">(' + totalAssets + ')</span>' +
            '</button>'
          );
        }).join('');

        wrap.querySelectorAll('[data-drive-key]').forEach((btn) => {
          btn.addEventListener('click', () => {
            const key = btn.getAttribute('data-drive-key');
            clearProductError();
            stepProgress.step1Copied = false;
            if (selectedDriveProduct && selectedDriveProduct.product_key === key) {
              selectedDriveProduct = null;
              document.getElementById('inpProduct').value = '';
            } else {
              selectedDriveProduct = list.find((x) => x.product_key === key) || null;
              if (selectedDriveProduct) {
                document.getElementById('inpProduct').value = selectedDriveProduct.short_label;
              }
            }
            refreshPrompt();
          });
        });
      }

      function refreshPrompt() {
        document.getElementById('quickWorkflowWrap').hidden = activeMode !== 'quick';
        document.getElementById('pdcaFields').hidden = activeMode !== 'pdca';
        document.getElementById('modeBarNote').textContent = activeMode === 'quick'
          ? 'まずは下の「手順1 → 手順2 → 手順3」の順に進めるだけで1本目が完成します。'
          : '投稿から2日後にTikTokの分析スクショ2枚を使って、伸び悩んだ1箇所だけを手直しします。';

        const labelMap = {
          quick: '現在裏側でセットされている指示文（編集不要・コピーボタンで自動コピーされます）',
          pdca: '現在裏側でセットされている改善用の指示文（スクショ2枚と一緒に貼り付け）'
        };
        document.getElementById('promptFrameLabel').textContent = labelMap[activeMode] || labelMap.quick;
        updateDriveAndNextStepUi();
        updateStepperUi();
        document.getElementById('promptPreview').textContent = buildPromptText();
      }

      document.querySelectorAll('.tab-btn[data-mode]').forEach((btn) => {
        btn.addEventListener('click', () => {
          activeMode = btn.getAttribute('data-mode');
          document.querySelectorAll('.tab-btn[data-mode]').forEach((b) => {
            b.setAttribute('aria-selected', String(b === btn));
          });
          refreshPrompt();
        });
      });

      // Bidirectional sync between plain-Japanese checkboxes and advanced selects
      const chkFaceless = document.getElementById('chkFaceless');
      const chkSilent = document.getElementById('chkSilent');
      const selPersona = document.getElementById('selPersona');
      const selAudio = document.getElementById('selAudio');

      chkFaceless.addEventListener('change', () => {
        selPersona.value = chkFaceless.checked ? 'faceless_pov' : 'auto_persona';
        stepProgress.step1Copied = false;
        refreshPrompt();
      });
      selPersona.addEventListener('change', () => {
        chkFaceless.checked = selPersona.value === 'faceless_pov';
        stepProgress.step1Copied = false;
        refreshPrompt();
      });

      chkSilent.addEventListener('change', () => {
        selAudio.value = chkSilent.checked ? 'silent_t4' : 'auto_best';
        stepProgress.step1Copied = false;
        refreshPrompt();
      });
      selAudio.addEventListener('change', () => {
        chkSilent.checked = selAudio.value === 'silent_t4';
        stepProgress.step1Copied = false;
        refreshPrompt();
      });

      document.getElementById('inpProduct').addEventListener('input', () => {
        const val = document.getElementById('inpProduct').value.trim();
        if (val) clearProductError();
        if (selectedDriveProduct && val !== selectedDriveProduct.short_label && val !== selectedDriveProduct.display_name) {
          selectedDriveProduct = null;
        }
        stepProgress.step1Copied = false;
        refreshPrompt();
      });

      document.getElementById('inpPdcaProduct').addEventListener('input', () => {
        if (document.getElementById('inpPdcaProduct').value.trim()) clearPdcaProductError();
        refreshPrompt();
      });

      ['inpOffer', 'selPdcaChannel', 'inpViews', 'inpRet2s', 'inpCliffSec', 'inpCtr', 'inpOrders'].forEach((id) => {
        const el = document.getElementById(id);
        if (!el) return;
        el.addEventListener('input', refreshPrompt);
        el.addEventListener('change', refreshPrompt);
      });

      let copyBtnResetTimer = null;
      function triggerStep1CopySuccess() {
        const copyBtn = document.getElementById('copyPromptBtn');
        stepProgress.step1Copied = true;
        refreshPrompt();
        copyBtn.textContent = 'コピー完了（下の手順2へ）';
        if (copyBtnResetTimer) clearTimeout(copyBtnResetTimer);
        copyBtnResetTimer = setTimeout(() => {
          copyBtn.textContent = '指示文をコピーする';
        }, 3200);
        document.getElementById('step2').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      }

      document.getElementById('copyPromptBtn').addEventListener('click', () => {
        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        if (!activeDrive && !typedProd) {
          setProductError('商品ボタンを1つ選ぶか、ここに売りたい商品名またはURLを1行入力してからコピーボタンを押してください。');
          document.getElementById('inpProduct').focus();
          return;
        }
        clearProductError();
        copyToClipboard(
          document.getElementById('promptPreview').textContent,
          '指示文をコピーしました。手順2の「Meta Muse を開く」へ進んでください',
          triggerStep1CopySuccess
        );
      });

      document.getElementById('copyPdcaBtn').addEventListener('click', () => {
        const pdcaProd = document.getElementById('inpPdcaProduct').value.trim();
        if (!pdcaProd) {
          setPdcaProductError('投稿した商品名を1行入力してからコピーボタンを押してください。');
          document.getElementById('inpPdcaProduct').focus();
          return;
        }
        clearPdcaProductError();
        copyToClipboard(
          document.getElementById('promptPreview').textContent,
          '改善用の指示文をコピーしました。「Meta Muse を開く」からスクショ2枚と一緒に貼り付けてください'
        );
      });

      document.getElementById('copySpaceSetupBtn').addEventListener('click', () => {
        copyToClipboard(buildSpaceSetupText(), '管理者用の専用Space作成文をコピーしました');
      });

      const sharedSpaceParam = new URLSearchParams(window.location.search).get('space');
      if (sharedSpaceParam) {
        try {
          const parsedSp = new URL(sharedSpaceParam);
          if (parsedSp.protocol === 'https:' && (parsedSp.hostname.endsWith('meta.ai') || parsedSp.hostname.endsWith('meta.com'))) {
            const spLink = document.getElementById('openSharedSpaceLink');
            spLink.href = parsedSp.href;
            spLink.hidden = false;
            document.getElementById('navOpenMuseLink').href = parsedSp.href;
          }
        } catch (_e) {}
      }

      document.getElementById('clearRefBtn').addEventListener('click', () => {
        selectedDriveProduct = null;
        selectedVesselPrompt = '';
        selectedRefVideo = null;
        stepProgress.step1Copied = false;
        document.getElementById('inpProduct').value = '';
        refreshPrompt();
      });

      // Open collapsed <details> or switch back to quick mode when navigating to in-page anchors
      const QUICK_ANCHORS = new Set(['#launch', '#step1', '#step2', '#finisher']);
      function ensureQuickModeForHash(h) {
        if (QUICK_ANCHORS.has(h) && activeMode !== 'quick') {
          activeMode = 'quick';
          document.querySelectorAll('.tab-btn[data-mode]').forEach((b) => {
            b.setAttribute('aria-selected', String(b.getAttribute('data-mode') === 'quick'));
          });
          refreshPrompt();
        }
      }
      document.querySelectorAll('a[href^="#"]').forEach((link) => {
        link.addEventListener('click', (ev) => {
          const targetHash = link.getAttribute('href') || '';
          if (QUICK_ANCHORS.has(targetHash) && activeMode !== 'quick') {
            ev.preventDefault();
            ensureQuickModeForHash(targetHash);
            const targetEl = document.querySelector(targetHash);
            if (targetEl) targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
            history.replaceState(null, '', targetHash);
          } else if (targetHash === '#pairs' || targetHash === '#feeds') {
            const d = document.getElementById(targetHash === '#pairs' ? 'pairsDisclosure' : 'adminDisclosure');
            if (d) d.open = true;
          }
        });
      });
      function handleHashDisclosure() {
        const h = window.location.hash;
        ensureQuickModeForHash(h);
        if (h === '#pairs') {
          const d = document.getElementById('pairsDisclosure');
          if (d) d.open = true;
        } else if (h === '#feeds') {
          const d = document.getElementById('adminDisclosure');
          if (d) d.open = true;
        }
      }
      window.addEventListener('hashchange', handleHashDisclosure);
      handleHashDisclosure();

      // =========================================================================
      // STEP 3: Client-Side Browser Video Finisher (Canvas 1080x1920 + WebAudio + MediaRecorder)
      // =========================================================================
      const canvas = document.getElementById('finisherCanvas');
      const ctx = canvas.getContext('2d');
      const jsonArea = document.getElementById('inpFinisherJson');
      const statusEl = document.getElementById('finisherStatus');
      const dlLink = document.getElementById('downloadVideoLink');
      const outCaptionInput = document.getElementById('outCaptionPreview');

      const rootStyles = getComputedStyle(document.documentElement);
      const CANVAS_INK = rootStyles.getPropertyValue('--color-ink').trim() || 'black';
      const CANVAS_PAPER = rootStyles.getPropertyValue('--color-surface').trim() || 'white';
      const CANVAS_ACCENT = rootStyles.getPropertyValue('--color-accent').trim() || 'crimson';
      const CANVAS_MUTED = rootStyles.getPropertyValue('--color-paper-3').trim() || 'gray';

      let clipFiles = [];
      let finisherPlan = null;
      let isRendering = false;
      let previewAnimId = null;

      function isFinisherObject(obj) {
        return Boolean(
          obj &&
          typeof obj === 'object' &&
          !Array.isArray(obj) &&
          (Array.isArray(obj.subtitles) || typeof obj.caption === 'string' || typeof obj.product === 'string')
        );
      }

      // Accepts raw JSON, fenced code blocks, OR Muse's entire final message pasted whole
      function extractJsonObject(raw) {
        const trimmed = String(raw || '').trim();
        if (!trimmed) return null;

        const singleFence = trimmed.match(/\`\`\`(?:json)?\\s*([\\s\\S]*?)\`\`\`/i);
        if (singleFence) {
          try {
            const p = JSON.parse(singleFence[1].trim());
            if (isFinisherObject(p)) return p;
          } catch (_e) {}
        }

        const fenceRegex = /\`\`\`(?:json)?\\s*([\\s\\S]*?)\`\`\`/gi;
        let fm;
        while ((fm = fenceRegex.exec(trimmed)) !== null) {
          try {
            const p = JSON.parse(fm[1].trim());
            if (isFinisherObject(p)) return p;
          } catch (_e) {}
        }

        try {
          const direct = JSON.parse(trimmed);
          if (isFinisherObject(direct)) return direct;
        } catch (_e) {}

        // Balanced-brace scan across prose + JSON reply
        let depth = 0;
        let startIdx = -1;
        let inStr = false;
        let escaped = false;
        const candidates = [];

        for (let i = 0; i < trimmed.length; i++) {
          const ch = trimmed[i];
          if (inStr) {
            if (escaped) {
              escaped = false;
            } else if (ch === '\\\\') {
              escaped = true;
            } else if (ch === '"') {
              inStr = false;
            }
            continue;
          }
          if (ch === '"') {
            inStr = true;
          } else if (ch === '{') {
            if (depth === 0) startIdx = i;
            depth++;
          } else if (ch === '}') {
            if (depth > 0) {
              depth--;
              if (depth === 0 && startIdx >= 0) {
                candidates.push(trimmed.slice(startIdx, i + 1));
                startIdx = -1;
              }
            }
          }
        }

        for (let c = candidates.length - 1; c >= 0; c--) {
          try {
            const parsed = JSON.parse(candidates[c]);
            if (isFinisherObject(parsed)) return parsed;
          } catch (_e) {}
        }

        throw new Error('No finisher JSON found');
      }

      function applyParsedFinisherPlan(parsed, sourceLabel) {
        finisherPlan = parsed;
        jsonArea.removeAttribute('aria-invalid');
        const subCount = Array.isArray(parsed.subtitles) ? parsed.subtitles.length : 0;
        document.getElementById('jsonParseHint').textContent =
          (sourceLabel || '読み取り完了') + '：テロップ ' + subCount + '枚を自動セットしました（' + (parsed.product || '商品データ') + '）';

        if (typeof parsed.speed === 'number' && Number.isFinite(parsed.speed)) {
          const spSel = document.getElementById('inpSpeed');
          const matchOpt = [...spSel.options].find((o) => Math.abs(Number(o.value) - parsed.speed) < 0.001);
          if (matchOpt) spSel.value = matchOpt.value;
        }
        if (typeof parsed.trim_tail_sec === 'number') {
          document.getElementById('inpTrimTail').value = String(parsed.trim_tail_sec);
        }
        if (typeof parsed.burn_subtitles === 'boolean') {
          document.getElementById('selBurnSubs').value = parsed.burn_subtitles ? 'yes' : 'no';
        }
        if (typeof parsed.cta_arrow_from_sec === 'number') {
          document.getElementById('inpArrowSec').value = String(parsed.cta_arrow_from_sec);
        }
        if (typeof parsed.caption === 'string' && parsed.caption.trim()) {
          outCaptionInput.value = parsed.caption.trim();
        }
        stepProgress.step3Ready = true;
        updateStepperUi();
        drawStaticPreviewFrame(1.0);
      }

      function syncPlanFromControls() {
        const raw = jsonArea.value.trim();
        if (!raw) {
          finisherPlan = null;
          jsonArea.removeAttribute('aria-invalid');
          document.getElementById('jsonParseHint').textContent =
            'まだ貼り付けられていません。先に動きを試したい時は「見本で動きを試す」を押してください。';
          drawStaticPreviewFrame(1.0);
          return;
        }
        try {
          const parsed = extractJsonObject(raw);
          if (parsed) applyParsedFinisherPlan(parsed, '読み取り完了');
        } catch (_err) {
          jsonArea.setAttribute('aria-invalid', 'true');
          document.getElementById('jsonParseHint').textContent =
            '仕上げデータが見つかりませんでした。Museの最後の返事（{ "product": … } を含むメッセージ）をコピーして貼り付けてください。';
        }
      }

      jsonArea.addEventListener('input', syncPlanFromControls);

      document.getElementById('pasteFinisherBtn').addEventListener('click', async () => {
        if (navigator.clipboard && navigator.clipboard.readText) {
          try {
            const clipText = await navigator.clipboard.readText();
            if (!clipText || !clipText.trim()) {
              showToast('クリップボードが空です。Museの返事をコピーしてから押してください');
              jsonArea.focus();
              return;
            }
            jsonArea.value = clipText;
            syncPlanFromControls();
            showToast('コピーした返事を貼り付けました');
          } catch (_err) {
            jsonArea.focus();
            showToast('下の入力枠をタップして直接「貼り付け（ペースト）」してください');
          }
        } else {
          jsonArea.focus();
          showToast('下の入力枠をタップして直接「貼り付け（ペースト）」してください');
        }
      });

      document.getElementById('loadSampleFinisherBtn').addEventListener('click', () => {
        jsonArea.value = DATA.sampleFinisherJson;
        const parsed = JSON.parse(DATA.sampleFinisherJson);
        applyParsedFinisherPlan(parsed, '見本データを読み込みました');
        showToast('見本テロップを読み込みました。「プレビュー再生」で動きを確認できます');
      });

      ['inpSpeed', 'inpTrimTail', 'selBurnSubs', 'inpArrowSec'].forEach((id) => {
        document.getElementById(id).addEventListener('change', () => drawStaticPreviewFrame(15.0));
      });

      document.getElementById('inpClipFiles').addEventListener('change', (e) => {
        clipFiles = Array.from(e.target.files || []);
        if (clipFiles.length > 0) {
          document.getElementById('fileDropText').textContent =
            '選択済み（' + clipFiles.length + '本）：' + clipFiles.map((f) => f.name).join(' ＋ ');
          document.getElementById('clipListHint').textContent =
            clipFiles.length + '本の動画を順番につなぎ、つなぎ目の無音をカットして仕上げます。';
          statusEl.textContent = clipFiles.length + '本の動画を選択済 · 「完成動画を書き出す」または「プレビュー再生」を押せます';
          stepProgress.step3Ready = true;
          updateStepperUi();
          drawStaticPreviewFrame(1.0);
        }
      });

      function drawCoverVideo(videoEl, zoom, panX, panY) {
        const vw = videoEl.videoWidth || 1080;
        const vh = videoEl.videoHeight || 1920;
        const clampedZoom = Math.max(1.0, Math.min(1.85, Number(zoom || 1.0)));
        const px = Math.max(-1.0, Math.min(1.0, Number(panX || 0.0)));
        const py = Math.max(-1.0, Math.min(1.0, Number(panY || 0.0)));
        const scale = Math.max(1080 / vw, 1920 / vh) * clampedZoom;
        const dw = vw * scale;
        const dh = vh * scale;
        const extraX = Math.max(0, dw - 1080);
        const extraY = Math.max(0, dh - 1920);
        const dx = -(extraX / 2) - (px * (extraX / 2));
        const dy = -(extraY / 2) - (py * (extraY / 2));
        ctx.drawImage(videoEl, dx, dy, dw, dh);
      }

      const TELOP_ACCENT_STYLES = {
        yellow: { top: '#FFF8B2', bottom: '#FFC41E', outer: '#0D0E12', outerRatio: 0.344, inner: '', innerRatio: 0 },
        gold: { top: '#FFF8B2', bottom: '#FFC41E', outer: '#0D0E12', outerRatio: 0.344, inner: '', innerRatio: 0 },
        pink: { top: '#FFA8CE', bottom: '#FF3E84', outer: '#160A12', outerRatio: 0.376, inner: '#FFFFFF', innerRatio: 0.156 },
        cyan: { top: '#C8F8FF', bottom: '#1CBAEE', outer: '#0A121C', outerRatio: 0.376, inner: '#FFFFFF', innerRatio: 0.156 },
      };

      function stripTelopTags(raw) {
        return String(raw || '').replace(/\{\{(?:yellow|gold|pink|cyan):([^{}]+)\}\}/g, '$1');
      }

      function parseTelopSegments(line, accent, accentColor) {
        const normColor = TELOP_ACCENT_STYLES[String(accentColor || 'yellow').toLowerCase()]
          ? String(accentColor || 'yellow').toLowerCase()
          : 'yellow';
        const tagRe = /\{\{(yellow|gold|pink|cyan):([^{}]+)\}\}/g;
        const rawSegs = [];
        let lastIdx = 0;
        let m;
        while ((m = tagRe.exec(line)) !== null) {
          if (m.index > lastIdx) rawSegs.push({ text: line.slice(lastIdx, m.index), color: null });
          rawSegs.push({ text: m[2], color: m[1].toLowerCase() });
          lastIdx = m.index + m[0].length;
        }
        if (lastIdx < line.length) rawSegs.push({ text: line.slice(lastIdx), color: null });

        const acc = String(accent || '').trim();
        if (!acc) return rawSegs.filter((s) => s.text);

        const out = [];
        for (const seg of rawSegs) {
          if (seg.color || !seg.text.includes(acc)) {
            if (seg.text) out.push(seg);
            continue;
          }
          let rem = seg.text;
          while (rem.includes(acc)) {
            const idx = rem.indexOf(acc);
            if (idx > 0) out.push({ text: rem.slice(0, idx), color: null });
            out.push({ text: acc, color: normColor });
            rem = rem.slice(idx + acc.length);
          }
          if (rem) out.push({ text: rem, color: null });
        }
        return out.filter((s) => s.text);
      }

      function normalizeJetSubtitles(subtitles, maxChunkSec) {
        const limit = Number(maxChunkSec || 1.85);
        const result = [];
        for (const sub of (Array.isArray(subtitles) ? subtitles : [])) {
          if (!sub || !sub.text) continue;
          const txt = String(sub.text).trim();
          const s = Number(sub.start || 0);
          const e = Number(sub.end || 0);
          const dur = e - s;
          const lines = txt.split('\\n').map((x) => x.trim()).filter(Boolean);
          const hasMulti = lines.length >= 2 || /[、。！？!?　 ]/.test(txt);
          if (dur <= limit || sub.lock_chunk || !hasMulti) {
            result.push(sub);
            continue;
          }
          const targetChunks = Math.max(2, Math.round(dur / 1.15));
          let parts = [];
          if (lines.length >= targetChunks) {
            const per = lines.length / targetChunks;
            for (let i = 0; i < targetChunks; i++) {
              const a = Math.round(i * per);
              const b = Math.round((i + 1) * per);
              const p = lines.slice(a, b).join('\\n').trim();
              if (p) parts.push(p);
            }
          }
          if (parts.length < 2) {
            const toks = txt.split(/[\\n、。！？!?　 ]+/).map((x) => x.trim()).filter(Boolean);
            if (toks.length >= 2) {
              const k = Math.min(targetChunks, toks.length);
              const totalLen = toks.reduce((accLen, t) => accLen + stripTelopTags(t).length, 0);
              const goalLen = Math.max(1, totalLen / k);
              let buf = [];
              let bufLen = 0;
              for (let i = 0; i < toks.length; i++) {
                const tLen = stripTelopTags(toks[i]).length;
                if (buf.length > 0 && (bufLen + tLen > goalLen * 1.18 || (toks.length - i) === (k - parts.length - 1))) {
                  parts.push(buf.length <= 2 ? buf.join('\\n') : buf.join(''));
                  buf = [toks[i]];
                  bufLen = tLen;
                } else {
                  buf.push(toks[i]);
                  bufLen += tLen;
                }
              }
              if (buf.length > 0) parts.push(buf.length <= 2 ? buf.join('\\n') : buf.join(''));
            }
          }
          if (parts.length < 2) {
            result.push(sub);
            continue;
          }
          const weights = parts.map((p) => Math.max(1, stripTelopTags(p).replace(/\\n/g, '').length));
          const totalW = weights.reduce((a, b) => a + b, 0);
          let cur = s;
          const origAcc = String(sub.accent || '');
          for (let i = 0; i < parts.length; i++) {
            const segDur = dur * (weights[i] / totalW);
            const nxt = (i === parts.length - 1) ? e : Number((cur + segDur).toFixed(3));
            const cloned = Object.assign({}, sub, {
              start: Number(cur.toFixed(3)),
              end: nxt,
              text: parts[i],
            });
            if (origAcc && !stripTelopTags(parts[i]).includes(origAcc)) cloned.accent = '';
            if (cloned.anim === 'stagger' && !parts[i].includes('\\n')) cloned.anim = 'pop';
            result.push(cloned);
            cur = nxt;
          }
        }
        return result;
      }

      function drawOverlays(timelineSec) {
        const burnSubs = document.getElementById('selBurnSubs').value === 'yes';
        const arrowStart = Number(document.getElementById('inpArrowSec').value || 10.6);

        if (burnSubs && finisherPlan && Array.isArray(finisherPlan.subtitles)) {
          const effectiveSubs = (finisherPlan.jet_cut === false)
            ? finisherPlan.subtitles
            : normalizeJetSubtitles(finisherPlan.subtitles, 1.85);
          const activeSub = effectiveSubs.find(
            (s) => timelineSec >= Number(s.start || 0) && timelineSec <= Number(s.end || 0)
          );
          if (activeSub && activeSub.text) {
            const lines = String(activeSub.text).split('\\n').map((x) => x.trim()).filter(Boolean);
            const acc = activeSub.accent ? String(activeSub.accent) : '';
            const accColor = String(activeSub.accent_color || 'yellow').toLowerCase();
            const isMincho = String(activeSub.style || 'ugc_pop').toLowerCase() === 'mincho_editorial';
            const animMode = String(activeSub.anim || 'pop').toLowerCase();
            const angleDeg = Number(activeSub.angle || 0);
            const SUBTITLE_MAX_W = 820;
            const SUBTITLE_POS_Y = { center: 980, lower: 1310, upper: 420 };
            const ACCENT_SCALE = 1.12;
            const fontStack = isMincho
              ? '"Hiragino Mincho ProN", "YuMincho", "Noto Serif JP", serif'
              : '"Hiragino Kaku Gothic ProN", "BIZ UDPGothic", "Geist", sans-serif';
            const fontWeight = isMincho ? '700 ' : '800 ';

            const parsedLines = lines.map((ln) => parseTelopSegments(ln, acc, accColor));

            function measureParsedLine(segs, fs) {
              const accFs = Math.max(fs + 2, Math.round(fs * ACCENT_SCALE));
              let totalW = 0;
              const widths = [];
              for (const seg of segs) {
                ctx.font = fontWeight + (seg.color ? accFs : fs) + 'px ' + fontStack;
                const w = ctx.measureText(seg.text).width;
                widths.push(w);
                totalW += w;
              }
              return { segs, widths, totalW, accFs };
            }

            ctx.save();
            let fontSize = 64;
            while (fontSize > 48 && parsedLines.some((segs) => measureParsedLine(segs, fontSize).totalW > SUBTITLE_MAX_W)) {
              fontSize -= 2;
            }
            const lineStep = Math.round(fontSize * 1.20);
            const posKey = String(activeSub.position || 'center').trim().toLowerCase();
            const anchorY = SUBTITLE_POS_Y[posKey] || 980;
            const baseY = anchorY - ((lines.length - 1) * (lineStep / 2));

            const subStart = Number(activeSub.start || 0);
            const subEnd = Number(activeSub.end || subStart + 1.0);
            const staggerAt = subStart + 0.36 * (subEnd - subStart);

            if (Math.abs(angleDeg) > 0.05) {
              ctx.translate(540, anchorY);
              ctx.rotate((angleDeg * Math.PI) / 180);
              ctx.translate(-540, -anchorY);
            }

            ctx.textBaseline = 'middle';
            ctx.textAlign = 'left';
            ctx.lineJoin = 'round';

            parsedLines.forEach((segs, idx) => {
              const lineStart = (animMode === 'stagger' && lines.length >= 2 && idx >= 1) ? staggerAt : subStart;
              if (timelineSec < lineStart) return;

              const elapsed = Math.max(0, timelineSec - lineStart);
              let popScale = 1.0;
              let popDy = 0;
              if (animMode !== 'none' && elapsed < 0.09) {
                const p = 1 - (elapsed / 0.09);
                popScale = 1 + 0.13 * p * p;
                popDy = Math.round(14 * p * p);
              }

              const lay = measureParsedLine(segs, fontSize);
              const y = baseY + idx * lineStep;
              let cursorX = 540 - lay.totalW / 2;
              const items = segs.map((seg, si) => {
                const fs = seg.color ? lay.accFs : fontSize;
                const it = {
                  text: seg.text,
                  color: seg.color,
                  fs,
                  x: cursorX,
                  y: y - (seg.color ? Math.round(fontSize * 0.02) : 0),
                };
                cursorX += lay.widths[si];
                return it;
              });

              ctx.save();
              ctx.translate(540, y + popDy);
              ctx.scale(popScale, popScale);
              ctx.translate(-540, -y);

              if (isMincho) {
                // Pass 1: 2-layer soft shadow + fine dark rim
                items.forEach((it) => {
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, 0.65)';
                  ctx.shadowBlur = 16;
                  ctx.shadowOffsetY = 6;
                  ctx.lineWidth = 6;
                  ctx.strokeStyle = '#101216';
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();

                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
                  ctx.shadowBlur = 4;
                  ctx.shadowOffsetY = 2;
                  ctx.lineWidth = 6;
                  ctx.strokeStyle = '#101216';
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();
                });
                // Pass 2: crisp white / champagne gold fill
                items.forEach((it) => {
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  if (it.color) {
                    const grad = ctx.createLinearGradient(0, it.y - it.fs * 0.52, 0, it.y + it.fs * 0.52);
                    grad.addColorStop(0, '#FFF4BA');
                    grad.addColorStop(1, '#FFE066');
                    ctx.fillStyle = grad;
                  } else {
                    ctx.fillStyle = '#FFFFFF';
                  }
                  ctx.fillText(it.text, it.x, it.y);
                });
              } else {
                const baseStroke = Math.max(14, Math.round(fontSize * 0.30));
                // Pass 1: drop shadow + thick outer dark outlines across all segments (zero-gap clean joins)
                items.forEach((it) => {
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  const spec = it.color ? TELOP_ACCENT_STYLES[it.color] : null;
                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, 0.68)';
                  ctx.shadowBlur = 12;
                  ctx.shadowOffsetY = 5;
                  ctx.lineWidth = spec ? Math.max(16, Math.round(fontSize * spec.outerRatio)) : baseStroke;
                  ctx.strokeStyle = spec ? spec.outer : '#0D0E12';
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();
                });
                // Pass 2: inner white sticker rim for pink/cyan emphasis
                items.forEach((it) => {
                  if (!it.color) return;
                  const spec = TELOP_ACCENT_STYLES[it.color];
                  if (!spec || !spec.inner || spec.innerRatio <= 0) return;
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  ctx.lineWidth = Math.max(6, Math.round(fontSize * spec.innerRatio));
                  ctx.strokeStyle = spec.inner;
                  ctx.strokeText(it.text, it.x, it.y);
                });
                // Pass 3: pure white normal fill & glossy 2-stop vertical gradient emphasis fill
                items.forEach((it) => {
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  if (it.color) {
                    const spec = TELOP_ACCENT_STYLES[it.color];
                    const grad = ctx.createLinearGradient(0, it.y - it.fs * 0.52, 0, it.y + it.fs * 0.52);
                    grad.addColorStop(0, spec.top);
                    grad.addColorStop(1, spec.bottom);
                    ctx.fillStyle = grad;
                  } else {
                    ctx.fillStyle = '#FFFFFF';
                  }
                  ctx.fillText(it.text, it.x, it.y);
                });
              }
              ctx.restore();
            });
            ctx.restore();
          }
        }

        if (timelineSec >= arrowStart) {
          const bounce = Math.round(14 * (0.5 + 0.5 * Math.sin(8.8 * timelineSec)));
          const ax = 108 - bounce;
          const ay = 1595 + bounce;
          const tx = ax + 98;
          const ty = ay - 98;
          const dx = ax - tx;
          const dy = ay - ty;
          const len = Math.hypot(dx, dy);
          const ux = dx / len;
          const uy = dy / len;
          const vx = -uy;
          const vy = ux;
          const polyPts = [
            [0, 15],
            [len - 52, 17],
            [len - 58, 42],
            [len, 0],
            [len - 58, -42],
            [len - 52, -17],
            [0, -15],
          ].map(([s, t]) => [tx + ux * s + vx * t, ty + uy * s + vy * t]);

          function traceArrowPoly() {
            ctx.beginPath();
            ctx.moveTo(polyPts[0][0], polyPts[0][1]);
            for (let k = 1; k < polyPts.length; k++) ctx.lineTo(polyPts[k][0], polyPts[k][1]);
            ctx.closePath();
          }

          ctx.save();
          ctx.lineCap = 'round';
          ctx.lineJoin = 'round';

          // Soft shadow + crisp dark outer hairline (2px outside 8px white sticker border)
          ctx.save();
          ctx.shadowColor = 'rgba(0, 0, 0, 0.60)';
          ctx.shadowBlur = 14;
          ctx.shadowOffsetY = 7;
          traceArrowPoly();
          ctx.lineWidth = 20;
          ctx.strokeStyle = '#101216';
          ctx.stroke();
          ctx.restore();

          // Pure white chunky sticker outer border (8px)
          traceArrowPoly();
          ctx.lineWidth = 16;
          ctx.strokeStyle = '#FFFFFF';
          ctx.stroke();

          // Vivid TikTok red polygon body (#F42A35)
          traceArrowPoly();
          ctx.fillStyle = '#F42A35';
          ctx.fill();

          // 3 white click-burst ticks around the arrow tip
          const baseAng = Math.atan2(dy, dx);
          const burstSpecs = [
            [baseAng, 22, 48],
            [baseAng - (44 * Math.PI) / 180, 22, 44],
            [baseAng + (44 * Math.PI) / 180, 22, 44],
          ];
          burstSpecs.forEach(([ang, d0, d1]) => {
            const x0 = ax + Math.cos(ang) * d0;
            const y0 = ay + Math.sin(ang) * d0;
            const x1 = ax + Math.cos(ang) * d1;
            const y1 = ay + Math.sin(ang) * d1;
            ctx.beginPath();
            ctx.moveTo(x0, y0);
            ctx.lineTo(x1, y1);
            ctx.lineWidth = 12;
            ctx.strokeStyle = '#101216';
            ctx.stroke();
            ctx.lineWidth = 8;
            ctx.strokeStyle = '#FFFFFF';
            ctx.stroke();
          });
          ctx.restore();
        }
      }

      function drawStaticPreviewFrame(demoSec) {
        ctx.fillStyle = CANVAS_INK;
        ctx.fillRect(0, 0, 1080, 1920);
        ctx.fillStyle = CANVAS_MUTED;
        ctx.font = '600 38px "Geist", "Hiragino Kaku Gothic ProN", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('完成動画プレビュー (縦型 9:16)', 540, 680);
        ctx.font = '400 28px "Geist", "Hiragino Kaku Gothic ProN", sans-serif';
        if (clipFiles.length > 0 && finisherPlan) {
          ctx.fillText('動画 ' + clipFiles.length + '本 ＋ テロップ読込済', 540, 748);
          ctx.fillText('「プレビュー再生」または「完成動画を書き出す」を押せます', 540, 796);
        } else if (clipFiles.length > 0) {
          ctx.fillText('動画 ' + clipFiles.length + '本 選択済', 540, 748);
          ctx.fillText('2にMuseの返事を貼るか、このまま再生・書き出しできます', 540, 796);
        } else if (finisherPlan) {
          ctx.fillText('テロップ読込済 · 1で動画を選ぶと合成できます', 540, 748);
        } else {
          ctx.fillText('1で動画を選び、2にMuseの返事を貼ると', 540, 748);
          ctx.fillText('ここに中央テロップと左下矢印が合成されます', 540, 796);
        }
        drawOverlays(demoSec);
      }

      document.getElementById('previewFinisherBtn').addEventListener('click', () => {
        if (isRendering) return;
        if (clipFiles.length > 0) {
          renderFinishedVideo(false);
          return;
        }
        if (!finisherPlan) {
          statusEl.textContent = '先に1番で動画ファイルを選ぶか、「見本で動きを試す」を押してから再生してください';
          showToast('先に1番で動画を選ぶか、「見本で動きを試す」を押してください');
          return;
        }
        if (previewAnimId) cancelAnimationFrame(previewAnimId);
        const subs = (finisherPlan && Array.isArray(finisherPlan.subtitles)) ? finisherPlan.subtitles : [];
        const maxSubEnd = subs.reduce((mx, s) => Math.max(mx, Number(s.end || 0)), 0);
        const arrowStart = Number(document.getElementById('inpArrowSec').value || 14.5);
        const previewDur = Math.max(18.0, maxSubEnd + 0.5, arrowStart + 2.5);
        const startMs = performance.now();
        function tick(now) {
          const sec = Math.min(previewDur, (now - startMs) / 1000);
          drawStaticPreviewFrame(sec);
          statusEl.textContent = 'テロップと矢印の配置を再生中 · ' + sec.toFixed(1) + '秒 / ' + previewDur.toFixed(1) + '秒';
          if (now - startMs < previewDur * 1000) {
            previewAnimId = requestAnimationFrame(tick);
          } else {
            statusEl.textContent = 'プレビュー再生が完了しました（動画を選ぶと実映像と合成されます）';
          }
        }
        previewAnimId = requestAnimationFrame(tick);
      });

      document.getElementById('copyCaptionBtn').addEventListener('click', () => {
        const cap = outCaptionInput.value || '#PR 左下のリンクから詳細をチェックしてみてください #TikTokショップ';
        copyToClipboard(cap, 'TikTok投稿用の説明文をコピーしました');
      });

      function pickSupportedMime() {
        const candidates = [
          'video/mp4;codecs=avc1.42E01E,mp4a.40.2',
          'video/mp4',
          'video/webm;codecs=vp9,opus',
          'video/webm;codecs=vp8,opus',
          'video/webm'
        ];
        if (typeof MediaRecorder === 'undefined') return '';
        for (const c of candidates) {
          if (MediaRecorder.isTypeSupported(c)) return c;
        }
        return '';
      }

      async function renderFinishedVideo(recordMode) {
        if (clipFiles.length === 0) {
          showToast('先に「1. Museで保存した動画ファイルを選ぶ」から動画を選択してください');
          document.getElementById('inpClipFiles').focus();
          return;
        }
        if (isRendering) return;
        isRendering = true;
        if (previewAnimId) cancelAnimationFrame(previewAnimId);
        dlLink.hidden = true;

        const exportBtn = document.getElementById('exportVideoBtn');
        const previewBtn = document.getElementById('previewFinisherBtn');
        exportBtn.disabled = true;
        previewBtn.disabled = true;

        const speed = Number(document.getElementById('inpSpeed').value || 1.15);
        const trimTail = Math.max(0, Number(document.getElementById('inpTrimTail').value || 0.45));
        const mime = pickSupportedMime();

        if (recordMode && !mime) {
          statusEl.textContent = 'お使いのブラウザが動画書き出しに非対応です（Safari 18以降 または Chrome で開いてください）';
          isRendering = false;
          exportBtn.disabled = false;
          previewBtn.disabled = false;
          return;
        }

        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        const audioCtx = new AudioCtx();
        const destNode = audioCtx.createMediaStreamDestination();

        const canvasStream = canvas.captureStream(30);
        const combinedTracks = [
          ...canvasStream.getVideoTracks(),
          ...destNode.stream.getAudioTracks()
        ];
        const mixedStream = new MediaStream(combinedTracks);

        const chunks = [];
        const recorder = recordMode
          ? new MediaRecorder(mixedStream, { mimeType: mime, videoBitsPerSecond: 6000000 })
          : null;

        if (recorder) {
          recorder.ondataavailable = (ev) => {
            if (ev.data && ev.data.size > 0) chunks.push(ev.data);
          };
        }

        const videoEl = document.createElement('video');
        videoEl.playsInline = true;
        videoEl.crossOrigin = 'anonymous';
        videoEl.muted = false;
        const mediaSource = audioCtx.createMediaElementSource(videoEl);
        mediaSource.connect(destNode);
        if (!recordMode) mediaSource.connect(audioCtx.destination);

        // 画面が隠れると描画が止まり、録画に抜けができる。続きから録らず、やり直してもらう
        let hiddenWhileRecording = false;
        const onVisibilityChange = () => {
          if (!recordMode || !document.hidden) return;
          hiddenWhileRecording = true;
          videoEl.pause();
        };
        const assertStillVisible = () => {
          if (hiddenWhileRecording) throw new Error('hidden while recording');
        };
        document.addEventListener('visibilitychange', onVisibilityChange);

        if (recorder) recorder.start(100);
        const clipTrims = (finisherPlan && Array.isArray(finisherPlan.clip_trims))
          ? finisherPlan.clip_trims
          : null;
        const useAssembledTimeline = clipTrims !== null;
        const effectiveSubsForZoom = (finisherPlan && Array.isArray(finisherPlan.subtitles))
          ? ((finisherPlan.jet_cut === false) ? finisherPlan.subtitles : normalizeJetSubtitles(finisherPlan.subtitles, 1.85))
          : [];
        const autoJumpZoom = !clipTrims && (!finisherPlan || finisherPlan.jet_cut !== false);
        const shotPlan = clipTrims
          ? clipTrims.map((ct, idx) => ({
              clipIdx: Math.max(0, Math.min(clipFiles.length - 1, Number(ct && ct.clip !== undefined ? ct.clip : idx))),
              ct: ct || {},
            }))
          : clipFiles.map((_f, idx) => ({ clipIdx: idx, ct: null }));

        const clipUrls = clipFiles.map((f) => URL.createObjectURL(f));
        let loadedClipIdx = -1;
        let outTimelineElapsed = 0;
        let rawSourceOffset = 0;
        let trimmedOffset = 0;

        try {
          for (let i = 0; i < shotPlan.length; i++) {
            const { clipIdx, ct } = shotPlan[i];
            if (loadedClipIdx !== clipIdx) {
              videoEl.src = clipUrls[clipIdx];
              await new Promise((resolve, reject) => {
                videoEl.onloadedmetadata = () => resolve();
                videoEl.onerror = () => reject(new Error('動画ファイルの読み込みに失敗しました'));
              });
              loadedClipIdx = clipIdx;
            }

            const rawDur = Number(videoEl.duration || 0);
            let cStart = 0;
            let cEnd = Math.max(0.4, rawDur - trimTail);
            let shotZoom = 1.0;
            let shotPanX = 0.0;
            let shotPanY = 0.0;
            if (ct) {
              cStart = Math.max(0, Number(ct.start || 0));
              if (ct.end !== undefined && ct.end !== null && ct.end !== '') {
                cEnd = Number(ct.end);
              } else if (ct.duration !== undefined && ct.duration !== null && ct.duration !== '') {
                cEnd = cStart + Number(ct.duration);
              } else {
                cEnd = Math.max(cStart + 0.4, rawDur - trimTail);
              }
              if (rawDur > 0) {
                cStart = Math.min(cStart, Math.max(0, rawDur - 0.2));
                cEnd = Math.min(rawDur, Math.max(cStart + 0.2, cEnd));
              }
              shotZoom = Number(ct.zoom || 1.0);
              shotPanX = Number(ct.pan_x || 0.0);
              shotPanY = Number(ct.pan_y || 0.0);
            }
            const effDur = Math.max(0.2, cEnd - cStart);

            if (cStart > 0 || loadedClipIdx === clipIdx) {
              await new Promise((resolve) => {
                let settled = false;
                const done = () => {
                  if (settled) return;
                  settled = true;
                  videoEl.onseeked = null;
                  resolve();
                };
                videoEl.onseeked = done;
                videoEl.currentTime = cStart;
                setTimeout(done, 400);
              });
            } else {
              videoEl.currentTime = cStart;
            }
            videoEl.playbackRate = speed;
            await audioCtx.resume();
            assertStillVisible();
            await videoEl.play();

            await new Promise((resolve) => {
              function stepFrame() {
                if (videoEl.paused || videoEl.ended || videoEl.currentTime >= cEnd) {
                  videoEl.pause();
                  resolve();
                  return;
                }
                const clipElapsed = Math.max(0, videoEl.currentTime - cStart);
                const currentSourceSec = useAssembledTimeline
                  ? (trimmedOffset + clipElapsed)
                  : (rawSourceOffset + videoEl.currentTime);
                const currentOutSec = outTimelineElapsed + (clipElapsed / speed);
                let liveZoom = shotZoom;
                if (autoJumpZoom && effectiveSubsForZoom.length > 0) {
                  const beatIdx = effectiveSubsForZoom.findIndex(
                    (s) => currentSourceSec >= Number(s.start || 0) && currentSourceSec <= Number(s.end || 0)
                  );
                  if (beatIdx >= 0 && beatIdx % 2 === 1) liveZoom = 1.12;
                }
                drawCoverVideo(videoEl, liveZoom, shotPanX, shotPanY);
                drawOverlays(currentSourceSec);
                statusEl.textContent = recordMode
                  ? '書き出し中 (' + (i + 1) + '/' + shotPlan.length + 'カット目) · 完成尺 ' + currentOutSec.toFixed(1) + '秒'
                  : '実動画プレビュー再生中 (' + (i + 1) + '/' + shotPlan.length + 'カット目) · ' + currentOutSec.toFixed(1) + '秒';
                requestAnimationFrame(stepFrame);
              }
              requestAnimationFrame(stepFrame);
            });
            assertStillVisible();

            rawSourceOffset += rawDur;
            trimmedOffset += (cEnd - cStart);
            outTimelineElapsed += effDur / speed;
          }

          if (recorder) {
            await new Promise((resolve) => {
              recorder.onstop = () => resolve();
              recorder.stop();
            });
            assertStillVisible();
            const isMp4 = mime.includes('mp4');
            const ext = isMp4 ? 'mp4' : 'webm';
            const blob = new Blob(chunks, { type: mime });
            const outUrl = URL.createObjectURL(blob);
            dlLink.href = outUrl;
            dlLink.download = 'tiktok_shop_finished.' + ext;
            dlLink.textContent = '完成動画を保存';
            dlLink.hidden = false;
            stepProgress.step3Exported = true;
            updateStepperUi();
            statusEl.textContent = '完成しました（' + outTimelineElapsed.toFixed(1) + '秒）· 「完成動画を保存」を押して端末に保存してください';
          } else {
            statusEl.textContent = '実動画プレビュー完了（' + outTimelineElapsed.toFixed(1) + '秒）· 「完成動画を書き出す」で保存用ファイルを作成できます';
          }
        } catch (err) {
          if (hiddenWhileRecording) {
            statusEl.textContent = '画面が隠れて録画が途切れました。この画面を開いたまま、もう一度「完成動画を書き出す」を押してください';
            showToast('画面が隠れたため、書き出しをやり直してください');
          } else {
            statusEl.textContent = '書き出しエラー：' + (err && err.message ? err.message : String(err));
          }
        } finally {
          document.removeEventListener('visibilitychange', onVisibilityChange);
          if (recorder && recorder.state !== 'inactive') recorder.stop();
          clipUrls.forEach((u) => URL.revokeObjectURL(u));
          audioCtx.close().catch(() => {});
          isRendering = false;
          exportBtn.disabled = false;
          previewBtn.disabled = false;
        }
      }

      document.getElementById('exportVideoBtn').addEventListener('click', () => {
        renderFinishedVideo(true);
      });

      drawStaticPreviewFrame(1.0);

      // =========================================================================
      // Inspiration Catalog, Natural A/B Pairs & Admin Feeds
      // =========================================================================
      function initCatalogControls() {
        const cats = Array.from(new Set(DATA.entries.map((e) => e.category).filter(Boolean))).sort();
        const catSel = document.getElementById('fltCategory');
        cats.forEach((c) => {
          const opt = document.createElement('option');
          opt.value = c;
          opt.textContent = c;
          catSel.appendChild(opt);
        });

        const chipWrap = document.getElementById('vesselChips');
        const allChip = '<button type="button" class="chip-btn" aria-pressed="true" data-chip-vessel="">すべて (' + DATA.entries.length + ')</button>';
        const vChips = DATA.vessels.map((v) => {
          const cnt = (DATA.stats.vessel_distribution && DATA.stats.vessel_distribution[v.id]) || 0;
          const plainName = VESSEL_CHIP_LABEL[v.id] || v.name;
          return '<button type="button" class="chip-btn" aria-pressed="false" data-chip-vessel="' + esc(v.id) + '">' + esc(plainName) + ' (' + cnt + ')</button>';
        }).join('');
        chipWrap.innerHTML = allChip + vChips;

        chipWrap.querySelectorAll('[data-chip-vessel]').forEach((btn) => {
          btn.addEventListener('click', () => {
            filterVessel = btn.getAttribute('data-chip-vessel');
            visibleLimit = 18;
            syncChipStates();
            renderCatalog();
          });
        });

        catSel.addEventListener('change', () => { filterCategory = catSel.value; visibleLimit = 18; renderCatalog(); });
        document.getElementById('fltBrand').addEventListener('change', (e) => { filterBrand = e.target.value; visibleLimit = 18; renderCatalog(); });
        document.getElementById('fltPeriod').addEventListener('change', (e) => { filterPeriod = e.target.value; visibleLimit = 18; renderCatalog(); });
        document.getElementById('fltSearch').addEventListener('input', (e) => { filterQuery = e.target.value.trim().toLowerCase(); visibleLimit = 18; renderCatalog(); });

        const resetAll = () => {
          filterVessel = '';
          filterCategory = '';
          filterBrand = '';
          filterPeriod = '';
          filterQuery = '';
          visibleLimit = 18;
          catSel.value = '';
          document.getElementById('fltBrand').value = '';
          document.getElementById('fltPeriod').value = '';
          document.getElementById('fltSearch').value = '';
          syncChipStates();
          renderCatalog();
        };
        document.getElementById('resetFiltersBtn').addEventListener('click', resetAll);
        document.getElementById('emptyResetBtn').addEventListener('click', resetAll);
        document.getElementById('loadMoreBtn').addEventListener('click', () => {
          visibleLimit += 24;
          renderCatalog();
        });
      }

      function syncChipStates() {
        document.querySelectorAll('[data-chip-vessel]').forEach((b) => {
          b.setAttribute('aria-pressed', String(b.getAttribute('data-chip-vessel') === filterVessel));
        });
      }

      function renderCatalog() {
        const filtered = DATA.entries.filter((e) => {
          if (filterVessel && e.vessel_id !== filterVessel) return false;
          if (filterCategory && e.category !== filterCategory) return false;
          if (filterBrand && e.brand_tier !== filterBrand) return false;
          if (filterPeriod && e.period !== filterPeriod) return false;
          if (filterQuery) {
            const hay = (e.hook_text + ' ' + e.caption_excerpt + ' ' + e.transcript_excerpt + ' ' + e.handle + ' ' + e.product_hint + ' ' + e.reusable_blueprint).toLowerCase();
            if (!hay.includes(filterQuery)) return false;
          }
          return true;
        });

        const grid = document.getElementById('catalogGrid');
        const emptyEl = document.getElementById('catalogEmpty');
        const moreWrap = document.getElementById('loadMoreWrap');
        const countLbl = document.getElementById('catalogCountLabel');

        countLbl.textContent = '表示中 ' + filtered.length + '本（全' + DATA.entries.length + '本 · 最新の投稿 ' + DATA.stats.latest_entry_posted_at + ' · 再生数の集計 ' + DATA.syncedAt + '）';

        if (filtered.length === 0) {
          grid.innerHTML = '';
          emptyEl.hidden = false;
          moreWrap.hidden = true;
          return;
        }

        emptyEl.hidden = true;
        const slice = filtered.slice(0, visibleLimit);
        moreWrap.hidden = filtered.length <= visibleLimit;
        document.getElementById('loadMoreBtn').textContent = 'さらに表示する';

        grid.innerHTML = slice.map((e) => {
          const vLabel = VESSEL_CHIP_LABEL[e.vessel_id] || e.vessel_id;
          const durPart = e.duration_sec ? (e.duration_sec + '秒') : '短尺';
          const headline = e.hook_text || e.caption_excerpt;
          let bp = e.reusable_blueprint || e.why_it_worked || '';
          if (
            !bp &&
            e.caption_excerpt &&
            e.caption_excerpt !== headline &&
            !headline.includes(e.caption_excerpt.slice(0, 16)) &&
            !e.caption_excerpt.includes(headline.slice(0, 16))
          ) {
            bp = e.caption_excerpt;
          }
          return (
            '<article class="video-card">' +
              '<div>' +
                '<div class="card-meta-top">' +
                  '<span class="card-vessel-tag">' + esc(vLabel) + '</span>' +
                  '<span>' + esc(e.category) + '</span>' +
                '</div>' +
                '<h3 class="card-hook">' + esc(headline) + '</h3>' +
                '<div class="card-metrics">' +
                  '<span><strong>' + Number(e.views_per_day || 0).toLocaleString() + '</strong> 再生/日</span>' +
                  '<span>計 ' + Number(e.views || 0).toLocaleString() + '</span>' +
                  '<span>' + esc(durPart) + '</span>' +
                '</div>' +
                (bp ? '<p class="card-blueprint" style="margin-top: var(--space-xs);">' + esc(bp) + '</p>' : '') +
              '</div>' +
              '<div>' +
                '<div class="card-actions">' +
                  '<button type="button" class="btn-outline" data-clone-id="' + esc(e.id) + '">この構成で作る</button>' +
                  '<a class="link-action" href="' + esc(e.url) + '" target="_blank" rel="noopener">元の動画を見る ↗</a>' +
                '</div>' +
              '</div>' +
            '</article>'
          );
        }).join('');

        grid.querySelectorAll('[data-clone-id]').forEach((btn) => {
          btn.addEventListener('click', () => {
            const vid = btn.getAttribute('data-clone-id');
            const found = DATA.entries.find((x) => x.id === vid);
            if (!found) return;
            activeMode = 'quick';
            document.querySelectorAll('.tab-btn[data-mode]').forEach((b) => {
              b.setAttribute('aria-selected', String(b.getAttribute('data-mode') === 'quick'));
            });
            selectedVesselPrompt = found.vessel_id;
            selectedRefVideo = found;

            const typedProd = document.getElementById('inpProduct').value.trim();
            const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
            refreshPrompt();

            if (activeDrive || typedProd) {
              clearProductError();
              copyToClipboard(
                document.getElementById('promptPreview').textContent,
                '@' + found.handle + ' のお手本構成で指示文をコピーしました。手順2へ進んでください',
                triggerStep1CopySuccess
              );
            } else {
              document.getElementById('step1').scrollIntoView({ behavior: 'smooth', block: 'start' });
              document.getElementById('inpProduct').focus({ preventScroll: true });
              showToast('お手本構成をセットしました。手順1で商品を選んで「指示文をコピーする」を押してください');
            }
          });
        });
      }

      function renderAbPairs() {
        const tbody = document.getElementById('abPairsBody');
        tbody.innerHTML = DATA.sameAccountPairs.map((p) => (
          '<tr>' +
            '<td data-label="投稿者 / 倍率"><strong>@' + esc(p.handle) + '</strong><br><span class="mono" style="color: var(--color-accent);">日次再生 ' + esc(p.vpd_ratio) + '倍差</span></td>' +
            '<td data-label="伸びた動画（' + Number(p.win.views_per_day).toLocaleString() + '/日）">' + esc(p.win.hook || '冒頭実演') + '<br><span class="mono" style="color: var(--color-muted);">' + Number(p.win.views_per_day).toLocaleString() + ' 再生/日</span></td>' +
            '<td data-label="伸びなかった動画との違い">比較側：' + esc(p.lose.hook || '説明先行') + '<br><span style="color: var(--color-ink-2);">決定差：' + esc(p.key_diff || '最初の主張を映像で確かめられるまでの秒数差') + '</span></td>' +
            '<td data-label="実物リンク"><a href="' + esc(p.win.url) + '" target="_blank" rel="noopener">伸びた動画 ↗</a><br><a href="' + esc(p.lose.url) + '" target="_blank" rel="noopener" style="color: var(--color-muted);">比較動画 ↗</a></td>' +
          '</tr>'
        )).join('');
      }

      function selectFeedDoc(id) {
        const doc = DATA.feeds.find((f) => f.id === id) || DATA.feeds[0];
        const fullUrl = BASE + '/' + doc.path;
        document.getElementById('readerTitleLabel').textContent = doc.title + ' (' + doc.path + ')';
        document.getElementById('readerContentPre').textContent = doc.raw;
        document.getElementById('openReaderRawLink').href = fullUrl;
        document.getElementById('copyReaderUrlBtn').onclick = () => copyToClipboard(fullUrl, doc.path + ' のURLをコピーしました');
      }

      function renderFeeds() {
        const tbody = document.getElementById('feedsTableBody');
        tbody.innerHTML = DATA.feeds.map((f) => {
          const fullUrl = BASE + '/' + f.path;
          return (
            '<tr>' +
              '<td data-label="配信ファイル"><strong class="mono">' + esc(f.path) + '</strong><br><span>' + esc(f.title) + '</span></td>' +
              '<td data-label="役割">' + esc(f.role) + '</td>' +
              '<td data-label="形式" class="mono">' + esc(f.format) + '</td>' +
              '<td data-label="操作">' +
                '<div style="display:flex;flex-wrap:wrap;gap:var(--space-xs);">' +
                  '<button type="button" class="btn-outline" data-read-feed="' + esc(f.id) + '">中身を見る</button>' +
                  '<button type="button" class="btn-outline" data-copy-url="' + esc(fullUrl) + '">URLコピー</button>' +
                '</div>' +
              '</td>' +
            '</tr>'
          );
        }).join('');

        tbody.querySelectorAll('[data-read-feed]').forEach((btn) => {
          btn.addEventListener('click', () => {
            selectFeedDoc(btn.getAttribute('data-read-feed'));
            document.getElementById('docReaderPanel').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          });
        });
        tbody.querySelectorAll('[data-copy-url]').forEach((btn) => {
          btn.addEventListener('click', () => {
            copyToClipboard(btn.getAttribute('data-copy-url'), '配信URLをコピーしました');
          });
        });
        selectFeedDoc('llms');
      }

      renderDrivePills();
      initCatalogControls();
      renderCatalog();
      renderAbPairs();
      renderFeeds();
      refreshPrompt();
      syncPlanFromControls();
    })();
  </script>
</body>
</html>
`;

fs.writeFileSync(path.join(DIST_DIR, 'index.html'), html, 'utf8');

const sizeKb = (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1);
const llmsKb = (Buffer.byteLength(expandedLlms, 'utf8') / 1024).toFixed(1);
console.log(`Built dist/ successfully (BASE_URL=${BASE_URL})`);
console.log(`- index.html (OS v9.2 Self-Explanatory 3-Step Narrative Workflow + Drive Sync + Finisher): ${sizeKb} KB`);
console.log(`- llms.txt (1-URL Self-Contained Master Brain + Clean Monid Digest): ${llmsKb} KB`);
console.log(`- Clean catalog entries: ${cleanEntries.length}, Clean formats: ${liveDb.vessels.length}, Clean A/B pairs: ${(liveDb.same_account_ab_pairs || []).length}`);
