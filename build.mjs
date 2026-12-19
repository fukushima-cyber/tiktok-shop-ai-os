import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CONTENT_DIR = path.join(__dirname, 'content');
const DIST_DIR = path.join(__dirname, 'dist');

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

// Clean & copy raw content to dist/
fs.rmSync(DIST_DIR, { recursive: true, force: true });
copyDir(CONTENT_DIR, DIST_DIR);
fs.writeFileSync(path.join(DIST_DIR, '.nojekyll'), '');

// Expand relative URLs ONLY for published OS directories
const rawLlms = readContent('llms.txt');
const expandedLlms = rawLlms.replace(
  /`\.\/((?:core|skills|scripts|data|cases|index|templates|patterns|muse)\/[^`]+)`/g,
  (_, p) => `\`${BASE_URL}/${p}\``
);
fs.writeFileSync(path.join(DIST_DIR, 'llms.txt'), expandedLlms, 'utf8');

const DOCS = [
  { id: 'llms', group: 'Muse 2 起動入口', title: 'llms.txt（Meta Muse 2 特化マスター起動書 v6.0）', path: 'llms.txt', badge: 'v6.0入口', raw: expandedLlms },
  { id: 'muse-space', group: 'Muse 2 起動入口', title: 'muse/SPACE_APP.md（Muse内ミニアプリ Spaces 構築設計書）', path: 'muse/SPACE_APP.md', badge: 'Spaces', raw: readContent('muse/SPACE_APP.md') },
  { id: 'muse-skill', group: 'Muse 2 起動入口', title: 'muse/SKILL.md（Muse Image 2 × Video 2 専用スキル定義）', path: 'muse/SKILL.md', badge: 'SKILL', raw: readContent('muse/SKILL.md') },
  { id: 'case-golden-plan', group: 'Muse 2 起動入口', title: '完成プロンプト実例集（カームセブン・冷凍餃子）', path: 'cases/golden-plan-example.md', badge: '実例', raw: readContent('cases/golden-plan-example.md') },
  { id: 'script-muse-studio', group: 'プロンプトエンジン & DB', title: 'muse_studio.py（252本DB×7ジャンル×6アングル Muse 2 コンパイラ）', path: 'scripts/muse_studio.py', badge: 'v6.0本丸', raw: '```python\n' + readContent('scripts/muse_studio.py') + '\n```' },
  { id: 'core-00', group: 'プロンプトエンジン & DB', title: '00 共通マーケ原理・攻めの薬機法・48h/GMV 3段階PDCA', path: 'core/00-os-principles.md', badge: '原理', raw: readContent('core/00-os-principles.md') },
  { id: 'winning-db-guide', group: 'プロンプトエンジン & DB', title: '実視聴252本 勝ち動画DB & 構造インデックス解説', path: 'index/winning-db-guide.md', badge: '252本DB', raw: readContent('index/winning-db-guide.md') },
  { id: 'case-assets', group: 'プロンプトエンジン & DB', title: '共有商品素材置き場（Google Drive：TTSオートフロー）', path: 'cases/assets-index.md', badge: 'Drive', raw: readContent('cases/assets-index.md') },
  { id: 'script-sheet-db', group: 'PDCA・補助スクリプト', title: 'sheet_db.py（ライブスプシDB検索・PDCA台帳・ROI判定）', path: 'scripts/sheet_db.py', badge: 'PDCA', raw: '```python\n' + readContent('scripts/sheet_db.py') + '\n```' },
  { id: 'skill-07', group: 'PDCA・補助スクリプト', title: '投稿後 48h / GMV ROI 振り返りプロトコル', path: 'skills/07-post-pdca.md', badge: '運用', raw: readContent('skills/07-post-pdca.md') },
];

// Compact 252-DB index for instant client-side matching inside the Studio App
const rawVideosDb = JSON.parse(readContent('data/winning_videos_100.json')).videos;
const rawStructIdx = JSON.parse(readContent('data/structure_index.v1.json')).rows;
const proofProfiles = JSON.parse(readContent('data/proof_profiles.v1.json')).profiles;
const patternsData = JSON.parse(readContent('data/patterns.json'));
const universalData = JSON.parse(readContent('data/universal_patterns.json'));

const vByNo = Object.fromEntries(rawVideosDb.map((v) => [Number(v.no), v]));
const compactDb = rawStructIdx.map((s) => {
  const v = vByNo[Number(s.no)] || {};
  return {
    no: Number(s.no),
    handle: v.handle || '',
    views: Number(v.views || 0),
    vpd: Math.round(Number(v.views_per_day || 0)),
    dur: Number(v.duration_sec || 20),
    tabletop: Boolean(s.tabletop_candidate),
    tags: s.product_tags || [],
    deps: s.observed_dependencies || [],
    roles: Array.from(new Set((s.events || []).map((e) => e.role))),
    hook: (v.hook_text || '').slice(0, 90),
    note: (s.screen_note || '').slice(0, 90),
  };
});

const payload = {
  baseUrl: BASE_URL,
  builtAt: new Date().toISOString().slice(0, 10),
  docs: DOCS,
  db: compactDb,
  proofProfiles,
  universal: universalData.universal,
  adapters: universalData.adapters,
  planningPatterns: patternsData.planning,
};

const safeJson = JSON.stringify(payload).replace(/</g, '\\u003c');

const TOKENS_CSS = `/* Hallmark · genre: modern-minimal · macrostructure: Workbench · theme: Cobalt · enrichment: typography-only · nav: N5 · footer: Ft2 */
:root {
  --font-display: "Space Grotesk", "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
  --font-body: "Geist", "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

  --color-paper: oklch(97.6% 0.005 252);
  --color-surface: oklch(99.2% 0.003 252);
  --color-surface-2: oklch(95.2% 0.007 252);
  --color-surface-3: oklch(92.4% 0.009 252);
  --color-rule: oklch(87.5% 0.010 252);
  --color-rule-strong: oklch(76.0% 0.014 252);
  --color-muted: oklch(44.0% 0.014 252);
  --color-ink-2: oklch(29.0% 0.016 252);
  --color-ink: oklch(17.5% 0.015 252);

  --color-accent: oklch(46.5% 0.175 258);
  --color-accent-hover: oklch(41.0% 0.175 258);
  --color-accent-soft: oklch(94.2% 0.026 258);
  --color-accent-ink: oklch(98.8% 0.004 252);
  --color-focus: oklch(48.0% 0.185 258);

  --color-ok: oklch(43.0% 0.125 152);
  --color-ok-soft: oklch(94.8% 0.025 152);
  --color-error: oklch(47.0% 0.185 27);
  --color-error-soft: oklch(95.0% 0.026 27);

  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-pill: 999px;
  --control-h: 44px;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-fast: 140ms;
}`;

ensureDir(path.join(__dirname, '.hallmark'));
fs.writeFileSync(path.join(__dirname, '.hallmark', 'tokens.css'), TOKENS_CSS + '\n', 'utf8');
fs.writeFileSync(
  path.join(__dirname, '.hallmark', 'log.json'),
  JSON.stringify(
    [
      {
        date: new Date().toISOString().slice(0, 10),
        genre: 'modern-minimal',
        mode: 'app-ui',
        macrostructure: 'Workbench',
        theme: 'Cobalt',
        nav: 'N5',
        footer: 'Ft2',
      },
    ],
    null,
    2
  ) + '\n',
  'utf8'
);

const html = `<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Muse 2 TikTok Shop Studio — OS v6.0</title>
  <meta name="description" content="Meta Muse（Muse Image 2 × Muse Video 2 × Muse Spaces）特化のTikTok Shopプロンプト＆ミニアプリ生成スタジオ" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+JP:wght@400;500;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet" />
  <style>
    ${TOKENS_CSS}

    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      background: var(--color-paper);
      color: var(--color-ink);
      font-family: var(--font-body);
      font-size: 15px;
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }

    :focus { outline: none; }
    :focus-visible {
      outline: 2px solid var(--color-focus);
      outline-offset: 2px;
    }

    /* N5 Floating Workbench Bar */
    .top-shell {
      max-width: 1360px;
      margin: 0 auto;
      padding: 16px 20px 8px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    .brand-cluster {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .brand-mark {
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 17px;
      letter-spacing: -0.025em;
      color: var(--color-ink);
      white-space: nowrap;
    }
    .brand-ver {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--color-accent);
      background: var(--color-accent-soft);
      border: 1px solid var(--color-rule);
      padding: 2px 8px;
      border-radius: var(--radius-pill);
      white-space: nowrap;
    }
    .nav-pill {
      display: inline-flex;
      align-items: center;
      gap: 3px;
      padding: 4px;
      max-width: 100%;
      overflow-x: auto;
      background: var(--color-surface);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-pill);
    }
    .nav-tab {
      appearance: none;
      border: 0;
      background: transparent;
      color: var(--color-ink-2);
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 500;
      height: 36px;
      padding: 0 13px;
      border-radius: var(--radius-pill);
      cursor: pointer;
      white-space: nowrap;
      transition: background-color var(--dur-fast) var(--ease-out), color var(--dur-fast) var(--ease-out);
    }
    @media (hover: hover) {
      .nav-tab:hover { background: var(--color-surface-2); color: var(--color-ink); }
    }
    .nav-tab[aria-selected="true"] {
      background: var(--color-ink);
      color: var(--color-accent-ink);
    }

    .top-actions {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .btn {
      appearance: none;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      height: var(--control-h);
      padding: 0 18px;
      border-radius: var(--radius-pill);
      border: 1px solid var(--color-rule-strong);
      background: var(--color-surface);
      color: var(--color-ink);
      font-family: var(--font-body);
      font-size: 13.5px;
      font-weight: 600;
      text-decoration: none;
      white-space: nowrap;
      cursor: pointer;
      transition: background-color var(--dur-fast) var(--ease-out), border-color var(--dur-fast) var(--ease-out);
    }
    @media (hover: hover) {
      .btn:hover { background: var(--color-surface-2); }
    }
    .btn:active { transform: translateY(1px); }

    .btn-primary {
      background: var(--color-accent);
      border-color: var(--color-accent);
      color: var(--color-accent-ink);
    }
    @media (hover: hover) {
      .btn-primary:hover {
        background: var(--color-accent-hover);
        border-color: var(--color-accent-hover);
      }
    }
    .btn-ink {
      background: var(--color-ink);
      border-color: var(--color-ink);
      color: var(--color-accent-ink);
    }
    @media (hover: hover) {
      .btn-ink:hover { background: var(--color-ink-2); border-color: var(--color-ink-2); }
    }
    .btn-compact {
      height: 36px;
      padding: 0 14px;
      font-size: 12.5px;
      border-radius: var(--radius-sm);
    }

    .container {
      max-width: 1360px;
      margin: 0 auto;
      padding: 12px 20px 56px;
    }

    /* Two-column asymmetric header strip */
    .studio-intro {
      display: grid;
      grid-template-columns: 1.25fr 1fr;
      gap: 28px;
      align-items: end;
      padding: 12px 0 24px;
      border-bottom: 1px solid var(--color-rule);
      margin-bottom: 24px;
    }
    @media (max-width: 920px) {
      .studio-intro { grid-template-columns: 1fr; gap: 12px; }
    }
    .studio-intro h1 {
      font-family: var(--font-display);
      font-size: clamp(1.65rem, 2.6vw, 2.35rem);
      font-weight: 700;
      line-height: 1.18;
      letter-spacing: -0.03em;
      margin: 0;
    }
    .studio-intro p {
      margin: 0;
      color: var(--color-ink-2);
      font-size: 14px;
      max-width: 62ch;
    }

    .view { display: none; }
    .view.active { display: block; }

    /* Split-Pane Workbench */
    .workbench {
      display: grid;
      grid-template-columns: minmax(360px, 460px) minmax(0, 1fr);
      gap: 24px;
      align-items: start;
    }
    @media (max-width: 1024px) {
      .workbench { grid-template-columns: 1fr; }
    }

    .panel {
      background: var(--color-surface);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-md);
      padding: 20px;
    }
    .panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding-bottom: 14px;
      margin-bottom: 16px;
      border-bottom: 1px solid var(--color-rule);
    }
    .panel-title {
      font-family: var(--font-display);
      font-size: 16px;
      font-weight: 700;
      letter-spacing: -0.015em;
      margin: 0;
    }

    /* Quick Preset Strip */
    .preset-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 18px;
    }
    .preset-chip {
      appearance: none;
      border: 1px solid var(--color-rule);
      background: var(--color-paper);
      color: var(--color-ink-2);
      border-radius: var(--radius-sm);
      min-height: 36px;
      padding: 6px 10px;
      font-family: var(--font-body);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      white-space: nowrap;
      transition: background-color var(--dur-fast) var(--ease-out), border-color var(--dur-fast) var(--ease-out);
    }
    @media (hover: hover) {
      .preset-chip:hover { background: var(--color-surface-2); color: var(--color-ink); }
    }
    .preset-chip.active {
      background: var(--color-accent-soft);
      border-color: var(--color-accent);
      color: var(--color-ink);
      font-weight: 600;
    }

    /* DADS + Hallmark No-Layout-Shift Form Controls */
    .field-grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }
    @media (max-width: 520px) {
      .field-grid-2 { grid-template-columns: 1fr; }
    }
    .field {
      margin-bottom: 14px;
    }
    .field-label {
      display: block;
      font-size: 13px;
      font-weight: 600;
      color: var(--color-ink);
      margin-bottom: 6px;
    }
    .field-req {
      font-size: 11px;
      font-weight: 600;
      color: var(--color-accent);
      margin-left: 6px;
    }
    .input, .select, .textarea {
      width: 100%;
      border: 1px solid var(--color-rule-strong);
      outline: 2px solid transparent;
      outline-offset: 1px;
      border-radius: var(--radius-sm);
      background: var(--color-surface);
      color: var(--color-ink);
      font-family: var(--font-body);
      font-size: 14px;
      padding: 0 12px;
      transition: background-color var(--dur-fast) var(--ease-out), border-color var(--dur-fast) var(--ease-out);
    }
    .input, .select {
      height: var(--control-h);
    }
    .textarea {
      padding: 10px 12px;
      min-height: 68px;
      resize: vertical;
      line-height: 1.5;
    }
    @media (hover: hover) {
      .input:hover, .select:hover, .textarea:hover {
        background: var(--color-paper);
      }
    }
    .input:focus, .select:focus, .textarea:focus {
      outline: 2px solid var(--color-focus);
      border-color: var(--color-ink-2);
    }
    .input[aria-invalid="true"], .textarea[aria-invalid="true"] {
      border-color: var(--color-error);
    }
    .field-help {
      font-size: 12px;
      color: var(--color-muted);
      margin-top: 4px;
      min-height: 1.3em;
    }

    /* Compliance Status Alert (Icon + Text, never color alone) */
    .guard-banner {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 12px 14px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-ok);
      background: var(--color-ok-soft);
      color: var(--color-ink);
      font-size: 12.5px;
      line-height: 1.5;
      margin-top: 8px;
    }
    .guard-banner.is-error {
      border-color: var(--color-error);
      background: var(--color-error-soft);
    }
    .guard-tag {
      font-family: var(--font-mono);
      font-weight: 600;
      font-size: 11.5px;
      padding: 2px 6px;
      border-radius: 4px;
      background: var(--color-ok);
      color: var(--color-accent-ink);
      white-space: nowrap;
    }
    .guard-banner.is-error .guard-tag {
      background: var(--color-error);
    }

    /* Right Pane: Metrics & Matched DB */
    .metrics-strip {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 16px;
      font-variant-numeric: tabular-nums;
    }
    @media (max-width: 720px) {
      .metrics-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    .metric-box {
      padding: 10px 12px;
      background: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
    }
    .metric-k {
      font-size: 11.5px;
      color: var(--color-muted);
    }
    .metric-v {
      font-family: var(--font-display);
      font-size: 17px;
      font-weight: 700;
      color: var(--color-ink);
      margin-top: 2px;
    }

    .db-match-box {
      padding: 12px 14px;
      background: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
      margin-bottom: 16px;
      font-size: 13px;
    }
    .db-match-title {
      font-weight: 600;
      font-size: 12.5px;
      color: var(--color-ink-2);
      margin-bottom: 8px;
    }
    .db-ref-list {
      display: flex;
      flex-direction: column;
      gap: 6px;
      font-variant-numeric: tabular-nums;
    }
    .db-ref-item {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 8px;
      padding-top: 6px;
      border-top: 1px solid var(--color-rule);
    }
    .db-ref-item:first-child { border-top: 0; padding-top: 0; }
    .mono-tag {
      font-family: var(--font-mono);
      font-size: 11.5px;
      padding: 1px 7px;
      border-radius: 4px;
      background: var(--color-surface-2);
      border: 1px solid var(--color-rule);
      color: var(--color-ink);
      white-space: nowrap;
    }

    /* Output Sub-Tabs */
    .sub-tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      border-bottom: 1px solid var(--color-rule);
      padding-bottom: 12px;
      margin-bottom: 16px;
    }
    .sub-tab {
      appearance: none;
      border: 1px solid var(--color-rule);
      background: var(--color-paper);
      color: var(--color-ink-2);
      height: 38px;
      padding: 0 14px;
      border-radius: var(--radius-sm);
      font-family: var(--font-body);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }
    .sub-tab[aria-selected="true"] {
      background: var(--color-accent);
      border-color: var(--color-accent);
      color: var(--color-accent-ink);
    }

    .out-pane { display: none; }
    .out-pane.active { display: block; }

    .prompt-block {
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
      background: var(--color-paper);
      margin-bottom: 14px;
    }
    .prompt-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 10px 14px;
      border-bottom: 1px solid var(--color-rule);
      background: var(--color-surface-2);
    }
    .prompt-label {
      font-family: var(--font-mono);
      font-size: 12.5px;
      font-weight: 600;
      color: var(--color-ink);
    }
    .prompt-pre {
      margin: 0;
      padding: 14px;
      font-family: var(--font-mono);
      font-size: 12.5px;
      line-height: 1.65;
      white-space: pre-wrap;
      word-break: break-word;
      color: var(--color-ink);
      max-height: 460px;
      overflow-y: auto;
    }

    /* View 2: Muse Spaces Mini-App Installer */
    .spaces-layout {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 24px;
      align-items: start;
    }
    @media (max-width: 960px) {
      .spaces-layout { grid-template-columns: 1fr; }
    }
    .step-list {
      margin: 0;
      padding-left: 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .notice-bar {
      padding: 14px 16px;
      border: 1px solid var(--color-rule-strong);
      border-radius: var(--radius-sm);
      background: var(--color-paper);
      font-size: 13.5px;
      color: var(--color-ink-2);
      margin-top: 16px;
    }

    /* View 3: 252-DB & Docs Explorer */
    .docs-grid {
      display: grid;
      grid-template-columns: 270px minmax(0, 1fr);
      gap: 24px;
      align-items: start;
    }
    @media (max-width: 920px) {
      .docs-grid { grid-template-columns: 1fr; }
    }
    .doc-nav-group {
      font-size: 11.5px;
      font-weight: 700;
      color: var(--color-muted);
      margin: 14px 0 6px;
    }
    .doc-nav-group:first-child { margin-top: 0; }
    .doc-nav-btn {
      width: 100%;
      text-align: left;
      appearance: none;
      border: 1px solid transparent;
      background: transparent;
      color: var(--color-ink-2);
      min-height: 40px;
      padding: 8px 10px;
      border-radius: var(--radius-sm);
      font-family: var(--font-body);
      font-size: 13px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    @media (hover: hover) {
      .doc-nav-btn:hover { background: var(--color-surface-2); color: var(--color-ink); }
    }
    .doc-nav-btn.active {
      background: var(--color-accent-soft);
      border-color: var(--color-accent);
      color: var(--color-ink);
      font-weight: 600;
    }
    .md-render h1 { font-family: var(--font-display); font-size: 22px; margin-top: 0; }
    .md-render h2 { font-family: var(--font-display); font-size: 17px; margin-top: 24px; padding-bottom: 6px; border-bottom: 1px solid var(--color-rule); }
    .md-render h3 { font-size: 15px; margin-top: 18px; }
    .md-render pre { background: var(--color-paper); border: 1px solid var(--color-rule); border-radius: var(--radius-sm); padding: 12px; overflow-x: auto; font-family: var(--font-mono); font-size: 12.5px; }
    .md-render code { font-family: var(--font-mono); font-size: 12.5px; background: var(--color-surface-2); padding: 1px 5px; border-radius: 4px; }
    .md-render pre code { background: transparent; padding: 0; }
    .md-render table { width: 100%; border-collapse: collapse; margin: 14px 0; font-size: 13px; font-variant-numeric: tabular-nums; }
    .md-render th, .md-render td { border: 1px solid var(--color-rule); padding: 8px 10px; text-align: left; vertical-align: top; }
    .md-render th { background: var(--color-surface-2); font-weight: 600; }

    /* Ft2 Restrained Single-Line Footer */
    .site-footer {
      max-width: 1360px;
      margin: 0 auto;
      padding: 20px;
      border-top: 1px solid var(--color-rule);
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      font-size: 12.5px;
      color: var(--color-muted);
    }

    /* Fixed Corner Toast (zero layout shift) */
    .toast {
      position: fixed;
      right: 20px;
      bottom: 20px;
      padding: 10px 16px;
      border-radius: var(--radius-sm);
      background: var(--color-ink);
      color: var(--color-accent-ink);
      font-size: 13px;
      font-weight: 500;
      opacity: 0;
      pointer-events: none;
      transform: translateY(6px);
      transition: opacity var(--dur-fast) var(--ease-out), transform var(--dur-fast) var(--ease-out);
      z-index: 50;
    }
    .toast.show {
      opacity: 1;
      transform: translateY(0);
    }
  </style>
</head>
<body>
  <header class="top-shell">
    <div class="brand-cluster">
      <span class="brand-mark">MUSE 2 SHOP STUDIO</span>
      <span class="brand-ver">v6.0 · Muse 2</span>
    </div>

    <nav class="nav-pill" role="tablist" aria-label="スタジオ画面切替">
      <button class="nav-tab" role="tab" aria-selected="true" data-view="view-studio">プロンプト生成スタジオ</button>
      <button class="nav-tab" role="tab" aria-selected="false" data-view="view-spaces">Muse内アプリ化（Spaces）</button>
      <button class="nav-tab" role="tab" aria-selected="false" data-view="view-docs">252本DB・仕様書</button>
    </nav>

    <div class="top-actions">
      <a class="btn btn-compact" id="rawLlmsBtn" target="_blank" rel="noopener">llms.txt</a>
      <button class="btn btn-primary btn-compact" style="border-radius:var(--radius-pill);height:38px;padding:0 16px;" id="copyMasterTopBtn">Muse一括実行文をコピー</button>
    </div>
  </header>

  <main class="container">
    <!-- VIEW 1: INTERACTIVE MUSE 2 PROMPT STUDIO -->
    <section id="view-studio" class="view active">
      <div class="studio-intro">
        <h1>商品実写1枚（@Image1）と252本勝ちDBから、Muse Image 2 × Video 2 の完成プロンプトを組む。</h1>
        <p>
          暗いスマホ動画の切り貼りや機械音声を廃止。商品外観を <code>@Image1</code> に厳密ロックした2Kキーフレーム3枚と、6秒×3本（計9カット・日本語音声＆効果音ネイティブ同期・字幕焼き込みなし）のディレクタープロンプトを即時コンパイルします。
        </p>
      </div>

      <div class="workbench">
        <!-- LEFT PANE: PRODUCT & ANGLE FORM -->
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">商材・訴求アングル入力</h2>
            <span class="mono-tag">@Image1 商品ロック</span>
          </div>

          <div class="preset-bar" aria-label="検証用ワンクリック商材プリセット">
            <button type="button" class="preset-chip active" data-preset="calm7">カームセブン（美容液・DB一致）</button>
            <button type="button" class="preset-chip" data-preset="gyoza">黒豚冷凍餃子（食品・DB外）</button>
            <button type="button" class="preset-chip" data-preset="battery">直挿しモバイルバッテリー（ガジェット）</button>
            <button type="button" class="preset-chip" data-preset="lint">電動毛玉取り（生活ツール）</button>
          </div>

          <div class="field-grid-2">
            <div class="field">
              <label class="field-label" for="fProduct">商品名<span class="field-req">必須</span></label>
              <input class="input" id="fProduct" type="text" value="カームセブン" aria-required="true" />
            </div>
            <div class="field">
              <label class="field-label" for="fBrand">ブランド名</label>
              <input class="input" id="fBrand" type="text" value="KINUI" />
            </div>
          </div>

          <div class="field-grid-2">
            <div class="field">
              <label class="field-label" for="fGenre">物理実証ジャンル</label>
              <select class="select" id="fGenre">
                <option value="skincare_serum">美容液・スキンケア（滴下→伸び→ツヤ）</option>
                <option value="cosmetics_color">メイク・コスメ（チップ→発色→密着）</option>
                <option value="spray_mist_fragrance">ミスト・香水（逆光噴霧→微粒子→携帯）</option>
                <option value="food_cooking">食品・グルメ（調理シズル→湯気→断面）</option>
                <option value="power_bank_gadget">ガジェット・充電器（接続→即点灯→サイズ）</option>
                <option value="fabric_cleaner_lint">掃除・毛玉取り（処理前→1往復→同一箇所比較）</option>
                <option value="bag_storage">バッグ・収納（全開→収納→スマート閉口）</option>
              </select>
            </div>
            <div class="field">
              <label class="field-label" for="fAngle">訴求アングル（マンネリ防止6種）</label>
              <select class="select" id="fAngle">
                <option value="skeptic_flip">正直レビュー・買う前の不安裏返し型（G04）</option>
                <option value="gap_surprise">見た目ギャップ逆転型（G03）</option>
                <option value="morning_pain">日常の失敗場面ピンポイント救済型（G07）</option>
                <option value="stop_regret">一度やめて戻ったリピート本音型（G10）</option>
                <option value="time_saving_hack">3秒時短・ストレスゼロ実演型（G07）</option>
                <option value="sale_urgency">公式セール・買い時速報型（セール確認時のみ）</option>
              </select>
            </div>
          </div>

          <div class="field-grid-2">
            <div class="field">
              <label class="field-label" for="fMode">Muse Video 2 生成構成</label>
              <select class="select" id="fMode">
                <option value="pro_3clip">Pro：6秒×3本＝18秒・9カット（商品崩れゼロ推奨）</option>
                <option value="fast_1clip">Fast：16秒一発生成（5カット試作用）</option>
              </select>
            </div>
            <div class="field">
              <label class="field-label" for="fPersona">映像スタイル</label>
              <select class="select" id="fPersona">
                <option value="faceless_hand">顔なし・手元実演POV（自然光洗面台/卓上）</option>
                <option value="ugc_creator">20〜30代日本人クリエイターUGC＋手元接写</option>
              </select>
            </div>
          </div>

          <div class="field-grid-2">
            <div class="field">
              <label class="field-label" for="fOffer">セール・オファー条件</label>
              <select class="select" id="fOffer">
                <option value="none">通常期（未確認セール言及を自動遮断）</option>
                <option value="verified_sale">公式セール・クーポン確認済み</option>
              </select>
            </div>
            <div class="field">
              <label class="field-label" for="fOfferText">確認済みセール表記</label>
              <input class="input" id="fOfferText" type="text" value="" placeholder="例：トクトクSALE対象" />
            </div>
          </div>

          <div class="field">
            <label class="field-label" for="fPain">1. 使う前のリアルな悩み・失敗場面<span class="field-req">必須</span></label>
            <textarea class="textarea" id="fPain">朝のメイク前にとろみ美容液を塗るとベタついてヨレる</textarea>
          </div>

          <div class="field">
            <label class="field-label" for="fSurprise">2. 見た目や動きのギャップ（画面で見せる物理変化）<span class="field-req">必須</span></label>
            <textarea class="textarea" id="fSurprise">乳液みたいに真っ白で濃厚なのに広げると水みたいにほどける</textarea>
          </div>

          <div class="field">
            <label class="field-label" for="fBenefit">3. 使った直後の快適さ・日常ベネフィット<span class="field-req">必須</span></label>
            <textarea class="textarea" id="fBenefit">ツヤが出るのにペタつかずすぐ化粧できる</textarea>
          </div>

          <div class="field">
            <label class="field-label" for="fSpec">4. 確認済み商品特徴・スペック</label>
            <input class="input" id="fSpec" type="text" value="無香料・CICAやナイアシンアミド配合のスポイト容器" />
            <div class="field-help">※個人の感想です は自動除外。明確な薬機法違反語のみリアルタイム検査します。</div>
          </div>

          <div id="guardBanner" class="guard-banner" role="status" aria-live="polite">
            <span class="guard-tag" id="guardTag">READY</span>
            <div id="guardMsg">薬機法・景表法・注記排除チェック通過。そのままMuseへ貼り付け可能です。</div>
          </div>
        </div>

        <!-- RIGHT PANE: COMPILED MUSE 2 OUTPUTS -->
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Muse Image 2 × Video 2 コンパイル出力</h2>
            <button type="button" class="btn btn-primary btn-compact" id="copyActiveMasterBtn">Muse一括プロンプトをコピー</button>
          </div>

          <div class="metrics-strip">
            <div class="metric-box">
              <div class="metric-k">総尺 / カット数</div>
              <div class="metric-v" id="mShots">18s / 9 cuts</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">発話文字数 / 密度</div>
              <div class="metric-v" id="mDensity">168字 · 9.3字/s</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">商品一貫性アンカー</div>
              <div class="metric-v">@Image1 + 2K KF</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">ピクセル字幕焼き込み</div>
              <div class="metric-v">OFF（崩れゼロ）</div>
            </div>
          </div>

          <div class="db-match-box">
            <div class="db-match-title" id="dbMatchHeader">実視聴252本DBから自動転用した勝ち実演構造</div>
            <div class="db-ref-list" id="dbMatchList"></div>
          </div>

          <div class="sub-tabs" role="tablist" aria-label="出力フォーマット切替">
            <button type="button" class="sub-tab" role="tab" aria-selected="true" data-out="out-master">1. Museチャット一括貼り付け</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-image2">2. Muse Image 2（2K×3枚）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-video2">3. Muse Video 2（音声同期マルチショット）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-tiktok">4. TikTok投稿文 & API JSON</button>
          </div>

          <div id="out-master" class="out-pane active">
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">Meta Muse に商品写真（@Image1）を添えてそのまま貼る1本化プロンプト</span>
                <button type="button" class="btn btn-ink btn-compact" data-copy-target="preMaster">コピー</button>
              </div>
              <pre class="prompt-pre" id="preMaster"></pre>
            </div>
          </div>

          <div id="out-image2" class="out-pane">
            <div id="image2Cards"></div>
          </div>

          <div id="out-video2" class="out-pane">
            <div id="video2Cards"></div>
          </div>

          <div id="out-tiktok" class="out-pane">
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">TikTok投稿用セリフ・テロップ控え & #PRキャプション</span>
                <button type="button" class="btn btn-ink btn-compact" data-copy-target="preTiktok">コピー</button>
              </div>
              <pre class="prompt-pre" id="preTiktok"></pre>
            </div>
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">Meta Model API / fal.ai ペイロード JSON（開発・自動化用）</span>
                <button type="button" class="btn btn-compact" data-copy-target="preApiJson">JSONをコピー</button>
              </div>
              <pre class="prompt-pre" id="preApiJson"></pre>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- VIEW 2: MUSE IN-APP MINI-APP (SPACES) INSTALLER -->
    <section id="view-spaces" class="view">
      <div class="studio-intro">
        <h1>Meta Muse の内部に、専用ミニアプリ（Space）として常駐させる。</h1>
        <p>
          Meta Muse の <code>Spaces</code> 機能を使うと、このスタジオと同じ「252本勝ちDB照合＋6アングル切替＋Muse Image 2 / Video 2 連続生成＋48h GMVトラッカー」を Muse のサイドバー内に自分専用アプリとしてピン留めできます。
        </p>
      </div>

      <div class="spaces-layout">
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">1クリック：Muse内ミニアプリ（Space）構築プロンプト</h2>
            <button type="button" class="btn btn-primary btn-compact" data-copy-target="preSpaceInstall">Space構築文をコピー</button>
          </div>
          <pre class="prompt-pre" id="preSpaceInstall"></pre>

          <div class="notice-bar">
            <strong>チーム配布時の実務ポイント：</strong>
            Meta Muse の <code>Spaces</code> は現時点で他アカウントへの直接Spaceリンク共有に未対応です。メンバーへ配る際は、このページのURL（または上のSpace構築プロンプト1文）を共有してください。各自のMuseに貼るだけで10秒で同じミニアプリがサイドバーに立ち上がります。
          </div>
        </div>

        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Muse チャット単発起動用（Spaceを作らず即制作）</h2>
            <button type="button" class="btn btn-ink btn-compact" data-copy-target="preQuickChat">起動1文をコピー</button>
          </div>
          <pre class="prompt-pre" id="preQuickChat"></pre>
          <ol class="step-list" style="margin-top:16px;font-size:13.5px;color:var(--color-ink-2);">
            <li>Meta Muse を開き、売りたい商品の正面写真（ECスクショやスマホ写真）を1〜2枚添付する。</li>
            <li>上のプロンプト（または「プロンプト生成スタジオ」で作った一括プロンプト）を貼って送信する。</li>
            <li>Muse が <code>Muse Image 2</code> で9:16・2Kのキーフレーム3枚を生成したあと、そのまま <code>Muse Video 2</code> で日本語音声＆効果音同期つきの3クリップ（計18秒・9カット）を書き出す。</li>
          </ol>
        </div>
      </div>
    </section>

    <!-- VIEW 3: 252-DB & OS DOCS -->
    <section id="view-docs" class="view">
      <div class="docs-grid">
        <aside class="panel" id="docSidebar"></aside>
        <article class="panel">
          <div class="panel-head">
            <span class="mono-tag" id="docPathLabel">llms.txt</span>
            <div style="display:flex;gap:8px;">
              <button type="button" class="btn btn-compact" id="copyDocRawBtn">Markdownをコピー</button>
              <a class="btn btn-compact" id="openDocRawLink" target="_blank" rel="noopener">生ファイルを開く</a>
            </div>
          </div>
          <div class="md-render" id="docRender"></div>
        </article>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>MUSE 2 SHOP STUDIO · TikTok Shop Creative OS v6.0</span>
    <span>Specialized for Meta Muse · Muse Image 2 (2K @Image1 Lock) · Muse Video 2 (Multi-Shot Native Audio)</span>
  </footer>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script id="os-payload" type="application/json">${safeJson}</script>
  <script>
    const DATA = JSON.parse(document.getElementById('os-payload').textContent);
    const isLocal = location.hostname === 'localhost' || location.hostname === '127.0.0.1' || location.protocol === 'file:';
    const PUBLIC_BASE = isLocal ? DATA.baseUrl : (location.origin + location.pathname.replace(/\\/index\\.html$/, '').replace(/\\/+$/, ''));

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(window.__toastTimer);
      window.__toastTimer = setTimeout(() => t.classList.remove('show'), 1800);
    }

    async function copyText(txt, label = 'コピーしました') {
      try {
        await navigator.clipboard.writeText(txt);
      } catch {
        const ta = document.createElement('textarea');
        ta.value = txt;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
      }
      showToast(label);
    }

    // Top Navigation Tabs
    document.querySelectorAll('.nav-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.nav-tab').forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
        document.querySelectorAll('.view').forEach((v) => v.classList.toggle('active', v.id === btn.dataset.view));
      });
    });

    // Output Sub-Tabs
    document.querySelectorAll('.sub-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.sub-tab').forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
        document.querySelectorAll('.out-pane').forEach((p) => p.classList.toggle('active', p.id === btn.dataset.out));
      });
    });

    // Presets across DB beauty & non-DB genres
    const PRESETS = {
      calm7: {
        product: 'カームセブン',
        brand: 'KINUI',
        genre: 'skincare_serum',
        angle: 'skeptic_flip',
        pain: '朝のメイク前にとろみ美容液を塗るとベタついてヨレる',
        surprise: '乳液みたいに真っ白で濃厚なのに広げると水みたいにほどける',
        benefit: 'ツヤが出るのにペタつかずすぐ化粧できる',
        spec: '無香料・CICAやナイアシンアミド配合のスポイト容器',
      },
      gyoza: {
        product: '黒豚大粒冷凍餃子',
        brand: '鹿児島黒豚本舗',
        genre: 'food_cooking',
        angle: 'time_saving_hack',
        pain: '仕事帰りに冷凍餃子を焼くと皮がフライパンにくっついて破れる',
        surprise: '水なし油なしで並べてフタをするだけでパリッパリの羽根が立ち、箸で割ると肉汁があふれる',
        benefit: '包丁いらず5分で専門店の焼き立てが出せて忙しい日の夕食が一気にラクになる',
        spec: '国産黒豚100%使用・バラ凍結30個入りチャック袋',
      },
      battery: {
        product: '超小型直挿しモバイルバッテリー',
        brand: 'POCKET CHARGE',
        genre: 'power_bank_gadget',
        angle: 'morning_pain',
        pain: '外出先で充電が切れそうなのにバッグの中でケーブルが絡まって邪魔になる',
        surprise: 'リップサイズでスマホの下に片手でカチッと直挿しした瞬間に急速充電ランプが点灯する',
        benefit: '充電しながら片手でそのままスマホ操作できてミニポーチにも余裕で入る',
        spec: 'ケーブル不要Type-C直挿し・5000mAh・折りたたみスタンド付き',
      },
      lint: {
        product: 'パワフル電動毛玉取りクリーナー',
        brand: 'SMOOTH KNIT',
        genre: 'fabric_cleaner_lint',
        angle: 'gap_surprise',
        pain: 'お気に入りのニットの袖が毛玉だらけでくたびれて見える',
        surprise: '生地の上を軽くひと撫でしただけで毛玉だけがごっそり取れて新品みたいな編み目に戻る',
        benefit: '衣替え前のニットが数分で蘇って生地を傷めず気持ちよく着られる',
        spec: '6枚刃ステンレスメッシュ・USB充電式・ダストボックスワンタッチ開閉',
      },
    };

    const ANGLES = {
      gap_surprise: {
        id: 'gap_surprise',
        pattern: 'G03',
        label: '見た目ギャップ逆転型（G03）',
        lighting: 'Bright natural morning daylight from a side window hitting a clean travertine vanity or table, crisp specular reflections, realistic contact shadows',
      },
      morning_pain: {
        id: 'morning_pain',
        pattern: 'G07',
        label: '日常の失敗場面ピンポイント救済型（G07）',
        lighting: 'Soft warm 8:00 AM window sunlight across a lived-in Japanese apartment counter, shallow depth of field, authentic textures',
      },
      skeptic_flip: {
        id: 'skeptic_flip',
        pattern: 'G04',
        label: '正直レビュー・買う前の不安裏返し型（G04）',
        lighting: 'Clean neutral daylight in a minimalist Japanese apartment tabletop, honest close-up smartphone UGC framing without beauty filters',
      },
      stop_regret: {
        id: 'stop_regret',
        pattern: 'G10',
        label: '一度やめて戻ったリピート本音型（G10）',
        lighting: 'Warm late-afternoon natural window light across a tidy Japanese shelf, realistic skin tones and grounded handheld motion',
      },
      time_saving_hack: {
        id: 'time_saving_hack',
        pattern: 'G07',
        label: '3秒時短・ストレスゼロ実演型（G07）',
        lighting: 'Crisp bright natural daylight across a clutter-free kitchen or desk surface, high-contrast material clarity',
      },
      sale_urgency: {
        id: 'sale_urgency',
        pattern: 'G23',
        label: '公式セール・買い時速報型（G23）',
        lighting: 'Punchy bright daylight close-up with dynamic handheld push-in on the hero package and active physical demonstration',
      },
    };

    const GENRE_PHYSICS = {
      skincare_serum: {
        lens: 'iPhone 16 Pro vertical 9:16 UGC framing paired with 85mm macro f/2.8 close-ups for liquid and skin micro-texture',
        kf1: 'The exact product bottle from @Image1 resting on a clean sunlit Japanese washbasin counter beside its open box; a manicured feminine hand twists open the cap and lifts the dropper/applicator so the rich serum glistens at the tip',
        kf2: "Macro close-up of the back of a healthy Japanese woman's hand under soft side window light, a plump drop of serum matching @Image2 poised on bare skin with crisp specular highlight",
        kf3: "Hero two-shot of the exact bottle and package from @Image1 held cleanly in a Japanese woman's hand at chest level in a bright room, label typography sharp and legible, lower-left corner clean for TikTok cart UI",
        c1: [
          'Shot 1 (0.0–1.8s): Tight vertical close-up of @Image1 on a sunlit vanity; fingers briskly twist the cap and pull the dropper upward, revealing thick glistening serum on the pipette.',
          'Shot 2 (1.8–4.0s): Hard cut to macro angle as the pipette releases one plump drop onto the back of a clean hand.',
          'Shot 3 (4.0–6.0s): Subtle push-in as the hand tilts slightly, showing the rich viscosity of the drop before spreading.',
        ],
        c2: [
          'Shot 1 (0.0–2.2s): Macro close-up starting from KF2_proof_peak; index and middle fingers glide smoothly across the drop in one fluid sweep, melting the opaque texture into a sheer watery veil.',
          'Shot 2 (2.2–4.2s): Hard cut to a slightly wider hand angle tilting toward the window light, revealing a fresh hydrated dewy glow with zero white residue.',
          'Shot 3 (4.2–6.0s): Crisp close-up of fingertips lightly tapping the hydrated skin surface and lifting cleanly away with zero sticky stringiness.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): Medium close-up picking up @Image1 cleanly from the tidy vanity shelf, showing the hygienic dropper.',
          'Shot 2 (2.0–4.0s): Hard cut to macro rack-focus across the front label of @Image1 catching natural daylight.',
          'Shot 3 (4.0–6.0s): Steady hero hold of @Image1 and box from KF3_hero_cta while the other hand gestures subtly toward the bottom-left cart area.',
        ],
        foley1: 'Crisp glass cap twist, subtle liquid pipette suction sound, quiet morning room tone.',
        foley2: 'Soft silky skin glide sound, light clean finger tap, natural room acoustics.',
        foley3: 'Gentle glass bottle pick-up click, warm conversational room tone.',
      },
      cosmetics_color: {
        lens: 'Vertical 9:16 smartphone UGC camera + 60mm macro f/2.8 swatch optics with true-to-life color rendering',
        kf1: "The exact cosmetic item from @Image1 opened in a Japanese woman's hand under bright natural window daylight, showing the applicator tip and vivid pigment",
        kf2: 'Macro swatch on fair-warm Japanese inner wrist matching @Image2, crisp pigment edge and dimensional glossy/velvet sheen',
        kf3: 'Hero close-up of the cosmetic case and package from @Image1 held neatly in hand with uncluttered lower-left space',
        c1: [
          'Shot 1 (0.0–1.8s): Tight close-up of @Image1 clicking open in hand, pulling out the applicator tip loaded with pigment.',
          'Shot 2 (1.8–3.9s): Hard cut to macro view of the applicator gliding a single vivid stroke onto clean skin.',
          'Shot 3 (3.9–6.0s): Close-up wrist tilt under window light showing immediate color payoff.',
        ],
        c2: [
          'Shot 1 (0.0–2.1s): Macro shot starting from KF2_proof_peak as a fingertip blends the swatch edge smoothly without patchiness.',
          'Shot 2 (2.1–4.2s): Hard cut to a clean white tissue pressing once against the set finish, showing minimal transfer.',
          'Shot 3 (4.2–6.0s): Slow angle turn catching daylight across the smooth finish.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): Compact case @Image1 slipping effortlessly into a small daily makeup pouch.',
          'Shot 2 (2.0–4.0s): Hard cut to macro front view of @Image1 shade label.',
          'Shot 3 (4.0–6.0s): Steady hero hold from KF3_hero_cta with subtle gesture toward bottom-left cart.',
        ],
        foley1: 'Crisp cosmetic cap click, smooth applicator swipe.',
        foley2: 'Soft fingertip blend, light tissue press.',
        foley3: 'Soft pouch zip, crisp case click.',
      },
      spray_mist_fragrance: {
        lens: 'Vertical 9:16 35mm f/1.8 backlit natural sunlight setup capturing ultra-fine micro-mist particles',
        kf1: 'The exact spray bottle from @Image1 held against warm backlit morning sunlight with a darker neutral wall behind so fine mist particles stand out',
        kf2: 'Close-up of @Image1 mid-spray releasing an ultra-fine cloud of micro-droplets dispersing evenly without heavy drips',
        kf3: 'Hero shot of @Image1 beside a compact daily bag showing portable size and sharp front label',
        c1: [
          'Shot 1 (0.0–1.8s): Backlit close-up pressing the nozzle of @Image1 once, releasing a cloud of ultra-fine mist in sunbeams.',
          'Shot 2 (1.8–3.8s): Hard cut to macro view of fine mist hanging softly in the air without wet droplets.',
          'Shot 3 (3.8–6.0s): Clean medium close-up pulling @Image1 out of its box on a sunlit wooden dresser.',
        ],
        c2: [
          'Shot 1 (0.0–2.0s): Fine mist settling gently from 20cm away onto hair/wrist leaving an airy sheen.',
          'Shot 2 (2.0–4.0s): Hard cut to slipping @Image1 smoothly into a small handbag pocket.',
          'Shot 3 (4.0–6.0s): Close-up rotating @Image1 in hand catching natural sunlight.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): One crisp backlit spritz from @Image1.',
          'Shot 2 (2.0–4.0s): Macro focus on @Image1 front typography.',
          'Shot 3 (4.0–6.0s): Steady hero frame from KF3_hero_cta with clean lower-left cart zone.',
        ],
        foley1: 'Crisp airy atomizer spritz, subtle morning room ambience.',
        foley2: 'Soft handbag fabric rustle, gentle bottle handling.',
        foley3: 'Light clean mist spritz, warm room tone.',
      },
      food_cooking: {
        lens: 'Vertical 9:16 35mm f/2.0 warm appetizing kitchen daylight + 65mm macro for sizzling crust and juicy cross-section',
        kf1: 'The exact food package from @Image1 opened on a clean wooden Japanese kitchen counter beside pieces arranged neatly on a hot skillet',
        kf2: 'Appetizing macro shot matching @Image2 of freshly cooked golden-brown food on a ceramic plate split open with wooden chopsticks, white steam rising',
        kf3: 'Hero two-shot of the package from @Image1 beside the steaming plated dish on a sunlit dining table',
        c1: [
          'Shot 1 (0.0–1.8s): Appetizing macro cold-open of wooden chopsticks lifting a freshly cooked golden piece with fragrant steam rising.',
          'Shot 2 (1.8–3.8s): Hard cut to opening @Image1 and placing pieces directly onto a skillet with zero prep.',
          'Shot 3 (3.8–6.0s): Close-up of sizzling pan as the lid lifts in a burst of white steam.',
        ],
        c2: [
          'Shot 1 (0.0–2.2s): Macro close-up from KF2_proof_peak as chopsticks press and split the crispy golden crust, revealing juicy filling inside.',
          'Shot 2 (2.2–4.2s): Hard cut lifting a juicy half toward camera, steam catching natural window light.',
          'Shot 3 (4.2–6.0s): Generous plated serving on a tidy Japanese dining table.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): Neat resealable storage view of @Image1 in a clean home kitchen.',
          'Shot 2 (2.0–4.0s): Hard cut to sharp front package view of @Image1.',
          'Shot 3 (4.0–6.0s): Steady hero frame from KF3_hero_cta of @Image1 + steaming dish, subtle gesture to bottom-left cart.',
        ],
        foley1: 'Lively pan sizzle, lid lift steam whoosh, natural kitchen acoustics.',
        foley2: 'Crisp crunch as chopsticks split the golden crust, light ceramic clink.',
        foley3: 'Clean pouch rustle, warm dining room tone.',
      },
      power_bank_gadget: {
        lens: 'Vertical 9:16 28mm f/2.0 modern lifestyle desk/cafe daylight + sharp macro on connector and lit LED indicator',
        kf1: 'The exact compact gadget/charger from @Image1 held next to a smartphone in one palm on a sunlit cafe table, emphasizing pocketable scale',
        kf2: 'Close-up of @Image1 plugged directly into the smartphone port with the charging indicator/LED clearly lit matching @Image2',
        kf3: 'Hero shot of @Image1 and its package held cleanly in hand with sharp details and open lower-left cart zone',
        c1: [
          'Shot 1 (0.0–1.8s): POV close-up of smartphone low-battery moment on a cafe table, hand immediately bringing in compact @Image1.',
          'Shot 2 (1.8–3.8s): Hard cut to macro snapping @Image1 directly into the phone port with one hand—zero tangled cables.',
          'Shot 3 (3.8–6.0s): Tight close-up of the LED/screen charging indicator lighting up instantly.',
        ],
        c2: [
          'Shot 1 (0.0–2.1s): From KF2_proof_peak, scrolling the phone comfortably one-handed while @Image1 stays seamlessly attached.',
          'Shot 2 (2.1–4.1s): Hard cut slipping @Image1 effortlessly into a tiny mini-pouch pocket next to earbuds for scale.',
          'Shot 3 (4.1–6.0s): Smooth hand turn showing matte finish and build quality of @Image1.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): Built-in stand/port detail of @Image1 on a sunlit desk.',
          'Shot 2 (2.0–4.0s): Macro focus on @Image1 brand mark and silhouette.',
          'Shot 3 (4.0–6.0s): Steady hero frame from KF3_hero_cta pointing subtly toward bottom-left cart.',
        ],
        foley1: 'Satisfying connector snap click, subtle charge confirmation chime.',
        foley2: 'Light pocket slide rustle, crisp tactile click.',
        foley3: 'Clean desk tap, quiet cafe/room tone.',
      },
      fabric_cleaner_lint: {
        lens: 'Vertical 9:16 50mm f/2.2 raking side window light across knit fabric weave so pilling removal is unmistakable',
        kf1: 'Raking side-light macro shot of a knitted sweater sleeve with visible pilling while a hand places @Image1 at the edge',
        kf2: 'Same-sweater split comparison macro where the right half passed by @Image1 is smooth and restored beside the untreated fuzzy left half',
        kf3: 'Hero shot of @Image1 held cleanly in hand beside the refreshed knit sweater in a bright tidy room',
        c1: [
          'Shot 1 (0.0–1.8s): Raking-light macro close-up of fuzz and pilling on a knit cuff.',
          'Shot 2 (1.8–4.0s): Hard cut placing @Image1 onto the knit surface and gliding smoothly across in one stroke.',
          'Shot 3 (4.0–6.0s): Close-up revealing the clean, smooth knit weave trail directly behind @Image1.',
        ],
        c2: [
          'Shot 1 (0.0–2.2s): From KF2_proof_peak, slow macro pan across untreated pilling vs restored smooth knit under identical light.',
          'Shot 2 (2.2–4.2s): Hard cut popping open the lint chamber of @Image1 showing the collected fuzz ball.',
          'Shot 3 (4.2–6.0s): Hand brushing softly over the restored sweater showing undamaged texture.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): Ergonomic grip view of @Image1 switching off cleanly.',
          'Shot 2 (2.0–4.0s): Sharp front view of @Image1 mesh head and body.',
          'Shot 3 (4.0–6.0s): Steady hero frame from KF3_hero_cta with open lower-left cart zone.',
        ],
        foley1: 'Gentle steady trimmer hum gliding over wool, soft fabric brush.',
        foley2: 'Crisp chamber open click, light hand pat on knitwear.',
        foley3: 'Clean switch click, quiet room tone.',
      },
      bag_storage: {
        lens: 'Vertical 9:16 28mm f/2.2 natural daylight showing true bag proportions, compartments, and clean silhouette',
        kf1: 'The exact bag/pouch from @Image1 unzipped wide open on a sunlit wooden table beside everyday essentials ready to pack',
        kf2: 'Overhead close-up of bottle, wallet, phone, and pouch neatly organized upright inside @Image1 compartments without bulging',
        kf3: 'Hero shot of @Image1 zipped shut with sleek silhouette held effortlessly in hand',
        c1: [
          'Shot 1 (0.0–1.8s): Close-up of scattered daily items on a table, then @Image1 unzips wide open in one smooth pull.',
          'Shot 2 (1.8–4.0s): Hard cut briskly slotting bottle, wallet, cosmetic pouch, and phone into dedicated pockets of @Image1.',
          'Shot 3 (4.0–6.0s): Overhead view showing everything upright and visible at a glance.',
        ],
        c2: [
          'Shot 1 (0.0–2.1s): From KF2_proof_peak, zipping @Image1 closed smoothly—outer silhouette stays slim and structured.',
          'Shot 2 (2.1–4.1s): Hard cut pulling a smartphone smoothly out of the quick-access outer pocket with one hand.',
          'Shot 3 (4.1–6.0s): Lifting @Image1 onto wrist/shoulder showing lightweight balance.',
        ],
        c3: [
          'Shot 1 (0.0–2.0s): Macro detail of zipper hardware, stitching, and fabric finish on @Image1.',
          'Shot 2 (2.0–4.0s): Clean front profile of @Image1 on a sunlit counter.',
          'Shot 3 (4.0–6.0s): Steady hero frame from KF3_hero_cta with uncluttered bottom-left cart space.',
        ],
        foley1: 'Smooth zipper pull, neat soft thud of items slotting into compartments.',
        foley2: 'Crisp closing zip, light fabric pick-up sound.',
        foley3: 'Subtle hardware clink, natural room tone.',
      },
    };

    const PHARMA_RE = /治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|ニキビが治|毛穴が消|絶対|必ず|誰でも|一晩で|(効果|実感|満足|解決|改善)\s*(100%|１００％)|(100%|１００％)\s*(治|消|効|解決|改善|落ち)/;
    const DISCLAIMER_RE = /個人の感想です|個人差があります/;
    const OFFER_RE = /セール|半額|[0-9０-９]+[%％]\s*(オフ|off|OFF)|バグ価格|激安|爆安|値下げ|期間限定|今日だけ|今だけ|通常価格に戻/;

    function matchDb(product, genre, offer) {
      const prof = DATA.proofProfiles[genre] || DATA.proofProfiles.skincare_serum;
      const compat = new Set(prof.compatible_db_roles || []);
      const pLow = (product || '').trim().toLowerCase();
      const scored = [];
      for (const row of DATA.db) {
        const matchedRoles = row.roles.filter((r) => compat.has(r));
        const sameProd = pLow.length > 1 && row.tags.some((t) => t.toLowerCase().includes(pLow) || pLow.includes(t.toLowerCase()));
        if (!matchedRoles.length && !sameProd) continue;
        const hasSaleDep = row.deps.some((d) => d === 'sale' || d === 'discount' || d === 'coupon');
        const cleanBonus = (offer === 'verified_sale' || !hasSaleDep) ? 1.0 : 0.5;
        const score = 35 * Math.min(1, matchedRoles.length / 3) + 30 * (sameProd ? 1 : 0) + 20 * (row.tabletop ? 1 : 0.6) + 10 * cleanBonus + 5 * Math.min(1, Math.log10(Math.max(1, row.vpd)) / 5.5);
        scored.push({ ...row, sameProd, score, matchedRoles: matchedRoles.length ? matchedRoles : row.roles });
      }
      scored.sort((a, b) => b.score - a.score || b.vpd - a.vpd);
      return scored.slice(0, 3);
    }

    function buildDialogues(angleId, product, brand, pain, surprise, benefit, spec, offer, offerText) {
      const fullName = (brand && !product.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + product) : product;
      const p = (pain || '').replace(/[。、\\s]+$/g, '') || '使う前のちょっとしたストレス';
      const s = (surprise || '').replace(/[。、\\s]+$/g, '') || '手に取った瞬間の質感と動きのギャップ';
      const b = (benefit || '').replace(/[。、\\s]+$/g, '') || '毎日気持ちよく使い続けられること';
      const sp = (spec || '').replace(/[。、\\s]+$/g, '') || '細部まで使いやすい設計';

      if (angleId === 'morning_pain') {
        return [
          p + 'って地味にストレスじゃない？これに変えてから一気にラクになった。',
          '見て、' + s + '。しかも' + b + '。',
          sp + 'なのも嬉しい。' + fullName + '、左下のカートから見てみて。',
        ];
      }
      if (angleId === 'skeptic_flip') {
        return [
          '買う前は' + p + 'かもって迷ってたんだけど、試して印象がひっくり返った。',
          s + 'し、' + b + 'の。',
          sp + 'で毎日使いやすい。' + fullName + '、左下のカートから見てみて。',
        ];
      }
      if (angleId === 'stop_regret') {
        return [
          '一度やめて別のに浮気したけど、やっぱり' + p + 'のが嫌でこれに戻った。',
          '戻った理由は、' + s + 'ところ。' + b + '。',
          sp + 'で使い勝手も抜かりなし。' + fullName + 'は左下のカートから。',
        ];
      }
      if (angleId === 'time_saving_hack') {
        return [
          '忙しい時に' + p + 'の、もう終わりにしない？これ1つで毎日が本当にラクになる。',
          '実際、' + s + '。だから' + b + '。',
          sp + 'なのも心強い。' + fullName + '、左下のカートから見てみて。',
        ];
      }
      if (angleId === 'sale_urgency' && offer === 'verified_sale' && offerText.trim()) {
        const ot = offerText.trim();
        return [
          fullName + '狙ってた人、今' + ot + 'になってる。' + p + '人にこそ試してほしい。',
          s + 'し、' + b + 'から毎日手放せない。',
          sp + 'なのも人気の理由。' + ot + 'のうちに左下のカートから見てみて。',
        ];
      }
      return [
        p + 'で悩んでる人、ちょっとこれ見て。最初の見た目と全然違うの。',
        s + 'し、' + b + '。',
        sp + 'なのも心強い。' + fullName + '、左下のカートからチェックしてみて。',
      ];
    }

    function escHtml(s) {
      return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }

    function compileStudio() {
      const product = document.getElementById('fProduct').value.trim() || '商品名';
      const brand = document.getElementById('fBrand').value.trim();
      const genre = document.getElementById('fGenre').value;
      let angleId = document.getElementById('fAngle').value;
      const mode = document.getElementById('fMode').value;
      const persona = document.getElementById('fPersona').value;
      const offer = document.getElementById('fOffer').value;
      const offerText = document.getElementById('fOfferText').value.trim();
      const pain = document.getElementById('fPain').value.trim();
      const surprise = document.getElementById('fSurprise').value.trim();
      const benefit = document.getElementById('fBenefit').value.trim();
      const spec = document.getElementById('fSpec').value.trim();

      const warnings = [];
      if (angleId === 'sale_urgency' && offer !== 'verified_sale') {
        warnings.push('セール未確認（通常期）のため、訴求アングルを「見た目ギャップ逆転型」へ自動切替しました。');
        angleId = 'gap_surprise';
      }

      const dialogues = buildDialogues(angleId, product, brand, pain, surprise, benefit, spec, offer, offerText);
      const joinedCopy = [pain, surprise, benefit, spec, ...dialogues].join(' ');
      const errors = [];
      const mPh = joinedCopy.match(PHARMA_RE);
      if (mPh) errors.push('薬機法・景表法NG語「' + mPh[0] + '」が含まれています。治療・断定を避け、使用感や見た目の変化に言い換えてください。');
      if (DISCLAIMER_RE.test(joinedCopy)) errors.push('「※個人の感想です」等の逃げ注記が含まれています。広告臭が出て離脱されるため削除してください。');
      if (offer === 'none') {
        const mOf = [pain, surprise, benefit, spec].join(' ').match(OFFER_RE);
        if (mOf) errors.push('通常期設定ですが「' + mOf[0] + '」が含まれています。公式セール確認時のみセール設定に切り替えてください。');
      }

      const guardBanner = document.getElementById('guardBanner');
      const guardTag = document.getElementById('guardTag');
      const guardMsg = document.getElementById('guardMsg');
      if (errors.length) {
        guardBanner.classList.add('is-error');
        guardTag.textContent = 'NG検出';
        guardMsg.textContent = errors.join(' / ');
      } else {
        guardBanner.classList.remove('is-error');
        guardTag.textContent = 'READY';
        guardMsg.textContent = warnings.length
          ? warnings.join(' ')
          : '薬機法・景表法・注記排除チェック通過。@Image1（商品写真）と一緒にMuseへそのまま貼り付け可能です。';
      }

      const angle = ANGLES[angleId] || ANGLES.gap_surprise;
      const vis = GENRE_PHYSICS[genre] || GENRE_PHYSICS.skincare_serum;
      const personaNote = persona === 'faceless_hand'
        ? 'Face-less Japanese creator tabletop/POV aesthetic: only clean natural hands and wrists enter the frame, never showing a face.'
        : 'Authentic 20s-30s Japanese creator UGC mirror/room shots paired with crisp hand close-ups, natural skin texture without heavy filters.';
      const brandTypo = brand
        ? 'Exact brand typography "' + brand + ' ' + product + '" preserved from @Image1.'
        : 'Exact package shape, color, and label of "' + product + '" preserved from @Image1.';

      const keyframes = [
        {
          id: 'KF1_hook_anchor',
          title: 'KF1（0秒フック＆開封・取り出し｜9:16・2K）',
          prompt: 'Vertical 9:16 editorial UGC still photograph. ' + vis.kf1 + '. ' + brandTypo + ' ' + angle.lighting + '. ' + personaNote + ' Real optical depth of field, authentic surface micro-texture, natural contact shadows. No floating text overlays, no watermarks.',
        },
        {
          id: 'KF2_proof_peak',
          title: 'KF2（物理変化・質感ピーク接写｜9:16・2K）',
          prompt: 'Vertical 9:16 macro commercial-UGC still photograph. ' + vis.kf2 + '. ' + angle.lighting + '. ' + personaNote + ' Crisp physical material detail, realistic specular reflection, true-to-life colors. No burned-in text, no watermarks.',
        },
        {
          id: 'KF3_hero_cta',
          title: 'KF3（商品ヒーロー＆左下カート余白｜9:16・2K）',
          prompt: 'Vertical 9:16 hero product still photograph. ' + vis.kf3 + '. ' + brandTypo + ' ' + angle.lighting + '. ' + personaNote + ' Sharp legible label geometry locked to @Image1, clean uncluttered lower-left quadrant reserved for TikTok Shop cart card. No text overlays.',
        },
      ];

      const voiceNote = 'Conversational, brisk 1.25x-tempo Japanese creator voiceover (anchored to @Audio1 if provided), zero dead pauses:';
      let clips = [];
      if (mode === 'fast_1clip') {
        clips = [{
          id: 'CLIP_ALL_16S',
          title: '16秒一発マルチショット（5カット内蔵・9:16・720p・音声同期）',
          duration: 16,
          firstFrame: 'KF1_hook_anchor',
          spoken: dialogues.join(' '),
          prompt:
            '[Identity & Asset Lock]: Start from KF1_hook_anchor and strictly preserve the exact product package, color, and label of ' + product + ' from @Image1 (and texture details from @Image2). ' + personaNote + ' Camera: ' + vis.lens + '. Lighting: ' + angle.lighting + '.\\n\\n' +
            '[Multi-Shot Breakdown (16s, 9:16, 5 brisk cuts)]:\\n' +
            '- ' + vis.c1[0] + '\\n' +
            '- ' + vis.c1[1].replace(/1\\.8–[0-9.]+s/, '2.0–4.6s') + '\\n' +
            '- ' + vis.c2[0].replace(/0\\.0–[0-9.]+s/, '4.6–8.2s') + '\\n' +
            '- ' + vis.c2[1].replace(/2\\.[12]–[0-9.]+s/, '8.2–11.8s') + '\\n' +
            '- ' + vis.c3[2].replace(/4\\.0–6\\.0s/, '11.8–16.0s') + '\\n\\n' +
            '[Dialogue & Audio]: ' + voiceNote + ' "' + dialogues.join(' ') + '"\\n' +
            'Audio: ' + vis.foley1 + ' ' + vis.foley2 + ' Clean close-mic Japanese speech synchronized to the cuts, zero dead air. No burned-in subtitles, no floating text overlays, no watermarks.',
        }];
      } else {
        const specs = [
          ['CLIP1_HOOK_6S', 'Scene 1（0〜6秒）：違和感フック＆導入実演（3カット内蔵）', 'KF1_hook_anchor', vis.c1, vis.foley1, dialogues[0]],
          ['CLIP2_PROOF_6S', 'Scene 2（6〜12秒）：決定的な物理変化＆快適さ実証（3カット内蔵）', 'KF2_proof_peak', vis.c2, vis.foley2, dialogues[1]],
          ['CLIP3_CTA_6S', 'Scene 3（12〜18秒）：商品特徴＆左下カート誘導（3カット内蔵）', 'KF3_hero_cta', vis.c3, vis.foley3, dialogues[2]],
        ];
        clips = specs.map(([id, title, kf, shots, foley, dlg]) => ({
          id,
          title,
          duration: 6,
          firstFrame: kf,
          spoken: dlg,
          prompt:
            '[Identity & Asset Lock]: Start from ' + kf + ' and strictly preserve the exact product package, proportions, and label from @Image1. ' + personaNote + ' Camera: ' + vis.lens + '. Lighting: ' + angle.lighting + '.\\n\\n' +
            '[Multi-Shot Breakdown (6s, 9:16, 3 brisk cuts)]:\\n' + shots.map((s) => '- ' + s).join('\\n') + '\\n\\n' +
            '[Dialogue & Audio]: ' + voiceNote + ' "' + dlg + '"\\n' +
            'Audio: ' + foley + ' Clean close-mic Japanese speech synchronized to the cuts, zero dead air. No burned-in subtitles, no floating text overlays, no watermarks.',
        }));
      }

      const dbMatches = matchDb(product, genre, offer);
      const profObj = DATA.proofProfiles[genre] || DATA.proofProfiles.skincare_serum;
      const dbListEl = document.getElementById('dbMatchList');
      const dbHeaderEl = document.getElementById('dbMatchHeader');
      if (dbMatches.length && (genre === 'skincare_serum' || genre === 'cosmetics_color' || genre === 'spray_mist_fragrance')) {
        dbHeaderEl.textContent = '実視聴252本DBから自動転用した勝ち実演構造（' + profObj.label + '）';
        dbListEl.innerHTML = dbMatches.map((m) =>
          '<div class="db-ref-item">' +
          '<span class="mono-tag">No.' + m.no + (m.sameProd ? ' · 同一商材' : '') + '</span>' +
          '<strong>@' + escHtml(m.handle) + '</strong>' +
          '<span>' + m.views.toLocaleString() + '再生（' + m.vpd.toLocaleString() + '/日）</span>' +
          '<span style="color:var(--color-muted);">構造: ' + escHtml(m.matchedRoles.join(' → ')) + '</span>' +
          '</div>'
        ).join('');
      } else {
        dbHeaderEl.textContent = 'DB外ジャンル自動変換モード（物理実証プロファイル × 全ジャンル汎用24型）';
        dbListEl.innerHTML =
          '<div class="db-ref-item">' +
          '<span class="mono-tag">' + escHtml(angle.pattern) + '</span>' +
          '<strong>' + escHtml(profObj.label) + '</strong>' +
          '<span style="color:var(--color-muted);">必須実証: ' + escHtml((profObj.proves || []).join(' → ')) + '</span>' +
          '</div>';
      }

      const totalSec = mode === 'fast_1clip' ? 16 : 18;
      const totalCuts = mode === 'fast_1clip' ? 5 : 9;
      const cleanChars = dialogues.join('').replace(/[\\s、。！？!?「」]+/g, '').length;
      document.getElementById('mShots').textContent = totalSec + 's / ' + totalCuts + ' cuts';
      document.getElementById('mDensity').textContent = cleanChars + '字 · ' + (cleanChars / totalSec).toFixed(1) + '字/s';

      const refLabel = dbMatches.length
        ? dbMatches.map((m) => 'No.' + m.no + ' @' + m.handle).join('、')
        : (angle.pattern + ' × ' + profObj.label);
      const cleanProdTag = product.replace(/\\s+/g, '');
      const cleanBrandTag = brand.replace(/\\s+/g, '');
      const captionLine = '#PR #' + cleanProdTag + (cleanBrandTag ? ' #' + cleanBrandTag : '');

      const BT = String.fromCharCode(96);
      const FENCE = BT + BT + BT;
      const masterPrompt =
        'あなたはTikTok Shop特化の『Muse 2 クリエイティブディレクター』です。\\n' +
        '添付した商品実写画像を ' + BT + '@Image1' + BT + '（2枚目があれば ' + BT + '@Image2' + BT + '、声サンプルがあれば ' + BT + '@Audio1' + BT + '）としてロックし、' +
        '以下の確定設計（参照構造: ' + refLabel + ' / 切り口: ' + angle.label + '）に従って、' +
        '**① Muse Image 2（9:16・2K）でキーフレーム3枚を生成 → ② 続けて Muse Video 2（9:16・720p・音声同期）で各クリップを生成** してください。\\n\\n' +
        '【厳守ルール】\\n' +
        '- 商品のボトル・パッケージ形状・ロゴは必ず ' + BT + '@Image1' + BT + ' を厳密維持し、架空容器に変形させないこと\\n' +
        '- 動画ピクセル内に日本語字幕を焼き込まないこと（文字崩れ・二重字幕防止のため ' + BT + 'No burned-in subtitles' + BT + ' を厳守）\\n' +
        '- ' + BT + '※個人の感想です' + BT + ' や薬機法NG語、未確認セール表現を一切追加しないこと\\n\\n' +
        '---\\n### STEP 1: Muse Image 2 キーフレーム生成（9:16 / 2K）\\n\\n' +
        keyframes.map((k) => '#### ' + k.id + '\\n' + FENCE + 'text\\n' + k.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 2: Muse Video 2 マルチショット動画生成（9:16 / 720p / 日本語音声＆Foley同期）\\n\\n' +
        clips.map((c) => '#### ' + c.title + '（duration: ' + c.duration + 's / first_frame: ' + c.firstFrame + '）\\n' + FENCE + 'text\\n' + c.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 3: TikTok投稿用セリフ控え＆キャプション\\n' +
        dialogues.map((d, idx) => '- Clip ' + (idx + 1) + ': 「' + d + '」').join('\\n') +
        '\\n- 推奨キャプション先頭: ' + BT + captionLine + BT;

      document.getElementById('preMaster').textContent = masterPrompt;

      document.getElementById('image2Cards').innerHTML = keyframes.map((k, i) =>
        '<div class="prompt-block">' +
        '<div class="prompt-head"><span class="prompt-label">' + escHtml(k.title) + '</span>' +
        '<button type="button" class="btn btn-compact" data-raw-copy="' + escHtml(k.prompt) + '">プロンプトをコピー</button></div>' +
        '<pre class="prompt-pre">' + escHtml(k.prompt) + '</pre></div>'
      ).join('');

      document.getElementById('video2Cards').innerHTML = clips.map((c) =>
        '<div class="prompt-block">' +
        '<div class="prompt-head"><span class="prompt-label">' + escHtml(c.title) + '</span>' +
        '<button type="button" class="btn btn-compact" data-raw-copy="' + escHtml(c.prompt) + '">プロンプトをコピー</button></div>' +
        '<pre class="prompt-pre">' + escHtml(c.prompt) + '</pre></div>'
      ).join('');

      document.getElementById('preTiktok').textContent =
        '# TikTok投稿用テキスト（動画内字幕焼き込みOFF・二重字幕ゼロ）\\n\\n' +
        dialogues.map((d, idx) => '【Scene ' + (idx + 1) + '】\\n' + d).join('\\n\\n') +
        '\\n\\n---\\n推奨キャプション先頭:\\n' + captionLine;

      const apiJson = {
        schema: 'muse2.api_bundle.v6',
        product,
        brand,
        angle: angle.id,
        muse_image_2_requests: keyframes.map((k) => ({
          id: k.id,
          model: 'muse-image-2',
          aspect_ratio: '9:16',
          resolution: '2k',
          reference_images: ['@Image1'],
          prompt: k.prompt,
        })),
        muse_video_2_requests: clips.map((c) => ({
          id: c.id,
          model: 'muse-video-2',
          duration: c.duration,
          aspect_ratio: '9:16',
          resolution: '720p',
          guidance_file_first_frame: c.firstFrame,
          reference_image_urls: ['@Image1'],
          prompt: c.prompt,
        })),
      };
      document.getElementById('preApiJson').textContent = JSON.stringify(apiJson, null, 2);

      // Re-bind dynamic copy buttons
      document.querySelectorAll('[data-raw-copy]').forEach((b) => {
        b.onclick = () => copyText(b.getAttribute('data-raw-copy'), 'プロンプトをコピーしました');
      });
    }

    // Bind form inputs
    ['fProduct', 'fBrand', 'fGenre', 'fAngle', 'fMode', 'fPersona', 'fOffer', 'fOfferText', 'fPain', 'fSurprise', 'fBenefit', 'fSpec'].forEach((id) => {
      const el = document.getElementById(id);
      el.addEventListener('input', compileStudio);
      el.addEventListener('change', compileStudio);
    });

    // Bind preset chips
    document.querySelectorAll('.preset-chip').forEach((chip) => {
      chip.addEventListener('click', () => {
        const p = PRESETS[chip.dataset.preset];
        if (!p) return;
        document.querySelectorAll('.preset-chip').forEach((c) => c.classList.toggle('active', c === chip));
        document.getElementById('fProduct').value = p.product;
        document.getElementById('fBrand').value = p.brand;
        document.getElementById('fGenre').value = p.genre;
        document.getElementById('fAngle').value = p.angle;
        document.getElementById('fPain').value = p.pain;
        document.getElementById('fSurprise').value = p.surprise;
        document.getElementById('fBenefit').value = p.benefit;
        document.getElementById('fSpec').value = p.spec;
        compileStudio();
      });
    });

    // Static Copy Targets & Top Buttons
    document.querySelectorAll('[data-copy-target]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const target = document.getElementById(btn.getAttribute('data-copy-target'));
        if (target) copyText(target.textContent, 'コピーしました');
      });
    });
    document.getElementById('copyMasterTopBtn').onclick = () => copyText(document.getElementById('preMaster').textContent, 'Muse一括実行文をコピーしました');
    document.getElementById('copyActiveMasterBtn').onclick = () => copyText(document.getElementById('preMaster').textContent, 'Muse一括実行文をコピーしました');
    document.getElementById('rawLlmsBtn').href = PUBLIC_BASE + '/llms.txt';

    // Populate Muse Spaces & Quick Chat Prompts
    document.getElementById('preSpaceInstall').textContent =
      PUBLIC_BASE + '/muse/SPACE_APP.md と ' + PUBLIC_BASE + '/llms.txt を読み、私のMuse内にピン留めできる専用ミニアプリ（Space）『TikTok Shop Muse 2 Studio』を作成してください。商材画像（@Image1/@Image2）のロック、252本勝ち動画DBと6つの訴求アングルからの自動企画（同一商材の連続重複防止）、Muse Image 2（9:16・2K）キーフレーム3枚生成、Muse Video 2（9:16・720p・6秒×3本＝計9カット・日本語音声＆Foley同期・字幕焼き込みなし）のプロンプトコンパイル＆直接生成、48h GMV/ROI記録タブを備えたワークベンチUIにしてください。';

    document.getElementById('preQuickChat').textContent =
      PUBLIC_BASE + '/llms.txt を読み、添付した商品写真を @Image1 としてロックして TikTok Shop 動画を生成してください。商材：【商品名またはURL】／まずは252本勝ちDBと6アングルから切り口を決めて、Muse Image 2（9:16・2K）キーフレーム3枚 → Muse Video 2（9:16・6秒×3本＝計9カット・日本語音声＆効果音同期・字幕焼き込みなし）まで一貫実行してください。';

    // Minimal Markdown Renderer for Docs View
    function inlineMd(s) {
      let out = escHtml(s);
      out = out.replace(/\`([^\`]+)\`/g, '<code>$1</code>');
      out = out.replace(/\\*\\*([^*]+)\\*\\*/g, '<strong>$1</strong>');
      out = out.replace(/\\[([^\\]]+)\\]\\((https?:\\/\\/[^)]+)\\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
      return out;
    }
    function renderMd(md) {
      const lines = md.replace(/\\r\\n/g, '\\n').split('\\n');
      let out = '';
      let i = 0;
      while (i < lines.length) {
        const ln = lines[i];
        if (ln.startsWith('\`\`\`')) {
          const buf = []; i++;
          while (i < lines.length && !lines[i].startsWith('\`\`\`')) { buf.push(lines[i]); i++; }
          i++;
          out += '<pre><code>' + escHtml(buf.join('\\n')) + '</code></pre>';
          continue;
        }
        if (/^---+$/.test(ln.trim())) { out += '<hr style="border:0;border-top:1px solid var(--color-rule);margin:18px 0;" />'; i++; continue; }
        if (/^### /.test(ln)) { out += '<h3>' + inlineMd(ln.slice(4)) + '</h3>'; i++; continue; }
        if (/^## /.test(ln)) { out += '<h2>' + inlineMd(ln.slice(3)) + '</h2>'; i++; continue; }
        if (/^# /.test(ln)) { out += '<h1>' + inlineMd(ln.slice(2)) + '</h1>'; i++; continue; }
        if (ln.trim().startsWith('|') && i + 1 < lines.length && /^\\|[-:| ]+\\|$/.test(lines[i + 1].trim())) {
          const splitRow = (r) => r.trim().replace(/^\\||\\|$/g, '').split('|').map((c) => c.trim());
          const ths = splitRow(ln); i += 2;
          const trs = [];
          while (i < lines.length && lines[i].trim().startsWith('|')) { trs.push(splitRow(lines[i])); i++; }
          out += '<table><thead><tr>' + ths.map((h) => '<th>' + inlineMd(h) + '</th>').join('') + '</tr></thead><tbody>' +
            trs.map((r) => '<tr>' + r.map((c) => '<td>' + inlineMd(c) + '</td>').join('') + '</tr>').join('') + '</tbody></table>';
          continue;
        }
        if (/^[-*] /.test(ln)) {
          out += '<ul>';
          while (i < lines.length && /^[-*] /.test(lines[i])) { out += '<li>' + inlineMd(lines[i].replace(/^[-*] /, '')) + '</li>'; i++; }
          out += '</ul>';
          continue;
        }
        if (/^\\d+\\. /.test(ln)) {
          out += '<ol>';
          while (i < lines.length && /^\\d+\\. /.test(lines[i])) { out += '<li>' + inlineMd(lines[i].replace(/^\\d+\\. /, '')) + '</li>'; i++; }
          out += '</ol>';
          continue;
        }
        if (!ln.trim()) { i++; continue; }
        out += '<p>' + inlineMd(ln) + '</p>';
        i++;
      }
      return out;
    }

    const sidebar = document.getElementById('docSidebar');
    const groups = [...new Set(DATA.docs.map((d) => d.group))];
    sidebar.innerHTML = groups.map((g) =>
      '<div class="doc-nav-group">' + escHtml(g) + '</div>' +
      DATA.docs.filter((d) => d.group === g).map((d) =>
        '<button type="button" class="doc-nav-btn" data-doc="' + d.id + '">' +
        '<span>' + escHtml(d.title) + '</span><span class="mono-tag">' + escHtml(d.badge) + '</span></button>'
      ).join('')
    ).join('');

    function selectDoc(id) {
      const doc = DATA.docs.find((d) => d.id === id) || DATA.docs[0];
      document.querySelectorAll('.doc-nav-btn').forEach((b) => b.classList.toggle('active', b.dataset.doc === doc.id));
      document.getElementById('docPathLabel').textContent = doc.path;
      document.getElementById('docRender').innerHTML = renderMd(doc.raw);
      document.getElementById('openDocRawLink').href = PUBLIC_BASE + '/' + doc.path;
      document.getElementById('copyDocRawBtn').onclick = () => copyText(doc.raw, 'Markdownをコピーしました');
    }
    document.querySelectorAll('.doc-nav-btn').forEach((b) => b.addEventListener('click', () => selectDoc(b.dataset.doc)));

    // Initial render
    compileStudio();
    selectDoc('llms');
  </script>
</body>
</html>`;

fs.writeFileSync(path.join(DIST_DIR, 'index.html'), html, 'utf8');

const sizeKb = (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1);
const llmsKb = (Buffer.byteLength(expandedLlms, 'utf8') / 1024).toFixed(1);
console.log(`Built dist/ successfully (BASE_URL=${BASE_URL})`);
console.log(`- index.html (Muse 2 Studio App): ${sizeKb} KB`);
console.log(`- llms.txt: ${llmsKb} KB`);
console.log(`- DB videos embedded: ${compactDb.length}, Docs embedded: ${DOCS.length}`);
