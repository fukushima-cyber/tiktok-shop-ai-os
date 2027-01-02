import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CONTENT_DIR = path.join(__dirname, 'content');
const DIST_DIR = path.join(__dirname, 'dist');
const TOKENS_PATH = path.join(__dirname, '.hallmark', 'tokens.css');

const args = process.argv.slice(2);
const baseUrlIdx = args.indexOf('--base-url');
const BASE_URL = (baseUrlIdx !== -1 && args[baseUrlIdx + 1]
  ? args[baseUrlIdx + 1]
  : (process.env.BASE_URL || 'https://fukushima-cyber.github.io/tiktok-shop-ai-os')
).replace(/\/+$/, '');
const GOOGLE_CLIENT_ID = String(process.env.GOOGLE_CLIENT_ID || '').trim();

function ensureDir(dir) {
  fs.mkdirSync(dir, { recursive: true });
}

const EXCLUDED_DIST_REL_PATHS = new Set([
  'cases/calm7.md',
  'cases/senseware.md',
  'cases/golden-plan-example.md',
  'data/cases_db.v1.json',
  'data/legacy_pre_v16_fixtures.v1.json',
]);

const BASE_URL_REWRITE_REL_PATHS = [
  'scripts/install_muse_skill.sh',
  'muse/SKILL.md',
  'muse/SPACE_APP.md',
  'muse/SCRIPT_HANDBOOK.md',
  'data/vessels_and_prompts.v1.json',
  'scripts/muse_studio.py',
  'skills/07-post-pdca.md',
];

function copyDir(src, dest, relPrefix = '') {
  ensureDir(dest);
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name === '__pycache__' || entry.name === '.DS_Store') continue;
    const relPosix = relPrefix ? `${relPrefix}/${entry.name}` : entry.name;
    if (EXCLUDED_DIST_REL_PATHS.has(relPosix)) continue;
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);
    if (entry.isDirectory()) {
      copyDir(srcPath, destPath, relPosix);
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
  let sentenceCut = -1;
  let dividerCut = -1;
  let midCloserCut = -1;
  const sentenceEnds = new Set(['。', '！', '!', '？', '?']);
  const quoteEndClosers = new Set(['』', '」', '）', ')']);
  const midClosers = new Set(['】', '）', ')', ']']);
  const dividers = new Set(['／', '/', '｜', '|', '→', '、', ',', ' ']);
  for (let i = sub.length - 1; i >= minCut; i--) {
    const ch = sub[i];
    if (sentenceEnds.has(ch) || (quoteEndClosers.has(ch) && i > 0 && sentenceEnds.has(sub[i - 1]))) {
      sentenceCut = i + 1;
      break;
    }
    if (dividerCut === -1 && dividers.has(ch)) {
      dividerCut = i;
    }
    if (midCloserCut === -1 && midClosers.has(ch)) {
      midCloserCut = i + 1;
    }
  }
  let bestCut = -1;
  let isTrueSentenceEnd = false;
  if (sentenceCut > 0) {
    bestCut = sentenceCut;
    isTrueSentenceEnd = true;
  } else if (dividerCut > 0) {
    bestCut = dividerCut;
  } else if (midCloserCut > 0) {
    bestCut = midCloserCut;
  }
  if (bestCut > 0) {
    sub = sub
      .slice(0, bestCut)
      .replace(/(?:\s*(?:→\s*)?【[^】]*】?\s*|\s*[（(]\s*\d*\s*[）)]?\s*|\s*(?:[0-9]+[)）]|[①-⑨]))+$/u, '')
      .replace(/[、,／/|→（(「『【\[\s]+$/u, '')
      .trim();
    const lastCh = sub[sub.length - 1] || '';
    const prevCh = sub[sub.length - 2] || '';
    const endsSentence =
      isTrueSentenceEnd ||
      sentenceEnds.has(lastCh) ||
      (quoteEndClosers.has(lastCh) && sentenceEnds.has(prevCh));
    if (endsSentence) return sub;
    return sub.endsWith('…') ? sub : sub + '…';
  }
  const fallback = sub
    .replace(/(?:\s*(?:→\s*)?【[^】]*】?\s*|\s*[（(]\s*\d*\s*[）)]?\s*|\s*(?:[0-9]+[)）]|[①-⑨]))+$/u, '')
    .replace(/[、,／/|→（(「『【\[\s]+$/u, '')
    .trim();
  return fallback.endsWith('…') ? fallback : fallback + '…';
}

// 0. Ensure starter kit manifest exists & refresh anatomized 3-axis selector catalog when requested or missing
const starterManifestPath = path.join(CONTENT_DIR, 'starter-kit', 'manifest.json');
if (!fs.existsSync(starterManifestPath)) {
  execFileSync('python3', [path.join(CONTENT_DIR, 'scripts', 'build_starter_kit.py')], {
    cwd: __dirname,
    stdio: 'pipe',
  });
}
const selectorCatalogPath = path.join(CONTENT_DIR, 'data', 'prompt_selector_catalog.v1.json');
if (args.includes('--refresh-catalog') || !fs.existsSync(selectorCatalogPath)) {
  try {
    execFileSync('python3', [path.join(CONTENT_DIR, 'scripts', 'build_selector_catalog.py')], {
      cwd: __dirname,
      stdio: 'pipe',
    });
  } catch (err) {
    if (!fs.existsSync(selectorCatalogPath)) {
      throw err;
    }
    console.warn('[build.mjs] build_selector_catalog.py skipped; using existing prompt_selector_catalog.v1.json');
  }
}

// 1. Copy all content/ files to dist/ so every existing and new URL path stays 100% live
fs.rmSync(DIST_DIR, { recursive: true, force: true });
copyDir(CONTENT_DIR, DIST_DIR);
fs.writeFileSync(path.join(DIST_DIR, '.nojekyll'), '');

// 1b. Inject BASE_URL into dist/starter-kit/google_drive_auto_setup.gs and Fork-safe text assets
const rawGasScript = readContent('starter-kit/google_drive_auto_setup.gs');
const distGasScript = rawGasScript.replaceAll('__STARTER_BASE_URL__', BASE_URL);
fs.writeFileSync(path.join(DIST_DIR, 'starter-kit', 'google_drive_auto_setup.gs'), distGasScript, 'utf8');

for (const relPath of BASE_URL_REWRITE_REL_PATHS) {
  const targetFile = path.join(DIST_DIR, relPath);
  if (fs.existsSync(targetFile)) {
    const raw = fs.readFileSync(targetFile, 'utf8');
    const updated = raw.replaceAll('https://fukushima-cyber.github.io/tiktok-shop-ai-os', BASE_URL);
    if (updated !== raw) {
      fs.writeFileSync(targetFile, updated, 'utf8');
    }
  }
}

// 2. Load structured JSON brains, live Monid DB feed, live Google Drive asset catalog, starter kit & 3-axis selector catalog
const liveDb = JSON.parse(readContent('data/winning_hooks_live.v1.json'));
const driveAssets = JSON.parse(readContent('data/drive_assets_live.v1.json'));
const starterManifest = JSON.parse(readContent('starter-kit/manifest.json'));
const selectorCatalog = JSON.parse(readContent('data/prompt_selector_catalog.v1.json'));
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

  const ca = driveAssets.common_assets || {};
  const fontNames = (ca.fonts || []).map((f) => f.name).filter(Boolean);
  const arrowNames = (ca.arrows || []).map((a) => a.name).filter(Boolean);
  const sfxNames = (ca.sfx || []).map((s) => s.name).filter(Boolean);
  const brollNames = (ca.sample_files || []).map((b) => b.name).filter(Boolean);

  const lines = [
    '',
    '---',
    '',
    `## 5. マイ素材ドライブ自動連携 ＆ 同梱スターター素材（OSS各ユーザー独立環境・同期: ${liveDb.synced_at}）`,
    '',
    `### 5-0. マイ素材ドライブ自動構築 ＆ 同梱スターター素材（同期: ${driveAssets.synced_at}）`,
    `- 各ユーザー独立のGoogleドライブ（\`TikTok Shop Studio（マイ素材ドライブ）\`）を自動構築可能（マニフェスト：\`${BASE_URL}/starter-kit/manifest.json\` ／ 自動構築GAS：\`${BASE_URL}/starter-kit/google_drive_auto_setup.gs\`）。`,
    `- ユーザーから \`https://drive.google.com/uc?export=download&id=<FILE_ID>\` 形式の直DLリンクが渡された場合は \`@Image1\` 基準写真または自社実写素材として直結取得する（※『参考』フォルダ・画面録画の映像流用厳禁、HDR HLG素材はSDR bt709へ色変換）。`,
    `- 同梱SIL OFL 1.1フォント（${fontNames.length}種）：${fontNames.join(' / ')}`,
    `- 同梱矢印・ガイドパーツ（${arrowNames.length}種）：${arrowNames.join(' / ')}`,
    `- 同梱CC0汎用効果音（${sfxNames.length}種）：${sfxNames.join(' / ')}`,
    `- 同梱汎用背景クリップ（${brollNames.length}本・1080x1920 30fps）：${brollNames.join(' / ')}`,
  ];

  for (const dp of driveAssets.usable_products || []) {
    const cnts = [];
    if (dp.image_count) cnts.push(`基準静止画${dp.image_count}枚`);
    if (dp.first_party_video_count) cnts.push(`自社動画${dp.first_party_video_count}本`);
    if (dp.red_video_count) cnts.push(`補助素材${dp.red_video_count}本`);
    const anchorUrl = (dp.primary_anchor_asset && dp.primary_anchor_asset.download_url) || dp.folder_url;
    lines.push(
      `- **${dp.display_name}**（${cnts.join('＋')}）：直DL \`${anchorUrl}\` ｜ 注意：${cleanDigestText(dp.ng_summary, 86)}`
    );
  }

  lines.push(
    '',
    `- Monid集計母数：累計 ${liveDb.stats.total_collected_videos.toLocaleString()}本 ／ 直近30日好調 ${liveDb.stats.active_30d_winners.toLocaleString()}本 ／ クリーン収録 ${cleanEntries.length}本（規約リスク0件）`,
    '- 使い方：横転厳禁。下の実物から「1シーン目の役割（STOP/PAYOFF/CHOOSE）・感情動線・秒割り」だけ自商材の生口コミへ転写すること。',
    '',
    '### 5-1. 福島式クリーン4型（T1〜T4）の現役トップ実例'
  );

  for (const v of liveDb.vessels || []) {
    const topForVessel = cleanEntries.filter((e) => e.vessel_id === v.id).slice(0, 2);
    lines.push(`\n#### [${v.code}] ${v.name}`);
    for (const item of topForVessel) {
      const dur = item.duration_sec ? `${item.duration_sec}s` : '-';
      const bp = item.reusable_blueprint ? ` ｜ 骨格: ${cleanDigestText(item.reusable_blueprint, 75)}` : '';
      lines.push(
        `- @${item.handle}（${Number(item.views_per_day).toLocaleString()}/日・${dur}・${item.category}）：「${cleanDigestText(item.hook_text || item.caption_excerpt, 64)}」${bp}`
      );
    }
  }

  lines.push(`\n### 5-2. 同一投稿者・クリーン天然A/Bペア（${ratioSpan}）`);
  for (const p of (liveDb.same_account_ab_pairs || []).slice(0, 3)) {
    const winHook = cleanDigestText(p.win.hook || '0秒実演直撃', 64);
    lines.push(
      `- @${p.handle}（${p.vpd_ratio}倍差）：勝「${winHook}」（${Number(p.win.views_per_day).toLocaleString()}/日） vs 負「${cleanDigestText(p.lose.hook || '説明先行', 54)}」（${Number(p.lose.views_per_day).toLocaleString()}/日） → ${cleanDigestText(p.key_diff || '最初の主張を画で確かめる秒数差', 105)}`
    );
  }

  lines.push(
    '\n### 5-3. 詳細データ＆公式OSS/Secure VMツール参照先',
    `- 実測勝敗ベンチマークJSON: \`${BASE_URL}/data/win_loss_benchmarks.v1.json\``,
    `- 提出前5段ロック制作フロー: \`${BASE_URL}/muse/PRODUCTION_FLOW.md\``,
    `- クリーン勝ち動画${cleanEntries.length}本JSON: \`${BASE_URL}/data/winning_hooks_live.v1.json\``,
    `- 福島式4段階・クリーン4型JSON: \`${BASE_URL}/data/vessels_and_prompts.v1.json\``,
    `- Secure VM常駐スキル導入: \`${BASE_URL}/scripts/install_muse_skill.sh\``,
    `- FFmpeg動画フィニッシャー: \`${BASE_URL}/scripts/muse_vm_finisher.py\``,
    `- Meta OSS / Model APIランナー: \`${BASE_URL}/scripts/muse_oss_runner.py\``,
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
    layout_version: 16,
    font_preset: 'rounded_black',
    speed: 1.15,
    trim_tail_sec: 0.45,
    jet_cut: true,
    burn_subtitles: true,
    cta_arrow_from_sec: 10.8,
    cta_arrow_from_beat: 10,
    cta_badge_text: 'ここから買えるよ',
    tts_pronunciations: { Anker: 'アンカー' },
    caption: '#PR 駅の改札前で充電2%なのにコードだけ忘れて詰んだ日から、端子がそのまま付いてるこれに変えた。厚手ケースだと正直きついけど薄めのケースなら外さず直挿しできるから気になった人は左下の公式から見てみて #モバイルバッテリー #Anker #ガジェット #TikTokショップ',
    subtitles: [
      { start: 0.0, end: 1.2, text: '駅の改札前で\n充電2%になった', accent: '', position: 'center' },
      { start: 1.2, end: 2.5, text: '本体だけあって\nコード忘れた日', accent: 'コード忘れた', accent_color: 'yellow', position: 'center' },
      { start: 2.5, end: 3.7, text: '同じミス嫌で\nこれに変えた', accent: '', position: 'center' },
      { start: 3.7, end: 4.9, text: '端子付きだから\nコードいらない', accent: 'コードいらない', accent_color: 'pink', position: 'center' },
      { start: 4.9, end: 6.1, text: '折りたたみ端子を\n起こすだけ', accent: '', position: 'center' },
      { start: 6.1, end: 7.3, text: 'そのままスマホに\n挿すだけでラク', accent: '', position: 'center' },
      { start: 7.3, end: 8.5, text: '分厚いケースだと\n正直きついけど', accent: '', position: 'center' },
      { start: 8.5, end: 9.6, text: '薄めケースなら\n外さず直挿し', accent: '外さず直挿し', accent_color: 'yellow', position: 'center' },
      { start: 9.6, end: 10.8, text: 'コード忘れで\n詰みたくない人は', accent: '', position: 'center' },
      { start: 10.8, end: 11.9, text: '左下の公式リンクから', accent: '', position: 'center' },
      { start: 11.9, end: 13.2, text: 'カートに追加してみて', accent: '', position: 'center' },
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
    title: '1URL自己完結マスター外部脳（llms.txt / v20.0 OSS独立環境＆マイドライブ連携）',
    path: 'llms.txt',
    role: '初心者おまかせ自動運転、同梱スターター素材目録、福島式4段階台本エンジン、クリーン4型、48時間改善を1ファイルに集約',
    format: 'Plain Text / Markdown',
    raw: expandedLlms,
  },
  {
    id: 'starter-manifest',
    title: `同梱スターター素材マニフェスト（フォント5種・矢印4種・CC0効果音6種・背景2本・雛形2種 / 計${starterManifest.asset_count}ファイル）`,
    path: 'starter-kit/manifest.json',
    role: '各ユーザーのGoogleドライブへ自動構築・格納される汎用スターター素材一式のSHA-256付き定義',
    format: 'JSON',
    raw: JSON.stringify(starterManifest, null, 2),
  },
  {
    id: 'gas-auto-setup',
    title: 'Google Apps Script マイドライブ自動構築＆同期コード',
    path: 'starter-kit/google_drive_auto_setup.gs',
    role: '無料Googleアカウントだけでマイ素材ドライブ一式とフォント・汎用素材を自動作成・Web同期するスクリプト',
    format: 'Apps Script (JS)',
    raw: distGasScript,
  },
  {
    id: 'drive-assets',
    title: `マイ素材ドライブ・共通スターター定義カタログ（OSSモード: ${driveAssets.mode || 'oss_per_user'}）`,
    path: 'data/drive_assets_live.v1.json',
    role: '初期状態は未登録案件0件。同梱フォント・矢印・CC0効果音・汎用背景の共通資産メタデータを配信',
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
    id: 'space-app',
    title: 'Muse Space固定アプリ＆単発起動・Secure VM導入ガイド',
    path: 'muse/SPACE_APP.md',
    role: '1URL起動プロンプト、Muse Secure VM常駐スキル導入、公式OSS（Muse Spark Open / api.meta.ai）連携手順',
    format: 'Markdown',
    raw: readContent('muse/SPACE_APP.md'),
  },
  {
    id: 'setup-drive-cli',
    title: 'ローカルCLI マイドライブ自動構築スクリプト（setup_my_drive.py）',
    path: 'scripts/setup_my_drive.py',
    role: 'Google Drive Desktop または任意フォルダへ全23種のスターター素材を自動配置し workspace_config.v1.json を生成',
    format: 'Python (OSS Tool)',
    raw: readContent('scripts/setup_my_drive.py'),
  },
  {
    id: 'muse-vm-finisher',
    title: 'Muse Secure VM 用 Pillow＋FFmpeg 完成動画フィニッシャー',
    path: 'scripts/muse_vm_finisher.py',
    role: 'MuseクラウドLinux VM内で無音トリム、倍速、中央息継ぎテロップ、強調帯、左下矢印を合成しMP4を直接出力',
    format: 'Python (OSS Tool)',
    raw: `# ${BASE_URL}/scripts/muse_vm_finisher.py\n# 完全なソースコードは右上の「生ファイルを開く」から直接参照できます。`,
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
    id: 'selector-catalog',
    title: `3軸セレクタ ＆ 秒割り解剖済み参考動画カタログ（${(selectorCatalog.formats || []).length}型・${(selectorCatalog.reference_videos || []).length}本）`,
    path: 'data/prompt_selector_catalog.v1.json',
    role: '型別v17設計規則・実視聴秒割りDNAを統合したMuseプロンプトコンパイラ用正本（初期案件0件）',
    format: 'JSON',
    raw: JSON.stringify({
      ...selectorCatalog,
      reference_videos: (selectorCatalog.reference_videos || []).slice(0, 6),
    }, null, 2) + `\n// ... 全${(selectorCatalog.reference_videos || []).length}本収録（生ファイルを参照）`,
  },
];

const clientPayload = {
  baseUrl: BASE_URL,
  googleClientId: GOOGLE_CLIENT_ID,
  builtAt: new Date().toISOString().slice(0, 10),
  syncedAt: liveDb.synced_at,
  driveAssets,
  starterManifest,
  gasScriptTemplate: rawGasScript,
  selectorCatalog,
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
  <title>TikTok Shop 動画スタジオ</title>
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23111827'/%3E%3Cpath d='M24 19l22 13-22 13z' fill='%23f43f5e'/%3E%3C/svg%3E">
  <meta name="description" content="商品・動画の型・参考動画を選んでMeta Museへ貼る指示文を即作成。動画仕上げ器と投稿2日後の改善も1画面で完結します。">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500&family=Geist:wght@400;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
  <style>
${tokensCss}
    @font-face {
      font-family: 'MPLUSRounded1c';
      src: url('./fonts/MPLUSRounded1c-Black.ttf') format('truetype');
      font-weight: 900;
      font-style: normal;
      font-display: swap;
    }
    @font-face {
      font-family: 'MPLUSRounded1c';
      src: url('./fonts/MPLUSRounded1c-ExtraBold.ttf') format('truetype');
      font-weight: 800;
      font-style: normal;
      font-display: swap;
    }
    @font-face {
      font-family: 'MPLUSRounded1c';
      src: url('./fonts/MPLUSRounded1c-Bold.ttf') format('truetype');
      font-weight: 700;
      font-style: normal;
      font-display: swap;
    }
    @font-face {
      font-family: 'ZenMaruGothic';
      src: url('./fonts/ZenMaruGothic-Black.ttf') format('truetype');
      font-weight: 900;
      font-style: normal;
      font-display: swap;
    }
    @font-face {
      font-family: 'KleeOne';
      src: url('./fonts/KleeOne-SemiBold.ttf') format('truetype');
      font-weight: 600;
      font-style: normal;
      font-display: swap;
    }
    *, *::before, *::after { box-sizing: border-box; }
    [hidden] { display: none !important; }
    html { overflow-x: clip; scroll-behavior: smooth; }
    body {
      overflow-x: clip;
      margin: 0;
      background-color: var(--color-paper);
      color: var(--color-ink);
      font-family: var(--font-body);
      font-size: var(--text-base);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
      padding-bottom: max(5.5rem, env(safe-area-inset-bottom));
    }
    @media (min-width: 60rem) {
      body {
        padding-bottom: var(--space-lg);
      }
    }

    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      border: 0;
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
      max-width: 88rem;
      margin-inline: auto;
      padding-inline: var(--page-gutter);
    }

    /* N9 · Edge-aligned Clean-Light Studio Bar */
    .top-nav {
      position: sticky;
      top: 0;
      z-index: var(--z-sticky-nav);
      background-color: var(--color-surface);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .top-nav-inner {
      max-width: 88rem;
      margin-inline: auto;
      padding-inline: var(--page-gutter);
      min-height: 3.375rem;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs) var(--space-md);
      padding-block: var(--space-2xs);
    }
    @media (min-width: 60rem) {
      .top-nav-inner {
        flex-wrap: nowrap;
        padding-block: 0;
      }
    }
    .nav-brand {
      font-family: var(--font-wordmark);
      font-weight: 700;
      font-size: var(--text-md);
      letter-spacing: -0.025em;
      color: var(--color-ink);
      text-decoration: none;
      white-space: nowrap;
      min-height: 2.75rem;
      display: inline-flex;
      align-items: center;
    }
    .nav-tabs-wrap {
      order: 3;
      width: 100%;
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
      scrollbar-width: none;
      padding-bottom: var(--space-2xs);
    }
    .nav-tabs-wrap::-webkit-scrollbar { display: none; }
    @media (min-width: 60rem) {
      .nav-tabs-wrap {
        order: 2;
        width: auto;
        overflow-x: visible;
        padding-bottom: 0;
      }
    }
    .mode-tabs {
      display: flex;
      width: 100%;
      flex-wrap: nowrap;
      align-items: center;
      gap: var(--space-3xs);
      padding: var(--space-3xs);
      background-color: var(--color-paper-2);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-pill);
    }
    @media (min-width: 48rem) {
      .mode-tabs {
        display: inline-flex;
        width: auto;
        gap: var(--space-3xs);
      }
    }
    .tab-btn {
      appearance: none;
      flex: 1 1 auto;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: transparent;
      color: var(--color-ink-2);
      border: 0;
      border-radius: var(--radius-pill);
      min-height: 2.25rem;
      padding-inline: var(--space-xs);
      font-family: var(--font-body);
      font-size: var(--text-xs);
      font-weight: 600;
      line-height: 1;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
    }
    @media (min-width: 48rem) {
      .tab-btn {
        flex: 0 0 auto;
        min-height: 2.375rem;
        padding-inline: var(--space-md);
        font-size: var(--text-sm);
      }
    }
    .tab-btn[aria-selected="true"] {
      background-color: var(--color-surface);
      color: var(--color-accent);
      box-shadow: 0 0 0 1px var(--color-rule);
    }
    @media (hover: hover) and (pointer: fine) {
      .tab-btn:not([aria-selected="true"]):hover {
        color: var(--color-ink);
      }
    }
    .nav-right {
      order: 2;
      display: flex;
      align-items: center;
      gap: var(--space-xs);
      flex-shrink: 0;
    }
    @media (min-width: 60rem) {
      .nav-right { order: 3; }
    }
    @media (max-width: 41.99rem) {
      .top-nav .nav-folder-link {
        display: none;
      }
    }

    /* Slim inline 3-step progress sub-strip */
    .stepper-strip {
      display: none;
      background-color: var(--color-paper);
      border-top: var(--rule-hair) solid var(--color-rule);
    }
    @media (min-width: 60rem) {
      .stepper-strip { display: block; }
    }
    .stepper-list {
      list-style: none;
      max-width: 88rem;
      margin: 0 auto;
      padding: 0 var(--page-gutter);
      min-height: 2.125rem;
      display: flex;
      align-items: center;
      gap: var(--space-lg);
    }
    .stepper-item { display: inline-flex; align-items: center; }
    .stepper-link {
      display: inline-flex;
      align-items: center;
      gap: var(--space-xs);
      min-height: 2rem;
      font-size: var(--text-xs);
      color: var(--color-muted);
      text-decoration: none;
      white-space: nowrap;
      transition: color var(--dur-micro) var(--ease-out);
    }
    .stepper-num {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 1.25rem;
      height: 1.25rem;
      border-radius: var(--radius-pill);
      background-color: var(--color-paper-3);
      color: var(--color-ink-2);
      font-family: var(--font-mono);
      font-size: 0.6875rem;
      font-weight: 500;
    }
    .stepper-title { font-weight: 600; color: var(--color-ink-2); }
    .stepper-badge {
      font-family: var(--font-mono);
      font-size: 0.6875rem;
      padding: var(--space-3xs) var(--space-xs);
      border-radius: var(--radius-pill);
      background-color: var(--color-paper-2);
      color: var(--color-muted);
      white-space: nowrap;
    }
    .stepper-item[data-step-state="current"] .stepper-num {
      background-color: var(--color-accent);
      color: var(--color-accent-ink);
    }
    .stepper-item[data-step-state="current"] .stepper-title { color: var(--color-ink); }
    .stepper-item[data-step-state="current"] .stepper-badge {
      background-color: var(--color-accent-tint);
      color: var(--color-accent);
      font-weight: 600;
    }
    .stepper-item[data-step-state="done"] .stepper-num {
      background-color: var(--color-ok);
      color: var(--color-surface);
    }
    .stepper-item[data-step-state="done"] .stepper-badge {
      background-color: var(--color-ok-tint);
      color: var(--color-ok);
      font-weight: 600;
    }

    /* Buttons — single-line crisp pill affordances */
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
      border-radius: var(--radius-input);
      border: 1px solid var(--color-ink);
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out);
    }
    @media (pointer: coarse) {
      .btn-primary, .btn-outline, .btn-accent { min-height: 2.875rem; }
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
      min-height: 2.25rem;
      padding-inline: var(--space-sm);
      font-size: var(--text-xs);
    }
    .btn-dock-copy {
      width: 100%;
      min-height: 2.875rem;
      font-size: var(--text-base);
    }
    .btn-hero-action {
      min-height: 2.875rem;
      padding-inline: var(--space-lg);
      font-size: var(--text-sm);
    }
    @media (hover: hover) and (pointer: fine) {
      .btn-primary:hover:not(:disabled) {
        background-color: var(--color-ink-2);
        color: var(--color-paper);
      }
      .btn-accent:hover:not(:disabled) {
        background-color: var(--color-accent-hover);
        color: var(--color-accent-ink);
      }
      .btn-outline:hover:not(:disabled) {
        background-color: var(--color-paper-2);
        border-color: var(--color-ink);
      }
    }

    /* 1-Screen Split Workbench Layout (Tab 1: quick) */
    .workbench-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-sm);
      padding-block: var(--space-sm);
      align-items: start;
    }
    @media (min-width: 60rem) {
      .workbench-grid {
        grid-template-columns: minmax(0, 1.32fr) minmax(21.5rem, 0.92fr);
        gap: var(--space-md);
      }
    }
    .workbench-left {
      display: grid;
      gap: var(--space-xs);
      min-width: 0;
    }
    .workbench-dock {
      min-width: 0;
    }
    @media (min-width: 60rem) {
      .workbench-dock {
        position: sticky;
        top: var(--banner-height);
        z-index: var(--z-sticky);
      }
    }
    .wb-panel {
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      padding: var(--space-sm) var(--space-md);
      min-width: 0;
    }
    .wb-panel.is-highlighted {
      border-color: var(--color-accent);
    }
    .panel-head {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs) var(--space-sm);
      margin-bottom: var(--space-xs);
    }
    .panel-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: var(--text-md);
      line-height: 1.25;
      letter-spacing: -0.02em;
      color: var(--color-ink);
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .panel-note {
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .dock-panel {
      display: grid;
      gap: var(--space-sm);
    }
    .dock-secondary-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
    }
    .dock-secondary-row > a,
    .dock-secondary-row > button {
      flex: 1 1 auto;
      min-height: 2.375rem;
      padding-inline: var(--space-sm);
      font-size: var(--text-xs);
    }
    .dock-status {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      line-height: 1.45;
    }

    /* Drive Pills */
    .drive-pills {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs);
      margin-top: var(--space-2xs);
    }
    .drive-pill {
      appearance: none;
      display: inline-flex;
      align-items: center;
      gap: var(--space-2xs);
      min-height: 2.75rem;
      padding: var(--space-2xs) var(--space-sm);
      background-color: var(--color-paper);
      color: var(--color-ink);
      border: 1px solid var(--color-rule-2);
      border-radius: var(--radius-pill);
      font-family: var(--font-body);
      font-size: var(--text-xs);
      font-weight: 600;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out);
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
      font-size: 0.7rem;
      font-weight: 400;
      opacity: 0.8;
    }
    .drive-pill--add {
      border-style: dashed;
      color: var(--color-ink-2);
    }
    .panel-head-actions {
      display: inline-flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
    }
    .empty-cases-box {
      padding: var(--space-sm);
      background-color: var(--color-paper);
      border: var(--rule-hair) dashed var(--color-rule-2);
      border-radius: var(--radius-input);
      display: grid;
      gap: var(--space-xs);
    }
    .empty-cases-text {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      line-height: 1.5;
    }
    .empty-cases-actions {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs);
    }
    .inline-subpanel {
      margin-top: var(--space-sm);
      padding: var(--space-sm);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule-2);
      border-radius: var(--radius-input);
      display: grid;
      gap: var(--space-sm);
    }
    .inline-subpanel-head {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
    }
    .inline-subpanel-title {
      margin: 0;
      font-family: var(--font-display);
      font-size: var(--text-sm);
      font-weight: 700;
      color: var(--color-ink);
    }
    .drive-setup-block {
      padding: var(--space-xs) var(--space-sm);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-input);
      display: grid;
      gap: var(--space-xs);
    }
    .drive-setup-block-title {
      margin: 0;
      font-size: var(--text-xs);
      font-weight: 700;
      color: var(--color-ink);
    }
    .case-search-wrap {
      margin-bottom: var(--space-xs);
    }
    .btn-compact {
      min-height: 2.125rem;
      padding: var(--space-3xs) var(--space-sm);
      font-size: var(--text-xs);
    }

    .status-notice {
      margin-top: var(--space-xs);
      padding: var(--space-xs) var(--space-sm);
      background-color: var(--color-ok-tint);
      border: var(--rule-hair) solid var(--color-ok);
      border-radius: var(--radius-input);
      font-size: var(--text-xs);
      color: var(--color-ink);
      line-height: 1.5;
    }
    .status-notice--accent {
      background-color: var(--color-accent-tint);
      border-color: var(--color-accent);
      margin-top: 0;
    }

    /* Compact horizontal option strip (Panel 2) */
    .option-strip {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs);
      margin-top: var(--space-sm);
    }
    .check-chip {
      display: inline-flex;
      align-items: center;
      gap: var(--space-2xs);
      min-height: 2.375rem;
      padding: var(--space-2xs) var(--space-sm);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule-2);
      border-radius: var(--radius-input);
      cursor: pointer;
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-ink);
      white-space: nowrap;
      transition: background-color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .check-chip:hover { background-color: var(--color-paper-2); }
    }
    .check-input {
      width: 1rem;
      height: 1rem;
      margin: 0;
      flex-shrink: 0;
      accent-color: var(--color-accent);
      cursor: pointer;
    }

    /* Compact 3-Column Format Cards & Scrollable Reference Selector */
    .format-radio-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xs);
      margin-top: var(--space-xs);
    }
    @media (min-width: 32rem) {
      .format-radio-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }
    @media (min-width: 48rem) {
      .format-radio-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }
    }
    .radio-card {
      position: relative;
      display: grid;
      grid-template-columns: auto minmax(0, 1fr);
      align-items: start;
      gap: var(--space-xs);
      padding: var(--space-xs) var(--space-sm);
      background-color: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-input);
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out);
    }
    @media (hover: hover) and (pointer: fine) {
      .radio-card:hover {
        background-color: var(--color-paper-2);
        border-color: var(--color-rule-2);
      }
    }
    .radio-card:has(.radio-input:checked) {
      background-color: var(--color-surface);
      border-color: var(--color-accent);
      box-shadow: inset 0 0 0 1px var(--color-accent);
    }
    .radio-card:has(.radio-input:focus-visible) {
      outline: 2px solid var(--color-focus);
      outline-offset: 2px;
    }
    .radio-input {
      appearance: none;
      -webkit-appearance: none;
      width: 1.0625rem;
      height: 1.0625rem;
      margin: var(--space-3xs) 0 0;
      border-radius: 9999px;
      border: 2px solid var(--color-rule-2);
      background-color: var(--color-surface);
      display: grid;
      place-content: center;
      flex-shrink: 0;
      cursor: pointer;
    }
    .radio-input::before {
      content: "";
      width: 0.45rem;
      height: 0.45rem;
      border-radius: 9999px;
      background-color: var(--color-accent);
      transform: scale(0);
      transition: transform var(--dur-micro) var(--ease-out);
    }
    .radio-input:checked { border-color: var(--color-accent); }
    .radio-input:checked::before { transform: scale(1); }
    .radio-card-body {
      display: grid;
      gap: var(--space-3xs);
      min-width: 0;
    }
    .radio-card-top {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-2xs);
    }
    .radio-card-title {
      font-size: var(--text-xs);
      font-weight: 700;
      color: var(--color-ink);
      line-height: 1.3;
    }
    .radio-card-badge {
      display: inline-flex;
      align-items: center;
      padding: var(--space-3xs) var(--space-xs);
      border-radius: var(--radius-pill);
      background-color: var(--color-paper-2);
      color: var(--color-ink-2);
      font-size: 0.6875rem;
      font-weight: 600;
      white-space: nowrap;
    }
    .radio-card-badge--warn {
      background-color: var(--color-warn-tint);
      color: var(--color-warn);
    }
    .radio-card-badge--accent {
      background-color: var(--color-accent-tint);
      color: var(--color-accent);
    }
    .radio-card-desc {
      margin: 0;
      font-size: 0.72rem;
      color: var(--color-ink-2);
      line-height: 1.4;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .format-radio-grid .radio-card-desc {
      -webkit-line-clamp: 1;
    }
    .radio-card-meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
      font-size: 0.7rem;
      color: var(--color-muted);
    }

    /* Reference Toolbar & Scroll Viewport */
    .ref-toolbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
      margin-bottom: var(--space-xs);
    }
    .ref-toolbar-controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
    }
    .ref-tabs-bar {
      display: inline-flex;
      flex-wrap: nowrap;
      gap: var(--space-3xs);
      padding: var(--space-3xs);
      background-color: var(--color-paper-2);
      border-radius: var(--radius-pill);
    }
    .ref-tab-btn {
      appearance: none;
      background: transparent;
      color: var(--color-ink-2);
      border: 0;
      border-radius: var(--radius-pill);
      min-height: 2.125rem;
      padding-inline: var(--space-sm);
      font-family: var(--font-body);
      font-size: var(--text-xs);
      font-weight: 600;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
    }
    .ref-tab-btn[aria-selected="true"] {
      background-color: var(--color-ink);
      color: var(--color-paper);
    }
    .ref-search-inline {
      min-width: 11rem;
      max-width: 15rem;
    }
    .ref-search-inline .input-ctrl {
      min-height: 2.25rem;
      font-size: var(--text-xs);
      padding-block: var(--space-2xs);
    }
    @media (min-width: 60rem) {
      .ref-list-scroll {
        max-height: 20rem;
        overflow-y: auto;
        padding-right: var(--space-2xs);
      }
    }
    .ref-radio-list {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-xs);
    }
    @media (min-width: 48rem) {
      .ref-radio-list {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }
    .radio-card--full { grid-column: 1 / -1; }
    .ref-state-card {
      grid-column: 1 / -1;
      padding: var(--space-sm) var(--space-md);
      background-color: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-input);
      display: grid;
      gap: var(--space-xs);
    }
    .ref-state-title {
      margin: 0;
      font-size: var(--text-xs);
      font-weight: 700;
      color: var(--color-ink);
    }
    .ref-state-desc {
      margin: 0;
      font-size: var(--text-xs);
      color: var(--color-ink-2);
      line-height: 1.45;
    }
    .ref-quick-formats {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-xs);
    }
    .selection-summary-bar {
      display: grid;
      gap: var(--space-2xs);
      padding: var(--space-xs) var(--space-sm);
      background-color: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-input);
      font-size: var(--text-xs);
      color: var(--color-ink);
    }
    .summary-chip {
      display: inline-flex;
      align-items: baseline;
      gap: var(--space-2xs);
      min-width: 0;
      overflow-wrap: anywhere;
    }
    .summary-chip strong {
      color: var(--color-muted);
      font-weight: 600;
      white-space: nowrap;
    }

    /* Form Controls */
    .form-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-sm);
      margin-bottom: var(--space-sm);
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
      align-content: start;
    }
    .field-label {
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-ink);
    }
    .field-hint {
      margin: 0;
      min-height: 1lh;
      font-size: 0.72rem;
      color: var(--color-muted);
    }
    .field-error {
      margin: 0;
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-error);
    }
    .input-ctrl, .select-ctrl, .textarea-ctrl {
      width: 100%;
      min-height: 2.75rem;
      padding: var(--space-xs) var(--space-sm);
      font-family: var(--font-body);
      font-size: var(--text-sm);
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
      min-height: 8rem;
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
      gap: var(--space-xs);
    }
    .choice-block-head {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
      margin-bottom: var(--space-2xs);
    }

    /* Tab Panels (Finisher / PDCA / Reference) */
    .workspace-panel {
      margin-block: var(--space-md);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      padding: var(--space-lg);
    }
    .stage-head {
      display: grid;
      gap: var(--space-2xs);
      margin-bottom: var(--space-md);
      max-width: 68ch;
    }
    .stage-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: var(--text-lg);
      line-height: 1.25;
      letter-spacing: -0.02em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .stage-desc {
      margin: 0;
      font-size: var(--text-sm);
      color: var(--color-ink-2);
    }
    .step2-checklist {
      margin: 0;
      padding-left: var(--space-md);
      display: grid;
      gap: var(--space-2xs);
      font-size: var(--text-xs);
      color: var(--color-ink-2);
    }

    /* Finisher Layout */
    .finisher-layout {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-lg);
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
      max-width: 18rem;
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
      min-height: 1.25rem;
    }
    .hybrid-checklist,
    .selected-clips-order {
      margin-top: var(--space-xs);
      padding: var(--space-sm);
      background-color: var(--color-paper);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      display: grid;
      gap: var(--space-xs);
    }
    .hybrid-checklist-title {
      margin: 0;
      font-size: var(--text-xs);
      font-weight: 700;
      color: var(--color-ink);
    }
    .hybrid-slot-list {
      list-style: none;
      margin: 0;
      padding: 0;
      display: grid;
      gap: var(--space-xs);
    }
    .hybrid-slot-row,
    .selected-clip-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
      padding: var(--space-xs) var(--space-sm);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-input);
      font-size: var(--text-xs);
    }
    .hybrid-slot-main {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
      min-width: 0;
    }
    .hybrid-slot-num {
      font-family: var(--font-mono);
      font-weight: 600;
      color: var(--color-ink);
    }
    .hybrid-slot-badge {
      display: inline-flex;
      align-items: center;
      padding: var(--space-3xs) var(--space-xs);
      border-radius: var(--radius-pill);
      background-color: var(--color-paper-2);
      color: var(--color-ink-2);
      font-weight: 600;
      white-space: nowrap;
    }
    .hybrid-slot-badge--drive {
      background-color: var(--color-ok-tint);
      color: var(--color-ok);
    }
    .hybrid-slot-badge--ai {
      background-color: var(--color-accent-tint);
      color: var(--color-accent);
    }
    .hybrid-slot-label {
      color: var(--color-ink);
      overflow-wrap: anywhere;
    }
    .hybrid-slot-side {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs);
    }
    .hybrid-slot-status {
      display: inline-flex;
      align-items: center;
      padding: var(--space-3xs) var(--space-xs);
      border-radius: var(--radius-pill);
      background-color: var(--color-paper-2);
      color: var(--color-muted);
      font-family: var(--font-mono);
      font-size: var(--text-xs);
    }
    .hybrid-slot-status--ok {
      background-color: var(--color-ok-tint);
      color: var(--color-ok);
      font-weight: 600;
    }
    .selected-clip-name {
      font-family: var(--font-mono);
      color: var(--color-ink);
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .selected-clip-actions {
      display: inline-flex;
      align-items: center;
      gap: var(--space-2xs);
      flex-shrink: 0;
    }
    .clip-move-btn {
      min-height: 2.25rem;
      min-width: 2.25rem;
      padding-inline: var(--space-xs);
      font-family: var(--font-mono);
      font-size: var(--text-xs);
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

    /* Disclosures */
    .disclosure-box {
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-input);
      background-color: var(--color-surface);
    }
    .disclosure-box--compact .disclosure-summary {
      min-height: 2.375rem;
      padding: var(--space-2xs) var(--space-sm);
      font-size: var(--text-xs);
    }
    .disclosure-summary {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      min-height: 2.75rem;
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
    .disclosure-body--tight {
      padding: var(--space-sm);
    }

    .faq-section {
      padding-block: var(--space-lg);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .faq-stack {
      display: grid;
      gap: var(--space-xs);
    }
    .faq-answer {
      margin: 0;
      font-size: var(--text-sm);
      color: var(--color-ink-2);
      max-width: 68ch;
    }

    /* Reference / Admin Sections */
    .section-block {
      padding-block: var(--space-lg);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    .section-head {
      display: grid;
      gap: var(--space-2xs);
      margin-bottom: var(--space-md);
      max-width: 68ch;
    }
    .section-title {
      margin: 0;
      font-family: var(--font-display);
      font-weight: 700;
      font-size: var(--text-lg);
      line-height: 1.25;
      letter-spacing: -0.02em;
      overflow-wrap: anywhere;
      min-width: 0;
    }
    .section-desc {
      margin: 0;
      color: var(--color-ink-2);
      font-size: var(--text-sm);
    }

    .link-action {
      appearance: none;
      background: none;
      border: 0;
      padding: var(--space-2xs) 0;
      min-height: 2.25rem;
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
      margin-bottom: var(--space-sm);
    }
    .chip-btn {
      appearance: none;
      display: inline-flex;
      align-items: center;
      min-height: 2.375rem;
      padding-inline: var(--space-sm);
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

    .filter-summary-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      padding-block: var(--space-xs);
      margin-bottom: var(--space-sm);
      border-bottom: var(--rule-hair) solid var(--color-rule);
      font-size: var(--text-xs);
      color: var(--color-muted);
    }

    .catalog-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr);
      gap: var(--space-sm);
    }
    @media (min-width: 46rem) {
      .catalog-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (min-width: 68rem) {
      .catalog-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    }
    .video-card {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: var(--space-xs);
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
    .card-vessel-tag { color: var(--color-accent); font-weight: 600; }
    .card-hook {
      margin: var(--space-2xs) 0;
      font-size: var(--text-sm);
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
    .card-actions {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs);
      padding-top: var(--space-2xs);
    }

    .empty-state {
      padding: var(--space-lg);
      background-color: var(--color-surface);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-card);
      max-width: 44rem;
    }
    .empty-state h3 { margin: 0 0 var(--space-xs); font-size: var(--text-md); }
    .empty-state p { margin: 0 0 var(--space-md); color: var(--color-ink-2); font-size: var(--text-sm); }

    .stat-strip {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: var(--space-md);
      padding-bottom: var(--space-md);
      margin-bottom: var(--space-md);
      border-bottom: var(--rule-hair) solid var(--color-rule);
    }
    @media (min-width: 52rem) {
      .stat-strip { grid-template-columns: repeat(4, minmax(0, 1fr)); }
    }
    .stat-cell { display: grid; gap: var(--space-3xs); }
    .stat-num {
      font-family: var(--font-display);
      font-weight: 700;
      font-size: var(--text-xl);
      line-height: 1.05;
      font-variant-numeric: tabular-nums;
      color: var(--color-ink);
    }
    .stat-label { font-size: var(--text-xs); color: var(--color-muted); }

    .spec-table {
      width: 100%;
      border-collapse: collapse;
      font-size: var(--text-sm);
    }
    .spec-table th, .spec-table td {
      text-align: left;
      vertical-align: top;
      padding: var(--space-xs);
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
      .spec-table td { border-bottom: 0; padding-block: var(--space-3xs); }
      .spec-table td::before {
        content: attr(data-label);
        display: block;
        font-family: var(--font-mono);
        font-size: var(--text-xs);
        color: var(--color-muted);
      }
    }

    .prompt-frame, .reader-panel {
      margin-top: var(--space-sm);
      border: var(--rule-hair) solid var(--color-rule);
      border-radius: var(--radius-input);
      background-color: var(--color-paper);
      padding: var(--space-sm);
    }
    .prompt-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-sm);
      padding-bottom: var(--space-xs);
      border-bottom: var(--rule-hair) solid var(--color-rule);
      margin-bottom: var(--space-xs);
    }
    .prompt-caption {
      font-family: var(--font-mono);
      font-size: var(--text-xs);
      color: var(--color-muted);
    }
    .prompt-pre, .reader-pre {
      margin: 0;
      max-height: 18rem;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-family: var(--font-mono);
      font-size: 0.72rem;
      line-height: 1.55;
      color: var(--color-ink);
    }
    .prompt-pre--dock {
      max-height: 16.5rem;
    }

    /* Mobile Sticky Action Dock (< 60rem in quick mode) */
    .mobile-action-dock {
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: var(--z-sticky);
      background-color: var(--color-surface);
      border-top: var(--rule-hair) solid var(--color-rule);
      padding: var(--space-xs) var(--page-gutter) max(var(--space-xs), env(safe-area-inset-bottom));
      display: grid;
      gap: var(--space-2xs);
    }
    @media (min-width: 60rem) {
      .mobile-action-dock { display: none !important; }
    }
    .mobile-dock-summary {
      margin: 0;
      font-size: 0.7rem;
      color: var(--color-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .mobile-dock-actions {
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: var(--space-xs);
    }
    .mobile-dock-actions > button,
    .mobile-dock-actions > a {
      min-height: 2.625rem;
      padding-inline: var(--space-sm);
      font-size: var(--text-xs);
    }

    /* Ft5 · Minimal Single-Line Colophon */
    .foot-colophon {
      margin-top: var(--space-lg);
      padding-block: var(--space-sm);
      border-top: var(--rule-hair) solid var(--color-rule);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--space-xs) var(--space-md);
    }
    .foot-meta {
      margin: 0;
      font-family: var(--font-mono);
      font-size: 0.7rem;
      color: var(--color-muted);
    }
    .foot-links {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--space-xs) var(--space-md);
    }
    .foot-links a {
      font-size: var(--text-xs);
      font-weight: 600;
      color: var(--color-ink-2);
      text-decoration: none;
      white-space: nowrap;
    }

    .toast {
      position: fixed;
      right: var(--page-gutter);
      bottom: max(5.25rem, env(safe-area-inset-bottom));
      z-index: var(--z-toast);
      background-color: var(--color-ink);
      color: var(--color-paper);
      padding: var(--space-sm) var(--space-md);
      border-radius: var(--radius-input);
      font-size: var(--text-xs);
      font-weight: 600;
      opacity: 0;
      transform: translateY(8px);
      pointer-events: none;
      transition: opacity var(--dur-short) var(--ease-out), transform var(--dur-short) var(--ease-out);
    }
    @media (min-width: 60rem) {
      .toast { bottom: var(--space-lg); }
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
      <a class="nav-brand" href="#launch">TikTok Shop 動画スタジオ</a>
      <div class="nav-tabs-wrap">
        <div class="mode-tabs" role="tablist" aria-label="作業モード切替">
          <button type="button" class="tab-btn" role="tab" id="tabQuick" aria-selected="true" data-mode="quick">指示文作成</button>
          <button type="button" class="tab-btn" role="tab" id="tabFinisher" aria-selected="false" data-mode="finisher">動画仕上げ器</button>
          <button type="button" class="tab-btn" role="tab" id="tabPdca" aria-selected="false" data-mode="pdca">投稿2日後の改善</button>
          <button type="button" class="tab-btn" role="tab" id="tabRef" aria-selected="false" data-mode="reference">お手本動画・管理</button>
        </div>
      </div>
      <div class="nav-right">
        <span class="panel-note" id="activeUserBadge" hidden></span>
        <button type="button" class="btn-outline btn-nav-compact nav-folder-link" id="navDriveSetupBtn">マイドライブ設定</button>
        <a class="btn-outline btn-nav-compact nav-folder-link" id="navOpenMyDriveLink" href="#" target="_blank" rel="noopener" hidden>マイドライブ ↗</a>
        <a class="btn-primary btn-nav-compact" id="navOpenMuseLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Muse ↗</a>
      </div>
    </div>
    <nav class="stepper-strip" aria-label="完成までの3手順">
      <ol class="stepper-list">
        <li class="stepper-item" id="stepperItem1" data-step-state="current">
          <a class="stepper-link" href="#step1" data-step-mode="quick">
            <span class="stepper-num">1</span>
            <span class="stepper-title">案件・型・参考動画を選択</span>
            <span class="stepper-badge" id="stepperBadge1">いまここ</span>
          </a>
        </li>
        <li class="stepper-item" id="stepperItem2" data-step-state="pending">
          <a class="stepper-link" href="#step2" data-step-mode="quick">
            <span class="stepper-num">2</span>
            <span class="stepper-title">指示文コピー＆Meta Muse送信</span>
            <span class="stepper-badge" id="stepperBadge2">つぎ</span>
          </a>
        </li>
        <li class="stepper-item" id="stepperItem3" data-step-state="pending">
          <a class="stepper-link" href="#finisher" data-step-mode="finisher">
            <span class="stepper-num">3</span>
            <span class="stepper-title">動画仕上げ器で書き出し</span>
            <span class="stepper-badge" id="stepperBadge3">仕上げ</span>
          </a>
        </li>
      </ol>
    </nav>
  </header>

  <div class="page-shell">
    <main id="launch">
      <p id="modeBarNote" class="sr-only" aria-live="polite">案件・型・参考動画を選んで指示文をコピーし、Meta Museへ貼り付けてください。</p>

      <!-- TAB 1: 1-Screen Split Workbench -->
      <div id="quickWorkflowWrap" class="workbench-grid">
        <section id="step1" class="workbench-left" aria-labelledby="axis1Heading">
          <!-- Panel 1: Per-User Case Manager & Automatic Google Drive Setup -->
          <div class="wb-panel">
            <div class="panel-head">
              <h1 class="panel-title" id="axis1Heading">1. マイ案件を選ぶ・登録する</h1>
              <div class="panel-head-actions">
                <span class="panel-note" id="driveConnBadge">マイドライブ未接続</span>
                <button type="button" class="link-action" id="syncMyDriveBtn" hidden>ドライブ同期</button>
                <a class="link-action" id="openMyDriveFolderLink" href="#" target="_blank" rel="noopener" hidden>マイドライブ ↗</a>
                <button type="button" class="link-action" id="openDriveSetupBtn">ドライブ自動設定</button>
              </div>
            </div>

            <div class="empty-cases-box" id="emptyMyCasesBox">
              <p class="empty-cases-text" id="emptyMyCasesText">あなたが登録した案件だけがここに表示されます。初回はマイドライブを自動構築するとフォント・汎用素材も一式入ります。</p>
              <div class="empty-cases-actions">
                <button type="button" class="btn-primary btn-compact" id="openAddCaseBtn">＋ 自分の案件を登録する</button>
                <button type="button" class="btn-outline btn-compact" id="openDriveSetupEmptyBtn">マイドライブを自動構築</button>
              </div>
            </div>

            <div class="case-search-wrap" id="myCaseSearchWrap" hidden>
              <label class="sr-only" for="inpMyCaseSearch">登録済み案件を検索</label>
              <input class="input-ctrl" id="inpMyCaseSearch" type="search" placeholder="自分の登録案件を検索…">
            </div>

            <div class="drive-pills" id="driveProductPills" role="group" aria-label="登録済みのマイ案件一覧"></div>
            <div class="status-notice" id="driveSelectedCard" hidden aria-live="polite"></div>

            <!-- Inline Collapsible Case Registration / Edit Panel -->
            <div class="inline-subpanel" id="caseEditorPanel" hidden>
              <div class="inline-subpanel-head">
                <h2 class="inline-subpanel-title" id="caseEditorTitle">マイ案件を登録する</h2>
                <button type="button" class="btn-outline btn-compact" id="cancelCaseBtn">閉じる</button>
              </div>
              <div class="form-grid form-grid-2" style="margin-bottom: 0;">
                <div class="field">
                  <label class="field-label" for="inpCaseName">案件名・商品名</label>
                  <input class="input-ctrl" id="inpCaseName" type="text" placeholder="例: 自社美容液 / 折りたたみ日傘">
                </div>
                <div class="field">
                  <label class="field-label" for="selCaseCategory">商品ジャンル</label>
                  <select class="select-ctrl" id="selCaseCategory">
                    <option value="スキンケア・美容液">スキンケア・美容液</option>
                    <option value="ヘアケア">ヘアケア</option>
                    <option value="ボディ・香り・オーラル">ボディ・香り・オーラル</option>
                    <option value="美容家電・ツール">美容家電・ツール</option>
                    <option value="キッチン・日用品">キッチン・日用品</option>
                    <option value="食品・ドリンク">食品・ドリンク</option>
                    <option value="アパレル・雑貨">アパレル・雑貨</option>
                    <option value="ガジェット・家電">ガジェット・家電</option>
                    <option value="その他" selected>その他</option>
                  </select>
                </div>
              </div>
              <div class="field">
                <label class="field-label" for="selCaseBeforeAfter">使用前後の比較の可否</label>
                <select class="select-ctrl" id="selCaseBeforeAfter">
                  <option value="no" selected>使わない（話し言葉レビュー・手元の実演で作る）</option>
                  <option value="yes">使う（髪・メイク・掃除・収納など見た目の変化を見せる）</option>
                </select>
              </div>
              <div class="form-grid form-grid-2" style="margin-bottom: 0;">
                <div class="field">
                  <label class="field-label" for="inpCaseFacts">商品の確定事実・特徴（任意）</label>
                  <textarea class="textarea-ctrl" id="inpCaseFacts" rows="2" placeholder="例: 内容量30ミリリットル / とろみがあるのにベタつきにくい（1行ずつ入力）"></textarea>
                </div>
                <div class="field">
                  <label class="field-label" for="inpCaseNg">避けたい表現・注意点（任意）</label>
                  <textarea class="textarea-ctrl" id="inpCaseNg" rows="2" placeholder="例: 治る、消える、ランキング1位、未確認の割引率"></textarea>
                </div>
              </div>
              <div class="field">
                <label class="field-label" for="inpCaseDriveUrl">Googleドライブの案件フォルダまたは商品写真のリンク（任意・複数改行可）</label>
                <textarea class="textarea-ctrl" id="inpCaseDriveUrl" rows="2" placeholder="Googleドライブの共有リンクをそのまま貼り付け"></textarea>
              </div>
              <div class="field">
                <label class="field-label" for="inpCaseFiles">写真・実写動画ファイルをマイドライブへ追加（任意・1ファイル約15メガバイトまで／大きい動画はGoogleドライブへ直接追加）</label>
                <input class="input-ctrl" id="inpCaseFiles" type="file" multiple accept="image/*,video/*">
              </div>
              <div class="field">
                <label class="check-chip" for="chkCaseShareWithLink">
                  <input class="check-input" type="checkbox" id="chkCaseShareWithLink">
                  <span>アップロード素材をリンク公開（リンクを知る全員が閲覧可）にしてMeta Museから自動で読み込めるようにする（未公開商品はオフ推奨）</span>
                </label>
              </div>
              <div class="empty-cases-actions">
                <button type="button" class="btn-primary btn-compact" id="saveCaseBtn">保存してこの案件を選ぶ</button>
              </div>
              <p class="field-hint" id="caseEditorHint" aria-live="polite">登録した案件はこのブラウザ（または接続したマイドライブ）にのみ保存されます。</p>
            </div>

            <!-- Inline Collapsible Automatic Google Drive Setup Panel -->
            <div class="inline-subpanel" id="driveSetupPanel" hidden>
              <div class="inline-subpanel-head">
                <h2 class="inline-subpanel-title">マイGoogleドライブ自動作成 ＆ 同期設定</h2>
                <button type="button" class="btn-outline btn-compact" id="closeDriveSetupBtn">閉じる</button>
              </div>
              <p class="empty-cases-text">あなた専用のGoogleドライブフォルダを自動で作成し、丸太字フォント5種・矢印パーツ・汎用効果音・背景見本動画を最初から格納します。</p>

              <div class="drive-setup-block">
                <p class="drive-setup-block-title">おすすめ：無料Googleアカウントだけで自動作成（設定不要）</p>
                <div class="empty-cases-actions">
                  <button type="button" class="btn-primary btn-compact" id="copyGasSetupBtn">自動作成コードをコピー</button>
                  <a class="btn-outline btn-compact" id="openScriptNewLink" href="https://script.new" target="_blank" rel="noopener">自動作成ツールを開く ↗</a>
                </div>
                <ol class="step2-checklist" style="margin: var(--space-xs) 0;">
                  <li>上の「自動作成コードをコピー」を押し、開いた画面のエディタへ貼り付けて保存します。</li>
                  <li>上部メニューで <code>setupMyDrive</code> を選んで「実行」を1回押します（権限承認後、フォルダと23素材が自動作成されます）。</li>
                  <li>自動同期も使う場合は、右上の「デプロイ → 新しいデプロイ → ウェブアプリ（アクセスできるユーザー：<strong>全員</strong>）」で公開します。</li>
                  <li>発行された接続先アドレスと、実行ログに表示された合言葉（アクセスキー）を下へ貼って接続します。</li>
                </ol>
                <div class="form-grid form-grid-2" style="margin-bottom: var(--space-xs);">
                  <div class="field">
                    <label class="field-label" for="inpGasWebAppUrl">発行された接続先アドレス（任意・自動同期用）</label>
                    <input class="input-ctrl" id="inpGasWebAppUrl" type="url" placeholder="発行されたウェブアプリのアドレスを貼り付け">
                  </div>
                  <div class="field">
                    <label class="field-label" for="inpGasSyncKey">合言葉（実行ログに表示された32文字のキー）</label>
                    <input class="input-ctrl" id="inpGasSyncKey" type="password" autocomplete="off" placeholder="ログに表示された32文字のキー">
                  </div>
                </div>
                <div class="empty-cases-actions">
                  <button type="button" class="btn-outline btn-compact" id="connectGasDriveBtn">接続してマイドライブを読み込む</button>
                </div>
              </div>

              <details class="disclosure-box disclosure-box--compact">
                <summary class="disclosure-summary">パソコン・管理者向けの別の接続方法 ＆ バックアップ／初期化</summary>
                <div class="disclosure-body disclosure-body--tight">
                  <div class="drive-setup-block">
                    <p class="drive-setup-block-title">方法2：Googleログイン1クリック自動作成（独自クライアント番号利用）</p>
                    <p class="field-hint">※Googleの権限仕様上、この方法で接続した後にスマホのGoogleドライブアプリから直接追加したファイルは自動検出されません。スマホから追加して同期したい場合は上の「おすすめ」方法をご利用ください。</p>
                    <div class="field">
                      <label class="field-label" for="inpGoogleClientId">Googleログイン用のクライアント番号</label>
                      <input class="input-ctrl" id="inpGoogleClientId" type="text" placeholder="発行済みのクライアント番号を入力">
                    </div>
                    <div class="empty-cases-actions">
                      <button type="button" class="btn-outline btn-compact" id="connectOauthDriveBtn">Googleで接続してマイドライブを自動作成</button>
                    </div>
                  </div>

                  <div class="drive-setup-block" style="margin-top: var(--space-sm);">
                    <p class="drive-setup-block-title">方法3：設定ファイルの読み込み／書き出し・ブラウザ初期化</p>
                    <div class="field">
                      <label class="field-label" for="inpWorkspaceBackupFile">マイ案件・ドライブ設定ファイルを読み込む</label>
                      <input class="input-ctrl" id="inpWorkspaceBackupFile" type="file" accept=".json">
                    </div>
                    <div class="empty-cases-actions">
                      <button type="button" class="btn-outline btn-compact" id="exportWorkspaceBtn">自分の案件設定をバックアップ保存（キー除外）</button>
                      <button type="button" class="btn-outline btn-compact" id="disconnectDriveBtn">接続を解除</button>
                      <button type="button" class="btn-outline btn-compact" id="resetBrowserWorkspaceBtn">このブラウザの保存データを全消去</button>
                    </div>
                  </div>
                </div>
              </details>
              <p class="field-hint" id="driveSetupStatus" aria-live="polite"></p>
            </div>

            <div class="form-grid form-grid-2" style="margin-top: var(--space-sm); margin-bottom: 0;">
              <div class="field">
                <label class="field-label" for="inpProduct">登録せず1回だけ作る商品名・ページアドレス（全ジャンル）</label>
                <input class="input-ctrl" id="inpProduct" type="text" aria-describedby="inpProductHint inpProductError" placeholder="例: マーナ 冷凍ごはん容器 / 販売ページのアドレス">
                <p class="field-error" id="inpProductError" hidden></p>
                <p class="field-hint" id="inpProductHint">写真1枚（実写動画があれば一緒に添付）で作成可</p>
              </div>
              <div class="field">
                <label class="field-label" for="inpProductMemo">特徴・口コミメモ（任意）</label>
                <input class="input-ctrl" id="inpProductMemo" type="text" placeholder="例: 薄焼き卵が破れない / 豆のまま届く珈琲">
              </div>
            </div>
          </div>

          <!-- Panel 2: Format Selector -->
          <div class="wb-panel">
            <div class="panel-head">
              <h2 class="panel-title" id="axis2Heading">2. 型を選ぶ</h2>
              <span class="panel-note">選んだ型の参考動画だけが下に表示されます</span>
            </div>
            <div class="format-radio-grid" id="formatRadioCards" role="radiogroup" aria-labelledby="axis2Heading"></div>
            <div class="option-strip" role="group" aria-label="冒頭の見せ方・出演・声の希望">
              <label class="check-chip" for="chkClimaxFirst">
                <input class="check-input" type="checkbox" id="chkClimaxFirst" checked>
                <span>0秒衝撃先出し（推奨）</span>
              </label>
              <label class="check-chip" for="chkFaceless">
                <input class="check-input" type="checkbox" id="chkFaceless">
                <span>顔出しなし</span>
              </label>
              <label class="check-chip" for="chkSilent">
                <input class="check-input" type="checkbox" id="chkSilent">
                <span>声なし・テロップのみ</span>
              </label>
            </div>
            <p class="field-hint" id="climaxFirstHint" hidden style="margin-top: var(--space-2xs);"></p>
          </div>

          <!-- Panel 3: Reference Video Selector -->
          <div class="wb-panel">
            <div class="ref-toolbar">
              <h2 class="panel-title" id="axis3Heading">3. 選んだ型の参考動画</h2>
              <div class="ref-toolbar-controls">
                <div class="ref-tabs-bar" id="refFilterTabs" role="tablist" aria-label="参考動画の選び方">
                  <button type="button" class="ref-tab-btn" role="tab" id="refTabListBtn" aria-selected="true" data-ref-tab="list">この型の動画から選ぶ</button>
                  <button type="button" class="ref-tab-btn" role="tab" id="refTabCustomBtn" aria-selected="false" data-ref-tab="custom">リンク・メモを直接入力</button>
                </div>
                <div id="refSearchWrap" class="ref-search-inline" hidden>
                  <label class="sr-only" for="inpStep1RefSearch">この型の参考動画を絞り込む</label>
                  <input class="input-ctrl" id="inpStep1RefSearch" type="search" placeholder="この型の中で検索…">
                </div>
              </div>
            </div>

            <div id="refCustomPanel" hidden style="margin-bottom: var(--space-sm);">
              <div class="status-notice" id="driveRefFolderBanner" hidden style="margin-top: 0; margin-bottom: var(--space-xs);"></div>
              <div class="form-grid form-grid-2" style="margin-bottom: 0;">
                <div class="field">
                  <label class="field-label" for="inpCustomRefUrl">参考にする動画のリンク（任意）</label>
                  <input class="input-ctrl" id="inpCustomRefUrl" type="url" placeholder="例: TikTok動画の共有リンクを貼り付け">
                </div>
                <div class="field">
                  <label class="field-label" for="inpCustomRefMemo">真似したいポイントメモ（任意）</label>
                  <input class="input-ctrl" id="inpCustomRefMemo" type="text" placeholder="例: 0秒の驚きリアクションからテンポよく実演">
                </div>
              </div>
            </div>

            <div class="ref-list-scroll">
              <div class="ref-radio-list" id="step1RefVideoList" role="radiogroup" aria-label="参考動画を選ぶ"></div>
            </div>
            <div id="step1RefMoreWrap" hidden style="margin-top: var(--space-xs);">
              <button type="button" class="btn-outline" id="step1RefMoreBtn">他の参考動画をもっと見る</button>
            </div>
          </div>
        </section>

        <!-- Right Sticky Output & Launch Dock -->
        <aside class="workbench-dock" aria-label="出力と実行">
          <section id="step2" class="wb-panel dock-panel" aria-labelledby="step2Heading">
            <h2 class="panel-title" id="step2Heading">指示文コピー ＆ Muse起動</h2>
            <div class="selection-summary-bar" id="selectionSummaryBar" aria-live="polite"></div>
            <div class="status-notice status-notice--accent" id="activeStructureBanner" hidden></div>

            <button type="button" class="btn-primary btn-dock-copy" id="copyPromptBtn">指示文をコピーする</button>
            <div class="dock-secondary-row">
              <a class="btn-accent" id="openMuseWebLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Muse を開く ↗</a>
              <a class="btn-primary" id="openSharedSpaceLink" href="#" target="_blank" rel="noopener" hidden>専用ページを開く ↗</a>
              <button type="button" class="btn-outline" id="goToStep3Btn">動画仕上げ器へ →</button>
              <button type="button" class="btn-outline" id="clearRefBtn" hidden>リセット</button>
            </div>

            <p class="dock-status" id="step2StatusLead">案件・型・参考動画を選んで「指示文をコピーする」を押し、Meta Museへ貼り付けてください。</p>

            <details class="disclosure-box disclosure-box--compact">
              <summary class="disclosure-summary">はじめての使い方（3ステップ）</summary>
              <div class="disclosure-body disclosure-body--tight">
                <ol class="step2-checklist" id="nextStepGuide" aria-live="polite">
                  <li>「Meta Muse を開く」から無料アカウントでログインします。</li>
                  <li>チャット欄に<strong>商品の写真1枚を添付</strong>し、コピーした指示文を貼り付けて送信します（マイドライブにリンク公開済みの素材がある案件は写真添付不要）。</li>
                  <li>生成された動画を保存し、Museの最後の返事をコピーして「動画仕上げ器」タブへ貼り付けます。</li>
                </ol>
              </div>
            </details>

            <details class="disclosure-box disclosure-box--compact" id="step1PromptPreviewDetails" open>
              <summary class="disclosure-summary">生成される指示文プレビュー（リアルタイム更新）</summary>
              <div class="disclosure-body disclosure-body--tight">
                <pre class="prompt-pre prompt-pre--dock" id="step1PromptPreview" tabindex="0"></pre>
              </div>
            </details>

            <details class="disclosure-box disclosure-box--compact">
              <summary class="disclosure-summary">セール価格・出演・音声の詳細設定（任意）</summary>
              <div class="disclosure-body disclosure-body--tight">
                <div class="field" style="margin-bottom: var(--space-sm);">
                  <label class="field-label" for="selVideoStyle">動画の型の使い分け（左のカードと自動連動）</label>
                  <select class="select-ctrl" id="selVideoStyle">
                    <option value="auto_mix" selected>おまかせ：商品に合う型を3パターン提案（前後比較が使える商品は話し言葉型と両方提案）</option>
                    <option value="spoken_ugc">話し言葉の本音レビューで作る（体験・乗り換え・正直な検証）</option>
                    <option value="t1_payoff">結論・変化先出し（15〜20秒・11〜13カット）</option>
                    <option value="t2_switch">本音・乗り換え物語（18〜21.5秒・11〜13カット）</option>
                    <option value="t3_banter">疑問検証・2人掛け合い（18〜22秒・11〜13カット）</option>
                    <option value="silent_macro">声なし・手元の実演だけで作る（とろみ・断面・動きと音で見せる）</option>
                    <option value="before_after_drop">声なし・使用前後の比較で作る（😢→曲切り替え→😎 ※髪・メイク・掃除・収納など見た目が変わる商品向け）</option>
                  </select>
                </div>
                <div class="form-grid form-grid-2" style="margin-bottom: var(--space-xs);">
                  <div class="field">
                    <label class="field-label" for="inpOffer">確認済みのセール価格・特典（任意）</label>
                    <input class="input-ctrl" id="inpOffer" type="text" placeholder="例: 公式ショップ20%オフ">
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
        </aside>
      </div>

      <!-- TAB 2: Browser Video Finisher -->
      <section id="finisher" class="workspace-panel" hidden aria-labelledby="finisherHeading">
        <div class="stage-head">
          <h2 class="stage-title" id="finisherHeading">動画仕上げ器（テロップ・左下矢印合成・ブラウザ内完結）</h2>
          <p class="stage-desc">1番にMuseの最後の返事を貼り付け、2番で動画ファイルを選んで「完成動画を書き出す」を押してください（動画は外部サーバーへ送信されません）。※音楽や自動音声の合成はパソコン用の編集機能で対応しています。</p>
        </div>

        <div class="finisher-layout">
          <div>
            <div class="field" style="margin-bottom: var(--space-md);">
              <div class="choice-block-head">
                <label class="field-label" for="inpFinisherJson">1. Museの最後の返事を貼り付ける（返事の全文丸ごとコピーでも自動認識します）</label>
                <div class="action-row">
                  <button type="button" class="btn-outline" id="pasteFinisherBtn">コピーした返事を貼る</button>
                  <button type="button" class="btn-outline" id="loadSampleFinisherBtn">見本で動きを試す</button>
                </div>
              </div>
              <textarea class="textarea-ctrl" id="inpFinisherJson" spellcheck="false" placeholder="Museの返事の下にあるコピーボタンを押して、ここにそのまま貼り付けてください（必要なテロップと投稿文だけを自動で抜き出します）"></textarea>
              <p class="field-hint" id="jsonParseHint">まだ貼り付けられていません。先に動きを試したい時は「見本で動きを試す」を押してください。</p>
            </div>

            <div class="field" style="margin-bottom: var(--space-md);">
              <span class="field-label" id="clipFilesHeading">2. 動画ファイルを選ぶ（実写素材とMuseで作った動画を混ぜる時もまとめて選択）</span>
              <label class="file-label-wrap" for="inpClipFiles">
                <input class="sr-file-input" id="inpClipFiles" type="file" accept="video/mp4,video/webm,video/quicktime,video/*" multiple aria-labelledby="clipFilesHeading">
                <span id="fileDropText">ここを押して保存した動画を選ぶ（複数まとめて選択できます）</span>
              </label>
              <p class="field-hint" id="clipListHint">複数選んだ場合はファイル順につなぎ、各クリップ末尾の無音も自動でカットします。</p>
              <div class="hybrid-checklist" id="hybridClipChecklist" hidden aria-live="polite"></div>
              <div class="selected-clips-order" id="selectedClipsOrder" hidden aria-live="polite"></div>
            </div>

            <div class="action-row" style="margin-bottom: var(--space-md);">
              <button type="button" class="btn-primary btn-hero-action" id="exportVideoBtn">完成動画を書き出す</button>
              <a class="btn-accent btn-hero-action" id="downloadVideoLink" hidden download="tiktok_shop_finished.mp4">完成動画を保存</a>
              <button type="button" class="btn-outline" id="previewFinisherBtn">プレビュー再生</button>
            </div>

            <div class="field" style="margin-bottom: var(--space-sm);">
              <label class="field-label" for="outCaptionPreview">3. TikTok投稿時に貼る説明文（広告表記・ハッシュタグ付き）</label>
              <div class="caption-copy-row">
                <input class="input-ctrl" id="outCaptionPreview" type="text" readonly value="#PR 左下のリンクから詳細をチェックしてみてください #TikTokショップ">
                <button type="button" class="btn-outline" id="copyCaptionBtn">投稿文をコピー</button>
              </div>
            </div>

            <details class="disclosure-box">
              <summary class="disclosure-summary">文字の表示や倍速を細かく調整する（通常はそのままで大丈夫です）</summary>
              <div class="disclosure-body">
                <div class="form-grid form-grid-4" style="margin-bottom: 0;">
                  <div class="field">
                    <label class="field-label" for="inpSpeed">再生の速さ</label>
                    <select class="select-ctrl" id="inpSpeed">
                      <option value="1.0">そのままの速さ</option>
                      <option value="1.15" selected>少し速め（おすすめ）</option>
                      <option value="1.25">さらに速め</option>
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
            <p class="finisher-status mono" id="finisherStatus">縦型プレビュー待機中（1に返事を貼り、2で動画を選ぶと反映されます）</p>
          </div>
        </div>
      </section>

      <!-- TAB 3: 48-Hour PDCA Tab Panel -->
      <section id="pdcaFields" class="workspace-panel" hidden aria-labelledby="pdcaHeading">
        <div class="stage-head">
          <h2 class="stage-title" id="pdcaHeading">投稿から2日後の改善（スクショ2枚で1箇所だけ差し替え）</h2>
          <p class="stage-desc">TikTokの「視聴維持率グラフ」と「ショップ売上画面」のスクリーンショット2枚を Meta Muse に貼るだけで、最初の2秒・途中の実演・最後の案内のうち直すべき1箇所だけを作り直します。</p>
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
            <label class="field-label" for="inpRet2s">2秒維持率%（任意）</label>
            <input class="input-ctrl tnum" id="inpRet2s" type="number" min="0" max="100" placeholder="42">
          </div>
          <div class="field">
            <label class="field-label" for="inpCliffSec">離脱が多い秒数（任意）</label>
            <input class="input-ctrl tnum" id="inpCliffSec" type="number" min="0" max="60" step="0.5" placeholder="7.5">
          </div>
          <div class="field">
            <label class="field-label" for="inpCtr">商品リンク押下率%（任意）</label>
            <input class="input-ctrl tnum" id="inpCtr" type="number" min="0" max="100" step="0.1" placeholder="0.6">
          </div>
          <div class="field">
            <label class="field-label" for="inpOrders">注文数</label>
            <input class="input-ctrl tnum" id="inpOrders" type="number" min="0" value="0">
          </div>
        </div>

        <div class="action-row">
          <button type="button" class="btn-primary btn-hero-action" id="copyPdcaBtn">改善用の指示文をコピー</button>
          <a class="btn-accent btn-hero-action" id="openMusePdcaLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Muse を開く ↗</a>
        </div>
        <p class="field-hint" style="margin-top: var(--space-xs);">コピーしたら Meta Muse を開き、「維持率グラフ」と「ショップ売上」のスクショ2枚を添付して貼り付けてください。</p>
      </section>

      <!-- TAB 4: Reference Gallery, FAQ & Admin -->
      <div id="referenceWrap" hidden>
        <section id="catalog" class="section-block" aria-labelledby="catalogHeading">
          <div class="section-head">
            <h2 class="section-title" id="catalogHeading">売れ筋のお手本動画から構成を選ぶ</h2>
            <p class="section-desc">実際にTikTok Shopで伸びている動画カードの「この構成で作る」を押すと、指示文作成タブへ自動で型と参考動画をセットします。</p>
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
                <option value="new">まだ知られていない新商品向け</option>
                <option value="known">すでに知られている定番商品向け</option>
              </select>
            </div>
            <div class="field">
              <label class="field-label" for="fltPeriod">集計期間</label>
              <select class="select-ctrl" id="fltPeriod">
                <option value="">直近90日の好調動画</option>
                <option value="recent_14d">直近2週間の新着のみ</option>
                <option value="直近1ヶ月">直近30日以内の急上昇のみ</option>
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

          <div style="margin-top: var(--space-md);" id="loadMoreWrap">
            <button type="button" class="btn-outline" id="loadMoreBtn">さらに表示する</button>
          </div>
        </section>

        <section class="faq-section" aria-labelledby="faqHeading">
          <div class="section-head">
            <h2 class="section-title" id="faqHeading">よくある質問</h2>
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
                <p class="faq-answer">マイドライブにリンク公開済みの写真・動画が連携されている案件を選ぶ場合は、自動で読み込まれるため写真の用意は不要です。ローカル同期のみの案件や未登録の新しい商品でも、写真なしで送信すれば先に口コミ調査と台本3案まで作ってくれます（パッケージそのままで動画にする時だけスマホ写真を1枚添付してください）。</p>
              </div>
            </details>
            <details class="disclosure-box">
              <summary class="disclosure-summary">Museの返事のどこからどこまでを動画仕上げ器にコピーすればいいですか？</summary>
              <div class="disclosure-body">
                <p class="faq-answer">範囲を選んでコピーする必要はありません。Museの最後の返事の下にある「コピー」アイコンを押して、メッセージ全文をそのまま動画仕上げ器の「コピーした返事を貼る」で貼り付けてください。必要なテロップと投稿文のデータだけを自動で抜き出します。</p>
              </div>
            </details>
            <details class="disclosure-box">
              <summary class="disclosure-summary">Museから動画が2本に分かれて出てきた時はどうすればいいですか？</summary>
              <div class="disclosure-body">
                <p class="faq-answer">18〜22秒の動画では、映像の品質を高めるために前半と後半の2本に分けて出力されることがあります。2本とも保存し、動画仕上げ器の「動画ファイルを選ぶ」で2本まとめて選択すると、自動で1本の完成動画につながります。</p>
              </div>
            </details>
            <details class="disclosure-box">
              <summary class="disclosure-summary">手元に短い実写動画が少しだけある場合、足りない場面だけAIで作って混ぜられますか？</summary>
              <div class="disclosure-body">
                <p class="faq-answer">はい、混ぜられます。商品アップや実際に使っている手元は実写動画を優先して使い、冒頭の日常シーンなど足りない1〜3カットだけをAIで追加作成できます。商品の写真1枚と一緒に手元の短い実写動画を添付して送信し、動画仕上げ器で実写とAI動画をまとめて選べば自動で1本に合成します。</p>
              </div>
            </details>
          </div>
        </section>

        <section class="section-block" aria-labelledby="advancedHeading" style="border-bottom: 0; padding-bottom: 0;">
          <div class="section-head">
            <h2 class="section-title" id="advancedHeading">参考データ・管理者向けメニュー</h2>
            <p class="section-desc">伸びた動画の比較データ確認や、チーム配布用の専用リンク発行を行えます。</p>
          </div>

          <div class="faq-stack">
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
                    <span class="stat-label">直近30日以内の好調動画</span>
                  </div>
                  <div class="stat-cell">
                    <span class="stat-num">${liveDb.stats.watched_frame_analyzed.toLocaleString()}</span>
                    <span class="stat-label">0.1秒単位の構造分析本数</span>
                  </div>
                  <div class="stat-cell">
                    <span class="stat-num">${liveDb.stats.monitored_creators.toLocaleString()}</span>
                    <span class="stat-label">日次集計中のショップ投稿者</span>
                  </div>
                </div>
                <p class="faq-answer" style="margin-bottom: var(--space-md);">同じ投稿者でフォロワー数も同じでありながら、最初の2秒の見せ方で1日あたり再生数が${abSpanLabel}変わった実測ペアです。この法則はコピーされる指示文の参照データに最初から組み込まれています。</p>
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

            <details class="disclosure-box" id="perUserIssuerDisclosure">
              <summary class="disclosure-summary" id="perUserIssuer">人別の専用リンクを発行する（初期状態で配布）</summary>
              <div class="disclosure-body">
                <p class="faq-answer" style="margin-bottom: var(--space-sm);">
                  受け取る人の名前や番号を入れるだけで、その人専用の初期状態リンクを発行できます。同じパソコンやブラウザを複数人で使っても、登録した案件やドライブ設定が人ごとに完全に分かれます（1行に1名ずつ入れると複数人分をまとめて作成できます）。
                </p>
                <div class="form-grid form-grid-2" style="margin-bottom: var(--space-sm);">
                  <div class="field">
                    <label class="field-label" for="inpIssueUsers">発行する相手（1行に1名・複数可）</label>
                    <textarea class="input-ctrl" id="inpIssueUsers" rows="3" placeholder="例:&#10;田中&#10;佐藤&#10;鈴木"></textarea>
                  </div>
                  <div class="field">
                    <label class="field-label" for="inpIssueSharedSpace">任意：共有用の Meta Muse 専用ページリンク</label>
                    <input class="input-ctrl" id="inpIssueSharedSpace" type="url" placeholder="https://www.meta.ai/...（未入力なら標準のMeta Museが開きます）">
                    <label class="check-chip" for="chkIssueRandomSuffix" style="margin-top: var(--space-xs);">
                      <input class="check-input" type="checkbox" id="chkIssueRandomSuffix">
                      <span>推測されにくいランダム文字を末尾に付ける（例：田中-k8m2）</span>
                    </label>
                  </div>
                </div>
                <div class="prompt-frame" style="margin-bottom: var(--space-sm);">
                  <div class="prompt-bar">
                    <span class="prompt-caption" id="issuedLinksCaption">発行された人別の専用リンク</span>
                  </div>
                  <pre class="prompt-pre" id="issuedLinksOutput" tabindex="0">上の欄に相手の名前や番号を入力すると、ここに人別の専用リンクが表示されます。</pre>
                </div>
                <div class="action-row">
                  <button type="button" class="btn-primary btn-compact" id="copyIssuedUrlsBtn">専用リンクをコピー</button>
                  <button type="button" class="btn-outline btn-compact" id="copyIssuedMessageBtn">初回案内メッセージごとコピー</button>
                  <a class="btn-outline btn-compact" id="openIssuedPreviewLink" href="#" target="_blank" rel="noopener" hidden>先頭のリンクを別タブで確認 ↗</a>
                </div>
              </div>
            </details>

            <details class="disclosure-box" id="adminDisclosure">
              <summary class="disclosure-summary" id="feeds">管理者・開発者メニュー（チーム配布用リンクの作成 ／ 裏側のデータ一覧）</summary>
              <div class="disclosure-body">
                <p class="faq-answer" style="margin-bottom: var(--space-sm);">
                  <strong>チームメンバーにコピペすらさせたくない場合（初回1回だけ）</strong>：下の「チーム配布用の作成文をコピー」を押して Meta Muse に貼り付け、作られた専用ページの右上メニュー「共有」からリンクを発行して配ってください。また、このページのアドレス末尾に <code class="mono">?space=発行したリンク</code> を付けて配ると、専用ページボタンが表示されます。
                </p>
                <div class="action-row" style="margin-bottom: var(--space-md);">
                  <button type="button" class="btn-outline" id="copySpaceSetupBtn">チーム配布用の作成文をコピー</button>
                </div>

                <div class="prompt-frame" style="margin-bottom: var(--space-md);">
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
      </div>
    </main>

    <footer class="foot-colophon">
      <p class="foot-meta">TikTok Shop 動画スタジオ · データ更新：${String(liveDb.synced_at || '').replace(/\s*JST\s*$/i, '')} · 直近30日の好調動画：${liveDb.stats.active_30d_winners.toLocaleString()}本</p>
      <div class="foot-links">
        <a href="#step1" data-foot-mode="quick">指示文作成</a>
        <a href="#finisher" data-foot-mode="finisher">動画仕上げ器</a>
        <a href="#catalog" data-foot-mode="reference">お手本動画</a>
      </div>
    </footer>
  </div>

  <!-- Mobile Sticky Action Dock (< 60rem in quick mode) -->
  <div class="mobile-action-dock" id="mobileActionDock" role="region" aria-label="モバイル実行バー">
    <p class="mobile-dock-summary" id="mobileDockSummary">本音・乗り換え物語 · 自動セット</p>
    <div class="mobile-dock-actions">
      <button type="button" class="btn-primary" id="mobileCopyPromptBtn">指示文をコピー</button>
      <a class="btn-outline" id="mobileOpenMuseLink" href="https://www.meta.ai/" target="_blank" rel="noopener">Meta Muse ↗</a>
    </div>
  </div>

  <div class="toast" id="toastEl" role="status" aria-live="polite"></div>

  <script id="osPayload" type="application/json">${safePayloadJson}</script>
  <script>
    (function () {
      const DATA = JSON.parse(document.getElementById('osPayload').textContent);
      const LIVE_SITE_BASE = (() => {
        try {
          if (
            window.location &&
            /^https?:$/i.test(String(window.location.protocol || '')) &&
            window.location.origin &&
            window.location.origin !== 'null' &&
            window.location.hostname !== 'example.test'
          ) {
            const p = String(window.location.pathname || '/').replace(/\\/(?:index\\.html)?$/, '');
            return (window.location.origin + p).replace(/\\/+$/, '');
          }
        } catch (_e) {}
        return DATA.baseUrl;
      })();
      const BASE = LIVE_SITE_BASE || DATA.baseUrl;

      function sanitizeUserProfileKey(raw) {
        return String(raw || '')
          .trim()
          .replace(/[\\u0000-\\u001f\\u007f<>'"\\\\\\/?&#]+/g, '')
          .replace(/\\s+/g, '-')
          .slice(0, 40);
      }

      const ACTIVE_USER_PROFILE = (() => {
        try {
          const sp = new URLSearchParams((window.location && window.location.search) || '');
          const raw = sp.get('user') || sp.get('u') || sp.get('member') || '';
          return sanitizeUserProfileKey(raw);
        } catch (_e) {
          return '';
        }
      })();

      const WORKSPACE_STORAGE_KEY = ACTIVE_USER_PROFILE
        ? ('tts_studio_user_workspace_v1::' + encodeURIComponent(ACTIVE_USER_PROFILE))
        : 'tts_studio_user_workspace_v1';
      let oauthAccessToken = '';
      let editingCaseKey = null;
      let myCaseSearchQuery = '';

      function createEmptyWorkspace() {
        return {
          schema: 'tiktok_shop_ai_os.user_workspace.v1',
          version: '20.0.0',
          profile_name: ACTIVE_USER_PROFILE,
          synced_at: '',
          drive_connection: {
            mode: 'none',
            gas_webapp_url: '',
            gas_sync_key: '',
            google_client_id: String(DATA.googleClientId || ''),
            root_folder_id: '',
            root_folder_name: (DATA.starterManifest && DATA.starterManifest.drive_root_default_name) || 'TikTok Shop Studio（マイ素材ドライブ）',
            root_folder_url: '',
            starter_assets_count: (DATA.starterManifest && DATA.starterManifest.asset_count) || 23
          },
          cases: []
        };
      }

      function splitGasUrlAndKey(rawUrl, explicitKey) {
        const cleaned = String(rawUrl || '').trim();
        let baseUrl = cleaned;
        let key = String(explicitKey || '').trim();
        if (cleaned) {
          try {
            const u = new URL(cleaned);
            const qKey = u.searchParams.get('key');
            if (qKey && !key) key = String(qKey).trim();
            u.searchParams.delete('key');
            u.searchParams.delete('action');
            baseUrl = u.origin + u.pathname + (u.search ? u.search : '');
          } catch (_e) {}
        }
        return { baseUrl, key };
      }

      function stripSecretsFromWorkspace(ws) {
        const clone = JSON.parse(JSON.stringify(ws || createEmptyWorkspace()));
        if (clone.drive_connection && typeof clone.drive_connection === 'object') {
          if (clone.drive_connection.gas_webapp_url) {
            clone.drive_connection.gas_webapp_url = splitGasUrlAndKey(clone.drive_connection.gas_webapp_url, '').baseUrl;
          }
          clone.drive_connection.gas_sync_key = '';
        }
        return clone;
      }

      function hasCaseRemoteDriveAssets(caseItem) {
        if (!caseItem || typeof caseItem !== 'object') return false;
        const anchor = caseItem.primary_anchor_asset || {};
        if (typeof anchor.download_url === 'string' && /^https:\\/\\//i.test(anchor.download_url.trim())) return true;
        const allMedia = (Array.isArray(caseItem.images) ? caseItem.images : []).concat(Array.isArray(caseItem.videos) ? caseItem.videos : []);
        return allMedia.some((m) => m && typeof m.download_url === 'string' && /^https:\\/\\//i.test(m.download_url.trim()));
      }

      function normalizeUserCase(raw) {
        if (!raw || typeof raw !== 'object') return null;
        const displayName = String(raw.display_name || raw.short_label || raw.folder_name || '').trim();
        if (!displayName) return null;
        const shortLabel = String(raw.short_label || displayName).trim();
        const rawKey = String(raw.product_key || raw.case_id || '').trim();
        const slugAscii = displayName.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
        const productKey = rawKey || (slugAscii.length >= 2 ? slugAscii.slice(0, 32) : ('case_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 6)));
        const category = String(raw.category || 'その他').trim() || 'その他';
        const beforeAfter = Boolean(raw.before_after_eligible);
        const images = Array.isArray(raw.images) ? raw.images.filter((x) => x && typeof x === 'object') : [];
        const videos = Array.isArray(raw.videos) ? raw.videos.filter((x) => x && typeof x === 'object') : [];
        const confirmedFacts = Array.isArray(raw.confirmed_facts)
          ? raw.confirmed_facts.map((x) => String(x || '').trim()).filter(Boolean)
          : [];
        const ngWords = Array.isArray(raw.ng_words)
          ? raw.ng_words.map((x) => String(x || '').trim()).filter(Boolean)
          : [];
        const ngSummary = String(
          raw.ng_summary ||
          (ngWords.length ? '避けたい表現：' + ngWords.join('・') : '未確認の価格・割引率・効能断定を避け、実物素材と確認済み事実のみで見せる。')
        );
        const primaryAnchor = raw.primary_anchor_asset || images[0] || videos[0] || null;
        return {
          product_key: productKey,
          case_id: String(raw.case_id || productKey),
          folder_name: String(raw.folder_name || shortLabel),
          display_name: displayName,
          short_label: shortLabel,
          category: category,
          before_after_eligible: beforeAfter,
          confirmed_facts: confirmedFacts,
          ng_words: ngWords,
          ng_summary: ngSummary,
          required_legal_note: String(raw.required_legal_note || ''),
          folder_id: String(raw.folder_id || ''),
          folder_url: String(raw.folder_url || ''),
          raw_drive_urls: String(raw.raw_drive_urls || ''),
          color_note: String(raw.color_note || 'マイ素材ドライブ直結素材（参考動画フォルダがある場合は流用禁止）'),
          image_count: Number.isFinite(Number(raw.image_count)) ? Number(raw.image_count) : images.length,
          first_party_video_count: Number.isFinite(Number(raw.first_party_video_count)) ? Number(raw.first_party_video_count) : videos.length,
          red_video_count: Number.isFinite(Number(raw.red_video_count)) ? Number(raw.red_video_count) : 0,
          total_usable_count: images.length + videos.length,
          primary_anchor_asset: primaryAnchor,
          images: images,
          videos: videos
        };
      }

      function loadUserWorkspace() {
        const baseWs = createEmptyWorkspace();
        try {
          if (typeof localStorage !== 'undefined' && localStorage) {
            const rawStr = localStorage.getItem(WORKSPACE_STORAGE_KEY);
            if (rawStr) {
              const parsed = JSON.parse(rawStr);
              if (parsed && typeof parsed === 'object') {
                baseWs.synced_at = String(parsed.synced_at || '');
                if (parsed.drive_connection && typeof parsed.drive_connection === 'object') {
                  baseWs.drive_connection = Object.assign({}, baseWs.drive_connection, parsed.drive_connection);
                  if (!baseWs.drive_connection.google_client_id && DATA.googleClientId) {
                    baseWs.drive_connection.google_client_id = String(DATA.googleClientId);
                  }
                }
                if (Array.isArray(parsed.cases)) {
                  baseWs.cases = parsed.cases.map(normalizeUserCase).filter(Boolean);
                }
              }
            }
          }
        } catch (_e) {}
        return baseWs;
      }

      let userWorkspace = loadUserWorkspace();

      function saveUserWorkspace() {
        userWorkspace.synced_at = new Date().toISOString();
        try {
          if (typeof localStorage !== 'undefined' && localStorage) {
            localStorage.setItem(WORKSPACE_STORAGE_KEY, JSON.stringify(userWorkspace));
          }
        } catch (_e) {}
        rebuildDriveFileIndex();
      }

      function getAllUserCases() {
        const seeded = (DATA.driveAssets && Array.isArray(DATA.driveAssets.usable_products))
          ? DATA.driveAssets.usable_products.map(normalizeUserCase).filter(Boolean)
          : [];
        const byKey = new Map();
        seeded.forEach((c) => byKey.set(c.product_key, c));
        (userWorkspace.cases || []).forEach((c) => {
          const nc = normalizeUserCase(c);
          if (nc) byKey.set(nc.product_key, nc);
        });
        return Array.from(byKey.values());
      }

      function parseDriveUrlsInput(rawText) {
        const lines = String(rawText || '').split(/[\\r\\n,、]+/).map((s) => s.trim()).filter(Boolean);
        let folderId = '';
        let folderUrl = '';
        const images = [];
        const videos = [];
        const seenIds = new Set();
        lines.forEach((line, idx) => {
          const folderM = line.match(/\\/folders\\/([A-Za-z0-9_-]{8,})/);
          if (folderM) {
            folderId = folderM[1];
            folderUrl = 'https://drive.google.com/drive/folders/' + folderId;
            return;
          }
          const fileM = line.match(/\\/file\\/d\\/([A-Za-z0-9_-]{8,})/) || line.match(/\\/d\\/([A-Za-z0-9_-]{8,})/) || line.match(/[?&]id=([A-Za-z0-9_-]{8,})/);
          if (fileM) {
            const fid = fileM[1];
            if (seenIds.has(fid)) return;
            seenIds.add(fid);
            const isVid = /\\.(mp4|mov|m4v|webm)(?:[?#]|$)/i.test(line) || /video|clip|実写/i.test(line);
            const entry = {
              name: isVid ? ('drive_clip_' + (videos.length + 1) + '.mp4') : ('drive_anchor_' + (images.length + 1) + '.jpg'),
              id: fid,
              kind: isVid ? 'video' : 'image',
              source_group: 'マイドライブURL登録',
              download_url: 'https://drive.google.com/uc?export=download&id=' + fid
            };
            if (isVid) videos.push(entry);
            else images.push(entry);
          }
        });
        return { folderId, folderUrl, images, videos };
      }

      let activeMode = 'quick';
      let selectedDriveProduct = null;
      let selectedVesselPrompt = '';
      let selectedRefVideo = null;

      // v18.1 strict format-first 3-axis selector state
      const SELECTOR_CAT = DATA.selectorCatalog || { cases: [], formats: [], reference_videos: [] };
      const FORMAT_DISPLAY_ORDER = ['T1', 'T2', 'T3', 'T4-A', 'T4-B', 'AUTO'];
      let selectedFormatCode = 'T2';
      let userPinnedFormat = false;
      let climaxFirstOverride = null; // null = follow format default; boolean = manual user choice
      let refTabMode = 'list'; // 'list' | 'custom'
      let selectedRefMode = 'auto'; // 'auto' | 'none' | 'video' | 'custom'
      let selectedCatalogRef = null;
      let step1RefVisibleLimit = 8;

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
        T4_SILENT_DEMO: 'T4 無発話・物理デモ連続＆無言矢印ホールド'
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

        const earlyCliff = cliffSec !== null && cliffSec > 0 && cliffSec < 3.0;
        const weakHook = views < 1000 || (ret2s !== null && ret2s < 35) || (earlyCliff && orders === 0);
        if (!weakHook && orders >= 1 && channelVal !== 'ad_ng') {
          return {
            code: 'WINNER_SCALE_3',
            title: '売れる構成が確定（再生1,000回以上＋注文発生）',
            action: '中盤からラストはそのまま残し、同じ本編につながる「別パターンの冒頭2秒（3案）」だけを追加作成します。'
          };
        }
        if (weakHook) {
          return {
            code: 'HOOK_SWAP_3',
            title: earlyCliff
              ? ('冒頭（' + cliffSec.toFixed(1) + '秒付近・0〜2秒台）で離脱崖が発生している')
              : '最初の2秒でスクロールされている（本編の実演まで届いていない）',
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
        return {
          code: 'CLOSING_SWAP',
          title: '最後まで見られているが商品リンクがあまり押されていない',
          action: '当たっている冒頭〜中盤は固定し、ラスト3秒だけを「悩みの呼び戻し（〜をなくしたいなら）→左下の公式リンクからカートに追加してみて＋左下矢印」へ差し替えます。'
        };
      }

      function buildSpaceSetupText() {
        const masterUrl = BASE + '/llms.txt';
        const driveUrl = BASE + '/data/drive_assets_live.v1.json';
        return (
          masterUrl + ' と ' + driveUrl + ' を読み込み、初心者でもプロンプトを1文字も書かずに使える専用アプリ（Space）『TikTok Shop かんたん勝ち動画メーカー』を作成してください。' +
          '画面には専門用語や英語プロンプトを出さず、次のシンプルなかんたん画面にしてください。\\n' +
          '①【マイ案件ドライブ連携】利用者自身が自動構築したマイGoogleドライブ（TikTok Shop Studio（マイ素材ドライブ））の直DLリンク（uc?export=download&id=<FILE_ID>）または案件メモが渡されたら、基準画像・自社撮影素材と案件NG規則を自動取得して制作を開始する（実写動画がある案件は商品接写・使用実演を実写最優先で使いつつ台本で足りない1〜3カットだけを Muse Image 2 / Video 2［R15連続性ロック］で差分補完して clip_sources＋clip_trims でハイブリッド結合、実写動画0本案件は基準写真から全カット自動生成。※参考動画フォルダは映像流用厳禁）。\\n' +
          '②【新しい商品の1行入力箱】ドライブ未登録商品は「商品名 または Amazon/楽天/TikTok ShopのURL」を1行入れる（＋手元に写真があれば1枚貼る）だけで、出演方式や音声モード等の難しい質問は一切せず、生口コミ20件の3軸抽出 → 福島式4段階エンジン（予定調和70点レビュー禁止・衝撃/目新しさ/飽きないカード転換/買う言い訳の4大セールスライティング要件・実写視覚変化商品では曲ドロップ×1絵文字前後比較のT4-Bも選択・テロップ完全水平0°ロック）→ 独立変数が違う台本3案 → 推奨1案の公式Muse Image 2（引用符禁止・KF1持ち物一致）＆ Muse Video 2（1行目役割宣言＋Yui/Kenまたは手元固定・2本目 Continue seamlessly from the previous video.）直接生成 → 完成動画仕上げJSON（Secure VM内なら ' + BASE + '/scripts/muse_vm_finisher.py で控えめBGMベッド＋節目SE＋水平テロップ＋真っ直ぐ赤下矢印入りの完成MP4書き出し）まで全自動で実行する。\\n' +
          '③【48時間後のスクショ2枚改善箱】投稿48時間後の「維持率グラフ」と「Shop売上」のスクショ2枚を貼るだけで、いいね率0.5%基準に惑わされず差し替えるべき1箇所だけを再生成する。'
        );
      }

      function matchDriveProductByInput(rawVal) {
        const raw = String(rawVal || '').trim();
        if (!raw) return null;
        const list = getAllUserCases();
        if (!list.length) return null;
        if (/^https?:\\/\\//i.test(raw)) {
          const cleanUrl = raw.split('?')[0].replace(/\\/+$/, '').toLowerCase();
          return list.find((p) => {
            const fUrl = String(p.folder_url || '').split('?')[0].replace(/\\/+$/, '').toLowerCase();
            return Boolean(fUrl && cleanUrl === fUrl);
          }) || null;
        }
        const norm = (s) => String(s || '').toLowerCase().replace(/[\\s　・\\-_:：\\/／（）()]+/g, '');
        const qLow = raw.toLowerCase();
        const qNorm = norm(raw);
        if (!qNorm) return null;
        for (const p of list) {
          const exactKeys = [p.short_label, p.display_name, p.folder_name, p.product_key, p.case_id].filter(Boolean);
          if (exactKeys.some((k) => qLow === String(k).toLowerCase() || qNorm === norm(k))) {
            return p;
          }
        }
        if (raw.length < 3) return null;
        for (const p of list) {
          const tokens = [p.short_label, p.display_name, p.folder_name].filter(Boolean);
          for (const tok of tokens) {
            const tLow = String(tok || '').toLowerCase();
            if (!tLow || tLow.length < 3) continue;
            if (/^[a-z0-9]+$/.test(tLow)) {
              const escaped = tLow.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
              const re = new RegExp('(?:^|[^a-z0-9])' + escaped + '(?:$|[^a-z0-9])', 'i');
              if (re.test(qLow)) return p;
            } else if (qLow.includes(tLow) || qNorm.includes(norm(tLow))) {
              return p;
            }
          }
        }
        return null;
      }

      function getCatalogCase(driveProd) {
        if (!driveProd) return null;
        const fromCat = (SELECTOR_CAT.cases || []).find((c) => c.product_key === driveProd.product_key || c.case_id === driveProd.case_id);
        if (fromCat) return fromCat;
        const baEligible = Boolean(driveProd.before_after_eligible);
        const images = Array.isArray(driveProd.images) ? driveProd.images : [];
        const videos = Array.isArray(driveProd.videos) ? driveProd.videos : [];
        const clips = videos.map((v, idx) => ({
          name: String(v.name || ('clip_' + (idx + 1) + '.mp4')),
          id: String(v.id || ''),
          download_url: String(v.download_url || ''),
          source_group: String(v.source_group || 'マイドライブ実写'),
          shot_label: String(v.shot_label || ('登録実写クリップ（' + (v.name || (idx + 1)) + '）'))
        }));
        const facts = (Array.isArray(driveProd.confirmed_facts) && driveProd.confirmed_facts.length)
          ? driveProd.confirmed_facts
          : ['対象商品：' + driveProd.display_name + '（マイ案件登録済み）'];
        const bannedTerms = Array.from(new Set(
          ['ランキング1位', '最安値', '絶対に治る'].concat(Array.isArray(driveProd.ng_words) ? driveProd.ng_words : [])
        ));
        return {
          product_key: driveProd.product_key,
          case_id: driveProd.case_id || driveProd.product_key,
          short_label: driveProd.short_label || driveProd.display_name,
          display_name: driveProd.display_name,
          category: driveProd.category || 'その他',
          before_after_eligible: baEligible,
          recommended_formats: baEligible ? ['T4-B', 'T2', 'T1', 'T3'] : ['T2', 'T3', 'T1', 'T4-A'],
          container_and_texture: 'マイ案件の基準写真・実写素材（@Image1）の実物形状・印字・カラーに完全固定（容器改変・ラベル省略厳禁）。',
          confirmed_facts_lines: facts,
          n1_pain_and_doubt: {
            sample_basis: 'ユーザー登録案件メタデータ＋公開生口コミ20件の3軸抽出',
            prior_method_frustrations: [],
            biggest_pre_purchase_doubts: [],
            honest_usage_conditions: []
          },
          raw_voice_quotes: [],
          ng_rules: {
            banned_terms: bannedTerms,
            caution_note: driveProd.ng_summary || '未確認の価格・割引率・効能断定は禁止。',
            ng_summary: driveProd.ng_summary || '未確認の価格・割引率・効能断定は禁止。'
          },
          required_legal_note: String(driveProd.required_legal_note || ''),
          tts_pronunciations: {},
          clip_rules: [
            '実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）：実写クリップに特徴的な手元・ネイル・照明がある場合、AI補完カットに別人の素爪や異なる肌質の手を長く映すのは厳禁。frame_sheet.py --extract-ref で抜いた実写手元フレームを @Image2 に固定してネイル・肌色・照明を一致させるか、手や爪を映さない『生活小物／引きカット』等で 1カット・1.2〜1.5秒以内 に留めてすぐ実写へ戻すこと（AI補完カットの2ビート連続・2.0秒超え禁止）。'
          ],
          drive_assets_summary: {
            folder_url: driveProd.folder_url || '',
            primary_anchor_asset: driveProd.primary_anchor_asset || images[0] || videos[0] || {},
            color_note: driveProd.color_note || 'マイ素材ドライブ直結素材（参考動画フォルダがある場合は流用禁止）',
            image_count: images.length,
            first_party_video_count: videos.length,
            total_usable_count: images.length + videos.length,
            images: images,
            clips: clips,
            reference_folder: null
          }
        };
      }

      function getCatalogFormat(code) {
        const list = SELECTOR_CAT.formats || [];
        return list.find((f) => f.code === code) || list[0] || {
          code: 'AUTO',
          ui_code: 'おまかせ3案',
          default_climax_first: true,
          requires_before_after_eligible: false,
          v17_prompt_rules: []
        };
      }

      function resolveEffectiveFormat(caseObj, rawCode) {
        const fmt = getCatalogFormat(rawCode);
        if (fmt.code === 'T4-B' && caseObj && caseObj.before_after_eligible === false) {
          return {
            requestedCode: 'T4-B',
            effectiveCode: 'T4-A',
            fallbackTriggered: true,
            formatObj: getCatalogFormat('T4-A')
          };
        }
        return {
          requestedCode: fmt.code,
          effectiveCode: fmt.code,
          fallbackTriggered: false,
          formatObj: fmt
        };
      }

      function isClimaxFirstActive(effectiveCode) {
        if (effectiveCode === 'T4-B') return false;
        if (climaxFirstOverride !== null) return climaxFirstOverride;
        const fmt = getCatalogFormat(effectiveCode);
        return Boolean(fmt.default_climax_first);
      }

      function daysSincePosted(postedAt) {
        const s = String(postedAt || '').slice(0, 10);
        if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return 999;
        const syncDay = String(DATA.syncedAt || '').slice(0, 10);
        const refMs = /^\d{4}-\d{2}-\d{2}$/.test(syncDay) ? Date.parse(syncDay + 'T00:00:00Z') : Date.now();
        const postMs = Date.parse(s + 'T00:00:00Z');
        if (!Number.isFinite(refMs) || !Number.isFinite(postMs)) return 999;
        return Math.max(0, Math.round((refMs - postMs) / 86400000));
      }

      function formatPostedDateJa(postedAt) {
        const s = String(postedAt || '').slice(0, 10);
        return /^\d{4}-\d{2}-\d{2}$/.test(s) ? s.replace(/-/g, '/') : '';
      }

      function scoreReferenceForSelection(ref, caseObj, effectiveFormatCode, climaxOn) {
        let score = 0;
        if (ref.is_canonical) score += 20;
        const ageDays = daysSincePosted(ref.posted_at);
        if (ageDays <= 14) score += 6;
        else if (ageDays <= 30) score += 3;
        const refTagList = (ref.category_tags || []).map((t) => String(t || '').trim().toLowerCase()).filter(Boolean);
        const isUniversal = refTagList.some((t) => t.includes('全ジャンル万能'));
        if (caseObj && Array.isArray(ref.recommended_case_keys)) {
          const idx = ref.recommended_case_keys.indexOf(caseObj.product_key);
          if (idx === 0) {
            score += 45;
            if (ref.recommended_case_keys.length <= 2) score += 12;
          } else if (idx > 0) {
            score += 25;
          }
        }
        if (caseObj && caseObj.category && caseObj.category !== 'その他') {
          const catLow = String(caseObj.category).trim().toLowerCase();
          const exactCatMatch = refTagList.some((t) => t === catLow);
          let subMatch = false;
          if (!exactCatMatch && !['ガジェット・家電', 'キッチン・日用品', '食品・ドリンク', 'アパレル・雑貨'].includes(catLow)) {
            const catTokens = catLow.split(/[・\\/\\s]+/).filter((t) => t.length >= 3);
            subMatch = refTagList.some((t) => catTokens.some((tok) => t.includes(tok)));
          }
          if (exactCatMatch) {
            score += 42;
          } else if (subMatch) {
            score += 24;
          } else if (isUniversal) {
            score += 28;
          }
        } else if (isUniversal) {
          score += 22;
        }
        const targetFmt = effectiveFormatCode === 'AUTO'
          ? (caseObj && caseObj.recommended_formats && caseObj.recommended_formats[0]) || 'T2'
          : effectiveFormatCode;
        if (ref.format_code === targetFmt) score += 50;
        if (climaxOn && (ref.id === 'kotorin' || ref.id === '52retzsv8yp')) score += 8;
        score += Math.min(10, Math.log10(Math.max(10, Number(ref.views || 10))));
        return score;
      }

      function mapLegacyVesselToFormat(vesselId) {
        const vMap = { T1_PAYOFF_VLOG: 'T1', T2_STOP_SWITCH: 'T2', T3_CHOOSE_VERIFY: 'T3', T4_SILENT_DEMO: 'T4-A' };
        return vMap[vesselId] || 'AUTO';
      }

      function ensureRefMatchesFormat(caseObj) {
        const fmtRes = resolveEffectiveFormat(caseObj, selectedFormatCode);
        if (fmtRes.effectiveCode === 'AUTO') {
          if (selectedRefMode === 'video' || selectedRefVideo) {
            selectedCatalogRef = null;
            selectedRefVideo = null;
            selectedRefMode = 'auto';
          }
          return;
        }
        if (selectedCatalogRef && selectedCatalogRef.format_code !== fmtRes.effectiveCode) {
          selectedCatalogRef = null;
          if (selectedRefMode === 'video') {
            selectedRefMode = 'auto';
          }
        }
        if (selectedRefVideo) {
          const matched = (SELECTOR_CAT.reference_videos || []).find(
            (r) => String(r.video_id) === String(selectedRefVideo.id) || r.url === selectedRefVideo.url
          );
          const mappedFmt = matched ? matched.format_code : mapLegacyVesselToFormat(selectedRefVideo.vessel_id);
          if (mappedFmt !== fmtRes.effectiveCode) {
            selectedRefVideo = null;
          }
        }
      }

      function getRankedReferences(caseObj, effectiveFormatCode, climaxOn, queryText) {
        if (effectiveFormatCode === 'AUTO') {
          return [];
        }
        const q = String(queryText || '').trim().toLowerCase();
        const formatScoped = (SELECTOR_CAT.reference_videos || []).filter((r) => r.format_code === effectiveFormatCode);
        const filtered = q
          ? formatScoped.filter((r) => {
              const hay = [
                r.handle,
                r.id,
                r.format_code,
                r.ui_hook_headline,
                r.ui_flow_summary,
                (r.category_tags || []).join(' '),
                (r.recommended_case_keys || []).join(' ')
              ].join(' ').toLowerCase();
              return hay.includes(q);
            })
          : formatScoped.slice();
        filtered.sort((a, b) => scoreReferenceForSelection(b, caseObj, effectiveFormatCode, climaxOn) - scoreReferenceForSelection(a, caseObj, effectiveFormatCode, climaxOn));
        return filtered;
      }

      function pickAutoReference(caseObj, effectiveFormatCode, climaxOn) {
        if (effectiveFormatCode === 'AUTO') return null;
        const ranked = getRankedReferences(caseObj, effectiveFormatCode, climaxOn, '');
        return ranked[0] || null;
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
        const productMemo = (document.getElementById('inpProductMemo') && document.getElementById('inpProductMemo').value.trim()) || '';
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        const caseObj = getCatalogCase(activeDrive);
        const prod = caseObj ? caseObj.display_name : (activeDrive ? activeDrive.display_name : (typedProd || '【売りたい商品名またはURL】'));
        const offerRaw = document.getElementById('inpOffer').value.trim();
        const audioMode = document.getElementById('selAudio').value;
        const personaMode = document.getElementById('selPersona').value;

        const fmtResolution = resolveEffectiveFormat(caseObj, selectedFormatCode);
        const effectiveCode = fmtResolution.effectiveCode;
        const fmtObj = fmtResolution.formatObj;
        const climaxOn = isClimaxFirstActive(effectiveCode);

        const customRefUrl = (document.getElementById('inpCustomRefUrl') && document.getElementById('inpCustomRefUrl').value.trim()) || '';
        const customRefMemo = (document.getElementById('inpCustomRefMemo') && document.getElementById('inpCustomRefMemo').value.trim()) || '';

        let effectiveRefMode = selectedRefMode;
        if (effectiveRefMode === 'custom' && !customRefUrl && !customRefMemo) {
          effectiveRefMode = 'auto';
        }
        let resolvedRef = null;
        if (effectiveRefMode === 'video' && selectedCatalogRef) {
          resolvedRef = selectedCatalogRef;
        } else if (effectiveRefMode === 'auto') {
          resolvedRef = pickAutoReference(caseObj, effectiveCode, climaxOn);
        }
        if (caseObj && caseObj.before_after_eligible === false && resolvedRef && resolvedRef.format_code === 'T4-B') {
          resolvedRef = effectiveCode === 'AUTO' ? null : pickAutoReference(caseObj, effectiveCode, climaxOn);
          effectiveRefMode = 'auto';
        }

        const lines = [];

        // === BLOCK 0: Mission & External Brain ===
        lines.push('【ミッション＆参照外部脳】');
        lines.push(masterUrl + ' を最後まで読み込み、追加の質問や確認を一切挟まずに「' + prod + '」の TikTok Shop 動画制作を最後まで一気通貫で実行してください。');
        if (effectiveCode === 'AUTO') {
          lines.push('・出力フォーカス：おまかせ3案比較モード（独立変数を変えた異なる3つの型で台本3案を比較提示し、そのうち最強の推奨1案を公式Muse 2生成＋仕上げJSON［layout_version: 17］まで完遂せよ）。');
        } else {
          lines.push('・単一型集中ロック：余計な別案でトークンを分散させず、指定した型【' + fmtObj.ui_code + '】の1本に全火力を集中して、最高精度の秒割り台本・Muse 2生成・仕上げJSON（layout_version: 17）を出力せよ。');
        }
        if (fmtResolution.fallbackTriggered) {
          lines.push('・【安全自動フォールバック発動】：対象案件（' + prod + '）は薬機法・商品特性上『使用前後の比較（T4-B）』不可のため、T4-Bは禁止とし安全な【T4-A 声なし・手元の実演】（または話し言葉レビュー T2/T3）へ自動切替して制作せよ。');
        }
        lines.push('');

        // === BLOCK 1: Target Case Confirmed Dossier & Real Footage Pack ===
        lines.push('【1. 対象案件の確定ドシエ＆実写素材パック（捏造・他案件混入禁止）】');
        if (caseObj) {
          const driveSum = caseObj.drive_assets_summary || {};
          const anchor = driveSum.primary_anchor_asset || {};
          lines.push('・案件名：' + caseObj.display_name + '（カテゴリ：' + caseObj.category + '）');
          lines.push('・容器・中身の物理仕様：' + caseObj.container_and_texture);
          if ((caseObj.confirmed_facts_lines || []).length) {
            lines.push('・確定事実・公式実績（これ以外の数字・割引・ランキング創作厳禁）：');
            caseObj.confirmed_facts_lines.forEach((f) => lines.push('  - ' + f));
          }
          if (offerRaw) {
            lines.push('・ユーザー追加の確認済み価格／特典：' + offerRaw);
          }
          if (productMemo) {
            lines.push('・追加メモ（入れたい特徴・切り口）：' + productMemo);
          }
          const n1 = caseObj.n1_pain_and_doubt || {};
          if ((n1.prior_method_frustrations || []).length) {
            lines.push('・前の手段への不満（比較相手・無自覚な損）：');
            n1.prior_method_frustrations.forEach((x) => lines.push('  - ' + x));
          }
          if ((n1.biggest_pre_purchase_doubts || []).length) {
            lines.push('・買う直前の最大の疑い（購入の壁）：');
            n1.biggest_pre_purchase_doubts.forEach((x) => lines.push('  - ' + x));
          }
          if ((n1.honest_usage_conditions || []).length) {
            lines.push('・★1〜2に基づく正直な弱点＆使いこなし条件：');
            n1.honest_usage_conditions.forEach((x) => lines.push('  - ' + x));
          }
          if ((caseObj.raw_voice_quotes || []).length) {
            lines.push('・実在口コミ抜粋（原文の温度感を活かす）：');
            caseObj.raw_voice_quotes.forEach((q) => lines.push('  - ' + q));
          }
          const ng = caseObj.ng_rules || {};
          if ((ng.banned_terms || []).length) {
            lines.push('・絶対NG語（台詞・テロップ・キャプション全禁止）：' + ng.banned_terms.join(' / '));
          }
          if (ng.caution_note) {
            lines.push('・案件・法務境界：' + ng.caution_note);
          }
          if (caseObj.required_legal_note) {
            lines.push('・必須の常時表示 legal_note（画面左上安全圏へ改行そのまま表示）：\\n' + caseObj.required_legal_note);
          }
          if (caseObj.tts_pronunciations && Object.keys(caseObj.tts_pronunciations).length) {
            const ttsPairs = Object.entries(caseObj.tts_pronunciations).map(([k, v]) => k + '→' + v).join('、');
            lines.push('・読み上げ辞書（tts_pronunciations）：' + ttsPairs);
          }
          const folderUrl = String(driveSum.folder_url || '').trim();
          const anchorUrl = String(anchor.download_url || '').trim();
          const clips = driveSum.clips || [];
          const hasRemoteClip = clips.some((cl) => /^https:\\/\\//i.test(String((cl && cl.download_url) || '').trim()));
          const hasRemoteAssets = /^https:\\/\\//i.test(anchorUrl) || hasRemoteClip || /^https:\\/\\//i.test(folderUrl);
          if (hasRemoteAssets) {
            lines.push('・マイGoogle Drive素材連携（' + driveJsonUrl + (folderUrl ? (' ／ フォルダ：' + folderUrl) : '') + '）：');
            if (/^https:\\/\\//i.test(anchorUrl)) {
              lines.push('  - 基準アンカー @Image1（' + (anchor.name || 'anchor') + '）：' + anchorUrl);
            }
          } else {
            lines.push('・ローカル同期素材パック（直DLリンク未発行のため Meta Muse チャットへ写真・実写動画を直接添付して使用）：');
            if (anchor.name) {
              const relHint = anchor.rel_path ? ('（' + anchor.rel_path + '）') : '';
              lines.push('  - 基準アンカー @Image1：' + anchor.name + relHint + ' ※チャットへ直接添付');
            }
          }
          if (driveSum.color_note) {
            lines.push('  - 色空間・素材注意：' + driveSum.color_note);
          }
          if (clips.length > 0) {
            lines.push('  - 利用可能な自社実写動画クリップ（計' + clips.length + '本・実写最優先／不足1〜3カットのみ Muse 2 R15連続性ロックでハイブリッド補完）：');
            clips.forEach((cl) => {
              const dlUrl = String((cl && cl.download_url) || '').trim();
              if (/^https:\\/\\//i.test(dlUrl)) {
                lines.push('    * [' + cl.name + '] ' + cl.shot_label + ' ｜ 直DL: ' + dlUrl);
              } else {
                const relHint = cl.rel_path ? ('（' + cl.rel_path + '）') : '';
                lines.push('    * [' + cl.name + '] ' + cl.shot_label + relHint + ' ｜ チャットへ直接添付');
              }
            });
            if (!(caseObj.clip_rules || []).some((cr) => String(cr).includes('実写×AIハイブリッド連続性ロック'))) {
              lines.push('  - 実写×AIハイブリッド連続性ロック（ネイル・肌質別人バレ防止）：実写クリップに特徴的な手元・ネイル・照明がある場合、AI補完カットに別人の素爪や異なる肌質の手を長く映すのは厳禁。frame_sheet.py --extract-ref で抜いた実写手元フレームを @Image2 に固定してネイル・肌色・照明を一致させるか、手や爪を映さない『生活小物／鏡前の引きカット』等で 1カット・1.2〜1.5秒以内 に留めてすぐ実写へ戻すこと（AI補完カットの2ビート連続・2.0秒超え禁止）。');
            }
          } else {
            lines.push('  - 素材運用（写真起点フルAI生成）：実写動画が0本のため、基準写真 @Image1 固定で全カットを Muse Image 2 + Muse Video 2 で直接生成せよ。');
          }
          (caseObj.clip_rules || []).forEach((cr) => lines.push('  - クリップ運用規則：' + cr));
          if (driveSum.reference_folder && driveSum.reference_folder.folder_url) {
            lines.push('  - ※流用禁止フォルダ（' + driveSum.reference_folder.folder_name + '：' + driveSum.reference_folder.folder_url + '）：第三者動画のため映像流用厳禁（構造研究のみ）。');
          }
        } else {
          lines.push('・対象商品／URL：' + prod);
          if (productMemo) {
            lines.push('・ユーザー入力の特徴・入れたい口コミメモ：' + productMemo);
          }
          if (offerRaw) {
            lines.push('・確認済みの価格／特典：' + offerRaw);
          } else {
            lines.push('・確認済みの価格／特典：未確認（価格数字・割引率・ランキング・終了日の創作は厳禁）');
          }
          lines.push('・生口コミ3軸抽出指示：通販レビューとSNSから要約前の生口コミ20件（★4〜5＋★1〜2）を調べ、①前の手段での停止場面、②買う直前の最大の疑い、③使った瞬間の身体感覚と行動変化を抽出せよ（5件未満なら創作せず確認）。');
          lines.push('・根拠なき取説注意の禁止：生口コミにない取扱説明書レベルの一般注意（例：『強火の空焚きはコートが傷む』等）や未確認スペックを創作するな。');
          lines.push('・素材運用：添付したスマホ写真1枚を大文字 @Image1 に固定し、短い実写動画も添付された場合は実写最優先＋不足1〜3カットのみ Muse 2［R15連続性ロック］でハイブリッド補完して clip_sources＋clip_trims を出力せよ。');
        }
        lines.push('');

        // === BLOCK 2: Format & v17 Saleswriting Blueprint ===
        lines.push('【2. 指定された動画の型 ＆ v17 セールスライティング設計図】');
        lines.push('・選択フォーマット：' + fmtObj.code + '（' + fmtObj.ui_code + '）');
        lines.push('・目標尺・カット数：' + (fmtObj.target_duration_sec || '15〜21秒') + ' ／ ' + (fmtObj.target_cuts || '12〜15カット'));
        lines.push('・音声・話者モード：' + (fmtObj.audio_mode || '商品適性に合わせる'));
        (fmtObj.v17_prompt_rules || []).forEach((r) => lines.push('・型専用ルール：' + r));

        if (personaMode === 'face_lock') {
          lines.push('・出演指定：同一人物ロック（1行目に @Image1〜@Image4 役割宣言と Yui from @Image2 / Ken from @Image2 を置き全クリップ @Image2＝KF1 固定）');
        } else if (personaMode === 'faceless_pov') {
          lines.push('・出演指定：顔出しなし手元POVロック（全クリップで同一の袖口・手元・生活卓上 @Image2＝KF1 を固定保持）');
        }
        if (audioMode === 'muse_voice') {
          lines.push('・音声上書き指定：モードA（Muse肉声リップシンク口語セリフ＋生活音Foley・BGMなし）');
        } else if (audioMode === 'foley_tiktok_tts') {
          lines.push('・音声上書き指定：モードB（生活音Foleyのみ＋TikTok読み上げ原稿出力）');
        } else if (audioMode === 'silent_t4') {
          lines.push('・音声上書き指定：モードC（ナレーション声ゼロ・BGM＋効果音ラボSE＋中央短文テロップ）');
        }

        if (climaxOn) {
          lines.push('・【0.0秒ピーク先出し＆whip_flash巻き戻し：ON】：0.0〜2.4秒には参考動画の元の0秒セリフ（「もっと早く買えばよかった」等の結論・後悔）を絶対に混ぜず、①ピーク現象の超接写（0.0〜1.2s：糸引き・宙返り・膨張等）＋②その見た目と逆のギャップ結果（1.2〜2.4s：例「え、どういうこと！？」「こんな糸引く濃さなのに、表面サラッサラ！？」と驚きの答えまで2カットで見せ切る）で完結させてから、2.4sで transition:"whip_flash"（sfx:"whip_flash", sfx_offset_sec:-0.11）により前の習慣の無自覚な損へ巻き戻すこと。参考動画の冒頭後悔・結論フレーズは巻き戻し後の中盤転換（6〜8秒付近）へ移せ（異種フック2つの冒頭合体・時制ズレ・空虚な繋ぎカードは厳禁）。');
        } else if (effectiveCode === 'T4-B') {
          lines.push('・【0.0秒ピーク先出し：OFF】：0.0秒から本編の時系列フック（T4-Bの強Before2カット＋😢→4.2s曲ドロップrgb_flash After＋😎）で直進せよ。空虚な繋ぎカード（「何枚も比べたけど」「いいから見てて」等）は厳禁。');
        } else {
          lines.push('・【0.0秒ピーク先出し：OFF】：0.0秒から本編の時系列フックで直進せよ（冒頭巻き戻し whip_flash は不要）。空虚な繋ぎカード（「何枚も比べたけど」「いいから見てて」等）は厳禁。');
        }
        lines.push('・終盤静止＆印字被り防止ルール：同じ実写クリップ（特に商品ボトル正面等）を同画角で2ビート以上（連続2.5秒超）並べることは厳禁。終盤は『使用後のツヤ肌／生活余韻カット → 最終1ビート＋無言余韻（計2.0〜2.6秒）だけ商品ボトル正面カット』と切り替え、ボトル正面に中央字幕を載せる時は zoom / pan_y で商品名ロゴ帯を中央（y=860〜1060）および左下赤矢印帯（x<280, y>1180）から外すこと。');
        if (['AUTO', 'T1', 'T2', 'T3'].includes(effectiveCode)) {
          lines.push('・終盤セールスライティング鉄則（実績連呼禁止＆買う言い訳必須）：公式販売数とレビュー件数を2ビート連続で読み上げるパンフレット宣伝や「〜売れてる理由」の体言止めは厳禁（実績は最大1ビート・1フレーズ以内に絞ること）。リンク誘導の直前ビートには必ず視聴者の痛みを1息で呼び戻す「買う言い訳」（例：「朝のひと手間を減らしたい人は」「前のやり方で妥協したくないなら」）を置いてから「左下の公式リンクからカートに追加してみて」へ繋げよ。');
        }
        lines.push('・v16/v17 低認知負荷テロップ仕様：全字幕 position:"center"（540, 960）固定、Drive丸太字 MPLUSRounded1c-Black.ttf 66px、1行10文字以内・最大2行、句読点なし息継ぎ改行（※ただし【1】で確認済み公式特典等の「1文字も変えない正式表記」に読点「、」が含まれる箇所のみ正式表記の読点を保持）、絵文字ベタ貼り禁止（T4-Bの😢/😎のみ例外）。');
        lines.push('');

        // === BLOCK 3: Anatomized Reference Video DNA ===
        lines.push('【3. 選択された参考動画の1:1秒割り解剖DNA（URLだけでなく実測構造を直接トレース）】');
        if (effectiveRefMode === 'custom' && (customRefUrl || customRefMemo)) {
          if (customRefUrl) lines.push('・参考動画URL（ユーザー指定）：' + customRefUrl);
          if (customRefMemo) lines.push('・真似したい構造・演出メモ：' + customRefMemo);
          lines.push('・転写境界ルール：元動画のカット速度・0〜2秒の引き・感情の反転タイミングだけを構造参考にし、映像流用および固有表現の丸写しは厳禁。必ず【1. 対象案件】の確定事実と生口コミへ完全置換せよ。');
        } else if (effectiveCode === 'AUTO') {
          lines.push('・おまかせ3案モード：選んだ案件の適性に合わせ、各型の王道母型（T1: @asu_kurashi 16秒14カット ／ T2: @urayari492・@sana_bihada 20秒乗り換え ／ T3: @hachimichi59 2人掛け合い ／ T4: 声なし実演または曲切り替え前後比較）から3案それぞれに最適な秒割りを自動適用せよ。');
        } else if (effectiveRefMode === 'none') {
          lines.push('・参考動画指定なし：【2. 指定された動画の型】の秒数レンジ・カット密度・v17設計規則を基準にオリジナルで最適秒割りを組め。');
        } else if (resolvedRef && resolvedRef.prompt_dna) {
          const dna = resolvedRef.prompt_dna;
          lines.push('・参考元（' + (effectiveRefMode === 'auto' ? '案件×型に最適自動マッチ' : 'ユーザー指定') + '）：@' + resolvedRef.handle + '（' + resolvedRef.views_label + ' ／ 元尺' + resolvedRef.duration_sec + '秒 ／ ' + resolvedRef.url + '）');
          lines.push('・実測テンポ仕様：目標総尺 ' + dna.target_duration_sec + '秒 ／ 目標カット数 ' + dna.target_cuts + 'カット ／ 1カット中央値 ' + dna.median_shot_sec + '秒');
          lines.push('・0.0〜2.0秒の実映像＆第一声の仕組み：' + dna.opening_0_to_2s_anatomy);
          if (climaxOn) {
            lines.push('・【0秒先出しON時の冒頭上書き規則（最優先）】：下の秒割りの Cut 1（0.0〜2.0s）だけは冒頭に使わず、【2】の『0.0〜1.2s ピーク現象 → 1.2〜2.4s ギャップ完結 → 2.4s whip_flash巻き戻し』に置換せよ（参考元の冒頭後悔・結論セリフは中盤の乗り換え転換ビートへ移動）。');
          }
          lines.push('・秒割りフェーズ解剖（この秒割りリズムを1:1でトレース）：');
          (dna.second_by_second_phases || []).forEach((ph) => lines.push('  - ' + ph));
          if (dna.watched_observation_excerpt) {
            lines.push('・0.1秒実視聴観察ログ：' + dna.watched_observation_excerpt);
          }
          lines.push('・購買転換の芯：' + dna.why_it_converts);
          lines.push('・転写境界ルール（厳守）：' + dna.strict_transfer_boundary);
        } else if (selectedRefVideo) {
          lines.push('・構造スワイプ対象：@' + selectedRefVideo.handle + '（' + Number(selectedRefVideo.views_per_day || 0).toLocaleString() + '/日｜冒頭「' + String(selectedRefVideo.hook_text || '').slice(0, 64) + '」｜' + selectedRefVideo.url + '）※横転厳禁、1シーン目の役割と感情動線だけを今回の生口コミへ転写');
        }
        lines.push('');

        // === BLOCK 4: Output Format Contract ===
        lines.push('【4. 出力フォーマット（そのまま手順3 #finisher / muse_vm_finisher.py に貼れる完成JSON）】');
        lines.push('・最後に必ず { ... } 形式の完成仕上げJSONを出力すること：');
        lines.push('  - layout_version: 17、font_preset: "rounded_black"、subtitle_anchor_y: 960、subtitle_font_size: 66');
        lines.push('  - clip_sources: 実写クリップ（drive_id＋download_url）および不足AI補完クリップ一覧');
        if (effectiveCode === 'T4-B') {
          lines.push('  - clip_trims: 2.0〜2.5秒刻み（5〜6カット）。4.2秒曲ドロップ転換カットに transition: "rgb_flash" を明記');
        } else if (climaxOn) {
          lines.push('  - clip_trims: 0.9〜1.5秒刻み。0秒先出し巻き戻しカットに transition: "whip_flash", sfx: "whip_flash", sfx_offset_sec: -0.11、後半ピーク再実演に protected_source を明記');
        } else {
          lines.push('  - clip_trims: 0.9〜1.5秒刻み（0秒ピーク先出しOFFのため冒頭巻き戻し whip_flash は不要。本編の時系列順でテンポ良く切替）');
        }
        lines.push('  - subtitles: 各ビートに start / end（累積秒数）を必ず付与し、全ビート position: "center"、1行10文字以内・最大2行・句読点なし息継ぎ改行、自然な漢字かな混在 tts_text（T3 2人掛け合い時は mic_profile: "camera"|"subject"、speaker_tint: "ice_cyan"|"white"、voice: "ja-JP-KeitaNeural"|"ja-JP-NanamiNeural" ＆全ビート accent: ""）');
        lines.push('  - cta_arrow_from_beat: 最終誘導ビート（ラスト1〜2ビート・動画終了の2.2〜3.0秒前）から左下公式リンク赤下矢印を表示、および #PR 付きの自然な caption（案件NG語ゼロ）。');
        if (caseObj && caseObj.required_legal_note) {
          lines.push('  - legal_note: 上記【1】の必須常時注記を改行込みでそのまま出力すること。');
        }

        const chkFacelessCur = document.getElementById('chkFaceless');
        const chkSilentCur = document.getElementById('chkSilent');
        document.getElementById('clearRefBtn').hidden = !(
          selectedDriveProduct ||
          typedProd ||
          offerRaw ||
          (chkFacelessCur && chkFacelessCur.checked) ||
          personaMode !== 'auto_persona' ||
          (chkSilentCur && chkSilentCur.checked) ||
          audioMode !== 'auto_best' ||
          userPinnedFormat ||
          selectedFormatCode !== 'T2' ||
          selectedRefMode !== 'auto' ||
          selectedRefVideo ||
          productMemo ||
          customRefUrl ||
          customRefMemo ||
          climaxFirstOverride !== null
        );
        return lines.join('\\n');
      }

      function plainFormatName(fmtObjOrLabel) {
        const raw = typeof fmtObjOrLabel === 'string'
          ? fmtObjOrLabel
          : String((fmtObjOrLabel && (fmtObjOrLabel.ui_code || fmtObjOrLabel.code)) || '');
        return raw.replace(/^(?:T[1-4](?:-[AB])?|AUTO)\s+/i, '').trim() || raw;
      }

      function renderFormatRadioCards() {
        const wrap = document.getElementById('formatRadioCards');
        if (!wrap) return;
        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        const caseObj = getCatalogCase(activeDrive);
        const recList = (caseObj && caseObj.recommended_formats) || [];
        const fmtByCode = {};
        (SELECTOR_CAT.formats || []).forEach((f) => { fmtByCode[f.code] = f; });
        const orderedFormats = FORMAT_DISPLAY_ORDER.map((c) => fmtByCode[c]).filter(Boolean);
        (SELECTOR_CAT.formats || []).forEach((f) => {
          if (!FORMAT_DISPLAY_ORDER.includes(f.code)) orderedFormats.push(f);
        });

        wrap.innerHTML = orderedFormats.map((fmt) => {
          const isChecked = selectedFormatCode === fmt.code;
          const isTopRec = recList.length > 0 && recList[0] === fmt.code;
          const isBaWarning = fmt.code === 'T4-B' && caseObj && caseObj.before_after_eligible === false;
          let badgeHtml = '';
          if (fmt.code !== 'AUTO') {
            const fmtVideoCount = (SELECTOR_CAT.reference_videos || []).filter((r) => r.format_code === fmt.code).length;
            badgeHtml += '<span class="radio-card-badge">参考動画 ' + fmtVideoCount + '本</span>';
          }
          if (fmt.ui_badge) {
            badgeHtml += '<span class="radio-card-badge' + (isBaWarning ? ' radio-card-badge--warn' : '') + '">' + esc(fmt.ui_badge) + '</span>';
          }
          if (isTopRec) {
            badgeHtml += '<span class="radio-card-badge radio-card-badge--accent">この案件におすすめ</span>';
          }
          return (
            '<label class="radio-card">' +
              '<input class="radio-input" type="radio" name="videoFormatChoice" value="' + esc(fmt.code) + '"' + (isChecked ? ' checked' : '') + '>' +
              '<span class="radio-card-body">' +
                '<span class="radio-card-top">' +
                  '<span class="radio-card-title">' + esc(plainFormatName(fmt)) + '</span>' +
                  badgeHtml +
                '</span>' +
                '<span class="radio-card-desc">' + esc(fmt.ui_short_desc) + '</span>' +
                '<span class="radio-card-meta">' +
                  '<span class="mono">' + esc(fmt.ui_duration_badge) + '</span>' +
                '</span>' +
              '</span>' +
            '</label>'
          );
        }).join('');

        wrap.querySelectorAll('input[name="videoFormatChoice"]').forEach((inp) => {
          inp.addEventListener('change', () => {
            if (!inp.checked) return;
            selectedFormatCode = inp.value;
            userPinnedFormat = true;
            step1RefVisibleLimit = 8;
            stepProgress.step1Copied = false;
            clearStep1RefSearch();
            syncSelectFromFormatCode(selectedFormatCode);
            ensureRefMatchesFormat(caseObj);
            refreshPrompt();
          });
        });
      }

      function clearStep1RefSearch() {
        const sEl = document.getElementById('inpStep1RefSearch');
        if (sEl && sEl.value) sEl.value = '';
      }

      function syncSelectFromFormatCode(code) {
        const sel = document.getElementById('selVideoStyle');
        const map = {
          AUTO: 'auto_mix',
          T1: 't1_payoff',
          T2: 't2_switch',
          T3: 't3_banter',
          'T4-A': 'silent_macro',
          'T4-B': 'before_after_drop'
        };
        if (sel && map[code]) {
          sel.value = map[code];
        }
        const chkSilentEl = document.getElementById('chkSilent');
        const selAudioEl = document.getElementById('selAudio');
        if (code === 'T4-A' || code === 'T4-B') {
          if (chkSilentEl) chkSilentEl.checked = true;
          if (selAudioEl) selAudioEl.value = 'silent_t4';
        } else if (code === 'T1' || code === 'T2' || code === 'T3' || code === 'AUTO') {
          if (chkSilentEl && chkSilentEl.checked) {
            chkSilentEl.checked = false;
            if (selAudioEl) selAudioEl.value = 'auto_best';
          }
        }
      }

      function renderStep1RefVideos() {
        const listWrap = document.getElementById('step1RefVideoList');
        const searchWrap = document.getElementById('refSearchWrap');
        const customPanel = document.getElementById('refCustomPanel');
        const moreWrap = document.getElementById('step1RefMoreWrap');
        const refFolderBanner = document.getElementById('driveRefFolderBanner');
        const axis3HeadingEl = document.getElementById('axis3Heading');
        const tabListBtn = document.getElementById('refTabListBtn');
        if (!listWrap) return;

        document.querySelectorAll('[data-ref-tab]').forEach((btn) => {
          btn.setAttribute('aria-selected', String(btn.getAttribute('data-ref-tab') === refTabMode));
        });

        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        const caseObj = getCatalogCase(activeDrive);
        const fmtRes = resolveEffectiveFormat(caseObj, selectedFormatCode);
        const climaxOn = isClimaxFirstActive(fmtRes.effectiveCode);
        const allInFormat = fmtRes.effectiveCode === 'AUTO'
          ? []
          : getRankedReferences(caseObj, fmtRes.effectiveCode, climaxOn, '');

        if (axis3HeadingEl) {
          if (fmtRes.effectiveCode === 'AUTO') {
            axis3HeadingEl.textContent = '参考にする動画を選ぶ（型を選ぶとその型の動画が出ます）';
          } else if (fmtRes.fallbackTriggered) {
            axis3HeadingEl.textContent = '自動切替後の型（' + plainFormatName(fmtRes.formatObj) + '）の参考動画から選ぶ（' + allInFormat.length + '本）';
          } else {
            axis3HeadingEl.textContent = '選んだ型（' + plainFormatName(fmtRes.formatObj) + '）の参考動画から選ぶ（' + allInFormat.length + '本）';
          }
        }
        if (tabListBtn) {
          tabListBtn.textContent = fmtRes.effectiveCode === 'AUTO'
            ? '型を選んで動画を表示'
            : 'この型の動画から選ぶ（' + allInFormat.length + '本）';
        }

        if (refFolderBanner) {
          const rf = caseObj && caseObj.drive_assets_summary && caseObj.drive_assets_summary.reference_folder;
          if (rf && rf.folder_url) {
            refFolderBanner.hidden = false;
            refFolderBanner.innerHTML =
              '<strong>この案件のドライブ参考動画フォルダ：' + esc(rf.folder_name) + '</strong> ' +
              '<a href="' + esc(rf.folder_url) + '" target="_blank" rel="noopener">フォルダを開く ↗</a><br>' +
              '<span>' + esc(rf.structure_only_warning) + '</span>';
          } else {
            refFolderBanner.hidden = true;
            refFolderBanner.innerHTML = '';
          }
        }

        if (refTabMode === 'custom') {
          if (searchWrap) searchWrap.hidden = true;
          if (customPanel) customPanel.hidden = false;
          listWrap.innerHTML = '';
          if (moreWrap) moreWrap.hidden = true;
          return;
        }

        if (customPanel) customPanel.hidden = true;

        if (fmtRes.effectiveCode === 'AUTO') {
          if (searchWrap) searchWrap.hidden = true;
          if (moreWrap) moreWrap.hidden = true;
          const quickCodes = ['T1', 'T2', 'T3', 'T4-A', 'T4-B'];
          const quickButtonsHtml = quickCodes.map((code) => {
            const fObj = getCatalogFormat(code);
            const cnt = (SELECTOR_CAT.reference_videos || []).filter((r) => r.format_code === code).length;
            return (
              '<button type="button" class="btn-outline" data-pick-format="' + esc(code) + '">' +
                esc(plainFormatName(fObj)) + '（' + cnt + '本）' +
              '</button>'
            );
          }).join('');
          listWrap.innerHTML =
            '<div class="ref-state-card">' +
              '<p class="ref-state-title">「おまかせ3案」では各型の王道母型を自動で組み合わせます</p>' +
              '<p class="ref-state-desc">特定の参考動画を選んで秒割りを1本に絞り込みたい時は、下のボタン（または上の 1-2）から型を1つ選んでください。その型の参考動画だけがここに表示されます。</p>' +
              '<div class="ref-quick-formats">' + quickButtonsHtml + '</div>' +
            '</div>';
          listWrap.querySelectorAll('[data-pick-format]').forEach((btn) => {
            btn.addEventListener('click', () => {
              const nextCode = btn.getAttribute('data-pick-format');
              if (!nextCode) return;
              selectedFormatCode = nextCode;
              userPinnedFormat = true;
              step1RefVisibleLimit = 8;
              stepProgress.step1Copied = false;
              clearStep1RefSearch();
              syncSelectFromFormatCode(selectedFormatCode);
              ensureRefMatchesFormat(caseObj);
              refreshPrompt();
            });
          });
          return;
        }

        if (searchWrap) searchWrap.hidden = allInFormat.length < 4;

        const searchEl = document.getElementById('inpStep1RefSearch');
        const qText = (searchEl && searchEl.value) ? searchEl.value : '';
        const ranked = getRankedReferences(caseObj, fmtRes.effectiveCode, climaxOn, qText);
        const autoBest = allInFormat[0] || null;

        if (selectedRefMode === 'video' && selectedCatalogRef) {
          const selIdx = ranked.findIndex((x) => x.id === selectedCatalogRef.id);
          if (selIdx >= step1RefVisibleLimit) {
            step1RefVisibleLimit = selIdx + 1;
          }
        }

        const slice = ranked.slice(0, step1RefVisibleLimit);

        const cardsHtml = [];
        // Explicit top options per Digital Agency Radio guidelines
        const autoSub = autoBest
          ? '自動選択中：@' + autoBest.handle + '（' + autoBest.views_label + '・' + autoBest.cut_tempo_label + '）'
          : '選んだ型に合う実績母型の秒割りを自動でセットします。';
        cardsHtml.push(
          '<label class="radio-card radio-card--full">' +
            '<input class="radio-input" type="radio" name="step1RefChoice" value="__AUTO__"' + (selectedRefMode === 'auto' ? ' checked' : '') + '>' +
            '<span class="radio-card-body">' +
              '<span class="radio-card-top">' +
                '<span class="radio-card-title">この型の中で一番相性の良い動画を自動セット（推奨）</span>' +
                '<span class="radio-card-badge radio-card-badge--accent">自動</span>' +
              '</span>' +
              '<span class="radio-card-desc">' + esc(autoSub) + '</span>' +
            '</span>' +
          '</label>'
        );
        cardsHtml.push(
          '<label class="radio-card radio-card--full">' +
            '<input class="radio-input" type="radio" name="step1RefChoice" value="__NONE__"' + (selectedRefMode === 'none' ? ' checked' : '') + '>' +
            '<span class="radio-card-body">' +
              '<span class="radio-card-top">' +
                '<span class="radio-card-title">参考動画を指定しない（この型の標準ルールだけで組む）</span>' +
              '</span>' +
            '</span>' +
          '</label>'
        );

        if (qText.trim() && ranked.length === 0) {
          cardsHtml.push(
            '<div class="ref-state-card">' +
              '<p class="ref-state-title">この型（' + esc(plainFormatName(fmtRes.formatObj)) + '）の中に一致する動画が見つかりませんでした</p>' +
              '<p class="ref-state-desc">検索ワード「' + esc(qText.trim()) + '」をクリアすると、この型の参考動画 ' + allInFormat.length + '本をすべて表示します。</p>' +
              '<div><button type="button" class="btn-outline" id="clearStep1RefSearchBtn">検索ワードをクリア</button></div>' +
            '</div>'
          );
        } else {
          slice.forEach((r) => {
            const isChecked = selectedRefMode === 'video' && selectedCatalogRef && selectedCatalogRef.id === r.id;
            const isCaseFit = Boolean(caseObj && Array.isArray(r.recommended_case_keys) && r.recommended_case_keys.includes(caseObj.product_key));
            const postedLabel = formatPostedDateJa(r.posted_at);
            const isFreshRef = daysSincePosted(r.posted_at) <= 14;
            cardsHtml.push(
              '<label class="radio-card">' +
                '<input class="radio-input" type="radio" name="step1RefChoice" value="' + esc(r.id) + '"' + (isChecked ? ' checked' : '') + '>' +
                '<span class="radio-card-body">' +
                  '<span class="radio-card-top">' +
                    '<span class="radio-card-title">@' + esc(r.handle) + '</span>' +
                    '<span class="radio-card-badge">' + esc(r.views_label) + '</span>' +
                    (isFreshRef ? '<span class="radio-card-badge radio-card-badge--accent">新着</span>' : '') +
                    (isCaseFit ? '<span class="radio-card-badge radio-card-badge--accent">この案件に相性◎</span>' : '') +
                  '</span>' +
                  '<span class="radio-card-desc"><strong>' + esc(r.ui_hook_headline) + '</strong></span>' +
                  '<span class="radio-card-desc">' + esc(r.ui_flow_summary) + '</span>' +
                  '<span class="radio-card-meta">' +
                    '<span class="mono">' + esc(r.cut_tempo_label) + (postedLabel ? ' · ' + esc(postedLabel) : '') + '</span>' +
                    '<a href="' + esc(r.url) + '" target="_blank" rel="noopener" data-stop-radio="1">実物を見る ↗</a>' +
                  '</span>' +
                '</span>' +
              '</label>'
            );
          });
        }

        listWrap.innerHTML = cardsHtml.join('');
        if (moreWrap) {
          moreWrap.hidden = ranked.length <= step1RefVisibleLimit;
          const moreBtn = document.getElementById('step1RefMoreBtn');
          if (moreBtn) {
            moreBtn.textContent = 'この型の参考動画をもっと見る（残り ' + (ranked.length - slice.length) + '本）';
          }
        }

        const clearSearchBtn = document.getElementById('clearStep1RefSearchBtn');
        if (clearSearchBtn && searchEl) {
          clearSearchBtn.addEventListener('click', () => {
            searchEl.value = '';
            step1RefVisibleLimit = 8;
            renderStep1RefVideos();
          });
        }

        listWrap.querySelectorAll('[data-stop-radio]').forEach((a) => {
          a.addEventListener('click', (ev) => ev.stopPropagation());
        });
        listWrap.querySelectorAll('input[name="step1RefChoice"]').forEach((inp) => {
          inp.addEventListener('change', () => {
            if (!inp.checked) return;
            stepProgress.step1Copied = false;
            if (inp.value === '__AUTO__') {
              selectedRefMode = 'auto';
              selectedCatalogRef = null;
              selectedRefVideo = null;
            } else if (inp.value === '__NONE__') {
              selectedRefMode = 'none';
              selectedCatalogRef = null;
              selectedRefVideo = null;
            } else {
              const found = (SELECTOR_CAT.reference_videos || []).find((x) => x.id === inp.value) || null;
              selectedRefMode = found ? 'video' : 'auto';
              selectedCatalogRef = found;
              selectedRefVideo = null;
            }
            refreshPrompt();
          });
        });
      }

      function updateDriveAndNextStepUi() {
        const typedProd = document.getElementById('inpProduct').value.trim();
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
        const caseObj = getCatalogCase(activeDrive);
        const fmtRes = resolveEffectiveFormat(caseObj, selectedFormatCode);
        const climaxOn = isClimaxFirstActive(fmtRes.effectiveCode);
        const card = document.getElementById('driveSelectedCard');
        const guide = document.getElementById('nextStepGuide');
        const step2Lead = document.getElementById('step2StatusLead');
        const structureBanner = document.getElementById('activeStructureBanner');
        const summaryBar = document.getElementById('selectionSummaryBar');
        const chkClimaxEl = document.getElementById('chkClimaxFirst');
        const climaxHintEl = document.getElementById('climaxFirstHint');

        if (chkClimaxEl) {
          chkClimaxEl.checked = climaxOn;
        }
        if (climaxHintEl) {
          if (fmtRes.effectiveCode === 'T4-B') {
            climaxHintEl.hidden = false;
            climaxHintEl.textContent = '使用前後の比較では最初から「使う前」の映像を見せるため、0秒先出しは自動でオフになります。';
          } else {
            climaxHintEl.hidden = true;
            climaxHintEl.textContent = '';
          }
        }

        document.querySelectorAll('[data-drive-key]').forEach((btn) => {
          const isMatch = activeDrive && btn.getAttribute('data-drive-key') === activeDrive.product_key;
          btn.setAttribute('aria-pressed', String(Boolean(isMatch)));
        });

        // Update 3-axis summary bar right above the copy button
        if (summaryBar) {
          const caseLabel = caseObj ? caseObj.short_label : (typedProd || '未選択（商品名を入力）');
          const fmtLabel = fmtRes.fallbackTriggered
            ? plainFormatName(fmtRes.formatObj) + '（安全自動切替）'
            : plainFormatName(fmtRes.formatObj);
          let refLabel = '自動セット';
          if (selectedRefMode === 'custom') {
            const cUrl = (document.getElementById('inpCustomRefUrl') && document.getElementById('inpCustomRefUrl').value.trim()) || '';
            const cMemo = (document.getElementById('inpCustomRefMemo') && document.getElementById('inpCustomRefMemo').value.trim()) || '';
            refLabel = cUrl || cMemo ? '直接指定' : '未入力';
          } else if (fmtRes.effectiveCode === 'AUTO') {
            refLabel = '各型の王道母型を自動適用';
          } else if (selectedRefMode === 'none') {
            refLabel = '指定なし';
          } else if (selectedRefMode === 'video' && selectedCatalogRef) {
            refLabel = '@' + selectedCatalogRef.handle;
          } else {
            const autoBest = pickAutoReference(caseObj, fmtRes.effectiveCode, climaxOn);
            refLabel = autoBest ? '自動（@' + autoBest.handle + '）' : '自動セット';
          }
          summaryBar.innerHTML =
            '<span class="summary-chip"><strong>① 案件：</strong>' + esc(caseLabel) + '</span>' +
            '<span class="summary-chip"><strong>② 型：</strong>' + esc(fmtLabel) + (climaxOn ? '＋0秒先出し' : '') + '</span>' +
            '<span class="summary-chip"><strong>③ 参考動画：</strong>' + esc(refLabel) + '</span>';
          const mobileSum = document.getElementById('mobileDockSummary');
          if (mobileSum) {
            mobileSum.textContent = caseLabel + ' · ' + fmtLabel + ' · ' + refLabel;
          }
        }

        if (fmtRes.fallbackTriggered) {
          structureBanner.hidden = false;
          structureBanner.innerHTML =
            '<strong>この商品は規約・特性上「使用前後の比較」が使えないため、安全な「台本なし・手元の実演」＋「話し言葉の本音レビュー」へ自動で切り替えます</strong>';
        } else if (selectedRefMode === 'video' && selectedCatalogRef) {
          structureBanner.hidden = false;
          structureBanner.innerHTML =
            '<strong>参考動画の秒割りをセット中：@' + esc(selectedCatalogRef.handle) + '</strong>（' + esc(selectedCatalogRef.cut_tempo_label) + ' の構成をあなたの案件へ組み替えます）';
        } else if (selectedRefVideo) {
          structureBanner.hidden = false;
          structureBanner.innerHTML =
            '<strong>お手本動画の構成をセット中：@' + esc(selectedRefVideo.handle) + '</strong>（「' + esc(selectedRefVideo.hook_text.slice(0, 38)) + '…」の流れをあなたの商品へ組み替えます）';
        } else if (selectedFormatCode !== 'AUTO') {
          structureBanner.hidden = false;
          structureBanner.innerHTML =
            '<strong>単一の型を指定中：' + esc(plainFormatName(fmtRes.formatObj)) + '</strong>（別案へ分散せず、この型1本に集中して高精度に作ります）';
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
          const totalDriveVideos = (activeDrive.first_party_video_count || 0) + (activeDrive.red_video_count || 0);
          const totalAssetsCount = (activeDrive.image_count || 0) + totalDriveVideos;
          const hasRemoteAssets = hasCaseRemoteDriveAssets(activeDrive);
          const driveSummaryHtml = totalAssetsCount === 0
            ? '案件メモ登録済み（Meta Museへ写真1枚を添付して作成できます）'
            : (!hasRemoteAssets
              ? esc(cntParts.join(' ＋ ') || ('登録素材 ' + totalAssetsCount + '件')) + ' をローカル／非公開で登録済（自動読み込みリンク未設定のため、<strong>Meta Museへ写真・動画を直接添付</strong>して送信してください）'
              : (totalDriveVideos === 0
                ? esc('基準写真 ' + (activeDrive.image_count || 1) + '枚') + ' を自動連携（実写動画がフォルダにないため、この実物写真から全シーンの動画を自動作成します・<strong>写真添付は不要</strong>）'
                : esc(cntParts.join(' ＋ ')) + ' を自動連携・<strong>写真添付は不要</strong>（実写動画を優先し、台本で足りない場面だけAIが追加作成して1本に合成します）'));
          const styleRecommendHtml = activeDrive.before_after_eligible
            ? '<span>おすすめの使い分け：話し言葉の本音レビュー ／ 台本なし・使用前後の比較（両方作れます）</span><br>'
            : '<span>おすすめの使い分け：話し言葉の本音レビュー ／ 台本なし・手元の実演（規約・商品特性上、使用前後の比較は使わず安全な型で作ります）</span><br>';
          card.hidden = false;
          card.innerHTML =
            '<strong>選択中：' + esc(activeDrive.display_name) + '</strong>（' + driveSummaryHtml + '）<br>' +
            styleRecommendHtml +
            '<span>注意点：' + esc(activeDrive.ng_summary) + '</span> ' +
            '<span style="display:inline-flex;flex-wrap:wrap;gap:var(--space-xs);margin-left:var(--space-xs);align-items:center;">' +
              '<button type="button" class="btn-outline btn-compact" id="editSelectedCaseBtn">編集</button>' +
              '<button type="button" class="btn-outline btn-compact" id="deleteSelectedCaseBtn">削除</button>' +
              (anchor.download_url ? '<a href="' + esc(anchor.download_url) + '" target="_blank" rel="noopener">基準素材を確認</a>' : '') +
              (activeDrive.folder_url ? '<a href="' + esc(activeDrive.folder_url) + '" target="_blank" rel="noopener">案件フォルダを開く ↗</a>' : '') +
            '</span>';

          const editBtn = card.querySelector('#editSelectedCaseBtn');
          if (editBtn) {
            editBtn.addEventListener('click', () => openCaseEditorFor(activeDrive));
          }
          const delBtn = card.querySelector('#deleteSelectedCaseBtn');
          if (delBtn) {
            delBtn.addEventListener('click', () => deleteUserCaseByKey(activeDrive.product_key));
          }

          step2Lead.textContent = stepProgress.step1Copied
            ? '「' + activeDrive.short_label + '」の指示文をコピーしました。上の「Meta Muse を開く」を押して、そのまま貼り付けて送信してください。'
            : '上の「指示文をコピーする」を押したら、「Meta Muse を開く」へそのまま貼り付けます。';

          guide.innerHTML =
            '<li>上の「Meta Muse を開く」を押して、InstagramやFacebookと同じ無料アカウントでログインします。</li>' +
            (hasRemoteAssets
              ? '<li><strong>写真の準備や添付は不要です。</strong>チャット欄にそのまま貼り付けて送信するだけで、マイドライブの実物データを使って作成が始まります。</li>'
              : '<li>チャット欄の「＋」から<strong>商品の写真を1枚添付</strong>（手元に実写動画があれば一緒に添付）して、コピーした指示文を貼り付けて送信します。</li>') +
            '<li>Museの<strong>最後の返事の下にある「コピー」を押し</strong>（追加で作られた動画があれば保存し）、「動画仕上げ器」タブの1番に貼り付けてください。</li>';
        } else {
          card.hidden = true;
          card.innerHTML = '';

          step2Lead.textContent = (stepProgress.step1Copied && typedProd)
            ? '「' + typedProd + '」の指示文をコピーしました。上の「Meta Muse を開く」を押し、商品の写真を1枚添えて貼り付けてください。'
            : '上の「指示文をコピーする」を押したら、「Meta Muse を開く」から貼り付けるだけです。';

          guide.innerHTML =
            '<li>上の「Meta Muse を開く」を押して、InstagramやFacebookと同じ無料アカウントでログインします。</li>' +
            '<li>チャット欄の「＋」から<strong>商品の写真を1枚添付</strong>（手元に短い実写動画もある時は写真と一緒に添付すれば、実写を優先して足りない場面だけAIが追加作成します）し、コピーした文章を<strong>貼り付けて送信</strong>します（写真がない時は文章だけ送れば先に台本が出ます）。</li>' +
            '<li>出てきた<strong>動画（1〜2本）を保存</strong>し、Museの<strong>最後の返事の下にある「コピー」を押して</strong>「動画仕上げ器」タブの1番に貼り付け、2番で動画を選んでください。</li>';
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

      function updateDriveConnectionBadge() {
        const badge = document.getElementById('driveConnBadge');
        const syncBtn = document.getElementById('syncMyDriveBtn');
        const folderLink = document.getElementById('openMyDriveFolderLink');
        const conn = (userWorkspace && userWorkspace.drive_connection) || {};
        const mode = conn.mode || 'none';
        const isConnected = mode === 'gas_webapp' || mode === 'oauth_drive' || mode === 'local_sync';

        if (badge) {
          if (mode === 'gas_webapp') badge.textContent = 'マイドライブ接続中（自動同期）';
          else if (mode === 'oauth_drive') badge.textContent = 'マイドライブ接続中（Google連携）';
          else if (mode === 'local_sync') badge.textContent = 'ローカル同期ファイル読込済';
          else badge.textContent = 'マイドライブ未接続';
        }
        if (syncBtn) {
          syncBtn.hidden = !(mode === 'gas_webapp' || mode === 'oauth_drive');
        }
        if (folderLink) {
          if (conn.root_folder_url) {
            folderLink.href = conn.root_folder_url;
            folderLink.hidden = false;
          } else {
            folderLink.hidden = true;
          }
        }
        const navDriveBtn = document.getElementById('navDriveSetupBtn');
        const navFolderLink = document.getElementById('navOpenMyDriveLink');
        if (navFolderLink && navDriveBtn) {
          if (conn.root_folder_url) {
            navFolderLink.href = conn.root_folder_url;
            navFolderLink.hidden = false;
            navDriveBtn.hidden = true;
          } else {
            navFolderLink.hidden = true;
            navDriveBtn.hidden = false;
          }
        }
        const gasInp = document.getElementById('inpGasWebAppUrl');
        const gasKeyInp = document.getElementById('inpGasSyncKey');
        if (gasInp && conn.gas_webapp_url && !gasInp.value) {
          const parsedGas = splitGasUrlAndKey(conn.gas_webapp_url, conn.gas_sync_key);
          gasInp.value = parsedGas.baseUrl;
          if (gasKeyInp && parsedGas.key && !gasKeyInp.value) {
            gasKeyInp.value = parsedGas.key;
          }
        } else if (gasKeyInp && conn.gas_sync_key && !gasKeyInp.value) {
          gasKeyInp.value = conn.gas_sync_key;
        }
        const cidInp = document.getElementById('inpGoogleClientId');
        if (cidInp && (conn.google_client_id || DATA.googleClientId) && !cidInp.value) {
          cidInp.value = conn.google_client_id || DATA.googleClientId;
        }
        return isConnected;
      }

      function setDriveSetupStatus(msg) {
        const el = document.getElementById('driveSetupStatus');
        if (el) el.textContent = String(msg || '');
      }

      function openCaseEditorFor(existingCase) {
        const panel = document.getElementById('caseEditorPanel');
        const titleEl = document.getElementById('caseEditorTitle');
        const hintEl = document.getElementById('caseEditorHint');
        const drivePanel = document.getElementById('driveSetupPanel');
        if (drivePanel) drivePanel.hidden = true;
        if (!panel) return;
        panel.hidden = false;

        if (existingCase) {
          editingCaseKey = existingCase.product_key;
          if (titleEl) titleEl.textContent = 'マイ案件を編集する：' + existingCase.short_label;
          document.getElementById('inpCaseName').value = existingCase.display_name || existingCase.short_label || '';
          document.getElementById('selCaseCategory').value = existingCase.category || 'その他';
          document.getElementById('selCaseBeforeAfter').value = existingCase.before_after_eligible ? 'yes' : 'no';
          document.getElementById('inpCaseFacts').value = (existingCase.confirmed_facts || []).join('\\n');
          document.getElementById('inpCaseNg').value = (existingCase.ng_words || []).join('、');
          const urlLines = [];
          if (existingCase.folder_url) urlLines.push(existingCase.folder_url);
          (existingCase.images || []).concat(existingCase.videos || []).forEach((a) => {
            if (a && a.download_url) urlLines.push(a.download_url);
          });
          document.getElementById('inpCaseDriveUrl').value = existingCase.raw_drive_urls || urlLines.join('\\n');
          if (hintEl) hintEl.textContent = '変更内容を保存すると、このブラウザと接続済みマイドライブに反映されます。';
        } else {
          editingCaseKey = null;
          if (titleEl) titleEl.textContent = 'マイ案件を登録する';
          document.getElementById('inpCaseName').value = '';
          document.getElementById('selCaseCategory').value = 'その他';
          document.getElementById('selCaseBeforeAfter').value = 'no';
          document.getElementById('inpCaseFacts').value = '';
          document.getElementById('inpCaseNg').value = '';
          document.getElementById('inpCaseDriveUrl').value = '';
          if (hintEl) hintEl.textContent = '登録した案件はこのブラウザ（または接続したマイドライブ）にのみ保存されます。';
        }
        const fInp = document.getElementById('inpCaseFiles');
        if (fInp) fInp.value = '';
        const shareChk = document.getElementById('chkCaseShareWithLink');
        if (shareChk) shareChk.checked = false;
        document.getElementById('inpCaseName').focus();
      }

      function closeCaseEditor() {
        const panel = document.getElementById('caseEditorPanel');
        if (panel) panel.hidden = true;
        editingCaseKey = null;
      }

      function deleteUserCaseByKey(pkey) {
        if (!pkey) return;
        const target = (userWorkspace.cases || []).find((c) => c.product_key === pkey);
        const label = (target && (target.short_label || target.display_name)) || pkey;
        const hasConfirm = typeof window !== 'undefined' && typeof window.confirm === 'function';
        if (hasConfirm && !window.confirm('マイ案件「' + label + '」をこのブラウザから削除しますか？')) {
          return;
        }
        let alsoTrashDrive = false;
        const conn = (userWorkspace && userWorkspace.drive_connection) || {};
        if (target && conn.mode === 'gas_webapp' && conn.gas_webapp_url) {
          alsoTrashDrive = hasConfirm
            ? window.confirm('マイGoogleドライブ上の案件フォルダ「' + (target.folder_name || label) + '」もゴミ箱へ移動しますか？（キャンセルするとドライブ側のファイルは残ります）')
            : true;
        }

        userWorkspace.cases = (userWorkspace.cases || []).filter((c) => c.product_key !== pkey);
        if (selectedDriveProduct && selectedDriveProduct.product_key === pkey) {
          selectedDriveProduct = null;
          document.getElementById('inpProduct').value = '';
          if (!userPinnedFormat) {
            selectedFormatCode = 'T2';
            syncSelectFromFormatCode('T2');
          }
        }
        saveUserWorkspace();
        renderDrivePills();
        refreshPrompt();
        showToast('マイ案件を削除しました');

        if (alsoTrashDrive && target && conn.mode === 'gas_webapp' && conn.gas_webapp_url && typeof fetch === 'function') {
          const gasInfo = splitGasUrlAndKey(conn.gas_webapp_url, conn.gas_sync_key);
          fetch(gasInfo.baseUrl, {
            method: 'POST',
            headers: { 'Content-Type': 'text/plain;charset=utf-8' },
            body: JSON.stringify({ key: gasInfo.key, action: 'delete_case', folder_name: target.folder_name || target.display_name })
          }).catch(() => {});
        }
      }

      function applySelectCase(caseItem) {
        clearProductError();
        stepProgress.step1Copied = false;
        selectedDriveProduct = caseItem || null;
        if (selectedDriveProduct) {
          document.getElementById('inpProduct').value = selectedDriveProduct.short_label;
          if (!userPinnedFormat) {
            const cObj = getCatalogCase(selectedDriveProduct);
            if (cObj && cObj.recommended_formats && cObj.recommended_formats[0]) {
              selectedFormatCode = cObj.recommended_formats[0];
              syncSelectFromFormatCode(selectedFormatCode);
              clearStep1RefSearch();
            }
          }
        } else {
          document.getElementById('inpProduct').value = '';
          if (!userPinnedFormat) {
            selectedFormatCode = 'T2';
            syncSelectFromFormatCode('T2');
          }
          clearStep1RefSearch();
        }
        const nextCase = getCatalogCase(selectedDriveProduct || matchDriveProductByInput(document.getElementById('inpProduct').value.trim()));
        ensureRefMatchesFormat(nextCase);
        refreshPrompt();
      }

      function renderDrivePills() {
        const wrap = document.getElementById('driveProductPills');
        const emptyBox = document.getElementById('emptyMyCasesBox');
        const searchWrap = document.getElementById('myCaseSearchWrap');
        const allList = getAllUserCases();

        updateDriveConnectionBadge();
        if (emptyBox) emptyBox.hidden = allList.length > 0;
        if (searchWrap) searchWrap.hidden = allList.length < 5;

        if (allList.length === 0) {
          wrap.innerHTML = '';
          return;
        }

        const q = String(myCaseSearchQuery || '').trim().toLowerCase();
        const filtered = q
          ? allList.filter((p) => (p.display_name + ' ' + p.short_label + ' ' + p.category).toLowerCase().includes(q))
          : allList;

        const pillsHtml = filtered.map((p) => {
          const totalAssets = (p.image_count || 0) + (p.first_party_video_count || 0) + (p.red_video_count || 0);
          return (
            '<button type="button" class="drive-pill" aria-pressed="false" data-drive-key="' + esc(p.product_key) + '">' +
              '<span>' + esc(p.short_label) + '</span>' +
              '<span class="drive-pill-badge">(' + totalAssets + ')</span>' +
            '</button>'
          );
        }).join('');

        wrap.innerHTML = pillsHtml + '<button type="button" class="drive-pill drive-pill--add" id="addMoreCasePillBtn">＋ 案件を追加</button>';

        wrap.querySelectorAll('[data-drive-key]').forEach((btn) => {
          btn.addEventListener('click', () => {
            const key = btn.getAttribute('data-drive-key');
            if (selectedDriveProduct && selectedDriveProduct.product_key === key) {
              applySelectCase(null);
            } else {
              const found = allList.find((x) => x.product_key === key) || null;
              applySelectCase(found);
            }
          });
        });

        const addMoreBtn = wrap.querySelector('#addMoreCasePillBtn');
        if (addMoreBtn) {
          addMoreBtn.addEventListener('click', () => openCaseEditorFor(null));
        }
      }

      // -----------------------------------------------------------------------
      // Automatic Google Drive Setup Engines (Engine A: GAS / Engine B: OAuth / Engine C: Backup)
      // -----------------------------------------------------------------------
      function readFileAsBase64(file) {
        return new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => {
            const res = String(reader.result || '');
            const comma = res.indexOf(',');
            resolve(comma >= 0 ? res.slice(comma + 1) : res);
          };
          reader.onerror = () => reject(new Error('ファイル読み込みに失敗しました'));
          reader.readAsDataURL(file);
        });
      }

      async function syncFromGasWebApp(gasUrl, explicitKey) {
        const gasInfo = splitGasUrlAndKey(gasUrl, explicitKey);
        if (!gasInfo.baseUrl || !/^https:\\/\\/script\\.google\\.com\\//i.test(gasInfo.baseUrl)) {
          setDriveSetupStatus('有効な Google Apps Script ウェブアプリURL（https://script.google.com/...）を入力してください。');
          return;
        }
        if (!gasInfo.key) {
          setDriveSetupStatus('専用アクセスキー（setupMyDrive の実行ログに表示された key）を入力してください。');
          return;
        }
        setDriveSetupStatus('マイGoogleドライブへ接続して案件一覧を同期しています…');
        try {
          const resp = await fetch(gasInfo.baseUrl, {
            method: 'POST',
            headers: { 'Content-Type': 'text/plain;charset=utf-8' },
            body: JSON.stringify({ key: gasInfo.key, action: 'sync' })
          });
          if (!resp.ok) throw new Error('HTTP ' + resp.status);
          const data = await resp.json();
          if (data && data.ok === false) throw new Error(data.error || '認証キーまたは設定を確認してください');
          const conn = data.drive_connection || {};
          userWorkspace.drive_connection = Object.assign({}, userWorkspace.drive_connection, {
            mode: 'gas_webapp',
            gas_webapp_url: gasInfo.baseUrl,
            gas_sync_key: gasInfo.key,
            root_folder_id: conn.root_folder_id || userWorkspace.drive_connection.root_folder_id || '',
            root_folder_name: conn.root_folder_name || userWorkspace.drive_connection.root_folder_name,
            root_folder_url: conn.root_folder_url || userWorkspace.drive_connection.root_folder_url || '',
            starter_assets_count: conn.starter_assets_count || 23
          });
          if (Array.isArray(data.cases)) {
            userWorkspace.cases = data.cases.map(normalizeUserCase).filter(Boolean);
          }
          saveUserWorkspace();
          renderDrivePills();
          refreshPrompt();
          setDriveSetupStatus('マイGoogleドライブと同期しました（登録案件 ' + userWorkspace.cases.length + '件）。');
          showToast('マイGoogleドライブと同期しました');
        } catch (err) {
          setDriveSetupStatus('接続エラー：' + String(err && err.message ? err.message : err));
        }
      }

      function loadGoogleIdentityScript() {
        return new Promise((resolve, reject) => {
          if (typeof window !== 'undefined' && window.google && window.google.accounts && window.google.accounts.oauth2) {
            resolve(window.google);
            return;
          }
          const script = document.createElement('script');
          script.src = 'https://accounts.google.com/gsi/client';
          script.async = true;
          script.onload = () => {
            if (window.google && window.google.accounts && window.google.accounts.oauth2) resolve(window.google);
            else reject(new Error('Googleログインライブラリの初期化に失敗しました'));
          };
          script.onerror = () => reject(new Error('Googleログインライブラリの読込に失敗しました'));
          document.head.appendChild(script);
        });
      }

      async function driveApiJson(url, token, opts) {
        const headers = Object.assign({ Authorization: 'Bearer ' + token }, (opts && opts.headers) || {});
        const resp = await fetch(url, Object.assign({}, opts || {}, { headers }));
        if (!resp.ok) throw new Error('Google Drive API HTTP ' + resp.status);
        return resp.json();
      }

      async function ensureOauthFolder(token, name, parentId) {
        const safeName = String(name).replace(/'/g, "\\\\'");
        const qParts = [
          "mimeType='application/vnd.google-apps.folder'",
          "name='" + safeName + "'",
          'trashed=false'
        ];
        if (parentId) qParts.push("'" + parentId + "' in parents");
        const listRes = await driveApiJson(
          'https://www.googleapis.com/drive/v3/files?fields=files(id,name)&q=' + encodeURIComponent(qParts.join(' and ')),
          token
        );
        if (listRes.files && listRes.files.length > 0) return listRes.files[0].id;
        const body = { name: name, mimeType: 'application/vnd.google-apps.folder' };
        if (parentId) body.parents = [parentId];
        const created = await driveApiJson('https://www.googleapis.com/drive/v3/files?fields=id,name', token, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body)
        });
        return created.id;
      }

      async function ensureOauthFolderPath(token, rootId, relPath) {
        const parts = String(relPath || '').split('/').filter(Boolean);
        let cur = rootId;
        for (let i = 0; i < parts.length; i++) {
          cur = await ensureOauthFolder(token, parts[i], cur);
        }
        return cur;
      }

      async function oauthFileExists(token, folderId, fileName) {
        const safeName = String(fileName).replace(/'/g, "\\\\'");
        const q = "name='" + safeName + "' and '" + folderId + "' in parents and trashed=false";
        const res = await driveApiJson(
          'https://www.googleapis.com/drive/v3/files?fields=files(id,name)&q=' + encodeURIComponent(q),
          token
        );
        return (res.files && res.files[0]) || null;
      }

      async function uploadBlobToOauthDrive(token, folderId, fileName, mimeType, blobOrBytes) {
        const meta = { name: fileName, parents: [folderId] };
        const boundary = 'tts_studio_boundary_' + Date.now().toString(36);
        const head =
          '--' + boundary + '\\r\\n' +
          'Content-Type: application/json; charset=UTF-8\\r\\n\\r\\n' +
          JSON.stringify(meta) + '\\r\\n' +
          '--' + boundary + '\\r\\n' +
          'Content-Type: ' + (mimeType || 'application/octet-stream') + '\\r\\n\\r\\n';
        const tail = '\\r\\n--' + boundary + '--';
        const bodyBlob = new Blob([head, blobOrBytes, tail], { type: 'multipart/related; boundary=' + boundary });
        const resp = await fetch('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name', {
          method: 'POST',
          headers: { Authorization: 'Bearer ' + token },
          body: bodyBlob
        });
        if (!resp.ok) throw new Error('アップロード失敗 HTTP ' + resp.status);
        return resp.json();
      }

      async function upsertBlobToOauthDrive(token, folderId, fileName, mimeType, blobOrBytes) {
        const existing = await oauthFileExists(token, folderId, fileName);
        const meta = existing ? { name: fileName } : { name: fileName, parents: [folderId] };
        const boundary = 'tts_studio_boundary_' + Date.now().toString(36);
        const head =
          '--' + boundary + '\\r\\n' +
          'Content-Type: application/json; charset=UTF-8\\r\\n\\r\\n' +
          JSON.stringify(meta) + '\\r\\n' +
          '--' + boundary + '\\r\\n' +
          'Content-Type: ' + (mimeType || 'application/octet-stream') + '\\r\\n\\r\\n';
        const tail = '\\r\\n--' + boundary + '--';
        const bodyBlob = new Blob([head, blobOrBytes, tail], { type: 'multipart/related; boundary=' + boundary });
        const endpoint = existing
          ? ('https://www.googleapis.com/upload/drive/v3/files/' + encodeURIComponent(existing.id) + '?uploadType=multipart&fields=id,name')
          : 'https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name';
        const resp = await fetch(endpoint, {
          method: existing ? 'PATCH' : 'POST',
          headers: { Authorization: 'Bearer ' + token },
          body: bodyBlob
        });
        if (!resp.ok) throw new Error('アップロード失敗 HTTP ' + resp.status);
        return resp.json();
      }

      async function requestOauthToken(clientId, promptMode) {
        const g = await loadGoogleIdentityScript();
        return new Promise((resolve, reject) => {
          const tc = g.accounts.oauth2.initTokenClient({
            client_id: clientId,
            scope: 'https://www.googleapis.com/auth/drive.file',
            callback: (resp) => {
              if (resp && resp.access_token) resolve(resp.access_token);
              else reject(new Error((resp && resp.error) || 'Google認証がキャンセルされました'));
            }
          });
          tc.requestAccessToken({ prompt: promptMode });
        });
      }

      async function syncFromOauthDrive(clientId) {
        const cleanCid = String(clientId || '').trim();
        if (!cleanCid) {
          setDriveSetupStatus('Google OAuth クライアントIDを入力してください。');
          return;
        }
        setDriveSetupStatus('Googleドライブからアプリ管理案件を同期しています…');
        try {
          const token = oauthAccessToken || await requestOauthToken(cleanCid, '');
          oauthAccessToken = token;
          const rootId = (userWorkspace.drive_connection && userWorkspace.drive_connection.root_folder_id)
            || await ensureOauthFolder(token, 'TikTok Shop Studio（マイ素材ドライブ）', '');
          const cfgFile = await oauthFileExists(token, rootId, 'workspace_config.v1.json');
          if (cfgFile && cfgFile.id) {
            const resp = await fetch('https://www.googleapis.com/drive/v3/files/' + encodeURIComponent(cfgFile.id) + '?alt=media', {
              headers: { Authorization: 'Bearer ' + token }
            });
            if (resp.ok) {
              const remoteWs = await resp.json();
              if (remoteWs && Array.isArray(remoteWs.cases)) {
                const byKey = new Map((userWorkspace.cases || []).map((c) => [c.product_key, c]));
                remoteWs.cases.map(normalizeUserCase).filter(Boolean).forEach((c) => byKey.set(c.product_key, c));
                userWorkspace.cases = Array.from(byKey.values());
              }
            }
          }
          await upsertBlobToOauthDrive(
            token,
            rootId,
            'workspace_config.v1.json',
            'application/json',
            new Blob([JSON.stringify(stripSecretsFromWorkspace(userWorkspace), null, 2)], { type: 'application/json' })
          );
          saveUserWorkspace();
          renderDrivePills();
          refreshPrompt();
          setDriveSetupStatus('Googleドライブと同期しました（登録案件 ' + userWorkspace.cases.length + '件 ※ドライブアプリから直接追加したファイルは自動検出対象外）。');
          showToast('Googleドライブと同期しました');
        } catch (err) {
          oauthAccessToken = '';
          setDriveSetupStatus('Google同期エラー：' + String(err && err.message ? err.message : err));
        }
      }

      async function provisionWithOauthDrive(clientId) {
        const cleanCid = String(clientId || '').trim();
        if (!cleanCid) {
          setDriveSetupStatus('Google OAuth クライアントIDを入力してください（未取得の場合は上の方法1をご利用ください）。');
          return;
        }
        setDriveSetupStatus('Googleログインを準備しています…');
        try {
          const isReconnect = Boolean(userWorkspace.drive_connection && userWorkspace.drive_connection.root_folder_id);
          const token = await requestOauthToken(cleanCid, isReconnect ? '' : 'consent');
          oauthAccessToken = token;

          let manifest = DATA.starterManifest;
          try {
            const mResp = await fetch('./starter-kit/manifest.json');
            if (mResp.ok) manifest = await mResp.json();
          } catch (_e) {}

          const rootName = (manifest && manifest.drive_root_default_name) || 'TikTok Shop Studio（マイ素材ドライブ）';
          setDriveSetupStatus('マイドライブのフォルダ構造を作成しています…');
          const rootId = await ensureOauthFolder(token, rootName, '');
          const folders = (manifest && manifest.drive_folders) || [];
          for (let i = 0; i < folders.length; i++) {
            await ensureOauthFolderPath(token, rootId, folders[i]);
          }

          const assets = (manifest && manifest.assets) || [];
          let uploaded = 0;
          for (let j = 0; j < assets.length; j++) {
            const item = assets[j];
            setDriveSetupStatus('フォント・汎用素材をマイドライブへ格納中 (' + (j + 1) + '/' + assets.length + ')：' + item.name);
            const targetFolderId = await ensureOauthFolderPath(token, rootId, item.drive_subfolder);
            const exists = await oauthFileExists(token, targetFolderId, item.name);
            if (exists) continue;
            const fResp = await fetch('./' + String(item.source_rel_url || '').replace(/^\\/+/, ''));
            if (!fResp.ok) continue;
            const fBlob = await fResp.blob();
            await uploadBlobToOauthDrive(token, targetFolderId, item.name, item.mime_type, fBlob);
            uploaded++;
          }

          userWorkspace.drive_connection = Object.assign({}, userWorkspace.drive_connection, {
            mode: 'oauth_drive',
            google_client_id: cleanCid,
            root_folder_id: rootId,
            root_folder_name: rootName,
            root_folder_url: 'https://drive.google.com/drive/folders/' + rootId,
            starter_assets_count: assets.length
          });
          await upsertBlobToOauthDrive(
            token,
            rootId,
            'workspace_config.v1.json',
            'application/json',
            new Blob([JSON.stringify(stripSecretsFromWorkspace(userWorkspace), null, 2)], { type: 'application/json' })
          );
          saveUserWorkspace();
          renderDrivePills();
          refreshPrompt();
          setDriveSetupStatus('マイGoogleドライブを自動構築しました（新規格納 ' + uploaded + '件 ／ 全' + assets.length + '件準備完了）。');
          showToast('マイGoogleドライブを自動作成しました');
        } catch (err) {
          setDriveSetupStatus('Google連携エラー：' + String(err && err.message ? err.message : err));
        }
      }

      async function saveCaseFromEditor() {
        const nameRaw = document.getElementById('inpCaseName').value.trim();
        const hintEl = document.getElementById('caseEditorHint');
        if (!nameRaw) {
          if (hintEl) hintEl.textContent = '案件名・商品名を入力してください。';
          document.getElementById('inpCaseName').focus();
          return;
        }
        const category = document.getElementById('selCaseCategory').value || 'その他';
        const beforeAfter = document.getElementById('selCaseBeforeAfter').value === 'yes';
        const factsRaw = document.getElementById('inpCaseFacts').value.trim();
        const ngRaw = document.getElementById('inpCaseNg').value.trim();
        const driveUrlRaw = document.getElementById('inpCaseDriveUrl').value.trim();
        const filesEl = document.getElementById('inpCaseFiles');
        const pickedFiles = (filesEl && filesEl.files) ? Array.from(filesEl.files) : [];

        const confirmedFacts = factsRaw
          ? factsRaw.split(/[\\r\\n]+/).map((s) => s.trim()).filter(Boolean)
          : [];
        const ngWords = ngRaw
          ? ngRaw.split(/[\\r\\n,、\\/／]+/).map((s) => s.trim()).filter(Boolean)
          : [];

        const existing = editingCaseKey
          ? (userWorkspace.cases || []).find((c) => c.product_key === editingCaseKey)
          : null;
        const parsedDrive = parseDriveUrlsInput(driveUrlRaw);
        const images = parsedDrive.images.slice();
        const videos = parsedDrive.videos.slice();

        // Keep existing uploaded files if user didn't clear URL field
        if (existing && !driveUrlRaw) {
          (existing.images || []).forEach((im) => images.push(im));
          (existing.videos || []).forEach((vd) => videos.push(vd));
        }

        // Handle optional direct file upload when Drive is connected
        const conn = userWorkspace.drive_connection || {};
        const shareChk = document.getElementById('chkCaseShareWithLink');
        const allowShareLink = Boolean(shareChk && shareChk.checked);
        const MAX_GAS_UPLOAD_BYTES = 15 * 1024 * 1024;
        const uploadErrors = [];
        if (pickedFiles.length > 0) {
          for (let i = 0; i < pickedFiles.length; i++) {
            const f = pickedFiles[i];
            const isVideo = /^video\\//i.test(f.type) || /\\.(mp4|mov|m4v|webm)$/i.test(f.name);
            let uploadedEntry = null;
            if (conn.mode === 'gas_webapp' && conn.gas_webapp_url && typeof fetch === 'function') {
              if (Number(f.size || 0) > MAX_GAS_UPLOAD_BYTES) {
                uploadErrors.push(f.name + '（約' + (f.size / (1024 * 1024)).toFixed(1) + 'MB：15MB上限超過のためGoogleドライブの案件フォルダへ直接追加後に同期してください）');
                continue;
              }
              try {
                if (hintEl) hintEl.textContent = 'マイドライブへファイルを格納中 (' + (i + 1) + '/' + pickedFiles.length + ')…';
                const b64 = await readFileAsBase64(f);
                const gasInfo = splitGasUrlAndKey(conn.gas_webapp_url, conn.gas_sync_key);
                const resp = await fetch(gasInfo.baseUrl, {
                  method: 'POST',
                  headers: { 'Content-Type': 'text/plain;charset=utf-8' },
                  body: JSON.stringify({
                    key: gasInfo.key,
                    action: 'upload_asset',
                    folder_name: nameRaw,
                    file_name: f.name,
                    mime_type: f.type || (isVideo ? 'video/mp4' : 'image/jpeg'),
                    base64: b64,
                    share_with_link: allowShareLink
                  })
                });
                const resJson = await resp.json();
                if (!resp.ok || (resJson && resJson.ok === false)) {
                  throw new Error((resJson && resJson.error) || ('HTTP ' + resp.status));
                }
                if (resJson && resJson.file && resJson.file.id) {
                  uploadedEntry = {
                    name: resJson.file.name || f.name,
                    id: resJson.file.id,
                    kind: isVideo ? 'video' : 'image',
                    source_group: resJson.file.shared_with_link ? 'マイドライブ格納済（リンク公開）' : 'マイドライブ格納済（非公開）',
                    download_url: resJson.file.download_url || ''
                  };
                }
              } catch (upErr) {
                uploadErrors.push(f.name + '（' + String(upErr && upErr.message ? upErr.message : upErr) + '）');
                continue;
              }
            } else if (conn.mode === 'oauth_drive' && oauthAccessToken && conn.root_folder_id) {
              try {
                if (hintEl) hintEl.textContent = 'Googleドライブへファイルを格納中 (' + (i + 1) + '/' + pickedFiles.length + ')…';
                const folderId = await ensureOauthFolderPath(oauthAccessToken, conn.root_folder_id, '01_案件素材/' + nameRaw);
                const created = await uploadBlobToOauthDrive(oauthAccessToken, folderId, f.name, f.type || 'application/octet-stream', f);
                if (created && created.id) {
                  let dlUrl = '';
                  if (allowShareLink) {
                    await driveApiJson('https://www.googleapis.com/drive/v3/files/' + encodeURIComponent(created.id) + '/permissions', oauthAccessToken, {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({ role: 'reader', type: 'anyone' })
                    });
                    dlUrl = 'https://drive.google.com/uc?export=download&id=' + created.id;
                  }
                  uploadedEntry = {
                    name: created.name || f.name,
                    id: created.id,
                    kind: isVideo ? 'video' : 'image',
                    source_group: allowShareLink ? 'マイドライブ格納済（リンク公開）' : 'マイドライブ格納済（非公開）',
                    download_url: dlUrl
                  };
                }
              } catch (upErr) {
                uploadErrors.push(f.name + '（' + String(upErr && upErr.message ? upErr.message : upErr) + '）');
                continue;
              }
            }
            if (!uploadedEntry) {
              uploadedEntry = {
                name: f.name,
                id: 'local_' + Date.now().toString(36) + '_' + i,
                kind: isVideo ? 'video' : 'image',
                source_group: 'ローカル選択ファイル',
                download_url: ''
              };
            }
            if (isVideo) videos.push(uploadedEntry);
            else images.push(uploadedEntry);
          }
        }

        if (uploadErrors.length > 0 && pickedFiles.length === uploadErrors.length && !existing && !driveUrlRaw) {
          if (hintEl) hintEl.textContent = 'アップロードに失敗しました：' + uploadErrors.join(' / ');
          showToast('ファイルアップロードに失敗しました（詳細をフォーム下部で確認）');
          return;
        }

        const savedCase = normalizeUserCase({
          product_key: existing ? existing.product_key : '',
          case_id: existing ? existing.case_id : '',
          folder_name: nameRaw,
          display_name: nameRaw,
          short_label: nameRaw,
          category: category,
          before_after_eligible: beforeAfter,
          confirmed_facts: confirmedFacts,
          ng_words: ngWords,
          folder_id: parsedDrive.folderId || (existing && existing.folder_id) || '',
          folder_url: parsedDrive.folderUrl || (existing && existing.folder_url) || '',
          raw_drive_urls: driveUrlRaw,
          images: images,
          videos: videos,
          primary_anchor_asset: images[0] || videos[0] || null
        });

        if (!savedCase) return;
        const idx = (userWorkspace.cases || []).findIndex((c) => c.product_key === savedCase.product_key);
        if (idx >= 0) userWorkspace.cases[idx] = savedCase;
        else userWorkspace.cases.push(savedCase);
        saveUserWorkspace();

        if (conn.mode === 'gas_webapp' && conn.gas_webapp_url && typeof fetch === 'function') {
          const gasInfo = splitGasUrlAndKey(conn.gas_webapp_url, conn.gas_sync_key);
          fetch(gasInfo.baseUrl, {
            method: 'POST',
            headers: { 'Content-Type': 'text/plain;charset=utf-8' },
            body: JSON.stringify({ key: gasInfo.key, action: 'save_case', case: savedCase })
          }).catch(() => {});
        } else if (conn.mode === 'oauth_drive' && oauthAccessToken && conn.root_folder_id) {
          upsertBlobToOauthDrive(
            oauthAccessToken,
            conn.root_folder_id,
            'workspace_config.v1.json',
            'application/json',
            new Blob([JSON.stringify(stripSecretsFromWorkspace(userWorkspace), null, 2)], { type: 'application/json' })
          ).catch(() => {});
        }

        if (uploadErrors.length > 0) {
          if (hintEl) hintEl.textContent = '案件は保存しましたが、一部ファイルの格納に失敗しました：' + uploadErrors.join(' / ');
          renderDrivePills();
          applySelectCase(savedCase);
          showToast('一部ファイルのアップロードに失敗しました');
          return;
        }

        closeCaseEditor();
        renderDrivePills();
        applySelectCase(savedCase);
        showToast('マイ案件「' + savedCase.short_label + '」を保存しました');
      }

      function importWorkspaceJsonText(rawText) {
        try {
          const parsed = JSON.parse(String(rawText || ''));
          let importedCases = [];
          if (Array.isArray(parsed)) {
            importedCases = parsed.map(normalizeUserCase).filter(Boolean);
          } else if (parsed && typeof parsed === 'object') {
            if (Array.isArray(parsed.cases)) {
              importedCases = parsed.cases.map(normalizeUserCase).filter(Boolean);
            } else if (parsed.display_name || parsed.short_label) {
              const single = normalizeUserCase(parsed);
              if (single) importedCases = [single];
            }
            if (parsed.drive_connection && typeof parsed.drive_connection === 'object') {
              userWorkspace.drive_connection = Object.assign({}, userWorkspace.drive_connection, parsed.drive_connection);
            }
          }
          const byKey = new Map((userWorkspace.cases || []).map((c) => [c.product_key, c]));
          importedCases.forEach((c) => byKey.set(c.product_key, c));
          userWorkspace.cases = Array.from(byKey.values());
          saveUserWorkspace();
          renderDrivePills();
          refreshPrompt();
          setDriveSetupStatus('設定ファイルを読み込みました（マイ案件 ' + userWorkspace.cases.length + '件）。');
          showToast('マイ案件設定を読み込みました');
          return true;
        } catch (err) {
          setDriveSetupStatus('設定ファイルの形式が正しくありません：' + String(err && err.message ? err.message : err));
          return false;
        }
      }

      function exportWorkspaceBackup() {
        const sanitized = stripSecretsFromWorkspace(userWorkspace);
        const payloadText = JSON.stringify(sanitized, null, 2);
        try {
          const blob = new Blob([payloadText], { type: 'application/json' });
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = 'workspace_config.v1.json';
          document.body.appendChild(a);
          a.click();
          a.remove();
          setTimeout(() => URL.revokeObjectURL(url), 1000);
          showToast('workspace_config.v1.json を書き出しました（アクセスキーは自動除外）');
        } catch (_e) {
          copyToClipboard(payloadText, '案件設定をクリップボードへコピーしました（アクセスキーは自動除外）');
        }
      }

      function bindCaseAndDriveControls() {
        const openAddBtn = document.getElementById('openAddCaseBtn');
        if (openAddBtn) openAddBtn.addEventListener('click', () => openCaseEditorFor(null));

        const cancelCaseBtn = document.getElementById('cancelCaseBtn');
        if (cancelCaseBtn) cancelCaseBtn.addEventListener('click', closeCaseEditor);

        const saveCaseBtn = document.getElementById('saveCaseBtn');
        if (saveCaseBtn) saveCaseBtn.addEventListener('click', () => { saveCaseFromEditor(); });

        const toggleDrivePanel = () => {
          const dp = document.getElementById('driveSetupPanel');
          const cp = document.getElementById('caseEditorPanel');
          if (cp) cp.hidden = true;
          if (dp) dp.hidden = !dp.hidden;
        };
        const openDriveBtn = document.getElementById('openDriveSetupBtn');
        if (openDriveBtn) openDriveBtn.addEventListener('click', toggleDrivePanel);
        const navDriveBtn = document.getElementById('navDriveSetupBtn');
        if (navDriveBtn) navDriveBtn.addEventListener('click', () => {
          setActiveMode('quick');
          const dp = document.getElementById('driveSetupPanel');
          const cp = document.getElementById('caseEditorPanel');
          if (cp) cp.hidden = true;
          if (dp) dp.hidden = false;
        });
        const openDriveEmptyBtn = document.getElementById('openDriveSetupEmptyBtn');
        if (openDriveEmptyBtn) openDriveEmptyBtn.addEventListener('click', () => {
          const dp = document.getElementById('driveSetupPanel');
          const cp = document.getElementById('caseEditorPanel');
          if (cp) cp.hidden = true;
          if (dp) dp.hidden = false;
        });
        const closeDriveBtn = document.getElementById('closeDriveSetupBtn');
        if (closeDriveBtn) closeDriveBtn.addEventListener('click', () => {
          const dp = document.getElementById('driveSetupPanel');
          if (dp) dp.hidden = true;
        });

        const copyGasBtn = document.getElementById('copyGasSetupBtn');
        if (copyGasBtn) {
          copyGasBtn.addEventListener('click', () => {
            const tpl = String(DATA.gasScriptTemplate || '');
            const ready = tpl.replaceAll('__STARTER_BASE_URL__', BASE);
            copyToClipboard(ready, '自動構築コードをコピーしました。Google Apps Script へ貼り付けて setupMyDrive を実行してください');
            setDriveSetupStatus('自動構築コードをコピーしました。script.new に貼り付けて setupMyDrive を1回実行してください。');
          });
        }

        const connectGasBtn = document.getElementById('connectGasDriveBtn');
        if (connectGasBtn) {
          connectGasBtn.addEventListener('click', () => {
            const url = document.getElementById('inpGasWebAppUrl').value.trim();
            const keyEl = document.getElementById('inpGasSyncKey');
            const key = keyEl ? keyEl.value.trim() : '';
            syncFromGasWebApp(url, key);
          });
        }

        const syncBtn = document.getElementById('syncMyDriveBtn');
        if (syncBtn) {
          syncBtn.addEventListener('click', () => {
            const conn = userWorkspace.drive_connection || {};
            if (conn.mode === 'gas_webapp' && conn.gas_webapp_url) {
              syncFromGasWebApp(conn.gas_webapp_url, conn.gas_sync_key);
            } else if (conn.mode === 'oauth_drive') {
              syncFromOauthDrive(conn.google_client_id || document.getElementById('inpGoogleClientId').value.trim());
            }
          });
        }

        const connectOauthBtn = document.getElementById('connectOauthDriveBtn');
        if (connectOauthBtn) {
          connectOauthBtn.addEventListener('click', () => {
            const cid = document.getElementById('inpGoogleClientId').value.trim() || DATA.googleClientId || '';
            provisionWithOauthDrive(cid);
          });
        }

        const backupFileInp = document.getElementById('inpWorkspaceBackupFile');
        if (backupFileInp) {
          backupFileInp.addEventListener('change', () => {
            const file = backupFileInp.files && backupFileInp.files[0];
            if (!file) return;
            if (typeof file.text === 'function') {
              file.text().then((txt) => importWorkspaceJsonText(txt));
            } else {
              const reader = new FileReader();
              reader.onload = () => importWorkspaceJsonText(String(reader.result || ''));
              reader.readAsText(file);
            }
          });
        }

        const exportBtn = document.getElementById('exportWorkspaceBtn');
        if (exportBtn) exportBtn.addEventListener('click', exportWorkspaceBackup);

        const disconnectBtn = document.getElementById('disconnectDriveBtn');
        if (disconnectBtn) {
          disconnectBtn.addEventListener('click', () => {
            oauthAccessToken = '';
            userWorkspace.drive_connection = createEmptyWorkspace().drive_connection;
            const gasInp = document.getElementById('inpGasWebAppUrl');
            if (gasInp) gasInp.value = '';
            const gasKeyInp = document.getElementById('inpGasSyncKey');
            if (gasKeyInp) gasKeyInp.value = '';
            saveUserWorkspace();
            renderDrivePills();
            setDriveSetupStatus('マイGoogleドライブとの接続を解除しました（ローカル登録案件は残ります）。');
            showToast('ドライブ接続を解除しました');
          });
        }

        const resetBrowserBtn = document.getElementById('resetBrowserWorkspaceBtn');
        if (resetBrowserBtn) {
          resetBrowserBtn.addEventListener('click', () => {
            const hasConfirm = typeof window !== 'undefined' && typeof window.confirm === 'function';
            if (hasConfirm && !window.confirm('このブラウザに保存されている案件・接続設定・アクセスキーをすべて消去しますか？（Googleドライブ側のファイルは消えません）')) {
              return;
            }
            oauthAccessToken = '';
            selectedDriveProduct = null;
            userWorkspace = createEmptyWorkspace();
            try {
              if (typeof localStorage !== 'undefined' && localStorage) {
                localStorage.removeItem(WORKSPACE_STORAGE_KEY);
              }
            } catch (_e) {}
            const gasInp = document.getElementById('inpGasWebAppUrl');
            if (gasInp) gasInp.value = '';
            const gasKeyInp = document.getElementById('inpGasSyncKey');
            if (gasKeyInp) gasKeyInp.value = '';
            document.getElementById('inpProduct').value = '';
            rebuildDriveFileIndex();
            renderDrivePills();
            refreshPrompt();
            setDriveSetupStatus('このブラウザの保存データをすべて初期化しました。');
            showToast('ブラウザ内の保存データを全消去しました');
          });
        }

        const searchInp = document.getElementById('inpMyCaseSearch');
        if (searchInp) {
          searchInp.addEventListener('input', () => {
            myCaseSearchQuery = searchInp.value;
            renderDrivePills();
          });
        }
      }

      function setActiveMode(nextMode) {
        activeMode = nextMode || 'quick';
        document.querySelectorAll('.tab-btn[data-mode]').forEach((b) => {
          b.setAttribute('aria-selected', String(b.getAttribute('data-mode') === activeMode));
        });
        refreshPrompt();
      }

      function refreshPrompt() {
        document.getElementById('quickWorkflowWrap').hidden = activeMode !== 'quick';
        document.getElementById('finisher').hidden = activeMode !== 'finisher';
        document.getElementById('pdcaFields').hidden = activeMode !== 'pdca';
        const refWrap = document.getElementById('referenceWrap');
        if (refWrap) refWrap.hidden = activeMode !== 'reference';
        const mobileDock = document.getElementById('mobileActionDock');
        if (mobileDock) mobileDock.hidden = activeMode !== 'quick';

        const noteMap = {
          quick: '案件・型・参考動画を選んで指示文をコピーし、Meta Museへ貼り付けてください。',
          finisher: 'Museの最後の返事と動画ファイルを選んで、テロップと左下矢印入りの完成動画を書き出します。',
          pdca: '投稿から2日後にTikTokの分析スクショ2枚を使って、伸び悩んだ1箇所だけを手直しします。',
          reference: '売れ筋のお手本動画ギャラリー・比較データ・管理者向けメニューを参照できます。'
        };
        document.getElementById('modeBarNote').textContent = noteMap[activeMode] || noteMap.quick;

        const labelMap = {
          quick: '現在裏側でセットされている指示文（編集不要・コピーボタンで自動コピーされます）',
          pdca: '現在裏側でセットされている改善用の指示文（スクショ2枚と一緒に貼り付け）'
        };
        document.getElementById('promptFrameLabel').textContent = labelMap[activeMode] || labelMap.quick;
        const activeDriveForSync = selectedDriveProduct || matchDriveProductByInput(document.getElementById('inpProduct').value.trim());
        ensureRefMatchesFormat(getCatalogCase(activeDriveForSync));
        renderFormatRadioCards();
        renderStep1RefVideos();
        updateDriveAndNextStepUi();
        updateStepperUi();
        const compiled = buildPromptText();
        document.getElementById('promptPreview').textContent = compiled;
        const step1Pre = document.getElementById('step1PromptPreview');
        if (step1Pre) step1Pre.textContent = compiled;
      }

      document.querySelectorAll('.tab-btn[data-mode]').forEach((btn) => {
        btn.addEventListener('click', () => {
          setActiveMode(btn.getAttribute('data-mode'));
        });
      });

      const goToStep3Btn = document.getElementById('goToStep3Btn');
      if (goToStep3Btn) {
        goToStep3Btn.addEventListener('click', () => {
          setActiveMode('finisher');
          if (typeof window.scrollTo === 'function') window.scrollTo({ top: 0, behavior: 'smooth' });
        });
      }

      document.querySelectorAll('[data-step-mode]').forEach((el) => {
        el.addEventListener('click', (ev) => {
          const mode = el.getAttribute('data-step-mode');
          if (!mode) return;
          ev.preventDefault();
          setActiveMode(mode);
          if (typeof window.scrollTo === 'function') window.scrollTo({ top: 0, behavior: 'smooth' });
        });
      });

      document.querySelectorAll('[data-foot-mode]').forEach((el) => {
        el.addEventListener('click', (ev) => {
          const mode = el.getAttribute('data-foot-mode');
          if (!mode) return;
          ev.preventDefault();
          setActiveMode(mode);
          if (typeof window.scrollTo === 'function') window.scrollTo({ top: 0, behavior: 'smooth' });
        });
      });

      // Bidirectional sync between plain-Japanese checkboxes, 3-axis radio cards, and advanced selects
      const chkFaceless = document.getElementById('chkFaceless');
      const chkSilent = document.getElementById('chkSilent');
      const chkClimaxFirst = document.getElementById('chkClimaxFirst');
      const selPersona = document.getElementById('selPersona');
      const selAudio = document.getElementById('selAudio');
      const selVideoStyle = document.getElementById('selVideoStyle');

      selVideoStyle.addEventListener('change', () => {
        const styleToFmt = {
          auto_mix: 'AUTO',
          spoken_ugc: 'T2',
          t1_payoff: 'T1',
          t2_switch: 'T2',
          t3_banter: 'T3',
          silent_macro: 'T4-A',
          before_after_drop: 'T4-B'
        };
        selectedFormatCode = styleToFmt[selVideoStyle.value] || 'AUTO';
        userPinnedFormat = true;
        step1RefVisibleLimit = 8;
        stepProgress.step1Copied = false;
        clearStep1RefSearch();
        syncSelectFromFormatCode(selectedFormatCode);
        const activeDrive = selectedDriveProduct || matchDriveProductByInput(document.getElementById('inpProduct').value.trim());
        ensureRefMatchesFormat(getCatalogCase(activeDrive));
        refreshPrompt();
      });

      if (chkClimaxFirst) {
        chkClimaxFirst.addEventListener('change', () => {
          climaxFirstOverride = chkClimaxFirst.checked;
          stepProgress.step1Copied = false;
          refreshPrompt();
        });
      }

      document.querySelectorAll('[data-ref-tab]').forEach((btn) => {
        btn.addEventListener('click', () => {
          refTabMode = btn.getAttribute('data-ref-tab') || 'list';
          if (refTabMode === 'custom') {
            selectedRefMode = 'custom';
          } else if (selectedRefMode === 'custom') {
            selectedRefMode = selectedCatalogRef ? 'video' : 'auto';
          }
          step1RefVisibleLimit = 8;
          stepProgress.step1Copied = false;
          refreshPrompt();
        });
      });

      const step1RefMoreBtn = document.getElementById('step1RefMoreBtn');
      if (step1RefMoreBtn) {
        step1RefMoreBtn.addEventListener('click', () => {
          step1RefVisibleLimit += 12;
          renderStep1RefVideos();
        });
      }

      const inpStep1RefSearch = document.getElementById('inpStep1RefSearch');
      if (inpStep1RefSearch) {
        inpStep1RefSearch.addEventListener('input', () => {
          step1RefVisibleLimit = 8;
          renderStep1RefVideos();
        });
      }

      ['inpProductMemo', 'inpCustomRefUrl', 'inpCustomRefMemo'].forEach((id) => {
        const el = document.getElementById(id);
        if (!el) return;
        el.addEventListener('input', () => {
          if (id === 'inpCustomRefUrl' || id === 'inpCustomRefMemo') {
            selectedRefMode = 'custom';
          }
          stepProgress.step1Copied = false;
          refreshPrompt();
        });
      });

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
        const mobileBtn = document.getElementById('mobileCopyPromptBtn');
        stepProgress.step1Copied = true;
        refreshPrompt();
        copyBtn.textContent = 'コピー完了（Meta Museへ）';
        if (mobileBtn) mobileBtn.textContent = 'コピー完了';
        if (copyBtnResetTimer) clearTimeout(copyBtnResetTimer);
        copyBtnResetTimer = setTimeout(() => {
          copyBtn.textContent = '指示文をコピーする';
          if (mobileBtn) mobileBtn.textContent = '指示文をコピー';
        }, 3200);
      }

      function handleCopyPromptClick() {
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
          '指示文をコピーしました。「Meta Muse を開く」へ進んで貼り付けてください',
          triggerStep1CopySuccess
        );
      }

      document.getElementById('copyPromptBtn').addEventListener('click', handleCopyPromptClick);
      const mobileCopyBtn = document.getElementById('mobileCopyPromptBtn');
      if (mobileCopyBtn) {
        mobileCopyBtn.addEventListener('click', handleCopyPromptClick);
      }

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

      // Active per-user workspace badge & greeting
      (function applyActiveUserProfileUi() {
        const badgeEl = document.getElementById('activeUserBadge');
        const emptyTxtEl = document.getElementById('emptyMyCasesText');
        if (ACTIVE_USER_PROFILE) {
          if (badgeEl) {
            badgeEl.textContent = '専用スペース：' + ACTIVE_USER_PROFILE;
            badgeEl.hidden = false;
          }
          if (emptyTxtEl) {
            emptyTxtEl.textContent = ACTIVE_USER_PROFILE + 'さんの専用スペースです。あなたが登録した案件だけがここに保存され、他の人のデータとは完全に分かれます。';
          }
        }
      })();

      // Per-user initial link issuer (single & bulk)
      (function wirePerUserIssuer() {
        const usersEl = document.getElementById('inpIssueUsers');
        const spaceEl = document.getElementById('inpIssueSharedSpace');
        const randEl = document.getElementById('chkIssueRandomSuffix');
        const outEl = document.getElementById('issuedLinksOutput');
        const capEl = document.getElementById('issuedLinksCaption');
        const copyUrlsBtn = document.getElementById('copyIssuedUrlsBtn');
        const copyMsgBtn = document.getElementById('copyIssuedMessageBtn');
        const previewLink = document.getElementById('openIssuedPreviewLink');
        if (!usersEl || !outEl) return;

        const randomCache = new Map();
        function getRandomSuffixFor(name) {
          if (!randomCache.has(name)) {
            const chars = 'abcdefghjkmnpqrstuvwxyz23456789';
            let code = '';
            for (let i = 0; i < 4; i++) {
              code += chars[Math.floor(Math.random() * chars.length)];
            }
            randomCache.set(name, code);
          }
          return randomCache.get(name);
        }

        function buildIssuedEntries() {
          const rawLines = String(usersEl.value || '')
            .split(/\\r?\\n/)
            .map((s) => s.trim())
            .filter(Boolean);
          const useRand = Boolean(randEl && randEl.checked);
          const rawSpace = String((spaceEl && spaceEl.value) || '').trim();
          let validSpace = '';
          if (rawSpace) {
            try {
              const u = new URL(rawSpace);
              const h = u.hostname.toLowerCase();
              if (u.protocol === 'https:' && (h === 'meta.ai' || h.endsWith('.meta.ai') || h === 'meta.com' || h.endsWith('.meta.com'))) {
                validSpace = u.href;
              }
            } catch (_e) {}
          }
          const baseRoot = BASE.replace(/\\/+$/, '') + '/';
          const items = [];
          rawLines.forEach((rawName) => {
            const baseKey = sanitizeUserProfileKey(rawName);
            if (!baseKey) return;
            const finalKey = useRand ? (baseKey.slice(0, 35) + '-' + getRandomSuffixFor(baseKey)) : baseKey;
            const params = new URLSearchParams();
            params.set('user', finalKey);
            if (validSpace) params.set('space', validSpace);
            items.push({
              label: rawName,
              key: finalKey,
              url: baseRoot + '?' + params.toString()
            });
          });
          return items;
        }

        function refreshIssuedLinks() {
          const items = buildIssuedEntries();
          if (items.length === 0) {
            outEl.textContent = '上の欄に相手の名前や番号を入力すると、ここに人別の専用リンクが表示されます。';
            if (capEl) capEl.textContent = '発行された人別の専用リンク';
            if (previewLink) previewLink.hidden = true;
            return items;
          }
          if (capEl) capEl.textContent = '発行された人別の専用リンク（' + items.length + '名分）';
          outEl.textContent = items.length === 1
            ? items[0].url
            : items.map((it) => it.label + '：' + it.url).join('\\n');
          if (previewLink) {
            previewLink.href = items[0].url;
            previewLink.hidden = false;
          }
          return items;
        }

        usersEl.addEventListener('input', refreshIssuedLinks);
        if (spaceEl) spaceEl.addEventListener('input', refreshIssuedLinks);
        if (randEl) randEl.addEventListener('change', refreshIssuedLinks);

        if (copyUrlsBtn) {
          copyUrlsBtn.addEventListener('click', () => {
            const items = refreshIssuedLinks();
            if (!items.length) {
              showToast('先に相手の名前や番号を入力してください');
              usersEl.focus();
              return;
            }
            const text = items.length === 1
              ? items[0].url
              : items.map((it) => it.label + '：' + it.url).join('\\n');
            copyToClipboard(text, items.length + '名分の専用リンクをコピーしました');
          });
        }

        if (copyMsgBtn) {
          copyMsgBtn.addEventListener('click', () => {
            const items = refreshIssuedLinks();
            if (!items.length) {
              showToast('先に相手の名前や番号を入力してください');
              usersEl.focus();
              return;
            }
            const msg = items.length === 1
              ? [
                  items[0].label + 'さん専用の動画制作スタジオをお送りします（初期状態・他の方とはデータが完全に分かれています）。',
                  '',
                  '▼ 専用リンク',
                  items[0].url,
                  '',
                  '【はじめての使い方（3ステップ）】',
                  '1. 上の専用リンクを開きます（右上に専用スペース名が表示されます）。',
                  '2. 自分の商品を「＋ 自分の案件を登録する」から登録します（素材管理したい場合は「マイドライブ設定」から自分専用フォルダを自動作成できます）。',
                  '3. 「指示文をコピーする」を押して Meta Muse に貼り付けると、台本と動画が完成します。'
                ].join('\\n')
              : [
                  '各自専用の動画制作スタジオのリンクをお送りします（初期状態・人ごとにデータが完全に分かれています）。',
                  '',
                  items.map((it) => '・' + it.label + 'さん：' + it.url).join('\\n'),
                  '',
                  '【はじめての使い方（3ステップ）】',
                  '1. ご自身の専用リンクを開きます。',
                  '2. 「＋ 自分の案件を登録する」から商品を登録します（必要に応じて「マイドライブ設定」から自分専用フォルダを作成できます）。',
                  '3. 「指示文をコピーする」を押して Meta Muse に貼り付けてご利用ください。'
                ].join('\\n');
            copyToClipboard(msg, items.length + '名分の初回案内メッセージをコピーしました');
          });
        }
      })();

      const sharedSpaceParam = new URLSearchParams(window.location.search).get('space');
      if (sharedSpaceParam) {
        try {
          const parsedSp = new URL(sharedSpaceParam);
          const h = parsedSp.hostname.toLowerCase();
          const isAllowedMetaHost = h === 'meta.ai' || h.endsWith('.meta.ai') || h === 'meta.com' || h.endsWith('.meta.com');
          if (parsedSp.protocol === 'https:' && isAllowedMetaHost) {
            const spLink = document.getElementById('openSharedSpaceLink');
            spLink.href = parsedSp.href;
            spLink.hidden = false;
            document.getElementById('navOpenMuseLink').href = parsedSp.href;
            const museWebEl = document.getElementById('openMuseWebLink');
            if (museWebEl) museWebEl.href = parsedSp.href;
            const musePdcaEl = document.getElementById('openMusePdcaLink');
            if (musePdcaEl) musePdcaEl.href = parsedSp.href;
            const museMobEl = document.getElementById('mobileOpenMuseLink');
            if (museMobEl) museMobEl.href = parsedSp.href;
          }
        } catch (_e) {}
      }

      document.getElementById('clearRefBtn').addEventListener('click', () => {
        selectedDriveProduct = null;
        selectedVesselPrompt = '';
        selectedRefVideo = null;
        selectedFormatCode = 'T2';
        userPinnedFormat = false;
        climaxFirstOverride = null;
        refTabMode = 'list';
        selectedRefMode = 'auto';
        selectedCatalogRef = null;
        step1RefVisibleLimit = 8;
        stepProgress.step1Copied = false;
        document.getElementById('inpProduct').value = '';
        if (document.getElementById('inpOffer')) document.getElementById('inpOffer').value = '';
        if (document.getElementById('inpProductMemo')) document.getElementById('inpProductMemo').value = '';
        if (document.getElementById('inpCustomRefUrl')) document.getElementById('inpCustomRefUrl').value = '';
        if (document.getElementById('inpCustomRefMemo')) document.getElementById('inpCustomRefMemo').value = '';
        clearStep1RefSearch();
        if (chkFaceless) chkFaceless.checked = false;
        if (selPersona) selPersona.value = 'auto_persona';
        if (chkSilent) chkSilent.checked = false;
        if (selAudio) selAudio.value = 'auto_best';
        if (chkClimaxFirst) chkClimaxFirst.checked = isClimaxFirstActive('T2');
        syncSelectFromFormatCode('T2');
        refreshPrompt();
      });

      // Open collapsed <details> and route workspace tabs when navigating to in-page anchors
      const HASH_MODE_MAP = {
        '#launch': 'quick',
        '#step1': 'quick',
        '#step2': 'quick',
        '#finisher': 'finisher',
        '#pdcaFields': 'pdca',
        '#catalog': 'reference',
        '#pairs': 'reference',
        '#feeds': 'reference'
      };
      function routeModeForHash(h) {
        const targetMode = HASH_MODE_MAP[h];
        if (targetMode && activeMode !== targetMode) {
          setActiveMode(targetMode);
        }
        if (h === '#pairs') {
          const d = document.getElementById('pairsDisclosure');
          if (d) d.open = true;
        } else if (h === '#feeds') {
          const d = document.getElementById('adminDisclosure');
          if (d) d.open = true;
        }
      }
      document.querySelectorAll('a[href^="#"]').forEach((link) => {
        if (link.hasAttribute('data-step-mode') || link.hasAttribute('data-foot-mode')) return;
        link.addEventListener('click', (ev) => {
          const targetHash = link.getAttribute('href') || '';
          if (HASH_MODE_MAP[targetHash]) {
            ev.preventDefault();
            routeModeForHash(targetHash);
            const targetEl = document.querySelector(targetHash);
            if (targetEl) targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
            history.replaceState(null, '', targetHash);
          }
        });
      });
      function handleHashDisclosure() {
        routeModeForHash(window.location.hash);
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

      function sanitizeBeginnerText(s) {
        return String(s || '')
          .replace(/AI肌変化BA/gi, 'AIによる肌変化の前後比較')
          .replace(/\\bPOV\\b/gi, '手元目線')
          .replace(/\\bCTA\\b/gi, '購入案内')
          .replace(/\\bCTR\\b/gi, 'クリック率')
          .replace(/\\bFoley\\b/gi, '生活音')
          .replace(/\\bJSON\\b/gi, '仕上げデータ')
          .replace(/\\bMOL\\b/g, '視聴前の気持ち')
          .replace(/\\bMOA\\b/g, '購入案内')
          .replace(/\\bPAYOFF\\b/g, '結果先出し')
          .replace(/\\bCHOOSE\\b/g, '疑問解消')
          .replace(/\\bSTOP\\b/g, '最初の引き止め')
          .replace(/\\bMonid\\b/gi, '動画データ')
          .replace(/オーガニック/g, '通常投稿')
          .replace(/\\bBA\\b/g, '前後比較')
          .replace(/\\bR15\\b/gi, '')
          .replace(/EX-\\d+/gi, '')
          .replace(/商材/g, '商品')
          .replace(/[［\\[(（]\\s*[］\\])）]/g, '')
          .replace(/\\s{2,}/g, ' ')
          .trim();
      }

      function canonicalVideoBase(name) {
        const base = String(name || '').split(/[\\\\/]/).pop().trim().toLowerCase();
        return base.replace(/\\s*[（(]\\d+[)）](?=\\.[^.]+$)/, '').trim();
      }

      function buildDriveFileIndex(driveAssets) {
        const idx = Object.create(null);
        if (!driveAssets || typeof driveAssets !== 'object') return idx;
        function addAsset(asset, productKey) {
          if (!asset || typeof asset !== 'object') return;
          const id = String(asset.id || '').trim();
          if (!id) return;
          idx[id] = {
            id,
            name: String(asset.name || '').trim(),
            mimeType: String(asset.mimeType || asset.kind || '').trim(),
            productKey: String(productKey || '').trim(),
          };
        }
        (driveAssets.usable_products || []).forEach((p) => {
          if (!p || typeof p !== 'object') return;
          const pk = String(p.product_key || '');
          if (p.primary_anchor_asset) addAsset(p.primary_anchor_asset, pk);
          (p.images || []).forEach((a) => addAsset(a, pk));
          (p.videos || []).forEach((a) => addAsset(a, pk));
          (p.red_conditional_videos || []).forEach((a) => addAsset(a, pk));
        });
        (driveAssets.shared_support_folders || []).forEach((folder) => {
          if (!folder || typeof folder !== 'object') return;
          const pk = String(folder.product_key || folder.name || '');
          (folder.assets || []).forEach((a) => addAsset(a, pk));
        });
        if (driveAssets.common_assets && Array.isArray(driveAssets.common_assets.sample_files)) {
          driveAssets.common_assets.sample_files.forEach((a) => addAsset(a, 'common_assets'));
        }
        return idx;
      }

      const DRIVE_FILE_INDEX = buildDriveFileIndex(typeof DATA !== 'undefined' && DATA ? DATA.driveAssets : null);
      const DRIVE_CANON_NAMES = new Set(
        Object.values(DRIVE_FILE_INDEX)
          .map((meta) => canonicalVideoBase(meta && meta.name))
          .filter(Boolean)
      );

      function rebuildDriveFileIndex() {
        const merged = {
          usable_products: getAllUserCases(),
          common_assets: (DATA && DATA.driveAssets && DATA.driveAssets.common_assets) || {}
        };
        const fresh = buildDriveFileIndex(merged);
        Object.keys(DRIVE_FILE_INDEX).forEach((k) => { delete DRIVE_FILE_INDEX[k]; });
        Object.assign(DRIVE_FILE_INDEX, fresh);
        DRIVE_CANON_NAMES.clear();
        Object.values(DRIVE_FILE_INDEX).forEach((meta) => {
          const base = canonicalVideoBase(meta && meta.name);
          if (base) DRIVE_CANON_NAMES.add(base);
        });
      }

      const DRIVE_ALLOWED_DOWNLOAD_HOSTS = ['drive.google.com', 'drive.usercontent.google.com', 'docs.google.com'];

      function sanitizeExternalHttpsUrl(rawUrl, allowedHosts) {
        const s = String(rawUrl || '').trim();
        if (!s) return '';
        try {
          const u = new URL(s);
          if (u.protocol !== 'https:') return '';
          if (Array.isArray(allowedHosts) && allowedHosts.length > 0) {
            const host = u.hostname.toLowerCase();
            const ok = allowedHosts.some((ah) => {
              const a = String(ah || '').toLowerCase();
              return host === a || host.endsWith('.' + a);
            });
            if (!ok) return '';
          }
          return u.href;
        } catch (_e) {
          return '';
        }
      }

      function normalizeClipSources(plan) {
        if (!plan || !Array.isArray(plan.clip_sources) || plan.clip_sources.length === 0) {
          return [];
        }
        const indexed = plan.clip_sources
          .filter((item) => item && typeof item === 'object')
          .map((item, idx) => {
            const clipNum = (item.clip !== undefined && item.clip !== null && Number.isFinite(Number(item.clip)))
              ? Number(item.clip)
              : idx;
            const kind = String(item.kind || '').trim().toLowerCase();
            let driveId = String(item.drive_id || '').trim();
            const rawUrl = String(item.download_url || item.url || '').trim();
            if (!driveId && rawUrl) {
              const m = rawUrl.match(/[?&]id=([A-Za-z0-9_-]{4,})/) || rawUrl.match(/\\/d\\/([A-Za-z0-9_-]{4,})/);
              if (m) driveId = m[1];
            }
            const safeRawUrl = sanitizeExternalHttpsUrl(rawUrl, DRIVE_ALLOWED_DOWNLOAD_HOSTS);
            const downloadUrl = safeRawUrl || (driveId ? ('https://drive.google.com/uc?export=download&id=' + encodeURIComponent(driveId)) : '');
            const fileHint = String(item.file || '').trim();
            const driveMeta = driveId ? (DRIVE_FILE_INDEX[driveId] || null) : null;
            const driveFileName = (driveMeta && driveMeta.name) ? String(driveMeta.name) : '';
            const label = sanitizeBeginnerText(item.label || item.scene || item.note || '');
            return {
              origIdx: idx,
              clip: clipNum,
              kind: kind || (driveId ? 'drive' : 'muse_video'),
              driveId,
              driveFileName,
              downloadUrl,
              fileHint,
              label,
            };
          });
        indexed.sort((a, b) => (a.clip - b.clip) || (a.origIdx - b.origIdx));
        return indexed.map((item, slotIdx) => ({
          slotIdx,
          clip: item.clip,
          kind: item.kind,
          driveId: item.driveId,
          driveFileName: item.driveFileName,
          downloadUrl: item.downloadUrl,
          fileHint: item.fileHint,
          label: item.label,
        }));
      }

      function matchClipsToSourceSlots(files, sources) {
        const list = Array.isArray(files) ? files.slice() : [];
        const srcList = Array.isArray(sources) ? sources : [];
        const slotFiles = new Array(srcList.length).fill(null);
        const usedIdx = new Set();

        if (list.length === 0 || srcList.length === 0) {
          return { slotFiles, unmatchedFiles: list };
        }

        function isDriveSlot(src) {
          const k = String((src && src.kind) || '').toLowerCase();
          return k === 'drive' || Boolean(src && src.driveId);
        }
        function isAiSlot(src) {
          const k = String((src && src.kind) || '').toLowerCase();
          return !isDriveSlot(src) && (k === 'muse_video' || k === 'ai' || k === 'generated');
        }
        function isKnownDriveOrCameraReal(fileObj) {
          const fname = String((fileObj && fileObj.name) || '');
          const canon = canonicalVideoBase(fname);
          return (
            Boolean(canon && DRIVE_CANON_NAMES.has(canon)) ||
            canon.endsWith('.mov') ||
            /^img[_-]?\\d+/i.test(canon) ||
            /[0-9a-f]{8}-[0-9a-f]{4}-/i.test(canon)
          );
        }

        // Pass 1: Exact ID / Drive filename / fileHint match
        for (let s = 0; s < srcList.length; s++) {
          const src = srcList[s];
          const fidLower = String(src.driveId || '').toLowerCase();
          const driveBase = canonicalVideoBase(src.driveFileName);
          const hintBase = canonicalVideoBase(src.fileHint);
          if (!fidLower && !driveBase && !hintBase) continue;
          const matches = [];
          for (let f = 0; f < list.length; f++) {
            if (usedIdx.has(f)) continue;
            const fnameLower = String((list[f] && list[f].name) || '').toLowerCase();
            const canonName = canonicalVideoBase(fnameLower);
            if (
              (fidLower && fnameLower.includes(fidLower)) ||
              (driveBase && canonName === driveBase) ||
              (hintBase && canonName === hintBase)
            ) {
              matches.push(f);
            }
          }
          if (matches.length === 1) {
            slotFiles[s] = list[matches[0]];
            usedIdx.add(matches[0]);
          }
        }

        // Pass 2: Unambiguous kind match
        const openDriveSlots = [];
        const openAiSlots = [];
        for (let s = 0; s < srcList.length; s++) {
          if (slotFiles[s] !== null) continue;
          if (isDriveSlot(srcList[s])) {
            openDriveSlots.push(s);
          } else if (isAiSlot(srcList[s])) {
            openAiSlots.push(s);
          }
        }

        if (openDriveSlots.length + openAiSlots.length > 0) {
          const driveCandidates = [];
          const aiCandidates = [];
          for (let f = 0; f < list.length; f++) {
            if (usedIdx.has(f)) continue;
            const canon = canonicalVideoBase(list[f] && list[f].name);
            if (isKnownDriveOrCameraReal(list[f])) {
              driveCandidates.push(f);
            } else if (canon.endsWith('.mp4') || canon.endsWith('.webm')) {
              aiCandidates.push(f);
            }
          }

          if (openDriveSlots.length > 0 && openAiSlots.length === 0) {
            const count = Math.min(openDriveSlots.length, driveCandidates.length);
            for (let i = 0; i < count; i++) {
              slotFiles[openDriveSlots[i]] = list[driveCandidates[i]];
              usedIdx.add(driveCandidates[i]);
            }
          } else if (openAiSlots.length > 0 && openDriveSlots.length === 0) {
            const count = Math.min(openAiSlots.length, aiCandidates.length);
            for (let i = 0; i < count; i++) {
              slotFiles[openAiSlots[i]] = list[aiCandidates[i]];
              usedIdx.add(aiCandidates[i]);
            }
          } else if (
            driveCandidates.length === openDriveSlots.length &&
            aiCandidates.length === openAiSlots.length
          ) {
            openDriveSlots.forEach((slotPos, idx) => {
              slotFiles[slotPos] = list[driveCandidates[idx]];
              usedIdx.add(driveCandidates[idx]);
            });
            openAiSlots.forEach((slotPos, idx) => {
              slotFiles[slotPos] = list[aiCandidates[idx]];
              usedIdx.add(aiCandidates[idx]);
            });
          } else {
            if (driveCandidates.length > 0 && driveCandidates.length <= openDriveSlots.length) {
              driveCandidates.forEach((fi, idx) => {
                slotFiles[openDriveSlots[idx]] = list[fi];
                usedIdx.add(fi);
              });
            }
            if (aiCandidates.length > 0 && aiCandidates.length <= openAiSlots.length) {
              aiCandidates.forEach((fi, idx) => {
                slotFiles[openAiSlots[idx]] = list[fi];
                usedIdx.add(fi);
              });
            }
          }
        }

        // Pass 3: Only when enough files exist for all slots, assign remaining open slots in selection order
        if (list.length >= srcList.length) {
          const remUnused = [];
          for (let f = 0; f < list.length; f++) {
            if (!usedIdx.has(f)) remUnused.push(f);
          }
          let r = 0;
          for (let s = 0; s < srcList.length && r < remUnused.length; s++) {
            if (slotFiles[s] === null) {
              slotFiles[s] = list[remUnused[r]];
              usedIdx.add(remUnused[r]);
              r++;
            }
          }
        }

        const unmatchedFiles = [];
        for (let f = 0; f < list.length; f++) {
          if (!usedIdx.has(f)) unmatchedFiles.push(list[f]);
        }
        return { slotFiles, unmatchedFiles };
      }

      function autoAlignClipsToSources(files, sources) {
        const list = Array.isArray(files) ? files.slice() : [];
        const srcList = Array.isArray(sources) ? sources : [];
        if (list.length < 2 || srcList.length < 2 || list.length < srcList.length) {
          return { files: list, reordered: false };
        }
        const matched = matchClipsToSourceSlots(list, srcList);
        if (matched.slotFiles.some((x) => x === null)) {
          return { files: list, reordered: false };
        }
        const reorderedFiles = matched.slotFiles.concat(matched.unmatchedFiles);
        const changed = reorderedFiles.some((fileObj, idx) => fileObj !== list[idx]);
        return { files: changed ? reorderedFiles : list, reordered: changed };
      }

      function updateSelectedClipSummary() {
        const dropEl = document.getElementById('fileDropText');
        const hintEl = document.getElementById('clipListHint');
        if (clipFiles.length > 0) {
          dropEl.textContent = '選択済み（' + clipFiles.length + '本）：' + clipFiles.map((f) => f.name).join(' ＋ ');
          hintEl.textContent = clipFiles.length + '本の動画を順番につなぎ、つなぎ目の無音をカットして仕上げます。';
        }
      }

      function renderHybridChecklistAndOrder() {
        const checklistEl = document.getElementById('hybridClipChecklist');
        const orderEl = document.getElementById('selectedClipsOrder');
        const sources = normalizeClipSources(finisherPlan);

        if (sources.length > 0) {
          checklistEl.hidden = false;
          const slotMatch = matchClipsToSourceSlots(clipFiles, sources);
          const rowsHtml = sources.map((src, idx) => {
            const isDrive = src.kind === 'drive' || Boolean(src.driveId);
            const isAi = src.kind === 'muse_video' || src.kind === 'ai' || src.kind === 'generated';
            const badgeText = isDrive ? 'マイドライブの実写' : (isAi ? 'Museで作った動画' : '手元の動画');
            const badgeCls = isDrive
              ? 'hybrid-slot-badge hybrid-slot-badge--drive'
              : (isAi ? 'hybrid-slot-badge hybrid-slot-badge--ai' : 'hybrid-slot-badge');
            const sceneLabel = src.label || ((idx + 1) + '本目のカット');
            const safeDlUrl = sanitizeExternalHttpsUrl(src.downloadUrl, DRIVE_ALLOWED_DOWNLOAD_HOSTS);
            const dlAnchor = safeDlUrl
              ? '<a class="link-action" href="' + esc(safeDlUrl) + '" target="_blank" rel="noopener">この実写素材を保存 ↗</a>'
              : '';
            const chosenFile = slotMatch.slotFiles[idx] || null;
            const statusHtml = chosenFile
              ? '<span class="hybrid-slot-status hybrid-slot-status--ok">選択済: ' + esc(chosenFile.name) + '</span>'
              : '<span class="hybrid-slot-status">未選択' + (src.driveFileName ? '（' + esc(src.driveFileName) + '）' : '') + '</span>';
            return (
              '<li class="hybrid-slot-row">' +
                '<div class="hybrid-slot-main">' +
                  '<span class="hybrid-slot-num">' + (idx + 1) + '本目</span>' +
                  '<span class="' + badgeCls + '">' + esc(badgeText) + '</span>' +
                  '<span class="hybrid-slot-label">' + esc(sceneLabel) + '</span>' +
                '</div>' +
                '<div class="hybrid-slot-side">' +
                  dlAnchor +
                  statusHtml +
                '</div>' +
              '</li>'
            );
          }).join('');
          checklistEl.innerHTML =
            '<p class="hybrid-checklist-title">この仕上げデータで使う動画リスト（計 ' + sources.length + '本）</p>' +
            '<ul class="hybrid-slot-list">' + rowsHtml + '</ul>';
        } else {
          checklistEl.hidden = true;
          checklistEl.innerHTML = '';
        }

        if (clipFiles.length >= 2) {
          orderEl.hidden = false;
          const orderRowsHtml = clipFiles.map((f, i) => {
            const slotNote = sources[i] && sources[i].label ? '（' + sources[i].label + '）' : '';
            return (
              '<li class="selected-clip-row">' +
                '<span class="selected-clip-name">' + (i + 1) + '. ' + esc(f.name) + esc(slotNote) + '</span>' +
                '<span class="selected-clip-actions">' +
                  '<button type="button" class="btn-outline clip-move-btn" data-move-idx="' + i + '" data-move-dir="-1" aria-label="' + (i + 1) + '本目を上へ移動"' + (i === 0 ? ' disabled' : '') + '>↑</button>' +
                  '<button type="button" class="btn-outline clip-move-btn" data-move-idx="' + i + '" data-move-dir="1" aria-label="' + (i + 1) + '本目を下へ移動"' + (i === clipFiles.length - 1 ? ' disabled' : '') + '>↓</button>' +
                '</span>' +
              '</li>'
            );
          }).join('');
          orderEl.innerHTML =
            '<p class="hybrid-checklist-title">つなぐ順番（↑↓で1タップ入替できます）</p>' +
            '<ul class="hybrid-slot-list">' + orderRowsHtml + '</ul>';

          orderEl.querySelectorAll('.clip-move-btn').forEach((btn) => {
            btn.addEventListener('click', () => {
              const idx = Number(btn.getAttribute('data-move-idx'));
              const dir = Number(btn.getAttribute('data-move-dir'));
              const target = idx + dir;
              if (target < 0 || target >= clipFiles.length) return;
              const tmp = clipFiles[idx];
              clipFiles[idx] = clipFiles[target];
              clipFiles[target] = tmp;
              updateSelectedClipSummary();
              renderHybridChecklistAndOrder();
              drawStaticPreviewFrame(1.0);
            });
          });
        } else {
          orderEl.hidden = true;
          orderEl.innerHTML = '';
        }
      }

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

        const hasFence = /\`\`\`(?:json)?\\s*([\\s\\S]*?)\`\`\`/i.test(trimmed);
        if (hasFence) {
          const fenceRegex = /\`\`\`(?:json)?\\s*([\\s\\S]*?)\`\`\`/gi;
          const fences = [];
          let fm;
          while ((fm = fenceRegex.exec(trimmed)) !== null) {
            fences.push(fm[1].trim());
          }
          for (let i = fences.length - 1; i >= 0; i--) {
            try {
              const p = JSON.parse(fences[i]);
              if (isFinisherObject(p)) return p;
            } catch (_e) {}
          }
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

      function normalizeAmateurUgcPlan(rawPlan) {
        if (!rawPlan || typeof rawPlan !== 'object' || Array.isArray(rawPlan)) {
          return rawPlan;
        }
        const out = JSON.parse(JSON.stringify(rawPlan));
        if (out.preserve_raw_decorations === true) {
          return out;
        }

        // 1. 0 deg horizontal lock on hook_tag
        if (out.hook_tag && typeof out.hook_tag === 'object') {
          out.hook_tag.angle = 0;
        }

        // 2. Badge normalization (preserve empty "" for T4-B arrow-only mode)
        if (typeof out.cta_badge_text === 'string' && out.cta_badge_text !== '') {
          if (out.cta_badge_text.includes('\\u203C') || out.cta_badge_text.includes('👇')) {
            out.cta_badge_text = 'ここから買えるよ';
          }
        }

        if (!Array.isArray(out.subtitles)) {
          return out;
        }

        const emojiClusterRe = /(?:\\p{Extended_Pictographic}(?:\\p{Emoji_Modifier}|\\uFE0F|\\u20E3)*(?:\\u200D\\p{Extended_Pictographic}(?:\\p{Emoji_Modifier}|\\uFE0F|\\u20E3)*)*|[#*0-9]\\uFE0F?\\u20E3|[\\u203C\\u2049\\u2139\\u26A0\\u2728\\u2757\\u2764]\\uFE0F?)/gu;
        const inlineTagRe = /\{\{(?:yellow|gold|pink|cyan):([^{}]+)\}\}/g;
        const emptyTagRe = /\\{\\{(?:yellow|gold|pink|cyan):\\s*\\}\\}/g;
        const ctaMarkers = ['左下の公式', 'カートに追加', 'ショップから'];

        function stripTagsLocal(s) {
          return String(s || '').replace(inlineTagRe, '$1');
        }
        function hasEmojiLocal(s) {
          emojiClusterRe.lastIndex = 0;
          return emojiClusterRe.test(String(s || ''));
        }
        function stripEmojisPreserveNewlines(s) {
          const cleaned = String(s || '')
            .replace(emojiClusterRe, '')
            .replace(/[\\uFE0F\\u200D\\u20E3\\p{Emoji_Modifier}]/gu, '')
            .replace(emptyTagRe, '');
          return cleaned
            .split('\\n')
            .map((ln) => ln.replace(/[ \\t]{2,}/g, ' ').trim())
            .filter(Boolean)
            .join('\\n');
        }
        function isPureEmojiCard(rawText) {
          const stripped = stripTagsLocal(rawText)
            .replace(emojiClusterRe, '')
            .replace(/[\\uFE0F\\u200D\\u20E3\\p{Emoji_Modifier}\\s]/gu, '');
          return stripped === '';
        }

        const normalTextIndices = [];
        let emojiTextCardCount = 0;

        for (let i = 0; i < out.subtitles.length; i++) {
          const sub = out.subtitles[i];
          if (!sub || typeof sub !== 'object') continue;
          // 1. 0 deg horizontal lock on every subtitle
          sub.angle = 0;

          const rawText = String(sub.text || '');
          if (!rawText.trim() || isPureEmojiCard(rawText)) {
            continue;
          }
          normalTextIndices.push(i);
          if (hasEmojiLocal(rawText)) {
            emojiTextCardCount++;
          }
        }

        // 3. Emoji spam stripper when >1 normal text cards contain emojis
        if (emojiTextCardCount > 1) {
          for (const idx of normalTextIndices) {
            const sub = out.subtitles[idx];
            sub.text = stripEmojisPreserveNewlines(sub.text);
            if (typeof sub.accent === 'string' && sub.accent) {
              sub.accent = stripEmojisPreserveNewlines(sub.accent).replace(/\\n/g, ' ').trim();
            }
          }
        }

        // 4. 70-80% clean white text lock (clear CTA accents, cap remaining accents at 3)
        const accentedIndices = [];
        for (const idx of normalTextIndices) {
          const sub = out.subtitles[idx];
          const plainTxt = stripTagsLocal(sub.text);
          if (ctaMarkers.some((mk) => plainTxt.includes(mk))) {
            sub.accent = '';
            continue;
          }
          if (String(sub.accent || '').trim() !== '') {
            accentedIndices.push(idx);
          }
        }

        if (accentedIndices.length > 3) {
          const n = accentedIndices.length;
          const keepIndices = new Set();
          for (let k = 0; k < 3; k++) {
            const pos = Math.min(n - 1, Math.floor(((k + 0.5) * n) / 3));
            keepIndices.add(accentedIndices[pos]);
          }
          for (const idx of accentedIndices) {
            if (!keepIndices.has(idx)) {
              out.subtitles[idx].accent = '';
            }
          }
        }

        return out;
      }

      function applyV16Layout(rawPlan) {
        if (!rawPlan || typeof rawPlan !== 'object' || Array.isArray(rawPlan)) {
          return rawPlan;
        }
        const out = JSON.parse(JSON.stringify(rawPlan));
        if (out.preserve_raw_decorations === true) {
          return out;
        }
        if (out.layout_version !== undefined && out.layout_version !== null && Number(out.layout_version) < 16) {
          return out;
        }
        const fmt = String(out.format || '').trim().toUpperCase();
        const emojiClusterRe = /(?:\\p{Extended_Pictographic}(?:\\p{Emoji_Modifier}|\\uFE0F|\\u20E3)*(?:\\u200D\\p{Extended_Pictographic}(?:\\p{Emoji_Modifier}|\\uFE0F|\\u20E3)*)*|[#*0-9]\\uFE0F?\\u20E3|[\\u203C\\u2049\\u2139\\u26A0\\u2728\\u2757\\u2764]\\uFE0F?)/gu;
        const inlineTagRe = /\\{\\{(?:yellow|gold|pink|cyan):([^{}]+)\\}\\}/g;
        const hasPureEmoji = Array.isArray(out.subtitles) && out.subtitles.some((s) => {
          if (!s || typeof s !== 'object') return false;
          const rt = String(s.text || '').trim();
          if (!rt) return false;
          const plain = rt
            .replace(inlineTagRe, '$1')
            .replace(emojiClusterRe, '')
            .replace(/[\\uFE0F\\u200D\\u20E3\\p{Emoji_Modifier}\\s]/gu, '');
          return plain === '';
        });
        if (fmt === 'T4-B' || hasPureEmoji) {
          return out;
        }

        out.layout_version = Math.max(16, Number(out.layout_version || 16));
        out.subtitle_anchor_y = Number(out.subtitle_anchor_y || 960);
        out.font_preset = String(out.font_preset || 'rounded_black').trim() || 'rounded_black';
        out.legal_note_font_preset = String(out.legal_note_font_preset || 'rounded_bold').trim() || 'rounded_bold';
        if (out.legal_note && String(out.legal_note).trim()) {
          if (out.legal_note_x === undefined) out.legal_note_x = 44;
          if (out.legal_note_y === undefined) out.legal_note_y = 202;
          if (out.legal_note_font_size === undefined) out.legal_note_font_size = 22;
          if (out.legal_note_stroke_px === undefined) out.legal_note_stroke_px = 2;
          if (out.legal_note_line_height === undefined) out.legal_note_line_height = 30;
        }
        if (out.hook_tag && typeof out.hook_tag === 'object') {
          out.hook_tag.angle = 0;
          out.hook_tag.enabled = false;
        }
        out.subtitle_font_size = Number(out.subtitle_font_size || 66);
        out.subtitle_stroke_px = Number(out.subtitle_stroke_px || 7);
        out.subtitle_line_height_px = Number(out.subtitle_line_height_px || 86);
        out.subtitle_max_width = Number(out.subtitle_max_width || 666);
        out.accent_scale = out.accent_scale !== undefined ? Number(out.accent_scale) : 1.0;

        if (!Array.isArray(out.subtitles)) return out;
        const mics = new Set(out.subtitles.map((s) => String((s && s.mic_profile) || '').trim().toLowerCase()).filter(Boolean));
        const voices = new Set(out.subtitles.map((s) => String((s && s.voice) || '').trim()).filter(Boolean));
        const isTwoSpeaker = fmt === 'T3' || mics.size >= 2 || voices.size >= 2 || mics.has('camera');

        let impactUsed = 0;
        for (const sub of out.subtitles) {
          if (!sub || typeof sub !== 'object') continue;
          sub.position = 'center';
          sub.angle = 0;
          if (!sub.lock_font_size) sub.font_size = out.subtitle_font_size;
          const rawAnim = String(sub.anim || 'none').trim().toLowerCase();
          if (rawAnim === 'impact' && impactUsed < 2) {
            sub.anim = 'impact';
            impactUsed++;
          } else {
            sub.anim = 'none';
          }
          const mic = String(sub.mic_profile || '').trim().toLowerCase();
          const tint = String(sub.speaker_tint || '').trim().toLowerCase();
          if (isTwoSpeaker && (mic === 'camera' || tint === 'ice_cyan')) {
            sub.speaker_tint = 'ice_cyan';
          } else if (tint === 'ice_cyan') {
            sub.speaker_tint = 'ice_cyan';
          } else if (isTwoSpeaker && mic === 'subject') {
            sub.speaker_tint = 'white';
          }
        }
        return out;
      }

      function resetFinisherControlsToDefault(forV16OrTrimmedPlan) {
        const spSel = document.getElementById('inpSpeed');
        if (spSel) spSel.value = forV16OrTrimmedPlan ? '1.0' : '1.15';
        const ttEl = document.getElementById('inpTrimTail');
        if (ttEl) ttEl.value = '0.45';
        const bsEl = document.getElementById('selBurnSubs');
        if (bsEl) bsEl.value = 'yes';
        const arEl = document.getElementById('inpArrowSec');
        if (arEl) arEl.value = '14.5';
        if (outCaptionInput) {
          outCaptionInput.value = '#PR 左下のリンクから詳細をチェックしてみてください #TikTokショップ';
        }
      }

      function ensureBrowserSubtitleTimings(plan) {
        if (!plan || !Array.isArray(plan.subtitles) || plan.subtitles.length === 0) {
          return false;
        }
        const needsTiming = plan.subtitles.some(
          (s) => s && typeof s === 'object' && !(Number(s.end || 0) > Number(s.start || 0))
        );
        if (!needsTiming) return false;
        const trims = Array.isArray(plan.clip_trims) ? plan.clip_trims : [];
        const shotDurs = trims
          .map((ct) => {
            if (!ct || typeof ct !== 'object') return 0;
            if (ct.end !== undefined && ct.end !== null && ct.end !== '') {
              return Math.max(0, Number(ct.end) - Number(ct.start || 0));
            }
            if (ct.duration !== undefined && ct.duration !== null && ct.duration !== '') {
              return Math.max(0, Number(ct.duration));
            }
            return 0;
          })
          .filter((d) => d > 0);
        if (shotDurs.length === plan.subtitles.length && shotDurs.length > 0) {
          let cur = 0;
          for (let i = 0; i < plan.subtitles.length; i++) {
            const sub = plan.subtitles[i];
            if (!sub || typeof sub !== 'object') continue;
            sub.start = Number(cur.toFixed(3));
            sub.end = Number((cur + shotDurs[i]).toFixed(3));
            cur += shotDurs[i];
          }
          return true;
        }
        const totalSpan = shotDurs.length > 0
          ? shotDurs.reduce((a, b) => a + b, 0)
          : plan.subtitles.length * 1.4;
        const weights = plan.subtitles.map((s) =>
          Math.max(1, stripTelopTags(String((s && s.text) || '')).replace(/\\s+/g, '').length)
        );
        const totalW = weights.reduce((a, b) => a + b, 0) || plan.subtitles.length;
        let cur = 0;
        for (let i = 0; i < plan.subtitles.length; i++) {
          const sub = plan.subtitles[i];
          if (!sub || typeof sub !== 'object') continue;
          const nxt = i === plan.subtitles.length - 1 ? totalSpan : cur + totalSpan * (weights[i] / totalW);
          sub.start = Number(cur.toFixed(3));
          sub.end = Number(nxt.toFixed(3));
          cur = nxt;
        }
        return true;
      }

      function parseFinisherInput(raw) {
        const parsed = extractJsonObject(raw);
        return parsed ? applyV16Layout(normalizeAmateurUgcPlan(parsed)) : null;
      }

      function applyParsedFinisherPlan(parsed, sourceLabel) {
        const normalized = applyV16Layout(normalizeAmateurUgcPlan(parsed));
        const autoTimed = ensureBrowserSubtitleTimings(normalized);
        finisherPlan = normalized;
        parsed = normalized;
        const isV16OrTrimmed = Boolean(
          Number(parsed.layout_version || 0) >= 16 ||
          (Array.isArray(parsed.clip_trims) && parsed.clip_trims.length > 0)
        );
        resetFinisherControlsToDefault(isV16OrTrimmed);

        jsonArea.removeAttribute('aria-invalid');
        const subCount = Array.isArray(parsed.subtitles) ? parsed.subtitles.length : 0;
        document.getElementById('jsonParseHint').textContent =
          (sourceLabel || '読み取り完了') + '：テロップ ' + subCount + '枚を自動セットしました（' + (parsed.product || '商品データ') + '）' +
          (autoTimed ? '（時刻未指定のため自動配分）' : '');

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
        if (typeof parsed.cta_arrow_from_sec === 'number' && Number.isFinite(parsed.cta_arrow_from_sec)) {
          document.getElementById('inpArrowSec').value = String(parsed.cta_arrow_from_sec);
        } else if (
          parsed.cta_arrow_from_beat !== undefined &&
          parsed.cta_arrow_from_beat !== null &&
          Array.isArray(parsed.subtitles) &&
          parsed.subtitles.length > 0
        ) {
          const bIdx = Math.max(0, Math.min(parsed.subtitles.length - 1, Math.round(Number(parsed.cta_arrow_from_beat)) - 1));
          document.getElementById('inpArrowSec').value = String(Number((parsed.subtitles[bIdx] && parsed.subtitles[bIdx].start) || 0));
        } else if (Array.isArray(parsed.subtitles) && parsed.subtitles.length > 0) {
          const maxEnd = parsed.subtitles.reduce((mx, s) => Math.max(mx, Number((s && s.end) || 0)), 0);
          if (maxEnd > 0) {
            document.getElementById('inpArrowSec').value = String(Number(Math.max(0, maxEnd - 2.5).toFixed(1)));
          }
        }
        if (typeof parsed.caption === 'string' && parsed.caption.trim()) {
          outCaptionInput.value = parsed.caption.trim();
        }
        const aligned = autoAlignClipsToSources(clipFiles, normalizeClipSources(finisherPlan));
        if (aligned.reordered) {
          clipFiles = aligned.files;
          updateSelectedClipSummary();
          showToast('仕上げデータの指定に合わせて動画の順番を自動で整えました');
        }
        renderHybridChecklistAndOrder();
        stepProgress.step3Ready = true;
        updateStepperUi();
        drawStaticPreviewFrame(1.0);
      }

      function syncPlanFromControls() {
        const raw = jsonArea.value.trim();
        if (!raw) {
          finisherPlan = null;
          resetFinisherControlsToDefault(false);
          jsonArea.removeAttribute('aria-invalid');
          document.getElementById('jsonParseHint').textContent =
            'まだ貼り付けられていません。先に動きを試したい時は「見本で動きを試す」を押してください。';
          stepProgress.step3Ready = clipFiles.length > 0;
          updateStepperUi();
          renderHybridChecklistAndOrder();
          drawStaticPreviewFrame(1.0);
          return;
        }
        try {
          const parsed = parseFinisherInput(raw);
          if (parsed) applyParsedFinisherPlan(parsed, '読み取り完了');
        } catch (_err) {
          finisherPlan = null;
          resetFinisherControlsToDefault(false);
          jsonArea.setAttribute('aria-invalid', 'true');
          document.getElementById('jsonParseHint').textContent =
            '仕上げデータが見つかりませんでした。Museの最後の返事を丸ごとコピーして貼り付けてください。';
          stepProgress.step3Ready = clipFiles.length > 0;
          updateStepperUi();
          renderHybridChecklistAndOrder();
          drawStaticPreviewFrame(1.0);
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
          const sources = normalizeClipSources(finisherPlan);
          const aligned = autoAlignClipsToSources(clipFiles, sources);
          if (aligned.reordered) {
            clipFiles = aligned.files;
            showToast('仕上げデータの指定に合わせて動画の順番を自動で整えました');
          }
          updateSelectedClipSummary();
          renderHybridChecklistAndOrder();
          statusEl.textContent = clipFiles.length + '本の動画を選択済 · 「完成動画を書き出す」または「プレビュー再生」を押せます';
          stepProgress.step3Ready = true;
          updateStepperUi();
          drawStaticPreviewFrame(1.0);
        } else {
          document.getElementById('fileDropText').textContent = 'ここを押して動画ファイルを選ぶ（複数まとめて選択OK）';
          document.getElementById('clipListHint').textContent = 'スマホやパソコンに保存した動画を選べます。';
          statusEl.textContent = '縦型プレビュー待機中（1に返事を貼り、2で動画を選ぶと反映されます）';
          stepProgress.step3Ready = Boolean(finisherPlan);
          updateStepperUi();
          renderHybridChecklistAndOrder();
          drawStaticPreviewFrame(1.0);
        }
      });

      function drawCoverVideoInRect(videoEl, zoom, panX, panY, rx, ry, rw, rh, aspectPanX = null) {
        const vw = videoEl.videoWidth || 1080;
        const vh = videoEl.videoHeight || 1920;
        const clampedZoom = Math.max(1.0, Math.min(2.50, Number(zoom || 1.0)));
        const hasAspectPanX = aspectPanX !== undefined && aspectPanX !== null && aspectPanX !== '';
        const px = Math.max(-1.0, Math.min(1.0, Number(hasAspectPanX ? aspectPanX : (panX || 0.0))));
        const py = Math.max(-1.0, Math.min(1.0, Number(panY || 0.0)));
        const scale = Math.max(rw / vw, rh / vh) * clampedZoom;
        const dw = vw * scale;
        const dh = vh * scale;
        const extraX = hasAspectPanX
          ? Math.max(0, dw - rw)
          : Math.max(0, (rw * clampedZoom) - rw);
        const extraY = Math.max(0, dh - rh);
        const dx = rx - ((dw - rw) / 2) - (px * (extraX / 2));
        const dy = ry - (extraY / 2) - (py * (extraY / 2));
        ctx.save();
        ctx.beginPath();
        ctx.rect(rx, ry, rw, rh);
        ctx.clip();
        ctx.drawImage(videoEl, dx, dy, dw, dh);
        ctx.restore();
      }

      function drawCoverVideo(videoEl, zoom, panX, panY, aspectPanX = null) {
        drawCoverVideoInRect(videoEl, zoom, panX, panY, 0, 0, 1080, 1920, aspectPanX);
      }

      const TELOP_ACCENT_STYLES = {
        yellow: { top: '#FFF59E', bottom: '#FFD028', outer: '#0D0E12', outerRatio: 0.30, shadowY: 5, shadowAlpha: 0.68 },
        gold: { top: '#FFF59E', bottom: '#FFD028', outer: '#0D0E12', outerRatio: 0.30, shadowY: 5, shadowAlpha: 0.68 },
        pink: { top: '#FFFFFF', bottom: '#FFFFFF', outer: '#E42C6A', outerRatio: 0.32, shadowY: 4, shadowAlpha: 0.72 },
        cyan: { top: '#D4FCFF', bottom: '#38C8F8', outer: '#0A121C', outerRatio: 0.30, shadowY: 5, shadowAlpha: 0.68 },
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

      function normalizeJetSubtitles(subtitles, maxChunkSec, minCharsToSplit = 20) {
        const limit = Number(maxChunkSec || 1.85);
        const minChars = Number(minCharsToSplit === undefined ? 20 : minCharsToSplit);
        const result = [];
        for (const sub of (Array.isArray(subtitles) ? subtitles : [])) {
          if (!sub || !sub.text) continue;
          const txt = String(sub.text).trim();
          const s = Number(sub.start || 0);
          const e = Number(sub.end || 0);
          const dur = e - s;
          const lines = txt.split('\\n').map((x) => x.trim()).filter(Boolean);
          const hasMulti = lines.length >= 2 || /[、。！？!?　 ]/.test(txt);
          const plainLen = stripTelopTags(txt).replace(/\\s+/g, '').length;
          if (dur <= limit || sub.lock_chunk || !hasMulti || (minChars > 0 && plainLen < minChars)) {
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

      function splitEmojiRuns(str) {
        const s = String(str || '');
        if (!s) return [];
        const re = /(?:\\p{Extended_Pictographic}(?:\\p{Emoji_Modifier}|\\uFE0F|\\u20E3)*(?:\\u200D\\p{Extended_Pictographic}(?:\\p{Emoji_Modifier}|\\uFE0F|\\u20E3)*)*|[#*0-9]\\uFE0F?\\u20E3|[\\u203C\\u2049\\u2139\\u26A0\\u2728\\u2757\\u2764]\\uFE0F?)/gu;
        const runs = [];
        let lastIdx = 0;
        let m;
        while ((m = re.exec(s)) !== null) {
          if (m.index > lastIdx) runs.push({ text: s.slice(lastIdx, m.index), isEmoji: false });
          runs.push({ text: m[0], isEmoji: true });
          lastIdx = m.index + m[0].length;
        }
        if (lastIdx < s.length) runs.push({ text: s.slice(lastIdx), isEmoji: false });
        return runs;
      }

      function drawColorEmojiRun(text, x, y, fs) {
        const emojiStack = '"Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif';
        ctx.save();
        ctx.font = fs + 'px ' + emojiStack;
        if (/[\\u203C\\u2049]/.test(text)) {
          ctx.shadowColor = '#FFFFFF';
          ctx.shadowBlur = 4;
          ctx.shadowOffsetX = 0;
          ctx.shadowOffsetY = 0;
          ctx.fillText(text, x, y);
        }
        ctx.shadowColor = 'rgba(0, 0, 0, 0.68)';
        ctx.shadowBlur = 8;
        ctx.shadowOffsetX = 0;
        ctx.shadowOffsetY = 3;
        ctx.fillText(text, x, y);
        ctx.restore();
      }

      function drawOverlays(timelineSec) {
        const burnSubs = document.getElementById('selBurnSubs').value === 'yes';
        const arrowStart = Number(document.getElementById('inpArrowSec').value || 10.6);

        const effectiveSubs = (finisherPlan && Array.isArray(finisherPlan.subtitles))
          ? ((finisherPlan.jet_cut === false)
              ? finisherPlan.subtitles
              : normalizeJetSubtitles(finisherPlan.subtitles, 1.85, (finisherPlan && finisherPlan.jet_cut === true) ? 0 : 20))
          : [];

        // Optional visual-only opening top hook tag (Y=265, 36px W8 white + 7px black stroke + inline color emoji, 0deg horizontal)
        if (burnSubs && finisherPlan && finisherPlan.hook_tag && finisherPlan.hook_tag.enabled !== false && finisherPlan.hook_tag.text) {
          const ht = finisherPlan.hook_tag;
          const htStart = Number(ht.start || 0);
          let htEnd = 4.2;
          if (ht.end !== undefined && ht.end !== null && ht.end !== '') {
            htEnd = Number(ht.end);
          } else if (ht.end_beat !== undefined && ht.end_beat !== null && effectiveSubs.length > 0) {
            const ebIdx = Math.max(0, Math.min(effectiveSubs.length - 1, Number(ht.end_beat) - 1));
            htEnd = Number((effectiveSubs[ebIdx] && effectiveSubs[ebIdx].end) || 4.2);
          }
          if (timelineSec >= htStart && timelineSec <= htEnd) {
            const htText = stripTelopTags(String(ht.text).replace(/\\n/g, ' ')).trim();
            const htY = Number(ht.y || 265);
            const htAngle = (ht.angle !== undefined && ht.angle !== null) ? Number(ht.angle) : 0;
            const htFontStack = '"Hiragino Kaku Gothic ProN", "BIZ UDPGothic", "Geist", sans-serif';
            const htEmojiStack = '"Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif';
            const htRuns = splitEmojiRuns(htText);
            let htFs = Number(ht.font_size || 36);
            let htMeasured = [];
            let htTotalW = 0;
            while (htFs >= 24) {
              htMeasured = [];
              htTotalW = 0;
              for (const r of htRuns) {
                const rfs = r.isEmoji ? (htFs + 2) : htFs;
                ctx.font = r.isEmoji ? (rfs + 'px ' + htEmojiStack) : ('800 ' + rfs + 'px ' + htFontStack);
                const w = ctx.measureText(r.text).width + (r.isEmoji ? Math.max(2, rfs * 0.05) : 0);
                htMeasured.push({ text: r.text, isEmoji: r.isEmoji, fs: rfs, w });
                htTotalW += w;
              }
              if (htTotalW <= 860) break;
              htFs -= 2;
            }
            ctx.save();
            ctx.translate(540, htY);
            if (Math.abs(htAngle) > 0.05) ctx.rotate((htAngle * Math.PI) / 180);
            ctx.textBaseline = 'middle';
            ctx.textAlign = 'left';
            ctx.lineJoin = 'round';
            let hcx = -htTotalW / 2;
            htMeasured.forEach((r) => {
              if (!r.isEmoji) {
                ctx.font = '800 ' + r.fs + 'px ' + htFontStack;
                ctx.save();
                ctx.shadowColor = 'rgba(0, 0, 0, 0.68)';
                ctx.shadowBlur = 10;
                ctx.shadowOffsetY = 4;
                ctx.lineWidth = Math.max(10, Math.round(r.fs * (14 / 36)));
                ctx.strokeStyle = '#0D0E12';
                ctx.strokeText(r.text, hcx, 0);
                ctx.restore();
                ctx.fillStyle = '#FFFFFF';
                ctx.fillText(r.text, hcx, 0);
              } else {
                drawColorEmojiRun(r.text, hcx, 0, r.fs);
              }
              hcx += r.w;
            });
            ctx.restore();
          }
        }

        if (burnSubs && effectiveSubs.length > 0) {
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
            const hasLineScales = Array.isArray(activeSub.line_scales) && activeSub.line_scales.length > 0;
            const requestedFs = (activeSub.font_size !== undefined && activeSub.font_size !== null)
              ? Math.max(40, Math.min(124, Math.round(Number(activeSub.font_size))))
              : 62;
            const isV16 = Boolean(finisherPlan && Number(finisherPlan.layout_version || 0) >= 16);
            const SUBTITLE_MAX_W = (hasLineScales || requestedFs > 62 || animMode === 'impact') ? 880 : 820;
            const SUBTITLE_POS_Y = { center: 980, lower: 1310, upper: 360 };
            const ACCENT_SCALE = 1.12;
            const effMaxW = isV16 ? Number(finisherPlan.subtitle_max_width || 666) : SUBTITLE_MAX_W;
            const effAccentScale = isV16 ? Number(finisherPlan.accent_scale !== undefined ? finisherPlan.accent_scale : 1.0) : ACCENT_SCALE;
            const v16FontPreset = String((finisherPlan && finisherPlan.font_preset) || 'rounded_black').toLowerCase();
            const v16Family = v16FontPreset === 'maru_black'
              ? '"ZenMaruGothic", "MPLUSRounded1c", "Hiragino Kaku Gothic ProN", sans-serif'
              : (v16FontPreset === 'klee_semibold'
                  ? '"KleeOne", "MPLUSRounded1c", "Hiragino Kaku Gothic ProN", sans-serif'
                  : '"MPLUSRounded1c", "Hiragino Kaku Gothic ProN", "BIZ UDPGothic", sans-serif');
            const v16Weight = v16FontPreset === 'rounded_extrabold'
              ? '800 '
              : (v16FontPreset === 'rounded_bold' ? '700 ' : (v16FontPreset === 'klee_semibold' ? '600 ' : '900 '));
            const fontStack = isMincho
              ? '"Hiragino Mincho ProN", "YuMincho", "Noto Serif JP", serif'
              : (isV16 ? v16Family : '"Hiragino Kaku Gothic ProN", "BIZ UDPGothic", "Geist", sans-serif');
            const emojiStack = '"Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif';
            const fontWeight = isMincho ? '700 ' : (isV16 ? v16Weight : '800 ');
            const isIceCyanSpeaker = String(activeSub.speaker_tint || '').toLowerCase() === 'ice_cyan'
              || (isV16 && String(activeSub.mic_profile || '').toLowerCase() === 'camera');

            const parsedLines = lines.map((ln) => parseTelopSegments(ln, acc, accColor));

            function measureParsedLine(segs, fs) {
              const accFs = effAccentScale <= 1.001 ? fs : Math.max(fs + 2, Math.round(fs * effAccentScale));
              let totalW = 0;
              const segRuns = [];
              for (const seg of segs) {
                const runFs = seg.color ? accFs : fs;
                const runs = splitEmojiRuns(seg.text).map((r) => {
                  ctx.font = r.isEmoji ? (runFs + 'px ' + emojiStack) : (fontWeight + runFs + 'px ' + fontStack);
                  const w = ctx.measureText(r.text).width + (r.isEmoji ? Math.max(2, runFs * 0.05) : 0);
                  totalW += w;
                  return { text: r.text, isEmoji: r.isEmoji, color: seg.color, fs: runFs, w };
                });
                segRuns.push(runs);
              }
              return { segs, segRuns, totalW, accFs };
            }

            ctx.save();
            let fontSize = requestedFs;
            let lineFontSizes = [];
            if (hasLineScales) {
              lineFontSizes = parsedLines.map((segs, idx) => {
                const rawSc = idx < activeSub.line_scales.length ? Number(activeSub.line_scales[idx]) : 1.0;
                const sc = Math.max(0.60, Math.min(1.80, isNaN(rawSc) ? 1.0 : rawSc));
                const targetSz = Math.round(requestedFs * sc);
                const minSz = Math.min(44, Math.max(32, targetSz));
                let lfs = Math.max(minSz, targetSz);
                while (lfs > minSz && measureParsedLine(segs, lfs).totalW > effMaxW) {
                  lfs -= 2;
                }
                return lfs;
              });
            } else {
              while (fontSize > 44 && parsedLines.some((segs) => measureParsedLine(segs, fontSize).totalW > effMaxW)) {
                fontSize -= 2;
              }
              lineFontSizes = parsedLines.map(() => fontSize);
            }

            const posKey = String(activeSub.position || 'center').trim().toLowerCase();
            const anchorY = posKey === 'upper_mid' ? 520 : (SUBTITLE_POS_Y[posKey] || 980);
            const effAnchorY = isV16 ? Number(finisherPlan.subtitle_anchor_y || 960) : anchorY;
            let lineYs = [];
            if (lines.length === 1) {
              lineYs = [effAnchorY];
            } else if (!hasLineScales) {
              const lineStep = isV16
                ? Math.max(Math.round(fontSize * 1.18), Math.round(Number(finisherPlan.subtitle_line_height_px || 86) * (fontSize / Math.max(1, requestedFs))))
                : Math.round(fontSize * 1.22);
              const baseY = effAnchorY - ((lines.length - 1) * (lineStep / 2));
              lineYs = lines.map((_ln, idx) => baseY + idx * lineStep);
            } else {
              const steps = [];
              for (let si = 0; si < lines.length - 1; si++) {
                steps.push(Math.round(((lineFontSizes[si] + lineFontSizes[si + 1]) / 2) * 1.26));
              }
              const totalSpan = steps.reduce((a, b) => a + b, 0);
              let curY = effAnchorY - totalSpan / 2;
              lineYs.push(curY);
              steps.forEach((st) => {
                curY += st;
                lineYs.push(curY);
              });
            }

            const subStart = Number(activeSub.start || 0);
            const subEnd = Number(activeSub.end || subStart + 1.0);
            const subDur = Math.max(0.1, subEnd - subStart);
            let staggerOff = Math.max(0.32, Math.min(0.65, subDur * 0.44));
            if (staggerOff >= subDur - 0.08) staggerOff = subDur * 0.44;
            const staggerAt = subStart + staggerOff;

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
              if (animMode === 'impact' && elapsed < 0.14) {
                const u = elapsed / 0.14;
                popScale = 1 + 0.18 * (1 - u) * (1 - u);
                popDy = -Math.round(26 * Math.sin(Math.PI * u) * (1 - u));
              } else if (animMode !== 'none' && elapsed < 0.09) {
                const p = 1 - (elapsed / 0.09);
                popScale = 1 + 0.13 * p * p;
                popDy = Math.round(14 * p * p);
              }

              const lfs = lineFontSizes[idx] || fontSize;
              const lay = measureParsedLine(segs, lfs);
              const y = lineYs[idx];
              let cursorX = 540 - lay.totalW / 2;
              const items = [];
              lay.segRuns.forEach((runs) => {
                runs.forEach((r) => {
                  items.push({
                    text: r.text,
                    isEmoji: r.isEmoji,
                    color: r.color,
                    fs: r.fs,
                    x: cursorX,
                    y: y - (r.color ? Math.round(lfs * 0.02) : 0),
                  });
                  cursorX += r.w;
                });
              });

              ctx.save();
              ctx.translate(540, y + popDy);
              ctx.scale(popScale, popScale);
              ctx.translate(-540, -y);

              if (isMincho) {
                // Pass 1: 2-layer soft shadow + crisp 4px dark rim (text runs only)
                items.forEach((it) => {
                  if (it.isEmoji) return;
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
                  ctx.shadowBlur = 16;
                  ctx.shadowOffsetY = 6;
                  ctx.lineWidth = Math.max(8, Math.round(it.fs * 0.14));
                  ctx.strokeStyle = '#101216';
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();

                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, 0.84)';
                  ctx.shadowBlur = 4;
                  ctx.shadowOffsetY = 2;
                  ctx.lineWidth = Math.max(8, Math.round(it.fs * 0.14));
                  ctx.strokeStyle = '#101216';
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();
                });
                // Pass 2: crisp white / champagne gold fill (text runs only)
                items.forEach((it) => {
                  if (it.isEmoji) return;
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
                // Pass 1a: drop shadow + outer dark outlines for normal text runs
                items.forEach((it) => {
                  if (it.isEmoji || it.color) return;
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, 0.68)';
                  ctx.shadowBlur = 12;
                  ctx.shadowOffsetY = 5;
                  ctx.lineWidth = isV16 ? (Number(finisherPlan.subtitle_stroke_px || 7) * 2) : Math.max(14, Math.round(it.fs * 0.30));
                  ctx.strokeStyle = '#0D0E12';
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();
                });
                // Pass 1b: drop shadow + single crisp outer outline for accent text runs
                items.forEach((it) => {
                  if (it.isEmoji || !it.color) return;
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  const spec = TELOP_ACCENT_STYLES[it.color];
                  ctx.save();
                  ctx.shadowColor = 'rgba(0, 0, 0, ' + (spec.shadowAlpha || 0.68) + ')';
                  ctx.shadowBlur = 12;
                  ctx.shadowOffsetY = spec.shadowY || 5;
                  ctx.lineWidth = isV16 ? (Number(finisherPlan.subtitle_stroke_px || 7) * 2) : Math.max(16, Math.round(it.fs * spec.outerRatio));
                  ctx.strokeStyle = spec.outer;
                  ctx.strokeText(it.text, it.x, it.y);
                  ctx.restore();
                });
                // Pass 2: pure white (or T3 ice-cyan) normal fill & crisp accent fill (text runs only)
                items.forEach((it) => {
                  if (it.isEmoji) return;
                  ctx.font = fontWeight + it.fs + 'px ' + fontStack;
                  if (it.color) {
                    const spec = TELOP_ACCENT_STYLES[it.color];
                    if (spec.top === spec.bottom) {
                      ctx.fillStyle = spec.top;
                    } else {
                      const grad = ctx.createLinearGradient(0, it.y - it.fs * 0.52, 0, it.y + it.fs * 0.52);
                      grad.addColorStop(0, spec.top);
                      grad.addColorStop(1, spec.bottom);
                      ctx.fillStyle = grad;
                    }
                  } else if (isIceCyanSpeaker) {
                    const grad = ctx.createLinearGradient(0, it.y - it.fs * 0.52, 0, it.y + it.fs * 0.52);
                    grad.addColorStop(0, '#D8F8FF');
                    grad.addColorStop(1, '#98E4FF');
                    ctx.fillStyle = grad;
                  } else {
                    ctx.fillStyle = '#FFFFFF';
                  }
                  ctx.fillText(it.text, it.x, it.y);
                });
              }

              // Pass 3: full-color emoji runs with drop shadow only (never black strokeText over emojis)
              items.forEach((it) => {
                if (!it.isEmoji) return;
                drawColorEmojiRun(it.text, it.x, it.y, it.fs);
              });
              ctx.restore();
            });
            ctx.restore();
          }
        }

        // Optional top-left compliant micro-disclaimer (20px W6 legacy / 22px MPLUSRounded1c Bold Y=202 v16)
        if (finisherPlan && finisherPlan.legal_note && String(finisherPlan.legal_note).trim()) {
          const lnLines = String(finisherPlan.legal_note).split('\\n').map((x) => x.trim()).filter(Boolean);
          if (lnLines.length > 0) {
            const lnV16 = Number(finisherPlan.layout_version || 0) >= 16;
            const lnX = lnV16 ? Number(finisherPlan.legal_note_x || 44) : 34;
            const lnY0 = lnV16 ? Number(finisherPlan.legal_note_y || 202) : 124;
            const lnFs = lnV16 ? Number(finisherPlan.legal_note_font_size || 22) : 20;
            const lnStep = lnV16 ? Number(finisherPlan.legal_note_line_height || 30) : 27;
            const lnStroke = lnV16 ? Number(finisherPlan.legal_note_stroke_px || 2) * 2 : 4;
            ctx.save();
            ctx.font = lnV16
              ? ('700 ' + lnFs + 'px "MPLUSRounded1c", "Hiragino Kaku Gothic ProN", "BIZ UDPGothic", sans-serif')
              : '600 20px "Hiragino Kaku Gothic ProN", "BIZ UDPGothic", "Geist", sans-serif';
            ctx.textAlign = 'left';
            ctx.textBaseline = 'top';
            ctx.lineJoin = 'round';
            lnLines.forEach((ln, idx) => {
              const ly = lnY0 + idx * lnStep;
              ctx.save();
              ctx.shadowColor = 'rgba(0, 0, 0, 0.67)';
              ctx.shadowBlur = 6;
              ctx.shadowOffsetY = 2;
              ctx.lineWidth = lnStroke;
              ctx.strokeStyle = '#0D0E12';
              ctx.strokeText(ln, lnX, ly);
              ctx.restore();
              ctx.fillStyle = '#FFFFFF';
              ctx.fillText(ln, lnX, ly);
            });
            ctx.restore();
          }
        }

        if (timelineSec >= arrowStart) {
          const bounceY = Math.round(16 * (0.5 + 0.5 * Math.sin(8.8 * timelineSec)));
          const arrowCx = 154;

          const rawBadge = finisherPlan && finisherPlan.cta_badge_text !== undefined
            ? finisherPlan.cta_badge_text
            : 'ここから買えるよ';
          const badgeText = rawBadge === null ? '' : String(rawBadge).trim();

          ctx.save();
          ctx.textBaseline = 'middle';
          ctx.lineJoin = 'round';

          // Line 1: 0deg straight horizontal coral-pink stroked white text + inline emoji (ZERO tilt, ZERO pill box)
          if (badgeText) {
            const bStack = '"Hiragino Kaku Gothic ProN", "BIZ UDPGothic", "Geist", sans-serif';
            const eStack = '"Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif';
            const runs = splitEmojiRuns(badgeText);
            let bfs = 38;
            let measured = [];
            let totalW = 0;
            while (bfs >= 24) {
              measured = [];
              totalW = 0;
              for (const r of runs) {
                const rfs = r.isEmoji ? (bfs + 2) : bfs;
                ctx.font = r.isEmoji ? (rfs + 'px ' + eStack) : ('800 ' + rfs + 'px ' + bStack);
                const w = ctx.measureText(r.text).width + (r.isEmoji ? 2 : 0);
                measured.push({ text: r.text, isEmoji: r.isEmoji, fs: rfs, w });
                totalW += w;
              }
              if (totalW <= 252) break;
              bfs -= 2;
            }
            const line1Y = 1236 + bounceY;
            ctx.textAlign = 'left';
            let cx = arrowCx - totalW / 2;
            measured.forEach((r) => {
              if (!r.isEmoji) {
                ctx.font = '800 ' + r.fs + 'px ' + bStack;
                ctx.save();
                ctx.shadowColor = 'rgba(0, 0, 0, 0.67)';
                ctx.shadowBlur = 8;
                ctx.shadowOffsetY = 4;
                ctx.lineWidth = Math.max(12, Math.round(r.fs * (16 / 38)));
                ctx.strokeStyle = '#E42C6A';
                ctx.strokeText(r.text, cx, line1Y);
                ctx.restore();

                ctx.fillStyle = '#FFFFFF';
                ctx.fillText(r.text, cx, line1Y);
              } else {
                drawColorEmojiRun(r.text, cx, line1Y, r.fs);
              }
              cx += r.w;
            });
          }

          // Sleek straight vertical pure vivid red downward arrow (#F42434, 0deg, no white sticker outline)
          const shaftTop = (badgeText ? 1280 : 1258) + bounceY;
          const headY = 1344 + bounceY;
          const tipY = 1394 + bounceY;
          ctx.save();
          ctx.beginPath();
          ctx.moveTo(arrowCx - 14, shaftTop);
          ctx.lineTo(arrowCx + 14, shaftTop);
          ctx.lineTo(arrowCx + 14, headY);
          ctx.lineTo(arrowCx + 39, headY);
          ctx.lineTo(arrowCx, tipY);
          ctx.lineTo(arrowCx - 39, headY);
          ctx.lineTo(arrowCx - 14, headY);
          ctx.closePath();
          ctx.shadowColor = 'rgba(0, 0, 0, 0.67)';
          ctx.shadowBlur = 10;
          ctx.shadowOffsetY = 4;
          ctx.fillStyle = '#F42434';
          ctx.fill();
          ctx.restore();
          ctx.restore();
        }
      }

      function drawStaticPreviewFrame(demoSec) {
        ctx.fillStyle = CANVAS_INK;
        ctx.fillRect(0, 0, 1080, 1920);
        ctx.fillStyle = CANVAS_MUTED;
        ctx.font = '600 38px "Geist", "Hiragino Kaku Gothic ProN", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('完成動画プレビュー（スマホ縦画面）', 540, 680);
        ctx.font = '400 28px "Geist", "Hiragino Kaku Gothic ProN", sans-serif';
        if (clipFiles.length > 0 && finisherPlan) {
          ctx.fillText('動画 ' + clipFiles.length + '本 ＋ テロップ読込済', 540, 748);
          ctx.fillText('「プレビュー再生」または「完成動画を書き出す」を押せます', 540, 796);
        } else if (clipFiles.length > 0) {
          ctx.fillText('動画 ' + clipFiles.length + '本 選択済', 540, 748);
          ctx.fillText('1にMuseの返事を貼るか、このまま再生・書き出しできます', 540, 796);
        } else if (finisherPlan) {
          ctx.fillText('テロップ読込済 · 2で動画を選ぶと合成できます', 540, 748);
        } else {
          ctx.fillText('1にMuseの返事を貼り、2で動画を選ぶと', 540, 748);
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
          statusEl.textContent = '先に2番で動画ファイルを選ぶか、「見本で動きを試す」を押してから再生してください';
          showToast('先に2番で動画を選ぶか、「見本で動きを試す」を押してください');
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
          showToast('先に「2. 動画ファイルを選ぶ」から動画を選択してください');
          document.getElementById('inpClipFiles').focus();
          return;
        }
        const requiredSources = normalizeClipSources(finisherPlan);
        if (requiredSources.length > clipFiles.length) {
          const missMsg =
            'この仕上げデータでは ' + requiredSources.length + ' 本の動画を使います（現在 ' + clipFiles.length + ' 本選択中）。上のリストを確認して残りの動画もまとめて選んでください';
          statusEl.textContent = missMsg;
          showToast(missMsg);
          return;
        }
        if (isRendering) return;
        isRendering = true;
        if (previewAnimId) cancelAnimationFrame(previewAnimId);
        dlLink.hidden = true;

        if (document.fonts && typeof document.fonts.load === 'function') {
          await document.fonts.load('900 66px "MPLUSRounded1c"').catch(() => {});
          await document.fonts.load('700 22px "MPLUSRounded1c"').catch(() => {});
        }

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

        const clipTrims = (finisherPlan && Array.isArray(finisherPlan.clip_trims) && finisherPlan.clip_trims.length > 0)
          ? finisherPlan.clip_trims
          : null;
        const useAssembledTimeline = clipTrims !== null;
        const effectiveSubsForZoom = (finisherPlan && Array.isArray(finisherPlan.subtitles))
          ? ((finisherPlan.jet_cut === false) ? finisherPlan.subtitles : normalizeJetSubtitles(finisherPlan.subtitles, 1.85, (finisherPlan && finisherPlan.jet_cut === true) ? 0 : 20))
          : [];
        const autoJumpZoom = !clipTrims && (!finisherPlan || finisherPlan.jet_cut !== false);
        let shotPlan;
        try {
          shotPlan = clipTrims
            ? clipTrims.map((ct, idx) => {
                const rawVal = ct && ct.clip !== undefined ? ct.clip : idx;
                const rawClip = rawVal !== null ? rawVal : idx;
                let resolvedIdx = -1;
                if (typeof rawClip === 'number' && Number.isFinite(rawClip)) {
                  resolvedIdx = Math.max(0, Math.min(clipFiles.length - 1, Math.trunc(rawClip)));
                } else if (typeof rawClip === 'string' && /^\\s*\\d+\\s*$/.test(rawClip)) {
                  resolvedIdx = Math.max(0, Math.min(clipFiles.length - 1, parseInt(rawClip, 10)));
                } else {
                  const targetCanon = canonicalVideoBase(String(rawClip));
                  resolvedIdx = clipFiles.findIndex((f) => {
                    const fName = String((f && f.name) || '');
                    return fName === String(rawClip) || (targetCanon && canonicalVideoBase(fName) === targetCanon);
                  });
                  if (resolvedIdx < 0) {
                    throw new Error('仕上げデータのカット指定（clip: ' + String(rawClip) + '）に対応する動画が見つかりません');
                  }
                }
                return { clipIdx: resolvedIdx, ct: ct || {} };
              })
            : clipFiles.map((_f, idx) => ({ clipIdx: idx, ct: null }));
        } catch (planErr) {
          statusEl.textContent = '書き出しエラー：' + (planErr && planErr.message ? planErr.message : String(planErr));
          [canvasStream, destNode && destNode.stream, mixedStream].forEach((st) => {
            if (st && typeof st.getTracks === 'function') {
              st.getTracks().forEach((t) => { try { t.stop(); } catch (_e) {} });
            }
          });
          audioCtx.close().catch(() => {});
          isRendering = false;
          exportBtn.disabled = false;
          previewBtn.disabled = false;
          return;
        }

        const clipUrls = clipFiles.map((f) => URL.createObjectURL(f));
        const secVideoEl = document.createElement('video');
        secVideoEl.muted = true;
        secVideoEl.playsInline = true;
        let recorderStarted = false;
        let loadedClipIdx = -1;
        let loadedSecClipIdx = -1;
        let outTimelineElapsed = 0;
        let rawSourceOffset = 0;
        let trimmedOffset = 0;

        try {
          for (let i = 0; i < shotPlan.length; i++) {
            const { clipIdx, ct } = shotPlan[i];
            if (recorder && recorder.state === 'recording') {
              try { recorder.pause(); } catch (_e) {}
            }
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
            let shotAspectPanX = null;
            let shotMotion = '';
            let shotTransition = '';
            let shotLayout = '';
            let secClipIdx = -1;
            let secStart = 0.0;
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
              shotAspectPanX = (ct.aspect_pan_x !== undefined && ct.aspect_pan_x !== null && ct.aspect_pan_x !== '')
                ? Number(ct.aspect_pan_x)
                : null;
              shotMotion = String(ct.camera_motion || '').trim().toLowerCase();
              shotTransition = String(ct.transition || '').trim().toLowerCase();
              const rawLay = String(ct.layout || '').trim().toLowerCase();
              if (rawLay === 'split_v' || rawLay === 'split_h') {
                shotLayout = rawLay;
                secClipIdx = (ct.secondary_clip !== undefined && ct.secondary_clip !== null)
                  ? Math.max(0, Math.min(clipFiles.length - 1, Number(ct.secondary_clip)))
                  : ((clipIdx + 1) % clipFiles.length);
                secStart = Math.max(0, Number(ct.secondary_start || 0));
              }
            }
            const effDur = Math.max(0.2, cEnd - cStart);

            if (shotLayout && secClipIdx >= 0) {
              if (loadedSecClipIdx !== secClipIdx) {
                secVideoEl.src = clipUrls[secClipIdx];
                await new Promise((resolve, reject) => {
                  secVideoEl.onloadedmetadata = () => resolve();
                  secVideoEl.onerror = () => reject(new Error('分割用サブ動画の読み込みに失敗しました'));
                });
                loadedSecClipIdx = secClipIdx;
              }
              const secDur = Number(secVideoEl.duration || 0);
              const clampedSecStart = secDur > 0 ? Math.min(secStart, Math.max(0, secDur - 0.2)) : secStart;
              await new Promise((resolve) => {
                let settled = false;
                const done = () => {
                  if (settled) return;
                  settled = true;
                  secVideoEl.onseeked = null;
                  resolve();
                };
                secVideoEl.onseeked = done;
                secVideoEl.currentTime = clampedSecStart;
                setTimeout(done, 400);
              });
              secVideoEl.playbackRate = speed;
            }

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
            await videoEl.play();
            if (shotLayout && secClipIdx >= 0) {
              await secVideoEl.play().catch(() => {});
            }

            await new Promise((resolve) => {
              function stepFrame() {
                if (videoEl.paused || videoEl.ended || videoEl.currentTime >= cEnd) {
                  videoEl.pause();
                  if (shotLayout) secVideoEl.pause();
                  resolve();
                  return;
                }
                const clipElapsed = Math.max(0, videoEl.currentTime - cStart);
                const currentSourceSec = useAssembledTimeline
                  ? (trimmedOffset + clipElapsed)
                  : (rawSourceOffset + videoEl.currentTime);
                const currentOutSec = outTimelineElapsed + (clipElapsed / speed);
                let liveZoom = shotZoom;
                if (shotMotion === 'punch_in') {
                  const z0 = Math.max(1.0, shotZoom - 0.11);
                  const z1 = Math.max(1.14, shotZoom);
                  const u = Math.max(0, Math.min(1, clipElapsed / 0.20));
                  liveZoom = z0 + (z1 - z0) * (1 - Math.pow(1 - u, 2));
                } else if (shotMotion === 'push_in') {
                  const z0 = Math.max(1.0, shotZoom - 0.08);
                  const z1 = Math.max(1.10, shotZoom);
                  const u = Math.max(0, Math.min(1, clipElapsed / Math.max(0.4, effDur)));
                  liveZoom = z0 + (z1 - z0) * u;
                } else if (autoJumpZoom && effectiveSubsForZoom.length > 0) {
                  const beatIdx = effectiveSubsForZoom.findIndex(
                    (s) => currentSourceSec >= Number(s.start || 0) && currentSourceSec <= Number(s.end || 0)
                  );
                  if (beatIdx >= 0 && beatIdx % 2 === 1) liveZoom = 1.12;
                }
                const whipActive = shotTransition === 'whip_flash' && clipElapsed < (5 / 30);
                if (whipActive) {
                  const whipExtra = Math.round(42 * Math.pow(Math.max(0, 1 - (clipElapsed * 30) / 5), 2));
                  const whipW = 1080 + 2 * whipExtra;
                  const whipScale = whipW / 1080;
                  const whipH = Math.round(1920 * whipScale);
                  ctx.save();
                  ctx.translate(-(whipW - 1080), -(whipH - 1920) / 2);
                  ctx.scale(whipScale, whipScale);
                }
                if (shotLayout === 'split_v' && secClipIdx >= 0) {
                  drawCoverVideoInRect(videoEl, liveZoom, shotPanX, shotPanY, 0, 0, 1080, 960, shotAspectPanX);
                  drawCoverVideoInRect(secVideoEl, 1.0, 0.0, 0.0, 0, 960, 1080, 960);
                  ctx.fillStyle = '#FFFFFF';
                  ctx.fillRect(0, 957, 1080, 6);
                } else if (shotLayout === 'split_h' && secClipIdx >= 0) {
                  drawCoverVideoInRect(videoEl, liveZoom, shotPanX, shotPanY, 0, 0, 540, 1920, shotAspectPanX);
                  drawCoverVideoInRect(secVideoEl, 1.0, 0.0, 0.0, 540, 0, 540, 1920);
                  ctx.fillStyle = '#FFFFFF';
                  ctx.fillRect(537, 0, 6, 1920);
                } else if (shotAspectPanX !== null) {
                  drawCoverVideoInRect(videoEl, liveZoom, shotPanX, shotPanY, 0, 0, 1080, 1920, shotAspectPanX);
                } else {
                  drawCoverVideo(videoEl, liveZoom, shotPanX, shotPanY);
                }
                if (whipActive) {
                  ctx.restore();
                }
                if (shotTransition === 'rgb_flash' && clipElapsed < 0.22) {
                  ctx.save();
                  ctx.fillStyle = 'rgba(255,255,255,' + (0.28 * (1 - clipElapsed / 0.22)).toFixed(3) + ')';
                  ctx.fillRect(0, 0, 1080, 1920);
                  ctx.restore();
                } else if (shotTransition === 'whip_flash' || shotTransition === 'flash_white') {
                  const trFrame = Math.floor(clipElapsed * 30);
                  const trAlphas = [0.28, 0.16, 0.07];
                  if (trFrame >= 0 && trFrame < trAlphas.length) {
                    ctx.save();
                    ctx.fillStyle = 'rgba(255,255,255,' + trAlphas[trFrame].toFixed(2) + ')';
                    ctx.fillRect(0, 0, 1080, 1920);
                    ctx.restore();
                  }
                }
                drawOverlays(currentSourceSec);
                if (recorder) {
                  if (!recorderStarted) {
                    recorder.start(100);
                    recorderStarted = true;
                  } else if (recorder.state === 'paused') {
                    recorder.resume();
                  }
                }
                statusEl.textContent = recordMode
                  ? '書き出し中 (' + (i + 1) + '/' + shotPlan.length + 'カット目) · 完成尺 ' + currentOutSec.toFixed(1) + '秒'
                  : '実動画プレビュー再生中 (' + (i + 1) + '/' + shotPlan.length + 'カット目) · ' + currentOutSec.toFixed(1) + '秒';
                requestAnimationFrame(stepFrame);
              }
              requestAnimationFrame(stepFrame);
            });

            rawSourceOffset += rawDur;
            trimmedOffset += (cEnd - cStart);
            outTimelineElapsed += effDur / speed;
          }

          if (recorder && recorderStarted && recorder.state !== 'inactive') {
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
            dlLink.textContent = '完成動画を保存';
            dlLink.hidden = false;
            stepProgress.step3Exported = true;
            updateStepperUi();
            statusEl.textContent = isMp4
              ? '完成しました（' + outTimelineElapsed.toFixed(1) + '秒）· 「完成動画を保存」を押して端末に保存してください'
              : '完成しました（' + outTimelineElapsed.toFixed(1) + '秒）· スマホで読み込めない場合はSafariまたはChromeの最新版でお試しください';
          } else if (recorder) {
            statusEl.textContent = '書き出しエラー：フレームを録画できませんでした';
          } else {
            statusEl.textContent = '実動画プレビュー完了（' + outTimelineElapsed.toFixed(1) + '秒）· 「完成動画を書き出す」で保存用ファイルを作成できます';
          }
        } catch (err) {
          statusEl.textContent = '書き出しエラー：' + (err && err.message ? err.message : String(err));
        } finally {
          try { videoEl.pause(); } catch (_e) {}
          try { secVideoEl.pause(); } catch (_e) {}
          if (recorder && recorder.state !== 'inactive') {
            try { recorder.stop(); } catch (_e) {}
          }
          [canvasStream, destNode && destNode.stream, mixedStream].forEach((st) => {
            if (st && typeof st.getTracks === 'function') {
              st.getTracks().forEach((t) => { try { t.stop(); } catch (_e) {} });
            }
          });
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
          const targetBrand = filterBrand === 'new' ? '新興・D2C商品' : filterBrand === 'known' ? '有名・定番商品' : filterBrand;
          if (targetBrand && String(e.brand_tier || '').replace(/商材/g, '商品') !== targetBrand) return false;
          if (filterPeriod === 'recent_14d') {
            if (daysSincePosted(e.posted_at) > 14) return false;
          } else if (filterPeriod && e.period !== filterPeriod) {
            return false;
          }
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

        countLbl.textContent = '表示中 ' + filtered.length + '本（全' + DATA.entries.length + '本 · 更新 ' + DATA.syncedAt + '）';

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
          const headline = String(e.hook_text || e.caption_excerpt || '').replace(/商材/g, '商品');
          let bp = String(e.reusable_blueprint || e.why_it_worked || '').replace(/商材/g, '商品');
          if (
            !bp &&
            e.caption_excerpt &&
            e.caption_excerpt !== headline &&
            !headline.includes(e.caption_excerpt.slice(0, 16)) &&
            !e.caption_excerpt.includes(headline.slice(0, 16))
          ) {
            bp = String(e.caption_excerpt).replace(/商材/g, '商品');
          }
          const postedLabel = formatPostedDateJa(e.posted_at);
          const isFreshEntry = daysSincePosted(e.posted_at) <= 14;
          return (
            '<article class="video-card">' +
              '<div>' +
                '<div class="card-meta-top">' +
                  '<span class="card-vessel-tag">' + esc(vLabel) + '</span>' +
                  (isFreshEntry ? '<span class="radio-card-badge radio-card-badge--accent">新着</span>' : '') +
                  '<span>' + esc(e.category) + '</span>' +
                '</div>' +
                '<h3 class="card-hook">' + esc(headline) + '</h3>' +
                '<div class="card-metrics">' +
                  '<span><strong>' + Number(e.views_per_day || 0).toLocaleString() + '</strong> 再生/日</span>' +
                  '<span>計 ' + Number(e.views || 0).toLocaleString() + '</span>' +
                  '<span>' + esc(durPart) + '</span>' +
                  (postedLabel ? '<span>' + esc(postedLabel) + '</span>' : '') +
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
            const matchedCatalogRef = (SELECTOR_CAT.reference_videos || []).find(
              (r) => String(r.video_id) === String(found.id) || r.url === found.url
            ) || null;
            if (matchedCatalogRef) {
              selectedFormatCode = matchedCatalogRef.format_code;
              userPinnedFormat = true;
              clearStep1RefSearch();
              syncSelectFromFormatCode(selectedFormatCode);
              selectedRefMode = 'video';
              selectedCatalogRef = matchedCatalogRef;
              refTabMode = 'list';
            } else {
              selectedFormatCode = mapLegacyVesselToFormat(found.vessel_id);
              userPinnedFormat = true;
              clearStep1RefSearch();
              syncSelectFromFormatCode(selectedFormatCode);
              refTabMode = 'list';
            }

            const typedProd = document.getElementById('inpProduct').value.trim();
            const activeDrive = selectedDriveProduct || matchDriveProductByInput(typedProd);
            setActiveMode('quick');
            if (typeof window.scrollTo === 'function') window.scrollTo({ top: 0, behavior: 'smooth' });

            if (activeDrive || typedProd) {
              clearProductError();
              copyToClipboard(
                document.getElementById('promptPreview').textContent,
                '@' + found.handle + ' のお手本構成で指示文をコピーしました。「Meta Muse を開く」へ進んでください',
                triggerStep1CopySuccess
              );
            } else {
              document.getElementById('inpProduct').focus({ preventScroll: true });
              showToast('お手本構成をセットしました。1. 案件を選んで「指示文をコピーする」を押してください');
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

      bindCaseAndDriveControls();
      rebuildDriveFileIndex();
      syncSelectFromFormatCode(selectedFormatCode);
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
console.log(`- index.html (OS v20.0 OSS Self-Service Workbench + Drive Sync + Finisher): ${sizeKb} KB`);
console.log(`- llms.txt (1-URL Self-Contained Master Brain + Clean Monid Digest): ${llmsKb} KB`);
console.log(`- Clean catalog entries: ${cleanEntries.length}, Clean formats: ${liveDb.vessels.length}, Clean A/B pairs: ${(liveDb.same_account_ab_pairs || []).length}`);
