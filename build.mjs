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

fs.rmSync(DIST_DIR, { recursive: true, force: true });
copyDir(CONTENT_DIR, DIST_DIR);
fs.writeFileSync(path.join(DIST_DIR, '.nojekyll'), '');

const rawLlms = readContent('llms.txt');
const expandedLlms = rawLlms.replace(
  /`\.\/((?:core|skills|scripts|data|cases|index|templates|patterns|muse)\/[^`]+)`/g,
  (_, p) => `\`${BASE_URL}/${p}\``
);
fs.writeFileSync(path.join(DIST_DIR, 'llms.txt'), expandedLlms, 'utf8');

const DOCS = [
  { id: 'case-golden-plan', group: '基本の使い方と実例', title: '良い指示文と悪い指示文の比較・実例集', path: 'cases/golden-plan-example.md', badge: '実例', raw: readContent('cases/golden-plan-example.md') },
  { id: 'core-00', group: '基本の使い方と実例', title: '売れる動画の基本ルールと薬機法の注意点', path: 'core/00-os-principles.md', badge: '基本', raw: readContent('core/00-os-principles.md') },
  { id: 'winning-db-guide', group: '基本の使い方と実例', title: '伸びている実演動画252本の共通パターン', path: 'index/winning-db-guide.md', badge: '分析', raw: readContent('index/winning-db-guide.md') },
  { id: 'skill-01', group: '商品の調べ方・投稿後の見直し', title: '商品説明や口コミから魅力を見つける手順', path: 'skills/01-onboarding.md', badge: '調べ方', raw: readContent('skills/01-onboarding.md') },
  { id: 'skill-07', group: '商品の調べ方・投稿後の見直し', title: '投稿したあとの再生数・売上の見直し方', path: 'skills/07-post-pdca.md', badge: '見直し', raw: readContent('skills/07-post-pdca.md') },
  { id: 'muse-space', group: 'Muse連携ガイド', title: 'Museの中に専用ツールを作る手順', path: 'muse/SPACE_APP.md', badge: '設定', raw: readContent('muse/SPACE_APP.md') },
  { id: 'muse-skill', group: 'Muse連携ガイド', title: 'Museでの自動チェックと作り直しの仕組み', path: 'muse/SKILL.md', badge: '仕組み', raw: readContent('muse/SKILL.md') },
  { id: 'llms', group: 'システム設定データ（開発・AI用）', title: 'AI読み込み用の全体設定テキスト', path: 'llms.txt', badge: 'AI用', raw: expandedLlms },
  { id: 'cases-db', group: 'システム設定データ（開発・AI用）', title: '初期登録されている商品データ一覧', path: 'data/cases_db.v1.json', badge: 'データ', raw: '```json\n' + readContent('data/cases_db.v1.json') + '\n```' },
  { id: 'research-brain', group: 'システム設定データ（開発・AI用）', title: '容器や商品の種類ごとの撮影ルール辞書', path: 'data/auto_research_brain.v1.json', badge: '辞書', raw: '```json\n' + readContent('data/auto_research_brain.v1.json') + '\n```' },
  { id: 'ugc-brain', group: 'システム設定データ（開発・AI用）', title: '売れる動画の構成ルール辞書（各カットの役割と見せ方）', path: 'data/ugc_structure_brain.v1.json', badge: '辞書', raw: '```json\n' + readContent('data/ugc_structure_brain.v1.json') + '\n```' },
  { id: 'prompt-brain', group: 'システム設定データ（開発・AI用）', title: 'よくある映像の崩れと直し方の辞書', path: 'data/muse2_prompt_brain.v1.json', badge: '辞書', raw: '```json\n' + readContent('data/muse2_prompt_brain.v1.json') + '\n```' },
  { id: 'script-muse-studio', group: 'システム設定データ（開発・AI用）', title: '自動チェック・指示文作成プログラム', path: 'scripts/muse_studio.py', badge: 'コード', raw: '```python\n' + readContent('scripts/muse_studio.py') + '\n```' },
];

const rawVideosDb = JSON.parse(readContent('data/winning_videos_100.json')).videos;
const rawStructIdx = JSON.parse(readContent('data/structure_index.v1.json')).rows;
const proofProfiles = JSON.parse(readContent('data/proof_profiles.v1.json')).profiles;
const promptBrain = JSON.parse(readContent('data/muse2_prompt_brain.v1.json'));
const researchBrain = JSON.parse(readContent('data/auto_research_brain.v1.json'));
const ugcBrain = JSON.parse(readContent('data/ugc_structure_brain.v1.json'));
const builtinCasesDb = JSON.parse(readContent('data/cases_db.v1.json')).cases;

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
  researchBrain,
  ugcBrain,
  builtinCases: builtinCasesDb,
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
  --color-warn: oklch(52.0% 0.145 72);
  --color-warn-soft: oklch(95.5% 0.028 78);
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
  <title>Muse 2 Auto-Research & Self-Learning Studio — OS v7.4</title>
  <meta name="description" content="商品名やURL・原文を登録するだけで自動リサーチ→案件データベース保存→選ぶだけで18項目監査済みの台本とMuse Image 2 / Muse Video 2実測プロンプトが出力・進化するスタジオ" />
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
      max-width: 1400px;
      margin: 0 auto;
      padding: 16px 20px 8px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      flex-wrap: wrap;
    }
    .brand-cluster { display: flex; align-items: center; gap: 10px; }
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

    .top-actions { display: flex; align-items: center; gap: 8px; }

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
      .btn:hover:not(:disabled) { background: var(--color-surface-2); }
    }
    .btn:active:not(:disabled) { transform: translateY(1px); }
    .btn:disabled { opacity: 0.45; cursor: not-allowed; }

    .btn-primary {
      background: var(--color-accent);
      border-color: var(--color-accent);
      color: var(--color-accent-ink);
    }
    @media (hover: hover) {
      .btn-primary:hover:not(:disabled) {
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
      .btn-ink:hover:not(:disabled) { background: var(--color-ink-2); border-color: var(--color-ink-2); }
    }
    .btn-compact {
      height: 36px;
      padding: 0 12px;
      font-size: 12.5px;
      border-radius: var(--radius-sm);
    }

    .container {
      max-width: 1400px;
      margin: 0 auto;
      padding: 12px 20px 56px;
    }

    .studio-intro {
      display: grid;
      grid-template-columns: 1.2fr 1fr;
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
      font-size: clamp(1.55rem, 2.3vw, 2.15rem);
      font-weight: 700;
      line-height: 1.22;
      letter-spacing: -0.03em;
      margin: 0;
    }
    .studio-intro p {
      margin: 0;
      color: var(--color-ink-2);
      font-size: 14px;
      max-width: 66ch;
    }

    .view { display: none; }
    .view.active { display: block; }

    .workbench {
      display: grid;
      grid-template-columns: minmax(380px, 490px) minmax(0, 1fr);
      gap: 24px;
      align-items: start;
    }
    @media (max-width: 1040px) {
      .workbench { grid-template-columns: 1fr; }
    }

    .panel {
      background: var(--color-surface);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-md);
      padding: 20px;
    }
    .panel + .panel { margin-top: 18px; }
    .panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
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

    .research-drawer {
      display: none;
      padding: 16px;
      margin-bottom: 16px;
      background: var(--color-accent-soft);
      border: 1px solid var(--color-accent);
      border-radius: var(--radius-md);
    }
    .research-drawer.open { display: block; }
    .drawer-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 10px;
    }
    .drawer-title { font-weight: 700; font-size: 14px; color: var(--color-ink); }
    .research-status {
      font-size: 12.5px;
      padding: 8px 10px;
      border-radius: var(--radius-sm);
      background: var(--color-surface);
      border: 1px solid var(--color-rule);
      color: var(--color-ink-2);
      margin-top: 10px;
      display: none;
    }
    .research-status.show { display: block; }

    .dossier-card {
      padding: 14px;
      border-radius: var(--radius-sm);
      background: var(--color-paper);
      border: 1px solid var(--color-rule);
      margin-bottom: 16px;
      font-size: 12.8px;
    }
    .dossier-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 8px;
    }
    .status-pill {
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: var(--radius-pill);
      background: var(--color-ok-soft);
      border: 1px solid var(--color-ok);
      color: var(--color-ink);
    }
    .status-pill.is-hypo {
      background: var(--color-warn-soft);
      border-color: var(--color-warn);
    }
    .dossier-row { margin-top: 6px; color: var(--color-ink-2); line-height: 1.5; }
    .dossier-row strong { color: var(--color-ink); }

    .episode-card {
      padding: 14px;
      border-radius: var(--radius-sm);
      background: var(--color-surface-2);
      border: 1px solid var(--color-rule-strong);
      margin-bottom: 14px;
      font-size: 13px;
    }
    .episode-meta { font-size: 12px; color: var(--color-ink-2); margin-bottom: 8px; line-height: 1.5; }
    .episode-lines { margin: 0; padding-left: 18px; color: var(--color-ink); font-size: 13px; line-height: 1.55; }
    .episode-lines li + li { margin-top: 4px; }

    details.adv-box {
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
      background: var(--color-paper);
      padding: 10px 12px;
      margin-bottom: 12px;
    }
    details.adv-box summary {
      cursor: pointer;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--color-ink-2);
    }
    .adv-inner { padding-top: 12px; margin-top: 10px; border-top: 1px solid var(--color-rule); }

    .preset-bar { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
    .symptom-chip {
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
      .symptom-chip:hover { background: var(--color-surface-2); color: var(--color-ink); }
    }
    .symptom-chip.selected {
      background: var(--color-accent-soft);
      border-color: var(--color-accent);
      color: var(--color-ink);
      font-weight: 600;
    }
    .symptom-chip.win-chip.selected {
      background: var(--color-ok-soft);
      border-color: var(--color-ok);
    }

    .field-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    @media (max-width: 520px) { .field-grid-2 { grid-template-columns: 1fr; } }
    .field { margin-bottom: 12px; }
    .field-label { display: block; font-size: 12.8px; font-weight: 600; color: var(--color-ink); margin-bottom: 5px; }
    .field-note { font-size: 11.5px; color: var(--color-muted); margin-top: 4px; }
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
    .textarea { padding: 10px 12px; min-height: 68px; resize: vertical; line-height: 1.5; }
    .input:focus, .select:focus, .textarea:focus {
      outline: 2px solid var(--color-focus);
      border-color: var(--color-ink-2);
    }

    .guard-banner {
      display: flex;
      align-items: flex-start;
      gap: 10px;
      padding: 11px 13px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--color-ok);
      background: var(--color-ok-soft);
      color: var(--color-ink);
      font-size: 12.5px;
      line-height: 1.5;
      margin-top: 6px;
    }
    .guard-banner.is-error { border-color: var(--color-error); background: var(--color-error-soft); }
    .guard-banner.is-warn { border-color: var(--color-warn); background: var(--color-warn-soft); }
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
    .guard-banner.is-warn .guard-tag { background: var(--color-warn); }

    .metrics-strip {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 14px;
      font-variant-numeric: tabular-nums;
    }
    @media (max-width: 720px) { .metrics-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    .metric-box {
      padding: 10px 12px;
      background: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
    }
    .metric-k { font-size: 11.5px; color: var(--color-muted); }
    .metric-v { font-family: var(--font-display); font-size: 16px; font-weight: 700; color: var(--color-ink); margin-top: 2px; }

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
    .active-rule-pills { display: flex; flex-wrap: wrap; gap: 6px; }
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

    .flow-box {
      padding: 12px 14px;
      background: var(--color-surface);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
      margin-bottom: 12px;
      font-size: 13px;
    }
    .flow-head { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
    .flow-title { margin: 0; font-weight: 600; font-size: 12.5px; color: var(--color-ink-2); }
    .flow-score { font-weight: 600; font-size: 12.5px; padding: 1px 8px; border-radius: 4px; background: var(--color-ok-soft); color: var(--color-ok); font-variant-numeric: tabular-nums; }
    .flow-score.is-warn { background: var(--color-warn-soft); color: var(--color-warn); }
    .flow-claim { margin: 0 0 8px; color: var(--color-ink-2); line-height: 1.5; }
    .flow-list { margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 8px; }
    .flow-clip { padding-top: 8px; border-top: 1px solid var(--color-rule); }
    .flow-clip:first-child { border-top: 0; padding-top: 0; }
    .flow-clip-head { font-weight: 600; color: var(--color-ink); margin-bottom: 4px; }
    .flow-shots { margin: 0; padding-left: 18px; color: var(--color-ink-2); line-height: 1.55; }
    .flow-time { font-variant-numeric: tabular-nums; color: var(--color-muted); margin-right: 6px; }
    .flow-say { color: var(--color-ink); }
    .flow-silent { color: var(--color-accent); font-weight: 600; }
    .flow-checks { margin: 10px 0 0; padding: 8px 0 0; border-top: 1px solid var(--color-rule); list-style: none; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 4px 12px; }
    @media (max-width: 720px) { .flow-checks { grid-template-columns: minmax(0, 1fr); } }
    .flow-checks li { line-height: 1.5; color: var(--color-ink-2); }
    .flow-note { margin: 8px 0 0; font-size: 12px; color: var(--color-muted); line-height: 1.5; }
    .flow-mark { display: inline-block; min-width: 3.2em; font-weight: 600; margin-right: 4px; }
    .flow-checks li.is-ok .flow-mark { color: var(--color-ok); }
    .flow-checks li.is-ng .flow-mark { color: var(--color-warn); }

    .db-match-box {
      padding: 12px 14px;
      background: var(--color-paper);
      border: 1px solid var(--color-rule);
      border-radius: var(--radius-sm);
      margin-bottom: 16px;
      font-size: 13px;
    }
    .db-match-title { font-weight: 600; font-size: 12.5px; color: var(--color-ink-2); margin-bottom: 8px; }
    .db-ref-list { display: flex; flex-direction: column; gap: 6px; font-variant-numeric: tabular-nums; }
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
    .prompt-label { font-family: var(--font-mono); font-size: 12.5px; font-weight: 600; color: var(--color-ink); }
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

    .spaces-layout { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 24px; align-items: start; }
    @media (max-width: 960px) { .spaces-layout { grid-template-columns: 1fr; } }
    .step-list { margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 10px; }
    .notice-bar {
      padding: 14px 16px;
      border: 1px solid var(--color-rule-strong);
      border-radius: var(--radius-sm);
      background: var(--color-paper);
      font-size: 13.5px;
      color: var(--color-ink-2);
      margin-top: 16px;
    }

    .docs-grid { display: grid; grid-template-columns: 280px minmax(0, 1fr); gap: 24px; align-items: start; }
    @media (max-width: 920px) { .docs-grid { grid-template-columns: 1fr; } }
    .doc-nav-group { font-size: 11.5px; font-weight: 700; color: var(--color-muted); margin: 14px 0 6px; }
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
      max-width: 1400px;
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
      <span class="brand-ver" id="topGenBadge">登録商品 2件</span>
    </div>

    <nav class="nav-pill" role="tablist" aria-label="画面の切り替え">
      <button class="nav-tab" role="tab" aria-selected="true" data-view="view-studio">動画の指示文を作る</button>
      <button class="nav-tab" role="tab" aria-selected="false" data-view="view-spaces">Museに専用ツールを追加</button>
      <button class="nav-tab" role="tab" aria-selected="false" data-view="view-docs">使い方・制作ルール</button>
    </nav>

    <div class="top-actions">
      <a class="btn btn-compact" id="rawLlmsBtn" target="_blank" rel="noopener" title="AI読み込み用の設定テキストを開く">AI読込用テキスト</a>
      <button class="btn btn-primary btn-compact" style="border-radius:var(--radius-pill);height:38px;padding:0 16px;" id="copyMasterTopBtn">Muse用の指示文をコピー</button>
    </div>
  </header>

  <main class="container">
    <section id="view-studio" class="view active">
      <div class="studio-intro">
        <h1>商品名や説明文を入れるだけで、台本と動画作成用の指示文がすぐ揃う。</h1>
        <p>
          商品ページの文章や口コミを貼り付けると、商品の特徴や避けるべき表現を自動で整理して保存します。容器の形や使い方に合った映像の指示と、セリフの長さに合わせた秒数割りを自動で作るため、初めてでも迷わず <code>Meta Muse</code> で TikTok Shop 用の動画を作れます。
        </p>
      </div>

      <div class="workbench">
        <div>
          <div class="panel">
            <div class="panel-head">
              <h2 class="panel-title">① 商品を選ぶ・新しく登録する</h2>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <button type="button" class="btn btn-primary btn-compact" id="toggleNewCaseBtn">＋ 商品を追加</button>
                <button type="button" class="btn btn-compact" id="exportCasesBtn">追加した商品を保存</button>
                <label class="btn btn-compact" style="cursor:pointer;margin:0;">
                  ファイル読込<input type="file" id="importCasesInput" accept=".json" style="display:none;" />
                </label>
              </div>
            </div>

            <div class="research-drawer" id="researchDrawer" aria-label="新しい商品の登録">
              <div class="drawer-head">
                <span class="drawer-title">新しい商品を登録する</span>
                <button type="button" class="btn btn-compact" style="height:28px;padding:0 10px;" id="closeDrawerBtn">閉じる</button>
              </div>

              <div class="field">
                <label class="field-label" for="rProductInput">商品名（通販サイトの長い商品タイトルのままでもOK）</label>
                <input class="input" id="rProductInput" type="text" placeholder="例：LUMI クレンジングバーム / Anker モバイルバッテリー" />
              </div>

              <div class="field">
                <label class="field-label" for="rUrlInput">商品ページのURL（任意）</label>
                <input class="input" id="rUrlInput" type="url" placeholder="https://..." />
                <div class="field-note">※一般公開されているページのみ本文を自動で読み取ります。ログインが必要なページや読み込めないサイトの場合は、下の欄に説明文を貼り付けてください。</div>
              </div>

              <div class="field">
                <label class="field-label" for="rRawInput">商品の説明文や口コミ（ここへの貼り付けだけでも登録できます）</label>
                <textarea class="textarea" id="rRawInput" placeholder="商品ページの紹介文や購入者のレビューをそのまま貼り付けてください。書かれている事実だけをもとに台本を作ります。"></textarea>
              </div>

              <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <button type="button" class="btn btn-primary" style="flex:1;" id="runAutoResearchBtn">内容を整理して登録する</button>
                <button type="button" class="btn btn-ink btn-compact" style="height:44px;" id="copyMuseResearchBtn">Museで商品情報を調べる</button>
              </div>

              <div class="research-status" id="researchStatusBox" role="status" aria-live="polite"></div>

              <details class="adv-box" style="margin-top:10px;margin-bottom:0;background:var(--color-surface);">
                <summary>Museで調べた結果を貼り付けて登録する</summary>
                <div class="adv-inner">
                  <textarea class="textarea" id="rMuseJsonPaste" placeholder="「Museで商品情報を調べる」でコピーした文章をMuseに貼り、返ってきた結果をそのままここへ貼り付けてください"></textarea>
                  <button type="button" class="btn btn-ink btn-compact" style="margin-top:8px;width:100%;" id="importMuseJsonBtn">内容を確認して登録する</button>
                </div>
              </details>
            </div>

            <div class="field">
              <label class="field-label" for="fCaseSelect">登録済みの商品を選ぶ</label>
              <select class="select" id="fCaseSelect"></select>
            </div>

            <div class="dossier-card" id="caseDossierCard">
              <div class="dossier-top">
                <strong id="dosTitle">KINUI カームセブン</strong>
                <span class="status-pill" id="dosStatusPill">確認済み</span>
              </div>
              <div class="dossier-row"><strong>容器と使い方：</strong><span id="dosContainer"></span></div>
              <div class="dossier-row"><strong>価格と内容量：</strong><span id="dosFacts"></span></div>
              <div class="dossier-row"><strong>気をつけること：</strong><span id="dosCaution"></span></div>
              <div class="dossier-row" id="dosEvidenceWrap"><strong>もとになった情報：</strong><span id="dosEvidence"></span></div>
            </div>

            <div class="field">
              <label class="field-label" for="fAngle">動画の切り口を選ぶ</label>
              <select class="select" id="fAngle"></select>
            </div>

            <div class="episode-card" id="episodePreviewCard">
              <div class="episode-meta" id="epMetaText"></div>
              <ol class="episode-lines" id="epLinesList"></ol>
            </div>

            <details class="adv-box">
              <summary>動画の長さ・映り方・セリフを細かく調整する</summary>
              <div class="adv-inner">
                <div class="field-grid-2">
                  <div class="field">
                    <label class="field-label" for="fMode">動画の長さと作り方</label>
                    <select class="select" id="fMode">
                      <option value="pro_3clip">しっかり見せる：6秒×3本（計18秒・おすすめ）</option>
                      <option value="fast_1clip">まとめて作る：16秒1本（4カット構成）</option>
                    </select>
                  </div>
                  <div class="field">
                    <label class="field-label" for="fPersona">人物の映り方</label>
                    <select class="select" id="fPersona">
                      <option value="faceless_hand">顔出しなし・手元のみ（標準）</option>
                      <option value="ugc_creator">人物あり＋手元のアップ</option>
                    </select>
                  </div>
                </div>

                <div class="field-grid-2">
                  <div class="field">
                    <label class="field-label" for="fOffer">セールや特典の案内</label>
                    <select class="select" id="fOffer">
                      <option value="none">なし（通常の紹介）</option>
                      <option value="verified_sale">あり（確認済みのセール・特典）</option>
                    </select>
                  </div>
                  <div class="field">
                    <label class="field-label" for="fOfferText">セール・特典の内容</label>
                    <input class="input" id="fOfferText" type="text" placeholder="商品ページで確認できる特典や割引の内容" />
                  </div>
                </div>

                <div class="field">
                  <label class="field-label" for="fLine1">前半（0〜6秒）のセリフを書き換える</label>
                  <input class="input" id="fLine1" type="text" placeholder="空欄のままなら自動で作ったセリフを使います" />
                </div>
                <div class="field">
                  <label class="field-label" for="fLine2">中盤（6〜12秒）のセリフを書き換える</label>
                  <input class="input" id="fLine2" type="text" placeholder="空欄のままなら自動で作ったセリフを使います" />
                </div>
                <div class="field">
                  <label class="field-label" for="fLine3">後半（12〜18秒）のセリフを書き換える</label>
                  <input class="input" id="fLine3" type="text" placeholder="空欄のままなら自動で作ったセリフを使います" />
                </div>
              </div>
            </details>

            <div id="guardBanner" class="guard-banner" role="status" aria-live="polite">
              <span class="guard-tag" id="guardTag">チェックOK</span>
              <div id="guardMsg">誇大表現や事実と違う内容がないか確認済みです。このままコピーして使えます。</div>
            </div>
          </div>

          <!-- PERSISTENT LEARNING LOOP PANEL -->
          <div class="panel">
            <div class="panel-head">
              <h2 class="panel-title">③ 動画を作ったあとの改善メモ</h2>
              <div style="display:flex;gap:6px;">
                <button type="button" class="btn btn-compact" id="exportMemBtn">改善履歴を保存</button>
                <label class="btn btn-compact" style="cursor:pointer;margin:0;">
                  読込<input type="file" id="importMemInput" accept=".json" style="display:none;" />
                </label>
              </div>
            </div>

            <div class="field">
              <span class="field-label">作った動画で気になった点、または好評だった結果を選ぶ</span>
              <div class="preset-bar" id="symptomChips">
                <button type="button" class="symptom-chip" data-sym="label_warped">商品の文字やロゴが崩れた</button>
                <button type="button" class="symptom-chip" data-sym="product_shape_drift">途中で容器の形が変わった</button>
                <button type="button" class="symptom-chip" data-sym="cut_morphed">場面の切り替わりがぐにゃっと変形した</button>
                <button type="button" class="symptom-chip" data-sym="hand_finger_artifact">指や手の動きが不自然</button>
                <button type="button" class="symptom-chip" data-sym="liquid_physics_fake">質感が作り物っぽい</button>
                <button type="button" class="symptom-chip" data-sym="voice_cut_off">セリフの最後が途切れた</button>
                <button type="button" class="symptom-chip" data-sym="unwanted_bgm_or_noise">勝手に音楽が入った</button>
                <button type="button" class="symptom-chip" data-sym="low_hook_stop_rate">2日たっても再生が伸びない</button>
                <button type="button" class="symptom-chip" data-sym="low_cart_ctr_or_gmv">再生されるが購入につながらない</button>
                <button type="button" class="symptom-chip win-chip" data-sym="__WIN__">よく売れた・反応が良かった（この型を残す）</button>
              </div>
            </div>

            <div class="field">
              <label class="field-label" for="fLearnNote">気づいたことのメモ（「問題なし」と書いても不具合として扱われません）</label>
              <input class="input" id="fLearnNote" type="text" placeholder="例：容器を回すと文字がぼやけた／正面のまま見せるのが一番きれいだった" />
            </div>

            <div class="field">
              <label class="field-label" for="fCustomRule">次回からこの商品に毎回追加したい英語の指示（任意・上級者向け）</label>
              <input class="input" id="fCustomRule" type="text" placeholder="例：Hold container upright facing camera within 10 degrees." />
            </div>

            <button type="button" class="btn btn-primary" style="width:100%;" id="applyLearnBtn">この内容を反映して指示文を調整する</button>
          </div>
        </div>

        <!-- RIGHT COLUMN -->
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">② 出来上がった指示文（<span id="genTitleNum">初期設定</span>）</h2>
            <button type="button" class="btn btn-primary btn-compact" id="copyActiveMasterBtn">Muse用の指示文をコピー</button>
          </div>

          <div class="metrics-strip">
            <div class="metric-box">
              <div class="metric-k">動画の長さ・カット数</div>
              <div class="metric-v" id="mShots">18秒・9カット</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">話す速さの目安</div>
              <div class="metric-v" id="mDensity">最大 7.8文字/秒</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">内容チェック</div>
              <div class="metric-v" id="mAudit">問題なし</div>
            </div>
            <div class="metric-box">
              <div class="metric-k">容器・商品の種類</div>
              <div class="metric-v" id="mContainerTag">スポイト式ボトル</div>
            </div>
          </div>

          <section class="flow-box" id="flowBox" aria-labelledby="flowBoxTitle" hidden>
            <div class="flow-head">
              <h3 class="flow-title" id="flowBoxTitle">動画の流れ（セリフに合わせて、各カットで見せるものを決めています）</h3>
              <span class="flow-score" id="mStructure">構成チェック</span>
            </div>
            <p class="flow-claim" id="flowClaim"></p>
            <p class="flow-note" id="flowMoa"></p>
            <ol class="flow-list" id="flowList"></ol>
            <ul class="flow-checks" id="flowChecks" aria-label="構成チェックの内訳"></ul>
            <p class="flow-note">構成チェックは、セリフの言葉の形から自動で判定した目安です。最後は台本を読んで確かめてください。</p>
          </section>

          <div class="learned-strip" id="learnedStrip">
            <div class="learned-strip-head">
              <span id="learnedHeaderTitle">自動で反映されている崩れ防止ルール</span>
              <button type="button" class="btn btn-compact" style="height:28px;padding:0 10px;font-size:11.5px;" id="resetMemBtn">調整を初期状態に戻す</button>
            </div>
            <div class="active-rule-pills" id="activeRulePills"></div>
          </div>

          <div class="db-match-box">
            <div class="db-match-title" id="dbMatchHeader">伸びている実演動画の見せ方を参考にしています</div>
            <div class="db-ref-list" id="dbMatchList"></div>
          </div>

          <div class="sub-tabs" role="tablist" aria-label="出力の切り替え">
            <button type="button" class="sub-tab" role="tab" aria-selected="true" data-out="out-master">1. まとめてMuseに貼る（一番かんたん）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-image2">2. 画像を1枚ずつ作る（Muse Image 2）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-video2">3. 動画を1本ずつ作る（Muse Video 2）</button>
            <button type="button" class="sub-tab" role="tab" aria-selected="false" data-out="out-tiktok">4. 投稿用の文章・連携データ</button>
          </div>

          <div id="out-master" class="out-pane active">
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">Meta Muse に商品の実物写真を1枚添付して、下の文章をそのまま貼り付けてください</span>
                <button type="button" class="btn btn-ink btn-compact" id="copyPreMasterBtn" data-copy-target="preMaster">コピー</button>
              </div>
              <pre class="prompt-pre" id="preMaster"></pre>
            </div>
          </div>

          <div id="out-image2" class="out-pane"><div id="image2Cards"></div></div>
          <div id="out-video2" class="out-pane"><div id="video2Cards"></div></div>

          <div id="out-tiktok" class="out-pane">
            <div class="prompt-block">
              <div class="prompt-head">
                <span class="prompt-label">TikTok投稿用のセリフ控えとハッシュタグ</span>
                <button type="button" class="btn btn-ink btn-compact" id="copyPreTiktokBtn" data-copy-target="preTiktok">コピー</button>
              </div>
              <pre class="prompt-pre" id="preTiktok"></pre>
            </div>
            <details class="adv-box" style="margin-top:12px;margin-bottom:0;">
              <summary>システム連携用データ（開発者向け）</summary>
              <div class="adv-inner">
                <div class="prompt-block" style="margin-bottom:0;">
                  <div class="prompt-head">
                    <span class="prompt-label">API連携・自動処理用データ</span>
                    <button type="button" class="btn btn-compact" id="copyPreApiBtn" data-copy-target="preApiJson">データをコピー</button>
                  </div>
                  <pre class="prompt-pre" id="preApiJson"></pre>
                </div>
              </div>
            </details>
          </div>
        </div>
      </div>
    </section>

    <section id="view-spaces" class="view">
      <div class="studio-intro">
        <h1>Meta Muse の中に、いつでも使える商品動画作成ツールを追加する。</h1>
        <p>
          下の文章をコピーして Meta Muse に貼り付けるだけで、商品名やURLの入力から特徴の整理、画像・動画の作成、出来上がりのチェックまで進められる専用ツールをサイドバーに固定できます。
        </p>
      </div>

      <div class="spaces-layout">
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Museの中に専用ツールを作るための指示文</h2>
            <button type="button" class="btn btn-primary btn-compact" data-copy-target="preSpaceInstall">指示文をコピー</button>
          </div>
          <pre class="prompt-pre" id="preSpaceInstall"></pre>
          <div class="notice-bar">
            <strong>データの保存とチームでの共有について：</strong>
            この画面で追加した商品は、お使いのブラウザ内に保存されます。チームメンバーに共有するときは、左上の「追加した商品を保存」でファイルを書き出し、相手の画面の「ファイル読込」から読み込んでください。
          </div>
        </div>

        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">専用ツールを作らず、今のチャットですぐ1本作るための指示文</h2>
            <button type="button" class="btn btn-ink btn-compact" data-copy-target="preQuickChat">指示文をコピー</button>
          </div>
          <pre class="prompt-pre" id="preQuickChat"></pre>
        </div>
      </div>
    </section>

    <section id="view-docs" class="view">
      <div class="docs-grid">
        <aside class="panel" id="docSidebar"></aside>
        <article class="panel">
          <div class="panel-head">
            <span class="mono-tag" id="docPathLabel">良い指示文と悪い指示文の比較・実例集</span>
            <div style="display:flex;gap:8px;">
              <button type="button" class="btn btn-compact" id="copyDocRawBtn">文章をコピー</button>
              <a class="btn btn-compact" id="openDocRawLink" target="_blank" rel="noopener">元ファイルを開く</a>
            </div>
          </div>
          <div class="md-render" id="docRender"></div>
        </article>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <span>MUSE 2 SHOP STUDIO｜TikTok Shop 動画作成サポートツール</span>
    <span>商品の事実をもとに台本と画像・動画の指示文を作成</span>
  </footer>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script id="os-payload" type="application/json">${safeJson}</script>
  <script>
    const DATA = JSON.parse(document.getElementById('os-payload').textContent);
    const BRAIN = DATA.brain;
    const RBRAIN = DATA.researchBrain;
    const UBRAIN = DATA.ugcBrain;
    const OPS = BRAIN.repair_operators;
    const MEM_STORAGE_KEY = 'muse2_prompt_memory_v72';
    const USER_CASES_STORAGE_KEY = 'muse2_user_cases_v72';
    const BT = String.fromCharCode(96);
    const FENCE = BT + BT + BT;

    const isLocal = location.hostname === 'localhost' || location.hostname === '127.0.0.1' || location.protocol === 'file:';
    const PUBLIC_BASE = isLocal ? DATA.baseUrl : (location.origin + location.pathname.replace(/\\/index\\.html$/, '').replace(/\\/+$/, ''));

    const GLOBAL_SYMPTOMS = new Set([
      'cut_morphed', 'hand_finger_artifact', 'liquid_physics_fake',
      'voice_cut_off', 'voice_too_slow_or_flat', 'unwanted_bgm_or_noise', 'stray_text_artifact',
    ]);

    const ANGLES = {
      skeptic_flip: { id: 'skeptic_flip', pattern: 'G04', label: '買う前の不安・思い込みが変わる切り口', lighting: 'Natural morning side-window daylight with slight mobile auto-exposure highlight roll-off on the sheer curtain edge, mixed with cool indoor apartment room bounce and honest ungraded color' },
      gap_surprise: { id: 'gap_surprise', pattern: 'G03', label: '見た目と実際の使い心地のギャップを見せる切り口', lighting: 'Crisp morning window daylight across an everyday lived-in counter with real contact shadow falloff, subtle mobile HDR shadow detail, and true-to-life ungraded color' },
      morning_pain: { id: 'morning_pain', pattern: 'G07', label: '日常のちょっとした困りごとを解決する切り口', lighting: 'Warm morning window sunlight raking across a lived-in Japanese home counter, natural shadow gradient, slight highlight clipping on bright window edges, and fine raw mobile sensor grain' },
      stop_regret: { id: 'stop_regret', pattern: 'G10', label: '一度やめて良さに気づき買い直した切り口', lighting: 'Late-afternoon slanting window light entering a lived-in Japanese apartment room mixed with warm indoor household bulb bounce, true ungraded mobile camera colors' },
      time_saving_hack: { id: 'time_saving_hack', pattern: 'G07', label: '忙しい時でも迷わずサッと使える切り口', lighting: 'Bright everyday window daylight mixed with practical indoor ceiling illumination, deep natural room clarity, and unretouched surface micro-detail' },
      sale_urgency: { id: 'sale_urgency', pattern: 'G23', label: '公式セール・特典がある時のお知らせ切り口', lighting: 'Direct natural window daylight highlighting the real package surface and active texture with honest mobile camera dynamic range' },
    };

    const PHARMA_RE = /治る|治す|治った|完治|消える|消えた|若返る|シワがなくなる|毛が生える|体臭が消える|加齢臭が消える|ニキビが治|毛穴が消|黒ずみが消|シミが消|肌荒れが治|皮膚病が治|貧血が治|痩せる|脂肪が燃える|病気が治|絶対|必ず|誰でも|一晩で|(効果|実感|満足|解決|改善)\\s*(100%|１００％)|(100%|１００％)\\s*(治|消|効|解決|改善|落ち)/;
    const DISCLAIMER_RE = /個人の感想です|個人差があります/;
    const OFFER_RE = /[0-9０-９一二三四五六七八九十百千万,，]+\\s*(?:円|銭)|一銭|[¥￥$＄]\\s*[0-9０-９,，]+|(?<![A-Za-z])[0-9０-９]+\\s*(?:yen|YEN|usd|USD|ドル)|(?:[0-9０-９一二三四五六七八九十百千万億,，]+)\\s*分の\\s*(?:[0-9０-９一二三四五六七八九十百千万億,，]+)(?![0-9０-９一二三四五六七八九十百千万億,，]|\\s*(?:ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|ml|mL|ML|Ml|l|L|ℓ|㍑|㎖|cc|㏄|kg|KG|Kg|㎏|g|G|㌘|mg|MG|Mg|㎎|cm|CM|㎝|㌢|mm|MM|㎜|m|M|㍍)(?![A-Za-z]))|[0-9０-９]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９]+\\s*の?(?:価格|値段|料金|金額|安さ)|[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:[%％]|パーセント|ﾊﾟｰｾﾝﾄ|percent|pct)\\s*(?:オフ|off|OFF|引き|割引|還元)|[0-9０-９一二三四五六七八九十]+\\s*割\\s*(?:引|引き|オフ|off|OFF|安)|セール|タイムセール|半額|はんがく|半値|割引|わりびき|値引き|ねびき|値下げ|ねさげ|バグ価格|激安|爆安|最安|格安|破格|特価|定価|通常価格|特別価格|限定価格|お試し価格|初回価格|キャンペーン価格|販売価格|お値段|ワンコイン|実質[0-9０-９無タ]|コスパ最強|お得|おとく|無料|むりょう|(?<![ァ-ヶー])タダ(?:で|です|だ|にな|同然|[。、！!？?\\s]|$)|ただで(?:もらえ|あげ|配|届|試|使)|無償|むしょう|(?<![0-9０-９,，.])[0０]\\s*円|フリーサンプル|プレゼント|贈呈|進呈|全員に(?:配布|配っ|あげ|もらえ|当た)|申し込(?:んで|み|む|め)|お代|おだい|代金|だいきん|お支払い?|おしはらい|いただきません|頂きません|払わなくて(?:いい|よい|OK|大丈夫)|(?:お金|おかね|費用|ひよう|料金|りょうきん|代金|だいきん|お代|おだい|支払い?|しはらい|送料|手数料|追加料金|負担|財布|さいふ)[^。！？!?\\n]{0,14}(?:かから(?:ない|ず)|かかりません|いら(?:ない|ず)|いりません|不要|必要(?:あり|な)|なし|無し|ゼロ|(?<![0-9０-９])[0０]|出さず|払わ)|(?:手出し|自己負担)(?:ゼロ|なし|(?<![0-9０-９])[0０])|返金|へんきん|払い戻し|(?:全額|ぜんがく|お金|おかね|代金|だいきん|お代|料金)[^。！？!?\\n]{0,12}(?:戻|もど|返|かえ)|お戻し|おもどし|お返し|おかえし|(?:気に入ら|合わな|満足でき)[^。！？!?\\n]{0,14}(?:戻|もど|返|かえ)|全額(?:返|保証|バック|戻)|保証|ほしょう|補償|返品|へんぴん|交換(?:無料|対応|保証|でき|いたし|しま)|無条件で?(?:返品|交換)|(?:無償|無料|新品[にと])交換|(?:故障|破損|不良|不具合|壊れ|こわれ)[^。！？!?\\n]{0,16}(?:新品|しんぴん|交換|こうかん|替え|かえ|お?届け|お?送り|発送|無償|無料)|新品を?(?:お?届け|お?送り|交換|発送)|クーリングオフ|リスクゼロ|ノーリスク|(?:無料|日間|[0-9０-９一二三四五六七八九十]+日)の?(?:お試し|トライアル)|お試し(?:期間|セット|キャンペーン)|特典|クーポン|おまけ|ノベルティ|キャッシュバック|ポイント(?:[0-9０-９]+倍|還元|バック|進呈|付与|付き)|送料(?:無料|込み|0円|負担なし|弊社負担)|手数料無料|セット割|まとめ買い割|[0-9０-９一二三]+個(?:買うと|購入で)|もう[1一](?:個|本|箱|袋|つ)(?:ついて|付いて|無料|おまけ|入っ)|期間限定|数量限定|初回限定|WEB限定|Web限定|オンライン限定|先着[0-9０-９一二三四五六七八九十]*|締め切り|締切|しめきり|打ち切り|[0-9０-９一二三四五六七八九十]+\\s*(?:個|本|点|台|枚|セット|名|名様)\\s*限定|限定\\s*[0-9０-９一二三四五六七八九十]+\\s*(?:個|本|点|台|枚|セット|名|名様)|(?:今週末|今月末|今週|今月|今日|きょう|本日|明日|あした|明後日|今夜|今晩|こんや|こんばん|年内|連休)(?:だけ|まで|限り|限定|で終了|中に終了|終了|で締|で打ち切|です[。！!？?\\s]*$)|[0-9０-９一二三四五六七八九十]+\\s*月\\s*[0-9０-９一二三四五六七八九十]+\\s*日\\s*まで|今(?:だけ|なら|週限り|月限り|日限り|すぐ買)|在庫|ざいこ|ラスト\\s*(?:[0-9０-９一二三四五六七八九十]+\\s*(?:個|本|点|台|枚|箱|袋|セット|名)?|ワン)|残り\\s*(?:[0-9０-９一二三四五六七八九十]+\\s*(?:日|日間|時間|分|秒|個|点|本|枚|箱|袋|セット|名|名様|枠)|わずか|僅か|あと少し)|のこり\\s*(?:わずか|すこし|[0-9０-９一二三四五六七八九十]+)|あと\\s*[0-9０-９一二三四五六七八九十]+\\s*(?:日|日間|時間|分|個|点|本|枚|箱|セット|名|枠)|[0-9０-９一二三四五六七八九十]+\\s*(?:日|日間|時間)(?:で終了|以内に終了|限定|限り)|(?:販売|受付|期間|キャンペーン|セール|配布|公開).{0,6}終了|(?:まもなく|もうすぐ|予告なく)終了|(?:なくな|無くな)り次第|終了(?:です|します|間近|直前|寸前|前に)|売り切れ|完売|品薄|(?:次回|再)入荷未定|早い者勝ち|はやいものがち|お早めに|安(?:い|く|さ)|おかね|おさいふ|さいふを?ださず|いっさい.{0,8}(?:とら|とり|かか)|とりません|とらないよ?|おしまい(?:です|だ|だよ)|もらえ(?:ます|るよ|る|ちゃう)|ぜんぶただ|(?<![ぁ-んァ-ヶー])ただ(?:です|だ|だよ|で|にな|[。、！!？?\\s]|$)|(?:あたらしい|しんぴん).{0,10}(?:おくり|おくっ|とどけ)|ぜんいんに?(?:くば|あげ|ぷれぜんと)|くばります|くばってる|ねあげ|ねさげ|(?<![ぁ-ん])やすいよ/;
    const SPEC_RECIT_RE = /(整肌|保湿|美容|有効|配合|植物|天然)成分\\s*[0-9０-９一二三四五六七八九十]+\\s*(種|種類|つ|個)|[0-9０-９一二三四五六七八九十]+\\s*(つの|種の|種類|項目)?\\s*フリー(処方)?|[0-9０-９一二三四五六七八九十]+\\s*無添加|(香料|着色料|アルコール|パラベン|鉱物油|界面活性剤)など\\s*[0-9０-９]|特許(取得|構造|技術).{0,10}(配合|採用)|独自開発の.{0,10}処方/;
    const BROCHURE_RE = /なのも.{0,12}(理由|ポイント|魅力|特徴|嬉しい|心強い|人気の理由)|さらに.{0,16}(配合|搭載|採用)|兼ね備え/;
    const HEARSAY_RE = /口コミ[でがはも]|評判[でのが]|という声|って声|らしいです|みんな使って/;
    const WEAK_HOOK_RE = /^(この|これ|ちょっと|まず|今日は|見て).{0,16}(ちょっと見て|見てみて|開けてみ|使ってみ|紹介し|レビューし)|キャップを外して|箱を開けて|箱から出して|スポイトから落ちる/;
    const CLICHE_END_RE = /((処方|設計|仕様|構造|成分|タイプ|特徴|理由|魅力)なの|(広がるの|なじむの|伸びるの|使えるの|できるの|落ちるの|切れるの|入るの|すごいの|助かるの|てみたの|ってみたの|違うの)|じゃん)[。！!\\s]*$/;
    const EC_SPAM_RE = /【\\s*[^】]*(?:公式|送料|ポイント|ランキング|第?[0-9０-９]+(?:位|冠)|あす楽|即納|発送|出荷|営業日|ギフト対応|正規品|国内正規|メガ割|スーパーSALE|スーパーセール|お買い物マラソン|ブラックフライデー|セール|SALE|クーポン|割引|OFF|オフ|プレゼント|キャンペーン|新着|人気|話題|注目|おすすめ|定番|大好評|高評価|受賞|ベストコスメ|雑誌掲載|テレビ紹介)[^】]*\\s*】|送料無料|ポイント[0-9０-９]+倍|楽天.{0,8}1位|あす楽|即納|ギフト対応|Amazon\\.co\\.jp|[0-9]\\+[0-9]★/;
    const STEM_IMMEDIATE_NEGATION_RE = /^(?:なかった|ない|ず|ません|ることなく|なし|ゼロ|無かった)/;
    const LONGEST_UNIT_QTY_RE = /(?:^|(?<=[\\s　|｜(（])|(?<![0-9０-９])(?<=[\\/／]))(?:(?:[0-9０-９一二三四五六七八九十]+\\s*と\\s*)?[0-9０-９一二三四五六七八九十百千万,，]+\\s*分の\\s*[0-9０-９一二三四五六七八九十百千万,，]+|[0-9０-９]+(?:\\.[0-9０-９]+)?[eEｅＥ][+＋\\-－−]?[0-9０-９]+|(?:[0-9０-９]+(?:\\s*と\\s*|[^\\S\\r\\n]+))?[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９]*(?:\\s*と\\s*|[^\\S\\r\\n]+)?[\\u00bc-\\u00be\\u2150-\\u215f]|[1-9１-９][0-9０-９]{0,2}(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9０-９]{3})+(?:\\.[0-9０-９]+)?|[0-9０-９]+(?:\\.[0-9０-９]+)?)\\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|袋セット|本セット|個セット|点セット|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|mAh|mah|Wh|kcal|mL|ML|ml|kg|mg|cm|mm|W|L|ℓ|㍑|㎖|㎎|㎏|㎝|㎜|㌘|㌢|㍍|㏄|g|m|枚|個|本|粒|包|袋)(?=$|[\\s　\\/／|｜,、)）】\\]])/gi;

    function defaultMemory() {
      return {
        schema: 'muse2.prompt_memory.v2',
        learning_events_count: 0,
        genre_repairs: {},
        product_repairs: {},
        genre_pacing_delta: {},
        product_retired_angles: {},
        product_winning_angles: {},
        custom_rules: [],
        winning_exemplars: [],
      };
    }

    function showToast(msg) {
      const t = document.getElementById('toast');
      if (!t) return;
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(window.__toastTimer);
      window.__toastTimer = setTimeout(() => t.classList.remove('show'), 2500);
    }

    function loadMemory() {
      try {
        const raw = localStorage.getItem(MEM_STORAGE_KEY);
        return raw ? Object.assign(defaultMemory(), JSON.parse(raw)) : defaultMemory();
      } catch {
        return defaultMemory();
      }
    }
    function saveMemory(mem) {
      try {
        localStorage.setItem(MEM_STORAGE_KEY, JSON.stringify(mem));
        return true;
      } catch (e) {
        showToast('ブラウザの保存容量がいっぱいです。「改善履歴を保存」でファイルに保存してください。');
        return false;
      }
    }

    // Separate Builtin Cases from User Cases so shipped updates are NEVER shadowed by stale localStorage
    const BUILTIN_IDS = new Set(DATA.builtinCases.map((c) => c.case_id));
    const BUILTIN_MAP = Object.fromEntries(DATA.builtinCases.map((c) => [c.case_id, c]));
    function loadUserCasesOnly() {
      const uMap = {};
      try {
        const raw = localStorage.getItem(USER_CASES_STORAGE_KEY);
        if (raw) {
          const parsed = JSON.parse(raw);
          const arr = Array.isArray(parsed) ? parsed : (parsed.cases || []);
          for (const c of arr) {
            if (c && c.case_id && c.product && !BUILTIN_IDS.has(c.case_id)) uMap[c.case_id] = c;
          }
        }
      } catch {}
      return uMap;
    }
    function buildMergedCasesMap(userMap) {
      const merged = {};
      for (const c of DATA.builtinCases) merged[c.case_id] = c;
      for (const [k, v] of Object.entries(userMap)) merged[k] = v;
      return merged;
    }
    function saveUserCases(userMap) {
      try {
        localStorage.setItem(USER_CASES_STORAGE_KEY, JSON.stringify({
          schema: 'muse2.cases_db.v1',
          updated_at: new Date().toISOString(),
          cases: Object.values(userMap),
        }));
        return true;
      } catch {
        showToast('ブラウザへの保存に失敗しました。「追加した商品を保存」でファイルに保存してください。');
        return false;
      }
    }

    let MEMORY = loadMemory();
    let USER_CASES = loadUserCasesOnly();
    let CASES_MAP = buildMergedCasesMap(USER_CASES);
    let ACTIVE_CASE_ID = Object.keys(CASES_MAP)[0] || 'calm7';
    let STUDIO_ERROR_LOCK = '';

    function escHtml(s) {
      return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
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

    // =========================================================================
    // UTF-8 FNV-1a SKU ID + URL SAFETY + ORTHOGONAL CLASSIFIER + POLARITY PARSER
    // =========================================================================
    function fnv1a32Hex(str) {
      const bytes = new TextEncoder().encode(str);
      let h = 0x811c9dc5;
      for (let i = 0; i < bytes.length; i++) {
        h ^= bytes[i];
        h = Math.imul(h, 0x01000193) >>> 0;
      }
      return (h >>> 0).toString(16).padStart(8, '0');
    }

    const META_IGNORANCE_RE = /何もわかって|わかっていません|わかりません|分かりません|不明です|未確認です|調査中です|情報なし|詳細不明/;
    const POSITIVE_NIKUI_RE = /よれにく|ヨレにく|崩れにく|ベタつきにく|べたつきにく|ペタつきにく|断線しにく|シワになりにく|透けにく|乾きにく|乾燥しにく|落ちにく|剥がれにく|滑りにく|傷みにく|疲れにく|結露しにく|気になりにく|つけすぎになりにく|邪魔になりにく|広がりにく|酔いにく|くもりにく|曇りにく|ダマになりにく|絡まりにく|漏れにく|破れにく|折れにく|逃げにく/g;
    const SCENT_VARIANT_RE = /(ホワイトムスク|シトラス|ベルガモット|サボン|シャボン|ラベンダー|ローズ|金木犀|キンモクセイ|ウッディ|フローラル|ジャスミン|バニラ|ミント|ピーチ|アールグレイ)(?!マリー|ヒップ|ウッド|ウォーター|水|エキス|油|オイル|葉|花|果実|果汁|種子|茶エキス)/;

    function normFracDivSlugJs(s) {
      const toHalf = (v) => String(v).replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/，/g, ',');
      const s1 = String(s || '').replace(/([0-9０-９]+)[^\\S\\r\\n]+([0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９]*[\\u00bc-\\u00be\\u2150-\\u215f])/g, (_, g1, g2) => toHalf(g1) + 'and' + g2);
      return s1.replace(/([0-9０-９,，]+)\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*([0-9０-９,，]+)/g, (_, g1, g2) => toHalf(g1).replace(/,/g, '') + 'div' + toHalf(g2).replace(/,/g, ''));
    }

    function computeSkuCaseId(product, brand, formalName, allowBuiltinAlias = true) {
      const nb = String(brand || '').replace(/[\\s　・\\/／⁄∕÷⧸╱⟋➗\\-_()（）]+/g, '').toLowerCase();
      const rawPSlug = normFracDivSlugJs(String(formalName || product || '').trim());
      const np = rawPSlug.replace(/[\\s　・\\/／⁄∕÷⧸╱⟋➗\\-_()（）]+/g, '').toLowerCase();
      const nFull = (nb && !np.startsWith(nb)) ? (nb + np) : np;
      const skuKey = nb + '::' + np;
      if (allowBuiltinAlias) {
        const calm7Aliases = new Set(['カームセブン', 'kinuiカームセブン', 'キヌユイカームセブン', 'カームセブン30ml', 'kinuiカームセブン30ml', 'カームセブンスージングセラム', 'kinuiカームセブンスージングセラム', 'カームセブンスージングセラム30ml', 'kinuiカームセブンスージングセラム30ml', 'calm7', 'kinuicalm7', 'calm730ml']);
        if (calm7Aliases.has(nFull) || calm7Aliases.has(np)) return 'calm7';
        const swAliases = new Set(['センスウェアホワイトムスク', 'maginaセンスウェアホワイトムスク', 'センスウェア練り香水ホワイトムスク', 'maginaセンスウェア練り香水ホワイトムスク', 'センスウェアバーム練り香水ホワイトムスク', 'maginaセンスウェアバーム練り香水ホワイトムスク', 'sensewarewhitemusk', 'maginasensewarewhitemusk']);
        if (swAliases.has(nFull) || swAliases.has(np)) return 'senseware_whitemusk';
      }
      const baseLabel = rawPSlug;
      const rawCombo = ((brand && baseLabel.toLowerCase().startsWith(String(brand).trim().toLowerCase())) ? baseLabel : ((brand || '') + '_' + baseLabel)).replace(/^_+|_+$/g, '').toLowerCase();
      const hasNonAscii = /[^\\x00-\\x7F]/.test((brand || '') + (product || '') + (formalName || ''));
      let asciiSlug = rawCombo.replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
      if (asciiSlug && /^[0-9_]+$/.test(asciiSlug)) asciiSlug = 'case_' + asciiSlug;
      const digest = fnv1a32Hex(skuKey);
      if (!hasNonAscii && asciiSlug.length >= 4) return asciiSlug.slice(0, 28) + '_' + digest.slice(0, 6);
      const pref = asciiSlug ? (asciiSlug.slice(0, 16) + '_') : 'case_';
      return pref + digest;
    }

    function scrubUrlsFromRawText(text) {
      let out = String(text || '').replace(/(?:https?:\\/\\/|www\\.)[^\\s　<>「」『』【】（）"']+/gi, (m) => {
        let u = m;
        let rest = '';
        while (u.endsWith(')') && (u.split(')').length - 1) > (u.split('(').length - 1)) {
          u = u.slice(0, -1);
          rest = ')' + rest;
        }
        return ' ' + rest;
      });
      out = out.replace(/(?:\\?[A-Za-z0-9_\\-%=&.~]+|\\b(?:X-Amz-[A-Za-z\\-]+|Signature|sig|token|access_token|refresh_token|auth|api_key|apikey|secret)=[^\\s　<>「」『』【】（）()"',、。]+)/gi, ' ');
      return out.replace(/\\(\\s*\\)|（\\s*）/g, ' ');
    }

    function enrichFormalNameWithSkuVariants(formalName, evidenceText, capDisp) {
      let out = String(formalName || '').trim();
      let normOut = normCapNumericStrJs(out).replace(/[\\s,，]+/g, '').toLowerCase();
      if (capDisp && capDisp !== '未確認') {
        const primaryCap = capDisp.split(' / ')[0].trim();
        const normCap = normCapNumericStrJs(primaryCap).replace(/[\\s,，]+/g, '').toLowerCase();
        const capStem = normCap.replace(/り$/, '');
        if (normCap && !normOut.includes(normCap) && (!capStem || !normOut.includes(capStem))) {
          out = out + ' ' + primaryCap;
          normOut += normCap;
        }
      }
      const ev = stripNegatedCorrectionSpans(String(evidenceText || ''));
      const tRefSc = REFILL_VARIANT_WORD_RE.test(out) || evidenceIdentifiesTargetAsRefillJs(ev);
      const tTriSc = TRIAL_VARIANT_WORD_RE.test(out);
      const tLrgSc = LARGE_VARIANT_WORD_RE.test(out);
      const tMulSc = MULTISET_VARIANT_TITLE_RE.test(out);
      const { targetTerms: tTermsSc, targetCatRx: tRxSc, foreignCatRx: fRxSc } = resolveProductCategoryOwnerRxsJs(out);
      let inNonTSc = false;
      const targetScentClauses = [];
      for (const sSc of ev.split(/[。！？!?\\n\\r]+/)) {
        let stSc = sSc.trim();
        if (!stSc) continue;
        const [scHSc, remHSc] = classifySectionHeadingScopeJs(stSc, tRefSc, tTriSc, tLrgSc, tMulSc, tTermsSc, tRxSc, fRxSc);
        if (scHSc === 'non_target') { inNonTSc = true; continue; }
        if (scHSc === 'target') {
          inNonTSc = false;
          if (!remHSc) continue;
          stSc = remHSc;
        } else if (inNonTSc) {
          if (sentenceResetsToTargetProductJs(stSc, tRefSc, tTermsSc)) inNonTSc = false;
          else continue;
        }
        if (NON_TARGET_REFERENT_RE.test(stSc) || META_IGNORANCE_RE.test(stSc)) continue;
        for (const clSc of stSc.split(/[、，／\\/]+/)) {
          const cSc = clSc.trim();
          if (!cSc) continue;
          if (/付属|同梱|別売|おまけ|特典|ノベルティ|サンプル|試供品|テスター|お試し|トライアル|詰め替え|詰替|レフィル|リフィル|姉妹品|シリーズ|他社|従来|旧(?:品|商品|モデル)|も(?:あります|ございます|選べ|ご用意)|無香料|無臭/.test(cSc)) continue;
          targetScentClauses.push(cSc);
        }
      }
      const scentEv = targetScentClauses.join(' 。 ');
      const sm = scentEv.match(SCENT_VARIANT_RE);
      let scentTok = sm ? sm[1].trim() : '';
      if (!scentTok) {
        const cm = scentEv.match(/(?:香り|フレーバー)は\\s*([ァ-ヶー一-龠]{2,12}?)(?:です|の香り|[。、\\s]|$)/);
        if (cm) scentTok = cm[1].trim();
      }
      if (scentTok && !normOut.includes(scentTok.toLowerCase())) {
        const escSc = scentTok.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
        if (!new RegExp(escSc + '\\\\s*(?:では|じゃ)(?:ありません|ない)').test(ev)) {
          out = out + ' ' + scentTok;
          normOut += scentTok.toLowerCase();
        }
      }
      if (!REFILL_VARIANT_WORD_RE.test(out) && evidenceIdentifiesTargetAsRefillJs(ev)) {
        out = out + ' 詰め替え';
      }
      return out.slice(0, 64).trim();
    }

    function probeBuiltinFlagshipId(product, brand, rawFormal, explicitCaseId = '') {
      if (explicitCaseId && BUILTIN_MAP[explicitCaseId]) return explicitCaseId;
      for (const cf of [rawFormal, product]) {
        const cid = computeSkuCaseId(product, brand, cf, true);
        if (BUILTIN_MAP[cid]) return cid;
      }
      for (const rawT of [((brand || '') + ' ' + (rawFormal || '')).trim(), ((brand || '') + ' ' + (product || '')).trim(), rawFormal, product]) {
        if (!rawT) continue;
        const cl = cleanEcProductTitle(rawT);
        const cid2 = computeSkuCaseId(cl.spoken, brand || cl.brand, cl.spoken, true);
        if (BUILTIN_MAP[cid2]) return cid2;
      }
      return '';
    }

    function checkBuiltinSpecConflict(builtinId, builtinCase, brand, titleSeed, evPool, tax, capDisp, legalClass = '') {
      const blob = titleSeed + '\\n' + evPool;
      if (blob.includes('別商品')) {
        return '内蔵の一次検証済案件『' + builtinCase.formal_name + '』に対し『別商品』と指定されているため同一名での上書き登録を停止しました。ブランド名または正式商品名を区別して入力してください。';
      }
      if (legalClass && !['unknown', 'cosmetic'].includes(legalClass)) {
        return '内蔵案件『' + builtinCase.formal_name + '（化粧品）』と法務区分（' + legalClass + '）が食い違うため登録を停止しました。';
      }
      if (builtinId === 'calm7') {
        if (brand && !['kinui', 'キヌユイ'].includes(brand.trim().toLowerCase())) {
          return '内蔵案件『KINUI カームセブン』とブランド名（' + brand + '）が食い違うため登録を停止しました。';
        }
        if (hasMalformedSepCapJs(normCapNumericStrJs(blob))) {
          return '内蔵案件『カームセブン（30ml）』に対し解釈不能または形式不正な容量表記が含まれるため登録を停止しました。';
        }
        if (capDisp !== '未確認' && !/^30\\s*ml$/i.test(capDisp.trim())) {
          return '内蔵案件『カームセブン（30ml）』と内容量（' + capDisp + '）が食い違うため登録を停止しました。';
        }
        if (tax.identityConfident && tax.mechId !== 'dropper_bottle') {
          return '内蔵案件『カームセブン（スポイト式）』と容器構造（' + tax.mechId + '）が食い違うため登録を停止しました。';
        }
        if (/(?:朝|メイク前).{0,18}(?:使用しないで|使わないで|使えません|使えない|禁止|不可)/.test(blob)) {
          return '内蔵案件『カームセブン』の一次検証事実と矛盾する禁止条件が含まれるため登録を停止しました。';
        }
      } else if (builtinId === 'senseware_whitemusk') {
        if (brand && !['magina', 'マギナ'].includes(brand.trim().toLowerCase())) {
          return '内蔵案件『MAGINA センスウェア ホワイトムスク』とブランド名（' + brand + '）が食い違うため登録を停止しました。';
        }
        if (tax.identityConfident && tax.mechId !== 'jar_balm_tin') {
          return '内蔵案件『センスウェア ホワイトムスク（丸缶・固形バーム）』と容器構造（' + tax.mechId + '）が食い違うため登録を停止しました。';
        }
        const scm = evPool.match(SCENT_VARIANT_RE);
        if (scm && scm[1] !== 'ホワイトムスク' && !evPool.includes('ホワイトムスク')) {
          return '内蔵案件『センスウェア ホワイトムスク』に対し異なる香り（' + scm[1] + '）が指定されています。商品名に香り名を明記してください。';
        }
      }
      return '';
    }

    function isSafePublicUrl(urlStr) {
      if (!urlStr) return { ok: false, err: 'URL未指定' };
      let u;
      try { u = new URL(urlStr.trim()); } catch { return { ok: false, err: 'http:// または https:// から始まる公開URLを指定してください' }; }
      if (u.protocol !== 'http:' && u.protocol !== 'https:') return { ok: false, err: 'http/https のみ対応しています' };
      const h = u.hostname.toLowerCase();
      if (['localhost', '127.0.0.1', '0.0.0.0', '::1', '[::1]', 'example.com', 'www.example.com', 'example.org', 'example.net'].includes(h) ||
          /\\.(local|internal|invalid|test)$/.test(h) ||
          /^(10\\.|192\\.168\\.|172\\.(1[6-9]|2\\d|3[01])\\.|169\\.254\\.)/.test(h)) {
        return { ok: false, err: '非公開ホストまたはサンプルドメイン (' + h + ') は外部読取へ送信しません' };
      }
      if (/(?:^|&)(?:X-Amz-Signature|Signature|sig|token|access_token|auth|api_key|secret)=/i.test(u.search.slice(1))) {
        return { ok: false, err: '署名・トークン付きURLの外部読取転送を遮断しました' };
      }
      return { ok: true, err: '' };
    }

    function stripEcNavNoise(text) {
      let out = scrubUrlsFromRawText(String(text || ''));
      for (const ph of (RBRAIN.ec_nav_noise_phrases || [])) {
        if (ph === '送料別' || ph === '送料無料') continue;
        out = out.split(ph).join(' ');
      }
      return out.replace(/ポイント[0-9０-９]+倍|送料無料(?!\\s*[（(])|送料別(?!途|\\s*[:：＝=]|\\s*[（(]?\\s*(?:税込\\s*|約\\s*)?[0-9０-９])/g, ' ').replace(/[ \\t]{2,}/g, ' ').trim();
    }

    const FW_CAP_UNIT_MAP_JS = { 'ｍ': 'm', 'Ｍ': 'M', 'ｌ': 'l', 'Ｌ': 'L', 'ｋ': 'k', 'Ｋ': 'K', 'ｇ': 'g', 'Ｇ': 'G', 'ｃ': 'c', 'Ｃ': 'C', 'ａ': 'a', 'Ａ': 'A', 'ｈ': 'h', 'Ｈ': 'H', 'ｗ': 'w', 'Ｗ': 'W', '％': '%', 'ℓ': 'L' };
    const CJK_SQ_UNIT_MAP_JS = { '㎖': 'mL', '㎎': 'mg', '㎏': 'kg', '㎝': 'cm', '㎜': 'mm', '㍑': 'L', '㌘': 'g', '㌢': 'cm', '㍍': 'm', '㏄': 'cc' };
    const KATAKANA_CAP_UNIT_MAP_JS = { 'ミリリットル': 'ml', 'リットル': 'L', 'キログラム': 'kg', 'ミリグラム': 'mg', 'グラム': 'g', 'センチメートル': 'cm', 'ミリメートル': 'mm' };
    const VULGAR_FRAC_RATIOS_JS = { '½': [1, 2], '¼': [1, 4], '¾': [3, 4], '⅒': [1, 10], '⅕': [1, 5], '⅖': [2, 5], '⅗': [3, 5], '⅘': [4, 5], '⅛': [1, 8], '⅜': [3, 8], '⅝': [5, 8], '⅞': [7, 8] };
    const DISCRETE_INT_ONLY_UNIT_JS_RE = /^(?:円|枚|個|粒|包|袋|本)/;
    const KANJI_DIGIT_MAP_JS = { '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9 };
    function parseStrictFracUintJs(tok) {
      const s = String(tok || '').trim();
      if (!s) return -1;
      if (/^[1-9][0-9]{0,6}$/.test(s)) {
        const v0 = Number(s);
        return v0 <= 1000000 ? v0 : -1;
      }
      if (/^[1-9][0-9]{0,2}(?:[,，][0-9]{3})+$/.test(s)) {
        const v = Number(s.replace(/[,，]/g, ''));
        return v <= 1000000 ? v : -1;
      }
      return -1;
    }
    function parseSub10000JpIntJs(part) {
      const p = String(part || '').trim();
      if (!p || /[零〇億兆京]/.test(p)) return -1;
      if (/^[1-9][0-9]{0,3}$/.test(p)) return Number(p);
      if (/[0-9]/.test(p) && !/[千百十]/.test(p)) return -1;
      const mK = p.match(/^(?:([1-9]|[一二三四五六七八九])?千)?(?:([1-9]|[一二三四五六七八九])?百)?(?:([1-9]|[一二三四五六七八九])?十)?([1-9]|[一二三四五六七八九])?$/);
      if (!mK || !(mK[1] || mK[2] || mK[3] || mK[4] || p.includes('千') || p.includes('百') || p.includes('十'))) return -1;
      const dVal = (ch) => (!ch ? 1 : (/^[0-9]$/.test(ch) ? Number(ch) : KANJI_DIGIT_MAP_JS[ch]));
      let val = 0;
      if (p.includes('千')) val += dVal(mK[1]) * 1000;
      if (p.includes('百')) val += dVal(mK[2]) * 100;
      if (p.includes('十')) val += dVal(mK[3]) * 10;
      if (mK[4]) val += dVal(mK[4]);
      return val > 0 ? val : -1;
    }
    function parseJpFracIntJs(tok) {
      const s = String(tok || '').trim();
      if (!s || /[零〇億兆京]/.test(s)) return -1;
      if (/^[0-9,，]+$/.test(s)) return parseStrictFracUintJs(s);
      if (s.includes('万')) {
        const partsW = s.split('万');
        if (partsW.length !== 2) return -1;
        const wCoeff = partsW[0] === '' ? 1 : parseSub10000JpIntJs(partsW[0]);
        if (wCoeff <= 0 || wCoeff > 100) return -1;
        const remVal = partsW[1] === '' ? 0 : parseSub10000JpIntJs(partsW[1]);
        if (remVal < 0) return -1;
        const tot = wCoeff * 10000 + remVal;
        return (tot > 0 && tot <= 1000000) ? tot : -1;
      }
      return parseSub10000JpIntJs(s);
    }
    function gcdIntJs(a, b) {
      let x = Math.abs(a);
      let y = Math.abs(b);
      while (y !== 0) { const t = x % y; x = y; y = t; }
      return x || 1;
    }
    function formatExactFractionOrSentinelJs(wholeS, numS, denS, myriadTok, unitTok) {
      let whole = 0;
      if (wholeS) {
        whole = parseStrictFracUintJs(wholeS);
        if (whole <= 0 || whole > 9999) return '0,00';
      }
      const num = parseStrictFracUintJs(numS);
      const den = parseStrictFracUintJs(denS);
      if (num <= 0 || den <= 1 || (whole > 0 && num >= den)) return '0,00';
      const g = gcdIntJs(num, den);
      const rNum = Math.trunc(num / g);
      const rDen = Math.trunc(den / g);
      let tmpD = rDen;
      let c2 = 0;
      while (tmpD % 2 === 0) { tmpD = Math.trunc(tmpD / 2); c2++; }
      let c5 = 0;
      while (tmpD % 5 === 0) { tmpD = Math.trunc(tmpD / 5); c5++; }
      if (tmpD !== 1) return '0,00';
      const myr = String(myriadTok || '').trim();
      if (DISCRETE_INT_ONLY_UNIT_JS_RE.test(String(unitTok || ''))) {
        const mult = myr === '万' ? 10000 : (myr === '千' ? 1000 : (myr === '百' ? 100 : 1));
        if (((rNum * mult) % rDen) !== 0) return '0,00';
      }
      if (rDen === 1) return String(whole + rNum);
      const k = Math.max(c2, c5);
      if (k > 12) return '0,00';
      const scaleFactor = (5n ** BigInt(k - c5)) * (2n ** BigInt(k - c2));
      const fracScaled = BigInt(rNum) * scaleFactor;
      const fracStr = String(fracScaled).padStart(k, '0').replace(/0+$/, '');
      if (!fracStr) return String(whole);
      return String(whole) + '.' + fracStr;
    }
    function shiftExactDecimalStrJs(decS, pow10, myriadTok = '', unitTok = '') {
      const s = String(decS || '').trim();
      if (!s || !/^[0-9]+(?:\\.[0-9]+)?$/.test(s)) return '0,00';
      let fLen = 0;
      let digits = '';
      if (s.includes('.')) {
        const [ipS, fpS] = s.split('.');
        const fpTrim = fpS.replace(/0+$/, '');
        fLen = fpTrim.length;
        digits = (ipS + fpTrim).replace(/^0+/, '');
      } else {
        digits = s.replace(/^0+/, '');
      }
      if (!digits) return '0,00';
      const netExp = pow10 - fLen;
      const myr = String(myriadTok || '').trim();
      if (DISCRETE_INT_ONLY_UNIT_JS_RE.test(String(unitTok || ''))) {
        const myrZeros = myr === '万' ? 4 : (myr === '千' ? 3 : (myr === '百' ? 2 : 0));
        if (netExp + myrZeros < 0) return '0,00';
      }
      if (netExp >= 0) {
        const resDigits = digits + '0'.repeat(netExp);
        return resDigits.length > 6 ? '0,00' : resDigits;
      }
      const shift = -netExp;
      let intPart = '0';
      let fracPart = '';
      if (digits.length > shift) {
        intPart = digits.slice(0, digits.length - shift);
        fracPart = digits.slice(digits.length - shift).replace(/0+$/, '');
      } else {
        fracPart = ('0'.repeat(shift - digits.length) + digits).replace(/0+$/, '');
      }
      if (intPart.length > 6 || fracPart.length > 12) return '0,00';
      return fracPart ? (intPart + '.' + fracPart) : intPart;
    }
    const VERIFIED_ID_TOKEN_G_RE = /(?:(?<![A-Za-zＡ-Ｚａ-ｚ])(?:SPF|ＳＰＦ)[^\\S\\r\\n]*[1-9１-９][0-9０-９][+＋]?(?![0-9０-９])|(?:コエンザイム[^\\S\\r\\n]*|(?<![A-Za-zＡ-Ｚａ-ｚ]))[QＱ][^\\S\\r\\n]*(?:10|１０)(?![0-9０-９])|(?:ビタミン|(?<![A-Za-zＡ-Ｚａ-ｚ])Vitamin[^\\S\\r\\n]*)(?:[BＢ][^\\S\\r\\n]*(?:12|１２|[1235679１２３５６７９])|[DＤ][^\\S\\r\\n]*[23２３]|[KＫ][^\\S\\r\\n]*[123１２３])(?![0-9０-９])|オメガ[^\\S\\r\\n]*[369３６９](?![0-9０-９])|(?<![A-Za-zＡ-Ｚａ-ｚ])(?:IPX[0-9０-９]|IP[56５６][0-9０-９]|(?:USB|Bluetooth|Wi[\\-]*Fi|iPhone|iPad|Android|iOS)[^\\S\\r\\n]*[0-9０-９]{1,2}(?:[.．][0-9０-９]{1,2})?)(?![0-9０-９])|(?<![A-Za-zＡ-Ｚａ-ｚ])(?:(?:No|Ｎｏ)[.．]|(?:Ver|Ｖｅｒ)[.．]|Version[^\\S\\r\\n]+)[^\\S\\r\\n]*[0-9０-９]+(?:[.．][0-9０-９]+)*|[#＃][0-9０-９]{1,4}(?![0-9０-９,，.．])|(?:型番|品番|商品番号|色番号|管理番号|製造番号|注文番号|ロット(?:番号)?|JAN(?:コード)?|カラー番号|番号)[^\\S\\r\\n]*[:：#＃]?[^\\S\\r\\n]*[0-9０-９]+(?:\\-[0-9０-９A-Za-z]+)?|第[^\\S\\r\\n]*[0-9０-９]+[^\\S\\r\\n]*(?:世代|弾|位|冠|回|章|部|種|類|号|番)|カーム[^\\S\\r\\n]*[7７](?![0-9０-９,，.．]))/gi;
    function maskVerifiedIdTokensJs(s) {
      const saved = [];
      const masked = String(s || '').replace(VERIFIED_ID_TOKEN_G_RE, (m) => {
        const idx = saved.length;
        saved.push(m);
        return String.fromCharCode(0xE100 + idx);
      });
      return [masked, saved];
    }
    function unmaskVerifiedIdTokensJs(s, saved) {
      if (!saved.length) return s;
      let out = s;
      for (let i = 0; i < saved.length; i++) out = out.split(String.fromCharCode(0xE100 + i)).join(saved[i]);
      return out;
    }
    const MALFORMED_SEP_CAP_CORE_G_RE = /(?<![0-9.,，．\\ue100-\\ue8ff])[0-9]+(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9]+)+(?:\\.[0-9]+)?\\s*(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包)(?!ずつ|程度|ほど|くらい|ぐらい|を目安))(?![A-Za-z])/gi;
    const MALFORMED_SEP_CAP_CORE_ONE_RE = /(?<![0-9.,，．\\ue100-\\ue8ff])[0-9]+(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9]+)+(?:\\.[0-9]+)?\\s*(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包)(?!ずつ|程度|ほど|くらい|ぐらい|を目安))(?![A-Za-z])/i;
    const MALFORMED_SEP_YEN_CORE_G_RE = /(?<![0-9.,，．\\ue100-\\ue8ff])(?:0,00|[0-9]+(?:(?:[^\\S\\r\\n]+[,，][^\\S\\r\\n]*|[^\\S\\r\\n]*[,，][^\\S\\r\\n]+|[^\\S\\r\\n]+)[0-9]+)+(?:\\.[0-9]+)?)\\s*円/g;
    const MALFORMED_SEP_YEN_CORE_ONE_RE = /(?<![0-9.,，．\\ue100-\\ue8ff])(?:0,00|[0-9]+(?:(?:[^\\S\\r\\n]+[,，][^\\S\\r\\n]*|[^\\S\\r\\n]*[,，][^\\S\\r\\n]+|[^\\S\\r\\n]+)[0-9]+)+(?:\\.[0-9]+)?)\\s*円/;
    function hasMalformedSepCapJs(s) {
      const [masked] = maskVerifiedIdTokensJs(s);
      return MALFORMED_SEP_CAP_CORE_ONE_RE.test(masked);
    }
    function stripMalformedSepCapJs(s) {
      const [masked, saved] = maskVerifiedIdTokensJs(s);
      return unmaskVerifiedIdTokensJs(masked.replace(MALFORMED_SEP_CAP_CORE_G_RE, ' '), saved);
    }
    function findMalformedSepCapsJs(s) {
      const [masked] = maskVerifiedIdTokensJs(s);
      return [...masked.matchAll(MALFORMED_SEP_CAP_CORE_G_RE)].map((m) => m[0]);
    }
    function hasMalformedSepYenJs(s) {
      const [masked] = maskVerifiedIdTokensJs(s);
      return MALFORMED_SEP_YEN_CORE_ONE_RE.test(masked);
    }
    function stripMalformedSepYenJs(s) {
      const [masked, saved] = maskVerifiedIdTokensJs(s);
      return unmaskVerifiedIdTokensJs(masked.replace(MALFORMED_SEP_YEN_CORE_G_RE, ' '), saved);
    }
    function cleanInvisibleAndMathOpsJs(s) {
      return String(s || '')
        .replace(/[\\u200b\\u200c\\u200d\\ufeff\\ufe00-\\ufe0f]/g, '')
        .replace(/[0-9０-９#*]\\u20e3/g, '①')
        .replace(/[∗⁎⁑✱✲✳✴✵✶✷✸✹✺✻✼✽⨯⨰⨱⨲⨳⋆⋇⊗⊛⊠﹡]/g, '×')
        .replace(/[➗⧸╱⟋∺∻]/g, '÷')
        .replace(/[➕﹢⊕⊞]/g, '＋')
        .replace(/[➖﹣⊖⊟]/g, '－');
    }
    function preprocessMultilineSpecBodyJs(bodyText) {
      const rawTxt = cleanInvisibleAndMathOpsJs(bodyText).replace(/[\\u2028\\u2029\\v\\f]/g, '\\n');
      if (!/[\\r\\n。]/.test(rawTxt)) return rawTxt;
      let [txt, savedIds] = maskVerifiedIdTokensJs(rawTxt);
      if (/[\\r\\n]/.test(txt)) {
        txt = txt.replace(/((?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+))(?:[^\\S\\r\\n]*(?:[+＋➕×✕✖＊\\*÷∕⁄±∓]|と|の|のうち(?:の)?|の内(?:の)?|に対する|に対して|を|に|から|より)[^\\S\\r\\n]*[\\r\\n]+\\s*(?=[0-9０-９\\u00bc-\\u00be\\u2150-\\u215f一二三四五六七八九十百千万半倍]|あと|さらに|ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|折半|山分け)|[^\\S\\r\\n]*[\\r\\n]+\\s*(?=(?:[〜~～\\-－]\\s*(?:税込|税抜|約|およそ|[0-9０-９])|(?:から(?!(?:といって|だ|は|も|こそ|には|では))|まで(?!に)|未満|以下|以内|以上|前後|程度|ほど|くらい|ぐらい|足らず|たらず|弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|台(?![所車座目])|前半|後半|半(?![分額値減増端袋玉身月年日時世透永熟生径周円球面導体])|半分|半量)(?=$|[。、，！？!?\\s]|です|になります|となります)|[×xX＊\\*+＋➕÷∕⁄±∓]\\s*(?:[0-9０-９\\u00bc-\\u00be\\u2150-\\u215f一二三四五六七八九十百千万.]|半分|半量|半額)|を\\s*(?:半分|半量|半額|倍|折半|山分け|[0-9０-９一二三四五六七八九十.]+\\s*(?:(?:つ|個|本|袋|箱|包|枚|回|日|人|口|パック|セット|段階)\\s*に\\s*(?:分け|わけ)|で\\s*(?:割|わ|除)|等分|倍|[%％]|パー))|(?:に|から|より)\\s*(?:半分|半量|半額|[0-9０-９一二三四五六七八九十百千万.,，]+(?:\\s*(?:ml|mL|ML|L|g|kg|mg|円|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パー|割))?\\s*(?:を\\s*)?(?:掛け|かけ|足し|たし|加え|くわえ|引い|引き|差し引|減ら|へら|増や|ふや|上乗せ|割引|値引き|オフ|OFF))|(?:のうち|の内)(?:の)?\\s*(?:ちょうど|きっちり|およそ|約|ほぼ|大体|だいたい)?\\s*(?:半分|半量|半額|倍|一部|[0-9０-９\\u00bc-\\u00be\\u2150-\\u215f一二三四五六七八九十百千万])|(?:と|の|に対する|に対して)\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい)\\s*)?(?:半分|半量|半額|倍|あと\\s*[0-9０-９]|[0-9０-９\\u00bc-\\u00be\\u2150-\\u215f一二三四五六七八九十百]+(?:\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|\\.[0-9０-９]+|\\s*(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|percent|pct|倍|割)|\\s*(?:ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|リットル|ミリリットル|グラム|キログラム|円|銭))?(?=$|[。、，！？!?\\s]|です)|[0-9０-９一二三四五六七八九十百千万,，]+\\s*分の\\s*[0-9０-９一二三四五六七八九十百千万,，]+)|(?:[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9０-９一二三四五六七八九十百千万,，]+\\s*分の\\s*[0-9０-９一二三四五六七八九十百千万,，]+)(?=$|[。、，！？!?\\s]|です)|[＋\\+]\\s*(?:消費税|税(?![込]))|(?:税抜|税別|外税)(?=$|[。、，！？!?\\s]|です)|[（(](?![^）)\\r\\n]*[0-9０-９]+\\s*(?:円|ml|mL|ML|L|ℓ|㍑|㎖|g|㌘|kg|㎏|mg|㎎|mAh|cm|mm))[^）)\\r\\n]{0,28}(?:税抜|税別|外税|消費税|送料|別売|付属|同梱|おまけ|特典|サンプル|試供品|テスター|詰め替え|詰替|レフィル|リフィル|お試し|トライアル|ミニ|大容量|業務用|会員|初回|定期|セール|キャンペーン|限定|合計|総量|総重量|[2-9２-９二三四五六七八九十]\\s*(?:本|個|点|袋|箱|枚|セット)|参考|仮|暫定|ダミー|未定|予定|目安|旧|従来|他社)[^）)\\r\\n]{0,20}[)）])))/gi, (mJn) => mJn.replace(/[\\r\\n]+/g, ' '));
        txt = txt.replace(/[0-9０-９]+\\s*(?:[mｍMＭ][^\\S\\r\\n]*[\\r\\n]+\\s*(?:[lLｌＬgGｇＧmMｍＭ]|Ah|ah|AH)|[kKｋＫ][^\\S\\r\\n]*[\\r\\n]+\\s*(?:[gGｇＧ]|cal)|[cCｃＣ][^\\S\\r\\n]*[\\r\\n]+\\s*[mMｍＭcCｃＣ]|(?:ミリ|キロ|センチ)[^\\S\\r\\n]*[\\r\\n]+\\s*(?:リットル|グラム|メートル)|(?:枚|個|粒|包)[^\\S\\r\\n]*[\\r\\n]+\\s*入(?:り)?|(?:本|個|点|袋)[^\\S\\r\\n]*[\\r\\n]+\\s*セット)(?![A-Za-z])/g, '0,00ml');
        txt = txt.replace(/[0-9０-９.]+\\s*[eEｅＥ][+＋\\-－−]?[^\\S\\r\\n]*[\\r\\n]+\\s*[+＋\\-－−]?[0-9０-９]+\\s*円|[0-9０-９.]+[^\\S\\r\\n]*[\\r\\n]+\\s*[eEｅＥ][+＋\\-－−]?[0-9０-９]+\\s*円/g, '0,00円');
        txt = txt.replace(/(?<![0-9.,，．\\ue100-\\ue8ff])[0-9０-９]+(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]*と[^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9０-９]+)*[万千百]?(?:[^\\S\\r\\n]*(?:[,，.．\\/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\\*±−]|と)?[^\\S\\r\\n]*[\\r\\n]+\\s*(?:[,，.．\\/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\\*±−]|と)?\\s*[0-9０-９]+[万千百]?)+(?:(?:[,，.．\\/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\\*±−\\s]|と)+[0-9０-９]+)*\\s*円/g, '0,00円');
        txt = txt.replace(/(?<![0-9.,，．\\ue100-\\ue8ff])[0-9０-９]+(?:[,，.．][0-9０-９]+)*[万千百]?[^\\S\\r\\n]*[\\r\\n]+\\s*円(?=$|[\\s　。、，！？!?\\/／|｜（()）】\\]])/g, '0,00円');
      }
      txt = txt.replace(/(?:(?<![0-9.,，．\\ue100-\\ue8ff])[0-9０-９]+\\s*[,，]\\s*。|(?:販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|価格|お値段|値段)\\s*(?:[はがも:：＝=]\\s*)?(?:税込(?:み)?\\s*|税抜(?:き)?\\s*)?[0-9０-９]+[万千百]?\\s*[,，]?\\s*。)\\s*[0-9０-９]+(?:[,，.．\\s]+[0-9０-９]+)*\\s*円/g, '0,00円');
      if (/[\\r\\n]/.test(txt)) {
        txt = txt.replace(/[0-9０-９.]+\\s*[eEｅＥ][+＋\\-－−]?[^\\S\\r\\n]*[\\r\\n]+\\s*[+＋\\-－−]?[0-9０-９]+\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包|袋|本)(?!ずつ|程度|ほど|くらい|ぐらい|を目安)|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+)(?![A-Za-z])|[0-9０-９.]+[^\\S\\r\\n]*[\\r\\n]+\\s*[eEｅＥ][+＋\\-－−]?[0-9０-９]+\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包|袋|本)(?!ずつ|程度|ほど|くらい|ぐらい|を目安)|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+)(?![A-Za-z])/gi, '0,00ml');
        txt = txt.replace(/[0-9０-９一二三四五六七八九十百千万億,，]+\\s*(?:分の[^\\S\\r\\n]*[\\r\\n]+\\s*[0-9０-９一二三四五六七八九十百千万億,，]+|[^\\S\\r\\n]*[\\r\\n]+\\s*分の\\s*[0-9０-９一二三四五六七八九十百千万億,，]+)\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包|袋|本)(?!ずつ|程度|ほど|くらい|ぐらい|を目安)|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+)(?![A-Za-z])/gi, '0,00ml');
        txt = txt.replace(/(?<![0-9.,，．\\ue100-\\ue8ff])[0-9０-９]+(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]*と[^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9０-９]+)*[万千百]?(?:[^\\S\\r\\n]*(?:[,，.．\\/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\\*±−]|と)?[^\\S\\r\\n]*[\\r\\n]+\\s*(?:[,，.．\\/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\\*±−]|と)?\\s*[0-9０-９]+[万千百]?)+(?:(?:[,，.．\\/／⁄∕÷⧸╱⟋➗:：∶+＋×✕✖＊\\*±−\\s]|と)+[0-9０-９]+)*\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包|袋|本)(?!ずつ|程度|ほど|くらい|ぐらい|を目安)|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+)(?![A-Za-z])/gi, '0,00ml');
        txt = txt.replace(/(?<![0-9.,，．\\ue100-\\ue8ff])[0-9０-９]+(?:[,，.．\\s][0-9０-９]+)*[万千百]?[^\\S\\r\\n]*[\\r\\n]+\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨ]+)(?=$|[\\s　。、，！？!?\\/／|｜（()）】\\]])/gi, '0,00ml');
      }
      txt = txt.replace(/(?:(?<![0-9.,，．\\ue100-\\ue8ff])[0-9０-９]+\\s*[,，]\\s*。|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重量|重さ|長さ|サイズ)\\s*(?:[はがも:：＝=]\\s*)?[0-9０-９]+[万千百]?\\s*[,，]?\\s*。)\\s*[0-9０-９]+(?:[,，.．\\s]+[0-9０-９]+)*\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|センチ|mm|㎜|メートル|m|㍍|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|(?:枚|個|粒|包|袋|本)(?!ずつ|程度|ほど|くらい|ぐらい|を目安)|[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ]+)(?![A-Za-z])/gi, '0,00ml');
      return unmaskVerifiedIdTokensJs(txt, savedIds);
    }
    function normCapNumericStrJs(rawS) {
      const cleanIn = cleanInvisibleAndMathOpsJs(rawS);
      const [maskedIn, savedIds] = maskVerifiedIdTokensJs(cleanIn);
      let out = maskedIn.replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0));
      out = out.replace(/\\ud835[\\udfce-\\udfff]/g, '①');
      out = out.replace(/(?<=\\d)．(?=\\d)/g, '.');
      out = out.replace(/(?<=[0-9])[ｅＥ](?=[+＋\\-－−]?[0-9])/g, 'e');
      out = out.replace(/(?<=[0-9][eE])＋(?=[0-9])/g, '+');
      out = out.replace(/(?<=[0-9][eE])[－−](?=[0-9])/g, '-');
      out = out.replace(/(?<=[0-9万千百\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])\\s*[㎖㎎㎏㎝㎜㍑㌘㌢㍍㏄]/g, (m) => m.replace(/[㎖㎎㎏㎝㎜㍑㌘㌢㍍㏄]/g, (ch) => CJK_SQ_UNIT_MAP_JS[ch] || ch));
      out = out.replace(/(?<=[0-9万千百\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])\\s*[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ％ℓ]+/g, (m) => m.replace(/[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ％ℓ]/g, (ch) => FW_CAP_UNIT_MAP_JS[ch] || ch));
      out = out.replace(/(?<=[0-9一二三四五六七八九十百千万零〇\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉])(\\s*)(ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル)/g, (_, sp, ku) => sp + (KATAKANA_CAP_UNIT_MAP_JS[ku] || ku));
      out = out.replace(/(?<![0-9.,，．])[0-9,，]+(?:\\.[0-9]+)?\\s*(?:ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m)\\s*(?:半(?![分額値減増端袋玉身月年日時世透永熟生径周円球面導体])|半分|半量)/g, '0,00ml');
      out = out.replace(/(?<![0-9.,，．])[0-9,，]+(?:\\.[0-9]+)?\\s*(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|袋|本)\\s*(?:(?:の|のうち(?:の)?|の内(?:の)?|に対する|に対して)\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\\s*)?(?:半額|半値|半量|半分|倍|一部|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，一二三四五六七八九十百千万億兆]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆]+|[0-9一二三四五六七八九十百千万,，]+(?:\\.[0-9]+)?\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?))|[÷∕⁄×✕✖＊\\*]\\s*[0-9,，.\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)/g, '0,00ml');
      out = out.replace(/(?<![0-9.,，．])[0-9,，]+(?:\\.[0-9]+)?\\s*円\\s*(?:(?:の|のうち(?:の)?|の内(?:の)?|に対する|に対して)\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\\s*)?(?:半額|半値|半量|半分|倍|一部|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，一二三四五六七八九十百千万億兆]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆]+|[0-9一二三四五六七八九十百千万,，]+(?:\\.[0-9]+)?\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?))|[÷∕⁄×✕✖＊\\*]\\s*[0-9,，.\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)/g, '0,00円');
      out = out.replace(/(?<![0-9.,，．])[0-9,，]+(?:\\.[0-9]+)?\\s*(?:(?:ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl)(?:(?:\\s*(?:[+＋➕\\-－−➖±×✕✖＊\\*÷∕⁄・･]|(?:と|や|および|及び|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)(?:\\s*(?:あと|さらに|追加で?))?)\\s*|\\s*)(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|デシリットル|センチリットル|マイクロリットル)(?:\\s*(?:追加|足し|足す|増量))?|\\s*に\\s*(?:あと|さらに)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|デシリットル|センチリットル|マイクロリットル)\\s*(?:追加|足し|足す|加え|増量))|(?:kg|キロ|g|mg|μg)(?:(?:\\s*(?:[+＋➕\\-－−➖±×✕✖＊\\*÷∕⁄・･]|(?:と|や|および|及び|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)(?:\\s*(?:あと|さらに|追加で?))?)\\s*|\\s*)(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:kg|g|mg|μg|マイクログラム|オンス|oz)(?:\\s*(?:追加|足し|足す|増量))?|\\s*に\\s*(?:あと|さらに)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:kg|g|mg|μg|マイクログラム|オンス|oz)\\s*(?:追加|足し|足す|加え|増量))|(?:m|メートル|cm|センチ|mm|ミリ)(?:(?:\\s*(?:[+＋➕\\-－−➖±×✕✖＊\\*÷∕⁄・･]|(?:と|や|および|及び|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)(?:\\s*(?:あと|さらに|追加で?))?)\\s*|\\s*)(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:m|メートル|cm|センチ|mm|ミリ|インチ|inch)(?:\\s*(?:追加|足し|足す|増量))?|\\s*に\\s*(?:あと|さらに)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:m|メートル|cm|センチ|mm|ミリ|インチ|inch)\\s*(?:追加|足し|足す|加え|増量))|(?:枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?:\\s*(?:[+＋➕\\-－−➖±×✕✖＊\\*÷∕⁄]|(?:と|や|プラス|足す|たす)(?:\\s*(?:あと|さらに|追加で?))?)\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?:\\s*(?:追加|足し|足す|増量))?|\\s*に\\s*(?:あと|さらに)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:枚|個|粒|包|袋|本)\\s*(?:追加|足し|足す|加え|増量)))(?![A-Za-z])/g, '0,00ml');
      out = out.replace(/(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗]+\\s*(?:と\\s*)?)?(?:[0-9]*[⁰¹²³⁴⁵⁶⁷⁸⁹]+[0-9⁰¹²³⁴⁵⁶⁷⁸⁹]*\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，₀₁₂₃₄₅₆₇₈₉]+|[0-9,，⁰¹²³⁴⁵⁶⁷⁸⁹]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9]*[₀₁₂₃₄₅₆₇₈₉]+[0-9₀₁₂₃₄₅₆₇₈₉]*)(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, '0,00');
      out = out.replace(/((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|長さ|サイズ|販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|価格|お値段|値段)\\s*(?:[はがも:：＝=]\\s*)?|[はが:：＝=]\\s*)[\\-－−±∓+＋]\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, (_, g1) => g1 + '0,00');
      out = out.replace(/(?:[（(\\[［{｛]\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗+＋\\-－−×✕✖＊\\*]+\\s*[)）\\]］}｝](?:\\s*(?:[\\/／⁄∕÷⧸╱⟋➗+＋\\-－−×✕✖＊\\*]|と)\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+)))?|(?:[0-9][0-9.,，\\/／⁄∕÷⧸╱⟋➗]*\\s*)?[<＜>＞≦≧≤≥≪≫≒≈≠±∓−√∛∜∑∏∫∂∆∇¬]\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))|(?:(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+)|[0-9\\u00bc-\\u00be\\u2150-\\u215f][0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]*)\\s*(?:又は|または|あるいは|もしくは|又|か|や|対|割る|わる|プラス|マイナス|かける|掛ける|足す|たす|引く|ひく|テラ|ギガ|メガ|キロ|ヘクト|デカ|デシ|センチ|ミリ|マイクロ|ナノ|ピコ|or|OR|and|AND)\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))|(?:(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+)|(?:[0-9\\u00bc-\\u00be\\u2150-\\u215f][0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]*|[一二三四五六七八九十百千]+)\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?)?)\\s*の\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))|(?:(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+)|[0-9.,，]*[\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f][0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]*|[0-9]+\\.[0-9]+|0[0-9]*|[0-9]+[,，][0-9,，]*)\\s*と\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))|[0-9一二三四五六七八九十百千万]+\\s*と\\s*[0-9]+(?:\\.[0-9]+)?|(?<=[ァ-ヶーA-Za-z])[0-9]+[^\\S\\r\\n]+(?:[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f])|(?<!特徴)(?<!ポイント)(?<!項目)(?<!手順)(?<!ステップ)(?<!工程)(?<!理由)(?<!メリット)(?<!魅力)(?<!その)(?<!番号)(?<!STEP)(?<!Step)(?<!step)(?<!POINT)(?<!Point)(?<!point)[0-9][0-9.,，\\/／⁄∕÷⧸╱⟋➗]*\\s*[:：∶∷﹕]\\s*(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))|[0-9][0-9.,，\\/／⁄∕÷⧸╱⟋➗]*\\s*[+＋➕\\-－−➖]\\s*[0-9.,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9.,，]+|[0-9][0-9.,，\\/／⁄∕÷⧸╱⟋➗]*\\s*(?:[+＋➕×✕✖＊\\*⋅∙·‧'’‘＇\\x60′٬٫^＾&＆@＠%％‰=＝・･\\\\＼∖╲⟍⧹]|[xX])\\s*(?![eE][+＋\\-－−]?[0-9])(?:[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+)))(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, '0,00');
      out = out.replace(/(?<![A-Za-z0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼:：∶\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋\\ue100-\\ue8ff])([1-9][0-9]{0,3}(?:\\.[0-9]{1,6})?|0\\.[0-9]*[1-9][0-9]*)[eE]([+＋\\-－−]?[0-9]{1,2})(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, (_, mantRaw, expRaw, myrT, uT) => {
        const expClean = String(expRaw || '').replace(/＋/g, '+').replace(/[－−]/g, '-');
        const expV = Number(expClean);
        if (!Number.isInteger(expV) || expV < -8 || expV > 6) return '0,00';
        return shiftExactDecimalStrJs(mantRaw || '', expV, myrT || '', uT || '');
      });
      out = out.replace(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼:：∶一二三四五六七八九十百千万億兆零〇\\-－−±+＋\\ue100-\\ue8ff])(?:([0-9]+|[一二三四五六七八九十百零〇]+)\\s*と\\s*)?([0-9,，一二三四五六七八九十百千万億兆零〇]+)\\s*分の\\s*([0-9,，一二三四五六七八九十百千万億兆零〇]+)(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, (_, wRaw, dRaw, nRaw, myrT, uT) => {
        let ws = '';
        if (wRaw) {
          const wv = parseJpFracIntJs(wRaw);
          if (wv <= 0) return '0,00';
          ws = String(wv);
        }
        const dv = parseJpFracIntJs(dRaw);
        const nv = parseJpFracIntJs(nRaw);
        if (dv <= 1 || nv <= 0) return '0,00';
        return formatExactFractionOrSentinelJs(ws, String(nv), String(dv), myrT || '', uT || '');
      });
      out = out.replace(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼:：∶\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋\\ue100-\\ue8ff])(?:([0-9,，]+)(\\s*と\\s*|[^\\S\\r\\n]+)?)?([\\u00bc-\\u00be\\u2150-\\u215f])(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, (_, wS, sepS, vCh, myrT, uT) => {
        if (wS && sepS && !sepS.includes('と') && (wS.includes(',') || wS.includes('，') || wS.length > 3)) return '0,00';
        const ratio = VULGAR_FRAC_RATIOS_JS[vCh];
        if (!ratio) return '0,00';
        return formatExactFractionOrSentinelJs(wS || '', String(ratio[0]), String(ratio[1]), myrT || '', uT || '');
      });
      out = out.replace(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼:：∶\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋\\ue100-\\ue8ff])(?:([0-9,，]+)(\\s*と\\s*|[^\\S\\r\\n]+))?([0-9,，]+)\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*([0-9,，]+)(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, (_, wS, sepS, nS, dS, myrT, uT) => {
        if (wS && sepS && !sepS.includes('と') && (wS.includes(',') || wS.includes('，') || wS.length > 3)) return '0,00';
        return formatExactFractionOrSentinelJs(wS || '', nS || '', dS || '', myrT || '', uT || '');
      });
      const stage3ResidueRe = /(?:(?:[0-9.,，一二三四五六七八九十百千万億兆京零〇]+\\s*)?分の\\s*[0-9.,，一二三四五六七八九十百千万億兆京零〇]+|(?<![A-Za-z])[0-9][0-9.,，]*[A-Za-z_]+[+＋\\-－−]?[0-9][0-9.,，]*|[0-9]*[一二三四五六七八九十億兆京零〇\\u2160-\\u2188\\u2460-\\u249b\\u24ea-\\u24ff\\u2776-\\u2793\\u3021-\\u3029\\u3251-\\u325f\\u32b1-\\u32bf]+[0-9.,，一二三四五六七八九十億兆京零〇\\u2160-\\u2188\\u2460-\\u249b\\u24ea-\\u24ff\\u2776-\\u2793\\u3021-\\u3029\\u3251-\\u325f\\u32b1-\\u32bf]*[0-9][0-9.,，]*|[0-9\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉][0-9.,，]*\\s*(?:と|又は|または|あるいは|もしくは|又|か|や|対|割る|わる|プラス|マイナス|かける|掛ける|足す|たす|引く|ひく|テラ|ギガ|メガ|キロ|ヘクト|デカ|デシ|センチ|ミリ|マイクロ|ナノ|ピコ|or|OR|and|AND|[xX]|[\\/／⁄∕÷⧸╱⟋➗\\\\＼∖╲⟍⧹∶∷﹕×✕✖＊\\*⋅∙·‧'’‘＇\\x60′٬٫+＋➕\\-－−➖±∓^＾&＆@＠%％‰‱=＝≠≒≈<＜>＞≦≧≤≥≪≫・･])\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]*|[0-9.,，．]*[\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉][0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼∖╲⟍⧹∶∷﹕\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\s]*)(?=\\s*([万千百]\\s*)?(mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g;
      for (let it = 0; it < 6; it++) {
        const nxtOut = out.replace(stage3ResidueRe, '0,00');
        if (nxtOut === out) break;
        out = nxtOut;
      }
      out = out.replace(/0,00\\s*[万千百]\\s*(?=(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|円)(?![A-Za-z]))/g, '0,00');
      out = out.replace(/(?<![0-9.,，．])([1-9])\\s*百\\s*([0-9]{2})\\s*(?=\\s*(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z]))/g, (_, g1, g2) => String(Number(g1) * 100 + Number(g2)));
      out = out.replace(/(?<![0-9.,，．])((?:[1-9](?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*))\\s*百(?=\\s*(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z]))/g, (_, g1, u1) => shiftExactDecimalStrJs(g1, 2, '', u1 || ''));
      out = out.replace(/(?<![0-9.,，．])([1-9])\\s*千\\s*([0-9]{3})\\s*(?=\\s*(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z]))/g, (_, g1, g2) => String(Number(g1) * 1000 + Number(g2)));
      out = out.replace(/(?<![0-9.,，．])((?:[1-9](?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*))\\s*千(?=\\s*(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z]))/g, (_, g1, u1) => shiftExactDecimalStrJs(g1, 3, '', u1 || ''));
      out = out.replace(/(?<![0-9.,，．])([1-9][0-9]?)\\s*万\\s*([0-9]{1,4}|[1-9][^\\S\\r\\n]*[,，][^\\S\\r\\n]*[0-9]{3})\\s*(?=\\s*(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z]))/g, (_, g1, g2) => String(Number(g1) * 10000 + Number(g2.replace(/[,，\\s]+/g, ''))));
      out = out.replace(/(?<![0-9.,，．])((?:[1-9][0-9]?(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*))\\s*万(?=\\s*(mAh|mah|MAH|Wh|wh|ml|mL|ML|L|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z]))/g, (_, g1, u1) => shiftExactDecimalStrJs(g1, 4, '', u1 || ''));
      out = out.replace(/[0-9.,，]*[万千百]\\s*[0-9][0-9.,，]*(?=\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?![A-Za-z]))/g, '0,00');
      const stage4CapRightRe = /(?<![0-9.,，．])(?:0,00|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?![A-Za-z])(?:\\s*(?:半(?![分額値減増端袋玉身月年日時世透永熟生径周円球面導体])|半分|半量|(?:と|や|の|[+＋➕])\\s*(?:半分|半量|一部|残り))|\\s*(?:の|のうち(?:の)?|の内(?:の)?|に対する|に対して)\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\\s*)?(?:半額|半値|半量|半分|倍|一部|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，一二三四五六七八九十百千万億兆]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆]+|[0-9一二三四五六七八九十百千万,，]+(?:\\.[0-9]+)?\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?))|(?:\\s*を\\s*(?:[^。、，！？!?\\n]{0,18}?(?:で\\s*)?(?:(?:割|わ)(?:っ|り|る|れ)|除(?:し|す))|[^。、，！？!?\\n]{0,14}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料|定価|通常価格|元値)[^。、，！？!?\\n]{0,10}?(?:に\\s*(?:(?:足|た)(?:し|す|した)|(?:加|くわ)え|加算|追加|上乗せ|プラス|掛け|かけ|乗じ)|から\\s*(?:(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|減じ))|[0-9一二三四五六七八九十]+\\s*等分|(?:[0-9一二三四五六七八九十]+(?:\\s*(?:つ|個|本|袋|箱|包|枚|回|日|人|口|パック|セット|段階))?|半分|半量|半額|小分け)\\s*に\\s*(?:(?:割|わ)(?:っ|り|る)|分け|わけ|分割|配分)|(?:[二三四五六七八九十2-9]|半分|半量|半額|倍|小分け)に\\s*し(?:た|て|ます)|(?:[0-9一二三四五六七八九十.]+\\s*)?倍\\s*(?:に\\s*)?し(?:た|て|ます)|[0-9一二三四五六七八九十.]+(?:\\s*(?:倍|割|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パー|percent|pct))?\\s*(?:に\\s*)?(?:掛け|かけ|乗じ|足し|たし|増やし|ふやし|減らし|へらし|し(?:た|て|ます))|(?:折半|山分け|半減|倍増|割り引|割引|値引き|値下げ|値上げ|希釈|薄め|換算|按分|分割)|(?:基準|ベース|もと|元|目安|参考)に)|\\s*に\\s*(?:[^。、，！？!?\\n]{0,18}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料)[^。、，！？!?\\n]{0,10}?)?(?:掛け|かけ|乗じ)|\\s*に\\s*[^。、，！？!?\\n]{0,14}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料)[^。、，！？!?\\n]{0,10}?(?:(?:足|た)(?:し|す|した)|(?:加|くわ)え|加算|プラス|上乗せ|追加)|\\s*から\\s*(?:[^。、，！？!?\\n]{0,20}?)?(?:引(?:い|き|く|いた)|減(?:ら|じ)|へら|差し引|割り引|割引|値引き|オフ|OFF)|\\s*より(?:も)?\\s*[^。、，！？!?\\n]{0,18}?(?:引(?:い|き|く|いた)|減(?:ら|り|っ|じ)|へら|少な|多(?:い|く)|増(?:え|や|し)|ふや|安(?:い|く)|高(?:い|く)|下が|上が|割引|値引き|オフ|OFF)|\\s*で\\s*(?:(?:割|わ)(?:っ|り|る|れ)|除(?:し|す))|\\s*(?:のうち|の内)(?:の)?\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\\s*)?(?:半分|半量|半額|倍|一部|[0-9,，.\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f一二三四五六七八九十百千万]+(?:\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?|mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包|袋|本|円|銭))?))|\\s*(?:[+＋➕×✕✖＊\\*⋅∙÷∕⁄±∓^＾]|※(?=\\s*(?:\\.[0-9]|[0-9]+\\.[0-9]|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]|[\\u00bc-\\u00be\\u2150-\\u215f]))|(?<![A-Za-z])[xX](?=\\s*[0-9\\u00bc-\\u00be\\u2150-\\u215f（(])|[\\-－−](?=\\s*[（(]?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*[)）]?\\s*(?:$|[。、，！？!?\\s)）\\]】]|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m(?![A-Za-z])))|[\\/／⧸╱⟋➗](?=\\s*[（(]?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*[)）]?(?![0-9.,，\\/／⁄∕÷⧸╱⟋➗\\s]*(?:分の|円|銭|ドル|税込|税抜|税別|mAh|mah|MAH|Wh|wh|W|w|kcal|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m|枚|個|粒|包|袋|本|点|つ|セット|箱|缶|パック|回|日|時間|分|秒|ヶ月|か月|カ月|年|月|週|種|種類|色|カラー|段階|位|冠|番|号|代|歳|才|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|倍|割|度|℃|V|A|Hz|章|節|項|[A-Za-z])))|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)\\s*[（(\\[［]?\\s*(?:半分|半量|[0-9]+(?:\\.[0-9]+)?[eE][+＋\\-－−]?[0-9]+|[一二三四五六七八九十百千万]+|[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))\\s*[)）\\]］]?(?:\\s*倍)?(?:\\s*(?:mAh|mah|MAH|Wh|wh|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包|袋|本)(?![A-Za-z]))?|\\s*(?:と|や|[+＋➕\\-－−])\\s*(?:あと|さらに|大さじ|小さじ|コップ)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:合|升|勺|カップ|杯|滴|オンス|oz|ポンド|lb|インチ|inch|フィート|ft)|(?:\\s*(?:と|や)\\s*|[^\\S\\r\\n]*)(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)(?![0-9.,，\\/／⁄∕÷⧸╱⟋➗\\s]*(?:分の|円|銭|ドル|税込|税抜|税別|mAh|mah|MAH|Wh|wh|W|w|kcal|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m|枚|個|粒|包|袋|本|点|つ|セット|箱|缶|パック|回|日|時間|分|秒|ヶ月|か月|カ月|年|月|週|種|種類|色|カラー|段階|位|冠|番|号|代|歳|才|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|倍|割|度|℃|V|A|Hz|章|節|項|[A-Za-z])))/g;
      const stage4YenRightRe = /(?<![0-9.,，．])(?:0,00|[0-9,，]+(?:\\.[0-9]+)?)\\s*円(?:\\s*(?:半額|半値|半分|分(?![割払])|(?:と|や|の|[+＋➕])\\s*(?:半額|半値|半分|一部))|\\s*[（(]?\\s*[0-9一二三四五六七八九十.]+\\s*(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パー(?![セツマカテトリクスプルキミ])|percent|PERCENT|pct|PCT|割)\\s*(?:OFF|off|オフ|引き?|割り?引き?|割引|増し?)\\s*[)）]?|\\s*(?:の|のうち(?:の)?|の内(?:の)?|に対する|に対して)\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\\s*)?(?:半額|半値|半量|半分|倍|一部|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，一二三四五六七八九十百千万億兆]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆]+|[0-9一二三四五六七八九十百千万,，]+(?:\\.[0-9]+)?\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?))|(?:\\s*を\\s*(?:[^。、，！？!?\\n]{0,18}?(?:で\\s*)?(?:(?:割|わ)(?:っ|り|る|れ)|除(?:し|す))|[^。、，！？!?\\n]{0,14}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料|定価|通常価格|元値)[^。、，！？!?\\n]{0,10}?(?:に\\s*(?:(?:足|た)(?:し|す|した)|(?:加|くわ)え|加算|追加|上乗せ|プラス|掛け|かけ|乗じ)|から\\s*(?:(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|減じ))|[0-9一二三四五六七八九十]+\\s*等分|(?:[0-9一二三四五六七八九十]+(?:\\s*(?:つ|個|本|袋|箱|包|枚|回|日|人|口|パック|セット|段階))?|半分|半量|半額|小分け)\\s*に\\s*(?:(?:割|わ)(?:っ|り|る)|分け|わけ|分割|配分)|(?:[二三四五六七八九十2-9]|半分|半量|半額|倍|小分け)に\\s*し(?:た|て|ます)|(?:[0-9一二三四五六七八九十.]+\\s*)?倍\\s*(?:に\\s*)?し(?:た|て|ます)|[0-9一二三四五六七八九十.]+(?:\\s*(?:倍|割|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パー|percent|pct))?\\s*(?:に\\s*)?(?:掛け|かけ|乗じ|足し|たし|増やし|ふやし|減らし|へらし|し(?:た|て|ます))|(?:折半|山分け|半減|倍増|割り引|割引|値引き|値下げ|値上げ|希釈|薄め|換算|按分|分割)|(?:基準|ベース|もと|元|目安|参考)に)|\\s*に\\s*(?:[^。、，！？!?\\n]{0,18}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料)[^。、，！？!?\\n]{0,10}?)?(?:掛け|かけ|乗じ)|\\s*に\\s*[^。、，！？!?\\n]{0,14}?(?:[0-9一二三四五六七八九十百千万]|半分|半量|半額|税|送料|手数料)[^。、，！？!?\\n]{0,10}?(?:(?:足|た)(?:し|す|した)|(?:加|くわ)え|加算|プラス|上乗せ|追加)|\\s*から\\s*(?:[^。、，！？!?\\n]{0,20}?)?(?:引(?:い|き|く|いた)|減(?:ら|じ)|へら|差し引|割り引|割引|値引き|オフ|OFF)|\\s*より(?:も)?\\s*[^。、，！？!?\\n]{0,18}?(?:引(?:い|き|く|いた)|減(?:ら|り|っ|じ)|へら|少な|多(?:い|く)|増(?:え|や|し)|ふや|安(?:い|く)|高(?:い|く)|下が|上が|割引|値引き|オフ|OFF)|\\s*で\\s*(?:(?:割|わ)(?:っ|り|る|れ)|除(?:し|す))|\\s*(?:のうち|の内)(?:の)?\\s*(?:(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった|せいぜい|少なくとも|最大(?:で)?|最小(?:で)?|最低(?:でも)?|最高(?:で)?|平均|実質)\\s*)?(?:半分|半量|半額|倍|一部|[0-9,，.\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f一二三四五六七八九十百千万]+(?:\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))|倍|割(?:り(?:引|増)|(?![りれ]))(?:\\s*[0-9一二三四五六七八九]+\\s*分(?![間で]))?|mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包|袋|本|円|銭))?))|\\s*(?:[+＋➕×✕✖＊\\*⋅∙÷∕⁄±∓^＾]|※(?=\\s*(?:\\.[0-9]|[0-9]+\\.[0-9]|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]|[\\u00bc-\\u00be\\u2150-\\u215f]))|(?<![A-Za-z])[xX](?=\\s*[0-9\\u00bc-\\u00be\\u2150-\\u215f（(])|[\\-－−](?=\\s*[（(]?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*[)）]?\\s*(?:$|[。、，！？!?\\s)）\\]】]|円|銭))|[\\/／⧸╱⟋➗](?=\\s*[（(]?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*[)）]?(?![0-9.,，\\/／⁄∕÷⧸╱⟋➗\\s]*(?:分の|円|銭|ドル|税込|税抜|税別|mAh|mah|MAH|Wh|wh|W|w|kcal|ml|mL|ML|L|cc|dl|dL|cl|cL|μL|μl|kg|g|mg|μg|cm|センチ|mm|ミリ|メートル|m|枚|個|粒|包|袋|本|点|つ|セット|箱|缶|パック|回|日|時間|分|秒|ヶ月|か月|カ月|年|月|週|種|種類|色|カラー|段階|位|冠|番|号|代|歳|才|%|％|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|倍|割|度|℃|V|A|Hz|章|節|項|[A-Za-z])))|プラス|マイナス|足す|たす|引く|ひく|かける|掛ける|割る|わる)\\s*(?:半額|[（(\\[［]?\\s*(?:半分|半量|[0-9]+(?:\\.[0-9]+)?[eE][+＋\\-－−]?[0-9]+|[一二三四五六七八九十百千万]+|[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+(?:\\s*と\\s*[0-9.,，\\/／⁄∕÷⧸╱⟋➗\\u00bc-\\u00be\\u2150-\\u215f]+)*|(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+))\\s*[)）\\]］]?(?:\\s*倍)?)(?:\\s*(?:円|銭))?|\\s*(?:と|や)\\s*(?:あと|さらに)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)(?:\\s*(?:円|銭))?(?![0-9.,，\\s]*(?:mAh|mah|MAH|Wh|wh|W|w|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|袋|本|点|つ|セット|回|日|時間|分|秒|年|月|週|種|色|%|％|パーセント|ﾊﾟｰｾﾝﾄ|[A-Za-z]))|\\s*に\\s*(?:あと|さらに)?\\s*(?:[0-9,，一二三四五六七八九十百千万億兆零〇]+\\s*分の\\s*[0-9,，一二三四五六七八九十百千万億兆零〇]+|[0-9,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9,，]+|[\\u00bc-\\u00be\\u2150-\\u215f]|[0-9,，]+(?:\\.[0-9]+)?)\\s*(?:円|銭)\\s*(?:追加|足し|足す|加え|上乗せ|加算)|\\s*[0-9,，]+\\s*銭)/g;
      for (let it4 = 0; it4 < 6; it4++) {
        let nxtR = out.replace(stage4CapRightRe, '0,00ml ');
        nxtR = nxtR.replace(stage4YenRightRe, '0,00円 ');
        if (nxtR === out) break;
        out = nxtR;
      }
      out = out.replace(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼:：∶\\ue100-\\ue8ff])([0-9]+(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9]+)+(?:\\.[0-9]+)?)(?=\\s*(?:mAh|mah|MAH|Wh|wh|kcal|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|枚|個|粒|包|袋|本|点|つ|回|日|食|杯|人前|滴|W|w|%|％)(?![A-Za-z]))/g, (full, g1) => /^[1-9][0-9]{0,2}(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9]{3})+(?:\\.[0-9]+)?$/.test(g1) ? g1.replace(/[,，\\s]+/g, '') : g1);
      out = out.replace(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗\\\\＼:：∶\\ue100-\\ue8ff])([0-9]+(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9]+)+(?:\\.[0-9]+)?)(?=\\s*円)/g, (full, g1) => {
        if (!/^[1-9][0-9]{0,2}(?:(?:[^\\S\\r\\n]*[,，][^\\S\\r\\n]*|[^\\S\\r\\n]+)[0-9]{3})+(?:\\.[0-9]{1,2})?$/.test(g1)) return g1;
        const pts = g1.split('.');
        const dg = pts[0].replace(/[,，\\s]+/g, '');
        const rem = dg.length % 3 || 3;
        const ch = [dg.slice(0, rem)];
        for (let i = rem; i < dg.length; i += 3) ch.push(dg.slice(i, i + 3));
        return ch.join(',') + (pts.length > 1 ? '.' + pts[1] : '');
      });
      return unmaskVerifiedIdTokensJs(out, savedIds);
    }

    function cleanEcProductTitle(rawTitle) {
      let txt = preprocessMultilineSpecBodyJs(String(rawTitle || '')).replace(/[\\r\\n\\u2028\\u2029\\v\\f\\t]+/g, ' ').trim();
      txt = txt.replace(/^(?:Amazon(?:\\.co\\.jp|\\.com)?|楽天市場|Yahoo!ショッピング|Qoo10)\\s*[:：\\-|｜]\\s*/i, ' ');
      txt = txt.replace(/\\[Qoo10\\]|\\b[0-9]\\+[0-9][★☆♪✨]*/gi, ' ');
      let detectedBrand = '';
      const bm = txt.match(/【\\s*([A-Za-z0-9ァ-ヶー＆&・]{2,18})(?:\\s*公式)?\\s*】/);
      if (bm && !/公式|送料|ポイント|限定|セール|ランキング|位|セット|無料|クーポン|発送|正規品|メガ割|Qoo10|Amazon|楽天|詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル|お試し|トライアル|ミニ|大容量|サンプル|試供品|別売|付属|同梱|旧/i.test(bm[1])) {
        detectedBrand = bm[1];
      }
      const rawHasRefillTag = /詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル/.test(txt) && !/(?:詰め替え|詰替|レフィル|リフィル)[^】）)\\s]{0,6}(?:別売|なし|不可|非対応)/.test(txt);
      let cleanedKeepUnits = txt;
      for (const pat of RBRAIN.ec_title_noise_patterns.slice(0, -1)) cleanedKeepUnits = cleanedKeepUnits.replace(new RegExp(pat, 'gi'), ' ');
      cleanedKeepUnits = cleanedKeepUnits.replace(/[★☆♪✨※]+/g, ' ').replace(/^[！!:：\\-|｜\\/／・\\s　]+/, '');
      let protectedTitle = cleanedKeepUnits.replace(/([0-9０-９][^\\S\\r\\n]*)([\\/／])([^\\S\\r\\n]*[0-9０-９])/g, (_, p1, sl, p3) => p1 + (sl === '/' ? '\\ue0f0' : '\\ue0f1') + p3);
      protectedTitle = protectedTitle.replace(/((?:ml|mL|ML|L|ℓ|㍑|㎖|cc|㏄|kg|㎏|g|㌘|mg|㎎|cm|㎝|㌢|mm|㎜|m|㍍|リットル|グラム|メートル)[^\\S\\r\\n]*)([\\/／])([^\\S\\r\\n]*[0-9０-９.,，]+(?![^\\S\\r\\n]*(?:円|税込|税抜|枚|個|粒|包|袋|本|セット|mAh|Wh|W|kcal|g|kg|mg|ml|mL|L|cm|mm)))/gi, (_, p1, sl, p3) => p1 + (sl === '/' ? '\\ue0f0' : '\\ue0f1') + p3);
      const segs = protectedTitle.split(/[｜|\\/／]| - | ― /).map((s) => s.replace(/\\ue0f0/g, '/').replace(/\\ue0f1/g, '／').replace(/^[\\s　\\-―—–\\/／|｜・:：,、！!]+|[\\s　\\-―—–\\/／|｜・:：,、！!]+$/g, '')).filter((s) => s.length >= 2 && !['ビューティー', 'コスメ', '家電', '食品', 'ファッション'].includes(s));
      const formalRaw = (segs[0] || cleanedKeepUnits.replace(/\\s+/g, ' ').trim()).replace(/\\s{2,}/g, ' ');
      const formalNoParens = formalRaw.replace(/\\s*[（(][^）)]{1,56}[）)]/g, ' ').replace(/\\s*[（(][^）)]*$/g, ' ').replace(/\\s{2,}/g, ' ').trim();
      let formal = (formalNoParens || formalRaw);
      const formalNormChk = normCapNumericStrJs(formal);
      if (hasMalformedSepCapJs(formalNormChk)) {
        formal = stripMalformedSepCapJs(formalNormChk).replace(/\\s{2,}/g, ' ').trim();
      }
      if (rawHasRefillTag && formal && !/詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル/.test(formal)) {
        formal = formal + ' 詰め替え';
      }
      formal = formal.slice(0, 56);
      if (!detectedBrand) {
        const le = formal.match(/^([A-Za-z][A-Za-z0-9&\\-]{0,15})\\s+(.{2,})$/);
        if (le && !['USB', 'LED', 'UV', 'SPF', 'PA', 'TYPE', 'CICA'].includes(le[1].toUpperCase())) detectedBrand = le[1].trim();
      }
      const forSpoken = formal.replace(LONGEST_UNIT_QTY_RE, ' ').replace(/\\s{2,}/g, ' ').trim();
      const genericTails = new Set(['美容液', '導入美容液', '化粧水', '乳液', 'トナーパッド', 'フェイスマスク', 'シートマスク', '韓国コスメ', 'スキンケア', '練り香水', '香水', 'モバイルバッテリー', '急速充電器', '充電ケーブル', 'お取り寄せ', 'メンズ', 'レディース', '小型', '直挿し', '軽量', '無香料', 'ストレッチ', 'ストレート', '2点セット', '3点セット', 'ブラック', 'ホワイト', 'シルバー', 'グレー', 'ピンク', 'ブルー', 'ネイビー', 'ベージュ', 'ブラウン']);
      let tokens = forSpoken.split(' ').filter(Boolean);
      if (detectedBrand && tokens.length >= 2 && tokens[0].toLowerCase() === detectedBrand.toLowerCase()) tokens = tokens.slice(1);
      const techPrefixes = new Set(['usb', 'usb-c', 'type-c', 'led', 'uv', 'spf', 'pa', 'type', 'cica']);
      while (tokens.length >= 2 && (genericTails.has(tokens[tokens.length - 1]) || /^(?:ver\\.?[0-9]+(?:\\.[0-9]+)?|[0-9]+\\.[0-9]+)$/i.test(tokens[tokens.length - 1])) && tokens.slice(0, -1).join('').length >= 3 && !techPrefixes.has(tokens.slice(0, -1).join(' ').toLowerCase())) tokens.pop();
      const shortT = [];
      for (const tk of tokens) {
        if (shortT.join('').length >= 16 && shortT.length >= 1) break;
        shortT.push(tk);
      }
      return { brand: detectedBrand, spoken: shortT.join(' ').trim() || forSpoken.slice(0, 20) || formal.slice(0, 20), formal };
    }

    function stripNegatedCorrectionSpans(text) {
      let s = String(text || '');
      if (!s.includes('ではなく') && !s.includes('じゃなく')) return s;
      s = s.replace(/(?<![ァ-ヶー一-龠0-9０-９A-Za-z])(?:お?水|加水)[をがはも]?(?:では|じゃ)なく(?:て)?[、，\\s]*(?=(?!\\s*(?:[0-9０-９]|お?水|加水|お湯|熱湯))[^\\s。！？!?\\n\\r])/g, '水は使わず、');
      s = s.replace(/(?<![ァ-ヶー一-龠0-9０-９A-Za-z])(?:サラダ)?油[をがはも]?(?:では|じゃ)なく(?:て)?[、，\\s]*(?=(?!\\s*(?:大さじ|小さじ|[0-9０-９]|(?:サラダ)?油))[^\\s。！？!?\\n\\r])/g, '油は使わず、');
      const qtyCorrRe = /((?:お?水|加水量?|お湯|熱湯|(?:サラダ)?油)[をがはも]?\\s*)(?:(?:大さじ|小さじ)\\s*(?:[0-9０-９]+\\s*と\\s*[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９一二三]+(?:\\.[0-9０-９]+|\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+)?)\\s*(?:杯半|杯)?|(?:[0-9０-９]+\\s*と\\s*[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９一二三]+(?:\\.[0-9０-９]+|\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+)?)\\s*(?:ml|mL|L|cc|カップ半|カップ|g|kg|mg|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|秒|分|枚|粒|本|杯半|杯))[にでとへを]?(?:では|じゃ)なく(?:て)?[、，\\s]*/g;
      s = s.replace(qtyCorrRe, (match, g1, offset, fullStr) => {
        const after = fullStr.slice(offset + match.length);
        return /^(?:お?水|加水|お湯|熱湯|(?:サラダ)?油)/.test(after) ? '' : g1;
      });
      s = s.replace(/[0-9０-９]+\\s*と\\s*[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+\\s*(?:mAh|mah|Wh|kcal|ml|mL|ML|L|ℓ|㎖|cc|kg|㎏|g|mg|㎎|cm|㎝|センチ|mm|㎜|メートル|m|ミリリットル|リットル|キログラム|ミリグラム|グラム|センチメートル|ミリメートル|時間|分|秒|カップ|杯|枚|個|粒|包|袋|本)[にでとへを]?(?:では|じゃ)なく(?:て)?[、，\\s]*(?=[^\\s。！？!?\\n\\r])/gi, '');
      s = s.replace(/([^。！？!?\\n\\r、，はがもをにへでと（()）「」]{1,28}?)(?<!わけ)(?<!だけで)(?<!ばかりで)[にでとへを]?(?:では|じゃ)なく(?:て)?[、，\\s]*(?=[^\\s。！？!?\\n\\r])/g, '');
      return s;
    }

    function classifyProductTaxonomy(titleText, evidenceText) {
      const titleClean = stripNegatedCorrectionSpans(titleText);
      const evClean = stripNegatedCorrectionSpans(evidenceText);
      const fullText = titleClean + '\\n' + evClean;
      const titleLow = titleClean.toLowerCase();
      const fullLow = fullText.toLowerCase();
      const isBundle = /[＆&].{1,16}(バーム|オイル|化粧水|美容液|クリーム|パック)|([2-9２-９]点セット)/.test(titleClean);

      const priority = [
        'pet_care_goods', 'beauty_hair_appliance', 'tablet_capsule_supplement', 'drink_powder_cup',
        'apparel_wear', 'pouch_bag', 'fabric_trimmer', 'wipe_cloth_cleaner', 'tableware_mug_kitchen',
        'plug_in_powerbank', 'cable_organizer', 'chilled_sweets_bakery', 'skillet_steam_food', 'wash_off_cleanser',
        'sheet_mask_pad', 'color_swatch', 'spray_mist', 'jar_balm_tin', 'pump_bottle', 'tube_cream', 'dropper_bottle',
      ];
      let bestMech = '';
      let bestMS = 0;
      for (const mid of priority) {
        const mobj = RBRAIN.container_mechanics[mid];
        if (!mobj) continue;
        const exRx = mobj.exclude_regex ? new RegExp(mobj.exclude_regex, 'i') : null;
        const detRxG = new RegExp(mobj.detect_regex, 'gi');
        const detRx = new RegExp(mobj.detect_regex, 'i');
        if (exRx && exRx.test(titleClean)) continue;
        if (exRx && !detRx.test(titleClean) && exRx.test(fullText)) continue;
        const tHits = (titleClean.match(detRxG) || []).length;
        const bHits = (evClean.match(detRxG) || []).length;
        const washBoost = (mid === 'wash_off_cleanser' && /洗い流|すすいで|すすぐ|泡切れ|濡れた手/.test(fullText)) ? 6 : 0;
        const sc = tHits * 5 + bHits * 2 + washBoost;
        if (sc > bestMS) { bestMS = sc; bestMech = mid; }
      }

      let bestLegal = '';
      let bestLS = 0;
      for (const [lid, lobj] of Object.entries(RBRAIN.legal_classes)) {
        let sc = 0;
        for (const kw of lobj.keywords) {
          const kl = kw.toLowerCase();
          if (kl === 'パン' && fullLow.includes('パンツ')) continue;
          if (titleLow.includes(kl)) sc += 4;
          else if (fullLow.includes(kl)) sc += 1;
        }
        if (lid === 'pet_goods' && /犬用|猫用|ペット用|肉球/.test(fullText)) sc += 15;
        if (lid === 'quasi_drug' && /医薬部外品|薬用/.test(fullText)) sc += 10;
        if (sc > bestLS) { bestLS = sc; bestLegal = lid; }
      }

      const identityConfident = bestMS > 0 || bestLS >= 4;
      if (!identityConfident) {
        return { identityConfident: false, legalClass: 'unknown', mechId: 'unknown', proofProfile: 'skincare_serum', rinseMode: 'unknown', targetActor: 'neutral_hand', isBundle };
      }
      if (!bestMech) {
        const fb = { pet_goods: 'pet_care_goods', apparel_bag: 'apparel_wear', cosmetic: 'dropper_bottle', quasi_drug: 'tube_cream', drink_supplement: 'tablet_capsule_supplement', food: 'skillet_steam_food', gadget: 'plug_in_powerbank', household: 'tableware_mug_kitchen' };
        bestMech = fb[bestLegal] || 'dropper_bottle';
      }
      if (!bestLegal) {
        const m2l = { pet_care_goods: 'pet_goods', apparel_wear: 'apparel_bag', pouch_bag: 'apparel_bag', beauty_hair_appliance: 'gadget', plug_in_powerbank: 'gadget', cable_organizer: 'gadget', tablet_capsule_supplement: 'drink_supplement', drink_powder_cup: 'drink_supplement', chilled_sweets_bakery: 'food', skillet_steam_food: 'food', fabric_trimmer: 'household', wipe_cloth_cleaner: 'household', tableware_mug_kitchen: 'household' };
        bestLegal = m2l[bestMech] || 'cosmetic';
      }
      const mInfo = RBRAIN.container_mechanics[bestMech];
      const targetActor = bestMech === 'pet_care_goods' ? 'pet_owner' : (/メンズ|男性向け|男向け|ひげ/.test(fullText) ? 'male_hand' : 'neutral_hand');
      return { identityConfident: true, legalClass: bestLegal, mechId: bestMech, proofProfile: mInfo.proof_profile, rinseMode: mInfo.rinse_mode || 'n/a', targetActor, isBundle };
    }

    function extractPriceAndSpecs(text, titleCtx = '') {
      const effText = stripNegatedCorrectionSpans(text);
      const price = extractVerifiedSellingPriceJs(effText, titleCtx);
      const capRes = extractTargetProductCapacityJs(effText, true, titleCtx);
      return { price, cap: capRes.cap, hasCapConflict: capRes.hasConflict, headOnlyCap: capRes.headOnlyCap };
    }

    function universalHookForMeritJs(merit) {
      if (merit.includes('シワ')) return '出かける前に、シワが気になったことない？';
      if (merit.includes('洗濯機')) return '手洗いが面倒で、着るのを後回しにしてない？';
      if (merit.includes('シルエット')) return '着てみたら、思ってたシルエットと違ったことない？';
      if (merit.includes('透けにく')) return '明るい場所で、透けてないか気になったことない？';
      if (merit.includes('首元')) return '何回か洗ったら、首元がヨレてたことない？';
      if (merit.includes('軽くて')) return '重くて、手元で扱いにくかったことない？';
      if (merit.includes('前髪') || merit.includes('毛先')) {
        const part = (merit.includes('前髪') && merit.includes('毛先')) ? '前髪や毛先' : (merit.includes('前髪') ? '前髪' : '毛先');
        return '出かける直前、' + part + 'がまとまらなかったことない？';
      }
      if (merit.includes('毛玉')) return 'お気に入りの服、毛玉が目立ってきたことない？';
      if (merit.includes('曇り')) return 'レンズが曇って、何度も拭き直したことない？';
      if (merit.includes('自立')) return '置いたら倒れて、出し入れしにくかったことない？';
      if (merit.includes('温度を保')) return '飲もうとしたら、もうぬるくなってたことない？';
      if (merit.includes('結露')) return '飲み物を置いたら、机が結露で濡れてたことない？';
      if (merit.includes('溶かしやす')) return merit.includes('ダマ') ? '粉を溶かしたら、ダマが残ったことない？' : '粉がなかなか溶けなくて、困ったことない？';
      if (merit.includes('小粒')) return '粒が大きくて、飲むのがつらかったことない？';
      if (merit.includes('飲みやすい')) return '飲みにくくて、続かなかったことない？';
      if (merit.includes('におい')) return 'においが気になって、使うのをやめたことない？';
      if (merit.includes('なめらか') || merit.includes('濃厚')) return '買ってみたら、思ってた味と違ったことない？';
      if (merit.includes('ベタつき')) return 'ベタつきが気になって、使わなくなったことない？';
      if (merit.includes('なじむ')) return 'なじむまで待つのが面倒で、塗るのを飛ばしてない？';
      return '買ってみたら、思ってた使い心地と違ったことない？';
    }

    function composeUniversalEvidenceEpisode(posAndFactSents, spoken, fullName, mechLabel, mechId) {
      const usable = posAndFactSents
        .map((s) => s.replace(/^(?:口コミ|レビュー|特徴|仕様|説明)\\s*[:：]\\s*/, '').replace(/^[\\s　。！]+|[\\s　。！]+$/g, ''))
        .filter((s) => s.length >= 6 && !META_IGNORANCE_RE.test(s) && !PHARMA_RE.test(s) && !OFFER_RE.test(s) && !SPEC_RECIT_RE.test(s));
      if (!usable.length) return null;
      const joined = usable.join(' / ');
      const isFoodDrink = ['chilled_sweets_bakery', 'skillet_steam_food', 'drink_powder_cup'].includes(mechId);
      const isHair = ['beauty_hair_appliance', 'hair_oil_milk'].includes(mechId);
      const isWipe = mechId === 'wipe_cloth_cleaner';
      const isHandheld = ['plug_in_powerbank', 'cable_organizer', 'beauty_hair_appliance', 'fabric_trimmer', 'pouch_bag', 'tableware_mug_kitchen', 'wipe_cloth_cleaner'].includes(mechId);
      const isSupp = ['tablet_capsule_supplement', 'drink_powder_cup'].includes(mechId);
      const meritBits = [];
      const meritPats = [
        [/シワになりにく/, 'シワになりにくい', true],
        [/洗濯機(?:で洗え(?!ません|ない)|OK|対応(?!して(?:いません|いない)))/, '洗濯機で洗えて扱いやすい', true],
        [/体型カバー|シルエットがきれ/, 'シルエットがすっきりまとまる', true],
        [/透けにく/, '透けにくくて気兼ねなく使いやすい', true],
        [/首元.{0,6}ヨレにく/, '首元がヨレにくくて着回しやすい', true],
        [/(?<!味が)(?<!香りが)(?<!仕上がりが)(?:本体が?|容器が?|とても|すごく|かなり|持ち運びも?)?(?:軽量|軽くて|軽い(?:ので|から))/, '軽くて手元で扱いやすい', isHandheld],
        [/(?:前髪|毛先).{0,14}(?:整え|セット|まとま|直し|巻き|通し|使いやす)/, (joined.includes('前髪') && joined.includes('毛先')) ? '前髪や毛先もサッと整えやすい' : (joined.includes('前髪') ? '前髪をサッと整えやすい' : '毛先をサッと整えやすい'), isHair],
        [/毛玉.{0,8}(?:カット|取れ|落ち)(?!ません|ない|ず|にく)/, '毛玉をサッとお手入れできる', true],
        [/くもり止め|曇り止め|曇り対策/, joined.includes('拭') ? 'サッと拭けてレンズの曇り対策に使いやすい' : 'レンズの曇り対策に使いやすい', isWipe],
        [/自立(?:し(?:て|ます)|する|型|設計)(?!ません|ない)/, joined.includes('出し入れ') ? '置いたまま自立して出し入れしやすい' : '置いたまま自立する', true],
        [/(?:保温|保冷)(?:機能|構造|効果|力|対応|ができ|に優れ|で|も|・)/, '飲み頃の温度を保ちやすい', true],
        [/結露しない|結露しにく/, /机|デスク|テーブル|濡れ/.test(joined) ? '結露しにくくて机が濡れにくい' : '結露しにくい', true],
        [/ダマにならな|ダマになりにく|溶けやす/, /シェイク|シェイカー|振っ/.test(joined) ? 'シェイクしてサッと溶かしやすい' : (joined.includes('ダマ') ? 'ダマになりにくくて溶かしやすい' : 'サッと溶かしやすい'), mechId === 'drink_powder_cup' && !/(?:氷|アイス|チョコ|バター|飴|キャンディ)[がはも]?\\s*溶け/.test(joined)],
        [/小粒.{0,12}飲みやす|飲みやす.{0,12}小粒/, '小粒で飲みやすい', isSupp],
        [/飲みやす/, /クセ|くせ/.test(joined) ? 'クセが少なくて飲みやすい' : '飲みやすい', isSupp],
        [/無香料|無臭|においが気になら/, 'においが気になりにくい', !/(?:容器|箱|外箱|パッケージ)は?(?:無臭|無香料)/.test(joined)],
        [/なめらか/, '口当たりがなめらかで食べやすい', isFoodDrink],
        [/濃厚/, '濃厚な味わいで満足感がある', isFoodDrink],
        [/ベタつかず|ベタつかない|べたつかない|ペタつかず|さらっと|サラッと/, 'ベタつきにくい', true],
        [/なじみが良|なじみが早|すっとなじ|スッとなじ|伸びが良|伸びがいい/, 'すっとなじむ', true],
      ];
      for (const [rx, ph, allowedMech] of meritPats) {
        if (allowedMech && rx.test(joined) && !meritBits.some((b) => ph.includes(b) || b.includes(ph))) meritBits.push(ph);
        if (meritBits.length >= 2) break;
      }
      if (!meritBits.length) return null;
      const shortCat = String(mechLabel || 'アイテム').split('（')[0].split('・')[0];
      const core = meritBits.length === 2 ? meritBits.join('し、') : meritBits[0];
      const l1 = universalHookForMeritJs(meritBits[0]);
      const l2 = 'これは' + core + 'から、普段使いにちょうどいい。';
      const l3 = '気になってた人は' + fullName + '、詳細を左下から見てみて。';
      return {
        angle_id: 'skeptic_flip',
        evidence_backed: true,
        title: '確認済み仕様・使用感ベースの実演編（原文準拠）',
        demand_vs: '使い心地や仕様が合うか迷いやすい' + shortCat + '選び',
        scene_summary: '確認済み特徴（' + core + '）を手元実演で見せる1場面',
        benefit_core: meritBits[0],
        lines_3clip: [compressToBudget(l1, 38), compressToBudget(l2, 38), compressToBudget(l3, 38)],
      };
    }

    const PROHIB_SENT_RE = /使用しないで|使わないで|ないで(?:ください|下さい)|ないでね|なきよう|(?<!しか)使えません|(?<!しか)使えない|使用できません|使用できない|でき(?:ません|ない)|おやめください|おやめ|避けてください|避けて|お避け|控えてください|控えて|お控え|禁止|厳禁|使用不可|不可|不向き|向きません|向かない|向いてい(?:ません|ない)|おすすめしません|推奨しません|非推奨|推奨され(?:ません|ていません|ていない|ない)|非対応|対応して(?:いません|いない|おらず)|対応(?:し(?:ません|ない)|せず)|入っていません|入っておりません|付いて(?:いません|いない|おらず)|搭載して(?:いません|いない|おらず)|内蔵して(?:いません|いない|おらず)|装備して(?:いません|いない|おらず)|付属(?:して(?:いません|いない|おらず)|し(?:ません|ない))|[一-龠ぁ-んァ-ヶー]{1,10}(?:ない|ずにおく)(?:ほう|方)が(?:いい|良い|よさそう|無難|賢明|安全)|(?:避けた|控えた|やめた|止めた)(?:ほう|方)が(?:いい|良い|無難|安全)|(?:食洗機|レンジ|電子レンジ|洗濯機|乾燥機)[はをがも]?\\s*使わ(?:ずに?|ないで|ません|ない)|(?:お皿|皿|食洗機|レンジ|電子レンジ|オーブン|トースター|洗濯機|乾燥機|ピンセット|スパチュラ|ポンプ|スポイト|ケース|フタ|ふた|蓋|ベッド|枕元|寝室)[はをがもでには]{0,3}\\s*使いません|手洗い(?:のみ|専用|だけ|です|して|推奨|をおすすめ|で洗)|洗え(?:ません|ない)|入れられ(?:ません|ない)|温められ(?:ません|ない)|解凍でき(?:ません|ない)|加熱でき(?:ません|ない)|充電でき(?:ません|ない)|給電でき(?:ません|ない)|出力でき(?:ません|ない)|溶け(?:ません|ない|ず)|食べられ(?:ません|ない)|飲め(?:ません|ない)|着られ(?:ません|ない)|履け(?:ません|ない)|反応し(?:ません|ない)|動作し(?:ません|ない)|焼けません|焼けない/;
    const HEDGED_DENIAL_SENT_RE = /(?<![こ])とは[、，\\s]*[^。！？!?\\n]{0,18}(?:思(?:わない|いません|わなかった|いませんでした|えない|えません|えなかった|えませんでした)|感じ(?:ない|ません|なかった|ませんでした)|言え(?:ない|ません|なかった|ませんでした)|いえ(?:ない|ません|なかった|ませんでした)|限ら(?:ない|ません)|ません|ない|ありません|なかった|ありませんでした|ず|ぬ|かねます|かねる|難い|がたい)(?=[。！？!?、，\\s]|$|ので|から|し|が|けど|です)|とまで(?:は)?[、，\\s]*[^。！？!?\\n]{1,18}(?:ません|ない|ありません|ず|いか)|(?:という)?わけでは(?:ない|ありません|なく)|(?:という)?わけじゃ(?:ない|ありません|なく)|(?:はず|わけ|筈|訳)[がはも]?\\s*(?:ない|ありません|なかっ)|ばかりでは(?:ない|ありません)|どころか|からといって|に越したことは(?:ない|ありません)|(?:という|といった|ような)?(?:保証|確証|根拠|証拠|実感|効果|変化|メリット|良さ|意味|自信|機能|性能|構造|能力|効力|余裕|ゆとり|たるみ|端子|コネクタ|ケーブル|コード|スタンド|フタ|ふた|蓋|キャップ|スパチュラ|ピンセット|ポンプ|スポイト|持ち手|取っ手)[はがもに]?\\s*(?:ない|ありません|なし|なく|ゼロ|残ら(?:ない|ず)|残りません|見当たら|感じられ|得られ|わから|分から)|(?:解凍(?:する)?|温め(?:る)?|加熱(?:する)?|冷蔵(?:する)?|冷凍(?:する)?|洗う|洗浄(?:する)?|充電(?:する)?|使(?:う|用する))\\s*(?:必要[はがも]?\\s*(?:ない|ありません|なし|なく)|ことは?(?:ない|ありません))|(?:事実|本当|真実|正確|本当のこと|効果|おかげ|お陰|作用|実力|力|せい|結果|感想|体験|実績|レビュー|口コミ|調理法|焼き方|作り方|レシピ|手順|方法|分量|話|説明|商品|製品|もの)(?:では|じゃ)(?:ない|ありません|ないです|なく|なかった|ありませんでした)|ではありません|ではないです|ではありませんでした|じゃありません|(?:信用|信頼|信じ|アテに|あてに)(?:でき(?:ない|ません|なかった|ませんでした)|られ(?:ない|ません|なかった|ませんでした)|がたい|難い|なら(?:ない|ません)|しな(?:い|いで))|(?:というのは|なんて|という話は|という口コミは|という宣伝は|との記載は|という評判は|というレビューは)?\\s*(?:嘘|ウソ|うそ|嘘っぱち|デマ|間違い|誤り|誤記|誤植|誤解|誇張|誇大|過大|過大広告|誇大広告|言い過ぎ|大げさ|事実無根|フェイク|サクラ|ステマ|やらせ|騙され|だまされ|裏切られ|ハズレ|はずれ|真っ赤な嘘|看板に偽り)(?:です|だ|でした|だった|ですね|かも|だと思|[。！？!?\\s]|$)|(?:というのは|との記載は|という口コミは|という宣伝は|という評判は).{0,16}(?:違いま|違う|違った|逆で|ありえな|あり得な|疑問|微妙|怪し|無理があ)|(?:なんてこと|なんて事|ということ|という事|ようなこと|ような事)[はがも]?\\s*(?:ない|ありません|なかった|ありませんでした|一切な)|(?:なんて|など)[、，\\s]*(?:ない|ありません|なかった|ありませんでした|存在しな|見つからな|ありえな|あり得な)|見つかり(?:ません|ませんでした)|見つから(?:ない|ず|なかった)|見当たり(?:ません|ませんでした)|存在し(?:ません|ない)|出会(?:え(?:ません|ない|ず)|ったこと[はがも]?\\s*(?:ない|ありません))|(?:よれない|ベタつかない|崩れない|使いやすい|飲みやすい|溶けやすい|シワになりにくい|断線しにくい|焼ける)ことは(?:ない|ありません|なかった|ありませんでした)|(?:まだ|未だ).{0,22}(?:試して|使って|使用して|塗って|着て|履いて|食べて|飲んで|焼いて|洗って|洗濯して|開けて|開封して|確認して|検証して|実感して|届いて)?(?:いません|いない|ないです|おらず|ません|みていません|みていない)|(?:試して|使って|使用して|塗って|着て|履いて|食べて|飲んで|焼いて|洗って|洗濯して|開封して|確認して|検証して)(?:いません|いない|ないです|おらず|みていません|みていない)|(?:試し|使っ|使用し|塗っ|飲ん|食べ|着|洗っ)たこと[はがも]?\\s*(?:ない|ありません)|これから(?:買|購入|注文|試し|使い|使用し|塗り|着て|食べて|飲んで|焼き|洗い|確認し|検証し)|(?:明日|今度|週末|来週|今晩|今夜).{0,12}(?:試し|使ってみ|塗ってみ|着てみ|食べてみ|飲んでみ)|未使用|未開封|到着待ち|配達待ち|入荷待ち|届くのが楽しみ|届いたら(?:試し|使)|(?:届いた|買った|購入した|開けた)ばかりで.{0,18}(?:分から|わから|これから|まだ|不明)|(?:試す|確かめる|検証する|確認する)(?:ため|目的)|(?:のか|かどうか|かというと|か(?![らりも]))[はもがを、，\\s]*(?:まだ|これから|今後|明日|ちょっと|正直|実際|本当のところ)?\\s*(?:分か(?:りません|らない|らず)|わか(?:りません|らない|らず)|不明|未確認|未検証|微妙|疑問|謎|怪し|難し|不安|心配|気にな|様子|検証|調査|確認|検討|迷っ|お試し|試し|使ってみ|知り|教え|予定|これから|何とも|なんとも|判断)|何とも(?:言え|いえ)(?:ません|ない)|なんとも(?:言え|いえ)(?:ません|ない)|判断(?:でき(?:ません|ない)|しかね)|(?:と|だと|なら|れば|たら)\\s*(?:いい(?:のに|な|なぁ|ね|です(?:ね|が)?|のですが|んだけど|けど)|良い(?:のに|な|です(?:ね|が)?|のですが|んだけど|けど)|嬉しい(?:な|のに|のですが|んだけど)|うれしい(?:な|のに|のですが|んだけど)|助かるのに|ありがたいのに)|(?:があれば|があったら|があるなら).{0,16}(?:いい|良|嬉し|うれし|買い|購入|欲し|ほし|教え|知り|試し|使い)|(?:なら|たら|れば|のなら|とすれば|としたら|のであれば|であれば)(?:ば)?[、，\\s]*(?:買い|購入|注文|欲し|ほし|試し|使い|使いた|リピ|検討|選び|最高なのに)|(?<!ありが)(?<!めで)(?<!平)(?<!冷)(?<!重)(?<!眠)(?<!リピートし)(?<!リピし)(?<!また買い)(?<!また購入し)[ぁ-ん一-龠ァ-ヶー]たい(?:です|だ|な|なぁ|ね|よ|と思|もの|方|人|けど|が|[。．！？!?\\s]|$)|(?:て|で)(?:ほしい|欲しい)(?:です|な|[。．！？!?\\s]|$)|(?:購入|買う|試す|使う|検証|確認|開封|開発|制作|製造)(?:予定|つもり|前)(?:です|だ|[。．！？!?\\s]|$)|(?:欲し|ほし)(?:いです|いな|くて|[。．！？!?\\s]|$)|買うか迷|購入を?迷|検討中|調査中|検証中|開発中|研究中|試作中|企画中|予約中|注文中|配送中|様子見|探(?:し|せ|さ|す|そう)|お探し|さがし(?:て|中)|(?:作|つく|開発|企画|試作|研究)(?:り|りたい|って|る予定|るつもり|中)|(?:願っ|祈っ)て(?:いま|ます|おり)|気になって(?:いま|おり|ます|る)|候補に(?:入れて|して)|カートに(?:入れて|入って)|買い物かごに|羨まし|うらやまし|個人差があ|人それぞれ|(?:肌質|人|日|体調|季節)に(?:よりま|よる|よって)|次第(?:です|だ)|教えて(?:ください|下さい|ほしい|欲しい|いただけますか|もらえますか)|おすすめ(?:は|を|があれば|を知りたい)|(?:は|って)?ありますか(?=[。．！？!?\\s]|$)|目指し(?:ました|てい|た|て開発|て作)|(?:理想|目標|条件|希望|願望)(?:です|だ|でした)|(?:のに|んだけどな|のですが)[。．！？!?\\s]*$|って\\s*(?:本当|ホント|マジ|どう|嘘)|(?:を|に|と|ことを)\\s*期待して(?:購入|買い|注文|いま|ます|まし)|期待を込めて|期待してい(?:た|ました)(?:こと|もの|効果)?(?:です|だ|でした)?|(?:と期待してい(?:た|ました)|と思ってい(?:た|ました)|と信じてい(?:た|ました)|と楽しみにしてい(?:た|ました))[。．\\s]*$|(?:(?:最初は?|初めは?|買う前は?|使う前は?)\\s*)?(?:そう\\s*)?(?:思っ(?:て)?|考えて|信じて|期待して)い(?:た|ました)|(?:そんな|そのような|都合の(?:いい|良い)|うまい|夢のような|魔法のような)[^。！？!?\\n]{0,16}(?:ない|ありません|なかった|ありませんでした)|(?:かもしれ(?:ません|ない)|といい(?:です|な)|だといい|であってほしい|だと思いたい|はずだった|はずでした|つもりだった)|[？?]\\s*$|(?<!いい)(?:でしょうか|ですか|ますか|かしら|だろうか|どうなんだろう|どうなんでしょう|気になります|気になるところです)[。．\\s]*$|一概に(?:は)?[^。！？!?\\n]{1,22}(?:ない|ません|ありません|ず)|必ずしも[^。！？!?\\n]{1,22}(?:ない|ません|ありません|ず)|断言(?:は|も|でき)(?:ない|ません)|言い切(?:れない|れません)|疑問(?:です|が残|だ)|期待外れ|(?:良|よ)く(?:は)?(?:ない|なかった|ありません)|(?:使い|飲み|洗い|持ち|溶け)やすく(?:は)?(?:ない|なかった|ありません)|(?:効果|変化|違い|良さ|メリット)[をがはも]?.{0,6}感じ(?:ない|ません|られず|られない)|(?:満足|快適|ラク|清潔|ぴったり|好き)(?:では|じゃ)(?:ない|ありません)|満足(?:できな|していな|せず)|(?:口コミ|レビュー|評判|噂|パッケージ|説明欄?|説明文|表記|記載|公式|公式サイト|メーカー|広告|宣伝|サイト|記事|雑誌|ブログ|SNS|インスタ|TikTok|ネット|動画|テレビ|友人|友達|知人|母|姉|妹|娘|家族|同僚|店員|スタッフ|美容部員)(?:によると|によれば|を見ると|を読むと|で見た(?:のですが|ところ)?|で聞いた|(?:の話|の記載|の説明)では|いわく|曰く)|と[、，\\s]*(?:[一-龠ァ-ヶーA-Za-z0-9]{1,14}(?:さん|ちゃん|氏|様|達|たち)?[がはもにでからより]{1,3}[、，\\s]*)?(?:言っ|言わ|いっ|話し|語っ|教え|勧め|薦め|褒め|絶賛|評価|紹介|書いて|書かれ|記載さ|表記さ|載っ|掲載|投稿|噂さ)|(?:友人|友達|知人|母|姉|妹|娘|妻|夫|彼|彼女|家族|同僚|先輩|後輩|店員|スタッフ|美容部員|インフルエンサー|YouTuber)(?:が|は|も|から|に|いわく|曰く).{0,28}(?:言っ|いっ|話し|教え|勧め|薦め|褒め|絶賛|使っ|愛用|良い|いい)|(?:口コミ|レビュー|SNS|インスタ|TikTok|ネット|広告|宣伝)(?:では|で|に|には|上で|によると).{0,28}(?:言わ|言っ|書か|書いて|記載|載っ|話題|評判|人気|紹介|見まし|見た|聞き)|(?:という|との)(?:噂|うわさ|話|声|評判|口コミ|レビュー|情報|宣伝|広告|触れ込み|謳い文句|キャッチコピー)|(?:書いて|書かれ|記載され|表記され|載って|掲載され|言われ|謳われ|宣伝され|聞い|写し|転記し|コピペし|コピーし|引用し|抜き出し|抜粋し)(?:て)?(?:ある|いる|いた|あった|た)?だけ|例文|見本文|サンプル文|ダミー文|テスト文|テンプレ(?:ート)?文|プレースホルダー|架空|フィクション|創作|捏造|仮想|たとえ話|例え話|(?:見本|お手本|参考例|記入例|入力例|練習用)(?:です|だ|でした)|[一-龠ァ-ヶーA-Za-z0-9０-９]{1,16}限定(?:の説明|のレシピ|の分量|の時間|の手順|の条件|の話|です|だ|でした)|(?:^|[（(【［\\[※＊*])\\s*(?:サンプル|ダミー|テスト|見本|例文|例|仮|仮データ|プレースホルダー|架空|フィクション|創作|捏造|誤記|誤植|未確認|未検証|不明|嘘|ウソ|NG|ボツ|却下|削除|撤回)\\s*(?:[）)】］\\]]|です|だ|でした|$)|(?:サンプル|ダミー|テスト|仮|見本|例|練習|検証|実験|AI|自動生成)の?(?:文|文章|テキスト|データ|入力|感想|レビュー|口コミ|体験|投稿|記述|記載|コメント|出力)|(?:使わず|使わないで|塗らず|塗らないで|試さず|買わず)(?:に)?(?:書い|過ごし|メイクし)|(?:使っていなかった|塗っていなかった|使わなかった|塗らなかった)(?:日|時|とき|朝)|(?:無視|撤回|取り消|取消|破棄|削除)し(?:て|ます)|忘れて(?:ください|下さい)|間違いでした|誤りでした|(?:この|その|あの|上の?|前の?|上記の?|以上の?|前述の?|先ほどの?|さっきの?)\\s*(?:口コミ|レビュー|感想|体験談|評価|コメント|説明|説明文|文章|文|話|記述|手順|やり方|使い方|焼き方|調理法|レシピ)\\s*(?:は|が|も|を|については|に関しては)[^。！？!?\\n]{0,24}(?:(?:間違(?:い|っ|え)|誤(?:り|っ))(?!な(?:く|い)|では(?:なく|ない|ありません))|誤記|誤植|ミス|嘘|ウソ|デマ|フェイク|虚偽|無効|撤回|取り消|取消|削除|破棄|(?:変更|改定|廃止)(?:済み|済)|(?:他商品|別商品|他製品|別製品|他の?(?:商品|製品|モデル)|別の?(?:商品|製品|モデル)|他社(?:品|製品)?|旧(?:商品|製品|モデル)|従来品|比較対象|比較用)(?!\\s*(?:より|と比べて|に比べ)))|だけでは[、，\\s]*[^。！？!?\\n]{0,24}(?:ません|ない|ありません|ず|無理|不可|ダメ|駄目|不十分|足り)|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|枚|袋|箱|セット|台|つ)分(?:の|です|だ|でした)|(?:合計|総計|トータル|セット全体|全部合わせて)(?:の|で)[0-9０-９一二三四五六七八九十]|ここから(?:は|先は?)?[、，\\s]*(?!(?:本品|当商品|この商品)の)[^。！？!?\\n]{1,28}(?:説明|話|手順|お手入れ|洗い方|記載|紹介|仕様|レビュー|感想)|(?:これ|それ|あれ|以上|上記|ここ|先ほど|今)(?:の説明|の手順|の文)?は[^。！？!?\\n]{0,28}(?:レシピ|作り方|焼き方|分量|ときの量|時の量|場合の量|ときの時間|時の時間|場合の時間|分の時間|目安の時間|条件|説明|話|文言|コピー|記載|表記|受け売り|引用|例|感想|レビュー|口コミ|評価|体験|体験談|使用感|データ|結果|数値|仕様|性能|特徴|効果|実績)(?:です|だ|でした)|(?:みたい|よう)(?:です|だ|でした|だった)[。．\\s]*$|(?:ような)?気が(?:しま(?:す|した)|する|した)|(?:と聞(?:いた|きまし|いて)|と書いてあ(?:った|りまし)|と書かれ(?:てい(?:た|ます|ました)|た)|と見(?:た|まし)|と評判(?:だ|です|だった|でした)|らしい(?:です)?|とのこと(?:です|でした)?|そうで(?:す|した)|と謳われ[^。！？!?\\n]{0,10}|と宣伝され[^。！？!?\\n]{0,10}|と紹介され[^。！？!?\\n]{0,10})$/;
    const NEGATED_DEFECT_RELIEF_RE = /よれない|よれず|ヨレない|ヨレず|崩れない|崩れず|(?:ベタ|べた|ペタ)つか(?:ない|ず)|張らない|張らず|垂れない|垂れず|焦げない|焦げず|くっつかない|くっつかず|ダマにならない|ダマにならず|漏れない|漏れず|破れない|破れず|折れない|折れず|割れ(?:ない|ず)|断線しない|ピリピリせず|ピリピリしない|ピリつかず|ピリつかない|飛び散らず|飛び散らない|広がりすぎない|つけすぎない|つけすぎたくない|失敗したくない|[一-龠ぁ-んァ-ヶー]{1,10}すぎ(?:ない|ず|ません|なかった|ませんでした|たくな|になりにく|ることもな|る心配[はがも]?な)|(?:良|よ|最高|便利|快適|美味し|おいし|可愛|かわい|凄|すご|優秀|好き|助かり|ラク|楽)すぎ|(?:よれる|ヨレる|ベタつく|べたつく|崩れる|漏れる|焦げる|割れる)(?:ことも|心配|不安|感じ|ストレス)[はがも]?\\s*(?:ない|ありません|なく|ゼロ)|(?:手間|ストレス|問題|不満|不便|不快|難点|欠点|デメリット|心配|不安|違和感|負担|抵抗)[がもは]?\\s*(?:ない|なく|ありません|なし|ゼロ|フリー|いら|要ら|省け|減っ|かから(?:ない|ず)|感じ(?:ない|ず|ません))|悪く(?:は)?(?:ない|ありません|なかっ)|遅く(?:は)?(?:ない|ありません|なかっ)|面倒(?:では|じゃ|くさく)(?:ない|なく|ありません)|苦手な?(?:私|人|方|自分)(?:でも|にも)/g;
    const NON_TARGET_REFERENT_RE = /(?:他社|他ブランド|別ブランド|他メーカー|別メーカー|某社|某ブランド|某メーカー|競合|類似品?|姉妹品?|系列品?|よそ)|別(?:の|商品|製品|アイテム|モデル|バージョン|タイプ|ライン|シリーズ|処方|カラー|色|香り|サイズ|品番|型番)|(?:他|ほか)の(?:商品|製品|アイテム|モデル|バージョン|タイプ|ライン|シリーズ|もの|やつ|方|ほう|美容液|セラム|化粧水|ローション|クリーム|パッド|オイル|バーム|香水|サプリ|プロテイン|餃子|食品|ケーブル|コード|バッテリー|パンツ|服|マグ|[一-龠ァ-ヶー]{2,12}[はがもならだとで])|(?:旧|旧型|旧作|旧版|旧仕様|旧処方|前作|先代|従来|現行外|廃盤|リニューアル前|改良前|変更前)(?:の|品|製品|商品|モデル|バージョン|タイプ|ライン|シリーズ|処方|仕様|ほう|方|焼き方|作り方|使い方)?|(?:以前|昔|(?:^|[、，\\s]|これより)前)(?:に(?:使ってい(?:た|る)|愛用してい(?:た|る)|買っ(?:た|てい)|購入し(?:た|てい))|から使ってい(?:た|る)|の)\\s*(?:別|他|ほか)?の?(?:品|製品|商品|モデル|バージョン|タイプ|処方|仕様|もの|やつ|ほう|方|焼き方|作り方|使い方|[一-龠ァ-ヶー]{2,12})|(?:去年|昨年|一昨年|おととし|先月|先週|この前|当時|今まで|これまで|[0-9０-９一二三四五六七八九十]+(?:年|ヶ月|か月|カ月|週間)前)(?:まで|に|から)?\\s*(?:使ってい(?:た|る)|愛用してい(?:た|る)|使用してい(?:た|る)|買っ(?:た|てい)|購入し(?:た|てい))|(?:使ってい|愛用してい|使用してい)た(?:もの|やつ|商品|製品|アイテム|ほう|方|美容液|セラム|化粧水|ローション|クリーム|パッド|クレンジング|オイル|バーム|香水|サプリ|餃子|ケーブル|コード|バッテリー)[はがもならだと]|(?:これ|この[一-龠ァ-ヶーA-Za-z0-9]{1,12}|本品|当商品|今回の[一-龠ァ-ヶー]{1,10})(?:と(?:は)?違っ?て|と異なり|ではなく|じゃなく|のおかげでは|よりも?|以外の)|(?:下地|ファンデ|ファンデーション|日焼け止め|パウダー)を?(?:変えたら|替えたら|のおかげで)|(?:一緒に買った|おまけの|試供品の|セットのもう片方の|比較した|乗り換え前の|乗り換えた先の)[一-龠ァ-ヶーA-Za-z0-9]{1,16}|比較(?:用|対象|元|先|品|商品|製品)|サンプル品|テスト品|試作品|借りた|借り物|別(?:容器|ボトル|本体|メーカー|店舗|ショップ)|(?:実際に?|本当に?|今回)?(?:使っ|使用し|試し|買っ|購入し|測っ|検証し)(?:てい)?たのは(?!本品|この商品)[^。！？!?\\n]{1,24}(?:モデル|タイプ|バージョン|版|サイズ|長さ|容量|方|ほう|品|製品|商品)|(?:メーカー|公式|広告|宣伝|PR|パッケージ|箱|ブランド|販売元|ショップ|LP|サイト|商品ページ|営業|店員|ネット|SNS)の?(?:文言|記載|表記|表現|コピー|宣伝|宣伝文句|謳い文句|うたい文句|キャッチコピー|売り文句|触れ込み|説明|主張|アピール|文句|受け売り|引用)(?:[はがではも]|です|だ|でした|の通り|どおり)|(?:キャッチコピー|宣伝文句|謳い文句|うたい文句|売り文句|触れ込み|広告文|PR文|紹介文|公式説明|商品説明文|パッケージ記載)(?:[はがもでは]|です|だ|でした|の通り|どおり)|(?:理想|目標|希望|願望|求める)(?:の)?(?:条件|商品|美容液|セラム|化粧水|クリーム|アイテム|形|像)(?:[はがもを]|です|だ|を書|を挙げ)|^(?:理想|目標|希望|願望|夢|条件|基準|求める条件|理想形|ベスト|本当)[はがも、，\\s]/;
    const NON_PROD_VOL_WT_PAT_SRC = '[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:ml|mL|L|cc|mg|g|kg)(?![A-Za-z])';
    const NON_PRODUCT_QTY_SPAN_RE = new RegExp(
      '(?:(?<!天然)(?<!炭酸)(?<!精製)(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?:量)?(?!餃子)|加水量?|差し水|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳|(?:サラダ|ごま|オリーブ)?(?<!醤)(?<!しょう)(?<!ラー)油|オイル|醤油|しょうゆ|しょう油|料理酒|みりん|だし|出汁|タレ|たれ|つけだれ|調味料|砂糖|塩)(?:(?:や|と|・|または|又は)(?:お?水|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳))*\\\\s*(?:の(?:量|分量))?\\\\s*(?:[をはがもにでと、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*' +
      NON_PROD_VOL_WT_PAT_SRC + '(?:\\\\s*(?:から|〜|~|～|\\\\-|または|又は|あるいは|と|や|・)\\\\s*' + NON_PROD_VOL_WT_PAT_SRC + ')*|' +
      NON_PROD_VOL_WT_PAT_SRC + '\\\\s*[）)]*\\\\s*(?:の\\\\s*(?:(?<!天然)(?<!炭酸)(?<!精製)(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳|(?:サラダ|ごま)?油|醤油)|(?:を|に|へ|ほど|程度|くらい|ぐらい)?\\\\s*(?:加え|入れ|足し|足す|注い|注ぎ|注ぐ|ひい|引い|ひく|引く|混ぜ|溶か|割っ|割り|沸か)|で\\\\s*(?:蒸し焼き|溶か|割っ|割り|希釈|薄め))|' +
      '(?:梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|台紙)(?:のみ|単体|込み|込|時|用|全体)?(?:の?(?:重量|重さ|総重量|質量|容量|サイズ|寸法|外寸|内寸|幅|横幅|縦|高さ|長さ|全長|奥行き?|奥行|厚み?|厚さ|直径|三辺合計))?\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:幅|横幅|縦|高さ|長さ|全長|奥行き?|奥行|厚み?|厚さ|直径)?\\\\s*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|ml|mL|L|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '(?:空き?(?:瓶|容器|ボトル|缶|箱|ケース|チューブ|ジャー)|(?:キャップ|フタ|ふた|蓋|スポイト|ポンプ|ノズル|スパチュラ|ピンセット|計量スプーン))(?:の?(?:重量|重さ|総重量|質量|容量|サイズ|寸法|長さ|高さ|幅|直径))?\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|ml|mL|cc|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '(?:容器|ボトル|瓶|缶|箱|袋|ケース)(?:(?:のみ|単体|込み|込|だけ)|の?(?:重量|重さ|総重量|質量|サイズ|寸法|外寸|内寸|幅|横幅|縦|高さ|長さ|全長|奥行き?|奥行|厚み?|厚さ|直径))\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '箱\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])\\\\s*(?:[（(]\\\\s*(?:梱包|発送|配送|外箱|化粧箱|内箱|箱|パッケージ|包装|容器|ボトル|風袋)[^）)]*[）)]|の\\\\s*(?:外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|容器))|' +
      '(?:総|全体|本体|商品|製品|容器|ボトル|瓶|缶)?(?:の)?(?<!正味)(?<!内容)(?:重量|重さ|質量)\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg)(?![A-Za-z])|' +
      '(?:1|一)(?:個|粒|枚|包|切れ|切)(?:あたり|当たり|につき|分)?(?:の?(?:重さ|重量|質量|内容量|容量|サイズ|長さ|大きさ|目安量?|分量|量))?\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|ml|mL|cc|cm|センチ|mm)(?![A-Za-z])|' +
      '(?:1|一)(?:回|食|人前|杯|日|滴)(?:あたり|当たり|分|につき)?\\\\s*(?:の?(?:使用量|目安量?|摂取量|分量|量|重さ|重量))?\\\\s*(?:[をはがもにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:ml|mL|L|cc|mg|g|kg|粒(?!入り|入)|包|袋(?!セット)|枚(?!入り|入)|滴|回)(?![A-Za-z])|' +
      '[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋|食|杯|回|人前|cm|mm)(?![A-Za-z])\\\\s*[）)]*\\\\s*(?:あたり|当たり|につき|単価)|' +
      '[0-9,]+(?:\\\\.[0-9]+)?\\\\s*円(?:\\\\s*[（(]税込[)）])?\\\\s*[\\\\/／]\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋)(?![A-Za-z])|' +
      '(?:栄養成分(?:表示)?)\\\\s*[（(:：はがも、，\\\\s]*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:g|mg|ml|mL)(?:\\\\s*(?:あたり|当たり))?[）)]?|' +
      '(?:たんぱく質|タンパク質|蛋白質|脂質|炭水化物|糖質|糖類|食物繊維|食塩相当量|塩分(?:相当量)?|ナトリウム|カルシウム|鉄分|亜鉛|マグネシウム|カリウム|コラーゲン|ヒアルロン酸|カフェイン|ポリフェノール)\\\\s*(?:[はがもを、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:kg|g|mg)(?![A-Za-z])|' +
      '(?:1|一)(?:個|粒|枚|包|本|袋|切|切れ|回|日|食|杯|人前)(?:あたり|当たり|につき|分|の?(?:価格|値段|料金|単価|コスト))?\\\\s*(?:[はがもで、，:：＝=（(\\\\s])*(?:税込\\\\s*|税抜\\\\s*|約\\\\s*|およそ\\\\s*)*[0-9,]+(?:\\\\.[0-9]+)?\\\\s*円|' +
      '[0-9]+\\\\s*(?:粒|包|袋|枚|滴)\\\\s*(?:ずつ|程度|ほど|くらい|ぐらい|を目安|が|でも|(?:を|ずつ)?\\\\s*(?:飲|噛|なめて|溶か|手にと|手に取|取り出し))|' +
      '(?:幅|横幅|縦|高さ|奥行き?|奥行|厚み?|厚さ|直径|外径|内径|口径|底径|全高|全幅|外寸|内寸|三辺合計|マチ|身幅|着丈|袖丈|肩幅|股下|総丈|ウエスト|ヒップ)\\\\s*(?:[はがもを、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '(?:身長|体重|耐荷重)\\\\s*[:：はがもをで]?\\\\s*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:cm|センチ|mm|メートル|m|kg|g)(?![A-Za-z])|' +
      '(?:フライパン|鍋|お皿|食洗機|庫内|(?:スマホ)?ケース|コンセント|ベッド|枕元|外箱|化粧箱|段ボール|ダンボール)(?:の(?:直径|サイズ|高さ|幅|奥行き|厚さ|厚み)|から|まで)\\\\s*(?:[をはがもにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '(?:直径|高さ|幅|奥行き|厚さ|厚み|サイズ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:cm|センチ|mm|メートル|m)(?![A-Za-z])\\\\s*の\\\\s*(?:フライパン|鍋|お皿|食洗機|庫内|(?:スマホ)?ケース|棚|引き出し|外箱|化粧箱|段ボール|ダンボール)|' +
      '(?<![A-Za-z0-9.])[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])\\\\s*(?:〜|~|～|から|\\\\-|－|または|もしくは|ないし)\\\\s*(?:約\\\\s*|およそ\\\\s*)?[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '(?<![A-Za-z0-9.])[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:〜|~|～|から|または|もしくは|ないし)\\\\s*(?:約\\\\s*|およそ\\\\s*)?[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '(?:(?:約|およそ|大体|だいたい|ほぼ|[~〜～]|最大(?:で)?|最小(?:で)?|最低|最高|上限|下限|平均|実質|推定|想定|予定|見込み|概算|目安|仮|少なくとも|せいぜい|たかだか|合計|総計)(?:の?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|長さ|枚数|個数|粒数))?\\\\s*(?:[はがもを、，:：＝=（(]\\\\s*)*)[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|mg|g|kg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|袋入り|袋入|本入り|本入|本セット|個セット|点セット|袋セット|枚|個|粒|包|袋|本)(?![A-Za-z])(?:(?:\\\\s*(?:以下|未満|以内|以上|超(?![え])|を?超え(?:る|ます|ない|ず|ません)|に満た(?:ない|ず|ません)|から(?!といって)|〜|~|～|まで(?!に)|前後|程度|ほど|くらい|ぐらい|足らず|たらず|見当|目安|近く|前半|後半|(?:と|＋|\\\\+)\\\\s*(?:少々|少し)|より(?:多|少な|大き|小さ|長|短|重|軽)|[とにがはもをで]?\\\\s*(?:なる|する)?\\\\s*(?:予定|見込み|見通し|想定|概算|試算|見積(?:もり)?|目安|仮)|に?(?:なりそう|変更|訂正|改定)|(?:では|じゃ)(?:ありません|ない|なく)|(?:サイズ|タイプ|セット|ボトル|パック)?\\\\s*も(?:あります|ございます|ご用意|販売|展開|選べ)|だった|でした|でしたら|だったら|であれば|なら|かも(?:しれ)?|と思われ|と予想))|(?:弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|台(?![所車座目])))|' +
      '(?:サンプル|試供品|テスター|おまけ|特典|ノベルティ|別売(?:り)?(?:品)?)(?:の?(?:内容量|正味量|容量|重さ|重量|サイズ|長さ))?\\\\s*(?:[はがもをにで、，:：＝=（(]\\\\s*)*(?:約|およそ)?\\\\s*[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本|cm|センチ|mm|メートル|m)(?![A-Za-z])|' +
      '[0-9]+(?:\\\\.[0-9]+)?\\\\s*(?:ml|mL|L|cc|kg|g|mg|枚|個|粒|包|本)(?![A-Za-z])\\\\s*(?:の\\\\s*)?(?:サンプル|試供品|テスター|おまけ|特典|ノベルティ)',
      'gi'
    );
    const COOKING_INGR_CLAUSE_RE = /(?<!天然)(?<!炭酸)(?<!精製)(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?:量)?(?!餃子)|加水量?|差し水|お湯|熱湯|ぬるま湯|牛乳|ミルク|豆乳|(?:サラダ|ごま|オリーブ)?(?<!醤)(?<!しょう)(?<!ラー)油|醤油|しょうゆ|しょう油|料理酒|みりん|だし|出汁|タレ|たれ|つけだれ|スープ|砂糖|塩/;
    const PACKAGING_CLAUSE_RE = /梱包|発送時|配送時|輸送時|出荷時|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|空き?(?:瓶|容器|ボトル|缶|箱|ケース|チューブ|ジャー)|(?:容器|ボトル|箱|缶|瓶|ケース)(?:のみ|単体|込み|込)/;
    const EXPLICIT_NET_CAP_RE = /(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量)\\s*(?:[はがをも、，:：＝=（(]\\s*)*(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉万千百十億])((?:[1-9][0-9]{0,5}(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:mAh|ml|mL|kg|mg|g|L|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包))(?![A-Za-z])/i;
    const INCOMPAT_MECH_CAP_RE = {
      skillet_steam_food: /(?:mAh|ml|mL|L|mg|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      chilled_sweets_bakery: /(?:mAh|ml|mL|L|mg|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      plug_in_powerbank: /(?:ml|mL|L|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包|枚入り|枚入)$/i,
      beauty_hair_appliance: /(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包|枚入り|枚入)$/i,
      fabric_trimmer: /(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包|枚入り|枚入)$/i,
      cable_organizer: /(?:ml|mL|L|mAh|kg|mg|g|粒入り|粒入|粒|包|枚入り|枚入)$/i,
      apparel_wear: /(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包)$/i,
      pouch_bag: /(?:ml|mL|L|mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包)$/i,
      tableware_mug_kitchen: /(?:mAh|kg|mg|g|cm|センチ|メートル|m|粒入り|粒入|粒|包)$/i,
      wipe_cloth_cleaner: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      drink_powder_cup: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      pet_care_goods: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      tablet_capsule_supplement: /(?:mAh|ml|mL|L|cm|センチ|メートル|m)$/i,
      dropper_bottle: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      pump_bottle: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      spray_mist: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      tube_cream: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      jar_balm_tin: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      wash_off_cleanser: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      sheet_mask_pad: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
      color_swatch: /(?:mAh|cm|センチ|メートル|m|粒入り|粒入|粒)$/i,
    };
    function filterCapDispByMechanicsJs(capDisp, mechId) {
      if (!capDisp || capDisp.startsWith('未確認') || !mechId) return capDisp || '未確認';
      const incompatRx = INCOMPAT_MECH_CAP_RE[mechId];
      if (!incompatRx) return capDisp;
      const kept = capDisp.split('/').map((pt) => pt.trim()).filter((pt) => pt && !incompatRx.test(normalizeQtyToken(pt)));
      return kept.length ? kept.join(' / ') : '未確認';
    }
    const PRODUCT_CATEGORY_GROUPS = [
      ['導入美容液', '美容液', 'セラム', 'アンプル', 'エッセンス'],
      ['拭き取り化粧水', '化粧水', 'ローション', 'トナー'],
      ['乳液', 'エマルジョン', 'ミルク'],
      ['フェイスクリーム', 'ナイトクリーム', 'アイクリーム', 'ハンドクリーム', 'ボディクリーム', '肉球クリーム', 'クリーム'],
      ['クレンジングバーム', 'クレンジングオイル', 'クレンジングジェル', 'クレンジング', 'メイク落とし'],
      ['洗顔フォーム', '洗顔料', '洗顔石鹸', 'ハンドソープ', 'ボディソープ', 'ソープ', '石鹸'],
      ['トナーパッド', '拭き取りパッド', 'シートマスク', 'フェイスマスク', 'フェイスパック', 'パッド', 'マスク', 'パック'],
      ['練り香水', '固形バーム', 'マルチバーム', 'リップバーム', 'バーム', '香水', 'フレグランス', 'オードトワレ', 'コロン'],
      ['ヘアオイル', 'ヘアミルク', 'ヘアミスト', 'トリートメント', 'コンディショナー', 'ヘアパック'],
      ['シャンプー'],
      ['日焼け止め', 'UVジェル', 'UVミルク', 'UVクリーム', 'サンスクリーン'],
      ['化粧下地', 'プライマー', 'ファンデーション', 'ファンデ', 'コンシーラー', 'フェイスパウダー'],
      ['リップティント', 'リップスティック', '口紅', 'リップ', 'グロス'],
      ['ヘアアイロン', 'ストレートアイロン', 'カールアイロン', 'ドライヤー'],
      ['モバイルバッテリー', 'バッテリー'],
      ['急速充電器', 'ACアダプター', 'ACアダプタ', '充電器', 'アダプター', 'アダプタ'],
      ['充電ケーブル', '充電コード', '延長コード', 'USBケーブル', 'USB-Cケーブル', 'Type-Cケーブル', 'ケーブル', 'コード'],
      ['イヤホン', 'イヤフォン', 'ヘッドホン', 'ヘッドフォン'],
      ['スマホケース', 'iPhoneケース'],
      ['ポーチ', 'トートバッグ', 'ショルダーバッグ', 'バッグ', 'リュック'],
      ['ワイドパンツ', 'スラックス', 'デニム', 'パンツ', 'ズボン', 'スカート'],
      ['Tシャツ', 'カットソー', 'シャツ', 'ブラウス', 'ニット', 'セーター', 'パーカー', 'ジャケット', 'コート'],
      ['毛玉取り器', '毛玉取り', '毛玉クリーナー'],
      ['メガネ拭き', '眼鏡拭き', 'クロス', 'クリーナーシート'],
      ['マグカップ', 'タンブラー', 'コップ', 'カップ', 'グラス'],
      ['お皿', '小皿', '皿', 'プレート', 'ボウル', '茶碗', 'コースター', 'スプーン', 'フォーク', '箸'],
      ['冷凍餃子', '水餃子', '餃子', 'ぎょうざ', 'ギョーザ'],
      ['ハンバーグ', 'からあげ', '唐揚げ', '焼売', 'シュウマイ', 'コロッケ', 'チャーハン'],
      ['冷凍チーズケーキ', 'チーズケーキ', '冷凍ケーキ', 'ケーキ', 'タルト', 'プリン', 'シュークリーム', 'アイス'],
      ['プロテイン', '青汁', 'スムージー', '粉末ドリンク', 'コラーゲンパウダー'],
      ['鉄分サプリ', 'サプリメント', 'サプリ', '錠剤', 'カプセル'],
    ];
    const REFILL_VARIANT_WORD_RE = /詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル|スペア|交換用?(?:カートリッジ|パッド|フィルター)/;
    const TRIAL_VARIANT_WORD_RE = /お試し(?:サイズ|用|品|セット|パック)?|トライアル(?:サイズ|用|品|セット|キット)?|ミニ(?:サイズ|ボトル|チューブ|缶)?|トラベル(?:サイズ|用|セット|キット)?|携帯(?:サイズ|用)?|ハーフサイズ|スモールサイズ/;
    const LARGE_VARIANT_WORD_RE = /大容量(?:サイズ|タイプ|パック)?|ジャンボ(?:サイズ)?|ビッグサイズ|ラージサイズ|特大(?:サイズ)?|お?徳用(?:サイズ)?|業務用(?:サイズ)?|ファミリーサイズ/;
    const MULTISET_VARIANT_TITLE_RE = /[2-9２-９]\\s*(?:個|本|点|袋|箱|枚|缶|パック)セット|まとめ買い/;
    const TARGET_IS_REFILL_STMT_RE = /(?:^|[。！？!?\\n\\r]\\s*)(?:本品|この商品|当商品|本製品|こちら)は[、，\\s]*(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|専用|タイプ|パック|パウチ)?(?:です|になります|となります|仕様です)(?![^。！？!?\\n\\r]*(?:では|じゃ)(?:ありません|ない))/;
    const TARGET_IS_REFILL_STMT_G_RE = /(?:^|[。！？!?\\n\\r]\\s*)(?:本品|この商品|当商品|本製品|こちら)は[、，\\s]*(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|専用|タイプ|パック|パウチ)?(?:です|になります|となります|仕様です)(?![^。！？!?\\n\\r]*(?:では|じゃ)(?:ありません|ない))/g;
    const SEPARATE_MAIN_PRODUCT_SPEC_RE = /(?:本品|本体|現品|通常(?:品|サイズ)|標準サイズ|レギュラー(?:品|サイズ))(?:の?(?:内容量|正味量|正味重量|内容重量|容量|重さ|重量|サイズ|販売価格|当店価格|価格|お値段|値段))?\\s*(?:[はが:：＝=]\\s*|\\s*[1-9０-９])/;
    const ACCESSORY_OR_OTHER_SKU_PREFIX_RE = /付属(?:品|の)|同梱(?:品|の)|セットの|別売(?:り)?|オプション|おまけ|特典|ノベルティ|試供品|サンプル|テスター|ギフト(?:ボックス|箱|袋|用)?|専用(?:ポンプ|ボトル|ケース|ホルダー|スタンド|ポーチ|箱|袋|キャップ|フタ|スプーン|スパチュラ)|別サイズ|他サイズ|サイズ違い|別容量|姉妹品|シリーズ品|従来品|旧(?:品|商品|モデル)/;
    const ALL_CAP_QTY_SCRUB_ONE_RE = /[0-9]+(?:\\.[0-9]+)?\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本セット|個セット|点セット|袋セット|cm|センチ|mm|メートル|m)(?![A-Za-z])/i;

    function evidenceIdentifiesTargetAsRefillJs(evText) {
      const ev = String(evText || '');
      if (!TARGET_IS_REFILL_STMT_RE.test(ev)) return false;
      const rem = ev.replace(TARGET_IS_REFILL_STMT_G_RE, ' ');
      return !SEPARATE_MAIN_PRODUCT_SPEC_RE.test(rem);
    }
    function catTermBoundaryPatSrcJs(term) {
      const esc = String(term).replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
      const pre = /^[ァ-ヶーA-Za-z]/.test(term) ? '(?<![ァ-ヶーA-Za-z])' : '';
      const post = /[ァ-ヶーA-Za-z]$/.test(term) ? '(?![ァ-ヶーA-Za-z])' : '';
      return pre + esc + post;
    }
    const CAT_SPEC_OWNER_TAIL_SRC_JS = '(?:用|タイプ|サイズ)?(?:の?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|サイズ|長さ|枚数|個数|粒数|販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|価格|お値段|値段))?\\\\s*(?:[はがも:：＝=（(]\\\\s*(?:約\\\\s*|およそ\\\\s*|税込(?:み)?\\\\s*|税抜(?:き)?\\\\s*)?[0-9]|[1-9][0-9]*(?:\\\\.[0-9]+)?\\\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|枚|個|粒|包|本|cm|センチ|mm|メートル|m|円))';
    const CAT_OWNER_CACHE_JS = new Map();
    function buildCombinedCatSpecRxJs(terms) {
      if (!terms || !terms.length) return null;
      return new RegExp('(?:' + terms.map((tm) => catTermBoundaryPatSrcJs(tm)).join('|') + ')' + CAT_SPEC_OWNER_TAIL_SRC_JS, 'i');
    }
    function resolveProductCategoryOwnerRxsJs(titleCtx) {
      const tClean = String(titleCtx || '').replace(/\\s+/g, '');
      if (!tClean) return { targetTerms: [], targetCatRx: null, foreignCatRx: null };
      if (CAT_OWNER_CACHE_JS.has(tClean)) return CAT_OWNER_CACHE_JS.get(tClean);
      const tLow = tClean.toLowerCase();
      const indexed = [];
      PRODUCT_CATEGORY_GROUPS.forEach((grp, gIdx) => {
        for (const tm of grp) indexed.push([gIdx, tm]);
      });
      indexed.sort((a, b) => b[1].length - a[1].length);
      const usedSpans = [];
      const targetGids = new Set();
      for (const [gIdx, tm] of indexed) {
        const rx = new RegExp(catTermBoundaryPatSrcJs(tm), 'gi');
        for (const m of tClean.matchAll(rx)) {
          const s0 = m.index;
          const e0 = s0 + m[0].length;
          if (usedSpans.some(([us, ue]) => !(e0 <= us || s0 >= ue))) continue;
          usedSpans.push([s0, e0]);
          targetGids.add(gIdx);
          break;
        }
      }
      if (!targetGids.size) {
        const emptyObj = { targetTerms: [], targetCatRx: null, foreignCatRx: null };
        CAT_OWNER_CACHE_JS.set(tClean, emptyObj);
        return emptyObj;
      }
      const tSet = new Set();
      for (const gIdx of targetGids) {
        for (const tm of PRODUCT_CATEGORY_GROUPS[gIdx]) tSet.add(tm);
      }
      const fSet = new Set();
      PRODUCT_CATEGORY_GROUPS.forEach((grp, gIdx) => {
        if (targetGids.has(gIdx)) return;
        for (const tm of grp) {
          if (!tLow.includes(tm.toLowerCase())) fSet.add(tm);
        }
      });
      const targetTerms = [...tSet].sort((a, b) => b.length - a.length);
      const foreignTerms = [...fSet].sort((a, b) => b.length - a.length);
      const builtObj = {
        targetTerms,
        targetCatRx: buildCombinedCatSpecRxJs(targetTerms),
        foreignCatRx: buildCombinedCatSpecRxJs(foreignTerms),
      };
      CAT_OWNER_CACHE_JS.set(tClean, builtObj);
      return builtObj;
    }
    function canonicalCapCompareKeyJs(tok) {
      const s = normCapNumericStrJs(tok).replace(/[\\s,，]+/g, '').replace(/．/g, '.');
      const m = s.match(/^([0-9]+(?:\\.[0-9]+)?)(mAh|ml|mL|ML|kg|mg|g|L|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本セット|個セット|点セット|袋セット|cm|センチ|メートル|m)$/i);
      if (!m) return s.toLowerCase().replace(/り+$/, '');
      const val = Number(m[1]);
      const uLow = m[2].toLowerCase();
      const fmtNum = (v) => (Math.abs(v - Math.round(v)) < 1e-6) ? String(Math.round(v)) : String(Number(v.toFixed(4)));
      if (uLow === 'mah') return 'mah:' + fmtNum(val);
      if (uLow === 'ml' || uLow === 'l') return 'vol_ml:' + fmtNum(uLow === 'l' ? val * 1000 : val);
      if (uLow === 'kg' || uLow === 'g' || uLow === 'mg') return 'wt_g:' + fmtNum(uLow === 'kg' ? val * 1000 : (uLow === 'mg' ? val / 1000 : val));
      if (uLow === 'cm' || uLow === 'センチ' || uLow === 'メートル' || uLow === 'm') return 'len_cm:' + fmtNum((uLow === 'メートル' || uLow === 'm') ? val * 100 : val);
      let uCnt = uLow.replace(/り+$/, '');
      if (uCnt === '粒入') uCnt = '粒';
      return 'cnt:' + fmtNum(val) + ':' + uCnt;
    }
    function clauseIsNonTargetCapOwnerJs(cl, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetCatRx, foreignCatRx) {
      const mAcc = ACCESSORY_OR_OTHER_SKU_PREFIX_RE.exec(cl);
      if (mAcc) {
        const mQty = ALL_CAP_QTY_SCRUB_ONE_RE.exec(cl);
        if (!mQty || mAcc.index < mQty.index) return true;
        const tailAfterQty = cl.slice(mQty.index + mQty[0].length);
        if (/(?:[（(]\\s*|(?:は|とは)\\s*)(?:サンプル|試供品|テスター|おまけ|特典|ノベルティ|別売(?:り)?|他社(?:品|製品)?|従来品|旧(?:品|商品|製品|モデル|仕様))(?!付き|つき|付属|同梱)/.test(tailAfterQty)) {
          return true;
        }
      }
      if (CAP_PACK_OR_MAX_QUAL_RE.test(cl)) return true;
      if (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(cl)) return true;
      if (targetIsRefill && /本体(?:ボトル|容器)/.test(cl) && !REFILL_VARIANT_WORD_RE.test(cl)) return true;
      if (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(cl) && !/(?:本品|この商品|当商品|本製品)は/.test(cl)) return true;
      if (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(cl) && !/(?:本品|この商品|当商品|本製品)は/.test(cl)) return true;
      if (!targetIsMultiset && (MULTISET_VARIANT_TITLE_RE.test(cl) || MULTI_BUNDLE_WORD_RE.test(cl) || /[2-9二三四五六七八九十]\\s*(?:本|個|点|袋|箱|枚|缶|パック)分|(?:合計|総量|総重量|総容量)/.test(cl)) && !/(?:本品|この商品|当商品|本製品)は/.test(cl)) return true;
      if (foreignCatRx && foreignCatRx.test(cl) && !(targetCatRx && targetCatRx.test(cl))) return true;
      return false;
    }
    function clauseIsExplicitTargetCapOwnerJs(cl, targetIsRefill, targetCatRx) {
      if (targetIsRefill) return REFILL_VARIANT_WORD_RE.test(cl) || /本品|この商品|当商品|本製品/.test(cl);
      if (/本品|この商品|当商品|本製品|現品|通常(?:品|サイズ)|標準サイズ|レギュラー(?:品|サイズ)/.test(cl)) return true;
      return Boolean(targetCatRx && targetCatRx.test(cl));
    }
    const LEAD_BRACKET_HDR_RE = /^\\s*(?:【([^】]{1,32})】|［([^］]{1,32})］|\\[([^\\]]{1,32})\\]|＜([^＞]{1,32})＞|<([^>]{1,32})>|《([^》]{1,32})》|≪([^≫]{1,32})≫|[■◆●▲▼▶▸]\\s*([^\\s。：:]{1,26})\\s*[:：]?)\\s*(.*)$/;
    const HDR_ATTR_SUFFIX_GUARD_RE = /(?:付き|つき|付属|同梱|込み|無料|対応|可能|OK|不要|なし|無し|いらず)$/i;
    const HDR_BACKWARD_ANAPHORA_RE = new RegExp("^(?:(?:なお|ただし|また|ちなみに|※|＊)?[、，\\\\s]*(?:(?:これ|それ|あれ|こちら|そちら|上記|以上|これら|先ほど|さっき|今)(?:の?(?:価格|値段|金額|料金|売価|容量|内容量|正味量|重さ|重量|サイズ|分量|説明|記載|表記|表示|仕様|数値|数字|値|データ|情報|内容|入力|設定|もの))?|この(?:価格|値段|金額|料金|売価|容量|内容量|正味量|重さ|重量|サイズ|分量|説明|記載|表記|表示|仕様|数値|数字|値|データ|情報|内容|入力|設定))は|[【［\\\\[（(「『〈《＜<《≪※＊■◆●▲▼▶▸\\\\s]*(?:お詫びと)?(?:訂正|修正|撤回|取り消し|取消|誤り|間違い|誤記|誤植|ミス|不正解|誤)(?:です|します|事項|内容|箇所|対象|項目|あり|有(?:り)?|なし|無し)?(?:[】］\\\\]）)」』〉》＞>》≫:：=＝\\\\s]|$))", "");
    const KV_ONLY_TRUTH_RHS_RE = new RegExp("^(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|対象|部分|点|項目|必要|予定))?(?:(?:は|が|も)?\\\\s*(?:なし|無し|ありません|ないです|ございません|ない|不要(?:です)?))|正解|当たり|正|正しい|正確|事実|本当|真実|同じ|一緒|そのまま|問題なし|異常なし|間違いなし|誤りなし|OK|○|◯)(?:です|でした|だった|だ)?$", "");
    const KV_BAD_OR_TRUTH_RHS_RE = new RegExp("^(?:(?:全くの|まったくの|全然)?別物|(?:別商品|別の商品|他商品|他の商品|他社品|他社製品|別製品|別料理|他料理|旧商品|従来品)(?:の?(?:説明|仕様|情報|内容|数値|口コミ|レビュー|感想|手順|もの))?|不正解|誤答|ハズレ|はずれ|正解|当たり|正|正しい|正確|事実|本当|真実|同じ|一緒|そのまま|OK|○|◯|NG|×|✕|✖|バツ|不正|誤|間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|ダミー|無関係|対象外|該当外|未確認|未検証|未使用|未購入|無効|失効|廃止|ボツ|却下|白紙|(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾)(?:の?(?:対象|箇所|部分|点|項目|済み|済|必要|予定))?(?:\\\\s*(?:あり|有(?:り)?|必要|なし|無し|不要|ありません|ないです|ございません|ない))?)(?:です|でした|だった|だ)?$", "");
    const HDR_NON_TARGET_TOPIC_RE = /付属|同梱|セットの|別売|オプション|おまけ|特典|ノベルティ|サンプル|試供品|テスター|ギフト(?:ボックス|箱|袋)?|専用(?:ポンプ|ボトル|ケース|ホルダー|スタンド|ポーチ|箱|袋|キャップ|フタ|スプーン|スパチュラ)|他社|他ブランド|競合|類似品|姉妹品|シリーズ品|別商品|別製品|別サイズ|他サイズ|サイズ違い|別容量|従来|旧|過去|去年|昨年|一昨年|当時|以前|改定前|変更前|値上げ前|値下げ前|リニューアル前|参考(?:価格|値)?|メーカー希望|希望小売|比較対照|比較対象|送料(?!無料|込み)|配送料?|配送費|配達料?|郵送料?|発送料?|返送|返品|手数料|追加料金|クール便|冷凍便|冷蔵便|宅配便?|定形外|メール便|初回|2回目|二回目|次回以降|定期(?:便|購入|コース|価格)?|サブスク|会員(?:価格|限定)|セール(?:時|価格)?|キャンペーン(?:時|価格)?|予定(?:価格)?|予価|外箱|化粧箱|梱包|パッケージ(?:サイズ|重量)?|容器(?:のみ|単体|重量|サイズ)|付け合わせ|つけあわせ|アレンジ(?:レシピ)?/;
    const BARE_HEADING_PRED_VETO_RE = new RegExp("(?:です|ます|ました|でした|だ|である|ない|ません|ある|あります|いる|います|できる|できます|れる|られる|する|します|した|して|使う|使える|使え|塗る|飲め|食べ|洗え|焼け|よれ|ベタつ|べたつ|届き|届く|残り|残る|垂れ|張ら|張り|溶け|落ち|取れ|切れ|(?:だけ|のみ|ばかり)?(?:で(?:は)?|じゃ)なく(?:て)?|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|に加え(?:て)?|を含め(?:て)?|も含め(?:て)?|をはじめ(?:として)?|を始め(?:として)?|とともに|と共に|と(?:あわせ|合わせ|併せ)(?:て)?|ならびに|並びに|および|及び|(?:を|は)除(?:いて|き|けば|くと)|以外(?:は|が|も))$", "");

    function classifySectionHeadingScopeJs(sentRaw, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetTerms, targetCatRx, foreignCatRx) {
      const st = String(sentRaw || '').trim();
      const stUnq = st.replace(/^[「『\\s]+|[」』\\s]+$/g, '');
      if (
        !st ||
        HDR_BACKWARD_ANAPHORA_RE.test(stUnq) ||
        /^[・•‣⁃∙●○◯◎■□◆◇▲△▼▽▶▷▸▹★☆※＊\-－ー―—–\*＋\+\s]*(?:(?:商品名|品名|製品名|アイテム名|ブランド名|銘柄|型番|品番|販売価格|価格|値段|金額|内容量|容量|重量|重さ|サイズ)\s*[（(【［\[]|[【［\[]?\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\s*(?:あり|有(?:り)?))?\s*(?:[】］\]]|\s*[:：=＝]))/.test(stUnq)
      ) return ['', ''];

      const evalHdrStr = (hRaw) => {
        const h = String(hRaw || '').trim().replace(/[:：\\s]+$/, '');
        if (!h || HDR_BACKWARD_ANAPHORA_RE.test(h)) return '';
        let hCore = h.replace(/(?:について|の説明|の仕様|のご案内|の詳細)(?:です)?$/, '').trim();
        hCore = hCore.replace(/(?:の価格|の容量)$/, '').trim();
        if (!hCore || HDR_ATTR_SUFFIX_GUARD_RE.test(hCore)) return '';
        if (HDR_NON_TARGET_TOPIC_RE.test(hCore) ||
            (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(hCore)) ||
            (targetIsRefill && /^本体(?:ボトル|容器)?$/.test(hCore) && !REFILL_VARIANT_WORD_RE.test(hCore)) ||
            (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(hCore)) ||
            (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(hCore)) ||
            (!targetIsMultiset && MULTISET_VARIANT_TITLE_RE.test(hCore)) ||
            (foreignCatRx && foreignCatRx.test(hCore + 'は100円') && !(targetCatRx && targetCatRx.test(hCore + 'は100円')))) {
          return 'non_target';
        }
        if (targetIsRefill && (REFILL_VARIANT_WORD_RE.test(hCore) || /^(?:本品|当商品|この商品|本製品|こちら)$/.test(hCore))) return 'target';
        if (!targetIsRefill && /^(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ|タイプ)|標準(?:品|サイズ)|レギュラー(?:品|サイズ)|本体(?:ボトル|のみ)?)$/.test(hCore)) return 'target';
        for (const tc of (targetTerms || [])) {
          const escTc = tc.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
          if (new RegExp('^(?:本|当|この)?' + escTc + '(?:本体)?$').test(hCore)) return 'target';
        }
        return '';
      };

      if (/^(?:ここからは|ここから先は|以下は)/.test(st)) {
        if (/^(?:ここからは|ここから先は|以下は)[、，\\s]*(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ)|標準サイズ)(?!以外|ではなく|じゃなく)/.test(st)) {
          return ['target', ''];
        }
        return ['non_target', ''];
      }
      const mb = st.match(LEAD_BRACKET_HDR_RE);
      if (mb) {
        let hdrTxt = '';
        for (let gi = 1; gi <= 8; gi++) {
          if (mb[gi]) { hdrTxt = mb[gi]; break; }
        }
        const remTxt = String(mb[9] || '').trim();
        if (!(remTxt && KV_BAD_OR_TRUTH_RHS_RE.test(remTxt))) {
          const sc = evalHdrStr(hdrTxt);
          if (sc) return [sc, remTxt];
        }
      }
      const mc = st.match(/^([^\\s。、，：:【】［］\\[\\]()（）]{2,22})\\s*[:：]\\s*(.+)$/);
      if (mc && !BARE_HEADING_PRED_VETO_RE.test(mc[1]) && !KV_BAD_OR_TRUTH_RHS_RE.test(mc[2].trim())) {
        const cNoMul = mc[1].replace(MULTISET_VARIANT_TITLE_RE, 'セット');
        if (!/[0-9０-９]/.test(cNoMul)) {
          const scC = evalHdrStr(mc[1]);
          if (scC) return [scC, mc[2].trim()];
        }
      }
      if (st.length <= 34 && !/[0-9０-９]/.test(st) && /(?:について|の説明|の仕様|のご案内|の詳細)(?:です)?$/.test(st)) {
        const sc2 = evalHdrStr(st);
        if (sc2) return [sc2, ''];
      }
      const stNoMul = st.replace(MULTISET_VARIANT_TITLE_RE, 'セット');
      if (st.length <= 26 && !/^\\s*[（(].*[)）]\\s*$/.test(st) && !/[、，0-9０-９「」『』:：]/.test(stNoMul) && !BARE_HEADING_PRED_VETO_RE.test(st)) {
        const sc3 = evalHdrStr(st);
        if (sc3) return [sc3, ''];
      }
      return ['', ''];
    }

    function sentenceResetsToTargetProductJs(st, targetIsRefill, targetTerms) {
      const s = String(st || '').trim();
      if (!s) return false;
      if (targetIsRefill) {
        return /^(?:本品|当商品|この商品|本製品|こちら|(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|タイプ|パック|パウチ)?)(?:は|が|も|の|について|[：:\\s])/.test(s);
      }
      if (/^(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ|タイプ)|標準(?:品|サイズ)|レギュラー(?:品|サイズ)|本体(?:ボトル)?)(?:は|が|も|の|について|[：:\\s])/.test(s)) {
        return true;
      }
      for (const tc of (targetTerms || [])) {
        const escTc = tc.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
        if (new RegExp('^(?:本|当|この)?' + escTc + '(?:本体)?(?:は|が|の(?:内容量|正味量|容量|販売価格|当店価格|価格|お値段|値段|特徴|仕様)|について)').test(s)) return true;
      }
      return false;
    }

    const SPEC_PRICE_NOUN_RE = /販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価|税別|税抜|外税|消費税|税金|値上がり|値上げ|値下がり|値下げ/;
    const SPEC_CAP_NOUN_RE = /内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数|分量|容器|ボトル|瓶|缶|外箱|化粧箱|梱包|風袋|パッケージ|減量|増量/;
    const MEAS_UNIT_IN_SENT_RE = /[0-9]+(?:\\.[0-9]+)?\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])/i;
    const EXPERIENTIAL_NON_SPEC_SUBJ_RE = /肌|毛穴|乾燥|ベタつ|べたつ|テカ|よれ|ヨレ|崩れ|化粧ノリ|メイク|ファンデ|下地|匂い|香り|刺激|赤み|かゆみ|泡立ち|泡切れ|洗い上がり|寝返り|手間|悩み|ストレス|焦げ|失敗|使う量|使用量|塗布量|塗る量|飲む量|食べる量|出す量|プッシュ数|1回量|一回量|使用回数|使う回数|塗る回数|洗う回数|飲む回数|購入回数|リピ(?:ート)?(?:率|回数)?|出番|頻度|時間|持ち(?=[がはも])|コスパ/;
    const NEGATIVE_FEE_EXEMPT_RE = /(?:(?:無料|不要|なし|無し|タダ|0円)(?:です|になります|となります|でした)?|かかりません|かからない|頂戴しません|いただきません|発生しません|発生しない|ありません|ございません|できません)$/;
    const PRICE_NON_RETAIL_STRUCT_RE = /月額|年額|日額|週額|月払い|年払い|分割(?:払い|金|価格|金額|[0-9]+回)?|リボ(?:払い)?|ボーナス(?:払い|一括)|初回金|[0-9二三四五六七八九十]+回払い|月々|年会費|月会費|会費|維持費|管理費|更新料|解約金|違約金|レンタル(?:料|価格|代|金額)?|リース(?:料|価格|代)?|サブスク(?:料金|価格)?|頭金|手付金?|内金|申込金|予約金|保証金|デポジット|敷金|礼金|入会金|初期費用|事務手数料|登録料|着手金|前受金|前払金|仮払い?|一部(?:金|負担金)|自己負担(?:額|金)?|実質負担(?:額|金)?|差額|追金|追加金|残金|残価|下取り?(?:価格|金額|後|込み|条件)?|買取(?:価格|金額|相場)?|査定(?:額|価格)?|卸値|卸売?(?:価格|値)?|仕入れ?(?:値|価格|原価)?|原価|下代|上代|建値|業者(?:価格|販売|向け)?|業務(?:用|価格)|法人(?:価格|向け)|商社価格|取引価格|工場渡し|参考(?:価格|値|上代)|希望小売(?:価格)?|メーカー希望|比較対照(?:価格)?|比較対象(?:価格)?|開始価格|入札(?:価格|額)?|落札(?:価格|額)?|最低落札|即決価格|オークション|転売(?:価格)?|フリマ(?:価格)?|プレ値|プレミア価格|中古(?:品|価格|相場)?|新古品|アウトレット(?:品|価格)?|訳あり(?:品|価格)?|B級品|寄付(?:金額|額)|ふるさと納税|免税(?:価格|店)?|社割|社員(?:価格|割引|限定)|スタッフ(?:価格|限定)|関係者(?:価格|限定)|モニター(?:価格|限定)|早割|超早割|クラファン|クラウドファンディング/;
    const PRICE_MUTATION_OR_TAX_ANY_RE = /値上がり|値上げ|値下がり|値下げ(?![がはも]?ない)|価格改定|料金改定|価格変更|価格見直し|(?:販売価格|価格|値段|金額|料金|売価)[がはも]?[^。！？!?\\n]{0,16}(?:変わ(?:り|っ|る)|変動|変更|改定|見直|上が(?:り|っ)|下が(?:り|っ)|異な(?:り|る)|違(?:い|う|っ)|未定|不明)|(?:今は|現在は|現行(?:品)?は|改定後は?|変更後は?|値上げ後は?|値下げ後は?|リニューアル後は?|セール後は?|最近は?|その後|実際(?:には|は)?|本当は|実は)[^。！？!?\\n]{0,18}(?:高くな|安くな|高いです|安いです|半額|半値|(?<!調子が)(?<!気分が)(?<!テンションが)(?<!効率が)(?<!精度が)(?:上が(?:り|っ)|下が(?:り|っ))|値上が|値下が)|[0-9,]+(?:\\.[0-9]+)?\\s*(?:円|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁)))|割)\\s*(?:高(?:い|く)|安(?:い|く)|値上が|値下が|引き上げ|引き下げ|上乗せ|加算|増し|引き|割り?引き?|割引|値引き|オフ|OFF)|[1-9][0-9,]*\\s*円\\s*(?:に|へ|まで)\\s*(?:な(?:り|っ)|変わ(?:り|っ)|変更|改定|値上げ|値下げ|引き上げ|引き下げ|上が(?:り|っ)|下が(?:り|っ))|(?:今は|現在は|現行(?:品)?は|改定後は?|変更後は?|値上げ後は?|値下げ後は?|リニューアル後は?|実際(?:には|は)?|本当は|実は|正確には|正しくは?|正しい(?:販売価格|価格|値段|金額|料金|売価)は|訂正後は?|修正後は?|店頭(?:で)?は|店舗(?:で)?は|実店舗(?:で)?は|通常は)\\s*(?:販売価格|価格|値段|金額|料金|売価)?[はがも]?\\s*(?:税込(?:み)?\\s*|税抜(?:き)?\\s*|約\\s*|およそ\\s*)?[1-9][0-9,]*\\s*円|(?:その)?うち\\s*[1-9][0-9,]*\\s*円\\s*[はがも]|(?:購入|注文|申込|お申し込み|利用|受取|受け取り)(?:に|時|の際)?[はも]?\\s*(?:別途|別で|さらに|追加で)?[^。！？!?\\n]{0,16}[1-9][0-9,]*\\s*円[^。！？!?\\n]{0,10}(?:必要|かかり|掛かり|頂戴|発生|加算)|(?<!送料は)(?<!配送料は)(?:別途|追加で)\\s*(?!送料|配送料)[1-9][0-9,]*\\s*円\\s*(?:が|は|も)?\\s*(?:必要|かかり|掛かり|頂戴|加算|上乗せ)|(?:店舗|ショップ|時期|季節|仕入れ|相場|為替|レート|サイズ|カラー|色|ロット|数量)に(?:よって|より|応じて)[^。！？!?\\n]{0,16}(?:価格|値段|金額|料金|売価|変動|変わ|異な|違)|(?:販売価格|通常価格|小売価格|一般(?:向け)?(?:の)?価格|税込(?:み)?(?:価格)?|総額|支払総額|最終価格|現在(?:の)?価格|本品(?:の)?価格|当店(?:の)?価格)(?:では|じゃ)(?:ありません|ない|ございません)|[1-9][0-9,]*\\s*円\\s*(?:[＋\\+]\\s*(?:消費税|税(?![込]))|[（(]\\s*[＋\\+]?\\s*(?:外税|消費税(?:別|抜(?:き)?)|税(?:別|抜(?:き)?|別途)?)\\s*[)）])|(?:消費税|税金?)(?:\\s*[0-9.]+(?:%|％|分))?[はがもを]?\\s*(?:別|別途|外|加算|プラス|上乗せ|追加|かかり|掛かり|頂戴|必要|請求|含まれ(?:ません|ない|ず|ていません|ていない|ておらず)|除(?:く|い|き))|(?:別途|別で|外で)\\s*(?:消費税|税金?)(?:\\s*[0-9.]+(?:%|％))?[がはもを]?/;
    const CAP_MUTATION_ANY_RE = /(?:容量|内容量|正味量|分量|重さ|重量|質量|サイズ|長さ|枚数|個数|粒数)[がはも]?[^。！？!?\\n]{0,18}(?:半分|半量|(?:[0-9一二三四五六七八九十]+(?:\\.[0-9]+)?\\s*)?倍|減(?:り|っ|量|少)|増(?:え|量|加)|変わ(?:り|っ|る)|変更|改定|リニューアル|見直|異な(?:り|る)|違(?:い|う|っ)|未定|不明)|(?:減量|増量|容量変更|サイズ変更|仕様変更)(?:され|し(?:ました|ています))|[0-9]+(?:\\.[0-9]+)?\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|本|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁)))|割)(?![A-Za-z])\\s*(?:多(?:い|く)|少な(?:い|く)|増(?:え|し|量|加)|減(?:り|っ|量|少)|大き(?:い|く)|小さ(?:い|く)|長(?:い|く)|短(?:い|く)|重(?:い|く)|軽(?:い|く))|[0-9]+(?:\\.[0-9]+)?\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|本)(?![A-Za-z])\\s*(?:に|へ|まで)\\s*(?:な(?:り|っ)|変わ(?:り|っ)|変更|改定|リニューアル|減(?:り|っ|量)|増(?:え|量)|短縮|縮小)|(?:今は|現在は|現行(?:品|モデル)?は|リニューアル後は?|変更後は?|改定後は?|仕様変更後は?|実際(?:には|は)?|実測(?:では|は)?|本当は|実は|正確には|正しくは?|正しい(?:内容量|正味量|容量|重さ|重量|サイズ|長さ)は|訂正後は?|修正後は?)\\s*(?:内容量|正味量|容量|重さ|重量|サイズ|長さ)?[はがも]?\\s*(?:約\\s*|およそ\\s*)?(?:[1-9][0-9]*(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|枚|個|粒|包)(?![A-Za-z])|(?:その)?うち\\s*[0-9]+(?:\\.[0-9]+)?\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚|個|粒|包|本)(?![A-Za-z])\\s*[はがも]|(?:本品(?:の)?(?:容量|内容量|重さ|重量|サイズ|長さ)|現在(?:の)?(?:容量|内容量|重さ|重量|サイズ|長さ)|正味量|実容量|中身(?:の(?:量|容量|重さ))?)(?:では|じゃ)(?:ありません|ない|ございません)/;
    const NEUTRAL_MUTATION_RE = /(?:今は|現在は|現行(?:品|モデル|仕様)?(?:で)?は|リニューアル(?:で|後は?)|仕様変更(?:で|後は?)|価格改定(?:で|後は?)|改定後は?|変更後は?|値上げ後は?|値下げ後は?|増量後は?|減量後は?|最近は?|その後|当時と(?:は)?|以前と(?:は)?|発売時と(?:は)?)[^。！？!?\\n]{0,24}(?:半分|半量|半額|半値|(?:その|これの|それの|約|およそ)?\\s*(?:[0-9一二三四五六七八九十]+(?:\\.[0-9]+)?\\s*)?倍|[0-9一二三四五六七八九十]+割(?:増し?|引き?|減|増)?|[0-9]+分の[0-9]+|[0-9.]+\\s*(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁)))\\s*(?:増|減|アップ|ダウン|引き|割引|オフ|OFF)?|減(?:り|っ|少|量)|増(?:え|加|量)|変わ(?:り|っ|る)|変更され|改定され|少な(?:い|く)|多(?:い|く)|小さ(?:い|く)|大き(?:い|く)|短(?:い|く)|長(?:い|く)|軽(?:い|く)|重(?:い|く)|高(?:い|く)|安(?:い|く)|違(?:い|う|っ)|異な(?:り|る|っ)|別(?:です|になります|となります|の(?:価格|値段|金額|容量|サイズ|長さ|重さ|仕様|もの))|調整中|検討中|審査中|準備中|算出中|交渉中|確認中|調査中|改定中|見直し中|未定|未確定|未決定|未承認|未公表|非公開|不明|廃止|(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)前|(?:仮案|素案|原案|試案|草案|改定案|変更案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|$)|たたき台|叩き台|下書き|ドラフト|(?:まだ)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|仮(?![に眠装面名説釈])|暫定|ダミー|参考(?:用|値|程度|価格|表記|記載|まで)?|(?:同じ|そのまま|この通り|据え置き)(?:では|じゃ)(?:ありません|ない|ございません)|(?:この|その)(?:金額|価格|値段|容量|内容量|量|重さ|サイズ|長さ|数値)(?:では|じゃ)(?:ありません|ない|ございません))|(?:実際(?:には|は)?|実測(?:では|は)?|本当は|実は|正確には)[^。！？!?\\n]{0,24}(?:少な(?:い|く)|多(?:い|く)|小さ(?:い|く)|大き(?:い|く)|短(?:い|く)|長(?:い|く)|軽(?:い|く)|重(?:い|く)|高(?:い|く)|安(?:い|く)|異な(?:り|る)|違(?:い|う|っ)|(?:半分|半量|半額|半値|ハーフ|クォーター|折半|山分け|等分|小分け|(?:[0-9一二三四五六七八九十.]+\\s*)?倍|[0-9一二三四五六七八九十.]+\\s*(?:割(?:り?(?:引|増))?|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))))|[0-9一二三四五六七八九十]+\\s*分の\\s*[0-9一二三四五六七八九十ー一]+|[0-9]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9]+|[\\u00bc-\\u00be\\u2150-\\u215f]|(?:で\\s*(?:割|わ)(?:っ|り|る)|除(?:し|す)|を\\s*(?:[0-9一二三四五六七八九十.]+\\s*(?:で\\s*)?)?(?:(?:割|わ)(?:っ|り|る)|掛け|かけ|乗じ)|(?:足|た)(?:し|す|した)|(?:加|くわ)え|(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|(?:増|ふ)や|割り?引き?|割引|値引き|オフ|OFF))|別)|(?:^(?:ただし|なお|もっとも|とはいえ|ちなみに)[、，\\s]*|(?:これ|それ|あれ|こちら|そちら|上記|以上|先ほど|さっき|前出|前述|表記|表示|記載|そこ|ここ|元|基準)\\s*(?:の|を|に|から|より|のうち(?:の)?|の内(?:の)?|に対して|に対する)|(?<![ァ-ヶー一-龠])(?:その|この)\\s*(?!(?:他|ほか|まま|通り|とおり|場|日|時|後|際|点|ため|為|よう|様|方|上|中|下|辺|へん)))[^。！？!?\\n]{0,18}(?:半分|半量|半額|半値|ハーフ|クォーター|折半|山分け|等分|小分け|(?:[0-9一二三四五六七八九十.]+\\s*)?倍|[0-9一二三四五六七八九十.]+\\s*(?:割(?:り?(?:引|増))?|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))))|[0-9一二三四五六七八九十]+\\s*分の\\s*[0-9一二三四五六七八九十ー一]+|[0-9]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9]+|[\\u00bc-\\u00be\\u2150-\\u215f]|(?:で\\s*(?:割|わ)(?:っ|り|る)|除(?:し|す)|を\\s*(?:[0-9一二三四五六七八九十.]+\\s*(?:で\\s*)?)?(?:(?:割|わ)(?:っ|り|る)|掛け|かけ|乗じ)|(?:足|た)(?:し|す|した)|(?:加|くわ)え|(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|(?:増|ふ)や|割り?引き?|割引|値引き|オフ|OFF))|(?:半分|半量|半額|半値|ハーフ|クォーター|折半|山分け|等分|小分け|(?:[0-9一二三四五六七八九十.]+\\s*)?倍|[0-9一二三四五六七八九十.]+\\s*(?:割(?:り?(?:引|増))?|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))))|[0-9一二三四五六七八九十]+\\s*分の\\s*[0-9一二三四五六七八九十ー一]+|[0-9]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9]+|[\\u00bc-\\u00be\\u2150-\\u215f]|(?:で\\s*(?:割|わ)(?:っ|り|る)|除(?:し|す)|を\\s*(?:[0-9一二三四五六七八九十.]+\\s*(?:で\\s*)?)?(?:(?:割|わ)(?:っ|り|る)|掛け|かけ|乗じ)|(?:足|た)(?:し|す|した)|(?:加|くわ)え|(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|(?:増|ふ)や|割り?引き?|割引|値引き|オフ|OFF))(?:に|へ|まで)\\s*(?:減(?:り|っ|量)|増(?:え|量)|な(?:り|っ)|変わ(?:り|っ)|変更|縮小|短縮|拡大)|(?:これ|それ|表記|記載|以前|当時|従来)より(?:も)?\\s*(?:少な(?:い|く)|多(?:い|く)|小さ(?:い|く)|大き(?:い|く)|短(?:い|く)|長(?:い|く)|軽(?:い|く)|重(?:い|く)|高(?:い|く)|安(?:い|く)|増(?:え|量)|減(?:り|っ|量))|(?:昨日|きのう|先週|先月|去年|昨年|一昨年|おととし|すでに|既に|[0-9]+月[0-9]+日)(?:で|に|をもって|までの?(?:期間|セール|キャンペーン)?で)?\\s*(?:終了|終わ(?:り|っ)|廃止|打ち切り|失効)/;
    const PRICE_ELIG_OR_UNIT_QUAL_RE = /税別|税抜(?:き)?|外税|(?:会員|メルマガ|LINE|アプリ|WEB|Web|オンライン|店頭|店舗|実店舗|一部店舗|一部地域|初回|新規|お一人様|1人|一人|定期(?:便|購入|コース)?|サブスク|頒布会|タイムセール|セール|キャンペーン|クーポン(?:適用|利用|使用)?|ポイント(?:利用|使用|還元)?|学生|学割|法人|卸|業務用|社員|スタッフ|関係者|モニター|現金(?:払い)?|代引(?:き)?|カード(?:払い)?|本日|今日|今夜|今週|今月|期間|時間|数量|先着)[^。！？!?\\n]{0,14}(?:限定|のみ|だけ|専用|対象|限り|条件|適用後|割引後|還元後|利用時|購入時|注文時)|(?:初回|新規|会員)(?:の方|の人|のお客様|購入者|注文)(?:のみ|だけ|限定|限り)|(?:定期(?:便|購入|コース|割)|サブスク|頒布会|タイムセール|会員価格|初回価格|お試し価格|特別価格|セール価格|キャンペーン価格|卸価格|業務用価格)|(?:1|一)(?:本|個|点|袋|箱|枚|粒|包|回|日|食|杯)あたり|(?:日割り|月割り|単価|ドル|ウォン|ユーロ|元|為替|レート)換算/;
    const PRICE_NOUN_DISQUAL_RE = new RegExp("昨日|きのう|一昨日|おととい|前日|先月|前月|先週|前週|去年|昨年|一昨年|おととし|前年|前年度|昨年度|一昨年度|旧年度|当時|以前|昔|過去|前回|先ほど|さっき|旧|従来|(?:縮小|圧縮|伸長|カット|切断|成形|加工|抽出|希釈|濃縮|乾燥|凍結|解凍|加熱|調理|炊飯|湯戻し|変更|改定|リニューアル|減量|増量|分割|割引|値引|値下げ|値上げ|計算|換算|適用)前|発売(?:時|当初)|セール時|キャンペーン時|本日限り|今日限り|今夜限り|期間限定|時間限定|数量限定|先着|定期(?:便|購入|コース|割)?|サブスク|頒布会|タイムセール|セール|キャンペーン|クーポン|ポイント還元|会員|初回|お試し|学割|法人|卸|業務用|社員|社割|スタッフ|関係者|モニター|早割|クラファン|[0-9]{1,4}年(?:前|時点|当時|度)?|[0-9]+(?:ヶ月|か月|カ月|週間|日)前|[0-9]+月[0-9]+日|まで|来月|来年|来年度|来週|明日|次回|今後|終了|(?:間違(?:い|っ|え)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|混同|誤認)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|設定ミス|印刷ミス|登録ミス|転記ミス|変換ミス|記入ミス|コピペミス|貼り付けミス|ミス(?!な(?:く|い))|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|創作|フィクション|フェイク|虚偽|架空|捏造|事実無根|誤情報|ダミー情報|でたらめ|デタラメ|出鱈目|出まかせ|当てずっぽう|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測)(?!以上|通り|どおり|超え|より)|根拠(?:が|の|も)?(?:ない|ありません|乏しい|不明|未確認)|裏付け(?:が|の|も)?(?:ない|ありません|取れてい(?:ません|ない))|実話(?:では|じゃ)(?:ありません|ない|ございません)|未使用|未開封|未試用|未購入|未体験|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明|勘違い|思い違い|見間違い|聞き間違い|書き間違い|入力間違い|打ち間違い|事実と異な|事実に反|実際と異な|実態と異な|真実と異な|不正確|(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|(?:忘れて(?:ください|下さい)|忘れ(?:ます|ました)|無視(?:し|さ|して)|スルー(?:し|して)|読み飛ばし|なかったことに|無かったことに|白紙に)|撤回|取り消|取消|削除|破棄|無効|失効|廃止|ボツ|却下|無関係|(?:差し替え|差替|書き換え|書換|訂正|修正)(?:し|さ|いたし|致し|済み|済|予定|対象)|(?:変更|改定|改訂|更新|見直し|刷新|リニューアル|切り替え|切替|移行|廃止|終了|値上げ|値下げ|増量|減量|縮小|拡大|短縮)(?:済み|済|され|し(?:ました|ています|ております|た))|予定|見込み|想定|概算|試算|推計|推定|目安|仮(?![に眠装面名説釈])|暫定|ダミー|プレースホルダ|サンプル値|見本|一例|例示|参考例|記入例|入力例|表示例|記載例|具体例|(?:仮案|素案|原案|試案|草案|企画案|価格案|料金案|改定案|変更案|候補案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|として|にすぎ|に過ぎ|[。、，）)\\\\s]|$)|たたき台|叩き台|下書き|ドラフト|メモ(?:書き|用)?|(?:社内|内部|管理|確認|検証|開発|制作|校正)(?:用|向け|専用|資料|メモ)|(?<!パッチ)(?<!アレルギー)(?<!スティンギング)(?<!ノンコメドジェニック)(?<!皮膚刺激)(?<!連続装用)(?<!耐久性)(?<!落下)(?<!品質)テスト(?:用|データ|入力|値|表記|記載|数値|数字|価格|金額)?(?!済み|済|クリア|実施|合格)|未定|未確定|未決定|未承認|未公表|非公開|不明|不詳|調査中|確認中|調整中|検討中|審査中|準備中|算出中|交渉中|(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)前|(?:まだ|現在)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|(?:変更|改定|見直し|修正|前後|変動)(?:の|する|される|となる)(?:可能性|予定|見込み|場合)|(?:正式|正確|確定|最終|本番|実売|本当|実際|現行|最新|事実|正しい)[^。！？!?\\\\n]{0,12}(?:では|じゃ|く)(?:ありません|ない|ございません)|参考|希望小売|上限|下限|最大|最小|最低|最高|平均|実質|(?:半分|半量|半額|半値|ハーフ|クォーター|折半|山分け|等分|小分け|(?:[0-9一二三四五六七八九十.]+\\\\s*)?倍|[0-9一二三四五六七八九十.]+\\\\s*(?:割(?:り?(?:引|増))?|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))))|[0-9一二三四五六七八九十]+\\\\s*分の\\\\s*[0-9一二三四五六七八九十ー一]+|[0-9]+\\\\s*[/／⁄∕÷⧸╱⟋➗]\\\\s*[0-9]+|[\\\\u00bc-\\\\u00be\\\\u2150-\\\\u215f]|(?:で\\\\s*(?:割|わ)(?:っ|り|る)|除(?:し|す)|を\\\\s*(?:[0-9一二三四五六七八九十.]+\\\\s*(?:で\\\\s*)?)?(?:(?:割|わ)(?:っ|り|る)|掛け|かけ|乗じ)|(?:足|た)(?:し|す|した)|(?:加|くわ)え|(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|(?:増|ふ)や|割り?引き?|割引|値引き|オフ|OFF))|(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|他店|他店舗|別店舗|一部店舗|限定店舗|実店舗のみ|店頭(?:のみ|限定)|路面店|百貨店|デパート|免税(?:店|価格)?|空港(?:限定|店)?|アウトレット|他サイト|別サイト|外部サイト|他モール|フリマ|オークション|転売|並行輸入|個人輸入|中古|新古品|訳あり|B級品|海外(?!(?:製|産|ブランド|コスメ|メーカー|セレブ|トレンド|人気))|現地|本国|国外|外国|ドル|ウォン|ユーロ|為替|レート|別売|付属|同梱|おまけ|特典|サンプル|試供品|送料(?!無料|込み)|配送料|配送費|配達料|返送費|手数料|異な|違", "");
    const CAP_PACK_OR_MAX_QUAL_RE = /(?:容器|ボトル|瓶|缶|箱|外箱|化粧箱|パッケージ|包装|梱包|風袋|キャップ|フタ|スパチュラ|付属品|氷|グレーズ|シロップ|液汁|タレ|たれ|つゆ|スープ|保冷剤|乾燥剤)(?:込み|込|を含(?:みます|む|んだ|んでい)|ごと|のみ|単体)|(?:容器|ボトル|瓶|缶|箱)の?(?:最大|満水|限界|上限)|空き?(?:容器|ボトル|瓶|缶|箱|ケース|チューブ|ジャー|パック|パウチ)|(?:希釈(?:後|時)|薄めた(?:後|時|とき)|水で戻した(?:後|時)|戻した(?:後|時)|調理後|加熱後|茹で(?:た後|上がり)|炊き上がり|焼き上がり)/;
    const CAP_NOUN_DISQUAL_RE = new RegExp("昨日|きのう|一昨日|おととい|前日|先月|前月|先週|前週|去年|昨年|一昨年|おととし|前年|前年度|昨年度|一昨年度|旧年度|当時|以前|昔|過去|旧|従来|(?:縮小|圧縮|伸長|カット|切断|成形|加工|抽出|希釈|濃縮|乾燥|凍結|解凍|加熱|調理|炊飯|湯戻し|変更|改定|リニューアル|減量|増量|分割|割引|値引|値下げ|値上げ|計算|換算|適用)前|希釈後|調理後|発売(?:時|当初)|[0-9]{1,4}年(?:前|時点|当時|度)?|[0-9]+(?:ヶ月|か月|カ月|週間|日)前|まで|来月|来年|来年度|来週|明日|次回|今後|終了|(?:間違(?:い|っ|え)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|混同|誤認)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|設定ミス|印刷ミス|登録ミス|転記ミス|変換ミス|記入ミス|コピペミス|貼り付けミス|ミス(?!な(?:く|い))|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|創作|フィクション|フェイク|虚偽|架空|捏造|事実無根|誤情報|ダミー情報|でたらめ|デタラメ|出鱈目|出まかせ|当てずっぽう|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測)(?!以上|通り|どおり|超え|より)|根拠(?:が|の|も)?(?:ない|ありません|乏しい|不明|未確認)|裏付け(?:が|の|も)?(?:ない|ありません|取れてい(?:ません|ない))|実話(?:では|じゃ)(?:ありません|ない|ございません)|未使用|未開封|未試用|未購入|未体験|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明|勘違い|思い違い|見間違い|聞き間違い|書き間違い|入力間違い|打ち間違い|事実と異な|事実に反|実際と異な|実態と異な|真実と異な|不正確|(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|(?:忘れて(?:ください|下さい)|忘れ(?:ます|ました)|無視(?:し|さ|して)|スルー(?:し|して)|読み飛ばし|なかったことに|無かったことに|白紙に)|撤回|取り消|取消|削除|破棄|無効|失効|廃止|ボツ|却下|無関係|(?:差し替え|差替|書き換え|書換|訂正|修正)(?:し|さ|いたし|致し|済み|済|予定|対象)|(?:変更|改定|改訂|更新|見直し|刷新|リニューアル|切り替え|切替|移行|廃止|終了|値上げ|値下げ|増量|減量|縮小|拡大|短縮)(?:済み|済|され|し(?:ました|ています|ております|た))|予定|見込み|想定|概算|試算|推計|推定|目安|仮(?![に眠装面名説釈])|暫定|ダミー|プレースホルダ|サンプル値|見本|一例|例示|参考例|記入例|入力例|表示例|記載例|具体例|(?:仮案|素案|原案|試案|草案|企画案|仕様案|改定案|変更案|候補案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|として|にすぎ|に過ぎ|[。、，）)\\\\s]|$)|たたき台|叩き台|下書き|ドラフト|メモ(?:書き|用)?|(?:社内|内部|管理|確認|検証|開発|制作|校正)(?:用|向け|専用|資料|メモ)|(?<!パッチ)(?<!アレルギー)(?<!スティンギング)(?<!ノンコメドジェニック)(?<!皮膚刺激)(?<!連続装用)(?<!耐久性)(?<!落下)(?<!品質)テスト(?:用|データ|入力|値|表記|記載|数値|数字|容量)?(?!済み|済|クリア|実施|合格)|未定|未確定|未決定|未承認|未公表|非公開|不明|不詳|調査中|確認中|調整中|検討中|審査中|準備中|算出中|交渉中|(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)前|(?:まだ|現在)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|(?:変更|改定|見直し|修正|前後|変動)(?:の|する|される|となる)(?:可能性|予定|見込み|場合)|(?:正式|正確|確定|最終|本番|本当|実際|現行|最新|事実|正しい)[^。！？!?\\\\n]{0,12}(?:では|じゃ|く)(?:ありません|ない|ございません)|参考|上限|下限|最大|最小|最低|最高|平均|理論値|設計値|(?:半分|半量|半額|半値|ハーフ|クォーター|折半|山分け|等分|小分け|(?:[0-9一二三四五六七八九十.]+\\\\s*)?倍|[0-9一二三四五六七八九十.]+\\\\s*(?:割(?:り?(?:引|増))?|(?:(?:[%％‰‱]|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー(?![セツマカテトリクスプルキミ])|ﾊﾟｰ(?![ｾﾂﾏｶﾃﾄﾘｸｽﾌﾟﾙｷﾐ])|percent|PERCENT|pct|PCT)(?!\\\\s*(?:天然|由来|純粋|原液|国産|植物|オーガニック|果汁))))|[0-9一二三四五六七八九十]+\\\\s*分の\\\\s*[0-9一二三四五六七八九十ー一]+|[0-9]+\\\\s*[/／⁄∕÷⧸╱⟋➗]\\\\s*[0-9]+|[\\\\u00bc-\\\\u00be\\\\u2150-\\\\u215f]|(?:で\\\\s*(?:割|わ)(?:っ|り|る)|除(?:し|す)|を\\\\s*(?:[0-9一二三四五六七八九十.]+\\\\s*(?:で\\\\s*)?)?(?:(?:割|わ)(?:っ|り|る)|掛け|かけ|乗じ)|(?:足|た)(?:し|す|した)|(?:加|くわ)え|(?:引|ひ)(?:い|き|く|いた)|差し引|(?:減|へ)ら|(?:増|ふ)や|割り?引き?|割引|値引き|オフ|OFF))|(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|海外(?!(?:製|産|ブランド|コスメ|メーカー|セレブ|トレンド|人気))|現地|本国|免税店|業務用|訳あり|中古|別売|付属|同梱|おまけ|特典|サンプル|試供品|他店|他店舗|別店舗|他サイト|別サイト|外箱|化粧箱|梱包|風袋|空き?瓶|空き?容器|空き?ボトル|異な|違", "");
    const MULTI_BUNDLE_WORD_RE = /(?:[2-9二三四五六七八九十百千]+\\s*(?:本|個|点|袋|箱|枚|缶|瓶|ボトル|パック|つ|セット|ケース|カートン|ダース)|(?:[1一]\\s*)?(?:箱|ケース|カートン|ダース|パレット|ロット|ボール)\\s*(?:分|単位|売り|まるごと|丸ごと|合計|総量|総計)|[2-9][0-9]*\\s*[×xX＊\\*]\\s*[0-9]+|[×xX＊\\*]\\s*(?:[2-9][0-9]*|1[0-9]+|[二三四五六七八九十])|(?<![ァ-ヶー])ペア|複数|まとめ(?:買い|売り|て)?|(?<![ァ-ヶー])セット(?:全体|販売|購入)|箱売り|ケース売り|ダース)/;
    const NEUTRAL_DEICTIC_DISQUAL_RE = new RegExp("(?:^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:(?:これ|それ|あれ|こちら|そちら|あちら|これら|それら|上記|以上|上述|前述|前出|前項|前記|先述|以下|下記|先ほど|さきほど|さっき|直前|冒頭|最初|最後|前半|後半|ここまで|そこまで|これまで|今まで|いままで|先ほどまで|さっきまで|上まで|前まで|これより上|これより前|表記|表示|記載|掲載|記述|入力|設定|登録|説明|案内|正誤|真偽|事実関係|出所|根拠)(?:の?(?:数値|数字|値|データ|情報|内容|入力|設定|登録|仕様|スペック|項目|記載|表記|表示|掲載|記述|説明|説明文|案内|発言|発話|コメント|投稿|主張|回答|書き込み|文|文章|文面|行|箇所|話|件|こと|事|部分|点|もの|分|すべて|全て|全部|両方|双方|一部|片方))?|(?:上の|前の|先の|直前の|今の|いまの|先ほどの|さきほどの|さっきの|最初の|最後の|前半の|後半の|ここまでの|そこまでの|これまでの|今までの|いままでの|先ほどまでの|さっきまでの)|(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|今の?|いまの?|次の?|以下の?|下記の?|上記の?|以上の?|前述の?|前出の?|先ほどの?|さきほどの?|さっきの?|最初の?|最後の?|前半の?|後半の?|ここまでの?|そこまでの?|これまでの?|今までの?|いままでの?|表記の?|表示の?|記載の?|掲載の?|記述の?)\\\\s*(?:数値|数字|値|データ|情報|内容|入力|設定|登録|仕様|スペック|項目|記載|表記|表示|掲載|記述|説明|説明文|案内|発言|発話|コメント|投稿|主張|回答|書き込み|文|文章|文面|行|箇所|話|件|こと|事|部分|点|もの|分))\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|については|に関しては|に関しましては|だと|では|なら)[^。！？!?、，,\\\\n]{0,24}|(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|今の?|いまの?|次の?|以下の?|下記の?|上記の?|以上の?|前述の?|前出の?|先ほどの?|さきほどの?|さっきの?|ここまでの?|これまでの?)\\\\s*)?(?:(?:どちらも|いずれも|両方(?:とも|共)|双方(?:とも|共)|[2-9２-９二三四五六七八九十百]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所)(?:とも|共))(?:\\\\s*(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?))?|(?:すべて|全て|全部|全項目|全件|両方|双方)\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|とも|共)|(?:どちらか|片方|一方|一部|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目|[2-9２-９二三四五六七八九十百]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所))(?:\\\\s*の\\\\s*(?:数値|数字|値|データ|情報|内容|入力|設定|登録|仕様|スペック|項目|記載|表記|表示|掲載|記述|説明|説明文|発言|コメント|投稿|文|文章|行|箇所|話|件|部分|点|もの|分))?\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|とも|共|については|に関しては|だと|では|なら))[^。！？!?、，,\\\\n]{0,24}|(?:すべて|全て|全部|全項目|全件)\\\\s*(?:ただの|単なる|あくまで(?:も)?|私(?:の)?|自分(?:の)?)?\\\\s*|(?:あくまで(?:も)?|単なる|ただの)\\\\s*)(?:(?:間違(?:い|っ|え)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|混同|誤認)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|設定ミス|印刷ミス|登録ミス|転記ミス|変換ミス|記入ミス|コピペミス|貼り付けミス|ミス(?!な(?:く|い))|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|創作|フィクション|フェイク|虚偽|架空|捏造|事実無根|誤情報|ダミー情報|でたらめ|デタラメ|出鱈目|出まかせ|当てずっぽう|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測)(?!以上|通り|どおり|超え|より)|根拠(?:が|の|も)?(?:ない|ありません|乏しい|不明|未確認)|裏付け(?:が|の|も)?(?:ない|ありません|取れてい(?:ません|ない))|実話(?:では|じゃ)(?:ありません|ない|ございません)|未使用|未開封|未試用|未購入|未体験|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明|勘違い|思い違い|見間違い|聞き間違い|書き間違い|入力間違い|打ち間違い|事実と異な|事実に反|実際と異な|実態と異な|真実と異な|不正確|(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|(?:忘れて(?:ください|下さい)|忘れ(?:ます|ました)|無視(?:し|さ|して)|スルー(?:し|して)|読み飛ばし|なかったことに|無かったことに|白紙に)|撤回|取り消|取消|削除|破棄|無効|失効|廃止|ボツ|却下|無関係|(?:差し替え|差替|書き換え|書換|訂正|修正)(?:し|さ|いたし|致し|済み|済|予定|対象)|(?:変更|改定|改訂|更新|見直し|刷新|リニューアル|切り替え|切替|移行|廃止|終了|値上げ|値下げ|増量|減量|縮小|拡大|短縮)(?:済み|済|され|し(?:ました|ています|ております|た))|(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|(?:縮小|圧縮|伸長|カット|切断|成形|加工|抽出|希釈|濃縮|乾燥|凍結|解凍|加熱|調理|炊飯|湯戻し|変更|改定|リニューアル|減量|増量|分割|割引|値引|値下げ|値上げ|計算|換算|適用)前|(?<!とは)(?<!と)(?<!とは全く)(?<!と全く)(?<!とはまったく)別物|(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\\\\s*(?:商品|製品|品物|品|アイテム|案件)|本品|当品)(?:の|への|に対する|についての|に関する)?\\\\s*(?:数値|数字|値|データ|情報|内容|説明|記述|記載|表記|表示|仕様|スペック|分量|価格|容量|口コミ|レビュー|感想|体験談|発言|話|こと|もの)?(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|希釈後|調理後|加熱後|空き?容器|空き?ボトル|空き?瓶|(?:ご)?参考(?:値|用|程度|価格|金額|容量|表記|記載|表示|データ|情報|資料|目安|まで)?|概算|試算|推計|推定|想定|見込み|目安|シミュレーション|理論値|設計値|計算値|平均値?|上限値?|下限値?|最大値?|最小値?|最高値?|最低値?|仮(?![に眠装面名説釈])|暫定|ダミー|プレースホルダ|サンプル(?:値|用|データ|表記|記載)|見本(?:用|値|データ|表記)?|(?:仮案|素案|原案|試案|草案|企画案|改定案|変更案|候補案)|(?<![ご一-龠])案(?:です|でした|になります|となります|の段階|段階|ベース|レベル|として|にすぎ|に過ぎ|[。、，）)\\\\s]|$)|たたき台|叩き台|下書き|ラフ|ドラフト|メモ(?:書き|用)?|候補|(?:社内|内部|管理|確認|検証|開発|制作|校正|審査|練習|デモ)(?:用|向け|専用|資料|メモ|データ)|一例|例示|参考例|記入例|入力例|表示例|記載例|具体例|設定例|(?<![一-龠])例(?:です|でした|になります|となります|として|[。、，）)\\\\s]|$)|(?<!パッチ)(?<!アレルギー)(?<!スティンギング)(?<!皮膚刺激)テスト(?:用|データ|入力|値|表記|記載|数値|数字)?(?!済み|済|クリア|実施|合格)|予定|未定|未確定|未決定|未承認|未公表|非公開|不明|不詳|調査中|確認中|調整中|検討中|審査中|準備中|算出中|交渉中|集計中|更新中|(?:企画|構想|検討|調整|試作|開発|準備|審査|承認)(?:段階|途中)|(?:確定|決定|正式決定|公表|公開|発売)(?:前|待ち)|(?:まだ|現在)?(?:決まって|確定して|定まって|固まって)(?:いません|いない|おらず|おりません)|(?:変更|改定|見直し|修正|前後|変動)(?:の|する|される|となる)(?:可能性|予定|見込み|余地|場合)|(?:正式|正確|確定|最終|本番|実売|本当|実際|現行|最新|事実|正しい)(?:な|の)?(?:数値|数字|値|データ|情報|仕様|記載|表記|表示|もの)?(?:では|じゃ|く)(?:ありません|ない|ございません)|異な(?:り|る|っ)|違(?:い|う|っ)|当てになりません|あてになりません|信用できません|信頼できません|使えません|採用できません|該当しません|関係ありません|(?:昨日|きのう|一昨日|おととい|前日|先週|前週|先月|前月|去年|昨年|一昨年|おととし|前年|前年度|昨年度|一昨年度|旧年度|当時|以前|過去|前回|発売(?:時|当初)|セール(?:時|期間中)|キャンペーン(?:時|期間中)|明日|来週|来月|来年|来年度)(?:まで|の|での|時点|当時)?|他店|他店舗|別店舗|一部店舗|限定店舗|実店舗(?:のみ|限定)?|店頭(?:のみ|限定)?|他サイト|別サイト|外部サイト|他モール|免税店|中古(?:品)?|新古品|アウトレット(?:品)?|訳あり(?:品)?|海外(?:版|仕様|モデル|でのもの|向け)?|現地(?:でのもの|仕様|向け)?|本国(?:仕様|でのもの)?|業務用|法人向け|卸(?:用|向け)?|別売(?:り|品)?|付属(?:品)?|同梱(?:品|物)?|おまけ|特典|ノベルティ|サンプル|試供品|テスター)|^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:(?:間違っ|間違え|誤っ|見間違え|読み間違え|書き間違え|打ち間違え|取り違え|取違え|混同し|勘違いし|思い違いし|誤認し)(?:て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました))|まし(?:た)|ます|た)|(?:誤って|間違えて|間違って|うっかり(?:間違えて|誤って)?|勘違いして|思い違いして|取り違えて|混同して|見間違えて|読み間違えて|適当に|でたらめに|デタラメに|いい加減に|冗談で|ふざけて|当てずっぽうで|出まかせで)\\\\s*[^。！？!?、，\\\\n]{0,16}(?:入力|記入|記載|表記|表示|登録|掲載|投稿|送信|公開|反映|書(?:き|い)|貼(?:り|っ)|載せ|コピペ|コピー|転記|言(?:っ|い)|答え|回答|作成|作(?:り|っ))(?:し(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました)|しまい(?:ました)?|しまっ(?:た|て)))|され(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|おり(?:ます|ました)))|まし(?:た)|て(?:い(?:ます|ました|る|た)|おり(?:ます|ました)|しまい(?:ました)?|しまっ(?:た|て))|た)|(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|勘|当てずっぽう|出まかせ|イメージ|雰囲気|ノリ|感覚)(?:だけ)?(?:で|から|のまま|に基づいて)\\\\s*[^。！？!?、，\\\\n]{0,16}(?:入力|記入|記載|表記|表示|登録|掲載|投稿|送信|公開|反映|書(?:き|い)|貼(?:り|っ)|載せ|言(?:っ|い)|答え|回答|作成|作(?:り|っ))(?:し(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て)))|まし(?:た)|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て))|た)|(?:(?:確認|検証|調査|チェック|計測|測定|実測|試用|使用|購入|実食|試食)(?:も)?(?:せ|し)(?:ずに|ないで)|(?:使わ|試さ|買わ|食べ|飲ま|見|読ま|調べ|確かめ|測ら|計ら|開け)(?:ずに|ないで))\\\\s*[^。！？!?、，\\\\n]{0,16}(?:入力|記入|記載|表記|表示|登録|掲載|投稿|送信|公開|反映|書(?:き|い)|貼(?:り|っ)|載せ|言(?:っ|い)|答え|回答|レビュー|評価|コメント)(?:し(?:ます|ました|た|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て)))|まし(?:た)|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て))|た)|(?:嘘|ウソ|うそ|デタラメ|でたらめ|出まかせ|適当なこと|架空の話|作り話)\\\\s*を\\\\s*(?:つ(?:き|い)|書(?:き|い)|言(?:っ|い)|入力し|投稿し|載せ)(?:まし(?:た)|ます|た|て(?:い(?:ます|ました|る|た)|しまい(?:ました)?|しまっ(?:た|て)))|(?:実際(?:に|は|には)?\\\\s*)?(?:使っ|使用し|試し|買っ|購入し|食べ|飲ん|塗っ|着|履い|焼い|作っ|調理し|測っ|確認し|検証し)(?:た|ている)\\\\s*(?:わけ|こと|経験|実績)(?:では|じゃ|は|も)\\\\s*(?:ありません|ない|ないです|ございません|なかった)|(?:まだ|一度も|1度も|一回も|1回も|実際(?:に|は|には)?)\\\\s*(?:買っ|購入し|届い|開け|開封し|使っ|使用し|試し|塗っ|食べ|飲ん|作っ|焼い|調理し|確認し|検証し|チェックし|実測し|計測し)て(?:は|も)?\\\\s*(?:いません|いない|おりません)|(?:裏付け|確認|検証|根拠|確証)が\\\\s*(?:取れて|できて|得られて)\\\\s*(?:いません|いない|おりません)|(?:実際(?:に|は|には)?|まだ|現在)?\\\\s*(?:未使用|未開封|未試用|未購入|未体験|未実食|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明)(?:のまま|の状態|の情報|の数値|の話)?(?:です|でした|だった|になります|だ|である)?|(?:撤回|取り消|取消|削除|破棄|訂正|修正|差し替え|差替)(?:いた|致)?し(?:ます|ました)|訂正(?:です|でした)|お詫びと訂正です|(?:忘れて|無視して|読み飛ばして|スルーして|なかったことにして|無かったことにして)(?:ください|下さい)|(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:正確|本当|事実|真実|実話|実体験|実測|確か|有効|適切)(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:正しい|正確な|正式な|確定した|本当の|実際の|事実の|実在の|最新の|現行の|(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\\\\s*(?:商品|製品|品物|品|アイテム|案件)|本品|当品)(?:の|への|に対する|についての|に関する))\\\\s*(?:数値|数字|値|データ|情報|内容|説明|記述|記載|表記|表示|仕様|スペック|分量|価格|容量|口コミ|レビュー|感想|体験談|発言|話|こと|もの)(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:対象[はがも]?\\\\s*)?(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\\\\s*(?:商品|製品|品物|品|アイテム|案件)|本品|当品)(?:のこと|のもの|の話|向け|用)?(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?<!とは)(?<!と)(?:全くの|まったくの|全然)?別物(?:です|でした|だった|になります|だ|である)|(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?)\\\\s*(?:商品|製品|品物|品|アイテム|案件|モデル|型番|ブランド|メーカー)(?:と(?:は|も)?|に(?:は|も)?|へ(?:は)?)\\\\s*[^。！？!?、，\\\\n]{0,16})?(?:無関係(?:です|でした|だった|になります|な話です|の情報です|の内容です|だ|である)|(?:何の)?関係(?:が|は|も)?\\\\s*(?:ありません|ない|ないです|ございません)|関連(?:が|は|も)?\\\\s*(?:ありません|ない|ございません)|該当し(?:ません|ていません))|(?:これ|それ|上記|以上)?(?:は|も)?(?:私|自分|本人|自社|当店)の(?:体験|感想|口コミ|レビュー|実体験|使用感|商品|製品)(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|(?:(?:私|自分|個人(?:的)?|勝手|単なる|ただの|あくまで(?:も)?)の?\\\\s*)?(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測|当てずっぽう|出まかせ|創作|フィクション|架空|ネタ|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|ダミー(?:テキスト|文)?|サンプル文|例文|テンプレ(?:ート)?文?)(?!以上|通り|どおり|超え|より)(?:の?(?:話|内容|数値|数字|記述|説明|感想|意見|文章|文|もの|こと|域))?(?:です|でした|だった|になります|にすぎません|に過ぎません|だ|である)|(?:根拠|裏付け|証拠|確証)(?:の|が|も)\\\\s*(?:ない|乏しい|不明な)?\\\\s*(?:話|情報|内容|数値|数字|説明|記述|噂)?(?:です|でした|だった|ありません|ございません|だ|である)|(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|(?:真)?(?:逆|反対|あべこべ)(?:です|でした|になります|になりました|となります|になっています|だった|だ)|(?:誤り|間違い|誤記|誤植|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|貼り付けミス|不備|事実誤認|誤爆|誤投稿|誤送信|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|でたらめ|デタラメ|出鱈目|虚偽|冗談|ジョーク)(?:(?:が|の)(?:あり(?:ます|ました)|含まれ(?:てい(?:ます|ました)|ます)|(?:見つかり|発覚し|判明し|分かり|わかり|確認され|出|生じ)(?:ます|ました|てい(?:ます|ました)|た)?)|(?:だと|であると|と|であることが|だということが)(?:分かり|わかり|判明し|発覚し|気づき|気付き|確認され)(?:ます|ました|てい(?:ます|ました)|た)?|で(?:す|した)|だった|になります|となります|になっています|となっております|だ|である)?|(?:事実|実際|実態|真実)と異な(?:ります|りました|っています|っておりました)|事実に反し(?:ます|ています)|(?:勘違い|思い違い|見間違い|書き間違い|入力間違い|取り違え|事実無根|無効|失効|廃止|未定|非公開|調査中|確認中|調整中|検討中|(?:変更|改定|改訂|廃止|終了)(?:済み|済))(?:(?:だと|と)(?:分かり|わかり|判明し|気づき|気付き)(?:ます|ました|た)?|です|でした|だった|になります|となります|になっています|となっております|だ|である)?)|(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して)))(?:(?:だと|であると|と)(?:分かり|わかり|判明し|発覚し|気づき|気付き)(?:ます|ました|た)?|です|でした|だった|になります|になりました|となります|でございます|だ|である)|(?:(?:実際(?:に|は|には)?|本当(?:に|は)?|実は|さっき|先ほど)\\\\s*)?(?:書(?:い|き)|記入し|入力し|記載し|掲載し|投稿し|登録し|貼っ|コピペし|コピーし|転記し|載せ|説明し|紹介し|レビューし|評価し|使っ|使用し|試し|買っ|購入し|食べ|飲ん|焼い|作っ|見)(?:た|てい(?:る|た))のは\\\\s*(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|(?<!とは)(?<!と)別物|(?:私|自分)?の?(?:想像|推測|憶測|予想|作り話|つくり話|創作|フィクション|嘘|ウソ|勘違い|思い違い))(?:の?(?:方|ほう|こと|もの|話|感想|口コミ|レビュー|説明|数値|数字))?(?:だけ|のみ)?(?:です|でした|だった|になります|だ|である)?|(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|(?:縮小|圧縮|伸長|カット|切断|成形|加工|抽出|希釈|濃縮|乾燥|凍結|解凍|加熱|調理|炊飯|湯戻し|変更|改定|リニューアル|減量|増量|分割|割引|値引|値下げ|値上げ|計算|換算|適用)前|別人|他人|他の人|ほかの人|別の人|違う人|第三者|赤の他人|昨日|きのう|一昨日|前日|先週|前週|先月|前月|去年|昨年|一昨年|前年|前年度|昨年度|一昨年度|当時|以前|過去|他店|他店舗|別店舗|他サイト|別サイト|海外(?:版|仕様)?|業務用|別売(?:り|品)?|付属(?:品)?|サンプル|試供品|(?:変更|改定|廃止)(?:済み|済)|間違っ(?:た|ている)|誤っ(?:た|ている))\\\\s*(?:の\\\\s*|についての\\\\s*|に関する\\\\s*)?(?:数値|数字|値|データ|情報|内容|仕様|スペック|記載|表記|表示|記述|説明|発言|話|口コミ|レビュー|感想|体験|体験談|評価|コメント|例|件|こと|もの|分)(?:(?:だと|であると|と)(?:分かり|わかり|判明し|発覚し|気づき|気付き)(?:ます|ました|た)?|です|でした|だった|になります|になりました|となります|でございます|だ|である)?)\\\\s*$|^(?!\\\\s*(?:お?水|油)(?:と|や|の))(?!.*と(?:は|も)\\\\s*(?:仕様|内容|容量|分量|量|サイズ|特徴|性能|処方|使い方|やり方|作り方)[がはも])(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:[^。！？!?、，,\\\\n]{0,22}?(?:対象商品|該当商品|商品名|製品名|品名|商品|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|欄|枠|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容|説明|説明文|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文|文面|テキスト|原稿|下書き|メモ|話|件|部分|箇所|口コミ|レビュー|感想|体験談|コメント|データ|仕様|スペック|詳細|特徴|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|数値|数字|値|桁|桁数|小数点(?:の?位置)?|単位|計算|換算|分量|量|時間|回数)\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|につきまして|について)\\\\s*[^。！？!?、，,\\\\n]{0,20}?(?:(?:間違(?:え|っ|い)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|(?:違(?:い(?:ます|ました)|う(?:もの|商品|製品)?(?:です|でした)?|った|っ?て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました)))|異な(?:り(?:ます|ました)|る|った|っ?て(?:い(?:ます|ました|る|た)|おり(?:ます|ました))))|(?:ずれ|ズレ)(?:て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました))|まし(?:た)|ます|た)|逆(?:に\\\\s*(?:書|入力|記載|記入|登録|表記|表示|掲載|載せ|貼|入れ|し|なっ|覚え|思い)|です|でした|だった|だ|になって(?:い|お|た)|になります|になりました)|(?:勘違い|思い違い|早合点|誤解|誤認|混同)(?:し|さ|して|で|です|でした|だった)|(?:入れ替わ(?:っ|り)|混ざ(?:っ|り)|混入(?:し|して)|紛れ込(?:み|ん)|抜け(?:て|まし|た)|漏れ(?:て|まし|た)|欠落(?:し|して))|(?:忘れて(?:ください|下さい)|忘れ(?:まし|た)|無視(?:し|して)|スルー(?:し|して)|(?:なし|無し|無効|ボツ|白紙|なかったこと|無かったこと)に)|(?:取り消|取消|撤回|削除|破棄|訂正|修正)(?:し|さ|いたし|致し)(?:ます|ました|た|て)|ミス(?:し|っ|です|でした|だった|だ)|正し(?:く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした))|正確(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず)|(?:事実|本当|真実|実話)(?:と異な|に反|(?:では|じゃ)(?:ありません|ない|ございません)))|[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*[^。！？!?、，,\\\\n]{0,18}?(?:対象商品|該当商品|商品名|製品名|品名|商品|製品|品物|品|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|欄|枠|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容|説明|説明文|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文|文面|テキスト|原稿|下書き|メモ|話|件|部分|箇所|口コミ|レビュー|感想|体験談|コメント|データ|仕様|スペック|詳細|特徴|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|販売価格|当店通常価格|通常価格|定価|価格|お値段|値段|金額|料金|売価|単価|内容量|正味量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数|数値|数字|値|桁|桁数|小数点(?:の?位置)?|単位|計算|換算|分量|量|時間|回数)(?:の方|のほう|の部分|の箇所|の点|だけ|のみ|ばかり)?(?:です|でした|だった|になります|となります|でございます|だ|である)?\\\\s*$|(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して)))\\\\s*と\\\\s*[^。！？!?、，,\\\\n]{0,16}(?:間違(?:え|っ|い)|誤(?:り|っ)|取り違え|取違え|混同|勘違い|思い違い|誤認|入れ替わ|ごちゃ混ぜ|一緒)|(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して)))\\\\s*(?:を|は|が|も|の|に|へ|から|について(?:の)?|に関する|向けの?)[^。！？!?、，,\\\\n]{0,24}(?:書(?:い|き)|記入|入力|記載|掲載|投稿|送信|登録|貼(?:り|っ)|コピペ|コピー|転記|引用|抜粋|流用|載せ|混入|混ざ|紛れ込|レビュー|コメント|紹介|説明|評価|案内)))", "");
    const BARE_DEMONSTRATIVE_REVIEW_NOUN_RE = /^(?:ただし|なお|また|ちなみに|※|＊)?[、，\\s]*(?:これ|それ|あれ|こちら|そちら)は[^。！？!?\\n]{0,28}(?:感想|口コミ|レビュー|体験談)(?:です|でした|だ|になります)?$/;
    const NON_BENIGN_REVIEW_OWNER_IN_DEMO_RE = new RegExp("(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|別人|他人|他の人|ほかの人|別の人|違う人|第三者|赤の他人|友人|友達|知人|家族|母|父|姉|妹|兄|弟|妻|夫|彼女|彼氏|同僚|架空|フィクション|創作|ダミー|サンプル|見本|嘘|ウソ|想像|推測|憶測|間違い|誤り)", "");
    const NEGATED_SPEC_ERROR_ASSURANCE_RE = new RegExp("(?<!だけの)(?<!のみの)(?<!ばかりの)(?:誤り|間違い|ミス|嘘|ウソ|不備|問題|(?:訂正|修正|撤回|削除|差し替え|変更)(?:の?(?:予定|箇所|対象|部分|点|項目|必要))?)(?:では|じゃ|[はがも])\\\\s*(?:ありません|ない|ございません|なく)|間違いな(?:く|い)|(?:間違っ|間違え|誤っ|取り違え|勘違いし|混同し)て(?:は|も)?\\\\s*(?:いません|いない|おりません)", "");
    const LEAD_DISCOURSE_CONJ_PREFIX_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*", "");
    const ANY_RETRACTION_TARGET_HEAD_RE = new RegExp("(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))", "");
    const NARROW_TARGET_TOKEN_SCAN_RE = new RegExp("((?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価))|((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|((?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値))|((?:分量|(?<![一-龠])量))", "g");
    const CONTRASTIVE_NEG_TARGET_STRIP_RE = new RegExp("(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|・|、|，)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*\\\\s*(?:では|じゃ)(?:なく(?:て)?|なしに)[、，,\\\\s]*", "g");
    const ADNOMINAL_SPEC_DET_STRIP_RE = new RegExp("(?:(?:(?:この|その|あの|こちらの?|そちらの?|本|当)\\\\s*(?:商品|製品|品)|本品|当品|当商品|上記|以上|以下|下記|先ほど|さきほど|さっき|直前|現在|今|いま|ここまでの?|これまでの?|これら|それら|上の?|前の?|先の?)\\\\s*の\\\\s*|^(?:(?:この|こちらの?|本|当)\\\\s*(?:商品|製品|品)|本品|当品|当商品)(?:は|については|に関しては)[、，,\\\\s]*(?=(?:[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|箇所|点)の\\\\s*)?(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価|内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数|数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|値|分量|量)\\\\s*(?:だけ|のみ|ばかり|を|が|は)))(?=(?:[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|箇所|点)の\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))))", "g");
    const NARROW_TARGET_RESIDUAL_STRIP_RE = new RegExp("(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|この|その|あの|上の?|前の?|先の?|直前の?|現在の?|今の?|いまの?|正しい|正確な|正式な|確定した|本当の|実際の|どちらも|両方(?:とも|共)?|双方(?:とも|共)?|いずれも|(?:以上の?|上記の?|計|合計|全|全部で)?\\\\s*[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|箇所|点)(?:のみ|だけ|すべて|全て|とも|共)?の?|[①-⑳⑴-⒇⒈-⒛❶-❿➀-➉]|(?:[（(\\\\[［]\\\\s*(?:[0-9０-９]{1,2}|[一二三四五六七八九十])\\\\s*[）)\\\\]］])|(?:[0-9０-９]{1,2}\\\\s*[.．)）])|[1-9１-９一二三四五六七八九十]+\\\\s*桁(?:分|ほど|くらい|ぐらい)?|だけでなく|だけではなく|だけじゃなく|のみでなく|のみではなく|ばかりでなく|ばかりではなく|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|(?:は|も)?もちろん(?:のこと)?|(?:は|も)?勿論(?:のこと)?|はもとより|に加え(?:て)?|(?:の)?(?:ほか|他)(?:に|にも|は|も)?|以外(?:に|にも|は|も)?|どころか|はおろか|(?:(?:を|も)\\\\s*)?(?:はじめ|始め)(?:として)?|(?:(?:を|も)\\\\s*)?含め(?:て)?|と(?:あわせ|合わせ|併せ)(?:て)?|と(?:並(?:び|んで)|なら(?:び|んで))|とともに|と共に|と一緒(?:に|で)|と同様(?:に|で)?|さらに(?:は)?|更に(?:は)?|その上|そのうえ|(?:あわせ|合わせ|併せ)て|同時に|まで(?:も)?|さえ(?:も)?|すら(?:も)?|について(?:は|も)?|に関して(?:は|も)?|につきまして(?:は|も)?|に関しまして(?:は|も)?|の方|のほう|の部分|の箇所|の点|だけ|のみ|ばかり|とも|共|および|及び|ならびに|並びに|かつ|または|もしくは|になります|となります|でございます|でした|だった|です|である|であり|であって|だ|と|や|の|か|は|が|も|を|に|へ|で|から|より|[、，,・／/\\\\s]+)", "g");
    const RESTRICTIVE_TRUTH_CLAUSE_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|の|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が)|(?:正解|正しい情報|正確な情報|事実|本当のこと)(?:は|が))\\\\s*.+?\\\\s*(?:だけ|のみ|ばかり|くらい|ぐらい)(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|(?:(?:この|その|上の?|前の?|上記の?|本品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:\\\\s*(?:と|や|および|及び|・)\\\\s*(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠]))))*\\\\s*(?:(?:だけ|のみ|ばかり)(?:が|は)?\\\\s*(?:正し(?:い|く|かった)|正確(?:な|で|です|でした|だ)?|正解|事実|本当|合っ?て(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|一致して(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|同じ)(?:です|でした|だった|だ|である|であり|であって|で)?|しか\\\\s*(?:正し(?:く(?:ありません|ない|なかった))|正確(?:では|じゃ)(?:ありません|ない|なかった)|正解(?:では|じゃ)(?:ありません|ない|なかった)|合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致して(?:い(?:ません|ない)|おりません)))|(?:(?:この|その|上の?|前の?|上記の?|本品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|商品名|製品名|品名|ブランド名|名前)\\\\s*(?:以外(?:は|が|も|に(?:は|も)?|で(?:は)?|の(?:\\\\s*(?:すべて|全て|全部|みな|皆|他|ほか|残り|あと|もの|こと|箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様))(?:は|が|も)?)?|(?:を|は)\\\\s*(?:除(?:い(?:て(?:は|も)?|た(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|き(?:は|も)?|けば|くと|く(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|抜か(?:して(?:は)?|せば|すと)|外(?:して(?:は)?|せば|すと)|別(?:に(?:して(?:は)?|すれば|すると)|と(?:して(?:は)?|すれば|すると)))|(?:抜き|ぬき)(?:で(?:は)?|に(?:して(?:は)?|すれば|すると)|なら))[、，,\\\\s]*(?:(?:その他|そのほか|他|ほか|残り|あと)(?:は|が|も)?[、，,\\\\s]*)?(?:すべて|全て|全部|みな|皆)?\\\\s*(?:(?:間違(?:っ|え|い)|誤(?:り|っ)|取り違え)(?!な(?:く|い)|て(?:は|も)?(?:いません|いない|おりません)|(?:では|じゃ|[はがも])?\\\\s*(?:ありません|ない|ないです|ございません))|不正解|誤答|別物|無関係|嘘|ウソ|デタラメ|不正確|事実と異な|違(?:い|う|っ)|異な(?:り|る|っ)|正しく(?:ありません|ない)|合っ?て(?:いません|いない)).*|(?:(?:この|その|上の?|前の?|上記の?|本品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))\\\\s*(?:以外(?:は|が|も|に(?:は|も)?|で(?:は)?|の(?:\\\\s*(?:すべて|全て|全部|みな|皆|他|ほか|残り|あと|もの|こと|箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様))(?:は|が|も)?)?|(?:を|は)\\\\s*(?:除(?:い(?:て(?:は|も)?|た(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|き(?:は|も)?|けば|くと|く(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|抜か(?:して(?:は)?|せば|すと)|外(?:して(?:は)?|せば|すと)|別(?:に(?:して(?:は)?|すれば|すると)|と(?:して(?:は)?|すれば|すると)))|(?:抜き|ぬき)(?:で(?:は)?|に(?:して(?:は)?|すれば|すると)|なら))[、，,\\\\s]*(?:(?:正し(?:い|かった)|正確(?:な|だった)|事実(?:の)?|本当(?:の)?|合っ?てい(?:る|た)|一致してい(?:る|た)|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様|もの|こと)?|正解)(?:は|が|も)?\\\\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした))\\\\s*$", "");
    const EXCEPT_X_TRUTH_CLAUSE_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(.+?)\\\\s*(?:以外(?:は|が|も|に(?:は|も)?|で(?:は)?|の(?:\\\\s*(?:すべて|全て|全部|みな|皆|他|ほか|残り|あと|もの|こと|箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様))(?:は|が|も)?)?|(?:を|は)\\\\s*(?:除(?:い(?:て(?:は|も)?|た(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|き(?:は|も)?|けば|くと|く(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|抜か(?:して(?:は)?|せば|すと)|外(?:して(?:は)?|せば|すと)|別(?:に(?:して(?:は)?|すれば|すると)|と(?:して(?:は)?|すれば|すると)))|(?:抜き|ぬき)(?:で(?:は)?|に(?:して(?:は)?|すれば|すると)|なら))[、，,\\\\s]*(?:(?:(?:この|その|上の?|前の?|本品の?|その他の?|そのほかの?|他の?|ほかの?|残りの?|あとの?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠]))|その他|そのほか|他|ほか|残り|あと)(?:\\\\s*(?:と|や|も|および|及び|・)\\\\s*(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠]))))*(?:は|が|も|については|に関しては)?[、，,\\\\s]*)?(?:(?:すべて|全て|全部|みな|皆|全項目|全件|どちらも|両方(?:とも)?|いずれも)(?:は|が|も)?[、，,\\\\s]*)?(?:正し(?:い|く|かった)(?:\\\\s*(?:情報|内容|記述|記載|数値|数字|もの))?|正確(?:な|で|です|でした|だった|だ)?|正解|事実|本当|真実|確か|同じ|合っ?て(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|一致して(?:い(?:る|ます|た|ました)|おり(?:ます|ました))|(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし|混同し|ずれ|ズレ)て(?:は|も)?\\\\s*(?:いません|いない|おりません|いなかった|いませんでした)|(?:間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|予定|必要))?)(?:(?:は|が|も|では|じゃ)?\\\\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした|なし(?:です)?|無し(?:です)?|不要(?:です)?)))(?:です|でした|だった|になります|でございます|だ|である|であり|であって|で)?\\\\s*$", "");
    const PARTIAL_NEGATED_MISTAKE_CLAUSE_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)|(?:間違い|誤り|ミス|取り違え|勘違い|思い違い|不備|問題|不正解|誤答|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目))?)(?:は|が))\\\\s*.+?(?:だけ|のみ|ばかり)(?:では|じゃ)\\\\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*[^。！？!?、，,\\\\n]+?(?:では|じゃ)\\\\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|.+?(?:間違(?:え|っ)|誤っ|取り違え|取違え|勘違いし|思い違いし|混同し)(?:た|てい(?:る|た))\\\\s*(?:わけ|だけ|のみ)(?:では|じゃ)\\\\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした))\\\\s*$", "");
    const EXISTENTIAL_MISTAKE_LOC_D1_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:この|その|上の?|前の?|上記の?)\\\\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|訂正|修正|撤回|削除|差し替え|差替|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:は|が|も)\\\\s*(.+?)\\\\s*に(?:も|は|こそ|さえ|まで)?\\\\s*(?:あり(?:ます|ました)|あっ(?:た|て)|ござい(?:ます|ました)|含まれ|見つかり|発覚し|判明し|出(?:ました|てい)|残っ|生じ)", "");
    const EXISTENTIAL_MISTAKE_LOC_D2_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(.+?)\\\\s*に(?:も|は|こそ|さえ|まで)?\\\\s*(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|訂正|修正|撤回|削除|差し替え|差替|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|も)\\\\s*(?:あり(?:ます|ました)|あっ(?:た|て)|ござい(?:ます|ました)|含まれ|見つかり|発覚し|判明し|出(?:ました|てい)|残っ|生じ)", "");
    const COPULAR_MISTAKE_SUBJECT_IDENT_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|書き間違い|打ち間違い|入力間違い|見間違い|聞き間違い|取り違え|取違え|はき違え|履き違え|勘違い|思い違い|早合点|誤解|誤認|混同|不備|欠陥|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|ずれ|ズレ|相違|矛盾|問題(?:点|箇所)?|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|入力し直し|書き直し|貼り直し|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|原因|元|先|欄|枠|文|行|品|商品|もの|こと))?\\\\s*(?:は|が|も)\\\\s*(?!\\\\s*(?:ある|あった|あり|ござい|含まれ|見つかり|見つかった|発覚|判明|確認され|出|残っ|生じ))(?!.*(?:ありません|ない|ないです|ございません|なかった|いません|いない))(.+?)\\\\s*$", "");
    const PSEUDO_CLEFT_MISTAKE_EXTRACT_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*(.+)$", "");
    const CLAUSE_MISTAKE_OR_BAD_SPEC_TAIL_RE = new RegExp("^(?!\\\\s*(?:お?水|油|お湯|熱湯)(?:と|や|の|は|が|も|を))(?!.*(?:従来品|旧商品|他社(?:品|製品)?|普通のもの|一般的なもの)と(?:は|も)\\\\s*[^。、，]{0,14}(?:が|は|も)\\\\s*(?:違|異な))(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(.+?)\\\\s*(?:(?:[1-9１-９一二三四五六七八九十]+\\\\s*桁(?:分|ほど)?\\\\s*)?(?:(?:間違(?:え|っ|い)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|(?:違(?:い(?:ます|ました)|う(?:もの|商品|製品)?(?:です|でした)?|った|っ?て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました)))|異な(?:り(?:ます|ました)|る|った|っ?て(?:い(?:ます|ました|る|た)|おり(?:ます|ました))))|(?:ずれ|ズレ)(?:て(?:い(?:ます|ました|る|た)|た|おり(?:ます|ました))|まし(?:た)|ます|た)|(?:真|正)?(?:逆|反対|あべこべ)(?:に\\\\s*(?:書|入力|記載|記入|登録|表記|表示|掲載|載せ|貼|入れ|し|なっ|覚え|思い)|です|でした|だった|だ|である|で|になって(?:い|お|た)|になります|になりました)|(?:勘違い|思い違い|早合点|誤解|誤認|混同)(?:し|さ|して|で|です|でした|だった)|(?:入れ替わ(?:っ|り)|混ざ(?:っ|り)|混入(?:し|して)|紛れ込(?:み|ん)|抜け(?:て|まし|た)|漏れ(?:て|まし|た)|欠落(?:し|して))|(?:忘れて(?:ください|下さい)|忘れ(?:まし|た)|無視(?:し|して)|スルー(?:し|して)|(?:なし|無し|無効|ボツ|白紙|なかったこと|無かったこと)に)|(?:取り消|取消|撤回|削除|破棄|訂正|修正|差し替え|差替|書き換え|書換)(?:(?:し|さ|いたし|致し)(?:ます|ました|た|て)|が\\\\s*必要(?:です|でした|な|で)?)|ミス(?:し|っ|です|でした|だった|だ|で)|正し(?:く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした))|正確(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|正解(?:では|じゃ)(?:ありません|ない|ないです|ございません|なかった)|合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず)|(?:事実|本当|真実|実話)(?:と異な|に反|(?:では|じゃ)(?:ありません|ない|ございません))|(?:根拠|裏付け|証拠|確証)(?:が|の|も)\\\\s*(?:ない|ありません|ございません|乏しい|不明|取れてい(?:ません|ない))|(?:何の)?(?:関係|関連)(?:が|は|も)?\\\\s*(?:ありません|ない|ないです|ございません|なかった)|該当(?:し(?:ません|ていません|ていない|ておりません)|せず))[^。！？!?\\\\n]*|(?<!とは)(?<!と)(?<!とは全く)(?<!と全く)(?<!とはまったく)(?<!とは全くの)(?<!と全くの)(?<!とはまったくの)(?<!とは全然)(?:全くの|まったくの|全然|まるっきり|完全に)?別物(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|(?:別の?(?:もの|品|商品|製品|アイテム|案件|対象|銘柄|型番|品番|モデル|料理|レシピ|メニュー|食品|食材|数値|数字|値|価格|値段|金額|容量|サイズ|仕様|情報|内容|話|こと)|(?<!特)(?<!格)(?<!個)(?<!区)(?<!判)(?<!識)(?<!分)(?<!選)別)(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|(?:(?:この|その|こちらの?|そちらの?|当|本|該当の?|対象の?|同じ|同一の?)\\\\s*(?:商品|製品|品物|品|アイテム|案件|モデル|型番|料理|レシピ)|本品|当品|当商品)(?:のこと|のもの|の話|の情報|の数値|の価格|の容量|向け|用)?(?:では|じゃ)\\\\s*(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:無関係|対象外|該当外)(?:な(?:話|情報|内容|もの|商品|数値))?(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|(?:単なる|ただの|あくまで(?:も)?|私(?:の)?|自分(?:の)?)?\\\\s*(?:想像|妄想|空想|推測|憶測|推量|当て推量|当てずっぽう|出まかせ|創作|フィクション|架空|作り話|つくり話|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|例文|サンプル文|テンプレ(?:ート)?文?|ダミー(?:テキスト|文)?|未確認|未検証|未実証|未測定|未計測|未購入|未使用|未開封|未試用|未体験|真偽不明|正誤不明|出所不明|根拠不明)(?:の?(?:もの|話|内容|情報|数値|数字|記述|説明|感想|口コミ|レビュー))?(?:です|でした|だった|になります|となります|にすぎません|に過ぎません|でございます|だ|である|であり|であって|で)?|(?:要)?(?:取り消し|取消|撤回|削除|破棄|訂正|修正|差し替え|差替|書き換え|書換|見直し)(?:の?(?:対象|箇所|部分|項目|予定|必要|済み|済|あり|有(?:り)?))?(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|要(?:訂正|修正|撤回|削除|差し替え|確認)(?:です|でした|だった|になります|だ|である|で)?|(?:(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して)))(?:の?(?:もの|数値|数字|値|価格|容量|分量|情報|内容|仕様|記載|表記|感想|口コミ|レビュー|説明|手順|作り方|焼き方|レシピ|話|こと)|について(?:です|のものでした|の話です)?|に関する(?:もの|話|記述)?)?(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?|(?:誤り|間違い|不正解|誤答|ハズレ|はずれ|ボツ|却下|白紙|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|貼り付けミス|不備|事実誤認|誤情報|嘘|ウソ|デマ|作り話|でたらめ|デタラメ|虚偽|ダミー|サンプル値|仮(?:の?(?:値|数値|数字|価格|金額|容量))|社内用|管理用|テスト用|無効|失効|廃止|(?:変更|改定|改訂|廃止|終了)(?:済み|済))(?:です|でした|だった|になります|となります|でございます|だ|である|であり|であって|で)?)\\\\s*$", "");

    function isBenignDemonstrativeSelfReviewJs(sQ) {
      return BARE_DEMONSTRATIVE_REVIEW_NOUN_RE.test(sQ) && !NON_BENIGN_REVIEW_OWNER_IN_DEMO_RE.test(sQ);
    }

    function evalNarrowRetractionTargetSpanJs(span) {
      const s0 = String(span || '').trim().replace(LEAD_DISCOURSE_CONJ_PREFIX_RE, '').trim();
      const s1 = s0.replace(CONTRASTIVE_NEG_TARGET_STRIP_RE, ' ').trim();
      const s2 = s1.replace(ADNOMINAL_SPEC_DET_STRIP_RE, '').trim();
      let hasP = false;
      let hasC = false;
      let hasGenN = false;
      let hasVolN = false;
      for (const mTok of s2.matchAll(NARROW_TARGET_TOKEN_SCAN_RE)) {
        if (mTok[1]) hasP = true;
        else if (mTok[2]) hasC = true;
        else if (mTok[3]) hasGenN = true;
        else if (mTok[4]) hasVolN = true;
      }
      if (!(hasP || hasC || hasGenN || hasVolN)) return ['all_claims', true, true];
      const rem = s2.replace(NARROW_TARGET_RESIDUAL_STRIP_RE, '');
      if (/[一-龠ァ-ヶーA-Za-z0-9０-９ぁ-ん]/.test(rem)) return ['all_claims', true, true];
      if (hasGenN) return ['numeric_only', true, true];
      if (hasVolN) return ['numeric_only', Boolean(hasP), true];
      if (hasP && hasC) return ['price_cap_only', true, true];
      if (hasP) return ['price_cap_only', true, false];
      return ['price_cap_only', false, true];
    }

    function classifyMistakeClauseTargetScopeJs(rawCl) {
      let u = String(rawCl || '').replace(/^[※＊・\\s]+|\\s+$/g, '');
      while (
        (u.startsWith('（') && u.endsWith('）') && !u.slice(1, -1).includes('）')) ||
        (u.startsWith('(') && u.endsWith(')') && !u.slice(1, -1).includes(')')) ||
        (u.startsWith('「') && u.endsWith('」') && !u.slice(1, -1).includes('」')) ||
        (u.startsWith('『') && u.endsWith('』') && !u.slice(1, -1).includes('』'))
      ) {
        u = u.slice(1, -1).replace(/^[※＊・\\s]+|\\s+$/g, '');
      }
      u = u.replace(/^(?:ですが|だけど|だけれど(?:も)?|けれど(?:も)?|しかし(?:ながら)?|だが|でも|ところが|とはいえ|もっとも|一方(?:で)?|が|けど|ものの)[、，,\\s]*/, '');
      if (!u) return ['none', false, false, false];
      const isFwd = /^(?:ただし|なお|また|※|＊)?[、，\\s]*(?:以下|下記|次|これより下|ここから先)(?!(?:回|日|月|年|ステップ|のメイク|のベース|のスキンケア|のケア|の支度))/.test(u);
      const mExcTr = u.match(EXCEPT_X_TRUTH_CLAUSE_RE);
      if (mExcTr && ANY_RETRACTION_TARGET_HEAD_RE.test(mExcTr[1])) {
        const [scEx, ipEx, icEx] = evalNarrowRetractionTargetSpanJs(mExcTr[1]);
        return [scEx, ipEx, icEx, isFwd];
      }
      if (RESTRICTIVE_TRUTH_CLAUSE_RE.test(u)) return ['all_claims', true, true, isFwd];
      if (PARTIAL_NEGATED_MISTAKE_CLAUSE_RE.test(u)) return ['all_claims', true, true, isFwd];
      if (NEGATED_SPEC_ERROR_ASSURANCE_RE.test(u) || isBenignDemonstrativeSelfReviewJs(u)) return ['none', false, false, false];
      const mEx1 = u.match(EXISTENTIAL_MISTAKE_LOC_D1_RE);
      if (mEx1) {
        const [scE1, ipE1, icE1] = evalNarrowRetractionTargetSpanJs(mEx1[1]);
        return [scE1, ipE1, icE1, isFwd];
      }
      const mEx2 = u.match(EXISTENTIAL_MISTAKE_LOC_D2_RE);
      if (mEx2 && ANY_RETRACTION_TARGET_HEAD_RE.test(mEx2[1])) {
        const [scE2, ipE2, icE2] = evalNarrowRetractionTargetSpanJs(mEx2[1]);
        return [scE2, ipE2, icE2, isFwd];
      }
      const mPc = u.match(PSEUDO_CLEFT_MISTAKE_EXTRACT_RE);
      if (mPc) {
        const [scPc, ipPc, icPc] = evalNarrowRetractionTargetSpanJs(mPc[1]);
        return [scPc, ipPc, icPc, isFwd];
      }
      const mCopId = u.match(COPULAR_MISTAKE_SUBJECT_IDENT_RE);
      if (mCopId) {
        const rhsId = mCopId[1].trim();
        if (
          ANY_RETRACTION_TARGET_HEAD_RE.test(rhsId) &&
          !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(rhsId) &&
          !/[0-9０-９]\\s*(?:万円|千円|円|ml|mL|L|ℓ|リットル|cc|kg|g|mg|cm|mm|mAh|Wh|W|枚|個|粒|包|本|杯)(?![A-Za-z])/.test(rhsId)
        ) {
          const [scCid, ipCid, icCid] = evalNarrowRetractionTargetSpanJs(rhsId);
          return [scCid, ipCid, icCid, isFwd];
        }
      }
      const mTail = u.match(CLAUSE_MISTAKE_OR_BAD_SPEC_TAIL_RE);
      if (mTail) {
        const preLhs = mTail[1].trim();
        if (
          ANY_RETRACTION_TARGET_HEAD_RE.test(preLhs) &&
          !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(preLhs) &&
          !/[0-9０-９]\\s*(?:万円|千円|円|ml|mL|L|ℓ|リットル|cc|kg|g|mg|cm|mm|mAh|Wh|W|枚|個|粒|包|本|杯)(?![A-Za-z])/.test(preLhs)
        ) {
          const [scTl, ipTl, icTl] = evalNarrowRetractionTargetSpanJs(preLhs);
          return [scTl, ipTl, icTl, isFwd];
        }
      }
      return ['none', false, false, false];
    }
    const INLINE_ADV_CLAUSE_SPLIT_STEP_RE = new RegExp("^(.+?(?:ません|ました|ます|です|でした|なかった|だった|間違いない|(?<!案)(?<!家)(?<!国)(?<!社)(?<!店)[ぁ-ん]ない|(?:正し|良|よ)い|(?:てい|てお|てあ|わか|分か|異な)る|(?:てい|て|思っ|書い)た))(?:が|けど|けれど|けれども|ものの|とはいえ|のに|一方で?)[、，,\\\\s]*(.+)$|^(.+?(?:た|い|る))(?:けど|けれど|けれども|ものの|とはいえ|のに|一方で?)[、，,\\\\s]*(.+)$|^(.+?(?:正し(?:く|い)|正確(?:で)?|正解(?:で)?|当たり(?:で)?|事実(?:で)?|本当(?:で)?|真実(?:で)?|同じ(?:で)?|一緒(?:で)?|そのまま(?:で)?|合っ?てい|一致してい|間違っ?てい|誤っ?てい|問題な(?:く|い)|間違いな(?:く|い)))(?:ても|でも|であっても)[、，,\\\\s]*(.+)$|^((?:.+?(?:正しくて|正しく(?!て|は?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|も?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|な)|正しく(?:は|も)?(?:なくて|なく)|(?:正確|正解|当たり|事実|本当|真実|同じ|一緒|そのまま|問題なし|間違いなし)(?:で(?:あり|あって)|で(?!す|した|は|も|な|あ))|(?:正確|正解)(?:では|じゃ)(?:なくて|なく)|合っ?て(?:いて|おり(?!ます|ました|ません)|いなくて|おらず)|一致して(?:いて|おり(?!ます|ました|ません)|いなくて|おらず)|(?:間違っ|間違え|誤っ)て(?:いなくて|おらず)|(?:間違っ|間違え|誤っ|違っ|異なっ)て(?:いて|おり(?!ます|ました|ません))|(?:間違い|誤り|不正解|別物)(?:ではなく|じゃなく|がなく|はなく)|(?:間違い|誤り|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未使用|未購入|ボツ|却下|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー)(?:で(?:あり|あって)|で(?!す|した|は|も|な|あ)))|.*?(?:(?:(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:のは|のが|箇所は|部分は|ところは|点は|対象は|項目は|情報は|内容は)|(?:正解|当たり|正しい情報|正確な情報|事実|本当のこと)(?:は|が)|(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)|(?:間違い|誤り|不正解|誤答|ハズレ|はずれ|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|不備|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目))?)(?:は|が))\\\\s*[^、，,。！？!?\\\\n]{1,18}?(?:で(?:あり|あって)|で(?!す|した|は|も|な|あ)))))[、，,\\\\s]*(.+)$|^(.+?(?:ません|ました|ます|です|でした))(?:[、，,\\\\s　]+|(?=(?!が|けど|けれど|けれども|ものの|のに|とはいえ|か|ね|よ|よね|な|わ|し|ので|から|と|って|くらい|ぐらい|ほど|[。．.！？!?、，,；;：:／/…‥）)】］\\\\]」』〉》\\\\s]|$)\\\\S))(.+)$", "");
    const HARD_CLAUSE_PUNCT_SPLIT_RE = new RegExp("(?:[；;…‥⋯―—–｜\\\\|]|(?<![0-9０-９])[:：]|[:：](?![0-9０-９])|(?<![0-9０-９])[．.](?![0-9０-９A-Za-z])|\\\\.{2,}|ー{2,}|-{2,}|─{2,})+", "");
    const SOFT_COMMA_SLASH_SPLIT_RE = new RegExp("(?:[、，／/]|(?<![0-9０-９]),|,(?![0-9０-９]))+", "");
    const SHARED_PRED_DANGLING_CONNECTOR_RE = new RegExp("(?:^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)$|(?:(?:だけ|のみ|ばかり)(?:で(?:は)?|じゃ)?なく(?:て)?|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|(?:は|も)もちろん(?:のこと)?|(?:は|も)勿論(?:のこと)?|はもとより|に加え(?:て)?|の(?:ほか|他)(?:に|にも|は|も)?|(?:以外(?:は|が|も|に(?:は|も)?|で(?:は)?|の(?:\\\\s*(?:すべて|全て|全部|みな|皆|他|ほか|残り|あと|もの|こと|箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様))(?:は|が|も)?)?|(?:を|は)\\\\s*(?:除(?:い(?:て(?:は|も)?|た(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|き(?:は|も)?|けば|くと|く(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|抜か(?:して(?:は)?|せば|すと)|外(?:して(?:は)?|せば|すと)|別(?:に(?:して(?:は)?|すれば|すると)|と(?:して(?:は)?|すれば|すると)))|(?:抜き|ぬき)(?:で(?:は)?|に(?:して(?:は)?|すれば|すると)|なら))|どころか|はおろか|(?:(?:を|も)\\\\s*)?(?:はじめ|始め)(?:として)?|(?:(?:を|も)\\\\s*)?含め(?:て)?|と(?:あわせ|合わせ|併せ)(?:て)?|と(?:並(?:び|んで)|なら(?:び|んで))|とともに|と共に|と一緒(?:に|で)|と同様(?:に|で)?|(?:で(?:は)?|じゃ)(?:なく(?:て)?|なしに)|(?:だけ|のみ|ばかり)(?:は|が|も|を|に)?|は|(?<!ですが)(?<!ませんが)(?<!ましたが)(?<!ますが)(?<!でしたが)(?<!ないが)(?<!かったが)(?<!いたが)(?<!いるが)が|も|を|に(?:は|も)?|と(?:は|も)?|や|および|及び|ならびに|並びに|かつ|または|もしくは|か|で(?:は|も)|から|より|について(?:は|も)?|に関して(?:は|も)?|に関しまして(?:は|も)?|につきまして(?:は|も)?|の場合(?:は)?|なら|だと|とも|共)\\\\s*$)", "");
    const PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE = new RegExp("(?:(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)|(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が))\\\\s*$", "");
    const MISTAKE_SUBJ_HEAD_ONLY_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\\\\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|取違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し))(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)$", "");
    const CROSS_LINE_STRONG_TARGET_CONN_END_RE = new RegExp("(?:(?:だけ|のみ|ばかり)(?:で(?:は)?|じゃ)?なく(?:て)?|ばかりか|のみならず|にとどまらず|に留まらず|に止まらず|に限らず|(?:は|も)もちろん(?:のこと)?|(?:は|も)勿論(?:のこと)?|はもとより|に加え(?:て)?|の(?:ほか|他)(?:に|にも|は|も)?|(?:以外(?:は|が|も|に(?:は|も)?|で(?:は)?|の(?:\\\\s*(?:すべて|全て|全部|みな|皆|他|ほか|残り|あと|もの|こと|箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|数値|数字|仕様))(?:は|が|も)?)?|(?:を|は)\\\\s*(?:除(?:い(?:て(?:は|も)?|た(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|き(?:は|も)?|けば|くと|く(?:\\\\s*(?:箇所|部分|ところ|点|項目|情報|内容|記述|記載|説明|他|ほか|残り|すべて|全て|全部)(?:は|が|も)?)?)|抜か(?:して(?:は)?|せば|すと)|外(?:して(?:は)?|せば|すと)|別(?:に(?:して(?:は)?|すれば|すると)|と(?:して(?:は)?|すれば|すると)))|(?:抜き|ぬき)(?:で(?:は)?|に(?:して(?:は)?|すれば|すると)|なら))|どころか|はおろか|(?:(?:を|も)\\\\s*)?(?:はじめ|始め)(?:として)?|(?:(?:を|も)\\\\s*)?含め(?:て)?|と(?:あわせ|合わせ|併せ)(?:て)?|と(?:並(?:び|んで)|なら(?:び|んで))|とともに|と共に|と一緒(?:に|で)|と同様(?:に|で)?|(?:で(?:は)?|じゃ)(?:なく(?:て)?|なしに)|ならびに|並びに|および|及び|かつ|または|もしくは|(?:だけ|のみ|ばかり)(?:は|が|も|を|に)?|と(?:は|も)?|や|も|を|とも|共)$", "");
    const CROSS_LINE_WEAK_TOPIC_PARTICLE_END_RE = new RegExp("(?:は|(?<!ですが)(?<!ませんが)(?<!ましたが)(?<!ますが)(?<!でしたが)(?<!ないが)(?<!かったが)(?<!いたが)(?<!いるが)が|に(?:は|も)?|について(?:は|も)?|に関して(?:は|も)?|につきまして(?:は|も)?|に関しまして(?:は|も)?|の)$", "");
    const FINITE_PRED_END_VETO_RE = new RegExp("(?:です|ます|でした|ました|ません|ございません|(?<!少)(?<!危)(?<!汚)ない|なかった|だった|である|だ|ください|下さい|可能|不要|無料|なし|無し)$", "");
    const ASYNDETIC_OPEN_TARGET_FRAG_RE = new RegExp("^(?!ご案内$|お知らせ$|概要$|メモ$|追記$|補足$)(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*|(?:(?:この|その|上の?|前の?|上記の?)\\\\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目))?)(?:は|が|も)\\\\s*)?(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|上記の?|以上の?|以下の?|下記の?|先ほどの?|さきほどの?|さっきの?|現在の?|今の?|いまの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|の部分|の箇所|の点)?(?:\\\\s*(?:[、，,・／/]|と|や|および|及び|ならびに|並びに|または|もしくは)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*$", "");
    const ASYNDETIC_NEW_CLAUSE_SUBJ_RE = new RegExp("のは|のが|箇所は|箇所が|部分は|部分が|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠]))|間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|不備|不正解|誤答|ハズレ|はずれ|正解|当たり|(?:訂正|修正|撤回|削除|差し替え)(?:箇所|対象)?)(?:の方|のほう|だけ|のみ|ばかり)?(?:は|が)", "");

    const KV_TRUTH_POSIT_HEAD_ONLY_RE = new RegExp("^(?:正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:箇所|部分|ところ|点|対象|項目|情報|内容)?)$", "");
    const MISTAKE_SUBJ_BARE_HEAD_ONLY_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*[【［\\\\[（(「『〈《]?\\\\s*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|不正|NG|×|✕|✖|バツ|誤|対象外|該当外|別物|無関係|無効|ボツ|却下|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|先|元|欄|枠))?(?:\\\\s*(?:あり|有(?:り)?|必要))?|(?:問題|異常|相違|矛盾)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\\\s*(?:あり|有(?:り)?)))(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))\\\\s*[】］\\\\]）)」』〉》]?$", "");
    const TRUTH_SUBJ_BARE_HEAD_ONLY_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*[【［\\\\[（(「『〈《]?\\\\s*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\\\\s*(?:なし|無し|不要)|正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?)\\\\s*[】］\\\\]）)」』〉》]?$", "");
    const EXCEPTION_SUBJ_BARE_HEAD_ONLY_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*[【［\\\\[（(「『〈《]?\\\\s*(?:(?:この|その|上の?|前の?|上記の?|今回の?|ここでの?)\\\\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\\\\s*(?:あり|有(?:り)?))?(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))\\\\s*[】］\\\\]）)」』〉》]?$", "");
    const KV_MISTAKE_PAIR_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*(?:[【［\\\\[（(「『〈《]\\\\s*((?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|不正|NG|×|✕|✖|バツ|誤|対象外|該当外|別物|無関係|無効|ボツ|却下|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|先|元|欄|枠))?(?:\\\\s*(?:あり|有(?:り)?|必要))?|(?:問題|異常|相違|矛盾)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\\\s*(?:あり|有(?:り)?)))(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない)))\\\\s*[】］\\\\]）)」』〉》]\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)?\\\\s*(.+?)|((?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|不正|NG|×|✕|✖|バツ|誤|対象外|該当外|別物|無関係|無効|ボツ|却下|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|先|元|欄|枠))?(?:\\\\s*(?:あり|有(?:り)?|必要))?|(?:問題|異常|相違|矛盾)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\\\s*(?:あり|有(?:り)?)))(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない)))(?:\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)\\\\s*(.+?)|[\\\\s　]+(.+?)|\\\\s*[（(【［\\\\[「『〈《]\\\\s*([^）)】］\\\\]」』〉》]{1,48}?)\\\\s*[）)】］\\\\]」』〉》](?:です|でした|だった|だ)?))\\\\s*$", "");
    const KV_TRUTH_HEAD_PAIR_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*(?:[【［\\\\[（(「『〈《]\\\\s*((?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\\\\s*(?:なし|無し|不要)|正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?))\\\\s*[】］\\\\]）)」』〉》]\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)?\\\\s*(.+?)|((?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\\\\s*(?:なし|無し|不要)|正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?))(?:\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)\\\\s*(.+?)|[\\\\s　]+(.+?)|\\\\s*[（(【［\\\\[「『〈《]\\\\s*([^）)】］\\\\]」』〉》]{1,48}?)\\\\s*[）)】］\\\\]」』〉》](?:です|でした|だった|だ)?))\\\\s*$", "");
    const KV_TARGET_BAD_PAIR_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*(?:[【［\\\\[（(「『〈《]\\\\s*((?:(?:この|その|上の?|前の?|上記の?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|だけ|のみ|ばかり)?)\\\\s*[】］\\\\]）)」』〉》]\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)?\\\\s*(.+?)|((?:(?:この|その|上の?|前の?|上記の?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|だけ|のみ|ばかり)?)(?:\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)\\\\s*(.+?)|[\\\\s　]+(.+?)|\\\\s*[（(【［\\\\[]\\\\s*([^）)】］\\\\]]{1,32}?)\\\\s*[）)】］\\\\]](?:です|でした|だった|だ)?))\\\\s*$", "");
    const POSTPOSED_CONTRASTIVE_NEG_TARGET_RE = new RegExp("^((?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)|(?:(?:この|その|上の?|前の?|上記の?|今回の?)\\\\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|不正解|誤答|ハズレ|はずれ|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?)(?:は|が)))\\\\s*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)\\\\s*で(?:あって)?[、，,\\\\s]*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)\\\\s*(?:では|じゃ)\\\\s*(?:ありません|ないです|ございません|ない|なかった|ありませんでした)\\\\s*$", "");
    const TRUTH_ASSURANCE_CLAUSE_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:(?:これ|それ|こちら|上記|以上|上述|先述|すべて|全て|全部|全項目|全件|どちらも|両方(?:とも)?|双方(?:とも)?|いずれも|他|ほか|その他|そのほか|残り|他項目|ここまでの?(?:内容|説明|情報|記載|手順|数値|数字|分量)?|(?:この|その|上の?|前の?|上記の?|以上の?|記載の?|表記の?|本品の?|当商品の?)?\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*(?:\\\\s*の?\\\\s*(?:計|合計|全|以上|上記)?\\\\s*[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|箇所|点))?)(?:\\\\s*(?:とも|ともに|共|共に|すべて|全て|全部))?(?:\\\\s*(?:は|が|も|に(?:は|も)?|について(?:は|も)?|に関して(?:は|も)?))?\\\\s*)?(?:(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|問題|異常|欠落|漏れ|抜け|ずれ|ズレ|相違|矛盾|例外|除外|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|予定|必要))?)(?:(?:は|が|も|では|じゃ)?\\\\s*(?:ありません|ないです|ございません|ない|なかった|ありませんでした|なし(?:です)?|無し(?:です)?|不要(?:です)?)))|(?:(?:嘘|ウソ|嘘偽り|虚偽|デマ|デタラメ|架空|創作|フィクション|作り話|ダミー|不正解|誤答|ハズレ|はずれ|別物|別商品|別の商品|他商品|他の商品|他社品|他社製品|別製品|別料理|他料理|無関係|対象外|該当外)(?:(?:は|が|も|では|じゃ)\\\\s*(?:ありません|ないです|ございません|ない|なかった|ありませんでした|なし(?:です)?|無し(?:です)?)|\\\\s*(?:なし|無し)(?:です|でした|だ)?))|(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし|思い違いし|混同し|ずれ|ズレ)て(?:は|も)?\\\\s*(?:いません|いない|おりません|いなかった|いませんでした)|(?:合っ?て|一致して)\\\\s*(?:います|いる|いました|いた|おります)|(?:正し(?:い|く)|正確(?:な|で)?|正解|当たり|事実|本当|真実|確か|正式(?:な)?|間違いな(?:い|く))\\\\s*(?:情報|内容|数値|数字|値|分量|価格|容量|手順|記載|表記|説明|商品|もの|こと)(?:です|でした|になります|でございます|だ|である|であり|であって)|(?:正し(?:い|く|かった)|正確(?:な|で)?|正解|当たり|事実|本当|真実|確か|間違いな(?:い|く)|問題な(?:い|く)|異常な(?:い|く)|相違な(?:い|く)|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\\\\s*(?:済み|済|完了)|そのまま|(?:記載|表記|原文|事実)(?:の)?(?:どおり|通り)|OK|○|◯)(?:です|でした|になります|でございます|だ|である|であり|であって)?))\\\\s*$", "");
    const RETRACTION_OR_TRUTH_CTX_CUE_RE = new RegExp("(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|間違|誤(?:り|っ|記|植|字|解|認|答|記載|表記|入力|記入|登録|掲載|表示|計算|換算)|ミス|取り違|取違|勘違|思い違|混同|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|ハズレ|はずれ|不正|NG|×|✕|✖|バツ|別物|別商品|他商品|商品違い|製品違い|品違い|対象外|該当外|無関係|無効|ボツ|却下|例外|除外|正し(?:い|く|かった)|正確|正解|当たり|事実|本当|真実|異常なし|問題なし|相違なし|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\\\\s*(?:済み|済|完了))", "");
    const PRICE_TARGET_REF_NOTE_RE = new RegExp("((?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[（(【［\\\\[「『〈《]\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧価格|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?\\\\s*[）)】］\\\\]」』〉》]|(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧価格|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?\\\\s*(?:[（(【［\\\\[]\\\\s*((?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[）)】］\\\\]]|\\\\s*の\\\\s*((?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)))", "g");
    const CAP_TARGET_REF_NOTE_RE = new RegExp("((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))\\\\s*[（(【［\\\\[「『〈《]\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧容量|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?\\\\s*[）)】］\\\\]」』〉》]|(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧容量|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?\\\\s*(?:[（(【［\\\\[]\\\\s*((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))\\\\s*[）)】］\\\\]]|\\\\s*の\\\\s*((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数)))", "g");
    const NUM_TARGET_REF_NOTE_RE = new RegExp("((?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量)))\\\\s*[（(【［\\\\[「『〈《]\\\\s*(?:(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧価格|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?|(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧容量|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?|(?:(?:誤|旧|新|現|現在|変更前|変更後|訂正前|訂正後|記載|表記|元|正)(?:の)?(?:数値|数字|値|表記|記載)?\\\\s*[:：=＝]?\\\\s*)?[0-9０-９][0-9０-９,，./／\\\\s→⇒\\\\-〜~]*(?:です|でした|だった|になります|だ)?\\\\s*[。．.]?)\\\\s*[）)】］\\\\]」』〉》]", "g");
    const ANY_TARGET_ERR_TAG_NOTE_RE = new RegExp("((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)\\\\s*[（(【［\\\\[]\\\\s*(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|計算|換算|測定|計測|転記|変換|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|コピペミス|貼り付けミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|不正解|誤答|ハズレ|はずれ|不正|NG|×|✕|✖|バツ|誤|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|確認)(?:対象|箇所|項目|必要|あり|有(?:り)?)?|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\\\\s*(?:済み|済|完了)|未定|未確認|不明|旧表記|旧価格|旧容量|旧仕様|変更前|改定前)(?:です|でした|だった|になります|だ)?\\\\s*[。．.]?\\\\s*[）)】］\\\\]]", "g");
    const ALL_CLAIMS_MISMATCH_TAG_NOTE_RE = new RegExp("((?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))\\\\s*[（(【［\\\\[]\\\\s*(?:(?:商品|製品|品|品物|銘柄|型番|品番|モデル|種類|カテゴリ|ブランド|メーカー|料理|メニュー)違い|別商品|別の商品|他商品|他の商品|他社品|他社製品|別製品|別物|全くの別物|まったくの別物|別料理|他料理|無関係|対象外|該当外)(?:です|でした|だった|になります|だ)?\\\\s*[。．.]?\\\\s*[）)】］\\\\]]", "g");
    const INLINE_NAMED_PRICE_TARGET_SUB_RE = new RegExp("(?<![一-龠ァ-ヶーA-Za-z0-9])((?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価))(?:[\\\\s　:：=＝]+|[\\\\s　]*[―—–ー\\\\-][\\\\s　]*)(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧価格|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?(?=$|[、，,・／/\\\\s（(【［\\\\[]|と|や|および|及び|ならびに|並びに|かつ|または|もしくは)", "g");
    const INLINE_NAMED_CAP_OR_VOL_TARGET_SUB_RE = new RegExp("(?<![一-龠ァ-ヶーA-Za-z0-9])((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数)|(?:分量|(?<![一-龠])量))(?:[\\\\s　:：=＝]+|[\\\\s　]*[―—–ー\\\\-][\\\\s　]*)(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧容量|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?(?=$|[、，,・／/\\\\s（(【［\\\\[]|と|や|および|及び|ならびに|並びに|かつ|または|もしくは)", "g");
    const INLINE_BARE_PRICE_TARGET_RE = new RegExp("^(?:((?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価))(?:[\\\\s　:：=＝]+|[\\\\s　]*[―—–ー\\\\-][\\\\s　]*))?(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価|表記|記載|入力|値)?|(?:販売価格|通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|税別価格|定価|参考価格|価格|お値段|値段|金額|料金|売価|単価))\\\\s*[:：=＝はが]?\\\\s*)?(?:(?:税込|税込み|税抜|税抜き|税別|内税|外税|約|およそ)\\\\s*)*(?:[¥￥]\\\\s*[0-9０-９][0-9０-９,，.]*(?:\\\\s*(?:万円|千円|円))?|[0-9０-９][0-9０-９,，.\\\\s]*(?:万円|千円|円))(?:\\\\s*(?:[・／/、，,\\\\+＋※]\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|税|送料(?:無料|込み|込|別))|\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:税込|税込み|税抜|税抜き|税別|内税|外税|(?:\\\\+|＋)?税|送料(?:無料|込み|込|別)|旧価格|旧表記|変更前|改定前|誤表記|誤記載|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧価格|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?$", "");
    const INLINE_BARE_CAP_OR_VOL_TARGET_RE = new RegExp("^(?:((?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数)|(?:分量|(?<![一-龠])量))(?:[\\\\s　:：=＝]+|[\\\\s　]*[―—–ー\\\\-][\\\\s　]*))?(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*(?:\\\\s*(?:->|→|⇒|〜|~|～|から|を|／|/|[、，,；;])\\\\s*(?:(?:(?:誤|旧|新|現|現在|現行|変更前|変更後|訂正前|訂正後|修正前|修正後|改定前|改定後|記載|表記|表示|入力|登録|元|本来|正|当初|従来)(?:の)?(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量|量|表記|記載|入力|値)?|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|枚数|個数|粒数|包数|分量))\\\\s*[:：=＝はが]?\\\\s*)?(?:約\\\\s*|およそ\\\\s*)?(?:大さじ|小さじ)?\\\\s*[0-9０-９][0-9０-９,，./／⁄∕\\\\sと]*(?:mAh|mah|MAH|Wh|W|ml|mL|ML|ｍｌ|ｍＬ|L|Ｌ|ℓ|リットル|cc|ｃｃ|kg|ｋｇ|g|ｇ|mg|ｍｇ|cm|ｃｍ|センチ|mm|ｍｍ|メートル|m|ｍ|枚(?:入り|入)?|個(?:入り|入)?|粒(?:入り|入)?|包(?:入り|入)?|本(?:入り|入)?|袋(?:入り|入)?|箱(?:入り|入)?|カップ(?:半)?|杯(?:半)?)(?![A-Za-z])(?:\\\\s*[（(【［\\\\[]\\\\s*(?:※\\\\s*)?(?:旧容量|旧表記|旧仕様|変更前|改定前|誤表記|誤記載|容器込み|外箱込み|箱込み|包装込み|風袋込み|(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|照合)\\\\s*(?:済み|済))\\\\s*[）)】］\\\\]])*)?(?:\\\\s*[。．.]?\\\\s*(?:の?(?:箇所|部分|表記|記載|表示|入力|方|ほう))?(?:(?:は|が|を|も)\\\\s*(?:誤り|間違い|ミス|誤記|誤表記|誤記載|不正解|NG|訂正|修正|撤回|削除|無効|旧容量|旧表記|変更前))?(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?)?$", "");
    const LIST_ITEM_BULLET_PREFIX_RE = new RegExp("^\\\\s*(?:[・•‣⁃∙●○◯◎■□◆◇▲△▼▽▶▷▸▹★☆※＊\\\\-－ー―—–\\\\*＋\\\\+]+\\\\s*|[①-⑳⑴-⒇⒈-⒛❶-❿➀-➉]\\\\s*|[（(\\\\[［]\\\\s*(?:[0-9０-９]{1,2}|[一二三四五六七八九十]|[A-Za-zＡ-Ｚａ-ｚ]|[ア-ン])\\\\s*[）)\\\\]］]\\\\s*|(?:[0-9０-９]{1,2}|[一二三四五六七八九十])(?:\\\\s*[.．)）:：、]\\\\s*|\\\\s+))", "");
    const STANDALONE_TARGET_OR_NONE_LINE_RE = new RegExp("^(?:なし|無し|特になし|該当なし|ありません|ございません|すべて|全て|全部|全項目|全件|(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:\\\\s*の?\\\\s*(?:計|合計|全|以上|上記)?\\\\s*[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|箇所|点))?(?:のみ|だけ|ばかり)?(?:\\\\s*[（(【［\\\\[][^）)】］\\\\]]{1,48}[）)】］\\\\]])*(?:です|でした|だった|になります|だ)?$", "");
    const STANDALONE_LIST_SUMMARY_COUNT_LINE_RE = new RegExp("^(?:以上|上記|計|合計|全部で)(?:の)?\\\\s*[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|箇所|点)(?:のみ|だけ|すべて|全て)?(?:です|でした|になります|となります|だ)?$", "");
    const PAREN_NO_EXCEPTION_RE = new RegExp("^(?:(?:ただし|但し|なお|また|※|＊)[、，,\\\\s]*)?(?:[【［\\\\[（(「『〈《]?\\\\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?\\\\s*[】］\\\\]）)」』〉》]?\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)?\\\\s*(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?)|(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:は|も|が)\\\\s*(?:ありません|ないです|ございません|ない|なし|無し))(?:です|でした|だった|になります|だ)?\\\\s*[。．.]?\\\\s*$", "");
    const PAREN_VERIFIED_DONE_TAG_RE = new RegExp("^(?:(?:ただし|但し|なお|また|※|＊)[、，,\\\\s]*)?(?:(?:すべて|全て|全部|全項目|全件|上記|以上|いずれも|両方|双方)\\\\s*(?:とも\\\\s*)?)?(?<!未)(?<!要)(?<!再)(?:確認|チェック|検証|検品|精査|照合|点検|監査|承認)\\\\s*(?:済み|済|完了)(?:です|でした|だった|になります|でございます|だ|である)?\\\\s*[。．.]?\\\\s*$", "");
    const PAREN_UNVERIFIED_TAG_RE = new RegExp("^(?:(?:ただし|但し|なお|また|※|＊)[、，,\\\\s]*)?(?:未確認|未検証|未確定|未定|不明|不詳|真偽不明|正誤不明|根拠不明|確認中|調査中|精査中|検討中|要確認|要検証|要訂正|要修正|保留)(?:です|でした|だった|になります|だ|である)?\\\\s*[。．.]?\\\\s*$", "");
    const EXPLICIT_EXCEPTION_KV_HEAD_RE = new RegExp("^(?:(?:ただし|但し|なお|また|※|＊)[、，,\\\\s]*)?[【［\\\\[（(「『〈《]?\\\\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\\\\s*(?:あり|有(?:り)?))?\\\\s*[】］\\\\]）)」』〉》]?\\\\s*(?:[:：=＝]|->|→|⇒)\\\\s*(.+)$", "");
    const PSEUDO_CLEFT_TRUTH_ONLY_HEAD_END_RE = new RegExp("(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が)\\\\s*$", "");
    const ACTIVE_LIST_TRUTH_HEAD_PREFIX_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*(?:((?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\\\\s*(?:なし|無し|不要)|正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?))\\\\s*[:：=＝]|(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\\\\s*)?(?:正解|当たり)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)|(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が))", "");
    const ACTIVE_LIST_EXCEPTION_HEAD_PREFIX_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*(?:(?:(?:この|その|上の?|前の?|上記の?|今回の?|ここでの?)\\\\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\\\\s*(?:あり|有(?:り)?))?(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))\\\\s*[:：=＝]|(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\\\\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も))", "");
    const LIST_NEXT_TRUTH_OR_EXC_HDR_RE = new RegExp("^(?:[【［\\\\[]?\\\\s*(?:(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\\\\s*(?:なし|無し|不要)|正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?)|(?:(?:この|その|上の?|前の?|上記の?|今回の?|ここでの?)\\\\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\\\\s*(?:あり|有(?:り)?))?(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない)))\\\\s*[】］\\\\]]?\\\\s*[:：=＝])", "");
    const LIST_NEXT_MISTAKE_HDR_RE = new RegExp("^(?:[【［\\\\[]?\\\\s*(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|不正|NG|×|✕|✖|バツ|誤|対象外|該当外|別物|無関係|無効|ボツ|却下|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|先|元|欄|枠))?(?:\\\\s*(?:あり|有(?:り)?|必要))?|(?:問題|異常|相違|矛盾)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\\\s*(?:あり|有(?:り)?)))(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))\\\\s*[】］\\\\]]?\\\\s*[:：=＝])", "");
    const PAREN_EXCLUSION_TARGET_RE = new RegExp("^(?:(?:ただし|但し|なお|また|※|＊)[、，,\\\\s]*)?(?:((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:のみ|だけ|ばかり)?\\\\s*(?:(?:を|は|も)\\\\s*(?:除(?:く|きます|いて(?:は|も|です)?|き(?:ます|は|も)?|けば|くと|外(?:し(?:ます|て)?|です)?)|抜か(?:す|して)|外(?:す|して))|以外(?:は|も|すべて|全て|全部|です)?|(?:抜き|ぬき)(?:で|です)?|(?:は|が|も)\\\\s*(?:別|例外|除外|対象外)(?:と(?:なり|し)ます|になります|です|でした|だった|だ)?|\\\\s*(?:別|例外|除外)(?:です|でした|だ)?)|(?:[【［\\\\[（(「『〈《]\\\\s*)?(?:除く|除外|例外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\\\\s*(?:あり|有(?:り)?))?(?:\\\\s*[】］\\\\]）)」』〉》]\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)?|\\\\s*(?:[:：=＝・／/―—–ー\\\\-]|->|→|⇒)|[\\\\s　]+)\\\\s*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:のみ|だけ|ばかり)?(?:です|でした|だった|になります|だ)?|(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容)|となるの|になるの|なの)?\\\\s*(?:は|が|も)\\\\s*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:のみ|だけ|ばかり)?(?:です|でした|だった|になります|だ)?|(?:ただし|但し)[、，,\\\\s]*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:のみ|だけ|ばかり)(?:です|でした|だった|だ)?)\\\\s*$", "");
    const PAREN_ADDITIVE_TARGET_RE = new RegExp("^(?:(?:ただし|但し|なお|また|※|＊)[、，,\\\\s]*)?(?:(?:(?:あわせ|合わせ|併せ)て|加えて|さらに|更に|ほか(?:に|には)?|他(?:に|には)?|あと)[、，,\\\\s]*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:も(?:同様|同じ|対象|該当|です|でした|あり)?|を?含(?:む|みます|めて|み)|込み)?|(?:[＋\\\\+]|および|及び|ならびに|並びに|と|や|・)\\\\s*((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:も(?:同様|同じ|対象|該当|です|でした)?|を?含(?:む|みます|めて|み)|込み)?|((?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)\\\\s*(?:も(?:\\\\s*(?:同様|同じ|対象|該当)(?:です|でした|になります)?|\\\\s*(?:です|でした))?|(?:を|も)\\\\s*含(?:む|みます|めて(?:です)?|み)|込み(?:です)?))\\\\s*$", "");
    const ACTIVE_RETRACTION_TARGET_LIST_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)[、，,\\\\s]*)?[※＊■◆●▲▼▶▸\\\\s]*(?:(?:(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|変換ミス|貼り付けミス|コピペミス|取り違え|取違え|勘違い|思い違い|不備|不具合|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|不正解|誤答|ハズレ|はずれ|欠落|漏れ|抜け|不正|NG|×|✕|✖|バツ|誤|対象外|該当外|別物|無関係|無効|ボツ|却下|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し|変更|改定|改訂)(?:す(?:べき|る)|したい|した|された|が必要な|対象の?)?)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|先|元|欄|枠))?(?:\\\\s*(?:あり|有(?:り)?|必要))?|(?:問題|異常|相違|矛盾)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\\\s*(?:あり|有(?:り)?)))(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない))|(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?|今回の?|ここでの?)\\\\s*)?(?:(?:(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|差し替え|差替|書き換え|書換|見直し|変更)|間違い|誤り|ミス|誤記|誤植|問題|不備|不具合|異常|相違|矛盾|取り違え|勘違い)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容|必要|予定))?\\\\s*(?:なし|無し|不要)|正解|当たり|正|OK|○|◯|(?:正しい|正確な|合っ?ている|一致している|間違い(?:が|の)?ない|誤り(?:が|の)?ない)(?:の?(?:箇所|部分|ところ|点|対象|項目|情報|内容))?)|(?:(?:この|その|上の?|前の?|上記の?|今回の?|ここでの?)\\\\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:\\\\s*(?:あり|有(?:り)?))?(?!\\\\s*(?:なし|無し|不要|は?ありません|が?ありません|は?ない|が?ない)))\\\\s*[:：=＝]\\\\s*|[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*|(?:(?:この|その|上の?|前の?|上記の?|先ほどの?|さっきの?)\\\\s*)?(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|取違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|不正解|誤答|ハズレ|はずれ|正解|当たり|例外|除外|欠落|漏れ|抜け|(?:要)?(?:訂正|修正|撤回|取り消し|取消|削除|破棄|差し替え|差替|書き換え|書換|見直し))(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)\\\\s*)(?:なし|無し|特になし|該当なし|すべて|全て|全部|(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?(?:\\\\s*(?:と|や|および|及び|ならびに|並びに|かつ|または|もしくは|ほか|他|・|／|/|、|，|,)\\\\s*(?:(?:この|その|あの|上の?|前の?|上記の?|先ほどの?|さっきの?|本品の?|当商品の?)\\\\s*)?(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|(?:対象商品|該当商品|商品名|製品名|品名|本品|当品|当商品|他商品|別商品|他社品|他社製品|旧商品|従来品|商品(?!価格)|製品|品物|アイテム|案件|対象|銘柄|型番|品番|モデル|ブランド|メーカー|ページ|入力欄|投稿欄|記載欄|投稿先|入力先|書き込み先|貼り付け先|貼付先|記載先|送信先|書く場所|貼る場所|載せる場所|記載内容|記述内容|入力内容|登録内容|説明内容|表示内容|情報|内容(?!量|重量)|説明文|説明|記述|記載|表記|表示|掲載|発言|発話|主張|回答|書き込み|投稿|文章|文面|テキスト|原稿|下書き|メモ|部分|箇所|口コミ|レビュー|感想|体験談|評価|コメント|使用感|効果|実績|データ|仕様|スペック|詳細|特徴|性能|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ|これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|上述|前述|以下|下記|先ほど|さきほど|さっき|直前|ここまで|これまで|すべて|全て|全部|全項目|全件|両方|双方|どちらも|いずれも|どちらか|片方|一方|一部(?!地域|店舗|離島)|[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目|点|文|行|箇所|番)目?|(?<![一-龠])(?:文|話|欄|枠|件|品)(?![一-龠])))(?:の方|のほう|のこと|の部分|の箇所|の点)?)*)(?:\\\\s*[（(【［\\\\[][^）)】］\\\\]]{1,48}[）)】］\\\\]])*$", "");
    const LEAD_DISCOURSE_OR_SYM_ONLY_RE = new RegExp("^(?:(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)|[※＊・■◆●▲▼▶▸\\s])+$", "");

    function hasRealPriceOrMeasQtyJs(txt) {
      if (!txt) return false;
      const tn = normCapNumericStrJs(String(txt));
      return /[1-9][0-9,]*\\s*円/.test(tn) || MEAS_UNIT_IN_SENT_RE.test(tn) || ALL_CAP_QTY_SCRUB_ONE_RE.test(tn);
    }

    function stripRetractionTargetRefNotesJs(txt, allowBareQty = false) {
      let cur = String(txt || '').trim();
      if (!cur) return cur;
      for (let step = 0; step < 4; step++) {
        const prev = cur;
        cur = cur.replace(PRICE_TARGET_REF_NOTE_RE, (_m, g1, g2, g3) => String(g1 || g2 || g3 || '価格').trim());
        cur = cur.replace(CAP_TARGET_REF_NOTE_RE, (_m, g1, g2, g3) => String(g1 || g2 || g3 || '容量').trim());
        cur = cur.replace(NUM_TARGET_REF_NOTE_RE, (_m, g1) => String(g1 || '数値').trim());
        if (allowBareQty) {
          cur = cur.replace(INLINE_NAMED_PRICE_TARGET_SUB_RE, (_m, g1) => String(g1 || '価格').trim());
          cur = cur.replace(INLINE_NAMED_CAP_OR_VOL_TARGET_SUB_RE, (_m, g1) => String(g1 || '容量').trim());
        }
        cur = cur.replace(ANY_TARGET_ERR_TAG_NOTE_RE, (_m, g1) => String(g1 || '').trim());
        cur = cur.replace(ALL_CLAIMS_MISMATCH_TAG_NOTE_RE, (_m, g1) => String(g1 || '').trim());
        if (cur === prev) break;
      }
      if (allowBareQty) {
        const curCore = cur.replace(/(?:です|でした|だった|になります|だ)\s*[。．.]?$/, '').trim();
        const mpB = curCore.match(INLINE_BARE_PRICE_TARGET_RE);
        if (mpB) return String(mpB[1] || '価格').trim();
        const mcB = curCore.match(INLINE_BARE_CAP_OR_VOL_TARGET_RE);
        if (mcB) return String(mcB[1] || '分量').trim();
      }
      return cur;
    }

    function stripInlineListBulletsInRhsJs(rhs) {
      let s = String(rhs || '').trim().replace(LIST_ITEM_BULLET_PREFIX_RE, '').trim();
      s = s.replace(/(?<=[、，,／/\\s])\\s*(?:[・•‣⁃∙●○◯◎■□◆◇▲△▼▽▶▷▸▹★☆※＊]\\s*|[①-⑳⑴-⒇⒈-⒛❶-❿➀-➉]\\s*|[（(\\[［]\\s*[0-9０-９]{1,2}\\s*[）)\\]］]\\s*|[0-9０-９]{1,2}\\s*(?:[.．](?![0-9０-９])|[)）])\\s*)/g, '');
      s = stripRetractionTargetRefNotesJs(s, true);
      return s.trim();
    }

    function normalizeSingleKvRetractionPieceJs(piece) {
      const pOrig = String(piece || '').replace(/^[※＊■◆●▲▼▶▸\\s]+|\\s+$/g, '');
      if (!pOrig) return '';
      const p = RETRACTION_OR_TRUTH_CTX_CUE_RE.test(pOrig) ? stripRetractionTargetRefNotesJs(pOrig, false) : pOrig;
      if (PAREN_NO_EXCEPTION_RE.test(p)) return '訂正対象はありません';
      const mExcSolo = p.match(PAREN_EXCLUSION_TARGET_RE);
      if (mExcSolo && /例外|除外/.test(p)) {
        const excSoloT = String(mExcSolo[1] || mExcSolo[2] || mExcSolo[3] || mExcSolo[4] || '').trim().replace(/\\s*[、，,・／/]\\s*/g, 'と');
        if (excSoloT && !hasRealPriceOrMeasQtyJs(excSoloT)) {
          return excSoloT + 'を除いて間違いはありません';
        }
      }
      const mExcKv = p.match(EXPLICIT_EXCEPTION_KV_HEAD_RE);
      if (mExcKv) {
        const excRhs = stripInlineListBulletsInRhsJs(mExcKv[1]);
        const excRhsClean = excRhs.replace(/(?:です|でした|だった|になります|だ)\\s*[。．.]?$/, '').trim();
        if (/^(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?)$/.test(excRhsClean)) {
          return '訂正対象はありません';
        }
        if (
          !hasRealPriceOrMeasQtyJs(excRhsClean) &&
          !/(?:^|[、，,・／/\\s]|と|や)(?:なし|無し|特になし|該当なし)(?:$|[、，,・／/\\s]|と|や)/.test(excRhsClean) &&
          STANDALONE_TARGET_OR_NONE_LINE_RE.test(excRhsClean) &&
          !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(excRhsClean)
        ) {
          const excT2 = excRhsClean.replace(/\\s*[、，,・／/]\\s*/g, 'と');
          return excT2 + 'を除いて間違いはありません';
        }
        return 'すべて間違いです';
      }
      const mKvt = p.match(KV_TRUTH_HEAD_PAIR_RE);
      if (mKvt) {
        const lhst = String(mKvt[1] || mKvt[3] || '').trim();
        const rhst = stripInlineListBulletsInRhsJs(mKvt[2] || mKvt[4] || mKvt[5] || mKvt[6] || '');
        const isPositT = KV_TRUTH_POSIT_HEAD_ONLY_RE.test(lhst.replace(/^(?:この|その|上の?|前の?|上記の?|今回の?)\\s*/, ''));
        if (!hasRealPriceOrMeasQtyJs(rhst)) {
          const rhstClean = rhst.replace(/(?:です|でした|だった|になります|だ)\\s*[。．.]?$/, '').trim();
          if (/^(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?)$/.test(rhstClean)) {
            if (isPositT) {
              return 'すべて間違いです';
            }
            return '訂正対象はありません';
          }
          if (ANY_RETRACTION_TARGET_HEAD_RE.test(rhstClean) && !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(rhstClean) && !/(?:ました|ます|ません|ございません|なかった|いません|いない)$/.test(rhstClean)) {
            if (/(?:だけ|のみ|ばかり)/.test(rhstClean) && !/(?:だけ|のみ|ばかり)(?:で(?:は)?|じゃ)なく/.test(rhstClean)) {
              return '正しいのは' + rhstClean + 'です';
            }
            return rhstClean + 'に間違いはありません';
          }
        }
        if (isPositT && (mKvt[2] || mKvt[4])) {
          return 'すべて間違いです';
        }
      }
      const mKv1 = p.match(KV_MISTAKE_PAIR_RE);
      if (mKv1) {
        const lhs = String(mKv1[1] || mKv1[3] || '').trim();
        const rhs = stripInlineListBulletsInRhsJs(mKv1[2] || mKv1[4] || mKv1[5] || mKv1[6] || '');
        const canonLhs = /^(?:誤|不正|NG|×|✕|✖|バツ|対象外|該当外|別物|無関係|無効|ボツ|却下)$|(?:あり|有(?:り)?|必要)$/.test(lhs) ? '訂正対象' : lhs;
        const rhsClean = rhs.replace(/(?:です|でした|だった|になります|だ)\\s*[。．.]?$/, '').trim();
        if (!hasRealPriceOrMeasQtyJs(rhs)) {
          if (/^(?:なし|無し|特になし|該当なし|ありません|ございません|ない(?:です)?|問題なし|異常なし|相違なし|誤りなし|間違いなし|変更なし|修正なし|訂正なし)$/.test(rhsClean)) {
            return canonLhs + 'はありません';
          }
          if (/(?:^|[、，,・／/\\s]|と|や)(?:なし|無し|特になし|該当なし)(?:$|[、，,・／/\\s]|と|や)/.test(rhsClean)) {
            return canonLhs + 'はすべてです';
          }
          if (ANY_RETRACTION_TARGET_HEAD_RE.test(rhsClean) && !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(rhsClean) && !/(?:ました|ます|ません|ございません|なかった|いません|いない)$/.test(rhsClean)) {
            if (rhsClean && !/(?:間違|誤|違|異な|取り違|勘違|撤回|訂正|修正|削除|別物|不正解)/.test(rhsClean)) {
              return canonLhs + 'は' + rhsClean + 'です';
            }
          }
        }
        if ((mKv1[2] || mKv1[4]) && !/^(?:では|じゃ)\\s*(?:ありません|ない|ございません)|(?:ではありません|じゃありません|ではない|じゃない|ありません|ございません|いません|いない|なかった|ませんでした)$/.test(rhsClean)) {
          return canonLhs + 'はすべてです';
        }
      }
      if (hasRealPriceOrMeasQtyJs(p)) return String(piece || '').trim();
      const mPcn = p.match(POSTPOSED_CONTRASTIVE_NEG_TARGET_RE);
      if (mPcn) {
        return mPcn[1].trim() + ' ' + mPcn[3].trim() + 'ではなく' + mPcn[2].trim() + 'です';
      }
      const mKv2 = p.match(KV_TARGET_BAD_PAIR_RE);
      if (mKv2) {
        const lhs2 = String(mKv2[1] || mKv2[3] || '').trim();
        const rhs2 = String(mKv2[2] || mKv2[4] || mKv2[5] || mKv2[6] || '').trim();
        if (!EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(lhs2) && KV_BAD_OR_TRUTH_RHS_RE.test(rhs2)) {
          if (KV_ONLY_TRUTH_RHS_RE.test(rhs2)) {
            if (/(?:だけ|のみ|ばかり)$/.test(lhs2)) return '正しいのは' + lhs2 + 'です';
            return lhs2 + 'に間違いはありません';
          }
          const rhs2Clean = rhs2.replace(/(?:です|でした|だった|だ)$/, '').trim();
          if (/^(?:NG|×|✕|✖|バツ|不正|誤)$|(?:あり|有(?:り)?|必要)$/.test(rhs2Clean)) {
            return '訂正対象は' + lhs2 + 'です';
          }
          return lhs2 + 'は' + rhs2Clean + 'です';
        }
      }
      return p !== pOrig ? p : String(piece || '').trim();
    }

    function applyRetractionModifierToMatrixJs(matrixRaw, modRaw) {
      const mClean = String(matrixRaw || '').trim().replace(/[、，,・／/―—–\\s]+$/, '');
      const pCleanOrig = String(modRaw || '').trim();
      if (!mClean || !pCleanOrig || EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(mClean)) return null;
      if (LEAD_DISCOURSE_OR_SYM_ONLY_RE.test(mClean)) return null;
      let pClean = stripRetractionTargetRefNotesJs(pCleanOrig, false);
      if (EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(pCleanOrig)) {
        if (EXPLICIT_EXCEPTION_KV_HEAD_RE.test(pClean)) {
          const mNormE = normalizeSingleKvRetractionPieceJs(mClean);
          if (isTruthAssuranceClauseCoreJs(mNormE)) return 'すべて間違いです';
        }
        return null;
      }
      if (/^(?:[【［\\[]?\\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\s*(?:あり|有(?:り)?))?\\s*[】］\\]]?\\s*[:：=＝]\\s*)/.test(pClean)) {
        const spIdx = pClean.search(/[:：=＝]/);
        const pHdr = pClean.slice(0, spIdx).trim();
        const pRhs = stripInlineListBulletsInRhsJs(pClean.slice(spIdx + 1).trim());
        pClean = pHdr + '：' + pRhs;
      }
      if (MISTAKE_SUBJ_BARE_HEAD_ONLY_RE.test(mClean) || TRUTH_SUBJ_BARE_HEAD_ONLY_RE.test(mClean)) {
        const hUnb = mClean.replace(/^[※＊■◆●▲▼▶▸\\s]*[【［\\[（(「『〈《]\\s*|\\s*[】］\\]）)」』〉》]$/g, '').trim();
        const candKv = normalizeSingleKvRetractionPieceJs(hUnb + '：' + pClean);
        if (candKv !== (hUnb + '：' + pClean)) return candKv;
      }
      const mNorm = normalizeSingleKvRetractionPieceJs(mClean);
      const mIsTruth = isTruthAssuranceClauseCoreJs(mNorm) || /^(?:なし|無し|特になし|問題なし|異常なし|誤りなし|間違いなし|訂正なし|修正なし|変更なし)(?:です|でした|だ)?$/.test(mNorm);
      let [mSc, , , mFwd] = classifyMistakeClauseTargetScopeJs(mNorm);
      if (mSc === 'none') {
        [mSc, mFwd] = classifyClaimRetractionScopeCoreJs(mNorm);
      }
      if (PAREN_NO_EXCEPTION_RE.test(pClean) || PAREN_VERIFIED_DONE_TAG_RE.test(pClean)) {
        if (mIsTruth || mSc !== 'none') return mNorm;
      }
      if (PAREN_UNVERIFIED_TAG_RE.test(pClean)) {
        if (mIsTruth || mSc !== 'none') return 'すべて未確認です';
      }
      const mExc = pClean.match(PAREN_EXCLUSION_TARGET_RE);
      if (mExc) {
        const excT = String(mExc[1] || mExc[2] || mExc[3] || mExc[4] || '').trim().replace(/\\s*[、，,・／/]\\s*/g, 'と');
        if (excT && !hasRealPriceOrMeasQtyJs(excT)) {
          if (mIsTruth) return excT + 'を除いて間違いはありません';
          if (mSc !== 'none') return mSc === 'all_claims' ? (excT + 'を除いてすべて間違っています') : (mNorm + '、' + excT + 'に間違いはありません');
        }
      }
      if (EXPLICIT_EXCEPTION_KV_HEAD_RE.test(pClean) && (mIsTruth || mSc !== 'none')) {
        return 'すべて間違いです';
      }
      const mAdd = pClean.match(PAREN_ADDITIVE_TARGET_RE);
      if (mAdd) {
        const addT = String(mAdd[1] || mAdd[2] || mAdd[3] || '').trim().replace(/\\s*[、，,・／/]\\s*/g, 'と');
        if (addT && !hasRealPriceOrMeasQtyJs(addT)) {
          if (mSc !== 'none') {
            const fwdPfx = mFwd ? '以下の' : '';
            return mNorm + '、' + fwdPfx + '訂正対象は' + addT + 'です';
          }
          if (mIsTruth) return mNorm + '、' + addT + 'に間違いはありません';
        }
      }
      if (mIsTruth || mSc !== 'none') {
        const pNorm = normalizeKvOrBracketRetractionSegJs(pClean, 1);
        if (!hasRealPriceOrMeasQtyJs(pNorm)) {
          const pClauses = pNorm.split(/[、，,；;]+/).map((c) => c.trim()).filter(Boolean);
          let hasRetOrTruth = false;
          for (const pc of pClauses) {
            let [psc] = classifyMistakeClauseTargetScopeJs(pc);
            if (psc === 'none') [psc] = classifyClaimRetractionScopeCoreJs(pc);
            if (psc !== 'none' || isTruthAssuranceClauseCoreJs(pc)) {
              hasRetOrTruth = true;
              break;
            }
          }
          if (hasRetOrTruth) return mNorm + '、' + pNorm;
        }
      }
      return null;
    }

    function expandParentheticalRetractionModifiersJs(u) {
      let cur = String(u || '').trim();
      if (!cur) return cur;
      if (RETRACTION_OR_TRUTH_CTX_CUE_RE.test(cur)) {
        cur = stripRetractionTargetRefNotesJs(cur, false);
      }
      if (hasRealPriceOrMeasQtyJs(cur)) return cur;
      for (let step = 0; step < 4; step++) {
        let changedPar = false;
        for (const mp of cur.matchAll(/[（(【［\\[]([^）)】］\\]（(【［\\[]{1,56})[）)】］\\]]/g)) {
          if (mp.index === 0) continue;
          const beforeP = cur.slice(0, mp.index).trim();
          const afterP = cur.slice(mp.index + mp[0].length).trim();
          const afterIsCop = /^(?:です|でした|だった|になります|だ)?$/.test(afterP);
          if (afterIsCop) {
            const rew = applyRetractionModifierToMatrixJs(beforeP, mp[1]);
            if (rew) {
              cur = rew;
              changedPar = true;
              break;
            }
          } else if (/^[、，,・／/]/.test(afterP)) {
            const rewMid = applyRetractionModifierToMatrixJs(beforeP, mp[1]);
            if (rewMid) {
              cur = rewMid + afterP;
              changedPar = true;
              break;
            }
          }
        }
        if (!changedPar) break;
      }
      const mPost = cur.match(/^(.+?)[、，,・／/―—–]+\\s*((?:(?:ただし|但し|なお|※|＊)[、，,\\s]*)?[^、，,；;]+)$/);
      if (mPost) {
        const rewPost = applyRetractionModifierToMatrixJs(mPost[1], mPost[2]);
        if (rewPost) return rewPost;
      }
      return cur;
    }

    function normalizeKvOrBracketRetractionSegJs(seg, depth = 0) {
      const s = String(seg || '').trim();
      if (!s) return s;
      let u = s;
      while (
        (u.startsWith('（') && u.endsWith('）') && !u.slice(1, -1).includes('）')) ||
        (u.startsWith('(') && u.endsWith(')') && !u.slice(1, -1).includes(')')) ||
        (u.startsWith('【') && u.endsWith('】') && !u.slice(1, -1).includes('】')) ||
        (u.startsWith('［') && u.endsWith('］') && !u.slice(1, -1).includes('］')) ||
        (u.startsWith('[') && u.endsWith(']') && !u.slice(1, -1).includes(']'))
      ) {
        u = u.slice(1, -1).trim();
      }
      if (depth < 2) {
        const uExp = expandParentheticalRetractionModifiersJs(u);
        if (uExp !== u) u = uExp;
      }
      const whole = normalizeSingleKvRetractionPieceJs(u);
      if (whole !== u) return whole;
      if (/[:：=＝・／/―—–ー\\-→⇒\\s　（(【［\\[「『〈《]/.test(u) && /[、，,；;／/]/.test(u)) {
        const parts = u.split(/([、，,；;／/]+)/);
        let changed = false;
        const rebuilt = [];
        for (let idxPt = 0; idxPt < parts.length; idxPt++) {
          const pt = parts[idxPt];
          if (idxPt % 2 === 1) {
            const ptt = pt.trim();
            rebuilt.push((ptt === '／' || ptt === '/') ? '、' : pt);
          } else {
            const npPt = normalizeSingleKvRetractionPieceJs(pt);
            if (npPt !== pt.trim()) changed = true;
            rebuilt.push(npPt !== pt.trim() ? npPt : pt);
          }
        }
        if (changed) return rebuilt.join('');
      }
      return u !== s ? u : s;
    }

    function isTruthAssuranceClauseCoreJs(normS) {
      let s = String(normS || '').replace(/^[※＊・\\s]+|\\s+$/g, '');
      s = s.replace(/(?:ですが|だけど|だけれど|けれど|けれども|ものの|とはいえ|が|けど|(?<!な)し)\\s*$/, '').trim();
      if (
        !s ||
        /[（(【［\\[「『〈《]/.test(s) ||
        hasRealPriceOrMeasQtyJs(s) ||
        /[0-9０-９]/.test(s.replace(/[1-9１-９]+\\s*(?:つ|個|件|項目|箇所|点)/g, '')) ||
        /だけ|のみ|ばかり|しか|以外|除い|除き|除け|除く|抜き/.test(s) ||
        EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(s) ||
        PARTIAL_NEGATED_MISTAKE_CLAUSE_RE.test(s) ||
        RESTRICTIVE_TRUTH_CLAUSE_RE.test(s) ||
        EXCEPT_X_TRUTH_CLAUSE_RE.test(s)
      ) {
        return false;
      }
      const [mSc] = classifyMistakeClauseTargetScopeJs(s);
      if (mSc !== 'none') return false;
      return TRUTH_ASSURANCE_CLAUSE_RE.test(s);
    }

    function isTruthAssuranceClauseJs(rawCl) {
      return isTruthAssuranceClauseCoreJs(normalizeKvOrBracketRetractionSegJs(String(rawCl || '').trim()));
    }

    function classifyActiveRetractionListKindJs(curForActive, inBulletList) {
      const mTr = curForActive.match(ACTIVE_LIST_TRUTH_HEAD_PREFIX_RE);
      if (mTr) {
        const kvT = String(mTr[1] || '').trim();
        if (kvT) {
          const isPosit = KV_TRUTH_POSIT_HEAD_ONLY_RE.test(kvT.replace(/^(?:この|その|上の?|前の?|上記の?|今回の?)\\s*/, ''));
          return isPosit ? 'truth_posit' : 'truth_neg';
        }
        return 'truth_posit';
      }
      if (ACTIVE_LIST_EXCEPTION_HEAD_PREFIX_RE.test(curForActive)) return 'exception';
      if (!inBulletList && /[:：=＝はがも]\\s*(?:なし|無し|特になし|該当なし)$/.test(curForActive)) return 'truth_none_inline';
      return 'mistake';
    }

    function parseStandaloneRetractionListItemJs(txt, activeHdrKind = '', isFirstAfterBareHdr = false, hdrHasExplicitMarker = false) {
      const s = String(txt || '').trim();
      if (!s) return [false, false, ''];
      if (
        (s.startsWith('【') && s.endsWith('】') && !s.slice(1, -1).includes('】')) ||
        (s.startsWith('＜') && s.endsWith('＞') && !s.slice(1, -1).includes('＞')) ||
        (s.startsWith('《') && s.endsWith('》') && !s.slice(1, -1).includes('》')) ||
        (s.startsWith('≪') && s.endsWith('≫') && !s.slice(1, -1).includes('≫'))
      ) {
        return [false, false, ''];
      }
      if (MISTAKE_SUBJ_BARE_HEAD_ONLY_RE.test(s) || TRUTH_SUBJ_BARE_HEAD_ONLY_RE.test(s) || EXCEPTION_SUBJ_BARE_HEAD_ONLY_RE.test(s)) {
        return [false, false, ''];
      }
      const mBul = s.match(LIST_ITEM_BULLET_PREFIX_RE);
      const hasBul = Boolean(mBul);
      const bodyRaw = hasBul ? s.slice(mBul[0].length).trim() : s;
      if (!bodyRaw) return [false, false, ''];
      if ((activeHdrKind === 'mistake' || activeHdrKind === 'truth_none_inline') && LIST_NEXT_TRUTH_OR_EXC_HDR_RE.test(bodyRaw)) {
        return [false, false, ''];
      }
      if (['truth_posit', 'truth_neg', 'truth_none_inline', 'exception'].includes(activeHdrKind) && LIST_NEXT_MISTAKE_HDR_RE.test(bodyRaw)) {
        return [false, false, ''];
      }
      const allowBare = (hasBul && activeHdrKind !== 'truth_none_inline') || (isFirstAfterBareHdr && hdrHasExplicitMarker);
      const bodyNoParen = bodyRaw.replace(/[（(【［\\[「『〈《][^）)】］\\]」』〉》]*[）)】］\\]」』〉》]/g, '');
      let parsedOk = false;
      let bodyClean = '';
      if (/[:：=＝]|->|→|⇒/.test(bodyNoParen)) {
        if (activeHdrKind !== 'truth_none_inline') {
          const bodyTryQty = stripRetractionTargetRefNotesJs(bodyRaw, true);
          const bodyTryNp = bodyTryQty.replace(/[（(【［\\[「『〈《][^）)】］\\]」』〉》]*[）)】］\\]」』〉》]/g, '');
          if (bodyTryQty !== bodyRaw && !/[:：=＝]|->|→|⇒/.test(bodyTryNp) && !hasRealPriceOrMeasQtyJs(bodyTryQty) && STANDALONE_TARGET_OR_NONE_LINE_RE.test(bodyTryQty)) {
            bodyClean = bodyTryQty.replace(/(?:です|でした|だった|になります|だ)\\s*[。．.]?$/, '').trim();
            parsedOk = true;
          }
        }
      } else {
        const body = stripRetractionTargetRefNotesJs(bodyRaw, allowBare);
        if (body && !hasRealPriceOrMeasQtyJs(body) && STANDALONE_TARGET_OR_NONE_LINE_RE.test(body)) {
          bodyClean = body.replace(/(?:です|でした|だった|になります|だ)\\s*[。．.]?$/, '').trim();
          parsedOk = true;
        }
      }
      if (parsedOk) return [true, hasBul, bodyClean];
      const canFailClose =
        (hasBul && ['mistake', 'exception', 'truth_posit'].includes(activeHdrKind)) ||
        (isFirstAfterBareHdr && hdrHasExplicitMarker && ['mistake', 'exception', 'truth_posit'].includes(activeHdrKind) && !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(bodyRaw));
      if (canFailClose) {
        return [true, hasBul, activeHdrKind === 'truth_posit' ? 'なし' : 'すべて'];
      }
      return [false, false, ''];
    }

    function rejoinIncompleteRetractionSentsJs(sents) {
      const rawCleanSents = (sents || []).map((x) => String(x || '').trim()).filter(Boolean);
      if (rawCleanSents.length <= 1) return rawCleanSents;
      const parenBalanceDelta = (txtB) => {
        const opens = (txtB.match(/[（(【［\\[「『]/g) || []).length;
        const closes = (txtB.match(/[）)】］\\]」』]/g) || []).length;
        return opens - closes;
      };
      const cleanSents = [];
      let idxB = 0;
      while (idxB < rawCleanSents.length) {
        let curB = rawCleanSents[idxB];
        while (idxB + 1 < rawCleanSents.length && parenBalanceDelta(curB) > 0) {
          const nxtB = rawCleanSents[idxB + 1];
          if (parenBalanceDelta(nxtB) < 0 || /^[）)】］\\]」』]/.test(nxtB)) {
            const sepB = /^[）)】］\\]」』]/.test(nxtB) ? '' : '。';
            curB = curB + sepB + nxtB;
            idxB++;
          } else {
            break;
          }
        }
        cleanSents.push(curB);
        idxB++;
      }
      if (cleanSents.length <= 1) return cleanSents;
      const isUnquant = (txt) => !hasRealPriceOrMeasQtyJs(txt);
      const pass1 = [];
      let idx = 0;
      while (idx < cleanSents.length) {
        let curRaw = cleanSents[idx];
        let inBulletList = false;
        while (idx + 1 < cleanSents.length) {
          const nxt = cleanSents[idx + 1];
          const hasTrailComma = /[、，,／/…‥⋯―—–]\\s*$/.test(curRaw);
          const hasTrailKvSep = /(?:[:：=＝]|->|→|⇒)\\s*$/.test(curRaw);
          const curCore = curRaw.replace(/[、，,／/…‥⋯―—–:：；;=＝→⇒\\s]+$/g, '');
          if (!curCore) break;

          const isBareMistakeKv = MISTAKE_SUBJ_BARE_HEAD_ONLY_RE.test(curCore);
          const isBareTruthKv = !isBareMistakeKv && TRUTH_SUBJ_BARE_HEAD_ONLY_RE.test(curCore);
          const isBareExcKv = !(isBareMistakeKv || isBareTruthKv) && EXCEPTION_SUBJ_BARE_HEAD_ONLY_RE.test(curCore);
          const isBareKvHdr = isBareMistakeKv || isBareTruthKv || isBareExcKv;
          const hdrHasExplicitMarker = hasTrailKvSep || /[【［\\[（(「『〈《].+[】］\\]）)」』〉》]\\s*$/.test(curCore);
          if (isBareKvHdr) {
            let bareKind = 'mistake';
            if (isBareExcKv) bareKind = 'exception';
            else if (isBareTruthKv) {
              const hUnbT = curCore.replace(/^[※＊■◆●▲▼▶▸\\s]*[【［\\[（(「『〈《]\\s*|\\s*[】］\\]）)」』〉》]$/g, '').trim();
              bareKind = KV_TRUTH_POSIT_HEAD_ONLY_RE.test(hUnbT.replace(/^(?:この|その|上の?|前の?|上記の?|今回の?)\\s*/, '')) ? 'truth_posit' : 'truth_neg';
            }
            const [isListIt, nxtHasBul, nxtItemClean] = parseStandaloneRetractionListItemJs(nxt, bareKind, true, hdrHasExplicitMarker);
            if (isListIt) {
              const curLhs0 = curCore.replace(/^[※＊■◆●▲▼▶▸\\s]*[【［\\[（(「『〈《]\\s*|\\s*[】］\\]）)」』〉》]$/g, '').trim();
              idx++;
              curRaw = curLhs0 + '：' + nxtItemClean;
              if (nxtHasBul) inBulletList = true;
              continue;
            }
          }
          if (!isBareKvHdr && LIST_ITEM_BULLET_PREFIX_RE.test(nxt)) {
            let topicHdrKind = '';
            if (MISTAKE_SUBJ_HEAD_ONLY_RE.test(curCore)) topicHdrKind = 'mistake';
            else if (PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.test(curCore)) topicHdrKind = PSEUDO_CLEFT_TRUTH_ONLY_HEAD_END_RE.test(curCore) ? 'truth_posit' : 'mistake';
            else if (/^(?:(?:この|その|上の?|前の?|上記の?)\\s*)?(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目|内容))?(?:は|が|も)$/.test(curCore)) topicHdrKind = 'exception';
            if (topicHdrKind) {
              const [isTIt, nxtTBul, nxtTClean] = parseStandaloneRetractionListItemJs(nxt, topicHdrKind, true, true);
              if (isTIt) {
                idx++;
                curRaw = curCore + nxtTClean;
                if (nxtTBul) inBulletList = true;
                continue;
              }
            }
          }

          let curCoreRefStripped = RETRACTION_OR_TRUTH_CTX_CUE_RE.test(curCore) ? stripRetractionTargetRefNotesJs(curCore, false) : curCore;
          if (RETRACTION_OR_TRUTH_CTX_CUE_RE.test(curCoreRefStripped) && hasRealPriceOrMeasQtyJs(curCoreRefStripped)) {
            const curCoreKvNorm = normalizeSingleKvRetractionPieceJs(curCoreRefStripped);
            if (!hasRealPriceOrMeasQtyJs(curCoreKvNorm)) curCoreRefStripped = curCoreKvNorm;
          }
          const nxtPreBul = LIST_ITEM_BULLET_PREFIX_RE.test(nxt);
          const curForActive = nxtPreBul ? curCoreRefStripped.replace(/(?:です|でした|だった|になります|だ)\\s*$/, '').trim() : curCoreRefStripped;
          if (ACTIVE_RETRACTION_TARGET_LIST_RE.test(curForActive) && isUnquant(curForActive)) {
            const actKind = classifyActiveRetractionListKindJs(curForActive, inBulletList);
            const [isActIt, nxtActBul, nxtActClean] = parseStandaloneRetractionListItemJs(nxt, actKind, false, false);
            if (isActIt) {
              idx++;
              curRaw = curForActive + '、' + nxtActClean;
              if (nxtActBul) inBulletList = true;
              continue;
            }
            if (STANDALONE_LIST_SUMMARY_COUNT_LINE_RE.test(nxt)) {
              const cntClean = nxt.trim().replace(/(?:です|でした|になります|となります|だ)$/, '').trim().replace(/^(?:以上|上記)(?:の)?/, '').trim();
              idx++;
              curRaw = cntClean ? (curForActive + 'の' + cntClean) : curForActive;
              continue;
            }
          }
          if (!isUnquant(curCoreRefStripped) || !isUnquant(nxt)) break;
          if (FINITE_PRED_END_VETO_RE.test(curCore)) break;
          const hasTargetNoExp = ANY_RETRACTION_TARGET_HEAD_RE.test(curCore) && !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(curCore);
          const kvJoin =
            hasTrailKvSep && (isBareKvHdr || (hasTargetNoExp && KV_BAD_OR_TRUTH_RHS_RE.test(nxt)));
          const strongJoin =
            kvJoin ||
            PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.test(curCore) ||
            MISTAKE_SUBJ_HEAD_ONLY_RE.test(curCore) ||
            (hasTargetNoExp && CROSS_LINE_STRONG_TARGET_CONN_END_RE.test(curCore)) ||
            (hasTrailComma && ASYNDETIC_OPEN_TARGET_FRAG_RE.test(curCore));
          const weakJoin =
            !strongJoin &&
            hasTargetNoExp &&
            CROSS_LINE_WEAK_TOPIC_PARTICLE_END_RE.test(curCore);
          if (!(strongJoin || weakJoin)) break;
          const sep = kvJoin ? '：' : ((curCore.endsWith('の') && !hasTrailComma) ? '' : '、');
          const curLhs = kvJoin ? curCore.replace(/^[【［\\[（(「『〈《]\\s*|\\s*[】］\\]）)」』〉》]$/g, '') : curCore;
          idx++;
          curRaw = curLhs + sep + nxt;
        }
        pass1.push(curRaw);
        idx++;
      }
      if (pass1.length <= 1) return pass1;
      const out = [];
      let idx2 = 0;
      while (idx2 < pass1.length) {
        let curP = pass1[idx2];
        while (idx2 + 1 < pass1.length) {
          const nxtP = pass1[idx2 + 1];
          let nxtUnw = nxtP;
          if (
            (nxtUnw.startsWith('（') && nxtUnw.endsWith('）') && !nxtUnw.slice(1, -1).includes('）')) ||
            (nxtUnw.startsWith('(') && nxtUnw.endsWith(')') && !nxtUnw.slice(1, -1).includes(')'))
          ) {
            nxtUnw = nxtUnw.slice(1, -1).trim();
          }
          let nxtChk = stripRetractionTargetRefNotesJs(nxtUnw, false);
          if (/^(?:[【［\\[]?\\s*(?:例外|除外)(?:の?(?:箇所|部分|ところ|点|対象|項目))?(?:\\s*(?:あり|有(?:り)?))?\\s*[】］\\]]?\\s*[:：=＝]\\s*)/.test(nxtChk)) {
            const sp2 = nxtChk.search(/[:：=＝]/);
            nxtChk = nxtChk.slice(0, sp2).trim() + '：' + stripInlineListBulletsInRhsJs(nxtChk.slice(sp2 + 1).trim());
          }
          if (PAREN_EXCLUSION_TARGET_RE.test(nxtChk) || PAREN_ADDITIVE_TARGET_RE.test(nxtChk) || PAREN_NO_EXCEPTION_RE.test(nxtChk) || PAREN_VERIFIED_DONE_TAG_RE.test(nxtChk) || EXPLICIT_EXCEPTION_KV_HEAD_RE.test(nxtChk)) {
            let curForMod = RETRACTION_OR_TRUTH_CTX_CUE_RE.test(curP) ? stripRetractionTargetRefNotesJs(curP, false) : curP;
            if (RETRACTION_OR_TRUTH_CTX_CUE_RE.test(curForMod) && hasRealPriceOrMeasQtyJs(curForMod)) {
              const curModKv = normalizeSingleKvRetractionPieceJs(curForMod);
              if (!hasRealPriceOrMeasQtyJs(curModKv)) curForMod = curModKv;
            }
            if (!hasRealPriceOrMeasQtyJs(curForMod)) {
              const rewCross = applyRetractionModifierToMatrixJs(curForMod, nxtChk);
              if (rewCross) {
                idx2++;
                curP = rewCross;
                continue;
              }
            }
          }
          break;
        }
        out.push(curP);
        idx2++;
      }
      return out;
    }

    function splitInlineAdversativeClausesJs(seg) {
      const out = [];
      let cur = String(seg || '').trim();
      for (let k = 0; k < 4; k++) {
        const m = cur.match(INLINE_ADV_CLAUSE_SPLIT_STEP_RE);
        if (!m) break;
        const lhs = String(m[1] || m[3] || m[5] || m[7] || m[9] || '').trim();
        const rhs = String(m[2] || m[4] || m[6] || m[8] || m[10] || '').trim();
        if (!lhs || !rhs) break;
        out.push(lhs);
        cur = rhs;
      }
      if (cur) out.push(cur);
      return out;
    }

    function segmentSharedPredicateClausesJs(textSeg) {
      const outClauses = [];
      const normSeg = normalizeKvOrBracketRetractionSegJs(String(textSeg || '').trim());
      const rawHardParts = normSeg.split(HARD_CLAUSE_PUNCT_SPLIT_RE).map((p) => normalizeKvOrBracketRetractionSegJs(p.trim())).filter(Boolean);
      const hardParts = [];
      let idxHp = 0;
      while (idxHp < rawHardParts.length) {
        let curHp = rawHardParts[idxHp];
        while (
          idxHp + 1 < rawHardParts.length &&
          !/[1-9][0-9,]*\\s*円/.test(curHp) &&
          !MEAS_UNIT_IN_SENT_RE.test(curHp) &&
          !ALL_CAP_QTY_SCRUB_ONE_RE.test(curHp) &&
          !/[1-9][0-9,]*\\s*円/.test(rawHardParts[idxHp + 1]) &&
          !MEAS_UNIT_IN_SENT_RE.test(rawHardParts[idxHp + 1]) &&
          !ALL_CAP_QTY_SCRUB_ONE_RE.test(rawHardParts[idxHp + 1]) &&
          (SHARED_PRED_DANGLING_CONNECTOR_RE.test(curHp) || PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.test(curHp))
        ) {
          idxHp++;
          curHp = curHp + '、' + rawHardParts[idxHp];
        }
        hardParts.push(curHp);
        idxHp++;
      }
      for (const hp of hardParts) {
        for (const advPart of splitInlineAdversativeClausesJs(hp)) {
          const ap = advPart.trim();
          if (!ap) continue;
          const softParts = ap.split(SOFT_COMMA_SLASH_SPLIT_RE).map((p) => p.trim()).filter(Boolean);
          let idxSp = 0;
          while (idxSp < softParts.length) {
            let curSp = softParts[idxSp];
            while (
              idxSp + 1 < softParts.length &&
              (SHARED_PRED_DANGLING_CONNECTOR_RE.test(curSp) || (ASYNDETIC_OPEN_TARGET_FRAG_RE.test(curSp) && !((PSEUDO_CLEFT_MISTAKE_EXTRACT_RE.test(curSp) || COPULAR_MISTAKE_SUBJECT_IDENT_RE.test(curSp)) && ASYNDETIC_NEW_CLAUSE_SUBJ_RE.test(softParts[idxSp + 1]))) || PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.test(curSp))
            ) {
              idxSp++;
              curSp = curSp + '、' + softParts[idxSp];
            }
            for (const subAdv of splitInlineAdversativeClausesJs(curSp)) {
              if (subAdv.trim()) outClauses.push(subAdv.trim());
            }
            idxSp++;
          }
        }
      }
      return outClauses;
    }

    function checkTargetSectionSpecInvalidatedJs(targetSents, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset) {
      targetSents = rejoinIncompleteRetractionSentsJs(targetSents);
      let priceInvalidated = false;
      let capInvalidated = false;
      let lastKinds = new Set();
      const seenKinds = new Set();

      const unwrapSeg = (x) => {
        let u = String(x || '').replace(/^[※＊・\\s]+|\\s+$/g, '');
        while (
          (u.startsWith('（') && u.endsWith('）') && !u.slice(1, -1).includes('）')) ||
          (u.startsWith('(') && u.endsWith(')') && !u.slice(1, -1).includes(')')) ||
          (u.startsWith('「') && u.endsWith('」') && !u.slice(1, -1).includes('」')) ||
          (u.startsWith('『') && u.endsWith('』') && !u.slice(1, -1).includes('』'))
        ) {
          u = u.slice(1, -1).replace(/^[※＊・\\s]+|\\s+$/g, '');
        }
        return u;
      };

      const evalUnquantQualSeg = (seg, forcedKinds = null, allowNeutral = true) => {
        const sQ = normalizeKvOrBracketRetractionSegJs(unwrapSeg(seg));
        if (!sQ || isTruthAssuranceClauseJs(sQ)) return;
        const hasPN = SPEC_PRICE_NOUN_RE.test(sQ);
        const hasCN = SPEC_CAP_NOUN_RE.test(sQ);
        if (forcedKinds === null || forcedKinds.has('price')) {
          if (PRICE_ELIG_OR_UNIT_QUAL_RE.test(sQ)) {
            priceInvalidated = true;
          } else if (PRICE_NON_RETAIL_STRUCT_RE.test(sQ) && !NEGATIVE_FEE_EXEMPT_RE.test(sQ)) {
            priceInvalidated = true;
          } else if (/^(?:ただし|なお|また|※|＊)?/.test(sQ) && /^(?:ただし|なお|また|※|＊)?[、，\\s]*(?:これ|それ|こちら|そちら|上記|以上|これら|先ほど)(?:の?(?:数値|金額|価格|記載|もの))?は[^。！？!?\\n]{0,16}(?:送料(?!無料|込み|別)|配送料(?!別)|配送費|配達料|返送費|手数料(?!無料|別))/.test(sQ)) {
            priceInvalidated = true;
          } else if ((hasPN || (allowNeutral && forcedKinds !== null && forcedKinds.has('price') && !hasCN)) && (
            PRICE_NOUN_DISQUAL_RE.test(sQ) ||
            (!targetIsMultiset && MULTI_BUNDLE_WORD_RE.test(sQ)) ||
            (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(sQ)) ||
            (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(sQ)) ||
            (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(sQ))
          )) {
            priceInvalidated = true;
          }
        }
        if (forcedKinds === null || forcedKinds.has('cap')) {
          if (CAP_PACK_OR_MAX_QUAL_RE.test(sQ)) {
            capInvalidated = true;
          } else if ((hasCN || (allowNeutral && forcedKinds !== null && forcedKinds.has('cap') && !hasPN)) && (
            CAP_NOUN_DISQUAL_RE.test(sQ) ||
            (!targetIsMultiset && (MULTI_BUNDLE_WORD_RE.test(sQ) || /合計|総量|総重量|総容量/.test(sQ))) ||
            (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(sQ)) ||
            (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(sQ)) ||
            (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(sQ))
          )) {
            capInvalidated = true;
          }
        }
        if (NEUTRAL_MUTATION_RE.test(sQ) && !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(sQ)) {
          if (hasPN && !hasCN) {
            if (forcedKinds === null || forcedKinds.has('price')) priceInvalidated = true;
          } else if (hasCN && !hasPN) {
            if (forcedKinds === null || forcedKinds.has('cap')) capInvalidated = true;
          } else if (hasPN && hasCN) {
            if (forcedKinds === null || forcedKinds.has('price')) priceInvalidated = true;
            if (forcedKinds === null || forcedKinds.has('cap')) capInvalidated = true;
          }
        }
        if (allowNeutral) {
          const [mScQ, mIpQ, mIcQ, mFwdQ] = classifyMistakeClauseTargetScopeJs(sQ);
          if (mScQ !== 'none') {
            let effTQ;
            if (forcedKinds !== null) {
              effTQ = forcedKinds;
            } else if (mIpQ && mIcQ && (mScQ === 'all_claims' || mScQ === 'numeric_only')) {
              effTQ = mFwdQ ? new Set(['price', 'cap']) : (seenKinds.size ? new Set(seenKinds) : new Set(['price', 'cap']));
            } else {
              effTQ = new Set();
              if (mIpQ) effTQ.add('price');
              if (mIcQ) effTQ.add('cap');
            }
            if (effTQ.has('price') && mIpQ) priceInvalidated = true;
            if (effTQ.has('cap') && mIcQ) capInvalidated = true;
          }
        }
        if (allowNeutral && !hasPN && !hasCN) {
          const isNeutDeicticBad = NEUTRAL_DEICTIC_DISQUAL_RE.test(sQ) && !NEGATED_SPEC_ERROR_ASSURANCE_RE.test(sQ) && !isBenignDemonstrativeSelfReviewJs(sQ);
          const isNeutBad = (NEUTRAL_MUTATION_RE.test(sQ) && !EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(sQ)) ||
            isNeutDeicticBad ||
            (!targetIsMultiset && (
              /(?:[2-9二三四五六七八九十百千]+\\s*(?:本|個|点|袋|箱|枚|缶|瓶|ボトル|パック|つ|セット|ケース|カートン|ダース)|(?:[1一]\\s*)?(?:箱|ケース|カートン|ダース|パレット|ロット|ボール)|(?<![ァ-ヶー])ペア|複数|(?<![ァ-ヶー])セット(?:全体)?|全部)(?:セット|分|単位|売り|まるごと|丸ごと|入り|入)?\\s*(?:の|での|を)?\\s*(?:合計|総計|合算|トータル|総量|総容量|総重量|分|単位|(?:合わせた|足した|合算した|まとめた)(?:量|容量|重さ|重量|長さ|金額|価格|値段|数値|分|もの)?)?(?:です|になります|となります|でございます|でした|だった|だ|である)?$/.test(sQ) ||
              /(?:と|や|＋|\\+)[^。！？!?\\n]{1,18}の\\s*(?:合計|総計|総量|総容量|総重量|合算)(?:です|になります|となります|でした|だった)?$/.test(sQ)
            )) ||
            (!targetIsRefill && /^(?:ただし|なお|また|ちなみに|※|＊)?[、，\\s]*(?:これ|それ|こちら|そちら|上記|以上|これら|(?:この|その|上の?|前の?)(?:数値|数字|値|データ|情報|仕様|記載|表記|もの))(?:の?(?:数値|仕様|記載|もの))?\\s*(?:は|が|も)[^。！？!?\\n]{0,18}(?:詰め替え|詰替|レフィル|リフィル)/.test(sQ)) ||
            (!targetIsTrial && /^(?:ただし|なお|また|ちなみに|※|＊)?[、，\\s]*(?:これ|それ|こちら|そちら|上記|以上|これら|(?:この|その|上の?|前の?)(?:数値|数字|値|データ|情報|仕様|記載|表記|もの))(?:の?(?:数値|仕様|記載|もの))?\\s*(?:は|が|も)[^。！？!?\\n]{0,18}(?:お試し|トライアル|ミニサイズ|サンプル|試供品)/.test(sQ));
          if (isNeutBad) {
            let targets;
            if (forcedKinds !== null) targets = forcedKinds;
            else if (isNeutDeicticBad || /上記|以上|これら|それら|両方|双方|すべて|全て|全部|全項目|全件|いずれも|どちらも|どちらか|片方|一方|一部|[1-9１-９一二三四五六七八九十百]+\\s*(?:つ|個|件|項目|点|文|行|箇所|番)|表記|表示|記載|掲載|記述|情報|内容|説明|(?:この|その|あの|上の?|前の?|直前の?|先ほどの?|さっきの?)?(?:数字|数値|値|データ)/.test(sQ)) {
              if (/^(?:ただし|なお|また|※|＊)?[、，\\s]*(?:以下|下記|次|これより下|ここから先)/.test(sQ)) targets = new Set(['price', 'cap']);
              else targets = seenKinds.size ? new Set(seenKinds) : new Set(['price', 'cap']);
            }
            else targets = lastKinds.size ? lastKinds : new Set(['price', 'cap']);
            if (targets.has('price')) priceInvalidated = true;
            if (targets.has('cap')) capInvalidated = true;
          }
        }
      };

      for (const rawSt of (targetSents || [])) {
        const stFull = normCapNumericStrJs(rawSt).trim();
        const st = normalizeKvOrBracketRetractionSegJs(unwrapSeg(stFull));
        if (!st || isPureTruthAssuranceSentenceJs(st)) continue;
        if (PRICE_MUTATION_OR_TAX_ANY_RE.test(st)) priceInvalidated = true;
        for (const mYm of st.matchAll(/[0-9][0-9,，.]*\\s*円/g)) {
          const ymS = mYm[0];
          if ((ymS.includes(',') || ymS.includes('，')) && !/^[1-9][0-9]{0,2}(?:,[0-9]{3})+(?:\\.[0-9]{1,2})?\\s*円$/.test(ymS)) {
            priceInvalidated = true;
          }
        }
        if (hasMalformedSepYenJs(st)) priceInvalidated = true;
        if (CAP_MUTATION_ANY_RE.test(st) || hasMalformedSepCapJs(st)) capInvalidated = true;
        const stHasQuant = /[1-9][0-9,]*\\s*円/.test(st) || MEAS_UNIT_IN_SENT_RE.test(st) || ALL_CAP_QTY_SCRUB_ONE_RE.test(st);
        let stForSplit = st;
        if (!stHasQuant) {
          for (const mpTop of st.matchAll(/[（(【［\\[「『〈《]([^）)】］\\]」』〉》]{1,64})[）)】］\\]」』〉》]/g)) {
            const inTop = mpTop[1].trim();
            if (inTop && !/^(?:税込|税込み|送料無料|送料込み)$/.test(inTop)) {
              for (const advTop of segmentSharedPredicateClausesJs(inTop)) {
                evalUnquantQualSeg(advTop, null, true);
              }
            }
          }
          stForSplit = st.replace(/[（(【［\\[「『〈《][^）)】］\\]」』〉》]{1,64}[）)】］\\]」』〉》]/g, ' ').trim();
        }
        const rawSubClauses = stHasQuant
          ? stForSplit.split(new RegExp("(?:[、，；;／/…‥⋯―—–｜\\\\|]|(?<![0-9０-９])[:：]|[:：](?![0-9０-９])|(?<![0-9０-９]),|,(?![0-9０-９])|(?<![0-9０-９])[．.](?![0-9０-９A-Za-z])|\\\\.{2,}|ー{2,}|-{2,}|─{2,})+", "")).map((c) => c.trim()).filter(Boolean)
          : segmentSharedPredicateClausesJs(stForSplit);
        const subClauses = [];
        for (let idxRsc = 0; idxRsc < rawSubClauses.length; idxRsc++) {
          let curSc = rawSubClauses[idxRsc];
          while (
            idxRsc + 1 < rawSubClauses.length &&
            !/[1-9][0-9,]*\\s*円/.test(curSc) &&
            !MEAS_UNIT_IN_SENT_RE.test(curSc) &&
            !ALL_CAP_QTY_SCRUB_ONE_RE.test(curSc) &&
            !/[1-9][0-9,]*\\s*円/.test(rawSubClauses[idxRsc + 1]) &&
            !MEAS_UNIT_IN_SENT_RE.test(rawSubClauses[idxRsc + 1]) &&
            !ALL_CAP_QTY_SCRUB_ONE_RE.test(rawSubClauses[idxRsc + 1]) &&
            (SHARED_PRED_DANGLING_CONNECTOR_RE.test(curSc) || (ASYNDETIC_OPEN_TARGET_FRAG_RE.test(curSc) && !((PSEUDO_CLEFT_MISTAKE_EXTRACT_RE.test(curSc) || COPULAR_MISTAKE_SUBJECT_IDENT_RE.test(curSc)) && ASYNDETIC_NEW_CLAUSE_SUBJ_RE.test(rawSubClauses[idxRsc + 1]))) || PSEUDO_CLEFT_OR_TRUTH_HEAD_END_RE.test(curSc))
          ) {
            idxRsc++;
            curSc = curSc + '、' + rawSubClauses[idxRsc];
          }
          subClauses.push(curSc);
        }
        for (let idxC = 0; idxC < subClauses.length; idxC++) {
          const cl = subClauses[idxC];
          const clU = unwrapSeg(cl);
          if (!clU) continue;
          const isForwardTopicFrag = subClauses.length > 1 && idxC < subClauses.length - 1 && /(?:は|については|に関しては|の場合(?:は)?|では|なら|だと|も)\\s*$/.test(clU);
          const hasYen = /[1-9][0-9,]*\\s*円/.test(cl);
          const hasMeas = MEAS_UNIT_IN_SENT_RE.test(cl) || ALL_CAP_QTY_SCRUB_ONE_RE.test(cl);
          if (hasYen || hasMeas) {
            if (!isForwardTopicFrag) {
              if (!hasYen) evalUnquantQualSeg(clU, new Set(['price']), false);
              if (!hasMeas) evalUnquantQualSeg(clU, new Set(['cap']), false);
            }
            const curKinds = new Set();
            if (hasYen) { curKinds.add('price'); seenKinds.add('price'); }
            if (hasMeas && !(!hasYen && SPEC_PRICE_NOUN_RE.test(clU) && !MEAS_UNIT_IN_SENT_RE.test(cl))) { curKinds.add('cap'); seenKinds.add('cap'); }
            if (curKinds.size) lastKinds = curKinds;
            for (const mpIn of cl.matchAll(/[（(【［\\[「『〈《]([^）)】］\\]」』〉》]{1,64})[）)】］\\]」』〉》]/g)) {
              const inTxt = mpIn[1].trim();
              if (/^(?:税込|税込み|送料無料|送料込み)$/.test(inTxt)) continue;
              if (!/[1-9][0-9,]*\\s*円/.test(inTxt) && !MEAS_UNIT_IN_SENT_RE.test(inTxt) && !ALL_CAP_QTY_SCRUB_ONE_RE.test(inTxt)) {
                evalUnquantQualSeg(inTxt, curKinds.size ? curKinds : new Set(['price', 'cap']), true);
              }
            }
            if (hasYen) {
              const mPredP = cl.match(/[1-9][0-9,]*\\s*円(?:\\s*[（(][^）)]{1,16}[)）])?\\s*(?:は|とは)\\s*(.+)$/);
              if (mPredP && !/[1-9][0-9,]*\\s*円/.test(mPredP[1])) {
                evalUnquantQualSeg(mPredP[1], new Set(['price']), true);
              }
            }
            if (hasMeas) {
              const mPredC = cl.match(/(?<![0-9.,，．万千百十億])(?:[1-9][0-9]*(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:mAh|ml|mL|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|枚|個|粒|包)(?![A-Za-z])(?:\\s*[（(][^）)]{1,16}[)）])?\\s*(?:は|とは)\\s*(.+)$/i);
              if (mPredC && !MEAS_UNIT_IN_SENT_RE.test(mPredC[1]) && !ALL_CAP_QTY_SCRUB_ONE_RE.test(mPredC[1])) {
                evalUnquantQualSeg(mPredC[1], new Set(['cap']), true);
              }
            }
          } else {
            for (const mpIn2 of cl.matchAll(/[（(【［\\[「『〈《]([^）)】］\\]」』〉》]{1,64})[）)】］\\]」』〉》]/g)) {
              const inTxt2 = mpIn2[1].trim();
              if (!/^(?:税込|税込み|送料無料|送料込み)$/.test(inTxt2)) {
                for (const pSub2 of inTxt2.split(/(?:[、，；;／\\/…‥⋯―—–｜\\|]|(?<![0-9０-９])[:：]|[:：](?![0-9０-９])|(?<![0-9０-９]),|,(?![0-9０-９])|(?<![0-9０-９])[．.](?![0-9０-９A-Za-z])|\\.{2,}|ー{2,}|-{2,}|─{2,})+/).map((x) => x.trim()).filter(Boolean)) {
                  for (const advIn of splitInlineAdversativeClausesJs(pSub2)) {
                    evalUnquantQualSeg(advIn, null, true);
                  }
                }
              }
            }
            if (isForwardTopicFrag) continue;
            const clUNoBrk = clU.replace(/[（(【［\\[「『〈《][^）)】］\\]」』〉》]{1,64}[）)】］\\]」』〉》]/g, ' ').trim();
            for (const advCl of splitInlineAdversativeClausesJs(clUNoBrk || clU)) {
              evalUnquantQualSeg(advCl, null, true);
            }
          }
        }
      }
      return { priceInvalidated, capInvalidated };
    }

    function collectTargetScopeBodySentsJs(bodyText, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetTerms, targetCatRx, foreignCatRx) {
      const outSents = [];
      let inNonT = false;
      const preBody = preprocessMultilineSpecBodyJs(bodyText);
      for (const st of rejoinIncompleteRetractionSentsJs(preBody.split(/[。！？!?\\n\\r]+/).map((s) => s.trim()).filter(Boolean))) {
        if (!st) continue;
        const [scH, remH] = classifySectionHeadingScopeJs(st, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetTerms, targetCatRx, foreignCatRx);
        if (scH === 'non_target') {
          inNonT = true;
          continue;
        }
        if (scH === 'target') {
          inNonT = false;
          if (remH) outSents.push(remH);
          continue;
        }
        if (inNonT) {
          if (sentenceResetsToTargetProductJs(st, targetIsRefill, targetTerms)) {
            inNonT = false;
            outSents.push(st);
          }
          continue;
        }
        outSents.push(st);
      }
      return outSents;
    }

    function scrubTextForProductCapacityJs(effText, hasTitleHead = true, titleCtx = '') {
      let head = '';
      let body = String(effText || '');
      if (hasTitleHead) {
        const lines = body.split('\\n');
        head = lines[0] || '';
        body = lines.length > 1 ? lines.slice(1).join('\\n') : '';
      }
      const effTitle = String(titleCtx || head).trim();
      const targetIsRefill = REFILL_VARIANT_WORD_RE.test(effTitle) || evidenceIdentifiesTargetAsRefillJs(body);
      const targetIsTrial = TRIAL_VARIANT_WORD_RE.test(effTitle);
      const targetIsLarge = LARGE_VARIANT_WORD_RE.test(effTitle);
      const targetIsMultiset = MULTISET_VARIANT_TITLE_RE.test(effTitle + ' ' + head);
      const { targetTerms, targetCatRx, foreignCatRx } = resolveProductCategoryOwnerRxsJs(effTitle);

      const scrubHeadStr = (hStr) => {
        if (!String(hStr || '').trim()) return '';
        let hj = stripMalformedSepCapJs(normCapNumericStrJs(hStr));
        hj = hj.replace(NON_PRODUCT_QTY_SPAN_RE, ' ');
        if (PACKAGING_CLAUSE_RE.test(hj) && !/内容量|正味量|正味重量|内容重量|定格容量|実質容量|満水容量|実用容量/.test(hj)) {
          hj = hj.replace(/[0-9]+(?:\\.[0-9]+)?\\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])/gi, ' ');
        }
        if (COOKING_INGR_CLAUSE_RE.test(hj) && !/内容量|容量|正味量|正味重量|内容重量/.test(hj)) {
          hj = hj.replace(/[0-9]+(?:\\.[0-9]+)?\\s*(?:ml|mL|L|cc|mg|g)(?![A-Za-z])/gi, ' ');
        }
        return hj.replace(/1[日回]\\s*[0-9]+\\s*(?:粒|包|袋|枚|滴|回)/g, ' ');
      };

      const targetScopeSents = collectTargetScopeBodySentsJs(body, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetTerms, targetCatRx, foreignCatRx);
      const { capInvalidated } = checkTargetSectionSpecInvalidatedJs(targetScopeSents, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset);
      if (capInvalidated) {
        return hasTitleHead ? scrubHeadStr(head) : '';
      }

      const keptBodySents = [];
      for (const st of targetScopeSents) {
        const stNumN = normCapNumericStrJs(st);
        if (NON_TARGET_REFERENT_RE.test(st) || META_IGNORANCE_RE.test(st)) continue;
        if (/(?:容量|内容量|正味量|重さ|重量|長さ|サイズ)[^。、，！？!?\\n]{0,18}(?:予定|見込み|想定|概算|試算|目安|仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用|未定|未確定|調整中|検討中|不明|変更|訂正|改定|間違い|誤り|嘘|ウソ)|(?:仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用)[^。、，！？!?\\n]{0,12}(?:容量|内容量|正味量|重さ|重量|長さ|サイズ)|(?:去年|昨年|一昨年|おととし|当時|以前|昔|過去|旧製品|旧商品|旧モデル|旧仕様|従来品|リニューアル前|改定前|変更前)の?(?:容量|内容量|正味量|重さ|重量|長さ|サイズ|仕様)|(?:とは(?:言え|いえ|断言|言い切)|という保証は?(?:ない|ありません)|と聞い.{0,14}(?:違|異な)|と書いてあっただけ)/.test(stNumN)) {
          continue;
        }
        keptBodySents.push(st);
      }

      const stripNonTargetParens = (txtP) => txtP.replace(/[（(]([^）)]{1,60})[)）]/g, (fullM, inner) => {
        if (!ALL_CAP_QTY_SCRUB_ONE_RE.test(inner)) return fullM;
        if (/梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|空き?瓶|空き?容器|空き?ボトル|空き?缶|空き?箱|(?:容器|ボトル|瓶|缶|箱|ケース)(?:のみ|単体|込み|込)|サンプル|試供品|テスター|おまけ|特典|ノベルティ|別売|付属|同梱|参考|他社|従来|旧(?:品|商品|モデル)|(?:1|一)(?:個|粒|枚|包|回|食|日|杯)|栄養成分|あたり|当たり|につき/.test(inner)) return ' ';
        if (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(inner)) return ' ';
        if (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(inner)) return ' ';
        if (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(inner)) return ' ';
        if (foreignCatRx && foreignCatRx.test(inner) && !(targetCatRx && targetCatRx.test(inner))) return ' ';
        return fullM;
      });

      const cleanedSents = [];
      if (hasTitleHead && head.trim()) cleanedSents.push(scrubHeadStr(head));
      for (const sentRaw of keptBodySents) {
        let sj = stripMalformedSepCapJs(normCapNumericStrJs(sentRaw));
        sj = stripNonTargetParens(sj);
        sj = sj.replace(NON_PRODUCT_QTY_SPAN_RE, ' ');
        if (PACKAGING_CLAUSE_RE.test(sj) && !/内容量|正味量|正味重量|内容重量|定格容量|実質容量|満水容量|実用容量/.test(sj)) {
          sj = sj.replace(/[0-9]+(?:\\.[0-9]+)?\\s*(?:kg|g|mg|cm|センチ|mm|メートル|m)(?![A-Za-z])/gi, ' ');
        }
        const subOut = [];
        let inheritedNonTarget = false;
        for (const cl of sj.split(/[、，／\\/]+/)) {
          let clS = cl.trim();
          if (!clS) continue;
          const hasQty = ALL_CAP_QTY_SCRUB_ONE_RE.test(clS);
          const isNonT = clauseIsNonTargetCapOwnerJs(clS, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetCatRx, foreignCatRx);
          const isExpT = clauseIsExplicitTargetCapOwnerJs(clS, targetIsRefill, targetCatRx);
          if (isExpT && !isNonT) inheritedNonTarget = false;
          if (isNonT || (inheritedNonTarget && !isExpT)) {
            if (!hasQty && /(?:は|については|に関しては|の場合(?:は)?|では|なら|だと)\\s*$/.test(clS)) inheritedNonTarget = true;
            else if (hasQty) inheritedNonTarget = false;
            continue;
          }
          if (COOKING_INGR_CLAUSE_RE.test(clS) && !/内容量|容量|正味量|正味重量|内容重量/.test(clS)) {
            clS = clS.replace(/[0-9]+(?:\\.[0-9]+)?\\s*(?:ml|mL|L|cc|mg|g)(?![A-Za-z])/gi, ' ');
          }
          subOut.push(clS);
        }
        if (subOut.length) cleanedSents.push(subOut.join(' 、 '));
      }
      return cleanedSents.join(' 。 ').replace(/1[日回]\\s*[0-9]+\\s*(?:粒|包|袋|枚|滴|回)/g, ' ');
    }

    const CAP_DIM_PATTERNS_JS = [
      ['mah', /(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋万千百十億])([1-9][0-9]{2,5}\\s*(?:mAh|mah|MAH))(?![A-Za-z])/g],
      ['vol_wt', /(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋万千百十億])((?:[1-9][0-9]{0,4}(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:ml|mL|ML|kg|mg|g|L))(?![A-Za-z])/g],
      ['cnt', /(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋万千百十億])([1-9][0-9]{0,3}\\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入|本セット|個セット|点セット|袋セット)|(?:[5-9]|[1-9][0-9]{1,3})\\s*(?:粒|包)|(?<=(?:内容量|正味量)[はが:：\\s])[1-9]\\s*(?:粒|包))/g],
      ['len', /(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\-－−±+＋万千百十億])((?:[1-9][0-9]{0,2}(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:cm|センチ)|(?:[1-9](?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:メートル|m))(?![A-Za-z])/g],
    ];

    function extractTargetProductCapacityJs(effText, hasTitleHead = true, titleCtx = '') {
      let headRaw = '';
      let bodyRaw = String(effText || '');
      if (hasTitleHead) {
        const lines = bodyRaw.split('\\n');
        headRaw = lines[0] || '';
        bodyRaw = lines.length > 1 ? lines.slice(1).join('\\n') : '';
      }
      const effTitle = String(titleCtx || headRaw).trim();
      const targetIsRefill = REFILL_VARIANT_WORD_RE.test(effTitle) || evidenceIdentifiesTargetAsRefillJs(bodyRaw);
      const targetIsTrial = TRIAL_VARIANT_WORD_RE.test(effTitle);
      const targetIsLarge = LARGE_VARIANT_WORD_RE.test(effTitle);
      const targetIsMultiset = MULTISET_VARIANT_TITLE_RE.test(effTitle + ' ' + headRaw);
      const { targetTerms: targetTermsC, targetCatRx, foreignCatRx: foreignCatRxC } = resolveProductCategoryOwnerRxsJs(effTitle);
      let headHasMalformedCap = Boolean(hasTitleHead && headRaw.trim() && hasMalformedSepCapJs(normCapNumericStrJs(preprocessMultilineSpecBodyJs(headRaw))));
      const headClean = (hasTitleHead && headRaw.trim()) ? scrubTextForProductCapacityJs(headRaw, true, effTitle) : '';
      const bodyClean = bodyRaw.trim() ? scrubTextForProductCapacityJs(bodyRaw, false, effTitle) : '';
      const targetBodyScopeC = collectTargetScopeBodySentsJs(bodyRaw, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetTermsC, targetCatRx, foreignCatRxC);
      const sentHasTargetMalformedCap = (sB) => {
        const sBn = normCapNumericStrJs(sB);
        if (!hasMalformedSepCapJs(sBn)) return false;
        if (NON_TARGET_REFERENT_RE.test(sB) || META_IGNORANCE_RE.test(sB)) return false;
        for (const clM of sBn.split(/[、，]+/)) {
          const clMs = clM.trim();
          if (!clMs || !hasMalformedSepCapJs(clMs)) continue;
          const clProbe = clMs.replace(/[0-9][0-9,，.]*/g, '919');
          if (clauseIsNonTargetCapOwnerJs(clProbe, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetCatRx, foreignCatRxC)) continue;
          if (PACKAGING_CLAUSE_RE.test(clMs) && !/内容量|正味量|正味重量|内容重量|定格容量|実質容量|満水容量|実用容量/.test(clMs)) continue;
          if (COOKING_INGR_CLAUSE_RE.test(clMs) && !/内容量|容量|正味量|正味重量|内容重量/.test(clMs)) continue;
          if (!clProbe.replace(NON_PRODUCT_QTY_SPAN_RE, ' ').includes('919')) continue;
          return true;
        }
        return false;
      };
      const bodyHasMalformedCap = targetBodyScopeC.some((sB) => sentHasTargetMalformedCap(sB));
      const { capInvalidated: bodyInvalidatesHeadCap } = checkTargetSectionSpecInvalidatedJs(targetBodyScopeC, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset);
      const bodyHasOwnMeas = targetBodyScopeC.some((sB) => {
        const sBN = normCapNumericStrJs(sB);
        return MEAS_UNIT_IN_SENT_RE.test(sBN) || ALL_CAP_QTY_SCRUB_ONE_RE.test(sBN);
      });
      const bodyClauses = bodyClean.split(/[。！？!?、，／\\/\\n\\r]+/).map((c) => c.trim()).filter(Boolean);

      const validCapDirectSuffixRe = /^\\s*(?:入り?|ボトル|容器|缶|ジャー|チューブ|パウチ|パック|箱|袋|タイプ|サイズ|仕様|モデル)?(?:\\s*[（(]\\s*(?:[^\\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+\\/／×✕✖÷\\-－−()（）]{1,22}(?:付き|つき|付属|同梱|入り|仕様|タイプ|ボトル|容器))?\\s*[)）])?(?:[\\s　・|｜]+(?:税込(?:み)?\\s*[1-9][0-9,]*\\s*円|[1-9][0-9,]*\\s*円(?:\\s*[（(]\\s*税込(?:み)?\\s*[)）])?|送料(?:無料|込み)|(?:[1-9][0-9]{0,4}(?:\\.[0-9]+)?|0\\.[0-9]+)\\s*(?:mAh|Wh|W|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])|[^\\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+\\/／×✕✖÷\\-－−]{1,18}(?:付き|つき|付属|同梱)))*\\s*(?:入り?(?:です|でございます|になります|となります)?|(?:と|に)?\\s*(?:なります|なっております|なっています)|です|でございます|だ|である)?\\s*$/;
      const capUninterpretedWordRe = /半|倍|割|パー|ぱー|分|一部|残り|うち|内|相当|換算|折半|山分け|等分|小分け|わっ|わり|わる|割っ|割り|割る|除し|除す|掛け|かけ|乗じ|足し|たし|加え|くわえ|引い|差し引|減ら|へら|増や|ふや|薄め|希釈|未満|以下|以内|以上|前後|程度|ほど|くらい|ぐらい|弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|足らず|たらず|ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|だいたい|大体|ざっと|わずか|たった|最大|最小|最低|最高|上限|下限|平均|合計|総量|総重量|総容量|総計|全部で|合わせて|目安|予定|見込み|想定|概算|試算|仮(?![に眠装面名説釈])|暫定|ダミー|参考|旧|従来|他社|別売|おまけ|特典|サンプル|試供品|お試し|トライアル|詰め替え|詰替|レフィル|リフィル|価格|値段|金額|料金|値|額|量|数|もの|ぶん/;
      const numOrOpAnyRe = /[0-9０-９一二三四五六七八九十百千万億兆零〇\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉\\/／⁄∕÷⧸╱⟋➗×✕✖＊\\*+＋\\-－−±%％‰‱]/;
      const targetCatAltC = (targetTermsC || []).map((tc) => tc.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&')).join('|');
      let capSubjCorePat = targetIsRefill
        ? '本品|当商品|この商品|本製品|これ|こちら|(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|タイプ|パック|パウチ)?'
        : '本品|当商品|この商品|本製品|これ|こちら|現品|通常(?:品|サイズ|タイプ)|標準(?:品|サイズ)|レギュラー(?:品|サイズ)|本体(?:ボトル|容器)?|ボトル|容器|パウチ|パック|チューブ|ジャー|缶|袋|箱';
      if (targetCatAltC) capSubjCorePat += '|(?:本|当|この)?(?:' + targetCatAltC + ')(?:本体)?';
      const validCapBodyPrefixRe = new RegExp('^\\\\s*(?:(?:' + capSubjCorePat + ')\\\\s*(?:の|[はがも:：＝=])?\\\\s*)?(?:(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|実容量|有効容量|使用可能量|バッテリー容量|液量|中身|容量|重さ|重量|質量|サイズ|寸法|長さ|全長|コード長|ケーブル長|枚数|個数|粒数|包数|入数|入り数|NET|Net|net|ビタミン[A-Za-zＡ-Ｚ]+|ナイアシンアミド|レチノール|ヒアルロン酸|コラーゲン|セラミド|鉄分|葉酸|亜鉛|カルシウム|マグネシウム|ルテイン|GABA|ギャバ)\\\\s*(?:[はがも:：＝=]\\\\s*)?)?(?:(?:たっぷり|しっかり|うれしい|嬉しい|使いやすい|持ち運びやすい|コンパクトな?|スリムな?|軽量|大容量)\\\\s*)?\\\\s*$');
      const isValidConfirmedCapClauseCtxJs = (clS, mSt, mEn, isHd) => {
        const prefR = clS.slice(0, mSt);
        const suffR = clS.slice(mEn);
        let [prefM] = maskVerifiedIdTokensJs(prefR);
        prefM = prefM.replace(/[\\ue100-\\ue8ff]/g, ' ');
        if (isHd) {
          if (/(?:(?:約|およそ|ほぼ|大体|だいたい|最大|最小|最低|最高|上限|下限|平均|合計|総量|総計|全部で|ちょうど|きっちり|(?:縮小|圧縮|伸長|カット|切断|成形|加工|抽出|希釈|濃縮|乾燥|凍結|解凍|加熱|調理|炊飯|湯戻し|変更|改定|リニューアル|減量|増量|分割|割引|値引|値下げ|値上げ|計算|換算|適用)前)|(?:半分|半量|半額|倍|割|パー|ぱー|[%％‰‱]|分の|等分|折半|わっ|割っ|除し|掛け|かけ|乗じ|足し|たし|加え|くわえ|引い|差し引|減ら|へら|増や|ふや)[^\\s]{0,6})\\s*$/.test(prefM)) return false;
          if (/^\\s*(?:(?:の|のうち|の内|に対する|に対して)\\s*(?:ちょうど|きっちり|ぴったり|まるまる|およそ|約|ほぼ|大体|だいたい|ざっと|わずか|たった)?\\s*(?:半|倍|割|パー|ぱー|[0-9０-９一二三四五六七八九十百千万億兆零〇\\u00bc-\\u00be\\u2150-\\u215f]|一部|残り|うち|内)|のうち|の内|に対する|に対して|を|から|より|未満|以下|以内|以上|超|前後|程度|ほど|くらい|ぐらい|弱(?!酸性|アルカリ|電|肌|火)|強(?!力|度|化|靭|固|制|調|烈)|足らず|たらず|相当|換算|折半|等分|[×✕✖＊\\*÷∕⁄+＋\\-－−±%％‰‱])/.test(suffR)) return false;
          return true;
        }
        const prefRem = prefM.replace(/税込(?:み)?\\s*[1-9][0-9,]*\\s*円|[1-9][0-9,]*\\s*円(?:\\s*[（(]\\s*税込(?:み)?\\s*[)）])?|(?<![0-9.,])[1一]\\s*(?:袋|箱|缶|ボトル|本|パック|容器|セット)\\s*(?:に(?:つき|あたり)?|あたり|当たり)|(?:[1-9][0-9]{0,4}(?:\\.[0-9]+)?|0\\.[0-9]+)\\s*(?:mAh|Wh|W|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])(?=[\\s　・|｜]+)|(?<=[A-Za-z])\\-(?=[A-Za-z])/g, ' ');
        const prefRemClean = prefRem.replace(/^[,，・|｜\\/／:：＝=\\s　]+|[\\s　・|｜]+$/g, '');
        if (numOrOpAnyRe.test(prefRemClean) || !validCapBodyPrefixRe.test(prefRemClean)) return false;
        if (validCapDirectSuffixRe.test(suffR)) return true;
        const mAtt = suffR.match(/^\\s*の\\s*(.+?)\\s*(?:(?:と|に)?\\s*(?:なります|なっております|なっています)|です|でございます|だ|である)?\\s*$/);
        if (mAtt) {
          const np = mAtt[1].replace(/100\\s*(?:[%％]|パーセント|ﾊﾟｰｾﾝﾄ|percent|PERCENT)\\s*(天然|由来|純粋|原液|国産|植物|オーガニック|果汁)/g, '$1').trim();
          let [npM] = maskVerifiedIdTokensJs(np);
          npM = npM.replace(/[\\ue100-\\ue8ff]|(?<=[A-Za-z])\\-(?=[A-Za-z])/g, '');
          if (npM.length >= 1 && npM.length <= 28 && !numOrOpAnyRe.test(npM) && !/[()（）]/.test(npM) && !capUninterpretedWordRe.test(npM)) return true;
        }
        return false;
      };

      const resolvedTokens = [];
      const headOnlyTokens = [];
      let hasConflict = false;

      for (const [dimName, dimRx] of CAP_DIM_PATTERNS_JS) {
        const headMap = new Map();
        if (headClean) {
          for (const mh of headClean.matchAll(dimRx)) {
            if (!isValidConfirmedCapClauseCtxJs(headClean, mh.index, mh.index + mh[0].length, true)) {
              headHasMalformedCap = true;
              continue;
            }
            const surfH = mh[1].replace(/\\s+/g, '').trim();
            const ckH = canonicalCapCompareKeyJs(surfH);
            if (!headMap.has(ckH)) headMap.set(ckH, surfH);
          }
        }
        if (headMap.size === 1) headOnlyTokens.push([...headMap.values()][0]);

        const tierMaps = { 1: new Map(), 2: new Map(), 3: new Map(), 4: new Map() };
        let dimUninterpretedNetVeto = false;
        for (const cl of bodyClauses) {
          const matchesCl = [...cl.matchAll(dimRx)];
          if (!matchesCl.length) continue;
          const isExpT = clauseIsExplicitTargetCapOwnerJs(cl, targetIsRefill, targetCatRx);
          const hasNetKw = /内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|実容量|有効容量|使用可能量|液量|中身/.test(cl) ||
            (dimName === 'len' && /長さ\\s*(?:[はがも:：＝=]\\s*)?[0-9]/.test(cl));
          const tierIdx = (isExpT && hasNetKw) ? 1 : (isExpT ? 2 : (hasNetKw ? 3 : 4));
          let acceptedInCl = 0;
          for (const mc of matchesCl) {
            if (!isValidConfirmedCapClauseCtxJs(cl, mc.index, mc.index + mc[0].length, false)) continue;
            acceptedInCl++;
            const surfB = mc[1].replace(/\\s+/g, '').trim();
            const ckB = canonicalCapCompareKeyJs(surfB);
            if (!tierMaps[tierIdx].has(ckB)) tierMaps[tierIdx].set(ckB, surfB);
          }
          if (acceptedInCl === 0 && hasNetKw) dimUninterpretedNetVeto = true;
        }
        if (dimUninterpretedNetVeto) {
          if (headMap.size > 0) hasConflict = true;
          continue;
        }
        const expBodyMap = new Map([...tierMaps[2].entries(), ...tierMaps[1].entries()]);
        const impBodyMap = new Map([...tierMaps[4].entries(), ...tierMaps[3].entries()]);
        let bestBodyMap;
        if (expBodyMap.size > 0) {
          for (const [k3, v3] of tierMaps[3].entries()) {
            if (!expBodyMap.has(k3)) expBodyMap.set(k3, v3);
          }
          bestBodyMap = expBodyMap;
        } else {
          bestBodyMap = impBodyMap;
        }
        if (headMap.size > 1) { hasConflict = true; continue; }
        if (headMap.size === 1) {
          const [hk, hSurf] = [...headMap.entries()][0];
          if (bestBodyMap.size === 1) {
            const bk = [...bestBodyMap.keys()][0];
            if (hk !== bk) { hasConflict = true; continue; }
            resolvedTokens.push(hSurf);
          } else if (bestBodyMap.size > 1) {
            hasConflict = true; continue;
          } else {
            if (bodyInvalidatesHeadCap || bodyHasMalformedCap) { hasConflict = true; continue; }
            resolvedTokens.push(hSurf);
          }
        } else {
          if (headHasMalformedCap && bestBodyMap.size > 0) { hasConflict = true; continue; }
          if (bestBodyMap.size === 1) {
            resolvedTokens.push([...bestBodyMap.values()][0]);
          }
        }
      }

      const dedup = (arr) => [...new Set(arr)];
      return {
        cap: (resolvedTokens.length && !hasConflict) ? dedup(resolvedTokens).join(' / ') : '未確認',
        hasConflict,
        headOnlyCap: headOnlyTokens.length ? dedup(headOnlyTokens).join(' / ') : '未確認',
      };
    }

    const PRICE_COMPETING_TIER_OR_TEMPORAL_VETO_RE = /(?:初回|1回目|一回目|(?:2|二)回目以降|次回以降|定期(?:便|購入|コース|割|価格)?|サブスク|頒布会|お試し価格|トライアル価格|会員(?:限定)?価格|特別価格|特価|セール(?:価格|時)?|タイムセール|キャンペーン価格|期間限定(?:価格)?|割引後|クーポン(?:適用|利用|使用)(?:後|で|時)?|まとめ(?:買い|割)|セット(?:価格|割)|予価)\\s*(?:[はがもで、，:：＝=\\s])*(?:税込(?:み)?\\s*|税抜(?:き)?\\s*|約\\s*|およそ\\s*)?[1-9][0-9,]*\\s*円|(?:現在|今だけ|今なら|本日限り|今日だけ|期間限定で?)\\s*(?:の?(?:販売価格|価格|お値段|値段))?\\s*(?:[はがも:：＝=]\\s*)?(?:税込(?:み)?\\s*|税抜(?:き)?\\s*)?[1-9][0-9,]*\\s*円|[1-9][0-9,]*\\s*円?\\s*(?:〜|~|～|から|\\-|－)\\s*(?:税込(?:み)?\\s*|税抜(?:き)?\\s*)?[1-9][0-9,]*\\s*円/;
    const PRICE_CLAUSE_NON_SELLING_TOPIC_RE = /[一-龠]{1,6}(?:費|料(?!理)|賃|税(?![込抜]))|(?:箱|袋|紙袋|包装|ラッピング|ギフト|オプション|名入れ|刻印|裾上げ)代|送料(?!無料|込み)|配送|配達|郵送|発送|返送|返品|返金|交換|修理|設置|工事|組立|保証|補償|保険|キャンセル|解約|違約|手数料|代引|決済|振込|後払い|クール|冷凍便|冷蔵便|宅配|宅急便|郵便|定形|メール便|ネコポス|ゆうパック|ゆうパケット|レターパック|クリックポスト|速達|書留|北海道|沖縄|離島|一部地域|全国一律|別途|追加|加算|単価|あたり|当たり|につき|換算|日額|月額|年額|週額|分割|頭金|手付金?|内金|申込金|予約金|保証金|デポジット|入会金|初期費用|自己負担|実質負担|下取り?|買取|査定|卸値|卸売|仕入れ?|原価|下代|上代|建値|業者|業務用|社割|社員価格|モニター価格|早割|クラファン|免税|他店|他店舗|別店舗|他サイト|別サイト|海外(?!(?:製|産|ブランド|コスメ|人気))|現地|転売|フリマ|オークション|入札|落札|中古|アウトレット|訳あり|メーカー希望小売|希望小売|参考価格|比較対照|比較対象|旧価格|従来価格|過去価格|改定前|変更前|値上げ前|値下げ前|予定価格|想定価格|見込み価格|概算価格|目安価格|仮価格|仮の|暫定価格|暫定の|ダミー|テスト用|見本|一例|予価|最低価格|最高価格|最大価格|最小価格|平均価格|実質価格|税抜価格|税別価格|税抜|税別|別売|おまけ|特典|ノベルティ|サンプル|試供品|テスター|専用(?:ポンプ|ボトル|ケース|ホルダー|スタンド|ポーチ|箱|袋|キャップ|フタ|スプーン|スパチュラ)|他社|競合|従来品|旧(?:品|商品|モデル)|姉妹品|シリーズ品|別サイズ|サイズ違い/;
    const PRICE_IMMEDIATE_BAD_SUFFIX_RE = /^\\s*(?:の\\s*(?:送料|配送料|郵送料|発送料|配送費|返送費|配達料|手数料|追加料金|クール便|冷凍便|冷蔵便|ラッピング|包装|箱代|袋代|割引|値引き|クーポン|ポイント|キャッシュバック|おまけ|特典|サンプル)|[\\/／]\\s*[0-9]*\\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋|回|日|食|杯|人前)|から(?!といって)|〜|~|～|まで(?!に)|以上|未満|以下|以内|超(?![え])|を?超え|に満た(?:ない|ず)|前後|程度|ほど|くらい|ぐらい|弱|強|足らず|たらず|見当|目安|近く|台|前半|後半|スタート|[とにがはもをで]?\\s*(?:なる|する)?\\s*(?:予定|見込み|見通し|想定|目安|概算|試算|見積(?:もり)?|希望|目標|検討|未定|仮)|に?(?:なりそう|変更|訂正|改定)|かも(?:しれ)?|と思われ|と予想|と想定|と試算|OFF|オフ|引き|割引|値引き|値下げ|値上げ|クーポン|キャッシュバック|ポイント|還元|お得|相当|分(?!で)|加算|追加|[×xX＊\\*]\\s*[0-9二三四五六七八九十]|[＋\\+]\\s*(?:消費税|税(?![込]))|[（(]\\s*[＋\\+]?\\s*(?:税抜|税抜き|税別|税別途|外税|消費税(?:別|抜(?:き)?)|税|送料別)\\s*[)）]|税抜|税別|外税|も(?:あります|ございます)|(?:では|じゃ)(?:ありません|ない|なく)|だった|でした|でしたら|だったら|であれば|なら)/i;

    function scrubTextForSellingPriceJs(effText) {
      return String(effText || '');
    }
    function extractVerifiedSellingPriceJs(effText, titleCtx = '') {
      const lines = String(effText || '').split('\\n');
      const headRaw = lines[0] || '';
      const bodyRaw = lines.length > 1 ? lines.slice(1).join('\\n') : '';
      const effTitle = String(titleCtx || headRaw).trim();
      const targetIsRefill = REFILL_VARIANT_WORD_RE.test(effTitle) || evidenceIdentifiesTargetAsRefillJs(bodyRaw);
      const targetIsTrial = TRIAL_VARIANT_WORD_RE.test(effTitle);
      const targetIsLarge = LARGE_VARIANT_WORD_RE.test(effTitle);
      const targetIsMultiset = MULTISET_VARIANT_TITLE_RE.test(effTitle + ' ' + headRaw);
      const { targetTerms, targetCatRx, foreignCatRx } = resolveProductCategoryOwnerRxsJs(effTitle);

      const normPriceStr = (sP) => {
        let outP = normCapNumericStrJs(sP);
        outP = outP.replace(/(?<![0-9.,，．])([1-9])\\s*百\\s*([0-9]{2})\\s*円/g, (_, g1, g2) => String(Number(g1) * 100 + Number(g2)) + '円');
        outP = outP.replace(/(?<![0-9.,，．])((?:[1-9](?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*))\\s*百\\s*円/g, (_, g1) => shiftExactDecimalStrJs(g1, 2, '', '円') + '円');
        outP = outP.replace(/(?<![0-9.,，．])([1-9])\\s*千\\s*([0-9]{3})\\s*円/g, (_, g1, g2) => String(Number(g1) * 1000 + Number(g2)) + '円');
        outP = outP.replace(/(?<![0-9.,，．])((?:[1-9](?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*))\\s*千\\s*円/g, (_, g1) => shiftExactDecimalStrJs(g1, 3, '', '円') + '円');
        outP = outP.replace(/(?<![0-9.,，．])([1-9][0-9]?)\\s*万\\s*([0-9]{1,4}|[1-9],[0-9]{3})\\s*円/g, (_, g1, g2) => String(Number(g1) * 10000 + Number(g2.replace(/,/g, ''))) + '円');
        outP = outP.replace(/(?<![0-9.,，．])((?:[1-9][0-9]?(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*))\\s*万\\s*円/g, (_, g1) => shiftExactDecimalStrJs(g1, 4, '', '円') + '円');
        outP = outP.replace(/[0-9.,，]*[万千百]\\s*[0-9][0-9.,，]*\\s*円/g, '0,00円');
        outP = outP.replace(/(?:本体価格|税抜(?:き)?(?:価格)?)\\s*(?:[はが:：＝=]\\s*)?[1-9][0-9,]*\\s*円\\s*[（(]\\s*税込(?:み)?\\s*([1-9][0-9,]*)\\s*円\\s*[)）]/g, '販売価格: 税込$1円');
        outP = outP.replace(/([1-9][0-9,]*)\\s*円\\s*[（(]\\s*税込(?:み)?\\s*([1-9][0-9,]*)\\s*円\\s*[)）]/g, '税込$2円');
        return outP;
      };

      const targetPriceScopeSents = collectTargetScopeBodySentsJs(bodyRaw, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset, targetTerms, targetCatRx, foreignCatRx);
      const normPriceScopeSents = targetPriceScopeSents.map((sP) => normPriceStr(sP));
      const { priceInvalidated } = checkTargetSectionSpecInvalidatedJs(normPriceScopeSents, targetIsRefill, targetIsTrial, targetIsLarge, targetIsMultiset);
      if (priceInvalidated) return '未確認（本文使用禁止）';

      const keptSents = [];
      if (headRaw.trim()) {
        const hPrN = stripMalformedSepYenJs(normPriceStr(headRaw.trim()));
        keptSents.push([true, hPrN]);
      }
      for (const st of targetPriceScopeSents) {
        if (isPureTruthAssuranceSentenceJs(st)) continue;
        if (NON_TARGET_REFERENT_RE.test(st) || META_IGNORANCE_RE.test(st)) continue;
        const stN = normPriceStr(st);
        if (PRICE_COMPETING_TIER_OR_TEMPORAL_VETO_RE.test(stN)) return '未確認（本文使用禁止）';
        if (/(?:価格|値段|料金|金額|円)[^。、，！？!?\\n]{0,18}(?:予定|見込み|見通し|想定|概算|試算|目安|仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用|変更|訂正|改定|値上げ|値下げ|間違い|誤り|未定|未確定|調整中|検討中|不明|でした|だった)|(?:仮(?![に眠装面名説釈])|暫定|ダミー|見本|一例|例示|テスト用)[^。、，！？!?\\n]{0,12}(?:販売価格|価格|値段|料金|金額)|(?:去年|昨年|一昨年|おととし|先月|先週|当時|以前|昔|過去|旧|従来|改定前|変更前|値上げ前|値下げ前|発売(?:時|当初)|[0-9]{1,4}年(?:前|時点|当時)|来月|来年|次回|今後)[^。！？!?\\n]{0,14}(?:販売価格|価格|値段|料金|金額|[1-9][0-9,]*\\s*円)/.test(stN)) {
          return '未確認（本文使用禁止）';
        }
        keptSents.push([false, stN]);
      }

      const stripPriceParens = (clP) => {
        let outC = clP.replace(/([1-9][0-9,]*(?:\\.[0-9]+)?\\s*円)\\s*[（(]([^）)]{1,48})[)）]/g, (fullM, g1, innerQ) => {
          if (/^\\s*(?:税込|税込み|内税)\\s*$/.test(innerQ)) return fullM;
          if (/^\\s*(?:送料(?:無料|込み)|[^\\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+\\/／×✕✖÷\\-－−()（）]{1,20}(?:付き|つき|付属|同梱))?\\s*$/.test(innerQ) &&
              !(PRICE_CLAUSE_NON_SELLING_TOPIC_RE.test(innerQ) ||
                PRICE_NON_RETAIL_STRUCT_RE.test(innerQ) ||
                PRICE_NOUN_DISQUAL_RE.test(innerQ) ||
                PRICE_ELIG_OR_UNIT_QUAL_RE.test(innerQ))) return g1;
          return '0,00円';
        });
        outC = outC.replace(/[（(](?!\\s*(?:税込|税込み|税抜|税抜き)\\s*[)）])([^）)]{1,60})[)）]/g, (fullM, g1) => g1.includes('円') ? ' ' : fullM);
        return outC;
      };

      const validConfirmedPriceSuffixRe = /^\\s*(?:[（(]\\s*(?:税込|税込み|内税|送料無料|送料込み)?\\s*[)）]\\s*)*(?:[\\s　・|｜]+(?:送料(?:無料|込み)|(?:(?:内容量|容量)\\s*[:：]?\\s*)?(?:[1-9][0-9]{0,4}(?:\\.[0-9]+)?|0\\.[0-9]+)\\s*(?:mAh|Wh|W|ml|mL|ML|L|cc|kg|g|mg|cm|センチ|mm|メートル|m|枚入り|枚入|個入り|個入|粒入り|粒入|包入り|包入)(?![A-Za-z])|[^\\d０-９一二三四五六七八九十百千万億兆零〇半倍割%％‰‱分円銭+\\/／×✕✖÷\\-－−]{1,18}(?:付き|つき|付属|同梱)))*\\s*(?:(?:にて|で)\\s*販売(?:中|しております|しています)?|(?:と|に)?\\s*(?:なります|なっております|なっています)|です|でございます|だ|である)?\\s*$/;
      const isValidConfirmedPriceSuffix = (suffRaw) => {
        if (PRICE_IMMEDIATE_BAD_SUFFIX_RE.test(suffRaw)) return false;
        return validConfirmedPriceSuffixRe.test(suffRaw);
      };

      const isValidTargetPricePrefix = (prefRaw, isHead) => {
        const pref = String(prefRaw || '').replace(/^\\s*(?:送料(?:無料|込み)[\\s　・\\/／]*)+/, '').trim();
        if (!pref) return true;
        if (/(?:約|およそ|大体|だいたい|ほぼ|ちょうど|きっちり|最大(?:で)?|最小(?:で)?|最低|最高|上限|下限|平均|実質|推定|想定|予定|見込み|概算|目安|仮|(?:半|倍|割|パー|ぱー|[%％‰‱]|分の|等分|折半|わっ|割っ|除し|掛け|かけ|足し|たし|引い|差し引|減ら|へら|増や|ふや)[^\\s]{0,6})\\s*$/.test(pref)) return false;
        if (isHead) {
          return !(PRICE_CLAUSE_NON_SELLING_TOPIC_RE.test(pref) || (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(pref)) || (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(pref)));
        }
        if (PRICE_CLAUSE_NON_SELLING_TOPIC_RE.test(pref) ||
            /付属|同梱|セットの/.test(pref) ||
            (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(pref)) ||
            (targetIsRefill && /本体(?:ボトル|容器)/.test(pref) && !REFILL_VARIANT_WORD_RE.test(pref)) ||
            (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(pref)) ||
            (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(pref)) ||
            (!targetIsMultiset && MULTISET_VARIANT_TITLE_RE.test(pref)) ||
            (foreignCatRx && foreignCatRx.test(pref + 'は100円') && !(targetCatRx && targetCatRx.test(pref + 'は100円')))) {
          return false;
        }
        if (targetIsRefill && /^(?:本品|当商品|この商品|本製品|こちら|(?:詰め替え|詰替|つけかえ|付け替え|レフィル|リフィル)(?:用|品|パック|パウチ)?)\\s*(?:の|[はがも])?$/.test(pref)) return true;
        if (/^(?:本品|当商品|この商品|本製品|現品|通常(?:品|サイズ)|標準サイズ|レギュラー(?:品|サイズ)|本体)\\s*(?:の|[はがも])?$/.test(pref)) return true;
        for (const tCat of targetTerms) {
          const escTCat = tCat.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
          if (new RegExp('^(?:本|当|この)?' + escTCat + '\\\\s*(?:の|[はがも])?$').test(pref)) return true;
        }
        return false;
      };

      const tier1Rx = /(販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格)\\s*(?:[はがも:：＝=]\\s*)?(?:(税込(?:み)?)\\s*)?(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\-－−±+＋万千百十億])([1-9][0-9]{0,2}(?:,[0-9]{3})+|[1-9][0-9]{2,5})(?:\\.[0-9]{1,2})?\\s*円(\\s*[（(]\\s*(?:税込|税込み)\\s*[)）])?/g;
      const tier2Rx = /(?<!販売)(?<!当店)(?<!商品)(?<!本体)(?<!税込)(?<!税抜)(?<!税別)(?<!希望小売)(?<!参考)(?<!比較対照)(?<!比較対象)(?<!旧)(?<!従来)(?<!過去)(?<!予定)(?<!想定)(?<!見込み)(?<!見込)(?<!概算)(?<!目安)(?<!仮)(?<!最低)(?<!最高)(?<!最大)(?<!最小)(?<!平均)(?<!実質)(?<!初回)(?<!定期)(?<!会員)(?<!特別)(?<!セール)(?<!お試し)(通常価格|定価|価格|お値段|値段)\\s*(?:[はがも:：＝=]\\s*)?(?:(税込(?:み)?)\\s*)?(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\-－−±+＋万千百十億])([1-9][0-9]{0,2}(?:,[0-9]{3})+|[1-9][0-9]{2,5})(?:\\.[0-9]{1,2})?\\s*円(\\s*[（(]\\s*(?:税込|税込み)\\s*[)）])?/g;
      const tier3Rx = /(?:(税込(?:み)?)\\s*(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\-－−±+＋万千百十億])([1-9][0-9]{0,2}(?:,[0-9]{3})+|[1-9][0-9]{2,5})(?:\\.[0-9]{1,2})?\\s*円(\\s*[（(]\\s*(?:税込|税込み)\\s*[)）])?|(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\-－−±+＋万千百十億])([1-9][0-9]{0,2}(?:,[0-9]{3})+|[1-9][0-9]{2,5})(?:\\.[0-9]{1,2})?\\s*円(\\s*[（(]\\s*(?:税込|税込み)\\s*[)）]))/g;

      const tierHits = { 1: new Map(), 2: new Map(), 3: new Map() };
      const recordHit = (tLv, valI, hasTaxB) => {
        if (valI >= 100 && valI <= 300000) {
          tierHits[tLv].set(valI, Boolean(tierHits[tLv].get(valI)) || Boolean(hasTaxB));
        }
      };

      for (const [isHeadS, sentS] of keptSents) {
        if (!isHeadS && (PROHIB_SENT_RE.test(sentS) || HEDGED_DENIAL_SENT_RE.test(sentS))) continue;
        const sentP = stripPriceParens(sentS);
        let inheritedNonTargetP = false;
        for (const rawCl of sentP.split(/[、，／\\/]+/)) {
          const cl = rawCl.trim();
          if (!cl) continue;
          const hasYenInCl = cl.includes('円');
          const clHasBadTopic = PRICE_CLAUSE_NON_SELLING_TOPIC_RE.test(cl) ||
            /^(?:付属|同梱|セットの)/.test(cl) ||
            (!targetIsRefill && REFILL_VARIANT_WORD_RE.test(cl)) ||
            (!targetIsTrial && TRIAL_VARIANT_WORD_RE.test(cl)) ||
            (!targetIsLarge && LARGE_VARIANT_WORD_RE.test(cl)) ||
            (foreignCatRx && foreignCatRx.test(cl) && !(targetCatRx && targetCatRx.test(cl)));
          const clResetsToTarget = /^(?:本品|当商品|この商品|本製品)(?:の|[はがも])/.test(cl);
          if (clResetsToTarget) inheritedNonTargetP = false;
          if (inheritedNonTargetP && !clResetsToTarget) {
            if (hasYenInCl) inheritedNonTargetP = false;
            continue;
          }
          if (!hasYenInCl) {
            if (clHasBadTopic && /(?:は|については|に関しては|の場合(?:は)?|では|なら|だと)\\s*$/.test(cl)) inheritedNonTargetP = true;
            continue;
          }
          if (/(?:[0-9.]+\\s*(?:kg|g|mg|ml|mL|L|cc|個|粒|枚|本|包|袋|切|切れ|回|日|食|杯|人前|滴)\\s*(?:あたり|当たり|につき|単価|換算))|(?:(?:1|一)(?:個|粒|枚|包|切|切れ|回|日|食|杯|人前|滴)(?:の?(?:価格|値段|料金|単価|コスト))?)/.test(cl)) {
            continue;
          }
          let matchedInClause = false;
          for (const m1 of cl.matchAll(tier1Rx)) {
            const pref1 = cl.slice(0, m1.index);
            const suff1 = cl.slice(m1.index + m1[0].length);
            if (!isValidTargetPricePrefix(pref1, isHeadS)) continue;
            if (!isValidConfirmedPriceSuffix(suff1)) return '未確認（本文使用禁止）';
            const v1 = Number(m1[3].replace(/,/g, ''));
            const tax1 = (m1[1] || '').includes('税込') || (m1[2] || '').includes('税込') || (m1[4] || '').includes('税込');
            recordHit(1, v1, tax1);
            matchedInClause = true;
          }
          if (matchedInClause) continue;
          for (const m2 of cl.matchAll(tier2Rx)) {
            const pref2 = cl.slice(0, m2.index);
            const suff2 = cl.slice(m2.index + m2[0].length);
            if (!isValidTargetPricePrefix(pref2, isHeadS)) continue;
            if (!isValidConfirmedPriceSuffix(suff2)) return '未確認（本文使用禁止）';
            const v2 = Number(m2[3].replace(/,/g, ''));
            const tax2 = (m2[2] || '').includes('税込') || (m2[4] || '').includes('税込');
            recordHit(2, v2, tax2);
            matchedInClause = true;
          }
          if (matchedInClause) continue;
          for (const m3 of cl.matchAll(tier3Rx)) {
            const pref3 = cl.slice(0, m3.index);
            const suff3 = cl.slice(m3.index + m3[0].length);
            if (!isValidTargetPricePrefix(pref3, isHeadS) || !isValidConfirmedPriceSuffix(suff3)) continue;
            const numStr3 = m3[2] || m3[4] || '';
            if (!numStr3) continue;
            recordHit(3, Number(numStr3.replace(/,/g, '')), true);
          }
        }
      }

      const combinedAll = new Map();
      for (const tLv of [1, 2, 3]) {
        for (const [vk, tk] of tierHits[tLv].entries()) {
          combinedAll.set(vk, Boolean(combinedAll.get(vk)) || Boolean(tk));
        }
      }
      if (combinedAll.size === 1) {
        const [vWin, taxWin] = [...combinedAll.entries()][0];
        return vWin.toLocaleString() + '円' + (taxWin ? '（税込）' : '');
      }
      return '未確認（本文使用禁止）';
    }
    const THIRD_PERSON_EXPERIENCER_RE = /(?:友人|友達|友だち|知人|知り合い|母|母親|お母さん|ママ|父|父親|お父さん|パパ|姉|お姉ちゃん|妹|兄|弟|娘|息子|妻|嫁|奥さん|家内|夫|旦那|主人|彼|彼氏|彼女|パートナー|祖母|祖父|家族|親|姉妹|義母|義姉|義妹|親戚|同僚|先輩|後輩|上司|部下|先生|店員|スタッフ|販売員|美容部員|BA|メイクさん|ヘアメイク|インフルエンサー|YouTuber|ユーチューバー|モデル|芸能人|女優|タレント|有名人|配信者|みんな|皆|別人|他人|他の人|ほかの人|別の人|違う人|第三者|赤の他人|他者|他のユーザー|他の方|周りの人|周囲の人|世間の人|ネットの人|SNSの人|レビュアー|購入者|若い子|若い人|プロ)(?:さん|ちゃん|氏|様|達|たち)?(?:[がはもにはで]|だと|なら|の場合|いわく|曰く|からの?|に聞|に使わせ|の(?:肌|髪|体質|顔|手|感想|意見|評価|レビュー|口コミ|話|場合|体験|使用感|お気に入り|おすすめ))|(?:乾燥肌|脂性肌|敏感肌|混合肌|普通肌|肌が強い|肌が合う|合う|慣れている|上手な)(?:人|方)(?:[はがもには]|だと|なら|の場合)/;
    const SINGLE_OR_CONDITIONAL_TRIAL_RE = /初めて(?:使|使用し|塗|試|飲|食|着|履|焼|つけ|付け|開け|開封|買|購入|出し|おろし|手にと|手に取)|(?:今日|今朝|昨日|さっき|先ほど)(?:届い|買っ|購入し|開け|開封し)|(?:初回|1回目|一回目|初日|使い始め)[はがもでのに]|まだ[1-3一二三]日(?:目)?|(?:今まで|これまで|過去に?)?\\s*(?:一度|1度|一回|1回)(?:だけ|しか|きり|使っ|試し|塗っ)|たまたま|(?:サンプル|試供品|テスター|お試し品)を?(?:使|試|塗|[1一]包|[1一]回)|(?:店頭|売り場|売場|カウンター|タッチアップ)(?:で|にて)|手の甲(?:で|に)(?:試した|塗った|出した)だけ|(?:[0-9０-９一二三四五六七八九十]+\\s*(?:分|時間)|時間)を?(?:置けば|おけば|置いてから|おいてから|置かないと|待てば|待ってから|待たないと|空ければ|あければ|空けてから|あけてから)|(?:てから|たあと|た後)(?:なら|であれば|だと|でないと|じゃないと|に限)|時間を?かけて|乾か(?:せば|してから|さないと|したあと|した後)|乾いてから|しっかり馴染ませてから|なじませてから|(?:ただし|但し)[^。！？!?\\n]{0,36}(?:除き|除く|限り|限る|のみ|だけ|場合|選べば|待っ|乾か|少量|薄く|人によ|肌質)|(?:場合|とき|時)(?:のみ|だけ|に限|の話)(?:です|だ|[。．！？!?\\s]|$)|ティッシュ(?:オフ|で押さえ)|スポンジで(?:押さえ|吸い取)|拭き取(?:れば|ったら|ってから|らないと|ると)|(?:ごく|ほんの)?(?:少量|少し|米粒大|半滴)(?:だけ)?(?:なら|にすれば|に抑えれば)|(?:冬|夏|秋|春|休みの日|休日|マスクしない日)(?:だけ|のみ|以外なら)|[一-龠ァ-ヶーA-Za-z0-9０-９]{1,14}以外(?:では|なら|だと|で|は|に|も)|[一-龠ァ-ヶーA-Za-z0-9０-９]{1,16}限定(?:の|です|だ|でした|で)|(?:ベッド|枕元|枕|寝室|机|デスク|コンセント)(?:から|を)\\s*(?:離れ|降り|出)|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|枚|袋|箱|セット|台|つ)分|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|枚|つ)(?:を|に|で)?\\s*(?:つない|繋い|つなげ|繋げ|連結|接続|組み合わせ|束ね|重ね)|つなぎ合わせ|繋ぎ合わせ|継ぎ足し|連結(?:し|して|状態)|[一-龠ぁ-んァ-ヶー]{1,12}なければ(?!なら|なり|いけ|ダメ|駄目|無理|不可)|[一-龠ぁ-んァ-ヶー]{1,12}ない限り|[一-龠ァ-ヶーぁ-ん]{1,12}(?:えば|(?<!ひ)(?<!引)けば|げば|せば|てば|ねば|べば|めば|(?<!加え)(?<!であ)(?<!なけ)れば)/;
    const EXPLICIT_EVERY_MORNING_USE_RE = /(?:毎朝|毎日\\s*朝の?)\\s*(?:の?(?:洗顔後|スキンケア|メイク前)[にで]?\\s*)?(?:これ[をがは]?|本品[をがは]?)?(?:使っ|使用し|塗っ|なじませ|つけ|愛用し|助かっ)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)|毎日\\s*メイク前に\\s*(?:これ[をがは]?|本品[をがは]?)?(?:使っ|使用し|塗っ|なじませ|つけ|愛用し)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)|(?:朝の?\\s*メイク前|朝の?\\s*スキンケア)に\\s*毎日\\s*(?:使っ|使用し|塗っ|なじませ|つけ)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)/;
    const EXPLICIT_DAILY_USE_RE = /毎日\\s*(?:これ[をがは]?|本品[をがは]?)?(?:使っ|使用し|塗っ|なじませ|洗っ|落と|飲ん|出番)(?!ません|ない|ず|てい(?:ません|ない)|ているわけ)/;
    const NON_DAILY_OR_NON_MORNING_FREQ_RE = /週[に一1-6１-６]|週末|平日(?:だけ|のみ|しか)|休日(?:だけ|のみ|しか)|休みの日|仕事のある日|出勤日(?:だけ|のみ|しか)|月[に一1-9１-９]|たまに|時々|ときどき|数日に|隔日|[1-9一二三]日おき|イベント|撮影|特別な日|出かける日(?:だけ|のみ|しか)|毎晩|夜勤|(?:だけ|しか)(?:使|使用|塗)|毎朝[はも]?\\s*(?:使わ|使い|塗ら|塗り|使用し|つけ)(?:ない|ません|ず)|毎朝では(?:ない|ありません|なく)/;
    const GENERIC_CATEGORY_DESCRIPTORS = new Set(['この', 'その', 'どの', 'あの', '本', '当', '同', 'usb', 'usb-c', 'type-c', 'uv', 'spf', 'cica', 'led', 'pd', 'sns', 'ec', 'lp', 'ai', 'ビタミン', 'レチノール', 'シカ', 'ヒアルロン', 'コラーゲン', 'セラミド', 'オイル', 'ジェル', 'フォーム', 'ミルク', 'ミスト', 'バーム', 'ポンプ', 'スポイト', 'チューブ', 'ボトル', 'ジャー', 'ガラス', 'シリコン', 'ナイロン', 'メッシュ', 'ロング', 'ショート', 'ミニ', 'コンパクト', 'コードレス', 'マグネット', 'ワイヤレス', 'メンズ', 'レディース', 'スキンケア', 'メイク', 'ベース', 'ナイト', 'モーニング', 'クリア', 'ホワイト', 'ブラック']);
    const SAFE_KANJI_CATEGORY_DESCRIPTORS = new Set(['今回', '当店', '自社', '弊社', '本品', '当品', '同品', '自分', '手持ち', '愛用', '普段', '毎日', '毎朝', '毎晩', '朝用', '夜用', '日中', '保湿', '美白', '薬用', '導入', '発酵', '無添加', '敏感肌', '乾燥肌', '脂性肌', '混合肌', '普通肌', '国産', '日本製', '韓国製', '付属', '専用', '別売', '純正', '冷凍']);

    function normFwAlnum(str) {
      return String(str || '').replace(/[Ａ-Ｚａ-ｚ０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0));
    }

    function hasForeignNamedSubject(text, targetProduct = '') {
      if (NON_TARGET_REFERENT_RE.test(text)) return true;
      const normTarget = normFwAlnum(targetProduct).replace(/\\s+/g, '').toLowerCase();
      const normTxt = normFwAlnum(text);
      const mTopicRedef = normTxt.match(/(?:^|[。！？!?\\n]\\s*)(?:ここからは|ここから先は|(?:この)?(?:対象|洗浄対象|使用対象|説明対象|主語|話題)は)[、，\\s]*([一-龠ぁ-んァ-ヶーA-Za-z0-9\\-]{1,22}?)(?:について|の説明|のお手入れ|の洗い方|の話|の仕様|のレビュー|の感想|のみ|だけ|です|だ)(?=[。！？!?\\s]|$)/);
      if (mTopicRedef) {
        const redefNp = mTopicRedef[1].replace(/^(?:この|当|本|セットの|同梱の|付属の)+/, '').trim().toLowerCase();
        const redefCore = redefNp.replace(/本体$/, '').trim();
        if (!['本品', '当商品', 'この商品', '商品', '本体'].includes(redefNp) && (!normTarget || !redefCore || !normTarget.includes(redefCore))) {
          return true;
        }
      }
      for (const cm of normTxt.matchAll(/([A-Za-z0-9ァ-ヶー一-龠]{1,14})(?:社|ブランド|メーカー|シリーズ|ライン)(?:製|品|の)/g)) {
        const comp = cm[1].toLowerCase();
        if (!['自', '当', '同', '本', 'この', 'その', '御', '弊社', '我が'].includes(comp) && (!normTarget || !normTarget.includes(comp))) return true;
      }
      for (const vm of normTxt.matchAll(/(?:モデル|タイプ|バージョン|Ver\\.?|No\\.?|型番)\\s*([A-Za-z0-9]+)/gi)) {
        const vcode = vm[1].toLowerCase();
        if (!normTarget || !normTarget.includes(vcode)) return true;
      }
      if (normTarget) {
        for (const bm of normTxt.matchAll(/(?<![A-Za-z0-9ァ-ヶー])([A-Za-z][A-Za-z0-9.\\-]{0,12}|[ァ-ヶー]{2,14})\\s*の?\\s*(美容液|セラム|化粧水|ローション|クリーム|パッド|トナーパッド|クレンジング|オイル|バーム|香水|練り香水|サプリ|プロテイン|餃子|冷凍餃子|ケーブル|コード|モバイルバッテリー|バッテリー|パンツ)(?:の?(?:ほう|方))?(?:[はがも]|なら|だと|については|に関しては)/g)) {
          const code = bm[1].toLowerCase();
          if (!GENERIC_CATEGORY_DESCRIPTORS.has(code) && !normTarget.includes(code)) return true;
        }
        for (const km of normTxt.matchAll(/(?<![一-龠ぁ-んァ-ヶーA-Za-z0-9])([一-龠]{2,10}|ちふれ|なめらか本舗|いち髪)\\s*の\\s*(美容液|セラム|化粧水|ローション|クリーム|パッド|トナーパッド|クレンジング|オイル|バーム|香水|練り香水|サプリ|プロテイン|餃子|冷凍餃子|ケーブル|コード|モバイルバッテリー|バッテリー|パンツ)(?:の?(?:ほう|方))?(?:[はがも]|なら|だと|については|に関しては)/g)) {
          const kcode = km[1].toLowerCase();
          if (!SAFE_KANJI_CATEGORY_DESCRIPTORS.has(kcode) && !normTarget.includes(kcode)) return true;
        }
      }
      return false;
    }

    const NEG_COMPLAINT_SENT_RE = /よれ(?:ます|まし|た|る|て|やす)|ヨレ(?:ます|まし|た|る|て|やす)|崩れ(?:ます|まし|た|る|て|やす)|浮き(?:ます|まし|た|やす)|浮(?:く|いてしま)|白浮き|(?:ベタ|べた|ペタ)つ(?:きまし|きます|いた|いて|く|きが残)|焦げ(?:ます|まし|た|る|て|やす)|くっつ(?:きます|きまし|いた|く|いて)|生焼けになり(?:ます|まし|た)|ダマになり(?:ます|まし|た)|ダマにな(?:る|った|って)|漏れ(?:ます|まし|た|る|て)|破れ(?:ます|まし|た|る|て)|折れ(?:ます|まし|た|る|て)|割れ(?:ます|まし|た|る|て|やす)|欠け(?:ます|まし|た|る|て|やす)|ヒビが入|ひび割れ|変形し(?:ます|まし|た|て|やす)|変色し(?:ます|まし|た|て|やす)|剥がれ(?:ます|まし|た|る|て|やす)|はがれ(?:ます|まし|た|る|て|やす)|傷つ(?:き|く|い)|断線し(?:ます|まし|た|て)|ピンと張|(?<!気を)(?<!胸を)(?<!欲)張(?:ります|りまし|ってしま)|突っ張(?:り|る|っ)|引っ張られ(?:ます|まし|た|る|て)|かさば(?:り|る|っ)|絡ま(?:り|る|っ)|ぐらつ(?:き|く|い)|ガタつ(?:き|く|い)|外れ(?:ます|まし|た|て|やす)|抜け(?:ます|まし|た|て|やす)|倒れ(?:ます|まし|た|る|て|やす)|自立し(?:ません|ない|なかっ)|結露し(?:ます|まし|た|て|やす)|取れ(?:ません|ない|ず)|邪魔にな(?:り|る|っ)|硬(?:い|くて|かった)|固(?:い|くて|かった)|縮(?:み|む|ん)|色落ち|透けやす(?:い|く|かった)|傷(?:み|む|ん)|(?<!泡)(?<!水)切れ(?:ます|まし|やす|てしま)|効(?:きません|かない|かず)|熱くな(?:り|る|っ)|(?:余裕|ゆとり|たるみ)[がはも]?\\s*(?:残ら(?:ない|ず)|残りません|ない|ありません|なく)|ギリギリ|ぎりぎり|パツパツ|ぱつぱつ|カツカツ|かつかつ|垂れ(?:ます|まし|て|る)|届(?:きません|かない|かなかっ|かず)|(?<!気)(?<!時間)短(?:いです|いだ|くて|かった)|遅(?:い|かった|くて)|破裂し|爆発し|吹きこぼれ|(?:何度も|何回も).{0,12}(?:すす|洗|拭|塗)|乾燥し(?:ます|まし|た|て|やす)|つっぱ(?:り|る|っ)|モロモロが出|ポロポロが出|ムラになり(?:ます|まし|た)|ムラにな(?:る|った|って)|(?:乗ら|のら|なじま|馴染ま)(?:ない|なかった|ず|ません|ませんでした)|(?:飲み|のみ|使い|つかい|塗り|ぬり|洗い|あらい|持ち|もち|開け|あけ|出し|だし|溶け|とけ|噛み|かみ|切り|きり|拭き|ふき|見|読み|歩き|着|履き|吸い|押し|入れ|取り|落とし|扱い|あつかい)(?:づら|にく)|[ァ-ヶー一-龠ぁ-ん]{1,8}づら(?:い|かった|くて|さ)|[ァ-ヶー一-龠ぁ-ん]{1,8}にく(?:い|かった|くて|さ)|[一-龠ぁ-んァ-ヶー]{1,10}すぎ(?:ます|まし|た|て|る|な|[。！？!?、，\\s]|$)|滑りやす(?:い|くな)|滑って危な|ピリつ|ヒリヒリ|かゆくな|荒れ(?:ます|まし|た|てしま)|臭いがきつ|匂いがきつ|臭(?:い|くて|かった)|(?:香り|匂い|におい|臭い)[がはも]?(?:苦手|きつ|強すぎ)|壊れ(?:ます|まし|た|て|やす)|詰まり(?:ます|まし|た|やす)|吸(?:わない|いません|わなかっ)|押せ(?:ない|ません|なかっ)|出が悪|液だれ|液漏れ|おすすめ(?:でき(?:ない|ません)|し(?:ない|ません)|いたしません)|推奨(?:でき(?:ない|ません)|し(?:ない|ません))|買わない(?:ほう|方)が|買うべきでは|困り(?:ます|まし)|困(?:った|る)|足り(?:ない|ません|ず|なかっ)|少なすぎ|多すぎ|薄すぎ|濃すぎ|甘すぎ|辛すぎ|固すぎ|硬すぎ|緩すぎ|ゆるすぎ|短すぎ|(?:ベッド|枕).{0,10}短い|長すぎ|重すぎ|高すぎ|合(?:いません|わない|わなかっ|わず)|悪(?:い|かった|くて|く|さ)|最低|最悪|ひどい|酷い|ダメ(?:です|だ|でした|だった|な)|駄目|NG|難点|欠点|弱点|短所|デメリット|ネック|マイナス|不満|不便|不快|不衛生|粗悪|安っぽ|チープ|面倒|めんどう|億劫|おっくう|厄介|やっかい|ストレス|手間|残念|イマイチ|いまいち|中途半端|拍子抜け|物足りな|がっかり|ガッカリ|微妙|失敗した(?!くな)|失敗してしま|失敗しま(?:す|した)|失敗例|悪い例|ダメな例|NG例|後悔(?:しま|した|して)|リピ(?:ート)?(?:は|も)?(?:なし|無し|し(?:ない|ません))|二度と買わ|もう買わ(?:ない|ん)|買わなければよかっ|(?:乾く|乾かす|なじむ|馴染む|浸透する|吸収される|落ち着く|落ちる|すすぐ|溶ける|解凍する|温まる|冷ます)まで.{0,18}(?:かか|待)|(?:時間|手間)がかか|(?:乾き|なじみ|馴染み|浸透|吸収)が遅|(?:すぐ(?:には|に)?|直後は?).{0,18}(?:進め|塗れ|重ねられ|メイクでき|化粧でき|入れられ)(?:ない|ません|ず)|何も(?:塗れ|つけられ|重ねられ)(?:ない|ません|ず)|(?:下地|ファンデ|ファンデーション|メイク(?!前)|次の工程|次のステップ)[はがもをにへ]?.{0,10}(?:塗れ|進め|重ねられ)(?:ない|ません|ず)|入ら(?:ない|ず|なかっ)|入り(?:ません|ませんでした)|水っぽ|油っぽ|べちゃ|ベチャ|ギトギト|パサつ|パサパサ|ボソボソ|固くな|硬くな|生ぬる|ぬるつ|ヌルつ|すすぎ残|(?:汚れ|メイク|化粧|マスカラ|ファンデ|油汚れ|ぬめり|ヌメリ|泡)[がはも]?.{0,10}落ち(?:ません|ない|ず|にく)|別売(?:り)?|干渉することがある|届かないこと|夜しか使え/;
    const POS_RELIEF_SENT_RE = /ベタつかず|ベタつかない|べたつかず|べたつかない|ペタつかず|ペタつかない|よれない|よれず|ヨレない|ヨレず|(?:ノリ|のり)が良|すぐ下地|手放せない|邪魔になら|使いやすい|飲みやすい|洗いやすい|持ちやすい|溶けやすい|助かる|好き|良い|いい|満足|快適|ラク|泡切れ|水切れ|広がり|広がって|ジューシー|パリパリ|パリッと|張らない|断線しにく|温められ|温めるだけ|解凍してから|ぴったり|清潔|洗える|ダマにならない|ダマにならず|結露しない|においが気にならない|さらっと|サラッと|なじみが良|なじみが早|すっとなじ|スッとなじ|伸びが良|伸びがいい|なめらか|濃厚/;
    const POS_NIKUI_SINGLE_RE = /よれにく|ヨレにく|崩れにく|ベタつきにく|べたつきにく|ペタつきにく|断線しにく|シワになりにく|透けにく|乾きにく|乾燥しにく|落ちにく|剥がれにく|滑りにく|傷みにく|疲れにく|結露しにく|気になりにく|つけすぎになりにく|邪魔になりにく|広がりにく|酔いにく|くもりにく|曇りにく|ダマになりにく|絡まりにく|漏れにく|破れにく|折れにく|逃げにく/;
    const ADVERSATIVE_CONCESSION_RE = /^(.*?(?:と思っ(?:た|てい)|と期待し|と聞(?:いた|き)|と書いてあっ|と見(?:た|て)|という口コミ|という声|という評判|と評判|と宣伝|らしい|とのこと|と謳っ|分からな|わからな|試していな|使っていな|未確認|不明)[^。！？!?\\n]{0,14}?(?:けど|けれど|けれども|が|のに|ものの))[、，\\s]*(.+)$/;
    const SKILLET_CANNOT_OMIT_PRED_RE = /(?:なし|無し|抜き)(?:では|だと|の場合|ではうまく).{0,22}(?:焼け(?:ない|ません|ず)|作れ(?:ない|ません)|調理でき(?:ない|ません)|でき(?:ない|ません)|不可|無理|ダメ|駄目|NG|焦げ|こげ|くっつ|張り付|貼り付|破れ|生焼け|パサつ|固くな|硬くな|失敗|美味しくな|おいしくな)|(?:なし|無し|抜き)[はがも]\\s*(?:不可|無理|ダメ|駄目|NG|禁止|厳禁|おすすめしません|推奨しません)|(?:不要|不必要|なし|無し|いらず|要らず)(?:では|じゃ|という?わけでは|という?わけじゃ|とは)(?:ない|ありません|ないです|言え(?:ない|ません)|いえ(?:ない|ません)|限ら(?:ない|ません)|思(?:わない|いません|えない|えません))|(?:いらない|要らない|使わない|入れない|加えない|ひかない|引かない)(?:わけでは|わけじゃ|とは)(?:ない|ありません|言え|いえ|限ら)|(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)(?:ずに?|ないで|なくても|ないまま|なくちゃ|なくては).{0,24}(?:ことは?でき(?:ない|ません)|焼け(?:ない|ません)|作れ(?:ない|ません)|調理でき(?:ない|ません)|不可|無理|ダメ|駄目|NG|いけ(?:ない|ません)|なら(?:ない|ず)|なり(?:ません)|わけ(?:では|じゃ)(?:ない|ありません)|焦げ|こげ|くっつ|張り付|貼り付|破れ|生焼け|パサつ|固くな|硬くな|失敗)|(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)?(?:なければ|なくては|ねば|ないことには).{0,18}(?:いけ(?:ない|ません)|なら(?:ない|ず)|なり(?:ません)|ダメ|駄目|無理|不可|焼け(?:ない|ません)|作れ(?:ない|ません)|焦げ|こげ|くっつ|張り付|貼り付|生焼け|パサつ|固くな|硬くな|失敗)|(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)?ないと(?!き|ころ)(?:.{0,18}(?:いけ(?:ない|ません)|なら(?:ない|ず)|なり(?:ません)|ダメ|駄目|無理|不可|焼け(?:ない|ません)|作れ(?:ない|ません)|調理でき|焦げ|こげ|くっつ|張り付|貼り付|破れ|生焼け|パサつ|固くな|硬くな|失敗)|$|ので|から)/;
    const SKILLET_UNCERTAINTY_VETO_RE = /分か(?:りません|らない)|わか(?:りません|らない)|不明|未確認|試してい(?:ません|ない)|試してな|使って(?:いません|いない)|焼いて(?:いません|いない)|かどうか|(?:でしょうか|ですか|ますか|かな|かしら)[。．？?\\s]*$|[？?]\\s*$|かもしれ|(?:嘘|ウソ|うそ|デマ|間違い|誤り|誇張|事実では|本当では|信用でき)|(?:と聞(?:いた|きまし)|らしい(?:です)?|とのこと(?:です)?|そうで(?:す|した)|と期待し)/;

    function extractAffirmedClause(s) {
      const st = stripNegatedCorrectionSpans(String(s || '').trim());
      const mAdv = st.match(ADVERSATIVE_CONCESSION_RE);
      if (mAdv && /分からな|わからな|試してい|使っていな|未確認|不明|と聞(?:いた|き)|と書いてあっ|という口コミ|という評判|と宣伝|らしい|とのこと|と謳っ|と期待し/.test(mAdv[1])) {
        return mAdv[2].trim();
      }
      return st;
    }

    const GENERAL_ADVERSATIVE_RE = /^(.+?(?:けど|けれど|けれども|ですが|ますが|ものの|とはいえ|(?<!いい)のに|(?:ない|ました|でした|かった)が[、，]|[、，]\\s*(?:ただ|しかし|でも)))[、，\\s]*(.+)$/;
    const SUBORDINATED_POS_TAIL_RE = /^[」』”"）)\\s]*(?:と(?!ころ|き)|って|のか|かどうか|か(?!ら)|からといって|からって|にせよ|にしろ|に越したことはな|なら|たら|れば|のなら|とすれば|としたら|のであれば|であれば|(?:とき|時|こと|日|場合|箇所|部分|人|肌質)も(?:ある|あり|あっ|いる|いま)|どころか|ように(?!なっ|なり)|みたい|よう(?:です|だ|な)|(?:ような)?気が|そう(?:です|だ|で|な)|らし(?:い|く)|はず|わけ|つもり|予定|だろう|でしょう|まい|という|といった|との|(?:のは|のが|のを|ことは|ことが|ことを)(?![^。！？!?\\n]{0,14}(?:助か|嬉し|うれし|良|いい|最高|ありがた|好き|気に入|便利|ラク|楽)))/;
    const QUOTED_POS_DENIAL_TAIL_RE = /^[」』”"]+\\s*(?:[はがも]|なんて|など)/;

    function hasAffirmedUnsubordinatedPositive(text) {
      const posG = new RegExp(POS_RELIEF_SENT_RE.source, 'g');
      const nikG = new RegExp(POS_NIKUI_SINGLE_RE.source, 'g');
      const matches = [];
      let m;
      while ((m = posG.exec(text)) !== null) matches.push(m.index + m[0].length);
      while ((m = nikG.exec(text)) !== null) matches.push(m.index + m[0].length);
      if (!matches.length) return { any: false, affirmed: false };
      for (const endIdx of matches) {
        const tail = text.slice(endIdx);
        const inflectedTail = tail.replace(/^(?:いです|い|かった|かったです|くて|く|ます|ました|ません|ませんでした|ない|なかった|ず|る|た|て|で|だ|です)+/, '');
        if (!SUBORDINATED_POS_TAIL_RE.test(inflectedTail) && !QUOTED_POS_DENIAL_TAIL_RE.test(inflectedTail)) return { any: true, affirmed: true };
      }
      return { any: true, affirmed: false };
    }

    const ALLOWED_CREASE_SUBJECTS = new Set(['ファンデ', 'ファンデーション', 'メイク', 'お化粧', '化粧', 'ベースメイク', 'ベース', '下地', '化粧下地']);
    const ALLOWED_APPAREL_CREASE_SUBJECTS = new Set(['首元', '襟', '襟元', '袖', '生地', 'シルエット']);
    const ALLOWED_NONSTICKY_SUBJECTS = new Set(['肌', 'お肌', '顔', '頬', '表面', '仕上がり', '後肌', '使用感', '塗り心地', 'つけ心地', '使い心地', '液', '中身', 'テクスチャ', 'テクスチャー', 'これ', '本品', '当商品', 'セラム', '美容液', '化粧水', 'ローション', 'パッド', 'トナーパッド', 'クリーム', 'ジェル', 'ミルク', 'オイル', 'バーム']);

    function extractHeadSubject(rawSubj) {
      let s = String(rawSubj || '').replace(/^.*(?:ても|でも|にも|から|ので|たら|れば|前に|後に?|時に?|とき|、|，|\\s)/, '').trim();
      s = s.replace(/^(?:(?:私|わたし|自分|この|その|手持ち|普段|いつも|愛用)の|毎朝|毎日|毎晩|朝|夜|日中|夕方|いつも|普段|全然|まったく|全く|ほとんど|ほぼ|ぜんぜん|やっぱり|やはり|ほんとに|本当に|正直|実際|上から|あとから|後から|塗ったあと|塗った後)+/, '').trim();
      return s;
    }

    function hasMismatchedPredicateSubject(text, targetProduct = '') {
      const normTarget = normFwAlnum(targetProduct).replace(/\\s+/g, '').toLowerCase();
      const isApparel = /シャツ|パンツ|ニット|服|トップス|ワンピ/.test(String(targetProduct || ''));
      const txt = String(text || '');
      if (/(?:アイライン|アイシャドウ|アイメイク|マスカラ|眉毛|まゆげ|眉|リップ|口紅|グロス|チーク|前髪|髪|髪の毛|メガネ|眼鏡|マスク)(?:の|にも|も|が|は)\\s*(?:邪魔になら|(?:ノリ|のり)が良)/.test(txt)) {
        return true;
      }
      for (const cm of txt.matchAll(/([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,22}?)(?:[がは]|(?<![にてで])も)\\s*(?:よれ|ヨレ|崩れ|浮き|にじま|滲ま)(?:ない|ず|にく|ません|なかっ)/g)) {
        const subj = extractHeadSubject(cm[1]);
        if (!subj) continue;
        if (ALLOWED_CREASE_SUBJECTS.has(subj)) continue;
        if (isApparel && ALLOWED_APPAREL_CREASE_SUBJECTS.has(subj)) continue;
        return true;
      }
      for (const sm of txt.matchAll(/([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,22}?)(?:[がは]|(?<![にてで])も)\\s*(?:ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|ベタつきません|べたつきません|ペタつきません|さらっと|サラッと)/g)) {
        const subj = extractHeadSubject(sm[1]);
        if (!subj) continue;
        if (ALLOWED_NONSTICKY_SUBJECTS.has(subj) || (normTarget && normTarget.includes(subj.toLowerCase()))) continue;
        return true;
      }
      return false;
    }

    const PART_ONLY_SCOPE_RE = /(?:フタ|ふた|蓋|キャップ|パッキン|飲み口|ストロー|スリーブ|カバー|ケース|ポーチ|収納袋|外箱|パッケージ|ソーサー|コースター|スプーン|すぷーん|マドラー|お皿|おさら|皿|さら|小皿|受け皿|トレイ|トレー|茶こし|茶漉し|アタッチメント|ノズル|ブラシ|パーツ|部品|付属品)(?:だけ|のみ|しか|ばかり|に限|について|に関して|のお手入れ|の洗い方|の説明|の仕様|の話|の注意)|(?:フタ|ふた|蓋|キャップ|パッキン|飲み口|ストロー|スリーブ|ソーサー|コースター|スプーン|すぷーん|マドラー|お皿|おさら|皿|さら|小皿|受け皿|トレイ|トレー|茶こし|茶漉し|カバー|ケース|ポーチ|収納袋|外箱|箱|パッケージ|梱包|洗濯ネット|ネット|ハンガー|タグ|計量スプーン|シェイカー|スパチュラ|ピンセット|パーツ|部品|付属品)(?:[はがもを]|については?|に関しては?)[、，\\s]*(?:家庭用|業務用)?(?:食洗機|電子レンジ|レンジ|洗濯機|丸洗い|洗え|洗い流|軽量|軽く|軽い|自立)|(?:付属品|別売(?:り)?品?|おまけ|同梱品|(?:付属|別売り?|おまけ|同梱)の[一-龠ぁ-んァ-ヶーA-Za-z0-9\\-]{1,16})(?:[はがもをの]|なら|だと|については?|に関しては?|だけ|のみ|しか|に限|です|だ|[。！？!?、，\\s]|$)|(?:付属|別売り?|おまけ|同梱)[一-龠ぁ-んァ-ヶーA-Za-z0-9\\-]{1,16}(?:[はがもを]|なら|だと|については?|に関しては?|だけ|のみ|しか|に限|です|だ)|(?:食洗機|レンジ|電子レンジ|洗濯機|丸洗い)[^。！？!?\\n]{0,16}(?:なの|できるの|洗えるの|使えるの|対応(?:なの)?)\\s*は\\s*(?:フタ|ふた|蓋|キャップ|パッキン|カバー|ケース|ポーチ|収納袋|ソーサー|コースター|スプーン|すぷーん|マドラー|お皿|おさら|皿|さら|小皿|受け皿|トレイ|トレー|パーツ|部品|付属品|付属の)|本体(?:は|が|も)[^。！？!?\\n]{0,18}(?:不可|非対応|禁止|NG|ダメ|手洗い|(?:洗え|使え|入れられ|温められ)(?:ません|ない|ず))|本体以外/;
    const AFF_BED_LOCUS_RE = /(?:ベッド|枕元|寝室)(?:で(?!は?(?:なく|じゃなく))|の上で|でも|の(?:枕元|上|中)で|のコンセント[がはも]?.{0,18}?(?:遠くても|離れていても|ても|ので|から))|枕から遠く?ても|枕から遠い(?:ので|から)/;
    const AFF_BED_MOVEMENT_RE = /(?:^|[、，\\s]|で|でも|の上で|ても|ので|から)\\s*(?:寝返りを?(?:打っ|うっ)(?:ても|た時[にでもも]?|たとき[にでもも]?)|動いても|ゴロゴロしても)|(?:^|[、，\\s]|で|でも|の上で|ながら)\\s*(?:スマホ|スマートフォン|iPhone|携帯|端末|手元|手|体|身体)を\\s*(?:動かしても|動かした時[にでもも]?|動かしたとき[にでもも]?)|(?:ベッド|枕元|寝室)(?:で|でも|の上で)\\s*動かしても|(?:^|[、，\\s]|で|でも|の上で|ながら)\\s*(?:体の?向き|寝る向き|向き|姿勢|体勢)を\\s*(?:変えても|変えた時[にでもも]?|変えたとき[にでもも]?)/;
    const AFF_CABLE_SLACK_PRED_RE = /(?:^|[、，\\s]|ても|でも|時に?|ときに?|ので|から)\\s*(?:(?:(?:この|本品の)?(?:充電)?(?:コード|ケーブル))(?:が|は|も)\\s*)?(?:ピンと)?(?:張ら(?:ない|ず|なく)|突っ張ら(?:ない|ず|なく)|引っ張られ(?:ない|ず|なく))|(?:^|[、，\\s]|ても|でも|時に?|ときに?|ので|から)\\s*(?:(?:(?:この|本品の)?(?:充電)?(?:コード|ケーブル)(?:の長さ)?|長さ)(?:に|には|の|も)\\s*)?(?:余裕|ゆとり|たるみ)(?:が|も)\\s*(?:あり(?:ます|ました)|ある(?!か|とは|と(?:思|聞|言|書)|わけ|はず|よう|みたい|そう|なら|たら|れば|のに|けど|が)|残(?:り(?:ます|ました)|る(?!か|とは|と(?:思|聞|言|書)|わけ|はず|よう|みたい|そう|なら|たら|れば|のに|けど|が)|って))|(?:^|[、，\\s]|ても|でも|時に?|ときに?|ので|から)\\s*(?:(?:(?:この|本品の)?(?:充電)?(?:コード|ケーブル))(?:が|は|も)|(?:手元|枕元|ベッドの上)(?:まで|に|へ))\\s*(?:(?:余裕|ゆとり)を?もって|しっかり|ちゃんと|十分|らくに|楽に|余裕で)\\s*届(?:き(?:ます|ました)|く(?!か|とは|と(?:思|聞|言|書)|わけ|はず|よう|みたい|そう|なら|たら|れば|のに|けど|が))/;
    const AFF_CABLE_SLACK_MATRIX_RE = new RegExp('(?:' + AFF_CABLE_SLACK_PRED_RE.source + ')\\\\s*(?:です|だ|ね|よ|よね|(?:ところ|の|こと|点)[がもは]\\\\s*(?:好き|良|いい|最高|助か|嬉し|うれし|気に入|便利|快適|ラク|楽)[^。！？!?\\\\n]{0,12}|(?:し|ので|から)[、，\\\\s]*(?:快適|助か|使いやす|良|いい|最高|ラク|楽|ストレスがな|安心)[^。！？!?\\\\n]{0,16})?\\\\s*$');
    const CABLE_ENV_MOD_OR_EXT_VETO_RE = /延長(?:用|の|コード|ケーブル|タップ|アダプタ|コネクタ|し|して|すれ)|(?:コード|ケーブル)を?延長|電源タップ|テーブルタップ|マルチタップ|タコ足|たこ足|変換アダプタ|中継|(?:コンセント|差し込み口|差込口|電源|USBポート)(?:の|から)?\\s*(?:すぐ)?(?:横|隣|近く|そば|傍|真横|真下|目の前|手元)|(?:コンセント|差し込み口|電源|USBポート)が\\s*(?:すぐ)?近(?:い|く)|(?:コンセント|差し込み口|差込口|電源|USBポート)[がはも]?\\s*(?:枕元|ベッド|ヘッドボード|フレーム|サイドテーブル|手元)(?:に|へ|の横に?|の近くに?|のフレームに?|の宮に?)\\s*(?:内蔵|搭載|付属|設置|備え付け|あり|ある|付い|つい)|(?:枕元|ベッド|ヘッドボード|フレーム|サイドテーブル)に\\s*(?:内蔵|搭載|付属|設置|備え付け)?(?:された|の)?\\s*(?:コンセント|差し込み口|電源|USBポート)[がはも]?\\s*(?:内蔵|搭載|あり|ある|付い|つい)?|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|セット|つ)分|(?:合計|総計|トータル)の?長さ|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|つ)(?:を|に|で)?\\s*(?:つない|繋い|つなげ|繋げ|連結|接続|組み合わせ|束ね)|つなぎ合わせ|繋ぎ合わせ|継ぎ足し|(?:別の|他の|もう[1一]本の?)(?:線|コード|ケーブル)を?\\s*(?:足し|つない|繋い|追加)|連結(?:し|して|状態)|(?:コンセント|差し込み口|差込口|電源|充電器|アダプタ|ベッド|枕|机|家具)(?:を|の位置を?|の場所を?)\\s*[^。！？!?\\n]{0,12}(?:移動|移設|増設|変更|近づけ|寄せ|動かし|変え)|位置(?:に|へ|を)\\s*[^。！？!?\\n]{0,16}(?:移動|移設|変更|変え|動かし)|固定(?:し|して|すれ)|クリップで留|ホルダーで留/;
    const PB_NON_DIRECT_OR_INPUT_VETO_RE = /入力(?:端子|専用|のみ|ポート|用)|蓄電|(?:本品|本製品|このバッテリー|当製品|当商品|モバイルバッテリー|バッテリー|予備電池|充電池|本体)(?:を|への?|に|用の?|のみの?|だけの?)\\s*(?:充電|給電|蓄電)|(?:スマホ|スマートフォン|iPhone|携帯|端末|パソコン|PC|Mac|iPad|タブレット|充電器|アダプタ|コンセント)から[^。！？!?\\n]{0,20}(?:充電|給電|蓄電)|(?:充電|給電)(?:されるの|できるの|可能なの|先|対象)は[^。！？!?\\n]{0,20}(?:本品|本製品|本体|バッテリー|予備電池|充電池|イヤホン|パソコン|PC|タブレット|時計|ウォッチ)|ワイヤレス|MagSafe|マグセーフ|Qi|置くだけ|(?:コード|ケーブル)(?:不要|いらず|要らず|なし|無し)なのは|(?:ケーブル|コード)(?:内蔵|一体|付き|付属|を引き出し|を伸ばし|が伸び|が必要|を?使(?:い|う|っ)|で接続|を?挿し)|別途(?:ケーブル|コード)|ポートを?(?:内蔵|搭載)|折りたたみ(?:式|の)?(?:スタンド|ACプラグ|プラグ|傘|かさ|ケース|ポーチ|スマホ|スマートフォン|携帯|バッグ)|スタンド(?:付き|内蔵|一体)|ACプラグ/i;
    const AFF_FOLDING_CONN_NP_RE = /折りたたみ(?:式)?(?:の)?\\s*(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力)?(?:端子|コネクタ)(?!用|カバー|キャップ)|(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力)?(?:端子|コネクタ)が\\s*折りたたみ(?:式)?/i;
    const AFF_DIRECT_PLUG_CONN_NP_RE = /折りたたみ(?:式)?(?:の)?\\s*(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力)?(?:端子|コネクタ)(?!用|カバー|キャップ)|(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力)?(?:端子|コネクタ)が\\s*折りたたみ(?:式)?|直挿し(?:式|型|タイプ)?(?:の)?\\s*(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力)?(?:端子|コネクタ)|(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力)?(?:端子|コネクタ)(?:を|が)\\s*(?:本体に)?(?:内蔵|一体)/i;
    const AFF_DIRECT_PLUG_ACTION_RE = /(?:^|[、，\\s]|で|から|ので|し|て)\\s*(?:(?:スマホ|スマートフォン|iPhone|携帯|端末)(?:に|へ)[、，\\s]*)?(?:直接|そのまま)?挿すだけで[、，\\s]*(?:そのまま)?(?:(?:スマホ|スマートフォン|iPhone|携帯|端末)[をがも]?\\s*)?(?:充電|給電)(?:でき(?:ます|る)|可能|OK)(?!か|とは|わけ|はず)|(?:スマホ|スマートフォン|iPhone|携帯|端末)(?:に|へ)[、，\\s]*直挿し(?:で|でき|可能|対応|充電)|(?:^|[、，\\s]|された|した|で|の)\\s*(?:ケーブル|コード)(?:不要|いらず|要らず|無し|なし)(?!なのは|のは|とは|か|では|じゃ|という)/i;

    function stripSnippetLabelPrefix(line) {
      return String(line || '').replace(/^(?:肯定根拠原文|仕様・観察原文|注意点・制約原文|禁止・非対応条件|口コミ|レビュー|仕様|特徴|説明)\\s*[:：]\\s*/, '').replace(/^[「」\\s　]+|[「」\\s　]+$/g, '');
    }

    function hasBoundDirectPlugPowerbank(sents, fullRawText = '') {
      const joinedUsable = sents.join('\\n');
      const fullBlob = String(fullRawText || '') + '\\n' + joinedUsable;
      if (PB_NON_DIRECT_OR_INPUT_VETO_RE.test(fullBlob) || PART_ONLY_SCOPE_RE.test(fullBlob)) return { ok: false, isFolding: false };
      const allowedPhoneTargets = new Set(['スマホ', 'スマートフォン', 'iphone', '携帯', 'スマホ本体', 'スマートフォン本体', 'iphone本体', '携帯本体']);
      for (const pm of fullBlob.matchAll(/([一-龠ぁ-んァ-ヶーA-Za-z0-9\\-]{1,20})(?:に|へ)[、，\\s]*(?:直接|そのまま)?(?:挿|差し込|接続し)/g)) {
        const pt = pm[1].replace(/^.*(?:で|から|ので|ても|、|，|\\s)/, '').trim().toLowerCase();
        if (pt && !allowedPhoneTargets.has(pt)) return { ok: false, isFolding: false };
      }
      for (const rm of fullBlob.matchAll(/(?:充電されるの|給電されるの|充電できるの|給電できるの|充電可能なの|充電先|給電先|充電対象|給電対象|差し込む先|挿す先|接続先)は[、，\\s]*([一-龠ぁ-んァ-ヶーA-Za-z0-9\\-]{1,24})|([一-龠ぁ-んァ-ヶーA-Za-z0-9\\-]{1,20})(?:への|用の)\\s*(?:充電|給電)/g)) {
        const rt = String(rm[1] || rm[2] || '').trim().replace(/(?:です|だ|でした)$/, '').trim().toLowerCase();
        if (rt && !allowedPhoneTargets.has(rt)) return { ok: false, isFolding: false };
      }
      const pbPureSpecRe = /^(?:(?:価格|定価|税込|容量|重さ|重量|出力)\\s*[:：]?\\s*)?(?:(?:税込\\s*)?[0-9０-９,，.]+\\s*(?:円(?:\\s*[（(]税込[)）])?|mAh|mah|g|Wh|W)[\\s　\\/／・]*)+$/i;
      const pbConnBuiltinSentRe = /^(?:折りたたみ(?:式)?(?:の)?|直挿し(?:式|型|タイプ)?(?:の)?)\\s*(?:(?:USB(?:[\\s\\-]*Type)?[\\s\\-]*C|Type[\\s\\-]*C|Lightning|ライトニング)[\\s\\-]*)?(?:出力(?:用)?)?(?:端子|コネクタ)(?:を|が)\\s*(?:本体に)?(?:内蔵|一体(?:化)?|搭載)(?:された|した|の)?(?:\\s*(?:コード|ケーブル)(?:不要|いらず|要らず|なし|無し)の\\s*(?:小型)?モバイルバッテリー|しています|です|だ)?$/i;
      const pbPlugChargeSentRe = /^(?:(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:に|へ)[、，\\s]*)?(?:直接|そのまま)?挿すだけで[、，\\s]*(?:そのまま)?(?:(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:を|に|へ)\\s*)?(?:充電|給電)(?:できます|できる|可能です|可能|OK(?:です)?)$/i;
      const pbPhoneTargetSentRe = /^(?:(?:充電されるの|給電されるの|充電できるの|給電できるの|充電先|給電先|充電対象|給電対象|差し込む先|挿す先|接続先)は[、，\\s]*(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:です|だ)|(?:スマホ|スマートフォン|iPhone|携帯)(?:本体)?(?:への|に|を)\\s*(?:充電|給電)(?:する(?:ため)?の?(?:もの|仕様|専用)?|専用|用)(?:です|だ))$/i;
      const pbBagSentRe = /^(?:小さい|小さめの|ミニ)?(?:バッグ|カバン|ポーチ)にも?(?:すっきり)?(?:入る|入ります|収まる|収まります|入れやすい(?:です)?)$/;
      const pbThickCaseCaveatSentRe = /^(?:極端に)?厚い(?:スマホ)?ケース(?:だと|では|の場合)[、，\\s]*端子が(?:干渉|当た|届かない)[^。！？!?\\n]{0,30}$/;
      for (const rawLine of rejoinIncompleteRetractionSentsJs(fullBlob.split(/[。！？!?\\n\\r]+/).map((x) => stripSnippetLabelPrefix(x)).filter(Boolean))) {
        const st = stripNegatedCorrectionSpans(rawLine);
        if (!st) continue;
        if (isPurePriceCapOnlyMetaSentenceJs(st) || isPureTruthAssuranceSentenceJs(st)) continue;
        if (EC_SPAM_RE.test(st) && !NEG_COMPLAINT_SENT_RE.test(st) && !PROHIB_SENT_RE.test(st)) continue;
        const stNorm = normCapNumericStrJs(st);
        if (!(pbPureSpecRe.test(stNorm) || pbConnBuiltinSentRe.test(st) || pbPlugChargeSentRe.test(st) || pbPhoneTargetSentRe.test(st) || pbBagSentRe.test(st) || pbThickCaseCaveatSentRe.test(st))) {
          return { ok: false, isFolding: false };
        }
      }
      const isFolding = AFF_FOLDING_CONN_NP_RE.test(joinedUsable);
      if (fullBlob.includes('折りたたみ') && !isFolding) return { ok: false, isFolding: false };
      if (AFF_DIRECT_PLUG_CONN_NP_RE.test(joinedUsable) && AFF_DIRECT_PLUG_ACTION_RE.test(joinedUsable)) {
        return { ok: true, isFolding };
      }
      return { ok: false, isFolding: false };
    }

    function hasNonTargetMugApplianceSubject(sents, fullRawText = '') {
      const fullBlob = String(fullRawText || '') + '\\n' + sents.join('\\n');
      if (PART_ONLY_SCOPE_RE.test(fullBlob)) return true;
      const appPat = /(?:家庭用|業務用の?)?\\s*(?:食洗機|食器洗い乾燥機|電子レンジ|レンジ|丸洗い)(?:で(?:も|そのまま)?|に(?:も|そのまま)?|[・\\/／とやも])?/g;
      const predPat = /そのまま|洗え(?:ます|る|て)|洗浄でき(?:ます|る)|使え(?:ます|る|て)|使用(?:でき(?:ます|る)|可能(?:です)?|可(?:です)?|OK(?:です)?)|入れられ(?:ます|る)|入(?:り(?:ます)|る高さ(?:です)?|る)|温められ(?:ます|る)|温め可能(?:です)?|加熱でき(?:ます|る)|対応(?:し(?:てい(?:ます|る)|ます)|してい(?:ます|る)|可能(?:です)?|品(?:です)?|です)?|OK(?:です)?|可(?:です)?|持ち手(?:に|が|も)?(?:指が[3三３]本入(?:っ|る|り)(?:て)?|(?:握り|持ち)やす(?:い|く|くて))|洗いやす(?:い|く|くて)(?:し)?/g;
      const allowedResidualRe = /^(?:(?:毎日|普段(?:から)?)\\s*)?(?:(?:(?:この|本|当)?(?:白い|黒い|陶器の?)?(?:(?:マグカップ|マグ|カップ|コップ)(?:本体)?|本体|本品|当商品|この商品|商品|これ|器))(?:は|が|も|を|なら|でも|については|に関しては)?\\s*)?$/;
      const mugGripOrWashSentRe = /^(?:(?:この|本品の)?(?:白い|黒い|陶器の?)?(?:(?:マグカップ|マグ|カップ|コップ)(?:本体)?|本体|本品|これ)(?:は|の|も)\\s*)?(?:持ち手(?:が|は|も)\\s*(?:握りやすい|持ちやすい)(?:です|だ)?|持ち手に指が[3三３]本入(?:って|り)[、，\\s]*(?:洗いやすい|握りやすい|持ちやすい)?(?:です|だ)?|(?:すっきり)?洗いやすい(?:です|だ)?)$/;
      const mugSelfTopicOrSpecRe = /^(?:(?:【公式】\\s*)?(?:白い|黒い|陶器の?)?\\s*(?:マグカップ|マグ|カップ)\\s*(?:(?:[1-9][0-9]{0,4}(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:ml|mL|L))?(?:\\s*送料無料)?(?:\\s*税込\\s*[1-9][0-9,，]+\\s*円)?|(?:満水容量|実用容量|実容量|適正容量|定格容量|実質容量|内容量|容量)?\\s*(?:[はが:：＝=]\\s*)?(?:[1-9][0-9]{0,4}(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:ml|mL|L)(?:です|だ)?|(?:価格|税込)?\\s*(?:[はが:：＝=]\\s*)?[1-9][0-9,，]+\\s*円(?:\\s*[（(]税込[)）])?(?:です|だ)?|(?:対象|洗浄対象)は[、，\\s]*(?:この)?(?:マグカップ|マグ)(?:本体)?(?:です|だ)|(?:この)?(?:マグカップ|マグ)(?:本体)?(?:について|のお手入れ(?:方法)?|の説明)(?:です|だ)?)$/;
      for (const rawLine of rejoinIncompleteRetractionSentsJs(fullBlob.split(/[。！？!?\\n\\r]+/).map((x) => stripSnippetLabelPrefix(x)).filter(Boolean))) {
        const st = stripNegatedCorrectionSpans(rawLine);
        if (!st) continue;
        if (isPurePriceCapOnlyMetaSentenceJs(st) || isPureTruthAssuranceSentenceJs(st)) continue;
        if (EC_SPAM_RE.test(st) && !PART_ONLY_SCOPE_RE.test(st) && !NEG_COMPLAINT_SENT_RE.test(st) && !PROHIB_SENT_RE.test(st)) continue;
        if (/食洗機|食器洗い乾燥機|電子レンジ|レンジ|丸洗い/.test(st)) {
          let rem = st.replace(appPat, ' ').replace(predPat, ' ').replace(/[、，\\s・\\/／]+/g, '');
          if (!allowedResidualRe.test(rem)) return true;
        } else if (!(mugGripOrWashSentRe.test(st) || mugSelfTopicOrSpecRe.test(normCapNumericStrJs(st)))) {
          return true;
        }
      }
      return false;
    }
    const NON_BED_SLACK_DOMAIN_RE = /バッテリー|電池|残量|充電残量|声|音声|音|アラーム|電波|Wi-?Fi|ワイファイ|通信|回線|無線|Bluetooth|光|明かり|照明|風|エアコン|香り|匂い|予算|金額|価格|値段|お財布|財布|時間|気持ち|心|体力|容量|メモリ|ストレージ|電力|出力|ワット|机|デスク|テーブル|床|フロア|リビング|ソファ|車|車内|車載|後部座席|職場|オフィス|カバン|バッグ|ポーチ|収納|スペース|場所|広さ|幅|奥行き|高さ|サイズ|大きさ|重さ|数|口数|ポート|在庫|納期|日程|期間|シーツ|布団|毛布|マットレス/;
    const AFF_THAW_PLATE_ACTION_RE = /お皿に(?:(?:出し|盛っ|移し)(?:ます|て(?:から|食べ|お召し上がり|ください|下さい)?)|(?:出す|盛る|移す)だけ(?:です|だ)?)/;
    const AFF_THAW_SLICE_ACTION_RE = /切り分け(?:ます|て(?:から|食べ|お皿|出し|盛っ|お召し上がり|ください|下さい)?|られ(?:ます|る)|るだけ(?:です|だ)?)/;
    const THAW_EXTRA_STEP_OR_COOK_VETO_RE = /[0-9０-９]+\\s*(?:分|秒)|した後に?|したあと|その後|そのあと|解凍後|次に|続いて|さらに|追加で|してから.{0,18}(?:置|休ま|温め|焼|加熱|冷や|湯煎|湯せん)|オーブン|トースター|電子レンジ|レンジ|フライパン|鍋|湯煎|湯せん|ボイル|加熱|温め|焼(?:き|い|く|け)|蒸し|揚げ|煮|炙り|バーナー|解凍(?:しな|せず|不要|禁止|する必要)|そのまま食べ(?:ないで|るのは禁止|られません|られない)|使いません|使わず|出さず|出さない|移さず|移さない|盛らず|盛らない|切り分けず|切り分けない|容器から直接|限定|半ホール|1カット|一切れ|半分(?:のサイズ|の量)/;

    const CABLE_PURE_SPEC_SENT_RE = /^(?:(?:長さ(?:は|が)?\\s*)?(?:[1-9][0-9]{1,2}\\s*(?:cm|センチ)|(?:[1-9](?:\\.[0-9]+)?|0\\.[1-9][0-9]*)\\s*(?:m|メートル))(?:ある|の|です|だ)?(?:\\s*(?:ナイロン(?:素材|製)?|シリコン(?:素材|製)?|編み込み(?:式)?|メッシュ編み?)(?:の)?(?:\\s*(?:USB(?:-?C)?[\\s\\-]*)?(?:充電)?(?:ケーブル|コード))?(?:です|だ)?)?|(?:ナイロン|シリコン|編み込み)(?:素材|製|式)?\\s*(?:の\\s*)?(?:[1-9][0-9]{1,2}\\s*(?:cm|センチ)|(?:[1-9](?:\\.[0-9]+)?|0\\.[1-9][0-9]*)\\s*(?:m|メートル))(?:です|だ)?|(?:素材|材質)(?:は|が)\\s*(?:ナイロン(?:素材|製)?|シリコン(?:素材|製)?|編み込み(?:式)?)(?:です|だ)?|(?:マグネット|磁力|磁石)(?:は|には)?\\s*(?:非対応|入っていません|入っておりません|不使用|なし)(?:です|だ)?|断線しにくい(?:作り|設計|です|だ)?|(?:デスク|机)(?:周り|の上)?で(?:使って|使用して)(?:います|ます)|(?:価格|税込)\\s*[0-9０-９,，]+\\s*円(?:\\s*[（(]税込[)）])?)$/i;
    const CABLE_SINGLE_UNIT_OR_WALL_SENT_RE = /^(?:(?:本品|この(?:ケーブル|コード)|これ)?\\s*(?:1本|１本|一本)(?:だけ|のみ)?で\\s*(?:使って|使用して|つないで|繋いで|接続して)(?:います|いる|ます)|(?:1本|１本|一本)(?:あたり|分)?の長さ(?:は[1-9０-９](?:\\.[0-9０-９])?\\s*(?:m|メートル))?(?:です|だ)|延長(?:コード|ケーブル)は(?:使っていません|使用していません|不要です)|壁のコンセントに(?:挿して|つないで|繋いで|接続して)(?:います|ます)|コンセントは壁にあります)$/;

    function isPureCableSpecDocument(fullRawText, allowShortBedCaveat = false) {
      const txt = String(fullRawText || '');
      if (CABLE_ENV_MOD_OR_EXT_VETO_RE.test(txt) || PART_ONLY_SCOPE_RE.test(txt)) return false;
      const shortBedRe = /^ベッド(?:の枕元|周り)?には短すぎ(?:ました|た)$/;
      let seenAny = false;
      for (const rawLine of rejoinIncompleteRetractionSentsJs(txt.split(/[。！？!?\\n\\r]+/).map((x) => stripSnippetLabelPrefix(x)).filter(Boolean))) {
        const st = stripNegatedCorrectionSpans(rawLine);
        if (!st) continue;
        if (isPureTruthAssuranceSentenceJs(st) || (!st.includes('長さ') && !st.includes('サイズ') && !st.includes('寸法') && isPurePriceCapOnlyMetaSentenceJs(st))) continue;
        if (EC_SPAM_RE.test(st) && !PART_ONLY_SCOPE_RE.test(st) && !NEG_COMPLAINT_SENT_RE.test(st)) continue;
        seenAny = true;
        if (CABLE_PURE_SPEC_SENT_RE.test(normCapNumericStrJs(st)) || CABLE_SINGLE_UNIT_OR_WALL_SENT_RE.test(st)) continue;
        if (allowShortBedCaveat && shortBedRe.test(st)) continue;
        return false;
      }
      return seenAny;
    }

    function hasBoundBedroomCableSlack(sents, fullRawText = '') {
      const fullBlob = String(fullRawText || '') + '\\n' + sents.join('\\n');
      if (CABLE_ENV_MOD_OR_EXT_VETO_RE.test(fullBlob) || PART_ONLY_SCOPE_RE.test(fullBlob)) return false;
      const negBedCondRe = /(?:ベッド|枕元|枕|寝室)\\s*(?:以外|の外|から(?:離れ|降り|出)|を(?:離れ|出)|では(?:なく|じゃなく)|じゃなく)|動かさ(?:なければ|ないと|ない限り|ずに?|ないで)|動か(?:なければ|ないと|ない限り|ずに?|ないで)|寝返りを?(?:打た|うた)(?:なければ|ないと|ずに?|ないで)|引っ張ら(?:なければ|ないと)/;
      const allowedMoveObj = new Set(['スマホ', 'スマートフォン', 'iphone', '携帯', '端末', '手元', '手', '体', '身体']);
      const allowedChangeObj = new Set(['向き', '体の向き', '身体の向き', '寝る向き', '姿勢', '体勢']);
      const allowedCableNp = new Set(['コード', 'ケーブル', '充電コード', '充電ケーブル', 'このコード', 'このケーブル', '本品のコード', '本品のケーブル', 'コードの長さ', 'ケーブルの長さ', '長さ']);
      const isValidBedSlackSent = (s) => {
        if (NON_BED_SLACK_DOMAIN_RE.test(s) || negBedCondRe.test(s) || CABLE_ENV_MOD_OR_EXT_VETO_RE.test(s)) return false;
        if (/の[、，\\s]*(?:コード|ケーブル|長さ)/.test(s) && !/(?:本品|充電コード|充電ケーブル|(?<![一-龠ァ-ヶーA-Za-z0-9])コード|(?<![一-龠ァ-ヶーA-Za-z0-9])ケーブル)の[、，\\s]*(?:コード|ケーブル|長さ)/.test(s)) return false;
        for (const om of s.matchAll(/([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,14})を\\s*動かして/g)) {
          const obj = om[1].replace(/^.*(?:で|でも|から|ので|ても|、|，|\\s)/, '').trim().toLowerCase();
          if (obj && !allowedMoveObj.has(obj)) return false;
        }
        for (const cm of s.matchAll(/([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,14})を\\s*変えて/g)) {
          const cobj = cm[1].replace(/^.*(?:で|でも|から|ので|ても|、|，|\\s)/, '').trim();
          if (cobj && !allowedChangeObj.has(cobj)) return false;
        }
        const mNiha = s.match(/([一-龠ァ-ヶーA-Za-z0-9\\-]+(?:の[一-龠ァ-ヶーA-Za-z0-9\\-]+)*)(?:には|に|は|の)[、，\\s]*(?:余裕|ゆとり|たるみ)/);
        if (mNiha && !allowedCableNp.has(mNiha[1])) return false;
        const mHara = s.match(/([一-龠ァ-ヶーA-Za-z0-9\\-]+(?:の[一-龠ァ-ヶーA-Za-z0-9\\-]+)*)[がはも][、，\\s]*(?:ピンと)?(?:張ら|突っ張ら|引っ張られ)/);
        if (mHara && !allowedCableNp.has(mHara[1])) return false;
        return AFF_BED_LOCUS_RE.test(s) && AFF_BED_MOVEMENT_RE.test(s) && AFF_CABLE_SLACK_MATRIX_RE.test(s);
      };
      if (!sents.some((s) => isValidBedSlackSent(s))) return false;
      for (const rawLine of rejoinIncompleteRetractionSentsJs(fullBlob.split(/[。！？!?\\n\\r]+/).map((x) => stripSnippetLabelPrefix(x)).filter(Boolean))) {
        const st = stripNegatedCorrectionSpans(rawLine);
        if (!st) continue;
        if (isPureTruthAssuranceSentenceJs(st) || (!st.includes('長さ') && !st.includes('サイズ') && !st.includes('寸法') && isPurePriceCapOnlyMetaSentenceJs(st))) continue;
        if (EC_SPAM_RE.test(st) && !PART_ONLY_SCOPE_RE.test(st) && !NEG_COMPLAINT_SENT_RE.test(st)) continue;
        if (!(isValidBedSlackSent(st) || CABLE_PURE_SPEC_SENT_RE.test(normCapNumericStrJs(st)) || CABLE_SINGLE_UNIT_OR_WALL_SENT_RE.test(st))) return false;
      }
      return true;
    }

    function isPureTruthAssuranceSentenceJs(st) {
      const rawS = String(st || '').trim();
      if (!rawS || COOKING_WO_ANY_RE.test(rawS) || EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(rawS) || PART_ONLY_SCOPE_RE.test(rawS) || THIRD_PERSON_EXPERIENCER_RE.test(rawS)) {
        return false;
      }
      const normSt = normalizeKvOrBracketRetractionSegJs(rawS);
      if (!normSt || hasRealPriceOrMeasQtyJs(normSt) || /[（(【［\\[「『〈《]/.test(normSt) || /[0-9０-９]/.test(normSt.replace(/[1-9１-９]+\\s*(?:つ|個|件|項目|箇所|点)/g, '')) || NON_TARGET_REFERENT_RE.test(normSt) || EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(normSt) || PART_ONLY_SCOPE_RE.test(normSt) || THIRD_PERSON_EXPERIENCER_RE.test(normSt)) {
        return false;
      }
      const segs = segmentSharedPredicateClausesJs(normSt);
      if (!segs.length) return false;
      for (const cl of segs) {
        const [sc] = classifyClaimRetractionScopeJs(cl);
        if (sc !== 'none') return false;
        if (!isTruthAssuranceClauseJs(cl)) return false;
      }
      return true;
    }

    function isPurePriceCapOnlyMetaSentenceJs(st) {
      const rawS = String(st || '').trim();
      if (!rawS || COOKING_WO_ANY_RE.test(rawS) || EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(rawS) || PART_ONLY_SCOPE_RE.test(rawS) || THIRD_PERSON_EXPERIENCER_RE.test(rawS)) {
        return false;
      }
      const normSt = normalizeKvOrBracketRetractionSegJs(rawS);
      if (!normSt || hasRealPriceOrMeasQtyJs(normSt) || /[（(【［\\[「『〈《]/.test(normSt) || /[0-9０-９]/.test(normSt.replace(/[1-9１-９]+\\s*(?:つ|個|件|項目|箇所|点)/g, '')) || NON_TARGET_REFERENT_RE.test(normSt.replace(/(?:旧|従来)(?:価格|容量)/g, '')) || EXPERIENTIAL_NON_SPEC_SUBJ_RE.test(normSt) || PART_ONLY_SCOPE_RE.test(normSt) || THIRD_PERSON_EXPERIENCER_RE.test(normSt)) {
        return false;
      }
      const segs = segmentSharedPredicateClausesJs(normSt);
      if (!segs.length) return false;
      let sawPc = false;
      for (const cl of segs) {
        const [sc] = classifyClaimRetractionScopeJs(cl);
        if (sc === 'price_cap_only') {
          sawPc = true;
          continue;
        }
        const uCl = unwrapClaimDiscourseClauseJs(cl);
        const uCore = uCl.replace(/(?:ですが|だけど|だけれど|けれど|けれども|ものの|とはいえ|が|けど|(?<!な)し)\\s*$/, '').trim();
        if (uCore && (TRIVIAL_DISCOURSE_HEADING_RE.test(uCore) || META_DISCOURSE_NON_CLAIM_CLAUSE_RE.test(uCore) || isTruthAssuranceClauseJs(uCore))) {
          continue;
        }
        return false;
      }
      return sawPc;
    }

    function classifySentencePolarity(s, targetProduct = '') {
      const st = String(s || '').trim();
      if (isPurePriceCapOnlyMetaSentenceJs(st) || isPureTruthAssuranceSentenceJs(st)) return 'fact';
      if (META_IGNORANCE_RE.test(st) || hasForeignNamedSubject(st, targetProduct) || hasMismatchedPredicateSubject(st, targetProduct) || THIRD_PERSON_EXPERIENCER_RE.test(st) || SINGLE_OR_CONDITIONAL_TRIAL_RE.test(st) || PART_ONLY_SCOPE_RE.test(st)) {
        return 'neg';
      }
      const mAdv = st.match(ADVERSATIVE_CONCESSION_RE);
      const target = mAdv ? mAdv[2].trim() : st;
      if (META_IGNORANCE_RE.test(target) || hasForeignNamedSubject(target, targetProduct) || hasMismatchedPredicateSubject(target, targetProduct) || THIRD_PERSON_EXPERIENCER_RE.test(target) || SINGLE_OR_CONDITIONAL_TRIAL_RE.test(target) || PART_ONLY_SCOPE_RE.test(target)) {
        return 'neg';
      }
      if (/加水|お水|(?<!化粧)水|お湯|熱湯|油/.test(target) && SKILLET_CANNOT_OMIT_PRED_RE.test(target) && !SKILLET_UNCERTAINTY_VETO_RE.test(target)) {
        return 'fact';
      }
      if (COOKING_WO_ANY_RE.test(target) && /(?:入れ|加え|足さ|注が|ひか|引か|使わ)ないで(?:ください|下さい)?/.test(target) && !/[0-9０-９一二三]/.test(target) && !SKILLET_UNCERTAINTY_VETO_RE.test(target)) {
        return 'fact';
      }
      const targetCorr = stripNegatedCorrectionSpans(target);
      const targetClean = targetCorr.replace(POSITIVE_NIKUI_RE, '').replace(NEGATED_DEFECT_RELIEF_RE, '');
      if (HEDGED_DENIAL_SENT_RE.test(target) || HEDGED_DENIAL_SENT_RE.test(targetCorr) || NEG_COMPLAINT_SENT_RE.test(targetClean)) return 'neg';
      if (!mAdv) {
        const mGenAdv = targetCorr.match(GENERAL_ADVERSATIVE_RE);
        if (mGenAdv) {
          const clA = mGenAdv[1].trim();
          const clB = mGenAdv[2].trim();
          const clBClean = clB.replace(POSITIVE_NIKUI_RE, '').replace(NEGATED_DEFECT_RELIEF_RE, '');
          if (HEDGED_DENIAL_SENT_RE.test(clB) || NEG_COMPLAINT_SENT_RE.test(clBClean) || PROHIB_SENT_RE.test(clB)) return 'neg';
          const posA = hasAffirmedUnsubordinatedPositive(clA);
          const posB = hasAffirmedUnsubordinatedPositive(clB);
          if (posA.any && !posB.affirmed) return 'neg';
        }
      }
      if (PROHIB_SENT_RE.test(targetCorr)) return 'prohib';
      const posCheck = hasAffirmedUnsubordinatedPositive(targetCorr);
      if (posCheck.any) return posCheck.affirmed ? 'pos' : 'neg';
      return mAdv ? 'neg' : 'fact';
    }

    const COOKING_WATER_TOK_SRC = '(?:お水|水道水|加水量?|お湯|熱湯|(?<![一-龠ァ-ヶーA-Za-z0-9])(?<!しお)(?<!さとう)水(?!餃子|溶き|洗い|拭き|切り|気|分|滴))';
    const COOKING_OIL_TOK_SRC = '(?:(?:サラダ|ごま|ゴマ|胡麻|オリーブ|キャノーラ|米|こめ|菜種|なたね|食用)油|(?<![一-龠ァ-ヶーA-Za-z0-9])(?<!しょう)(?<!ねぎ)(?<!にら)(?<!まー)(?<!らー)油)';
    const COOKING_WATER_TOK_RE = new RegExp(COOKING_WATER_TOK_SRC);
    const COOKING_OIL_TOK_RE = new RegExp(COOKING_OIL_TOK_SRC);
    const COOKING_WO_ANY_RE = new RegExp(COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC);

    function splitDualEntitySkilletClause(cl) {
      const coordNpRe = new RegExp('(?:' + COOKING_WATER_TOK_SRC + '(?:\\\\s*(?:[0-9０-９]+\\\\s*と\\\\s*[0-9０-９]+[\\\\/／][0-9０-９]+|[0-9０-９]+(?:\\\\.[0-9０-９]+|[\\\\/／][0-9０-９]+)?)\\\\s*(?:ml|mL|cc|カップ))?|' + COOKING_OIL_TOK_SRC + '(?:\\\\s*(?:大さじ|小さじ)\\\\s*(?:[0-9０-９]+\\\\s*と\\\\s*[0-9０-９]+[\\\\/／][0-9０-９]+|[0-9０-９一二三]+(?:\\\\.[0-9０-９]+|[\\\\/／][0-9０-９]+)?)\\\\s*杯?)?)\\\\s*(?:[と・やも]|および|及び|だけでなく|ばかりでなく|のみならず|はもちろん|と同様(?:に)?|と同じく)\\\\s*(?:' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + ')');
      if (coordNpRe.test(cl)) return [cl];
      const entRe = new RegExp('(' + COOKING_WATER_TOK_SRC + ')|(' + COOKING_OIL_TOK_SRC + ')', 'g');
      const mentions = [];
      let em;
      while ((em = entRe.exec(cl)) !== null) {
        mentions.push({ pos: em.index, kind: em[1] ? 'w' : 'o' });
      }
      const kinds = new Set(mentions.map((x) => x.kind));
      if (mentions.length < 2 || kinds.size < 2) return [cl];
      const cuts = [0];
      let prevKind = mentions[0].kind;
      for (let i = 1; i < mentions.length; i++) {
        if (mentions[i].kind !== prevKind && mentions[i].pos > cuts[cuts.length - 1]) {
          cuts.push(mentions[i].pos);
          prevKind = mentions[i].kind;
        }
      }
      cuts.push(cl.length);
      const out = [];
      for (let i = 0; i < cuts.length - 1; i++) {
        const piece = cl.slice(cuts[i], cuts[i + 1]).trim();
        if (piece) out.push(piece);
      }
      return out;
    }

    function parseSkilletWaterOilRules(text) {
      const rawEv = String(text || '');
      const ev = stripNegatedCorrectionSpans(rawEv).replace(/([0-9０-９])\\s*[\\/／]\\s*([0-9０-９])/g, '$1/$2');
      const hasAnyCookingOrCondimentRe = new RegExp(COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + '|醤油|しょう油|しょうゆ|正油|ねぎ油|にら油|まー油|らー油|ラー油|辣油|香味油|しお水|さとう水');
      if (!hasAnyCookingOrCondimentRe.test(ev)) {
        return { ambiguous: false, needsWater: false, waterFree: false, needsOil: false, oilFree: false, wWord: 'お水', oWord: '油' };
      }
      const numQSrc = '(?:[0-9０-９]+\\\\s*と\\\\s*[0-9０-９]+[\\\\/／][0-9０-９]+|[0-9０-９]+(?:\\\\.[0-9０-９]+|[\\\\/／][0-9０-９]+)?|[一二三])';
      const qtyProhibRe = new RegExp('(?:' + COOKING_WATER_TOK_SRC + '[をがはも]?\\\\s*' + numQSrc + '\\\\s*(?:ml|mL|cc|カップ半|カップ)|' + numQSrc + '\\\\s*(?:ml|mL|cc|カップ半|カップ)の?' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + '[をがはも]?\\\\s*(?:大さじ|小さじ)\\\\s*' + numQSrc + '\\\\s*(?:杯半|杯)?|(?:大さじ|小さじ)\\\\s*' + numQSrc + '\\\\s*(?:杯半|杯)?の?' + COOKING_OIL_TOK_SRC + ')[^。！？!?\\\\n、，]{0,12}(?:入れ|加え|足さ|注が|ひか|引か|使わ)?(?:ないで|ず|ません|不要|禁止|NG|ダメ|おやめ|避けて)');
      const qtyRevOrRangeRe = new RegExp('変更|訂正|修正|誤り|間違い|無視|撤回|取り消|取消|忘れ|破棄|旧仕様|新仕様|旧商品|旧モデル|前モデル|従来品|以前の|昔の|去年|昨年|一昨年|先月|過去|当時|他社|別の|または|もしくは|あるいは|の間で|調整|お好みで|(?:これ|それ|あれ|以上|上記|先ほど|今)(?:の説明|の手順|の文)?は[^。！？!?\\\\n]{0,28}(?:レシピ|作り方|焼き方|分量|ときの量|時の量|場合の量|説明|話|例)|足り(?:ない|ません|ず|なかっ)|[ぁ-ん一-龠]{1,6}すぎ(?!な|ず|たくな|になりにく)|べちゃ|ベチャ|水っぽ|油っぽ|ギトギト|(?:' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + '|大さじ|小さじ)[をがはも]?\\\\s*[0-9０-９一二三.]+\\\\s*(?:ml|mL|cc|カップ|杯)?\\\\s*(?:[〜~～\\\\-－–—―]|から|か)\\\\s*(?:' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + '|大さじ|小さじ)?\\\\s*[0-9０-９一二三.]+|[0-9０-９一二三.]+\\\\s*(?:ml|mL|cc|カップ|杯)?\\\\s*(?:[〜~～\\\\-－–—―]|から|か)\\\\s*(?:' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + '|大さじ|小さじ)?\\\\s*[0-9０-９一二三.]+\\\\s*(?:ml|mL|cc|カップ|杯)');
      const qtyInexactModRe = new RegExp('[\\\\u00bc-\\\\u00be\\\\u2150-\\\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄∕÷⧸╱⟋➗]|[0-9０-９一二三]\\\\s*[:：∶]\\\\s*[0-9０-９一二三]\\\\s*(?:杯|カップ|ml|mL|cc)|半分|半量|(?:大さじ|小さじ|' + COOKING_WATER_TOK_SRC + ')[をがはも]?\\\\s*半|(?:ml|mL|cc)\\\\s*半|[0-9０-９一二三]\\\\s*半(?!分)|[0-9０-９一二三四五六七八九十]+\\\\s*(?:回|度)|ずつ|(?:あたり|当たり|につき|ごとに|毎に)|(?:と|や|プラス|＋|\\\\+)\\\\s*(?:少々|少し|ちょい|ちょっと|ひとつまみ|数滴|適量|お好み|アルファ|α)|に満た(?:ない|ず)|に届か(?:ない|ず)|を?(?:超え|越え|上回|下回)|(?:抑え|とどめ|留め|制限|控え)|[0-9０-９一二三]\\\\s*(?:ml|mL|cc|カップ半|カップ|杯半|杯)?\\\\s*(?:弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|見当|近く|余り|あまり|ちょっと|ちょい|少し|少々|プラス|まで(?:に|です|にして|と)|より\\\\s*(?:少な|多|控え|減ら|増や))|(?:約|およそ|大体|だいたい|最大|最小|最低|上限|下限|少なくとも|せいぜい|多くても|少なくても|たかだか)(?:で|でも|は|も)?\\\\s*(?:' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + '|大さじ|小さじ)?\\\\s*[0-9０-９一二三]|[0-9０-９一二三四五六七八九十]+\\\\s*分の\\\\s*[0-9０-９一二三四五六七八九]|(?:杯|カップ|ml|mL|cc)の\\\\s*(?:[0-9０-９一二三]+|[0-9.\\\\/／]+|半|倍|割)');
      const nonPanLocusRe = /醤油|しょう油|しょうゆ|正油|お酢|(?<![一-龠])酢|みりん|味醂|料理酒|ラー油|らー油|辣油|香味油|ねぎ油|にら油|まー油|しお水|さとう水|ケチャップ|マヨネーズ|ドレッシング|ソース|付け合わせ|副菜|サラダ(?!油)|チャーハン|炒飯|ラーメン|中華そば|焼きそば|うどん|パスタ|スパゲッティ|味噌汁|みそ汁|野菜炒め|炒め物|麻婆|天ぷら|目玉焼き|卵焼き|オムレツ|(?:タレ|たれ|つけだれ|つけダレ|酢醤油|ポン酢|餡|あん(?!しん|まり)|具材?|中具|下味|タネ|たね|肉だね|皮|生地|小麦粉|片栗粉|水溶き|スープ|つゆ|汁|出汁|だし|ボウル|小皿|器|蒸し器|せいろ|セイロ|炊飯器|電子レンジ容器|耐熱容器)(?:には?|へ|の|用|は|を)|(?:茹で|ゆで|ボイル|水餃子|スープ餃子|揚げ(?:ます|て|る|餃子))|(?:仕上げ|食べる(?:とき|時|前|直前)|焼き上が(?:り|った後|ってから)|盛り付け)(?:には?|で)/;
      const skilletCondScopeRe = /(?:ただし|但し|条件付き|場合のみ|場合に限|場合です|ときの量|時の量|ときの分量|時の分量)|(?:半袋|半分|半量|少量|多め|[0-9０-９一二三四五六七八九十]+\\s*(?:個|人前|袋|パック|皿|枚|本))(?:分|用|を?焼く(?:とき|時|場合)|の?(?:半分|分量|量|レシピ|作り方|焼き方|目安|場合|とき|時)|なら|であれば|だと|につき|あたり|当たり|ごとに|毎に)|(?:鉄|ステンレス|銅|アルミ|テフロン|フッ素|マーブル|ダイヤモンド|ホットプレート|古い|焦げ付きやすい)(?:加工|コート|製)?の?(?:フライパン|鍋)?(?:を?使う場合|の?(?:場合|とき|時)|なら|であれば|だと|では|のみ|だけ|に限|用)|(?:前回|さっき|昨日)は/;
      const sentFailureBanRe = /失敗|失敗例|悪い例|ダメな例|NG例|敗因|後悔|ダメ|駄目|NG|禁止|不向き|悪い|間違い|誤り|誤解|多い|多め|少ない|少なめ|減ら|控え|避け|やめ|注意|警告|では(?:ない|ありません|ないです|なく)|じゃ(?:ない|ありません|ないです|なく)|焦げ(?!な|ず)|破れ(?!な|ず)|生焼け|くっつ(?!か)|張り付|貼り付/;
      const sentNpModRe = /(?<![一-龠ァ-ヶーA-Za-z0-9])([一-龠ァ-ヶーA-Za-z0-9]{1,16}[ぁ-ん]{0,4})\\s*を\\s*(?:作|つく|焼|調理|炒め)|(?<![一-龠ァ-ヶーA-Za-z0-9])([一-龠ァ-ヶーA-Za-z0-9]{1,16})(?:には|では|に|へ|用の?|は|なら|だと|の(?!で))|(?<![一-龠ァ-ヶーA-Za-z0-9ぁ-ん])([ぁ-ん]{3,12})(?:には|用の?|\\s*を\\s*(?:作|つく|焼|調理|炒め))/g;
      const allowedSentNpRe = /^(?:(?:お?水|水道水|加水量?|お湯|熱湯|(?:サラダ|ごま|ゴマ|胡麻|オリーブ|キャノーラ|米|こめ|菜種|なたね|食用)?油)(?:[0-9０-９一二三.]+(?:ml|mL|cc|カップ|カップ半|杯|杯半)?)?|大さじ|小さじ|(?:大さじ|小さじ)?[0-9０-９一二三.]+(?:ml|mL|cc|カップ|カップ半|杯|杯半|人前)?|ml|mL|cc|カップ|カップ半|杯|杯半|フライパン|ホットプレート|鍋肌|蓋|フタ|餃子|冷凍餃子|本品|当商品|この商品|商品|製品|これ|今回|当店|自社|蒸し焼き|調理|焼き方|作り方|手順|必要|必須|不要|不必要|普段|我が家|家|自宅|適量|少量|常温|水道|付属|規定|指定|記載|先|最初|初め|はじめ|次|最後|同時|全体|均等|周り|周囲|隙間|中火|強火|弱火|火|きつね色|焦げ目|焼き目|皮|中|表面|裏|底|わたし|私|自分|入れず|加えず|ひかず|引かず|使わず|焼かず|なし|無し)$/i;
      const additiveQtyRe = /さらに|追加|足し|足す|合計|分けて/;
      const foilPrefixRe = /^(?:従来品|他社品|他社|旧モデル|前モデル|一般的な|普通の|今までの|これまでの)[^。！？!?\\n]*$/;
      const truthAssuranceSentRe = /^(?:なお|また|※|＊)?[、，\\s]*(?:(?:(?:これ|それ|こちら|上記|以上|上述|先述|すべて|全て|全部|ここまでの?(?:内容|説明|情報|記載|手順|数値|数字|分量)?|(?:この|その|上の?|前の?|上記の?|以上の?|記載の?|表記の?)\\s*(?:数値|数字|値|分量|量|情報|内容|説明|記載|表記|記述|手順|作り方|焼き方|レシピ|データ|仕様|話|件|こと))(?:\\s*(?:は|が|も|に(?:は|も)?|について(?:は)?))?\\s*)?(?:(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし)て(?:は|も)?\\s*(?:いません|いない|おりません)|(?:間違い|誤り|ミス|誤記|誤植|嘘|ウソ|不備|問題|嘘偽り)(?:は|が|も|では|じゃ)\\s*(?:ありません|ないです|ございません|ない)|(?:正し(?:い|く)|正確(?:な|で)?|事実|本当|真実|確か|正式(?:な)?)(?:\\s*(?:情報|内容|数値|数字|値|分量|手順|記載|表記|説明|もの|こと))?(?:です|でした|になります|でございます|だ|である)))\\s*$/;
      let ambiguous = false;

      const rawSents = rejoinIncompleteRetractionSentsJs(ev.split(/[。！？!?\\n\\r]+/).map((s) => stripSnippetLabelPrefix(s)).filter(Boolean));
      const clauses = [];
      for (const sent of rawSents) {
        if (foilPrefixRe.test(sent)) continue;
        if (!COOKING_WO_ANY_RE.test(sent) && (truthAssuranceSentRe.test(sent) || isPureTruthAssuranceSentenceJs(sent) || isPurePriceCapOnlyMetaSentenceJs(sent))) continue;
        const isCannotOmitSent = SKILLET_CANNOT_OMIT_PRED_RE.test(sent);
        if (SKILLET_UNCERTAINTY_VETO_RE.test(sent) || qtyRevOrRangeRe.test(sent) || qtyInexactModRe.test(sent) || nonPanLocusRe.test(sent) || skilletCondScopeRe.test(sent) || (sentFailureBanRe.test(sent) && !isCannotOmitSent)) {
          ambiguous = true;
          continue;
        }
        if (!isCannotOmitSent) {
          let hasForeignDishNp = false;
          for (const nm of sent.matchAll(sentNpModRe)) {
            const ntok = String(nm[1] || nm[2] || nm[3] || '').trim();
            if (ntok && !allowedSentNpRe.test(ntok)) {
              hasForeignDishNp = true;
              break;
            }
          }
          if (hasForeignDishNp) {
            ambiguous = true;
            continue;
          }
        }
        if (!COOKING_WO_ANY_RE.test(sent)) continue;
        const subClauses = sent.split(/[、，＋+]|(?<![0-9０-９])[\\/／]|[\\/／](?![0-9０-９])|(?:ですが|けれど|けれども|だけど|ものの|一方で|のに)/).map((c) => c.trim()).filter(Boolean);
        for (const rc of subClauses) {
          if (foilPrefixRe.test(rc)) continue;
          for (const sub of splitDualEntitySkilletClause(rc)) clauses.push(sub);
        }
      }

      const doubleNegGuardRe = /(?:では|じゃ|わけでは|わけじゃ|(?<![こ])とは)(?:ない|ありません|ないです|言え|いえ|限ら|思わ|思え)|ことは?でき(?:ない|ません)/;
      const unnecessaryPredRe = /不要|不必要|必要[はがも]?\\s*(?:ない|ありません|なし|なく)|いらず|要らず|いりません|要りません|いらな(?!いわけ|いとは)|要らな(?!いわけ|いとは)|なし(?!では|だと|の場合|は不可|はNG|はダメ|は無理)|無し(?!では|だと|の場合|は不可|はNG|はダメ|は無理)|(?:使わ|入れ|加え|足さ|注が|ひか|引か|用意し)(?:ず|ません|ない(?!と|で.{0,18}(?:でき|焼け|作れ|焦げ|くっつ|ダメ|無理|不可))|なく(?!て)|ないで|なくて(?:も|OK|大丈夫|いい|よい|平気|問題な))|(?:無く|なく)ても(?:OK|大丈夫|いい|よい|平気|問題な|焼け|作れ|調理)/;

      const canonAmt = (q, isSpoon) => {
        let t = String(q || '').replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/／/g, '/').replace(/．/g, '.').replace(/\\s+/g, '');
        if (isSpoon && !(t.endsWith('杯') || t.endsWith('杯半'))) t += '杯';
        return t;
      };

      const bakeTailSrc = '(?:焼き(?:ます)?|焼い(?:て|て(?:ください|下さい))|焼く)';
      const woEitherSrc = '(?:' + COOKING_WATER_TOK_SRC + '|' + COOKING_OIL_TOK_SRC + ')';
      const affQtyPrefixBanRe = /失敗|敗因|後悔|ダメ|駄目|NG|禁止|不要|不向き|悪い|間違い|誤り|多い|多め|少ない|少なめ|減ら|控え|避け|やめ|注意|警告|旧|従来|他社|以前|昔/;
      const affQtyTailRe = new RegExp('^\\\\s*(?:の?' + woEitherSrc + ')?\\\\s*(?:(?:です|だ)?|[がはも]?\\\\s*(?:必要|必須)(?:です|だ|になります)?|で\\\\s*(?:蒸し焼きに\\\\s*(?:します|して|してください|して下さい)|' + bakeTailSrc + ')|[をがはも]?\\\\s*(?:(?:ひけ|引け|足せ|注げ|使え)ば|(?:加え|入れ|足し|注ぎ|注い|回し入れ|ひい|引い|ひき|引き|なじませ|使っ|使い|使用し|用意し)(?:ます|る|れば|(?:て|たら)\\\\s*(?:ください|下さい|から|(?:蓋|フタ)を?\\\\s*(?:して|し)(?:ください|下さい|ます)?|(?:蒸し焼きに\\\\s*(?:します|して|してください|して下さい)|' + bakeTailSrc + '))?)))\\\\s*$');
      const affNonQtyPredRe = new RegExp('(?:[がはも]?\\\\s*(?:必要|必須)(?:です|だ|になります)?|(?:で\\\\s*)?(?:蒸し焼きに\\\\s*(?:します|して|してください|して下さい)|' + bakeTailSrc + ')|(?:加水すれば|' + woEitherSrc + '[をがはも]?\\\\s*(?:ひけ|引け|足せ|注げ|使え)ば|(?:加水し|' + woEitherSrc + '[をがはも]?\\\\s*(?:加え|入れ|足し|注ぎ|注い|回し入れ|ひい|引い|ひき|引き|なじませ|使っ|使い|使用し|用意し))(?:ます|る|れば|(?:て|たら)\\\\s*(?:ください|下さい|から|(?:蓋|フタ)を?\\\\s*(?:して|し)(?:ください|下さい|ます)?|(?:蒸し焼きに\\\\s*(?:します|して|してください|して下さい)|' + bakeTailSrc + '))?)))\\\\s*$');
      const wQtyTokG = /((?:[0-9０-９]+\\s*と\\s*[0-9０-９]+[\\/／][0-9０-９]+|[0-9０-９]+(?:\\.[0-9０-９]+|[\\/／][0-9０-９]+)?|[一二三])\\s*(?:ml|mL|cc|カップ半|カップ))/gi;
      const oQtyTokG = /((?:大さじ|小さじ)\\s*(?:[0-9０-９]+\\s*と\\s*[0-9０-９]+[\\/／][0-9０-９]+|[0-9０-９]+(?:\\.[0-9０-９]+|[\\/／][0-9０-９]+)?|[一二三])\\s*(?:杯半|杯)?)/g;
      const allowedDestRe = /(?:フライパン|ホットプレート|鍋肌|餃子|冷凍餃子|本品|当商品|先|最初|初め|はじめ|次|最後|同時|全体|均等|周り|周囲|隙間|入れず|加えず|ひかず|引かず|使わず)$/;
      const allowedTopicRe = /(?:本品|当商品|この商品|これ|今回|当店|自社|餃子|冷凍餃子|フライパン|ホットプレート|調理|焼き方|作り方|普段|我が家|家|自宅)$/;
      const allowedGenitiveRe = /(?:ml|mL|cc|カップ|カップ半|杯|杯半|適量|少量|常温|水道|付属|規定|指定|記載|餃子|冷凍餃子|本品|当商品|フライパン)$/i;

      let wCannotOmit = false;
      let oCannotOmit = false;
      let wFreeHit = false;
      let oFreeHit = false;
      let wAddHit = false;
      let oAddHit = false;
      const wQtysSeen = [];
      const oQtysSeen = [];

      for (const cl of clauses) {
        const hasW = COOKING_WATER_TOK_RE.test(cl);
        const hasO = COOKING_OIL_TOK_RE.test(cl);
        if (!hasW && !hasO) continue;
        const mFirstWo = COOKING_WO_ANY_RE.exec(cl);
        if (mFirstWo && mFirstWo.index > 0) {
          const prefix = cl.slice(0, mFirstWo.index).trim();
          const mDest = prefix.match(/([一-龠ァ-ヶーA-Za-z0-9ぁ-ん]{1,18}?)(?:には|に|へ|用の?)\\s*$/);
          if (mDest && !allowedDestRe.test(mDest[1])) {
            ambiguous = true;
            continue;
          }
          const mTop = prefix.match(/([一-龠ァ-ヶーA-Za-z0-9]{1,16}|[ぁ-ん]{2,12})(?:では|には|は|なら|だと)\\s*$/);
          if (mTop && !allowedTopicRe.test(mTop[1])) {
            ambiguous = true;
            continue;
          }
          const mGen = prefix.match(/([一-龠ァ-ヶーA-Za-z0-9ぁ-ん\\/.／]{1,18}?)の\\s*$/);
          if (mGen && !allowedGenitiveRe.test(mGen[1])) {
            ambiguous = true;
            continue;
          }
        }

        if (SKILLET_UNCERTAINTY_VETO_RE.test(cl) || qtyProhibRe.test(cl) || qtyRevOrRangeRe.test(cl) || qtyInexactModRe.test(cl)) {
          ambiguous = true;
          continue;
        }
        if (SKILLET_CANNOT_OMIT_PRED_RE.test(cl)) {
          if (hasW) wCannotOmit = true;
          if (hasO) oCannotOmit = true;
          continue;
        }
        if (unnecessaryPredRe.test(cl) && !doubleNegGuardRe.test(cl)) {
          if (hasW) wFreeHit = true;
          if (hasO) oFreeHit = true;
          continue;
        }
        if (doubleNegGuardRe.test(cl) || affQtyPrefixBanRe.test(cl)) {
          ambiguous = true;
          continue;
        }
        const wMObjs = hasW ? [...cl.matchAll(wQtyTokG)] : [];
        const oMObjs = hasO ? [...cl.matchAll(oQtyTokG)] : [];
        if (wMObjs.length || oMObjs.length) {
          const lastQEnd = Math.max(...wMObjs.map((m) => m.index + m[0].length), ...oMObjs.map((m) => m.index + m[0].length));
          const qtyTail = cl.slice(lastQEnd);
          if (!affQtyTailRe.test(qtyTail)) {
            ambiguous = true;
            continue;
          }
          if (wMObjs.length) {
            for (const wm of wMObjs) wQtysSeen.push(canonAmt(wm[1], false));
            wAddHit = true;
          } else if (hasW) wAddHit = true;
          if (oMObjs.length) {
            for (const om of oMObjs) oQtysSeen.push(canonAmt(om[1], true));
            oAddHit = true;
          } else if (hasO) oAddHit = true;
        } else {
          if (!affNonQtyPredRe.test(cl)) {
            ambiguous = true;
            continue;
          }
          if (hasW) wAddHit = true;
          if (hasO) oAddHit = true;
        }
      }

      if (!wFreeHit && !wAddHit && !wCannotOmit && /蒸し焼き/.test(ev)) wAddHit = true;
      const wDistinct = new Set(wQtysSeen.map((x) => x.toLowerCase()));
      const oDistinct = new Set(oQtysSeen.map((x) => x.toLowerCase()));
      if (wDistinct.size >= 2 || (wQtysSeen.length >= 2 && additiveQtyRe.test(ev))) ambiguous = true;
      if (oDistinct.size >= 2 || (oQtysSeen.length >= 2 && additiveQtyRe.test(ev))) ambiguous = true;
      if ((wFreeHit && (wCannotOmit || wAddHit)) || (oFreeHit && (oCannotOmit || oAddHit))) ambiguous = true;

      if (ambiguous) {
        return { ambiguous: true, needsWater: false, waterFree: false, needsOil: false, oilFree: false, wWord: 'お水', oWord: '油' };
      }

      const wAmtStr = wQtysSeen.length ? wQtysSeen[0] : '';
      const oAmtStr = oQtysSeen.length ? oQtysSeen[0] : '';

      const needsWater = wCannotOmit || wAddHit;
      const waterFree = wFreeHit && !needsWater;
      const needsOil = oCannotOmit || oAddHit;
      const oilFree = oFreeHit && !needsOil;

      const wWord = wAmtStr ? ('水' + wAmtStr) : 'お水';
      const oWord = oAmtStr ? ('油' + oAmtStr) : '油';
      return { ambiguous: false, needsWater, waterFree, needsOil, oilFree, wWord, oWord };
    }

    function woRulesEqualJs(a, b) {
      return (
        Boolean(a.ambiguous) === Boolean(b.ambiguous)
        && Boolean(a.needsWater) === Boolean(b.needsWater)
        && Boolean(a.waterFree) === Boolean(b.waterFree)
        && Boolean(a.needsOil) === Boolean(b.needsOil)
        && Boolean(a.oilFree) === Boolean(b.oilFree)
        && normalizeQtyToken(String(a.wWord || '')) === normalizeQtyToken(String(b.wWord || ''))
        && normalizeQtyToken(String(a.oWord || '')) === normalizeQtyToken(String(b.oWord || ''))
      );
    }

    const PURE_PRICE_CAP_SPEC_SUBJ_ONLY_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:(?:どちらも|両方(?:とも)?|いずれも)\\\\s*)?(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|上記の?|以上の?|以下の?|下記の?|先ほどの?|さきほどの?|さっきの?|現在の?|今の?|いまの?|本品の?|当商品の?)\\\\s*)?(?:[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目)の\\\\s*)?(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))(?:\\\\s*(?:と|や|および|及び|・|、|，)\\\\s*(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数)))*(?:\\\\s*(?:の方|のほう))?\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|については|に関しては|どちらも|両方(?:とも)?|いずれも)|[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*(?:この|その|上の?|前の?|上記の?|本品の?|当商品の?)?\\\\s*(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))(?:\\\\s*(?:と|や|および|及び|・)\\\\s*(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数)))*(?:の方|のほう|だけ|のみ|ばかり)?(?:です|でした|だった|になります|となります|でございます|だ|である)?\\\\s*$)", "");
    const PURE_NUMERIC_SUBJ_ONLY_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:(?:どちらも|両方(?:とも)?|いずれも)\\\\s*)?(?:(?:この|その|あの|これら(?:の)?|それら(?:の)?|上の?|前の?|先の?|直前の?|上記の?|以上の?|以下の?|下記の?|先ほどの?|さきほどの?|さっきの?|ここまでの?|これまでの?|正しい|正確な|正式な|確定した|本当の|実際の)\\\\s*)?(?:[1-9１-９一二三四五六七八九十]+\\\\s*(?:つ|個|件|項目)の\\\\s*)?(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))(?:\\\\s*(?:と|や|の|および|及び|・)\\\\s*(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量)))*(?:\\\\s*(?:の方|のほう))?\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|では|じゃ|については|に関しては|どちらも|両方(?:とも)?|いずれも)|[^。！？!?、，,\\\\n]{0,18}?(?:(?:間違(?:え|っ)|誤っ|取り違え|取違え|はき違え|履き違え|見間違え|見誤っ|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|勘違いし|思い違いし|早合点し|誤解し|誤認し|混同し)(?:た|てい(?:る|た)|ており|てしまっ(?:た|てい(?:る|た)))|(?:間違い|誤り|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|取り違え|勘違い|思い違い|不備|事実誤認|嘘|ウソ|虚偽|問題|欠落|漏れ|抜け|ずれ|ズレ|違い|相違|矛盾)(?:が|の|も)\\\\s*(?:ある|あった|あり|ござい(?:ます|ました)|含まれ(?:る|た|てい(?:る|た))|見つかった|見つかってい(?:る|た)|発覚した|判明した|確認された|出た|出てい(?:る|た)|残っ(?:た|てい(?:る|た))|生じ(?:た|てい(?:る|た)))|(?:ミス(?:し(?:た|てい(?:る|た))|った|ってい(?:る|た))|(?:誤り|間違い|ミス|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|登録ミス|転記ミス|不備|事実誤認|嘘|ウソ|虚偽|デマ|デタラメ|無効|失効|廃止|ダミー|不正確|不正解|誤答|ハズレ|はずれ|別物|無関係|対象外|該当外|未確認|未検証|未購入|未使用|未開封|架空|フィクション|創作|作り話|想像|推測|憶測|あべこべ|真逆|反対|ボツ|却下|別商品|他商品|他社品|別料理|他料理)(?:な|の|だった|である|で))|(?:違(?:う|った|っ?てい(?:る|た))|異な(?:る|った|っ?てい(?:る|た))|(?:ずれ|ズレ)(?:た|てい(?:る|た))|逆(?:な|だった|になってい(?:る|た)|に(?:書い|入力し|記載し|記入し|入れ)(?:た|てい(?:る|た)))|入れ替わっ(?:た|てい(?:る|た))|混ざっ(?:た|てい(?:る|た))|混入し(?:た|てい(?:る|た))|紛れ込(?:んだ|んでい(?:る|た))|抜け(?:た|てい(?:る|た))|漏れ(?:た|てい(?:る|た))|欠落し(?:た|てい(?:る|た)))|(?:訂正|修正|撤回|取り消|取消|削除|破棄|差し替え|差替)(?:する|した|したい|すべき|が必要な|対象の?)|(?:正し(?:く(?:は|も)?(?:ない|なかった))|正確(?:では|じゃ)(?:ない|なかった)|事実(?:と異な(?:る|った)|に反(?:する|した)|(?:では|じゃ)(?:ない|なかった))|本当(?:では|じゃ)(?:ない|なかった)|合っ?てい(?:ない|なかった)|一致し(?:ない|なかった|てい(?:ない|なかった))))\\\\s*(?:のは|のが|のも|箇所は|箇所が|部分は|部分が|ところは|ところが|点は|点が|対象は|対象が|項目は|項目が|情報は|情報が|内容は|内容が|記述は|記述が|記載は|記載が|表記は|表記が|説明は|説明が|方は|方が|ほうは|ほうが|ものは|ものが)\\\\s*(?:この|その|上の?|前の?|上記の?|ここまでの?)?\\\\s*(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))(?:\\\\s*(?:と|や|の|および|及び|・)\\\\s*(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量)))*(?:の方|のほう|だけ|のみ|ばかり)?(?:です|でした|だった|になります|となります|でございます|だ|である)?\\\\s*$)", "");
    const CLAIM_NOUN_RETRACTION_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:これ|それ|あれ|こちら|そちら|これら|それら|上記|以上|以下|下記|先ほど|さきほど|さっき|直前)(?:の?(?:口コミ|レビュー|感想|体験談|評価|コメント|発言|発話|投稿|主張|回答|書き込み|使用感|効果|実績|特徴|性能|説明|説明文|記述|記載|文章|文|話|内容|情報|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ))?|(?:この|その|あの|上の?|前の?|先の?|直前の?|今の?|いまの?|次の?|以下の?|下記の?|上記の?|以上の?|先ほどの?|さきほどの?|さっきの?)\\\\s*(?:口コミ|レビュー|感想|体験談|評価|コメント|発言|発話|投稿|主張|回答|書き込み|使用感|効果|実績|特徴|性能|説明|説明文|記述|記載|文章|文|話|内容|情報|手順|やり方|使い方|焼き方|作り方|調理法|解凍方法|洗い方|レシピ))\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|については|に関しては)[^。！？!?、，,\\\\n]{0,24}(?:(?:間違(?:い|っ|え)|誤(?:り|っ)|取り違え|取違え|はき違え|履き違え|見間違え|見誤(?:り|っ)|読み間違え|読み違え|聞き間違え|聞き違え|書き間違え|書き損じ|打ち間違え|入力し間違え|記入し間違え|貼り間違え|選び間違え|混同|誤認)(?!な(?:く|い|いで)|ず|ません|て(?:は|も)?(?:いません|いない|おりません)|では(?:なく|ない|ありません)|じゃ(?:なく|ない|ありません)|[はがも]?(?:ありません|ない))|誤(?:記載|表記|入力|記入|登録|掲載|表示|送信|投稿|配信|案内|説明|計算|換算|測定|計測|判定|分類|選択|変換|転記|引用|記|植|字)|脱字|表記ミス|記載ミス|入力ミス|設定ミス|印刷ミス|登録ミス|転記ミス|変換ミス|記入ミス|コピペミス|貼り付けミス|ミス(?!な(?:く|い))|嘘|ウソ|うそ|デマ|ガセ|ガセネタ|作り話|つくり話|創作|フィクション|フェイク|虚偽|架空|捏造|事実無根|誤情報|ダミー情報|でたらめ|デタラメ|出鱈目|出まかせ|当てずっぽう|噂話|うわさ話|伝聞|又聞き|また聞き|受け売り|(?:想像|妄想|空想|推測|憶測|推量|当て推量|予想|予測|仮定|仮説|思い込み|願望|希望|理想論|希望的観測)(?!以上|通り|どおり|超え|より)|根拠(?:が|の|も)?(?:ない|ありません|乏しい|不明|未確認)|裏付け(?:が|の|も)?(?:ない|ありません|取れてい(?:ません|ない))|実話(?:では|じゃ)(?:ありません|ない|ございません)|未使用|未開封|未試用|未購入|未体験|未確認|未検証|未実証|未測定|未計測|真偽不明|正誤不明|出所不明|根拠不明|勘違い|思い違い|見間違い|聞き間違い|書き間違い|入力間違い|打ち間違い|事実と異な|事実に反|実際と異な|実態と異な|真実と異な|不正確|(?:正し|疑わし)く(?:は|も)?(?:ありません|ない|ないです|ございません|なかった|ありませんでした)|(?:合っ?て(?:い(?:ません|ない|ませんでした)|おりません)|一致(?:し(?:ません|ていません|ていない|ておりません)|せず))|(?:忘れて(?:ください|下さい)|忘れ(?:ます|ました)|無視(?:し|さ|して)|スルー(?:し|して)|読み飛ばし|なかったことに|無かったことに|白紙に)|撤回|取り消|取消|削除|破棄|無効|失効|廃止|ボツ|却下|無関係|(?:差し替え|差替|書き換え|書換|訂正|修正)(?:し|さ|いたし|致し|済み|済|予定|対象)|(?:変更|改定|改訂|更新|見直し|刷新|リニューアル|切り替え|切替|移行|廃止|終了|値上げ|値下げ|増量|減量|縮小|拡大|短縮)(?:済み|済|され|し(?:ました|ています|ております|た))|(?:他商品|別商品|他製品|別製品|別料理|他料理|別メニュー|他メニュー|別レシピ|他レシピ|(?:他|ほか|別|違(?:う|った)|異な(?:る|った)|関係(?:の)?ない|無関係(?:な|の)|対象外の?|該当外の?|よその?|うち以外の?|当店以外の?|自社以外の?)\\\\s*の?\\\\s*(?:品物|商品|商品名|製品|製品名|品|アイテム|案件|対象|モデル|型番|品番|銘柄|ブランド|メーカー|ショップ|店舗|サイト|ページ|サイズ|容量|仕様|処方|タイプ|カラー|色|種類|バリエーション|ラインナップ|料理|レシピ|メニュー|献立|食材|美容液|セラム|化粧水|ローション|乳液|クリーム|パッド|パック|マスク|クレンジング|洗顔|オイル|バーム|ミスト|スプレー|日焼け止め|下地|ファンデ|コスメ|香水|フレグランス|サプリ(?:メント)?|プロテイン|ドリンク|食品|餃子|ケーキ|スイーツ|お菓子|ケーブル|コード|充電器|バッテリー|家電|アイロン|ドライヤー|シェーバー|クリーナー|クロス|マグ(?:カップ)?|カップ|グラス|皿|食器|ポーチ|バッグ|パンツ|シャツ|服|ウェア|ペット用品)|(?:前に|以前|昔|先月|去年|前回)\\\\s*(?:買っ|購入し|使っ|使用し|試し|持っ)(?:た|ていた)\\\\s*(?:方|ほう|もの|やつ|品|商品|製品|アイテム|モデル|美容液|セラム|化粧水|クリーム|餃子|ケーキ|ケーブル|バッテリー|マグ(?:カップ)?)|他社(?:品|製品|商品)?|競合(?:品|他社|製品|商品)?|比較対象|比較対照|比較(?:用|品|商品|製品)|類似品|姉妹品|シリーズ品|上位モデル|下位モデル|旧(?:仕様|モデル|製品|商品|品|パッケージ|版|タイプ|サイズ|価格|容量)|従来(?:品|商品|製品|モデル|仕様|価格|容量)|前(?:モデル|製品|商品|仕様|版|バージョン|世代)|先代)(?!\\\\s*(?:より|と比べて|に比べ|と比較して))|架空|フィクション|創作|ダミー|サンプル|見本|一例|記入例)", "");
    const TRIVIAL_DISCOURSE_HEADING_RE = /^(?:ご案内|お知らせ|商品の?(?:説明|紹介|詳細|仕様|情報)|仕様|スペック|詳細|概要|メモ|追記|補足)(?:です|になります|となります)?$/;
    const META_DISCOURSE_NON_CLAIM_CLAUSE_RE = new RegExp("^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)?[、，,\\\\s]*(?:(?:訂正|お詫び(?:と訂正)?)(?:です|します|いたします|致します)?|(?:(?:正し(?:い|かった)|正確(?:な|だった)|正解(?:な|だった)?|事実(?:な|の|である|だった)|本当(?:な|の|だった)|合っ?てい(?:る|た)|一致してい(?:る|た)|同じ(?:な|だった)?|間違い(?:が|の)?ない|誤り(?:が|の)?ない)\\\\s*(?:のは|のが|箇所は|部分は|ところは|点は|対象は|項目は|情報は|内容は)|(?:正解|正しい情報|正確な情報|事実|本当のこと)(?:は|が))\\\\s*(?!.+(?:だけ|のみ|ばかり|くらい|ぐらい))(?:この|その|本品の?)?\\\\s*(?:(?:(?:販売価格|当店通常価格|当店価格|商品価格|本体価格|税込価格|税抜価格|通常価格|定価|参考価格|希望小売価格|旧価格|従来価格|予定価格|想定価格|価格|お値段|値段|金額|料金|売価|単価)|(?:内容量|正味量|正味重量|内容重量|実質容量|定格容量|満水容量|実用容量|総容量|総重量|総量|容量|重さ|重量|質量|サイズ|寸法|長さ|枚数|個数|粒数))|(?:(?:数値|数字|桁数|桁|小数点(?:の?位置)?|単位|計算|換算|(?<![一-龠])値)|(?:分量|(?<![一-龠])量))|商品|商品名|製品|対象|情報|内容|説明|記載|表記|記述)(?:の?(?:方|ほう))?(?:です|でした|だった|になります|でございます|だ|である|であり|であって|で)?|(?:(?:これ|それ|こちら|上記|以上|すべて|全て|全部|(?:この|その|上の?|前の?|上記の?|以上の?)?\\\\s*(?:数値|数字|値|分量|量|価格|金額|値段|容量|内容量|サイズ|情報|内容|説明|記載|表記|記述|商品|商品名|製品|対象|話|件|こと))(?:\\\\s*(?:(?:(?:だけ|のみ|ばかり)(?:は|が|も|を|に(?:は|も)?|で(?:は)?)?|は|が|も|を|に(?:は|も)?)|について(?:は)?))?\\\\s*)?(?:(?:間違(?:っ|え)|誤(?:っ|り)|取り違え|勘違いし|混同し)て(?:は|も)?\\\\s*(?:いません|いない|おりません|いなくて|おらず|い)|(?:間違い|誤り|ミス|誤記|誤植|嘘|ウソ|不備|問題|嘘偽り|(?:訂正|修正|撤回|削除|差し替え)(?:の?(?:箇所|対象|部分|点|項目|必要))?)(?:は|が|も|では|じゃ)?\\\\s*(?:ありません|ないです|ございません|ない|なく)|間違いな(?:く|い)(?:と\\\\s*思っ?て\\\\s*(?:い(?:ます|ました|た)|た))?|(?:正し(?:い|く|くて)|正確(?:な|で)?|正解|事実|本当|真実|確か|正式(?:な)?|同じ|一緒|同一|そのまま|合っ?て(?:い(?:る|ます|た|ました|て)|おり))(?:\\\\s*(?:情報|内容|数値|数字|値|もの|こと))?(?:です|でした|だ|である|であり|であって|で|(?:と|だと)\\\\s*思っ?て\\\\s*(?:い(?:ます|ました|た)|た))?))$", "");
    const DANGLING_TOPIC_OR_DISCOURSE_FRAG_RE = new RegExp("(?:^(?:ただし|ただ|しかし(?:ながら)?|だが|だけど|だけれど(?:も)?|けれど(?:も)?|でも|ところが|とはいえ|もっとも|一方(?:で)?|なお|また|ちなみに|実は|実際(?:は|には)?|本当は|正確には|正しくは|すでに|既に|今は|現在は|現行では|すみません|失礼(?:しました)?|ごめんなさい|申し訳ありません|訂正(?:です|します)?|お詫び|※|＊)$|(?:(?:だけ|のみ|ばかり)(?:では|じゃ)?なく(?:て)?|ばかりか|のみならず|(?:は|も)もちろん|はもとより|に加えて|のほか(?:に)?|以外(?:に)?も|(?:では|じゃ)なく(?:て)?|(?:だけ|のみ|ばかり)(?:は|が|も|を|に)?|は|(?<!ですが)(?<!ませんが)(?<!ましたが)(?<!ますが)(?<!でしたが)(?<!ないが)(?<!かったが)(?<!いたが)(?<!いるが)が|も|を|に(?:は|も)?|と(?:は|も)?|や|および|及び|ならびに|で(?:は|も)?|から|より|について(?:は)?|に関して(?:は)?|に関しまして(?:は)?|につきまして(?:は)?|の場合(?:は)?|なら|だと|とも|共)$)", "");
    const PURE_SPEC_CLAUSE_STRIP_RE = /(?:ビタミン[A-Za-zＡ-Ｚ0-9０-９]*|ナイアシンアミド|レチノール|ヒアルロン酸|コラーゲン|セラミド|鉄分|葉酸|亜鉛|カルシウム|マグネシウム|ルテイン|GABA|ギャバ|本品|当商品|この商品|本体|外箱|化粧箱|梱包|容器|サンプル|詰め替え(?:用)?|通常|標準|一般|現行|現在|今|実際|本当|正味|実質|定格|満水|実用|内容|販売|当店|商品|希望小売|メーカー希望小売|参考(?:値|用|価格)?|仮(?:の)?(?:数字|数値|価格|容量)?|予定(?:してい(?:ます|ました)|です)?|見込み|目安|会員限定|初回限定|お試し(?:用)?|税込(?:み)?|税抜(?:き)?|税別|外税|消費税(?:別|別途|込み|込)?|送料(?:無料|込み|別)?|配送料|配送費|配達料|返送費|手数料|年会費|入会金|別途|別で|かかり(?:ます|ません)|サイズ|容量|内容量|正味量|正味重量|内容重量|総容量|総重量|総量|分量|量|重さ|重量|質量|寸法|長さ|全長|幅|横幅|高さ|奥行(?:き)?|厚み?|厚さ|直径|枚数|個数|粒数|本数|回数|価格|お値段|値段|金額|料金|売価|単価|定価|卸値|頭金|数値|数字|値|[0-9０-９一二三四五六七八九十百千万億.,，．／\\/⁄∕÷⧸╱×✕✖∗＋\\+－\\-:：〜~～\\u00bc-\\u00be\\u2150-\\u215f]+|万円|千円|円|mAh|Wh|W|ml|mL|L|ℓ|リットル|ミリリットル|cc|kg|㎏|キログラム|キロ|g|グラム|mg|ミリグラム|cm|センチ|mm|ミリ|メートル|m|枚|個|粒|包|袋|本|箱|缶|瓶|ボトル|パック|セット|ケース|ダース|つ|パーセント|ﾊﾟｰｾﾝﾄ|パーミル|パー|percent|PERCENT|pct|PCT|[%％‰‱]|割|倍|半分|半量|半額|半値|折半|入り|入|分|あたり|当たり|につき|から|まで|以上|以下|未満|前後|程度|約|およそ|ちょうど|うち|内|ではありません|じゃありません|ではない|じゃない|不要(?:です)?|無料(?:です)?|なし|無し|になります|となります|でございます|でした|です|である|だ|は|が|も|の|で|に|を|と|や|[、，・／\\/\\s（()）※＊]+)/g;
    const INLINE_ADVERSATIVE_RETRACTION_SPLIT_RE = /^(.+?(?:ない|ず|ます|ました|です|だ|い|る|た))(?:が|けど|けれど|けれども|ものの)\\s*((?:これ|それ|上記|以上|この|その|上の?|前の?|ここまでの?|これまでの?|どちらも|両方|すべて|全て|全部|商品|製品|品物|対象|数字|数値|分量|正し|正確|実は逆|逆です|取り違え|混同|忘れ|無視|他商品|別商品|他製品|別製品|他の?(?:商品|製品|品物|美容液|モデル)|別の?(?:商品|製品|品物|美容液|モデル)|他社|旧商品|従来品|比較対象|記載ミス|表記ミス|誤記|誤植|勘違い|思い違い|間違い|誤り|嘘|ウソ|デマ|無効|事実と異な|撤回|取り消|取消|訂正).*)$/;

    function unwrapClaimDiscourseClauseJs(rawCl) {
      let u = String(rawCl || '').replace(/^[※＊・\\s]+|\\s+$/g, '');
      while (
        (u.startsWith('（') && u.endsWith('）') && !u.slice(1, -1).includes('）')) ||
        (u.startsWith('(') && u.endsWith(')') && !u.slice(1, -1).includes(')')) ||
        (u.startsWith('「') && u.endsWith('」') && !u.slice(1, -1).includes('」')) ||
        (u.startsWith('『') && u.endsWith('』') && !u.slice(1, -1).includes('』'))
      ) {
        u = u.slice(1, -1).replace(/^[※＊・\\s]+|\\s+$/g, '');
      }
      u = u.replace(/^(?:ですが|だけど|だけれど(?:も)?|けれど(?:も)?|しかし(?:ながら)?|だが|でも|ところが|とはいえ|もっとも|一方(?:で)?|が|けど|ものの)[、，,\\s]*/, '');
      return u;
    }

    function classifyClaimRetractionScopeCoreJs(u) {
      if (!u) return ['none', false];
      const [mSc, , , mFwd] = classifyMistakeClauseTargetScopeJs(u);
      if (mSc !== 'none') return [mSc, mFwd];
      if (NEGATED_SPEC_ERROR_ASSURANCE_RE.test(u)) return ['none', false];
      const isFwd = /^(?:ただし|なお|また|※|＊)?[、，\\s]*(?:以下|下記|次|これより下|ここから先)(?!(?:回|日|月|年|ステップ|のメイク|のベース|のスキンケア|のケア|の支度))/.test(u);
      if (PURE_PRICE_CAP_SPEC_SUBJ_ONLY_RE.test(u)) return ['price_cap_only', isFwd];
      if (NEUTRAL_DEICTIC_DISQUAL_RE.test(u) || CLAIM_NOUN_RETRACTION_RE.test(u)) {
        if (PURE_NUMERIC_SUBJ_ONLY_RE.test(u)) return ['numeric_only', isFwd];
        return ['all_claims', isFwd];
      }
      return ['none', false];
    }

    function classifyClaimRetractionScopeJs(rawCl) {
      return classifyClaimRetractionScopeCoreJs(normalizeKvOrBracketRetractionSegJs(unwrapClaimDiscourseClauseJs(rawCl)));
    }

    function isPurePriceOrCapSpecClauseJs(rawCl, targetProdCtx) {
      const u = unwrapClaimDiscourseClauseJs(rawCl);
      const uCore = u.replace(/(?:ですが|だけど|だけれど|けれど|けれども|ものの|とはいえ|が|けど|(?<!な)し)\\s*$/, '').trim();
      if (!uCore) return true;
      if (TRIVIAL_DISCOURSE_HEADING_RE.test(uCore) || META_DISCOURSE_NON_CLAIM_CLAUSE_RE.test(uCore) || isTruthAssuranceClauseJs(uCore)) return true;
      if (classifySentencePolarity(uCore, targetProdCtx) !== 'fact') return false;
      const uNorm = normCapNumericStrJs(uCore);
      const hasSpecSignal = /[0-9]\\s*円/.test(uNorm) || MEAS_UNIT_IN_SENT_RE.test(uNorm) || ALL_CAP_QTY_SCRUB_ONE_RE.test(uNorm) || SPEC_PRICE_NOUN_RE.test(uNorm) || SPEC_CAP_NOUN_RE.test(uNorm) || /送料|配送料|配送費|配達料|返送費|手数料|年会費|入会金/.test(uNorm);
      if (!hasSpecSignal) return false;
      const rem = uNorm.replace(PURE_SPEC_CLAUSE_STRIP_RE, '');
      return !/[一-龠ぁ-んァ-ヶーA-Za-z]/.test(rem);
    }

    function hasSequentialClaimRetractionJs(sentsList, targetProdCtx) {
      sentsList = rejoinIncompleteRetractionSentsJs(sentsList);
      let sawNonSpec = false;
      let sawNumericNonSpec = false;
      let fwdAll = false;
      let fwdNum = false;
      for (const rawS of (sentsList || [])) {
        const sTrim = normalizeKvOrBracketRetractionSegJs(String(rawS || '').trim());
        if (!sTrim) continue;
        const parenTxts = [];
        for (const mp of sTrim.matchAll(/[（(【［\\[「『〈《]([^）)】］\\]」』〉》]{1,64})[）)】］\\]」』〉》]/g)) {
          for (const ap of segmentSharedPredicateClausesJs(mp[1].trim())) parenTxts.push(ap);
        }
        const sNoParen = sTrim.replace(/[（(【［\\[「『〈《][^）)】］\\]」』〉》]{1,64}[）)】］\\]」』〉》]/g, ' ').trim();
        const subParts = [];
        for (const rp of segmentSharedPredicateClausesJs(sNoParen)) {
          const mAdv = rp.match(INLINE_ADVERSATIVE_RETRACTION_SPLIT_RE);
          if (mAdv) { subParts.push(mAdv[1].trim()); subParts.push(mAdv[2].trim()); }
          else subParts.push(rp);
        }
        let sentNonSpec = false;
        let sentNumNonSpec = false;
        for (const sp of subParts) {
          const [scSub, fwdSub] = classifyClaimRetractionScopeJs(sp);
          if (scSub !== 'none') {
            if (scSub === 'all_claims') {
              if (fwdSub) fwdAll = true;
              else if (sawNonSpec || sentNonSpec) return true;
            } else if (scSub === 'numeric_only') {
              if (fwdSub) fwdNum = true;
              else if (sawNumericNonSpec || sentNumNonSpec) return true;
            }
            continue;
          }
          if (!isPurePriceOrCapSpecClauseJs(sp, targetProdCtx)) {
            sentNonSpec = true;
            const hasNumTok = /[0-9０-９]|[一二三四五六七八九十百千万]+\\s*(?:ml|mL|L|cc|g|kg|mg|cm|mm|m|枚|個|粒|包|本|杯|時間|分|秒|回|滴)/.test(sp);
            if (hasNumTok) sentNumNonSpec = true;
            if (fwdAll) return true;
            if (fwdNum && hasNumTok) return true;
          }
        }
        if (sentNonSpec) sawNonSpec = true;
        if (sentNumNonSpec) sawNumericNonSpec = true;
        if (parenTxts.length) {
          for (const pTxt of parenTxts) {
            const [scP, fwdP] = classifyClaimRetractionScopeJs(pTxt);
            if (scP === 'all_claims') {
              if (fwdP) fwdAll = true;
              else if (sawNonSpec || sentNonSpec) return true;
            } else if (scP === 'numeric_only') {
              if (fwdP) fwdNum = true;
              else if (sawNumericNonSpec || sentNumNonSpec) return true;
            }
          }
        }
      }
      return false;
    }

    function analyzeEvidencePolarityAndEpisodes(evText, spoken, fullName, mechId, mechLabel, isBundle, titleCtx = '') {
      const res = analyzeEvidencePolarityAndEpisodesCore(evText, spoken, fullName, mechId, mechLabel, isBundle, titleCtx);
      Object.values(res.customEps || {}).forEach((epCta) => {
        const lnsCta = epCta && Array.isArray(epCta.lines_3clip) ? epCta.lines_3clip : null;
        if (lnsCta && lnsCta.length === 3) lnsCta[2] = addCtaValueCue(lnsCta[2]);
      });
      return res;
    }

    function analyzeEvidencePolarityAndEpisodesCore(evText, spoken, fullName, mechId, mechLabel, isBundle, titleCtx = '') {
      const cleanEvAll = scrubUrlsFromRawText(String(evText || '')).trim();
      const res = { hasEvidence: false, prohibOnly: false, contraindicated: new Set(), customEps: {}, recAngle: '', snippets: [], cautions: [], visOv: {}, kfOv: {}, shotOv: {}, lightOv: '' };
      if (cleanEvAll.length < 8) return res;
      const sents = cleanEvAll.split(/[。！？!?\\n\\r]+/).map((s) => s.trim()).filter((s) => s.length >= 1 && s.length <= 200 && /[一-龠ぁ-んァ-ヶーA-Za-z0-9０-９×✕✖○◯]/.test(s) && !EC_SPAM_RE.test(s));
      if (!sents.length) return res;
      res.hasEvidence = true;

      const effTitleEv = String(titleCtx || (fullName + ' ' + spoken)).trim();
      const tIsRefEv = REFILL_VARIANT_WORD_RE.test(effTitleEv) || evidenceIdentifiesTargetAsRefillJs(cleanEvAll);
      const tIsTriEv = TRIAL_VARIANT_WORD_RE.test(effTitleEv);
      const tIsLrgEv = LARGE_VARIANT_WORD_RE.test(effTitleEv);
      const tIsMulEv = MULTISET_VARIANT_TITLE_RE.test(effTitleEv);
      const { targetTerms: tTermsEv, targetCatRx: tCatRxEv, foreignCatRx: fCatRxEv } = resolveProductCategoryOwnerRxsJs(effTitleEv);

      const prohibSents = [];
      const negSents = [];
      const posSents = [];
      const factSents = [];
      const targetEvSents = [];
      let hasForeignOr3rdParty = false;
      let inNonTargetSecEv = false;
      let sawNonTargetSecEv = false;
      let sawExplicitTargetSecEv = false;
      for (const s of sents) {
        const [scHdrEv, remHdrEv] = classifySectionHeadingScopeJs(s, tIsRefEv, tIsTriEv, tIsLrgEv, tIsMulEv, tTermsEv, tCatRxEv, fCatRxEv);
        if (scHdrEv === 'non_target') {
          inNonTargetSecEv = true;
          sawNonTargetSecEv = true;
          res.snippets.push('仕様・観察原文: 「' + s.slice(0, 160) + '」');
          continue;
        }
        let sEff = s;
        if (scHdrEv === 'target') {
          inNonTargetSecEv = false;
          sawExplicitTargetSecEv = true;
          res.snippets.push('仕様・観察原文: 「' + s.slice(0, 160) + '」');
          if (!remHdrEv) continue;
          sEff = remHdrEv;
        } else if (inNonTargetSecEv) {
          if (sentenceResetsToTargetProductJs(s, tIsRefEv, tTermsEv)) {
            inNonTargetSecEv = false;
            sawExplicitTargetSecEv = true;
            sEff = s;
          } else {
            if (res.snippets.length < 16) res.snippets.push('仕様・観察原文: 「' + s.slice(0, 160) + '」');
            continue;
          }
        } else if (sentenceResetsToTargetProductJs(s, tIsRefEv, tTermsEv)) {
          sawExplicitTargetSecEv = true;
        }
        targetEvSents.push(sEff);
        if (sEff === s) {
          const polRawSnip = classifySentencePolarity(sEff, fullName + ' ' + spoken);
          if (polRawSnip === 'prohib') res.snippets.push('禁止・非対応条件: 「' + s.slice(0, 160) + '」');
          else if (polRawSnip === 'neg') res.snippets.push('注意点・制約原文: 「' + s.slice(0, 160) + '」');
          else if (polRawSnip === 'pos') res.snippets.push('肯定根拠原文: 「' + s.slice(0, 160) + '」');
          else if (res.snippets.length < 16) res.snippets.push('仕様・観察原文: 「' + s.slice(0, 160) + '」');
        }
      }
      for (const sRej of rejoinIncompleteRetractionSentsJs(targetEvSents)) {
        if (isPurePriceCapOnlyMetaSentenceJs(sRej) || isPureTruthAssuranceSentenceJs(sRej)) continue;
        if (hasForeignNamedSubject(sRej, fullName + ' ' + spoken) || THIRD_PERSON_EXPERIENCER_RE.test(sRej)) hasForeignOr3rdParty = true;
        const pol = classifySentencePolarity(sRej, fullName + ' ' + spoken);
        if (pol === 'prohib') prohibSents.push(sRej);
        else if (pol === 'neg') negSents.push(sRej);
        else if (pol === 'pos') posSents.push(extractAffirmedClause(sRej));
        else factSents.push(stripNegatedCorrectionSpans(sRej));
      }
      if (factSents.length) {
        const rejFact = rejoinIncompleteRetractionSentsJs(factSents).filter((nf) => !(isPurePriceCapOnlyMetaSentenceJs(nf) || isPureTruthAssuranceSentenceJs(nf)));
        factSents.length = 0;
        factSents.push(...rejFact);
      }
      if ((sawNonTargetSecEv && !targetEvSents.length) || (inNonTargetSecEv && !sawExplicitTargetSecEv)) {
        res.cautions.push('見出し・対象指定が詰め替え用・別売り・付属品・旧仕様等の非対象区分に切り替わったまま本品へ戻らないため、台本出力を保留しました。');
        return res;
      }
      const cleanEv = targetEvSents.length ? targetEvSents.join('。') : cleanEvAll;
      if (hasForeignOr3rdParty) {
        res.cautions.push('他社・旧商品・比較対象または第三者の感想が含まれており対象商品本人の確定根拠として採用できないため台本出力を保留しました。');
        return res;
      }
      if (hasSequentialClaimRetractionJs(targetEvSents, fullName + ' ' + spoken)) {
        res.cautions.push('特徴・口コミ・使用条件が直後または注記で誤り・撤回・他商品情報として否定されているため台本出力を保留しました。');
        return res;
      }
      const hasWoOnlyProhib = mechId === 'skillet_steam_food' && prohibSents.length > 0 && prohibSents.every((ps) => COOKING_WO_ANY_RE.test(ps));
      if (!posSents.length && !factSents.length && !negSents.length && prohibSents.length && !hasWoOnlyProhib) {
        res.prohibOnly = true;
        res.cautions.push('禁止事項・非対応条件のみが入力されており肯定的な使用根拠が未確認のため、台本出力を保留しました。');
        return res;
      }
      const corrEv = stripNegatedCorrectionSpans(cleanEv);
      const joinedProhib = prohibSents.join(' / ');
      const joinedNeg = negSents.join(' / ');
      const joinedPosOnly = posSents.join(' / ');
      const joinedPos = posSents.concat(factSents).join(' / ');

      if (/乳白色|白い液|白濁/.test(cleanEv)) {
        res.visOv.texture_visual = (cleanEv.includes('スポイト') || mechId === 'dropper_bottle')
          ? 'milky-white opaque serum drop dispensing from the glass dropper pipette'
          : 'milky-white translucent formula matching the described texture';
      } else if (/黄色いオイル|ビタミンカラー/.test(cleanEv)) res.visOv.texture_visual = 'clear golden-yellow cleansing oil dispensing from the pump onto wet hands';
      else if (/白いバーム/.test(cleanEv) && /スパチュラ/.test(cleanEv)) res.visOv.texture_visual = 'smooth white solid cleansing balm lifted cleanly with a small spatula from the open jar';
      else if (/白い泡/.test(cleanEv)) res.visOv.texture_visual = 'plump dense white foam dispensing cleanly from the pump head onto one hand';
      if (isBundle) {
        res.visOv.package_visual = 'the complete multi-item product set arranged together exactly as shown in @Image1 without omitting either container';
        res.cautions.push('セット商品のため単品の容器だけに誤認させず紹介する。');
      }
      if (mechId === 'sheet_mask_pad') {
        const hasTweezersDoc = /ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)/.test(joinedPos) && !/ピンセット[はをがも]?\\s*(?:使わ|使いません|不要|なし|ない)/.test(cleanEv);
        if (!hasTweezersDoc) {
          res.kfOv.kf1_subject = 'unretouched hands holding the exact open tub or pack from @Image1 in the upper-center frame (keeping its exact container geometry, color, and front label typography untouched) while clean fingers lift one moistened cotton pad above a lived-in washstand';
          res.shotOv.clip1_shots_3 = [
            ['24mm chest-height first-person handheld mobile POV with organic wrist sway', 'starting mid-action with @Image1 open on the lived-in washstand as clean fingers lift one moistened pad cleanly from the stack', 'damp cotton pad peel and subtle sleeve rustle'],
            ['close palm-distance handheld mobile angle moved near the pad with slight autofocus settle', 'tilting the moist textured pad surface slightly toward morning window light', 'subtle wet cotton touch'],
            ['close downward handheld mobile view', 'laying the moist pad gently onto bare unretouched back-of-hand skin', 'soft damp cotton landing on skin'],
          ];
        }
      }

      const eveningLighting = 'Warm quiet evening indoor bedroom lamp light casting soft natural shadows across a lived-in bedside table with subtle raw mobile low-light sensor grain';
      const morningProhibited = /(朝|メイク前|日中)[^。！？!?\\n]{0,22}(使用しないで|使わないで|使えません|使えない|使用できません|使用できない|(?:使う|使用する)ことは?でき|おやめ|避けて|控えて|禁止|不可|不向き|向きません|向かない|向いてい|おすすめしません|推奨しません)/.test(joinedProhib);
      const morningComplaint = /(朝|メイク前|ファンデ)[^。！？!?\\n]{0,42}(よれ(?:ます|まし|た|て|る|やす)|ヨレ(?:ます|まし|た|て|る|やす)|崩れ(?:ます|まし|た|て|る|やす)|(?:ベタ|べた|ペタ)つ(?:きが残|きます|きまし|いた)|困り|困っ)|夜しか使え/.test(joinedNeg);
      const explicitNightUsage = (/夜(?:しか|は|に|用|の|だけ).{0,20}(?:使|塗|ケア|ひと拭き|拭き|[1一]滴|なじま)|夜に使用|夜はスポイト/.test(corrEv)) && !(/夜[^。！？!?\\n]{0,24}(?:使用しないで|使わないで|ないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|禁止|不可|不向き|荒れ|かゆ|ピリつ|ヒリヒリ|ダメ|NG|失敗)/.test(cleanEv));
      const notFragranceFree = /(無香料|無臭).{0,6}(?:では|じゃ)(?:ありません|ない|なく)/.test(joinedProhib + ' ' + cleanEv);

      if (morningProhibited) {
        res.cautions.push('『朝・メイク前には使用できない』旨の禁止条件があるため、朝訴求と昼光演出を全面遮断しました。');
        res.contraindicated.add('morning_pain');
        if (explicitNightUsage && !negSents.length) {
          res.lightOv = eveningLighting;
          res.kfOv = {
            shot_genre: 'Raw unedited vertical 9:16 indoor-lamp mobile camera-roll frame (24mm native wide-angle lens, deep natural bedroom focus without fake portrait blur)',
            kf3_evidence: 'realistic finger contact shadows against the container surface under warm evening indoor lamp reflection',
            context_rest: 'a lived-in Japanese bedroom bedside table under warm indoor lamp light with pillow corner in natural smartphone focus behind, tilted slightly downward so bare tabletop fills the lower third of the frame',
          };
          let nightLines;
          if (mechId === 'sheet_mask_pad') {
            const hasNightTweezers = corrEv.includes('ピンセット') && !/ピンセット[はをがも]?\\s*(?:使わ|使いません|不要|なし|ない)/.test(cleanEv);
            const actP = hasNightTweezers ? 'ピンセットで1枚取ってひと拭きするだけ' : '1枚取って優しくひと拭きするだけ';
            const liftActEn = hasNightTweezers
              ? 'starting mid-action with @Image1 open under warm indoor lamp light as clean hands use slim tweezers to lift one moistened pad'
              : 'starting mid-action with @Image1 open under warm indoor lamp light as clean fingers lift one moistened pad cleanly';
            if (!hasNightTweezers) {
              res.kfOv.kf1_subject = 'unretouched hands holding the exact open tub or pack from @Image1 in the upper-center frame (keeping its exact container geometry, color, and front label typography untouched) while clean fingers lift one moistened cotton pad under warm indoor lamp light';
            }
            res.shotOv = {
              clip1_shots_3: [
                ['24mm chest-height first-person evening handheld mobile POV with organic wrist sway', liftActEn, 'damp cotton pad lift and sleeve rustle'],
                ['close palm-distance handheld mobile angle with slight autofocus settle', 'tilting the moist textured pad surface under warm evening lamp light', 'subtle wet cotton touch'],
                ['close downward handheld mobile view', 'laying the pad gently onto bare unretouched back-of-hand skin', 'soft damp cotton landing on skin'],
              ],
              clip2_shots_3: [
                ['close palm-distance 24mm handheld mobile view with natural micro-sway', 'gliding the moist pad in one gentle straight pass across bare skin under warm evening lamp light', 'soft damp cotton wipe across skin'],
                ['chest-height downward first-person mobile POV', 'the refreshed skin settles calmly under warm indoor bedroom light', 'light loungewear sleeve rustle'],
                ['24mm bedside handheld mobile shot', 'snapping the lid of @Image1 shut neatly on the bedside table', 'crisp plastic lid snap shut'],
              ],
              clip3_shots_3: [
                ['24mm chest-height handheld mobile POV', 'picking up the closed @Image1 container casually beside the warm bedside lamp', 'light container lift off wood'],
                ['close handheld mobile front view brought smoothly near @Image1', 'keeping the upright front label typography of @Image1 facing the phone lens squarely in sharp focus', 'subtle finger grip shift'],
                ['casual downward-angled handheld mobile framing', 'holding @Image1 steady in the upper-center frame leaving bare bedside table surface across the lower third', 'quiet untreated evening bedroom air'],
              ],
            };
            nightLines = [
              'このパッドは朝は使えないから、夜の洗顔後のケア専用にしてる。',
              compressToBudget('夜に' + actP + 'で、寝る前の手入れが手早く済む。', 38),
              compressToBudget('夜用パッドで探してる人は' + fullName + '、左下で見てみて。', 38),
            ];
          } else {
            const actS = (corrEv.includes('スポイト') && /[1一]滴/.test(corrEv))
              ? (/[1一]滴ずつ/.test(corrEv) ? 'スポイトで1滴ずつ取ってなじませるだけ' : 'スポイトで1滴取ってなじませるだけ')
              : (corrEv.includes('スポイト') ? 'スポイトで取ってなじませるだけ' : (corrEv.includes('ワンプッシュ') ? 'ワンプッシュ取ってなじませるだけ' : (corrEv.includes('ポンプ') ? 'ポンプを押してなじませるだけ' : '寝る前にゆっくりなじませるだけ')));
            if (mechId === 'dropper_bottle') {
              res.shotOv = {
                clip1_shots_3: [
                  ['24mm chest-height evening first-person handheld mobile POV with organic wrist sway', 'starting mid-motion as a natural hand lifts the dropper straight out of the exact bottle @Image1 under warm indoor lamp light', 'crisp glass pipette clink against bottle rim'],
                  ['close palm-distance handheld mobile angle with slight autofocus settle', 'the pipette tip releases one single drop onto bare unretouched back-of-hand skin', 'soft liquid drop landing on skin'],
                  ['casual close handheld mobile view with subtle breathing drift', 'the drop rests cleanly on natural skin under warm evening indoor lamp light', 'faint evening bedroom air and wrist shift'],
                ],
                clip2_shots_3: [
                  ['close palm-distance 24mm handheld mobile view with natural micro-sway', 'one index fingertip glides in one relaxed stroke across the drop under warm lamp light', 'soft wet serum glide on skin'],
                  ['chest-height downward first-person mobile POV', 'turning the hand slightly under warm evening indoor lamp light showing a calm finish', 'soft loungewear sleeve rustle'],
                  ['24mm bedside handheld mobile shot', 'setting @Image1 back onto a lived-in wooden bedside tray', 'gentle glass base tap on wood'],
                ],
                clip3_shots_3: [
                  ['24mm chest-height handheld mobile POV', 'picking up the exact bottle @Image1 casually beside the warm bedside lamp', 'light bottle lift tap'],
                  ['close handheld mobile front view brought smoothly near @Image1', 'holding @Image1 upright within 10 degrees of the phone lens so the printed label stays tack-sharp', 'subtle finger grip shift'],
                  ['casual downward-angled handheld mobile framing', 'holding @Image1 steady in the upper-center frame leaving bare bedside table surface across the lower third', 'quiet untreated evening room air'],
                ],
              };
            }
            nightLines = [
              'このケアは朝のメイク前には使えないから、寝る前の夜専用にしてる。',
              compressToBudget('夜は' + actS + 'で、1日の終わりの習慣にしやすい。', 38),
              compressToBudget('夜用ケアで探してる人は' + fullName + '、左下で見てみて。', 38),
            ];
          }
          res.customEps = {
            skeptic_flip: {
              angle_id: 'skeptic_flip', evidence_backed: true,
              title: '朝使用NG遵守・寝る前の夜専用ケア実演編（原文準拠）',
              demand_vs: '朝は使えない夜専用ケアを使う時間帯を間違えず取り入れたい場面',
              scene_summary: '夜の室内ランプ照明のもとで寝る前のケアとして使う1場面',
              benefit_core: '朝を避けて夜のケア専用として手順どおり使える',
              lines_3clip: nightLines,
            },
          };
          res.recAngle = 'skeptic_flip';
          res.contraindicated = new Set(['gap_surprise', 'morning_pain', 'stop_regret', 'time_saving_hack']);
          return res;
        }
        res.prohibOnly = true;
        return res;
      }

      if (morningComplaint && !morningProhibited) {
        const nonMorningNeg = negSents.some((ns) => !/(?:朝|メイク前|ファンデ)[^。！？!?\\n]{0,42}(?:よれ(?:ます|まし|た|て|る|やす)|ヨレ(?:ます|まし|た|て|る|やす)|崩れ(?:ます|まし|た|て|る|やす)|(?:ベタ|べた|ペタ)つ(?:きが残|きます|きまし|いた)|困り|困っ)|^夜しか使え/.test(ns));
        if (!explicitNightUsage || nonMorningNeg) return res;
        const hasDrop = corrEv.includes('スポイト');
        const hasMilky = /乳白色|白い液/.test(corrEv);
        const hasSticky = /(?:ベタ|べた|ペタ)つきが残/.test(corrEv);
        const bodyNight = (hasDrop && hasMilky && hasSticky)
          ? 'スポイトで出る乳白色の液はベタつきが残るから、私は夜だけ使ってる。'
          : (hasSticky ? '塗ったあとにベタつきが残るから、朝は避けて夜だけ使うようにしてる。' : '朝のメイク前だとよれやすいから、私は寝る前の夜だけ使ってる。');
        const hookNight = hasSticky
          ? '朝のメイク前に塗ったらベタつきが残って、ファンデがよれちゃったんだよね。'
          : '朝のメイク前にこれを塗ったら、私はファンデがよれちゃったんだよね。';
        const dropAdj = hasMilky ? 'milky-white' : 'serum';
        res.cautions.push('口コミで『朝メイク前はファンデがよれる・ベタつきが残る』と報告されているため朝訴求を禁止し、個人の夜使用体験と室内夜照明に限定しました。');
        res.lightOv = eveningLighting;
        res.kfOv = {
          shot_genre: 'Raw unedited vertical 9:16 indoor-lamp mobile camera-roll frame (24mm native wide-angle lens, deep natural bedroom focus without fake portrait blur)',
          kf1_subject: 'an unretouched hand already mid-motion lifting the dropper from the exact bottle in @Image1 (keeping its exact bottle geometry, cap proportion, color, and front label typography untouched) in the upper-center frame above a lived-in bedside tray',
          kf2_evidence: 'natural unretouched skin micro-grain, warm evening indoor lamp highlight on the milky-white drop dome, and natural surface tension before spreading',
          kf3_evidence: 'realistic finger contact shadows against the bottle surface and warm evening indoor lamp reflection',
          context_rest: 'a lived-in Japanese bedroom bedside table under warm lamp light with crumpled cotton bedding edge in natural smartphone focus behind, tilted slightly downward so bare tabletop fills the lower third of the frame',
        };
        res.shotOv = {
          clip1_shots_3: [
            ['24mm chest-height evening first-person handheld mobile POV with organic wrist sway', 'starting mid-motion as a hand lifts the dropper straight out of the exact bottle @Image1 under warm indoor lamp light', 'crisp glass pipette clink against bottle rim'],
            ['close palm-distance handheld mobile angle with slight autofocus settle', 'the pipette tip releases a ' + dropAdj + ' drop onto bare unretouched back-of-hand skin', 'soft liquid drop landing on skin'],
            ['casual close handheld mobile view with subtle breathing drift', 'the ' + dropAdj + ' drop rests on natural skin under warm evening indoor lamp light', 'faint evening bedroom air and wrist shift'],
          ],
          clip2_shots_3: [
            ['close palm-distance 24mm handheld mobile view with natural micro-sway', 'one index fingertip spreads the drop gently across back-of-hand skin in one calm stroke', 'soft wet serum glide on skin'],
            ['chest-height downward first-person mobile POV', 'the skin surface catches warm evening lamp light naturally', 'soft loungewear sleeve rustle'],
            ['24mm bedside handheld mobile shot', 'setting @Image1 back onto a lived-in wooden bedside night-care tray', 'gentle glass base tap on wood'],
          ],
          clip3_shots_3: [
            ['24mm chest-height handheld mobile POV', 'picking up the exact bottle @Image1 casually beside the warm bedside lamp', 'light bottle lift tap'],
            ['close handheld mobile front view brought smoothly near @Image1', 'holding @Image1 upright within 10 degrees of the phone lens so the printed label stays tack-sharp', 'subtle finger grip shift'],
            ['casual downward-angled handheld mobile framing', 'holding @Image1 steady in the upper-center frame leaving bare bedside table surface across the lower third', 'quiet untreated evening room air'],
          ],
        };
        res.customEps = {
          skeptic_flip: {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: '朝はベタつき・よれが出たため「夜だけ」使う正直切り分け編（原文準拠）',
            demand_vs: '朝のメイク前に塗ったらファンデがよれた実体験',
            scene_summary: '夜の室内ランプ照明のもとで朝のメイク前を避けて夜だけ使っている個人の切り分け',
            benefit_core: '朝のメイク前を避けて夜のケア時間だけに絞って使える',
            lines_3clip: [
              hookNight,
              compressToBudget(bodyNight, 38),
              compressToBudget('夜用のケアで探してる人は' + fullName + '、合うか左下で見てみて。', 38),
            ],
          },
        };
        res.recAngle = 'skeptic_flip';
        res.contraindicated = new Set(['gap_surprise', 'morning_pain', 'stop_regret', 'time_saving_hack']);
        return res;
      }

      if (['dropper_bottle', 'pump_bottle', 'tube_cream', 'sheet_mask_pad'].includes(mechId) && !prohibSents.length) {
        const morningPosHit = !morningProhibited && !morningComplaint && !negSents.length && (/(?:メイク前|朝|洗顔後).{0,28}(?:ベタつか|べたつか|ペタつか|ベタつきにく|さらっと|サラッと|よれ|ヨレ|崩れ|(?:ノリ|のり)が良|すぐ(?:に)?(?:下地|ファンデ|次|メイク)|待たずに?(?:下地|ファンデ|次|メイク)|邪魔になら)|(?:ファンデ|下地|ベースメイク|化粧ノリ|化粧のり).{0,16}(?:よれない|よれず|よれにく|良|いい|邪魔になら)/.test(joinedPosOnly));
        if (morningPosHit) {
          const isPad = mechId === 'sheet_mask_pad';
          const hasEveryMorning = EXPLICIT_EVERY_MORNING_USE_RE.test(joinedPos) && !NON_DAILY_OR_NON_MORNING_FREQ_RE.test(cleanEv);
          const hasMorningMakeupCtx = /朝.{0,18}(?:メイク|洗顔|ファンデ|下地|使|塗|なじま|よれ|ベタつ)/.test(joinedPosOnly) && !/毎晩|夜勤/.test(corrEv);
          const hasQuickNext = /すぐ(?:に)?(?:下地|ファンデ|次|メイク|重ね|塗れ|進め)|待たずに?(?:下地|ファンデ|次|メイク|塗れ|進め)|乾き待ち(?:なし|ゼロ|不要)/.test(joinedPosOnly);
          const hasNoCrease = /よれない|よれず|ヨレない|ヨレず|よれにく|ヨレにく|崩れない|崩れず|崩れにく/.test(joinedPosOnly);
          const hasNonSticky = /ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと/.test(joinedPosOnly);
          let hookLine = '';
          let bodyLine = '';
          if (isPad) {
            const hasTweezers = /ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)/.test(joinedPos) && !/ピンセット[はをがも]?\\s*(?:使わ|使いません|不要|なし|ない)/.test(cleanEv);
            if (!hasTweezers) {
              res.kfOv.kf1_subject = 'unretouched hands holding the exact open tub or pack from @Image1 in the upper-center frame (keeping its exact container geometry, color, and front label typography untouched) while clean fingers lift one moistened cotton pad above a lived-in washstand';
              res.shotOv.clip1_shots_3 = [
                ['24mm chest-height first-person handheld mobile POV with organic wrist sway', 'starting mid-action with @Image1 open on the lived-in washstand as clean fingers lift one moistened pad cleanly from the stack', 'damp cotton pad peel and subtle sleeve rustle'],
                ['close palm-distance handheld mobile angle moved near the pad with slight autofocus settle', 'tilting the moist textured pad surface slightly toward morning window light', 'subtle wet cotton touch'],
                ['close downward handheld mobile view', 'laying the moist pad gently onto bare unretouched back-of-hand skin', 'soft damp cotton landing on skin'],
              ];
            }
            const hasWipe = /ひと拭き|拭き取(?:り|っ|る|れ)|拭(?:き(?:ます|ました)|いて|くと|けば|ける)/.test(joinedPos) && !/拭(?:か(?:ない|ず|ないで)|き取ら(?:ない|ず|ないで)|きません)/.test(cleanEv);
            const actP = hasWipe ? (hasTweezers ? 'ピンセットで1枚取ってひと拭きすると' : 'メイク前に1枚でひと拭きすると') : (hasTweezers ? 'ピンセットで1枚取って使うと' : 'メイク前に1枚使うと');
            hookLine = hasMorningMakeupCtx ? '朝の洗顔後、肌がベタつくとすぐ下地やファンデに進めないよね。' : 'メイク前の肌がベタつくと、ベースメイクに進みにくいよね。';
            if (hasNonSticky && hasQuickNext) bodyLine = 'これは' + actP + '、ベタつかずすぐ下地に進める。';
            else if (hasNonSticky) bodyLine = 'これは' + actP + '、' + (joinedPosOnly.includes('肌') ? '肌が' : '') + 'ベタつきにくいんだよね。';
            else if (hasQuickNext) bodyLine = 'これは' + actP + '、すぐ下地に進めるんだよね。';
            else bodyLine = 'これは' + actP + '、メイク前のケアに使える。';
          } else if (hasNoCrease) {
            const hasFandeWord = joinedPosOnly.includes('ファンデ');
            const hasShitajiCrease = /下地[がはも]\\s*(?:よれ|ヨレ|崩れ)/.test(joinedPosOnly) && !hasFandeWord;
            const cHook = hasFandeWord ? 'ファンデが' : (hasShitajiCrease ? '下地が' : 'メイクが');
            const cBody = hasFandeWord ? 'ファンデが' : (hasShitajiCrease ? '下地が' : '');
            hookLine = hasMorningMakeupCtx ? ('朝のスキンケアのあと、' + cHook + 'よれたことない？') : ('スキンケアのあと、' + cHook + 'よれたことない？');
            if (hasEveryMorning) bodyLine = 'これはメイク前に使っても' + cBody + 'よれにくくて、毎朝助かってる。';
            else if (hasQuickNext) bodyLine = 'これはメイク前に使っても' + cBody + 'よれにくくて、すぐ次に進める。';
            else bodyLine = 'これはメイク前に使っても、' + cBody + 'よれにくいんだよね。';
          } else if (hasNonSticky) {
            const sHook = joinedPosOnly.includes('肌') ? '肌の' : '';
            const sSubj = joinedPosOnly.includes('肌') ? '肌が' : '';
            hookLine = hasMorningMakeupCtx ? ('朝のメイク前、' + sHook + 'ベタつきが引くまで待ってない？') : ('メイク前のスキンケア、' + sHook + 'ベタつきが引くまで待ってない？');
            if (hasEveryMorning) bodyLine = 'これはメイク前に使っても' + sSubj + 'ベタつきにくくて、毎朝助かってる。';
            else if (hasQuickNext) bodyLine = 'これはメイク前に使っても' + sSubj + 'ベタつかず、すぐ下地に進める。';
            else bodyLine = 'これはメイク前に使っても、' + sSubj + 'ベタつきにくいんだよね。';
          } else {
            hookLine = hasMorningMakeupCtx ? '朝のスキンケアのあと、ベースメイクがうまくのらなかったことない？' : 'スキンケアのあと、ベースメイクがうまくのらなかったことない？';
            bodyLine = 'これはメイク前に使っても、ベースメイクの邪魔になりにくい。';
          }
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: 'メイク前・ファンデ前の使用感編（原文抽出）',
            demand_vs: 'メイク前にベタついたりファンデがよれたりするストレス',
            scene_summary: 'メイク前に使ってスムーズに次のベースメイクへ進める1場面',
            benefit_core: 'メイク前でもベタつきにくくベースメイクへ進みやすい',
            lines_3clip: [
              hookLine,
              bodyLine,
              'メイク前用に探してるなら' + fullName + '、左下から見てみて。',
            ],
          };
          res.recAngle = 'skeptic_flip';
        }
        if (!notFragranceFree && !negSents.length && /無香料|無臭|匂いがな|匂いもな|におわな/.test(joinedPos)) {
          const hasDailyFf = EXPLICIT_DAILY_USE_RE.test(joinedPos) && !NON_DAILY_OR_NON_MORNING_FREQ_RE.test(cleanEv);
          res.customEps.morning_pain = {
            angle_id: 'morning_pain', evidence_backed: true,
            title: '強い香りが苦手でも使いやすい無香料編（原文抽出）',
            demand_vs: '香りが鼻に残って途中で使わなくなった前のケア',
            scene_summary: 'においが気になりにくく気兼ねなく使える一場面',
            benefit_core: '無香料・低臭でにおいを気にせず使える',
            lines_3clip: [
              'スキンケアって香りが強いと、使ううちに気になって続かないことあるよね。',
              hasDailyFf ? 'これはにおいが気になりにくいから、毎日ストレスなく使えてる。' : 'これはにおいが気になりにくいから、気兼ねなく使えてる。',
              '香り控えめが好きな人は' + fullName + '、左下から見てみて。',
            ],
          };
          if (!res.recAngle) res.recAngle = 'morning_pain';
        }
      }
      if (mechId === 'wash_off_cleanser' && !negSents.length && !prohibSents.length && !/食器|スポンジ|フライパン|鍋|洗濯|掃除|床|トイレ|拭き取り(?:専用|タイプ|のみ)/.test(cleanEv)) {
        const hasWhiteFoam = joinedPos.includes('白い泡');
        const hasAnyFoam = hasWhiteFoam || joinedPos.includes('泡');
        const hasGoodRinseFoam = /泡切れ[がもは]?.{0,8}(?:良|いい|よく|早|すっきり)/.test(joinedPos);
        if (hasAnyFoam && hasGoodRinseFoam) {
          const hasChild = /子供|子ども/.test(joinedPos);
          const hasOneHand = joinedPos.includes('片手');
          const hasBetweenFingers = joinedPos.includes('指の間') && /広が/.test(joinedPos);
          const foamNoun = hasWhiteFoam ? '白い泡' : '泡';
          const who = (hasChild && hasOneHand) ? '子どもでも片手で押すだけで' : (hasOneHand ? '片手でポンと押すだけで' : (/ポンプ|押す|押せ|プッシュ/.test(joinedPos + fullName) ? 'ポンプを押すだけで' : 'これなら'));
          const spreadPart = hasBetweenFingers ? (foamNoun + 'が指の間まで広がって') : (foamNoun + 'でそのまま洗えて');
          res.shotOv.clip1_shots_3 = [
            ['24mm chest-height washstand handheld mobile POV with organic wrist sway', 'starting mid-press as a hand pushes the pump head of the exact bottle @Image1 once over the ceramic sink, dispensing plump dense white foam', 'crisp foam pump press and sink porcelain echo'],
            ['close palm-distance handheld mobile angle with slight autofocus settle', 'soft dense white foam spreads smoothly between wet fingers with zero manual lathering needed', 'soft dense foam cushion rub'],
            ['close angled handheld mobile view over the basin', 'lukewarm running tap water splashes across the hands, rinsing the white foam cleanly away in seconds', 'lively tap water splash and rinse'],
          ];
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: '帰宅直後の洗面所・泡＆泡切れすっきり編（原文抽出）',
            demand_vs: '帰ってすぐ泡立てたり何度もすすいだりする手洗いの手間',
            scene_summary: who + foamNoun + 'が出て、泡切れよくサッとすすげる体験',
            benefit_core: '泡切れが良くサッとすすげる',
            lines_3clip: [
              '外から帰ってすぐの手洗い、まだ泡立てから始めてる？',
              compressToBudget(who + spreadPart + '、泡切れもすごくいい。', 38),
              '洗面所に置いてる' + fullName + '、左下から見てみて。',
            ],
          };
          res.recAngle = 'skeptic_flip';
        } else if (/濡れた手(?:で|でも|のまま)(?:も|そのまま)?\\s*(?:使(?:え(?:ます|る(?!ポーチ|ケース|袋|ブラシ|容器|ボトル))|う|っ|い)|使用|洗|落と|なじま|OK|対応|大丈夫)/.test(joinedPos) && /すす(?:ぎ|いで|ぐ|げ)|洗い流/.test(joinedPos)) {
          const hasPumpOil = /ポンプ|プッシュ/.test(joinedPos + fullName);
          const oilAct = hasPumpOil ? 'ポンプを押してそのまま使えて' : 'そのまま手にとって使えて';
          res.shotOv.clip1_shots_3 = [
            ['24mm chest-height bathroom washstand handheld mobile POV', 'starting mid-press as wet hands push the pump of the exact bottle @Image1 once, dispensing golden cleansing oil', 'damped pump press and water drip'],
            ['close palm-distance handheld mobile angle with natural micro-sway', 'the oil glides effortlessly across wet back-of-hand skin without heavy friction', 'silky wet oil glide on skin'],
            ['close angled handheld mobile view over the ceramic basin', 'lukewarm running tap water rinses the emulsified oil cleanly off the hand', 'running tap water splash and clean rinse'],
          ];
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: 'お風呂場でも濡れた手のまま使えるクレンジング編（原文抽出）',
            demand_vs: '一度手を拭いて乾かさないと使えなかったクレンジング',
            scene_summary: '濡れた手のままなじませ、すすいで落とせる体験',
            benefit_core: '濡れた手でもそのまま使えてすすぎやすい',
            lines_3clip: [
              'クレンジングの前に、わざわざ手を拭いて乾かしてない？',
              'これは濡れた手でも' + oilAct + '、サッとすすげる。',
              ((EXPLICIT_DAILY_USE_RE.test(joinedPos) && !NON_DAILY_OR_NON_MORNING_FREQ_RE.test(cleanEv)) ? '毎日ラクに落とせる' : '濡れた手でも使いやすい') + fullName + '、左下から見てみて。',
            ],
          };
          res.recAngle = 'skeptic_flip';
        } else if (/スパチュラ(?:で|付き|付属|を?使(?:っ|い|う))/.test(joinedPos) && /バーム/.test(fullName + joinedPos) && /洗い流|すす(?:ぎ|いで|ぐ|げ)/.test(joinedPos)) {
          const balmNoun = /白いバーム|白色のバーム/.test(joinedPos) ? '白いバーム' : 'バーム';
          const balmCtaPre = joinedPos.includes('夜') ? '夜の洗顔前に使ってる' : '洗い流しやすい';
          res.shotOv.clip1_shots_3 = [
            ['24mm chest-height washstand handheld mobile POV with organic wrist sway', 'starting mid-scoop as clean hands open the jar @Image1 and lift a neat scoop of white balm with the small spatula', 'jar lid touch and crisp spatula scoop'],
            ['close palm-distance handheld mobile angle with slight autofocus settle', 'the white balm melts smoothly across dry back-of-hand skin in one relaxed stroke', 'soft melting balm rub on skin'],
            ['close angled handheld mobile view over the ceramic basin', 'lukewarm running tap water rinses the melted balm cleanly off the skin', 'running tap water splash and clean rinse'],
          ];
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: 'スパチュラで清潔に取って洗い流せる' + balmNoun + '編（原文抽出）',
            demand_vs: '指を直接ジャーに入れるのが気になったり洗い流しにくいバーム',
            scene_summary: 'スパチュラで' + balmNoun + 'を清潔にすくい、ぬるま湯ですっきり洗い流す体験',
            benefit_core: 'スパチュラで清潔に取れてすっきり洗い流せる',
            lines_3clip: [
              'ジャー型のバーム、まだ直接指を入れて取ってる？',
              'これはスパチュラで' + balmNoun + 'を清潔に取れて、すっきり洗い流せる。',
              compressToBudget(balmCtaPre + fullName + '、左下から見てみて。', 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        }
      }
      const hasNonWoProhib = prohibSents.some((ps) => !COOKING_WO_ANY_RE.test(ps));
      if (mechId === 'skillet_steam_food' && !negSents.length && !hasNonWoProhib) {
        const wo = parseSkilletWaterOilRules(cleanEv);
        const { needsWater, waterFree, needsOil, oilFree, wWord, oWord } = wo;
        const hasSteam = /蒸し焼き(?!(?:には?|は)?\\s*(?:せず|しない|しません|不要))|(?:蓋|フタ)をして(?!は?いけ)/.test(joinedPos);
        const hasCrispyJuicy = /パリパリ|パリッと/.test(joinedPos) && /ジューシー|肉汁/.test(joinedPos);
        if (!wo.ambiguous && (oilFree || waterFree || needsWater || needsOil)) {
          let stepL;
          if (oilFree && waterFree) stepL = hasSteam ? '水も油も使わずフライパンに並べて蓋をするだけ' : '水も油も使わずフライパンに並べて焼くだけ';
          else if (oilFree && needsWater) stepL = hasSteam ? ('油なしで並べて' + wWord + 'で蒸し焼きにするだけ') : ('油なしで' + wWord + 'を加えて焼く手順');
          else if (needsOil && waterFree) stepL = '水なしで' + oWord + 'をひいて焼くだけ';
          else if (needsOil && needsWater) stepL = hasSteam ? (oWord + 'をひいて' + wWord + 'で蒸し焼きにする手順') : (oWord + 'と' + wWord + 'を加えて焼く手順');
          else if (waterFree) stepL = '水なしでフライパンに並べて焼くだけ';
          else if (oilFree) stepL = '油をひかずにフライパンへ並べて焼くだけ';
          else if (needsOil) stepL = 'フライパンに' + oWord + 'をひいて焼く手順';
          else stepL = hasSteam ? (wWord + 'を加えて蓋をして蒸し焼きにするだけ') : (wWord + 'を加えて焼く手順');
          const l2 = hasCrispyJuicy ? (stepL + 'で、皮パリパリで中ジューシー。') : ('これは' + stepL + 'で、家でも迷わず焼ける。');
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: '調理手順準拠のフライパン実演編（水・油条件厳密一致）',
            demand_vs: '家で冷凍餃子を焼く時の油や水加減の迷い',
            scene_summary: stepL + 'で仕上げる自宅キッチンの1場面',
            benefit_core: stepL,
            lines_3clip: [
              '冷凍餃子、油や水の加減で毎回迷ってない？',
              compressToBudget(l2, 38),
              compressToBudget('冷凍庫に置いておきたい' + fullName + '、左下から見てみて。', 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        } else if (!wo.ambiguous && !prohibSents.length && /(?:電子レンジ|レンジ)で(?:そのまま)?(?:温めるだけ|チンするだけ)/.test(joinedPos) && !/(?:お弁当箱|弁当箱|空の容器|お皿|皿|マグカップ|コップ|牛乳|お茶|ご飯|ごはん|白米|付け合わせ|ソース|たれ|タレ|スープ|野菜)[をがは]\\s*(?:電子)?レンジ|その後|そのあと|次に|続いて|温めた後|加熱後|加熱必須|た後に?|たあと|てから.{0,18}(?:トースター|オーブン|フライパン|焼|揚|蒸ら|置|休ま)|トースター|オーブン|フライパン|油で揚げ|湯煎|湯せん|ボイル|グリル|ラップを?(?:かけ|し)|袋から出し|自然解凍/.test(cleanEv)) {
          const isBento = joinedPos.includes('お弁当');
          const isBite = joinedPos.includes('一口サイズ');
          const hasHabitBento = /毎朝|毎日/.test(joinedPos);
          const hasMorningBento = joinedPos.includes('朝') && !cleanEv.includes('夜勤');
          const hookK = isBento ? (hasHabitBento ? '毎朝のお弁当に入れるおかず、朝から揚げ物をする余裕なんてないよね。' : 'お弁当に入れるおかずって、一から揚げ物をする余裕なんてないよね。') : '平日のごはんにあと一品ほしい時、一から調理するのは手間がかかるよね。';
          const bodyK = (isBento && isBite) ? 'これはお弁当に入れやすい一口サイズで、電子レンジで温めるだけで出せる。' : (isBento ? (hasMorningBento ? 'これは電子レンジで温めるだけだから、忙しい朝のお弁当にもすぐ入れられる。' : 'これは電子レンジで温めるだけだから、お弁当のおかずにもすぐ入れられる。') : 'これは電子レンジで温めるだけで、すぐ食卓の一品として出せる。');
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: 'レンジ温め完結・忙しい日の時短おかず編（原文抽出）',
            demand_vs: '朝から揚げ物やフライパン調理をする余裕がない時間',
            scene_summary: '電子レンジで温めるだけでお皿やお弁当にすぐ出せる1場面',
            benefit_core: '電子レンジで温めるだけで手軽に用意できる',
            lines_3clip: [hookK, compressToBudget(bodyK, 38), compressToBudget('冷凍庫に常備したい' + fullName + '、左下から見てみて。', 38)],
          };
          res.recAngle = 'skeptic_flip';
        }
      }
      const hasNonMagProhib = prohibSents.some((ps) => !/マグネット|磁力|磁石/.test(ps));
      if (mechId === 'cable_organizer' && !hasNonMagProhib) {
        const negMag = /(?:マグネット|磁力|磁石).{0,10}(?:非対応|なし|ない|入っていません|入っておりません|不使用)/.test(cleanEv);
        const hasMag = /マグネット|磁力|自動でまとまる/.test(corrEv + fullName) && !negMag;
        if (!hasMag) res.visOv.cable_behavior = 'Keep a visible relaxed slack loop of cable resting passively under gravity with zero magnetic recoil, zero magnets, and zero snapping sound.';
        const cableAccessorySentRe = /収納袋|ポーチ|(?<!電)袋|ケース|パッケージ|外箱|箱|梱包|バンド|結束バンド|ストラップ|カバー|タグ/;
        const cableOnlySents = posSents.concat(factSents).filter((s) => !cableAccessorySentRe.test(s));
        const cableOnlyText = cableOnlySents.join(' / ');
        const corrEvCable = rejoinIncompleteRetractionSentsJs(cleanEv.split(/[。！？!?\\n\\r]+/).map((x) => stripSnippetLabelPrefix(x)).filter(Boolean)).filter((cs) => !(isPureTruthAssuranceSentenceJs(cs) || (!cs.includes('長さ') && !cs.includes('サイズ') && !cs.includes('寸法') && isPurePriceCapOnlyMetaSentenceJs(cs)))).map((cs) => stripNegatedCorrectionSpans(cs)).join('。');
        const normDig = normCapNumericStrJs(corrEvCable).replace(/／/g, '/');
        const cmAll = [...normDig.matchAll(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗:：∶])([1-9][0-9]{1,2})\\s*(?:cm|センチ)(?![A-Za-z])/gi)].map((m) => Number(m[1]) / 100);
        const mAll = [...normDig.matchAll(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗:：∶])((?:[1-9](?:\\.[0-9]+)?|0\\.[1-9][0-9]*))\\s*(?:メートル|m(?![A-Za-z]))/gi)].map((m) => Number(m[1]));
        const distinctCableLens = new Set([...cmAll, ...mAll].map((v) => Math.round(v * 1000) / 1000));
        const nonCableDim = /(?:パッケージ|外箱|箱|梱包|収納袋|ポーチ|ケース|バンド|結束バンド|コネクタ部?|端子部?|厚さ|厚み|幅|奥行き|高さ|距離|机|デスク|部屋|棚)[^。！？!?\\n]{0,16}[0-9.]+\\s*(?:cm|m|センチ|メートル)/i.test(normDig);
        const cableLenAmbig = distinctCableLens.size >= 2 || nonCableDim || hasMalformedSepCapJs(normDig) || /[\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄∕÷⧸╱⟋➗]|に満た(?:ない|ず)|に届か(?:ない|ず)|を?(?:超え|越え|上回|下回)|(?:[2-9２-９二三四五六七八九十]|複数|何)(?:本|個|セット|つ)分|(?:合計|総計|トータル)の?長さ/.test(normDig) || ((cmAll.length || mAll.length) && /変更|訂正|誤り|旧商品|旧モデル|または|もしくは|あるいは|[0-9]\\s*(?:cm|m|センチ|メートル)?\\s*(?:[〜~～\\-－–—―]|から|か)\\s*[0-9]+\\s*(?:cm|m|センチ|メートル)|(?:約|およそ|最大|最小|最低)\\s*[0-9]|[0-9]\\s*(?:cm|m|センチ|メートル)?\\s*(?:半|半分|弱|強|未満|以下|以内|以上|超(?![え])|足らず|前後|程度|くらい|ぐらい|ほど|の半)/i.test(normDig));
        const normCableOnlyDig = normCapNumericStrJs(cableOnlyText).replace(/／/g, '/');
        const cmM = cableLenAmbig ? null : normCableOnlyDig.match(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗:：∶])([1-9][0-9]{1,2})\\s*(?:cm|センチ)(?![A-Za-z])/i);
        const mM = cableLenAmbig ? null : normCableOnlyDig.match(/(?<![0-9.,，．\\/／⁄∕÷⧸╱⟋➗:：∶])((?:[1-9](?:\\.[0-9]+)?|0\\.[1-9][0-9]*))\\s*(?:メートル|m(?![A-Za-z]))/i);
        const lenM = cmM ? (Number(cmM[1]) / 100) : (mM ? Number(mM[1]) : 0);
        const lenLabel = cmM ? (cmM[1] + 'cm') : (mM ? (mM[1] + 'm') : '');
        const matSrc = cableOnlyText + ' ' + fullName;
        const isBraided = /編み込み|メッシュ編/.test(matSrc);
        const isNylon = /ナイロン/.test(matSrc) && !isBraided;
        const isSilicone = /シリコン/.test(matSrc);
        const cableMatCount = Number(isBraided) + Number(isNylon) + Number(isSilicone);
        const matWord = cableMatCount >= 2 ? '' : (isBraided ? '編み込み' : (isNylon ? 'ナイロン素材' : (isSilicone ? 'シリコン素材' : '')));
        const bedShort = /(?:ベッド|枕).{0,14}(?:短すぎ|短い|届かな)/.test(corrEv);
        const hasBoundBedSlack = hasBoundBedroomCableSlack(cableOnlySents, cleanEv);
        const otherCableDefect = negSents.some((ns) => !/(?:ベッド|枕).{0,14}(?:短すぎ|短い|届かな)/.test(ns));
        if (cableLenAmbig || cableMatCount >= 2) {
          res.cautions.push('ケーブルの長さまたは素材が複数・付属品混在で単一仕様を確定できないため台本出力を保留しました。');
          return res;
        } else if (bedShort && !otherCableDefect && isPureCableSpecDocument(cleanEv, true)) {
          if (lenM > 0 && lenM <= 0.6) {
            const lDisp = lenLabel;
            const mP = matWord ? (matWord + 'でかさばらないから') : 'コードが余って邪魔にならないから';
            res.cautions.push('長さ' + lDisp + 'でベッド周りには短い旨の記載があるため、枕元余裕訴求を禁止しデスク・手元短距離用途に限定しました。');
            res.customEps.skeptic_flip = {
              angle_id: 'skeptic_flip', evidence_backed: true,
              title: '枕元には短い' + lDisp + '・手元モバイル用の正直サイズ切り分け編（原文準拠）',
              demand_vs: '長さを確認せず買うとベッド周りでは届かない短いケーブルの注意点',
              scene_summary: '長さ' + lDisp + 'のためベッドには使わず机の上や手元充電用としてすっきり使う切り分け',
              benefit_core: lDisp + 'の短めサイズで手元で余らずすっきり繋げる',
              lines_3clip: [
                'このコード、長さが' + lDisp + 'だからベッドの枕元で使うには短すぎた。',
                'そのぶん' + mP + '、机の上や手元で繋ぐ用にしてる。',
                compressToBudget(lDisp + 'の短めを探すなら' + fullName + '、左下で見てみて。', 38),
              ],
            };
            res.recAngle = 'skeptic_flip';
          } else {
            res.cautions.push('ベッドでは短い旨の不満のみが確認され、肯定できる利用場面が未確定のため台本出力を保留しました。');
            return res;
          }
        } else if (lenM >= 1.5 && !negSents.length && hasBoundBedSlack) {
          const lDisp = lenM + 'メートル';
          const ctaMat = (matWord && !fullName.includes(matWord)) ? ('寝室用の' + matWord + 'コードなら') : '寝室用の長いコードなら';
          const sheathEn = isBraided ? 'braided outer weave' : 'supple cable jacket';
          res.kfOv = {
            shot_genre: 'Raw unedited vertical 9:16 mobile camera-roll frame (24mm native wide-angle lens, deep lived-in bedroom focus without fake portrait blur)',
            kf1_subject: 'an unretouched hand holding the exact long charging cable from @Image1 in the upper-center frame (keeping its exact cable outer sheath texture, connector housing, color, and brand mark untouched) beside a crumpled cotton pillow and bedside nightstand',
            kf2_subject: 'close palm-distance handheld mobile view of @Image1 plugged into a smartphone on a lived-in cotton bedsheet in the upper-center frame with a generous relaxed slack loop draping loosely from the bedside nightstand under gravity',
            kf2_evidence: 'supple tangle-free drape across the cotton bedsheet folds and honest room light along the ' + sheathEn,
            kf3_subject: 'casual chest-height handheld mobile view of @Image1 loosely coiled beside a smartphone on the bedroom nightstand in the upper-center frame with sharp unaltered brand lettering',
            kf3_evidence: 'clean connector housing finish and real nightstand contact shadow',
            context_rest: 'a lived-in Japanese bedroom nightstand and cotton bedsheet in deep natural smartphone focus behind, tilted slightly downward so bare sheet or wood fills the lower third of the frame',
          };
          res.shotOv.clip1_shots_3 = [
            ['24mm chest-height first-person bedroom handheld mobile POV with organic wrist sway', 'starting mid-motion as a hand plugs the exact long cable @Image1 into a smartphone beside a cotton pillow on the bed', 'crisp USB-C connector click and cotton sheet rustle'],
            ['casual wide downward handheld mobile view', 'showing a generous relaxed slack loop of @Image1 draping loosely from the nightstand onto the bedsheet with zero tension', 'soft cord settle across bedsheet'],
            ['close palm-distance handheld mobile inspection', 'moving the phone closer to the ' + sheathEn + ' resting slack across the lived-in cotton bedsheet', 'faint linen fabric rustle'],
          ];
          res.shotOv.clip2_shots_3 = [
            ['24mm first-person bed handheld mobile POV with natural body-roll sway', 'shifting the connected smartphone sideways across the pillow as if rolling over in bed while plenty of @Image1 slack stays loose and un-pulled', 'crumpled cotton duvet and pillow sheet rustle'],
            ['casual angled handheld mobile view toward the nightstand', 'confirming the nightstand side of @Image1 stays completely relaxed with zero taut pulling', 'light cord slide on wood'],
            ['close palm-distance handheld mobile angle', 'inspecting the reinforced connector neck and ' + sheathEn + ' of @Image1 in hand', 'light finger tap on connector collar'],
          ];
          res.shotOv.clip3_shots_3 = [
            ['24mm chest-height handheld mobile POV', 'setting @Image1 loosely coiled beside the smartphone on the wooden bedside nightstand', 'gentle cord and phone tap on wood'],
            ['close handheld mobile front view brought smoothly near @Image1', 'keeping the connector housing, brand mark, and ' + sheathEn + ' of @Image1 squarely sharp in the phone lens', 'subtle sleeve rustle'],
            ['casual downward-angled handheld mobile framing', 'holding @Image1 steady in the upper-center frame leaving bare nightstand surface across the lower third', 'natural untreated bedroom room air'],
          ];
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: '枕元のコンセントが遠くても寝返りで張らない' + lDisp + '編（原文抽出）',
            demand_vs: '枕元のコンセントが遠くて寝返りを打つたびコードがピンと張る短いケーブル',
            scene_summary: '長さが' + lDisp + 'あるためベッドの上でスマホを動かしてもたるみの余裕が残る寝室体験',
            benefit_core: lDisp + 'の長さで枕元でもコードが引っ張られない',
            lines_3clip: [
              '枕元のコンセントが遠いと、寝返りを打っただけでコードがピンと張るよね。',
              'これは長さが' + lDisp + 'あるから、ベッドで動かしても余裕が残る。',
              compressToBudget(ctaMat + fullName + '、左下から見てみて。', 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        } else if (!negSents.length && lenM > 0 && (lenLabel || matWord || negMag) && isPureCableSpecDocument(cleanEv, false) && !/ベッド|枕|寝返り|寝室|床|フロア|リビング|ソファ|車|車内|車載|後部座席|電車|新幹線|飛行機|カフェ|キッチン|台所|洗面所|浴室|お風呂|屋外|キャンプ|余裕|ゆとり|たるみ|届|以外|離れ|降り/.test(cleanEv)) {
          const bits = [lenLabel, matWord === '編み込み' ? '編み込み式' : matWord].filter(Boolean);
          if (/断線しにく/.test(corrEv)) bits.push('断線しにくい作り');
          if (negMag && !bits.length) bits.push('磁石なしの標準仕様');
          const specD = bits.length >= 2 ? (bits[0] + 'の' + bits[1]) : (bits[0] || '扱いやすい設計');
          const hasDeskEv = /デスク|机/.test(corrEv);
          const useSc = corrEv.includes('通勤') ? '通勤のカバンに入れても' : (hasDeskEv ? ((lenM > 0 && lenM <= 0.6) ? 'デスクの手元接続でも' : 'デスク周りの普段使いで') : '普段使いで');
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: specD + '・普段使いケーブル実演編（原文準拠）',
            demand_vs: '毎日抜き差しするコードの素材や長さ選びの迷い',
            scene_summary: specD + 'で' + useSc + '取り回しやすい1場面',
            benefit_core: specD + 'で用途に合わせて扱いやすい',
            lines_3clip: [
              '充電コードの長さが合わなくて、使いにくかったことない？',
              compressToBudget('これは' + specD + 'だから、' + useSc + '扱いやすい。', 38),
              compressToBudget('仕様が合う人は' + fullName + '、左下で見てみて。', 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        }
      }
      if (mechId === 'plug_in_powerbank' && !prohibSents.length) {
        const nonCaseNeg = negSents.some((ns) => !((/(?:厚い(?:スマホ)?ケース|ケースが(?:極端に)?厚い).{0,18}(?:干渉|届かない)|ケース.{0,10}厚い.{0,14}(?:干渉|届かない)/.test(ns)) && !(/全く|ぜんぜん|普通のケース|標準のケース|使えません|充電できません/.test(ns))));
        const hasExtreme = /極端に厚い/.test(corrEv);
        const hasCaveat = hasExtreme || /ケース.{0,12}(?:厚い|干渉|届かない)/.test(corrEv);
        const pbCheck = hasBoundDirectPlugPowerbank(posSents.concat(factSents), cleanEv);
        if (!nonCaseNeg && pbCheck.ok) {
          const connW = pbCheck.isFolding ? '折りたたみ端子が本体に付いてる' : '端子が本体に付いてる';
          if (!pbCheck.isFolding) {
            res.kfOv.kf1_subject = 'an unretouched hand holding the exact compact charger from @Image1 with its built-in USB-C connector ready in the upper-center frame (keeping its exact body dimensions, connector geometry, matte finish, and brand mark untouched) beside a small open daily bag and smartphone on a wooden cafe table';
            res.kfOv.kf1_evidence = 'real finger skin micro-grain, honest matte casing reflection, built-in connector clearance detail, paper coffee napkin corner nearby, and natural window shadow on wood';
            res.shotOv.clip1_shots_3 = [
              ['24mm chest-height first-person handheld mobile POV with organic wrist sway', 'starting mid-reach as a hand picks up the compact @Image1 with its built-in connector ready from beside a small open bag on a sunlit wooden cafe table', 'light casing pick-up tap on wood and bag fabric rustle'],
              ['close palm-distance handheld mobile angle with slight autofocus settle', 'lining up and clicking the built-in connector of @Image1 directly into the bottom port of the smartphone', 'crisp solid USB-C port click'],
              ['casual chest-height first-person mobile hand view', 'holding the smartphone and attached @Image1 comfortably in one hand with zero dangling cords', 'natural finger grip shift on phone case'],
            ];
          }
          const thickLabel = hasExtreme ? '極端に厚いケースは' : '厚いケースだと';
          if (hasCaveat) res.cautions.push('スマホケースが極端に厚いと端子が干渉する場合があるため、Clip 3冒頭の接続部横画と同期して形状確認を促します。');
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: '小さいバッグでコード不要・端子一体型＆ケース確認編（原文抽出）',
            demand_vs: '小さいバッグで出かける日に充電コードまで入れるとかさばる悩み',
            scene_summary: connW + 'から充電中もコードが垂れず片手でスマホを持てる体験',
            benefit_core: connW + 'ためコード無しで片手充電できる',
            lines_3clip: [
              '小さいバッグで出かける日、充電用のコードまで入れてる？',
              'これは' + connW + 'から、挿すだけでコードが垂れない。',
              compressToBudget(hasCaveat ? (thickLabel + '当たることもある' + spoken + '、左下で形を見てね。') : ('外出用ポーチに入れやすい' + fullName + '、左下から見てみて。'), 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        }
      }
      if (mechId === 'tableware_mug_kitchen' && !negSents.length && !prohibSents.length && !hasNonTargetMugApplianceSubject(posSents.concat(factSents), cleanEv)) {
        const hasDw = /食洗機(?:に(?:も)?(?:対応|使える|入れられ|入る)|で(?:も)?洗え|(?:使用)?(?:可|OK|対応))(?!不可|非対応|NG|禁止|では|じゃ|し(?:ません|ない)|せず|て(?:いません|いない))/.test(joinedPos);
        const hasDwHeight = hasDw && /食洗機.{0,14}入る高さ|入る高さ/.test(joinedPos);
        const hasMw = /(?:電子)?レンジ(?:に(?:も)?(?:対応|使える|入れられ)|で(?:も|そのまま)?(?:温められ|加熱でき|使え)|(?:使用)?(?:可|OK|対応))(?!不可|非対応|NG|禁止|では|じゃ|し(?:ません|ない)|せず|て(?:いません|いない))/.test(joinedPos);
        const has3Fingers = /(?:持ち手|取っ手|ハンドル).{0,12}指が[三3]本入(?:っ|る|り)|指が[三3]本入(?:っ|る|り).{0,10}(?:持ち手|取っ手|ハンドル)/.test(joinedPos);
        const hasEasyWash = /洗いやす/.test(joinedPos) && !/(?:庫内|フィルター|スポンジ|外箱|箱)[がはも]\\s*洗いやす/.test(joinedPos);
        const hasEasyGrip = /持ち手.{0,12}(?:握りやす|持ちやす)|(?:握りやす|持ちやす).{0,10}持ち手/.test(joinedPos);
        const grip = (has3Fingers && hasEasyWash) ? '持ち手に指が3本入って洗いやすい'
          : ((has3Fingers && hasEasyGrip) ? '持ち手に指が3本入って握りやすい'
          : (has3Fingers ? '持ち手に指が3本入る作り'
          : ((hasEasyGrip && hasEasyWash) ? '持ち手が握りやすくて洗いやすい'
          : (hasEasyGrip ? '持ち手が握りやすい' : (hasEasyWash ? 'すっきり洗いやすい' : '')))));
        const heat = (hasDw && hasMw) ? '食洗機にもレンジにも使える'
          : (hasDwHeight ? '食洗機にそのまま入る高さ'
          : (hasDw ? (/食洗機で(?:も)?洗え/.test(joinedPos) ? '食洗機で洗える' : '食洗機に対応している')
          : (hasMw ? (joinedPos.includes('そのまま') ? 'レンジでそのまま温められる' : 'レンジで温められる') : '')));
        if (heat || grip) {
          let mugBody = '';
          if (grip && heat) mugBody = 'これは' + grip + (grip.endsWith('作り') ? 'で、' : 'し、') + heat + '。';
          else if (heat) mugBody = 'これは' + heat + 'から、普段のキッチンで扱いやすい。';
          else mugBody = 'これは' + grip + (grip.endsWith('作り') ? 'だから' : 'から') + '、普段使いにちょうどいい。';
          const mugHook = (hasDw && (has3Fingers || hasEasyGrip))
            ? '持ち手が狭いマグ、気づいたら使わなくなってない？'
            : ((hasDw || hasMw) ? ('今のマグカップ、' + ((hasDw && hasMw) ? '食洗機やレンジ' : (hasDw ? '食洗機' : 'レンジ')) + 'に使えなくて出番が減ってない？') : '毎日のマグカップ、持ちにくいのを我慢して使ってない？');
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: '確認済み持ち手・食洗機・レンジ仕様準拠のマグ実演編（原文抽出）',
            demand_vs: '持ち手やお手入れ条件が合わず出番が減るマグカップ',
            scene_summary: [grip, heat].filter(Boolean).join('・') + 'キッチン体験',
            benefit_core: heat || grip,
            lines_3clip: [
              mugHook,
              compressToBudget(mugBody, 38),
              compressToBudget(((EXPLICIT_DAILY_USE_RE.test(joinedPos) && !NON_DAILY_OR_NON_MORNING_FREQ_RE.test(cleanEv)) ? '毎日出番が多い' : 'キッチンで扱いやすい') + fullName + '、左下から見てみて。', 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        }
      }
      if (mechId === 'chilled_sweets_bakery' && !negSents.length && !prohibSents.length) {
        const cleanEvThaw = rejoinIncompleteRetractionSentsJs(cleanEv.split(/[。！？!?\\n\\r]+/).map((x) => stripSnippetLabelPrefix(x)).filter(Boolean)).filter((ts) => ts.includes('解凍') || ts.includes('時間') || !(isPureTruthAssuranceSentenceJs(ts) || isPurePriceCapOnlyMetaSentenceJs(ts))).join('。');
        const allTimeMentions = cleanEvThaw.match(/[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:時間半|時間|分|秒)/g) || [];
        const hasSubHourOrMulti = allTimeMentions.length >= 2 || THAW_EXTRA_STEP_OR_COOK_VETO_RE.test(cleanEvThaw);
        const cleanEvThNorm = normCapNumericStrJs(cleanEvThaw);
        let thawUnappr = hasMalformedSepCapJs(cleanEvThNorm) || /[0-9０-９]\\s*[\\/／⁄∕÷⧸╱⟋➗:：∶]\\s*[0-9０-９]+\\s*時間|変更|訂正|誤り|旧商品|旧モデル|または|もしくは|あるいは|不要|不必要|必要[はがも]?\\s*(?:ない|ありません|なし)|禁止|しないで|溶け|水っぽ|パサつ|失敗|に満た(?:ない|ず)|に届か(?:ない|ず)|を?(?:超え|越え|上回|下回)|(?:と|プラス|＋|\\+)\\s*(?:少々|少し)|[0-9０-９]\\s*(?:時間)?\\s*(?:[〜~～\\-－–—―]|から|か)\\s*[0-9０-９]+\\s*時間|(?:約|およそ|最大|最小|最低)\\s*[0-9０-９]|[0-9０-９]\\s*(?:時間)?\\s*(?:半分|半量|弱|強|未満|以下|以内|以上|超(?![え])|足らず|前後|程度|くらい|ぐらい|ほど|の半)/.test(cleanEvThNorm) || /[\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁄∕÷⧸╱⟋➗]/.test(cleanEvThNorm);
        const affThawRe = /^\\s*(?:食べる前に[、，\\s]*)?((?:冷蔵庫で|冷蔵室で|常温で|室温で|自然解凍で)\\s*[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*時間(?:半)?)\\s*解凍(?:して(?:から)?\\s*お皿に(?:(?:出し|盛っ)(?:ます|て(?:ください|下さい)?)|(?:出す|盛る)だけ(?:です|だ)?)|してから(?:お皿に(?:出し|盛っ)て)?(?:食べ(?:ます|て(?:ください|下さい)?|られ(?:ます|る))|お召し上がり(?:ください|下さい)|切り分け(?:ます|て)))\\s*$/;
        const pureSpecSentRe = /^\\s*(?:価格|定価|税込|内容量)?\\s*[0-9０-９,，.\\s]+(?:円|g|kg|個入り?|ホール)(?:\\s*[（(]税込[)）])?\\s*$/;
        const nonThawSents = posSents.concat(factSents).filter((s) => !affThawRe.test(s) && !(pureSpecSentRe.test(normCapNumericStrJs(s)) && !hasMalformedSepCapJs(normCapNumericStrJs(s))));
        if (nonThawSents.length) thawUnappr = true;
        const thawValid = posSents.concat(factSents).map((s) => s.match(affThawRe)).filter(Boolean);
        if (!hasSubHourOrMulti && !thawUnappr && thawValid.length === 1) {
          const tw = thawValid[0][1].replace(/\\s+/g, '').replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/．/g, '.');
          if (/常温|室温/.test(tw)) {
            res.kfOv.kf1_evidence = 'authentic crumb and cream texture, clean cross-section edges, clean ceramic glaze reflection, and natural contact shadows on the wooden table';
          }
          const hasPlateEv = AFF_THAW_PLATE_ACTION_RE.test(joinedPos);
          const hasCutEv = AFF_THAW_SLICE_ACTION_RE.test(joinedPos);
          let stepS = '';
          let bodyS = '';
          if (hasPlateEv) {
            stepS = tw + '解凍してからお皿に出すだけ';
            bodyS = 'これは食べる前に' + stepS + 'で、家でゆっくり楽しめる。';
          } else if (hasCutEv) {
            stepS = tw + '解凍してから切り分ける手順';
            bodyS = 'これは' + tw + '解凍してから切り分けられるから、家でゆっくり楽しめる。';
          } else {
            stepS = tw + '解凍してから食べる手順';
            bodyS = 'これは' + tw + '解凍してから食べられるから、家でゆっくり楽しめる。';
          }
          res.customEps.skeptic_flip = {
            angle_id: 'skeptic_flip', evidence_backed: true,
            title: stepS + 'の冷菓実演編（原文準拠）',
            demand_vs: 'お取り寄せ冷凍スイーツを家で食べる時の解凍手順の確認',
            scene_summary: stepS + 'で味わえる自宅テーブルの1場面',
            benefit_core: stepS,
            lines_3clip: [
              'お取り寄せの冷凍スイーツ、解凍の仕方で失敗したことない？',
              compressToBudget(bodyS, 38),
              compressToBudget('おうち時間用に置きたい' + fullName + '、左下から見てみて。', 38),
            ],
          };
          res.recAngle = 'skeptic_flip';
        }
      }
      let allowUnivFallback = true;
      if (mechId === 'plug_in_powerbank') allowUnivFallback = false;
      else if (mechId === 'tableware_mug_kitchen' && hasNonTargetMugApplianceSubject(posSents.concat(factSents), cleanEv)) allowUnivFallback = false;
      else if (mechId === 'cable_organizer' && !isPureCableSpecDocument(cleanEv, false)) allowUnivFallback = false;
      else if (mechId === 'skillet_steam_food' && parseSkilletWaterOilRules(cleanEv).ambiguous) allowUnivFallback = false;
      else if (mechId === 'chilled_sweets_bakery' && (((cleanEv.match(/[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:時間半|時間|分|秒)/g) || []).length >= 2) || THAW_EXTRA_STEP_OR_COOK_VETO_RE.test(cleanEv))) allowUnivFallback = false;

      if (!Object.keys(res.customEps).length && !negSents.length && !prohibSents.length && allowUnivFallback) {
        const univ = composeUniversalEvidenceEpisode(posSents.concat(factSents), spoken, fullName, mechLabel, mechId);
        if (univ) {
          res.customEps.skeptic_flip = univ;
          res.recAngle = 'skeptic_flip';
        }
      }
      if (/(毛穴|黒ずみ|シミ).{0,16}(分からな|わからな|効果な|変わらな|感じられな)/.test(cleanEv)) {
        res.cautions.push('口コミで毛穴・シミへの即効性は賛否が割れるため台詞で約束せず、メイク前後の使用感に絞る。');
      }
      if (/(量が少な|減りが早|すぐ無くな)/.test(cleanEv)) {
        res.cautions.push('大容量・長持ち誇張は避け、1回の使用感に絞る。');
      }
      return res;
    }

    function buildMuseDeepResearchPrompt(productInput, url) {
      const safeCheck = url ? isSafePublicUrl(url) : { ok: false };
      const safeUrl = safeCheck.ok ? url.trim() : '';
      const cleaned = cleanEcProductTitle(productInput || '調査対象商品');
      const pName = cleaned.spoken || productInput || '調査対象商品';
      const fName = cleaned.formal || pName;
      const cid = computeSkuCaseId(pName, cleaned.brand, fName);
      const urlPart = safeUrl ? ('（公開URL: ' + safeUrl + ' ）') : '';
      return (
        'あなたはTikTok Shop特化の事実照合リサーチャー兼脚本設計者です。商品「' + fName + '」' + urlPart + 'について、' +
        'Web検索で ①公式LPの確定ファクト（価格・容量・容器の開閉/吐出形状・洗い流し有無・対象者・薬機法区分） ②Amazon・楽天・@cosme・LIPS・Qoo10等の実在口コミ（肯定と否定・使用禁止の極性を絶対に反転させないこと）を調査し、以下の case_record.v1 JSONコードブロック1つだけを出力してください。\\n\\n' +
        '【絶対ルール】\\n' +
        '- 1クリップ（6秒）の台詞は必ず38文字以内（発話密度8.0字/秒以下）の自然な口語にする\\n' +
        '- 『成分〇種』『〇フリー』『〜なのも嬉しい』『口コミで〜』『ちょっと見て』『〜なの。』『※個人の感想です』は一切書かない\\n' +
        '- 3文の役割を守る：1文目は視聴者の困りごとか出来事から入る（『〜って大事だよね』のような決まり文句の共感や『〜する時、』の前置きで始めない。最初の区切りは22字以内）。2文目は画面で見せられる使用感を1つ、具体的な動作と場面で言う。3文目でだけ1回『左下』へ案内し、押した先で分かること（例：『左下から値段を見てみて』）を一言入れる。安い・お得などの評価は確認できた時だけ言う\\n' +
        '- 根拠が見つからない場合は readiness を "needs_evidence" にし episodes を {} にする（未確認で美容液に固定しないこと）\\n' +
        '- legal_class は次から選択: ' + Object.keys(RBRAIN.legal_classes).join(' / ') + '\\n' +
        '- container_mechanics は次から選択: ' + Object.keys(RBRAIN.container_mechanics).join(' / ') + '\\n\\n' +
        FENCE + 'json\\n' +
        '{\\n' +
        '  "case_id": "' + cid + '",\\n' +
        '  "readiness": "<根拠確認済なら ready / 未確認なら needs_evidence>",\\n' +
        '  "product": "' + pName + '",\\n' +
        '  "formal_name": "<容量・香り・色を含む公式正式商品名>",\\n' +
        '  "brand": "' + (cleaned.brand || '') + '",\\n' +
        '  "category_label": "<カテゴリ名>",\\n' +
        '  "legal_class": "<実物の法務区分>",\\n' +
        '  "proof_profile": "<skincare_serum | cosmetics_color | food_cooking | power_bank_gadget>",\\n' +
        '  "container_mechanics": "<21種の物理メカニックから実物に一致する1つ>",\\n' +
        '  "recommended_angle": "skeptic_flip",\\n' +
        '  "research_provenance": {"status": "muse_web_researched", "status_label": "Muse Web検索リサーチ済", "researched_at": "' + new Date().toISOString().slice(0, 10) + '", "sources": ["<参照した実在サイト名>"], "evidence_snippets": ["<確認した仕様・口コミ根拠1>"]},\\n' +
        '  "confirmed_facts": {"price_display": "<税込価格または未確認>", "capacity_display": "<容量・長さ・枚数または未確認>", "appearance_note": "<容器外観>", "verified_offer_text": ""},\\n' +
        '  "ng_boundaries": {"banned_terms": ["治る", "消える", "絶対", "必ず", "第1位"], "caution_note": "<使用禁止条件や注意点>"},\\n' +
        '  "buying_objections": ["<ブレーキ1>"],\\n' +
        '  "episodes": {\\n' +
        '    "skeptic_flip": {"angle_id": "skeptic_flip", "evidence_backed": true, "title": "<切り口名>", "demand_vs": "<比較対象>", "scene_summary": "<1場面>", "benefit_core": "<確認済みベネフィット1つ>", "lines_3clip": ["<0-6s 38字以内>", "<6-12s 38字以内>", "<12-18s 38字以内>"]}\\n' +
        '  }\\n' +
        '}\\n' +
        FENCE
      );
    }

    const GENERIC_CLAIM_STOPS = new Set([
      'これは', 'これなら', 'この', 'その', '仕様', '普段', '普段使', '普段使い', '生活', '毎日', '使い', '使う', '使っ', '使え',
      '使いやす', '使いやすい', '扱いやす', '扱いやすい', '取り回し', '取り入れ', '詳細', '左下', 'カート', 'チェック',
      '見て', '見てみて', '気にな', '気になっ', '探して', '探してる', 'おすすめ', '定番', 'アイテム', 'ケア', 'タイプ', 'サイズ',
      '商品', '本体', '専用', '自分', '手元', '机の上', 'デスク', 'お皿', 'おうち', '時間', '習慣', '手入れ', 'お手入れ', '手早く', '済む',
      '余裕', '残る', '進め', '進める', '助かっ', '楽しめ', '楽しめる', '取って', 'なじませ', '並べて',
      '焼く', '焼くだけ', '焼ける', '迷わず', '迷わ', 'ひいて', '加えて', '手順', '出す', '出すだけ', '出せる', '出し入れ', '温める', 'フライパン',
      '切り分け', '設計', '作り', '標準', '可能', '対応', '便利', '安心', '快適', '満足', '満足感',
      '口当たり', '味わい', '食べやす', '着やす', '着回し', '整えやす', '保ちやす', '飲み頃', '温度',
      '数日', '触れた', '鏡の前', 'そのまま', 'キヌユイ', 'マギナ', 'アンカー', 'メディキューブ',
      '箱', '外箱', '容器', 'ボトル', 'パッケージ', '外観', 'デザイン', 'カラー', '白色', '白い箱', '黒色', '緑色', '青色', '赤色',
      'パッド', 'トナーパッド', 'セラム', '美容液', '化粧水', 'クリーム', 'オイル', 'ソープ', 'サプリ', 'ケーブル', 'バッテリー', '餃子', 'パンツ', 'シート', 'マスク',
    ]);
    const CLAIM_SYNONYM_GROUPS = [
      /軽量|軽い|軽く/,
      /体型カバー|シルエット/,
      /ダマにな|溶け|溶かし/,
      /ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと/,
      /馴染|なじみ|なじむ|なじんだ|なじんで|すっとなじ|スッとなじ|伸びが良|伸びがいい/,
      /とろみ|とろっ/,
      /メイク前|下地|ファンデ|化粧ノリ|化粧のり/,
      /リピート|買い直し|2本目/,
      /ゆらぎ|生理前|季節の変わり目/,
      /クリーム|固形バーム|バーム/,
      /無香料|無臭|におい|匂いがな|匂いもな|におわ/,
      /子供|子ども/,
      /水|お水|加水/,
      /油をひいて|油と|油/,
      /水なし|水も油も使わず|水不要|水は不要|水いらず|加水不要|水を?入れず|水を?使わず|水[はを]?入れないで|水[はを]?加えないで/,
      /油なし|水も油も使わず|油不要|油は不要|油いらず|油を?ひかず|油を?引かず|油を?使わず|油[はを]?ひかないで|油[はを]?引かないで/,
      /3本|三本/,
    ];

    const PURE_CONTENT_TOK_RE = /(?:大さじ|小さじ)\\s*(?:[0-9０-９]+\\s*と\\s*[0-9０-９]+\\s*[\\/／]\\s*[0-9０-９]+|[0-9０-９一二三]+(?:\\.[0-9０-９]+|\\s*[\\/／]\\s*[0-9０-９]+)?)\\s*(?:杯半|杯)?|(?:[0-9０-９]+\\s*と\\s*[0-9０-９]+\\s*[\\/／]\\s*[0-9０-９]+|[0-9０-９]+(?:\\.[0-9０-９]+|\\s*[\\/／]\\s*[0-9０-９]+)?)\\s*(?:ml|mL|cc|カップ半|カップ|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間半|時間|秒|分|本|杯半|杯|滴)|[0-9０-９]+(?:\\.[0-9０-９]+)?|[一-龠]+|[ァ-ヶー]+|[A-Za-z]{2,12}|[Ａ-Ｚａ-ｚ]+|[\\uff65-\\uff9f]+/g;
    const HIRA_RUN_RE = /[ぁ-んー]{2,}/g;
    const SPACED_KANA_OBFUSC_RE = /(?:(?:^|[\\s　・,、.．\\/／\\-])[ぁ-んァ-ヶ]){2,}/;
    const AFFIRM_CLIP_NEG_MORPH_RE = /ない|ません|ず(?!つ)|ぬ|なくて|ないで|じゃな|ではな/;
    const AFFIRM_INTERROGATIVE_RE = /[?？]|(?:ですか|ますか|でしょうか|かしら)[。！!\\s]*$/;
    const UNNEGATED_DEFECT_PRED_RE = /(?:コード|ケーブル|端|先)[がはも]?(?:垂れ|たれ)(?:る|ます|まし|た|て|てる|ている|てい|ちゃう|ちゃっ|てしま|やす|がち)|(?:ファンデ|メイク|化粧|下地|首元)[がはも]?(?:よれ|ヨレ|崩れ|くずれ)(?:る|ます|まし|た|て|てる|ている|てい|ちゃう|ちゃっ|てしま|やす|がち)|(?:壊れ|こわれ|折れ|おれ|破れ|やぶれ|割れ|われ|欠け|漏れ|もれ|焦げ|こげ|剥がれ|はがれ|外れ|はずれ|倒れ|こぼれ|汚れ|よごれ|詰ま|つま|断線し|断線す|故障し|破損し|劣化し|錆び|さび|腐り|くさり|絡ま|からま|干渉し|邪魔にな)(?:る|ます|まし|た|て|てる|ている|てい|ちゃう|ちゃっ|てしま|やす|がち)|(?:コード|ケーブル)[がはも]?(?:張る|張り|張っ|はる|はっ|引っ張られ(?!な|ず))|(?:ベタつ|べたつ|ペタつ|ぺたつ|パサつ|ぱさつ|ゴワつ|ごわつ|ヌルつ|ぬるつ|ギトつ|ピリピリし|ヒリヒリし|チクチクし)(?:く|き|いて|いた|きやす|きがち)(?!にく|づら)|(?:ダマ|だま|シワ|しわ|毛玉)に(?:なる|なり(?!にく)|なっ)|(?:白浮き|白残り|突っ張り|つっぱり|結露|色落ち|型崩れ|生焼け|吹きこぼれ|失敗|後悔)(?:する|します|して|した|しちゃ|しがち)|(?:使い|扱い|飲み|食べ|洗い|溶け|溶かし|なじみ|馴染み|伸び|広がり|まとまり|整え|持ち|握り|出し|入れ|出し入れし|切り|焼き|温め|剥がし|拭き|すすぎ|落とし|着|履|続け|始め|選び)(?:にく|づら)|(?:使いやす|扱いやす|飲みやす|食べやす|洗いやす|溶けやす|なじみやす|持ちやす|握りやす|続けやす|良|よ|いい|きれい|清潔|衛生的|快適|便利|安心|なめらか|濃厚|ジューシー|パリパリ|しっとり|もっちり|さらっと|すっきり)(?:く(?:は)?ない|く(?:は)?ありません|じゃ(?:ない|ありません)|では(?:ない|ありません))/;
    const BAD_ROLE_INVERSION_RE = /(?:ピンセット|スパチュラ|スポイト|ポンプ|フライパン|電子レンジ|レンジ|オーブン|トースター|冷蔵庫|冷凍庫|食洗機|洗濯機)を[^。、！？!?]{0,12}(?:取っ|取り|取る|塗っ|塗り|なじませ|すくっ|すくい|拭い|拭き|ひと拭き|並べて|焼い|焼く|焼け|温め|解凍|洗っ|洗い|洗え|飲ん|食べ|入れ|出し|盛っ)|[0-9０-９一二三]+\\s*(?:枚|滴|粒|個|本|包)で[^。、！？!?]{0,10}(?:ピンセット|スパチュラ|スポイト|ポンプ|容器|ボトル|箱|缶|袋)を|(?:スマホ|スマートフォン|iPhone|パソコン|PC|タブレット|イヤホン|バッグ|ポーチ|ベッド|机|デスク|コンセント)[がはも](?:[^。、！？!?]{0,10})?(?:本体|端子|折りたたみ端子|直挿し端子|コネクタ|コード|ケーブル)に(?:付い|つい|内蔵|搭載|一体)|(?:端子|折りたたみ端子|直挿し端子|コネクタ|コード|ケーブル|本体)[がはも](?:スマホ|スマートフォン|iPhone|パソコン|PC|イヤホン|バッグ|ポーチ|ベッド|机|デスク)に(?:付い|つい|内蔵|搭載|一体)|(?:コード|ケーブル)[がはも](?:本体|端子)に(?:付い|つい)|(?:本体|スマホ|スマートフォン|iPhone|端子|折りたたみ端子|直挿し端子|コネクタ|コード|ケーブル)の(?:付い|つい|内蔵|搭載)|(?:本体|スマホ|スマートフォン|端子|折りたたみ端子|直挿し端子|コネクタ)[がはも](?:垂れ|たれ)|(?:食洗機|電子レンジ|レンジ|冷蔵庫|冷凍庫|洗濯機|フライパン)(?:に|で)指が|持ち手(?:に|で)(?:温め|解凍|洗え|そのまま入)|食洗機(?:で|に)[^。、！？!?]{0,12}(?:温め|加熱|解凍|焼い|焼く|焼け)|(?:電子レンジ|(?<!ク)レンジ(?!ング))(?:で|に)[^。、！？!?]{0,12}(?:洗っ|洗い|洗え|丸洗い|すすぎ|すすぐ|すすげ)|(?:冷蔵庫|冷蔵室|冷凍庫)(?:で|に)[^。、！？!?]{0,12}(?:温め|加熱|焼い|焼く|焼け|蒸し焼き|洗っ|洗い|洗え)|ピンセットで(?:肌|顔|頬|鼻|おでこ|首|手)を?(?:拭|ひと拭き|塗|なじませ)|スパチュラで(?:肌|顔|頬|鼻|目元)を?(?:洗|拭|ひと拭き)/;
    const REPEATED_ACTION_PHRASE_RE = /([一-龠ァ-ヶー]{2,8}(?:だけ|して|すると|取って|押して|塗って|拭いて|洗って|温めて|解凍して|並べて|焼いて|挿すだけ|ひと拭き))[^。]{0,10}\\1|([一-龠ァ-ヶー]{1,8}[ぁ-ん]{1,5})(?:[、，\\s・]|さらに|また)*\\2|([ぁ-ん]{2,6}(?:いて|いで|って|んで|して|えて|れて|けて|べて|めて|だけ))(?:[、，\\s・]|さらに|また)*\\3|([一-龠]{1,6})(?:いて|いで|って|んで|して|えて|れて|けて|べて|めて)[、，\\s]*\\4(?:[くぐすつぬぶむるうえけせてねべめれ]|ます|まし|た|て)|([一-龠ァ-ヶー]{2,8})(?:と|や|・|\\s)+\\5/;
    const DIM_QTY_SEP_PAT_SRC = '(?:の(?:量|分量|長さ|重さ|重量|容量|出力|時間|本数|枚数|回数|価格|値段))?[はがもをにでと、，,:：＝=→\\\\s（(「『【]*';
    const MISMATCHED_DIM_QTY_RE = new RegExp(
      '長さ' + DIM_QTY_SEP_PAT_SRC + '[0-9０-９.]+\\\\s*(?:ml|mL|cc|g|kg|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))|' +
      '(?:重さ|重量)' + DIM_QTY_SEP_PAT_SRC + '[0-9０-９.]+\\\\s*(?:ml|mL|cc|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))|' +
      '出力' + DIM_QTY_SEP_PAT_SRC + '[0-9０-９.]+\\\\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh)|' +
      '(?:容量|内容量)' + DIM_QTY_SEP_PAT_SRC + '(?:(?:大さじ|小さじ)\\\\s*[0-9０-９.\\\\/／一二三]+\\\\s*杯?|[0-9０-９.]+\\\\s*(?:cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|本|枚|滴|円|W(?![A-Za-z])))|' +
      '(?:1回|一回)' + DIM_QTY_SEP_PAT_SRC + '[1-9][0-9]+\\\\s*(?:ml|mL|g|kg|mAh|Wh|W(?![A-Za-z]))|' +
      '解凍' + DIM_QTY_SEP_PAT_SRC + '(?:(?:大さじ|小さじ)\\\\s*[0-9０-９.\\\\/／一二三]+\\\\s*杯?|[0-9０-９.]+\\\\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|杯|本|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z])))|' +
      '[0-9０-９.]+\\\\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|杯|本|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))[）)」』】、，\\\\s]*解凍|' +
      '指' + DIM_QTY_SEP_PAT_SRC + '[0-9０-９一二三]+\\\\s*(?:ml|mL|cc|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|時間|分|秒|杯|枚|粒|滴|円|mAh|Wh|W(?![A-Za-z]))',
      'i'
    );
    const DIRECT_WATER_OWNER_PRE_RE = /(?<!化粧)(?<!香)(?<!防)(?<!撥)(お?水(?!餃子))(?:(を|は|が|も))?[ \\t]*$/;
    const DIRECT_OIL_OWNER_PRE_RE = /((?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)(?:(を|は|が|も))?[ \\t]*$/;
    const COORD_OIL_PRE_RE = /(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油\\s*(?:と|や|も|・|、|，|および|及び)\\s*$/;
    const COORD_WATER_PRE_RE = /(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)\\s*(?:と|や|も|・|、|，|および|及び)\\s*$/;
    function normFwLatinJs(sFw) {
      return String(sFw || '').replace(/[Ａ-Ｚａ-ｚ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0));
    }
    function verifyFailClosedWoQtyOwnershipCoreJs(txtRaw, woObj, qtyReObj, mechIdVal, lblVal) {
      const txtN = normFwLatinJs(txtRaw);
      if (MISMATCHED_DIM_QTY_RE.test(txtN)) {
        return { ok: false, err: lblVal + ' に物理量と単位の不整合な組み合わせが含まれています' };
      }
      if (mechIdVal === 'plug_in_powerbank' && new RegExp('(?:容量|バッテリー)' + DIM_QTY_SEP_PAT_SRC + '[0-9０-９.]+\\\\s*(?:g|kg)\\\\b', 'i').test(txtN)) {
        return { ok: false, err: lblVal + ' のバッテリー容量単位が不整合です' };
      }
      const isWoCtx = (
        mechIdVal === 'skillet_steam_food'
        || woObj.ambiguous
        || woObj.needsWater || woObj.waterFree || woObj.needsOil || woObj.oilFree
        || /加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油/.test(txtN)
      );
      if (!isWoCtx) return { ok: true, err: '' };
      const cookingUnits = new Set(['ml', 'mL', 'cc', 'カップ', 'カップ半', 'g', 'kg', '秒', '分', '時間', '時間半', '杯', '杯半', '滴']);
      for (const qmC of txtN.matchAll(qtyReObj)) {
        const uC = String(qmC[7] || '');
        const isCookQ = Boolean(qmC[1]) || cookingUnits.has(uC) || ['ml', 'cc', 'g', 'kg'].includes(uC.toLowerCase());
        if (!isCookQ) continue;
        const preC = txtN.slice(0, qmC.index);
        const postC = txtN.slice(qmC.index + qmC[0].length);
        if (/^\\s*の\\s*(?:(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)/.test(postC)) {
          return { ok: false, err: lblVal + ' の調理分量（' + qmC[0].trim() + '）の修飾対象が曖昧または不整合です' };
        }
        const mwP = DIRECT_WATER_OWNER_PRE_RE.exec(preC);
        const moP = DIRECT_OIL_OWNER_PRE_RE.exec(preC);
        if (mwP) {
          const beforeIng = preC.slice(0, mwP.index);
          const hasPart = Boolean(mwP[2]);
          if (COORD_OIL_PRE_RE.test(beforeIng) && (hasPart || woObj.oWord !== '油')) {
            return { ok: false, err: lblVal + ' の調理分量（' + qmC[0].trim() + '）の対象食材が並列で確定できません' };
          }
          if (COORD_WATER_PRE_RE.test(beforeIng)) {
            return { ok: false, err: lblVal + ' に水の並列重複が含まれています' };
          }
          const gotW = normalizeQtyToken('水' + qmC[0]);
          const expW = normalizeQtyToken(woObj.wWord);
          if (woObj.ambiguous || !woObj.needsWater || gotW !== expW) {
            return { ok: false, err: lblVal + ' の水分量（' + qmC[0].trim() + '）が根拠原文の水分量と一致しません' };
          }
        } else if (moP) {
          const beforeIng = preC.slice(0, moP.index);
          const hasPart = Boolean(moP[2]);
          if (COORD_WATER_PRE_RE.test(beforeIng) && (hasPart || woObj.wWord !== 'お水')) {
            return { ok: false, err: lblVal + ' の調理分量（' + qmC[0].trim() + '）の対象食材が並列で確定できません' };
          }
          if (COORD_OIL_PRE_RE.test(beforeIng)) {
            return { ok: false, err: lblVal + ' に油の並列重複が含まれています' };
          }
          let gotO = normalizeQtyToken('油' + qmC[0]);
          if (/大さじ|小さじ/.test(gotO) && !(gotO.endsWith('杯') || gotO.endsWith('杯半'))) gotO += '杯';
          const expO = normalizeQtyToken(woObj.oWord);
          if (woObj.ambiguous || !woObj.needsOil || gotO !== expO) {
            return { ok: false, err: lblVal + ' の油分量（' + qmC[0].trim() + '）が根拠原文の油分量と一致しません' };
          }
        } else {
          return { ok: false, err: lblVal + ' の調理分量（' + qmC[0].trim() + '）の対象食材を確定できないため出力を停止しました' };
        }
      }
      return { ok: true, err: '' };
    }
    const WO_OR_FRY_PROC_MENTION_RE = /加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油|蒸し焼き|焼(?:く|け|き|い)|フライパン(?:で|に|へ)|並べ(?:て|る)|火にかけ|蓋をして|フタをして|ふたをして|加熱するだけ/;
    function stripPureWoMetaPhrasesCoreJs(sWo, prodP = '', formalP = '') {
      let outWo = String(sWo || '');
      for (const nmWo of [formalP, prodP]) {
        if (nmWo && (nmWo.includes('焼') || nmWo.includes('水') || nmWo.includes('油'))) {
          outWo = outWo.split(nmWo).join(' ');
        }
      }
      outWo = outWo.replace(/焼く(?:時|とき)(?:、|の|に|は|も)/g, ' ');
      return outWo.replace(/(?:(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油[やと・](?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)[やと・](?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)の?(?:加減|分量|量|割合|条件(?:厳密一致)?)/g, ' ');
    }
    function verifyCookingActionPolarityCoreJs(txtRaw, woObj, allowOilPour, lblVal, checkPolarity = true) {
      const sAp = String(txtRaw || '');
      if (/(?:(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)[はがもを：:、，\\s（(]*[0-9０-９]+(?![0-9０-９.\\/／と]*\\s*(?:ml|mL|cc|カップ|g|kg|杯|秒|分|時間|滴))/.test(sAp)) {
        return { ok: false, err: lblVal + ' の水・油分量に単位が欠落しています' };
      }
      if (/(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)\\s*(?:[をはがもで]\\s*)?(?:[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))?\\s*(?:[をはがもで]\\s*)?(?:ひい|引い|ひく|引く|ひき|引き|ひかれ|引かれ)/.test(sAp)) {
        return { ok: false, err: lblVal + ' の水に対する調理動作（ひく）が不適切です' };
      }
      if (/(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油\\s*(?:[をはがも]\\s*)?(?:(?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?|[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))?\\s*で蒸し焼き/.test(sAp)) {
        return { ok: false, err: lblVal + ' の油に対する調理動作（蒸し焼き）が不適切です' };
      }
      if (!allowOilPour && /(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油\\s*(?:[をはがも]\\s*)?(?:(?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?|[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))?\\s*(?:[をはがも]\\s*)?(?:加え|入れ|足し|足す|注い|注ぎ|注ぐ|加わ)/.test(sAp)) {
        return { ok: false, err: lblVal + ' の油に対する調理動作が根拠原文（油をひく）と一致しません' };
      }
      if (checkPolarity && !woObj.ambiguous) {
        if ((woObj.needsWater || woObj.needsOil) && /(?:並べて|そのまま|フライパン(?:で|に|へ)|家で)\\s*焼くだけ|(?:^|[、。！？!?\\s]|[はがも])焼くだけ/.test(sAp)) {
          return { ok: false, err: lblVal + ' が必須の加水・油工程に対し『焼くだけ』と工程省略を断定しており矛盾しています' };
        }
        if (woObj.needsOil && /(?<!化粧)(?<!香)(?<!防)(?<!撥)(?:お?水(?!餃子)|水[0-9０-９.\\/／と]*\\s*(?:ml|mL|cc|カップ半|カップ)?)(?:だけ|のみ)(?:で|を)/.test(sAp)) {
          return { ok: false, err: lblVal + ' の『水だけ』表現が必須の油工程と矛盾しています' };
        }
        if (woObj.needsWater && /(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油(?:(?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?)?(?:だけ|のみ)(?:で|を)/.test(sAp)) {
          return { ok: false, err: lblVal + ' の『油だけ』表現が必須の加水工程と矛盾しています' };
        }
        if (woObj.needsWater && /水なし(?!では)|水も油も使わず|水いらず|加水不要|(?<!化粧)(?<!香)(?<!防)(?<!撥)(?:お?水(?!餃子)|加水)(?:\\s*[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))?(?:[^。！？!?]{0,20})?(?:は|が|も|を)?\\s*(?:不要|不必要|なし(?!では)|無し(?!では)|いらず|要らず|いりません|(?:使わ|入れ|加え|足さ|注が)(?:ず|ない|ません))/.test(sAp)) {
          return { ok: false, err: lblVal + ' が調理根拠（加水必要）に対し『水なし・不使用』と矛盾しています' };
        }
        if (woObj.waterFree && /(?:(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)|水[0-9０-９.\\/／と]*\\s*(?:ml|mL|cc|カップ半|カップ)?)を?(?:加え|入れ|足し|注い|注ぎ)|加水し|蒸し焼き/.test(sAp)) {
          return { ok: false, err: lblVal + ' が調理根拠（加水不要）に対し加水・蒸し焼きと矛盾しています' };
        }
        if (woObj.needsOil && /油なし(?!では)|水も油も使わず|油をひかず|油いらず|油不要|(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油(?:\\s*(?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?)?(?:[^。！？!?]{0,24})?(?:は|が|も|を)?\\s*(?:不要|不必要|なし(?!では)|無し(?!では)|いらず|要らず|いりません|(?:使わ|入れ|加え|ひか|引か)(?:ず|ない|ません))/.test(sAp)) {
          return { ok: false, err: lblVal + ' が調理根拠（油必要）に対し『油なし・不使用』と矛盾しています' };
        }
        if (woObj.oilFree && /油(?:大さじ|小さじ|[0-9０-９.\\/／]|と[0-9０-９]|杯|半|\\s)*を?(?:ひい|引い|ひく|引く|ひき|引き|加え|入れ)/.test(sAp)) {
          return { ok: false, err: lblVal + ' が調理根拠（油不要）に対し油使用と矛盾しています' };
        }
      }
      return { ok: true, err: '' };
    }
    function verifyCookingWoCompletenessCoreJs(txtCook, lblCook, woObj, allowSteamAct, allowOilPourAct) {
      const sCook = String(txtCook || '');
      const apRes = verifyCookingActionPolarityCoreJs(sCook, woObj, allowOilPourAct, lblCook, true);
      if (!apRes.ok) return apRes;
      const wHitsC = Array.from(sCook.matchAll(/加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)/g));
      const oHitsC = Array.from(sCook.matchAll(/(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油/g));
      if (wHitsC.length > 1) return { ok: false, err: lblCook + ' に水の指示が複数回重複しています' };
      if (oHitsC.length > 1) return { ok: false, err: lblCook + ' に油の指示が複数回重複しています' };
      if ((sCook.match(/蒸し焼き/g) || []).length > 1) return { ok: false, err: lblCook + ' に蒸し焼き指示が重複しています' };

      if (woObj.needsWater) {
        if (wHitsC.length !== 1) return { ok: false, err: lblCook + ' に必須の加水工程（' + woObj.wWord + '）が欠落しています' };
        const wmC = wHitsC[0];
        if (wmC[0] === '加水' && woObj.wWord !== 'お水') return { ok: false, err: lblCook + ' に必須の水分量（' + woObj.wWord + '）が欠落しています' };
        const afterWC = sCook.slice(wmC.index + wmC[0].length);
        let afterWqC = afterWC;
        let preWWo = false;
        if (woObj.wWord !== 'お水') {
          const mWqC = afterWC.match(/^\\s*(を\\s*)?([0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))/);
          if (!mWqC || normalizeQtyToken('水' + mWqC[2]) !== normalizeQtyToken(woObj.wWord)) {
            return { ok: false, err: lblCook + ' の水分量が根拠原文（' + woObj.wWord + '）と一致しません' };
          }
          preWWo = Boolean(mWqC[1]);
          afterWqC = afterWC.slice(mWqC[0].length);
        } else if (/^\\s*(?:を\\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])/.test(afterWC)) {
          return { ok: false, err: lblCook + ' に根拠原文にない水分量が指定されています' };
        }
        if (wmC[0] === '加水') {
          if (!/^\\s*して/.test(afterWqC)) return { ok: false, err: lblCook + ' の加水動作が不適切です' };
        } else if (preWWo) {
          if (!/^\\s*(?:加え|入れ|足し|注い|注ぎ)(?:て|る|ます)/.test(afterWqC)) {
            return { ok: false, err: lblCook + ' の水に対する調理動作が根拠原文と一致しません' };
          }
        } else if (!(/^\\s*を?(?:加え|入れ|足し|注い|注ぎ)(?:て|る|ます)/.test(afterWqC) || (allowSteamAct && /^\\s*で蒸し焼き/.test(afterWqC)))) {
          return { ok: false, err: lblCook + ' の水に対する調理動作が根拠原文と一致しません' };
        }
      } else if (woObj.waterFree) {
        if (wHitsC.length !== 1 || !/水なし(?!では)|水も油も使わず|水を?(?:入れず|使わず|加えず)|加水不要/.test(sCook)) {
          return { ok: false, err: lblCook + ' に『水なし（加水不要）』の条件が欠落しています' };
        }
      } else if (wHitsC.length !== 0) {
        return { ok: false, err: lblCook + ' に根拠原文にない水の言及が含まれています' };
      }

      if (woObj.needsOil) {
        if (oHitsC.length !== 1) return { ok: false, err: lblCook + ' に必須の油工程（' + woObj.oWord + '）が欠落しています' };
        const omC = oHitsC[0];
        const afterOC = sCook.slice(omC.index + omC[0].length);
        let afterOqC = afterOC;
        let preOWo = false;
        if (woObj.oWord !== '油') {
          const mOqC = afterOC.match(/^\\s*(を\\s*)?((?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?|[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))/);
          if (!mOqC) return { ok: false, err: lblCook + ' に必須の油分量（' + woObj.oWord + '）が欠落しています' };
          let gotOC = normalizeQtyToken('油' + mOqC[2]);
          if (/大さじ|小さじ/.test(gotOC) && !(gotOC.endsWith('杯') || gotOC.endsWith('杯半'))) gotOC += '杯';
          if (gotOC !== normalizeQtyToken(woObj.oWord)) {
            return { ok: false, err: lblCook + ' の油分量が根拠原文（' + woObj.oWord + '）と一致しません' };
          }
          preOWo = Boolean(mOqC[1]);
          afterOqC = afterOC.slice(mOqC[0].length);
        } else if (/^\\s*(?:を\\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])/.test(afterOC)) {
          return { ok: false, err: lblCook + ' に根拠原文にない油分量が指定されています' };
        }
        const validOilActC = preOWo
          ? (/^\\s*(?:ひいて|引いて|ひく|引く|ひき|引き)/.test(afterOqC) || (allowOilPourAct && /^\\s*(?:入れ|加え)(?:て|る|ます)/.test(afterOqC)))
          : (
            /^\\s*を?(?:ひいて|引いて|ひく|引く|ひき|引き)/.test(afterOqC)
            || (woObj.needsWater && /^\\s*と\\s*(?:お?水|水[0-9０-９])/.test(afterOqC))
            || (allowOilPourAct && /^\\s*を?(?:入れ|加え)(?:て|る|ます)/.test(afterOqC))
          );
        if (!validOilActC) return { ok: false, err: lblCook + ' の油に対する調理動作が根拠原文と一致しません' };
      } else if (woObj.oilFree) {
        if (oHitsC.length !== 1 || !/油なし(?!では)|水も油も使わず|油を?(?:ひかずに?|引かずに?|使わず)|油不要/.test(sCook)) {
          return { ok: false, err: lblCook + ' に『油なし（油不要）』の条件が欠落しています' };
        }
      } else if (oHitsC.length !== 0) {
        return { ok: false, err: lblCook + ' に根拠原文にない油の言及が含まれています' };
      }
      const scVerbC = sCook.replace(/水を?(?:入れず|使わず|加えず)|油を?(?:ひかずに?|引かずに?|使わず)|水も油も使わず/g, ' ');
      const spreadVCnt = (scVerbC.match(/(?:ひい|引い)(?:て|た)|(?:ひく|引く)|(?:ひき|引き)ます/g) || []).length;
      const addVCnt = (scVerbC.match(/(?:加え|入れ|足し|注い|注ぎ)(?:て|る|ます)/g) || []).length;
      const maxSpreadV = woObj.needsOil ? 1 : 0;
      const maxAddV = (woObj.needsWater ? 1 : 0) + ((woObj.needsOil && allowOilPourAct && spreadVCnt === 0) ? 1 : 0);
      if (spreadVCnt > maxSpreadV || addVCnt > maxAddV) {
        return { ok: false, err: lblCook + ' に調理動作（加える／入れる／ひく等）の重複指示が含まれています' };
      }
      return { ok: true, err: '' };
    }
    const NP_PAIR_RE = /([0-9０-９.\\/／]*[一-龠ァ-ヶーA-Za-z]{1,14})(が|を|に|へ|で|から|だけ|も|(?<!落)と(?!せ|さ|し|す|れ|ら|り|る))/g;
    const MICRO_CLAUSE_SPLIT_RE = /[。！？!?、，・]+|だけで|てから|れて|えて|える|られる|から|ので|(?<=[い])し/;
    const STRUCTURAL_NP_NOUNS = new Set([
      'これ', 'それ', '私', '自分', '家', '普段', '普段使い', '生活', '手元', '机', '上',
      '手順', '仕様', '習慣', '時間', '終わり', '左下', 'カート', '詳細', '形', '人', '方',
      '出番', '相性', '場所', '用途', '特徴', '作り', '設計', '用', '前', '次', 'サッ', '清潔',
      '気', '手軽', '用意', 'スムーズ', '手元実演', '場面', '1場面',
    ]);
    const SPOKEN_INABILITY_OR_ABSENCE_RE = /付いて(?:ない|いない|ません|おらず)|ついて(?:ない|いない|ません)|入って(?:ない|いない|ません)|はいって(?:ない|いない|ません)|内蔵して(?:ない|いない|ません)|搭載して(?:ない|いない|ません)|付属して(?:ない|いない|ません)|対応して(?:ない|いない|ません)|でき(?:ない|ません|ず)|使え(?:ない|ません|ず)|洗え(?:ない|ません|ず)|溶け(?:ない|ません|ず)|焼け(?:ない|ません|ず)|飲め(?:ない|ません|ず)|食べられ(?:ない|ません|ず)|着られ(?:ない|ません|ず)|入ら(?:ない|ず)|届か(?:ない|ず)|進め(?:ない|ません|ず)|挿せ(?:ない|ません|ず)|つながら(?:ない|ず)|繋がら(?:ない|ず)|温まら(?:ない|ず)|落ち(?:ない|ません|ず)|なじま(?:ない|ず)|広がら(?:ない|ず)|まとまら(?:ない|ず)|反応し(?:ない|ません|ず)|動か(?:ない|ず)|とは(?:思|言|いえ|限)|わけでは|わけじゃ|嘘|ウソ|うそ|間違い|デマ/;
    const CTA_HIRA_ALLOW_RUNS = new Set([
      'いておきたい', 'いてる', 'いやすい', 'うか', 'えめが', 'おうち', 'から', 'きたい', 'きな',
      'したい', 'してる', 'してるなら', 'しやすい', 'すなら', 'てみて', 'てね', 'でも', 'とせる',
      'なら', 'になってた', 'めを', 'れやすい', 'てほしい',
    ]);
    const PROOF_HIRA_ALLOW_RUNS = new Set([
      'あるから', 'いたまま', 'いにちょうどいい', 'いてるから', 'いやすい', 'いやすいし', 'いで',
      'えて', 'えてる', 'えやすい', 'える', 'かしても', 'かしやすい', 'かってる', 'から',
      'がある', 'がきれ', 'がすっきりまとまる', 'がって', 'きするだけで', 'きにする', 'きにするだけで',
      'くだけで', 'くて', 'けにく', 'けにくくて', 'けやす', 'けられるから', 'けて', 'ける',
      'これは', 'これはお', 'さが', 'さらっと', 'して', 'してからお', 'してそのまま',
      'しにく', 'しにくい', 'しにくくて', 'しめる', 'しやすい', 'すだけで', 'すっきり',
      'すっとなじ', 'すっとなじむ', 'すっとなじむから', 'する', 'せる', 'そのぶん',
      'たりがなめらかで', 'だから', 'だけ', 'だよね', 'ちやすい', 'った', 'つきにくい',
      'つきにくいし', 'つきにくいんだよね', 'ってなじませるだけで', 'ってひと', 'っても', 'ってる',
      'てみて', 'でも', 'でひと', 'でゆっくり', 'とお', 'とすすげる', 'となじ', 'どもでも',
      'なじみが', 'なめらか', 'にく', 'にくくて', 'にしてる', 'にしやすい', 'になってた',
      'になりにく', 'になりにくい', 'になりにくいから', 'になりにくくて', 'にも',
      'びが', 'びがいい', 'びで', 'べやすい', 'べて', 'べられるから', 'べる',
      'ます', 'みやす', 'みやすい', 'みやすいから', 'められる', 'める',
      'よれにくいんだよね', 'がよれにくいんだよね', 'がよれにくくて',
      'りやすいし', 'るから', 'れが', 'れしやすい', 'れて', 'れできる',
      'れにくい', 'れもすごくいい', 'れやすい', 'わいで', 'わりの', 'をひいて',
    ]);
    const HOOK_HIRA_ALLOW_RUNS = new Set([
      ...PROOF_HIRA_ALLOW_RUNS,
      'れた',
      'いて', 'いと', 'いやすさって', 'ううちに', 'うには', 'えない', 'えないから', 'えるかで',
      'かが', 'かける', 'かさないと', 'かないことあるよね', 'かったり', 'がよれちゃったんだよね', 'がよれないかが',
      'この', 'さい', 'さと', 'しする', 'したりしたくないよね', 'すぎた', 'せの',
      'っただけで', 'ったら', 'ったり', 'って', 'ってすぐの', 'つかないかが', 'つくとすぐ',
      'てたり', 'との', 'なのがいいよね', 'なんてないよね', 'になって', 'になるよね', 'には',
      'びたいよね', 'まで', 'めないよね', 'もすすいだりするの', 'らないと', 'りが', 'りを',
      'るのが', 'るよね', 'れてる', 'れるおかずって', 'わなくなるよね', 'わるよね', 'をする',
      'いる', 'ことある',
      // UGC hook rewrite 2026-12-21: state-of-behavior questions instead of generic empathy
      'がよれたことない', 'んでる', 'さや', 'をなんとなくで', 'したことない', 'らなくて', 'だけで', 'つきが', 'ずに',
      'めてない', 'ってない', 'くまで', 'んでない', 'わざわざ', 'まだ', 'かしてない', 'その', 'えなくて',
      'になったことない', 'うのをやめたことない', 'のあと', 'いが', 'がまとまらなかったことない', 'がなかなか', 'きくて',
      'がうまくのらなかったことない', 'るのを', 'てみたら', 'けなくて', 'むのがつらかったことない', 'ってみたら', 'しにしてない', 'ってた', 'ったことない', 'づいたら', 'わなくなってない', 'わなくて', 'いにくかったことない', 'わなくなったことない', 'いたら', 'れてたことない',
    ]);
    const META_HIRA_ALLOW_RUNS = new Set([
      ...HOOK_HIRA_ALLOW_RUNS,
      ...CTA_HIRA_ALLOW_RUNS,
      'あるため', 'いた', 'いてるため', 'いの', 'うと', 'えず', 'えてすすぎやすい', 'えなかった',
      'おかず', 'かしてもたるみの', 'かない', 'かないと', 'がない', 'がよれた', 'がよれたりする',
      'くても', 'きにするだけ', 'くだけ', 'げる', 'さで', 'さを', 'しい', 'しで', 'すすいで',
      'すだけの', 'せず', 'たため', 'ため', 'だけに', 'っている', 'ってすぐ', 'ついたり',
      'つき', 'つきにくく', 'つたび', 'てる', 'できる', 'ですっきり', 'でにおいを', 'でもそのまま',
      'として', 'としてすっきり', 'どおり', 'なくて', 'にすくい', 'にすぐ', 'にせず', 'になったり',
      'になりにくく', 'ぬるま', 'ねなく', 'のため', 'のまま', 'のままなじませ', 'のもとで', 'びの',
      'めるだけで', 'めるだけでお', 'もすすいだりする', 'やお', 'よれが', 'らずすっきり',
      'らない', 'られない', 'りで', 'りでは', 'れすっきり', 'れず', 'れたい', 'れてすっきり',
      'れよく', 'れるとかさばる', 'れるのが', 'わえる', 'わず', 'わせて', 'わなくなった', 'ーに',
    ]);
    const CAUTION_HIRA_ALLOW_RUNS = new Set([
      'があるため', 'がよれる', 'はよれる', 'されているため', 'しました', 'できない', 'には', 'りには', 'れるため',
      'だけを', 'せず', 'にせず', 'しない', 'はせず', 'どおりに', 'いし', 'やその', 'いと', 'して', 'します', 'への',
    ]);
    const SAFE_STRUCTURAL_COMPOUNDS_RE = /1場面|1日の終わり|仕事終わり|切り分け|正直サイズ切り分け|正直切り分け|取り回し|一から揚げ物をする余裕|調理をする余裕がない|1枚取って|1滴取って|1滴ずつ取って|公式案内/g;
    const CTA_CART_CUE_RE = /左下|カート|チェック|見てみて|詳細/;
    const CTA_VALUE_CUE_RE = /の?値段を(?=見てみて|左下)/g;
    const CTA_STRUCTURAL_ALLOW = new Set([
      '左下', 'カート', 'チェック', '詳細', '値段', '見', '探', '気', '人', '方',
      '合', '選', '試', '使', '置', '常備', '入', '扱', '始', '続', '迷',
      '好', '苦手', '嫌', '飛', '物足', '仕様', '普段', '普段使', '出番',
      '朝', '夜', '夜用', '前用', '外出用', '寝室用', '時間用',
      'ポーチ', 'ポケット', 'カバン', '通勤', '洗面所', '冷凍庫', 'キッチン', 'ケア', 'メイク', 'ラク',
    ]);
    const PROOF_STRUCTURAL_ALLOW = new Set([
      'これ', '仕様', '普段', '普段使', '生活', '使', '扱', '取り回し', '取り入れ',
      '詳細', '左下', 'カート', 'チェック', '見', '気', '探', 'おすすめ', '定番', 'アイテム', 'ケア', 'タイプ', 'サイズ',
      '商品', '本体', '専用', '自分', '私', '手元', '机', '上', 'デスク', '皿', '時間', '習慣', '手入れ', '手入', '手早', '済',
      '進', '助', '楽', '取', '並', '焼', '迷', '加', '手順', '出', '出し入れ', '温', 'フライパン',
      '設計', '作', '標準', '可能', '対応', '便利', '安心', '快適', '満足', '満足感',
      '口当', '味', '食', '着', '着回し', '整', '保', '飲', '温度',
      '数日', '触', '鏡', '前', '次', '日', '家', '寝', '夜', '押', '拭', '蒸', '繋', '動', '付', '垂', '入', '用',
      'サッ', 'ゼロ', 'ツン', 'ピンセット', 'ベッド', 'コード', 'ベースメイク', 'メイク', '下地', 'ベタ', 'メートル',
      '指先', '清潔', '素材',
    ]);
    const HOOK_STRUCTURAL_ALLOW = new Set([
      ...PROOF_STRUCTURAL_ALLOW,
      'コンセント', 'シンプル', 'ジャー', 'スキンケア', 'バッグ', 'ピン', 'ファンデ', 'スイーツ', 'バーム', 'クレンジング',
      '一度手', '一番大事', '一旦', '一見', '乾', '何度', '充電', '充電用', '冷凍', '冷凍餃子', '出番', '加減', '合',
      '地味', '型', '場所', '塗', '変', '外', '夜専用', '大事', '失敗', '寄', '寝返', '差', '帰', '張',
      '心地', '手間', '打', '揚', '時', '普段抜', '普通', '朝', '枕元', '水', '油', '洗顔後', '泡立', '洗面所',
      '物', '狭', '直接指', '相性', '粒選', '肌', '衛生的', '遠', '選', '長', '面倒', '食洗機', '解凍',
      '予定', '休', '匂', '強', '待', '後悔', '振', '昔', '聞', '途中', '酔', '電車',
      // UGC hook rewrite 2026-12-21
      '決', '仕方', '減', '目', '引', '手洗', '始',
      '後回', '思', '明', '何回', '直前', '置', '困', '大', '買', '毎回迷', '今', '違', '倒',
    ]);
    const META_STRUCTURAL_ALLOW = new Set([
      ...HOOK_STRUCTURAL_ALLOW,
      ...CTA_STRUCTURAL_ALLOW,
      'NG', 'ベース', 'ケース', 'ケーブル', 'ガジェット', 'ガラス', 'ストレス', 'スムーズ', 'スパチュラ', 'スマホ',
      'タオル', 'テーブル', 'バス', 'マグ', 'マグカップ', 'モバイル', 'ランプ', 'レンジ', 'ワンプッシュ',
      '不要', '仕上', '仕様準拠', '低臭', '体験', '使用感', '使用感編', '個人', '充電中', '冷菓実演編',
      '一場面', '原文抽出', '原文準拠', '場面', '外出体験', '外出先', '完結', '実体験', '実演編', '室内',
      '寝室体験', '帰宅直後', '弁当', '忙', '悩', '手元充電用', '手元実演', '手洗', '手軽', '持', '指',
      '時短', '時間帯', '朝使用', '条件', '正直', '正直切', '毎日抜', '気兼', '水加減', '油条件厳密一致',
      '泡切', '注意点', '洗面体験', '洗顔', '減', '湯', '無香料', '無香料編', '照明', '片手', '片手充電',
      '特徴', '用意', '用途', '直接', '短', '確認', '確認済', '確認編', '端子一体型', '絞', '編', '自宅',
      '解凍手順', '調理', '調理手順準拠', '遵守', '避', '間違', '電子', '風呂場',
    ]);
    const CAUTION_STRUCTURAL_ALLOW = new Set([
      'デスク', 'メイク', 'シミ', '毛穴', '使用', '使用感', '個人', '全面遮断', '前', '前後',
      '即効性', '周', '報告', '夜使用体験', '室内夜照明', '手元短距離', '手元短距離用途', '旨', '昼光演出',
      '朝訴求', '枕元余裕訴求', '禁止条件', '約束', '記載',
      '場合', 'Clip', '3', '冒頭', '接続部横画', '同期', '形状確認', '促',
      'セット', '商品', '単品', '容器', '誤認', '紹介', '大容量', '長持', '誇張', '避', '1', '回',
    ]);

    function normalizeQtyToken(rawQ) {
      return String(rawQ || '').trim()
        .replace(/[ｍＭｌＬｋＫｇＧｃＣａＡｈＨｗＷ％ℓ㎖㎎㎏㎝㎜]/g, (ch) => (FW_CAP_UNIT_MAP_JS[ch] || ch))
        .toLowerCase()
        .replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0))
        .replace(/一/g, '1').replace(/二/g, '2').replace(/三/g, '3')
        .replace(/／/g, '/').replace(/．/g, '.')
        .replace(/[\\s,，]+/g, '')
        .replace(/メートル/g, 'm').replace(/センチ/g, 'cm');
    }

    function verifyEpisodeGroundedInSnippets(lines, cleanSnips, prod, brand, formal, cautionBlob, catLabel = '', epMeta = null, verifiedOffer = '', isSale = false, canonBuiltinLines = null, mechId = '') {
      const rawStripped = cleanSnips.map((s) => s.replace(/^(?:肯定根拠原文|仕様・観察原文|注意点・制約原文|禁止・非対応条件)\\s*[:：]\\s*/, '').replace(/^[「」\\s]+|[「」\\s]+$/g, '')).filter(Boolean);
      const snipRawAll = rawStripped.join('\\n');
      if (!snipRawAll || META_IGNORANCE_RE.test(snipRawAll)) return { ok: false, err: 'evidence_snippets に有効な商品特徴・使用根拠が含まれていません' };

      const joinedLn = lines.join(' ');
      const affirmLn = String(lines[1] || '') + ' ' + String(lines[2] || '');

      const snipSentsAll = snipRawAll.split(/[。！？!?\\n\\r]+/).map((x) => x.trim()).filter((x) => x.length >= 1 && /[一-龠ぁ-んァ-ヶーA-Za-z0-9０-９×✕✖○◯]/.test(x));
      const targetProdCtx = ((brand || '') + ' ' + (formal || '') + ' ' + (prod || '')).trim();
      const tIsRefV = REFILL_VARIANT_WORD_RE.test(targetProdCtx) || evidenceIdentifiesTargetAsRefillJs(snipRawAll);
      const tIsTriV = TRIAL_VARIANT_WORD_RE.test(targetProdCtx);
      const tIsLrgV = LARGE_VARIANT_WORD_RE.test(targetProdCtx);
      const tIsMulV = MULTISET_VARIANT_TITLE_RE.test(targetProdCtx);
      const { targetTerms: tTermsV, targetCatRx: tCatRxV, foreignCatRx: fCatRxV } = resolveProductCategoryOwnerRxsJs(targetProdCtx);

      const snipSents = [];
      let inNonTargetSecV = false;
      let sawNonTargetSecV = false;
      let sawExplicitTargetSecV = false;
      for (const stAll of snipSentsAll) {
        const [scHdrV, remHdrV] = classifySectionHeadingScopeJs(stAll, tIsRefV, tIsTriV, tIsLrgV, tIsMulV, tTermsV, tCatRxV, fCatRxV);
        if (scHdrV === 'non_target') {
          inNonTargetSecV = true;
          sawNonTargetSecV = true;
          continue;
        }
        if (scHdrV === 'target') {
          inNonTargetSecV = false;
          sawExplicitTargetSecV = true;
          if (remHdrV) snipSents.push(remHdrV);
          continue;
        }
        if (inNonTargetSecV) {
          if (sentenceResetsToTargetProductJs(stAll, tIsRefV, tTermsV)) {
            inNonTargetSecV = false;
            sawExplicitTargetSecV = true;
            snipSents.push(stAll);
          }
          continue;
        }
        if (sentenceResetsToTargetProductJs(stAll, tIsRefV, tTermsV)) sawExplicitTargetSecV = true;
        snipSents.push(stAll);
      }
      if ((sawNonTargetSecV && !snipSents.length) || (inNonTargetSecV && !sawExplicitTargetSecV)) {
        return { ok: false, err: '見出し・対象指定が非対象区分（詰め替え用・別売り・付属品・旧仕様等）に切り替わったまま本品へ戻らないため受理できません' };
      }

      const snipRaw = snipSents.length ? snipSents.join('\\n') : snipRawAll;
      const fullCaution = cautionBlob + '\\n' + snipRaw;
      if (hasSequentialClaimRetractionJs(snipSents, targetProdCtx)) {
        return { ok: false, err: '根拠原文内の特徴・口コミが後続文または注記で誤り・撤回・他商品情報として否定されているため受理できません' };
      }

      const usableSents = [];
      const prohibSentsSeen = [];
      const negSentsSeen = [];
      for (const st of rejoinIncompleteRetractionSentsJs(snipSents)) {
        if (isPurePriceCapOnlyMetaSentenceJs(st) || isPureTruthAssuranceSentenceJs(st)) continue;
        if (hasForeignNamedSubject(st, targetProdCtx) || THIRD_PERSON_EXPERIENCER_RE.test(st)) {
          return { ok: false, err: '他社・旧商品・比較対象または第三者の感想が含まれており対象商品の根拠として受理できません' };
        }
        const pol = classifySentencePolarity(st, targetProdCtx);
        if (pol === 'prohib') {
          prohibSentsSeen.push(st);
          continue;
        }
        if (pol === 'neg') {
          negSentsSeen.push(st);
          continue;
        }
        usableSents.push(extractAffirmedClause(st));
      }

      const snipCorr = stripNegatedCorrectionSpans(snipRaw);
      const c2MorningAvoidScrub = affirmLn.replace(/朝(?:のメイク前)?(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))/g, ' ');
      const isHonestNightSplit = /夜(?:だけ|用|専用|は|に)|寝る前/.test(String(lines[1] || '')) && !/朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中/.test(c2MorningAvoidScrub) && /夜(?:しか|は|に|用|の|だけ)|寝る前/.test(snipCorr);
      const c2BedAvoidScrub = affirmLn.replace(/(?:ベッド|枕元|寝室)(?:には|では|は|周りでは)(?:使わず|使えない|使わない|届かない|短すぎ|短い)/g, ' ');
      const isHonestShortCableSplit = /短すぎた|ベッド.{0,12}(?:短|届かな)/.test(joinedLn) && /机の上|手元/.test(String(lines[1] || '')) && !/ベッド|枕元|枕|寝室|寝返り/.test(c2BedAvoidScrub) && /[1-6]0\\s*(?:cm|センチ)|0\\.[1-6]\\s*(?:m|メートル)/i.test(snipCorr);
      const isHonestThickCaseCaveat = /ケース.{0,10}当たる/.test(String(lines[2] || '')) && !/ケース(?:でも|も|のまま|を外さず)(?:使え|大丈夫|挿せ|充電でき|問題な|干渉しな)|ケース.{0,10}(?:当たら|干渉し)(?:ない|ず)/.test(joinedLn) && usableSents.some((us) => /折りたたみ|内蔵/.test(us));

      let unhandledProhib = false;
      if (prohibSentsSeen.length && !isHonestNightSplit) {
        unhandledProhib = prohibSentsSeen.some((ps) => !(/マグネット|磁力|磁石/.test(ps) || COOKING_WO_ANY_RE.test(ps)));
        if (unhandledProhib) {
          return { ok: false, err: '禁止・非対応条件が含まれており肯定台本の裏付けになりません' };
        }
      }
      for (const ns of negSentsSeen) {
        if (isHonestNightSplit && /(?:朝|メイク前|ファンデ)[^。！？!?\\n]{0,42}(?:よれ(?:ます|まし|た|て|る|やす)|ヨレ(?:ます|まし|た|て|る|やす)|崩れ(?:ます|まし|た|て|る|やす)|(?:ベタ|べた|ペタ)つ(?:きが残|きます|きまし|いた)|困り|困っ)|^夜しか使え/.test(ns)) continue;
        if (isHonestShortCableSplit && /(?:ベッド|枕).{0,14}(?:短すぎ|短い|届かな)/.test(ns)) continue;
        if (isHonestThickCaseCaveat && /(?:厚い(?:スマホ)?ケース|ケースが(?:極端に)?厚い).{0,18}(?:干渉|届かない)|ケース.{0,10}厚い.{0,14}(?:干渉|届かない)/.test(ns) && !/全く|ぜんぜん|普通のケース|標準のケース|使えません|充電できません/.test(ns)) continue;
        return { ok: false, err: '根拠に否定・留保否定（〜とは言えません等）・未体験・使いづらさ等の苦情が含まれており肯定台本の裏付けになりません' };
      }
      const woPre = parseSkilletWaterOilRules(snipRaw);
      if (!usableSents.length && !(isHonestNightSplit || isHonestShortCableSplit || (!unhandledProhib && !woPre.ambiguous && (woPre.waterFree || woPre.oilFree)))) {
        return { ok: false, err: '禁止・否定・留保条件のみで肯定的な使用根拠が含まれていません' };
      }

      const usableSnip = usableSents.length ? usableSents.join('\\n') : snipCorr;

      const morningBan = /(?:朝|メイク前|日中|ファンデ)[^。！？!?\\n]{0,48}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|(?:使う|使用する)ことは?でき|避けて|禁止|不可|不向き|向きません|向かない|向いてい|おすすめしません|推奨しません|よれ(?:ます|てしま|まし|た|る)|ベタつ(?:きが残|きます|きまし|いた)|試してい(?:ません|ない)|使って(?:いません|いない)|分か(?:りません|らない)|わか(?:りません|らない)|不明|未確認|事実では|本当では|間違い|嘘|ウソ|うそ|信用でき|信じられ|探し|作りたい|とは[、，\\s]*[^。！？!?\\n]{0,18}(?:ません|ない|ず|かね|難い|がたい|思わ|思え)|とまで|わけでは|わけじゃ|保証[はがも]?\\s*(?:ない|ありません))|夜しか使え|夜専用|夜のみ(?:使|使用)/.test(fullCaution);
      const isBuiltinSkuEarly = (String(brand || '').toUpperCase() === 'KINUI' && prod === 'カームセブン') || (String(brand || '').toUpperCase() === 'MAGINA' && prod === 'センスウェア ホワイトムスク');
      function earlyUnchangedBuiltin(idxE) {
        if (canonBuiltinLines) return canonBuiltinLines[idxE].has(String(lines[idxE] || '').trim());
        return isBuiltinSkuEarly;
      }
      if (morningBan) {
        for (const idxMb of [1, 2]) {
          if (!earlyUnchangedBuiltin(idxMb)) {
            const mbSc = String(lines[idxMb] || '').replace(/朝(?:のメイク前)?(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))/g, ' ');
            if (/朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中/.test(mbSc)) {
              return { ok: false, err: '禁止・否定・未確認根拠（朝使用NG・夜限定・朝よれ報告）と台詞の使用時間帯が矛盾しています' };
            }
          }
        }
        if (!earlyUnchangedBuiltin(0)) {
          const mbC1 = String(lines[0] || '').replace(/(?:朝|メイク前|化粧前)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)/g, ' ');
          if (/朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中/.test(mbC1)) {
            return { ok: false, err: '禁止・否定・未確認根拠（朝使用NG・夜限定）とClip 1の使用時間帯が矛盾しています' };
          }
        }
      }
      const nightBan = /(?:夜|寝る前|就寝)[^。！？!?\\n]{0,36}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|(?:使う|使用する)ことは?でき|禁止|不可)|朝しか使え|朝専用|朝のみ(?:使|使用)/.test(fullCaution);
      if (nightBan) {
        for (const idxNb of [1, 2]) {
          if (!earlyUnchangedBuiltin(idxNb)) {
            const nbSc = String(lines[idxNb] || '').replace(/夜(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))/g, ' ');
            if (/夜|毎晩|寝る前|就寝/.test(nbSc)) {
              return { ok: false, err: '禁止・限定根拠（夜使用NG・朝限定）と台詞の使用時間帯が矛盾しています' };
            }
          }
        }
        if (!earlyUnchangedBuiltin(0)) {
          const nbC1 = String(lines[0] || '').replace(/(?:夜|寝る前|就寝)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|困)/g, ' ');
          if (/夜|毎晩|寝る前|就寝/.test(nbC1)) {
            return { ok: false, err: '禁止・限定根拠（夜使用NG・朝限定）とClip 1の使用時間帯が矛盾しています' };
          }
        }
      }
      const bedShortBan = /(?:ベッド|枕元|枕|寝室)[^。！？!?\\n]{0,24}(?:短すぎ|短い|届かな|使え(?:ない|ません)|不向き|不便|無理)/.test(fullCaution);
      if (bedShortBan) {
        for (const idxBb of [1, 2]) {
          if (!earlyUnchangedBuiltin(idxBb)) {
            const bbSc = String(lines[idxBb] || '').replace(/(?:ベッド|枕元|寝室)(?:には|では|は|周りでは)(?:使わず|使えない|使わない|届かない|短すぎ|短い)/g, ' ');
            if (/ベッド|枕元|枕|寝室|寝返り/.test(bbSc)) {
              return { ok: false, err: '短距離ケーブル制約（ベッド・枕元では短い）と台詞の利用場面が矛盾しています' };
            }
          }
        }
        if (!earlyUnchangedBuiltin(0)) {
          const bbC1 = String(lines[0] || '').replace(/(?:ベッド|枕元|枕|寝室)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|短すぎ|短い|届かな|不向き|不便|無理)/g, ' ');
          if (/ベッド|枕元|枕|寝室|寝返り/.test(bbC1)) {
            return { ok: false, err: '短距離ケーブル制約（ベッド・枕元では短い）とClip 1の利用場面が矛盾しています' };
          }
        }
      }
      const thickCaseBan = /ケース.{0,18}(?:干渉|届かな|外し|使え(?:ない|ません))/.test(fullCaution);
      if (thickCaseBan && /ケース(?:でも|も|のまま|を外さず)(?:使え|大丈夫|挿せ|充電でき|問題な|干渉しな)|ケース.{0,10}(?:当たら|干渉し)(?:ない|ず)/.test(joinedLn)) {
        return { ok: false, err: 'ケース干渉注意根拠に対し台詞が『厚いケースでも使える・干渉しない』と矛盾しています' };
      }

      const woSnip = parseSkilletWaterOilRules(snipRaw);
      if (woSnip.ambiguous && /水なし|油なし|水も油も|お水|(?<!化粧)(?<!香)(?<!防)(?<!撥)水[0-9０-９をがはと]|油(?:大さじ|小さじ|を|と)|蒸し焼き/.test(affirmLn)) {
        return { ok: false, err: '調理根拠（水・油）に曖昧・未確認・数量禁止・矛盾が含まれるため調理手順を確定できません' };
      }
      if (woSnip.needsWater && /水なし(?!では)|水も油も使わず|水いらず/.test(joinedLn)) {
        return { ok: false, err: '調理根拠（加水必要）に対し台詞が『水なし』と矛盾しています' };
      }
      if (woSnip.waterFree && /(?:お?水|水[0-9０-９.\\/／と]*\\s*(?:ml|mL|cc|カップ半|カップ)?)を?(?:加え|入れ|足し)|蒸し焼き/.test(joinedLn)) {
        return { ok: false, err: '調理根拠（加水不要・水なし）に対し台詞が加水・蒸し焼きを指示しており矛盾しています' };
      }
      if (woSnip.needsOil && /油なし(?!では)|水も油も使わず|油をひかず/.test(joinedLn)) {
        return { ok: false, err: '調理根拠（油必要）に対し台詞が『油なし』と矛盾しています' };
      }
      if (woSnip.oilFree && /油(?:大さじ|小さじ|[0-9０-９.\\/／]|と[0-9０-９]|杯|半)*を?(?:ひいて|引いて|加え)/.test(joinedLn)) {
        return { ok: false, err: '調理根拠（油不要）に対し台詞が油の使用を指示しており矛盾しています' };
      }

      const protectedRules = [
        [/メイク前|朝の洗顔|朝用|朝のメイク/, /朝|メイク前|洗顔後|下地|ファンデ|化粧ノリ|化粧のり/, '朝・メイク前使用'],
        [/すぐ(?:に)?ファンデ|待たずに?ファンデ|ファンデに進め/, /(?:すぐ|待たず|待ち時間なし|そのまま)[^。、！？!?\\n]{0,16}ファンデ/, '待ち時間なしでファンデへ進める速さ'],
        [/すぐ(?:に)?(?:下地|次|メイク|重ね|塗れ|進め)|待たずに?(?:下地|次|メイク)/, /すぐ|待たず|待ち時間なし|乾き待ち|スッと|すっと/, '待ち時間なし・すぐ次工程へ進める速さ'],
        [/ファンデ/, /ファンデ/, 'ファンデーションへの使用感'],
        [/下地/, /下地|メイク前にも邪魔になら/, '化粧下地への連携'],
        [/ベースメイクの邪魔になりにく/, /ファンデ|下地|ベースメイク|化粧ノリ|化粧のり/, 'ベースメイクとの相性'],
        [/化粧ノリ|化粧のり/, /化粧ノリ|化粧のり/, '化粧ノリ'],
        [/肌が(?:ベタつ|べたつ|ペタつ)/, /肌/, '肌のベタつきにくさ'],
        [/汚れ|黒ずみ|角質|くすみ/, /汚れ|黒ずみ|角質|くすみ/, '汚れ・角質ケア'],
        [/ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと/, /ベタつか|べたつか|ペタつか|ベタつきにく|べたつきにく|ペタつきにく|さらっと|サラッと/, 'ベタつきにくさ'],
        [/よれにく|よれない|よれず|ヨレにく|ヨレない|ヨレず|崩れにく/, /よれにく|よれない|よれず|ヨレにく|ヨレない|ヨレず|崩れにく|(?:ノリ|のり)が良/, 'よれにくさ'],
        [/ピンセット/, /ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)/, 'ピンセット仕様'],
        [/ひと拭き|拭き取/, /ひと拭き|拭き取(?:り|っ|る|れ)|拭(?:き(?:ます|ました)|いて|くと|けば|ける)/, '拭き取り動作'],
        [/スパチュラ/, /スパチュラ(?:で|付き|付属|を?使(?:っ|い|う))/, 'スパチュラ付属'],
        [/白いバーム/, /白い?(?:固形)?バーム|白色/, '白いバーム外観'],
        [/濡れた手/, /濡れた手/, '濡れた手対応'],
        [/ポンプを押/, /ポンプ|プッシュ|押す|押せ/, 'ポンプ操作'],
        [/片手で/, /片手/, '片手操作'],
        [/指の間/, /指の間/, '指の間への広がり'],
        [/白い泡/, /白い泡/, '白い泡特徴'],
        [/泡切れ/, /泡切れ/, '泡切れの良さ'],
        [/泡立て/, /泡/, '泡特徴'],
        [/無香料|無臭|においが気になりにく|におわな|香り控えめ/, /無香料|無臭|(?:匂い|におい|香り)[がもは]?(?:ない|なく|なし|気になら|控えめ)|におわな/, '無香料・低臭'],
        [/ふわっと香|つけすぎになりにく|つけすぎない/, /ふわっと|控えめ|強すぎな|つけすぎ|練り香水|バーム/, '香りの広がり方'],
        [/パリパリ|パリッと/, /パリパリ|パリッと/, '皮の食感'],
        [/ジューシー|肉汁/, /ジューシー|肉汁/, 'ジューシー食感'],
        [/電子レンジ|レンジで|レンジにも/, /レンジ/, '電子レンジ対応'],
        [/温めるだけ/, /温めるだけ|チンするだけ/, 'レンジ温め完結'],
        [/解凍/, /解凍/, '解凍手順'],
        [/お皿に出す|お皿へ出す/, AFF_THAW_PLATE_ACTION_RE, 'お皿への盛り付け手順'],
        [/切り分け/, AFF_THAW_SLICE_ACTION_RE, '切り分け手順'],
        [/デスク/, /デスク|机/, 'デスク使用'],
        [/冷蔵庫で/, /冷蔵庫/, '冷蔵庫解凍'],
        [/冷蔵室で/, /冷蔵室/, '冷蔵室解凍'],
        [/常温で/, /常温/, '常温解凍'],
        [/室温で/, /室温/, '室温解凍'],
        [/自然解凍で/, /自然解凍/, '自然解凍'],
        [/食洗機/, /食洗機/, '食洗機対応'],
        [/入る高さ/, /高さ/, '食洗機に入る高さ'],
        [/洗いやす/, /洗いやす/, '洗いやすさ'],
        [/握りやす/, /握りやす/, '握りやすさ'],
        [/指が[3三]本/, /指が[3三]本入(?:っ|る|り)/, '指3本の持ち手'],
        [/お弁当/, /弁当/, 'お弁当用途'],
        [/一口サイズ/, /一口/, '一口サイズ'],
        [/折りたたみ端子/, AFF_FOLDING_CONN_NP_RE, '折りたたみ端子構造'],
        [/コードが垂れな|端子が本体に付い|直挿し/, AFF_DIRECT_PLUG_ACTION_RE, '直挿し給電構造'],
        [/寝返り|ベッドで動かして|寝室用/, /ベッド|枕|寝返り|寝室/, '寝室・枕元用途'],
        [/余裕が残る/, AFF_CABLE_SLACK_PRED_RE, 'コードの余裕・張らなさ'],
        [/編み込み/, /編み込み|メッシュ編/, '編み込み素材'],
        [/ナイロン/, /ナイロン/, 'ナイロン素材'],
        [/シリコン/, /シリコン/, 'シリコン素材'],
        [/断線しにく/, /断線しにく/, '断線しにくさ'],
        [/洗濯機/, /洗濯機/, '洗濯機対応'],
        [/シワになりにく/, /シワになりにく/, '防シワ特徴'],
        [/透けにく/, /透けにく/, '透けにくさ'],
        [/毛玉/, /毛玉/, '毛玉ケア'],
        [/くもり止め|曇り対策/, /くもり|曇り/, '曇り対策'],
        [/自立/, /自立/, '自立構造'],
        [/飲み頃の温度|保温|保冷/, /保温|保冷/, '保温・保冷'],
        [/結露/, /結露/, '結露しにくさ'],
        [/溶かしやす|溶けやす|ダマにな/, /溶けやす|ダマにな/, '溶けやすさ'],
        [/小粒/, /小粒/, '小粒仕様'],
        [/急速充電|高速充電/, /急速充電|高速充電/, '急速充電性能'],
        [/フル充電/, /フル充電/, 'フル充電回数'],
        [/大容量/, /大容量/, '大容量仕様'],
        [/防水|耐水|防滴/, /防水|耐水|防滴/, '防水・耐水性能'],
        [/PSE|認証済|特許取得/, /PSE|認証|特許/, '認証・特許仕様'],
        [/ワイヤレス充電|MagSafe|マグセーフ/, /ワイヤレス充電|MagSafe|マグセーフ/, 'ワイヤレス充電仕様'],
        [/日本製|国産/, /日本製|国産/, '製造国仕様'],
        [/オーガニック/, /オーガニック/, 'オーガニック仕様'],
      ];
      for (const [claimRx, reqRx, label] of protectedRules) {
        if (claimRx.test(affirmLn)) {
          const checkTarget = (isHonestNightSplit && label === '拭き取り動作') ? snipCorr : usableSnip;
          if (!reqRx.test(checkTarget)) {
            return { ok: false, err: '台詞の主張『' + label + '』に対応する肯定根拠が evidence_snippets 内に存在しません' };
          }
        }
      }

      if (/水なし(?!では)|水も油も使わず|水いらず/.test(affirmLn) && !woSnip.waterFree) return { ok: false, err: '台詞の『水なし』に対応する根拠が evidence_snippets 内に存在しません' };
      if (/油なし(?!では)|水も油も使わず|油をひかず/.test(affirmLn) && !woSnip.oilFree) return { ok: false, err: '台詞の『油なし』に対応する根拠が evidence_snippets 内に存在しません' };
      if (/(?:お?水|水[0-9０-９.\\/／と]*\\s*(?:ml|mL|cc|カップ半|カップ)?)を?(?:加え|入れ|足し)|蒸し焼き/.test(affirmLn) && !woSnip.needsWater) return { ok: false, err: '台詞の『加水・蒸し焼き』に対応する根拠が evidence_snippets 内に存在しません' };
      if (/油(?:大さじ|小さじ|[0-9０-９.\\/／]|と[0-9０-９]|杯|半)*を?(?:ひいて|引いて|加え|と)/.test(affirmLn) && !woSnip.needsOil) return { ok: false, err: '台詞の『油使用』に対応する根拠が evidence_snippets 内に存在しません' };
      if (/スポイト/.test(affirmLn) && !snipCorr.includes('スポイト')) return { ok: false, err: '台詞の『スポイト』に対応する根拠が evidence_snippets 内に存在しません' };
      if (/乳白色|白い液/.test(affirmLn) && !/乳白色|白い液|白濁/.test(snipCorr)) return { ok: false, err: '台詞の『乳白色テクスチャ』に対応する根拠が evidence_snippets 内に存在しません' };
      if (/夜(?:だけ|用|専用)/.test(affirmLn) && !/夜|寝る前|就寝/.test(snipCorr)) return { ok: false, err: '台詞の『夜用・夜使用』に対応する根拠が evidence_snippets 内に存在しません' };

      const hasEveryMorningEv = EXPLICIT_EVERY_MORNING_USE_RE.test(usableSnip) && !NON_DAILY_OR_NON_MORNING_FREQ_RE.test(snipRaw);
      const hasDailyEv = EXPLICIT_DAILY_USE_RE.test(usableSnip) && !NON_DAILY_OR_NON_MORNING_FREQ_RE.test(snipRaw);
      const freqCheckParts = [];
      for (const idxF of [1, 2]) {
        const sF = String(lines[idxF] || '').trim();
        if (canonBuiltinLines && canonBuiltinLines[idxF] && canonBuiltinLines[idxF].has(sF)) continue;
        freqCheckParts.push(sF);
      }
      const freqCheckLn = freqCheckParts.join(' ');
      if (freqCheckLn.includes('毎朝') && !hasEveryMorningEv) {
        return { ok: false, err: '台詞の『毎朝』に対応する対象商品の毎朝使用根拠が evidence_snippets 内に存在しません' };
      }
      if (freqCheckLn.includes('毎日') && !hasDailyEv) {
        return { ok: false, err: '台詞の『毎日』に対応する対象商品の毎日使用根拠が evidence_snippets 内に存在しません' };
      }
      if (freqCheckLn.includes('毎晩') && !usableSnip.includes('毎晩')) {
        return { ok: false, err: '台詞の『毎晩』に対応する根拠が evidence_snippets 内に存在しません' };
      }
      if (/使い続け|続けてる|続いてる/.test(freqCheckLn) && !/使い続け|続けて|続けられ|継続|毎日|毎朝|毎晩|ずっと/.test(usableSnip)) {
        return { ok: false, err: '台詞の継続使用主張に対応する根拠が evidence_snippets 内に存在しません' };
      }

      const qtyTokenRe = /(大さじ|小さじ)\\s*([0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+(?:\\.[0-9０-９]+)?|[0-9０-９]+(?:\\s*と\\s*|[^\\S\\r\\n]+)[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９一二三\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]+(?:\\.[0-9０-９]+|\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，₀₁₂₃₄₅₆₇₈₉]+)?)\\s*(杯)?(半|(?:と|の)?(?:半分|半量)|弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|近く|ちょっと|ちょい|ずつ|(?:を)?[0-9０-９一二三]+回|(?:と|＋|\\+)(?:少々|少し)|に満たない|を超えない|まで|より(?:少な|多|控え)|の?[0-9０-９一二三]+倍)?|(約|およそ|最大|最小|最低|上限|下限)?\\s*([0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+(?:\\.[0-9０-９]+)?|[0-9０-９]+(?:\\s*と\\s*|[^\\S\\r\\n]+)[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９一二三\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]+(?:\\.[0-9０-９]+|\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，₀₁₂₃₄₅₆₇₈₉]+)?)\\s*(ml|mL|L(?![A-Za-z])|cc|カップ|mg(?![A-Za-z])|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間|秒|分|本|杯|滴|mAh|Wh|W(?![A-Za-z])|円|日間|日(?!の終わり|中|常|頃|本)|ヶ月|か月|カ月|年間|年|[%％]|倍|割)(半|(?:と|の)?(?:半分|半量)|弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|近く|ちょっと|ちょい|ずつ|(?:を)?[0-9０-９一二三]+回|(?:と|＋|\\+)(?:少々|少し)|に満たない|を超えない|まで|より(?:少な|多|控え)|の?[0-9０-９一二三]+倍)?/gi;
      if (/ベッドで動かして|余裕が残る/.test(affirmLn) && !hasBoundBedroomCableSlack(usableSents, snipRaw)) {
        return { ok: false, err: '寝室・ベッドでのコードの余裕に対応する同一場面の肯定根拠が evidence_snippets 内に存在しません' };
      }
      if (/コードが垂れな|端子が本体に付い|折りたたみ端子/.test(affirmLn)) {
        const pbV = hasBoundDirectPlugPowerbank(usableSents, snipRaw);
        if (!pbV.ok || (affirmLn.includes('折りたたみ端子') && !pbV.isFolding)) {
          return { ok: false, err: '直挿し給電端子または折りたたみ端子構造に対応する本体出力根拠が evidence_snippets 内に存在しません' };
        }
      }
      if (/食洗機|レンジ(?:で(?:そのまま)?温められ|にも使え)|持ち手(?:が握りやす|に指が)/.test(affirmLn) && hasNonTargetMugApplianceSubject(usableSents, snipRaw)) {
        return { ok: false, err: '食洗機・レンジ・お手入れ対象が本体以外（付属品・パーツ等）を含む、または未確認話題が混在しているため受理できません' };
      }
      if (/机の上や手元で繋ぐ|普段使いで扱いやすい|デスクの手元接続|デスク周りの普段使い/.test(affirmLn) && !isPureCableSpecDocument(snipRaw, isHonestShortCableSplit)) {
        return { ok: false, err: 'ケーブル仕様原文に複数本合計・付属品・未確認話題が含まれているため単一ケーブル訴求を受理できません' };
      }
      if (affirmLn.includes('解凍')) {
        const snipRawThaw = rejoinIncompleteRetractionSentsJs(snipSents).filter((ts) => ts.includes('解凍') || ts.includes('時間') || !(isPureTruthAssuranceSentenceJs(ts) || isPurePriceCapOnlyMetaSentenceJs(ts))).join('。');
        const thawTimeMentions = snipRawThaw.match(/[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:時間半|時間|分|秒)/g) || [];
        if (thawTimeMentions.length >= 2 || THAW_EXTRA_STEP_OR_COOK_VETO_RE.test(snipRawThaw)) {
          return { ok: false, err: '解凍手順に複数工程・加熱工程・禁止・不要・時間矛盾が含まれるため単一解凍主張を受理できません' };
        }
      }
      if (/(?:電子レンジ|レンジ)で温めるだけ/.test(affirmLn)) {
        if (/その後|そのあと|次に|続いて|温めた後|加熱後|加熱必須|た後に?|たあと|トースター|オーブン|フライパン|油で揚げ|湯煎|湯せん|ボイル|グリル|ラップを?(?:かけ|し)|袋から出し|自然解凍/.test(snipRaw)) {
          return { ok: false, err: 'レンジ加熱以外の工程・調理条件が含まれるため『温めるだけ』の主張を受理できません' };
        }
      }
      const snipQtySrc = normCapNumericStrJs(isHonestShortCableSplit ? snipCorr : usableSnip);
      const snipQtySet = new Set();
      const snipQtyCounts = new Map();
      function canonQtyCountKeyJs(qmArr) {
        let qk = normalizeQtyToken(qmArr[0]);
        if (qmArr[1] && !qmArr[4] && !(qk.endsWith('杯') || qk.endsWith('杯半'))) qk += '杯';
        return qk;
      }
      for (const sqm of snipQtySrc.matchAll(qtyTokenRe)) {
        const q0 = normalizeQtyToken(sqm[0]);
        snipQtySet.add(q0);
        if (sqm[1] && !sqm[4]) {
          const baseSp = q0.replace(/杯$/, '');
          snipQtySet.add(baseSp);
          snipQtySet.add(baseSp + '杯');
        }
        const ck0 = canonQtyCountKeyJs(sqm);
        snipQtyCounts.set(ck0, (snipQtyCounts.get(ck0) || 0) + 1);
      }
      const isBuiltinSku = (String(brand || '').toUpperCase() === 'KINUI' && prod === 'カームセブン') || (String(brand || '').toUpperCase() === 'MAGINA' && prod === 'センスウェア ホワイトムスク');
      let qtyCheckIndexed;
      if (canonBuiltinLines) {
        qtyCheckIndexed = [0, 1, 2].filter((idxQ) => !canonBuiltinLines[idxQ].has(String(lines[idxQ] || '').trim())).map((idxQ) => [idxQ, String(lines[idxQ] || '')]);
      } else if (isBuiltinSku) {
        qtyCheckIndexed = [[1, String(lines[1] || '')]];
      } else {
        qtyCheckIndexed = [[0, String(lines[0] || '')], [1, String(lines[1] || '')], [2, String(lines[2] || '')]];
      }
      for (const [idxQi, qLnRaw] of qtyCheckIndexed) {
        const qLn = normCapNumericStrJs((isSale && verifiedOffer) ? qLnRaw.split(verifiedOffer).join(' ') : qLnRaw);
        if (hasMalformedSepCapJs(qLn)) {
          return { ok: false, err: 'Clip ' + (idxQi + 1) + ' に桁区切り形式が不正な数値主張が含まれています' };
        }
        let qLnForMult = qLn;
        if (idxQi === 2) {
          for (const nmQ of [normCapNumericStrJs(formal), formal, normCapNumericStrJs(prod), prod]) {
            if (nmQ && qLnForMult.includes(nmQ)) {
              qLnForMult = qLnForMult.replace(nmQ, ' ');
              break;
            }
          }
        }
        if (REPEATED_ACTION_PHRASE_RE.test(qLnForMult)) {
          return { ok: false, err: 'Clip ' + (idxQi + 1) + ' に同一動作または対象語の不自然な重複が含まれています' };
        }
        const lineQCounts = new Map();
        for (const qm of qLn.matchAll(qtyTokenRe)) {
          if (qm[1]) {
            const qTok = normalizeQtyToken(qm[0]);
            if (!snipQtySet.has(qTok)) {
              return { ok: false, err: '台詞の数値主張（' + qm[0].trim() + '）が evidence_snippets 内に存在しません' };
            }
          } else {
            const numNorm = qm[6].replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/一/g, '1').replace(/二/g, '2').replace(/三/g, '3').replace(/／/g, '/').replace(/．/g, '.');
            const unitNorm = qm[7];
            if (!(!qm[5] && !qm[8] && numNorm === '1' && ['枚', '滴', '本'].includes(unitNorm))) {
              const qTok = normalizeQtyToken(qm[0]);
              if (!snipQtySet.has(qTok)) {
                return { ok: false, err: '台詞の数値主張（' + qm[0].trim() + '）が evidence_snippets 内に存在しません' };
              }
            }
          }
        }
        for (const qmM of qLnForMult.matchAll(qtyTokenRe)) {
          const ckM = canonQtyCountKeyJs(qmM);
          const nextCnt = (lineQCounts.get(ckM) || 0) + 1;
          lineQCounts.set(ckM, nextCnt);
          let allowCnt = snipQtyCounts.get(ckM) || 0;
          if (allowCnt === 0 && (ckM === '1枚' || ckM === '1滴' || ckM === '1本')) allowCnt = 1;
          if (nextCnt > allowCnt) {
            return { ok: false, err: 'Clip ' + (idxQi + 1) + ' で分量・数量（' + qmM[0].trim() + '）が根拠原文の出現回数を超えて重複しています' };
          }
        }
      }

      function verifyThickCaseFieldJs(tcTxt, tcLbl) {
        const sTc = String(tcTxt || '');
        if (/ケース.{0,10}(?:当たる|干渉)/.test(sTc)) {
          if (snipRaw.includes('極端に厚い')) {
            if (!/極端に厚い(?:スマホ)?ケース.{0,10}(?:当たる|干渉)/.test(sTc)) {
              return { ok: false, err: tcLbl + ' でケース干渉条件（『極端に厚い』）の限定範囲が省略・拡大されています' };
            }
          } else if (/厚い.{0,8}ケース|ケース.{0,8}厚い/.test(snipRaw)) {
            if (!/厚い(?:スマホ)?ケース.{0,10}(?:当たる|干渉)/.test(sTc)) {
              return { ok: false, err: tcLbl + ' でケース干渉条件（『厚いケース』）の限定修飾が省略されています' };
            }
          }
        }
        return { ok: true, err: '' };
      }
      for (const idxTc of [0, 1, 2]) {
        if ((!canonBuiltinLines || !canonBuiltinLines[idxTc].has(String(lines[idxTc] || '').trim())) && !isBuiltinSku) {
          const tcRes = verifyThickCaseFieldJs(String(lines[idxTc] || ''), 'Clip ' + (idxTc + 1));
          if (!tcRes.ok) return tcRes;
        }
      }
      if (epMeta && !isBuiltinSku && !canonBuiltinLines) {
        for (const mkTc of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          if (epMeta[mkTc]) {
            const mtcRes = verifyThickCaseFieldJs(String(epMeta[mkTc]), 'エピソードメタデータ（' + mkTc + '）');
            if (!mtcRes.ok) return mtcRes;
          }
        }
      }

      const domCtxCorr = String(prod || '') + ' ' + String(formal || '') + '\\n' + snipCorr;
      const domCtxRaw = String(prod || '') + ' ' + String(formal || '') + '\\n' + snipRaw;
      const isMugCtx = mechId === 'tableware_mug' || mechId === 'tableware_mug_kitchen' || /マグ|カップ|食器/.test(domCtxCorr);
      const universalDomainRules = [
        [/解凍/, /解凍/, '解凍', false],
        [/夜(?:だけ|用|専用)/, /夜|寝る前|就寝/, '夜用・夜専用', false],
        [/ベッド|枕元|寝返り|寝室/, /ベッド|枕|寝返り|寝室/, '寝室・ベッド用途', true],
        [/ピンセット/, /ピンセット/, 'ピンセット', false],
        [/スパチュラ/, /スパチュラ/, 'スパチュラ', false],
        [/スポイト/, /スポイト/, 'スポイト', false],
        [/折りたたみ端子|端子一体型/, new RegExp(AFF_FOLDING_CONN_NP_RE.source + '|直挿し|端子.{0,8}内蔵|内蔵.{0,8}端子'), '端子一体型', false],
        [/ファンデ|ベースメイク|下地|メイク前/, /朝|メイク前|洗顔|下地|ファンデ|化粧|メイク|美容液|パッド|バーム|クレンジング|スキンケア/, 'メイク・スキンケア文脈', false],
        [/無香料|低臭/, /無香料|無臭|におい|匂い|香り|におわ/, '無香料・低臭', false],
        [/泡立|泡切|白い泡/, /泡/, '泡特徴', false],
        [/食洗機/, /食洗機/, '食洗機', false],
        [/電子レンジ|(?<!ク)レンジ(?!ング)/, /(?<!ク)レンジ(?!ング)/, '電子レンジ', false],
      ];
      function verifyDomainAnchoringJs(domTxt, domLbl) {
        const sDom = String(domTxt || '');
        const scDom = isMugCtx ? sDom.replace(/食洗機や(?:電子)?レンジ(?:に使えるかで|の手間)|持ち手・食洗機・レンジ仕様準拠/g, ' ') : sDom;
        for (const [dCrx, dRrx, dName, useRawD] of universalDomainRules) {
          if (dCrx.test(scDom)) {
            if (!dRrx.test(useRawD ? domCtxRaw : domCtxCorr)) {
              return { ok: false, err: domLbl + ' の主張（『' + dName + '』）に対応する根拠が evidence_snippets 内に存在しません' };
            }
          }
        }
        return { ok: true, err: '' };
      }
      for (const idxDm of [0, 1, 2]) {
        if ((!canonBuiltinLines || !canonBuiltinLines[idxDm].has(String(lines[idxDm] || '').trim())) && !isBuiltinSku) {
          const dmRes = verifyDomainAnchoringJs(String(lines[idxDm] || ''), 'Clip ' + (idxDm + 1));
          if (!dmRes.ok) return dmRes;
        }
      }
      if (epMeta && !isBuiltinSku && !canonBuiltinLines) {
        for (const mkDm of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          if (epMeta[mkDm]) {
            const mdmRes = verifyDomainAnchoringJs(String(epMeta[mkDm]), 'エピソードメタデータ（' + mkDm + '）');
            if (!mdmRes.ok) return mdmRes;
          }
        }
      }

      const hasMandatoryThawEv = usableSnip.includes('解凍');
      const mThDur = usableSnip.match(/[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*時間(?:半)?/);
      const mThLoc = usableSnip.match(/(冷蔵庫|冷蔵室|常温|室温|自然解凍)で/);
      function verifyThawFieldJs(thTxt, thLbl, allowMetaHook = false, requireThaw = false) {
        const sTh = String(thTxt || '');
        for (const locCand of ['冷蔵庫', '冷蔵室', '常温', '室温', '自然解凍']) {
          if (sTh.includes(locCand + 'で') && !usableSnip.includes(locCand)) {
            return { ok: false, err: thLbl + ' の場所条件（' + locCand + 'で）が根拠原文と一致しません' };
          }
        }
        if (hasMandatoryThawEv && /解凍(?:せず|しないで|なし|不要|いらず)/.test(sTh)) {
          return { ok: false, err: thLbl + ' が必須の解凍工程を否定しています' };
        }
        if (!sTh.includes('解凍')) {
          if (hasMandatoryThawEv && (requireThaw || /(?:お皿に出す|切り分ける|袋から出す|箱から出す|そのまま食べ(?:る|られる))だけ/.test(sTh))) {
            return { ok: false, err: thLbl + ' に必須の解凍工程が欠落しています' };
          }
          return { ok: true, err: '' };
        }
        if ((sTh.match(/解凍/g) || []).length > 1) {
          return { ok: false, err: thLbl + ' に解凍工程の重複記載が含まれています' };
        }
        if (allowMetaHook) {
          const thRem = sTh.replace(/解凍の?(?:手順|時間|方法|仕方|確認)/g, ' ');
          if (!thRem.includes('解凍') && !/冷蔵庫|冷蔵室|常温|室温|自然解凍|[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:時間|分|秒)/.test(sTh)) {
            return { ok: true, err: '' };
          }
        }
        if (mThDur && !normalizeQtyToken(sTh).includes(normalizeQtyToken(mThDur[0]))) {
          return { ok: false, err: thLbl + ' に解凍時間の指定が根拠原文から欠落しています' };
        }
        if (mThLoc && !sTh.includes(mThLoc[1] + 'で')) {
          return { ok: false, err: thLbl + ' に解凍場所（冷蔵庫で／常温で等）の指定が根拠原文から欠落しています' };
        }
        return { ok: true, err: '' };
      }
      for (const idxTh of [0, 1, 2]) {
        if ((!canonBuiltinLines || !canonBuiltinLines[idxTh].has(String(lines[idxTh] || '').trim())) && !isBuiltinSku) {
          let thS = String(lines[idxTh] || '');
          if (idxTh === 2) {
            for (const nmTh3 of [formal, prod]) {
              if (nmTh3) thS = thS.split(nmTh3).join(' ');
            }
            if (thS.includes('解凍') || (hasMandatoryThawEv && /(?:お皿に出す|切り分ける|そのまま食べ(?:る|られる))だけ/.test(thS))) {
              return { ok: false, err: 'Clip 3（CTA）に追加または省略された解凍手順を含めることはできません' };
            }
          } else {
            const thRes = verifyThawFieldJs(thS, 'Clip ' + (idxTh + 1), idxTh === 0, (idxTh === 1 && mechId === 'chilled_sweets_bakery'));
            if (!thRes.ok) return thRes;
          }
        }
      }
      if (epMeta && !isBuiltinSku && !canonBuiltinLines) {
        for (const mkTh of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          if (epMeta[mkTh]) {
            const mthRes = verifyThawFieldJs(
              String(epMeta[mkTh]),
              'エピソードメタデータ（' + mkTh + '）',
              mkTh === 'demand_vs',
              ((mkTh === 'scene_summary' || mkTh === 'benefit_core') && mechId === 'chilled_sweets_bakery')
            );
            if (!mthRes.ok) return mthRes;
          }
        }
      }

      const allowOilPourEq = /(?:(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)[^。、]*?(?:入れ|加え)/.test(usableSnip);
      function verifyAnyFieldEntityQtyJs(txtEq, lblEq) {
        const sEq = String(txtEq || '');
        const ownRes = verifyFailClosedWoQtyOwnershipCoreJs(sEq, woSnip, qtyTokenRe, mechId, lblEq);
        if (!ownRes.ok) return ownRes;
        return verifyCookingActionPolarityCoreJs(sEq, woSnip, allowOilPourEq, lblEq, true);
      }

      for (const idxEq of [0, 1, 2]) {
        if ((!canonBuiltinLines || !canonBuiltinLines[idxEq].has(String(lines[idxEq] || '').trim())) && !isBuiltinSku) {
          let eqTxtCheck = String(lines[idxEq] || '');
          if (idxEq === 2) {
            for (const nmEq3 of [formal, prod]) {
              if (nmEq3 && eqTxtCheck.includes(nmEq3) && !new RegExp('(?:お?水|油|[:：＝=（(]|は、|を、)\\\\s*' + nmEq3.replace(/[.*+?^$()|{}\\[\\]\\\\]/g, '\\\\$&')).test(eqTxtCheck)) {
                eqTxtCheck = eqTxtCheck.replace(nmEq3, ' ');
                break;
              }
            }
          }
          const eqRes = verifyAnyFieldEntityQtyJs(eqTxtCheck, 'Clip ' + (idxEq + 1));
          if (!eqRes.ok) return eqRes;
        }
      }
      if (epMeta && !isBuiltinSku && !canonBuiltinLines) {
        for (const mkEq of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          if (epMeta[mkEq]) {
            const meqRes = verifyAnyFieldEntityQtyJs(String(epMeta[mkEq]), 'エピソードメタデータ（' + mkEq + '）');
            if (!meqRes.ok) return meqRes;
          }
        }
      }

      const hasActiveWoRule = (!woSnip.ambiguous) && (woSnip.needsWater || woSnip.waterFree || woSnip.needsOil || woSnip.oilFree);
      if (hasActiveWoRule) {
        const allowSteamAct = /蒸し焼き|蓋|フタ|ふた/.test(snipCorr);
        const allowOilPourAct = /(?:(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)[^。、]*?(?:入れ|加え)/.test(usableSnip);
        function verifyMentionedWoActionQtyOnlyJs(txtQWo, lblQWo) {
          const scQWo = stripPureWoMetaPhrasesCoreJs(txtQWo, prod, formal);
          for (const wmQ of scQWo.matchAll(/加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)/g)) {
            if (woSnip.needsWater) {
              if (wmQ[0] === '加水' && woSnip.wWord !== 'お水') return { ok: false, err: lblQWo + ' に必須の水分量（' + woSnip.wWord + '）が欠落しています' };
              const afW = scQWo.slice(wmQ.index + wmQ[0].length);
              let afWq = afW;
              let preWQ = false;
              if (woSnip.wWord !== 'お水') {
                const mWq = afW.match(/^\\s*(を\\s*)?([0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))/);
                if (!mWq || normalizeQtyToken('水' + mWq[2]) !== normalizeQtyToken(woSnip.wWord)) {
                  return { ok: false, err: lblQWo + ' の水分量が根拠原文（' + woSnip.wWord + '）と一致しません' };
                }
                preWQ = Boolean(mWq[1]);
                afWq = afW.slice(mWq[0].length);
              } else if (/^\\s*(?:を\\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])/.test(afW)) {
                return { ok: false, err: lblQWo + ' に根拠原文にない水分量が指定されています' };
              }
              if (wmQ[0] === '加水') {
                if (!/^\\s*して/.test(afWq)) return { ok: false, err: lblQWo + ' の加水動作が不適切です' };
              } else if (preWQ) {
                if (!/^\\s*(?:加え|入れ|足し|注い|注ぎ)(?:て|てる|ている|る|ます)/.test(afWq)) {
                  return { ok: false, err: lblQWo + ' の水に対する調理動作が根拠原文と一致しません' };
                }
              } else if (!(/^\\s*を?(?:加え|入れ|足し|注い|注ぎ)(?:て|てる|ている|る|ます)/.test(afWq) || (allowSteamAct && /^\\s*で蒸し焼き/.test(afWq)))) {
                return { ok: false, err: lblQWo + ' の水に対する調理動作が根拠原文と一致しません' };
              }
            } else if (woSnip.waterFree) {
              if (!/水なし(?!では)|水も油も使わず|水を?(?:入れず|使わず|加えず)|加水不要/.test(scQWo)) {
                return { ok: false, err: lblQWo + ' の水に関する記載が『水なし（加水不要）』根拠と一致しません' };
              }
            } else {
              return { ok: false, err: lblQWo + ' に根拠原文にない水の言及が含まれています' };
            }
          }
          for (const omQ of scQWo.matchAll(/(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油/g)) {
            if (woSnip.needsOil) {
              const afO = scQWo.slice(omQ.index + omQ[0].length);
              let afOq = afO;
              let preOQ = false;
              if (woSnip.oWord !== '油') {
                const mOq = afO.match(/^\\s*(を\\s*)?((?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?|[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))/);
                if (!mOq) return { ok: false, err: lblQWo + ' に必須の油分量（' + woSnip.oWord + '）が欠落しています' };
                let gotOQ = normalizeQtyToken('油' + mOq[2]);
                if (/大さじ|小さじ/.test(gotOQ) && !(gotOQ.endsWith('杯') || gotOQ.endsWith('杯半'))) gotOQ += '杯';
                if (gotOQ !== normalizeQtyToken(woSnip.oWord)) {
                  return { ok: false, err: lblQWo + ' の油分量が根拠原文（' + woSnip.oWord + '）と一致しません' };
                }
                preOQ = Boolean(mOq[1]);
                afOq = afO.slice(mOq[0].length);
              } else if (/^\\s*(?:を\\s*)?(?:(?:大さじ|小さじ)|[0-9０-９])/.test(afO)) {
                return { ok: false, err: lblQWo + ' に根拠原文にない油分量が指定されています' };
              }
              const okOAct = preOQ
                ? (/^\\s*(?:ひい|引い)(?:て|てる|ている)|^\\s*(?:ひく|引く)/.test(afOq) || (allowOilPourAct && /^\\s*(?:入れ|加え)(?:て|てる|ている|る|ます)/.test(afOq)))
                : (
                  /^\\s*を?(?:ひい|引い)(?:て|てる|ている)|^\\s*を?(?:ひく|引く)/.test(afOq)
                  || (woSnip.needsWater && /^\\s*と\\s*(?:お?水|水[0-9０-９])/.test(afOq))
                  || (allowOilPourAct && /^\\s*を?(?:入れ|加え)(?:て|てる|ている|る|ます)/.test(afOq))
                );
              if (!okOAct) {
                return { ok: false, err: lblQWo + ' の油に対する調理動作が根拠原文と一致しません' };
              }
            } else if (woSnip.oilFree) {
              if (!/油なし(?!では)|水も油も使わず|油を?(?:ひかずに?|引かずに?|使わず)|油不要/.test(scQWo)) {
                return { ok: false, err: lblQWo + ' の油に関する記載が『油なし（油不要）』根拠と一致しません' };
              }
            } else {
              return { ok: false, err: lblQWo + ' に根拠原文にない油の言及が含まれています' };
            }
          }
          return { ok: true, err: '' };
        }
        function verifyCookingWoCompletenessJs(txtCook, lblCook) {
          return verifyCookingWoCompletenessCoreJs(txtCook, lblCook, woSnip, allowSteamAct, allowOilPourAct);
        }

        if ((!canonBuiltinLines || !canonBuiltinLines[0].has(String(lines[0] || '').trim())) && !isBuiltinSku) {
          const c1WoS = String(lines[0] || '').trim();
          if ((c1WoS.match(/加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)/g) || []).length > 1 || (c1WoS.match(/(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油/g) || []).length > 1) {
            return { ok: false, err: 'Clip 1 に水または油の重複記載が含まれています' };
          }
          const c1WoRem = stripPureWoMetaPhrasesCoreJs(c1WoS, prod, formal);
          if (WO_OR_FRY_PROC_MENTION_RE.test(c1WoRem)) {
            const c1WoSents = (c1WoS.match(/[^。！？!?]+[。！？!?]*/g) || []).map((x) => x.trim()).filter(Boolean);
            const c1ProcSents = c1WoSents.filter((ch) => WO_OR_FRY_PROC_MENTION_RE.test(stripPureWoMetaPhrasesCoreJs(ch, prod, formal)));
            const isPureHabitQuestion = c1ProcSents.length > 0 && c1ProcSents.every((ch) => (
              /(?:加え|入れ|足し|注い|ひい|引い)(?:てる|ている|てますか)[?？\\s]*$/.test(ch)
              && !/^(?:これ|この|本品)[はがも]/.test(ch)
              && !/だけ|のみ/.test(ch)
            ));
            if (!isPureHabitQuestion) {
              const cw1 = verifyCookingWoCompletenessJs(c1WoS, 'Clip 1');
              if (!cw1.ok) return cw1;
            } else {
              const qw1 = verifyMentionedWoActionQtyOnlyJs(c1WoS, 'Clip 1');
              if (!qw1.ok) return qw1;
            }
          }
        }
        if ((!canonBuiltinLines || !canonBuiltinLines[1].has(String(lines[1] || '').trim())) && !isBuiltinSku) {
          const cw2 = verifyCookingWoCompletenessJs(String(lines[1] || ''), 'Clip 2');
          if (!cw2.ok) return cw2;
        }
        if ((!canonBuiltinLines || !canonBuiltinLines[2].has(String(lines[2] || '').trim())) && !isBuiltinSku) {
          let c3WoSc = String(lines[2] || '');
          for (const nmC3 of [formal, prod]) {
            if (nmC3) c3WoSc = c3WoSc.split(nmC3).join(' ');
          }
          if (WO_OR_FRY_PROC_MENTION_RE.test(c3WoSc)) {
            return { ok: false, err: 'Clip 3（CTA）に追加または省略された調理指示を含めることはできません' };
          }
        }
        if (epMeta && !isBuiltinSku && !canonBuiltinLines) {
          for (const mkHd of ['title', 'demand_vs']) {
            const mvHd = String(epMeta[mkHd] || '');
            const whHd = (mvHd.match(/加水|(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水(?!餃子)/g) || []).length;
            const ohHd = (mvHd.match(/(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油/g) || []).length;
            if (whHd > 1 || ohHd > 1) {
              return { ok: false, err: 'エピソードメタデータ（' + mkHd + '）に水または油の重複記載が含まれています' };
            }
            const mvWoRem = stripPureWoMetaPhrasesCoreJs(mvHd, prod, formal);
            if (WO_OR_FRY_PROC_MENTION_RE.test(mvWoRem)) {
              const mhdRes = verifyCookingWoCompletenessJs(mvHd, 'エピソードメタデータ（' + mkHd + '）');
              if (!mhdRes.ok) return mhdRes;
            }
          }
          for (const mkCw of ['benefit_core', 'scene_summary']) {
            if (epMeta[mkCw]) {
              const mcw = verifyCookingWoCompletenessJs(String(epMeta[mkCw]), 'エピソードメタデータ（' + mkCw + '）');
              if (!mcw.ok) return mcw;
            }
          }
        }
      }

      let claimSrc = String(lines[1] || '');
      for (const ig of [prod, brand]) {
        for (const pt of String(ig || '').split(/[\\s　\\/／・]+/)) {
          if (pt.length >= 2 && !/^(?:[0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+|[0-9０-９]+)(?:\\.[0-9０-９]+)?\\s*(?:ml|g|kg|cm|mm|m|枚|個|本|粒|包|袋|mAh|W)$/i.test(pt)) {
            claimSrc = claimSrc.split(pt).join(' ');
          }
        }
      }
      const rawToks = claimSrc.match(/(?:大さじ|小さじ)\\s*(?:[0-9０-９]+\\s*と\\s*[0-9０-９]+\\s*[\\/／]\\s*[0-9０-９]+|[0-9０-９一二三]+(?:\\.[0-9０-９]+|\\s*[\\/／]\\s*[0-9０-９]+)?)\\s*(?:杯半|杯)?|(?:[0-9０-９]+\\s*と\\s*[0-9０-９]+\\s*[\\/／]\\s*[0-9０-９]+|[0-9０-９]+(?:\\.[0-9０-９]+|\\s*[\\/／]\\s*[0-9０-９]+)?)\\s*(?:ml|mL|cc|カップ半|カップ|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間半|時間|秒|分|本|杯半|杯)|ピンセット|ひと拭き|ベタつか|べたつか|ペタつか|ベタつきにく|よれにく|よれない|下地|ファンデ|洗顔|スポイト|乳白色|無香料|におわ|におい|ふわっと|練り香水|丸缶|スパチュラ|濡れた手|白い泡|泡切れ|とろっ|なじんだ|もっちり|しっとり|ピリピリ|ツンと|つけすぎ|飛び散り|水も油も使わず|油をひかず|水なし|油なし|お水|油をひいて|油と|蒸し焼き|電子レンジ|レンジ|お弁当|一口サイズ|解凍|食洗機|折りたたみ|端子|コード|寝返り|ベッド|枕元|編み込み|シリコン|ナイロン|断線しにく|洗濯機|シワ|透けにく|毛玉|くもり|曇り|自立|保温|保冷|結露|溶かし|溶け|小粒|飲みやす|なめらか|濃厚|[一-龠]{2,6}|[ァ-ヶー]{2,8}/g) || [];
      const candToks = rawToks.map((t) => t.trim()).filter((t) => t.length >= 2 && !GENERIC_CLAIM_STOPS.has(t));
      if (!candToks.length) return { ok: false, err: 'Clip 2の台詞に具体的な使用特徴・ベネフィット主張が含まれていません（箱の色や容器外観のみでは登録できません）' };

      const targetForTokens = (isHonestNightSplit || isHonestShortCableSplit) ? snipCorr : usableSnip;
      const normSnip = normalizeQtyToken(targetForTokens);
      const matched = candToks.filter((tk) => {
        const nt = normalizeQtyToken(tk);
        if (snipQtySet.has(nt)) return true;
        if (!/[0-9]/.test(nt) && normSnip.includes(nt)) return true;
        return CLAIM_SYNONYM_GROUPS.some((rx) => rx.test(tk) && rx.test(targetForTokens));
      });
      if (!matched.length || (matched.length / candToks.length) < 0.5) {
        return { ok: false, err: '台詞の主張（' + candToks.slice(0, 5).join(', ') + '）に対し evidence_snippets の裏付けが不足しています' };
      }

      // Universal 100% Per-Token & Per-Sentence Allowlist Entailment across Clip 1, Clip 2, Clip 3 (CTA), and Episode Metadata
      const isShortCableEv = /[1-6]0\\s*(?:cm|センチ)|0\\.[1-6]\\s*(?:m|メートル)/i.test(snipCorr);
      const hasSlackEv = hasBoundBedroomCableSlack(usableSents, snipRaw);
      const okPbEv = hasBoundDirectPlugPowerbank(usableSents, snipRaw).ok;
      const normSnipCorr = normalizeQtyToken(snipCorr);

      function preScrubStructural(txt) {
        let out = String(txt || '');
        if (isSale && verifiedOffer) {
          out = out.split(verifiedOffer).join(' ').split(verifiedOffer.slice(0, 18)).join(' ').split(verifiedOffer.slice(0, 16)).join(' ');
          out = out.split('確定特典・セール決着編').join(' ').split('今チェック').join('チェック');
        }
        out = out.replace(SAFE_STRUCTURAL_COMPOUNDS_RE, ' ');
        if (hasSlackEv) {
          out = out.split('余裕が残る').join(' ').split('たるみの余裕が残る').join(' ').split('引っ張られ').join(' ');
        }
        if (okPbEv) {
          out = out.split('コード無しで').join(' ').split('挿すだけで').join(' ');
        }
        if (isHonestThickCaseCaveat && snipCorr.includes('干渉')) {
          out = out.split('ケースは当たる').join('ケース ').split('厚いと当たる').join('厚い ');
        }
        if (isShortCableEv) {
          out = out.split('確認せず買うと').join(' ').split('ベッド周りでは届かない').join(' ').split('手元で余らず').join(' ');
        }
        if (hasEveryMorningEv) {
          out = out.split('毎朝助かっ').join(' ').split('毎朝').join(' ');
        }
        if (hasDailyEv) {
          out = out.split('毎日出番').join(' ').split('毎日').join(' ');
        }
        for (const w of [formal, prod, brand]) {
          for (const pt of String(w || '').split(/[\\s　\\/／・()（）]+/)) {
            if (pt.length >= 2 && !/^(?:[0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+|[0-9０-９]+)(?:\\.[0-9０-９]+)?\\s*(?:枚入り|枚入|個入り|個入|粒入り|粒入|袋セット|本セット|個セット|点セット|mAh|mah|Wh|kcal|mL|ML|ml|kg|mg|cm|mm|W|L|g|m|枚|個|本|粒|包|袋)$/i.test(pt)) {
              out = out.split(pt).join(' ');
            }
          }
        }
        return out;
      }

      function pureTokBacked(tk, useCorr = false, allowCat = false) {
        const nt = normalizeQtyToken(tk);
        if (snipQtySet.has(nt)) return true;
        const srcTxt = useCorr ? snipCorr : targetForTokens;
        const srcNorm = useCorr ? normSnipCorr : normSnip;
        if (/[0-9]/.test(nt)) return srcNorm.includes(nt);
        if (srcTxt.includes(tk) || srcNorm.includes(nt)) return true;
        if (allowCat && catLabel && String(catLabel).includes(tk)) return true;
        return CLAIM_SYNONYM_GROUPS.some((rx) => rx.test(tk) && rx.test(srcTxt));
      }

      function lineIsUnchangedBuiltin(idxL) {
        if (canonBuiltinLines) return canonBuiltinLines[idxL].has(String(lines[idxL] || '').trim());
        return isBuiltinSku;
      }

      if (!lineIsUnchangedBuiltin(2)) {
        if (!CTA_CART_CUE_RE.test(String(lines[2] || ''))) {
          return { ok: false, err: 'Clip 3（CTA）には確認済み商品への購入導線（左下・カート・詳細チェック等）のみを記載してください' };
        }
        const c3Body = (isSale && verifiedOffer) ? String(lines[2] || '').split(verifiedOffer).join('') : String(lines[2] || '');
        const c3Sents = c3Body.split(/[。！？!?]+/).map((x) => x.trim()).filter(Boolean);
        if (c3Sents.length !== 1) {
          return { ok: false, err: 'Clip 3（CTA）は商品提示と購入先誘導の1文のみで構成してください（未確認の追加文は記載できません）' };
        }
        if (!isSale) {
          const c3NameParts = [];
          for (const w of [formal, prod, brand]) {
            for (const pt of String(w || '').split(/[\\s　\\/／・()（）]+/)) {
              if (pt.length >= 2) c3NameParts.push(pt);
            }
          }
          if (c3NameParts.length && !c3NameParts.some((pt) => String(lines[2] || '').includes(pt))) {
            return { ok: false, err: 'Clip 3（CTA）に対象商品名が含まれていません' };
          }
        }
      }

      for (const idxOb of [0, 1, 2]) {
        if (!lineIsUnchangedBuiltin(idxOb)) {
          if (SPACED_KANA_OBFUSC_RE.test(String(lines[idxOb] || ''))) {
            return { ok: false, err: 'Clip ' + (idxOb + 1) + ' に不自然な1文字分割かな表記が含まれています' };
          }
          if (BAD_ROLE_INVERSION_RE.test(String(lines[idxOb] || ''))) {
            return { ok: false, err: 'Clip ' + (idxOb + 1) + ' に根拠原文の主語・対象・道具関係を反転させた表現が含まれています' };
          }
          if ((idxOb === 1 || idxOb === 2) && AFFIRM_INTERROGATIVE_RE.test(String(lines[idxOb] || ''))) {
            return { ok: false, err: 'Clip ' + (idxOb + 1) + '（実証・CTA）に疑問形（？・〜ですか等）は使用できません' };
          }
        }
      }

      if (!lineIsUnchangedBuiltin(0) && !isHonestNightSplit) {
        if (/(?:これ|この商品|この[一-龠ァ-ヶー]{1,12}|本品)[はがも][^。！？!?]{0,18}(?:でき(?:ない|ません)|使え(?:ない|ません)|壊れ|こわれ|付いて(?:ない|いない)|ついて(?:ない|いない)|不良|欠陥)/.test(String(lines[0] || ''))) {
          return { ok: false, err: 'Clip 1 に根拠と矛盾する商品機能否定・欠陥主張が含まれています' };
        }
      }

      for (const idxPol of [1, 2]) {
        if (lineIsUnchangedBuiltin(idxPol)) continue;
        const lnPol = (isSale && verifiedOffer) ? String(lines[idxPol] || '').split(verifiedOffer).join('') : String(lines[idxPol] || '');
        const clausesPol = lnPol.split(/[。！？!?、，]+/).map((x) => x.trim()).filter(Boolean);
        for (const clPol of clausesPol) {
          if (isHonestNightSplit && /朝は(?:避け|使えない)/.test(clPol)) continue;
          if (isHonestNightSplit && snipRaw.includes('ベタつきが残') && clPol.includes('ベタつきが残るから')) continue;
          if (isHonestShortCableSplit && /ベッドには使わず/.test(clPol)) continue;
          if (UNNEGATED_DEFECT_PRED_RE.test(clPol)) {
            return { ok: false, err: 'Clip ' + (idxPol + 1) + ' に根拠と矛盾する欠陥・不具合主張（『' + clPol + '』）が含まれています' };
          }
          if (SPOKEN_INABILITY_OR_ABSENCE_RE.test(clPol) || PROHIB_SENT_RE.test(clPol)) {
            return { ok: false, err: 'Clip ' + (idxPol + 1) + ' に根拠と矛盾する機能否定・非対応主張（『' + clPol + '』）が含まれています' };
          }
          let negScrub = clPol;
          if (woSnip.waterFree) negScrub = negScrub.replace(/水も油も使わず|水なし|水を?入れず|水を?使わず/g, ' ');
          if (woSnip.oilFree) negScrub = negScrub.replace(/水も油も使わず|油なし|油を?ひかずに?|油を?引かずに?|油を?使わず/g, ' ');
          if (okPbEv) negScrub = negScrub.replace(/コードが垂れない|コード無しで/g, ' ');
          if (hasSlackEv) negScrub = negScrub.replace(/張らない|引っ張られない/g, ' ');
          if (/ベタつか|べたつか|ペタつか|さらっと|サラッと/.test(usableSnip)) negScrub = negScrub.replace(/(?:ベタ|べた|ペタ)つか(?:ない|ず)/g, ' ');
          if (/よれにく|よれない|よれず|ヨレ|崩れにく|(?:ノリ|のり)が良/.test(usableSnip)) negScrub = negScrub.replace(/(?:よれ|ヨレ|崩れ)(?:ない|ず)/g, ' ');
          if (/ダマにな|溶け/.test(usableSnip)) negScrub = negScrub.replace(/ダマになら(?:ない|ず)/g, ' ');
          if (/無香料|無臭|におい|匂い/.test(usableSnip)) negScrub = negScrub.replace(/におわ(?:ない|ず)|においが気になら(?:ない|ず)/g, ' ');
          if (/ふわっと|控えめ|強すぎな|つけすぎ|練り香水|バーム/.test(usableSnip)) negScrub = negScrub.replace(/つけすぎ(?:ない|ず)/g, ' ');
          if (/小さいバッグ|コンパクト|軽量|軽くて|持ち運び|シリコン|絡まら/.test(snipCorr)) negScrub = negScrub.replace(/かさばら(?:ない|ず)|絡まら(?:ない|ず)/g, ' ');
          if (usableSnip.includes('ピンセット')) negScrub = negScrub.replace(/指先で触れずに?/g, ' ');
          if (isHonestShortCableSplit) negScrub = negScrub.replace(/手元で余らず/g, ' ');
          for (const exNeg of ['結露しない', '断線しない', '漏れない', '焦げない', 'くっつかない', 'ピリピリせず', 'ツンとせず', '飛び散らず']) {
            if (usableSnip.includes(exNeg)) negScrub = negScrub.split(exNeg).join(' ');
          }
          negScrub = negScrub.replace(/迷わず|迷わない|気兼ねなく/g, ' ');
          if (AFFIRM_CLIP_NEG_MORPH_RE.test(negScrub)) {
            return { ok: false, err: 'Clip ' + (idxPol + 1) + ' に根拠原文で裏付けられない否定表現（『' + clPol + '』）が含まれています' };
          }
        }
      }

      if (!lineIsUnchangedBuiltin(1)) {
        const c2Sents = String(lines[1] || '').split(/[。！？!?]+/).map((x) => x.trim()).filter(Boolean);
        if (!c2Sents.length) return { ok: false, err: 'Clip 2の台詞が空です' };
        const c2BareStops = new Set(['これ', '仕様', '普段', '普段使', '生活', '使', '扱', '商品', '本体', '専用', '自分', '私']);
        for (const c2s of c2Sents) {
          const scC2s = preScrubStructural(c2s);
          const sToks = (scC2s.match(PURE_CONTENT_TOK_RE) || []).filter((t) => !c2BareStops.has(t));
          const anyBacked = sToks.some((t) => pureTokBacked(t, isHonestNightSplit || isHonestShortCableSplit, false));
          if (!anyBacked) {
            if (!((hasSlackEv && c2s.includes('余裕が残る')) || (hasEveryMorningEv && c2s.includes('毎朝')))) {
              return { ok: false, err: 'Clip 2の文『' + c2s + '』に根拠原文で裏付けられた商品特徴が含まれていません' };
            }
          }
        }
      }

      const clipAllowSpecs = [
        [0, HOOK_STRUCTURAL_ALLOW, true, true],
        [1, PROOF_STRUCTURAL_ALLOW, (isHonestNightSplit || isHonestShortCableSplit), false],
        [2, CTA_STRUCTURAL_ALLOW, true, true],
      ];
      for (const [idxC, allowSet, useCorrFlag, allowCatFlag] of clipAllowSpecs) {
        if (lineIsUnchangedBuiltin(idxC)) continue;
        const scLn = preScrubStructural(String(lines[idxC] || ''));
        for (const tk of (scLn.match(PURE_CONTENT_TOK_RE) || [])) {
          if (!allowSet.has(tk) && !pureTokBacked(tk, useCorrFlag, allowCatFlag)) {
            return { ok: false, err: 'Clip ' + (idxC + 1) + ' に根拠原文で確認できない主張語（『' + tk + '』）が含まれています' };
          }
        }
      }

      function scrubForHiraCheck(txt) {
        let out = String(txt || '');
        if (isSale && verifiedOffer) {
          out = out.split(verifiedOffer).join(' ').split(verifiedOffer.slice(0, 18)).join(' ').split(verifiedOffer.slice(0, 16)).join(' ');
          out = out.split('確定特典・セール決着編').join(' ');
        }
        for (const w of [formal, prod, brand]) {
          for (const pt of String(w || '').split(/[\\s　\\/／・()（）]+/)) {
            if (pt.length >= 2) out = out.split(pt).join(' ');
          }
        }
        out = out.split('迷わず').join(' ').split('迷わない').join(' ').split('気兼ねなく').join(' ');
        if (woSnip.waterFree) out = out.split('水も油も使わず').join(' ').split('なしでお').join(' ').split('なしで').join(' ');
        if (woSnip.oilFree) out = out.split('油をひかずに').join(' ').split('油をひかず').join(' ').split('なしで').join(' ');
        if (okPbEv) out = out.split('コードが垂れない').join(' ');
        if (/ベタつか|べたつか|ペタつか|さらっと|サラッと/.test(usableSnip)) {
          out = out.split('つかずすぐ').join(' ').split('つかず').join(' ').split('つかない').join(' ').split('べたつかない').join(' ');
        }
        if (/よれにく|よれない|よれず|ヨレ|崩れにく|(?:ノリ|のり)が良/.test(usableSnip)) {
          out = out.split('よれない').join(' ');
        }
        if (/小さいバッグ|コンパクト|軽量|軽くて|持ち運び|シリコン|絡まら/.test(snipCorr)) {
          out = out.split('でかさばらないから').join(' ').split('かさばらない').join(' ').split('絡まらず').join(' ');
        }
        if (usableSnip.includes('ピンセット')) out = out.split('触れずに').join(' ');
        if (isHonestThickCaseCaveat && snipCorr.includes('干渉')) out = out.split('は当たることもある').join(' ');
        return out;
      }

      const hiraClipSpecs = [
        [0, HOOK_HIRA_ALLOW_RUNS, snipCorr],
        [1, PROOF_HIRA_ALLOW_RUNS, (isHonestNightSplit || isHonestShortCableSplit) ? snipCorr : usableSnip],
        [2, CTA_HIRA_ALLOW_RUNS, usableSnip],
      ];
      for (const [idxH, hAllowSet, hSrcTxt] of hiraClipSpecs) {
        if (lineIsUnchangedBuiltin(idxH)) continue;
        for (const hRun of (scrubForHiraCheck(String(lines[idxH] || '')).match(HIRA_RUN_RE) || [])) {
          if (!hAllowSet.has(hRun) && !hSrcTxt.includes(hRun)) {
            return { ok: false, err: 'Clip ' + (idxH + 1) + ' に根拠原文で確認できないひらがな主張（『' + hRun + '』）が含まれています' };
          }
        }
      }

      const pbEvInfoNp = hasBoundDirectPlugPowerbank(usableSents, snipRaw);
      const isFoldEvNp = pbEvInfoNp.isFolding;
      function normNpStr(sNp) {
        return String(sNp || '')
          .replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0))
          .replace(/／/g, '/').replace(/．/g, '.')
          .replace(/\\s+/g, '');
      }
      function escReJs(s) {
        return String(s).replace(/[.*+?^$()|{}\\[\\]\\\\]/g, '\\\\$&');
      }
      function scrubVerifiedIntactClauses(txtNp, isCtaNp = false, isMetaNp = false) {
        let outNp = String(txtNp || '');
        if (isCtaNp) outNp = outNp.replace(CTA_VALUE_CUE_RE, ' ');
        if (isSale && verifiedOffer) {
          outNp = outNp.split(verifiedOffer).join(' ').split(verifiedOffer.slice(0, 18)).join(' ').split(verifiedOffer.slice(0, 16)).join(' ');
          outNp = outNp.split('確定特典・セール決着編').join(' ');
        }
        if (isFoldEvNp) outNp = outNp.split('折りたたみ端子が本体に付いてる').join(' ');
        if (okPbEv) {
          outNp = outNp
            .split('端子が本体に付いてる').join(' ')
            .split('挿すだけでコードが垂れない').join(' ')
            .split('充電中もコードが垂れず片手でスマホを持てる').join(' ')
            .split('コード無しで片手充電できる').join(' ');
        }
        if (hasSlackEv) {
          outNp = outNp
            .split('ベッドで動かしても余裕が残る').join(' ')
            .split('ベッドの上でスマホを動かしてもたるみの余裕が残る').join(' ')
            .split('枕元でもコードが引っ張られない').join(' ');
          outNp = outNp.replace(/長さが[0-9０-９]+(?:\\.[0-9０-９]+)?(?:メートル|m|センチ|cm)ある/g, ' ');
        }
        if (!woSnip.ambiguous) {
          if (woSnip.waterFree && woSnip.oilFree) outNp = outNp.split('水も油も使わず').join(' ');
          if (woSnip.oilFree) outNp = outNp.split('油をひかずに').join(' ').split('油なしで').join(' ');
          if (woSnip.waterFree) outNp = outNp.split('水なしで').join(' ');
          if (woSnip.needsOil) {
            const owNp = woSnip.oWord;
            outNp = outNp.split(owNp + 'をひいて').join(' ').split(owNp + 'と').join(' ');
          }
          if (woSnip.needsWater) {
            const wwNp = woSnip.wWord;
            outNp = outNp.split(wwNp + 'を加えて').join(' ').split(wwNp + 'で蒸し焼き').join(' ');
          }
          if ((mechId === 'skillet_steam_food' || /焼く|焼け|焼き/.test(snipCorr)) && (woSnip.waterFree || woSnip.oilFree || woSnip.needsWater || woSnip.needsOil)) {
            outNp = outNp.split('フライパンに並べて焼く').join(' ').split('フライパンへ並べて焼く').join(' ').split('フライパンに').join(' ');
          }
        }
        if (usableSnip.includes('パリパリ') && usableSnip.includes('ジューシー')) {
          outNp = outNp.split('皮パリパリで中ジューシー').join(' ');
        }
        if (!morningBan && /メイク前|朝の洗顔|下地/.test(usableSnip)) {
          outNp = outNp
            .split('メイク前に1枚でひと拭きすると').join('1枚でひと拭きすると')
            .split('メイク前に使っても').join(' ')
            .split('メイク前でも').join(' ')
            .split('メイク前に使って').join(' ')
            .split('ベースメイクへ進みやすい').join(' ')
            .split('スムーズに次のベースメイクへ進める').join(' ');
        }
        if (isHonestNightSplit) {
          outNp = outNp
            .split('私は夜だけ使ってる').join(' ')
            .split('朝を避けて夜のケア専用として').join(' ')
            .split('朝のメイク前を避けて夜のケア時間だけに').join(' ')
            .split('朝のメイク前を避けて夜だけ使っている').join(' ')
            .split('夜のケアとして').join(' ')
            .split('寝る前のケアとして').join(' ')
            .split('夜にピンセットで').join('ピンセットで');
        }
        const twzSrc = isHonestNightSplit ? snipCorr : usableSnip;
        if (/ピンセット(?:で|付き|付属|を?使(?:っ|い|う))/.test(twzSrc) && /1枚(?:で|取って)?ひと拭き|ひと拭き/.test(twzSrc)) {
          outNp = outNp.split('ピンセットで1枚取って').join(' ');
        }
        if (/1枚(?:で|取って)?ひと拭き/.test(usableSnip) && !String(txtNp || '').includes('ピンセット')) {
          outNp = outNp.split('1枚でひと拭きすると').join(' ');
        }
        if (/スポイト(?:式|から)/.test(snipCorr)) {
          outNp = outNp.split('スポイトで出る').join(' ');
        }
        if (/スパチュラで取る白いバーム/.test(usableSnip)) {
          outNp = outNp
            .split('スパチュラで白いバームを清潔に取れて').join(' ')
            .split('スパチュラで白いバームを清潔にすくい').join(' ')
            .split('ぬるま湯ですっきり洗い流す').join(' ');
        }
        if (usableSnip.includes('ポンプ式')) outNp = outNp.split('ポンプを押して').join(' ');
        if (usableSnip.includes('白い泡') && usableSnip.includes('片手')) {
          outNp = outNp.split('洗面所で子どもでも片手で押すだけで白い泡が出て').join('片手で押すだけで白い泡が出て');
        }
        if (isShortCableEv || mechId === 'cable_organizer') {
          for (const matNp of ['シリコン', 'ナイロン', '編み込み']) {
            if (snipCorr.includes(matNp)) outNp = outNp.split(matNp + '素材で').join(' ');
          }
        }
        if (isHonestShortCableSplit) {
          outNp = outNp.split('ベッドには使わず').join(' ').split('手元充電用として').join(' ').split('短めサイズで').join(' ');
        }
        if (/(?:電子)?レンジに対応|レンジで(?:そのまま)?温め/.test(usableSnip)) {
          outNp = outNp.split('レンジで温められる').join(' ');
        }
        if (usableSnip.includes('食洗機') && usableSnip.includes('レンジ')) {
          outNp = outNp.split('食洗機にもレンジにも使える').join(' ');
        }
        if (usableSnip.includes('一口サイズ') && usableSnip.includes('弁当')) {
          outNp = outNp.split('お弁当に入れやすい一口サイズで').join(' ');
        }
        if (isMetaNp && usableSnip.includes('弁当') && usableSnip.includes('レンジ')) {
          outNp = outNp.split('お皿やお弁当にすぐ出せる').join(' ');
        }
        if (isCtaNp) {
          if (mechId === 'tableware_mug_kitchen' || usableSnip.includes('食洗機')) outNp = outNp.split('キッチンで扱いやすい').join(' ');
          if (mechId === 'skillet_steam_food' || mechId === 'microwave_ready_food' || woSnip.waterFree || woSnip.oilFree || woSnip.needsWater || woSnip.needsOil) {
            outNp = outNp.split('冷凍庫に置いておきたい').join(' ').split('冷凍庫に常備したい').join(' ');
          }
          if (okPbEv) outNp = outNp.split('外出用ポーチに入れやすい').join(' ');
          if (mechId === 'chilled_sweets_bakery' || usableSnip.includes('解凍')) outNp = outNp.split('おうち時間用に置きたい').join(' ');
          if (!morningBan && /朝|メイク前|下地|ファンデ/.test(usableSnip)) outNp = outNp.split('メイク前用に探してるなら').join(' ');
          if (isHonestNightSplit || /夜|寝る前/.test(snipCorr)) {
            outNp = outNp.split('夜用のケアで探してる人は').join(' ').split('夜用ケアで探してる人は').join(' ');
          }
        }
        return outNp;
      }

      function verifyNpRoleBinding(txtNp, useCorrNp, isCtaNp = false, isMetaNp = false) {
        const mWq = String(txtNp || '').match(/(?<!化粧)(?<!香)(?<!防)(?<!撥)お?水\\s*((?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?|[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))/);
        if (mWq) {
          const gotW = normalizeQtyToken('水' + mWq[1]);
          const expW = normalizeQtyToken(woSnip.wWord);
          if (!woSnip.needsWater || gotW !== expW) {
            return { ok: false, err: '水の分量指定（' + mWq[0] + '）が根拠原文の水分量と一致しません' };
          }
        }
        const mOq = String(txtNp || '').match(/(?<!醤)(?<!しょう)油\\s*((?:大さじ|小さじ)\\s*[0-9０-９.\\/／と一二三]+\\s*(?:杯半|杯)?|[0-9０-９.\\/／と]+\\s*(?:ml|mL|cc|カップ半|カップ))/);
        if (mOq) {
          let gotO = normalizeQtyToken('油' + mOq[1]);
          if (/大さじ|小さじ/.test(gotO) && !(gotO.endsWith('杯') || gotO.endsWith('杯半'))) gotO += '杯';
          const expO = normalizeQtyToken(woSnip.oWord);
          if (!woSnip.needsOil || gotO !== expO) {
            return { ok: false, err: '油の分量指定（' + mOq[0] + '）が根拠原文の油分量と一致しません' };
          }
        }
        let scNp = scrubVerifiedIntactClauses(txtNp, isCtaNp, isMetaNp);
        for (const wNp of [formal, prod, brand]) {
          for (const ptNp of String(wNp || '').split(/[\\s　\\/／・()（）]+/)) {
            if (ptNp.length >= 2) scNp = scNp.split(ptNp).join(' ');
          }
        }
        const srcBaseNp = useCorrNp ? snipCorr : usableSnip;
        const srcNormNp = normNpStr(srcBaseNp);
        const srcSentsNp = srcBaseNp.split(/[。！？!?\\n\\r]+/).map((s) => normNpStr(s)).filter(Boolean);
        const tailStopHeads = new Set(['進', '進め', '取', '使', '焼', '温', '出', '入', '洗', '見', '置', '味', '流']);
        for (const clNp of scNp.split(MICRO_CLAUSE_SPLIT_RE).map((x) => x.trim()).filter(Boolean)) {
          for (const mNp of clNp.matchAll(NP_PAIR_RE)) {
            const nounNp = mNp[1];
            const partNp = mNp[2];
            if (STRUCTURAL_NP_NOUNS.has(nounNp)) continue;
            const nnNp = normNpStr(nounNp);
            const pnNp = normNpStr(partNp);
            const nVars = new Set([nnNp]);
            if (nnNp.startsWith('お水')) nVars.add('水' + nnNp.slice(2));
            else if (nnNp.startsWith('水')) nVars.add('お' + nnNp);
            if (nnNp.startsWith('三本')) nVars.add('3本' + nnNp.slice(2));
            else if (nnNp.startsWith('3本')) nVars.add('三本' + nnNp.slice(2));
            const coordRxs = Array.from(nVars).map((nv) => new RegExp(escReJs(nv) + '(?:(?:や|と|・)[0-9A-Za-z一-龠ァ-ヶー]{1,14})?' + escReJs(pnNp)));
            if (!coordRxs.some((rx) => rx.test(srcNormNp))) {
              return { ok: false, err: '主語・対象・助詞の結びつき（『' + nounNp + partNp + '』）が根拠原文で確認できません' };
            }
            if (!isCtaNp) {
              const tailNp = clNp.slice(mNp.index + mNp[0].length);
              const tHeads = (tailNp.match(/[0-9０-９]+(?:滴|枚|本|粒|時間半|時間|分|秒|ml|mL|g|kg|cm|m)|[一-龠]{1,6}|[ァ-ヶー]{2,8}/g) || [])
                .filter((th) => !STRUCTURAL_NP_NOUNS.has(th) && !tailStopHeads.has(th));
              if (tHeads.length) {
                const th0 = normNpStr(tHeads[0]);
                let okCo = false;
                for (const sN of srcSentsNp) {
                  for (const rx of coordRxs) {
                    const mS = rx.exec(sN);
                    if (mS) {
                      const afterS = sN.slice(mS.index + mS[0].length);
                      if (afterS.includes(th0) || (th0 === '3本' && afterS.includes('三本')) || (th0 === '三本' && afterS.includes('3本'))) {
                        okCo = true;
                        break;
                      }
                      if (CLAIM_SYNONYM_GROUPS.some((synRx) => synRx.test(th0) && synRx.test(afterS))) {
                        okCo = true;
                        break;
                      }
                    }
                  }
                  if (okCo) break;
                }
                if (!okCo) {
                  return { ok: false, err: '動作対象と述語の組み合わせ（『' + nounNp + partNp + '…' + tHeads[0] + '』）が根拠原文と一致しません' };
                }
              }
            }
          }
        }
        return { ok: true, err: '' };
      }

      for (const [idxNp, isCtaF, useCorrNp] of [[1, false, (isHonestNightSplit || isHonestShortCableSplit)], [2, true, true]]) {
        if (lineIsUnchangedBuiltin(idxNp)) continue;
        const npRes = verifyNpRoleBinding(String(lines[idxNp] || ''), useCorrNp, isCtaF, false);
        if (!npRes.ok) return { ok: false, err: 'Clip ' + (idxNp + 1) + ': ' + npRes.err };
      }

      if (epMeta && !isBuiltinSku && !canonBuiltinLines) {
        for (const mk of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          const mv = String(epMeta[mk] || '');
          if (SPACED_KANA_OBFUSC_RE.test(mv)) {
            return { ok: false, err: 'エピソードメタデータ（' + mk + '）に不自然な1文字分割かな表記が含まれています' };
          }
          if (BAD_ROLE_INVERSION_RE.test(mv)) {
            return { ok: false, err: 'エピソードメタデータ（' + mk + '）に根拠原文の主語・対象関係を反転させた記述が含まれています' };
          }
          if ((mk === 'scene_summary' || mk === 'benefit_core') && AFFIRM_INTERROGATIVE_RE.test(mv)) {
            return { ok: false, err: 'エピソードメタデータ（' + mk + '）に疑問形は使用できません' };
          }
          if (morningBan) {
            const mmSc = (mk === 'scene_summary' || mk === 'benefit_core')
              ? mv.replace(/朝(?:のメイク前)?(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))/g, ' ')
              : mv.replace(/(?:朝|メイク前|化粧前)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)/g, ' ');
            if (/朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中/.test(mmSc)) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）の使用時間帯が朝使用NG・夜限定根拠と矛盾しています' };
            }
          }
          if (nightBan) {
            const nnSc = (mk === 'scene_summary' || mk === 'benefit_core')
              ? mv.replace(/夜(?:は|を|には)?(?:避け(?:て)?|使え(?:ない|ず)|使わ(?:ない|ず))/g, ' ')
              : mv.replace(/(?:夜|寝る前|就寝)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|避け|禁止|NG|不向き|困)/g, ' ');
            if (/夜|毎晩|寝る前|就寝/.test(nnSc)) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）の使用時間帯が夜使用NG・朝限定根拠と矛盾しています' };
            }
          }
          if (bedShortBan) {
            const bbM = (mk === 'scene_summary' || mk === 'benefit_core')
              ? mv.replace(/(?:ベッド|枕元|寝室)(?:には|では|は|周りでは)(?:使わず|使えない|使わない|届かない|短すぎ|短い)/g, ' ')
              : mv.replace(/(?:ベッド|枕元|枕|寝室)[^。！？!?]{0,36}(?:使え(?:ない|ず|ません)|使わ(?:ない|ず)|短すぎ|短い|届かな|不向き|不便|無理)/g, ' ');
            if (/ベッド|枕元|枕|寝室|寝返り/.test(bbM)) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）の利用場面が短距離ケーブル制約と矛盾しています' };
            }
          }
          if (mk === 'scene_summary' || mk === 'benefit_core') {
            const mnpRes = verifyNpRoleBinding(mv, true, false, true);
            if (!mnpRes.ok) return { ok: false, err: 'エピソードメタデータ（' + mk + '）: ' + mnpRes.err };
          }
          const mvPol = (isSale && verifiedOffer) ? mv.split(verifiedOffer).join('') : mv;
          if (['title', 'scene_summary', 'benefit_core'].includes(mk)) {
            if (!(isHonestNightSplit && /朝|夜/.test(mvPol)) && !(isHonestShortCableSplit && /ベッド|手元/.test(mvPol))) {
              if (UNNEGATED_DEFECT_PRED_RE.test(mvPol) || SPOKEN_INABILITY_OR_ABSENCE_RE.test(mvPol)) {
                return { ok: false, err: 'エピソードメタデータ（' + mk + '）に根拠と矛盾する否定・欠陥表現が含まれています' };
              }
            }
          }
          const scMeta = preScrubStructural(mv);
          if (REPEATED_ACTION_PHRASE_RE.test(scMeta)) {
            return { ok: false, err: 'エピソードメタデータ（' + mk + '）に同一動作または対象語の重複が含まれています' };
          }
          const metaQCounts = new Map();
          for (const qm of scMeta.matchAll(qtyTokenRe)) {
            if (!qm[1]) {
              const numN = qm[6].replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/一/g, '1').replace(/二/g, '2').replace(/三/g, '3').replace(/／/g, '/').replace(/．/g, '.');
              if (!(!qm[5] && !qm[8] && numN === '1' && ['枚', '滴', '本'].includes(qm[7]))) {
                if (!snipQtySet.has(normalizeQtyToken(qm[0]))) {
                  return { ok: false, err: 'エピソードメタデータ（' + mk + '）に根拠原文にない数値（' + qm[0].trim() + '）が含まれています' };
                }
              }
            } else if (!snipQtySet.has(normalizeQtyToken(qm[0]))) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）に根拠原文にない数値（' + qm[0].trim() + '）が含まれています' };
            }
            const ckMm = canonQtyCountKeyJs(qm);
            const nextMm = (metaQCounts.get(ckMm) || 0) + 1;
            metaQCounts.set(ckMm, nextMm);
            let allowMm = snipQtyCounts.get(ckMm) || 0;
            if (allowMm === 0 && (ckMm === '1枚' || ckMm === '1滴' || ckMm === '1本')) allowMm = 1;
            if (nextMm > allowMm) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）で分量・数量（' + qm[0].trim() + '）が重複しています' };
            }
          }
          for (const tk of (scMeta.match(PURE_CONTENT_TOK_RE) || [])) {
            if (!META_STRUCTURAL_ALLOW.has(tk) && !pureTokBacked(tk, true, true)) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）に根拠原文で確認できない主張語（『' + tk + '』）が含まれています' };
            }
          }
          for (const hRun of (scrubForHiraCheck(mv).match(HIRA_RUN_RE) || [])) {
            if (!META_HIRA_ALLOW_RUNS.has(hRun) && !snipCorr.includes(hRun)) {
              return { ok: false, err: 'エピソードメタデータ（' + mk + '）に根拠原文で確認できないひらがな主張（『' + hRun + '』）が含まれています' };
            }
          }
        }
      }
      return { ok: true, err: '' };
    }

    const TELOP_PARTICLES = 'はがをにでともへやの';
    const TELOP_CONJ_ENDINGS = [['から', ''], ['けど', ''], ['ので', ''], ['のに', ''], ['ても', 'ら'], ['たら', 'し'], ['だけ', 'どでじ']];
    const TELOP_NO_BREAK_BEFORE = '感的性用式系込済付風状？！';
    const TELOP_SOLO_PARTICLES = 'はがをにでも';
    function telopIsHira(ch) { return ch >= '\\u3041' && ch <= '\\u3096'; }
    function telopWidth(txt) {
      let w = 0;
      for (const ch of Array.from(String(txt))) {
        if (ch === ' ' || ch === '\\u3000') continue;
        w += /^[A-Za-z0-9]$/.test(ch) ? 0.5 : 1;
      }
      return w;
    }
    function telopSegments(clause) {
      const segs = [];
      let cur = '';
      let hiraRun = '';
      for (const ch of Array.from(String(clause))) {
        if (ch === ' ' || ch === '\\u3000') {
          if (cur) { segs.push(cur + ' '); cur = ''; hiraRun = ''; }
          continue;
        }
        let brk = false;
        if (cur && hiraRun) {
          if (!telopIsHira(ch)) {
            if (!('ー々' + TELOP_NO_BREAK_BEFORE).includes(ch) && !hiraRun.endsWith('ひと') && !hiraRun.endsWith('ふた')) {
              brk = Array.from(hiraRun).length >= 2 || TELOP_PARTICLES.includes(hiraRun);
            }
          } else if (TELOP_SOLO_PARTICLES.includes(hiraRun) && Array.from(hiraRun).length === 1 && Array.from(cur).length > 1 && !telopIsHira(Array.from(cur).slice(-2)[0]) && !('はもの' + 'し').includes(ch) && !(hiraRun === 'で' && 'るたてなれき'.includes(ch)) && !(hiraRun === 'に' && ch === 'な' && Array.from(cur).slice(-2)[0] === '気')) {
            brk = true;
          } else {
            for (const [endW, badNext] of TELOP_CONJ_ENDINGS) {
              if (hiraRun.endsWith(endW) && Array.from(hiraRun).length > Array.from(endW).length && !badNext.includes(ch)) { brk = true; break; }
            }
          }
        }
        if (brk) { segs.push(cur); cur = ''; hiraRun = ''; }
        cur += ch;
        hiraRun = telopIsHira(ch) ? hiraRun + ch : '';
      }
      if (cur) segs.push(cur);
      return segs;
    }
    const TELOP_HARD_MAX = 13;
    const TELOP_BREATH_ENDINGS = ['から', 'けど', 'ので', 'のに', 'ても', 'たら'];
    function telopBreakCost(seg) {
      const body = seg.replace(/[ \\u3000]+$/, '');
      if (body !== seg) return 0;
      const chars = Array.from(body);
      for (const e of TELOP_BREATH_ENDINGS) {
        if (body.endsWith(e) && chars.length > e.length && telopIsHira(chars[chars.length - e.length - 1])) return 0;
      }
      if (body.endsWith('なら')) return 0;
      if (chars.every((c) => telopIsHira(c))) return 5;
      if (body.endsWith('から')) return 2;
      const last = chars.length ? chars[chars.length - 1] : '';
      if (last === 'は' || last === 'が' || last === 'を') return 0;
      if (last === 'も') return 5;
      if (last === 'の') return 5;
      if (['に', 'で', 'と', 'へ', 'や'].includes(last)) return 2;
      return 3;
    }
    function telopChunks(clause, maxWidth = 10) {
      // Same packer as muse_studio._telop_chunks: rows aim at maxWidth, may run to TELOP_HARD_MAX rather than split a phrase.
      const segs = telopSegments(clause);
      const n = segs.length;
      if (!n) return [];
      const widths = segs.map((sg) => telopWidth(sg));
      const best = [0];
      for (let k = 0; k < n; k++) best.push(Infinity);
      const back = new Array(n + 1).fill(0);
      for (let j = 1; j <= n; j++) {
        let w = 0;
        for (let i = j - 1; i >= 0; i--) {
          w += widths[i];
          if (w > TELOP_HARD_MAX && j - i > 1) break;
          let cost = best[i] + 1;
          if (w > maxWidth) cost += (w - maxWidth) * 3;
          if (w <= 2) cost += 50;
          else if (w <= 3) cost += 8;
          else if (w <= 4) cost += 5;
          const slack = w < maxWidth ? maxWidth - w : 0;
          cost += 0.02 * slack * slack;
          if (i > 0) cost += telopBreakCost(segs[i - 1]);
          if (cost < best[j] - 1e-9) { best[j] = cost; back[j] = i; }
        }
      }
      const rows = [];
      let j = n;
      while (j > 0) { const i = back[j]; rows.push(segs.slice(i, j).join('').trim()); j = i; }
      rows.reverse();
      const out = [];
      for (let k = 0; k < rows.length; k += 2) out.push(rows.slice(k, k + 2).join('\\n'));
      return out;
    }

    function buildTelopsForLinesJs(lines, fullName) {
      return lines.map((ln, idx) => {
        if (idx === lines.length - 1) {
          const nameChunks = telopChunks(String(fullName || '').trim());
          return [nameChunks.length ? nameChunks[0] : '', String(ln).includes('値段を') ? '左下から\\n値段をチェック' : '左下のカートから\\nチェック'];
        }
        const parts = [];
        for (const m of String(ln).matchAll(/([^。！？!?、]+)([。！？!?、]*)/g)) {
          const body = m[1].replace(/^[ \\u3000]+|[ \\u3000]+$/g, '');
          if (!body) continue;
          // 、。 dropped; ？！ kept, or 「気にしてない？」 reads as the opposite.
          const mark = /[？?]/.test(m[2]) ? '？' : (/[！!]/.test(m[2]) ? '！' : '');
          if (parts.length && (body.startsWith('って') || body.startsWith('と思'))) {
            const prev = parts[parts.length - 1];
            parts[parts.length - 1] = [prev[0] + prev[1] + body, mark];
            continue;
          }
          parts.push([body, mark]);
        }
        const chunks = [];
        let carry = '';
        parts.forEach(([b, mark], k) => {
          let body = b;
          if (carry) { body = carry + ' ' + body; carry = ''; }
          if (k < parts.length - 1 && telopWidth(body + mark) <= 2) { carry = body + mark; return; }
          const clChunks = telopChunks(body);
          if (clChunks.length && mark) clChunks[clChunks.length - 1] += mark;
          chunks.push(...clChunks);
        });
        return chunks.length ? chunks : [String(ln)];
      });
    }

    function isVerifiedOfferGrounded(offerTxt, cleanSnips, builtinId, bannedTerms = [], targetProdCtx = '') {
      const ot = String(offerTxt || '').trim();
      if (ot.length < 4 || ot.includes('<') || ot.includes('>')) return false;
      if (PHARMA_RE.test(ot) || DISCLAIMER_RE.test(ot)) return false;
      for (const bt of (bannedTerms || [])) {
        const cBt = String(bt).split('（')[0].trim();
        if (cBt && ot.includes(cBt)) return false;
      }
      if (builtinId && BUILTIN_MAP[builtinId]) {
        const bVo = String(((BUILTIN_MAP[builtinId].confirmed_facts || {}).verified_offer_text) || '').trim();
        return Boolean(bVo) && ot === bVo;
      }
      const rawStripped = (cleanSnips || []).map((s) => stripSnippetLabelPrefix(s)).filter(Boolean);
      const snipRaw = rawStripped.join('\\n');
      if (!snipRaw || META_IGNORANCE_RE.test(snipRaw)) return false;
      const normOt = ot.replace(/\\s+/g, '');
      const negTailRe = /^(?:では(?:ない|ありません|なく)|じゃ(?:ない|ありません|なく)|なし|無し|対象外|終了|不可|でき(?:ません|ない)|付きません|つきません|ありません)/;
      for (const rawSt of snipRaw.split(/[。！？!?\\n\\r]+/)) {
        const stC = rawSt.trim();
        if (!stC || hasForeignNamedSubject(stC, targetProdCtx) || THIRD_PERSON_EXPERIENCER_RE.test(stC)) continue;
        const pol = classifySentencePolarity(stC, targetProdCtx);
        if (pol === 'pos' || pol === 'fact') {
          const aff = extractAffirmedClause(stC).replace(/\\s+/g, '');
          const pos = aff.indexOf(normOt);
          if (pos !== -1 && !negTailRe.test(aff.slice(pos + normOt.length))) return true;
        }
      }
      return false;
    }

    function collectNestedStrings(val) {
      const out = [];
      if (typeof val === 'string') {
        if (val.trim()) out.push(val);
      } else if (Array.isArray(val)) {
        for (const item of val) out.push(...collectNestedStrings(item));
      } else if (val && typeof val === 'object') {
        for (const v of Object.values(val)) out.push(...collectNestedStrings(v));
      }
      return out;
    }

    function canonicalJsonStr(val) {
      if (val === null || typeof val !== 'object') return JSON.stringify(val);
      if (Array.isArray(val)) return '[' + val.map((x) => canonicalJsonStr(x)).join(',') + ']';
      const keys = Object.keys(val).sort();
      return '{' + keys.map((k) => JSON.stringify(k) + ':' + canonicalJsonStr(val[k])).join(',') + '}';
    }

    function isPlainObject(v) {
      return Boolean(v && typeof v === 'object' && !Array.isArray(v));
    }

    function stripSlopBuzzwordsJs(prompt) {
      return String(prompt || '')
        .replace(/\\b(?:8k|4k|hyper-realistic|unreal engine|octane render|masterpiece|award-winning|ultra-detailed|photorealistic|trending on artstation)\\b/gi, '')
        .replace(/[ \\t]{2,}/g, ' ')
        .trim();
    }

    function verifyVisualPromptsConsistentWithEvidence(visualEnText, cleanSnips, mechId, targetProdCtx = '') {
      const visEn = String(visualEnText || '').trim();
      if (!visEn) return { ok: true, err: '' };
      const rawStripped = (cleanSnips || []).map((s) => stripSnippetLabelPrefix(s)).filter(Boolean);
      const snipRaw = rawStripped.join('\\n');
      if (!snipRaw) return { ok: false, err: '映像プロンプトに対応する evidence_snippets が空です' };
      const usableSents = [];
      for (const rawSt of snipRaw.split(/[。！？!?\\n\\r]+/)) {
        const stC = rawSt.trim();
        if (!stC) continue;
        const pol = classifySentencePolarity(stC, targetProdCtx);
        if (pol === 'pos' || pol === 'fact') usableSents.push(extractAffirmedClause(stC));
      }
      if (mechId !== 'plug_in_powerbank' && mechId !== 'cable_organizer') {
        if (/\\b(?:plug(?:s|ged|ging)?|insert(?:s|ed|ing)?|connect(?:s|ed|ing)?)\\b[^.\\n]{0,80}\\b(?:port|usb(?:[\\s\\-]*c)?|lightning|smartphone|phone|laptop|pc|computer|charger)\\b|\\b(?:charging\\s+port|bottom\\s+port|usb[\\s\\-]*c\\s+(?:port|plug|connector)|laptop\\s+usb)\\b/i.test(visEn)) {
          return { ok: false, err: '容器構造（' + mechId + '）と矛盾する電子機器ポート接続・挿し込み描写が映像指示に含まれています' };
        }
      }
      const hasDirectPlugVis = mechId === 'plug_in_powerbank' || /\\bbuilt[\\s\\-]*in\\s+(?:usb[\\s\\-]*c\\s+)?(?:connector|plug)\\b|plug(?:s|ged)\\s+(?:cleanly\\s+)?into\\s+(?:the\\s+)?(?:bottom\\s+port|charging\\s+port|smartphone|laptop|usb)/i.test(visEn);
      if (hasDirectPlugVis) {
        const pbV = hasBoundDirectPlugPowerbank(usableSents, snipRaw);
        if (!pbV.ok) return { ok: false, err: '映像指示が『端子直挿し給電』を描写していますが根拠原文でスマホへの直挿し出力が確認できません' };
        if (/\\b(?:laptop|notebook\\s+pc|macbook|desktop\\s+pc|pc|computer|earbuds?|earphones?|airpods|headphones?|tablets?|ipad|smartwatch|wall\\s+outlet|wall\\s+socket|wall\\s+charger|ac\\s+adapter|power\\s+strip)\\b/i.test(visEn) || /パソコン|ノートPC|デスクトップ|MacBook|マックブック|イヤホン|ヘッドホン|AirPods|タブレット|iPad|スマートウォッチ|(?:充電器|コンセント|ACアダプタ|アダプター?|電源タップ)に(?:挿|差|接続|つな|繋)/i.test(visEn)) {
          return { ok: false, err: '映像指示にスマホ以外の接続先（laptop/PC/イヤホン/充電器/コンセント等）が含まれており根拠と矛盾しています' };
        }
        if (/\\b(?:to\\s+charge\\s+the\\s+(?:power\\s*bank|battery|charger|unit|device\\s+itself)|recharge(?:s|d|ing)?\\s+the\\s+(?:power\\s*bank|battery|charger)|draws?\\s+power\\s+from|receiv(?:e|es|ing)\\s+power\\s+from|charg(?:e|es|ing)\\s+(?:the\\s+(?:power\\s*bank|battery)|from\\s+(?:a\\s+|the\\s+)?(?:laptop|pc|computer|phone|smartphone|wall)))\\b/i.test(visEn) || /(?:モバイルバッテリー|バッテリー|本体|本品|本製品)(?:を|へ|への)充電|(?:スマホ|パソコン|(?<![A-Za-z0-9_])PC(?![A-Za-z0-9_]))から.{0,14}(?:給電|充電)/i.test(visEn)) {
          return { ok: false, err: '映像指示の給電方向が『バッテリー本体への充電（逆方向給電）』になっておりスマホ給電根拠と矛盾しています' };
        }
        if (!pbV.isFolding && /\\b(?:unfold(?:s|ed|ing)?|fold(?:s|ed|ing|able)?|flip(?:s|ped|ping)?\\s+(?:open|out|down|up)|swivel(?:s|ed|ing)?\\s+(?:open|out)|swing(?:s|ing)?\\s+(?:open|out)|hinge(?:d|s)?)\\b/i.test(visEn)) {
          return { ok: false, err: '映像指示が『折りたたみ・展開式端子（folding/unfolded/flips open）』を描写していますが根拠原文に折りたたみ端子仕様が確認できません' };
        }
      }
      if (mechId === 'cable_organizer') {
        const normJp = snipRaw.replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/／/g, '/').replace(/．/g, '.');
        const jpCm = [...normJp.matchAll(/([1-9][0-9]{1,2})\\s*(?:cm|センチ)(?![A-Za-z])/gi)].map((m) => Number(m[1]) / 100);
        const jpM = [...normJp.matchAll(/([1-9](?:\\.[0-9])?)\\s*(?:メートル|m(?![A-Za-z]))/gi)].map((m) => Number(m[1]));
        const jpLens = [...new Set([...jpCm, ...jpM].map((v) => Math.round(v * 1000) / 1000))];
        for (const em of visEn.matchAll(/\\b([0-9]+(?:\\.[0-9]+)?)\\s*(cm|centimeters?|centimetres?|meters?|metres?|m)\\b/gi)) {
          const valNum = Number(em[1]);
          const uLow = em[2].toLowerCase();
          const enM = Math.round((uLow.startsWith('c') ? (valNum / 100) : valNum) * 1000) / 1000;
          if (!jpLens.length || jpLens.every((jl) => Math.abs(enM - jl) > 0.01)) {
            return { ok: false, err: '映像指示のケーブル長（' + em[0] + '）が根拠原文の長さ仕様と矛盾しています' };
          }
        }
        const hasBedSlack = hasBoundBedroomCableSlack(usableSents, snipRaw);
        if (/\\b(?:bedroom|bedsheet|nightstand)\\b/i.test(visEn) && !hasBedSlack) {
          return { ok: false, err: '映像指示が『寝室・枕元のベッドサイド配線』を描写していますが根拠原文で単一ケーブルの寝室余裕が確認できません' };
        }
        if (hasBedSlack && /\\b(?:pulls?\\s+taut|pulled\\s+taut|pulling\\s+taut|strains?\\s+tight|too\\s+short|barely\\s+reaches|before\\s+reaching|fails?\\s+to\\s+reach|cannot\\s+reach|does\\s+not\\s+reach|doesn't\\s+reach)\\b/i.test(visEn)) {
          return { ok: false, err: '寝室での余裕根拠に対し映像指示が『コードがピンと張る・届かない』と矛盾しています' };
        }
      }
      if (mechId === 'sheet_mask_pad' && /\\b(?:tweezers?|tongs?|forceps)\\b/i.test(visEn)) {
        if (!/ピンセット(?:で|を?使(?:っ|い|う)|付き|付属)/.test(snipRaw) || /ピンセット[はをがも]?\\s*(?:使わ|使いません|不要|なし|ない)/.test(snipRaw)) {
          return { ok: false, err: '映像指示が『ピンセット（tweezers）』を描写していますが根拠原文でピンセット仕様が確認できません' };
        }
      }
      if (mechId === 'tableware_mug_kitchen' && hasNonTargetMugApplianceSubject(usableSents, snipRaw)) {
        return { ok: false, err: 'マグカップの映像・台本に対し根拠原文に付属品・別パーツまたは未確認話題が混在しています' };
      }
      if (/夜しか使え|(?:朝|メイク前).{0,24}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|禁止|不可|よれ(?:ます|てしま|まし|た))/.test(snipRaw) && /夜(?:しか|は|に|用|の|だけ)|寝る前/.test(snipRaw) && /\\b(?:daylight|sunlit|morning\\s+window|morning\\s+light|morning\\s+sunlight)\\b/i.test(visEn)) {
        return { ok: false, err: '朝使用NG・夜限定案件に対し映像プロンプトに朝・日中の自然光（daylight/sunlit）が混入しています' };
      }
      return { ok: true, err: '' };
    }

    function deriveCanonicalVisualState(builtinId, prod, brand, formal, rawFormalBeforeEnrich, mechId, cleanSnips) {
      if (builtinId && BUILTIN_MAP[builtinId]) {
        const b = BUILTIN_MAP[builtinId];
        return {
          visOv: JSON.parse(JSON.stringify(b.visual_overrides || {})),
          kfOv: JSON.parse(JSON.stringify(b.keyframe_overrides || {})),
          shotOv: JSON.parse(JSON.stringify(b.shot_overrides || {})),
          lightOv: String(b.lighting_override || ''),
          targetActor: String(b.target_actor || 'neutral_hand'),
          isBundle: Boolean(b.is_bundle_set),
        };
      }
      const snipsRaw = (cleanSnips || []).map((s) => stripSnippetLabelPrefix(s)).filter(Boolean).join('\\n');
      const tax = classifyProductTaxonomy(((brand || '') + ' ' + rawFormalBeforeEnrich + ' ' + formal + ' ' + prod).trim(), snipsRaw);
      const tActor = mechId === 'pet_care_goods' ? 'pet_owner' : tax.targetActor;
      const isBundle = Boolean(tax.isBundle);
      const mechObj = RBRAIN.container_mechanics[mechId];
      const fullName = (brand && !prod.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + prod) : prod;
      const ev = analyzeEvidencePolarityAndEpisodes(snipsRaw, prod, fullName, mechId, mechObj.label, isBundle, ((brand || '') + ' ' + rawFormalBeforeEnrich + ' ' + formal + ' ' + prod).trim());
      const handMap = { male_hand: "an adult Japanese man's clean hand", pet_owner: "a pet owner's clean hand", neutral_hand: 'a clean natural Japanese hand' };
      const visOv = Object.assign({ hand_actor: handMap[tActor] || 'a clean natural Japanese hand' }, ev.visOv);
      return {
        visOv,
        kfOv: ev.kfOv || {},
        shotOv: ev.shotOv || {},
        lightOv: ev.lightOv || '',
        targetActor: tActor,
        isBundle,
      };
    }

    const SYMPTOM_HUMAN_LABEL = {
      label_warped: '商品の文字やロゴが崩れた',
      product_shape_drift: '途中で容器の形が変わった',
      cut_morphed: '場面の切り替わりがぐにゃっと変形した',
      hand_finger_artifact: '指や手の動きが不自然',
      liquid_physics_fake: '質感が作り物っぽい',
      voice_cut_off: 'セリフの最後が途切れた',
      voice_too_slow_or_flat: '話し方がゆっくりで平坦',
      unwanted_bgm_or_noise: '勝手に音楽や雑音が入った',
      stray_text_artifact: '画面に不要な文字が出た',
      low_hook_stop_rate: '2日たっても再生が伸びない',
      low_save_or_watch_rate: '途中で離脱されやすい',
      low_cart_ctr_or_gmv: '再生されるが購入につながらない',
    };

    const CREATOR_IDENTITY_CARDS_JS = {
      male_hand: ["a real Japanese man in his late 20s with short natural black hair in a loose side part, wearing a faded navy crew-neck sweatshirt with no accessories, with unretouched natural skin micro-grain, natural hair strands, authentic blinking, and candid unposed micro-expressions", 'his'],
      female_hand: ["a real Japanese woman in her mid-20s with shoulder-length straight black hair tucked behind one ear, wearing an oatmeal-beige ribbed knit cardigan over a plain white T-shirt with no jewelry, with unretouched natural skin micro-grain, wispy flyaway hair strands moving naturally, authentic blinking, and candid unposed micro-expressions", 'her'],
    };
    const DEFAULT_CREATOR_IDENTITY_CARD_JS = ["a real Japanese adult in their mid-20s with chin-length straight black hair, wearing an oatmeal-beige ribbed knit sweater with no accessories, with unretouched natural skin micro-grain, natural hair movement, authentic blinking, and candid unposed micro-expressions", 'their'];
    function resolveCreatorPersonaDescriptionJs(targetActor, handActor, persona) {
      if (persona === 'faceless_hand') {
        return 'first-person downward handheld mobile POV filmed one-handed at chest height by the person actually using it, featuring ' + handActor + " with unretouched natural skin micro-grain, subtle knuckle creases, short natural unpolished nails, no rings, and a plain oatmeal-beige knit sleeve cuff at the wrist (strictly neck-down POV, zero face in frame, no other person's hand)";
      }
      const card = Object.prototype.hasOwnProperty.call(CREATOR_IDENTITY_CARDS_JS, targetActor) ? CREATOR_IDENTITY_CARDS_JS[targetActor] : DEFAULT_CREATOR_IDENTITY_CARD_JS;
      return "candid arm's-length handheld mobile camera framing featuring " + card[0] + ', as the only person in frame, ' + card[1] + ' own hand (' + handActor + ') being the only hand that touches the product, subtle organic camera bobbing and natural weight shift';
    }
    function resolveVoiceProfileJs(targetActor, persona) {
      const tail = 'recorded on a close mobile mic in an untreated lived-in room, natural breath intake, unscripted everyday conversational pace with zero announcer polish';
      let who;
      if (targetActor === 'female_hand') who = "the same young Japanese woman's own soft, calm, mid-pitched voice in every shot";
      else if (targetActor === 'male_hand') who = "the same young Japanese man's own relaxed, mid-low voice in every shot";
      else if (persona === 'faceless_hand') who = 'one single young Japanese adult voice with an identical timbre in every shot';
      else who = "the on-camera person's own voice matching the apparent gender and age of the person in @Image2, with an identical timbre in every shot";
      return who + ', ' + tail;
    }
    function clipIdentityLockClauseJs(persona) {
      if (persona === 'faceless_hand') return " Identity lock: the same single hand from @Image2 (identical skin tone, nail shape, and sleeve cuff) appears in every shot, including after each hard cut; when both hands are visible they belong to this one person, and no face or other person's hand ever appears.";
      return " Identity lock: the same single person from @Image2 (identical face, hairstyle, outfit, and skin tone) appears in every shot, including after each hard cut; every hand in frame is this person's own hand, and no other person, face, or extra hand ever appears.";
    }
    function keyframeReferenceInputsJs(kfId) {
      return kfId === 'KF1_hook_anchor' ? ['@Image1 (商品実物写真)'] : ['@Image1 (商品実物写真)', '@Image2 (STEP 1のKF1_hook_anchor)'];
    }
    function keyframeContinuityClauseJs(kfId, persona) {
      if (kfId === 'KF1_hook_anchor') return '';
      if (persona === 'faceless_hand') return ' Continuity with @Image2 (the KF1 frame from Step 1): the same hand, skin tone, nail shape, sleeve cuff, room, and lighting; only the action and camera distance change.';
      return ' Continuity with @Image2 (the KF1 frame from Step 1): the exact same person with identical face, hairstyle, and outfit, in the same room and lighting; only the action and camera distance change.';
    }

    function buildCanonicalPackPromptsForValidation(caseRec, ep, angleId, mode, persona, offer, activeOfferText, activeRepairIds, cpsCap, learningRevision) {
      const product = caseRec.product;
      const brand = caseRec.brand || '';
      const mechId = caseRec.container_mechanics;
      const bp = RBRAIN.container_mechanics[mechId];
      const genre = caseRec.proof_profile || bp.proof_profile || 'skincare_serum';
      const profObj = DATA.proofProfiles[genre] || DATA.proofProfiles.skincare_serum;
      const angle = ANGLES[angleId] || ANGLES.skeptic_flip;

      const imgPatches = [];
      const vidPatches = [];
      const appliedNotesPy = [];
      const appliedLabelsWeb = [];
      let nShots = 3;
      for (const sid of activeRepairIds) {
        const op = OPS[sid];
        if (op.image2_patch) imgPatches.push(op.image2_patch);
        if (op.video2_patch) vidPatches.push(op.video2_patch);
        if (op.max_shots_per_clip_override) nShots = Math.min(nShots, Number(op.max_shots_per_clip_override));
        appliedNotesPy.push('[' + sid + '] ' + op.label + '対策を自動注入');
        appliedLabelsWeb.push(SYMPTOM_HUMAN_LABEL[sid] || op.label);
      }

      const maxChars6s = Math.min(40, Math.round(4.9 * cpsCap));
      const dialogues = ep.lines_3clip.map((ln) => compressToBudget(String(ln).replace(/\\{offer_text\\}/g, activeOfferText), maxChars6s));

      const visOv = caseRec.visual_overrides || {};
      const kfOv = caseRec.keyframe_overrides || {};
      const shotOv = caseRec.shot_overrides || {};
      const lightingStr = caseRec.lighting_override || angle.lighting;
      const isEveningMode = Boolean(caseRec.lighting_override) && /\\b(?:evening|night)\\b/i.test(lightingStr);
      const handActor = visOv.hand_actor || 'a clean natural Japanese hand';
      const pkgClause = visOv.package_visual ? (' Exact package appearance: ' + visOv.package_visual + '.') : '';
      const texClause = visOv.texture_visual ? (' Physical material texture: ' + visOv.texture_visual + '.') : '';
      const cableClause = visOv.cable_behavior ? (' ' + visOv.cable_behavior) : '';
      const personaClause = resolveCreatorPersonaDescriptionJs(caseRec.target_actor || 'neutral_hand', handActor, persona);
      const labelLock = 'Preserve all printed label typography, emblem geometry, and colors exactly as shown in @Image1 without inventing or altering any characters.';
      const imgExtra = imgPatches.length ? (' ' + imgPatches.join(' ')) : '';
      const vidExtra = vidPatches.length ? (' ' + vidPatches.join(' ')) : '';

      const shotGenreStr = kfOv.shot_genre || bp.shot_genre;
      const ctxRestStr = kfOv.context_rest || bp.context_rest;
      const storyboard = composeUgcStoryboardJs(
        ep, dialogues, mechId, persona, caseRec.target_actor || 'neutral_hand',
        [shotOv.clip1_shots_3 || bp.clip1_shots_3, shotOv.clip2_shots_3 || bp.clip2_shots_3, shotOv.clip3_shots_3 || bp.clip3_shots_3],
        nShots, mode, bp.forbidden_words || [], UBRAIN, cpsCap, ugcProductTermsJs(caseRec)
      );
      const sbKf1 = storyboard.kf1;
      const sbKf2 = storyboard.kf2;
      const kfSpecs = [
        { id: 'KF1_hook_anchor', subj: sbKf1 ? sbKf1[0] : (kfOv.kf1_subject || bp.kf1_subject), evid: sbKf1 ? sbKf1[1] : (kfOv.kf1_evidence || visOv.texture_visual || bp.kf1_evidence) },
        { id: 'KF2_proof_peak', subj: sbKf2 ? sbKf2[0] : (kfOv.kf2_subject || bp.kf2_subject), evid: sbKf2 ? sbKf2[1] : (kfOv.kf2_evidence || visOv.texture_visual || bp.kf2_evidence) },
        { id: 'KF3_hero_cta', subj: kfOv.kf3_subject || bp.kf3_subject, evid: kfOv.kf3_evidence || bp.kf3_evidence },
      ];
      const keyframes = kfSpecs.map((k) => {
        let pRaw = (
          shotGenreStr + ' featuring ' + k.subj + ', ' + personaClause + '.' + keyframeContinuityClauseJs(k.id, persona) + ' ' +
          labelLock + pkgClause + ' ' +
          'Physical details show ' + k.evid + '. ' +
          'Grounded in ' + ctxRestStr + '. ' +
          lightingStr + ', ungraded smartphone auto-exposure, fine raw mobile sensor grain, zero beauty-filter smoothing, no floating text overlays, no watermarks.' + imgExtra
        );
        if (isEveningMode) pRaw = sanitizeDaylightForEvening(pRaw);
        return { id: k.id, reference_inputs: keyframeReferenceInputsJs(k.id), prompt: stripSlopBuzzwordsJs(pRaw).replace(/\\s{2,}/g, ' ').trim() };
      });

      const voiceProf = resolveVoiceProfileJs(caseRec.target_actor || 'neutral_hand', persona);
      const deliveryTag = persona === 'faceless_hand'
        ? ('accompanied by a natural close-mic off-screen Japanese voice (' + voiceProf + ') saying')
        : ('with natural on-camera / close-mic Japanese vocal delivery and authentic lip-sync (' + voiceProf + ') saying');

      const composedClips = polishStoryboardShotsJs(storyboard.clips, visOv.texture_visual || '', mechId, isEveningMode);

      const pyCap = (s) => s ? (s.charAt(0).toUpperCase() + s.slice(1).toLowerCase()) : '';
      const webCap = (s) => s ? (s.charAt(0).toUpperCase() + s.slice(1)) : '';
      function renderClipVariant(timedShots, anchorKf, isWebCase) {
        const blocks = timedShots.map((st) => {
          const camH = webCap(st.camera);
          const pref = st.index === 1
            ? ('Shot 1 (' + st.t0.toFixed(1) + '–' + st.t1.toFixed(1) + 's): ' + camH + ',')
            : ('Shot ' + st.index + ' (' + st.t0.toFixed(1) + '–' + st.t1.toFixed(1) + 's): Hard cut to ' + st.camera + ',');
          const dPart = st.clause ? (', ' + deliveryTag + ': "' + st.clause + '"') : ' (continuous natural handheld micro-sway and tactile contact Foley hold, zero speech)';
          return pref + ' ' + st.action + dPart + '.';
        });
        const pH = isWebCase ? webCap(personaClause) : pyCap(personaClause);
        const head = 'Raw unedited vertical 9:16 handheld mobile video (24mm native wide-angle lens, deep natural room focus without artificial portrait blur, organic wrist micro-sway and subtle breathing drift) referencing @Image1 (the exact physical product package, keeping its geometry, lid/cap, color, and printed typography untouched across every cut) and @Image2 (the generated 2K keyframe ' + anchorKf + ' from Step 1 as the identity, room, lighting, and framing anchor). ' + pH + '.' + clipIdentityLockClauseJs(persona) + pkgClause + texClause + cableClause + ' ' + lightingStr + '.';
        const tail = 'Audio: ' + timedShots.map((s) => s.foley).join(', ') + ', raw close-mic untreated room acoustics, natural Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.' + vidExtra;
        const full = head + '\\n\\n' + blocks.join('\\n') + '\\n\\n' + tail;
        return isWebCase ? full : stripSlopBuzzwordsJs(full);
      }

      const timedList = [];
      const spokenList = [];
      const clipsPy = [];
      const clipsWeb = [];

      if (mode === 'fast_1clip') {
        const fRaw = composedClips[0];
        const fastClauses = storyboard.fast_clause_plan.map((ip) => (ip >= 0 ? dialogues[ip] : ''));
        const fastSilentIdx = fastClauses.indexOf('') >= 0 ? fastClauses.indexOf('') : 3;
        const chC = fastClauses.map((d) => countJpChars(d));
        const capF = cpsCap;
        const safeC = Math.max(5.6, capF - 0.5);
        const reqs = chC.map((c) => c > 0 ? Math.max(1.8, pyRound(Math.ceil((c / safeC) * 10) / 10, 1)) : 1.2);
        const sumReq = reqs.reduce((a, b) => a + b, 0);
        let durs;
        if (sumReq <= 16.0) {
          const remF = pyRound(16.0 - sumReq, 2);
          const wF = chC.map((c) => c === 0 ? 1.0 : (c + 4.0));
          const wsF = wF.reduce((a, b) => a + b, 0) || 1;
          durs = reqs.map((r, i) => pyRound(r + remF * (wF[i] / wsF), 1));
        } else {
          const hardF = chC.map((c) => c > 0 ? Math.max(1.6, pyRound(Math.ceil((c / capF) * 10) / 10, 1)) : 1.0);
          const remF = Math.max(0, pyRound(16.0 - hardF.reduce((a, b) => a + b, 0), 2));
          const wF = chC.map((c) => c === 0 ? 0.2 : c);
          const wsF = wF.reduce((a, b) => a + b, 0) || 1;
          durs = hardF.map((h, i) => pyRound(h + remF * (wF[i] / wsF), 1));
        }
        const diffT = Math.round((16.0 - durs.reduce((a, b) => a + b, 0)) * 10);
        for (let t = 0; t < Math.abs(diffT); t++) {
          if (diffT > 0) {
            let bi = 3; let bs = -1;
            for (let k = 0; k < 4; k++) { const sc = chC[k] > 0 ? (chC[k] / durs[k]) : 0.01; if (sc > bs) { bs = sc; bi = k; } }
            durs[bi] = pyRound(durs[bi] + 0.1, 1);
          } else {
            let pk = -1; let low = 1e9;
            for (let k = 0; k < 4; k++) {
              const okS = chC[k] === 0 && durs[k] - 0.1 >= 1.0 - 1e-6;
              const okP = chC[k] > 0 && ((chC[k] / (durs[k] - 0.1)) <= capF);
              if (okS || okP) { const cv = chC[k] > 0 ? (chC[k] / durs[k]) : -1; if (cv < low) { low = cv; pk = k; } }
            }
            if (pk < 0) pk = fastSilentIdx;
            durs[pk] = Math.max(1.0, pyRound(durs[pk] - 0.1, 1));
          }
        }
        let cur = 0;
        const timedF = fRaw.map(([cam, act, foley], i) => {
          const t0 = pyRound(cur, 1);
          const t1 = i === 3 ? 16.0 : pyRound(cur + durs[i], 1);
          const ad = Math.max(1.0, pyRound(t1 - t0, 1));
          const cl = fastClauses[i];
          const ch = countJpChars(cl);
          cur = t1;
          return { index: i + 1, t0, t1, duration: ad, camera: cam, action: act, foley, clause: cl, chars: ch, cps: ch > 0 ? pyRound(ch / ad, 2) : 0 };
        });
        const refs = ['@Image1 (商品実物写真)', '@Image2 (STEP 1のKF1_hook_anchor)'];
        timedList.push(timedF);
        spokenList.push(dialogues.join(' '));
        clipsPy.push({ id: 'CLIP_ALL_16S', title: '16秒一発マルチショット（4カット比例尺配分・reference_images一貫性ロック）', duration: 16, refs, timedShots: timedF, prompt: renderClipVariant(timedF, 'KF1_hook_anchor', false) });
        clipsWeb.push({ id: 'CLIP_ALL_16S', title: '16秒一発マルチショット（4カット比例配分 · reference_images一貫性ロック）', duration: 16, refs, timedShots: timedF, prompt: renderClipVariant(timedF, 'KF1_hook_anchor', true) });
      } else {
        const specs = [
          ['CLIP1_HOOK_6S', 'Scene 1（0〜6秒）：冒頭2秒アンカー＆導入（' + nShots + 'カット比例配分）', 'KF1_hook_anchor', composedClips[0], dialogues[0]],
          ['CLIP2_PROOF_6S', 'Scene 2（6〜12秒）：物理変化マクロ＆体験実証（' + nShots + 'カット比例配分）', 'KF2_proof_peak', composedClips[1], dialogues[1]],
          ['CLIP3_CTA_6S', 'Scene 3（12〜18秒）：商品提示＆左下カート誘導（' + nShots + 'カット比例配分）', 'KF3_hero_cta', composedClips[2], dialogues[2]],
        ];
        for (const [ci, [cid, title, kfId, rShots, dlg]] of specs.entries()) {
          const ts = allocateTimedShots(rShots, dlg, nShots, 6.0, cpsCap, ci === storyboard.silent_peak_clip);
          const refs = ['@Image1 (商品実物写真)', '@Image2 (STEP 1の' + kfId + ')'];
          timedList.push(ts);
          spokenList.push(dlg);
          clipsPy.push({ id: cid, title, duration: 6, refs, timedShots: ts, prompt: renderClipVariant(ts, kfId, false) });
          clipsWeb.push({ id: cid, title, duration: 6, refs, timedShots: ts, prompt: renderClipVariant(ts, kfId, true) });
        }
      }

      const dbMatches = matchDb(product, genre, offer);
      let refStructureForMuse;
      if (dbMatches.some((m) => m.sameProd)) {
        refStructureForMuse = '同一商材の上位構成（0.0-2.0s 実物提示 → 核心テクスチャ実演 → 正面ラベル＆左下余白ホールド）';
      } else if (dbMatches.length) {
        refStructureForMuse = '252本DB構造移植（撮影進行骨格のみ転用: ' + dbMatches[0].matchedRoles.slice(0, 4).join(' → ') + '）';
      } else {
        refStructureForMuse = '汎用勝ち骨格 ' + angle.pattern + ' × ' + profObj.label;
      }

      const cleanProdTag = product.replace(/[^A-Za-z0-9_０-９ぁ-んァ-ヶー一-龠々]+/g, '');
      const cleanBrandTag = brand.replace(/[^A-Za-z0-9_０-９ぁ-んァ-ヶー一-龠々]+/g, '');
      const captionLine = '#PR #' + cleanProdTag + (cleanBrandTag ? ' #' + cleanBrandTag : '');
      const learnedBannerPy = appliedNotesPy.length
        ? appliedNotesPy.map((nt) => '  - ' + nt).join('\\n')
        : '  - 初期実測コーパス R01〜R08（8原則）＋案件DB容器・極性ロックを標準適用';
      const learnedBannerWeb = appliedLabelsWeb.length
        ? appliedLabelsWeb.map((lb) => '  - ' + lb).join('\\n')
        : '  - 実物写真の形と文字を保ち、セリフの長さに合わせて秒数を配分（BGM・字幕なし）';
      const cautionStr = ((caseRec.ng_boundaries || {}).caution_note) || '';
      const dispProdWeb = caseRec.formal_name || product;

      const masterPy =
        'あなたはTikTok Shop特化の『案件DB連動・自己進化型 Muse 2 クリエイティブディレクター（Learn Rev #' + learningRevision + '）』です。\\n' +
        'ユーザーが添付した商品実物写真1枚を厳密に大文字タグ ' + BT + '@Image1' + BT + ' としてロックし、' +
        '案件DB設計（案件ID: ' + BT + caseRec.case_id + BT + ' / 容器構造: ' + BT + bp.label + BT + ' / エピソード: 『' + ep.title + '』 / 撮影進行骨格: ' + refStructureForMuse + '）に従って、' +
        '① STEP 1で Muse Image 2（9:16・2K）キーフレーム3枚を生成（KF1は ' + BT + '@Image1' + BT + ' のみ参照、KF2・KF3は ' + BT + '@Image1' + BT + ' と生成済みKF1（' + BT + '@Image2' + BT + '）を参照して同じ人物・手元・部屋を保つ） → ② STEP 2で ' + BT + '@Image1' + BT + '（実物写真）と ' + BT + '@Image2' + BT + '（STEP 1で生成した対応キーフレーム）の2枚を ' + BT + 'reference_images' + BT + ' に渡して Muse Video 2（9:16・720p・音声同期）を生成（カットが切り替わっても ' + BT + '@Image2' + BT + ' と同じ人物・同じ手元のまま） → ③ STEP 3の検品基準で出力映像・音声を確認し、崩れがあれば最大2回リテイクしてから提出してください。\\n\\n' +
        '【案件DBリサーチ要約（自動適用済み・未確認仕様や他ジャンル要素の混入厳禁）】\\n' +
        '  - 比較需要: ' + ep.demand_vs + '\\n' +
        '  - 切り取る1場面: ' + ep.scene_summary + '\\n' +
        '  - 案件NG・注意事項: ' + cautionStr + '\\n\\n' +
        '【適用中の学習メモリー（発話密度上限 ' + cpsCap + '字/秒）】\\n' + learnedBannerPy + '\\n\\n' +
        '---\\n### STEP 1: Muse Image 2 キーフレーム生成（9:16 / 2K / KF1は ' + BT + '@Image1' + BT + ' のみ、KF2・KF3は ' + BT + '@Image1' + BT + ' + 生成済みKF1を ' + BT + '@Image2' + BT + ' として参照）\\n\\n' +
        keyframes.map((k) => '#### ' + k.id + '\\n' + FENCE + 'text\\n' + k.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 2: Muse Video 2 マルチショット動画生成（9:16 / 720p / ' + BT + 'reference_images' + BT + ': ' + BT + '@Image1' + BT + ' + ' + BT + '@Image2' + BT + '）\\n' +
        '※各クリップの ' + BT + '@Image2' + BT + ' には、上の STEP 1 で生成した対応キーフレーム画像を割り当ててください。\\n\\n' +
        clipsPy.map((c) => '#### ' + c.title + '（duration: ' + c.duration + 's / refs: ' + c.refs.join(', ') + '）\\n' + FENCE + 'text\\n' + c.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 3: 提出前のマルチモーダル検品＆リテイク基準\\n' +
        '1. 容器形状・印字が ' + BT + '@Image1' + BT + '（' + bp.label + '）から変形・文字化けした → 容器回転を止めレンズ正対（10度以内）＋直線push-inへ修正して再生成\\n' +
        '2. Hard cut が溶けた（モーフ） → 前後ショットのカメラ距離と角度の差を ' + BT + '胸の高さの手持ち引き → 手のひら距離の手持ちアップ' + BT + ' に広げて再生成\\n' +
        '3. 指・手元が不自然 → 1ショット1動作（指1本の直線動作）に単純化して再生成\\n' +
        '4. セリフ語尾切れ / BGM混入 → 末尾無言ホールド尺を0.6秒広げ ' + BT + 'no background music, zero musical score' + BT + ' を強めて再生成\\n' +
        '5. 検品結果（リテイク回数と確認項目）を1行添え、以下のTikTok投稿用テキストを一緒に出力する：\\n' +
        dialogues.map((d, idx) => '   - Clip ' + (idx + 1) + ': 「' + d + '」').join('\\n') +
        '\\n   - キャプション先頭: ' + BT + '#PR #' + cleanProdTag + BT;

      const masterWeb =
        'あなたは TikTok Shop の商品紹介動画をつくる制作アシスタントです。\\n' +
        '添付した商品の実物写真1枚を大文字タグ ' + BT + '@Image1' + BT + ' として固定し、商品の形やラベル文字を変えずに、次の順番で画像と動画を作成してください（商品: ' + dispProdWeb + ' / 容器・種類: ' + bp.label + ' / 切り口: 『' + ep.title + '』）。\\n' +
        '① STEP 1 で Muse Image 2（9:16・2K）の基準画像を3枚作る（画像1は ' + BT + '@Image1' + BT + ' だけを参照、画像2・3は ' + BT + '@Image1' + BT + ' と出来上がった画像1を ' + BT + '@Image2' + BT + ' として参照し、同じ人物・手元・部屋のまま作る） → ② STEP 2 で ' + BT + '@Image1' + BT + '（実物写真）と ' + BT + '@Image2' + BT + '（STEP 1で作った対応画像）を reference_images に渡して Muse Video 2（9:16・720p・音声つき）の動画を作る（カットが切り替わっても ' + BT + '@Image2' + BT + ' と同じ人物・同じ手元のまま） → ③ STEP 3 のチェック項目で映像と音声を確認し、崩れがあれば最大2回まで作り直してから出してください。\\n\\n' +
        '【動画の内容と注意点（書かれていない効果や別商品の要素は入れないこと）】\\n' +
        '  - 買う前の迷い: ' + ep.demand_vs + '\\n' +
        '  - 見せる場面: ' + ep.scene_summary + '\\n' +
        '  - 気をつけること: ' + cautionStr + '\\n\\n' +
        '【反映中の調整ルール（話す速さの目安: 1秒あたり' + cpsCap + '文字以内）】\\n' + learnedBannerWeb + '\\n\\n' +
        '---\\n### STEP 1: Muse Image 2 で基準画像を3枚作る（9:16 / 2K / 画像1は実物写真 @Image1 だけを添付、画像2・3は実物写真と出来上がった画像1を @Image2 として添付）\\n\\n' +
        keyframes.map((k) => '#### ' + k.id + '\\n' + FENCE + 'text\\n' + k.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 2: Muse Video 2 で動画を作る（9:16 / 720p / reference_images: @Image1 + @Image2）\\n' +
        '※各動画の ' + BT + '@Image2' + BT + ' には、上の STEP 1 で作った対応する基準画像を割り当ててください。\\n\\n' +
        clipsWeb.map((c) => '#### ' + c.title + '（duration: ' + c.duration + 's / refs: ' + c.refs.join(', ') + '）\\n' + FENCE + 'text\\n' + c.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 3: 提出前の仕上がりチェックと作り直しルール\\n' +
        '1. 容器の形や文字が ' + BT + '@Image1' + BT + '（' + bp.label + '）から崩れたとき → 容器を回す動きをやめ、正面に向けたままゆっくり寄るカメラにして作り直す\\n' +
        '2. カット切り替えがぐにゃっと変形してつながったとき → 前後のカットで引きとアップの差を大きく広げて作り直す\\n' +
        '3. 指や手の動きが不自然なとき → 1カットにつきシンプルな1つの動きだけに減らして作り直す\\n' +
        '4. セリフの最後が途切れた／勝手なBGMが入ったとき → 最後に0.6秒ほど無言の間を足し、BGMなしの指定を強めて作り直す\\n' +
        '5. 確認した結果（作り直したかどうか）を1行添えて、次のTikTok投稿用テキストを一緒に出す：\\n' +
        dialogues.map((d, idx) => '   - 動画' + (idx + 1) + ': 「' + d + '」').join('\\n') +
        '\\n   - 投稿文の先頭タグ: ' + BT + captionLine + BT;

      const fullNameC = (brand && !product.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + product) : product;
      const telopsC = buildTelopsForLinesJs(dialogues, fullNameC);
      const totalCharsC = dialogues.reduce((acc, d) => acc + countJpChars(d), 0);
      let maxShotCpsC = 0;
      for (const tsArr of timedList) {
        for (const st of tsArr) {
          if (st.cps > maxShotCpsC) maxShotCpsC = st.cps;
        }
      }
      const structureAuditC = auditUgcStructureJs(dialogues, timedList, storyboard, cpsCap, Boolean(shotOv.clip2_shots_3), UBRAIN, [brand, String(caseRec.formal_name || ''), product, String(caseRec.category_label || '')].join(' '));
      return {
        storyboard,
        structure_audit: structureAuditC,
        keyframes,
        clipsPy,
        clipsWeb,
        timedList,
        spokenList,
        dialogues,
        captionLine,
        telops: telopsC,
        nShotsClip: nShots,
        totalChars: totalCharsC,
        maxShotCps: maxShotCpsC,
        imgPatches,
        vidPatches,
        isEveningMode,
        forbiddenWords: bp.forbidden_words || [],
        masterPy,
        masterWeb,
      };
    }

    function validateImportedCase(rawObj) {
      if (!isPlainObject(rawObj)) return { ok: false, err: 'JSONオブジェクト形式ではありません', rec: null };
      const obj = JSON.parse(JSON.stringify(rawObj));

      const hasInVisOv = Object.prototype.hasOwnProperty.call(rawObj, 'visual_overrides') && rawObj.visual_overrides !== null && rawObj.visual_overrides !== undefined;
      const hasInKfOv = Object.prototype.hasOwnProperty.call(rawObj, 'keyframe_overrides') && rawObj.keyframe_overrides !== null && rawObj.keyframe_overrides !== undefined;
      const hasInShotOv = Object.prototype.hasOwnProperty.call(rawObj, 'shot_overrides') && rawObj.shot_overrides !== null && rawObj.shot_overrides !== undefined;
      const hasInLightOv = Object.prototype.hasOwnProperty.call(rawObj, 'lighting_override') && rawObj.lighting_override !== null && rawObj.lighting_override !== undefined;
      const rawInVisOv = hasInVisOv ? JSON.parse(JSON.stringify(rawObj.visual_overrides)) : null;
      const rawInKfOv = hasInKfOv ? JSON.parse(JSON.stringify(rawObj.keyframe_overrides)) : null;
      const rawInShotOv = hasInShotOv ? JSON.parse(JSON.stringify(rawObj.shot_overrides)) : null;
      const rawInLightOv = hasInLightOv ? rawObj.lighting_override : null;

      const schemaTag = String(rawObj.schema || '');
      const packKeysPresent = ['muse_image_2_keyframes', 'muse_video_2_clips', 'muse_image_2_requests', 'muse_video_2_requests', 'muse_chat_one_paste_prompt', 'tiktok_post_copy', 'selected_episode', 'deliverable_audit_18pt', 'pack_sha256'].some((k) => Object.prototype.hasOwnProperty.call(rawObj, k));
      const isPackPayload = schemaTag.startsWith('muse2.prompt_pack.') || schemaTag.startsWith('muse2.api_bundle.') || packKeysPresent;
      const hasOwn = (k) => Object.prototype.hasOwnProperty.call(rawObj, k);
      const rawPackSnap = {
        schema: schemaTag,
        hasRev: hasOwn('learning_revision'),
        learning_revision: rawObj.learning_revision,
        hasMode: hasOwn('mode'),
        mode: rawObj.mode,
        hasPersona: hasOwn('persona'),
        persona: rawObj.persona,
        hasOffer: hasOwn('offer'),
        offer: rawObj.offer,
        hasVoTxt: hasOwn('verified_offer_text'),
        verified_offer_text: rawObj.verified_offer_text,
        hasSelEp: hasOwn('selected_episode'),
        selected_episode: hasOwn('selected_episode') ? JSON.parse(JSON.stringify(rawObj.selected_episode)) : null,
        hasAngleObj: hasOwn('angle'),
        angle: hasOwn('angle') ? JSON.parse(JSON.stringify(rawObj.angle)) : null,
        hasEpAngle: hasOwn('episode_angle'),
        episode_angle: rawObj.episode_angle,
        hasCopy: hasOwn('tiktok_post_copy'),
        tiktok_post_copy: hasOwn('tiktok_post_copy') ? JSON.parse(JSON.stringify(rawObj.tiktok_post_copy)) : null,
        hasLearned: hasOwn('learned_state_applied'),
        learned_state_applied: hasOwn('learned_state_applied') ? JSON.parse(JSON.stringify(rawObj.learned_state_applied)) : null,
        hasTotDur: hasOwn('total_duration_sec'),
        total_duration_sec: rawObj.total_duration_sec,
        hasTotShots: hasOwn('total_visual_shots'),
        total_visual_shots: rawObj.total_visual_shots,
        hasTotChars: hasOwn('total_spoken_chars'),
        total_spoken_chars: rawObj.total_spoken_chars,
        hasTargetCps: hasOwn('target_chars_per_sec'),
        target_chars_per_sec: rawObj.target_chars_per_sec,
        hasAudit18: hasOwn('deliverable_audit_18pt'),
        deliverable_audit_18pt: hasOwn('deliverable_audit_18pt') ? JSON.parse(JSON.stringify(rawObj.deliverable_audit_18pt)) : null,
        hasPAud: hasOwn('prompt_quality_audit'),
        prompt_quality_audit: hasOwn('prompt_quality_audit') ? JSON.parse(JSON.stringify(rawObj.prompt_quality_audit)) : null,
        hasSAud: hasOwn('script_quality_audit'),
        script_quality_audit: hasOwn('script_quality_audit') ? JSON.parse(JSON.stringify(rawObj.script_quality_audit)) : null,
        hasPackSha: hasOwn('pack_sha256'),
        pack_sha256: rawObj.pack_sha256,
        hasMaxCps: hasOwn('max_shot_chars_per_sec'),
        max_shot_chars_per_sec: rawObj.max_shot_chars_per_sec,
        muse_image_2_keyframes: hasOwn('muse_image_2_keyframes') ? JSON.parse(JSON.stringify(rawObj.muse_image_2_keyframes)) : null,
        muse_video_2_clips: hasOwn('muse_video_2_clips') ? JSON.parse(JSON.stringify(rawObj.muse_video_2_clips)) : null,
        muse_image_2_requests: hasOwn('muse_image_2_requests') ? JSON.parse(JSON.stringify(rawObj.muse_image_2_requests)) : null,
        muse_video_2_requests: hasOwn('muse_video_2_requests') ? JSON.parse(JSON.stringify(rawObj.muse_video_2_requests)) : null,
        muse_chat_one_paste_prompt: hasOwn('muse_chat_one_paste_prompt') ? rawObj.muse_chat_one_paste_prompt : null,
      };

      const importedVisualChunks = [];
      for (const ovK of ['visual_overrides', 'keyframe_overrides', 'shot_overrides', 'lighting_override']) {
        if (obj[ovK] !== undefined && obj[ovK] !== null) importedVisualChunks.push(...collectNestedStrings(obj[ovK]));
      }
      for (const vk of ['muse_image_2_keyframes', 'muse_video_2_clips', 'muse_image_2_requests', 'muse_video_2_requests']) {
        if (Array.isArray(obj[vk])) {
          for (const item of obj[vk]) {
            if (item && typeof item === 'object') {
              if (typeof item.prompt === 'string') importedVisualChunks.push(item.prompt);
              if (Array.isArray(item.timed_shots)) importedVisualChunks.push(...collectNestedStrings(item.timed_shots));
            }
          }
        }
      }
      if (typeof obj.muse_chat_one_paste_prompt === 'string') importedVisualChunks.push(obj.muse_chat_one_paste_prompt);
      const importedVisualBlob = importedVisualChunks.join('\\n');

      if (isPackPayload && (!obj.episodes || typeof obj.episodes !== 'object')) {
        const selEp = isPlainObject(obj.selected_episode) ? obj.selected_episode : null;
        const spokenLns = (obj.tiktok_post_copy && Array.isArray(obj.tiktok_post_copy.spoken_lines)) ? obj.tiktok_post_copy.spoken_lines : null;
        if (selEp && spokenLns && spokenLns.length === 3) {
          const aidP = String(selEp.angle_id || 'skeptic_flip');
          obj.episodes = { [aidP]: Object.assign({}, selEp, { angle_id: aidP, lines_3clip: spokenLns }) };
        }
        if (!obj.legal_class) {
          const mechP = String(obj.container_mechanics || '');
          const mechToLegal = {
            pet_care_goods: 'pet_goods', apparel_wear: 'apparel_bag', pouch_bag: 'apparel_bag',
            beauty_hair_appliance: 'gadget', plug_in_powerbank: 'gadget', cable_organizer: 'gadget',
            tablet_capsule_supplement: 'drink_supplement', drink_powder_cup: 'drink_supplement',
            chilled_sweets_bakery: 'food', skillet_steam_food: 'food',
            fabric_trimmer: 'household', wipe_cloth_cleaner: 'household', tableware_mug_kitchen: 'household',
          };
          if (RBRAIN.container_mechanics[mechP]) obj.legal_class = mechToLegal[mechP] || 'cosmetic';
        }
      }
      for (const dk of ['schema', 'pack_sha256', 'learning_revision', 'muse_image_2_keyframes', 'muse_video_2_clips', 'muse_image_2_requests', 'muse_video_2_requests', 'muse_chat_one_paste_prompt', 'deliverable_audit_18pt', 'prompt_quality_audit', 'script_quality_audit', 'matched_winning_db_analytics_only', 'selected_episode', 'episode_angle', 'max_shot_chars_per_sec', 'tiktok_post_copy', 'learned_state_applied', 'angle', 'angle_selection_reason', 'mode', 'persona', 'offer', 'verified_offer_text', 'total_duration_sec', 'total_visual_shots', 'total_spoken_chars', 'target_chars_per_sec', 'container_mechanics_label', 'proof_profile_label', 'muse_deep_research_prompt', 'ugc_storyboard', 'ugc_structure_audit']) {
        delete obj[dk];
      }
      const reject = (err) => {
        obj.readiness = 'needs_evidence';
        obj.episodes = {};
        delete obj.visual_overrides;
        delete obj.keyframe_overrides;
        delete obj.shot_overrides;
        delete obj.lighting_override;
        if (isPlainObject(obj.confirmed_facts)) {
          obj.confirmed_facts.price_display = '未確認（本文使用禁止）';
          obj.confirmed_facts.capacity_display = '未確認';
          obj.confirmed_facts.verified_offer_text = '';
        }
        if (typeof obj.product === 'string' && obj.product.trim()) {
          obj.formal_name = scrubUrlsFromRawText(obj.product).trim();
        }
        if (!RBRAIN.container_mechanics[String(obj.container_mechanics || '')]) obj.container_mechanics = 'unknown';
        return { ok: false, err, rec: obj };
      };
      const allowedCaseKeys = new Set([
        'case_id', 'sku_key', 'readiness', 'product', 'formal_name', 'printed_label_keep',
        'brand', 'category_label', 'legal_class', 'proof_profile', 'container_mechanics',
        'rinse_mode', 'target_actor', 'is_bundle_set', 'recommended_angle',
        'visual_overrides', 'keyframe_overrides', 'shot_overrides', 'lighting_override',
        'research_provenance', 'confirmed_facts', 'ng_boundaries', 'buying_objections', 'episodes',
      ]);
      if (Object.keys(obj).some((k) => !allowedCaseKeys.has(k))) {
        return reject('案件レコードに未定義のトップレベルフィールドが含まれています');
      }
      if ((hasInVisOv && !isPlainObject(rawInVisOv)) || (hasInKfOv && !isPlainObject(rawInKfOv)) || (hasInShotOv && !isPlainObject(rawInShotOv)) || (hasInLightOv && typeof rawInLightOv !== 'string')) {
        return reject('visual_overrides / keyframe_overrides / shot_overrides / lighting_override の型が不正です');
      }
      if (Object.prototype.hasOwnProperty.call(obj, 'research_provenance') && obj.research_provenance !== null && obj.research_provenance !== undefined && !isPlainObject(obj.research_provenance)) {
        return reject('research_provenance の型が不正です');
      }
      if (Object.prototype.hasOwnProperty.call(obj, 'confirmed_facts') && obj.confirmed_facts !== null && obj.confirmed_facts !== undefined && !isPlainObject(obj.confirmed_facts)) {
        return reject('confirmed_facts の型が不正です');
      }
      if (Object.prototype.hasOwnProperty.call(obj, 'ng_boundaries') && obj.ng_boundaries !== null && obj.ng_boundaries !== undefined && !isPlainObject(obj.ng_boundaries)) {
        return reject('ng_boundaries の型が不正です');
      }
      if (Object.prototype.hasOwnProperty.call(obj, 'buying_objections') && obj.buying_objections !== null && obj.buying_objections !== undefined) {
        if (!Array.isArray(obj.buying_objections) || obj.buying_objections.length > 12 || obj.buying_objections.some((x) => typeof x !== 'string' || !x.trim() || x.includes('<') || x.includes('>'))) {
          return reject('buying_objections の形式が不正または未置換文字列を含んでいます');
        }
      }
      const prodRawIn = String(obj.product || '');
      const formalRawIn = String(obj.formal_name || prodRawIn);
      const brandRawIn = String(obj.brand || '');
      if ([prodRawIn, formalRawIn, brandRawIn].some((xHdr) => /[\\r\\n\\u2028\\u2029\\v\\f]/.test(xHdr))) {
        return reject('product / formal_name / brand に改行を含めることはできません');
      }
      const prod = scrubUrlsFromRawText(prodRawIn).trim();
      if (!prod || prod.includes('<') || prod.includes('>')) { obj.product = ''; return reject('product が未入力またはテンプレート未置換です'); }
      obj.product = prod;
      let formal = scrubUrlsFromRawText(String(obj.formal_name || prod)).trim();
      if (!formal || formal.includes('<') || formal.includes('>')) formal = prod;
      let brand = scrubUrlsFromRawText(String(obj.brand || '')).trim();
      if (brand.includes('<') || brand.includes('>')) brand = '';
      obj.brand = brand;

      const prov = isPlainObject(obj.research_provenance) ? obj.research_provenance : {};
      const allowedProvKeys = new Set(['status', 'status_label', 'researched_at', 'sources', 'evidence_snippets']);
      if (Object.keys(prov).some((pk) => !allowedProvKeys.has(pk))) {
        return reject('research_provenance に未定義のフィールドが含まれています');
      }
      if ((prov.sources !== undefined && prov.sources !== null && (!Array.isArray(prov.sources) || prov.sources.some((x) => typeof x !== 'string'))) ||
          (prov.evidence_snippets !== undefined && prov.evidence_snippets !== null && (!Array.isArray(prov.evidence_snippets) || prov.evidence_snippets.some((x) => typeof x !== 'string')))) {
        return reject('research_provenance.sources / evidence_snippets の形式が不正です');
      }
      for (const pkStr of ['status', 'status_label', 'researched_at']) {
        if (prov[pkStr] !== undefined && prov[pkStr] !== null && typeof prov[pkStr] !== 'string') {
          return reject('research_provenance.' + pkStr + ' の型が不正です');
        }
      }
      const cleanSources = (prov.sources || []).map((s) => String(s || '').trim()).filter((s) => {
        if (!s || s.includes('<') || s.includes('>') || s === '商品名のみ' || s === '未特定') return false;
        if (/^https?:\\/\\//i.test(s) && !isSafePublicUrl(s).ok) return false;
        return true;
      });
      const cleanSnips = (prov.evidence_snippets || []).map((s) => scrubUrlsFromRawText(String(s || '')).trim()).filter((s) => s && !s.includes('<') && !s.includes('>') && !s.includes('特定できませんでした') && !s.includes('停止しています') && !s.includes('保留しています'));
      prov.sources = cleanSources;
      prov.evidence_snippets = cleanSnips;
      obj.research_provenance = prov;

      const factsIn = isPlainObject(obj.confirmed_facts) ? obj.confirmed_facts : {};
      const allowedFactKeys = new Set(['price_display', 'capacity_display', 'technical_spec', 'appearance_note', 'verified_offer_text', 'backing_specs']);
      if (Object.keys(factsIn).some((fk) => !allowedFactKeys.has(fk))) {
        return reject('confirmed_facts に未定義のフィールドが含まれています');
      }
      for (const fk of allowedFactKeys) {
        if (factsIn[fk] !== undefined && factsIn[fk] !== null) {
          if (typeof factsIn[fk] !== 'string') return reject('confirmed_facts.' + fk + ' の型が不正です');
          if ((fk === 'price_display' || fk === 'capacity_display') && /[\\r\\n\\u2028\\u2029\\v\\f]/.test(factsIn[fk])) {
            return reject('confirmed_facts.' + fk + ' に改行を含めることはできません');
          }
          factsIn[fk] = scrubUrlsFromRawText(factsIn[fk]).trim();
          if (factsIn[fk].includes('<') || factsIn[fk].includes('>')) {
            if (fk === 'capacity_display') factsIn[fk] = '未確認';
            else if (fk === 'price_display') factsIn[fk] = '未確認（本文使用禁止）';
            else return reject('confirmed_facts.' + fk + ' に未置換のテンプレート文字列が含まれています');
          }
        }
      }
      if (isPlainObject(obj.ng_boundaries)) {
        if (Object.keys(obj.ng_boundaries).some((nk) => nk !== 'banned_terms' && nk !== 'caution_note')) {
          return reject('ng_boundaries に未定義のフィールドが含まれています');
        }
        if (obj.ng_boundaries.caution_note !== undefined && obj.ng_boundaries.caution_note !== null) {
          if (typeof obj.ng_boundaries.caution_note !== 'string') return reject('ng_boundaries.caution_note の型が不正です');
          obj.ng_boundaries.caution_note = scrubUrlsFromRawText(obj.ng_boundaries.caution_note).trim();
        }
        if (obj.ng_boundaries.banned_terms !== undefined && obj.ng_boundaries.banned_terms !== null) {
          if (!Array.isArray(obj.ng_boundaries.banned_terms) || obj.ng_boundaries.banned_terms.some((x) => typeof x !== 'string')) {
            return reject('ng_boundaries.banned_terms の形式が不正です');
          }
        }
      }
      const rawFormalBeforeEnrich = formal;
      const baseTitleCtx = ((brand || '') + ' ' + prod).trim();
      const inReady = String(obj.readiness || '').trim();
      const mechId = String(obj.container_mechanics || '').trim();
      const legalId = String(obj.legal_class || '').trim();

      const snipsRawEarly = cleanSnips.map((s) => stripSnippetLabelPrefix(s)).join('\\n');
      let capIn = String(factsIn.capacity_display || '').trim();
      if (capIn.includes('<') || capIn.includes('>')) capIn = '未確認';
      if (!capIn || capIn === '未確認') {
        const ex = extractPriceAndSpecs(formal + '\\n' + snipsRawEarly, baseTitleCtx);
        const exCapFiltered = filterCapDispByMechanicsJs(ex.cap, mechId);
        if (exCapFiltered !== '未確認') { capIn = exCapFiltered; factsIn.capacity_display = capIn; }
      }
      obj.confirmed_facts = factsIn;

      const builtinProbe = probeBuiltinFlagshipId(prod, brand, rawFormalBeforeEnrich, String(obj.case_id || '').trim());
      if (BUILTIN_MAP[builtinProbe]) {
        const confErr = checkBuiltinSpecConflict(builtinProbe, BUILTIN_MAP[builtinProbe], brand, rawFormalBeforeEnrich, snipsRawEarly, { identityConfident: Boolean(RBRAIN.container_mechanics[mechId]), mechId }, capIn || '未確認', legalId);
        if (confErr) {
          obj.case_id = '';
          obj.product = '';
          return reject('[BUILTIN_SPEC_CONFLICT] ' + confErr);
        }
      }
      formal = enrichFormalNameWithSkuVariants(rawFormalBeforeEnrich, snipsRawEarly, capIn);
      obj.formal_name = formal;
      obj.case_id = BUILTIN_MAP[builtinProbe] ? builtinProbe : computeSkuCaseId(prod, brand, formal, false);

      const eps = isPlainObject(obj.episodes) ? obj.episodes : {};
      if (['needs_evidence', 'needs_identity', 'locked'].includes(inReady) || inReady.includes('<') || !RBRAIN.container_mechanics[mechId] || !RBRAIN.legal_classes[legalId] || !cleanSources.length || !cleanSnips.length || !Object.keys(eps).length) {
        return reject('根拠（sources / evidence_snippets）・法務区分・物理メカニックが未確定（または保留状態）のため出力ロックを維持しました');
      }

      const mechBpRef = RBRAIN.container_mechanics[mechId];
      if (hasOwn('proof_profile') && rawObj.proof_profile !== null && rawObj.proof_profile !== undefined && rawObj.proof_profile !== '' && rawObj.proof_profile !== mechBpRef.proof_profile) {
        return reject('proof_profile が容器メカニックと矛盾しています');
      }
      const expRinse = mechBpRef.rinse_mode || 'n/a';
      if (hasOwn('rinse_mode') && rawObj.rinse_mode !== null && rawObj.rinse_mode !== undefined && rawObj.rinse_mode !== '' && rawObj.rinse_mode !== expRinse) {
        return reject('rinse_mode が容器メカニックと矛盾しています');
      }
      obj.proof_profile = mechBpRef.proof_profile;
      obj.rinse_mode = expRinse;

      const provSt = String(prov.status || '').trim();
      if (!['', 'text_researched', 'url_researched', 'url_and_reviews_researched', 'muse_web_researched', 'verified_primary'].includes(provSt)) {
        return reject('research_provenance.status が不正です');
      }
      const provRa = String(prov.researched_at || '').trim();
      if (provRa && !/^[0-9]{4}-[0-9]{2}-[0-9]{2}(?:[ T][0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\\.[0-9]+)?Z?)?)?$/.test(provRa)) {
        return reject('research_provenance.researched_at の日時形式が不正です');
      }

      const targetProdCtx = ((brand || '') + ' ' + formal + ' ' + prod).trim();
      const legalObjRef = RBRAIN.legal_classes[legalId];
      const canonCatLabel = legalObjRef.label + ' / ' + mechBpRef.label.split('（')[0];
      const cautionNoteStr = String(((obj.ng_boundaries || {}).caution_note) || '');
      const cautionBlob = cleanSnips.join('。\\n') + '。\\n' + cautionNoteStr;
      const banned = ((obj.ng_boundaries || {}).banned_terms) || [];
      const vOffer = String(factsIn.verified_offer_text || '').trim();
      const priceIn = String(factsIn.price_display || '').trim();

      if (BUILTIN_MAP[builtinProbe]) {
        const bRecRef = BUILTIN_MAP[builtinProbe];
        const bCf = bRecRef.confirmed_facts || {};
        const bVoExp = String(bCf.verified_offer_text || '').trim();
        if (vOffer !== '' && vOffer !== bVoExp) return reject('内蔵一次検証案件の verified_offer_text が改ざんされています');
        const bPrExp = String(bCf.price_display || '').trim();
        if (priceIn && ![bPrExp, '未確認', '未確認（本文使用禁止）', '未確認（価格言及NG）'].includes(priceIn)) {
          return reject('内蔵一次検証案件の price_display が改ざんされています');
        }
        const bCapExp = String(bCf.capacity_display || '').trim();
        if (capIn && ![bCapExp, '未確認', '未確認（本文言及なし）'].includes(capIn)) {
          return reject('内蔵一次検証案件の capacity_display が改ざんされています');
        }
        if (String(factsIn.technical_spec || '').trim() !== String(bCf.technical_spec || '').trim()) {
          return reject('内蔵一次検証案件の confirmed_facts.technical_spec が改ざんされています');
        }
        const bNg = bRecRef.ng_boundaries || {};
        if (cautionNoteStr && cautionNoteStr !== String(bNg.caution_note || '')) {
          return reject('内蔵一次検証案件の ng_boundaries.caution_note が改ざんされています');
        }
        if (Array.isArray(banned) && banned.length > 0 && JSON.stringify(banned) !== JSON.stringify(bNg.banned_terms || [])) {
          return reject('内蔵一次検証案件の ng_boundaries.banned_terms が改ざんされています');
        }
        if (factsIn.backing_specs && String(factsIn.backing_specs).trim() !== String(bCf.backing_specs || '').trim()) {
          return reject('内蔵一次検証案件の confirmed_facts.backing_specs が改ざんされています');
        }
        if (factsIn.appearance_note && String(factsIn.appearance_note).trim() !== String(bCf.appearance_note || '').trim()) {
          return reject('内蔵一次検証案件の confirmed_facts.appearance_note が改ざんされています');
        }
        if (Array.isArray(obj.buying_objections) && obj.buying_objections.length > 0 && JSON.stringify(obj.buying_objections) !== JSON.stringify(bRecRef.buying_objections || [])) {
          return reject('内蔵一次検証案件の buying_objections が改ざんされています');
        }
        const bProvSl = String(((bRecRef.research_provenance || {}).status_label) || '').trim();
        if (prov.status_label && ![bProvSl, '商品説明・口コミ原文リサーチ済', 'Muse Web検索リサーチ済', 'Muse Web検索リサーチ済（公式＋口コミ横断）'].includes(String(prov.status_label).trim())) {
          return reject('内蔵一次検証案件の research_provenance.status_label が改ざんされています');
        }
        if (obj.printed_label_keep && String(obj.printed_label_keep).trim() !== String(bRecRef.printed_label_keep || '').trim()) {
          return reject('内蔵一次検証案件の printed_label_keep が改ざんされています');
        }
        if (obj.sku_key && String(obj.sku_key).trim() !== String(bRecRef.sku_key || '').trim()) {
          return reject('内蔵一次検証案件の sku_key が改ざんされています');
        }
        obj.ng_boundaries = Object.assign({}, obj.ng_boundaries || {}, { caution_note: String(bNg.caution_note || '') });
        obj.category_label = String(bRecRef.category_label || canonCatLabel);
        if (bRecRef.printed_label_keep) obj.printed_label_keep = String(bRecRef.printed_label_keep);
        if (bRecRef.sku_key) obj.sku_key = String(bRecRef.sku_key);
      } else {
        const provSl = String(prov.status_label || '').trim();
        if (provSl && !/^(?:商品説明・口コミ原文リサーチ済|Muse Web検索リサーチ済(?:（公式＋口コミ横断）)?|URL(?:＋原文|自動)リサーチ済(?:（(?:direct_html|jina_reader)）)?)$/.test(provSl)) {
          return reject('research_provenance.status_label が不正です');
        }
        const allowedBtSet = new Set(['第1位', 'ランキング1位', 'No.1', '治る', '消える', '絶対', '必ず']);
        for (const loBt of Object.values(RBRAIN.legal_classes)) {
          for (const btX of (loBt.banned_terms || [])) allowedBtSet.add(btX);
        }
        for (const bcBt of Object.values(BUILTIN_MAP)) {
          for (const btX of (((bcBt.ng_boundaries || {}).banned_terms) || [])) allowedBtSet.add(btX);
        }
        for (const btIt of banned) {
          const bts = String(btIt || '').trim();
          if (!bts || bts.includes('<') || bts.includes('>')) {
            return reject('ng_boundaries.banned_terms に空または未置換文字列が含まれています');
          }
          if (!allowedBtSet.has(bts)) {
            if (bts.length > 14 || /[。！？!?0-9０-９]/.test(bts) || OFFER_RE.test(bts) || /水|油|解凍|朝|夜/.test(bts)) {
              return reject('ng_boundaries.banned_terms に不正な説明文または条件が混入しています');
            }
          }
        }

        if (vOffer && !isVerifiedOfferGrounded(vOffer, cleanSnips, '', banned, targetProdCtx)) {
          return reject('confirmed_facts.verified_offer_text が根拠原文で確認できません');
        }
        const snipsRawCaut = cleanSnips.map((s) => stripSnippetLabelPrefix(s)).join('\\n');
        const snipsCorrCaut = stripNegatedCorrectionSpans(snipsRawCaut);
        const srcsInList = Array.isArray(prov.sources) ? prov.sources.map((x) => String(x || '')) : [];
        const mSrcChars = srcsInList.join(' ').match(/原文\\((\\d+)字\\)/);
        if (mSrcChars && cleanSnips.length < 8) {
          const recSrcLen = Number(mSrcChars[1]);
          const strippedSnList = cleanSnips.map((s) => stripSnippetLabelPrefix(s)).filter(Boolean);
          const snAccountedLen = strippedSnList.reduce((acc, x) => acc + x.length, 0) + strippedSnList.length;
          const hasSnipDerivedSpec = (priceIn && !priceIn.startsWith('未確認')) || (capIn && !capIn.startsWith('未確認') && (snipsRawCaut.includes(capIn) || normCapNumericStrJs(snipsRawCaut).includes(capIn)));
          if (hasSnipDerivedSpec && (recSrcLen - snAccountedLen) >= 7) {
            return reject('根拠原文の文字数記録に対し見出し・帰属文が欠落した不完全な根拠データのため受理できません');
          }
        }
        if (REFILL_VARIANT_WORD_RE.test(rawFormalBeforeEnrich) && !REFILL_VARIANT_WORD_RE.test(prod) && !evidenceIdentifiesTargetAsRefillJs(snipsCorrCaut)) {
          return reject('formal_name に根拠原文で本品と確定できない『詰め替え・レフィル』表記が混入しています');
        }
        const exCautRaw = extractPriceAndSpecs(rawFormalBeforeEnrich + '\\n' + snipsRawCaut, baseTitleCtx);
        const capConflictChk = extractTargetProductCapacityJs(rawFormalBeforeEnrich + '\\n' + snipsCorrCaut, true, baseTitleCtx);
        if (capConflictChk.hasConflict) {
          return reject('商品名・formal_name の容量と根拠原文の本品内容量が矛盾しています');
        }
        const exCaut = { price: exCautRaw.price, cap: filterCapDispByMechanicsJs(exCautRaw.cap, mechId) };
        const allowedCapToks = new Set(exCaut.cap.split('/').map((pt) => pt.trim()).filter((pt) => pt && pt !== '未確認').map((pt) => normalizeQtyToken(pt)));

        if (priceIn && !['未確認', '未確認（本文使用禁止）', '未確認（価格言及NG）'].includes(priceIn)) {
          if (PHARMA_RE.test(priceIn) || /無料|むりょう|タダ|ただ|無償|(?<![0-9０-９,，.])[0０]\\s*円|一銭|お代|代金|半額|はんがく|半値|分の|割引|わりびき|値引き|値下げ|返金|へんきん|お戻し|返品|交換|新品|保証|ほしょう|セール|特典|プレゼント|クーポン|締め切り|締切|今夜|今晩|在庫|ラスト|残り|終了/.test(priceIn)) {
            return reject('confirmed_facts.price_display に未確認の無料・割引・保証等の販売条件が含まれています');
          }
          if (!/^[1-9][0-9]{0,2}(?:,[0-9]{3})*円(?:（税込）)?$/.test(priceIn)) {
            return reject('confirmed_facts.price_display の価格形式が不正です');
          }
          if (exCaut.price.startsWith('未確認') || priceIn.replace('（税込）', '') !== exCaut.price.replace('（税込）', '')) {
            return reject('confirmed_facts.price_display が根拠原文・商品名で確認できる価格と一致しません');
          }
        }

        // P0-1: Prevent cooking water/oil, outer-box/shipping/unit weights, refill/sample/accessory capacities, or appliance/box dimensions from leaking into product, formal_name, or capacity_display
        const mTrailBareInt = rawFormalBeforeEnrich.match(/[\\s　]([0-9]+)$/);
        if (mTrailBareInt) {
          const tbInt = mTrailBareInt[1];
          const escTb = tbInt.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');
          if (!new RegExp('(?<![0-9.])' + escTb + '(?![0-9.])').test(prod + '\\n' + brand + '\\n' + snipsRawCaut)) {
            return reject('formal_name 末尾に根拠および product で確認できない端数・欠損数値（' + tbInt + '）が残存しています');
          }
        }
        const capTokScanRe = /(?<!分の)(?<![0-9][eE])(?<![0-9.,，．⁄∕÷⧸╱⟋➗∶×✕✖\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉万千百十億])(?:[1-9][0-9]{0,5}(?:\\.[0-9]+)?|0\\.[0-9]*[1-9][0-9]*)\\s*(?:mAh|ml|mL|L|cc|mg|g|kg|枚入り|枚入|個入り|個入|粒入り|粒入|粒|包|本セット|個セット|点セット|袋セット|cm|センチ|mm|メートル|m)(?![A-Za-z])/gi;
        const snipsNumNorm = normCapNumericStrJs(snipsCorrCaut);
        const snipsScrubbedCap = scrubTextForProductCapacityJs(snipsCorrCaut, false, baseTitleCtx);
        const rawSnipCapToks = new Set([...snipsNumNorm.matchAll(capTokScanRe)].map((m) => normalizeQtyToken(m[0])));
        const keptSnipCapToks = new Set([...snipsScrubbedCap.matchAll(capTokScanRe)].map((m) => normalizeQtyToken(m[0])));
        const nonProdOnlyQtys = new Set([...rawSnipCapToks].filter((q) => !keptSnipCapToks.has(q)));
        const incompatCapRx = INCOMPAT_MECH_CAP_RE[mechId] || null;

        for (const [nmLbl, nmVal] of [['product', prod], ['formal_name', rawFormalBeforeEnrich]]) {
          const nmValNorm = normCapNumericStrJs(nmVal);
          if (hasMalformedSepCapJs(nmValNorm)) {
            return reject(nmLbl + ' に桁区切り形式が不正な容量・寸法表記が含まれています');
          }
          for (const fmCapM of nmValNorm.matchAll(capTokScanRe)) {
            const fmTokN = normalizeQtyToken(fmCapM[0]);
            if (nonProdOnlyQtys.has(fmTokN)) {
              return reject(nmLbl + ' に調理分量または非商品重量・寸法（' + fmCapM[0] + '）が混入しています');
            }
            if (incompatCapRx && incompatCapRx.test(fmTokN)) {
              return reject(nmLbl + ' の容量・寸法単位（' + fmCapM[0] + '）が容器メカニックと不整合です');
            }
            if (nmLbl === 'formal_name' && !allowedCapToks.has(fmTokN)) {
              return reject('formal_name の容量・寸法（' + fmCapM[0] + '）が根拠原文・商品名で確認できません');
            }
          }
        }

        if (capIn && !['未確認', '未確認（本文言及なし）'].includes(capIn)) {
          if (hasMalformedSepCapJs(normCapNumericStrJs(capIn))) {
            return reject('confirmed_facts.capacity_display（' + capIn + '）の数値形式が不正です');
          }
          const capParts = capIn.split('/').map((pt) => pt.trim()).filter(Boolean);
          if (!capParts.length) return reject('confirmed_facts.capacity_display が空または不正です');
          for (const cpt of capParts) {
            const cptN = normalizeQtyToken(cpt);
            if (nonProdOnlyQtys.has(cptN) || !allowedCapToks.has(cptN)) {
              return reject('confirmed_facts.capacity_display（' + cpt + '）が根拠原文・商品名で確認できる商品内容量と一致しません');
            }
            if (incompatCapRx && incompatCapRx.test(cptN)) {
              return reject('confirmed_facts.capacity_display（' + cpt + '）の単位が商品種別と不整合です');
            }
          }
        }

        const expPlk = "Keep exact printed typography on @Image1 unaltered (do not substitute spoken shorthand '" + prod + "')";
        if (obj.printed_label_keep && String(obj.printed_label_keep).trim() !== expPlk) {
          return reject('printed_label_keep が正規定義と一致しません');
        }
        const expSkuKey = brand.toLowerCase() + '::' + formal.toLowerCase() + '::' + (capIn || '未確認').toLowerCase();
        if (obj.sku_key && String(obj.sku_key).trim() !== expSkuKey) {
          return reject('sku_key が商品仕様・内容量と一致しません');
        }
        obj.printed_label_keep = expPlk;
        obj.sku_key = expSkuKey;

        const woCaut = parseSkilletWaterOilRules(snipsRawCaut);
        const allowSteamCaut = /蒸し焼き|蓋|フタ|ふた/.test(snipsCorrCaut);
        const allowOilPourCaut = /(?:(?:サラダ|ごま)?(?<!醤)(?<!しょう)(?<!ラー)油)[^。、]*?(?:入れ|加え)/.test(snipsCorrCaut);
        const hasActiveWoCaut = (!woCaut.ambiguous) && (woCaut.needsWater || woCaut.waterFree || woCaut.needsOil || woCaut.oilFree);
        const cautQtyRe = /(大さじ|小さじ)\\s*([0-9０-９一二三.\\/／\\sと]+)\\s*(杯)?(半)?|(約|およそ)?\\s*([0-9０-９.\\/／\\sと]+)\\s*(ml|mL|cc|カップ半|カップ|g|kg|秒|分|時間|杯|滴)(半)?/gi;
        const morningBanC = /(?:朝|メイク前|日中|ファンデ)[^。！？!?\\n]{0,48}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|(?:使う|使用する)ことは?でき|避けて|禁止|不可|不向き|向きません|向かない|向いてい|おすすめしません|推奨しません|よれ(?:ます|てしま|まし|た|る)|ベタつ(?:きが残|きます|きまし|いた))|夜しか使え|夜専用|夜のみ(?:使|使用)/.test(snipsRawCaut);
        const nightBanC = /(?:夜|寝る前|就寝前)[^。！？!?\\n]{0,36}(?:使用しないで|使わないで|(?<!しか)使えません|(?<!しか)使えない|使用できません|避けて|禁止|不可|不向き)|朝しか使え|朝専用|朝のみ(?:使|使用)/.test(snipsRawCaut);
        const bedShortBanC = /(?:ベッド|枕元|寝室)[^。！？!?\\n]{0,28}(?:届か(?:ない|ず)|届きません|短(?:い|く|すぎ)|使え(?:ない|ません)|不向き|無理)/.test(snipsRawCaut);
        const snipsJoinCaut = cleanSnips.join('\\n');

        // Grounded quantity set & multiplicity map for 5-pillar verification of confirmed_facts & buying_objections
        const auxFactQtyRe = /(大さじ|小さじ)\\s*([0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+(?:\\.[0-9０-９]+)?|[0-9０-９]+(?:\\s*と\\s*|[^\\S\\r\\n]+)[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９一二三\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]+(?:\\.[0-9０-９]+|\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，₀₁₂₃₄₅₆₇₈₉]+)?)\\s*(杯)?(半|(?:と|の)?(?:半分|半量)|弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|近く|ちょっと|ちょい|ずつ|(?:を)?[0-9０-９一二三]+回|(?:と|＋|\\+)(?:少々|少し)|に満たない|を超えない|まで|より(?:少な|多|控え)|の?[0-9０-９一二三]+倍)?|(約|およそ|最大|最小|最低|上限|下限)?\\s*([0-9０-９]{1,3}(?:[,，][0-9０-９]{3})+(?:\\.[0-9０-９]+)?|[0-9０-９]+(?:\\s*と\\s*|[^\\S\\r\\n]+)[0-9０-９,，]+\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，]+|[0-9０-９一二三\\u00bc-\\u00be\\u2150-\\u215f⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]+(?:\\.[0-9０-９]+|\\s*[\\/／⁄∕÷⧸╱⟋➗]\\s*[0-9０-９,，₀₁₂₃₄₅₆₇₈₉]+)?)\\s*(ml|mL|L(?![A-Za-z])|cc|カップ|mg(?![A-Za-z])|g|kg|cm|センチ|mm|メートル|m(?![A-Za-z])|枚|粒|時間|秒|分|本|杯|滴|mAh|Wh|W(?![A-Za-z])|円|日間|日(?!の終わり|中|常|頃|本)|ヶ月|か月|カ月|年間|年|[%％]|倍|割)(半|(?:と|の)?(?:半分|半量)|弱|強|未満|以下|以内|以上|超(?![え])|足らず|たらず|前後|程度|くらい|ぐらい|ほど|目安|近く|ちょっと|ちょい|ずつ|(?:を)?[0-9０-９一二三]+回|(?:と|＋|\\+)(?:少々|少し)|に満たない|を超えない|まで|より(?:少な|多|控え)|の?[0-9０-９一二三]+倍)?/gi;
        const auxCanonQKey = (qmArr) => {
          let qka = normalizeQtyToken(qmArr[0]);
          if (qmArr[1] && !qmArr[4] && !(qka.endsWith('杯') || qka.endsWith('杯半'))) qka += '杯';
          return qka;
        };
        const verifiedPriceStr = (priceIn && !priceIn.startsWith('未確認')) ? priceIn : '';
        const factQtySrc = normCapNumericStrJs(stripNegatedCorrectionSpans([prod, rawFormalBeforeEnrich, brand, snipsRawCaut, vOffer, verifiedPriceStr].join('\\n')));
        const factQtySet = new Set();
        const factQtyCounts = new Map();
        for (const sqmF of factQtySrc.matchAll(auxFactQtyRe)) {
          const qf0 = normalizeQtyToken(sqmF[0]);
          factQtySet.add(qf0);
          if (sqmF[1] && !sqmF[4]) {
            const bspF = qf0.replace(/杯$/, '');
            factQtySet.add(bspF);
            factQtySet.add(bspF + '杯');
          }
          const ckf0 = auxCanonQKey(sqmF);
          factQtyCounts.set(ckf0, (factQtyCounts.get(ckf0) || 0) + 1);
        }
        const auxHardNegRe = /ない|ません|ず(?!つ)|ぬ|なくて|ないで|じゃな|ではな|不要|不必要|禁止|不可|非対応/;
        const snAfterRelief = snipsRawCaut.replace(NEGATED_DEFECT_RELIEF_RE, ' ');
        const snHasHardNeg = auxHardNegRe.test(snAfterRelief);
        const snHasDefect = UNNEGATED_DEFECT_PRED_RE.test(snAfterRelief);
        const auxGroundStr = [
          prod, rawFormalBeforeEnrich, formal, normCapNumericStrJs(formal),
          brand, snipsJoinCaut, normCapNumericStrJs(snipsJoinCaut),
          canonCatLabel, capIn,
          verifiedPriceStr, verifiedPriceStr.replace('（税込）', '').replace(/,/g, ''), vOffer,
        ].join('\\n');
        const auxAllowToks = new Set([
          '税込', '税抜', '定価', '通常価格', '販売価格', '価格', '内容量', '容量',
          '公式', '正規品', '仕様', '特徴', '口コミ', 'レビュー', '説明', '未確認', '未特定',
        ]);
        const auxAllowHira = new Set([
          'です', 'ます', 'ました', 'てい', 'ている', 'ていま', 'ています', 'くださ', 'ください',
          'でき', 'できる', 'できます', 'から', 'ので', 'ため', 'だけ', 'のみ', 'など',
          'について', 'として', 'による', 'および', 'または',
        ]);
        const escRxLit = (sLit) => sLit.replace(/[.*+?^\${}()|[\\]\\\\]/g, '\\\\$&');

        const verifyAuxFactFieldJs = (fRaw, fldName, reqWoIfActive = false, allowAnker225w = false) => {
          if (allowAnker225w && fRaw === '22.5W' && mechId === 'plug_in_powerbank' && formal.includes('Anker Nano Power Bank')) {
            return { ok: true, err: '' };
          }
          const fNormIn = normCapNumericStrJs(fRaw);
          for (const mfStrAux of findMalformedSepCapsJs(fNormIn)) {
            if (!factQtySrc.includes(mfStrAux)) {
              return { ok: false, err: 'フィールド ' + fldName + ' に桁区切り形式が不正な数値（' + mfStrAux + '）が含まれています' };
            }
          }
          let fS = vOffer ? fNormIn.split(vOffer).join(' ') : fNormIn;
          if (verifiedPriceStr) {
            const pBaseS = verifiedPriceStr.replace('（税込）', '');
            fS = fS.split(verifiedPriceStr).join(' ').split(pBaseS).join(' ').split(pBaseS.replace(/,/g, '')).join(' ');
          }
          const fCorr = stripNegatedCorrectionSpans(fS);

          // Pillar 1: Grounded quantity set & multiplicity (runs BEFORE offer-word scrub so every yen/weight/volume token is verified!)
          const seenQCnt = new Map();
          for (const qmF of fCorr.matchAll(auxFactQtyRe)) {
            if (qmF[1]) {
              if (!factQtySet.has(normalizeQtyToken(qmF[0]))) {
                return { ok: false, err: 'フィールド ' + fldName + ' の数値・分量（' + qmF[0].trim() + '）が根拠原文で確認できません' };
              }
            } else {
              const nnF = qmF[6].replace(/[０-９]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/一/g, '1').replace(/二/g, '2').replace(/三/g, '3').replace(/／/g, '/').replace(/．/g, '.');
              const unF = qmF[7];
              if (!(!qmF[5] && !qmF[8] && nnF === '1' && ['枚', '滴', '本', '回', '日', '個'].includes(unF))) {
                if (!factQtySet.has(normalizeQtyToken(qmF[0]))) {
                  return { ok: false, err: 'フィールド ' + fldName + ' の数値・分量（' + qmF[0].trim() + '）が根拠原文で確認できません' };
                }
              }
            }
            const ckF = auxCanonQKey(qmF);
            const nextCntF = (seenQCnt.get(ckF) || 0) + 1;
            seenQCnt.set(ckF, nextCntF);
            let allowQf = factQtyCounts.get(ckF) || 0;
            if (allowQf === 0 && ['1枚', '1滴', '1本', '1回', '1日', '1個'].includes(ckF)) allowQf = 1;
            if (nextCntF > allowQf) {
              return { ok: false, err: 'フィールド ' + fldName + ' の分量・数量（' + qmF[0].trim() + '）が根拠原文の出現回数を超えて重複しています' };
            }
          }

          let fSOffer = fS;
          if (fldName === 'confirmed_facts.backing_specs') {
            fSOffer = fSOffer.replace(/(?:販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|参考価格|希望小売価格|メーカー希望小売価格|価格|お値段|送料(?:別|別途)?|配送料|郵送料|発送料|クール便|冷凍便|冷蔵便|代引き?手数料|手数料|単価)\\s*[0-9,，.\\s]*[。、\\n]+\\s*([1-9][0-9,，]*\\s*円)/g, (fullM0, yGrp0) => factQtySet.has(normalizeQtyToken(yGrp0)) ? ' ' : fullM0);
            fSOffer = fSOffer.replace(/(?:販売価格|当店価格|本体価格|商品価格|税込価格|通常価格|定価|参考価格|希望小売価格|メーカー希望小売価格|価格|送料(?:別|別途)?|配送料|郵送料|発送料|クール便|冷凍便|冷蔵便|代引き?手数料|手数料|単価)?\\s*(?:は|が|も|別途|:|：|、|，)?\\s*(?:税込\\s*|税抜\\s*|約\\s*|およそ\\s*)?([1-9１-９][0-9０-９,，]*\\s*円)(?:\\s*[（(]税込[)）])?/g, (fullM, yGrp) => factQtySet.has(normalizeQtyToken(yGrp)) ? ' ' : fullM);
            for (const gwP of ['販売価格', '通常価格', '定価', '参考価格', '希望小売価格', 'メーカー希望小売価格', '送料無料', '送料込み']) {
              if (snipsRawCaut.includes(gwP)) fSOffer = fSOffer.split(gwP).join(' ');
            }
          }
          const fPh = snipsRawCaut.includes('必ず') ? fS.split('必ず').join(' ') : fS;
          if (PHARMA_RE.test(fPh) || DISCLAIMER_RE.test(fS) || OFFER_RE.test(fSOffer) || SPACED_KANA_OBFUSC_RE.test(fS) || BAD_ROLE_INVERSION_RE.test(fS) || MISMATCHED_DIM_QTY_RE.test(fS)) {
            return { ok: false, err: 'フィールド ' + fldName + ' に未確認の販売条件・主語反転・単位不整合または規約NG表現が含まれています' };
          }

          // Pillar 2: Quantity-owner & dimension-unit binding (scrub already-verified non-cooking product/packaging/unit/nutrition weights first)
          let fOwn = normCapNumericStrJs(fCorr).replace(/加水量?|差し水/g, '水');
          if (capIn && !capIn.startsWith('未確認')) {
            for (const cptO of capIn.split('/')) {
              const cptOs = cptO.trim();
              if (cptOs) {
                fOwn = fOwn.replace(new RegExp('(?:内容量|総重量|正味量|正味重量|内容重量)\\\\s*[:：はがも]?\\\\s*' + escRxLit(cptOs), 'g'), ' ');
              }
            }
          }
          fOwn = fOwn.replace(/(?:梱包|発送|配送|輸送|出荷|外箱|化粧箱|内箱|段ボール|ダンボール|パッケージ|包装|風袋|空き?瓶|空き?容器|空き?ボトル|空き?缶|空き?箱|容器|ボトル|瓶|缶|箱|内容量|正味量|正味重量|内容重量|総重量|本体重量|商品重量|製品重量|本品|この商品|当商品|商品|本体|現品|通常(?:サイズ|品)?|標準サイズ|レギュラー(?:サイズ|品)?|大容量(?:サイズ)?|お試し(?:サイズ)?|トライアル(?:サイズ)?|詰め替え(?:用)?|詰替(?:用)?|レフィル|リフィル|サンプル|試供品|おまけ|特典|付属(?:品)?|同梱(?:品)?|別売(?:り)?|(?:1|一)(?:個|粒|枚|本|包|袋|切れ|切|食|人前)|栄養成分(?:表示)?|たんぱく質|タンパク質|蛋白質|脂質|炭水化物|糖質|糖類|食物繊維|食塩相当量|塩分(?:相当量)?|ナトリウム|鉄分|カルシウム)[^。、！？!?\\n]{0,20}?[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:kg|g|mg)(?![A-Za-z])|[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*(?:kg|g|mg)(?![A-Za-z])\\s*(?:[（(]\\s*(?:梱包|発送|配送|外箱|化粧箱|パッケージ|容器|風袋|詰め替え|サンプル)[^）)]*[）)]|[）)]*\\s*(?:あたり|当たり|につき|単価|入り|入))/gi, ' ');
          const foRes = verifyFailClosedWoQtyOwnershipCoreJs(fOwn, woCaut, cautQtyRe, mechId, fldName);
          if (!foRes.ok) return foRes;

          // Pillar 3: Cooking action verb compatibility + domain restrictions + polarity guards
          const faRes = verifyCookingActionPolarityCoreJs(fCorr, woCaut, allowOilPourCaut, fldName, false);
          if (!faRes.ok) return faRes;
          if ((woCaut.needsWater || woCaut.needsOil) && /(?:並べて|そのまま|フライパン(?:で|に|へ)|家で)\\s*焼くだけ|(?:^|[、。！？!?\\s]|[はがも])焼くだけ/.test(fCorr)) {
            return { ok: false, err: 'フィールド ' + fldName + ' が必須の加水・油工程に対し『焼くだけ』と矛盾しています' };
          }
          if (morningBanC) {
            const mcF = fCorr.replace(/(?:朝|メイク前|化粧前|日中)[^。！？!?]{0,48}(?:使用しないで|使わないで|(?<!しか)使え(?:ない|ず|ません)|使わ(?:ない|ず)|使用でき(?:ない|ず|ません)|(?:使う|使用する)ことは?でき(?:ない|ず|ません)|避け|禁止|不可|NG|不向き|向きません|向かない|向いてい(?:ません|ない)|おすすめしません|推奨しません|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)|朝訴求(?:と昼光演出)?(?:を|と)?(?:禁止|全面遮断|遮断)|昼光演出(?:を|も)?(?:禁止|全面遮断|遮断)/g, ' ');
            if (/朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中|いつでも|一日中|24時間/.test(mcF)) {
              return { ok: false, err: 'フィールド ' + fldName + ' の使用時間帯が朝使用NG・夜限定根拠と矛盾しています' };
            }
          }
          if (nightBanC && /夜|寝る前|就寝前|毎晩/.test(fCorr)) {
            const ncF = fCorr.replace(/(?:夜|寝る前|就寝前)[^。！？!?]{0,36}(?:使用しないで|使わないで|(?<!しか)使え(?:ない|ず|ません)|使わ(?:ない|ず)|使用でき(?:ない|ず|ません)|(?:使う|使用する)ことは?でき(?:ない|ず|ません)|避け|禁止|不可|NG|不向き)/g, ' ');
            if (/夜|寝る前|就寝前|毎晩/.test(ncF)) {
              return { ok: false, err: 'フィールド ' + fldName + ' の使用時間帯が夜使用NG・朝限定根拠と矛盾しています' };
            }
          }
          if (bedShortBanC && /ベッド|枕元|寝返り|寝室/.test(fCorr)) {
            for (const bsSent of fCorr.split(/[。！？!?\\n]+/).map((x) => x.trim()).filter(Boolean)) {
              if (/ベッド|枕元|寝返り|寝室/.test(bsSent) && !/届か|届きません|短|使え(?:ない|ず|ません)|避け|使わず|不向き|無理/.test(bsSent)) {
                return { ok: false, err: 'フィールド ' + fldName + ' が短いケーブルの寝室不使用制約と矛盾しています' };
              }
            }
          }
          if (snipsRawCaut.includes('極端に厚い')) {
            if (/ケース.{0,14}(?:当たる|干渉)|厚い.{0,12}(?:当たる|干渉)/.test(fCorr) && !fCorr.includes('極端に厚い')) {
              return { ok: false, err: 'フィールド ' + fldName + ' でケース干渉条件（『極端に厚い』）が省略・拡大されています' };
            }
            if (/干渉(?:し(?:ない|ません)|せず|なし)/.test(fCorr)) {
              return { ok: false, err: 'フィールド ' + fldName + ' がケース干渉の注意根拠と矛盾しています' };
            }
          }
          if (mechId === 'plug_in_powerbank' && /(?:パソコン|PC|充電器|コンセント|アダプタ)に挿|(?:スマホ|スマートフォン|iPhone)から|(?:スマホ|スマートフォン|iPhone)を[^。、]{0,12}(?:端子|本体|モバイルバッテリー|充電器)に挿|入力専用|(?:本体|バッテリー)を充電/.test(fCorr)) {
            return { ok: false, err: 'フィールド ' + fldName + ' の給電方向が直挿しモバイルバッテリー根拠と矛盾しています' };
          }
          for (const locF of ['冷蔵庫', '冷蔵室', '常温', '室温', '自然解凍']) {
            if (fCorr.includes(locF + 'で') && !snipsCorrCaut.includes(locF)) {
              return { ok: false, err: 'フィールド ' + fldName + ' の場所条件（' + locF + 'で）が根拠原文と一致しません' };
            }
          }
          if (snipsCorrCaut.includes('解凍')) {
            if (/解凍(?:せず|しないで|なし|不要|いらず)/.test(fCorr)) {
              return { ok: false, err: 'フィールド ' + fldName + ' が必須の解凍工程を否定しています' };
            }
            if (!fCorr.includes('解凍') && (reqWoIfActive || /(?:お皿に出|切り分け|袋から出|箱から出|そのまま食べ)/.test(fCorr))) {
              return { ok: false, err: 'フィールド ' + fldName + ' に必須の解凍工程が欠落しています' };
            }
          }
          if (fCorr.includes('解凍')) {
            if ((fCorr.match(/解凍/g) || []).length > 1) {
              return { ok: false, err: 'フィールド ' + fldName + ' に解凍工程の重複記載が含まれています' };
            }
            const mThdF = snipsCorrCaut.match(/[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*時間(?:半)?/);
            if (mThdF && !normalizeQtyToken(fCorr).includes(normalizeQtyToken(mThdF[0]))) {
              return { ok: false, err: 'フィールド ' + fldName + ' に解凍時間の指定が根拠原文から欠落しています' };
            }
            const mThlF = snipsCorrCaut.match(/(冷蔵庫|冷蔵室|常温|室温|自然解凍)で/);
            if (mThlF && !fCorr.includes(mThlF[1] + 'で')) {
              return { ok: false, err: 'フィールド ' + fldName + ' に解凍場所の指定が根拠原文から欠落しています' };
            }
          }
          const fAfterRel = fCorr.replace(NEGATED_DEFECT_RELIEF_RE, ' ');
          if (!snHasHardNeg && auxHardNegRe.test(fAfterRel)) {
            return { ok: false, err: 'フィールド ' + fldName + ' に根拠原文にない否定・不使用・非対応条件が含まれています' };
          }
          if (!snHasDefect && UNNEGATED_DEFECT_PRED_RE.test(fAfterRel)) {
            return { ok: false, err: 'フィールド ' + fldName + ' に根拠原文にない欠陥・不具合主張が含まれています' };
          }

          // Pillar 4: Mandatory cooking step completeness via full clause-aware rule equivalence
          if ((reqWoIfActive && hasActiveWoCaut) || (hasActiveWoCaut && (WO_OR_FRY_PROC_MENTION_RE.test(stripPureWoMetaPhrasesCoreJs(fCorr, prod, formal)) || /水も油も|(?:お?水|加水|油)[^。！？!?]{0,16}(?:不要|不必要|なし|無し|いらず|使わ)/.test(fCorr)))) {
            const woF = parseSkilletWaterOilRules(fRaw);
            if (!woRulesEqualJs(woF, woCaut)) {
              return { ok: false, err: 'フィールド ' + fldName + ' の加水・油条件が根拠原文の必須調理条件と一致しません' };
            }
          }

          // Pillar 5: 100% content-token & hiragana-run grounding
          for (const ctkF of (fS.match(PURE_CONTENT_TOK_RE) || [])) {
            if (!auxAllowToks.has(ctkF) && !factQtySet.has(normalizeQtyToken(ctkF)) && !auxGroundStr.includes(ctkF)) {
              return { ok: false, err: 'フィールド ' + fldName + ' に根拠原文で確認できない記述（『' + ctkF + '』）が含まれています' };
            }
          }
          for (const hrF of (fS.match(HIRA_RUN_RE) || [])) {
            if (!auxAllowHira.has(hrF) && !auxGroundStr.includes(hrF)) {
              return { ok: false, err: 'フィールド ' + fldName + ' に根拠原文で確認できないひらがな記述（『' + hrF + '』）が含まれています' };
            }
          }
          return { ok: true, err: '' };
        };

        for (const [fName, fVal] of [
          ['product', prod],
          ['brand', brand],
          ['formal_name', formal],
          ['category_label', String(obj.category_label || '')],
          ['capacity_display', String(factsIn.capacity_display || '')],
        ]) {
          const fvS = vOffer ? fVal.split(vOffer).join(' ') : fVal;
          if (PHARMA_RE.test(fvS) || DISCLAIMER_RE.test(fvS) || OFFER_RE.test(fvS) || SPACED_KANA_OBFUSC_RE.test(fvS) || BAD_ROLE_INVERSION_RE.test(fvS) || MISMATCHED_DIM_QTY_RE.test(fvS)) {
            return reject('フィールド ' + fName + ' に未確認の販売条件・主語反転・単位不整合または規約NG表現が含まれています');
          }
          const fApRes = verifyCookingActionPolarityCoreJs(fvS, woCaut, allowOilPourCaut, fName, ['product', 'brand', 'formal_name'].includes(fName));
          if (!fApRes.ok) return reject(fApRes.err);
        }

        const bsVal = String(factsIn.backing_specs || '').trim();
        if (bsVal && !['未確認', '未確認（仕様暗唱禁止）'].includes(bsVal)) {
          const bsRes = verifyAuxFactFieldJs(bsVal, 'confirmed_facts.backing_specs', true, false);
          if (!bsRes.ok) return reject(bsRes.err);
          const bsSentsCheck = bsVal.split(/[。！？!?\\n\\r]+/).map((x) => x.trim()).filter(Boolean);
          if (hasSequentialClaimRetractionJs(bsSentsCheck, targetProdCtx)) {
            return reject('confirmed_facts.backing_specs 内の特徴・口コミが誤り・撤回・他商品情報として否定されています');
          }
        }
        const tsVal = String(factsIn.technical_spec || '').trim();
        if (tsVal) {
          const tsRes = verifyAuxFactFieldJs(tsVal, 'confirmed_facts.technical_spec', false, true);
          if (!tsRes.ok) return reject(tsRes.err);
        }
        const apVal = String(factsIn.appearance_note || '').trim();
        const canonApFull = mechBpRef.label + '（@Image1 実物写真の形状・印字を不変ロック）';
        const apRemVal = apVal.split(canonApFull).join('').split(mechBpRef.label).join('').trim();
        if (apRemVal && apRemVal !== '未特定') {
          const apRes = verifyAuxFactFieldJs(apRemVal, 'confirmed_facts.appearance_note', false, false);
          if (!apRes.ok) return reject(apRes.err);
        }
        const canonBoSet = new Set(mechBpRef.buying_objections || []);
        if (Array.isArray(obj.buying_objections)) {
          for (let idxBo = 0; idxBo < obj.buying_objections.length; idxBo++) {
            const boStr = String(obj.buying_objections[idxBo] || '').trim();
            if (!canonBoSet.has(boStr)) {
              const boRes = verifyAuxFactFieldJs(boStr, 'buying_objections[' + idxBo + ']', false, false);
              if (!boRes.ok) return reject(boRes.err);
            }
          }
        }

        const cautScrub = vOffer ? cautionNoteStr.split(vOffer).join(' ') : cautionNoteStr;
        if (DISCLAIMER_RE.test(cautScrub) || OFFER_RE.test(cautScrub) || SPACED_KANA_OBFUSC_RE.test(cautScrub) || BAD_ROLE_INVERSION_RE.test(cautScrub) || MISMATCHED_DIM_QTY_RE.test(cautScrub)) {
          return reject('ng_boundaries.caution_note に未確認の販売条件・主語反転・単位不整合または防御注記が含まれています');
        }
        const dcStr = String(legalObjRef.default_caution || '');
        const cautWoCheck = cautScrub.split(dcStr).join(' ').trim();
        const cOwnRes = verifyFailClosedWoQtyOwnershipCoreJs(cautWoCheck, woCaut, cautQtyRe, mechId, 'ng_boundaries.caution_note');
        if (!cOwnRes.ok) return reject(cOwnRes.err);
        const cApRes = verifyCookingActionPolarityCoreJs(cautWoCheck, woCaut, allowOilPourCaut, 'ng_boundaries.caution_note', true);
        if (!cApRes.ok) return reject(cApRes.err);
        if (hasActiveWoCaut && cautWoCheck && WO_OR_FRY_PROC_MENTION_RE.test(stripPureWoMetaPhrasesCoreJs(cautWoCheck, prod, formal))) {
          const cCompRes = verifyCookingWoCompletenessCoreJs(cautWoCheck, 'ng_boundaries.caution_note', woCaut, allowSteamCaut, allowOilPourCaut);
          if (!cCompRes.ok) return reject(cCompRes.err);
        }
        if (cautWoCheck) {
          for (const locC of ['冷蔵庫', '冷蔵室', '常温', '室温', '自然解凍']) {
            if (cautWoCheck.includes(locC + 'で') && !snipsCorrCaut.includes(locC)) {
              return reject('ng_boundaries.caution_note の場所条件（' + locC + 'で）が根拠原文と一致しません');
            }
          }
          if (snipsCorrCaut.includes('解凍')) {
            if (/解凍(?:せず|しないで|なし|不要|いらず)/.test(cautWoCheck)) {
              return reject('ng_boundaries.caution_note が必須の解凍工程を否定しています');
            }
            if (!cautWoCheck.includes('解凍') && /(?:お皿に出す|切り分ける|袋から出す|箱から出す|そのまま食べ(?:る|られる))だけ/.test(cautWoCheck)) {
              return reject('ng_boundaries.caution_note に必須の解凍工程が欠落しています');
            }
          }
          if (cautWoCheck.includes('解凍')) {
            if ((cautWoCheck.match(/解凍/g) || []).length > 1) {
              return reject('ng_boundaries.caution_note に解凍工程の重複記載が含まれています');
            }
            const mThDurC = snipsCorrCaut.match(/[0-9０-９]+(?:\\.[0-9０-９]+)?\\s*時間(?:半)?/);
            if (mThDurC && !normalizeQtyToken(cautWoCheck).includes(normalizeQtyToken(mThDurC[0]))) {
              return reject('ng_boundaries.caution_note に解凍時間の指定が根拠原文から欠落しています');
            }
            const mThLocC = snipsCorrCaut.match(/(冷蔵庫|冷蔵室|常温|室温|自然解凍)で/);
            if (mThLocC && !cautWoCheck.includes(mThLocC[1] + 'で')) {
              return reject('ng_boundaries.caution_note に解凍場所の指定が根拠原文から欠落しています');
            }
          }
          if (morningBanC) {
            const mcSc = cautWoCheck.replace(/(?:朝|メイク前|化粧前|日中)[^。！？!?]{0,48}(?:使用しないで|使わないで|(?<!しか)使え(?:ない|ず|ません)|使わ(?:ない|ず)|使用でき(?:ない|ず|ません)|(?:使う|使用する)ことは?でき(?:ない|ず|ません)|避け|禁止|不可|NG|不向き|向きません|向かない|向いてい(?:ません|ない)|おすすめしません|推奨しません|ベタつ|べたつ|ペタつ|よれ|ヨレ|崩れ|困)|朝訴求(?:と昼光演出)?(?:を|と)?(?:禁止|全面遮断|遮断)|昼光演出(?:を|も)?(?:禁止|全面遮断|遮断)/g, ' ');
            if (/朝|毎朝|メイク前|化粧前|出勤前|外出前|昼|日中/.test(mcSc)) {
              return reject('ng_boundaries.caution_note の使用時間帯が朝使用NG・夜限定根拠と矛盾しています');
            }
          }
          if (snipsRawCaut.includes('極端に厚い') && /ケース.{0,14}(?:当たる|干渉)|厚い.{0,12}(?:当たる|干渉)/.test(cautWoCheck) && !cautWoCheck.includes('極端に厚い')) {
            return reject('ng_boundaries.caution_note でケース干渉条件（『極端に厚い』）が省略・拡大されています');
          }
        }
        const cautRem = cautScrub.split(dcStr).join(' ').split('口コミ').join(' ').split('賛否が割れる').join(' ').split('に限定').join(' ');
        for (const ctk of (cautRem.match(PURE_CONTENT_TOK_RE) || [])) {
          if (!CAUTION_STRUCTURAL_ALLOW.has(ctk) && !dcStr.includes(ctk) && !snipsJoinCaut.includes(ctk) && !canonCatLabel.includes(ctk)) {
            return reject('ng_boundaries.caution_note に根拠原文で確認できない記述（『' + ctk + '』）が含まれています');
          }
        }
        for (const chRun of (cautScrub.split(dcStr).join(' ').match(HIRA_RUN_RE) || [])) {
          if (!CAUTION_HIRA_ALLOW_RUNS.has(chRun) && !dcStr.includes(chRun) && !snipsCorrCaut.includes(chRun)) {
            return reject('ng_boundaries.caution_note に根拠原文で確認できないひらがな記述（『' + chRun + '』）が含まれています');
          }
        }
        obj.category_label = canonCatLabel;
      }

      if (importedVisualBlob) {
        const visCheck = verifyVisualPromptsConsistentWithEvidence(importedVisualBlob, cleanSnips, mechId, targetProdCtx);
        if (!visCheck.ok) return reject('映像プロンプトと根拠原文の不整合: ' + visCheck.err);
      }

      const canonVis = deriveCanonicalVisualState(BUILTIN_MAP[builtinProbe] ? builtinProbe : '', prod, brand, formal, rawFormalBeforeEnrich, mechId, cleanSnips);
      if (hasInShotOv && canonicalJsonStr(rawInShotOv) !== canonicalJsonStr(canonVis.shotOv)) {
        return reject('shot_overrides が根拠原文から導出される正規映像指示と一致しません（改ざんまたは根拠不整合）');
      }
      if (hasInKfOv && canonicalJsonStr(rawInKfOv) !== canonicalJsonStr(canonVis.kfOv)) {
        return reject('keyframe_overrides が根拠原文から導出される正規キーフレーム指示と一致しません（改ざんまたは根拠不整合）');
      }
      if (hasInLightOv && rawInLightOv !== canonVis.lightOv) {
        return reject('lighting_override が根拠原文から導出される正規照明設定と一致しません');
      }
      if (hasInVisOv && canonicalJsonStr(rawInVisOv) !== canonicalJsonStr(canonVis.visOv)) {
        return reject('visual_overrides が根拠原文から導出される正規視覚設定と一致しません');
      }
      if (Object.prototype.hasOwnProperty.call(rawObj, 'target_actor') && rawObj.target_actor !== null && rawObj.target_actor !== undefined && rawObj.target_actor !== '' && rawObj.target_actor !== canonVis.targetActor) {
        return reject('target_actor が根拠原文の対象者と一致しません');
      }
      if (Object.prototype.hasOwnProperty.call(rawObj, 'is_bundle_set') && rawObj.is_bundle_set !== null && rawObj.is_bundle_set !== undefined && Boolean(rawObj.is_bundle_set) !== canonVis.isBundle) {
        return reject('is_bundle_set が商品仕様と一致しません');
      }

      obj.visual_overrides = canonVis.visOv;
      obj.keyframe_overrides = canonVis.kfOv;
      obj.shot_overrides = canonVis.shotOv;
      obj.lighting_override = canonVis.lightOv;
      obj.target_actor = canonVis.targetActor;
      obj.is_bundle_set = canonVis.isBundle;

      const validatedEps = {};
      const fullNameV = (brand && !prod.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + prod) : prod;
      for (const [aid, ep] of Object.entries(eps)) {
        if (!isPlainObject(ep)) return reject('episode ' + aid + ' の形式が不正です');
        if (ep.evidence_backed === false) return reject('episode ' + aid + ' は evidence_backed=false のため承認できません');
        const lines = Array.isArray(ep.lines_3clip) ? ep.lines_3clip.map((x) => String(x).trim()) : [];
        if (lines.length !== 3 || lines.some((x) => !x)) return reject('episode ' + aid + ' には空でない3本の台詞が必要です');
        const joinedL = lines.join(' ');
        if (joinedL.includes('<') || joinedL.includes('>')) return reject('episode ' + aid + ' に未置換の <...> が残っています');
        for (const mk of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          const mv = String(ep[mk] || '').trim();
          if (!mv || mv.includes('<') || mv.includes('>')) return reject('episode ' + aid + ' の必須メタデータ ' + mk + ' が欠落または未置換です');
        }
        if (BUILTIN_MAP[builtinProbe]) {
          const bEps = BUILTIN_MAP[builtinProbe].episodes || {};
          if (!bEps[aid]) return reject('内蔵一次検証案件に未定義のエピソード ' + aid + ' が追加されています');
          const bEp = bEps[aid];
          const bVoCanon = String(((BUILTIN_MAP[builtinProbe].confirmed_facts || {}).verified_offer_text) || '').trim();
          for (const mk of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
            if (String(ep[mk] || '').trim() !== String(bEp[mk] || '').trim()) {
              return reject('内蔵一次検証案件の episode ' + aid + '.' + mk + ' が改ざんされています');
            }
          }
          for (let il = 0; il < 3; il++) {
            const bLn = String(bEp.lines_3clip[il]).trim();
            const allowed = new Set([bLn, compressToBudget(bLn, 40), compressToBudget(bLn, 38)]);
            if (aid === 'sale_urgency' && bVoCanon) {
              const bSub = bLn.replace(/\\{offer_text\\}/g, bVoCanon);
              allowed.add(bSub);
              allowed.add(compressToBudget(bSub, 40));
              allowed.add(compressToBudget(bSub, 38));
            }
            if (!allowed.has(lines[il])) return reject('内蔵一次検証案件の episode ' + aid + '.lines_3clip[' + il + '] が改ざんされています');
          }
        }
        if (aid === 'sale_urgency' && !vOffer) return reject('sale_urgency エピソードには根拠検証済みの verified_offer_text が必須です');

        const epMetaTxt = [ep.title, ep.demand_vs, ep.scene_summary, ep.benefit_core].map((x) => String(x || '')).join(' ');
        const epMetaScrub = (aid === 'sale_urgency' && vOffer) ? epMetaTxt.split(vOffer).join('') : epMetaTxt;
        if (PHARMA_RE.test(epMetaTxt) || DISCLAIMER_RE.test(epMetaTxt) || HEARSAY_RE.test(epMetaTxt) || EC_SPAM_RE.test(epMetaTxt) || epMetaTxt.includes('【') || epMetaTxt.includes('】')) {
          return reject('episode ' + aid + ' メタデータに薬機法NG・伝聞・ECノイズが含まれています');
        }
        if (aid !== 'sale_urgency' && OFFER_RE.test(epMetaScrub)) {
          return reject('episode ' + aid + ' メタデータに未確認の価格・特典・セール条件が含まれています');
        }
        for (const bt of banned) {
          const cBt = String(bt).split('（')[0].trim();
          if (cBt && epMetaScrub.includes(cBt)) return reject('episode ' + aid + ' メタデータに案件禁止語が含まれています');
        }

        const metaVis = verifyVisualPromptsConsistentWithEvidence(joinedL + '\\n' + epMetaTxt, cleanSnips, mechId, targetProdCtx);
        if (!metaVis.ok) return reject('episode ' + aid + ' 台詞・メタデータの映像整合違反: ' + metaVis.err);
        let canonBLnsImport = null;
        if (BUILTIN_MAP[builtinProbe]) {
          const bEpRef = (BUILTIN_MAP[builtinProbe].episodes || {})[aid];
          const bVoRef = String(((BUILTIN_MAP[builtinProbe].confirmed_facts || {}).verified_offer_text) || '').trim();
          canonBLnsImport = [0, 1, 2].map((idxCb) => {
            const bRawL = String(bEpRef.lines_3clip[idxCb]).trim();
            const sSet = new Set([bRawL, compressToBudget(bRawL, 40), compressToBudget(bRawL, 38)]);
            if (aid === 'sale_urgency' && bVoRef) {
              const bSubL = bRawL.replace(/\\{offer_text\\}/g, bVoRef);
              sSet.add(bSubL);
              sSet.add(compressToBudget(bSubL, 40));
              sSet.add(compressToBudget(bSubL, 38));
            }
            return sSet;
          });
        }
        const gr = verifyEpisodeGroundedInSnippets(
          lines,
          cleanSnips,
          prod,
          brand,
          formal,
          cautionBlob,
          obj.category_label || canonCatLabel,
          ep,
          vOffer,
          aid === 'sale_urgency' && Boolean(vOffer),
          canonBLnsImport,
          mechId
        );
        if (!gr.ok) return reject('episode ' + aid + ' の根拠不整合: ' + gr.err);
        const effOfferMode = (aid === 'sale_urgency' && vOffer) ? 'verified_sale' : 'none';
        const linesCheck = lines.map((l) => compressToBudget(l.replace(/\\{offer_text\\}/g, vOffer || '公式案内'), 40));
        const aud = auditScript8Gates(linesCheck, effOfferMode, banned, effOfferMode === 'verified_sale' ? vOffer : '', '');
        if (aud.errors.length) return reject('台本監査NG(' + aid + '): ' + aud.errors[0]);
        if (Object.prototype.hasOwnProperty.call(ep, 'telops') && ep.telops !== null && ep.telops !== undefined) {
          const vtA = canonicalJsonStr(buildTelopsForLinesJs(linesCheck, fullNameV));
          const vtB = canonicalJsonStr(buildTelopsForLinesJs(lines.map((l) => compressToBudget(l, 40)), fullNameV));
          const inTel = canonicalJsonStr(ep.telops);
          if (inTel !== vtA && inTel !== vtB) return reject('episode ' + aid + '.telops が正規テロップと一致しません（改ざん検出）');
        }
        const allowedEpKeys = new Set(['angle_id', 'evidence_backed', 'title', 'demand_vs', 'scene_summary', 'benefit_core', 'lines_3clip', 'telops']);
        if (Object.keys(ep).some((ek) => !allowedEpKeys.has(ek))) {
          return reject('episode ' + aid + ' に未定義のフィールドが含まれています');
        }
        validatedEps[aid] = Object.assign({}, ep, {
          angle_id: aid,
          evidence_backed: true,
          lines_3clip: lines.map((l) => compressToBudget(l, 40)),
          telops: buildTelopsForLinesJs(linesCheck, fullNameV),
        });
      }
      obj.episodes = validatedEps;

      if (isPackPayload) {
        const pSchema = rawPackSnap.schema;
        const isPromptPack = pSchema.startsWith('muse2.prompt_pack.');
        const isApiBundle = pSchema.startsWith('muse2.api_bundle.');
        if (!isPromptPack && !isApiBundle) return reject('Pack / APIバンドルの schema が不正または欠落しています');

        const inKfs = rawPackSnap.muse_image_2_keyframes;
        const inClips = rawPackSnap.muse_video_2_clips;
        const inImgReqs = rawPackSnap.muse_image_2_requests;
        const inVidReqs = rawPackSnap.muse_video_2_requests;
        const inMaster = rawPackSnap.muse_chat_one_paste_prompt;

        if (isPromptPack && (!Array.isArray(inKfs) || !Array.isArray(inClips) || typeof inMaster !== 'string' || !inMaster.trim())) {
          return reject('コンパイル済Pack JSONに必須のキーフレーム・動画クリップ・一括プロンプトが欠落しています');
        }
        if (isApiBundle && (!Array.isArray(inImgReqs) || !Array.isArray(inVidReqs))) {
          return reject('APIバンドルJSONに必須のリクエスト配列が欠落しています');
        }

        if (!rawPackSnap.hasMode || (rawPackSnap.mode !== 'pro_3clip' && rawPackSnap.mode !== 'fast_1clip')) {
          return reject('Packの必須フィールド mode が欠落または不正です');
        }
        const packMode = String(rawPackSnap.mode);

        if (!rawPackSnap.hasPersona || (rawPackSnap.persona !== 'faceless_hand' && rawPackSnap.persona !== 'ugc_creator')) {
          return reject('Packの必須フィールド persona が欠落または不正です');
        }
        const packPersona = String(rawPackSnap.persona);

        if (!rawPackSnap.hasOffer || (rawPackSnap.offer !== 'none' && rawPackSnap.offer !== 'verified_sale')) {
          return reject('Packの必須フィールド offer が欠落または不正です');
        }
        const packOffer = String(rawPackSnap.offer);
        if (!rawPackSnap.hasVoTxt || typeof rawPackSnap.verified_offer_text !== 'string') {
          return reject('Packの必須フィールド verified_offer_text が欠落または文字列ではありません');
        }
        const rawPackVo = rawPackSnap.verified_offer_text.trim();
        let packOfferTxt = '';
        if (packOffer === 'none') {
          if (rawPackVo !== '') return reject('offer=none のPackに verified_offer_text が設定されています');
        } else {
          if (!rawPackVo || !isVerifiedOfferGrounded(rawPackVo, cleanSnips, BUILTIN_MAP[builtinProbe] ? builtinProbe : '', banned, targetProdCtx)) {
            return reject('offer=verified_sale の verified_offer_text が根拠原文で確認できません');
          }
          if (vOffer && rawPackVo !== vOffer) return reject('Packの verified_offer_text が confirmed_facts と一致しません');
          packOfferTxt = rawPackVo;
        }

        if (!rawPackSnap.hasRev || typeof rawPackSnap.learning_revision !== 'number' || !Number.isInteger(rawPackSnap.learning_revision) || rawPackSnap.learning_revision < 1) {
          return reject('Packの必須フィールド learning_revision が欠落または正の整数ではありません');
        }
        const revInt = rawPackSnap.learning_revision;

        if (!rawPackSnap.hasSelEp || !isPlainObject(rawPackSnap.selected_episode)) {
          return reject('Packの必須フィールド selected_episode が欠落しています');
        }
        const selEpIn = rawPackSnap.selected_episode;
        const packAngleId = String(selEpIn.angle_id || '');
        if (!packAngleId || !validatedEps[packAngleId] || selEpIn.evidence_backed !== true) {
          return reject('Packの selected_episode が検証済エピソードと一致しません');
        }
        const valEpRef = validatedEps[packAngleId];
        for (const mk of ['title', 'demand_vs', 'scene_summary', 'benefit_core']) {
          if (String(selEpIn[mk] || '') !== String(valEpRef[mk] || '')) {
            return reject('Packの selected_episode.' + mk + ' が検証済エピソードと一致しません（改ざん検出）');
          }
        }

        if (isApiBundle) {
          if (!rawPackSnap.hasEpAngle || rawPackSnap.episode_angle !== packAngleId) {
            return reject('APIバンドルの必須フィールド episode_angle が欠落または selected_episode と不一致です');
          }
          if (!rawPackSnap.hasAudit18 || rawPackSnap.deliverable_audit_18pt !== '18/18') {
            return reject('APIバンドルの必須フィールド deliverable_audit_18pt が 18/18 ではありません');
          }
        }

        if (isPromptPack) {
          if (!rawPackSnap.hasAngleObj || !isPlainObject(rawPackSnap.angle) || rawPackSnap.angle.id !== packAngleId) {
            return reject('Packの必須フィールド angle が欠落または選択エピソードと不一致です');
          }
          const aud18 = rawPackSnap.deliverable_audit_18pt;
          if (!rawPackSnap.hasAudit18 || !isPlainObject(aud18) || aud18.audit_pass !== true || aud18.evidence_backed !== true || aud18.score !== '18/18') {
            return reject('Packの必須フィールド deliverable_audit_18pt が欠落または合格状態ではありません');
          }
          const pAudIn = rawPackSnap.prompt_quality_audit;
          if (!rawPackSnap.hasPAud || !isPlainObject(pAudIn) || pAudIn.audit_pass !== true || pAudIn.score !== '10/10') {
            return reject('Packの必須フィールド prompt_quality_audit が欠落または合格状態ではありません');
          }
          const sAudIn = rawPackSnap.script_quality_audit;
          if (!rawPackSnap.hasSAud || !isPlainObject(sAudIn) || sAudIn.audit_pass !== true || sAudIn.score !== '8/8') {
            return reject('Packの必須フィールド script_quality_audit が欠落または合格状態ではありません');
          }
          if (!rawPackSnap.hasPackSha || typeof rawPackSnap.pack_sha256 !== 'string' || !/^[0-9a-f]{64}$/.test(rawPackSnap.pack_sha256)) {
            return reject('Packの必須フィールド pack_sha256 が欠落または形式不正です');
          }
        }

        if (!rawPackSnap.hasLearned || !isPlainObject(rawPackSnap.learned_state_applied)) {
          return reject('Packの必須フィールド learned_state_applied が欠落しています');
        }
        const learnedIn = rawPackSnap.learned_state_applied;
        if (!Array.isArray(learnedIn.active_repair_ids) || learnedIn.active_repair_ids.some((x) => typeof x !== 'string' || !OPS[x])) {
          return reject('learned_state_applied.active_repair_ids が欠落または未定義の修復IDを含んでいます');
        }
        const activeRepIds = [...learnedIn.active_repair_ids];
        if (typeof learnedIn.chars_per_sec_cap !== 'number' || Number.isNaN(learnedIn.chars_per_sec_cap) || learnedIn.chars_per_sec_cap < 6.2 || learnedIn.chars_per_sec_cap > 9.2) {
          return reject('learned_state_applied.chars_per_sec_cap が欠落または許容範囲外です');
        }
        const cpsCapVal = Number(learnedIn.chars_per_sec_cap.toFixed(2));
        if (Array.isArray(learnedIn.winning_exemplars_matched) && learnedIn.winning_exemplars_matched.length > 0) {
          return reject('外部取込Packに未検証の winning_exemplars_matched パッチを含めることはできません');
        }

        const canonPack = buildCanonicalPackPromptsForValidation(
          obj,
          valEpRef,
          packAngleId,
          packMode,
          packPersona,
          packOffer,
          packOfferTxt,
          activeRepIds,
          cpsCapVal,
          revInt
        );
        if (typeof learnedIn.max_shots_per_clip !== 'number' || !Number.isInteger(learnedIn.max_shots_per_clip) || learnedIn.max_shots_per_clip !== canonPack.nShotsClip) {
          return reject('learned_state_applied.max_shots_per_clip が正規値と一致しません');
        }
        if (Object.prototype.hasOwnProperty.call(learnedIn, 'image2_patches') && canonicalJsonStr(learnedIn.image2_patches) !== canonicalJsonStr(canonPack.imgPatches)) {
          return reject('learned_state_applied.image2_patches が正規オペレータ定義と一致しません');
        }
        if (Object.prototype.hasOwnProperty.call(learnedIn, 'video2_patches') && canonicalJsonStr(learnedIn.video2_patches) !== canonicalJsonStr(canonPack.vidPatches)) {
          return reject('learned_state_applied.video2_patches が正規オペレータ定義と一致しません');
        }

        if (!rawPackSnap.hasCopy || !isPlainObject(rawPackSnap.tiktok_post_copy)) {
          return reject('Packの必須フィールド tiktok_post_copy が欠落しています');
        }
        const copyIn = rawPackSnap.tiktok_post_copy;
        if (!Array.isArray(copyIn.spoken_lines) || canonicalJsonStr(copyIn.spoken_lines) !== canonicalJsonStr(canonPack.dialogues)) {
          return reject('tiktok_post_copy.spoken_lines が欠落または正規台詞と一致しません（改ざん検出）');
        }
        if (typeof copyIn.caption !== 'string' || copyIn.caption !== canonPack.captionLine || OFFER_RE.test(copyIn.caption) || PHARMA_RE.test(copyIn.caption)) {
          return reject('tiktok_post_copy.caption が欠落または正規キャプションと一致しません（改ざん検出）');
        }
        if (isPromptPack || Object.prototype.hasOwnProperty.call(copyIn, 'telop_suggestions')) {
          if (!Object.prototype.hasOwnProperty.call(copyIn, 'telop_suggestions') || canonicalJsonStr(copyIn.telop_suggestions) !== canonicalJsonStr(canonPack.telops)) {
            return reject('tiktok_post_copy.telop_suggestions が欠落または正規テロップと一致しません（改ざん検出）');
          }
        }

        if (isPromptPack) {
          const expTotDur = packMode === 'fast_1clip' ? 16 : 18;
          const expTotShots = packMode === 'fast_1clip' ? 4 : (3 * canonPack.nShotsClip);
          if (!rawPackSnap.hasTotDur || typeof rawPackSnap.total_duration_sec !== 'number' || !Number.isInteger(rawPackSnap.total_duration_sec) || rawPackSnap.total_duration_sec !== expTotDur) {
            return reject('Packの必須フィールド total_duration_sec が欠落または正規尺と一致しません');
          }
          if (!rawPackSnap.hasTotShots || typeof rawPackSnap.total_visual_shots !== 'number' || !Number.isInteger(rawPackSnap.total_visual_shots) || rawPackSnap.total_visual_shots !== expTotShots) {
            return reject('Packの必須フィールド total_visual_shots が欠落または正規カット数と一致しません');
          }
          if (!rawPackSnap.hasTotChars || typeof rawPackSnap.total_spoken_chars !== 'number' || !Number.isInteger(rawPackSnap.total_spoken_chars) || rawPackSnap.total_spoken_chars !== canonPack.totalChars) {
            return reject('Packの必須フィールド total_spoken_chars が欠落または正規文字数と一致しません');
          }
          const tcps = rawPackSnap.target_chars_per_sec;
          const expTcps = pyRound(canonPack.totalChars / expTotDur, 2);
          if (!rawPackSnap.hasTargetCps || typeof tcps !== 'number' || Number.isNaN(tcps) || Math.abs(tcps - expTcps) > 0.01) {
            return reject('Packの必須フィールド target_chars_per_sec が欠落または正規値と一致しません');
          }
        }
        if (isApiBundle) {
          const mcps = rawPackSnap.max_shot_chars_per_sec;
          if (!rawPackSnap.hasMaxCps || typeof mcps !== 'number' || Number.isNaN(mcps) || Math.abs(mcps - canonPack.maxShotCps) > 0.01) {
            return reject('APIバンドルの必須フィールド max_shot_chars_per_sec が欠落または正規値と一致しません');
          }
        }

        const expClipLen = packMode === 'fast_1clip' ? 1 : 3;

        if (inKfs !== null) {
          if (!Array.isArray(inKfs) || inKfs.length !== 3) return reject('muse_image_2_keyframes の件数が不正です');
          for (let ik = 0; ik < 3; ik++) {
            const kItem = inKfs[ik];
            const ck = canonPack.keyframes[ik];
            if (
              !isPlainObject(kItem)
              || kItem.id !== ck.id
              || kItem.model !== 'muse-image-2'
              || kItem.aspect_ratio !== '9:16'
              || kItem.resolution !== '2k'
              || canonicalJsonStr(kItem.reference_inputs) !== canonicalJsonStr(keyframeReferenceInputsJs(ck.id))
              || kItem.prompt !== ck.prompt
            ) {
              return reject('muse_image_2_keyframes[' + ik + '] の必須属性またはプロンプトが正規定義と一致しません（改ざん検出）');
            }
          }
        }
        if (inImgReqs !== null) {
          if (!Array.isArray(inImgReqs) || inImgReqs.length !== 3) return reject('muse_image_2_requests の件数が不正です');
          for (let ik = 0; ik < 3; ik++) {
            const irItem = inImgReqs[ik];
            const ck = canonPack.keyframes[ik];
            if (
              !isPlainObject(irItem)
              || irItem.id !== ck.id
              || irItem.model !== 'muse-image-2'
              || irItem.aspect_ratio !== '9:16'
              || irItem.resolution !== '2k'
              || canonicalJsonStr(irItem.reference_images) !== canonicalJsonStr(keyframeReferenceInputsJs(ck.id).map((r) => r.split(' ')[0]))
              || irItem.prompt !== ck.prompt
            ) {
              return reject('muse_image_2_requests[' + ik + '] の必須属性・参照画像・プロンプトが正規定義と一致しません（改ざん検出）');
            }
          }
        }
        if (inClips !== null) {
          if (!Array.isArray(inClips) || inClips.length !== expClipLen) return reject('muse_video_2_clips の件数が不正です');
          for (let i = 0; i < expClipLen; i++) {
            const cItem = inClips[i];
            if (!isPlainObject(cItem)) return reject('muse_video_2_clips の要素形式が不正です');
            const ccPy = canonPack.clipsPy[i];
            const ccWeb = canonPack.clipsWeb[i];
            if (
              cItem.id !== ccPy.id
              || (cItem.title !== ccPy.title && cItem.title !== ccWeb.title)
              || cItem.model !== 'muse-video-2'
              || cItem.conditioning_mode !== 'reference_images'
              || !Object.prototype.hasOwnProperty.call(cItem, 'duration')
              || typeof cItem.duration !== 'number'
              || !Number.isInteger(cItem.duration)
              || cItem.duration !== ccPy.duration
              || cItem.aspect_ratio !== '9:16'
              || cItem.resolution !== '720p'
              || !Object.prototype.hasOwnProperty.call(cItem, 'reference_inputs')
              || canonicalJsonStr(cItem.reference_inputs) !== canonicalJsonStr(ccPy.refs)
            ) {
              return reject('muse_video_2_clips[' + i + '] の必須属性（duration / reference_inputs / model / resolution 等）が欠落または改ざんされています');
            }
            if (!Object.prototype.hasOwnProperty.call(cItem, 'spoken_japanese') || cItem.spoken_japanese !== canonPack.spokenList[i]) {
              return reject('muse_video_2_clips[' + i + '].spoken_japanese が欠落または正規台詞と一致しません');
            }
            if (!Object.prototype.hasOwnProperty.call(cItem, 'timed_shots') || canonicalJsonStr(cItem.timed_shots) !== canonicalJsonStr(canonPack.timedList[i])) {
              return reject('muse_video_2_clips[' + i + '].timed_shots が欠落または正規ショット割当と一致しません');
            }
            if (cItem.prompt !== ccPy.prompt && cItem.prompt !== ccWeb.prompt) {
              return reject('muse_video_2_clips[' + i + '].prompt が根拠原文から生成される正規映像指示と一致しません（改ざん検出）');
            }
          }
        }
        if (inVidReqs !== null) {
          if (!Array.isArray(inVidReqs) || inVidReqs.length !== expClipLen) return reject('muse_video_2_requests の件数が不正です');
          for (let i = 0; i < expClipLen; i++) {
            const rItem = inVidReqs[i];
            if (!isPlainObject(rItem)) return reject('muse_video_2_requests の要素形式が不正です');
            const ccPy = canonPack.clipsPy[i];
            const ccWeb = canonPack.clipsWeb[i];
            if (
              rItem.id !== ccPy.id
              || rItem.model !== 'muse-video-2'
              || rItem.conditioning_mode !== 'reference_images'
              || !Object.prototype.hasOwnProperty.call(rItem, 'duration')
              || typeof rItem.duration !== 'number'
              || !Number.isInteger(rItem.duration)
              || rItem.duration !== ccPy.duration
              || rItem.aspect_ratio !== '9:16'
              || rItem.resolution !== '720p'
              || !Object.prototype.hasOwnProperty.call(rItem, 'reference_image_urls')
              || canonicalJsonStr(rItem.reference_image_urls) !== canonicalJsonStr(ccPy.refs)
            ) {
              return reject('muse_video_2_requests[' + i + '] の必須属性（duration / reference_image_urls / model 等）が欠落または改ざんされています');
            }
            if (rItem.prompt !== ccPy.prompt && rItem.prompt !== ccWeb.prompt) {
              return reject('muse_video_2_requests[' + i + '].prompt が正規映像指示と一致しません（改ざん検出）');
            }
          }
        }
        if (inMaster !== null) {
          if (typeof inMaster !== 'string' || (inMaster !== canonPack.masterPy && inMaster !== canonPack.masterWeb)) {
            return reject('muse_chat_one_paste_prompt が正規マスタープロンプトと一致しません（改ざん検出）');
          }
        }
      }

      for (const [aidChk, epChk] of Object.entries(validatedEps)) {
        const chkOffer = (aidChk === 'sale_urgency' && vOffer) ? 'verified_sale' : 'none';
        const canonChk = buildCanonicalPackPromptsForValidation(obj, epChk, aidChk, 'pro_3clip', 'faceless_hand', chkOffer, chkOffer === 'verified_sale' ? vOffer : '', [], 8.6, 1);
        const allChkTxt = canonChk.keyframes.map((k) => k.prompt).join(' ') + ' ' + canonChk.clipsWeb.map((c) => c.prompt).join(' ');
        const contOk = canonChk.forbiddenWords.every((fw) => !new RegExp('\\\\b' + fw + '\\\\b', 'i').test(allChkTxt));
        const eveOk = canonChk.isEveningMode ? !/\\b(?:daylight|sunlit|morning\\s+window|morning\\s+light|morning\\s+room|8:00\\s*am)\\b/i.test(allChkTxt) : true;
        let paceOk = true;
        for (const c of canonChk.clipsWeb) {
          for (const st of c.timedShots) {
            if (/^[、。！？!?]/.test(st.clause || '') || st.cps > 8.6) paceOk = false;
          }
        }
        if (!contOk || !eveOk || !paceOk) return reject('再コンパイル時プロンプト10原則監査NG(' + aidChk + ')');
        const rVis = verifyVisualPromptsConsistentWithEvidence(allChkTxt, cleanSnips, mechId, targetProdCtx);
        if (!rVis.ok) return reject('再コンパイル時映像・根拠不整合(' + aidChk + '): ' + rVis.err);
      }

      obj.readiness = 'ready';
      return { ok: true, err: '', rec: obj };
    }

    function buildCaseFromResearch(productInput, url, rawText, fetchedMarkdown, fetchErr) {
      const pIn = preprocessMultilineSpecBodyJs(scrubUrlsFromRawText(String(productInput || ''))).replace(/[\\r\\n\\u2028\\u2029\\v\\f\\t]+/g, ' ').trim();
      const uRaw = String(url || '').trim();
      const rIn = String(rawText || '').trim();
      if (!pIn && !uRaw && !rIn) throw new Error('商品名、公開URL、または商品説明テキストのいずれかを入力してください。');
      const safeCheck = uRaw ? isSafePublicUrl(uRaw) : { ok: false, err: '' };
      const safeUrl = safeCheck.ok ? uRaw : '';

      const cleanedRaw = stripEcNavNoise(rIn);
      const cleanedBody = stripEcNavNoise(fetchedMarkdown || '');
      if (!pIn && !cleanedRaw && !fetchedMarkdown) {
        throw new Error((fetchErr || safeCheck.err || (rIn ? 'URL文字列のみでは商品を特定できません' : 'URLから商品情報を取得できませんでした')) + '。商品名または商品文を添えてください。');
      }

      const fetchedTitle = scrubUrlsFromRawText(((fetchedMarkdown || '').match(/^Title:\\s*(.+)$/m) || [])[1] || '').trim();
      const rawFirstLine = (!pIn && !fetchedTitle && cleanedRaw) ? (scrubUrlsFromRawText(rIn).split(/\\r?\\n/).map((x) => x.trim()).find((x) => x.length >= 2) || '') : '';
      const titleSeed = pIn || fetchedTitle || rawFirstLine;
      if (!titleSeed) throw new Error('商品名を特定できませんでした。商品名を入力してください。');

      const cleaned = cleanEcProductTitle(titleSeed);
      let brand = cleaned.brand;
      if (!brand && fetchedTitle) brand = cleanEcProductTitle(fetchedTitle).brand;
      const spoken = cleaned.spoken;
      const formalInitial = cleaned.formal;
      const hasCustomInput = Boolean(cleanedRaw || fetchedMarkdown || uRaw);
      const builtinProbe = probeBuiltinFlagshipId(spoken, brand, formalInitial);

      const evPool = [cleanedRaw, cleanedBody].filter(Boolean).join('\\n').trim();
      const initTitleCtx = ((brand || '') + ' ' + formalInitial).trim();
      const initSpecBlob = evPool ? (titleSeed + '\\n' + evPool) : titleSeed;
      const exInitial = extractPriceAndSpecs(initSpecBlob, initTitleCtx);
      let price = exInitial.price;
      const capRaw = exInitial.cap;
      const hasInitCapConflict = Boolean(exInitial.hasCapConflict);
      const headInitCap = exInitial.headOnlyCap || '未確認';
      const tax = classifyProductTaxonomy(titleSeed + ' ' + formalInitial, evPool);

      if (BUILTIN_MAP[builtinProbe]) {
        const capForBuiltin = (hasInitCapConflict && headInitCap !== '未確認') ? headInitCap : capRaw;
        const confErr = checkBuiltinSpecConflict(builtinProbe, BUILTIN_MAP[builtinProbe], brand, titleSeed, evPool, tax, capForBuiltin, tax.identityConfident ? tax.legalClass : '');
        if (confErr) throw new Error('[BUILTIN_SPEC_CONFLICT] ' + confErr);
      }

      // Preserve primary verified builtin case when user enters bare canonical alias with no conflicting specs and no custom text/URL
      if (BUILTIN_MAP[builtinProbe] && !hasCustomInput) {
        return JSON.parse(JSON.stringify(BUILTIN_MAP[builtinProbe]));
      }

      let cap = filterCapDispByMechanicsJs(capRaw, tax.identityConfident ? tax.mechId : '');
      let formal = enrichFormalNameWithSkuVariants(formalInitial, evPool, cap);
      let caseId = computeSkuCaseId(spoken, brand, formal, !hasCustomInput);
      const cleanedForSrcCnt = cleanedRaw ? cleanedRaw.replace(new RegExp(EC_SPAM_RE.source, 'g'), ' ').replace(/[ \\t]{2,}/g, ' ').trim() : '';
      const safeSources = [safeUrl, cleanedForSrcCnt ? ('原文(' + cleanedForSrcCnt.length + '字)') : ''].filter(Boolean);
      if (!safeSources.length) safeSources.push('商品名のみ');

      if (!tax.identityConfident) {
        const st = (uRaw && !pIn) ? 'needs_identity' : 'needs_evidence';
        return {
          case_id: caseId,
          readiness: st,
          product: spoken,
          formal_name: formal,
          brand,
          category_label: '未特定（商品種別または特徴1行の追加が必要）',
          legal_class: 'unknown',
          proof_profile: 'skincare_serum',
          container_mechanics: 'unknown',
          recommended_angle: 'skeptic_flip',
          research_provenance: {
            status: st,
            status_label: '要追加情報（捏造防止のため生成ロック中）',
            researched_at: new Date().toISOString().slice(0, 16).replace('T', ' '),
            sources: safeSources,
            evidence_snippets: ['商品名またはURLから商品種別を特定できなかったため、勝手な台本の捏造を停止しています。商品特徴を1行足すか「Muse Web検索で深掘り」を使ってください。'],
          },
          confirmed_facts: { price_display: '未確認（本文使用禁止）', capacity_display: cap, appearance_note: '未特定', verified_offer_text: '' },
          ng_boundaries: { banned_terms: ['治る', '消える', '絶対', '必ず', '第1位'], caution_note: '商品種別と根拠が確定するまで台本・映像プロンプトの本番出力はロックされています。' },
          buying_objections: [],
          episodes: {},
        };
      }

      const legalObj = RBRAIN.legal_classes[tax.legalClass];
      const mechObj = RBRAIN.container_mechanics[tax.mechId];
      const fullName = (brand && !spoken.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + spoken) : spoken;
      const ev = analyzeEvidencePolarityAndEpisodes(evPool, spoken, fullName, tax.mechId, mechObj.label, tax.isBundle, initTitleCtx);
      const bannedTerms = [...legalObj.banned_terms];
      if (/1位|No\\.1|ナンバーワン/i.test(titleSeed + '\\n' + evPool)) {
        for (const rk of ['第1位', 'ランキング1位', 'No.1']) if (!bannedTerms.includes(rk)) bannedTerms.push(rk);
      }
      const handMap = { male_hand: "an adult Japanese man's clean hand", pet_owner: "a pet owner's clean hand", neutral_hand: 'a clean natural Japanese hand' };
      const visOverrides = Object.assign({ hand_actor: handMap[tax.targetActor] || 'a clean natural Japanese hand' }, ev.visOv);

      const cautionNoteMerged = [legalObj.default_caution, ...ev.cautions].join(' ');
      const cautionBlobGate = ev.snippets.join('。\\n') + '。\\n' + cautionNoteMerged;
      const episodes = {};
      for (const [aid, ce] of Object.entries(ev.customEps)) {
        if (ev.contraindicated.has(aid) && !ce.evidence_backed) continue;
        const candLines = ce.lines_3clip.map((ln) => compressToBudget(ln, 38));
        const gRes = verifyEpisodeGroundedInSnippets(
          candLines,
          ev.snippets,
          spoken,
          brand,
          formal,
          cautionBlobGate,
          legalObj.label + ' / ' + mechObj.label.split('（')[0],
          ce,
          '',
          false,
          null,
          tax.mechId
        );
        if (!gRes.ok) continue;
        episodes[aid] = Object.assign({}, ce, {
          evidence_backed: true,
          lines_3clip: candLines,
        });
      }

      // Gate 2: Require genuine SKU evidence & verified round-trip entailment!
      if (hasInitCapConflict || !ev.hasEvidence || ev.prohibOnly || !Object.keys(episodes).length) {
        const holdReason = hasInitCapConflict
          ? '商品名（タイトル）の容量表記と商品説明文の本品内容量が食い違っているため、誤った規格での出力を防止し保留しています。'
          : ((ev.prohibOnly || ev.hasEvidence)
            ? '禁止事項・否定条件・未確認記述・苦情、または容量/容器のみの記述で肯定的な使用根拠が未確認のため、未確認の台本を捏造せず保留しています。'
            : ((uRaw && !fetchedMarkdown)
              ? ('URL読取未完了（' + (fetchErr || safeCheck.err || '取得不可') + '）かつ商品説明文が未入力のため、未確認の仕様・体験を捏造しないよう保留しています。')
              : '商品名のみ（またはECナビ文字列のみ）で具体的特徴・口コミ根拠が未入力のため、未確認の台本を出力せず保留しています。商品説明・口コミを1行以上足すか Muse Web検索JSONを取り込んでください。'));
        return {
          case_id: caseId,
          sku_key: ((brand || '') + '::' + formal + '::' + (cap || '未確認')).toLowerCase(),
          readiness: 'needs_evidence',
          product: spoken,
          formal_name: formal,
          brand,
          category_label: legalObj.label + ' / ' + mechObj.label.split('（')[0],
          legal_class: tax.legalClass,
          proof_profile: tax.proofProfile,
          container_mechanics: tax.mechId,
          rinse_mode: tax.rinseMode,
          target_actor: tax.targetActor,
          recommended_angle: 'skeptic_flip',
          visual_overrides: visOverrides,
          keyframe_overrides: ev.kfOv || {},
          research_provenance: {
            status: 'needs_evidence',
            status_label: '要根拠追加（未確認スペック捏造防止のため出力ロック中）',
            researched_at: new Date().toISOString().slice(0, 16).replace('T', ' '),
            sources: safeSources,
            evidence_snippets: ev.snippets.concat([holdReason]),
          },
          confirmed_facts: { price_display: price, capacity_display: cap, appearance_note: mechObj.label, verified_offer_text: '' },
          ng_boundaries: { banned_terms: bannedTerms, caution_note: cautionNoteMerged },
          buying_objections: mechObj.buying_objections,
          episodes: {},
        };
      }

      const recAngle = (ev.recAngle && episodes[ev.recAngle]) ? ev.recAngle : Object.keys(episodes)[0];
      let st = 'text_researched';
      let stLabel = '商品説明・口コミ原文リサーチ済';
      if (fetchedMarkdown && cleanedRaw) { st = 'url_and_reviews_researched'; stLabel = 'URL＋原文リサーチ済'; }
      else if (fetchedMarkdown) { st = 'url_researched'; stLabel = 'URL自動リサーチ済'; }

      const verifiedSnipsList = ev.snippets.map((sn) => stripSnippetLabelPrefix(sn)).filter(Boolean);
      const verifiedSnipsRaw = verifiedSnipsList.join('\\n');
      const snipsEx = extractPriceAndSpecs(formalInitial + '\\n' + verifiedSnipsRaw, initTitleCtx);
      price = snipsEx.price;
      cap = filterCapDispByMechanicsJs(snipsEx.cap, tax.mechId);
      formal = enrichFormalNameWithSkuVariants(formalInitial, verifiedSnipsRaw, cap);
      caseId = computeSkuCaseId(spoken, brand, formal, !hasCustomInput);

      const bsSents = [];
      for (const snItem of verifiedSnipsList) {
        const candBs = bsSents.concat([snItem]).join('。') + '。';
        if (candBs.length <= 180) bsSents.push(snItem);
        else break;
      }
      const autoBackingSpecs = bsSents.length ? (bsSents.join('。') + '。') : '未確認（仕様暗唱禁止）';

      const builtRec = {
        case_id: caseId,
        sku_key: ((brand || '') + '::' + formal + '::' + (cap || '未確認')).toLowerCase(),
        readiness: 'ready',
        product: spoken,
        formal_name: formal,
        brand,
        category_label: legalObj.label + ' / ' + mechObj.label.split('（')[0],
        legal_class: tax.legalClass,
        proof_profile: tax.proofProfile,
        container_mechanics: tax.mechId,
        rinse_mode: tax.rinseMode,
        target_actor: tax.targetActor,
        is_bundle_set: Boolean(tax.isBundle),
        recommended_angle: recAngle,
        visual_overrides: visOverrides,
        keyframe_overrides: ev.kfOv || {},
        shot_overrides: ev.shotOv,
        lighting_override: ev.lightOv,
        research_provenance: {
          status: st,
          status_label: stLabel,
          researched_at: new Date().toISOString().slice(0, 16).replace('T', ' '),
          sources: safeSources,
          evidence_snippets: ev.snippets,
        },
        confirmed_facts: {
          price_display: price,
          capacity_display: cap,
          appearance_note: mechObj.label,
          verified_offer_text: '',
          backing_specs: autoBackingSpecs,
        },
        ng_boundaries: {
          banned_terms: bannedTerms,
          caution_note: [legalObj.default_caution, ...ev.cautions].join(' '),
        },
        buying_objections: mechObj.buying_objections,
        episodes,
      };
      let selfChk = validateImportedCase(builtRec);
      if (!selfChk.ok && builtRec.confirmed_facts.backing_specs !== '未確認（仕様暗唱禁止）') {
        builtRec.confirmed_facts.backing_specs = '未確認（仕様暗唱禁止）';
        selfChk = validateImportedCase(builtRec);
      }
      if (!selfChk.ok) {
        builtRec.readiness = 'needs_evidence';
        builtRec.episodes = {};
        delete builtRec.shot_overrides;
        delete builtRec.lighting_override;
        builtRec.research_provenance.status = 'needs_evidence';
        builtRec.research_provenance.status_label = '要根拠追加（自己再取込整合性チェックで保留中）';
        builtRec.research_provenance.evidence_snippets = ev.snippets.concat(['仕様・容量整合性チェックにより保留しています（' + selfChk.err + '）。']);
      }
      return builtRec;
    }

    // =========================================================================
    // CLAUSE-SAFE SPLITTER & PROPORTIONAL DURATION ALLOCATOR + 18-PT AUDITOR
    // =========================================================================
    function countJpChars(s) {
      return String(s || '').replace(/[\\s、。！？!?「」『』（）()・…]+/g, '').length;
    }

    function compressToBudget(line, maxChars) {
      if (countJpChars(line) <= maxChars) return line;
      let t = line;
      const pairs = [
        ['思ってたんだけど、', '思ってたけど、'],
        ['迷ってたんだけど、', '迷ってたけど、'],
        ['避けてたんだけど、', '避けてたけど、'],
        ['なっちゃうよね。', 'なるよね。'],
        ['なんだよね。', 'なんだ。'],
        ['ちゃったんだよね。', 'ちゃった。'],
        ['左下のカートから見てみて。', '左下から見てみて。'],
        ['左下のカートからチェックしてみて。', '左下から見てみて。'],
        ['左下のカートから値段を見てみて。', '左下から値段を見てみて。'],
        ['一番気になるところだよね。', '気になるよね。'],
        ['気になりやすいよね。', '気になるよね。'],
        ['から使いやすい。', '。'],
        ['ほんと助かる。', '助かる。'],
        ['正直、', ''],
        ['ほんとに', ''],
        ['やっぱり', ''],
        ['バタバタする', '忙しい'],
        ['フローリング', '床'],
      ];
      for (const [a, b] of pairs) {
        if (countJpChars(t) <= maxChars) break;
        t = t.replace(a, b);
      }
      return t;
    }

    function splitIntoNaturalClauses(line, maxClauses) {
      const s = String(line || '').replace(/\\s+/g, ' ').trim();
      if (!s || maxClauses <= 1) return [s];
      const primary = s.split(/(?<=[。！？!?、])/).map((x) => x.trim()).filter(Boolean);
      if (primary.length >= 2 && countJpChars(primary[0]) <= 3) {
        primary[0] = primary[0] + primary[1];
        primary.splice(1, 1);
      }
      const totalCh = countJpChars(s);
      const splitThresh = (totalCh >= 36 && maxClauses >= 3) ? 16 : 23;
      const conjRe = /^(.{7,}?(?:たんだけど|なんだけど|だけど|けれど|たけど|るけど|いけど|たから|るから|いから|だから|ますから|たのに|るのに|いのに|なのに|だけで|くても|ても|たら))(?![っーたてでだきこ思言もはがをにへのとや、。！？!?]|から|まで|だけ|ほど|くらい|ぐらい|あげ|揚げ)(.{7,})$/;
      let expanded = [];
      for (let idxP = 0; idxP < primary.length; idxP++) {
        const chunk = primary[idxP];
        const remainingAfter = primary.length - idxP - 1;
        if (countJpChars(chunk) > splitThresh && (expanded.length + remainingAfter) < maxClauses) {
          const m = chunk.match(conjRe);
          if (m && !(/[A-Za-z0-9.\\-]$/.test(m[1]) && /^[A-Za-z0-9.\\-]/.test(m[2]))) {
            expanded.push(m[1].replace(/^[、\\s]+|[、\\s]+$/g, ''));
            expanded.push(m[2].replace(/^[、\\s]+|[、\\s]+$/g, ''));
            continue;
          }
        }
        expanded.push(chunk);
      }
      expanded = expanded.map((c) => c.replace(/^[、。！？!?\\s]+/, '').trim()).filter(Boolean);
      if (!expanded.length) return [''];
      while (expanded.length > maxClauses) {
        let bestI = 0;
        let bestLen = 1e9;
        for (let i = 0; i < expanded.length - 1; i++) {
          const comb = countJpChars(expanded[i]) + countJpChars(expanded[i + 1]);
          if (comb < bestLen) { bestLen = comb; bestI = i; }
        }
        const sep = /[、。！？!?]$/.test(expanded[bestI]) ? '' : '、';
        expanded[bestI] = expanded[bestI] + sep + expanded[bestI + 1];
        expanded.splice(bestI + 1, 1);
      }
      return expanded;
    }

    const _ROUND_BUF = new ArrayBuffer(8);
    const _ROUND_DV = new DataView(_ROUND_BUF);
    function pyRound(val, ndigits = 1) {
      if (!Number.isFinite(val) || val === 0) return 0;
      const sign = val < 0 ? -1 : 1;
      const x = Math.abs(val);
      _ROUND_DV.setFloat64(0, x, false);
      const hi = _ROUND_DV.getUint32(0, false);
      const lo = _ROUND_DV.getUint32(4, false);
      const expBits = (hi >>> 20) & 0x7ff;
      let mant = (BigInt(hi & 0xfffff) << 32n) | BigInt(lo);
      let exp2;
      if (expBits === 0) {
        exp2 = -1074;
      } else {
        mant |= (1n << 52n);
        exp2 = expBits - 1075;
      }
      const pow10 = 10n ** BigInt(ndigits);
      let num = mant * pow10;
      let den = 1n;
      if (exp2 >= 0) num <<= BigInt(exp2);
      else den <<= BigInt(-exp2);
      const q = num / den;
      const r = num % den;
      const twiceR = r << 1n;
      let resInt;
      if (twiceR > den) resInt = q + 1n;
      else if (twiceR < den) resInt = q;
      else resInt = (q & 1n) === 0n ? q : (q + 1n);
      return sign * (Number(resInt) / Math.pow(10, ndigits));
    }

    function allocateTimedShots(rawShots, dlgLine, nShots, clipDur, cpsCap, silentTail = false) {
      const active = rawShots.slice(0, nShots);
      const m = active.length;
      let clauses;
      if (silentTail && m >= 2 && countJpChars(dlgLine) <= (clipDur - 1.2) * cpsCap) {
        clauses = splitIntoNaturalClauses(dlgLine, m - 1);
        while (clauses.length < m - 1) clauses.push('');
        clauses = clauses.slice(0, m - 1).concat(['']);
      } else {
        clauses = splitIntoNaturalClauses(dlgLine, m);
      }
      while (clauses.length < m) clauses.push('');
      const minSpoken = 1.1;
      const minSilent = 1.0;
      const safeCps = Math.max(5.6, cpsCap - 0.5);
      const chCounts = clauses.map((c) => countJpChars(c));
      const reqs = chCounts.map((ch) => ch > 0 ? Math.max(minSpoken, pyRound(Math.ceil((ch / safeCps) * 10) / 10, 1)) : minSilent);
      const totalReq = reqs.reduce((a, b) => a + b, 0);
      let durs;
      if (totalReq <= clipDur) {
        const rem = pyRound(clipDur - totalReq, 2);
        const weights = chCounts.map((ch, idx) => ch === 0 ? 1.0 : (idx < m - 1 ? (ch + 4) : (ch + 5.5)));
        const wSum = weights.reduce((a, b) => a + b, 0) || 1;
        durs = reqs.map((rq, i) => pyRound(rq + rem * (weights[i] / wSum), 1));
      } else {
        const hardMins = chCounts.map((ch) => ch > 0 ? Math.max(minSpoken, pyRound(Math.ceil((ch / cpsCap) * 10) / 10, 1)) : minSilent);
        const sumHard = hardMins.reduce((a, b) => a + b, 0);
        if (sumHard <= clipDur) {
          const rem = pyRound(clipDur - sumHard, 2);
          const weights = chCounts.map((ch) => ch === 0 ? 0.2 : ch);
          const wSum = weights.reduce((a, b) => a + b, 0) || 1;
          durs = hardMins.map((hm, i) => pyRound(hm + rem * (weights[i] / wSum), 1));
        } else {
          durs = reqs.map((rq) => Math.max(0.9, pyRound(clipDur * (rq / totalReq), 1)));
        }
      }
      const diffTenths = Math.round((clipDur - durs.reduce((a, b) => a + b, 0)) * 10);
      const step = diffTenths > 0 ? 0.1 : -0.1;
      for (let t = 0; t < Math.abs(diffTenths); t++) {
        if (step > 0) {
          let bestIdx = m - 1;
          let bestScore = -1;
          for (let k = 0; k < m; k++) {
            const sc = chCounts[k] > 0 ? (chCounts[k] / durs[k]) : (k === m - 1 ? 0.01 : 0);
            if (sc > bestScore) { bestScore = sc; bestIdx = k; }
          }
          durs[bestIdx] = pyRound(durs[bestIdx] + 0.1, 1);
        } else {
          let pick = -1;
          let lowestCps = 1e9;
          for (let k = 0; k < m; k++) {
            const okSilent = chCounts[k] === 0 && (durs[k] - 0.1 >= minSilent - 1e-6);
            const okSpoken = chCounts[k] > 0 && (durs[k] - 0.1 >= minSpoken - 1e-6) && ((chCounts[k] / (durs[k] - 0.1)) <= cpsCap);
            if (okSilent || okSpoken) {
              const cVal = chCounts[k] > 0 ? (chCounts[k] / durs[k]) : -1;
              if (cVal < lowestCps) { lowestCps = cVal; pick = k; }
            }
          }
          if (pick < 0) pick = m - 1;
          durs[pick] = Math.max(0.8, pyRound(durs[pick] - 0.1, 1));
        }
      }
      let cur = 0;
      return active.map(([cam, act, foley], idx) => {
        const t0 = pyRound(cur, 1);
        const t1 = idx === m - 1 ? pyRound(clipDur, 1) : pyRound(cur + durs[idx], 1);
        const ad = Math.max(0.5, pyRound(t1 - t0, 1));
        const ch = chCounts[idx];
        cur = t1;
        return { index: idx + 1, t0, t1, duration: ad, camera: cam, action: act, foley, clause: clauses[idx], chars: ch, cps: ch > 0 ? pyRound(ch / ad, 2) : 0 };
      });
    }

    // =========================================================================
    // UGC STORYBOARD COMPOSER (script first, visuals follow the script)
    //   Shared dictionary: content/data/ugc_structure_brain.v1.json (mirrors muse_studio.py 1:1)
    // =========================================================================
    function ugcEscRe(s) {
      return String(s).replace(/[.*+?^$()|{}\\[\\]\\\\]/g, '\\\\$&');
    }

    function ugcClaimStringsJs(claim) {
      const out = [];
      for (const grp of ['shots', 'keyframes']) {
        for (const variants of Object.values(claim[grp] || {})) {
          for (const items of Object.values(variants)) {
            for (const x of items) out.push(String(x));
          }
        }
      }
      return out;
    }

    function selectUgcClaimJs(ep, dialogues, mechId, forbiddenWords, ub) {
      const benefit = String(ep.benefit_core || '');
      const line2 = dialogues.length > 1 ? dialogues[1] : '';
      const scene = String(ep.scene_summary || '');
      const fullTxt = [line2, benefit, scene].join(' ');
      for (const src of [line2, benefit, scene]) {
        if (!src) continue;
        for (const cl of ub.claims) {
          if (!cl.mechs.includes(mechId)) continue;
          if (!new RegExp(cl.match_regex).test(src)) continue;
          if (cl.context_regex && !new RegExp(cl.context_regex).test(fullTxt)) continue;
          if (cl.exclude_regex && new RegExp(cl.exclude_regex).test(fullTxt)) continue;
          const blob = ugcClaimStringsJs(cl).join(' ');
          if (forbiddenWords.some((fw) => new RegExp('\\\\b' + ugcEscRe(fw) + '\\\\b', 'i').test(blob))) continue;
          return cl;
        }
      }
      return null;
    }

    function ugcProductTermsJs(caseRec) {
      const out = [];
      const cat = String(caseRec.category_label || '');
      for (const src of [caseRec.product || '', caseRec.brand || '']) {
        for (const tok of String(src).split(/[\s　]+/)) {
          if (tok.length >= 3 && !out.includes(tok) && !cat.includes(tok)) out.push(tok);
        }
      }
      return out;
    }

    function ugcClipClausesJs(line, n, silentTail, cpsCap) {
      let clauses;
      if (silentTail && n >= 2 && countJpChars(line) <= (6.0 - 1.2) * cpsCap) {
        clauses = splitIntoNaturalClauses(line, n - 1);
        while (clauses.length < n - 1) clauses.push('');
        clauses = clauses.slice(0, n - 1).concat(['']);
      } else {
        clauses = splitIntoNaturalClauses(line, n);
      }
      while (clauses.length < n) clauses.push('');
      return clauses;
    }

    function composeUgcStoryboardJs(ep, dialogues, mechId, persona, targetActor, srcClips, nShotsClip, mode, forbiddenWords, ub, cpsCap, productTerms) {
      const variant = persona === 'faceless_hand' ? 'faceless' : 'creator';
      const pt = ub.pronoun_tokens;
      const toks = (targetActor === 'female_hand' || targetActor === 'male_hand') ? pt[targetActor] : pt.default;
      const fill = (s) => String(s).split('{S}').join(toks.S).split('{P}').join(toks.P).split('{O}').join(toks.O);
      const line1 = dialogues.length ? dialogues[0] : '';
      const line2 = dialogues.length > 1 ? dialogues[1] : '';
      let hookMode = 'before';
      if (new RegExp(ub.hook_modes.after_regex).test(line1)) hookMode = 'after';
      else if (new RegExp(ub.hook_modes.reveal_regex).test(line1) && !new RegExp(ub.hook_modes.reveal_exclude_regex).test(line1)) hookMode = 'reveal';
      const claim = selectUgcClaimJs(ep, dialogues, mechId, forbiddenWords, ub);
      const cr = ub.clause_roles;
      let hookFromClaim = Boolean(claim) && hookMode !== 'reveal' && new RegExp(claim.hook_regex).test(line1);
      // 冒頭が「やめた」「休んでた」のように使っていない時の話なら、冒頭も主張の“使う前”の画にする
      if (!hookFromClaim && claim && hookMode === 'before' && claim.shots.HOOK_BEFORE && new RegExp(cr.stop_hook_regex).test(line1) && !new RegExp(cr.stop_hook_exclude_regex).test(line1)) hookFromClaim = true;
      const hookBound = new Set(ub.hook_bound_roles);
      let roleRows;
      if (mode === 'fast_1clip') {
        roleRows = [ub.fast_roles[hookMode].slice()];
      } else {
        const seqKey = nShotsClip <= 2 ? '2' : '3';
        roleRows = ub.role_sequences[hookMode][seqKey].map((r) => r.slice(0, Math.max(1, nShotsClip)));
      }
      const silentIdx = Number(ub.silent_tail_clip_index);
      const silentRow = roleRows[silentIdx] || [];
      const silentPeakClip = (mode !== 'fast_1clip' && roleRows.length > silentIdx && silentRow.length && silentRow[silentRow.length - 1] === 'PROOF_PEAK') ? silentIdx : -1;
      const terms = productTerms.filter((t) => t.length >= 3);
      if (mode !== 'fast_1clip') {
        if (roleRows[0].length > 1 && roleRows[0][1] === 'BEFORE_DETAIL') {
          const cTurn = ugcClipClausesJs(line1, roleRows[0].length, false, cpsCap)[1];
          if (cTurn && (new RegExp(cr.turn_clause_regex).test(cTurn) || terms.some((t) => cTurn.includes(t))) && !new RegExp(cr.turn_exclude_regex).test(cTurn)) roleRows[0][1] = 'TURN_REVEAL';
        }
        if (claim && claim.shots.HOOK_BEFORE && roleRows.length > 1 && roleRows[1].length && roleRows[1][0] === 'CLAIM_TEXTURE') {
          const cAbs = ugcClipClausesJs(line2, roleRows[1].length, silentPeakClip === 1, cpsCap)[0];
          if (cAbs && new RegExp(cr.absence_clause_regex).test(cAbs) && !new RegExp(cr.absence_exclude_regex).test(cAbs)) roleRows[1][0] = 'PROOF_BEFORE';
        }
      }
      const fb = ub.fallback_roles;
      const fbFast = ub.fast_fallback_overrides || {};
      const used = new Set();
      const claimUsed = new Set();
      const clipsOut = [];
      const sourcesOut = [];
      for (const row of roleRows) {
        const shotsRow = [];
        const srcRow = [];
        for (const role of row) {
          let claimRole = role;
          if (role === 'PROOF_BEFORE' && claim) {
            // 冒頭で使った“使う前”の画とできるだけ重ならないようにする
            claimRole = ['HOOK_BEFORE', 'BEFORE_DETAIL'].find((r) => claim.shots[r] && !claimUsed.has(r)) || 'HOOK_BEFORE';
          }
          if (claim && claim.shots[claimRole] && (hookFromClaim || !hookBound.has(role))) {
            claimUsed.add(claimRole);
            const [cam, act, fol] = claim.shots[claimRole][variant];
            shotsRow.push([fill(cam), fill(act), fill(fol)]);
            srcRow.push('claim');
            continue;
          }
          const cands = (mode === 'fast_1clip' && fbFast[role]) ? fbFast[role] : fb[role];
          let pick = null;
          for (const c of cands) {
            if (!used.has(c[0] + ':' + c[1])) { pick = c; break; }
          }
          if (!pick) pick = cands[0];
          used.add(pick[0] + ':' + pick[1]);
          const baseClip = srcClips[pick[0]];
          const sh = baseClip[Math.min(pick[1], baseClip.length - 1)].map((x) => String(x));
          if (role === 'CTA_POINT') sh[1] = sh[1] + ub.cta_point_suffix;
          shotsRow.push(sh);
          srcRow.push('base');
        }
        clipsOut.push(shotsRow);
        sourcesOut.push(srcRow);
      }
      let kf1 = null;
      let kf2 = null;
      if (claim) {
        const kfs = claim.keyframes || {};
        if (hookFromClaim && kfs[hookMode]) kf1 = kfs[hookMode][variant].map((x) => fill(x));
        if (kfs.peak) kf2 = kfs.peak[variant].map((x) => fill(x));
      }
      return {
        hook_mode: hookMode,
        claim_id: claim ? claim.id : '',
        claim_label: claim ? claim.label : '',
        hook_from_claim: hookFromClaim,
        roles: roleRows,
        role_labels: roleRows.map((row, ri) => row.map((r, si) => ((sourcesOut[ri] || [])[si] === 'base' && (ub.fallback_role_labels || {})[r]) ? ub.fallback_role_labels[r] : ub.role_labels[r])),
        sources: sourcesOut,
        clips: clipsOut,
        kf1,
        kf2,
        silent_peak_clip: silentPeakClip,
        fast_clause_plan: ub.fast_clause_plan.slice(),
      };
    }

    function polishStoryboardShotsJs(clips, texDetail, mechId, isEveningMode) {
      return clips.map((row) => row.map(([cam, act, fol]) => {
        let a = act;
        let f = fol;
        if (texDetail && texDetail.includes('milky-white') && mechId === 'dropper_bottle') {
          a = a.split('glistening drop').join('plump milky-white drop')
            .split('viscous serum coating').join('milky-white serum coating')
            .split('across the drop').join('across the milky-white drop');
        }
        if (isEveningMode) {
          a = sanitizeDaylightForEvening(a);
          f = sanitizeDaylightForEvening(f);
        }
        return [cam, a, f];
      }));
    }

    const UGC_TOKEN_RE = /[一-龠々]{2,}|[ァ-ヶー]{2,}/g;
    const UGC_STEM_RE = /[一-龠々]+(?=[ぁ-ゖ])/g;
    const UGC_STEM_STOP = '今私人朝夜日時前後上下中方気本毎';
    function ugcPayoffTokens(txt) {
      const toks = txt.match(UGC_TOKEN_RE) || [];
      return toks.concat((txt.match(UGC_STEM_RE) || []).filter((t) => t.length >= 2 || !UGC_STEM_STOP.includes(t)));
    }

    function ugcHookPayoffJs(dialogues, storyboard, hasEvidenceProofShots, ub, productTerms) {
      // Hook (line 1) vs claim (line 2) only; product/brand/category words never count; mismatch checked first.
      const line1 = dialogues.length ? dialogues[0] : '';
      const line2 = dialogues.length > 1 ? dialogues[1] : '';
      const nameToks = String(productTerms || '').match(UGC_TOKEN_RE) || [];
      const shared = ugcPayoffTokens(line1).filter((t) => line2.includes(t) && !nameToks.some((n) => n.includes(t) || t.includes(n)));
      const claimsById = {};
      ub.claims.forEach((c) => { claimsById[c.id] = c; });
      const cl = claimsById[storyboard.claim_id || ''];
      if (!cl) {
        if (hasEvidenceProofShots) return [true, '根拠に合わせた専用カットで答えている'];
        if (shared.length) return [true, '冒頭の言葉を2文目で受けている。答えになっているかは台本を読んで確かめる'];
        return [false, '冒頭の話に答える画や言葉がない'];
      }
      if (storyboard.hook_mode === 'after' || storyboard.hook_mode === 'reveal') return [true, cl.label];
      const clMechs = new Set(cl.mechs || []);
      const clRe = new RegExp(cl.hook_regex);
      const othersHit = ub.claims.filter((other) => other.id !== cl.id
        && (other.mechs || []).some((m) => clMechs.has(m))
        && Array.from(line1.matchAll(new RegExp(other.hook_regex, 'g'))).some((m) => !clRe.test(m[0])));
      if (storyboard.hook_from_claim || clRe.test(line1)) {
        if (othersHit.length) return [true, '冒頭は『' + othersHit[0].label + '』の困りごとにも読める。『' + cl.label + '』で答えているかは台本を読んで確かめる'];
        return [true, cl.label];
      }
      if (othersHit.length) return [false, '冒頭は『' + othersHit[0].label + '』の困りごと、見せているのは『' + cl.label + '』'];
      if (shared.length) return [true, '冒頭の言葉を2文目で受けている。『' + cl.label + '』が答えになっているかは台本を読んで確かめる'];
      return [true, '冒頭と主張の対応は台本を読んで確かめる'];
    }

    function addCtaValueCue(line) {
      const cv = DATA.ugcBrain.cta_value;
      const s = String(line);
      if (new RegExp(cv.value_regex).test(s)) return s;
      for (const [oldT, newT] of cv.rewrites) {
        if (s.includes(oldT)) {
          const cand = s.replace(oldT, newT);
          return countJpChars(cand) <= Number(cv.max_chars) ? cand : s;
        }
      }
      return s;
    }

    function auditUgcStructureJs(dialogues, timedList, storyboard, cpsCap, hasEvidenceProofShots, ub, productTerms) {
      const sc = ub.structure_checks;
      const line1 = dialogues.length ? dialogues[0] : '';
      const firstUnit = line1 ? (splitIntoNaturalClauses(line1, 3)[0] || '') : '';
      const hookChars = countJpChars(firstUnit);
      const allShots = [].concat(...timedList);
      const flatRoles = [].concat(...storyboard.roles);
      const silentDurs = allShots.filter((st) => !st.clause).map((st) => Number(st.duration));
      const maxSilent = silentDurs.length ? Math.max(...silentDurs) : 0;
      const totalSilent = pyRound(silentDurs.reduce((a, b) => a + b, 0), 1);
      const maxShot = allShots.length ? Math.max(...allShots.map((st) => Number(st.duration))) : 0;
      const maxShotLimit = timedList.length === 1 ? Number(sc.max_shot_seconds_fast) : Number(sc.max_shot_seconds);
      let peakSilent = false;
      for (let i = 0; i < Math.min(allShots.length, flatRoles.length); i++) {
        if (flatRoles[i] === 'PROOF_PEAK' && !allShots[i].clause) peakSilent = true;
      }
      const ctaLines = [];
      dialogues.forEach((d, i) => { if (d.includes('左下')) ctaLines.push(i); });
      const ctaOk = ctaLines.length === 1 && ctaLines[0] === dialogues.length - 1 && dialogues[dialogues.length - 1].split('左下').length - 1 === 1;
      const payoff = ugcHookPayoffJs(dialogues, storyboard, hasEvidenceProofShots, ub, productTerms);
      const checks = [
        { id: 'hook_short', label: '冒頭の一言が短い（22字・3秒以内）', ok: hookChars <= Number(sc.hook_max_chars) && (hookChars / cpsCap) <= Number(sc.hook_max_seconds), detail: hookChars + '字' },
        { id: 'hook_not_generic', label: '前置きや決まり文句の共感で始めていない', ok: !new RegExp(sc.generic_empathy_regex).test(line1) && !new RegExp(sc.conditional_opening_regex).test(line1), detail: '' },
        { id: 'hook_has_pain_or_event', label: '冒頭に困りごとか出来事がある', ok: new RegExp(sc.pain_or_incident_regex).test(line1), detail: '' },
        { id: 'claim_shown', label: '2文目で言ったことを、同じ場面の画で見せている', ok: Boolean(storyboard.claim_id) || hasEvidenceProofShots, detail: storyboard.claim_label || (hasEvidenceProofShots ? '根拠に合わせた専用カット' : '容器の標準カットのまま') },
        { id: 'silent_proof_beat', label: '証明の瞬間は声を止め、画だけで見せている', ok: peakSilent, detail: '' },
        { id: 'single_cta_last', label: '購入の案内は最後に1回だけ', ok: ctaOk, detail: '' },
        { id: 'no_dead_air', label: '無音や長回しで間延びしていない', ok: maxSilent <= Number(sc.max_silent_shot_seconds) && totalSilent <= Number(sc.max_total_silent_seconds) && maxShot <= maxShotLimit, detail: '無音' + totalSilent.toFixed(1) + '秒' },
        { id: 'hook_paid_off', label: '冒頭で出した困りごとに、同じ動画の中で答えている', ok: payoff[0], detail: payoff[1] },
        { id: 'cta_says_value', label: '購入の案内で、押した先で分かること（値段など）を言っている', ok: dialogues.length > 0 && new RegExp(sc.cta_value_regex).test(dialogues[dialogues.length - 1]), detail: '' },
      ];
      const passed = checks.filter((c) => c.ok).length;
      return { checks, passed, total: checks.length, score: passed + '/' + checks.length };
    }

    function inferSymptomsNegationSafe(note) {
      if (!note || !note.trim()) return [];
      const found = [];
      const clauses = note.split(/[。！？!?\\n\\r、／/]+/).map((c) => c.trim()).filter(Boolean);
      for (const cl of clauses) {
        for (const [symId, op] of Object.entries(OPS)) {
          for (const kw of (op.keywords || [])) {
            const pos = cl.indexOf(kw);
            if (pos === -1) continue;
            const immTail = cl.slice(pos + kw.length, pos + kw.length + 8);
            const head = cl.slice(Math.max(0, pos - 6), pos);
            const kwAlreadyNeg = ['ない', 'にくい', '不足', 'ゼロ', '押されない', 'されない'].some((nt) => kw.includes(nt));
            if (!kwAlreadyNeg && (STEM_IMMEDIATE_NEGATION_RE.test(immTail) || head.includes('問題な'))) continue;
            if (!found.includes(symId)) found.push(symId);
          }
        }
      }
      return found;
    }

    const ROLE_JP_MAP = {
      apply_face: '顔になじませる',
      bottle: '商品本体を見せる',
      box_bottle: '外箱と本体を見せる',
      box_lineup: 'パッケージを並べて見せる',
      device_in_hand: '本体を手に持つ',
      dispense_hand: '手に出す',
      face_close: '肌元のアップ',
      hand_after: 'なじんだ後の手元',
      hand_before: '使う前の手元',
      hand_compare: '左右で違いを見せる',
      open_lid: 'ふたを開ける',
      product_close: '商品のアップ',
      product_cta: '商品を見せて購入案内',
      readable_label: 'ラベル正面を見せる',
      scoop: '指ですくう',
      screen_active: '動作中の画面を見せる',
      shop_cue: '購入リンクへ案内',
      spray: '吹きかける',
      spread_continuous: 'すっとなじませる',
      spread_hand: '塗り広げる',
      surface_after_same_area: '使った後の変化',
      surface_before: '使う前の状態',
      swatch_hand: '手元で色や質感を見せる',
      texture_close: '質感のアップ',
      tip_close: '先端のアップ',
      tool_operating_on_surface: '実際に動かして使う',
      touch_operate: '手元で操作する',
      unbox: '箱から取り出す',
      withdraw: '容器から取り出す',
    };

    function formatRoleChainJp(roles) {
      return (roles || []).slice(0, 4).map((r) => ROLE_JP_MAP[r] || r).join(' → ');
    }

    function formatHumanStatusLabel(prov, isReady) {
      if (!isReady) return '説明文の追加待ち';
      const raw = String((prov && prov.status_label) || '');
      if (raw.includes('口コミ集計593件')) return '確認済み（口コミ593件・参考動画266本）';
      if (raw.includes('公開TikTok67本')) return '確認済み（参考動画67本・公式ルール反映）';
      if (prov && prov.status === 'url_and_reviews_researched') return '商品ページと説明文から作成';
      if (prov && prov.status === 'url_researched') return '商品ページから作成';
      if (prov && prov.status === 'text_researched') return '商品説明・口コミから作成';
      return raw
        .replace(/一次検証済/g, '確認済み')
        .replace(/原文リサーチ済/g, 'から作成')
        .replace(/自動リサーチ済/g, 'から作成') || '登録済み';
    }

    function formatHumanFactsDisplay(facts) {
      const pRaw = String((facts && facts.price_display) || '未確認');
      const cRaw = String((facts && facts.capacity_display) || '未確認');
      const pHuman = pRaw.includes('価格言及NG')
        ? '価格の案内NG'
        : (pRaw.startsWith('未確認') ? '価格の記載なし' : pRaw);
      const cHuman = cRaw.startsWith('未確認') ? '内容量の記載なし' : cRaw;
      return pHuman + ' ／ ' + cHuman;
    }

    function formatHumanCautionDisplay(caution) {
      return String(caution || '')
        .replace(/の台詞読み上げは離脱するため禁止/g, 'をセリフでそのまま読み上げるのは避ける')
        .replace(/の台詞読み上げは禁止/g, 'をセリフでそのまま読み上げるのは避ける')
        .replace(/の暗唱は禁止/g, 'をそのまま読み上げるのは避ける')
        .replace(/仕様の暗唱/g, 'スペックの棒読み')
        .replace(/シズル/g, 'おいしそうな見た目');
    }

    function formatHumanEvidenceSnippets(snips) {
      return (snips || [])
        .slice(0, 2)
        .map((s) => String(s || '').replace(/^(?:仕様・観察原文|自動抽出特徴|保留理由)\s*[:：]\s*/, ''))
        .join(' ／ ');
    }

    function collectActiveLearnings(product, genre, angleId) {
      const pKey = (product || '').trim().toLowerCase();
      const activeIds = [];
      const activeItems = [];
      const prodMap = (MEMORY.product_repairs || {})[pKey] || {};
      const genreMap = (MEMORY.genre_repairs || {})[genre] || {};
      for (const [symId, cnt] of Object.entries(prodMap)) {
        if (cnt > 0 && OPS[symId] && !activeIds.includes(symId)) {
          activeIds.push(symId);
          activeItems.push({ type: 'symptom', scope: 'product', id: symId, label: SYMPTOM_HUMAN_LABEL[symId] || OPS[symId].label });
        }
      }
      for (const [symId, cnt] of Object.entries(genreMap)) {
        if (cnt >= 2 && OPS[symId] && !activeIds.includes(symId)) {
          activeIds.push(symId);
          activeItems.push({ type: 'symptom', scope: 'genre', id: symId, label: (SYMPTOM_HUMAN_LABEL[symId] || OPS[symId].label) + '（同ジャンル共通）' });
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
        if (!cp || cp === pKey || (!cp && cr.genre === genre)) {
          const ir = cr.image2_rule || '';
          const vr = cr.video2_rule || cr.rule || '';
          if (ir) imgPatches.push(ir);
          if (vr) vidPatches.push(vr);
          activeItems.push({ type: 'custom', idx, label: '追加指示: ' + (cr.note || vr || ir).slice(0, 26) });
        }
      });
      const wins = (MEMORY.winning_exemplars || []).filter((w) => w.genre === genre || (w.product || '').toLowerCase() === pKey);
      if (wins.length) {
        const sameA = wins.filter((w) => (w.angle_id || w.angle) === angleId);
        const lw = sameA.length ? sameA[sameA.length - 1] : wins[wins.length - 1];
        const wCps = lw.observed_cps || lw.suggested_cps_cap || lw.winning_cps || 7.6;
        vidPatches.push('Lock proven high-converting visual cadence from verified WIN run (' + lw.product + ', target ' + wCps + ' chars/s): open immediately on active tactile motion at t=0.0s and hold final product frame steady.');
        imgPatches.push('Apply proven WIN anchor framing: high-contrast tactile foreground clarity in the upper-center safe zone with clean uncluttered lower 35% cart margin.');
        activeItems.push({ type: 'win', label: '好評だった型を反映: ' + lw.product });
      }
      const delta = Number(((MEMORY.genre_pacing_delta || {})[genre]) || 0);
      const cpsCap = Math.max(6.2, Math.min(9.2, Number((8.6 + delta).toFixed(2))));
      return { activeIds, activeItems, imgPatches, vidPatches, maxShots, cpsCap };
    }

    function matchDb(product, genre, offer) {
      const prof = DATA.proofProfiles[genre] || DATA.proofProfiles.skincare_serum;
      const compat = new Set(prof.compatible_db_roles || []);
      const pLow = (product || '').trim().toLowerCase();
      const scored = [];
      for (const row of DATA.db) {
        const matchedRoles = row.roles.filter((r) => compat.has(r));
        const sameProd = pLow.length >= 3 && row.tags.some((t) => t.toLowerCase().includes(pLow) || (t.length >= 3 && pLow.includes(t.toLowerCase())));
        if (!matchedRoles.length && !sameProd) continue;
        const hasSaleDep = row.deps.some((d) => d === 'sale' || d === 'discount' || d === 'coupon');
        const cleanBonus = (offer === 'verified_sale' || !hasSaleDep) ? 1.0 : 0.5;
        const score = 35 * Math.min(1, matchedRoles.length / 3) + 30 * (sameProd ? 1 : 0) + 20 * (row.tabletop ? 1 : 0.6) + 10 * cleanBonus + 5 * Math.min(1, Math.log10(Math.max(1, row.vpd)) / 5.5);
        scored.push({ ...row, sameProd, score, matchedRoles: matchedRoles.length ? matchedRoles : row.roles });
      }
      scored.sort((a, b) => Number(b.sameProd) - Number(a.sameProd) || b.score - a.score || b.vpd - a.vpd);
      return scored.slice(0, 3);
    }

    function auditScript8Gates(lines, offer, bannedTerms, verifiedOfferText, staleOfferText) {
      const joined = lines.join('\\n');
      const scrubbed = (offer === 'verified_sale' && verifiedOfferText) ? joined.split(verifiedOfferText).join('') : joined;
      const bannedHits = [];
      for (const bt of (bannedTerms || [])) {
        const cleanBt = String(bt).split('（')[0].trim();
        if (cleanBt && scrubbed.includes(cleanBt)) bannedHits.push(cleanBt);
      }
      const hasStale = Boolean(offer === 'verified_sale' && staleOfferText && verifiedOfferText && staleOfferText !== verifiedOfferText && joined.includes(staleOfferText));
      const errors = [];
      const g1 = !PHARMA_RE.test(joined);
      if (!g1) errors.push('薬機法や規約に触れるおそれがある表現（「' + (joined.match(PHARMA_RE) || [''])[0] + '」）が入っています。別の言い方に変えてください。');
      const g2 = !DISCLAIMER_RE.test(joined);
      if (!g2) errors.push('「※個人の感想です」などの注記は入れられません。注記がなくても言える表現に変えてください。');
      const g3 = !hasStale && !OFFER_RE.test(scrubbed);
      if (!g3) errors.push(hasStale ? '変更前の古い特典の内容が残っています。' : '確認できていないセールや割引、価格の表現が入っています。');
      const g4 = bannedHits.length === 0;
      if (!g4) errors.push('この商品で使えない言葉（' + bannedHits.join('、') + '）が入っています。');
      const g5 = !SPEC_RECIT_RE.test(joined) && !BROCHURE_RE.test(joined);
      if (!g5) errors.push('成分の数を並べる説明や「〜なのも嬉しい」のような宣伝文句が入っています。実際に使った場面の話し言葉に変えてください。');
      const g6 = !HEARSAY_RE.test(joined);
      if (!g6) errors.push('「口コミで評判」のような人づての言い方ではなく、自分が使った感想として書いてください。');
      const g7 = lines.every((ln) => !WEAK_HOOK_RE.test(ln) && !CLICHE_END_RE.test(ln));
      if (!g7) errors.push('「箱を開けて〜」のような動作の説明や、不自然な「〜なの。」という語尾が入っています。');
      const g8 = !EC_SPAM_RE.test(joined) && !joined.includes('【') && !joined.includes('】') && !joined.includes('{offer_text}');
      if (!g8) errors.push('通販サイト用の記号（【】や送料無料など）が残っています。');
      const passed = [g1, g2, g3, g4, g5, g6, g7, g8].filter(Boolean).length;
      return { passed, total: 8, errors };
    }

    function sanitizeDaylightForEvening(text) {
      let out = String(text || '');
      const pairs = [
        [/\\bnatural-light\\b/gi, 'indoor-lamp'],
        [/\\bsunlit\\b/gi, 'warm-lit'],
        [/\\bmorning\\s+side-window\\s+daylight\\b/gi, 'warm evening bedside lamp light'],
        [/\\bmorning\\s+window\\s+daylight\\b/gi, 'warm evening indoor lamp light'],
        [/\\bmorning\\s+window\\s+sunlight\\b/gi, 'warm evening indoor lamp light'],
        [/\\bmorning\\s+daylight\\b/gi, 'warm evening indoor lamp light'],
        [/\\bafternoon\\s+daylight\\b/gi, 'warm evening indoor lamp light'],
        [/\\bnatural\\s+window\\s+daylight\\b/gi, 'warm evening indoor lamp light'],
        [/\\bwindow\\s+daylight\\b/gi, 'warm evening indoor lamp light'],
        [/\\bnatural\\s+daylight\\b/gi, 'warm evening indoor lamp'],
        [/\\bdaylight\\b/gi, 'warm evening lamp light'],
        [/\\bmorning\\s+window\\s+light\\b/gi, 'warm evening indoor lamp light'],
        [/\\bafternoon\\s+window\\s+light\\b/gi, 'warm evening indoor lamp light'],
        [/\\bside[- ]window\\s+light\\b/gi, 'warm bedside lamp light'],
        [/\\bwindow\\s+highlights\\b/gi, 'warm lamp highlights'],
        [/\\bwindow\\s+highlight\\b/gi, 'warm lamp highlight'],
        [/\\bwindow\\s+light\\b/gi, 'warm evening indoor lamp light'],
        [/\\bmorning\\s+light\\b/gi, 'warm evening lamp light'],
        [/\\bmorning\\s+room\\s+tone\\b/gi, 'quiet evening room tone'],
      ];
      for (const [rx, rep] of pairs) out = out.replace(rx, rep);
      return out;
    }

    function setCopyButtonsEnabled(enabled) {
      for (const id of ['copyMasterTopBtn', 'copyActiveMasterBtn', 'copyPreMasterBtn', 'copyPreTiktokBtn', 'copyPreApiBtn']) {
        const el = document.getElementById(id);
        if (el) el.disabled = !enabled;
      }
      document.querySelectorAll('[data-raw-copy]').forEach((b) => {
        b.disabled = !enabled;
      });
    }

    function renderCaseSelector() {
      CASES_MAP = buildMergedCasesMap(USER_CASES);
      const sel = document.getElementById('fCaseSelect');
      const cases = Object.values(CASES_MAP);
      sel.innerHTML = cases.map((c) => {
        const readyTag = (c.readiness && c.readiness !== 'ready') ? '（説明文の追加が必要）' : '';
        const dispName = c.formal_name || ((c.brand ? (c.brand + ' ') : '') + c.product);
        return '<option value="' + escHtml(c.case_id) + '">' + escHtml(dispName + '（' + (c.category_label || '') + '）' + readyTag) + '</option>';
      }).join('');
      if (!CASES_MAP[ACTIVE_CASE_ID] && cases.length) ACTIVE_CASE_ID = cases[0].case_id;
      sel.value = ACTIVE_CASE_ID;
      populateCaseAnglesAndDossier(CASES_MAP[ACTIVE_CASE_ID]);
    }

    function populateCaseAnglesAndDossier(caseRec) {
      if (!caseRec) return;
      const prov = caseRec.research_provenance || {};
      const facts = caseRec.confirmed_facts || {};
      const ng = caseRec.ng_boundaries || {};
      const isReady = (caseRec.readiness || 'ready') === 'ready' && caseRec.container_mechanics !== 'unknown';
      const mechObj = RBRAIN.container_mechanics[caseRec.container_mechanics];

      document.getElementById('dosTitle').textContent = caseRec.formal_name || ((caseRec.brand ? caseRec.brand + ' ' : '') + caseRec.product);
      const pill = document.getElementById('dosStatusPill');
      pill.textContent = formatHumanStatusLabel(prov, isReady);
      pill.classList.toggle('is-hypo', !isReady || prov.status === 'category_archetype');
      document.getElementById('dosContainer').textContent = mechObj ? mechObj.label : '未確認（説明文を追加してください）';
      document.getElementById('dosFacts').textContent = formatHumanFactsDisplay(facts);
      document.getElementById('dosCaution').textContent = formatHumanCautionDisplay(ng.caution_note);
      const snips = prov.evidence_snippets || [];
      document.getElementById('dosEvidenceWrap').style.display = snips.length ? 'block' : 'none';
      document.getElementById('dosEvidence').textContent = formatHumanEvidenceSnippets(snips);

      document.getElementById('fOfferText').value = facts.verified_offer_text || '';
      document.getElementById('fLine1').value = '';
      document.getElementById('fLine2').value = '';
      document.getElementById('fLine3').value = '';

      const angleSel = document.getElementById('fAngle');
      const eps = caseRec.episodes || {};
      const pKey = caseRec.product.toLowerCase();
      const retired = new Set(((MEMORY.product_retired_angles || {})[pKey]) || []);
      const winners = new Set(((MEMORY.product_winning_angles || {})[pKey]) || []);
      const epKeys = Object.keys(eps);
      if (!epKeys.length) {
        angleSel.innerHTML = '<option value="">（商品の説明文を追加すると切り口が作られます）</option>';
        return;
      }
      angleSel.innerHTML = epKeys.map((aid) => {
        const ep = eps[aid];
        const tag = winners.has(aid) ? ' ★好評' : (retired.has(aid) ? '（再生少なめ）' : '');
        return '<option value="' + escHtml(aid) + '">' + escHtml(ep.title + tag) + '</option>';
      }).join('');
      const rec = caseRec.recommended_angle || 'skeptic_flip';
      angleSel.value = eps[rec] ? rec : epKeys[0];
    }

    function renderStoryboardPanel(storyboard, audit, clips, dialogues, mode) {
      const box = document.getElementById('flowBox');
      if (!box) return;
      document.getElementById('mStructure').textContent = '構成チェック ' + audit.score;
      document.getElementById('mStructure').classList.toggle('is-warn', audit.passed < audit.total);
      document.getElementById('flowClaim').textContent = storyboard.claim_label
        ? ('2文目の内容に合わせた見せ方：' + storyboard.claim_label)
        : '2文目の内容に合う専用の見せ方がまだ辞書にないため、容器の種類ごとの標準カットで見せています。';
      document.getElementById('flowList').innerHTML = clips.map((c, ci) => {
        const offset = mode === 'fast_1clip' ? 0 : ci * 6;
        const roles = storyboard.role_labels[ci] || [];
        const shots = c.timedShots.map((st, si) => {
          const t0 = (st.t0 + offset).toFixed(1);
          const t1 = (st.t1 + offset).toFixed(1);
          const say = st.clause ? ('<span class="flow-say">「' + escHtml(st.clause) + '」</span>') : '<span class="flow-silent">声なし（画だけで見せる）</span>';
          return '<li><span class="flow-time">' + t0 + '〜' + t1 + '秒</span>' + escHtml(roles[si] || '') + '：' + say + '</li>';
        }).join('');
        const span = mode === 'fast_1clip' ? '0〜16秒' : (offset + '〜' + (offset + 6) + '秒');
        return '<li class="flow-clip"><div class="flow-clip-head">動画' + (ci + 1) + '（' + span + '）</div><ol class="flow-shots">' + shots + '</ol></li>';
      }).join('');
      document.getElementById('flowChecks').innerHTML = audit.checks.map((ck) =>
        '<li class="' + (ck.ok ? 'is-ok' : 'is-ng') + '"><span class="flow-mark">' + (ck.ok ? 'OK' : '見直し') + '</span>' + escHtml(ck.label) + (ck.detail ? ('（' + escHtml(ck.detail) + '）') : '') + '</li>'
      ).join('');
      const moa = UBRAIN.moa || {};
      document.getElementById('flowMoa').textContent = moa.target_action ? ('動画の終わりに、見る人へお願いすることは1つだけです。' + moa.target_action + 'ことです。押した先は' + moa.destination + 'で、ゴールは' + moa.success_event + 'です。') : '';
      box.hidden = false;
    }

    function compileStudio() {
      const flowBoxEl = document.getElementById('flowBox');
      if (flowBoxEl) flowBoxEl.hidden = true;
      const banner = document.getElementById('guardBanner');
      const tag = document.getElementById('guardTag');
      const msg = document.getElementById('guardMsg');

      if (STUDIO_ERROR_LOCK) {
        setCopyButtonsEnabled(false);
        banner.classList.remove('is-warn');
        banner.classList.add('is-error');
        tag.textContent = '要確認';
        msg.textContent = '直前の商品登録または読み込みで問題が見つかったため、コピーを止めています。左の一覧から登録済みの商品を選び直すか、入力内容を見直してもう一度登録してください：' + STUDIO_ERROR_LOCK;
        document.getElementById('mAudit').textContent = '要確認';
        document.getElementById('epLinesList').innerHTML = '';
        document.getElementById('preMaster').textContent = '【入力内容の確認が必要です】\\n' + STUDIO_ERROR_LOCK;
        document.getElementById('image2Cards').innerHTML = '';
        document.getElementById('video2Cards').innerHTML = '';
        document.getElementById('preTiktok').textContent = '';
        document.getElementById('preApiJson').textContent = '';
        return;
      }

      const caseRec = CASES_MAP[ACTIVE_CASE_ID] || Object.values(CASES_MAP)[0];
      if (!caseRec) return;

      const isReady = (caseRec.readiness || 'ready') === 'ready' && caseRec.container_mechanics !== 'unknown' && Object.keys(caseRec.episodes || {}).length > 0;

      if (!isReady) {
        setCopyButtonsEnabled(false);
        banner.classList.remove('is-error');
        banner.classList.add('is-warn');
        tag.textContent = '説明文が不足';
        msg.textContent = '商品名だけではどんな商品か判断できないため、想像で台本を作るのを止めています。「＋ 商品を追加」から特徴や口コミを1行以上入れるか、「Museで商品情報を調べる」を使ってください。';
        document.getElementById('mAudit').textContent = '説明不足';
        document.getElementById('mContainerTag').textContent = '未確認';
        document.getElementById('epMetaText').textContent = '商品の特徴や使い方が確認できるまで、台本の作成を保留しています';
        document.getElementById('epLinesList').innerHTML = '';
        document.getElementById('preMaster').textContent = '【商品の説明文を追加してください】\\n「' + caseRec.product + '」はまだ容器の形や使い方が確認できていません。\\n下の文章を Meta Muse に貼り付けて商品情報を調べ、返ってきた結果を左側の「Museで調べた結果を貼り付けて登録する」に入れてください：\\n\\n' + buildMuseDeepResearchPrompt(caseRec.product, '');
        document.getElementById('image2Cards').innerHTML = '';
        document.getElementById('video2Cards').innerHTML = '';
        document.getElementById('preTiktok').textContent = '';
        document.getElementById('preApiJson').textContent = '';
        return;
      }

      banner.classList.remove('is-warn');
      const product = caseRec.product;
      const brand = caseRec.brand || '';
      const mechId = caseRec.container_mechanics;
      const bp = RBRAIN.container_mechanics[mechId];
      const genre = caseRec.proof_profile || bp.proof_profile || 'skincare_serum';
      const storedOffer = ((caseRec.confirmed_facts || {}).verified_offer_text) || '';
      let offer = document.getElementById('fOffer').value || 'none';
      const userOfferInput = document.getElementById('fOfferText').value.trim();
      const activeOfferText = userOfferInput || storedOffer;
      if (offer === 'verified_sale' && !activeOfferText) offer = 'none';
      const caseSnipsForStudio = ((caseRec.research_provenance || {}).evidence_snippets) || [];
      const targetCtxForStudio = ((brand || '') + ' ' + (caseRec.formal_name || product) + ' ' + product).trim();
      const builtinIdForStudio = BUILTIN_MAP[caseRec.case_id] ? caseRec.case_id : '';
      const bannedTermsForOffer = ((caseRec.ng_boundaries || {}).banned_terms) || [];
      let ungroundedOfferErr = '';
      if (offer === 'verified_sale' && activeOfferText) {
        if (!isVerifiedOfferGrounded(activeOfferText, caseSnipsForStudio, builtinIdForStudio, bannedTermsForOffer, targetCtxForStudio)) {
          ungroundedOfferErr = '入力されたセール・特典の内容が元の商品説明に見当たらないため、コピーを止めています。';
        }
      }

      const eps = Object.assign({}, caseRec.episodes || {});
      const recAngle = caseRec.recommended_angle || Object.keys(eps)[0];
      const fullName = (brand && !product.toLowerCase().includes(brand.toLowerCase())) ? (brand + 'の' + product) : product;

      if (offer === 'verified_sale' && activeOfferText) {
        const baseEp = eps[recAngle] || Object.values(eps)[0];
        if (eps.sale_urgency && eps.sale_urgency.lines_3clip.join('\\n').includes('{offer_text}')) {
          eps.sale_urgency = Object.assign({}, eps.sale_urgency, {
            lines_3clip: eps.sale_urgency.lines_3clip.map((ln) => ln.replace(/\\{offer_text\\}/g, activeOfferText)),
          });
        } else {
          eps.sale_urgency = {
            angle_id: 'sale_urgency',
            title: '確定特典・セール決着編（' + activeOfferText.slice(0, 16) + '）',
            demand_vs: baseEp.demand_vs,
            scene_summary: baseEp.scene_summary,
            benefit_core: baseEp.benefit_core,
            lines_3clip: [
              fullName + '気になってた人、今チェックしてほしい。',
              baseEp.lines_3clip[1],
              activeOfferText + '。左下のカートから見てみて。',
            ],
          };
        }
      }

      let angleId = document.getElementById('fAngle').value || recAngle;
      const mode = document.getElementById('fMode').value || 'pro_3clip';
      const persona = document.getElementById('fPersona').value || 'faceless_hand';
      const pKey = product.toLowerCase();
      const retiredAngles = new Set(((MEMORY.product_retired_angles || {})[pKey]) || []);
      const warnings = [];

      if (angleId === 'sale_urgency' && offer !== 'verified_sale') {
        warnings.push('通常の紹介モードになっているため、おすすめの切り口へ切り替えました（セールや特典を案内する場合は詳細調整で「あり」を選んでください）。');
        angleId = recAngle;
        if (eps[angleId]) document.getElementById('fAngle').value = angleId;
      }
      if (!eps[angleId]) angleId = recAngle;
      if (retiredAngles.has(angleId)) {
        const nextA = Object.keys(eps).find((a) => a !== 'sale_urgency' && !retiredAngles.has(a));
        if (nextA) {
          warnings.push('改善メモで再生数が伸びなかった切り口を避け、「' + eps[nextA].title + '」へ自動で切り替えました。');
          angleId = nextA;
          document.getElementById('fAngle').value = nextA;
        }
      }

      const ep = eps[angleId] || Object.values(eps)[0];
      const angle = ANGLES[angleId] || ANGLES.skeptic_flip;
      const learned = collectActiveLearnings(product, genre, angleId);
      const maxChars6s = Math.min(40, Math.round(4.9 * learned.cpsCap));

      const ov1 = document.getElementById('fLine1').value.trim();
      const ov2 = document.getElementById('fLine2').value.trim();
      const ov3 = document.getElementById('fLine3').value.trim();
      const hasManualOverride = Boolean(ov1 && ov2 && ov3);
      if (!hasManualOverride && !ep.evidence_backed) {
        setCopyButtonsEnabled(false);
        banner.classList.add('is-warn');
        tag.textContent = '説明文が不足';
        msg.textContent = '選んだ切り口の裏付けとなる商品説明が足りないため、コピーを止めています。商品説明や口コミを1行以上追加してください。';
        document.getElementById('mAudit').textContent = '説明不足';
        return;
      }

      const baseLines = [
        (ov1 || ep.lines_3clip[0]).replace(/\\{offer_text\\}/g, activeOfferText),
        (ov2 || ep.lines_3clip[1]).replace(/\\{offer_text\\}/g, activeOfferText),
        (ov3 || ep.lines_3clip[2]).replace(/\\{offer_text\\}/g, activeOfferText),
      ];
      const dialogues = baseLines.map((ln) => compressToBudget(ln, maxChars6s));

      document.getElementById('epMetaText').innerHTML =
        '<strong>買う前の迷い：</strong>' + escHtml(ep.demand_vs) + '<br />' +
        '<strong>動画で見せる場面：</strong>' + escHtml(ep.scene_summary);
      document.getElementById('epLinesList').innerHTML = dialogues.map((d) => '<li>' + escHtml(d) + '</li>').join('');

      const bannedTerms = ((caseRec.ng_boundaries || {}).banned_terms) || [];
      const scriptAudit = auditScript8Gates(dialogues, offer, bannedTerms, activeOfferText, storedOffer);

      const visOv = caseRec.visual_overrides || {};
      const kfOv = caseRec.keyframe_overrides || {};
      const shotOv = caseRec.shot_overrides || {};
      const lightingStr = caseRec.lighting_override || angle.lighting;
      const isEveningMode = Boolean(caseRec.lighting_override) && /\\b(?:evening|night)\\b/i.test(lightingStr);
      const handActor = visOv.hand_actor || 'a clean natural Japanese hand';
      const pkgClause = visOv.package_visual ? (' Exact package appearance: ' + visOv.package_visual + '.') : '';
      const texClause = visOv.texture_visual ? (' Physical material texture: ' + visOv.texture_visual + '.') : '';
      const cableClause = visOv.cable_behavior ? (' ' + visOv.cable_behavior) : '';

      const personaClause = resolveCreatorPersonaDescriptionJs(caseRec.target_actor || 'neutral_hand', handActor, persona);
      const labelLock = 'Preserve all printed label typography, emblem geometry, and colors exactly as shown in @Image1 without inventing or altering any characters.';
      const imgExtra = learned.imgPatches.length ? (' ' + learned.imgPatches.join(' ')) : '';
      const vidExtra = learned.vidPatches.length ? (' ' + learned.vidPatches.join(' ')) : '';

      // Step 1: Muse Image 2 Keyframes (KF1 = @Image1 only; KF2/KF3 also attach the generated KF1 as @Image2)
      const shotGenreStr = kfOv.shot_genre || bp.shot_genre;
      const ctxRestStr = kfOv.context_rest || bp.context_rest;
      const storyboard = composeUgcStoryboardJs(
        ep, dialogues, mechId, persona, caseRec.target_actor || 'neutral_hand',
        [shotOv.clip1_shots_3 || bp.clip1_shots_3, shotOv.clip2_shots_3 || bp.clip2_shots_3, shotOv.clip3_shots_3 || bp.clip3_shots_3],
        learned.maxShots, mode, bp.forbidden_words || [], UBRAIN, learned.cpsCap, ugcProductTermsJs(caseRec)
      );
      const sbKf1 = storyboard.kf1;
      const sbKf2 = storyboard.kf2;
      const kfSpecs = [
        { id: 'KF1_hook_anchor', title: '画像1（前半 0秒〜：冒頭の場面）・縦長 9:16・商品の実物写真を添付', subj: sbKf1 ? sbKf1[0] : (kfOv.kf1_subject || bp.kf1_subject), evid: sbKf1 ? sbKf1[1] : (kfOv.kf1_evidence || visOv.texture_visual || bp.kf1_evidence) },
        { id: 'KF2_proof_peak', title: '画像2（中盤 6秒〜：言ったことを画で見せる場面）・縦長 9:16・商品の実物写真と出来上がった画像1を添付', subj: sbKf2 ? sbKf2[0] : (kfOv.kf2_subject || bp.kf2_subject), evid: sbKf2 ? sbKf2[1] : (kfOv.kf2_evidence || visOv.texture_visual || bp.kf2_evidence) },
        { id: 'KF3_hero_cta', title: '画像3（後半 12秒〜：商品パッケージを見せる場面）・縦長 9:16・商品の実物写真と出来上がった画像1を添付', subj: kfOv.kf3_subject || bp.kf3_subject, evid: kfOv.kf3_evidence || bp.kf3_evidence },
      ];
      const keyframes = kfSpecs.map((k) => {
        let pRaw = (
          shotGenreStr + ' featuring ' + k.subj + ', ' + personaClause + '.' + keyframeContinuityClauseJs(k.id, persona) + ' ' +
          labelLock + pkgClause + ' ' +
          'Physical details show ' + k.evid + '. ' +
          'Grounded in ' + ctxRestStr + '. ' +
          lightingStr + ', ungraded smartphone auto-exposure, fine raw mobile sensor grain, zero beauty-filter smoothing, no floating text overlays, no watermarks.' + imgExtra
        ).replace(/\\s{2,}/g, ' ').trim();
        if (isEveningMode) pRaw = sanitizeDaylightForEvening(pRaw);
        return { ...k, reference_inputs: keyframeReferenceInputsJs(k.id), prompt: pRaw };
      });

      // Step 2: Muse Video 2 Clips with Clause-Safe Proportional Shot Timing
      const nShots = learned.maxShots;
      const voiceProf = resolveVoiceProfileJs(caseRec.target_actor || 'neutral_hand', persona);
      const deliveryTag = persona === 'faceless_hand'
        ? ('accompanied by a natural close-mic off-screen Japanese voice (' + voiceProf + ') saying')
        : ('with natural on-camera / close-mic Japanese vocal delivery and authentic lip-sync (' + voiceProf + ') saying');

      const composedClips = polishStoryboardShotsJs(storyboard.clips, visOv.texture_visual || '', mechId, isEveningMode);

      function renderTimedClip(timedShots, anchorKf) {
        const blocks = timedShots.map((st) => {
          const pref = st.index === 1
            ? ('Shot 1 (' + st.t0.toFixed(1) + '–' + st.t1.toFixed(1) + 's): ' + st.camera.charAt(0).toUpperCase() + st.camera.slice(1) + ',')
            : ('Shot ' + st.index + ' (' + st.t0.toFixed(1) + '–' + st.t1.toFixed(1) + 's): Hard cut to ' + st.camera + ',');
          const dPart = st.clause ? (', ' + deliveryTag + ': "' + st.clause + '"') : ' (continuous natural handheld micro-sway and tactile contact Foley hold, zero speech)';
          return pref + ' ' + st.action + dPart + '.';
        });
        const head = 'Raw unedited vertical 9:16 handheld mobile video (24mm native wide-angle lens, deep natural room focus without artificial portrait blur, organic wrist micro-sway and subtle breathing drift) referencing @Image1 (the exact physical product package, keeping its geometry, lid/cap, color, and printed typography untouched across every cut) and @Image2 (the generated 2K keyframe ' + anchorKf + ' from Step 1 as the identity, room, lighting, and framing anchor). ' + personaClause.charAt(0).toUpperCase() + personaClause.slice(1) + '.' + clipIdentityLockClauseJs(persona) + pkgClause + texClause + cableClause + ' ' + lightingStr + '.';
        const tail = 'Audio: ' + timedShots.map((s) => s.foley).join(', ') + ', raw close-mic untreated room acoustics, natural Japanese vocal track, no background music, no musical score, no burned-in subtitles, no on-screen text, no watermarks.' + vidExtra;
        return head + '\\n\\n' + blocks.join('\\n') + '\\n\\n' + tail;
      }

      let clips = [];
      if (mode === 'fast_1clip') {
        const fRaw = composedClips[0];
        const fastClauses = storyboard.fast_clause_plan.map((ip) => (ip >= 0 ? dialogues[ip] : ''));
        const fastSilentIdx = fastClauses.indexOf('') >= 0 ? fastClauses.indexOf('') : 3;
        const chC = fastClauses.map((d) => countJpChars(d));
        const capF = learned.cpsCap;
        const safeC = Math.max(5.6, capF - 0.5);
        const reqs = chC.map((c) => c > 0 ? Math.max(1.8, Math.ceil((c / safeC) * 10) / 10) : 1.2);
        const sumReq = reqs.reduce((a, b) => a + b, 0);
        let durs;
        if (sumReq <= 16.0) {
          const remF = 16.0 - sumReq;
          const wF = chC.map((c) => c === 0 ? 1.0 : (c + 4.0));
          const wsF = wF.reduce((a, b) => a + b, 0) || 1;
          durs = reqs.map((r, i) => Number((r + remF * (wF[i] / wsF)).toFixed(1)));
        } else {
          const hardF = chC.map((c) => c > 0 ? Math.max(1.6, Math.ceil((c / capF) * 10) / 10) : 1.0);
          const remF = Math.max(0, 16.0 - hardF.reduce((a, b) => a + b, 0));
          const wF = chC.map((c) => c === 0 ? 0.2 : c);
          const wsF = wF.reduce((a, b) => a + b, 0) || 1;
          durs = hardF.map((h, i) => Number((h + remF * (wF[i] / wsF)).toFixed(1)));
        }
        const diffT = Math.round((16.0 - durs.reduce((a, b) => a + b, 0)) * 10);
        for (let t = 0; t < Math.abs(diffT); t++) {
          if (diffT > 0) {
            let bi = 3; let bs = -1;
            for (let k = 0; k < 4; k++) { const sc = chC[k] > 0 ? (chC[k] / durs[k]) : 0.01; if (sc > bs) { bs = sc; bi = k; } }
            durs[bi] = Number((durs[bi] + 0.1).toFixed(1));
          } else {
            let pk = -1; let low = 1e9;
            for (let k = 0; k < 4; k++) {
              const okS = chC[k] === 0 && durs[k] - 0.1 >= 1.0 - 1e-6;
              const okP = chC[k] > 0 && ((chC[k] / (durs[k] - 0.1)) <= capF);
              if (okS || okP) { const cv = chC[k] > 0 ? (chC[k] / durs[k]) : -1; if (cv < low) { low = cv; pk = k; } }
            }
            if (pk < 0) pk = fastSilentIdx;
            durs[pk] = Math.max(1.0, Number((durs[pk] - 0.1).toFixed(1)));
          }
        }
        let cur = 0;
        const timedF = fRaw.map(([cam, act, foley], i) => {
          const t0 = Number(cur.toFixed(1));
          const t1 = i === 3 ? 16.0 : Number((cur + durs[i]).toFixed(1));
          const ad = Math.max(1.0, Number((t1 - t0).toFixed(1)));
          const cl = fastClauses[i];
          const ch = countJpChars(cl);
          cur = t1;
          return { index: i + 1, t0, t1, duration: ad, camera: cam, action: act, foley, clause: cl, chars: ch, cps: ch > 0 ? Number((ch / ad).toFixed(2)) : 0 };
        });
        clips = [{
          id: 'CLIP_ALL_16S',
          title: '16秒一発マルチショット（4カット比例配分 · reference_images一貫性ロック）',
          uiTitle: '16秒まとめ動画（4カット構成・商品の実物写真と画像1を添付）',
          duration: 16,
          refs: ['@Image1 (商品実物写真)', '@Image2 (STEP 1のKF1_hook_anchor)'],
          timedShots: timedF,
          prompt: renderTimedClip(timedF, 'KF1_hook_anchor'),
        }];
      } else {
        const specs = [
          ['CLIP1_HOOK_6S', 'Scene 1（0〜6秒）：冒頭2秒アンカー＆導入（' + nShots + 'カット比例配分）', '動画1（前半 0〜6秒）：冒頭のつかみと使い始め（' + nShots + 'カット・実物写真と画像1を添付）', 'KF1_hook_anchor', composedClips[0], dialogues[0]],
          ['CLIP2_PROOF_6S', 'Scene 2（6〜12秒）：物理変化マクロ＆体験実証（' + nShots + 'カット比例配分）', '動画2（中盤 6〜12秒）：言ったことを画で見せる（' + nShots + 'カット・実物写真と画像2を添付）', 'KF2_proof_peak', composedClips[1], dialogues[1]],
          ['CLIP3_CTA_6S', 'Scene 3（12〜18秒）：商品提示＆左下カート誘導（' + nShots + 'カット比例配分）', '動画3（後半 12〜18秒）：商品パッケージと購入案内（' + nShots + 'カット・実物写真と画像3を添付）', 'KF3_hero_cta', composedClips[2], dialogues[2]],
        ];
        clips = specs.map(([cid, title, uiTitle, kfId, rShots, dlg], ci) => {
          const ts = allocateTimedShots(rShots, dlg, nShots, 6.0, learned.cpsCap, ci === storyboard.silent_peak_clip);
          return {
            id: cid, title, uiTitle, duration: 6,
            refs: ['@Image1 (商品実物写真)', '@Image2 (STEP 1の' + kfId + ')'],
            timedShots: ts,
            prompt: renderTimedClip(ts, kfId),
          };
        });
      }

      // Script-structure check (separate from the 18-point format audit; shown, never silently hidden)
      const structureAudit = auditUgcStructureJs(dialogues, clips.map((c) => c.timedShots), storyboard, learned.cpsCap, Boolean(shotOv.clip2_shots_3), UBRAIN, [brand, String(caseRec.formal_name || ''), product, String(caseRec.category_label || '')].join(' '));
      renderStoryboardPanel(storyboard, structureAudit, clips, dialogues, mode);

      // 18-Point Single Unified Audit
      const allPromptTxt = keyframes.map((k) => k.prompt).join(' ') + ' ' + clips.map((c) => c.prompt).join(' ');
      const forbiddenWords = bp.forbidden_words || [];
      const containerClean = forbiddenWords.every((fw) => !new RegExp('\\\\b' + fw + '\\\\b', 'i').test(allPromptTxt));
      const eveningClean = isEveningMode ? !/\\b(?:daylight|sunlit|morning\\s+window|morning\\s+light|morning\\s+room|8:00\\s*am)\\b/i.test(allPromptTxt) : true;
      let maxShotCps = 0;
      let shotPacingOk = true;
      for (const c of clips) {
        for (const st of c.timedShots) {
          if (st.cps > maxShotCps) maxShotCps = st.cps;
          if (/^[、。！？!?]/.test(st.clause || '') || st.cps > learned.cpsCap) shotPacingOk = false;
        }
      }
      const promptChecks = [
        keyframes.every((k) => k.prompt.includes('@Image1') && (k.prompt.includes('@Image2') === (k.reference_inputs || []).some((r) => String(r).startsWith('@Image2')))) && clips.every((c) => c.prompt.includes('@Image1') && c.prompt.includes('@Image2')),
        !allPromptTxt.includes('@image'),
        keyframes.every((k) => !k.prompt.includes('\\n') && k.prompt.length >= 220),
        shotPacingOk && clips.every((c) => c.prompt.includes('Shot 1') && c.prompt.includes('saying: "')),
        clips.every((c) => c.prompt.includes('Hard cut to ') && c.prompt.includes('including after each hard cut')),
        clips.every((c) => c.prompt.toLowerCase().includes('no background music')),
        clips.every((c) => c.prompt.toLowerCase().includes('no burned-in') || c.prompt.toLowerCase().includes('no on-screen text')),
        keyframes.every((k) => /lower[\\s\\-](?:35%|third|foreground)|upper[\\s\\-]center/i.test(k.prompt)),
        !/\\b(8k|4k|hyper-realistic|unreal engine|octane render|masterpiece)\\b/i.test(allPromptTxt),
        containerClean && eveningClean && clips.every((c) => c.refs[0].includes('@Image1')),
      ];
      const promptPassed = promptChecks.filter(Boolean).length;
      const totalPassed = promptPassed + scriptAudit.passed;
      const visConsistency = verifyVisualPromptsConsistentWithEvidence(
        allPromptTxt + '\\n' + dialogues.join('\\n'),
        caseSnipsForStudio,
        mechId,
        targetCtxForStudio
      );
      let manualGroundErr = '';
      if (ov1 || ov2 || ov3) {
        const cautionBlobStudio = caseSnipsForStudio.join('。\\n') + '。\\n' + String(((caseRec.ng_boundaries || {}).caution_note) || '');
        const epBaseStudio = ep.lines_3clip.map((ln) => ln.replace(/\\{offer_text\\}/g, activeOfferText));
        let canonBLnsStudio = null;
        if (builtinIdForStudio && BUILTIN_MAP[builtinIdForStudio]) {
          canonBLnsStudio = [0, 1, 2].map((idxCb) => new Set([
            epBaseStudio[idxCb],
            compressToBudget(epBaseStudio[idxCb], maxChars6s),
            compressToBudget(epBaseStudio[idxCb], 40),
            compressToBudget(epBaseStudio[idxCb], 38),
          ]));
        }
        const mg = verifyEpisodeGroundedInSnippets(
          dialogues,
          caseSnipsForStudio,
          product,
          brand,
          caseRec.formal_name || product,
          cautionBlobStudio,
          caseRec.category_label || '',
          null,
          (offer === 'verified_sale' && !ungroundedOfferErr) ? activeOfferText : '',
          offer === 'verified_sale' && Boolean(activeOfferText) && !ungroundedOfferErr,
          canonBLnsStudio,
          mechId
        );
        if (!mg.ok) manualGroundErr = mg.err;
      }
      const allPass = totalPassed === 18 && visConsistency.ok && !ungroundedOfferErr && !manualGroundErr;

      setCopyButtonsEnabled(allPass);
      document.getElementById('mAudit').textContent = allPass ? '問題なし' : '要見直し';
      document.getElementById('mContainerTag').textContent = bp.label.split('（')[0];
      document.getElementById('mShots').textContent = (mode === 'fast_1clip' ? 16 : 18) + '秒・' + (mode === 'fast_1clip' ? 4 : 3 * nShots) + 'カット';
      document.getElementById('mDensity').textContent = '最大 ' + maxShotCps.toFixed(1) + '文字/秒（目安' + learned.cpsCap.toFixed(1) + '以内）';

      if (!allPass) {
        banner.classList.add('is-error');
        tag.textContent = '要見直し';
        const pErrs = [];
        if (!shotPacingOk) pErrs.push('6秒に対してセリフが長すぎます（目安は1秒あたり' + learned.cpsCap + '文字以内）。途切れないよう少し短くしてください。');
        if (!containerClean) pErrs.push('商品の容器と合わない動きが指示文に入っています。');
        if (!visConsistency.ok) pErrs.push(visConsistency.err);
        if (ungroundedOfferErr) pErrs.push(ungroundedOfferErr);
        if (manualGroundErr) pErrs.push(manualGroundErr);
        msg.textContent = scriptAudit.errors.concat(pErrs).join(' ') + '（直るまでコピーを止めています）';
        document.getElementById('preMaster').textContent = '【セリフまたは条件の見直しが必要です】\\n' + msg.textContent;
        document.getElementById('image2Cards').innerHTML = '';
        document.getElementById('video2Cards').innerHTML = '';
        document.getElementById('preTiktok').textContent = '';
        document.getElementById('preApiJson').textContent = '';
        return;
      } else {
        banner.classList.remove('is-error');
        tag.textContent = 'チェックOK';
        msg.textContent = warnings.length
          ? warnings.join(' ')
          : '誇大表現や事実と違う内容がないか確認済みです。このままコピーして使えます。';
      }

      const learnCount = Number(MEMORY.learning_events_count || 0);
      const revNum = learnCount + 1;
      document.getElementById('topGenBadge').textContent = '登録商品 ' + Object.keys(CASES_MAP).length + '件' + (learnCount > 0 ? ('・改善反映 ' + learnCount + '回') : '');
      document.getElementById('genTitleNum').textContent = learnCount > 0 ? ('改善メモ ' + learnCount + '回反映中') : '初期設定';

      const pillsEl = document.getElementById('activeRulePills');
      const headTitle = document.getElementById('learnedHeaderTitle');
      if (!learned.activeItems.length) {
        headTitle.textContent = '自動で反映されている崩れ防止ルール（' + bp.label.split('（')[0] + '向け）';
        pillsEl.innerHTML = '<span class="rule-pill">実物写真の形・文字をキープ</span><span class="rule-pill">最後まで同じ人物・同じ手元</span><span class="rule-pill">セリフの長さに合わせて秒数配分</span><span class="rule-pill">勝手なBGM・字幕を入れない</span><span class="rule-pill">容器に合った動きだけ指定</span><span class="rule-pill">書かれていない効果を作らない</span>';
      } else {
        headTitle.textContent = '改善メモを ' + learned.activeItems.length + '件 反映中（話す速さ上限 ' + learned.cpsCap + '文字/秒・1本あたり ' + nShots + 'カット）';
        pillsEl.innerHTML = learned.activeItems.map((it) => {
          if (it.type === 'symptom') return '<span class="rule-pill">' + escHtml(it.label) + '<button type="button" class="rule-remove-btn" data-rm-sym="' + escHtml(it.id) + '" data-rm-scope="' + escHtml(it.scope) + '" title="解除">×</button></span>';
          if (it.type === 'custom') return '<span class="rule-pill">' + escHtml(it.label) + '<button type="button" class="rule-remove-btn" data-rm-custom="' + it.idx + '" title="解除">×</button></span>';
          return '<span class="rule-pill">' + escHtml(it.label) + '</span>';
        }).join('');
      }

      // Analytics-only DB display (never leaks skincare @handles into gadget Muse prompt!)
      const dbMatches = matchDb(product, genre, offer);
      const dbListEl = document.getElementById('dbMatchList');
      const dbHeaderEl = document.getElementById('dbMatchHeader');
      const profObj = DATA.proofProfiles[genre] || DATA.proofProfiles.skincare_serum;
      if (dbMatches.some((m) => m.sameProd)) {
        dbHeaderEl.textContent = 'よく見られている同じ商品の動画構成を参考にしています';
      } else if (dbMatches.length) {
        dbHeaderEl.textContent = '伸びている実演動画（252本調査）の見せ方の流れを参考にしています';
      } else {
        dbHeaderEl.textContent = 'この商品の種類に合った基本の見せ方を適用しています';
      }
      dbListEl.innerHTML = dbMatches.length ? dbMatches.map((m) =>
        '<div class="db-ref-item"><span class="mono-tag">参考 No.' + m.no + '</span>' +
        (m.sameProd ? ('<strong>@' + escHtml(m.handle) + '</strong>') : '<span>近い構成</span>') +
        '<span>' + m.views.toLocaleString() + '回再生</span>' +
        '<span style="color:var(--color-muted);">流れ: ' + escHtml(formatRoleChainJp(m.matchedRoles)) + '</span></div>'
      ).join('') : '<div class="db-ref-item"><strong>' + escHtml(profObj.label) + '</strong></div>';

      const cleanProdTag = product.replace(/[^A-Za-z0-9_０-９ぁ-んァ-ヶー一-龠々]+/g, '');
      const cleanBrandTag = brand.replace(/[^A-Za-z0-9_０-９ぁ-んァ-ヶー一-龠々]+/g, '');
      const captionLine = '#PR #' + cleanProdTag + (cleanBrandTag ? ' #' + cleanBrandTag : '');
      const learnedLogLines = learned.activeItems.length
        ? learned.activeItems.map((it) => '  - ' + it.label).join('\\n')
        : '  - 実物写真の形と文字を保ち、セリフの長さに合わせて秒数を配分（BGM・字幕なし）';
      const dispProdStudio = caseRec.formal_name || product;

      const masterPrompt =
        'あなたは TikTok Shop の商品紹介動画をつくる制作アシスタントです。\\n' +
        '添付した商品の実物写真1枚を大文字タグ ' + BT + '@Image1' + BT + ' として固定し、商品の形やラベル文字を変えずに、次の順番で画像と動画を作成してください（商品: ' + dispProdStudio + ' / 容器・種類: ' + bp.label + ' / 切り口: 『' + ep.title + '』）。\\n' +
        '① STEP 1 で Muse Image 2（9:16・2K）の基準画像を3枚作る（画像1は ' + BT + '@Image1' + BT + ' だけを参照、画像2・3は ' + BT + '@Image1' + BT + ' と出来上がった画像1を ' + BT + '@Image2' + BT + ' として参照し、同じ人物・手元・部屋のまま作る） → ② STEP 2 で ' + BT + '@Image1' + BT + '（実物写真）と ' + BT + '@Image2' + BT + '（STEP 1で作った対応画像）を reference_images に渡して Muse Video 2（9:16・720p・音声つき）の動画を作る（カットが切り替わっても ' + BT + '@Image2' + BT + ' と同じ人物・同じ手元のまま） → ③ STEP 3 のチェック項目で映像と音声を確認し、崩れがあれば最大2回まで作り直してから出してください。\\n\\n' +
        '【動画の内容と注意点（書かれていない効果や別商品の要素は入れないこと）】\\n' +
        '  - 買う前の迷い: ' + ep.demand_vs + '\\n' +
        '  - 見せる場面: ' + ep.scene_summary + '\\n' +
        '  - 気をつけること: ' + ((caseRec.ng_boundaries || {}).caution_note || '') + '\\n\\n' +
        '【反映中の調整ルール（話す速さの目安: 1秒あたり' + learned.cpsCap + '文字以内）】\\n' + learnedLogLines + '\\n\\n' +
        '---\\n### STEP 1: Muse Image 2 で基準画像を3枚作る（9:16 / 2K / 画像1は実物写真 @Image1 だけを添付、画像2・3は実物写真と出来上がった画像1を @Image2 として添付）\\n\\n' +
        keyframes.map((k) => '#### ' + k.id + '\\n' + FENCE + 'text\\n' + k.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 2: Muse Video 2 で動画を作る（9:16 / 720p / reference_images: @Image1 + @Image2）\\n' +
        '※各動画の ' + BT + '@Image2' + BT + ' には、上の STEP 1 で作った対応する基準画像を割り当ててください。\\n\\n' +
        clips.map((c) => '#### ' + c.title + '（duration: ' + c.duration + 's / refs: ' + c.refs.join(', ') + '）\\n' + FENCE + 'text\\n' + c.prompt + '\\n' + FENCE).join('\\n\\n') +
        '\\n\\n---\\n### STEP 3: 提出前の仕上がりチェックと作り直しルール\\n' +
        '1. 容器の形や文字が ' + BT + '@Image1' + BT + '（' + bp.label + '）から崩れたとき → 容器を回す動きをやめ、正面に向けたままゆっくり寄るカメラにして作り直す\\n' +
        '2. カット切り替えがぐにゃっと変形してつながったとき → 前後のカットで引きとアップの差を大きく広げて作り直す\\n' +
        '3. 指や手の動きが不自然なとき → 1カットにつきシンプルな1つの動きだけに減らして作り直す\\n' +
        '4. セリフの最後が途切れた／勝手なBGMが入ったとき → 最後に0.6秒ほど無言の間を足し、BGMなしの指定を強めて作り直す\\n' +
        '5. 確認した結果（作り直したかどうか）を1行添えて、次のTikTok投稿用テキストを一緒に出す：\\n' +
        dialogues.map((d, idx) => '   - 動画' + (idx + 1) + ': 「' + d + '」').join('\\n') +
        '\\n   - 投稿文の先頭タグ: ' + BT + captionLine + BT;

      document.getElementById('preMaster').textContent = masterPrompt;
      document.getElementById('image2Cards').innerHTML = keyframes.map((k) =>
        '<div class="prompt-block"><div class="prompt-head"><span class="prompt-label">' + escHtml(k.title) + '</span>' +
        '<button type="button" class="btn btn-compact" ' + (allPass ? '' : 'disabled ') + 'data-raw-copy="' + escHtml(k.prompt) + '">指示文をコピー</button></div>' +
        '<pre class="prompt-pre">' + escHtml(k.prompt) + '</pre></div>'
      ).join('');
      document.getElementById('video2Cards').innerHTML = clips.map((c) =>
        '<div class="prompt-block"><div class="prompt-head"><span class="prompt-label">' + escHtml(c.uiTitle || c.title) + '</span>' +
        '<button type="button" class="btn btn-compact" ' + (allPass ? '' : 'disabled ') + 'data-raw-copy="' + escHtml(c.prompt) + '">指示文をコピー</button></div>' +
        '<pre class="prompt-pre">' + escHtml(c.prompt) + '</pre></div>'
      ).join('');
      document.getElementById('preTiktok').textContent =
        '# TikTok投稿用のセリフとハッシュタグ（動画内に字幕は入れていないため、必要ならTikTokアプリ側で追加してください）\\n\\n' +
        dialogues.map((d, idx) => '【動画' + (idx + 1) + '】\\n' + d).join('\\n\\n') +
        '\\n\\n---\\n投稿文の先頭タグ:\\n' + captionLine;

      document.getElementById('preApiJson').textContent = JSON.stringify({
        schema: 'muse2.api_bundle.v7.4',
        learning_revision: revNum,
        case_id: caseRec.case_id,
        readiness: caseRec.readiness || 'ready',
        product,
        formal_name: caseRec.formal_name || product,
        brand,
        legal_class: caseRec.legal_class || 'cosmetic',
        container_mechanics: mechId,
        target_actor: caseRec.target_actor || 'neutral_hand',
        is_bundle_set: Boolean(caseRec.is_bundle_set),
        visual_overrides: visOv,
        keyframe_overrides: kfOv,
        shot_overrides: shotOv,
        lighting_override: caseRec.lighting_override || '',
        mode,
        persona,
        offer,
        verified_offer_text: offer === 'verified_sale' ? activeOfferText : '',
        learned_state_applied: {
          active_repair_ids: learned.activeIds,
          max_shots_per_clip: learned.maxShots,
          chars_per_sec_cap: learned.cpsCap,
        },
        research_provenance: caseRec.research_provenance || {},
        confirmed_facts: caseRec.confirmed_facts || {},
        ng_boundaries: caseRec.ng_boundaries || {},
        selected_episode: { angle_id: angle.id, evidence_backed: true, title: ep.title, demand_vs: ep.demand_vs, scene_summary: ep.scene_summary, benefit_core: ep.benefit_core },
        tiktok_post_copy: { spoken_lines: dialogues, caption: captionLine },
        episode_angle: angle.id,
        deliverable_audit_18pt: totalPassed + '/18',
        ugc_storyboard: { hook_mode: storyboard.hook_mode, claim_id: storyboard.claim_id, claim_label: storyboard.claim_label, hook_from_claim: storyboard.hook_from_claim, roles: storyboard.roles, role_labels: storyboard.role_labels },
        ugc_structure_audit: structureAudit,
        max_shot_chars_per_sec: maxShotCps,
        muse_image_2_requests: keyframes.map((k) => ({ id: k.id, model: 'muse-image-2', aspect_ratio: '9:16', resolution: '2k', reference_images: keyframeReferenceInputsJs(k.id).map((r) => r.split(' ')[0]), prompt: k.prompt })),
        muse_video_2_requests: clips.map((c) => ({ id: c.id, model: 'muse-video-2', conditioning_mode: 'reference_images', duration: c.duration, aspect_ratio: '9:16', resolution: '720p', reference_image_urls: c.refs, prompt: c.prompt })),
      }, null, 2);

      document.querySelectorAll('[data-raw-copy]').forEach((b) => {
        b.onclick = () => { if (!b.disabled && !STUDIO_ERROR_LOCK) copyText(b.getAttribute('data-raw-copy'), '指示文をコピーしました'); };
      });
      document.querySelectorAll('[data-rm-sym]').forEach((b) => {
        b.onclick = () => {
          const sym = b.getAttribute('data-rm-sym');
          const sc = b.getAttribute('data-rm-scope');
          if (sc === 'genre' && MEMORY.genre_repairs[genre]) delete MEMORY.genre_repairs[genre][sym];
          if (sc === 'product' && MEMORY.product_repairs[pKey]) delete MEMORY.product_repairs[pKey][sym];
          saveMemory(MEMORY);
          compileStudio();
          showToast('改善メモの反映を1件外しました');
        };
      });
      document.querySelectorAll('[data-rm-custom]').forEach((b) => {
        b.onclick = () => {
          MEMORY.custom_rules.splice(Number(b.getAttribute('data-rm-custom')), 1);
          saveMemory(MEMORY);
          compileStudio();
          showToast('追加指示を解除しました');
        };
      });
    }

    // =========================================================================
    // UI EVENTS
    // =========================================================================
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

    document.getElementById('toggleNewCaseBtn').addEventListener('click', () => document.getElementById('researchDrawer').classList.toggle('open'));
    document.getElementById('closeDrawerBtn').addEventListener('click', () => document.getElementById('researchDrawer').classList.remove('open'));

    document.getElementById('fCaseSelect').addEventListener('change', (ev) => {
      STUDIO_ERROR_LOCK = '';
      ACTIVE_CASE_ID = ev.target.value;
      populateCaseAnglesAndDossier(CASES_MAP[ACTIVE_CASE_ID]);
      compileStudio();
    });

    document.getElementById('runAutoResearchBtn').addEventListener('click', async () => {
      const pIn = document.getElementById('rProductInput').value.trim();
      const urlIn = document.getElementById('rUrlInput').value.trim();
      const rawIn = document.getElementById('rRawInput').value.trim();
      const stBox = document.getElementById('researchStatusBox');
      const btn = document.getElementById('runAutoResearchBtn');

      stBox.classList.add('show');
      if (!pIn && !urlIn && !rawIn) {
        const emptyErr = '商品名、公開URL、または商品説明テキストのいずれかを入力してください。';
        STUDIO_ERROR_LOCK = emptyErr;
        stBox.textContent = '登録停止：' + emptyErr;
        compileStudio();
        showToast(emptyErr);
        return;
      }

      btn.disabled = true;
      let fetchedMd = '';
      let fetchErr = '';

      if (urlIn) {
        const safe = isSafePublicUrl(urlIn);
        if (!safe.ok) {
          fetchErr = safe.err;
        } else {
          stBox.textContent = '1/3 公開商品ページの内容を取得中...';
          const ctrl = new AbortController();
          const timer = setTimeout(() => ctrl.abort(), 7000);
          try {
            const resp = await fetch('https://r.jina.ai/' + urlIn, { signal: ctrl.signal });
            if (resp.ok) {
              const txt = await resp.text();
              if (txt.length >= 160 && !/captcha|verify you are human/i.test(txt.slice(0, 1500))) {
                fetchedMd = txt.slice(0, 18000);
              } else {
                fetchErr = '対象サイトのアクセス制限により直接取得できませんでした';
              }
            } else {
              fetchErr = 'HTTP ' + resp.status;
            }
          } catch {
            fetchErr = 'URL取得タイムアウト';
          } finally {
            clearTimeout(timer);
          }
        }
      }

      try {
        stBox.textContent = '2/3 商品の種類・容器の形・注意事項を整理中...';
        const newCase = buildCaseFromResearch(pIn, urlIn, rawIn, fetchedMd, fetchErr);
        STUDIO_ERROR_LOCK = '';
        let savedOk = true;
        if (!BUILTIN_IDS.has(newCase.case_id)) {
          USER_CASES[newCase.case_id] = newCase;
          savedOk = saveUserCases(USER_CASES);
        } else {
          CASES_MAP[newCase.case_id] = newCase;
        }
        ACTIVE_CASE_ID = newCase.case_id;
        renderCaseSelector();
        compileStudio();
        const dispTitle = newCase.formal_name || newCase.product;
        if (!savedOk) {
          stBox.textContent = '画面には反映しましたが、ブラウザの保存容量上限のため保存できていません。「追加した商品を保存」でファイルに保存してください。';
        } else if (newCase.readiness === 'ready') {
          stBox.textContent = '登録完了：「' + dispTitle + '」を登録しました。';
          showToast('「' + dispTitle + '」を登録しました');
        } else {
          stBox.textContent = '下書き保存：「' + dispTitle + '」はまだ具体的な特徴や口コミが足りないため、台本の出力を保留しています。説明文を1行以上足すか「Museで商品情報を調べる」を使ってください。';
        }
      } catch (err) {
        const errTxt = err.message || String(err);
        STUDIO_ERROR_LOCK = errTxt;
        stBox.textContent = '登録できませんでした：' + errTxt;
        compileStudio();
        showToast(errTxt);
      } finally {
        btn.disabled = false;
      }
    });

    document.getElementById('copyMuseResearchBtn').addEventListener('click', () => {
      const pIn = document.getElementById('rProductInput').value.trim();
      const urlIn = document.getElementById('rUrlInput').value.trim();
      if (!pIn && !urlIn) {
        showToast('商品名または商品ページのURLを入力してから押してください');
        return;
      }
      const safe = urlIn ? isSafePublicUrl(urlIn) : { ok: false, err: '' };
      if (urlIn && !safe.ok && !pIn) {
        const stBox = document.getElementById('researchStatusBox');
        stBox.classList.add('show');
        stBox.textContent = 'このURLは読み込めません：' + safe.err + '（商品名を入力してから押してください）';
        showToast(safe.err);
        return;
      }
      copyText(buildMuseDeepResearchPrompt(pIn, safe.ok ? urlIn : ''), 'Muse調査用の文章をコピーしました');
      const stBox = document.getElementById('researchStatusBox');
      stBox.classList.add('show');
      stBox.textContent = (urlIn && !safe.ok)
        ? '※限定公開のURLを除いて商品名だけでコピーしました。Meta Muse に貼り付けて調べてもらい、返ってきた結果を下の欄に貼ってください。'
        : 'コピー完了：Meta Muse に貼り付けて商品情報を調べてもらい、返ってきた結果を下の欄に貼り付けてください。';
    });

    document.getElementById('importMuseJsonBtn').addEventListener('click', () => {
      const raw = document.getElementById('rMuseJsonPaste').value.trim();
      const stBox = document.getElementById('researchStatusBox');
      if (!raw) {
        STUDIO_ERROR_LOCK = 'Museで調べた結果がまだ貼り付けられていません';
        stBox.classList.add('show');
        stBox.textContent = '登録できませんでした：' + STUDIO_ERROR_LOCK;
        compileStudio();
        showToast(STUDIO_ERROR_LOCK);
        return;
      }
      try {
        let obj;
        try {
          obj = JSON.parse(raw);
        } catch {
          const fenceRe = new RegExp(FENCE + '(?:json)?\\\\s*(\\\\{[\\\\s\\\\S]*?\\\\})\\\\s*' + FENCE);
          const fm = raw.match(fenceRe);
          const m = fm ? fm[1] : ((raw.match(/\\{[\\s\\S]*\\}/) || [])[0] || raw);
          obj = JSON.parse(m);
        }
        if (Array.isArray(obj) || (obj && typeof obj === 'object' && Array.isArray(obj.cases))) {
          const listP = Array.isArray(obj) ? obj : obj.cases;
          let cntR = 0;
          let cntL = 0;
          let cntRej = 0;
          let lastE = '';
          for (const item of listP) {
            if (!item || typeof item !== 'object') continue;
            const chk = validateImportedCase(item);
            const rc = chk.rec;
            if (!rc || !rc.product || !rc.case_id) { lastE = chk.err || 'product未入力'; cntRej++; continue; }
            if (!chk.ok) {
              lastE = chk.err;
              const exR = Boolean(CASES_MAP[rc.case_id] && CASES_MAP[rc.case_id].readiness === 'ready');
              if (exR || BUILTIN_IDS.has(rc.case_id)) { cntRej++; continue; }
              USER_CASES[rc.case_id] = rc;
              ACTIVE_CASE_ID = rc.case_id;
              cntL++;
              continue;
            }
            if (!BUILTIN_IDS.has(rc.case_id)) {
              USER_CASES[rc.case_id] = rc;
              CASES_MAP[rc.case_id] = rc;
            }
            ACTIVE_CASE_ID = rc.case_id;
            cntR++;
          }
          if ((cntR + cntL) > 0) saveUserCases(USER_CASES);
          if ((cntR + cntL) === 0) {
            STUDIO_ERROR_LOCK = lastE || '取込JSONに有効な案件データが含まれていません（0件）';
            stBox.classList.add('show');
            stBox.textContent = '取込拒否：' + STUDIO_ERROR_LOCK;
            compileStudio();
            showToast(STUDIO_ERROR_LOCK);
            return;
          }
          STUDIO_ERROR_LOCK = '';
          renderCaseSelector();
          compileStudio();
          if (cntR === 0) {
            stBox.classList.add('show');
            stBox.textContent = '取込拒否（出力ロック）：' + (lastE || '有効な確定済案件が0件です');
            showToast(lastE || '根拠保留としてロックしました');
          } else {
            document.getElementById('rMuseJsonPaste').value = '';
            document.getElementById('researchDrawer').classList.remove('open');
            showToast('商品データ ' + cntR + '件' + (cntL > 0 ? '（説明追加待ち ' + cntL + '件）' : '') + ' を登録しました');
          }
          return;
        }
        const checked = validateImportedCase(obj);
        if (!checked.ok) {
          const cid = checked.rec && checked.rec.case_id;
          const existingReady = Boolean(cid && CASES_MAP[cid] && CASES_MAP[cid].readiness === 'ready');
          if (checked.rec && checked.rec.product && cid && !BUILTIN_IDS.has(cid) && !existingReady) {
            USER_CASES[cid] = checked.rec;
            saveUserCases(USER_CASES);
            ACTIVE_CASE_ID = cid;
            STUDIO_ERROR_LOCK = '';
            renderCaseSelector();
            compileStudio();
          } else {
            STUDIO_ERROR_LOCK = checked.err + (existingReady ? '（登録済みの商品データは上書きせず保護しました）' : '');
            compileStudio();
          }
          stBox.classList.add('show');
          stBox.textContent = '登録を保留しました：' + checked.err;
          showToast(checked.err);
          return;
        }
        STUDIO_ERROR_LOCK = '';
        const validRec = checked.rec;
        let savedOk = true;
        if (!BUILTIN_IDS.has(validRec.case_id)) {
          USER_CASES[validRec.case_id] = validRec;
          savedOk = saveUserCases(USER_CASES);
        }
        ACTIVE_CASE_ID = validRec.case_id;
        renderCaseSelector();
        compileStudio();
        document.getElementById('rMuseJsonPaste').value = '';
        document.getElementById('researchDrawer').classList.remove('open');
        showToast(savedOk ? ('「' + (validRec.formal_name || validRec.product) + '」を登録しました') : '画面に反映しました（ブラウザに保存できなかったため「追加した商品を保存」で保存してください）');
      } catch {
        STUDIO_ERROR_LOCK = '貼り付けられたデータの形式を読み取れませんでした';
        stBox.classList.add('show');
        stBox.textContent = '登録できませんでした：' + STUDIO_ERROR_LOCK;
        compileStudio();
        showToast(STUDIO_ERROR_LOCK);
      }
    });

    // Export ONLY user-added cases (never pollutes team import with stale builtin copies)
    document.getElementById('exportCasesBtn').addEventListener('click', () => {
      const userList = Object.values(USER_CASES);
      const out = { schema: 'muse2.cases_db.v1', exported_at: new Date().toISOString(), cases: userList };
      const blob = new Blob([JSON.stringify(out, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'user_cases_db.json';
      a.click();
      URL.revokeObjectURL(a.href);
      showToast('追加した商品 ' + userList.length + '件 をファイルに保存しました');
    });

    document.getElementById('importCasesInput').addEventListener('change', (ev) => {
      const f = ev.target.files && ev.target.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const parsed = JSON.parse(String(reader.result));
          const list = Array.isArray(parsed) ? parsed : ((parsed && typeof parsed === 'object' && Array.isArray(parsed.cases)) ? parsed.cases : [parsed]);
          let cntReady = 0;
          let cntLocked = 0;
          let cntRejectedExisting = 0;
          let skippedBuiltin = 0;
          let lastError = '';
          for (const c of list) {
            if (!c || typeof c !== 'object') continue;
            const checked = validateImportedCase(c);
            const rec = checked.rec;
            if (!rec || !rec.product || !rec.case_id) { lastError = checked.err || 'product未入力'; cntRejectedExisting++; continue; }
            if (!checked.ok) {
              lastError = checked.err;
              const existingReady = Boolean(CASES_MAP[rec.case_id] && CASES_MAP[rec.case_id].readiness === 'ready');
              if (existingReady || BUILTIN_IDS.has(rec.case_id)) {
                cntRejectedExisting++;
                continue;
              }
              USER_CASES[rec.case_id] = rec;
              ACTIVE_CASE_ID = rec.case_id;
              cntLocked++;
              continue;
            }
            if (!BUILTIN_IDS.has(rec.case_id)) {
              USER_CASES[rec.case_id] = rec;
              CASES_MAP[rec.case_id] = rec;
            } else {
              skippedBuiltin++;
            }
            ACTIVE_CASE_ID = rec.case_id;
            cntReady++;
          }
          const savedOk = (cntReady + cntLocked) > 0 ? saveUserCases(USER_CASES) : true;
          if ((cntReady + cntLocked) === 0) {
            if (cntRejectedExisting > 0) {
              STUDIO_ERROR_LOCK = '取込拒否（既存の確定済案件は上書きせず保護しました）：' + lastError;
            } else if (skippedBuiltin > 0) {
              STUDIO_ERROR_LOCK = '初期内蔵案件と重複するデータのみのため新規取込は0件でした';
            } else {
              STUDIO_ERROR_LOCK = lastError || '取込ファイルに有効な案件データが含まれていません（0件）';
            }
          } else {
            STUDIO_ERROR_LOCK = '';
          }
          renderCaseSelector();
          compileStudio();
          showToast((savedOk ? '' : '[ブラウザ未保存] ') + '登録完了 ' + cntReady + '件 / 説明追加待ち ' + cntLocked + '件' + (cntRejectedExisting ? (' / 見送り ' + cntRejectedExisting + '件') : '') + (skippedBuiltin ? ('（初期商品と重複 ' + skippedBuiltin + '件除外）') : ''));
        } catch {
          STUDIO_ERROR_LOCK = '読み込んだファイルの形式が正しくありません';
          compileStudio();
          showToast(STUDIO_ERROR_LOCK);
        }
      };
      reader.readAsText(f);
    });

    document.getElementById('applyLearnBtn').addEventListener('click', () => {
      const caseRec = CASES_MAP[ACTIVE_CASE_ID] || Object.values(CASES_MAP)[0];
      if (!caseRec || caseRec.readiness !== 'ready') return;
      const product = caseRec.product;
      const pKey = product.toLowerCase();
      const genre = caseRec.proof_profile || 'skincare_serum';
      const angleId = document.getElementById('fAngle').value;
      const note = document.getElementById('fLearnNote').value.trim();
      const customRule = document.getElementById('fCustomRule').value.trim();

      const selectedChips = [...document.querySelectorAll('.symptom-chip.selected')].map((c) => c.dataset.sym);
      const isWin = selectedChips.includes('__WIN__');
      const syms = selectedChips.filter((s) => s !== '__WIN__');
      for (const s of inferSymptomsNegationSafe(note)) {
        if (!syms.includes(s)) syms.push(s);
      }

      if (!syms.length && !isWin && !customRule) {
        if (note) {
          showToast('メモを確認しました（問題なしの記録なので設定は変更していません）');
          document.getElementById('fLearnNote').value = '';
          return;
        }
        showToast('気になった点のボタンを選ぶか、追加したい英語の指示を入力してください');
        return;
      }

      MEMORY.learning_events_count = Number(MEMORY.learning_events_count || 0) + 1;
      let pacingShift = 0;
      for (const sId of syms) {
        const op = OPS[sId];
        if (!op) continue;
        if (sId === 'voice_cut_off' || sId === 'voice_too_slow_or_flat') pacingShift += Number(op.pacing_delta || 0);
        MEMORY.product_repairs[pKey] = MEMORY.product_repairs[pKey] || {};
        MEMORY.product_repairs[pKey][sId] = (MEMORY.product_repairs[pKey][sId] || 0) + 1;
        if (GLOBAL_SYMPTOMS.has(sId)) {
          MEMORY.genre_repairs[genre] = MEMORY.genre_repairs[genre] || {};
          MEMORY.genre_repairs[genre][sId] = (MEMORY.genre_repairs[genre][sId] || 0) + 1;
        }
        if (op.rotate_angle) {
          MEMORY.product_retired_angles[pKey] = MEMORY.product_retired_angles[pKey] || [];
          if (!MEMORY.product_retired_angles[pKey].includes(angleId)) MEMORY.product_retired_angles[pKey].push(angleId);
        }
      }
      if (Math.abs(pacingShift) > 0.001) {
        const cur = Number((MEMORY.genre_pacing_delta || {})[genre] || 0);
        MEMORY.genre_pacing_delta[genre] = Math.max(-2.4, Math.min(0.6, Number((cur + pacingShift).toFixed(2))));
      }
      if (customRule) {
        MEMORY.custom_rules.push({ product, genre, note, video2_rule: customRule, rule: customRule });
      }
      if (isWin) {
        MEMORY.product_winning_angles[pKey] = MEMORY.product_winning_angles[pKey] || [];
        if (!MEMORY.product_winning_angles[pKey].includes(angleId)) MEMORY.product_winning_angles[pKey].push(angleId);
        const curCps = Math.max(6.2, Math.min(9.2, 8.6 + Number((MEMORY.genre_pacing_delta || {})[genre] || 0)));
        MEMORY.winning_exemplars.push({ product, genre, angle_id: angleId, angle: angleId, gmv_roi: 'unmeasured', observed_cps: null, suggested_cps_cap: Number(Math.min(8.2, curCps - 0.4).toFixed(2)), note });
      }

      const memSaved = saveMemory(MEMORY);
      document.querySelectorAll('.symptom-chip.selected').forEach((c) => c.classList.remove('selected'));
      document.getElementById('fLearnNote').value = '';
      document.getElementById('fCustomRule').value = '';
      populateCaseAnglesAndDossier(caseRec);
      compileStudio();
      showToast(memSaved ? ('改善メモを反映して指示文を調整しました（' + MEMORY.learning_events_count + '回目）') : '画面上で更新しました（ブラウザに保存できなかったため「改善履歴を保存」で保存してください）');
    });

    document.getElementById('resetMemBtn').addEventListener('click', () => {
      MEMORY = defaultMemory();
      saveMemory(MEMORY);
      populateCaseAnglesAndDossier(CASES_MAP[ACTIVE_CASE_ID]);
      compileStudio();
      showToast('改善メモの調整を初期状態に戻しました');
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
          populateCaseAnglesAndDossier(CASES_MAP[ACTIVE_CASE_ID]);
          compileStudio();
          showToast('改善履歴ファイルを読み込みました');
        } catch {
          showToast('ファイルの形式を読み取れませんでした');
        }
      };
      reader.readAsText(f);
    });

    ['fAngle', 'fMode', 'fPersona', 'fOffer', 'fOfferText', 'fLine1', 'fLine2', 'fLine3'].forEach((id) => {
      const el = document.getElementById(id);
      el.addEventListener('input', compileStudio);
      el.addEventListener('change', compileStudio);
    });

    document.querySelectorAll('[data-copy-target]').forEach((btn) => {
      btn.addEventListener('click', () => {
        if (btn.disabled || STUDIO_ERROR_LOCK) return;
        const target = document.getElementById(btn.getAttribute('data-copy-target'));
        if (target) copyText(target.textContent, 'コピーしました');
      });
    });
    document.getElementById('copyMasterTopBtn').onclick = (e) => { if (!e.currentTarget.disabled && !STUDIO_ERROR_LOCK) copyText(document.getElementById('preMaster').textContent, 'Muse用の指示文をコピーしました'); };
    document.getElementById('copyActiveMasterBtn').onclick = (e) => { if (!e.currentTarget.disabled && !STUDIO_ERROR_LOCK) copyText(document.getElementById('preMaster').textContent, 'Muse用の指示文をコピーしました'); };
    document.getElementById('rawLlmsBtn').href = PUBLIC_BASE + '/llms.txt';

    document.getElementById('preSpaceInstall').textContent =
      PUBLIC_BASE + '/llms.txt と ' + PUBLIC_BASE + '/data/cases_db.v1.json と ' + PUBLIC_BASE + '/data/auto_research_brain.v1.json と ' + PUBLIC_BASE + '/data/muse2_prompt_brain.v1.json と ' + PUBLIC_BASE + '/data/ugc_structure_brain.v1.json を読み、私の Muse の中に固定して使える専用ツール（Space）『TikTok Shop 動画作成スタジオ』を作成してください。使う人が専門用語で迷わないよう「悩み・アピールポイント」の手入力欄は作らず、①【商品を追加】商品名またはURLを入れるだけでWeb検索して商品の特徴・容器の形・口コミの傾向・避けるべき表現を自動で整理して保存し、情報が足りない時は想像で作らず確認を求める機能、②【すぐ動画を作る】保存した商品と切り口を選び、商品の実物写真（大文字 @Image1）を添えるだけで、セリフに合わせて各カットの役割（冒頭の困りごと → 2文目で言ったことを画で見せる → 声を止めて結果を映す → 最後に左下を指す）を決めたうえで STEP 1（画像1は @Image1 のみ、画像2・3は @Image1 と出来上がった画像1を参照する基準画像3枚）＋ STEP 2（reference_images・カットが変わっても同じ人物のまま・セリフの長さに合わせた秒数割り・BGMなしの動画）を作成し、崩れがあれば作り直してから出す機能、③【改善メモ】気になった崩れや好評だった結果を記録して次回の指示文に自動で反映する機能を備えた、分かりやすい画面にしてください。';

    document.getElementById('preQuickChat').textContent =
      PUBLIC_BASE + '/llms.txt を読み、添付した商品の実物写真を大文字 @Image1 として固定して TikTok Shop 用の紹介動画を作成してください。対象商品：【ここに商品名または商品ページURLを入力（未登録の商品の場合は、先にWeb検索で公式仕様・容器の形・実際の口コミ・薬機法などの注意点を調べ、情報が足りない場合は想像で作らず確認してください）】。一番伝わりやすい1場面の切り口で、STEP 1（画像1は @Image1 のみ、画像2・3は @Image1 と出来上がった画像1を参照する Muse Image 2 基準画像3枚）→ STEP 2（reference_images・カットが変わっても同じ人物のまま・セリフの長さに合わせた秒数割り・BGMなしの Muse Video 2 動画3本）を作成し、崩れがないか確認してから出してください。';

    function inlineMd(s) {
      let out = escHtml(s);
      out = out.replace(new RegExp(BT + '([^' + BT + ']+)' + BT, 'g'), '<code>$1</code>');
      out = out.replace(/\\*\\*([^*]+)\\*\\*/g, '<strong>$1</strong>');
      out = out.replace(/\\[([^\\]]+)\\]\\((https?:\\/\\/[^)]+)\\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
      return out;
    }
    function renderMd(md) {
      const cleanedMd = String(md || '').replace(/\\r\\n/g, '\\n').replace(/^---\\n[\\s\\S]*?\\n---\\n+/, '');
      const lines = cleanedMd.split('\\n');
      let out = '';
      let i = 0;
      while (i < lines.length) {
        const ln = lines[i];
        if (ln.startsWith(FENCE)) {
          const buf = []; i++;
          while (i < lines.length && !lines[i].startsWith(FENCE)) { buf.push(lines[i]); i++; }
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
      document.getElementById('docPathLabel').textContent = doc.title;
      document.getElementById('docRender').innerHTML = renderMd(doc.raw);
      document.getElementById('openDocRawLink').href = PUBLIC_BASE + '/' + doc.path;
      document.getElementById('copyDocRawBtn').onclick = () => copyText(doc.raw, '文章をコピーしました');
    }
    document.querySelectorAll('.doc-nav-btn').forEach((b) => b.addEventListener('click', () => selectDoc(b.dataset.doc)));

    renderCaseSelector();
    compileStudio();
    selectDoc('case-golden-plan');
  </script>
</body>
</html>`;

fs.writeFileSync(path.join(DIST_DIR, 'index.html'), html, 'utf8');

const sizeKb = (Buffer.byteLength(html, 'utf8') / 1024).toFixed(1);
const llmsKb = (Buffer.byteLength(expandedLlms, 'utf8') / 1024).toFixed(1);
console.log(`Built dist/ successfully (BASE_URL=${BASE_URL})`);
console.log(`- index.html (Muse 2 Auto-Research & Self-Learning Studio v7.4): ${sizeKb} KB`);
console.log(`- llms.txt: ${llmsKb} KB`);
console.log(`- Builtin cases: ${builtinCasesDb.length}, Physical mechanics: ${Object.keys(researchBrain.container_mechanics).length}, DB videos: ${compactDb.length}`);
