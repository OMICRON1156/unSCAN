/* unSCAN (powered by Paddle OCR) - Frontend Controller (Fluent Design 2) */

const ICONS = {
  doc: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 2.5h5.8L15.5 6.7V16a1.5 1.5 0 01-1.5 1.5h-8.5A1.5 1.5 0 014 16V4a1.5 1.5 0 011.5-1.5z"/><path d="M11 2.5v4.5h4.5M7 10.5h6M7 13.5h4.2"/></svg>`,
  folder: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 5.5A1.5 1.5 0 014 4h3.6l1.7 1.8H16A1.5 1.5 0 0117.5 7.3v7.2A1.5 1.5 0 0116 16H4a1.5 1.5 0 01-1.5-1.5v-9z"/></svg>`,
  dropUpload: `<svg width="40" height="40" viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 12.5v18a4 4 0 004 4h12.5" stroke-opacity="0.52"/><path d="M15.5 6.5h10.8l6.2 6.2v15.8a3.5 3.5 0 01-3.5 3.5H15.5a3.5 3.5 0 01-3.5-3.5V10a3.5 3.5 0 013.5-3.5z" fill="currentColor" fill-opacity="0.10"/><path d="M26 6.5V13h6.5"/><path d="M17.5 19h9.5M17.5 23.8h6.2"/></svg>`,
  key: `<svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="10" r="3.5"/><path d="M10.5 10H17.5M14.5 10v2.5M17 10v2"/></svg>`,
  sun: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.1M12 19.3v2.1M2.6 12h2.1M19.3 12h2.1M5.35 5.35l1.5 1.5M17.15 17.15l1.5 1.5M18.65 5.35l-1.5 1.5M6.85 17.15l-1.5 1.5"/></svg>`,
  moon: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20.2 14.6A7.8 7.8 0 019.4 3.8a8.6 8.6 0 1010.8 10.8z"/></svg>`,
  power: `<svg width="15" height="15" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M10 3v6M6.2 5.4a6 6 0 107.6 0"/></svg>`,
  cpu: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="5" width="10" height="10" rx="1.5"/><path d="M8 2.5V5M12 2.5V5M8 15v2.5M12 15v2.5M2.5 8H5M2.5 12H5M15 8h2.5M15 12h2.5"/></svg>`,
  outputFormat: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 2.5h5.8L15.5 6.7V16a1.5 1.5 0 01-1.5 1.5h-8.5A1.5 1.5 0 014 16V4a1.5 1.5 0 011.5-1.5z"/><path d="M11 2.5v4.5h4.5M7 11h6M7 14h4"/></svg>`,
  resize: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="12" height="14" rx="1.5"/><path d="M7 7h6M7 10h6M7 13h4"/></svg>`,
  layers: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 3.5L17 7l-7 3.5L3 7l7-3.5z"/><path d="M3 10.5L10 14l7-3.5M3 13.8L10 17.3l7-3.5"/></svg>`,
  contrast: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="10" cy="10" r="6.5"/><path d="M10 3.5v13a6.5 6.5 0 000-13z" fill="currentColor" stroke="none"/></svg>`,
  database: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="10" cy="5.2" rx="6.5" ry="2.4"/><path d="M3.5 5.2v9.6c0 1.3 2.9 2.4 6.5 2.4s6.5-1.1 6.5-2.4V5.2"/><path d="M3.5 10c0 1.3 2.9 2.4 6.5 2.4s6.5-1.1 6.5-2.4"/></svg>`,
  play: `<svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor"><path d="M4.2 2.8a.75.75 0 011.14-.64l8 5.2a.75.75 0 010 1.28l-8 5.2A.75.75 0 014.2 13.2V2.8z"/></svg>`,
  pause: `<svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor"><rect x="3.5" y="2.8" width="3" height="10.4" rx="0.8"/><rect x="9.5" y="2.8" width="3" height="10.4" rx="0.8"/></svg>`,
  chevronDown: `<svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 6l4.5 4.5L12.5 6"/></svg>`,
  chevronUp: `<svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 10L8 5.5l4.5 4.5"/></svg>`,
  terminal: `<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="3.5" width="15" height="13" rx="2"/><path d="M6 8l2.5 2.2L6 12.4M10.5 12.5H14"/></svg>`,
  folderOpen: `<svg width="15" height="15" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 6A1.5 1.5 0 014 4.5h3.5l1.6 1.7H15a1.5 1.5 0 011.5 1.5V9M2.5 6v8.5A1.5 1.5 0 004 16h11.3a1.5 1.5 0 001.46-1.15l1.1-4.6A1.2 1.2 0 0016.7 8.8H5.4a1.5 1.5 0 00-1.46 1.15L2.5 14.5"/></svg>`,
  folderEdit: `<svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 5.8A1.5 1.5 0 014 4.3h3.4l1.6 1.7H16a1.5 1.5 0 011.5 1.5v2.2M2.5 5.8v8.4A1.5 1.5 0 004 15.7h5.2"/><path d="M12.2 15.8l4.5-4.5 1.5 1.5-4.5 4.5-2 .5.5-2z"/></svg>`,
  copy: `<svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="7" y="7" width="9.5" height="9.5" rx="1.8"/><path d="M13 7V5.3A1.8 1.8 0 0011.2 3.5H5.3A1.8 1.8 0 003.5 5.3v5.9A1.8 1.8 0 005.3 13H7"/></svg>`,
  close: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M4 4l8 8M12 4l-8 8"/></svg>`,
  trash: `<svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 5.5h13M8 3.5h4M6 5.5l.8 10.2a1.2 1.2 0 001.2 1.1h4a1.2 1.2 0 001.2-1.1L14 5.5"/></svg>`,
  arrowUp: `<svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 15V5M6 9l4-4 4 4"/></svg>`,
  arrowDown: `<svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 5v10M6 11l4 4 4-4"/></svg>`,
  retry: `<svg width="14" height="14" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 10a5.5 5.5 0 109.4-3.9M14.5 3.5v3.2h-3.2"/></svg>`,
  warnFilled: `<svg width="18" height="18" viewBox="0 0 20 20" fill="currentColor"><path d="M10 2a8 8 0 100 16 8 8 0 000-16zm0 4.5a.9.9 0 01.9.9v3.8a.9.9 0 01-1.8 0V7.4a.9.9 0 01.9-.9zm0 8a1 1 0 110-2 1 1 0 010 2z"/></svg>`,
  infoFilled: `<svg width="18" height="18" viewBox="0 0 20 20" fill="currentColor"><path d="M10 2a8 8 0 100 16 8 8 0 000-16zm0 4.2a1 1 0 110 2 1 1 0 010-2zm.9 3.6v4.6a.9.9 0 01-1.8 0V9.8a.9.9 0 011.8 0z"/></svg>`,
  inbox: `<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13V6a2 2 0 012-2h12a2 2 0 012 2v7"/><path d="M4 13h4.2l1.6 2.5h4.4L15.8 13H20v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5z"/></svg>`
};

const ENGINES = [
  { id: 'PP-StructureV3', name: 'PP-StructureV3', badge: '推荐' },
  { id: 'PP-OCRv5', name: 'PP-OCRv5', badge: '备用' }
];

const OPTION_TIPS = {
  engine: 'PP-StructureV3 能同时识别版面、表格和印刷页码，效果最好；若主引擎额度用尽，可切换到 PP-OCRv5 备用。每 50 页会自动保存断点缓存。',
  output: '可自由选择同时输出可搜索双层 PDF 与干净 Markdown，或只输出其中一种，成品自动保存在原 PDF 所在文件夹。',
  normalize_size: '把扫描书里大小参差不齐的页面自动统一成整齐尺寸；遇到横版跨页会先识别，再将图文同步顺时针旋转 90°。',
  force_overwrite: '关闭时会自动跳过原本就有文字的页面以节省额度；如果旧 PDF 文字层错乱，打开此开关即可无损清除并重新识别。',
  ccitt_compress: '保持原图分辨率不变，将页面无损转为极小体积的纯黑白图像，特别适合纯文字学术书籍和影印史料。'
};

const OUTPUT_FORMATS = [
  { id: 'both', label: '同时输出 PDF 与 MD', chip: 'PDF + MD', badge: '默认', accent: true },
  { id: 'pdf', label: '仅输出双层 PDF', chip: '仅 PDF', badge: '_OCR.pdf', accent: false },
  { id: 'md', label: '仅输出 Markdown', chip: '仅 MD', badge: '_OCR.md', accent: false }
];

let appState = {
  is_desktop: false,
  platform: 'windows',
  theme: 'light',
  options: {
    engine: 'PP-StructureV3',
    output_format: 'both',
    normalize_size: true,
    force_overwrite: false,
    ccitt_compress: false,
    chunk_pages: 50
  },
  options_locked: false,
  appearance: {
    acrylic_enabled: true,
    acrylic_tint_opacity_light: 0.72,
    acrylic_tint_opacity_dark: 0.70
  },
  token_summary: { total: 0, available: 0, current_index: null },
  tokens: [],
  queue_running: false,
  queue_started: false,
  pause_requested: false,
  paused_by_quota: false,
  tokens_exhausted_alert: false,
  exhausted_message: '',
  next_quota_reset_at: '',
  recoverable_count: 0,
  recoverable_preview: [],
  log_file_name: '',
  cache_info: { cache_dir: '', total_bytes: 0, total_mb: 0, file_count: 0, book_dirs: 0, chunk_count: 0 },
  total_files: 0,
  total_pages: 0,
  done_pages: 0,
  tasks: [],
  logs: []
};

const DEFAULT_VISIBLE_TASKS = 5;

const ui = {
  setupExpanded: true,
  logExpanded: false,
  openCombo: null,
  dropActive: false,
  taskFilter: 'all',
  queueExpandedAll: false,
  testingTokenId: null,
  testingAll: false,
  themeSwitching: false
};

const pickerState = {
  candidates: [],
  tree: [],
  viewTree: [],
  collapsedDirs: new Set(),
  hasSubfolders: false,
  selectedPaths: new Set(),
  searchQuery: '',
  ocrConflictCount: 0,
  ignoredOcr: 0
};

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function fmtDuration(sec) {
  if (!sec || sec <= 0) return '—';
  const total = Math.floor(sec);
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
}

function liveTaskElapsedSec(task) {
  if (!task) return 0;
  if (task.status === 'running' && task.started_at) {
    const live = (Date.now() / 1000) - Number(task.started_at);
    return Math.max(Number(task.elapsed_sec || 0), live, 1);
  }
  return Number(task.elapsed_sec || 0);
}

function updateRunningTaskTimers() {
  const tasks = appState.tasks || [];
  for (const t of tasks) {
    if (t.status !== 'running') continue;
    const el = document.querySelector(`[data-task-elapsed="${t.id}"]`);
    if (el) {
      el.textContent = fmtDuration(liveTaskElapsedSec(t));
    }
  }
}

function helpTipHtml(text) {
  return `
    <span class="help-tip-wrap">
      <button type="button" class="help-tip-btn" tabindex="0" aria-label="查看说明">?</button>
      <span class="help-tip-popover" role="tooltip">${esc(text)}</span>
    </span>
  `;
}

function fmtBytes(bytes) {
  const n = Number(bytes || 0);
  if (n <= 0) return '0 KB';
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / (1024 * 1024)).toFixed(2)} MB`;
}

function formatCountdownToMidnight() {
  const now = new Date();
  const nextMidnight = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1, 0, 0, 0, 0);
  const diffMs = Math.max(0, nextMidnight.getTime() - now.getTime());
  const totalMin = Math.ceil(diffMs / 60000);
  const h = Math.floor(totalMin / 60);
  const m = totalMin % 60;
  if (h <= 0) return `${m} 分钟`;
  if (m === 0) return `${h} 小时`;
  return `${h} 小时 ${m} 分钟`;
}

function classifyTaskFilter(task) {
  if (task.status === 'done') return 'done';
  if (task.status === 'error') return 'error';
  return 'pending';
}

function getFilteredAndSortedTasks() {
  const tasks = appState.tasks || [];
  let list = tasks;
  if (ui.taskFilter === 'pending') {
    list = tasks.filter(t => classifyTaskFilter(t) === 'pending');
  } else if (ui.taskFilter === 'done') {
    list = tasks.filter(t => t.status === 'done');
  } else if (ui.taskFilter === 'error') {
    list = tasks.filter(t => t.status === 'error');
  }

  // Under '全部': running pinned to top, unfinished/error in middle, done auto-sunk to bottom
  if (ui.taskFilter === 'all') {
    const running = [];
    const activeOthers = [];
    const doneList = [];
    for (const t of list) {
      if (t.status === 'running') running.push(t);
      else if (t.status === 'done') doneList.push(t);
      else activeOthers.push(t);
    }
    return running.concat(activeOthers, doneList);
  }

  // Under '待识别': running pinned to top
  if (ui.taskFilter === 'pending') {
    const running = [];
    const others = [];
    for (const t of list) {
      if (t.status === 'running') running.push(t);
      else others.push(t);
    }
    return running.concat(others);
  }

  return list;
}

function setTaskFilter(filterKey) {
  ui.taskFilter = filterKey;
  ui.queueExpandedAll = false;
  renderMain();
}

function toggleQueueExpandAll() {
  ui.queueExpandedAll = !ui.queueExpandedAll;
  renderMain();
}

function statusPillClass(status) {
  if (status === 'done') return 'w-pill-ok';
  if (status === 'running') return 'w-pill-info';
  if (status === 'resume' || status === 'paused') return 'w-pill-warn';
  if (status === 'error') return 'w-pill-err';
  return 'w-pill-wait';
}

let toastTimer = null;
function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.remove('hidden');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add('hidden'), 2800);
}

async function api(url, method = 'GET', body = null) {
  const opts = { method, headers: {} };
  if (body !== null) {
    opts.headers['Content-Type'] = 'application/json';
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(url, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || data.message || `HTTP ${res.status}`);
  }
  return data;
}

function applyAppearance() {
  const isDesktop = Boolean(appState.is_desktop);
  const platform = appState.platform || 'windows';
  const hasWinChrome = isDesktop && platform === 'windows';
  const app = appState.appearance || {};
  const lightOpacity = Number(app.acrylic_tint_opacity_light ?? 0.72);
  const darkOpacity = Number(app.acrylic_tint_opacity_dark ?? 0.70);
  const acrylicOn = hasWinChrome && app.acrylic_enabled !== false;

  document.documentElement.style.setProperty('--acrylic-tint-light', String(lightOpacity));
  document.documentElement.style.setProperty('--acrylic-tint-dark', String(darkOpacity));
  document.body.classList.toggle('is-desktop', hasWinChrome);
  document.body.classList.toggle('has-acrylic', acrylicOn);

  const titlebar = document.getElementById('win-titlebar');
  if (titlebar) {
    titlebar.classList.toggle('hidden', !hasWinChrome);
  }
}

function applySnapshot(snap) {
  if (!snap) return;
  appState = snap;
  document.body.setAttribute('data-theme', appState.theme || 'light');
  applyAppearance();
  renderMain();
  renderTokenDialogList();
}

function activeOptionChipsHtml() {
  const opts = appState.options || {};
  const fmtId = opts.output_format || 'both';
  const fmt = OUTPUT_FORMATS.find(f => f.id === fmtId) || OUTPUT_FORMATS[0];
  const mdOnly = fmtId === 'md';
  const chips = [
    `<span class="w-tag w-tag-accent">${esc(opts.engine || 'PP-StructureV3')}</span>`,
    `<span class="w-tag">${esc(fmt.chip)}</span>`
  ];
  if (!mdOnly && opts.normalize_size) chips.push(`<span class="w-tag">统一页面尺寸</span>`);
  if (opts.force_overwrite) chips.push(`<span class="w-tag">强制覆盖文字</span>`);
  if (!mdOnly && opts.ccitt_compress) chips.push(`<span class="w-tag">CCITT 黑白</span>`);
  if (appState.options_locked) chips.push(`<span class="w-tag w-tag-warn">处理中已锁定</span>`);
  return chips.join('');
}

function fluentEngineComboHtml() {
  const engineId = appState.options.engine || 'PP-StructureV3';
  const current = ENGINES.find(e => e.id === engineId) || ENGINES[0];
  const locked = Boolean(appState.options_locked);
  const isOpen = !locked && ui.openCombo === 'engine';
  return `
    <div class="w-combo" id="engine-combo">
      <button type="button"
              class="w-combo-trigger"
              aria-haspopup="listbox"
              aria-expanded="${isOpen}"
              title="${locked ? '处理队列进行中，等待全部完成或清空队列后可调整' : '切换 PaddleOCR 识别引擎'}"
              ${locked ? 'disabled' : ''}
              onclick="event.stopPropagation(); toggleComboMenu('engine')">
        <span style="display:flex;align-items:center;gap:6px;min-width:0;overflow:hidden;">
          <span style="font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${esc(current.name)}</span>
          <span class="w-tag ${current.id === 'PP-StructureV3' ? 'w-tag-accent' : ''}">${esc(current.badge)}</span>
        </span>
        <span class="w-combo-chevron">${ICONS.chevronDown}</span>
      </button>
      ${isOpen ? `
        <div class="w-combo-flyout" role="listbox" onclick="event.stopPropagation()">
          ${ENGINES.map(opt => {
            const selected = opt.id === engineId;
            return `
              <button type="button"
                      role="option"
                      aria-selected="${selected}"
                      class="w-combo-item ${selected ? 'is-selected' : ''}"
                      onclick="selectEngine('${opt.id}')">
                <span class="combo-item-title">${esc(opt.name)}</span>
                <span class="w-tag ${opt.id === 'PP-StructureV3' ? 'w-tag-accent' : ''}">${esc(opt.badge)}</span>
              </button>
            `;
          }).join('')}
        </div>
      ` : ''}
    </div>
  `;
}

function fluentOutputComboHtml() {
  const fmtId = appState.options.output_format || 'both';
  const current = OUTPUT_FORMATS.find(f => f.id === fmtId) || OUTPUT_FORMATS[0];
  const locked = Boolean(appState.options_locked);
  const isOpen = !locked && ui.openCombo === 'output';
  return `
    <div class="w-combo" id="output-combo">
      <button type="button"
              class="w-combo-trigger"
              aria-haspopup="listbox"
              aria-expanded="${isOpen}"
              title="${locked ? '处理队列进行中，等待全部完成或清空队列后可调整' : '选择输出文件格式'}"
              ${locked ? 'disabled' : ''}
              onclick="event.stopPropagation(); toggleComboMenu('output')">
        <span style="display:flex;align-items:center;gap:6px;min-width:0;overflow:hidden;">
          <span style="font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${esc(current.label)}</span>
          <span class="w-tag ${current.accent ? 'w-tag-accent' : ''}">${esc(current.badge)}</span>
        </span>
        <span class="w-combo-chevron">${ICONS.chevronDown}</span>
      </button>
      ${isOpen ? `
        <div class="w-combo-flyout" role="listbox" onclick="event.stopPropagation()">
          ${OUTPUT_FORMATS.map(opt => {
            const selected = opt.id === fmtId;
            return `
              <button type="button"
                      role="option"
                      aria-selected="${selected}"
                      class="w-combo-item ${selected ? 'is-selected' : ''}"
                      onclick="selectOutputFormat('${opt.id}')">
                <span class="combo-item-title">${esc(opt.label)}</span>
                <span class="w-tag ${opt.accent ? 'w-tag-accent' : ''}">${esc(opt.badge)}</span>
              </button>
            `;
          }).join('')}
        </div>
      ` : ''}
    </div>
  `;
}

function settingRowToggle(icon, title, tipText, key, pdfOnly = false) {
  const on = Boolean(appState.options[key]);
  const locked = Boolean(appState.options_locked);
  const mdOnly = (appState.options.output_format || 'both') === 'md';
  const muted = !locked && pdfOnly && mdOnly;
  const disabled = locked || muted;
  const rowCls = locked ? 'is-locked' : (muted ? 'is-muted' : '');
  const tip = locked
    ? '处理队列进行中，等待全部完成或清空队列后可调整'
    : (muted ? '仅输出 Markdown 模式下不生成 PDF，此项已自动忽略' : title);
  return `
    <div class="w-expander-item ${rowCls}">
      <div class="expander-header-left">
        <span class="expander-icon">${icon}</span>
        <span class="expander-title">${esc(title)}</span>
        ${helpTipHtml(tipText)}
      </div>
      <button type="button"
              role="switch"
              aria-label="${esc(title)}"
              aria-checked="${on}"
              title="${esc(tip)}"
              ${disabled ? 'disabled' : ''}
              onclick="toggleOption('${key}')"
              class="w-toggle"></button>
    </div>
  `;
}

function cacheAndLogsCardHtml(lastLog) {
  const ci = appState.cache_info || {};
  const totalBytes = Number(ci.total_bytes || 0);
  const bookDirs = Number(ci.book_dirs || 0);
  const chunkCount = Number(ci.chunk_count || 0);
  const isEmpty = totalBytes === 0 && bookDirs === 0 && Number(ci.file_count || 0) === 0;
  const clearDisabled = appState.queue_running || isEmpty;
  const clearTitle = appState.queue_running
    ? '当前正在识别中，请先暂停或等待完成后再清空缓存'
    : (isEmpty ? '当前缓存目录已为空' : '清空全部中间分包与断点缓存');

  return `
    <section class="section-block">
      <div class="section-heading-row">
        <span class="section-heading">缓存与运行日志</span>
      </div>
      <div class="w-settings-card utility-card">
        <!-- Cache Row (Swapped: Clear Cache on left, Open Cache Folder on right) -->
        <div class="utility-row">
          <div class="utility-row-left">
            <span class="expander-icon">${ICONS.database}</span>
            <div class="setting-text">
              <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
                <span class="expander-title" style="font-size:13px;font-weight:500;">OCR 缓存与中间文件</span>
                <span class="w-tag">${isEmpty ? '当前为空' : `当前占用 ${fmtBytes(totalBytes)}`}</span>
                ${chunkCount > 0 ? `<span class="w-tag">${chunkCount} 个断点分包</span>` : ''}
                ${bookDirs > 0 ? `<span class="w-tag">${bookDirs} 个缓存目录</span>` : ''}
              </div>
              ${ci.cache_dir ? `<div class="cache-path-text" title="${esc(ci.cache_dir)}">存放位置：${esc(ci.cache_dir)}</div>` : ''}
            </div>
          </div>
          <div class="utility-row-actions">
            <button type="button"
                    onclick="openClearCacheDialog()"
                    class="w-btn-std btn-sm"
                    title="${esc(clearTitle)}"
                    ${clearDisabled ? 'disabled' : ''}>
              ${ICONS.trash}
              <span>清空缓存</span>
            </button>
            <button type="button"
                    onclick="openChangeCacheDirDialog()"
                    class="w-btn-std btn-sm"
                    title="${appState.queue_running ? '当前正在识别中，请先暂停或等待完成后再修改缓存目录' : '修改 OCR 断点分包与中间文件的存放目录'}"
                    ${appState.queue_running ? 'disabled' : ''}>
              ${ICONS.folderEdit}
              <span>修改目录</span>
            </button>
            <button type="button" onclick="openCacheDir()" class="w-btn-std btn-sm">
              ${ICONS.folderOpen}
              <span>打开缓存目录</span>
            </button>
          </div>
        </div>

        <!-- Run Logs Row (No inner divider; Swapped & Standardized: Expand Logs on left, Open Log Folder on right) -->
        <div class="utility-row">
          <div class="utility-row-left">
            <span class="expander-icon">${ICONS.terminal}</span>
            <span style="font-size:13px;font-weight:500;flex-shrink:0;">运行日志</span>
            <span class="log-preview">${esc(lastLog)}</span>
          </div>
          <div class="utility-row-actions">
            ${ui.logExpanded ? `
              <button type="button" onclick="copyLogs()" class="w-btn-std btn-sm">
                ${ICONS.copy}
                <span>复制日志</span>
              </button>
            ` : ''}
            <button type="button"
                    onclick="toggleLogExpander()"
                    class="w-btn-std btn-sm"
                    aria-expanded="${ui.logExpanded}">
              <span>${ui.logExpanded ? '收起日志' : '展开日志'}</span>
              ${ui.logExpanded ? ICONS.chevronUp : ICONS.chevronDown}
            </button>
            <button type="button" onclick="openLogsDir()" class="w-btn-std btn-sm">
              ${ICONS.folderOpen}
              <span>打开日志目录</span>
            </button>
          </div>
        </div>

        ${ui.logExpanded ? `
          <div id="log-scroll-box" class="log-content utility-log-box">
            ${appState.logs.map(line => `<div class="log-line">${esc(line)}</div>`).join('')}
          </div>
        ` : ''}
      </div>
    </section>
  `;
}

function renderMain() {
  const root = document.getElementById('app-root');
  const ts = appState.token_summary || { total: 0, available: 0, current_index: null };
  const totalPct = appState.total_pages > 0
    ? Math.min(100, Math.round((appState.done_pages / appState.total_pages) * 100))
    : 0;
  const lastLog = appState.logs.length > 0 ? appState.logs[appState.logs.length - 1] : '等待任务加入...';

  root.innerHTML = `
    <!-- Win11 Page Header (Scheme A: unSCAN | 2-line powered by / Paddle OCR + Hand-drawn Sun/Moon Icon) -->
    <header class="page-header">
      <div class="header-title-group">
        <div class="brand-lockup" aria-label="unSCAN powered by Paddle OCR">
          <h1 class="brand-wordmark"><span class="brand-un">un</span><span class="brand-scan">SCAN</span></h1>
          <span class="brand-divider-v" aria-hidden="true"></span>
          <span class="brand-sub-stack">
            <span class="brand-sub-top">powered by</span>
            <span class="brand-sub-bottom">Paddle OCR</span>
          </span>
        </div>
        <span class="status-pill w-pill-ok is-live">
          <span class="status-dot"></span>服务运行中
        </span>
      </div>

      <div class="header-actions">
        <button type="button" onclick="openTokenDialog()" class="w-btn-std">
          ${ICONS.key}
          <span>API Key 管理</span>
          <span class="w-tag ${ts.available > 0 ? 'w-tag-accent' : ''}">${ts.available}/${ts.total} 可用</span>
          ${ts.current_index ? `<span class="w-tag">#${ts.current_index}</span>` : ''}
        </button>
        <button type="button"
                id="btn-theme-toggle"
                onclick="toggleTheme(event)"
                class="w-btn-std theme-icon-btn"
                title="${appState.theme === 'light' ? '切换到深色模式' : '切换到浅色模式'}"
                aria-label="${appState.theme === 'light' ? '切换到深色模式' : '切换到浅色模式'}">
          ${appState.theme === 'light' ? ICONS.moon : ICONS.sun}
        </button>
        ${!appState.is_desktop ? `
          <button type="button" onclick="shutdownService()" class="w-btn-subtle">
            ${ICONS.power}
            <span>退出服务</span>
          </button>
        ` : ''}
      </div>
    </header>

    <!-- WinUI 3 InfoBar: Previous Unfinished Batch Recovery -->
    ${appState.recoverable_count > 0 ? `
      <div class="infobar-info">
        <div class="infobar-left">
          <span class="infobar-info-icon">${ICONS.infoFilled}</span>
          <div>
            <div class="infobar-title">检测到上一批还有 ${appState.recoverable_count} 本未完工的文件</div>
            <div class="chip-row" style="margin-top:4px;">
              ${(appState.recoverable_preview || []).map(name => `<span class="w-tag">${esc(name)}</span>`).join('')}
              ${appState.recoverable_count > 3 ? `<span class="w-tag">等共 ${appState.recoverable_count} 本</span>` : ''}
            </div>
          </div>
        </div>
        <div class="infobar-actions">
          <button type="button" onclick="restorePreviousSession()" class="w-btn-accent btn-sm">一键恢复队列</button>
          <button type="button" onclick="dismissRecoverableSession()" class="w-btn-subtle btn-sm">忽略</button>
        </div>
      </div>
    ` : ''}

    <!-- WinUI 3 InfoBar: All Tokens Exhausted -->
    ${appState.tokens_exhausted_alert ? `
      <div class="infobar-warn">
        <div class="infobar-left">
          <span class="infobar-icon">${ICONS.warnFilled}</span>
          <div>
            <div class="infobar-title">所有令牌今日额度已耗尽，任务队列已安全暂停</div>
            <div class="infobar-desc">${esc(appState.exhausted_message || '已完成的 50 页分包结果已落盘保存，不会重复扣费。')}</div>
            <div class="chip-row" style="margin-top:6px;">
              <span class="w-tag w-tag-warn">预计 ${formatCountdownToMidnight()}后（凌晨 00:00）自动刷新额度</span>
              ${appState.paused_by_quota ? `<span class="w-tag">保持软件开启将在刷新后自动续跑</span>` : ''}
            </div>
          </div>
        </div>
        <div class="infobar-actions">
          <button type="button" onclick="openTokenDialog()" class="w-btn-accent btn-sm">管理令牌</button>
          <button type="button" onclick="dismissExhausted()" class="w-btn-subtle icon-only-sm" aria-label="关闭">${ICONS.close}</button>
        </div>
      </div>
    ` : ''}

    <!-- Section 1 (Scheme A): Unified External Header + Collapsible 3.5 : 6.5 Workspace Card -->
    <section class="section-block z-options split-workspace">
      <div class="section-heading-row">
        <div class="setup-heading-left">
          <span class="section-heading">导入与配置</span>
          ${!ui.setupExpanded
            ? `<div class="setup-summary-chips">${activeOptionChipsHtml()}</div>`
            : (appState.options_locked ? `<span class="w-tag w-tag-warn">处理中已锁定</span>` : '')}
        </div>
        <button type="button"
                onclick="toggleSetupSection()"
                class="w-btn-std btn-sm"
                aria-expanded="${ui.setupExpanded}">
          <span>${ui.setupExpanded ? '收起' : '展开'}</span>
          ${ui.setupExpanded ? ICONS.chevronUp : ICONS.chevronDown}
        </button>
      </div>

      ${ui.setupExpanded ? `
        <div class="w-settings-card split-unified-card">
          <div class="split-body">
            <!-- Left 3.5: Upload Area -->
            <div class="split-left">
              <div id="drop-zone"
                   class="drop-zone ${ui.dropActive ? 'is-dragover' : ''}"
                   onclick="pickNativeFiles()"
                   title="拖放 PDF 文件或整个文件夹到此处，或点击选择文件">
                <span class="drop-zone-icon">${ICONS.dropUpload}</span>
                <div class="drop-zone-text">
                  <div class="drop-zone-title">将 PDF 文件或文件夹拖放到此处</div>
                </div>
              </div>

              <div class="upload-btn-pair">
                <button type="button" onclick="pickNativeFiles()" class="w-btn-accent">
                  ${ICONS.doc}
                  <span>添加 PDF</span>
                </button>
                <button type="button" onclick="pickNativeFolder()" class="w-btn-std">
                  ${ICONS.folder}
                  <span>添加文件夹</span>
                </button>
              </div>
            </div>

            <!-- Right 6.5: 5 Uniform 50px Processing Option Rows with ? Hover Tooltips -->
            <div class="split-right">
              <div class="w-expander-item ${appState.options_locked ? 'is-locked' : ''}">
                <div class="expander-header-left">
                  <span class="expander-icon">${ICONS.cpu}</span>
                  <span class="expander-title">PaddleOCR 识别引擎</span>
                  ${helpTipHtml(OPTION_TIPS.engine)}
                </div>
                ${fluentEngineComboHtml()}
              </div>

              <div class="w-expander-item ${appState.options_locked ? 'is-locked' : ''}">
                <div class="expander-header-left">
                  <span class="expander-icon">${ICONS.outputFormat}</span>
                  <span class="expander-title">输出文件格式</span>
                  ${helpTipHtml(OPTION_TIPS.output)}
                </div>
                ${fluentOutputComboHtml()}
              </div>

              ${settingRowToggle(
                ICONS.resize,
                '统一页面尺寸',
                OPTION_TIPS.normalize_size,
                'normalize_size',
                true
              )}
              ${settingRowToggle(
                ICONS.layers,
                '强制识别覆盖已有文字层',
                OPTION_TIPS.force_overwrite,
                'force_overwrite',
                false
              )}
              ${settingRowToggle(
                ICONS.contrast,
                '开启 CCITT 黑白压缩',
                OPTION_TIPS.ccitt_compress,
                'ccitt_compress',
                true
              )}
            </div>
          </div>
        </div>
      ` : ''}
    </section>

    <!-- Section 3: Task Queue -->
    ${(() => {
      const allTasks = appState.tasks || [];
      const countAll = allTasks.length;
      const countPending = allTasks.filter(t => classifyTaskFilter(t) === 'pending').length;
      const countDone = allTasks.filter(t => t.status === 'done').length;
      const countError = allTasks.filter(t => t.status === 'error').length;
      const visibleTasks = getFilteredAndSortedTasks();
      const totalVisible = visibleTasks.length;
      const hasOverflow = totalVisible > DEFAULT_VISIBLE_TASKS;
      const displayTasks = (hasOverflow && !ui.queueExpandedAll)
        ? visibleTasks.slice(0, DEFAULT_VISIBLE_TASKS)
        : visibleTasks;
      const hiddenCount = Math.max(0, totalVisible - displayTasks.length);
      const emptyFilterMsg = ui.taskFilter === 'pending'
        ? '当前没有待识别的文件'
        : (ui.taskFilter === 'done'
          ? '暂时还没有已识别完成的文件'
          : (ui.taskFilter === 'error' ? '当前没有状态异常的文件' : '暂无待处理 PDF'));

      return `
      <section class="section-block z-queue">
        <div class="section-heading-row">
          <div class="section-heading">
            <span>任务队列</span>
            <span class="w-tag">${appState.total_files} 本</span>
            <span class="w-tag">共 ${appState.total_pages.toLocaleString()} 页</span>
          </div>
          <span class="section-meta">已完成 ${appState.done_pages.toLocaleString()} / ${appState.total_pages.toLocaleString()} 页（${totalPct}%）</span>
        </div>

        <div class="w-expander is-open">
          <div class="queue-toolbar">
            <div class="queue-toolbar-left">
              <button type="button" onclick="startQueue()" class="w-btn-accent" ${appState.queue_running ? 'disabled' : ''}>
                ${ICONS.play}
                <span>${appState.queue_running ? '正在处理中' : '开始 / 继续'}</span>
              </button>
              <button type="button" onclick="pauseQueue()" class="w-btn-std" ${!appState.queue_running || appState.pause_requested ? 'disabled' : ''}>
                ${ICONS.pause}
                <span>${appState.pause_requested ? '正在暂停' : '暂停'}</span>
              </button>
              <button type="button" onclick="clearCompleted()" class="w-btn-subtle" ${countDone === 0 ? 'disabled' : ''}>清除已完成</button>
              <button type="button" onclick="openClearQueueDialog()" class="w-btn-subtle" ${appState.queue_running || countAll === 0 ? 'disabled' : ''}>清空队列</button>
            </div>

            <div class="queue-filter-bar" role="tablist" aria-label="任务状态筛选">
              <button type="button" role="tab" aria-selected="${ui.taskFilter === 'all'}"
                      class="queue-filter-tab ${ui.taskFilter === 'all' ? 'is-active' : ''}"
                      onclick="setTaskFilter('all')">
                <span>全部</span>
                <span class="queue-filter-count">${countAll}</span>
              </button>
              <button type="button" role="tab" aria-selected="${ui.taskFilter === 'pending'}"
                      class="queue-filter-tab ${ui.taskFilter === 'pending' ? 'is-active' : ''}"
                      onclick="setTaskFilter('pending')">
                <span>待识别</span>
                <span class="queue-filter-count">${countPending}</span>
              </button>
              <button type="button" role="tab" aria-selected="${ui.taskFilter === 'done'}"
                      class="queue-filter-tab ${ui.taskFilter === 'done' ? 'is-active' : ''}"
                      onclick="setTaskFilter('done')">
                <span>已识别</span>
                <span class="queue-filter-count">${countDone}</span>
              </button>
              <button type="button" role="tab" aria-selected="${ui.taskFilter === 'error'}"
                      class="queue-filter-tab ${ui.taskFilter === 'error' ? 'is-active' : ''} ${countError > 0 ? 'has-error-badge' : ''}"
                      onclick="setTaskFilter('error')">
                <span>状态异常</span>
                <span class="queue-filter-count">${countError}</span>
              </button>
            </div>
          </div>

          ${displayTasks.length === 0 ? `
            <div class="empty-queue">
              <div style="opacity:0.55;display:inline-flex;">${ICONS.inbox}</div>
              <div class="empty-queue-title">${emptyFilterMsg}</div>
              ${countAll > 0 ? `<div class="empty-queue-sub">可切换上方状态标签查看其他任务</div>` : ''}
            </div>
          ` : `
            <div>
              ${displayTasks.map(t => {
                const pct = t.total_pages > 0 ? Math.min(100, Math.round((t.done_pages / t.total_pages) * 100)) : 0;
                const chunkLabel = t.total_chunks > 0 ? `${t.done_chunks} / ${t.total_chunks} 包` : '无需分包';
                return `
                  <div class="w-task-row ${t.status === 'running' ? 'is-running' : ''}">
                    <div class="task-main">
                      <div class="task-title-row">
                        <span class="task-name" title="${esc(t.pdf_path)}">${esc(t.display_name)}</span>
                        <span class="status-pill ${statusPillClass(t.status)}">${esc(t.status_text)}</span>
                        <span class="w-tag w-tag-mono">${esc(chunkLabel)}</span>
                        ${t.active_token_index && t.status === 'running' ? `<span class="w-tag w-tag-accent">Token #${t.active_token_index}</span>` : ''}
                      </div>
                      <div class="task-meta-row">
                        <span class="task-dir" title="${esc(t.source_dir)}">${esc(t.source_dir)}</span>
                        ${(t.tags || []).map(tag => `<span class="w-tag">${esc(tag)}</span>`).join('')}
                      </div>
                      ${t.error_message ? `<div class="task-error">${esc(t.error_message)}</div>` : ''}
                    </div>

                    <div class="task-right">
                      <div class="task-progress-box">
                        <div class="task-progress-nums">
                          <span>${t.done_pages} / ${t.total_pages} 页</span>
                          <span class="task-elapsed-text ${t.status === 'running' ? 'is-running' : ''}" data-task-elapsed="${t.id}">${fmtDuration(liveTaskElapsedSec(t))}</span>
                        </div>
                        <div class="w-progress">
                          <div class="w-progress-rail"></div>
                          <div class="w-progress-bar" style="width:${pct}%;"></div>
                        </div>
                      </div>
                      ${t.status === 'error' ? `
                        <button type="button" onclick="retryTask('${t.id}')" class="w-btn-std btn-sm" title="重试该文件">
                          ${ICONS.retry}
                          <span>重试</span>
                        </button>
                      ` : ''}
                      <button type="button" onclick="openFolder('${t.id}')" class="w-btn-std btn-sm">
                        ${ICONS.folderOpen}
                        <span>打开目录</span>
                      </button>
                      <button type="button" onclick="removeTask('${t.id}')" class="w-btn-subtle icon-only-sm" title="移除任务" ${t.status === 'running' ? 'disabled' : ''}>
                        ${ICONS.close}
                      </button>
                    </div>
                  </div>
                `;
              }).join('')}
            </div>
            ${hasOverflow ? `
              <div class="queue-expand-footer">
                <button type="button" onclick="toggleQueueExpandAll()" class="w-btn-std queue-expand-btn">
                  ${ui.queueExpandedAll
                    ? `${ICONS.chevronUp}<span>收起列表（默认显示前 ${DEFAULT_VISIBLE_TASKS} 本）</span>`
                    : `${ICONS.chevronDown}<span>显示全部（共 ${totalVisible} 本，还有 ${hiddenCount} 本未展开）</span>`}
                </button>
              </div>
            ` : ''}
          `}
        </div>
      </section>
      `;
    })()}

    <!-- Section 4: Unified Cache & Run Logs Card -->
    ${cacheAndLogsCardHtml(lastLog)}
  `;

  if (ui.logExpanded) {
    const box = document.getElementById('log-scroll-box');
    if (box) box.scrollTop = box.scrollHeight;
  }
  requestAnimationFrame(updateOverlayScrollbar);
}

/* ---------------- FILE PICKER TREE MODAL (_OCR CONFLICT DETECTION) ---------------- */

function buildFallbackTree(cands) {
  const groups = new Map();
  for (const c of cands) {
    if (!groups.has(c.source_dir)) {
      const parts = String(c.source_dir || '').split(/[\\/]+/).filter(Boolean);
      groups.set(c.source_dir, {
        path: c.source_dir,
        name: parts[parts.length - 1] || c.source_dir,
        is_root: true,
        files: [],
        children: [],
        pdf_count: 0,
        ignored_ocr_count: 0
      });
    }
    const g = groups.get(c.source_dir);
    g.files.push(c);
    g.pdf_count += 1;
  }
  return Array.from(groups.values());
}

function treeHasSubfolders(nodes) {
  for (const n of nodes || []) {
    if (n.children && n.children.length > 0) return true;
  }
  return false;
}

function collectCollapsibleFolderPaths(nodes, depth = 0, out = []) {
  for (const n of nodes || []) {
    const hasContent = (n.files && n.files.length > 0) || (n.children && n.children.length > 0);
    if (hasContent && (depth > 0 || (n.children && n.children.length > 0))) {
      out.push(n.path);
    }
    if (n.children && n.children.length > 0) {
      collectCollapsibleFolderPaths(n.children, depth + 1, out);
    }
  }
  return out;
}

function filterTreeNode(node, query) {
  if (!query) {
    return {
      ...node,
      files: node.files || [],
      children: (node.children || []).map(ch => filterTreeNode(ch, ''))
    };
  }
  const folderMatches =
    String(node.name || '').toLowerCase().includes(query) ||
    String(node.path || '').toLowerCase().includes(query);
  if (folderMatches) {
    return {
      ...node,
      files: node.files || [],
      children: (node.children || []).map(ch => filterTreeNode(ch, ''))
    };
  }
  const matchedFiles = (node.files || []).filter(f =>
    String(f.display_name || '').toLowerCase().includes(query) ||
    String(f.source_dir || '').toLowerCase().includes(query)
  );
  const matchedChildren = [];
  for (const ch of node.children || []) {
    const sub = filterTreeNode(ch, query);
    if (sub) matchedChildren.push(sub);
  }
  if (matchedFiles.length === 0 && matchedChildren.length === 0) return null;
  return {
    ...node,
    files: matchedFiles,
    children: matchedChildren
  };
}

function computeNodeStats(node) {
  let total = 0;
  let selectable = 0;
  let selected = 0;
  const selectablePaths = [];

  for (const f of node.files || []) {
    total += 1;
    if (!f.in_queue && !f.unreadable) {
      selectable += 1;
      selectablePaths.push(f.pdf_path);
      if (pickerState.selectedPaths.has(f.pdf_path)) selected += 1;
    }
  }
  for (const ch of node.children || []) {
    const st = computeNodeStats(ch);
    total += st.total;
    selectable += st.selectable;
    selected += st.selected;
    for (const p of st.selectablePaths) selectablePaths.push(p);
  }
  return { total, selectable, selected, selectablePaths };
}

function findNodeByPath(nodes, targetPath) {
  for (const n of nodes || []) {
    if (n.path === targetPath) return n;
    if (n.children && n.children.length > 0) {
      const found = findNodeByPath(n.children, targetPath);
      if (found) return found;
    }
  }
  return null;
}

function handleScanResult(scan) {
  if (!scan || scan.cancelled) return;
  const cands = scan.candidates || [];
  if (cands.length === 0) {
    const extra = scan.ignored_ocr > 0 ? `（已跳过 ${scan.ignored_ocr} 个 *_OCR.pdf）` : '';
    showToast(`未发现可识别的 PDF 文件${extra}`);
    return;
  }

  // Fast path: exactly 1 single PDF file (not from folder), no existing _OCR conflict, and not already in queue
  if (
    !scan.from_folder &&
    cands.length === 1 &&
    !cands[0].has_ocr_pdf &&
    !cands[0].has_ocr_md &&
    !cands[0].in_queue &&
    !cands[0].unreadable
  ) {
    confirmAddPaths([cands[0].pdf_path]);
    return;
  }

  // Otherwise open WinUI 3 Tree Checkbox Selection Dialog
  pickerState.candidates = cands;
  pickerState.tree = Array.isArray(scan.tree) && scan.tree.length > 0 ? scan.tree : buildFallbackTree(cands);
  pickerState.collapsedDirs = new Set(); // Default all folders expanded
  pickerState.hasSubfolders = treeHasSubfolders(pickerState.tree);
  pickerState.searchQuery = '';
  pickerState.ocrConflictCount = scan.ocr_conflict_count || 0;
  pickerState.ignoredOcr = scan.ignored_ocr || 0;
  pickerState.selectedPaths = new Set();

  // Default: check all new readable files (leave already-queued or unreadable files unchecked)
  for (const c of cands) {
    if (!c.in_queue && !c.unreadable) {
      pickerState.selectedPaths.add(c.pdf_path);
    }
  }

  const searchInput = document.getElementById('picker-search-input');
  if (searchInput) searchInput.value = '';
  renderPickerModal(false);
  document.getElementById('picker-dialog-overlay').classList.remove('hidden');
}

function renderPickerFileRow(item) {
  const checked = pickerState.selectedPaths.has(item.pdf_path);
  const hasConflict = item.has_ocr_pdf || item.has_ocr_md;
  const disabled = item.in_queue || item.unreadable;
  const safeAttr = esc(item.pdf_path);
  return `
    <label class="picker-file-row ${hasConflict ? 'is-conflict' : ''}">
      <input type="checkbox"
             class="picker-checkbox"
             data-path="${safeAttr}"
             ${checked ? 'checked' : ''}
             ${disabled ? 'disabled' : ''}
             onchange="togglePickerItem(this)" />
      <div class="picker-file-info">
        <div class="picker-file-name">${esc(item.display_name)}</div>
        <div class="chip-row" style="margin-top:4px;">
          ${item.page_count > 0 ? `<span class="w-tag">${item.page_count} 页</span>` : ''}
          ${item.size_mb > 0 ? `<span class="w-tag">${item.size_mb} MB</span>` : ''}
          ${item.has_ocr_pdf ? `<span class="w-tag w-tag-warn">已有 _OCR.pdf</span>` : ''}
          ${item.has_ocr_md ? `<span class="w-tag w-tag-warn">已有 _OCR.md</span>` : ''}
          ${item.in_queue ? `<span class="w-tag">已在队列</span>` : ''}
          ${item.unreadable ? `<span class="w-tag w-tag-warn">无法读取</span>` : ''}
        </div>
      </div>
    </label>
  `;
}

function renderTreeNode(node, depth, forceExpand) {
  const stats = computeNodeStats(node);
  const files = node.files || [];
  const children = node.children || [];
  const hasContent = files.length > 0 || children.length > 0;
  const isEmpty = stats.total === 0;
  const isCollapsed = !forceExpand && hasContent && pickerState.collapsedDirs.has(node.path);

  const cbDisabled = stats.selectable === 0;
  const cbChecked = stats.selectable > 0 && stats.selected === stats.selectable;
  const cbIndeterminate = stats.selected > 0 && stats.selected < stats.selectable;

  const safeFolderAttr = esc(node.path);
  const rowClasses = [
    'tree-folder-row',
    depth === 0 ? 'is-root' : 'is-subfolder',
    isEmpty ? 'is-empty' : '',
    depth === 0 && (!hasContent || isCollapsed) ? 'is-collapsed-leaf' : ''
  ].filter(Boolean).join(' ');

  const chevronHtml = hasContent
    ? `<button type="button"
               class="tree-chevron-btn ${isCollapsed ? 'is-collapsed' : ''}"
               data-folder-path="${safeFolderAttr}"
               onclick="toggleFolderCollapse(this)"
               aria-label="${isCollapsed ? '展开文件夹' : '收起文件夹'}">${ICONS.chevronDown}</button>`
    : `<span class="tree-chevron-spacer" aria-hidden="true"></span>`;

  let tagsHtml = '';
  if (isEmpty) {
    tagsHtml = `<span class="w-tag w-tag-muted">无待处理 PDF</span>`;
    if ((node.ignored_ocr_count || 0) > 0) {
      tagsHtml += `<span class="w-tag w-tag-muted">含 ${node.ignored_ocr_count} 个 _OCR.pdf</span>`;
    }
  } else {
    tagsHtml = `<span class="w-tag">已选 ${stats.selected} / ${stats.total} 本</span>`;
  }

  let bodyHtml = '';
  if (hasContent && !isCollapsed) {
    const fileRowsHtml = files.map(renderPickerFileRow).join('');
    const subNodesHtml = children.map(ch => renderTreeNode(ch, depth + 1, forceExpand)).join('');
    bodyHtml = `
      <div class="tree-children ${depth === 0 ? 'tree-children-root' : ''}">
        ${fileRowsHtml}
        ${subNodesHtml}
      </div>
    `;
  }

  const folderBlock = `
    <div class="tree-node">
      <div class="${rowClasses}">
        <div class="tree-folder-left">
          ${chevronHtml}
          <input type="checkbox"
                 class="picker-checkbox"
                 data-folder-path="${safeFolderAttr}"
                 ${cbChecked ? 'checked' : ''}
                 ${cbDisabled ? 'disabled' : ''}
                 ${cbIndeterminate ? 'data-indeterminate="1"' : ''}
                 onchange="togglePickerFolder(this)" />
          <span class="tree-folder-icon">${ICONS.folder}</span>
          <div class="tree-folder-meta"
               data-folder-path="${safeFolderAttr}"
               onclick="${hasContent ? 'toggleFolderCollapse(this)' : ''}"
               title="${safeFolderAttr}">
            <div class="tree-folder-name">${esc(node.name)}</div>
            ${depth === 0 ? `<div class="tree-folder-path">${esc(node.path)}</div>` : ''}
          </div>
        </div>
        <div class="tree-folder-tags">${tagsHtml}</div>
      </div>
      ${bodyHtml}
    </div>
  `;

  return depth === 0 ? `<div class="picker-tree-root">${folderBlock}</div>` : folderBlock;
}

function renderPickerModal(preserveScroll = true) {
  const listEl = document.getElementById('picker-file-list');
  const prevScrollTop = preserveScroll && listEl ? listEl.scrollTop : 0;

  const cands = pickerState.candidates;
  const q = (pickerState.searchQuery || '').trim().toLowerCase();
  const viewTree = [];
  for (const root of pickerState.tree) {
    const filteredRoot = filterTreeNode(root, q);
    if (filteredRoot) viewTree.push(filteredRoot);
  }
  pickerState.viewTree = viewTree;

  // Summary chips
  const chips = [`<span class="w-tag">共发现 ${cands.length} 本</span>`];
  if (pickerState.ocrConflictCount > 0) {
    chips.push(`<span class="w-tag w-tag-warn">${pickerState.ocrConflictCount} 本已有 OCR 文件</span>`);
  }
  if (pickerState.ignoredOcr > 0) {
    chips.push(`<span class="w-tag">已自动忽略 ${pickerState.ignoredOcr} 个 _OCR.pdf</span>`);
  }
  document.getElementById('picker-summary-chips').innerHTML = chips.join('');

  // Expand / collapse all button (visible when subfolders exist)
  const toggleExpandBtn = document.getElementById('btn-picker-toggle-expand');
  if (toggleExpandBtn) {
    if (pickerState.hasSubfolders) {
      toggleExpandBtn.classList.remove('hidden');
      toggleExpandBtn.textContent = pickerState.collapsedDirs.size > 0 ? '全部展开' : '全部收起';
    } else {
      toggleExpandBtn.classList.add('hidden');
    }
  }

  // Conflict warning InfoBar inside dialog
  const bar = document.getElementById('picker-conflict-bar');
  const uncheckOcrBtn = document.getElementById('btn-picker-uncheck-ocr');
  if (pickerState.ocrConflictCount > 0) {
    bar.classList.remove('hidden');
    uncheckOcrBtn.classList.remove('hidden');
    bar.innerHTML = `
      <div class="infobar-warn">
        <div class="infobar-left">
          <span class="infobar-icon">${ICONS.warnFilled}</span>
          <div>
            <div class="infobar-title">当前目录检测到 ${pickerState.ocrConflictCount} 个文件已存在同名 _OCR.pdf 或 _OCR.md</div>
            <div class="infobar-desc">已在下方用黄色小标签标出，你可以逐个手动取消勾选，或直接点「一键取消已有 OCR」。</div>
          </div>
        </div>
      </div>
    `;
  } else {
    bar.classList.add('hidden');
    uncheckOcrBtn.classList.add('hidden');
  }

  if (viewTree.length === 0) {
    listEl.innerHTML = `<div class="empty-queue" style="padding:24px;"><div class="empty-queue-sub">没有匹配筛选条件的文件夹或 PDF 文件</div></div>`;
  } else {
    const forceExpand = Boolean(q);
    listEl.innerHTML = viewTree.map(root => renderTreeNode(root, 0, forceExpand)).join('');
    // Apply native tri-state indeterminate indicator on partially selected folders
    listEl.querySelectorAll('input.picker-checkbox[data-indeterminate="1"]').forEach(cb => {
      cb.indeterminate = true;
    });
  }

  if (preserveScroll && listEl) {
    listEl.scrollTop = prevScrollTop;
  }

  const selCount = pickerState.selectedPaths.size;
  document.getElementById('picker-selected-meta').textContent = `已勾选 ${selCount} / ${cands.length} 本`;
  const confirmBtn = document.getElementById('btn-picker-confirm');
  confirmBtn.textContent = selCount > 0 ? `加入队列（${selCount}）` : '加入队列';
  confirmBtn.disabled = selCount === 0;
}

function toggleFolderCollapse(el) {
  const dirPath = el.getAttribute('data-folder-path');
  if (!dirPath) return;
  if (pickerState.collapsedDirs.has(dirPath)) pickerState.collapsedDirs.delete(dirPath);
  else pickerState.collapsedDirs.add(dirPath);
  renderPickerModal(true);
}

function pickerToggleExpandAll() {
  if (pickerState.collapsedDirs.size > 0) {
    pickerState.collapsedDirs.clear();
  } else {
    const paths = collectCollapsibleFolderPaths(pickerState.tree, 0, []);
    // Keep top-level roots expanded if they have subfolders, collapse nested subfolders first
    const subPaths = [];
    for (const root of pickerState.tree) {
      for (const ch of root.children || []) {
        collectCollapsibleFolderPaths([ch], 1, subPaths);
      }
    }
    const targets = subPaths.length > 0 ? subPaths : paths;
    pickerState.collapsedDirs = new Set(targets);
  }
  renderPickerModal(true);
}

function togglePickerFolder(el) {
  const dirPath = el.getAttribute('data-folder-path');
  if (!dirPath) return;
  const node = findNodeByPath(pickerState.viewTree, dirPath);
  if (!node) return;
  const stats = computeNodeStats(node);
  if (el.checked) {
    for (const p of stats.selectablePaths) pickerState.selectedPaths.add(p);
  } else {
    for (const p of stats.selectablePaths) pickerState.selectedPaths.delete(p);
  }
  renderPickerModal(true);
}

function togglePickerItem(el) {
  const p = el.getAttribute('data-path');
  if (!p) return;
  if (el.checked) pickerState.selectedPaths.add(p);
  else pickerState.selectedPaths.delete(p);
  renderPickerModal(true);
}

function pickerSelectAll() {
  for (const root of pickerState.viewTree) {
    const stats = computeNodeStats(root);
    for (const p of stats.selectablePaths) pickerState.selectedPaths.add(p);
  }
  renderPickerModal(true);
}

function pickerInvertSelection() {
  for (const root of pickerState.viewTree) {
    const stats = computeNodeStats(root);
    for (const p of stats.selectablePaths) {
      if (pickerState.selectedPaths.has(p)) pickerState.selectedPaths.delete(p);
      else pickerState.selectedPaths.add(p);
    }
  }
  renderPickerModal(true);
}

function pickerUncheckExistingOcr() {
  let removed = 0;
  for (const c of pickerState.candidates) {
    if ((c.has_ocr_pdf || c.has_ocr_md) && pickerState.selectedPaths.has(c.pdf_path)) {
      pickerState.selectedPaths.delete(c.pdf_path);
      removed += 1;
    }
  }
  renderPickerModal(true);
  showToast(removed > 0 ? `已取消勾选 ${removed} 个已有 OCR 的文件` : '已有 OCR 的文件均已取消勾选');
}

function closePickerDialog() {
  document.getElementById('picker-dialog-overlay').classList.add('hidden');
}

async function confirmAddPaths(paths) {
  if (!paths || paths.length === 0) return;
  try {
    const res = await api('/api/tasks/add-paths', 'POST', { paths });
    applySnapshot(res.snapshot);
    showToast(res.added > 0 ? `已加入 ${res.added} 本 PDF 到任务队列` : '所选文件均已在队列中');
  } catch (e) {
    showToast('加入队列失败：' + e.message);
  }
}

async function confirmPickerDialog() {
  const paths = Array.from(pickerState.selectedPaths);
  closePickerDialog();
  await confirmAddPaths(paths);
}

/* ---------------- NATIVE PYWEBVIEW DRAG-AND-DROP BRIDGE ---------------- */

window.__setDropActive = function(active) {
  ui.dropActive = Boolean(active);
  const dz = document.getElementById('drop-zone');
  if (dz) {
    if (ui.dropActive) dz.classList.add('is-dragover');
    else dz.classList.remove('is-dragover');
  }
};

window.__onNativePathsDropped = async function(paths) {
  window.__setDropActive(false);
  if (!Array.isArray(paths) || paths.length === 0) return;
  try {
    showToast('正在扫描拖入的文件与目录...');
    const scan = await api('/api/scan-paths', 'POST', { paths });
    handleScanResult(scan);
  } catch (e) {
    showToast('扫描拖入路径失败：' + e.message);
  }
};

/* ---------------- TOKEN DIALOG ---------------- */

function renderTokenDialogList() {
  const container = document.getElementById('token-dialog-list');
  if (!container) return;

  const tokens = appState.tokens || [];
  if (tokens.length === 0) {
    container.innerHTML = `<div class="token-row"><div class="token-row-info"><div class="token-row-head" style="color:var(--w-text-secondary);">尚未添加任何 AI Studio 访问令牌，请在下方输入框粘贴添加</div></div></div>`;
    return;
  }

  container.innerHTML = tokens.map((t, idx) => {
    let pill = `<span class="status-pill w-pill-wait">待命接力</span>`;
    if (t.status === 'active') pill = `<span class="status-pill w-pill-ok">使用中</span>`;
    else if (t.status === 'ready') pill = `<span class="status-pill w-pill-ok">可用</span>`;
    else if (t.status === 'exhausted') pill = `<span class="status-pill w-pill-warn">今日额度已尽</span>`;
    else if (t.status === 'invalid') pill = `<span class="status-pill w-pill-err">无效或过期</span>`;

    const isTesting = ui.testingTokenId === t.id;
    return `
      <div class="token-row">
        <div class="token-row-info">
          <div class="token-row-head">
            <span>Token #${t.index}</span>
            ${pill}
            ${t.status === 'exhausted' ? `<span class="w-tag">凌晨 00:00 自动刷新</span>` : ''}
          </div>
          <div class="token-masked">${esc(t.masked)}</div>
          ${t.last_error ? `<div class="token-err">${esc(t.last_error)}</div>` : ''}
        </div>
        <div class="token-row-actions">
          <button type="button" onclick="testSingleToken('${t.id}')" class="w-btn-std btn-sm" ${isTesting || ui.testingAll ? 'disabled' : ''}>
            ${isTesting ? '测试中' : '测试'}
          </button>
          ${t.status === 'exhausted' || t.status === 'invalid' ? `
            <button type="button" onclick="resetToken('${t.id}')" class="w-btn-std btn-sm">重置</button>
          ` : ''}
          ${idx > 0 ? `<button type="button" onclick="moveToken('${t.id}','up')" class="w-btn-subtle icon-only-sm" title="上移优先级">${ICONS.arrowUp}</button>` : ''}
          ${idx < tokens.length - 1 ? `<button type="button" onclick="moveToken('${t.id}','down')" class="w-btn-subtle icon-only-sm" title="下移优先级">${ICONS.arrowDown}</button>` : ''}
          <button type="button" onclick="deleteToken('${t.id}')" class="w-btn-subtle icon-only-sm" title="删除">${ICONS.trash}</button>
        </div>
      </div>
    `;
  }).join('');
}

/* ---------------- USER ACTIONS ---------------- */

function syncThemeDomOnly(theme) {
  const mode = theme === 'dark' ? 'dark' : 'light';
  appState.theme = mode;
  document.body.setAttribute('data-theme', mode);
  const btn = document.getElementById('btn-theme-toggle');
  if (btn) {
    const label = mode === 'light' ? '切换到深色模式' : '切换到浅色模式';
    btn.innerHTML = mode === 'light' ? ICONS.moon : ICONS.sun;
    btn.title = label;
    btn.setAttribute('aria-label', label);
  }
}

async function toggleTheme(evt) {
  if (ui.themeSwitching) return;
  const prev = appState.theme || 'light';
  const next = prev === 'light' ? 'dark' : 'light';

  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rootEl = document.documentElement;

  let savePromise = null;
  const persistTheme = () => {
    if (!savePromise) {
      savePromise = api('/api/theme', 'POST', { theme: next });
    }
    return savePromise;
  };

  if (!reduceMotion && typeof document.startViewTransition === 'function') {
    ui.themeSwitching = true;
    let x = window.innerWidth - 46;
    let y = 52;
    const btn = document.getElementById('btn-theme-toggle');
    if (btn && btn.getBoundingClientRect) {
      const rect = btn.getBoundingClientRect();
      x = Math.round(rect.left + rect.width / 2);
      y = Math.round(rect.top + rect.height / 2);
    } else if (evt && typeof evt.clientX === 'number' && evt.clientX > 0) {
      x = Math.round(evt.clientX);
      y = Math.round(evt.clientY);
    }
    const endRadius = Math.ceil(Math.hypot(
      Math.max(x, window.innerWidth - x),
      Math.max(y, window.innerHeight - y)
    ));

    rootEl.style.setProperty('--vt-x', `${x}px`);
    rootEl.style.setProperty('--vt-y', `${y}px`);
    rootEl.style.setProperty('--vt-r', '0px');
    rootEl.classList.add('is-theme-switching');

    const transition = document.startViewTransition(() => {
      syncThemeDomOnly(next);
    });

    transition.ready.then(() => {
      persistTheme();
      const timing = {
        duration: 340,
        easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
        fill: 'forwards'
      };
      rootEl.animate(
        {
          clipPath: [
            `circle(0px at ${x}px ${y}px)`,
            `circle(${endRadius}px at ${x}px ${y}px)`
          ]
        },
        { ...timing, pseudoElement: '::view-transition-new(root)' }
      );
      rootEl.animate(
        {
          '--vt-r': ['0px', `${endRadius}px`]
        },
        timing
      );
    }).catch(() => {});

    try {
      await transition.finished;
    } catch (_) {
    } finally {
      rootEl.classList.remove('is-theme-switching');
      rootEl.style.removeProperty('--vt-r');
      ui.themeSwitching = false;
    }
  } else {
    rootEl.classList.add('is-theme-switching');
    syncThemeDomOnly(next);
    requestAnimationFrame(() => rootEl.classList.remove('is-theme-switching'));
    persistTheme();
  }

  try {
    await persistTheme();
  } catch (e) {
    syncThemeDomOnly(prev);
    showToast('切换主题失败：' + e.message);
  }
}

async function updateOptionPatch(patch, successMsg, failPrefix) {
  if (appState.options_locked) {
    showToast('处理队列非空闲状态，处理选项已锁定；请等待全部完成或清空队列后再调整');
    return;
  }
  try {
    const res = await api('/api/options', 'POST', patch);
    if (res.snapshot) applySnapshot(res.snapshot);
    else {
      appState.options = res.options;
      renderMain();
    }
    if (successMsg) showToast(successMsg);
  } catch (e) {
    showToast(`${failPrefix}：${e.message}`);
  }
}

async function toggleOption(key) {
  await updateOptionPatch({ [key]: !appState.options[key] }, '', '更新设置失败');
}

function toggleSetupSection() {
  ui.setupExpanded = !ui.setupExpanded;
  ui.openCombo = null;
  renderMain();
}

function toggleLogExpander() {
  ui.logExpanded = !ui.logExpanded;
  renderMain();
}

function toggleComboMenu(menuKey) {
  if (appState.options_locked) {
    showToast('处理队列非空闲状态，处理选项已锁定；请等待全部完成或清空队列后再调整');
    return;
  }
  ui.openCombo = ui.openCombo === menuKey ? null : menuKey;
  renderMain();
}

async function selectEngine(engineId) {
  ui.openCombo = null;
  await updateOptionPatch({ engine: engineId }, '已切换识别引擎：' + engineId, '切换引擎失败');
}

async function selectOutputFormat(fmtId) {
  ui.openCombo = null;
  const meta = OUTPUT_FORMATS.find(f => f.id === fmtId);
  await updateOptionPatch(
    { output_format: fmtId },
    '输出格式已切换为：' + (meta ? meta.label : fmtId),
    '切换输出格式失败'
  );
}

async function pickNativeFiles() {
  try {
    const scan = await api('/api/picker/files', 'POST');
    handleScanResult(scan);
  } catch (e) {
    showToast('打开文件选择器失败：' + e.message);
  }
}

async function pickNativeFolder() {
  try {
    const scan = await api('/api/picker/folder', 'POST');
    handleScanResult(scan);
  } catch (e) {
    showToast('打开文件夹选择器失败：' + e.message);
  }
}

async function restorePreviousSession() {
  try {
    const res = await api('/api/session/restore', 'POST');
    applySnapshot(res.snapshot);
    showToast(`已恢复上一批未完工的 ${res.restored} 本 PDF 到队列`);
  } catch (e) {
    showToast('恢复失败：' + e.message);
  }
}

async function dismissRecoverableSession() {
  try {
    const res = await api('/api/session/dismiss', 'POST');
    applySnapshot(res.snapshot);
  } catch (e) {
    showToast(e.message);
  }
}

async function openLogsDir() {
  try {
    await api('/api/logs/open-dir', 'POST');
  } catch (e) {
    showToast('打开日志目录失败：' + e.message);
  }
}

async function startQueue() {
  try {
    const res = await api('/api/queue/start', 'POST');
    if (res.ok) {
      ui.setupExpanded = false;
      ui.openCombo = null;
    }
    applySnapshot(res.snapshot);
    showToast(res.message || (res.ok ? '已开始处理，上方配置区已自动收起' : '无法启动队列'));
  } catch (e) {
    showToast('启动队列失败：' + e.message);
  }
}

async function pauseQueue() {
  try {
    const res = await api('/api/queue/pause', 'POST');
    applySnapshot(res.snapshot);
    showToast('已请求暂停，当前分包完成后将安全停下');
  } catch (e) {
    showToast('暂停失败：' + e.message);
  }
}

async function clearCompleted() {
  try {
    const res = await api('/api/tasks/clear-completed', 'POST');
    applySnapshot(res.snapshot);
    if (res.removed > 0) showToast(`已清除 ${res.removed} 个已完成任务`);
  } catch (e) {
    showToast('清除失败：' + e.message);
  }
}

function openClearQueueDialog() {
  if (appState.queue_running) {
    showToast('当前有任务正在识别中，请先暂停后再清空队列');
    return;
  }
  const total = (appState.tasks || []).length;
  if (total === 0) return;
  const meta = document.getElementById('queue-clear-count-meta');
  if (meta) meta.textContent = `当前队列共 ${total} 本`;
  document.getElementById('queue-clear-overlay').classList.remove('hidden');
}

function closeClearQueueDialog() {
  document.getElementById('queue-clear-overlay').classList.add('hidden');
}

async function confirmClearQueue() {
  const btn = document.getElementById('btn-confirm-clear-queue');
  if (btn) btn.disabled = true;
  try {
    const res = await api('/api/tasks/clear-all', 'POST');
    if (res.snapshot) applySnapshot(res.snapshot);
    closeClearQueueDialog();
    showToast(res.message || '已清空任务队列');
  } catch (e) {
    showToast('清空队列失败：' + e.message);
  } finally {
    if (btn) btn.disabled = false;
  }
}

window.__openExitConfirmDialog = function() {
  const running = (appState.tasks || []).find(t => t.status === 'running');
  const desc = document.getElementById('exit-confirm-desc');
  if (desc) {
    desc.textContent = running
      ? `当前正在识别「${running.display_name}」，直接退出会中断当前分包处理。`
      : '当前仍有 PDF 正在处理中，直接退出会中断当前正在识别的分包。';
  }
  document.getElementById('exit-confirm-overlay').classList.remove('hidden');
};

function closeExitConfirmDialog() {
  document.getElementById('exit-confirm-overlay').classList.add('hidden');
}

function confirmExitApp() {
  closeExitConfirmDialog();
  const apiBridge = getNativeApi();
  if (apiBridge && apiBridge.force_close) {
    apiBridge.force_close();
  } else {
    shutdownService();
  }
}

async function removeTask(id) {
  try {
    const res = await api(`/api/tasks/${id}`, 'DELETE');
    applySnapshot(res.snapshot);
  } catch (e) {
    showToast('移除失败：' + e.message);
  }
}

async function retryTask(id) {
  try {
    const res = await api(`/api/tasks/${id}/retry`, 'POST');
    applySnapshot(res.snapshot);
    showToast('已重置任务状态，点击「开始 / 继续」即可重试');
  } catch (e) {
    showToast('重置失败：' + e.message);
  }
}

async function openFolder(id) {
  try {
    await api(`/api/tasks/${id}/open-folder`, 'POST');
  } catch (e) {
    showToast('打开文件夹失败：' + e.message);
  }
}

async function dismissExhausted() {
  try {
    await api('/api/alerts/dismiss-exhausted', 'POST');
    appState.tokens_exhausted_alert = false;
    renderMain();
  } catch (e) {
    showToast(e.message);
  }
}

function copyLogs() {
  const text = (appState.logs || []).join('\n');
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => showToast('已复制全部运行日志（令牌已自动脱敏）'));
  } else {
    showToast('请手动在日志框内选中复制');
  }
}

function openTokenDialog() {
  ui.openCombo = null;
  renderMain();
  renderTokenDialogList();
  document.getElementById('token-dialog-overlay').classList.remove('hidden');
}

function closeTokenDialog() {
  document.getElementById('token-dialog-overlay').classList.add('hidden');
}

async function saveBulkTokens() {
  const ta = document.getElementById('token-bulk-input');
  const raw = ta.value.trim();
  if (!raw) {
    closeTokenDialog();
    return;
  }
  try {
    const res = await api('/api/tokens/add', 'POST', { raw_text: raw });
    ta.value = '';
    applySnapshot(res.snapshot);
    showToast(res.added > 0 ? `已保存 ${res.added} 个新令牌` : '未检测到新的不重复令牌');
  } catch (e) {
    showToast('保存令牌失败：' + e.message);
  }
}

async function testSingleToken(id) {
  ui.testingTokenId = id;
  renderTokenDialogList();
  try {
    const res = await api(`/api/tokens/${id}/test`, 'POST');
    applySnapshot(res.snapshot);
    showToast(res.message || (res.ok ? '连接正常' : '测试未通过'));
  } catch (e) {
    showToast('测试失败：' + e.message);
  } finally {
    ui.testingTokenId = null;
    renderTokenDialogList();
  }
}

async function testAllTokens() {
  ui.testingAll = true;
  const btn = document.getElementById('btn-test-all-tokens');
  btn.disabled = true;
  btn.textContent = '正在测试...';
  renderTokenDialogList();
  try {
    const res = await api('/api/tokens/test-all', 'POST');
    applySnapshot(res.snapshot);
    showToast(`全部测试完成：${res.ok_count} / ${res.total} 个令牌可用`);
  } catch (e) {
    showToast('测试失败：' + e.message);
  } finally {
    ui.testingAll = false;
    btn.disabled = false;
    btn.textContent = '测试全部';
    renderTokenDialogList();
  }
}

async function moveToken(id, direction) {
  try {
    const res = await api(`/api/tokens/${id}/move`, 'POST', { direction });
    applySnapshot(res.snapshot);
  } catch (e) {
    showToast('调整顺序失败：' + e.message);
  }
}

async function resetToken(id) {
  try {
    const res = await api(`/api/tokens/${id}/reset`, 'POST');
    applySnapshot(res.snapshot);
    showToast('已重置该令牌状态为可用');
  } catch (e) {
    showToast('重置失败：' + e.message);
  }
}

async function deleteToken(id) {
  try {
    const res = await api(`/api/tokens/${id}`, 'DELETE');
    applySnapshot(res.snapshot);
  } catch (e) {
    showToast('删除失败：' + e.message);
  }
}

async function openCacheDir() {
  try {
    await api('/api/cache/open-dir', 'POST');
  } catch (e) {
    showToast('打开缓存目录失败：' + e.message);
  }
}

function openChangeCacheDirDialog() {
  if (appState.queue_running) {
    showToast('当前有识别任务正在运行，请先暂停或等待完成后再修改缓存目录');
    return;
  }
  const ci = appState.cache_info || {};
  const pathEl = document.getElementById('cache-dir-current-path');
  if (pathEl) {
    pathEl.textContent = ci.cache_dir ? `当前目录：${ci.cache_dir}` : '';
  }
  document.getElementById('cache-dir-overlay').classList.remove('hidden');
}

function closeChangeCacheDirDialog() {
  document.getElementById('cache-dir-overlay').classList.add('hidden');
}

async function confirmChangeCacheDir() {
  const btn = document.getElementById('btn-confirm-change-cache-dir');
  if (btn) btn.disabled = true;
  try {
    const picked = await api('/api/cache/pick-dir', 'POST');
    if (picked.cancelled || !picked.path) {
      return;
    }
    const res = await api('/api/cache/set-dir', 'POST', { path: picked.path });
    if (res.snapshot) applySnapshot(res.snapshot);
    closeChangeCacheDirDialog();
    showToast(res.message || (res.ok ? '已更新 OCR 缓存目录' : '修改缓存目录失败'));
  } catch (e) {
    showToast('修改缓存目录失败：' + e.message);
  } finally {
    if (btn) btn.disabled = false;
  }
}

function openClearCacheDialog() {
  if (appState.queue_running) {
    showToast('当前有识别任务正在运行，请先暂停或等待完成后再清空缓存');
    return;
  }
  const ci = appState.cache_info || {};
  const sizeText = fmtBytes(ci.total_bytes || 0);
  const chunkCount = Number(ci.chunk_count || 0);
  const descEl = document.getElementById('cache-clear-desc');
  const metaEl = document.getElementById('cache-clear-size-meta');
  if (descEl) {
    descEl.textContent = chunkCount > 0
      ? `当前缓存目录内有 ${chunkCount} 个未完成断点分包，共占用 ${sizeText}。清空后，尚未完工的文件下次将从第 1 页重新识别。`
      : `当前缓存目录共占用 ${sizeText}，确认要彻底清理吗？`;
  }
  if (metaEl) {
    metaEl.textContent = `预计释放 ${sizeText}`;
  }
  document.getElementById('cache-clear-overlay').classList.remove('hidden');
}

function closeClearCacheDialog() {
  document.getElementById('cache-clear-overlay').classList.add('hidden');
}

async function confirmClearCache() {
  const btn = document.getElementById('btn-confirm-clear-cache');
  if (btn) btn.disabled = true;
  try {
    const res = await api('/api/cache/clear', 'POST');
    if (res.snapshot) applySnapshot(res.snapshot);
    closeClearCacheDialog();
    showToast(res.message || '已清空 OCR 缓存');
  } catch (e) {
    showToast('清空缓存失败：' + e.message);
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function shutdownService() {
  try {
    await api('/api/shutdown', 'POST');
    document.getElementById('shutdown-overlay').classList.remove('hidden');
  } catch (e) {
    showToast('关闭失败：' + e.message);
  }
}

/* ---------------- WINDOWS 11 FLUENT CHROME & AUTO-EXPANDING OVERLAY SCROLLBAR ---------------- */

const CAPTION_SVG_MAX = `<svg width="10" height="10" viewBox="0 0 10 10" fill="none"><rect x="1.5" y="1.5" width="7" height="7" rx="1" stroke="currentColor" stroke-width="1"/></svg>`;
const CAPTION_SVG_RESTORE = `<svg width="10" height="10" viewBox="0 0 10 10" fill="none"><rect x="1.5" y="3" width="5.8" height="5.8" rx="0.9" stroke="currentColor" stroke-width="1"/><path d="M3.2 3V2.1a.9.9 0 01.9-.9h3.8a.9.9 0 01.9.9v3.8a.9.9 0 01-.9.9H7.3" stroke="currentColor" stroke-width="1"/></svg>`;

window.__onWindowStateChanged = function(isMax) {
  const maximized = Boolean(isMax);
  document.body.classList.toggle('is-maximized', maximized);
  const btn = document.getElementById('btn-win-max');
  if (btn) {
    btn.innerHTML = maximized ? CAPTION_SVG_RESTORE : CAPTION_SVG_MAX;
    btn.title = maximized ? '还原' : '最大化';
    btn.setAttribute('aria-label', maximized ? '还原' : '最大化');
  }
  requestAnimationFrame(updateOverlayScrollbar);
};

function getNativeApi() {
  return window.pywebview && window.pywebview.api ? window.pywebview.api : null;
}

function initNativeWindowChrome() {
  const btnMin = document.getElementById('btn-win-min');
  const btnMax = document.getElementById('btn-win-max');
  const btnClose = document.getElementById('btn-win-close');
  const dragBar = document.getElementById('win-titlebar-drag');

  if (btnMin) {
    btnMin.addEventListener('click', () => {
      const apiBridge = getNativeApi();
      if (apiBridge && apiBridge.minimize) apiBridge.minimize();
    });
  }
  if (btnMax) {
    btnMax.addEventListener('click', async () => {
      const apiBridge = getNativeApi();
      if (apiBridge && apiBridge.toggle_maximize) {
        try {
          const isMax = await apiBridge.toggle_maximize();
          window.__onWindowStateChanged(isMax);
        } catch (_) {}
      }
    });
  }
  if (btnClose) {
    btnClose.addEventListener('click', () => {
      const apiBridge = getNativeApi();
      if (apiBridge && apiBridge.close) apiBridge.close();
    });
  }

  if (dragBar) {
    let pendingDrag = false;
    let startX = 0;
    let startY = 0;

    dragBar.addEventListener('mousedown', (e) => {
      if (e.button !== 0) return;
      pendingDrag = true;
      startX = e.screenX;
      startY = e.screenY;
    });

    window.addEventListener('mousemove', (e) => {
      if (!pendingDrag) return;
      if (Math.abs(e.screenX - startX) >= 3 || Math.abs(e.screenY - startY) >= 3) {
        pendingDrag = false;
        const apiBridge = getNativeApi();
        if (apiBridge && apiBridge.start_drag) {
          apiBridge.start_drag();
        }
      }
    });

    window.addEventListener('mouseup', () => {
      pendingDrag = false;
    });

    dragBar.addEventListener('dblclick', async () => {
      pendingDrag = false;
      const apiBridge = getNativeApi();
      if (apiBridge && apiBridge.toggle_maximize) {
        try {
          const isMax = await apiBridge.toggle_maximize();
          window.__onWindowStateChanged(isMax);
        } catch (_) {}
      }
    });
  }

  // 8-direction invisible edge/corner resize strips
  document.querySelectorAll('.resize-edge').forEach((el) => {
    el.addEventListener('mousedown', (e) => {
      if (e.button !== 0) return;
      e.preventDefault();
      const edge = el.getAttribute('data-edge');
      const apiBridge = getNativeApi();
      if (edge && apiBridge && apiBridge.start_resize) {
        apiBridge.start_resize(edge);
      }
    });
  });
}

let overlaySbFadeTimer = null;

function updateOverlayScrollbar() {
  const viewport = document.getElementById('app-scroll-viewport');
  const track = document.getElementById('fluent-overlay-sb');
  const thumb = document.getElementById('fluent-overlay-sb-thumb');
  if (!viewport || !track || !thumb) return;

  const scrollH = viewport.scrollHeight;
  const clientH = viewport.clientHeight;
  const maxScroll = scrollH - clientH;

  if (maxScroll <= 2) {
    track.classList.add('hidden');
    return;
  }

  track.classList.remove('hidden');
  const trackH = track.clientHeight - 4;
  if (trackH <= 0) return;

  const thumbH = Math.max(36, Math.round((clientH / scrollH) * trackH));
  const maxThumbTop = Math.max(0, trackH - thumbH);
  const ratio = viewport.scrollTop / maxScroll;
  const thumbTop = Math.round(ratio * maxThumbTop);

  thumb.style.height = `${thumbH}px`;
  thumb.style.transform = `translateY(${thumbTop}px)`;
}

function initFluentOverlayScrollbar() {
  const viewport = document.getElementById('app-scroll-viewport');
  const track = document.getElementById('fluent-overlay-sb');
  const thumb = document.getElementById('fluent-overlay-sb-thumb');
  const root = document.getElementById('app-root');
  if (!viewport || !track || !thumb) return;

  viewport.addEventListener('scroll', () => {
    updateOverlayScrollbar();
    track.classList.add('is-scrolling');
    clearTimeout(overlaySbFadeTimer);
    overlaySbFadeTimer = setTimeout(() => {
      track.classList.remove('is-scrolling');
    }, 900);
  }, { passive: true });

  window.addEventListener('resize', () => requestAnimationFrame(updateOverlayScrollbar));
  if (typeof ResizeObserver !== 'undefined' && root) {
    const ro = new ResizeObserver(() => requestAnimationFrame(updateOverlayScrollbar));
    ro.observe(root);
    ro.observe(viewport);
  }

  // Smooth mouse drag on Fluent overlay scrollbar thumb
  let dragging = false;
  let dragStartY = 0;
  let dragStartScrollTop = 0;

  thumb.addEventListener('mousedown', (e) => {
    if (e.button !== 0) return;
    e.preventDefault();
    e.stopPropagation();
    dragging = true;
    dragStartY = e.clientY;
    dragStartScrollTop = viewport.scrollTop;
    track.classList.add('is-dragging');
  });

  window.addEventListener('mousemove', (e) => {
    if (!dragging) return;
    const trackH = track.clientHeight - 4;
    const thumbH = thumb.offsetHeight;
    const maxThumbTop = Math.max(1, trackH - thumbH);
    const maxScroll = Math.max(1, viewport.scrollHeight - viewport.clientHeight);
    const deltaY = e.clientY - dragStartY;
    viewport.scrollTop = dragStartScrollTop + (deltaY / maxThumbTop) * maxScroll;
  });

  window.addEventListener('mouseup', () => {
    if (!dragging) return;
    dragging = false;
    track.classList.remove('is-dragging');
  });

  // Click on track jumps cleanly to that scroll position
  track.addEventListener('mousedown', (e) => {
    if (e.target === thumb || e.button !== 0) return;
    const rect = track.getBoundingClientRect();
    const clickY = e.clientY - rect.top;
    const ratio = Math.max(0, Math.min(1, clickY / Math.max(1, rect.height)));
    viewport.scrollTo({
      top: ratio * (viewport.scrollHeight - viewport.clientHeight),
      behavior: 'smooth'
    });
  });
}

/* ---------------- INIT & SSE LIVE STREAM ---------------- */

function connectSSE() {
  const es = new EventSource('/api/events');
  es.onmessage = (evt) => {
    try {
      const msg = JSON.parse(evt.data);
      if (msg.type === 'state' && msg.snapshot) {
        applySnapshot(msg.snapshot);
      } else if (msg.type === 'theme' && msg.theme) {
        if (msg.theme !== appState.theme) {
          syncThemeDomOnly(msg.theme);
        }
      } else if (msg.type === 'log' && msg.line) {
        appState.logs.push(msg.line);
        if (appState.logs.length > 500) appState.logs = appState.logs.slice(-500);
        if (ui.logExpanded) {
          const box = document.getElementById('log-scroll-box');
          if (box) {
            const div = document.createElement('div');
            div.className = 'log-line';
            div.textContent = msg.line;
            box.appendChild(div);
            box.scrollTop = box.scrollHeight;
          }
        } else {
          const prev = document.querySelector('.log-preview');
          if (prev) prev.textContent = msg.line;
        }
      }
    } catch (_) {}
  };
  es.onerror = () => {
    es.close();
    setTimeout(connectSSE, 3000);
  };
}

function bindDialogClose(xBtnId, cancelBtnId, closeFn) {
  const xBtn = document.getElementById(xBtnId);
  if (xBtn) {
    xBtn.innerHTML = ICONS.close;
    xBtn.onclick = closeFn;
  }
  const cancelBtn = document.getElementById(cancelBtnId);
  if (cancelBtn) cancelBtn.onclick = closeFn;
}

document.addEventListener('DOMContentLoaded', async () => {
  initNativeWindowChrome();
  initFluentOverlayScrollbar();

  bindDialogClose('btn-close-token-x', 'btn-close-token-cancel', closeTokenDialog);
  document.getElementById('btn-save-tokens').onclick = saveBulkTokens;
  document.getElementById('btn-test-all-tokens').onclick = testAllTokens;

  bindDialogClose('btn-close-picker-x', 'btn-picker-cancel', closePickerDialog);
  document.getElementById('btn-picker-confirm').onclick = confirmPickerDialog;
  document.getElementById('btn-picker-toggle-expand').onclick = pickerToggleExpandAll;
  document.getElementById('btn-picker-all').onclick = pickerSelectAll;
  document.getElementById('btn-picker-invert').onclick = pickerInvertSelection;
  document.getElementById('btn-picker-uncheck-ocr').onclick = pickerUncheckExistingOcr;
  document.getElementById('picker-search-input').addEventListener('input', (e) => {
    pickerState.searchQuery = e.target.value || '';
    renderPickerModal(false);
  });

  bindDialogClose('btn-close-cache-x', 'btn-cancel-clear-cache', closeClearCacheDialog);
  document.getElementById('btn-confirm-clear-cache').onclick = confirmClearCache;

  bindDialogClose('btn-close-cache-dir-x', 'btn-cancel-change-cache-dir', closeChangeCacheDirDialog);
  document.getElementById('btn-confirm-change-cache-dir').onclick = confirmChangeCacheDir;

  bindDialogClose('btn-close-queue-clear-x', 'btn-cancel-clear-queue', closeClearQueueDialog);
  document.getElementById('btn-confirm-clear-queue').onclick = confirmClearQueue;

  bindDialogClose('btn-close-exit-x', 'btn-cancel-exit-app', closeExitConfirmDialog);
  document.getElementById('btn-confirm-exit-app').onclick = confirmExitApp;

  // Live 1-second ticking timer for running PDF tasks
  setInterval(updateRunningTaskTimers, 1000);

  // Keep midnight quota countdown fresh every minute when exhausted banner is visible
  setInterval(() => {
    if (appState.tokens_exhausted_alert) renderMain();
  }, 60000);

  // Auto-clear drag highlight if pointer leaves or returns without drop
  document.addEventListener('dragleave', (e) => {
    if (e.relatedTarget === null) {
      window.__setDropActive(false);
    }
  });
  window.addEventListener('blur', () => window.__setDropActive(false));
  document.addEventListener('mousemove', () => {
    if (ui.dropActive) window.__setDropActive(false);
  });

  // Visual drag highlight fallback in browser mode (native drops handled by pywebview)
  document.addEventListener('dragover', (e) => {
    if (!appState.is_desktop) {
      e.preventDefault();
      window.__setDropActive(true);
    }
  });
  document.addEventListener('drop', (e) => {
    if (!appState.is_desktop) {
      e.preventDefault();
      window.__setDropActive(false);
      showToast('浏览器模式受安全限制无法直读拖入路径，请使用原生窗口启动或点击右侧按钮');
    }
  });

  document.addEventListener('click', () => {
    if (ui.openCombo) {
      ui.openCombo = null;
      renderMain();
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (ui.openCombo) {
        ui.openCombo = null;
        renderMain();
      } else if (!document.getElementById('exit-confirm-overlay').classList.contains('hidden')) {
        closeExitConfirmDialog();
      } else if (!document.getElementById('queue-clear-overlay').classList.contains('hidden')) {
        closeClearQueueDialog();
      } else if (!document.getElementById('cache-dir-overlay').classList.contains('hidden')) {
        closeChangeCacheDirDialog();
      } else if (!document.getElementById('cache-clear-overlay').classList.contains('hidden')) {
        closeClearCacheDialog();
      } else if (!document.getElementById('picker-dialog-overlay').classList.contains('hidden')) {
        closePickerDialog();
      } else if (!document.getElementById('token-dialog-overlay').classList.contains('hidden')) {
        closeTokenDialog();
      }
    }
  });

  try {
    const snap = await api('/api/state');
    applySnapshot(snap);
  } catch (_) {
    renderMain();
  }
  connectSSE();
});
