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

// 1. Copy all content/ files to dist/ so every existing and new URL path stays 100% live
fs.rmSync(DIST_DIR, { recursive: true, force: true });
copyDir(CONTENT_DIR, DIST_DIR);
fs.writeFileSync(path.join(DIST_DIR, '.nojekyll'), '');

// 2. Expand relative ./ paths in dist/llms.txt to absolute BASE_URL links for Meta Muse web fetchers
const rawLlms = readContent('llms.txt');
const expandedLlms = rawLlms.replace(
  /`\.\/((?:core|skills|scripts|data|cases|index|templates|patterns|muse)\/[^`]+)`/g,
  (_, p) => `\`${BASE_URL}/${p}\``
);
fs.writeFileSync(path.join(DIST_DIR, 'llms.txt'), expandedLlms, 'utf8');

// 3. Load structured JSON brains & live Monid DB feed
const liveDb = JSON.parse(readContent('data/winning_hooks_live.v1.json'));
const vesselsSpec = JSON.parse(readContent('data/vessels_and_prompts.v1.json'));
const tokensCss = fs.readFileSync(TOKENS_PATH, 'utf8');

// Strip decorative emoji from raw TikTok captions/hooks when displayed in editorial UI cards
// so UI typography stays clean while preserving full Japanese text and numbers.
function stripEmoji(str) {
  return String(str || '')
    .replace(/[\p{Extended_Pictographic}\uFE0F\u200D]/gu, '')
    .replace(/\s{2,}/g, ' ')
    .trim();
}

const cleanEntries = (liveDb.entries || []).map((e) => ({
  ...e,
  hook_text: stripEmoji(e.hook_text),
  caption_excerpt: stripEmoji(e.caption_excerpt),
  transcript_excerpt: stripEmoji(e.transcript_excerpt),
}));

const DOC_FEEDS = [
  {
    id: 'llms',
    title: 'Muse直読マスター外部脳（llms.txt）',
    path: 'llms.txt',
    role: '生口コミ20件調査・5つの器・マルチアングル設計・外枠4点ロック・48h PDCAの最上位指示書',
    format: 'Plain Text / Markdown',
    raw: expandedLlms,
  },
  {
    id: 'winning-hooks',
    title: '日次Monid勝ち動画図鑑＆A/Bペア配信フィード',
    path: 'data/winning_hooks_live.v1.json',
    role: `直近30日好調${liveDb.stats.active_30d_winners}本・実視聴252本・同一投稿者A/B10組の統合JSON`,
    format: 'JSON',
    raw: JSON.stringify({ ...liveDb, entries: liveDb.entries.slice(0, 8) }, null, 2) + '\n// ... 全120本収録（実ファイルを参照）',
  },
  {
    id: 'vessels-spec',
    title: '5つの器・Rino水準映像設計・1変数PDCA仕様',
    path: 'data/vessels_and_prompts.v1.json',
    role: '生口コミ薄い新商品の2択分岐、KF1人物/袖口ロック、音声2モード、48h分岐の構造定義',
    format: 'JSON',
    raw: readContent('data/vessels_and_prompts.v1.json'),
  },
  {
    id: 'script-handbook',
    title: 'Muse用 勝ち台本＆マルチアングル映像プレイブック',
    path: 'muse/SCRIPT_HANDBOOK.md',
    role: '動作実況の禁止、証明ピーク1.5秒無言、息継ぎ改行テロップカンペの実戦手順書',
    format: 'Markdown',
    raw: readContent('muse/SCRIPT_HANDBOOK.md'),
  },
  {
    id: 'space-app',
    title: 'Muse Space固定アプリ＆単発チャット起動プロンプト集',
    path: 'muse/SPACE_APP.md',
    role: '30秒でサイドバー固定スタジオ・未知商材ワンショット・48h PDCAを起動する定型文',
    format: 'Markdown',
    raw: readContent('muse/SPACE_APP.md'),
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
    title: '検証済みサンプル案件ドシエ（互換維持）',
    path: 'data/cases_db.v1.json',
    role: 'カームセブン・センスウェアの生口コミ抽出3軸と器別台本見本',
    format: 'JSON',
    raw: readContent('data/cases_db.v1.json'),
  },
];

const clientPayload = {
  baseUrl: BASE_URL,
  builtAt: new Date().toISOString().slice(0, 10),
  syncedAt: liveDb.synced_at,
  stats: liveDb.stats,
  vessels: liveDb.vessels,
  entries: cleanEntries,
  sameAccountPairs: liveDb.same_account_ab_pairs || [],
  controlledPairs: liveDb.controlled_script_pairs || [],
  pdcaBranches: vesselsSpec.pdca_48h_1var.branches || [],
  feeds: DOC_FEEDS,
};

const safePayloadJson = JSON.stringify(clientPayload).replace(/</g, '\\u003c');

const html = `<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>TikTok Shop × Meta Muse 2 勝ち動画図鑑・外部脳母艦（v8.0）</title>
  <meta name="description" content="未知の商材でも生口コミ20件リサーチ・実測5つの器・同一人物ロック1.5秒マルチアングル映像・48時間後の1変数PDCAまでをMeta Museで一貫実行する外部脳＆日次勝ち動画DB母艦。">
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
      max-width: 62ch;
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

    /* Page-load orchestrated reveal */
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

    /* H2 · Split Diptych Hero (Launcher + 5 Vessels Rail) — padding-bottom >= 1.3x padding-top */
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

    /* Mode Tabs */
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

    /* Forms & Inputs (Constant 1px border, 44px height, zero layout shift) */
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
    .input-ctrl, .select-ctrl {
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
    .input-ctrl:disabled, .select-ctrl:disabled,
    .btn-primary:disabled, .btn-outline:disabled,
    .tab-btn:disabled, .chip-btn:disabled,
    [aria-disabled="true"] {
      opacity: 0.55;
      cursor: not-allowed;
    }
    @media (hover: hover) and (pointer: fine) {
      .input-ctrl:hover, .select-ctrl:hover {
        background-color: var(--color-paper-2);
      }
    }
    .input-ctrl:focus-visible, .select-ctrl:focus-visible {
      outline: 2px solid var(--color-focus);
      border-color: var(--color-ink);
    }

    /* Typographic Prompt Frame (No fake OS traffic-light chrome) */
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
      .btn-primary:hover {
        background-color: var(--color-accent);
        color: var(--color-accent-ink);
        border-color: var(--color-accent);
        transform: translateY(-1px);
      }
      .btn-outline:hover {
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
      max-height: 19rem;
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

    /* Right Column: 5 Vessels Hairline Directory */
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
      padding-block: var(--space-md);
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
      font-size: var(--text-sm);
      color: var(--color-ink-2);
    }
    .vessel-row-actions {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-sm);
      margin-top: var(--space-2xs);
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

    /* Filter Chips & Controls */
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

    /* F6 · Uniform Catalog Card Grid (Single border container, zero card-in-card) */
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

    /* F3 · Tabular Spec Sheet (Natural A/B Pairs & JSON Feeds) */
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

    /* Inline Document Reader */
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

    /* Ft4 · Dense Typographic Colophon */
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

    /* Toast */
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
  </style>
</head>
<body>
  <div class="page-shell">
    <header class="nav-mast reveal" style="--i: 0">
      <p class="mast-issue" id="mastIssueLine">MONID LIVE DB · 同期 ${liveDb.synced_at} · 直近30日好調 ${liveDb.stats.active_30d_winners.toLocaleString()}本</p>
      <h1 class="mast-title">TikTok Shop × Muse 2 勝ち動画図鑑</h1>
      <p class="mast-sub">未知の商材でも生口コミ20件から比較需要と最大の疑いを抜き、実測5つの器と同一人物ロック1.5秒マルチアングルで売れる動画を組むMeta Muse外部脳</p>
      <nav class="mast-nav" aria-label="主要セクション">
        <a class="mast-link" href="#launch">30秒起動</a>
        <a class="mast-link" href="#catalog">勝ち動画図鑑</a>
        <a class="mast-link" href="#pairs">天然A/B比較</a>
        <a class="mast-link" href="#feeds">外部脳データ</a>
      </nav>
      <hr class="mast-rule-double" aria-hidden="true">
    </header>

    <main>
      <section id="launch" class="hero-diptych reveal" style="--i: 1" aria-labelledby="launchHeading">
        <div>
          <div class="section-head">
            <h2 class="section-title" id="launchHeading">30秒でMeta Museスタジオを起動する</h2>
            <p class="section-desc">売りたい商品名またはURLを入れてプロンプトをコピーし、商品の実物写真（@Image1）と一緒にMeta Museへ貼るだけで、生口コミ20件の調査から別角度3案の台本・マルチアングル動画生成まで自走します。</p>
          </div>

          <div class="mode-tabs" role="tablist" aria-label="Muse起動モード">
            <button type="button" class="tab-btn" role="tab" id="tabQuick" aria-selected="true" data-mode="quick">今すぐ1本作る</button>
            <button type="button" class="tab-btn" role="tab" id="tabSpace" aria-selected="false" data-mode="space">Spaceに固定する</button>
            <button type="button" class="tab-btn" role="tab" id="tabPdca" aria-selected="false" data-mode="pdca">48h後の1変数PDCA</button>
          </div>

          <div id="quickFields">
            <div class="form-grid form-grid-2">
              <div class="field">
                <label class="field-label" for="inpProduct">売りたい商品名 または 商品URL（任意）</label>
                <input class="input-ctrl" id="inpProduct" type="text" placeholder="例: ウォンジョンヨ モイストアップレディスキンパック">
                <p class="field-hint">空欄のままコピーしてMuse側で入力しても動きます（DB未登録の未知商材OK）</p>
              </div>
              <div class="field">
                <label class="field-label" for="inpOffer">確認済みの価格・特典（任意）</label>
                <input class="input-ctrl" id="inpOffer" type="text" placeholder="例: 定価2,970円 / 未入力なら価格捏造防止ロック">
                <p class="field-hint">未入力時は価格数字や割引率を勝手に作らず左下リンク案内のみにします</p>
              </div>
            </div>
            <div class="form-grid form-grid-2">
              <div class="field">
                <label class="field-label" for="selAudio">音声・テロップ出力モード</label>
                <select class="select-ctrl" id="selAudio">
                  <option value="muse_voice">モードA：Muse肉声入り（口語セリフ＋生活音・BGMなし）</option>
                  <option value="foley_tiktok_tts">モードB：生活音Foleyのみ＋TikTok読み上げ＆息継ぎテロップカンペ</option>
                </select>
              </div>
              <div class="field">
                <label class="field-label" for="selPersona">出演・同一性ロック方式</label>
                <select class="select-ctrl" id="selPersona">
                  <option value="face_lock">同一人物ロック（KF1で顔・髪・服・生活部屋を全カット固定）</option>
                  <option value="faceless_pov">顔なし手元POVロック（KF1で同一袖口・手元・部屋卓上を固定）</option>
                </select>
              </div>
            </div>
          </div>

          <div id="pdcaFields" hidden>
            <div class="form-grid form-grid-2">
              <div class="field">
                <label class="field-label" for="inpPdcaProduct">投稿した商品名</label>
                <input class="input-ctrl" id="inpPdcaProduct" type="text" placeholder="例: カームセブン美容液">
              </div>
              <div class="field">
                <label class="field-label" for="selPdcaChannel">配信区分</label>
                <select class="select-ctrl" id="selPdcaChannel">
                  <option value="organic">オーガニック投稿（通常投稿）</option>
                  <option value="ad_ok">GMV広告（ROI採算クリア）</option>
                  <option value="ad_ng">GMV広告（ROI未達・注文不足）</option>
                </select>
              </div>
            </div>
            <div class="form-grid form-grid-4">
              <div class="field">
                <label class="field-label" for="inpViews">48h再生数</label>
                <input class="input-ctrl tnum" id="inpViews" type="number" min="0" value="620">
              </div>
              <div class="field">
                <label class="field-label" for="inpRet2s">2秒維持率%（任意）</label>
                <input class="input-ctrl tnum" id="inpRet2s" type="number" min="0" max="100" placeholder="例: 28">
              </div>
              <div class="field">
                <label class="field-label" for="inpLikes">いいね数</label>
                <input class="input-ctrl tnum" id="inpLikes" type="number" min="0" value="7">
              </div>
              <div class="field">
                <label class="field-label" for="inpOrders">注文数（CV）</label>
                <input class="input-ctrl tnum" id="inpOrders" type="number" min="0" value="0">
              </div>
            </div>
            <div class="pdca-banner" id="pdcaDiagnosisBox" aria-live="polite"></div>
          </div>

          <div class="prompt-frame">
            <div class="prompt-bar">
              <span class="prompt-caption" id="promptFrameLabel">MUSE PROMPT · 実物写真を @Image1 として添付して貼り付け</span>
              <div class="prompt-actions">
                <button type="button" class="btn-outline" id="clearRefBtn" hidden>参照リセット</button>
                <button type="button" class="btn-primary" id="copyPromptBtn">プロンプトをコピー</button>
              </div>
            </div>
            <pre class="prompt-pre" id="promptPreview" tabindex="0"></pre>
          </div>
        </div>

        <aside class="vessels-rail" aria-labelledby="vesselsRailHeading">
          <div class="vessels-rail-head">
            <h3 class="vessels-rail-title" id="vesselsRailHeading">実測データから抽出した「売れる5つの器」</h3>
          </div>
          <div id="vesselsList"></div>
        </aside>
      </section>

      <section class="stat-strip reveal tnum" style="--i: 2" aria-label="Monid勝ち動画データベース稼働状況">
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

      <section id="catalog" class="section-block reveal" style="--i: 3" aria-labelledby="catalogHeading">
        <div class="section-head">
          <h2 class="section-title" id="catalogHeading">今売れているTikTok Shop勝ち動画図鑑</h2>
          <p class="section-desc">毎日自動収集される好調動画と0.1秒フレーム観察データの統合ボードです。気になった勝ち動画の「この構造でMuse起動」を押すと、秒割りとフック構造だけを借りてあなたの商材用プロンプトを即座にコピーします。</p>
        </div>

        <div class="vessel-chips" role="group" aria-label="5つの器で絞り込む" id="vesselChips"></div>

        <div class="form-grid form-grid-4">
          <div class="field">
            <label class="field-label" for="fltCategory">カテゴリ</label>
            <select class="select-ctrl" id="fltCategory">
              <option value="">すべてのカテゴリ</option>
            </select>
          </div>
          <div class="field">
            <label class="field-label" for="fltBrand">ブランド認知度</label>
            <select class="select-ctrl" id="fltBrand">
              <option value="">すべて（無名＋有名）</option>
              <option value="無名・新興商材">無名・新興商材（実演・乗り換え勝負）</option>
              <option value="既知・指名商材">既知・指名商材（価格差・正規品証明）</option>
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
            <input class="input-ctrl" id="fltSearch" type="search" placeholder="例: 麻辣湯 / ホワイトニング / 寝坊">
          </div>
        </div>

        <div class="filter-summary-bar">
          <span id="catalogCountLabel" class="mono">読み込み中…</span>
          <button type="button" class="link-action" id="resetFiltersBtn">絞り込みを初期状態に戻す</button>
        </div>

        <div class="catalog-grid" id="catalogGrid"></div>

        <div id="catalogEmpty" class="empty-state" hidden>
          <h3>条件に一致する勝ち動画が見つかりませんでした</h3>
          <p>検索語を短くするか、器・カテゴリの絞り込みを解除すると他のジャンルの勝ち骨格を確認できます。</p>
          <button type="button" class="btn-outline" id="emptyResetBtn">すべての絞り込みを解除</button>
        </div>

        <div style="margin-top: var(--space-lg);" id="loadMoreWrap">
          <button type="button" class="btn-outline" id="loadMoreBtn">さらに表示する</button>
        </div>
      </section>

      <section id="pairs" class="section-block section-block--tinted reveal" style="--i: 4" aria-labelledby="pairsHeading">
        <div class="section-head">
          <h2 class="section-title" id="pairsHeading">同一投稿者・天然A/B対照ペア比較（最大398倍差）</h2>
          <p class="section-desc">同じクリエイター・同じフォロワー基盤でありながら、1日あたり再生数が79倍〜398倍割れた実動画ペアの観察記録です。Museが台本3案を選抜する際の判断基準として裏側でも直結しています。</p>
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

      <section id="feeds" class="section-block reveal" style="--i: 5" aria-labelledby="feedsHeading">
        <div class="section-head">
          <h2 class="section-title" id="feedsHeading">Muse外部脳・構造化JSON配信エンドポイント</h2>
          <p class="section-desc">Meta Muse（Space / チャット）が毎回裏で読みに行く構造化ナレッジと最新勝ちフックJSONの一覧です。既存v7系のURLパスもすべてリンク切れなしで互換維持しています。</p>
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
      <p>TikTok Shop × Meta Muse 2 External Brain &amp; Winning Video Field Guide (OS v8.0) · Monid Sync: ${liveDb.synced_at} · Active 30d Pool: ${liveDb.stats.active_30d_winners.toLocaleString()} videos / 90d Pool: ${liveDb.stats.active_90d_winners.toLocaleString()} videos / 0.1s Frame Analysis: 252 videos.</p>
      <p>外枠4点ハードロック：未確認の価格・割引率・期限・販売実績の捏造禁止 ／ 薬機法・景表法・媒体規約NG表現の遮断 ／ 実物 @Image1 との物理仕様一致 ／ 根拠口コミとの矛盾・苦情反転禁止。既存URL互換エンドポイント（/llms.txt, /data/cases_db.v1.json, /data/muse2_prompt_brain.v1.json, /data/ugc_structure_brain.v1.json, /muse/SPACE_APP.md, /muse/SKILL.md, /muse/SCRIPT_HANDBOOK.md）はすべて有効です。</p>
    </footer>
  </div>

  <div class="toast" id="toastEl" role="status" aria-live="polite"></div>

  <script id="osPayload" type="application/json">${safePayloadJson}</script>
  <script>
    (function () {
      const DATA = JSON.parse(document.getElementById('osPayload').textContent);
      const BASE = DATA.baseUrl;

      let activeMode = 'quick';
      let selectedVesselPrompt = '';
      let selectedRefVideo = null;

      let filterVessel = '';
      let filterCategory = '';
      let filterBrand = '';
      let filterPeriod = '';
      let filterQuery = '';
      let visibleLimit = 18;

      const VESSEL_SHORT = {
        V1_CONCLUSION_SHATTER: 'V1 結論ぶち抜き',
        V2_SWITCH_PROOF: 'V2 乗り換え実証',
        V3_FILTER_FORBIDDEN: 'V3 選別・禁止',
        V4_SKEPTIC_VERIFICATION: 'V4 疑いガチ検証',
        V5_BRAND_PRICE_AUTH: 'V5 指名×価格×正規品'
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
        const views = Number(document.getElementById('inpViews').value || 0);
        const retRaw = document.getElementById('inpRet2s').value.trim();
        const ret2s = retRaw === '' ? null : Number(retRaw);
        const likes = Number(document.getElementById('inpLikes').value || 0);
        const orders = Number(document.getElementById('inpOrders').value || 0);

        if (channelVal === 'ad_ok' && orders >= 1) {
          return {
            code: 'WINNER_SCALE_3',
            title: 'GMV勝ちCR確定（注文発生＋採算適合）',
            action: '中盤の実証〜左下誘導（Clip 2以降）と基準画像KF1は完全固定し、広告摩耗を防ぐ「別角度の冒頭2秒フック3本（Clip 1のみ）」を横展開出力する。'
          };
        }
        if (channelVal === 'ad_ng') {
          if (views >= 1000 && orders === 0) {
            return {
              code: 'PROOF_CTA_SWAP',
              title: '冒頭は通過・中盤実証または購入直前の疑い解消不足',
              action: '冒頭0〜2.5秒は固定し、中盤の「比較相手との差を見せる1.5秒無言マクロ証明〜買う前の最大の疑い解消＆左下誘導（Clip 2以降）」だけ差し替える。'
            };
          }
          return {
            code: 'HOOK_SWAP_3',
            title: '冒頭2秒の停止力不足',
            action: '中盤の実証〜誘導は固定し、別々の器を使った「冒頭0〜2.5秒フック3案（Clip 1のみ）」だけ差し替える。'
          };
        }

        if (views < 200 && orders === 0) {
          return {
            code: 'HOLD_OBSERVE',
            title: '母数不足（再生200未満・初期配信中）',
            action: '早合点で台本を捨てず48時間経過まで観察継続。ショップリンク紐付けと投稿時間帯のみ確認する。'
          };
        }

        const likeRate = (likes / Math.max(1, views)) * 100;
        const weakHook = views < 1000 || (ret2s !== null && ret2s < 35);

        if (!weakHook && orders >= 1) {
          return {
            code: 'WINNER_SCALE_3',
            title: '勝ち構造確定（再生1,000以上＋注文発生）',
            action: '中盤の実証〜左下誘導を勝ち骨格として完全固定し、同じ中盤へ接続する「別角度の冒頭2秒フック3案」を一括出力する。'
          };
        }
        if (weakHook && likeRate >= 0.5) {
          return {
            code: 'HOOK_SWAP_3',
            title: 'フック不足（中身は好評だが冒頭2秒で止まっていない）',
            action: '中盤〜左下誘導（Clip 2以降）は1秒も触らず、別々の器（結論ぶち抜き／選別・禁止／疑い代弁）で「冒頭0〜2.5秒フック3案＋Clip 1プロンプト」だけ差し替える。'
          };
        }
        if (!weakHook && orders === 0) {
          return {
            code: 'PROOF_CTA_SWAP',
            title: '実証〜誘導不足（冒頭は突破したが注文ゼロ）',
            action: '当たった冒頭0〜2.5秒は完全固定し、「比較相手との差を見せる1.5秒無言マクロ証明〜買う前の最大の疑い解消＆左下誘導（Clip 2以降）」だけ差し替える。'
          };
        }
        return {
          code: 'VESSEL_PIVOT',
          title: '器×比較需要のズレ（再生・反応・注文すべて未達）',
          action: '今回の器を撤退とし、生口コミ20件から「まだ使っていない別の不満・疑い軸 × 別の器」で新3案を立て直す。'
        };
      }

      function buildPromptText() {
        if (activeMode === 'space') {
          return (
            BASE + '/llms.txt と ' + BASE + '/data/vessels_and_prompts.v1.json と ' +
            BASE + '/data/winning_hooks_live.v1.json と ' + BASE + '/data/muse2_prompt_brain.v1.json を読み、' +
            '私の Muse 内に固定して使える専用スタジオ（Space）『TikTok Shop 勝ち動画スタジオ v8』を作成してください。' +
            '使う人に「悩み・ベネフィット」を手入力させたり、3文固定の穴埋め台本を出したりせず、次の3タブを備えた画面にしてください。\\n' +
            '①【新規リサーチ＆3案企画】商品名またはURLを入れるだけで、通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSから要約前の生口コミ20件（高評価＋星1〜2の不満）を集め、「前の手段の不満（比較相手）」「買う前の最大の疑い」「使った瞬間の身体感覚・他人の反応」を抽出する（生口コミが5件未満の新商品は捏造せず「レビュー雑コピペ追加」か「既存品との乗り換え実証型V2」を選ばせる）。その上で winning_hooks_live.v1.json の最新勝ち動画を参照し、実測5つの器から切り口の全く違う3案を提示する（動作実況禁止・外枠4点ロックのみ厳守）。\\n' +
            '②【Muse 2 マルチアングル生成】選んだ1案と商品の実物写真（大文字 @Image1）、音声モード（A: Muse肉声入り / B: 生活音Foleyのみ＋TikTok読み上げ＆息継ぎテロップカンペ）、出演モード（同一人物ロック / 顔なし袖口・手元POV）を選ぶだけで、KF1で人物・服装・部屋を完全固定してKF2以降へ @Image2 継承する Muse Image 2 基準画像と、全クリップで @Image2＝KF1 を固定保持（Clip 2以降はKF2/KF3を @Image3 追加添付）しながら1.5〜2秒刻みで片手自撮り・自分目線POV・1.5秒無言の超接写マクロFoleyを切り替える Muse Video 2 動画を生成・検品する。\\n' +
            '③【48時間後の1変数PDCA】投稿48h後の再生数・維持率・反応・注文数を入れるだけで、全体を作り直さず「冒頭2秒フックだけ3案差し替え」または「中盤実証〜左下誘導だけ差し替え」だけを即座に返す。'
          );
        }

        if (activeMode === 'pdca') {
          const prod = document.getElementById('inpPdcaProduct').value.trim() || '【ここに商品名】';
          const views = Number(document.getElementById('inpViews').value || 0);
          const retRaw = document.getElementById('inpRet2s').value.trim();
          const likes = Number(document.getElementById('inpLikes').value || 0);
          const orders = Number(document.getElementById('inpOrders').value || 0);
          const d = diagnosePdca();
          const box = document.getElementById('pdcaDiagnosisBox');
          box.innerHTML = '<strong>自動診断 [' + esc(d.code) + ']：' + esc(d.title) + '</strong><br>' + esc(d.action);

          return (
            BASE + '/llms.txt と ' + BASE + '/data/vessels_and_prompts.v1.json の「STEP D：投稿48時間後の1変数PDCA」に従い、' +
            '全体を作り直さず【' + d.code + '：' + d.title + '】の1変数差し替えだけを出力してください。\\n\\n' +
            '・対象商品：' + prod + '\\n' +
            '・48時間後の実測：再生 ' + views.toLocaleString() + '回 ／ 2秒維持率 ' + (retRaw ? retRaw + '%' : '未計測') +
            ' ／ いいね ' + likes + '件 ／ 注文 ' + orders + '件\\n' +
            '・前回使った台本と構成：【ここに前回のセリフまたは構成を貼る】\\n' +
            '・実行指示：' + d.action + '（基準画像KF1および当たっている固定パートは変えずにそのまま再利用してください）'
          );
        }

        const prod = document.getElementById('inpProduct').value.trim() || '【ここに売りたい商品名または商品ページURLを入力】';
        const offer = document.getElementById('inpOffer').value.trim() || '未確認（価格数字・割引率・期限は捏造せず左下のリンク案内のみ）';
        const audioMode = document.getElementById('selAudio').value;
        const personaMode = document.getElementById('selPersona').value;

        const audioDesc = audioMode === 'muse_voice'
          ? 'A: Muse肉声入り（各ショットに自然な口語セリフ＋生活音Foley・BGMなし）'
          : 'B: 生活音Foleyのみ（無言映像＋TikTokテキスト読み上げ原稿＆句読点なし息継ぎ改行テロップカンペ同時出力）';
        const personaDesc = personaMode === 'face_lock'
          ? '同一人物ロック（KF1で顔・髪・部屋着・生活空間を確定し、KF2以降へ @Image2 として全カット固定継承）'
          : '顔なし手元POVロック（KF1で同一の袖口・手元・生活卓上を確定し、KF2以降へ @Image2 として全カット固定継承）';

        let extra = '';
        if (selectedVesselPrompt) {
          extra += '・優先して試したい器：' + (VESSEL_SHORT[selectedVesselPrompt] || selectedVesselPrompt) + '（残り2案は別の器で対比提案）\\n';
        }
        if (selectedRefVideo) {
          extra += '・構造ベンチマーク動画：@' + selectedRefVideo.handle + '（' + selectedRefVideo.views_per_day.toLocaleString() + '/日｜冒頭「' + selectedRefVideo.hook_text.slice(0, 48) + '」｜' + selectedRefVideo.url + '）※秒割り・見せ方の骨格だけを参照し、言葉と中身は今回の商材の生口コミ100%で組むこと\\n';
        }

        document.getElementById('clearRefBtn').hidden = !(selectedVesselPrompt || selectedRefVideo);

        return (
          BASE + '/llms.txt と ' + BASE + '/data/vessels_and_prompts.v1.json と ' +
          BASE + '/data/winning_hooks_live.v1.json と ' + BASE + '/muse/SCRIPT_HANDBOOK.md を読み、' +
          '添付した商品の実物写真を大文字 @Image1 として固定して TikTok Shop 用の売れる動画を作ってください。\\n\\n' +
          '・売りたい商品：' + prod + '\\n' +
          '・確認済みの価格／特典：' + offer + '\\n' +
          '・出演スタイル：' + personaDesc + '\\n' +
          '・音声スタイル：' + audioDesc + '\\n' +
          extra + '\\n' +
          '【実行手順】\\n' +
          '1. 通販レビュー（Amazon・楽天・Qoo10・@cosme等）とSNSから要約前の生口コミ20件（★4〜5の熱狂＋★1〜2の不満）を集め、「①前の手段の不満（比較相手）」「②買う前の最大の疑い」「③使った瞬間の身体感覚・他人の反応」を抽出してください（生口コミが5件未満の新商品は捏造せず、レビュー雑コピペ追加か既存品乗り換え実証型V2かの2択を確認してください）。\\n' +
          '2. 旧式の3文固定や動作実況（「手に取って〜」等）を排し、実測5つの器から切り口が全く違う3案を提示してください（外枠4点ロックのみ厳守）。\\n' +
          '3. 一番刺さる推奨1案について、洗面台棒立ちを排し、STEP 1（KF1は @Image1 のみ、KF2以降は @Image1＋生成済みKF1＝@Image2 参照の Muse Image 2 基準画像）と、STEP 2（全クリップで @Image2＝KF1 を固定保持し、Clip 2以降はKF2/KF3を @Image3 追加添付しながら、1.5〜2秒刻みで片手自撮り/鏡→自分目線POV→1.5秒無言の超接写マクロFoley→生活動線と左下誘導を切り替える Muse Video 2 プロンプト一式）を出力してください。'
        );
      }

      function refreshPrompt() {
        document.getElementById('quickFields').hidden = activeMode !== 'quick';
        document.getElementById('pdcaFields').hidden = activeMode !== 'pdca';
        const labelMap = {
          quick: 'MUSE QUICK PROMPT · 実物写真を @Image1 として添付して貼り付け',
          space: 'MUSE SPACE INSTALLER · 初回1回貼るだけでサイドバーに専用スタジオを固定',
          pdca: 'MUSE 48H 1-VARIABLE PDCA · 全体を作り直さずボトルネック1箇所だけ差し替え'
        };
        document.getElementById('promptFrameLabel').textContent = labelMap[activeMode];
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

      ['inpProduct', 'inpOffer', 'selAudio', 'selPersona', 'inpPdcaProduct', 'selPdcaChannel', 'inpViews', 'inpRet2s', 'inpLikes', 'inpOrders'].forEach((id) => {
        const el = document.getElementById(id);
        if (!el) return;
        el.addEventListener('input', refreshPrompt);
        el.addEventListener('change', refreshPrompt);
      });

      document.getElementById('copyPromptBtn').addEventListener('click', () => {
        copyToClipboard(document.getElementById('promptPreview').textContent, 'Muse用プロンプトをコピーしました');
      });

      document.getElementById('clearRefBtn').addEventListener('click', () => {
        selectedVesselPrompt = '';
        selectedRefVideo = null;
        refreshPrompt();
      });

      // Render Right Rail: 5 Vessels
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
                '<button type="button" class="link-action" data-use-vessel="' + esc(v.id) + '">この器でプロンプト作成</button>' +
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

      // Populate Category select & Vessel chips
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
                (e.compliance_note ? '<p class="card-caution" style="margin-bottom: var(--space-xs);">' + esc(e.compliance_note) + '</p>' : '') +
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

      // Render Natural A/B Pairs Table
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

      // Render Feeds Table & Reader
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

      renderVesselsRail();
      initCatalogControls();
      renderCatalog();
      renderAbPairs();
      renderFeeds();
      refreshPrompt();
    })();
  </script>
</body>
</html>
`;

fs.writeFileSync(path.join(DIST_DIR, 'index.html'), html, 'utf8');

const sizeKb = (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1);
const llmsKb = (Buffer.byteLength(expandedLlms, 'utf8') / 1024).toFixed(1);
console.log(`Built dist/ successfully (BASE_URL=${BASE_URL})`);
console.log(`- index.html (OS v8.0 Editorial Ecosystem Index): ${sizeKb} KB`);
console.log(`- llms.txt: ${llmsKb} KB`);
console.log(`- Live catalog entries: ${cleanEntries.length}, A/B pairs: ${(liveDb.same_account_ab_pairs || []).length}`);
