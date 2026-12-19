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
  { id: 'llms', group: 'Muse 2 起動入口', title: 'llms.txt（自己進化型 Muse 2 マスター起動書 v6.1）', path: 'llms.txt', badge: 'v6.1入口', raw: expandedLlms },
  { id: 'prompt-brain', group: 'Muse 2 起動入口', title: 'muse2_prompt_brain.v1.json（実測8原則＆12症状修正辞書）', path: 'data/muse2_prompt_brain.v1.json', badge: '実測知見', raw: '```json\n' + readContent('data/muse2_prompt_brain.v1.json') + '\n```' },
  { id: 'case-golden-plan', group: 'Muse 2 起動入口', title: 'Bad vs Good 対照ペア＆学習進化プロンプト実例集', path: 'cases/golden-plan-example.md', badge: '対照実例', raw: readContent('cases/golden-plan-example.md') },
  { id: 'muse-space', group: 'Muse 2 起動入口', title: 'muse/SPACE_APP.md（学習メモリー内蔵 Spaces 設計書）', path: 'muse/SPACE_APP.md', badge: 'Spaces', raw: readContent('muse/SPACE_APP.md') },
  { id: 'muse-skill', group: 'Muse 2 起動入口', title: 'muse/SKILL.md（自己検品＆リテイク規約つきスキル）', path: 'muse/SKILL.md', badge: 'SKILL', raw: readContent('muse/SKILL.md') },
  { id: 'script-muse-studio', group: '学習エンジン & DB', title: 'muse_studio.py（compile / learn / status 自己進化エンジン）', path: 'scripts/muse_studio.py', badge: 'v6.1本丸', raw: '```python\n' + readContent('scripts/muse_studio.py') + '\n```' },
  { id: 'core-00', group: '学習エンジン & DB', title: '00 共通マーケ原理・攻めの薬機法・48h/GMV 3段階PDCA', path: 'core/00-os-principles.md', badge: '原理', raw: readContent('core/00-os-principles.md') },
  { id: 'winning-db-guide', group: '学習エンジン & DB', title: '実視聴252本 勝ち動画DB & 構造インデックス解説', path: 'index/winning-db-guide.md', badge: '252本DB', raw: readContent('index/winning-db-guide.md') },
  { id: 'case-assets', group: '学習エンジン & DB', title: '共有商品素材置き場（Google Drive：TTSオートフロー）', path: 'cases/assets-index.md', badge: 'Drive', raw: readContent('cases/assets-index.md') },
  { id: 'skill-07', group: 'PDCA・補助スクリプト', title: '投稿後 48h / GMV ROI 振り返りプロトコル', path: 'skills/07-post-pdca.md', badge: '運用', raw: readContent('skills/07-post-pdca.md') },
];

const rawVideosDb = JSON.parse(readContent('data/winning_videos_100.json')).videos;
const rawStructIdx = JSON.parse(readContent('data/structure_index.v1.json')).rows;
const proofProfiles = JSON.parse(readContent('data/proof_profiles.v1.json')).profiles;
const promptBrain = JSON.parse(readContent('data/muse2_prompt_brain.v1.json'));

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
  };
});

const payload = {
  baseUrl: BASE_URL,
  builtAt: new Date().toISOString().slice(0, 10),
  docs: DOCS,
  db: compactDb,
  proofProfiles,
  brain: promptBrain,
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

const html = `<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Muse 2 Self-Learning Prompt Studio — OS v6.1</title>
  <meta name="description" content="実測プロンプト工学8原則と制作ごとの学習メモリーで毎回プロンプトが進化する Meta Muse（Muse Image 2 × Muse Video 2）専用スタジオ" />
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

    .top-shell {
      max-width: 1380px;
      margin: 0 auto;
      padding: 16px 20px 8px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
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
      padding: 0 13px;
      font-size: 12.5px;
      border-radius: var(--radius-sm);
    }

    .container {
      max-width: 1380px;
      margin: 0 auto;
      padding: 12px 20px 56px;
    }

    .studio-intro {
      display: grid;
      grid-template-columns: 1.25fr 1fr;
      gap: 28px;
      align-items: end;
      padding: 12px 0 22px;
      border-bottom: 1px solid var(--color-rule);
      margin-bottom: 22px;
    }
    @media (max-width: 920px) {
      .studio-intro { grid-template-columns: 1fr; gap: 10px; }
    }
    .studio-intro h1 {
      font-family: var(--font-display);
      font-size: clamp(1.6rem, 2.5vw, 2.25rem);
      font-weight: 700;
      line-height: 1.2;
      letter-spacing: -0.03em;
      margin: 0;
    }
    .studio-intro p {
      margin: 0;
      color: var(--color-ink-2);
      font-size: 14px;
      max-width: 64ch;
    }

    .view { display: none; }
    .view.active { display: block; }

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
    .panel + .panel {
      margin-top: 18px;
    }
    .panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding-bottom: 14px;
      margin-bottom: 16px;
      border-bottom: 1px solid var(--color-rule);
      flex-wrap: wrap;
    }
    .panel-title {
      font-family: var(--font-display);
      font-size: 16px;
      font-weight: 700;
      letter-spacing: -0.015em;
      margin: 0;
    }

    .preset-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 16px;
    }
    .preset-chip, .symptom-chip {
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
      .preset-chip:hover, .symptom-chip:hover { background: var(--color-surface-2); color: var(--color-ink); }
    }
    .preset-chip.active, .symptom-chip.selected {
      background: var(--color-accent-soft);
      border-color: var(--color-accent);
      color: var(--color-ink);
      font-weight: 600;
    }
    .symptom-chip.win-chip.selected {
      background: var(--color-ok-soft);
      border-color: var(--color-ok);
    }

    .field-grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }
    @media (max-width: 520px) {
      .field-grid-2 { grid-template-columns: 1fr; }
    }
    .field { margin-bottom: 14px; }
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
    .input, .select { height: var(--control-h); }
    .textarea {
      padding: 10px 12px;
      min-height: 64px;
      resize: vertical;
      line-height: 1.5;
    }
    @media (hover: hover) {
      .input:hover, .select:hover, .textarea:hover { background: var(--color-paper); }
    }
    .input:focus, .select:focus, .textarea:focus {
      outline: 2px solid var(--color-focus);
      border-color: var(--color-ink-2);
    }
    .field-help {
      font-size: 12px;
      color: var(--color-muted);
      margin-top: 4px;
      min-height: 1.3em;
    }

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
      margin-top: 6px;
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
    .guard-banner.is-error .guard-tag { background: var(--color-error); }

    .metrics-strip {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 14px;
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
    .metric-k { font-size: 11.5px; color: var(--color-muted); }
    .metric-v {
      font-family: var(--font-display);
      font-size: 16.5px;
      font-weight: 700;
      color: var(--color-ink);
      margin-top: 2px;
    }

    /* Active Learned Rules Strip */
    .learned-strip {
      padding: 12px 14px;
      background: var(--color-accent-soft);
      border: 1px solid var(--color-accent);
      border-radius: var(--radius-sm);
      margin-bottom: 14px;
      font-size: 12.5px;
    }
    .learned-strip-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-weight: 700;
      color: var(--color-ink);
      margin-bottom: 6px;
    }
    .active-rule-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .rule-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 3px 9px;
      border-radius: var(--radius-pill);
      background: var(--color-surface);
      border: 1px solid var(--color-rule-strong);
      font-size: 12px;
      color: var(--color-ink);
    }
    .rule-remove-btn {
      appearance: none;
      border: 0;
      background: transparent;
      color: var(--color-muted);
      font-weight: 700;
      cursor: pointer;
      padding: 0 2px;
      font-size: 13px;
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
      max-height: 440px;
      overflow-y: auto;
    }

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

    .docs-grid {
      display: grid;
      grid-template-columns: 280px minmax(0, 1fr);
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

    .site-footer {
      max-width: 1380px;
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
    .toast.show { opacity: 1; transform: translateY(0); }
  </style>
</head>
<body>
  <header class="top-shell">
    <div class="brand-cluster">
      <span class="brand-mark">MUSE 2 SHOP STUDIO</span>
      <span class="brand-ver" id="topGenBadge">v6.1 · Gen #1</span>
    </div>

    <nav class="nav-pill" role="tablist" aria-label="スタジオ画面切替">
      <button class="nav-tab" role="tab" aria-selected="true" data-view="view-studio">自己進化プロンプトスタジオ</button>
      <button class="nav-tab" role="tab" aria-selected="false" data-view="view-spaces">Muse内アプリ化（Spaces）</button>
      <button class="nav-tab" role="tab" aria-selected="false" data-view="view-docs">実測8原則・252本DB仕様書</button>
    </nav>

    <div class="top-actions">
      <a class="btn btn-compact" id="rawLlmsBtn" target="_blank" rel="noopener">llms.txt</a>
      <button class="btn btn-primary btn-compact" style="border-radius:var(--radius-pill);height:38px;padding:0 16px;" id="copyMasterTopBtn">Muse一括実行文をコピー</button>
    </div>
  </header>

  <main class="container">
    <!-- VIEW 1: SELF-LEARNING MUSE 2 PROMPT STUDIO -->
    <section id="view-studio" class="view active">
      <div class="studio-intro">
        <h1>実測8原則で書き、制作のたびに学習して次回プロンプトが進化する。</h1>
        <p>
          推測プロンプトを廃止。<code>Muse Image 2</code> 公式5-Beat単一段落と、<code>Muse Video 2</code> の <code>reference_images</code> 一貫性ロック・ショット内セリフ帰属・画角2段階ジャンプ <code>Hard cut</code>・BGM強制オフを標準実装し、生成結果や48h実績のフィードバックからプロンプト自体が毎回賢くなります。
        </p>
      </div>

      <div class="workbench">
        <!-- LEFT COLUMN: PRODUCT INPUT + LEARNING MEMORY FEEDBACK -->
        <div>
          <div class="panel">
            <div class="panel-head">
              <h2 class="panel-title">商材・訴求アングル入力</h2>
              <span class="mono-tag">R01–R08 実測準拠</span>
            </div>

            <div class="preset-bar" aria-label="商材プリセット">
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
                <label class="field-label" for="fAngle">訴求アングル（自動学習）</label>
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
                  <option value="pro_3clip">Pro：6秒×3本＝18秒（reference_images一貫性推奨）</option>
                  <option value="fast_1clip">Fast：16秒一発生成（4カット試作用）</option>
                </select>
              </div>
              <div class="field">
                <label class="field-label" for="fPersona">映像スタイル</label>
                <select class="select" id="fPersona">
                  <option value="faceless_hand">顔なし・手元実演POV（自然光洗面台/卓上）</option>
                  <option value="ugc_creator">20代日本人クリエイターUGC＋手元接写</option>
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
            </div>

            <div id="guardBanner" class="guard-banner" role="status" aria-live="polite">
              <span class="guard-tag" id="guardTag">READY</span>
              <div id="guardMsg">薬機法・景表法・注記排除チェック通過。</div>
            </div>
          </div>

          <!-- PERSISTENT LEARNING LOOP PANEL -->
          <div class="panel">
            <div class="panel-head">
              <h2 class="panel-title">制作後フィードバック学習（次回プロンプトを進化）</h2>
              <div style="display:flex;gap:6px;">
                <button type="button" class="btn btn-compact" id="exportMemBtn">学習JSON保存</button>
                <label class="btn btn-compact" style="cursor:pointer;margin:0;">
                  読込<input type="file" id="importMemInput" accept=".json" style="display:none;" />
                </label>
              </div>
            </div>

            <div class="field">
              <span class="field-label">生成された動画・配信結果で起きた事象を選択（複数可）</span>
              <div class="preset-bar" id="symptomChips">
                <button type="button" class="symptom-chip" data-sym="label_warped">ロゴ・文字が崩れた</button>
                <button type="button" class="symptom-chip" data-sym="product_shape_drift">後半で容器が変形した</button>
                <button type="button" class="symptom-chip" data-sym="cut_morphed">カットが溶けた（モーフ）</button>
                <button type="button" class="symptom-chip" data-sym="hand_finger_artifact">指・手元が不自然</button>
                <button type="button" class="symptom-chip" data-sym="liquid_physics_fake">質感がCGっぽい</button>
                <button type="button" class="symptom-chip" data-sym="voice_cut_off">セリフ語尾が切れた</button>
                <button type="button" class="symptom-chip" data-sym="unwanted_bgm_or_noise">勝手なBGMが鳴った</button>
                <button type="button" class="symptom-chip" data-sym="low_hook_stop_rate">冒頭2秒スワイプ（再生未達）</button>
                <button type="button" class="symptom-chip" data-sym="low_cart_ctr_or_gmv">カートが押されない</button>
                <button type="button" class="symptom-chip win-chip" data-sym="__WIN__">勝ち出力として学習登録（ROI適合）</button>
              </div>
            </div>

            <div class="field">
              <label class="field-label" for="fLearnNote">自由メモ（日本語から原因を自動判定して修正パッチ化）</label>
              <input class="input" id="fLearnNote" type="text" placeholder="例：スポイトを回すとラベルが崩れた／横窓90度固定が一番白く映えた" />
            </div>

            <div class="field">
              <label class="field-label" for="fCustomRule">次回から常時注入する独自英語プロンプト1文（任意）</label>
              <input class="input" id="fCustomRule" type="text" placeholder="例：Hold glass pipette horizontally at 90 degrees to window light for 0.5s." />
            </div>

            <button type="button" class="btn btn-primary" style="width:100%;" id="applyLearnBtn">この制作結果を学習してプロンプトを進化させる</button>
          </div>
        </div>

        <!-- RIGHT COLUMN: EVOLVED MUSE 2 OUTPUTS -->
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">自己進化コンパイル出力（<span id="genTitleNum">Generation #1</span>）</h2>
            <button type="button" class="btn btn-primary btn-compact" id="copyActiveMasterBtn">Muse一括プロンプトをコピー</button>
          </div>

          <div class="metrics-strip">
            <div class="metric-box">
              <div class="metric-k">総尺 / カット構成</div>
              <div class="metric-v" id="mShots">18s / 9 cuts</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">発話密度 / 学習上限</div>
              <div class="metric-v" id="mDensity">156字 · 8.7字/s</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">プロンプト10項目監査</div>
              <div class="metric-v" id="mAudit">10/10 PASS</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">一貫性モード</div>
              <div class="metric-v">reference_images</div>
            </div>
          </div>

          <div class="learned-strip" id="learnedStrip">
            <div class="learned-strip-head">
              <span id="learnedHeaderTitle">現在自動適用されている学習メモリー（実測8原則 R01〜R08 標準有効）</span>
              <button type="button" class="btn btn-compact" style="height:28px;padding:0 10px;font-size:11.5px;" id="resetMemBtn">学習リセット</button>
            </div>
            <div class="active-rule-pills" id="activeRulePills"></div>
          </div>

          <div class="db-match-box">
            <div class="db-match-title" id="dbMatchHeader">実視聴252本DBから自動転用した勝ち実演構造</div>
            <div class="db-ref-list" id="dbMatchList"></div>
          </div>

          <div class="sub-tabs" role="tablist" aria-label="出力フォーマット切替">
            <button type="button" class="sub-tab" role="tab" aria-selected="true" data-out="out-master">1. Muse一括貼り付け（自己検品ループ付）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-image2">2. Muse Image 2（5-Beat 2K×3枚）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-video2">3. Muse Video 2（ショット内セリフ同期）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-tiktok">4. TikTok投稿文 & API JSON</button>
          </div>

          <div id="out-master" class="out-pane active">
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">Meta Muse に商品写真（大文字 @Image1）を添えて貼る自己検品つきプロンプト</span>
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
                <span class="prompt-label">TikTok投稿用セリフ控え & #PRキャプション</span>
                <button type="button" class="btn btn-ink btn-compact" data-copy-target="preTiktok">コピー</button>
              </div>
              <pre class="prompt-pre" id="preTiktok"></pre>
            </div>
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">Meta Model API / fal.ai ペイロード JSON（reference_images 準拠）</span>
                <button type="button" class="btn btn-compact" data-copy-target="preApiJson">JSONをコピー</button>
              </div>
              <pre class="prompt-pre" id="preApiJson"></pre>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- VIEW 2: MUSE SPACES MINI-APP -->
    <section id="view-spaces" class="view">
      <div class="studio-intro">
        <h1>学習メモリー内蔵の専用ミニアプリ（Space）を Muse 内に常駐させる。</h1>
        <p>
          下の1文を Meta Muse に貼るだけで、実測8原則・生成直後の自動自己検品リテイク・制作ごとの学習メモリーを備えた <code>TikTok Shop Muse 2 Studio v6.1</code> が Muse のサイドバーにピン留めされます。
        </p>
      </div>

      <div class="spaces-layout">
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">1クリック：自己進化型 Muse Space 構築プロンプト</h2>
            <button type="button" class="btn btn-primary btn-compact" data-copy-target="preSpaceInstall">Space構築文をコピー</button>
          </div>
          <pre class="prompt-pre" id="preSpaceInstall"></pre>
          <div class="notice-bar">
            <strong>チームで学習知見を共有する方法：</strong>
            1人が見つけた「崩れない勝ちプロンプトルール」は、左画面の「学習JSON保存」でファイル書き出ししてメンバーに配り「読込」を押すだけで全員のスタジオへ即同期できます。
          </div>
        </div>

        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Muse チャット単発起動用（llms.txt 参照）</h2>
            <button type="button" class="btn btn-ink btn-compact" data-copy-target="preQuickChat">起動1文をコピー</button>
          </div>
          <pre class="prompt-pre" id="preQuickChat"></pre>
          <ol class="step-list" style="margin-top:16px;font-size:13.5px;color:var(--color-ink-2);">
            <li>Meta Muse に商品正面の実写画像（<code>@Image1</code>）を添付して送信する。</li>
            <li>Muse が実測8原則（5-Beat単一段落＋<code>reference_images</code>＋ショット内セリフ帰属）でキーフレーム3枚とマルチショット動画3本を生成する。</li>
            <li>生成直後に Muse 自身がラベル崩れ・モーフ・指崩れ・語尾切れ・BGM混入を自己検品し、問題があれば自動修正リテイクしてから出力する。</li>
          </ol>
        </div>
      </div>
    </section>

    <!-- VIEW 3: EMPIRICAL CORPUS & 252-DB DOCS -->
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
    <span>MUSE 2 SHOP STUDIO · Self-Learning Prompt Engine v6.1</span>
    <span>Empirical Corpus R01–R08 · 252-Video Winning DB · Persistent Generation Memory</span>
  </footer>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script id="os-payload" type="application/json">${safeJson}</script>
  <script>
    const DATA = JSON.parse(document.getElementById('os-payload').textContent);
    const BRAIN = DATA.brain;
    const OPS = BRAIN.repair_operators;
    const MEM_STORAGE_KEY = 'muse2_prompt_memory_v61';
    const isLocal = location.hostname === 'localhost' || location.hostname === '127.0.0.1' || location.protocol === 'file:';
    const PUBLIC_BASE = isLocal ? DATA.baseUrl : (location.origin + location.pathname.replace(/\\/index\\.html$/, '').replace(/\\/+$/, ''));

    const GLOBAL_SYMPTOMS = new Set([
      'cut_morphed', 'hand_finger_artifact', 'liquid_physics_fake',
      'voice_cut_off', 'voice_too_slow_or_flat', 'unwanted_bgm_or_noise', 'stray_text_artifact',
    ]);

    function defaultMemory() {
      return {
        schema: 'muse2.prompt_memory.v1',
        generation_count: 0,
        genre_repairs: {},
        product_repairs: {},
        genre_pacing_delta: {},
        product_retired_angles: {},
        product_winning_angles: {},
        custom_rules: [],
        winning_exemplars: [],
      };
    }

    function loadMemory() {
      try {
        const raw = localStorage.getItem(MEM_STORAGE_KEY);
        if (!raw) return defaultMemory();
        return Object.assign(defaultMemory(), JSON.parse(raw));
      } catch {
        return defaultMemory();
      }
    }

    function saveMemory(mem) {
      try { localStorage.setItem(MEM_STORAGE_KEY, JSON.stringify(mem)); } catch {}
    }

    let MEMORY = loadMemory();

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(window.__toastTimer);
      window.__toastTimer = setTimeout(() => t.classList.remove('show'), 2000);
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

    document.querySelectorAll('.nav-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.nav-tab').forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
        document.querySelectorAll('.view').forEach((v) => v.classList.toggle('active', v.id === btn.dataset.view));
      });
    });

    document.querySelectorAll('.sub-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.sub-tab').forEach((b) => b.setAttribute('aria-selected', String(b === btn)));
        document.querySelectorAll('.out-pane').forEach((p) => p.classList.toggle('active', p.id === btn.dataset.out));
      });
    });

    document.querySelectorAll('.symptom-chip').forEach((chip) => {
      chip.addEventListener('click', () => chip.classList.toggle('selected'));
    });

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
        surprise: '水なし油なしで並べてフタをするだけでパリッパリの羽根と肉汁があふれる',
        benefit: '包丁いらず5分で専門店の焼き立てが出せて夕食が一気にラクになる',
        spec: '国産黒豚100%使用・バラ凍結30個入りチャック袋',
      },
      battery: {
        product: '超小型直挿しモバイルバッテリー',
        brand: 'POCKET CHARGE',
        genre: 'power_bank_gadget',
        angle: 'morning_pain',
        pain: '外出先で充電が切れそうなのにバッグの中でケーブルが絡まる',
        surprise: 'リップサイズでスマホの下に片手で直挿しした瞬間に充電ランプが点灯する',
        benefit: '充電しながら片手でスマホ操作できてミニポーチにも余裕で入る',
        spec: 'ケーブル不要Type-C直挿し・5000mAh・折りたたみスタンド付き',
      },
      lint: {
        product: 'パワフル電動毛玉取りクリーナー',
        brand: 'SMOOTH KNIT',
        genre: 'fabric_cleaner_lint',
        angle: 'gap_surprise',
        pain: 'お気に入りのニットの袖が毛玉だらけでくたびれて見える',
        surprise: '生地の上を軽くひと撫でしただけで毛玉だけが取れて新品みたいな編み目に戻る',
        benefit: '衣替え前のニットが数分で蘇って生地を傷めず気持ちよく着られる',
        spec: '6枚刃ステンレスメッシュ・USB充電式・ダストボックス開閉式',
      },
    };

    const ANGLES = {
      skeptic_flip: {
        id: 'skeptic_flip',
        pattern: 'G04',
        label: '正直レビュー・買う前の不安裏返し型（G04）',
        lighting: 'Directional morning daylight from a side window slightly clipping specular highlights on the active surface, balanced by cool ambient room bounce in a minimalist Japanese apartment',
      },
      gap_surprise: {
        id: 'gap_surprise',
        pattern: 'G03',
        label: '見た目ギャップ逆転型（G03）',
        lighting: 'Crisp directional morning window light across a pale stone counter casting defined contact shadows, balanced by soft indoor ambient fill',
      },
      morning_pain: {
        id: 'morning_pain',
        pattern: 'G07',
        label: '日常の失敗場面ピンポイント救済型（G07）',
        lighting: 'Warm 8:00 AM natural window sunlight raking across a lived-in Japanese vanity counter, organic shadow falloff',
      },
      stop_regret: {
        id: 'stop_regret',
        pattern: 'G10',
        label: '一度やめて戻ったリピート本音型（G10）',
        lighting: 'Late-afternoon golden window light entering a tidy Japanese shelf, true-to-life skin tones and restrained natural color',
      },
      time_saving_hack: {
        id: 'time_saving_hack',
        pattern: 'G07',
        label: '3秒時短・ストレスゼロ実演型（G07）',
        lighting: 'Bright natural daylight mixed with clean overhead task illumination, high-contrast surface micro-detail, zero clutter',
      },
      sale_urgency: {
        id: 'sale_urgency',
        pattern: 'G23',
        label: '公式セール・買い時速報型（G23）',
        lighting: 'Bright directional daylight highlighting the hero package and active texture proof with crisp specular contrast',
      },
    };

    const BLUEPRINTS = {
      skincare_serum: {
        shotGenre: 'Vertical 9:16 candid iPhone 16 Pro UGC product photograph',
        kf1Subj: "a clean Japanese woman's hand lifting the glass dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched, occupying 44% of the upper-center safe zone) beside its open box on a pale travertine washbasin",
        kf1Evid: 'thick glistening serum coating the glass pipette tip with a defined liquid meniscus, real contact shadows beneath the bottle base, and natural glass refraction',
        kf2Subj: "extreme 85mm macro view of the back of a healthy Japanese woman's hand occupying 46% of the central frame, with one plump serum drop matching @Image2 poised on bare skin",
        kf2Evid: 'fine unretouched skin pores, crisp specular window highlight on the dome of the drop, and natural surface tension before spreading',
        kf3Subj: 'hero two-shot of the exact bottle and box from @Image1 held steady at chest height in the upper-central safe zone (x: 15%–85%, y: 20%–62%), keeping all printed label typography sharp and unaltered',
        kf3Evid: 'realistic finger contact shadows against the frosted surface and natural daylight reflection along the bottle shoulder',
        rest: 'a lived-in minimalist Japanese washroom background softly out of focus at f/2.0, leaving deliberate uncluttered surface space across the lower 35% for TikTok Shop UI',
        c1: [
          ['28mm medium tabletop close-up', 'a hand lifts the dropper straight up from the exact bottle in @Image1 (occupying 44% of upper-center frame), revealing thick serum coating the glass pipette', 'crisp glass cap release and subtle liquid suction'],
          ['extreme 85mm macro close-up', 'the pipette tip releases a single plump drop onto bare back-of-hand skin with natural gravity', 'delicate wet drop landing'],
          ['tight angled macro static shot', 'the hand tilts 10 degrees toward window light so the dense drop catches a bright specular highlight', 'quiet natural morning room tone'],
        ],
        c2: [
          ['extreme 85mm macro close-up', 'one index fingertip glides in a single smooth straight stroke across the drop, melting the opaque texture into a sheer watery film', 'soft silky wet serum glide on skin'],
          ['medium-tight 50mm hand view', 'the hydrated hand tilts gently toward side window daylight, revealing a fresh dewy sheen with zero white residue', 'subtle natural skin movement'],
          ['85mm macro static close-up', 'one clean fingertip taps the hydrated skin surface once and lifts cleanly away with zero sticky stringing', 'light clean finger tap'],
        ],
        c3: [
          ['35mm medium tabletop shot', 'a hand picks up the exact bottle from @Image1 cleanly from the tidy vanity shelf', 'gentle glass base lift from stone'],
          ['70mm tight front close-up', 'slow linear camera push-in onto the front label of @Image1 held upright and facing the lens squarely', 'quiet indoor room ambience'],
          ['35mm hero framing', 'the hand holds @Image1 and its package steady in the upper-center safe zone while leaving the lower-left cart area completely open', 'warm natural room tone'],
        ],
      },
      cosmetics_color: {
        shotGenre: 'Vertical 9:16 candid smartphone UGC cosmetic photograph',
        kf1Subj: "a Japanese woman's hand opening the exact cosmetic item from @Image1 (keeping its exact case geometry, shade color, and brand lettering untouched, occupying 42% of upper-center frame) to reveal the pigment-loaded applicator tip",
        kf1Evid: 'velvety pigment sheen on the applicator tip, crisp specular highlight on the case edge, and real contact shadows across the fingers',
        kf2Subj: '60mm macro view of a fresh single-stroke swatch matching @Image2 on a fair-warm Japanese inner wrist occupying 45% of the central frame',
        kf2Evid: 'unretouched skin micro-texture visible beneath the even pigment film and crisp reflection edge',
        kf3Subj: 'hero close-up of the exact cosmetic case and box from @Image1 held upright in the upper-center safe zone with sharp unaltered brand typography',
        kf3Evid: 'accurate color fidelity and natural contact shadows across the palm',
        rest: 'a bright sunlit Japanese dressing table softly defocused behind, leaving deliberate uncluttered negative space across the lower 35% for TikTok Shop UI',
        c1: [
          ['35mm medium close-up', 'a hand pulls the applicator wand smoothly out of the exact case in @Image1 in the upper-center frame', 'crisp cosmetic cap pop'],
          ['extreme 65mm macro close-up', 'the applicator glides one clean vivid swatch stroke across bare inner-wrist skin', 'smooth velvet swipe'],
          ['tight macro static view', 'the wrist tilts slightly toward window daylight, showing rich true-to-life color payoff', 'quiet morning room tone'],
        ],
        c2: [
          ['65mm macro close-up', 'one fingertip softly blends the outer edge of the swatch in a single smooth pass without patchiness', 'soft skin blend sound'],
          ['35mm medium-tight view', 'a clean white tissue presses once lightly onto the set swatch and lifts away cleanly', 'delicate paper tissue touch'],
          ['60mm macro close-up', 'slow wrist tilt catching natural daylight across the dimensional finish', 'quiet room ambience'],
        ],
        c3: [
          ['35mm tabletop shot', 'a hand slips the compact @Image1 effortlessly into an open mini makeup pouch', 'soft fabric pouch touch'],
          ['70mm tight front close-up', 'slow linear push-in onto the upright front label of @Image1', 'subtle case click'],
          ['35mm hero framing', 'steady hold of @Image1 in the upper-center safe zone with an uncluttered lower-left cart area', 'natural room tone'],
        ],
      },
      spray_mist_fragrance: {
        shotGenre: 'Vertical 9:16 backlit natural-light UGC product photograph',
        kf1Subj: 'a Japanese hand holding the exact spray bottle from @Image1 upright in the upper-center safe zone (keeping its exact bottle silhouette, nozzle, and front typography untouched, 42% occupancy) against warm side-backlit morning sunbeams',
        kf1Evid: 'glass refraction, crisp nozzle detail, and real finger contact shadows',
        kf2Subj: '50mm close-up of @Image1 mid-spritz releasing an ultra-fine cloud of micro-droplets suspended evenly in directional sunlight against a darker neutral wall',
        kf2Evid: 'individual micro-mist particles catching backlight without heavy wet drips',
        kf3Subj: 'hero two-shot of @Image1 beside a compact daily bag in the upper-center safe zone, front label sharp and unaltered',
        kf3Evid: 'true-to-scale bottle proportions and realistic contact shadow on a wooden dresser',
        rest: 'a tidy Japanese bedroom vanity softly out of focus, keeping the lower 35% surface uncluttered for TikTok Shop UI',
        c1: [
          ['35mm backlit medium close-up', 'one index finger presses the nozzle of @Image1 once, releasing a photogenic cloud of ultra-fine mist into morning sunbeams', 'crisp airy atomizer spritz'],
          ['85mm macro close-up', 'fine micro-mist hangs and disperses softly in mid-air with zero heavy droplets', 'delicate mist hiss'],
          ['35mm tabletop view', 'a hand lifts @Image1 cleanly out of its open package on a sunlit dresser', 'light cardboard box slide'],
        ],
        c2: [
          ['50mm medium-tight shot', 'ultra-fine mist settles lightly onto hair ends from 20cm away, leaving a natural airy sheen', 'soft airy spritz'],
          ['28mm POV shot', 'a hand slips @Image1 smoothly into a small everyday handbag pocket', 'soft bag lining rustle'],
          ['65mm close-up', 'slow linear push-in onto the upright bottle @Image1 catching window light', 'quiet room tone'],
        ],
        c3: [
          ['35mm backlit close-up', 'one crisp final spritz from @Image1 into warm sunbeams', 'clean atomizer spritz'],
          ['75mm macro front view', 'tack-sharp focus on the upright front label of @Image1', 'quiet room ambience'],
          ['35mm hero framing', 'steady hold of @Image1 in the upper-center safe zone with open lower-left cart space', 'natural room tone'],
        ],
      },
      food_cooking: {
        shotGenre: 'Vertical 9:16 appetizing natural-light Japanese kitchen UGC photograph',
        kf1Subj: 'the exact food package from @Image1 (keeping its exact bag/box design, colors, and printed title untouched, 44% occupancy in the upper-center safe zone) beside neatly arranged pieces on a hot black skillet',
        kf1Evid: 'authentic frost/crust texture, real contact shadows on the wooden counter, and subtle heat shimmer',
        kf2Subj: '65mm macro close-up of freshly cooked golden-brown food matching @Image2 on a ceramic plate being split open by wooden chopsticks in the central safe zone',
        kf2Evid: 'glistening meat/filling juice inside the cross-section, crispy blistered golden crust, and wisps of white steam',
        kf3Subj: 'hero two-shot of the exact package from @Image1 held beside the steaming plated dish in the upper-center safe zone',
        kf3Evid: 'natural window highlights on the ceramic rim and crisp package print locked to @Image1',
        rest: 'a clean warm Japanese dining table softly defocused with uncluttered tabletop space across the lower 35% for TikTok Shop UI',
        c1: [
          ['65mm macro cold-open', 'wooden chopsticks lift one freshly cooked golden-brown piece as white steam rises into morning kitchen light', 'appetizing crisp crust lift and gentle sizzle'],
          ['28mm kitchen POV shot', 'a hand opens @Image1 and places pieces directly onto a skillet in one effortless motion', 'clean pouch rustle and pan contact sizzle'],
          ['50mm tight pan view', 'a hand lifts the skillet lid, releasing a fragrant cloud of white steam', 'lively pan sizzle and steam whoosh'],
        ],
        c2: [
          ['85mm extreme macro close-up', 'wooden chopsticks press down and split the crispy golden exterior in half, revealing glistening juicy filling inside', 'crisp audible crust crunch'],
          ['50mm close-up', 'chopsticks lift the juicy cross-section half closer to the lens with steam rising', 'subtle ceramic plate clink'],
          ['28mm dining table shot', 'a generous freshly cooked plate sits ready on a sunlit Japanese dining table', 'warm kitchen room tone'],
        ],
        c3: [
          ['35mm medium shot', 'a hand seals/holds the tidy package @Image1 showing easy home freezer storage', 'crisp package seal touch'],
          ['70mm front close-up', 'slow linear push-in onto the front package typography of @Image1', 'quiet dining room tone'],
          ['35mm hero framing', 'steady two-shot of @Image1 package beside the steaming dish in the upper-center safe zone, lower-left open', 'warm room ambience'],
        ],
      },
      power_bank_gadget: {
        shotGenre: 'Vertical 9:16 modern lifestyle tech UGC photograph',
        kf1Subj: 'a Japanese hand holding the exact compact gadget/charger from @Image1 (keeping its exact body dimensions, port geometry, matte finish, and brand mark untouched, 40% occupancy in upper-center safe zone) next to a smartphone on a sunlit cafe table',
        kf1Evid: 'precise matte surface sheen, connector pin detail, and natural contact shadows across the palm',
        kf2Subj: '60mm macro close-up of @Image1 snapped directly into the bottom port of a smartphone with its LED/charging indicator visibly illuminated matching @Image2',
        kf2Evid: 'crisp emissive LED glow, flush gapless port connection, and realistic screen glass reflection',
        kf3Subj: 'hero close-up of @Image1 and its box held upright in the upper-center safe zone with sharp unaltered brand typography',
        kf3Evid: 'clean industrial edges and natural daylight falloff',
        rest: 'a minimalist sunlit wooden desk softly blurred at f/2.0 with uncluttered lower 35% desk space for TikTok Shop UI',
        c1: [
          ['28mm POV close-up', 'a hand brings the ultra-compact @Image1 into frame right beside a smartphone on a cafe table', 'light desk pick-up sound'],
          ['75mm extreme macro close-up', 'the connector of @Image1 snaps straight into the smartphone charging port in one clean one-handed click', 'satisfying solid connector snap'],
          ['60mm tight close-up', 'the charging indicator LED and phone charging icon light up immediately', 'subtle crisp charge chime'],
        ],
        c2: [
          ['35mm POV hand shot', 'one hand comfortably holds and scrolls the smartphone while @Image1 stays seamlessly attached without dangling wires', 'light finger screen tap'],
          ['50mm close-up', 'a hand slips @Image1 effortlessly into a tiny mini-pouch pocket beside wireless earbuds for scale', 'soft pouch slide'],
          ['70mm macro static shot', 'slow camera push-in onto the clean matte body and port build of @Image1', 'quiet room tone'],
        ],
        c3: [
          ['35mm desk close-up', 'a hand sets the phone upright using @Image1 neatly on a sunlit desk', 'crisp desk placement tap'],
          ['75mm front close-up', 'tack-sharp focus on the upright front brand mark of @Image1', 'quiet modern room tone'],
          ['35mm hero framing', 'steady hold of @Image1 and package in the upper-center safe zone with open lower-left cart space', 'clean indoor ambience'],
        ],
      },
      fabric_cleaner_lint: {
        shotGenre: 'Vertical 9:16 raking-light home care UGC photograph',
        kf1Subj: 'a hand positioning the exact tool from @Image1 (keeping its exact body shape, mesh head, and color untouched, 42% occupancy in upper-center safe zone) at the edge of a pilled knit sweater sleeve',
        kf1Evid: 'raking side-window light throwing individual wool pills into sharp relief alongside real contact shadow beneath the mesh head',
        kf2Subj: '65mm macro split-area view of the same sweater knit where the right half passed by @Image1 shows smooth restored yarn beside the fuzzy untreated left half',
        kf2Evid: 'individual knit loops clearly visible under identical directional light with zero fabric damage',
        kf3Subj: 'hero shot of @Image1 held upright in the upper-center safe zone beside the folded refreshed sweater',
        kf3Evid: 'clean stainless mesh reflection and sharp unaltered product silhouette',
        rest: 'a bright tidy Japanese living room table softly out of focus with uncluttered lower 35% surface for TikTok Shop UI',
        c1: [
          ['75mm raking-light macro', 'close-up of a worn knit sweater cuff covered in visible fuzz and pilling', 'soft wool fabric touch'],
          ['35mm medium-tight shot', 'a hand glides @Image1 across the sweater in one steady straight pass', 'gentle steady trimmer hum over wool'],
          ['80mm macro close-up', 'a clean smooth lane of restored knit weave appears directly behind @Image1', 'soft fabric brush'],
        ],
        c2: [
          ['75mm macro pan', 'slow lateral camera pan comparing untreated pilled wool on the left vs smooth restored knit on the right under identical side light', 'quiet room tone'],
          ['50mm close-up', 'a hand pops open the lint chamber of @Image1 revealing collected fuzz inside', 'crisp plastic chamber click'],
          ['50mm tactile shot', 'fingers brush once across the restored sweater sleeve showing soft undamaged knit', 'soft hand pat on knitwear'],
        ],
        c3: [
          ['35mm medium close-up', 'a thumb clicks @Image1 off cleanly in hand', 'crisp power button click'],
          ['70mm front close-up', 'slow linear push-in onto the upright front body of @Image1', 'quiet room ambience'],
          ['35mm hero framing', 'steady hold of @Image1 beside the refreshed knit in the upper-center safe zone, lower-left open', 'natural room tone'],
        ],
      },
      bag_storage: {
        shotGenre: 'Vertical 9:16 natural-light lifestyle organization UGC photograph',
        kf1Subj: 'the exact bag/pouch from @Image1 (keeping its exact fabric texture, color, hardware, and logo untouched, 46% occupancy in upper-center safe zone) unzipped wide open beside daily essentials on a wooden table',
        kf1Evid: 'crisp stitching grain, metallic zipper teeth glint, and real contact shadows beneath each item',
        kf2Subj: '45-degree overhead close-up of bottle, wallet, phone, and cosmetic pouch standing upright inside the compartments of @Image1 without bulging',
        kf2Evid: 'structured interior dividers holding shape and natural shadow depth inside pockets',
        kf3Subj: 'hero shot of @Image1 zipped shut with a clean slim silhouette held in the upper-center safe zone',
        kf3Evid: 'true material drape, hardware reflection, and unaltered logo typography',
        rest: 'a bright minimalist Japanese entryway softly blurred behind with uncluttered lower 35% space for TikTok Shop UI',
        c1: [
          ['35mm tabletop shot', 'two hands pull the zipper of @Image1 wide open in one smooth motion beside scattered daily essentials', 'smooth zipper pull'],
          ['50mm close-up', 'a hand slots a bottle and wallet briskly into the upright interior pockets of @Image1', 'soft neat pocket thud'],
          ['35mm overhead angle', 'all daily essentials sit neatly organized and visible at a glance inside @Image1', 'quiet room tone'],
        ],
        c2: [
          ['50mm close-up', 'a hand zips @Image1 closed smoothly in one pull while the outer silhouette stays sleek and unbulged', 'crisp closing zip'],
          ['35mm POV shot', 'one hand pulls a smartphone smoothly out of the outer quick-access pocket', 'light fabric slide'],
          ['35mm medium shot', 'lifting @Image1 comfortably onto the wrist showing lightweight balance', 'gentle strap rustle'],
        ],
        c3: [
          ['75mm macro close-up', 'slow push-in across the stitching, zipper hardware, and logo of @Image1', 'subtle hardware clink'],
          ['35mm front profile', '@Image1 stands upright on a sunlit counter keeping its clean shape', 'quiet room ambience'],
          ['35mm hero framing', 'steady hold of @Image1 in the upper-center safe zone with open lower-left cart space', 'natural room tone'],
        ],
      },
    };

    const PHARMA_RE = /治る|治す|治った|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|ニキビが治|毛穴が消|絶対|必ず|誰でも|一晩で|(効果|実感|満足|解決|改善)\s*(100%|１００％)|(100%|１００％)\s*(治|消|効|解決|改善|落ち)/;
    const DISCLAIMER_RE = /個人の感想です|個人差があります/;
    const OFFER_RE = /セール|半額|[0-9０-９]+[%％]\s*(オフ|off|OFF)|バグ価格|激安|爆安|値下げ|期間限定|今日だけ|今だけ|通常価格に戻/;

    function countJpChars(s) {
      return (s || '').replace(/[\\s、。！？!?「」『』（）()・…]+/g, '').length;
    }

    function compressToBudget(line, maxChars) {
      if (countJpChars(line) <= maxChars) return line;
      let t = line;
      const pairs = [
        ['迷ってたんだけど、', '迷ってたけど、'],
        ['印象がひっくり返った。', '印象が変わった。'],
        ['地味にストレスじゃない？', 'ストレスじゃない？'],
        ['一気にラクになった。', 'ラクになった。'],
        ['毎日が本当にラクになる。', '毎日がラクになる。'],
        ['チェックしてみて。', '見てみて。'],
        ['毎日使いやすい。', '使いやすい。'],
        ['なのも心強い。', 'なのも良い。'],
        ['なのも嬉しい。', 'のも嬉しい。'],
        ['ちょっとこれ見て。', 'これ見て。'],
      ];
      for (const [a, b] of pairs) {
        if (countJpChars(t) <= maxChars) break;
        t = t.replace(a, b);
      }
      return t;
    }

    function splitLineAcrossShots(line, nShots) {
      if (nShots <= 1) return [line.trim()];
      const parts = line.trim().split(/(?<=[、。！？!?])/).map((x) => x.trim()).filter(Boolean);
      if (parts.length >= nShots) {
        const buckets = Array(nShots).fill('');
        parts.forEach((pt, idx) => {
          const bi = Math.min(nShots - 1, Math.floor((idx * nShots) / parts.length));
          buckets[bi] = (buckets[bi] + pt).trim();
        });
        if (buckets.every(Boolean)) return buckets;
      }
      let rem = line.trim();
      const out = [];
      for (let k = nShots - 1; k > 0; k--) {
        const target = Math.max(4, Math.floor(rem.length / (k + 1)));
        let best = target;
        const particles = '、。はがをにでとへもやのしどて';
        outer: for (let off = 0; off < Math.min(6, target - 1); off++) {
          for (const cand of [target + off, target - off]) {
            if (cand >= 3 && cand <= rem.length - 3 && particles.includes(rem[cand - 1])) {
              best = cand;
              break outer;
            }
          }
        }
        out.push(rem.slice(0, best).trim());
        rem = rem.slice(best).trim();
      }
      out.push(rem);
      return out.filter(Boolean);
    }

    function collectActiveLearnings(product, genre) {
      const pKey = (product || '').trim().toLowerCase();
      const activeIds = [];
      const sources = [
        { scope: 'genre', map: (MEMORY.genre_repairs || {})[genre] || {} },
        { scope: 'product', map: (MEMORY.product_repairs || {})[pKey] || {} },
      ];
      const activeItems = [];
      for (const src of sources) {
        for (const [symId, cnt] of Object.entries(src.map)) {
          if (cnt > 0 && OPS[symId] && !activeIds.includes(symId)) {
            activeIds.push(symId);
            activeItems.push({ type: 'symptom', scope: src.scope, id: symId, label: OPS[symId].label });
          }
        }
      }
      const imgPatches = [];
      const vidPatches = [];
      let maxShots = 3;
      for (const symId of activeIds) {
        const op = OPS[symId];
        if (op.image2_patch) imgPatches.push(op.image2_patch);
        if (op.video2_patch) vidPatches.push(op.video2_patch);
        if (op.max_shots_per_clip_override) maxShots = Math.min(maxShots, op.max_shots_per_clip_override);
      }
      (MEMORY.custom_rules || []).forEach((cr, idx) => {
        const cp = (cr.product || '').trim().toLowerCase();
        if (!cp || cp === pKey || cr.genre === genre) {
          if (cr.rule) vidPatches.push(cr.rule);
          activeItems.push({ type: 'custom', idx, label: '独自: ' + (cr.note || cr.rule).slice(0, 26) });
        }
      });
      const wins = (MEMORY.winning_exemplars || []).filter((w) => w.genre === genre || (w.product || '').toLowerCase() === pKey);
      if (wins.length) {
        const lw = wins[wins.length - 1];
        activeItems.push({ type: 'win', label: 'WIN継承: ' + lw.product + ' (' + lw.angle + ')' });
      }
      const delta = Number(((MEMORY.genre_pacing_delta || {})[genre]) || 0);
      const cpsCap = Math.max(6.2, Math.min(9.5, Number((8.6 + delta).toFixed(2))));
      return { activeIds, activeItems, imgPatches, vidPatches, maxShots, cpsCap };
    }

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

    function buildDialogues(angleId, product, brand, pain, surprise, benefit, spec, offer, offerText, maxChars6s) {
      const fullName = (brand && !product.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + product) : product;
      const p = (pain || '').replace(/[。、\\s]+$/g, '') || '使う前のちょっとしたストレス';
      const s = (surprise || '').replace(/[。、\\s]+$/g, '') || '手に取った瞬間の質感と動きのギャップ';
      const b = (benefit || '').replace(/[。、\\s]+$/g, '') || '毎日気持ちよく使い続けられること';
      const sp = (spec || '').replace(/[。、\\s]+$/g, '') || '細部まで使いやすい設計';

      let raw;
      if (angleId === 'morning_pain') {
        raw = [
          p + 'って地味にストレスじゃない？これに変えてから一気にラクになった。',
          '見て、' + s + '。しかも' + b + '。',
          sp + 'なのも嬉しい。' + fullName + '、左下のカートから見てみて。',
        ];
      } else if (angleId === 'skeptic_flip') {
        raw = [
          '買う前は' + p + 'かもって迷ってたんだけど、試して印象がひっくり返った。',
          s + 'し、' + b + 'の。',
          sp + 'で毎日使いやすい。' + fullName + '、左下のカートから見てみて。',
        ];
      } else if (angleId === 'stop_regret') {
        raw = [
          '一度やめて別のに浮気したけど、やっぱり' + p + 'のが嫌でこれに戻った。',
          '戻った理由は、' + s + 'ところ。' + b + '。',
          sp + 'で使い勝手も抜かりなし。' + fullName + 'は左下のカートから。',
        ];
      } else if (angleId === 'time_saving_hack') {
        raw = [
          '忙しい時に' + p + 'の、もう終わりにしない？これ1つで毎日が本当にラクになる。',
          '実際、' + s + '。だから' + b + '。',
          sp + 'なのも心強い。' + fullName + '、左下のカートから見てみて。',
        ];
      } else if (angleId === 'sale_urgency' && offer === 'verified_sale' && offerText.trim()) {
        const ot = offerText.trim();
        raw = [
          fullName + '狙ってた人、今' + ot + 'になってる。' + p + '人にこそ試してほしい。',
          s + 'し、' + b + 'から毎日手放せない。',
          sp + 'なのも人気の理由。' + ot + 'のうちに左下のカートから見てみて。',
        ];
      } else {
        raw = [
          p + 'で悩んでる人、ちょっとこれ見て。最初の見た目と全然違うの。',
          s + 'し、' + b + '。',
          sp + 'なのも心強い。' + fullName + '、左下のカートからチェックしてみて。',
        ];
      }
      return raw.map((ln) => compressToBudget(ln, maxChars6s));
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

      const pKey = product.toLowerCase();
      const retiredAngles = new Set(((MEMORY.product_retired_angles || {})[pKey]) || []);
      const warnings = [];

      if (angleId === 'sale_urgency' && offer !== 'verified_sale') {
        warnings.push('通常期設定のため「見た目ギャップ逆転型」へ自動切替しました。');
        angleId = 'gap_surprise';
      }
      if (retiredAngles.has(angleId)) {
        const fallbackOrder = ['gap_surprise', 'morning_pain', 'skeptic_flip', 'stop_regret', 'time_saving_hack'];
        const nextAngle = fallbackOrder.find((a) => !retiredAngles.has(a));
        if (nextAngle) {
          warnings.push('学習メモリーにより低再生だった「' + angleId + '」を避け、未テストの「' + nextAngle + '」へ自動ローテーションしました。');
          angleId = nextAngle;
          document.getElementById('fAngle').value = nextAngle;
        }
      }

      const learned = collectActiveLearnings(product, genre);
      const maxChars6s = Math.round(6.0 * learned.cpsCap);
      const dialogues = buildDialogues(angleId, product, brand, pain, surprise, benefit, spec, offer, offerText, maxChars6s);

      const joinedCopy = [pain, surprise, benefit, spec, ...dialogues].join(' ');
      const errors = [];
      const mPh = joinedCopy.match(PHARMA_RE);
      if (mPh) errors.push('薬機法・景表法NG語「' + mPh[0] + '」が含まれています。使用感や見た目の変化へ言い換えてください。');
      if (DISCLAIMER_RE.test(joinedCopy)) errors.push('「※個人の感想です」等の注記は広告臭が出て離脱されるため削除してください。');
      if (offer === 'none') {
        const mOf = [pain, surprise, benefit, spec].join(' ').match(OFFER_RE);
        if (mOf) errors.push('通常期設定ですが「' + mOf[0] + '」が含まれています。');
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
          : '薬機法・景表法・注記排除チェック通過。大文字 @Image1（商品実写）と一緒にMuseへ貼り付け可能です。';
      }

      const genNum = Number(MEMORY.generation_count || 0) + 1;
      document.getElementById('topGenBadge').textContent = 'v6.1 · Gen #' + genNum;
      document.getElementById('genTitleNum').textContent = 'Generation #' + genNum;

      // Render active learned rules strip
      const pillsEl = document.getElementById('activeRulePills');
      const headTitle = document.getElementById('learnedHeaderTitle');
      if (!learned.activeItems.length) {
        headTitle.textContent = '適用中のプロンプト知識：初期実測コーパス R01〜R08（8原則すべて有効）';
        pillsEl.innerHTML = '<span class="rule-pill">R01 reference_images一貫性ロック</span><span class="rule-pill">R03 5-Beat単一段落</span><span class="rule-pill">R05 画角2段階ジャンプHard cut</span><span class="rule-pill">R06 ショット内セリフ＋BGM強制OFF</span>';
      } else {
        headTitle.textContent = '蓄積された学習ルール ' + learned.activeItems.length + '件を自動注入中（発話上限 ' + learned.cpsCap.toFixed(1) + '字/秒・1クリップ ' + learned.maxShots + 'カット）';
        pillsEl.innerHTML = learned.activeItems.map((it) => {
          if (it.type === 'symptom') {
            return '<span class="rule-pill">' + escHtml(it.label) + '<button type="button" class="rule-remove-btn" data-rm-sym="' + escHtml(it.id) + '" data-rm-scope="' + escHtml(it.scope) + '" aria-label="削除">×</button></span>';
          }
          if (it.type === 'custom') {
            return '<span class="rule-pill">' + escHtml(it.label) + '<button type="button" class="rule-remove-btn" data-rm-custom="' + it.idx + '" aria-label="削除">×</button></span>';
          }
          return '<span class="rule-pill">' + escHtml(it.label) + '</span>';
        }).join('');
      }

      const angle = ANGLES[angleId] || ANGLES.skeptic_flip;
      const bp = BLUEPRINTS[genre] || BLUEPRINTS.skincare_serum;
      const personaClause = persona === 'faceless_hand'
        ? 'strictly face-less Japanese creator POV where only clean natural hands and wrists enter the frame'
        : 'authentic 20s Japanese creator UGC framing with natural unretouched skin texture and relatable apartment depth';
      const brandQuote = brand
        ? 'Exact printed brand mark "' + brand + ' ' + product + '" locked to @Image1. '
        : 'Exact printed label "' + product + '" locked to @Image1. ';
      const imgExtra = learned.imgPatches.length ? (' ' + learned.imgPatches.join(' ')) : '';
      const vidExtra = learned.vidPatches.length ? (' ' + learned.vidPatches.join(' ')) : '';

      // 1) 5-Beat Single Paragraph Muse Image 2 Keyframes
      const keyframes = [
        {
          id: 'KF1_hook_anchor',
          title: 'KF1（冒頭2秒アンカー＆導入｜9:16・2K・5-Beat単一段落）',
          prompt: bp.shotGenre + ' featuring ' + bp.kf1Subj + ', ' + personaClause + '. ' + brandQuote + 'Physical details show ' + bp.kf1Evid + '. Grounded in ' + bp.rest + '. ' + angle.lighting + ', subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.' + imgExtra,
        },
        {
          id: 'KF2_proof_peak',
          title: 'KF2（物理変化・質感マクロピーク｜9:16・2K・5-Beat単一段落）',
          prompt: bp.shotGenre + ' featuring ' + bp.kf2Subj + ', ' + personaClause + '. Physical details show ' + bp.kf2Evid + '. Grounded in ' + bp.rest + '. ' + angle.lighting + ', subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.' + imgExtra,
        },
        {
          id: 'KF3_hero_cta',
          title: 'KF3（商品ヒーロー＆下部35% UIセーフゾーン｜9:16・2K・5-Beat単一段落）',
          prompt: bp.shotGenre + ' featuring ' + bp.kf3Subj + ', ' + personaClause + '. ' + brandQuote + 'Physical details show ' + bp.kf3Evid + '. Grounded in ' + bp.rest + '. ' + angle.lighting + ', subtle organic CMOS grain, restrained natural color, no floating text overlays, no watermarks.' + imgExtra,
        },
      ];

      // 2) Muse Video 2 Multi-Shot with reference_images + Inline Per-Shot Dialogue + No BGM
      const nShots = learned.maxShots;
      const deliveryTag = persona === 'faceless_hand'
        ? 'accompanied by a clear close-mic Japanese voiceover (speaker off-screen, brisk conversational TikTok pace) saying'
        : 'with natural Japanese creator vocal delivery (close-mic clarity, brisk conversational pace) saying';

      function buildClipPrompt(rawShots, dlgLine, anchorKf) {
        const active = rawShots.slice(0, nShots);
        const clauses = splitLineAcrossShots(dlgLine, active.length);
        const step = Number((6.0 / active.length).toFixed(1));
        const shotBlocks = [];
        const foleys = [];
        active.forEach(([camScale, physAct, foleyCue], idx) => {
          const t0 = (idx * step).toFixed(1);
          const t1 = (idx === active.length - 1 ? 6.0 : (idx + 1) * step).toFixed(1);
          const capCam = camScale.charAt(0).toUpperCase() + camScale.slice(1);
          const prefix = idx === 0
            ? 'Shot 1 (' + t0 + '–' + t1 + 's): ' + capCam + ','
            : 'Shot ' + (idx + 1) + ' (' + t0 + '–' + t1 + 's): Hard cut to ' + camScale + ',';
          const cl = clauses[idx] || '';
          const dlgPart = cl ? (', ' + deliveryTag + ': "' + cl + '"') : '';
          shotBlocks.push(prefix + ' ' + physAct + dlgPart + '.');
          foleys.push(foleyCue);
        });
        return (
          'Vertical 9:16 UGC product video referencing @Image1 (the exact ' + product + ' package, keeping its geometry, cap, color, and front label untouched across every cut) and @Image2 (' + anchorKf + ' lighting and scene layout anchor). ' +
          personaClause.charAt(0).toUpperCase() + personaClause.slice(1) + '. ' + angle.lighting + '.\\n\\n' +
          shotBlocks.join('\\n') + '\\n\\n' +
          'Audio: ' + foleys.join(', ') + ', crisp close-mic Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.' + vidExtra
        );
      }

      let clips = [];
      if (mode === 'fast_1clip') {
        const fShots = [bp.c1[0], bp.c1[1], bp.c2[0], bp.c3[2]];
        const fClauses = [dialogues[0], dialogues[1], dialogues[2], ''];
        const fTimes = [['0.0', '4.0'], ['4.0', '8.0'], ['8.0', '12.5'], ['12.5', '16.0']];
        const blocks = fShots.map(([cam, act], idx) => {
          const [t0, t1] = fTimes[idx];
          const pref = idx === 0 ? 'Shot 1 (' + t0 + '–' + t1 + 's): ' + cam.charAt(0).toUpperCase() + cam.slice(1) + ',' : 'Shot ' + (idx + 1) + ' (' + t0 + '–' + t1 + 's): Hard cut to ' + cam + ',';
          const ds = fClauses[idx] ? (', ' + deliveryTag + ': "' + fClauses[idx] + '"') : '';
          return pref + ' ' + act + ds + '.';
        });
        clips = [{
          id: 'CLIP_ALL_16S',
          title: '16秒一発マルチショット（4カット内蔵・reference_images一貫性ロック）',
          duration: 16,
          refs: ['@Image1 (商品正面実写)', '@Image2 (KF1_hook_anchor)'],
          prompt:
            'Vertical 9:16 UGC product video referencing @Image1 (exact ' + product + ' package locked across all cuts) and @Image2 (KF1_hook_anchor). ' +
            personaClause.charAt(0).toUpperCase() + personaClause.slice(1) + '. ' + angle.lighting + '.\\n\\n' +
            blocks.join('\\n') + '\\n\\n' +
            'Audio: crisp tactile product Foley, clear close-mic Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.' + vidExtra,
        }];
      } else {
        const specs = [
          ['CLIP1_HOOK_6S', 'Scene 1（0〜6秒）：冒頭2秒アンカー＆導入（' + nShots + 'カット内蔵）', 'KF1_hook_anchor', bp.c1, dialogues[0]],
          ['CLIP2_PROOF_6S', 'Scene 2（6〜12秒）：物理変化マクロ＆快適さ実証（' + nShots + 'カット内蔵）', 'KF2_proof_peak', bp.c2, dialogues[1]],
          ['CLIP3_CTA_6S', 'Scene 3（12〜18秒）：商品スペック＆左下カート誘導（' + nShots + 'カット内蔵）', 'KF3_hero_cta', bp.c3, dialogues[2]],
        ];
        clips = specs.map(([id, title, kf, rShots, dlg]) => ({
          id,
          title,
          duration: 6,
          refs: ['@Image1 (商品正面実写)', '@Image2 (' + kf + ')'],
          prompt: buildClipPrompt(rShots, dlg, kf),
        }));
      }

      // 10-Point Prompt Quality Self-Audit
      const allTxt = keyframes.map((k) => k.prompt).join(' ') + ' ' + clips.map((c) => c.prompt).join(' ');
      const auditChecks = [
        clips.every((c) => c.prompt.includes('@Image1')),
        !allTxt.includes('@image'),
        keyframes.every((k) => !k.prompt.includes('\\n') && k.prompt.length >= 200),
        clips.every((c) => c.prompt.includes('Shot 1') && c.prompt.includes('saying: "')),
        clips.every((c) => c.prompt.includes('Hard cut to ')),
        clips.every((c) => c.prompt.toLowerCase().includes('no background music')),
        clips.every((c) => c.prompt.toLowerCase().includes('no burned-in subtitles')),
        keyframes.every((k) => k.prompt.includes('lower 35%') || k.prompt.includes('safe zone')),
        !/\\b(8k|4k|hyper-realistic|unreal engine|masterpiece)\\b/i.test(allTxt),
        clips.every((c) => c.refs[0].includes('@Image1')),
      ];
      const passCnt = auditChecks.filter(Boolean).length;
      document.getElementById('mAudit').textContent = passCnt + '/10 PASS';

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
      const totalCuts = mode === 'fast_1clip' ? 4 : (3 * nShots);
      const cleanChars = dialogues.reduce((acc, d) => acc + countJpChars(d), 0);
      document.getElementById('mShots').textContent = totalSec + 's / ' + totalCuts + ' cuts';
      document.getElementById('mDensity').textContent = cleanChars + '字 · ' + (cleanChars / totalSec).toFixed(1) + '字/s (上限' + learned.cpsCap.toFixed(1) + ')';

      const refLabel = dbMatches.length
        ? dbMatches.map((m) => 'No.' + m.no + ' @' + m.handle).join('、')
        : (angle.pattern + ' × ' + profObj.label);
      const cleanProdTag = product.replace(/\\s+/g, '');
      const cleanBrandTag = brand.replace(/\\s+/g, '');
      const captionLine = '#PR #' + cleanProdTag + (cleanBrandTag ? ' #' + cleanBrandTag : '');

      const BT = String.fromCharCode(96);
      const FENCE = BT + BT + BT;
      const learnedLogLines = learned.activeItems.length
        ? learned.activeItems.map((it) => '  - ' + it.label).join('\\n')
        : '  - 初期実測コーパス R01〜R08（8原則）を標準適用';

      const masterPrompt =
        'あなたはTikTok Shop特化の『自己進化型 Muse 2 クリエイティブディレクター（Generation #' + genNum + '）』です。\\n' +
        '添付した商品実写画像を厳密に大文字タグ ' + BT + '@Image1' + BT + ' としてロックし、以下の学習済み設計（参照構造: ' + refLabel + ' / 切り口: ' + angle.label + '）に従って、' +
        '**① Muse Image 2（9:16・2K）でキーフレーム3枚を生成 → ② 各キーフレームを ' + BT + '@Image2' + BT + ' に添えて Muse Video 2（reference_imagesモード・9:16・720p・音声同期）で動画生成 → ③ 最後に下記の自己検品を実行し、崩れがあれば最大2回プロンプトを自動修正して再生成** してから提出してください。\\n\\n' +
        '【今回自動反映された学習メモリー（Generation #' + genNum + '）】\\n' + learnedLogLines + '\\n\\n' +
        '---\\n### STEP 1: Muse Image 2 キーフレーム生成（9:16 / 2K / 公式5-Beat単一段落）\\n\\n' +
        keyframes.map((k) => '#### ' + k.id + '\\n' + FENCE + 'text\\n' + k.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 2: Muse Video 2 マルチショット動画生成（9:16 / 720p / reference_imagesモード）\\n' +
        '※ハードカット後の容器変形を防ぐため、first_frame単独ではなく reference_images に ' + BT + '@Image1' + BT + '（商品実写）と ' + BT + '@Image2' + BT + '（対応するSTEP 1の2Kキーフレーム）を渡してください。\\n\\n' +
        clips.map((c) => '#### ' + c.title + '（duration: ' + c.duration + 's / refs: ' + c.refs.join(', ') + '）\\n' + FENCE + 'text\\n' + c.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 3: Muse 生成後マルチモーダル自己検品＆自動リテイク（提出前必須）\\n' +
        '1. ラベル文字が ' + BT + '@Image1' + BT + ' から崩れた → ボトル回転を止めレンズ正対12度以内＋カメラ直線push-inへ修正して再生成\\n' +
        '2. Hard cut が溶けた（モーフ） → 前後ショットの画角差を 28mm Medium → 85mm Macro に広げて再生成\\n' +
        '3. 指が不自然 → 人差し指1本の直線ストローク1動作のみに単純化して再生成\\n' +
        '4. セリフ語尾切れ / BGM混入 → セリフを4文字削り末尾0.6s room-tone余韻と zero musical score を強めて再生成\\n' +
        '5. 合格したら上手くいったプロンプト発見を1行メモし、以下のTikTok投稿文を添えて提出する：\\n' +
        dialogues.map((d, idx) => '   - Clip ' + (idx + 1) + ': 「' + d + '」').join('\\n') +
        '\\n   - キャプション先頭: ' + BT + captionLine + BT;

      document.getElementById('preMaster').textContent = masterPrompt;

      document.getElementById('image2Cards').innerHTML = keyframes.map((k) =>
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
        schema: 'muse2.api_bundle.v6.1',
        generation_number: genNum,
        product,
        brand,
        angle: angle.id,
        prompt_quality_audit: passCnt + '/10',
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
          conditioning_mode: 'reference_images',
          duration: c.duration,
          aspect_ratio: '9:16',
          resolution: '720p',
          reference_image_urls: c.refs,
          prompt: c.prompt,
        })),
      };
      document.getElementById('preApiJson').textContent = JSON.stringify(apiJson, null, 2);

      document.querySelectorAll('[data-raw-copy]').forEach((b) => {
        b.onclick = () => copyText(b.getAttribute('data-raw-copy'), 'プロンプトをコピーしました');
      });
      document.querySelectorAll('[data-rm-sym]').forEach((b) => {
        b.onclick = () => {
          const sym = b.getAttribute('data-rm-sym');
          const sc = b.getAttribute('data-rm-scope');
          if (sc === 'genre' && MEMORY.genre_repairs[genre]) delete MEMORY.genre_repairs[genre][sym];
          if (sc === 'product' && MEMORY.product_repairs[pKey]) delete MEMORY.product_repairs[pKey][sym];
          saveMemory(MEMORY);
          compileStudio();
          showToast('学習ルールを1件解除しました');
        };
      });
      document.querySelectorAll('[data-rm-custom]').forEach((b) => {
        b.onclick = () => {
          const idx = Number(b.getAttribute('data-rm-custom'));
          MEMORY.custom_rules.splice(idx, 1);
          saveMemory(MEMORY);
          compileStudio();
          showToast('独自ルールを解除しました');
        };
      });
    }

    // Apply Learning Button Handler
    document.getElementById('applyLearnBtn').addEventListener('click', () => {
      const product = document.getElementById('fProduct').value.trim() || '商品名';
      const pKey = product.toLowerCase();
      const genre = document.getElementById('fGenre').value;
      const angleId = document.getElementById('fAngle').value;
      const note = document.getElementById('fLearnNote').value.trim();
      const customRule = document.getElementById('fCustomRule').value.trim();

      const selectedChips = [...document.querySelectorAll('.symptom-chip.selected')].map((c) => c.dataset.sym);
      const isWin = selectedChips.includes('__WIN__');
      const syms = selectedChips.filter((s) => s !== '__WIN__');

      // Infer symptoms from natural-language note too!
      if (note) {
        for (const [symId, op] of Object.entries(OPS)) {
          if ((op.keywords || []).some((kw) => note.includes(kw)) && !syms.includes(symId)) {
            syms.push(symId);
          }
        }
      }

      if (!syms.length && !isWin && !customRule && !note) {
        showToast('学習する事象チップを選ぶかメモを入力してください');
        return;
      }

      MEMORY.generation_count = Number(MEMORY.generation_count || 0) + 1;
      let pacingShift = 0;
      for (const sId of syms) {
        const op = OPS[sId];
        if (!op) continue;
        pacingShift += Number(op.pacing_delta || 0);
        if (GLOBAL_SYMPTOMS.has(sId)) {
          MEMORY.genre_repairs[genre] = MEMORY.genre_repairs[genre] || {};
          MEMORY.genre_repairs[genre][sId] = (MEMORY.genre_repairs[genre][sId] || 0) + 1;
        } else {
          MEMORY.product_repairs[pKey] = MEMORY.product_repairs[pKey] || {};
          MEMORY.product_repairs[pKey][sId] = (MEMORY.product_repairs[pKey][sId] || 0) + 1;
        }
        if (op.rotate_angle) {
          MEMORY.product_retired_angles[pKey] = MEMORY.product_retired_angles[pKey] || [];
          if (!MEMORY.product_retired_angles[pKey].includes(angleId)) {
            MEMORY.product_retired_angles[pKey].push(angleId);
          }
        }
      }
      if (Math.abs(pacingShift) > 0.001) {
        const cur = Number((MEMORY.genre_pacing_delta || {})[genre] || 0);
        MEMORY.genre_pacing_delta[genre] = Math.max(-2.4, Math.min(1.0, Number((cur + pacingShift).toFixed(2))));
      }
      if (customRule || (note && !syms.length && !isWin)) {
        MEMORY.custom_rules.push({
          product,
          genre,
          note,
          rule: customRule || ('Apply production lesson: ' + note),
        });
      }
      if (isWin) {
        MEMORY.winning_exemplars.push({ product, genre, angle: angleId, note });
      }

      saveMemory(MEMORY);
      document.querySelectorAll('.symptom-chip.selected').forEach((c) => c.classList.remove('selected'));
      document.getElementById('fLearnNote').value = '';
      document.getElementById('fCustomRule').value = '';
      compileStudio();
      showToast('Generation #' + (MEMORY.generation_count + 1) + ' へプロンプトが進化しました');
    });

    document.getElementById('resetMemBtn').addEventListener('click', () => {
      MEMORY = defaultMemory();
      saveMemory(MEMORY);
      compileStudio();
      showToast('学習メモリーを初期状態に戻しました');
    });

    document.getElementById('exportMemBtn').addEventListener('click', () => {
      const blob = new Blob([JSON.stringify(MEMORY, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'prompt_memory.json';
      a.click();
      URL.revokeObjectURL(a.href);
    });

    document.getElementById('importMemInput').addEventListener('change', (ev) => {
      const f = ev.target.files && ev.target.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          MEMORY = Object.assign(defaultMemory(), JSON.parse(String(reader.result)));
          saveMemory(MEMORY);
          compileStudio();
          showToast('学習メモリーJSONを読み込みました');
        } catch {
          showToast('JSONファイルの形式が不正です');
        }
      };
      reader.readAsText(f);
    });

    ['fProduct', 'fBrand', 'fGenre', 'fAngle', 'fMode', 'fPersona', 'fOffer', 'fOfferText', 'fPain', 'fSurprise', 'fBenefit', 'fSpec'].forEach((id) => {
      const el = document.getElementById(id);
      el.addEventListener('input', compileStudio);
      el.addEventListener('change', compileStudio);
    });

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

    document.querySelectorAll('[data-copy-target]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const target = document.getElementById(btn.getAttribute('data-copy-target'));
        if (target) copyText(target.textContent, 'コピーしました');
      });
    });
    document.getElementById('copyMasterTopBtn').onclick = () => copyText(document.getElementById('preMaster').textContent, 'Muse一括実行文をコピーしました');
    document.getElementById('copyActiveMasterBtn').onclick = () => copyText(document.getElementById('preMaster').textContent, 'Muse一括実行文をコピーしました');
    document.getElementById('rawLlmsBtn').href = PUBLIC_BASE + '/llms.txt';

    document.getElementById('preSpaceInstall').textContent =
      PUBLIC_BASE + '/muse/SPACE_APP.md と ' + PUBLIC_BASE + '/data/muse2_prompt_brain.v1.json を読み、私のMuse内にピン留めできる自己進化型ミニアプリ（Space）『TikTok Shop Muse 2 Studio v6.1』を作成してください。①商材画像（大文字 @Image1 / @Image2）ロックと252本勝ちDB×6訴求アングル設計、②実測8原則（5-Beat単一段落のMuse Image 2 2Kキーフレーム＋reference_imagesモード・ショット内セリフ帰属・画角2段階ジャンプHard cut・BGM/焼き込み字幕オフのMuse Video 2プロンプト）コンパイラ＆直接生成、③生成直後の自動自己検品＆リテイク、④制作ごとのワンクリック欠陥/勝ち学習メモリー（次回プロンプトへの修正パッチ・発話文字数上限・カット数・勝ちアングル自動反映）を備えたワークベンチUIにしてください。';

    document.getElementById('preQuickChat').textContent =
      PUBLIC_BASE + '/llms.txt を読み、添付した商品写真を大文字 @Image1 としてロックして TikTok Shop 動画を生成してください。商材：【商品名またはURL】／実測8原則（5-Beat単一段落のMuse Image 2 2Kキーフレーム3枚 → reference_imagesモード＆ショット内セリフ帰属＆BGMオフのMuse Video 2マルチショット動画3本）で生成し、生成直後にラベル崩れ・モーフ・指の違和感・語尾切れを自己検品して必要なら自動修正リテイクしてから提出してください。';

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

    compileStudio();
    selectDoc('llms');
  </script>
</body>
</html>`;

fs.writeFileSync(path.join(DIST_DIR, 'index.html'), html, 'utf8');

const sizeKb = (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1);
const llmsKb = (Buffer.byteLength(expandedLlms, 'utf8') / 1024).toFixed(1);
console.log(`Built dist/ successfully (BASE_URL=${BASE_URL})`);
console.log(`- index.html (Muse 2 Self-Learning Studio v6.1): ${sizeKb} KB`);
console.log(`- llms.txt: ${llmsKb} KB`);
console.log(`- DB videos: ${compactDb.length}, Repair operators: ${Object.keys(promptBrain.repair_operators).length}`);
