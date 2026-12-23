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

  // Prefer cutting at a natural punctuation or separator boundary if past 55% of maxLen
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
const vesselsSpec = JSON.parse(readContent('data/vessels_and_prompts.v1.json'));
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
      `- **${dp.display_name}**（${cnts.join('＋')}）：代表素材直DL \`${anchorUrl}\` ｜ フォルダ \`${dp.folder_url}\` ｜ 注意：${dp.ng_summary}`
    );
  }

  lines.push(
    '',
    `- Monid集計母数：累計収集 ${liveDb.stats.total_collected_videos.toLocaleString()}本 ／ 直近30日好調 ${liveDb.stats.active_30d_winners.toLocaleString()}本 ／ 違反・禁止型除外済みクリーン収録 ${cleanEntries.length}本（規約リスク・注意書きノイズ 0件）`,
    '- 使い方：商品名だけ差し替える「横転」は厳禁。下の実物から「1シーン目の役割（STOP/PAYOFF/CHOOSE）・感情の動かし方・秒割り密度」だけをスワイプして自商材の生口コミへ転写すること。',
    '',
    '### 5-1. 福島式クリーン4型（T1〜T4）の現役トップ実例'
  );

  for (const v of liveDb.vessels || []) {
    const topForVessel = cleanEntries.filter((e) => e.vessel_id === v.id).slice(0, 2);
    lines.push(`\n#### [${v.code}] ${v.name}（${v.duration_guide}）`);
    for (const item of topForVessel) {
      const dur = item.duration_sec ? `${item.duration_sec}s` : '-';
      const bp = item.reusable_blueprint ? ` ｜ 骨格: ${cleanDigestText(item.reusable_blueprint, 240)}` : '';
      lines.push(
        `- @${item.handle}（${Number(item.views_per_day).toLocaleString()}再生/日・${dur}・${item.category}）：「${cleanDigestText(item.hook_text || item.caption_excerpt, 115)}」${bp}`
      );
    }
  }

  lines.push(`\n### 5-2. 同一投稿者・クリーン天然A/Bペア（${ratioSpan}）から判明した絶対法則`);
  for (const p of (liveDb.same_account_ab_pairs || []).slice(0, 6)) {
    const winHook = cleanDigestText(p.win.hook || '0秒実演直撃', 85);
    lines.push(
      `- @${p.handle}（日次再生 ${p.vpd_ratio}倍差）：勝ち「${winHook}」（${Number(p.win.views_per_day).toLocaleString()}/日） vs 負け「${cleanDigestText(p.lose.hook || '説明・告知先行', 68)}」（${Number(p.lose.views_per_day).toLocaleString()}/日） → ${cleanDigestText(p.key_diff || '最初の主張を画で確かめられるまでの秒数差', 120)}`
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
    burn_subtitles: true,
    cta_arrow_from_sec: 14.5,
    caption: '#PR 駅の改札前でコード忘れた絶望がこれで終わった。薄めケースならそのまま直挿しできる #モバイルバッテリー #ガジェット #TikTokショップ',
    subtitles: [
      { start: 0.0, end: 2.4, text: '駅の改札前で充電2%になって\nコード忘れた時のあの絶望', accent: 'あの絶望' },
      { start: 2.4, end: 5.4, text: 'この端子一体型に変えて\n一生終わった', accent: '端子一体型' },
      { start: 7.0, end: 11.2, text: '薄めのケースなら\nそのまま奥までカチッと挿さる', accent: 'そのまま' },
      { start: 11.2, end: 14.5, text: '分厚いケースだけ非対応だから\nそこだけ気をつけて', accent: '非対応' },
      { start: 14.5, end: 17.5, text: 'ありがとうAnker\n全カラーは左下のリンクから', accent: 'ありがとう' },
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
    title: '1URL自己完結マスター外部脳（llms.txt / v9.1 素材ドライブ＆おまかせ運転対応）',
    path: 'llms.txt',
    role: '初心者おまかせ自動運転・共有素材ドライブ直DL目録・福島式4段階台本エンジン・クリーン4型・48h仮説検証PDCAを1ファイルに凝縮',
    format: 'Plain Text / Markdown',
    raw: expandedLlms,
  },
  {
    id: 'drive-assets',
    title: `共有素材ドライブ（TTSオートフロー）自動同期カタログ（実素材${(driveAssets.usable_products || []).length}商材＋共通素材）`,
    path: 'data/drive_assets_live.v1.json',
    role: 'Google Drive親フォルダ（1OPd1eGR5EpWh3-QVqDrG1W86MjlGoMuW）から使える自社素材・基準写真の uc?export=download 直DLリンクを自動抽出（参考動画は除外）',
    format: 'JSON',
    raw: readContent('data/drive_assets_live.v1.json'),
  },
  {
    id: 'winning-hooks',
    title: `日次クリーンMonid勝ち動画図鑑${cleanEntries.length}本＆A/BペアJSON（違反・禁止型0件）`,
    path: 'data/winning_hooks_live.v1.json',
    role: `直近30日好調${liveDb.stats.active_30d_winners}本から違反・禁止型${liveDb.stats.purged_non_compliant_candidates}件を自動除外した純粋クリーンデータ`,
    format: 'JSON',
    raw: JSON.stringify({ ...liveDb, entries: liveDb.entries.slice(0, 6) }, null, 2) + `\n// ... 全${cleanEntries.length}本収録（生ファイルを参照）`,
  },
  {
    id: 'vessels-spec',
    title: '福島式・構成＆台本4段階エンジン・クリーン4型・実売PDCA仕様',
    path: 'data/vessels_and_prompts.v1.json',
    role: 'MOL×STOP/PAYOFF/CHOOSE、疑問会話順プロット＆感情起伏、EX-005/007/008/011執筆規則、敵対的N1選抜の構造定義',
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
    role: 'プロットと原稿の分離、クリーン4型、公式Muse Video 2人物名ロック＆10秒連結、仕上げJSON秒数鉄則',
    format: 'Markdown',
    raw: readContent('muse/SCRIPT_HANDBOOK.md'),
  },
  {
    id: 'muse-vm-finisher',
    title: 'Muse Secure VM 用 Pillow＋FFmpeg 完成動画フィニッシャー',
    path: 'scripts/muse_vm_finisher.py',
    role: 'MuseクラウドLinux VM内で無音トリム・倍速・中央息継ぎテロップ・強調帯・左下矢印を合成しMP4を直接出力',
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
    role: 'ラベル崩れ・容器変形・指破綻・モーフ・語尾切れ・BGM混入の修復オペレータ',
    format: 'JSON',
    raw: readContent('data/muse2_prompt_brain.v1.json'),
  },
  {
    id: 'cases-db',
    title: '検証済みサンプル案件ドシエ（クリーン4型・会話順プロット見本）',
    path: 'data/cases_db.v1.json',
    role: 'カームセブン・センスウェアのN1抽出3軸とMOL→会話順プロット→完成台本の実例',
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
  <title>TikTok Shop × Meta Muse 2 かんたん勝ち動画スタジオ（v9.1 福島式エンジン＆素材ドライブ直結）</title>
  <meta name="description" content="禁止型・違反動画を排除したクリーンDBと福島式・構成＆台本スキルを100% Meta Museで実行。未知商材の生口コミN1調査・会話順プロット・マルチアングル動画生成から完成動画書き出し・48h仮説検証PDCAまで一貫実行。">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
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
      line-height: 1.6;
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
      max-width: 84rem;
      margin-inline: auto;
      padding-inline: var(--page-gutter);
    }

    /* N6 · Newspaper Masthead */
    .nav-mast {
      display: grid;
      gap: var(--space-xs);
      padding-top: var(--space-lg);
      text-align: center;
    }
    .mast-issue {
      margin: 0;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      letter-spacing: 0.06em;
      color: var(--color-muted);
      font-variant-numeric: tabular-nums;
    }
    .mast-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-display);
      line-height: 1.12;
      letter-spacing: -0.02em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .mast-sub {
      margin: 0 auto;
      max-width: 64ch;
      font-size: var(--text-sm);
      color: var(--color-ink-2);
    }
    .mast-nav {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: var(--space-xs) var(--space-lg);
      padding-top: var(--space-2xs);
    }
    .mast-link {
      display: inline-flex;
      align-items: center;
      min-height: 2.75rem;
      padding-inline: var(--space-xs);
      font-size: var(--text-sm);
      font-weight: 600;
      line-height: 1;
      text-decoration: none;
      white-space: nowrap;
      border-bottom: 2px solid transparent;
      transition: color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .mast-link:hover {
        color: var(--color-accent);
        border-bottom-color: var(--color-accent);
      }
    }
    .mast-rule-double {
      border: 0;
      border-top: var(--rule-hair) solid var(--color-ink);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
      height: var(--space-2xs);
      margin: var(--space-xs) 0 0;
    }

    .reveal {
      opacity: 0;
      transform: translateY(8px);
      animation: reveal var(--dur-long) var(--ease-out) forwards;
      animation-delay: calc(var(--i, 0) * 60ms);
    }
    @keyframes reveal {
      to { opacity: 1; transform: none; }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 150ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 150ms !important;
      }
      .reveal { animation: reveal-reduced 150ms linear forwards; }
      @keyframes reveal-reduced { to { opacity: 1; transform: none; } }
    }

    /* H2 · Split Diptych Hero — padding-bottom >= 1.3x padding-top */
    .hero-diptych {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xl);
      padding-top: var(--space-lg);
      padding-bottom: var(--space-xl);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    @media (min-width: 62rem) {
      .hero-diptych {
        grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
        gap: var(--space-2xl);
        align-items: start;
      }
    }

    .section-block {
      padding-top: var(--space-xl);
      padding-bottom: var(--space-2xl);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .section-block--tinted {
      background-color: var(--color-paper-2);
      padding-inline: var(--space-md);
      padding-top: var(--space-lg);
      padding-bottom: var(--space-xl);
    }
    .section-head {
      display: grid;
      gap: var(--space-xs);
      margin-bottom: var(--space-lg);
      max-width: 65ch;
    }
    .section-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-xl);
      line-height: 1.2;
      letter-spacing: -0.015em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .section-desc {
      margin: 0;
      color: var(--color-ink-2);
      font-size: var(--text-base);
    }

    .mode-tabs {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
      padding-bottom: var(--space-sm);
      margin-bottom: var(--space-md);
    }
    .tab-btn {
      appearance: none;
      background: var(--color-surface);
      color: var(--color-ink-2);
      border: var(--rule-hair) solid var(--color-rule-2);
      min-height: 2.75rem;
      padding-inline: var(--space-md);
      font-family: var(--font-body);
      font-size: var(--text-sm);
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out), transform var(--dur-micro) var(--ease-out);
    }
    .tab-btn[aria-selected="true"] {
      background: var(--color-ink);
      color: var(--color-paper);
      border-color: var(--color-ink);
    }
    @media (hover: hover) and (pointer: fine) {
      .tab-btn:not([aria-selected="true"]):hover {
        background: var(--color-paper-2);
        color: var(--color-ink);
      }
    }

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
      min-height: 1lh;
      font-size: var(--text-xs);
      color: var(--color-muted);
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
      border-radius: 0;
      outline: 2px solid transparent;
      outline-offset: 1px;
      transition: background-color var(--dur-micro) var(--ease-out);
    }
    .textarea-ctrl {
      min-height: 11rem;
      resize: vertical;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      line-height: 1.5;
    }
    .file-label-wrap {
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 4.5rem;
      padding: var(--space-md);
      background-color: var(--color-surface);
      border: 1px dashed var(--color-rule-2);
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
    .btn-primary:disabled, .btn-outline:disabled,
    .tab-btn:disabled, .chip-btn:disabled,
    [aria-disabled="true"] {
      opacity: 0.55;
      cursor: not-allowed;
    }

    .prompt-frame {
      border-top: 2px solid var(--color-ink);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
      background-color: var(--color-surface);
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
    .prompt-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
    }
    .btn-primary, .btn-outline {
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
      border: 1px solid var(--color-ink);
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out), transform var(--dur-micro) var(--ease-out);
    }
    .btn-primary {
      background-color: var(--color-ink);
      color: var(--color-paper);
      border-color: var(--color-ink);
    }
    .btn-outline {
      background-color: transparent;
      color: var(--color-ink);
      border-color: var(--color-rule-2);
    }
    @media (hover: hover) and (pointer: fine) {
      .btn-primary:hover:not(:disabled) {
        background-color: var(--color-accent);
        color: var(--color-accent-ink);
        border-color: var(--color-accent);
        transform: translateY(-1px);
      }
      .btn-outline:hover:not(:disabled) {
        background-color: var(--color-paper-2);
        border-color: var(--color-ink);
        transform: translateY(-1px);
      }
    }
    .btn-primary:active, .btn-outline:active {
      transform: translateY(0);
    }

    .prompt-pre {
      margin: 0;
      max-height: 18rem;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: var(--font-mono);
      font-size: var(--text-sm);
      line-height: 1.55;
      color: var(--color-ink);
    }

    .pdca-banner {
      margin-bottom: var(--space-md);
      padding: var(--space-sm) var(--space-md);
      background-color: var(--color-accent-tint);
      border-left: 3px solid var(--color-accent);
      font-size: var(--text-sm);
    }

    /* Finisher Layout */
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
    }
    .finisher-canvas {
      width: 100%;
      max-width: 19rem;
      aspect-ratio: 9 / 16;
      background-color: var(--color-ink);
      border: var(--rule-hair) solid var(--color-rule-2);
      display: block;
    }
    .finisher-status {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      text-align: center;
      min-height: 1lh;
    }

    /* Right Column: 6 Vessels Hairline Directory */
    .vessels-rail {
      display: grid;
      gap: 0;
      border-top: 2px solid var(--color-ink);
    }
    .vessels-rail-head {
      padding-block: var(--space-sm);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
    }
    .vessels-rail-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-style: normal;
      font-size: var(--text-lg);
      line-height: 1.2;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .vessel-row {
      display: grid;
      gap: var(--space-2xs);
      padding-block: var(--space-sm);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .vessel-row-top {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: var(--space-xs);
    }
    .vessel-name {
      margin: 0;
      font-size: var(--text-base);
      font-weight: 600;
      color: var(--color-ink);
    }
    .vessel-code {
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      color: var(--color-accent);
      margin-right: var(--space-xs);
    }
    .vessel-dur {
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .vessel-desc {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
    }
    .vessel-row-actions {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-sm);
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

    /* T4 · Numbered Stat Strip */
    .stat-strip {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: var(--space-md) var(--space-lg);
      padding-block: var(--space-lg);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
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
      padding-inline: var(--space-sm);
      background-color: var(--color-surface);
      color: var(--color-ink-2);
      border: 1px solid var(--color-rule-2);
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
      gap: var(--space-lg);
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
      border: var(--rule-hair) solid var(--color-rule-2);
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
      line-height: 1.5;
    }
    .card-caution {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-warn);
      background-color: var(--color-warn-tint);
      padding: var(--space-2xs) var(--space-xs);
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
      border: var(--rule-hair) solid var(--color-rule-2);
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

    .reader-panel {
      margin-top: var(--space-lg);
      border-top: 2px solid var(--color-ink);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
      background-color: var(--color-surface);
      padding: var(--space-md);
    }
    .reader-pre {
      margin: 0;
      max-height: 26rem;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      line-height: 1.6;
      color: var(--color-ink);
    }

    .foot-dense {
      padding-top: var(--space-xl);
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      line-height: 1.7;
      color: var(--color-muted);
    }
    .foot-dense p {
      margin: 0 0 var(--space-xs);
      max-width: 92ch;
    }

    .toast {
      position: fixed;
      right: var(--page-gutter);
      bottom: max(var(--space-lg), env(safe-area-inset-bottom));
      z-index: var(--z-toast);
      background-color: var(--color-ink);
      color: var(--color-paper);
      padding: var(--space-sm) var(--space-md);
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

    .drive-shelf {
      margin-bottom: var(--space-md);
      padding: var(--space-md);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule-2);
    }
    .drive-shelf-head {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: var(--space-xs);
      margin-bottom: var(--space-xs);
    }
    .drive-shelf-title {
      margin: 0;
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink);
    }
    .drive-pills {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs);
      margin-top: var(--space-xs);
    }
    .drive-pill {
      display: inline-flex;
      align-items: center;
      gap: var(--space-2xs);
      min-height: 2.75rem;
      padding: var(--space-2xs) var(--space-sm);
      background-color: var(--color-paper);
      color: var(--color-ink);
      border: 1px solid var(--color-rule-2);
      font-family: var(--font-body);
      font-size: var(--text-sm);
      font-weight: 600;
      cursor: pointer;
    }
    @media (hover: hover) and (pointer: fine) {
      .drive-pill:hover {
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
    .drive-active-card {
      margin-top: var(--space-sm);
      padding: var(--space-sm);
      background-color: var(--color-paper-2);
      border-left: 3px solid var(--color-accent);
      font-size: var(--text-xs);
      color: var(--color-ink-2);
    }
    .beginner-cta-box {
      margin-top: var(--space-md);
      padding: var(--space-md);
      background-color: var(--color-surface);
      border-top: 2px solid var(--color-ink);
      border-right: var(--rule-hair) solid var(--color-rule-2);
      border-bottom: var(--rule-hair) solid var(--color-rule-2);
      border-left: var(--rule-hair) solid var(--color-rule-2);
    }
    .beginner-cta-btn {
      width: 100%;
      min-height: 3.25rem;
      font-size: var(--text-md);
    }
    .next-step-steps {
      margin: var(--space-sm) 0 0;
      padding-left: 1.25rem;
      font-size: var(--text-sm);
      color: var(--color-ink);
      line-height: 1.65;
    }
    .disclosure-box {
      margin-top: var(--space-sm);
      border: var(--rule-hair) solid var(--color-rule-2);
      background-color: var(--color-surface);
    }
    .disclosure-summary {
      display: flex;
      align-items: center;
      min-height: 2.75rem;
      padding: var(--space-xs) var(--space-sm);
      font-size: var(--text-sm);
      font-weight: 600;
      color: var(--color-ink-2);
      cursor: pointer;
    }
    .disclosure-body {
      padding: var(--space-sm) var(--space-md) var(--space-md);
      border-top: var(--rule-hair) solid var(--color-rule);
    }
  </style>
</head>
<body>
  <div class="page-shell">
    <header class="nav-mast reveal" style="--i: 0">
      <p class="mast-issue" id="mastIssueLine">100% META MUSE BRAIN · 素材ドライブ直結 (${(driveAssets.usable_products || []).length}商材自動同期) · クリーンDB ${cleanEntries.length}本 · ${liveDb.synced_at}</p>
      <h1 class="mast-title">TikTok Shop × Muse 2 かんたん勝ち動画スタジオ</h1>
      <p class="mast-sub">プロンプト作成も専門設定も不要。素材ドライブから商品を選ぶか、売りたい商品名・URLを1つ入れるだけで、Meta Museが口コミ調査・台本3案・映像生成まで全自動で進めます</p>
      <nav class="mast-nav" aria-label="主要セクション">
        <a class="mast-link" href="#launch">1クリック作成</a>
        <a class="mast-link" href="#finisher">完成動画仕上げ</a>
        <a class="mast-link" href="#catalog">勝ち動画図鑑</a>
        <a class="mast-link" href="#pairs">天然A/B比較</a>
        <a class="mast-link" href="#feeds">外部脳・素材DB</a>
      </nav>
      <hr class="mast-rule-double" aria-hidden="true">
    </header>

    <main>
      <section id="launch" class="hero-diptych reveal" style="--i: 1" aria-labelledby="launchHeading">
        <div>
          <div class="section-head">
            <h2 class="section-title" id="launchHeading">STEP 1：商品を選ぶか、名前を1つ入れるだけ（プロンプト不要）</h2>
            <p class="section-desc">難しい指示文を考える必要はありません。共有素材ドライブにある商品はボタンを押すだけ、新しい商品は名前かURLを1行入れて下のボタンを押すだけで、最適な型・台本・映像をMuseが全自動で組み立てます。</p>
          </div>

          <div class="mode-tabs" role="tablist" aria-label="作業モード">
            <button type="button" class="tab-btn" role="tab" id="tabQuick" aria-selected="true" data-mode="quick">新しく動画を作る（かんたん自動）</button>
            <button type="button" class="tab-btn" role="tab" id="tabPdca" aria-selected="false" data-mode="pdca">投稿48時間後の改善（スクショ2枚）</button>
          </div>

          <div id="quickFields">
            <div class="drive-shelf" aria-labelledby="driveShelfHeading">
              <div class="drive-shelf-head">
                <h3 class="drive-shelf-title" id="driveShelfHeading">A. 共有素材ドライブ（TTSオートフロー）にある商品から1タップで選ぶ（写真準備も不要）</h3>
                <a class="link-action" href="${driveAssets.parent_folder_url}" target="_blank" rel="noopener">共有素材ドライブを開く</a>
              </div>
              <p class="field-hint" style="margin: 0;">選ぶだけでGoogle Drive上の実物写真・自社撮影動画と案件NGルールがMuseへ自動連携されます。</p>
              <div class="drive-pills" id="driveProductPills" role="group" aria-label="共有素材ドライブ登録済み商品"></div>
              <div class="drive-active-card" id="driveSelectedCard" hidden aria-live="polite"></div>
            </div>

            <div class="field">
              <label class="field-label" for="inpProduct">B. または売りたい商品名・商品ページURLを1行だけ入力（ドライブ未登録の未知商材もすべてOK）</label>
              <input class="input-ctrl" id="inpProduct" type="text" aria-describedby="inpProductHint inpProductError" placeholder="例: マーナ 冷凍ごはん容器 / Anker直挿し充電器 / Amazonや楽天のURL">
              <p class="field-hint" id="inpProductError" role="alert" hidden style="color: var(--color-accent); font-weight: 600;"></p>
              <p class="field-hint" id="inpProductHint">美容以外のキッチン用品・家電・食品・雑貨でも、商品名かURLを1つ入れるだけで口コミから自動調査します。</p>
            </div>

            <div class="beginner-cta-box">
              <div class="prompt-actions" style="margin-bottom: var(--space-xs);">
                <button type="button" class="btn-primary beginner-cta-btn" id="copyPromptBtn">この商品の「おまかせ作成スタート文」をワンクリックコピー</button>
                <a class="btn-outline" id="openSharedSpaceLink" href="#" target="_blank" rel="noopener" hidden>共有 Muse Space を直接開く</a>
                <button type="button" class="btn-outline" id="clearRefBtn" hidden>選択をリセット</button>
              </div>
              <ol class="next-step-steps" id="nextStepGuide" aria-live="polite">
                <li>上のボタンを押して「おまかせ作成スタート文」をコピーします（自分でプロンプトを考える必要はありません）。</li>
                <li>Meta Muse を開き、<strong>手元にある商品の写真を1枚だけ添付</strong>して、そのまま貼り付けて送信するだけです。</li>
              </ol>
            </div>

            <details class="disclosure-box">
              <summary class="disclosure-summary">こだわり条件を追加する（セール価格が決まっている時・顔出しNG指定の時だけ開く）</summary>
              <div class="disclosure-body">
                <div class="form-grid form-grid-2">
                  <div class="field">
                    <label class="field-label" for="inpOffer">確認済みの価格・特典（任意）</label>
                    <input class="input-ctrl" id="inpOffer" type="text" placeholder="例: 公式ショップ20%OFF">
                    <p class="field-hint">空欄のままなら価格や割引率を勝手に捏造せず、安全な感謝締め・左下リンク案内にします。</p>
                  </div>
                  <div class="field">
                    <label class="field-label" for="selPersona">出演スタイル（初期値：自動最適）</label>
                    <select class="select-ctrl" id="selPersona">
                      <option value="auto_persona" selected>商品に合わせてMuseにおまかせ（推奨）</option>
                      <option value="face_lock">人物あり固定（冒頭リアクション＋手元マクロ）</option>
                      <option value="faceless_pov">顔出しなし固定（全カット手元・袖口POVのみ）</option>
                    </select>
                  </div>
                </div>
                <div class="field">
                  <label class="field-label" for="selAudio">音声・ナレーション方式（初期値：自動最適）</label>
                  <select class="select-ctrl" id="selAudio">
                    <option value="auto_best" selected>商品に一番売れる方式をMuseにおまかせ（推奨：無発話T4含む）</option>
                    <option value="muse_voice">モードA：Muse肉声入り（日本語セリフ＋生活音）</option>
                    <option value="foley_tiktok_tts">モードB：生活音のみ＋TikTok読み上げ用原稿</option>
                    <option value="silent_t4">モードC：声なし・物理デモ＆ありがとう感謝締め（型T4）</option>
                  </select>
                </div>
              </div>
            </details>
          </div>

          <div id="pdcaFields" hidden>
            <div class="pdca-banner" id="pdcaDiagnosisBox" aria-live="polite"></div>
            <div class="form-grid form-grid-2">
              <div class="field">
                <label class="field-label" for="inpPdcaProduct">投稿した商品名</label>
                <input class="input-ctrl" id="inpPdcaProduct" type="text" aria-describedby="inpPdcaProductError" placeholder="例: マーナ 冷凍ごはん容器">
                <p class="field-hint" id="inpPdcaProductError" role="alert" hidden style="color: var(--color-accent); font-weight: 600;"></p>
                <p class="field-hint">文字で数字を入力しなくても、TikTokの「維持率グラフ」と「Shop売上」のスクショ2枚をMuseに貼るだけで判定できます。</p>
              </div>
              <div class="field">
                <label class="field-label" for="selPdcaChannel">判定方法</label>
                <select class="select-ctrl" id="selPdcaChannel">
                  <option value="screenshot_auto">かんたん：スクショ2枚をMuseに貼って自動判定（推奨）</option>
                  <option value="organic">数値で指定：オーガニック投稿</option>
                  <option value="ad_ok">数値で指定：GMV広告（採算クリア）</option>
                  <option value="ad_ng">数値で指定：GMV広告（採算未達・注文不足）</option>
                </select>
              </div>
            </div>
            <div class="form-grid form-grid-4" id="pdcaManualNums" hidden>
              <div class="field">
                <label class="field-label" for="inpViews">48h再生数</label>
                <input class="input-ctrl tnum" id="inpViews" type="number" min="0" value="1400">
              </div>
              <div class="field">
                <label class="field-label" for="inpRet2s">2秒維持率%（任意）</label>
                <input class="input-ctrl tnum" id="inpRet2s" type="number" min="0" max="100" placeholder="42">
              </div>
              <div class="field">
                <label class="field-label" for="inpCliffSec">中盤離脱崖の秒（任意）</label>
                <input class="input-ctrl tnum" id="inpCliffSec" type="number" min="0" max="60" step="0.5" placeholder="7.5">
              </div>
              <div class="field">
                <label class="field-label" for="inpCtr">商品リンクCTR%（任意）</label>
                <input class="input-ctrl tnum" id="inpCtr" type="number" min="0" max="100" step="0.1" placeholder="0.6">
              </div>
              <div class="field">
                <label class="field-label" for="inpOrders">注文数（CV）</label>
                <input class="input-ctrl tnum" id="inpOrders" type="number" min="0" value="0">
              </div>
            </div>
            <div class="beginner-cta-box">
              <button type="button" class="btn-primary beginner-cta-btn" id="copyPdcaBtn">48時間改善のおまかせ文をワンクリックコピー</button>
              <p class="field-hint" style="margin: var(--space-xs) 0 0;">コピーしたら Meta Muse を開き、「維持率グラフ」と「Shop売上」のスクショ2枚と一緒に貼り付けて送信するだけです。</p>
            </div>
          </div>

          <details class="disclosure-box" id="adminDisclosure">
            <summary class="disclosure-summary">管理者・上級者メニュー（初心者配布用の Shared Space 作成 ／ 裏で送信される指示文の確認）</summary>
            <div class="disclosure-body">
              <p class="field-hint" style="margin-top: 0;">
                <strong>初心者にコピペすらさせたくない場合（初回1回だけ）</strong>：下の「配布用 Shared Space 作成文をコピー」を押して Meta Muse に貼り付け、できた Space の右上「…」→「共有（Shared Space）」からリンクを発行してメンバーに配ってください。受け取った初心者は Space 内で商品ボタンを押すか商品名を1行入れるだけで使えます。
              </p>
              <div class="prompt-actions" style="margin-bottom: var(--space-sm);">
                <button type="button" class="btn-outline" id="copySpaceSetupBtn">配布用 Shared Space 作成文をコピー（管理者用）</button>
              </div>
              <div class="prompt-frame" style="margin-top: 0;">
                <div class="prompt-bar">
                  <span class="prompt-caption" id="promptFrameLabel">自動生成されるおまかせ送信文（編集不要）</span>
                </div>
                <pre class="prompt-pre" id="promptPreview" tabindex="0"></pre>
              </div>
            </div>
          </details>
        </div>

        <aside class="vessels-rail" aria-labelledby="vesselsRailHeading">
          <div class="vessels-rail-head">
            <h3 class="vessels-rail-title" id="vesselsRailHeading">福島式クリーン4型（禁止型ゼロ）</h3>
          </div>
          <div id="vesselsList"></div>
        </aside>
      </section>

      <section id="finisher" class="section-block section-block--tinted reveal" style="--i: 2" aria-labelledby="finisherHeading">
        <div class="section-head">
          <h2 class="section-title" id="finisherHeading">STEP 2：完成動画フィニッシャー（無音カット・中央テロップ・左下矢印を自動合成）</h2>
          <p class="section-desc">編集アプリは不要です。Meta Museで生成して保存した動画クリップ（1〜4本）を選び、Museが最後に出力した「仕上げJSON」を貼り付けて書き出しボタンを押すと、ブラウザ内だけで無音余白カット・倍速・息継ぎテロップ・ラストの左下カート矢印を合成した投稿用動画ファイルを生成します（外部サーバーへの送信ゼロ）。</p>
        </div>

        <div class="finisher-layout">
          <div>
            <div class="field" style="margin-bottom: var(--space-md);">
              <span class="field-label" id="clipFilesHeading">1. Museで保存した動画クリップを選択（複数選択で自動連結・順番どおり）</span>
              <label class="file-label-wrap" for="inpClipFiles">
                <input class="sr-file-input" id="inpClipFiles" type="file" accept="video/mp4,video/webm,video/quicktime,video/*" multiple aria-labelledby="clipFilesHeading">
                <span id="fileDropText">ここを押して動画ファイル（MP4 / MOV / WebM）を1〜4本選択</span>
              </label>
              <p class="field-hint" id="clipListHint">未選択時は右のプレビュー画面でテロップと左下矢印の配置見本を確認できます</p>
            </div>

            <div class="form-grid form-grid-4">
              <div class="field">
                <label class="field-label" for="inpSpeed">テンポ倍速</label>
                <select class="select-ctrl" id="inpSpeed">
                  <option value="1.0">1.00x（等速）</option>
                  <option value="1.15" selected>1.15x（標準テンポ）</option>
                  <option value="1.25">1.25x（高速TikTok）</option>
                </select>
              </div>
              <div class="field">
                <label class="field-label" for="inpTrimTail">各クリップ末尾トリム秒</label>
                <input class="input-ctrl tnum" id="inpTrimTail" type="number" min="0" max="2" step="0.05" value="0.45">
              </div>
              <div class="field">
                <label class="field-label" for="selBurnSubs">テロップ焼き込み</label>
                <select class="select-ctrl" id="selBurnSubs">
                  <option value="yes" selected>焼き込む（そのまま投稿可）</option>
                  <option value="no">焼き込まない（TikTok内TTS用）</option>
                </select>
              </div>
              <div class="field">
                <label class="field-label" for="inpArrowSec">左下矢印の開始秒</label>
                <input class="input-ctrl tnum" id="inpArrowSec" type="number" min="0" max="60" step="0.5" value="14.5">
              </div>
            </div>

            <div class="field" style="margin-bottom: var(--space-md);">
              <label class="field-label" for="inpFinisherJson">2. Museが出力した「仕上げテロップ＆#PRキャプションJSON」</label>
              <textarea class="textarea-ctrl" id="inpFinisherJson" spellcheck="false"></textarea>
              <p class="field-hint" id="jsonParseHint">JSONを貼り付けると倍速・末尾トリム・矢印秒数・テロップが自動で反映されます</p>
            </div>

            <div class="prompt-actions">
              <button type="button" class="btn-outline" id="previewFinisherBtn">プレビュー再生</button>
              <button type="button" class="btn-primary" id="exportVideoBtn">投稿用の完成動画を書き出す</button>
              <button type="button" class="btn-outline" id="copyCaptionBtn">#PRキャプションをコピー</button>
              <a class="btn-primary" id="downloadVideoLink" hidden download="tiktok_shop_finished.mp4">完成動画を保存</a>
            </div>
          </div>

          <div class="canvas-stage">
            <canvas class="finisher-canvas" id="finisherCanvas" width="1080" height="1920" aria-label="縦型9:16完成動画プレビュー"></canvas>
            <p class="finisher-status mono" id="finisherStatus">1080×1920 (9:16) · 待機中</p>
          </div>
        </div>
      </section>

      <section class="stat-strip reveal tnum" style="--i: 3" aria-label="Monid勝ち動画データベース稼働状況">
        <div class="stat-cell">
          <span class="stat-num">${liveDb.stats.total_collected_videos.toLocaleString()}</span>
          <span class="stat-label">Monid累計収集TikTok Shop動画</span>
        </div>
        <div class="stat-cell">
          <span class="stat-num">${liveDb.stats.active_30d_winners.toLocaleString()}</span>
          <span class="stat-label">直近30日以内の好調勝ち動画</span>
        </div>
        <div class="stat-cell">
          <span class="stat-num">${liveDb.stats.watched_frame_analyzed.toLocaleString()}</span>
          <span class="stat-label">0.1秒フレーム＆実音声の構造解剖本数</span>
        </div>
        <div class="stat-cell">
          <span class="stat-num">${liveDb.stats.monitored_creators.toLocaleString()}</span>
          <span class="stat-label">日次監視中のShop実績クリエイター</span>
        </div>
      </section>

      <section id="catalog" class="section-block reveal" style="--i: 4" aria-labelledby="catalogHeading">
        <div class="section-head">
          <h2 class="section-title" id="catalogHeading">クリーン勝ち動画図鑑（違反・禁止型除外済み・全商材への構造スワイプボード）</h2>
          <p class="section-desc">薬機法・景表法リスクやコンプレックス名指し、根拠不明セール煽りを含む動画は収録前に完全除外済みです。どのカードの「この構造でMuse起動」を押しても、安全に1シーン目の役割と感情動線だけをあなたの商材へスワイプできます。</p>
        </div>

        <div class="vessel-chips" role="group" aria-label="クリーン4型で絞り込む" id="vesselChips"></div>

        <div class="form-grid form-grid-4">
          <div class="field">
            <label class="field-label" for="fltCategory">カテゴリ</label>
            <select class="select-ctrl" id="fltCategory">
              <option value="">すべてのカテゴリ</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltBrand">商材タイプ</label>
            <select class="select-ctrl" id="fltBrand">
              <option value="">すべて（新興＋定番）</option>
              <option value="新興・D2C商材">新興・D2C商材（失敗場面STOP・物理デモ勝負）</option>
              <option value="有名・定番商材">有名・定番商材（結果先出し・比較検証）</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltPeriod">集計期間</label>
            <select class="select-ctrl" id="fltPeriod">
              <option value="">全期間（直近90日好調）</option>
              <option value="直近1ヶ月">直近30日以内の急上昇のみ</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltSearch">フック・商材キーワード検索</label>
            <input class="input-ctrl" id="fltSearch" type="search" placeholder="例: 麻辣湯 / リップ / 寝坊">
          </div>
        </div>

        <div class="filter-summary-bar">
          <span id="catalogCountLabel" class="mono">読み込み中…</span>
          <button type="button" class="link-action" id="resetFiltersBtn">絞り込みを初期状態に戻す</button>
        </div>

        <div class="catalog-grid" id="catalogGrid"></div>

        <div id="catalogEmpty" class="empty-state" hidden>
          <h3>条件に一致する勝ち動画が見つかりませんでした</h3>
          <p>検索語を短くするか、型・カテゴリの絞り込みを解除すると他のジャンルの勝ち骨格を確認できます。</p>
          <button type="button" class="btn-outline" id="emptyResetBtn">すべての絞り込みを解除</button>
        </div>

        <div style="margin-top: var(--space-lg);" id="loadMoreWrap">
          <button type="button" class="btn-outline" id="loadMoreBtn">さらに表示する</button>
        </div>
      </section>

      <section id="pairs" class="section-block section-block--tinted reveal" style="--i: 5" aria-labelledby="pairsHeading">
        <div class="section-head">
          <h2 class="section-title" id="pairsHeading">同一投稿者・クリーン天然A/B対照ペア比較（${abMaxRatioLabel}）</h2>
          <p class="section-desc">規約リスクのある組を除外した上で、同じクリエイター・同じフォロワー基盤でありながら1日あたり再生数が${abSpanLabel}割れたクリーン実動画ペアです。この決定差は1URL外部脳（llms.txt）に直接埋め込まれています。</p>
        </div>

        <table class="spec-table tnum" aria-label="同一アカウント天然A/Bペア比較表">
          <thead>
            <tr>
              <th>投稿者 / 日次再生倍率</th>
              <th>伸びた動画の冒頭と秒割り</th>
              <th>伸びなかった動画との決定差</th>
              <th>実物確認</th>
            </tr>
          </thead>
          <tbody id="abPairsBody"></tbody>
        </table>
      </section>

      <section id="feeds" class="section-block reveal" style="--i: 6" aria-labelledby="feedsHeading">
        <div class="section-head">
          <h2 class="section-title" id="feedsHeading">Muse外部脳・構造化データ配信エンドポイント</h2>
          <p class="section-desc">Meta Museが1回のアクセスで全知識と最新Monid上位フックを取り込める自己完結型 llms.txt を中心に、既存v7系の互換JSONもすべて配信しています。</p>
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
            <div class="prompt-actions">
              <button type="button" class="btn-outline" id="copyReaderUrlBtn">URLをコピー</button>
              <a class="btn-outline" id="openReaderRawLink" href="${BASE_URL}/llms.txt" target="_blank" rel="noopener">生ファイルを開く</a>
            </div>
          </div>
          <pre class="reader-pre" id="readerContentPre" tabindex="0"></pre>
        </div>
      </section>
    </main>

    <footer class="foot-dense">
      <p>TikTok Shop × Meta Muse 2 External Brain &amp; Video Finisher (OS v9.1) · 100% Meta Muse Brain + Shared Drive Direct Sync + Official Meta OSS Ready · Clean DB Sync: ${liveDb.synced_at} · Active 30d Pool: ${liveDb.stats.active_30d_winners.toLocaleString()} videos (Purged ${liveDb.stats.purged_non_compliant_candidates} non-compliant candidates).</p>
      <p>クリーンDB＆外枠4点ハードロック：禁止型・違反リスク動画はDB収録時に完全除外 ／ 未確認の価格・割引率・期限・実績の捏造禁止 ／ 薬機法・景表法・属性名指しNG表現の遮断 ／ 実物 @Image1 物理一致（AI顔の偽効能ビフォーアフター禁止） ／ 根拠口コミとの矛盾禁止。</p>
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

      let filterVessel = '';
      let filterCategory = '';
      let filterBrand = '';
      let filterPeriod = '';
      let filterQuery = '';
      let visibleLimit = 18;

      const VESSEL_SHORT = {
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
        toastTimer = setTimeout(() => el.classList.remove('is-visible'), 2600);
      }

      function copyToClipboard(text, label) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(
            () => showToast(label || 'コピーしました'),
            () => fallbackSelectCopy(text)
          );
        } else {
          fallbackSelectCopy(text);
        }
      }

      function fallbackSelectCopy(text) {
        const pre = document.getElementById('promptPreview');
        pre.textContent = text;
        const range = document.createRange();
        range.selectNodeContents(pre);
        const sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        showToast('テキストを選択しました（Cmd+C / Ctrl+C でコピーしてください）');
      }

      function diagnosePdca() {
        const channelVal = document.getElementById('selPdcaChannel').value;
        document.getElementById('pdcaManualNums').hidden = channelVal === 'screenshot_auto';

        if (channelVal === 'screenshot_auto') {
          return {
            code: 'VISION_2_SCREENSHOTS',
            title: 'スクショ2枚（維持率グラフ＋Shop売上CTR/注文）によるMuse画像認識PDCA',
            action: 'いいね率0.5%基準は使いません。添付したスクショから「0〜2秒落ち」「中盤〇秒の崖」「完視聴後の商品リンクCTR不足（感謝締めへ差替）」「商品ページ側の期待ズレ（動画作り直し停止）」をMuseが直接読み取り、該当する1クリップだけを再生成します。'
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
            title: 'GMV勝ちプロット＆MOA確定（注文発生＋採算適合）',
            action: '中盤プロット〜終盤MOAとKF1（@Image2）は完全固定し、広告摩耗を防ぐ「別の型（T1〜T4）による冒頭2秒フック3本（Clip 1のみ）」を横展開生成する。'
          };
        }
        if (views < 200 && orders === 0 && channelVal === 'organic') {
          return {
            code: 'HOLD_OBSERVE',
            title: '母数不足（再生200未満・初期配信中）',
            action: '早合点で台本を捨てず48時間経過まで観察継続。ショップリンク紐付けと投稿時間帯のみ確認する。'
          };
        }

        const weakHook = views < 1000 || (ret2s !== null && ret2s < 35);
        if (!weakHook && orders >= 1 && channelVal !== 'ad_ng') {
          return {
            code: 'WINNER_SCALE_3',
            title: '勝ちプロット確定（再生1,000以上＋注文発生）',
            action: '中盤プロット〜終盤MOAを勝ち骨格として完全固定し、同じ中盤へ直結する「別型の冒頭2秒フック3本」を一括生成する。'
          };
        }
        if (weakHook) {
          return {
            code: 'HOOK_SWAP_3',
            title: '冒頭0〜2秒のMOL接続負け（中盤の物理デモまで届いていない）',
            action: '中盤〜終盤（Clip 2以降）とKF1は1秒も触らず、1シーン目の役割を STOP（失敗1場面）／PAYOFF（結果言い切り）／T4（無発話物理デモ）に変えた「冒頭0〜2.5秒（Clip 1）3案」だけを再生成する。'
          };
        }
        if (ctr !== null && ctr >= 1.5 && orders === 0) {
          return {
            code: 'PAGE_MISMATCH_STOP',
            title: '商品リンクは押されている（CTR良好）が注文ゼロ（飛び先商品ページの価格・送料・レビュー断絶）',
            action: '動画は機能しているため作り直さない。キャプションで価格帯・対象条件を事前明示するか商品ページ側を見直す。'
          };
        }
        if (cliffSec !== null && cliffSec >= 3.0) {
          return {
            code: 'MID_CLIFF_SWAP',
            title: '中盤 ' + cliffSec.toFixed(1) + '秒付近でのプロット会話順離脱崖',
            action: '当たった冒頭0〜2.5秒と終盤は完全固定し、' + cliffSec.toFixed(1) + '秒付近の1クリップだけをセリフ抜きの「1.5秒無言の超接写物理デモ」へ差し替える。'
          };
        }
        return {
          code: 'CLOSING_SWAP',
          title: '冒頭〜中盤は突破したがMOA（商品リンクCTR）が不足（ラスト3秒の誘導課題）',
          action: '当たった冒頭〜中盤は完全固定し、ラスト3秒のMOAだけを「ありがとう[商品名]（感謝締め）＋左下矢印」または「購入直前の残り摩擦1つの確認案内」へ差し替える。'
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
          box.innerHTML = '<strong>MOL→MOA実売PDCA [' + esc(d.code) + ']：' + esc(d.title) + '</strong><br>' + esc(d.action);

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

          return (
            masterUrl + ' のSTEP Dに従い、全体を作り直さず【' + d.code + '：' + d.title + '】の1変数差し替えだけを実行・生成してください。\\n' +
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
          lines.push('・優先して含めたい型：' + (VESSEL_SHORT[selectedVesselPrompt] || selectedVesselPrompt) + '（残り2案は別の型で対比提案）');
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

        document.querySelectorAll('[data-drive-key]').forEach((btn) => {
          const isMatch = activeDrive && btn.getAttribute('data-drive-key') === activeDrive.product_key;
          btn.setAttribute('aria-pressed', String(Boolean(isMatch)));
        });

        if (activeDrive) {
          const anchor = activeDrive.primary_anchor_asset || {};
          const cntParts = [];
          if (activeDrive.image_count) cntParts.push('基準写真 ' + activeDrive.image_count + '枚');
          if (activeDrive.first_party_video_count) cntParts.push('自社動画 ' + activeDrive.first_party_video_count + '本');
          if (activeDrive.red_video_count) cntParts.push('RED補助 ' + activeDrive.red_video_count + '本');
          card.hidden = false;
          card.innerHTML =
            '<strong>素材ドライブ連携ON：' + esc(activeDrive.display_name) + '</strong>（' + esc(cntParts.join(' ＋ ')) + '）<br>' +
            '<span>' + esc(activeDrive.ng_summary) + '</span> ' +
            '<span style="display:inline-flex;gap:var(--space-sm);margin-left:var(--space-xs);">' +
              (anchor.download_url ? '<a href="' + esc(anchor.download_url) + '" target="_blank" rel="noopener">基準素材を直DL</a>' : '') +
              '<a href="' + esc(activeDrive.folder_url) + '" target="_blank" rel="noopener">Driveフォルダを開く ↗</a>' +
            '</span>';
          guide.innerHTML =
            '<li>上のボタンを押して「おまかせ作成スタート文」をコピーします。</li>' +
            '<li><strong>写真の準備・添付も不要です。</strong>Meta Muse を開いてそのまま貼り付けて送信するだけで、素材ドライブの実物データと案件ルールを自動取得して動画作成が始まります。</li>';
        } else {
          card.hidden = true;
          card.innerHTML = '';
          guide.innerHTML =
            '<li>上のボタンを押して「おまかせ作成スタート文」をコピーします（自分でプロンプトを考える必要はありません）。</li>' +
            '<li>Meta Muse を開き、<strong>手元にある商品の写真を1枚だけ添付</strong>して、そのまま貼り付けて送信するだけです。</li>';
        }
      }

      function clearProductError() {
        const inp = document.getElementById('inpProduct');
        const err = document.getElementById('inpProductError');
        if (inp) inp.removeAttribute('aria-invalid');
        if (err) {
          err.hidden = true;
          err.textContent = '';
        }
      }

      function clearPdcaProductError() {
        const inp = document.getElementById('inpPdcaProduct');
        const err = document.getElementById('inpPdcaProductError');
        if (inp) inp.removeAttribute('aria-invalid');
        if (err) {
          err.hidden = true;
          err.textContent = '';
        }
      }

      function renderDrivePills() {
        const wrap = document.getElementById('driveProductPills');
        const list = (DATA.driveAssets && DATA.driveAssets.usable_products) || [];
        wrap.innerHTML = list.map((p) => {
          const vTotal = (p.first_party_video_count || 0) + (p.red_video_count || 0);
          const badgeParts = [];
          if (p.image_count) badgeParts.push('写真' + p.image_count + '枚');
          if (vTotal > 0) badgeParts.push('動画' + vTotal + '本');
          const badge = badgeParts.join('＋') || '実素材あり';
          return (
            '<button type="button" class="drive-pill" aria-pressed="false" data-drive-key="' + esc(p.product_key) + '">' +
              '<span>' + esc(p.short_label) + '</span>' +
              '<span class="drive-pill-badge">[' + esc(badge) + ']</span>' +
            '</button>'
          );
        }).join('');

        wrap.querySelectorAll('[data-drive-key]').forEach((btn) => {
          btn.addEventListener('click', () => {
            const key = btn.getAttribute('data-drive-key');
            clearProductError();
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
        document.getElementById('quickFields').hidden = activeMode !== 'quick';
        document.getElementById('pdcaFields').hidden = activeMode !== 'pdca';
        const labelMap = {
          quick: '自動生成されるおまかせ送信文（初心者は編集不要・裏側で自動コピーされます）',
          pdca: '自動生成される48時間改善おまかせ文（スクショ2枚と一緒に貼り付け）'
        };
        document.getElementById('promptFrameLabel').textContent = labelMap[activeMode] || labelMap.quick;
        updateDriveAndNextStepUi();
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

      document.getElementById('inpProduct').addEventListener('input', () => {
        const val = document.getElementById('inpProduct').value.trim();
        if (val) clearProductError();
        if (selectedDriveProduct && val !== selectedDriveProduct.short_label && val !== selectedDriveProduct.display_name) {
          selectedDriveProduct = null;
        }
        refreshPrompt();
      });

      document.getElementById('inpPdcaProduct').addEventListener('input', () => {
        if (document.getElementById('inpPdcaProduct').value.trim()) clearPdcaProductError();
        refreshPrompt();
      });

      ['inpOffer', 'selAudio', 'selPersona', 'selPdcaChannel', 'inpViews', 'inpRet2s', 'inpCliffSec', 'inpCtr', 'inpOrders'].forEach((id) => {
        const el = document.getElementById(id);
        if (!el) return;
        el.addEventListener('input', refreshPrompt);
        el.addEventListener('change', refreshPrompt);
      });

      document.getElementById('copyPromptBtn').addEventListener('click', () => {
        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        if (!activeDrive && !typedProd) {
          const inp = document.getElementById('inpProduct');
          const err = document.getElementById('inpProductError');
          inp.setAttribute('aria-invalid', 'true');
          err.textContent = '先に上のAから商品ボタンを1つ選ぶか、Bに売りたい商品名・URLを1行入力してください。';
          err.hidden = false;
          inp.focus();
          showToast('商品を選ぶか、Bに商品名・URLを入力してください');
          return;
        }
        clearProductError();
        copyToClipboard(document.getElementById('promptPreview').textContent, 'おまかせ作成スタート文をコピーしました。Meta Museにそのまま貼り付けてください');
      });

      document.getElementById('copyPdcaBtn').addEventListener('click', () => {
        const pdcaProd = document.getElementById('inpPdcaProduct').value.trim();
        if (!pdcaProd) {
          const inp = document.getElementById('inpPdcaProduct');
          const err = document.getElementById('inpPdcaProductError');
          inp.setAttribute('aria-invalid', 'true');
          err.textContent = '投稿した商品名を1行入力してからコピーボタンを押してください。';
          err.hidden = false;
          inp.focus();
          showToast('投稿した商品名を入力してください');
          return;
        }
        clearPdcaProductError();
        copyToClipboard(document.getElementById('promptPreview').textContent, '48時間改善のおまかせ文をコピーしました。スクショ2枚と一緒に貼り付けてください');
      });

      document.getElementById('copySpaceSetupBtn').addEventListener('click', () => {
        copyToClipboard(buildSpaceSetupText(), '管理者用 Shared Space 作成文をコピーしました');
      });

      const sharedSpaceParam = new URLSearchParams(window.location.search).get('space');
      if (sharedSpaceParam) {
        try {
          const parsedSp = new URL(sharedSpaceParam);
          if (parsedSp.protocol === 'https:' && (parsedSp.hostname.endsWith('meta.ai') || parsedSp.hostname.endsWith('meta.com'))) {
            const spLink = document.getElementById('openSharedSpaceLink');
            spLink.href = parsedSp.href;
            spLink.hidden = false;
          }
        } catch (_e) {}
      }

      document.getElementById('clearRefBtn').addEventListener('click', () => {
        selectedDriveProduct = null;
        selectedVesselPrompt = '';
        selectedRefVideo = null;
        document.getElementById('inpProduct').value = '';
        refreshPrompt();
      });

      // =========================================================================
      // STEP 2: Client-Side Browser Video Finisher (Canvas 1080x1920 + WebAudio + MediaRecorder)
      // =========================================================================
      const canvas = document.getElementById('finisherCanvas');
      const ctx = canvas.getContext('2d');
      const jsonArea = document.getElementById('inpFinisherJson');
      const statusEl = document.getElementById('finisherStatus');
      const dlLink = document.getElementById('downloadVideoLink');

      const rootStyles = getComputedStyle(document.documentElement);
      const CANVAS_INK = rootStyles.getPropertyValue('--color-ink').trim() || 'black';
      const CANVAS_PAPER = rootStyles.getPropertyValue('--color-surface').trim() || 'white';
      const CANVAS_ACCENT = rootStyles.getPropertyValue('--color-accent').trim() || 'crimson';
      const CANVAS_MUTED = rootStyles.getPropertyValue('--color-paper-3').trim() || 'gray';

      let clipFiles = [];
      let finisherPlan = JSON.parse(DATA.sampleFinisherJson);
      let isRendering = false;
      let previewAnimId = null;

      jsonArea.value = DATA.sampleFinisherJson;

      function extractJsonObject(raw) {
        const trimmed = String(raw || '').trim();
        const fenceMatch = trimmed.match(/\`\`\`(?:json)?\\s*([\\s\\S]*?)\`\`\`/i);
        const candidate = fenceMatch ? fenceMatch[1].trim() : trimmed;
        return JSON.parse(candidate);
      }

      function syncPlanFromControls() {
        try {
          const parsed = extractJsonObject(jsonArea.value);
          finisherPlan = parsed;
          document.getElementById('jsonParseHint').textContent =
            '仕上げJSON読込OK：テロップ ' + ((parsed.subtitles || []).length) + '枚 · ' + (parsed.product || '商材');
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
          drawStaticPreviewFrame(1.0);
        } catch (err) {
          document.getElementById('jsonParseHint').textContent =
            'JSON形式を確認してください（Museが出した { ... } のブロックをそのまま貼り付けます）';
        }
      }

      jsonArea.addEventListener('input', syncPlanFromControls);
      ['inpSpeed', 'inpTrimTail', 'selBurnSubs', 'inpArrowSec'].forEach((id) => {
        document.getElementById(id).addEventListener('change', () => drawStaticPreviewFrame(15.0));
      });

      document.getElementById('inpClipFiles').addEventListener('change', (e) => {
        clipFiles = Array.from(e.target.files || []);
        if (clipFiles.length > 0) {
          document.getElementById('fileDropText').textContent =
            '選択済み：' + clipFiles.map((f) => f.name).join(' ＋ ');
          document.getElementById('clipListHint').textContent =
            clipFiles.length + '本のクリップを順番に連結し、末尾無音をトリムして仕上げます';
          statusEl.textContent = clipFiles.length + '本読込済 · 「投稿用の完成動画を書き出す」を押してください';
        }
      });

      function drawCoverVideo(videoEl) {
        const vw = videoEl.videoWidth || 1080;
        const vh = videoEl.videoHeight || 1920;
        const scale = Math.max(1080 / vw, 1920 / vh);
        const dw = vw * scale;
        const dh = vh * scale;
        const dx = (1080 - dw) / 2;
        const dy = (1920 - dh) / 2;
        ctx.drawImage(videoEl, dx, dy, dw, dh);
      }

      function drawOverlays(timelineSec) {
        const burnSubs = document.getElementById('selBurnSubs').value === 'yes';
        const arrowStart = Number(document.getElementById('inpArrowSec').value || 14.5);

        if (burnSubs && finisherPlan && Array.isArray(finisherPlan.subtitles)) {
          const activeSub = finisherPlan.subtitles.find(
            (s) => timelineSec >= Number(s.start || 0) && timelineSec <= Number(s.end || 0)
          );
          if (activeSub && activeSub.text) {
            const lines = String(activeSub.text).split('\\n').filter(Boolean);
            ctx.save();
            ctx.font = '700 62px "Hiragino Kaku Gothic ProN", "BIZ UDPGothic", "IBM Plex Sans", sans-serif';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.lineJoin = 'round';
            const baseY = 1200 - ((lines.length - 1) * 42);
            lines.forEach((ln, idx) => {
              const y = baseY + idx * 84;
              const acc = activeSub.accent ? String(activeSub.accent) : '';
              const accIdx = acc ? ln.indexOf(acc) : -1;
              if (accIdx >= 0) {
                const totalW = ctx.measureText(ln).width;
                const startX = 540 - totalW / 2;
                const beforeW = ctx.measureText(ln.slice(0, accIdx)).width;
                const matchW = ctx.measureText(acc).width;
                ctx.fillStyle = CANVAS_ACCENT;
                ctx.fillRect(startX + beforeW - 8, y - 38, matchW + 16, 74);
              }
              ctx.lineWidth = 15;
              ctx.strokeStyle = CANVAS_INK;
              ctx.strokeText(ln, 540, y);
              ctx.fillStyle = CANVAS_PAPER;
              ctx.fillText(ln, 540, y);
            });
            ctx.restore();
          }
        }

        if (timelineSec >= arrowStart) {
          const bounce = Math.sin(timelineSec * 7.5) * 14;
          const ax = 175 - bounce * 0.5;
          const ay = 1560 + bounce;
          ctx.save();
          ctx.lineCap = 'round';
          ctx.lineJoin = 'round';
          ctx.beginPath();
          ctx.moveTo(ax + 125, ay - 125);
          ctx.lineTo(ax, ay);
          ctx.moveTo(ax, ay);
          ctx.lineTo(ax + 68, ay - 8);
          ctx.moveTo(ax, ay);
          ctx.lineTo(ax + 8, ay - 68);
          ctx.lineWidth = 26;
          ctx.strokeStyle = CANVAS_INK;
          ctx.stroke();
          ctx.lineWidth = 14;
          ctx.strokeStyle = CANVAS_PAPER;
          ctx.stroke();
          ctx.restore();
        }
      }

      function drawStaticPreviewFrame(demoSec) {
        ctx.fillStyle = CANVAS_INK;
        ctx.fillRect(0, 0, 1080, 1920);
        ctx.fillStyle = CANVAS_MUTED;
        ctx.font = '600 36px "IBM Plex Sans", "Hiragino Kaku Gothic ProN", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('Muse生成クリップ (9:16) 合成プレビュー', 540, 740);
        ctx.font = '400 28px "IBM Plex Sans", "Hiragino Kaku Gothic ProN", sans-serif';
        ctx.fillText('下3分の1はTikTok Shopカート用の余白', 540, 800);
        drawOverlays(demoSec);
      }

      document.getElementById('previewFinisherBtn').addEventListener('click', () => {
        if (isRendering) return;
        if (previewAnimId) cancelAnimationFrame(previewAnimId);
        const subs = (finisherPlan && Array.isArray(finisherPlan.subtitles)) ? finisherPlan.subtitles : [];
        const maxSubEnd = subs.reduce((mx, s) => Math.max(mx, Number(s.end || 0)), 0);
        const arrowStart = Number(document.getElementById('inpArrowSec').value || 14.5);
        const previewDur = Math.max(18.0, maxSubEnd + 0.5, arrowStart + 2.5);
        const startMs = performance.now();
        function tick(now) {
          const sec = Math.min(previewDur, (now - startMs) / 1000);
          drawStaticPreviewFrame(sec);
          statusEl.textContent = 'テロップ＆矢印プレビュー再生中 · ' + sec.toFixed(1) + 's / ' + previewDur.toFixed(1) + 's';
          if (now - startMs < previewDur * 1000) {
            previewAnimId = requestAnimationFrame(tick);
          } else {
            statusEl.textContent = 'プレビュー完了';
          }
        }
        previewAnimId = requestAnimationFrame(tick);
      });

      document.getElementById('copyCaptionBtn').addEventListener('click', () => {
        const cap = (finisherPlan && finisherPlan.caption) || '#PR 左下のリンクから詳細をチェックしてみてください #TikTokショップ';
        copyToClipboard(cap, '#PRキャプションをコピーしました');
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
          showToast('先に1番の枠からMuseの動画クリップ（MP4等）を選択してください');
          return;
        }
        if (isRendering) return;
        isRendering = true;
        if (previewAnimId) cancelAnimationFrame(previewAnimId);
        dlLink.hidden = true;

        const exportBtn = document.getElementById('exportVideoBtn');
        exportBtn.disabled = true;

        const speed = Number(document.getElementById('inpSpeed').value || 1.15);
        const trimTail = Math.max(0, Number(document.getElementById('inpTrimTail').value || 0.45));
        const mime = pickSupportedMime();

        if (recordMode && !mime) {
          statusEl.textContent = 'お使いのブラウザがMediaRecorder書き出しに非対応です（Safari 18+ または Chrome を推奨）';
          isRendering = false;
          exportBtn.disabled = false;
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

        if (recorder) recorder.start(100);
        let outTimelineElapsed = 0;
        let rawSourceOffset = 0;

        try {
          for (let i = 0; i < clipFiles.length; i++) {
            const objUrl = URL.createObjectURL(clipFiles[i]);
            videoEl.src = objUrl;
            await new Promise((resolve, reject) => {
              videoEl.onloadedmetadata = () => resolve();
              videoEl.onerror = () => reject(new Error('動画ファイルの読み込みに失敗しました'));
            });

            const rawDur = Number(videoEl.duration || 0);
            const effectiveRawEnd = Math.max(0.4, rawDur - trimTail);
            videoEl.currentTime = 0;
            videoEl.playbackRate = speed;
            await audioCtx.resume();
            await videoEl.play();

            await new Promise((resolve) => {
              function stepFrame() {
                if (videoEl.paused || videoEl.ended || videoEl.currentTime >= effectiveRawEnd) {
                  videoEl.pause();
                  resolve();
                  return;
                }
                const currentSourceSec = rawSourceOffset + videoEl.currentTime;
                const currentOutSec = outTimelineElapsed + (videoEl.currentTime / speed);
                drawCoverVideo(videoEl);
                drawOverlays(currentSourceSec);
                statusEl.textContent =
                  '書き出し中 (' + (i + 1) + '/' + clipFiles.length + ') · 元尺 ' + currentSourceSec.toFixed(1) + 's → 出力 ' + currentOutSec.toFixed(1) + 's';
                requestAnimationFrame(stepFrame);
              }
              requestAnimationFrame(stepFrame);
            });

            rawSourceOffset += rawDur;
            outTimelineElapsed += effectiveRawEnd / speed;
            URL.revokeObjectURL(objUrl);
          }

          if (recorder) {
            await new Promise((resolve) => {
              recorder.onstop = () => resolve();
              recorder.stop();
            });
            const isMp4 = mime.includes('mp4');
            const ext = isMp4 ? 'mp4' : 'webm';
            const blob = new Blob(chunks, { type: mime });
            const outUrl = URL.createObjectURL(blob);
            dlLink.href = outUrl;
            dlLink.download = 'tiktok_shop_finished.' + ext;
            dlLink.textContent = '完成動画を保存 (.' + ext.toUpperCase() + ')';
            dlLink.hidden = false;
            statusEl.textContent = '完成（全長 ' + outTimelineElapsed.toFixed(1) + '秒）· 「完成動画を保存」からダウンロードできます';
          }
        } catch (err) {
          statusEl.textContent = '書き出しエラー：' + (err && err.message ? err.message : String(err));
        } finally {
          audioCtx.close().catch(() => {});
          isRendering = false;
          exportBtn.disabled = false;
        }
      }

      document.getElementById('exportVideoBtn').addEventListener('click', () => {
        renderFinishedVideo(true);
      });

      drawStaticPreviewFrame(1.0);

      // =========================================================================
      // Right Rail: 6 Vessels & Catalog & Natural A/B Pairs & Feeds
      // =========================================================================
      function renderVesselsRail() {
        const counts = (DATA.stats && DATA.stats.vessel_distribution) || {};
        const wrap = document.getElementById('vesselsList');
        wrap.innerHTML = DATA.vessels.map((v) => {
          const cnt = counts[v.id] || 0;
          return (
            '<div class="vessel-row">' +
              '<div class="vessel-row-top">' +
                '<h4 class="vessel-name"><span class="vessel-code">' + esc(v.code) + '</span>' + esc(v.name) + '</h4>' +
                '<span class="vessel-dur">' + esc(v.duration_guide.split('（')[0]) + ' · 図鑑' + cnt + '本</span>' +
              '</div>' +
              '<p class="vessel-desc">' + esc(v.best_for) + '</p>' +
              '<div class="vessel-row-actions">' +
                '<button type="button" class="link-action" data-use-vessel="' + esc(v.id) + '">この型でプロンプト作成</button>' +
                '<button type="button" class="link-action" data-filter-vessel="' + esc(v.id) + '">勝ち動画を見る ↓</button>' +
              '</div>' +
            '</div>'
          );
        }).join('');

        wrap.querySelectorAll('[data-use-vessel]').forEach((btn) => {
          btn.addEventListener('click', () => {
            activeMode = 'quick';
            document.querySelectorAll('.tab-btn[data-mode]').forEach((b) => {
              b.setAttribute('aria-selected', String(b.getAttribute('data-mode') === 'quick'));
            });
            selectedVesselPrompt = btn.getAttribute('data-use-vessel');
            refreshPrompt();
            copyToClipboard(document.getElementById('promptPreview').textContent, (VESSEL_SHORT[selectedVesselPrompt] || '') + ' 指定プロンプトをコピーしました');
          });
        });

        wrap.querySelectorAll('[data-filter-vessel]').forEach((btn) => {
          btn.addEventListener('click', () => {
            filterVessel = btn.getAttribute('data-filter-vessel');
            visibleLimit = 18;
            syncChipStates();
            renderCatalog();
            document.getElementById('catalog').scrollIntoView({ behavior: 'smooth' });
          });
        });
      }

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
          return '<button type="button" class="chip-btn" aria-pressed="false" data-chip-vessel="' + esc(v.id) + '">' + esc(v.code + ' ' + v.name) + ' (' + cnt + ')</button>';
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

        countLbl.textContent = '該当 ' + filtered.length + '本（全' + DATA.entries.length + '本から抽出 · 最終同期 ' + DATA.syncedAt + '）';

        if (filtered.length === 0) {
          grid.innerHTML = '';
          emptyEl.hidden = false;
          moreWrap.hidden = true;
          return;
        }

        emptyEl.hidden = true;
        const slice = filtered.slice(0, visibleLimit);
        moreWrap.hidden = filtered.length <= visibleLimit;
        document.getElementById('loadMoreBtn').textContent = 'さらに表示する（残り ' + (filtered.length - slice.length) + '本）';

        grid.innerHTML = slice.map((e) => {
          const vLabel = VESSEL_SHORT[e.vessel_id] || e.vessel_id;
          const durPart = e.duration_sec ? (e.duration_sec + '秒') : '尺未取得';
          const cutPart = e.shot_med_sec ? ('中央値 ' + e.shot_med_sec + '秒/cut') : e.traffic_class;
          const bp = e.reusable_blueprint || e.why_it_worked || e.caption_excerpt;
          return (
            '<article class="video-card">' +
              '<div>' +
                '<div class="card-meta-top">' +
                  '<span class="card-vessel-tag">' + esc(vLabel) + '</span>' +
                  '<span>' + esc(e.category) + ' · ' + esc(e.brand_tier) + '</span>' +
                '</div>' +
                '<h3 class="card-hook">' + esc(e.hook_text || e.caption_excerpt) + '</h3>' +
                '<div class="card-metrics">' +
                  '<span><strong>' + Number(e.views_per_day || 0).toLocaleString() + '</strong> 再生/日</span>' +
                  '<span>計 ' + Number(e.views || 0).toLocaleString() + '</span>' +
                  '<span>' + esc(durPart) + '</span>' +
                  '<span>' + esc(cutPart) + '</span>' +
                '</div>' +
                (bp ? '<p class="card-blueprint" style="margin-top: var(--space-xs);">' + esc(bp) + '</p>' : '') +
              '</div>' +
              '<div>' +
                '<div class="card-actions">' +
                  '<button type="button" class="btn-outline" data-clone-id="' + esc(e.id) + '">この構造でMuse起動</button>' +
                  '<a class="link-action" href="' + esc(e.url) + '" target="_blank" rel="noopener">@' + esc(e.handle) + ' 実物 ↗</a>' +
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
            refreshPrompt();
            copyToClipboard(
              document.getElementById('promptPreview').textContent,
              '@' + found.handle + ' の勝ち構造プロンプトをコピーしました'
            );
          });
        });
      }

      function renderAbPairs() {
        const tbody = document.getElementById('abPairsBody');
        tbody.innerHTML = DATA.sameAccountPairs.map((p) => (
          '<tr>' +
            '<td data-label="投稿者 / 倍率"><strong>@' + esc(p.handle) + '</strong><br><span class="mono" style="color: var(--color-accent);">日次再生 ' + esc(p.vpd_ratio) + '倍差</span></td>' +
            '<td data-label="伸びた動画（' + Number(p.win.views_per_day).toLocaleString() + '/日）">' + esc(p.win.hook || '冒頭実演直結') + '<br><span class="mono" style="color: var(--color-muted);">' + Number(p.win.views_per_day).toLocaleString() + ' 再生/日 · ' + esc(p.win.traffic) + '</span></td>' +
            '<td data-label="伸びなかった側（' + Number(p.lose.views_per_day).toLocaleString() + '/日）との差">弱側：' + esc(p.lose.hook || '説明先行') + '<br><span style="color: var(--color-ink-2);">差分：' + esc(p.key_diff || '最初の主張を画で確かめられるまでの秒数差') + '</span></td>' +
            '<td data-label="実物比較"><a href="' + esc(p.win.url) + '" target="_blank" rel="noopener">勝ち実物 ↗</a><br><a href="' + esc(p.lose.url) + '" target="_blank" rel="noopener" style="color: var(--color-muted);">比較対象 ↗</a></td>' +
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
      renderVesselsRail();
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
console.log(`- index.html (OS v9.1 Drive Sync + Zero-Prompt Beginner Studio + Finisher): ${sizeKb} KB`);
console.log(`- llms.txt (1-URL Self-Contained Master Brain + Clean Monid Digest): ${llmsKb} KB`);
console.log(`- Clean catalog entries: ${cleanEntries.length}, Clean formats: ${liveDb.vessels.length}, Clean A/B pairs: ${(liveDb.same_account_ab_pairs || []).length}`);
