/* unSCAN (powered by Paddle OCR) v0.2 - Frontend Controller (Fluent Design 2) */

const ICONS = {
  settings: `<svg width="15" height="15" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="10" cy="10" r="2.8"/><path d="M16.2 12.2a1.3 1.3 0 00.26 1.43l.05.05a1.55 1.55 0 01-2.19 2.19l-.05-.05a1.3 1.3 0 00-1.43-.26 1.3 1.3 0 00-.79 1.19v.14a1.55 1.55 0 01-3.1 0v-.07a1.3 1.3 0 00-.85-1.19 1.3 1.3 0 00-1.43.26l-.05.05a1.55 1.55 0 01-2.19-2.19l.05-.05a1.3 1.3 0 00.26-1.43 1.3 1.3 0 00-1.19-.79h-.14a1.55 1.55 0 010-3.1h.07a1.3 1.3 0 001.19-.85 1.3 1.3 0 00-.26-1.43l-.05-.05a1.55 1.55 0 012.19-2.19l.05.05a1.3 1.3 0 001.43.26h.06a1.3 1.3 0 00.79-1.19v-.14a1.55 1.55 0 013.1 0v.07a1.3 1.3 0 00.79 1.19 1.3 1.3 0 001.43-.26l.05-.05a1.55 1.55 0 012.19 2.19l-.05.05a1.3 1.3 0 00-.26 1.43v.06a1.3 1.3 0 001.19.79h.14a1.55 1.55 0 010 3.1h-.07a1.3 1.3 0 00-1.19.79z"/></svg>`,
  doc: `<svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 2.5h5.8L15.5 6.7V16a1.5 1.5 0 01-1.5 1.5h-8.5A1.5 1.5 0 014 16V4a1.5 1.5 0 011.5-1.5z"/><path d="M11 2.5v4.5h4.5M7 10.5h6M7 13.5h4.2"/></svg>`,
  folder: `<svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 5.5A1.5 1.5 0 014 4h3.6l1.7 1.8H16A1.5 1.5 0 0117.5 7.3v7.2A1.5 1.5 0 0116 16H4a1.5 1.5 0 01-1.5-1.5v-9z"/></svg>`,
  folderXs: `<svg width="12" height="12" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 5.8A1.5 1.5 0 014 4.3h3.5l1.6 1.7H16a1.5 1.5 0 011.5 1.5v6.8A1.5 1.5 0 0116 15.8H4a1.5 1.5 0 01-1.5-1.5V5.8z"/></svg>`,
  dropUpload: `<svg width="40" height="40" viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 12.5v18a4 4 0 004 4h12.5" stroke-opacity="0.52"/><path d="M15.5 6.5h10.8l6.2 6.2v15.8a3.5 3.5 0 01-3.5 3.5H15.5a3.5 3.5 0 01-3.5-3.5V10a3.5 3.5 0 013.5-3.5z" fill="currentColor" fill-opacity="0.10"/><path d="M26 6.5V13h6.5"/><path d="M17.5 19h9.5M17.5 23.8h6.2"/></svg>`,
  sun: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2.1M12 19.3v2.1M2.6 12h2.1M19.3 12h2.1M5.35 5.35l1.5 1.5M17.15 17.15l1.5 1.5M18.65 5.35l-1.5 1.5M6.85 17.15l-1.5 1.5"/></svg>`,
  moon: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20.2 14.6A7.8 7.8 0 019.4 3.8a8.6 8.6 0 1010.8 10.8z"/></svg>`,
  power: `<svg width="15" height="15" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M10 3v6M6.2 5.4a6 6 0 107.6 0"/></svg>`,
  cpu: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="5" width="10" height="10" rx="1.5"/><path d="M8 2.5V5M12 2.5V5M8 15v2.5M12 15v2.5M2.5 8H5M2.5 12H5M15 8h2.5M15 12h2.5"/></svg>`,
  outputFormat: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 2.5h5.8L15.5 6.7V16a1.5 1.5 0 01-1.5 1.5h-8.5A1.5 1.5 0 014 16V4a1.5 1.5 0 011.5-1.5z"/><path d="M11 2.5v4.5h4.5M7 11h6M7 14h4"/></svg>`,
  resize: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="12" height="14" rx="1.5"/><path d="M7 7h6M7 10h6M7 13h4"/></svg>`,
  layers: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M10 3.5L17 7l-7 3.5L3 7l7-3.5z"/><path d="M3 10.5L10 14l7-3.5M3 13.8L10 17.3l7-3.5"/></svg>`,
  contrast: `<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="10" cy="10" r="6.5"/><path d="M10 3.5v13a6.5 6.5 0 000-13z" fill="currentColor" stroke="none"/></svg>`,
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
  check: `<svg width="10" height="10" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 7.2L5.6 10.2L11.5 4"/></svg>`,
  external: `<svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M6.5 3.5H3.8A1.3 1.3 0 002.5 4.8v7.4a1.3 1.3 0 001.3 1.3h7.4a1.3 1.3 0 001.3-1.3V9.5M9.5 2.5h4v4M13.5 2.5L7.5 8.5"/></svg>`,
  inbox: `<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"><path d="M4 13V6a2 2 0 012-2h12a2 2 0 012 2v7"/><path d="M4 13h4.2l1.6 2.5h4.4L15.8 13H20v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5z"/></svg>`
};

const ENGINES = [
  { id: 'PP-StructureV3', name: 'PP-StructureV3', badge: '推荐' },
  { id: 'PP-OCRv5', name: 'PP-OCRv5', badge: '备用' }
];

const OUTPUT_FORMATS = [
  { id: 'both', label: '同时输出 PDF 与 MD', chip: 'PDF + MD', badge: '默认', accent: true },
  { id: 'pdf', label: '仅输出双层 PDF', chip: '仅 PDF', badge: '_OCR.pdf', accent: false },
  { id: 'md', label: '仅输出 Markdown', chip: '仅 MD', badge: '_OCR.md', accent: false }
];

const CLOSE_ACTIONS = [
  { id: 'ask', label: '每次询问' },
  { id: 'tray', label: '缩到后台托盘' },
  { id: 'exit', label: '直接退出' }
];

const ACCENTS = [
  { id: 'blue', name: '霁蓝', light: '#005fb8', dark: '#60cdff' },
  { id: 'purple', name: '黛紫', light: '#744da9', dark: '#c59df5' },
  { id: 'amber', name: '琥珀', light: '#9d5d00', dark: '#f2c96b' },
  { id: 'green', name: '松绿', light: '#107c41', dark: '#6ccb8e' }
];

const OPTION_TIPS = {
  engine: 'PP-StructureV3 能同时识别版面、表格和印刷页码；若主引擎额度用尽，可切换到 PP-OCRv5 备用。每 50 页会自动保存断点缓存。',
  output: '可自由选择同时输出可搜索双层 PDF 与干净 Markdown，或只输出其中一种，成品自动保存在原 PDF 所在文件夹。',
  normalize_size: '把扫描书里大小参差不齐的页面自动统一成整齐尺寸；遇到横版跨页会先识别，再将图文同步顺时针旋转 90°。',
  force_overwrite: '关闭时会自动跳过原本就有文字的页面以节省额度；如果旧 PDF 文字层错乱，打开此开关即可无损清除并重新识别。',
  ccitt_compress: '保持原图分辨率不变，将页面无损转为极小体积的纯黑白图像，特别适合纯文字学术书籍和影印史料。',
  api_rule: '按引擎独立记额，按顺序消耗；遇 429 瞬时频控或 300 秒超时先冷却 60 秒并立即切下一个 Key；北京时间 00:00 归零，00:01 自动续跑。'
};

let appState = {
  is_desktop: false,
  platform: 'windows',
  version: 'v0.2.0',
  github_url: 'https://github.com/OMICRON1156/unSCAN',
  theme: 'light',
  accent_color: 'blue',
  auto_check_updates: true,
  update_info: {
    checked: false,
    ok: true,
    current_version: 'v0.2.0',
    latest_version: 'v0.2.0',
    has_update: false,
    release_url: 'https://github.com/OMICRON1156/unSCAN/releases',
    repo_url: 'https://github.com/OMICRON1156/unSCAN',
    status_text: '当前版本 v0.2.0',
    error: ''
  },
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
    acrylic_tint_opacity_dark: 0.70,
    bloom_opacity: 1.0
  },
  window: {
    close_action: 'ask',
    tray_notifications: true,
    width: 1120,
    height: 860
  },
  token_summary: { total: 0, available: 0, cooling_down: 0, exhausted: 0, invalid: 0, current_index: null, today_pages: 0 },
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
  settingsOpen: false,
  settingsTab: 'appearance',
  tokenDraft: '',
  testingTokenId: null,
  testingAll: false,
  checkingUpdates: false,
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
  ignoredOcr: 0,
  rulePdf: true,
  ruleMd: true,
  ruleText: false,
  matchMode: 'all'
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

function helpTipHtml(text, below = false) {
  return `
    <span class="help-tip-wrap">
      <button type="button" class="help-tip-btn" tabindex="0" aria-label="查看说明">?</button>
      <span class="help-tip-popover ${below ? 'is-below' : ''}" role="tooltip">${esc(text)}</span>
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

function formatCountdownToBeijingMidnight() {
  const nowMs = Date.now();
  const bjOffsetMs = 8 * 3600 * 1000;
  const bjNow = new Date(nowMs + bjOffsetMs);
  const nextBjMidnightUtcMs = Date.UTC(
    bjNow.getUTCFullYear(),
    bjNow.getUTCMonth(),
    bjNow.getUTCDate() + 1,
    0, 1, 0, 0
  ) - bjOffsetMs;
  const diffMs = Math.max(0, nextBjMidnightUtcMs - nowMs);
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

/* Book-title tags rule: ONLY error uses red pill; every other book status stays monochrome */
function bookStatusPillClass(status) {
  return status === 'error' ? 'w-pill-err' : 'w-pill-mono';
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
  const bloomOpacity = Number(app.bloom_opacity ?? 1.0);
  const acrylicOn = hasWinChrome && app.acrylic_enabled !== false;

  document.body.setAttribute('data-theme', appState.theme || 'light');
  document.body.setAttribute('data-accent', appState.accent_color || 'blue');
  document.documentElement.style.setProperty('--acrylic-tint-light', String(lightOpacity));
  document.documentElement.style.setProperty('--acrylic-tint-dark', String(darkOpacity));
  document.documentElement.style.setProperty('--bloom-opacity', String(bloomOpacity));
  document.body.classList.toggle('is-desktop', hasWinChrome);
  document.body.classList.toggle('has-acrylic', acrylicOn);

  const titlebar = document.getElementById('win-titlebar');
  if (titlebar) {
    titlebar.classList.toggle('hidden', !hasWinChrome);
  }
}

function applySnapshot(snap) {
  if (!snap) return;
  const draftEl = document.getElementById('token-bulk-input');
  if (draftEl) ui.tokenDraft = draftEl.value;
  appState = snap;
  applyAppearance();
  renderMain();
  if (ui.settingsOpen) renderSettingsModal();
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
  if (opts.force_overwrite) chips.push(`<span class="w-tag">强制覆盖现有文字层</span>`);
  if (!mdOnly && opts.ccitt_compress) chips.push(`<span class="w-tag">CCITT压缩</span>`);
  if (appState.options_locked) chips.push(`<span class="w-tag w-tag-warn">处理中已锁定</span>`);
  return chips.join('');
}

function renderComboBox({ id, menuKey, items, currentId, onToggle, onSelect, locked = false, title = '' }) {
  const current = items.find(item => item.id === currentId) || items[0];
  const isOpen = !locked && ui.openCombo === menuKey;
  const labelOf = item => item.label || item.name || '';
  const isAccent = item => Boolean(item.accent || item.id === 'PP-StructureV3');

  return `
    <div class="w-combo" id="${id}">
      <button type="button"
              class="w-combo-trigger"
              aria-haspopup="listbox"
              aria-expanded="${isOpen}"
              ${title ? `title="${esc(title)}"` : ''}
              ${locked ? 'disabled' : ''}
              onclick="event.stopPropagation(); ${onToggle}('${menuKey}')">
        <span style="display:flex;align-items:center;gap:6px;min-width:0;overflow:hidden;">
          <span style="font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${esc(labelOf(current))}</span>
          ${current.badge ? `<span class="w-tag ${isAccent(current) ? 'w-tag-accent' : ''}">${esc(current.badge)}</span>` : ''}
        </span>
        <span class="w-combo-chevron">${ICONS.chevronDown}</span>
      </button>
      ${isOpen ? `
        <div class="w-combo-flyout" role="listbox" onclick="event.stopPropagation()">
          ${items.map(opt => {
            const selected = opt.id === currentId;
            return `
              <button type="button"
                      role="option"
                      aria-selected="${selected}"
                      class="w-combo-item ${selected ? 'is-selected' : ''}"
                      onclick="${onSelect}('${opt.id}')">
                <span class="combo-item-title">${esc(labelOf(opt))}</span>
                ${opt.badge ? `<span class="w-tag ${isAccent(opt) ? 'w-tag-accent' : ''}">${esc(opt.badge)}</span>` : ''}
              </button>
            `;
          }).join('')}
        </div>
      ` : ''}
    </div>
  `;
}

function fluentEngineComboHtml() {
  const locked = Boolean(appState.options_locked);
  return renderComboBox({
    id: 'engine-combo',
    menuKey: 'engine',
    items: ENGINES,
    currentId: appState.options.engine || 'PP-StructureV3',
    onToggle: 'toggleComboMenu',
    onSelect: 'selectEngine',
    locked,
    title: locked ? '处理队列进行中，等待全部完成或清空队列后可调整' : '切换 PaddleOCR 识别引擎'
  });
}

function fluentOutputComboHtml() {
  const locked = Boolean(appState.options_locked);
  return renderComboBox({
    id: 'output-combo',
    menuKey: 'output',
    items: OUTPUT_FORMATS,
    currentId: appState.options.output_format || 'both',
    onToggle: 'toggleComboMenu',
    onSelect: 'selectOutputFormat',
    locked,
    title: locked ? '处理队列进行中，等待全部完成或清空队列后可调整' : '选择输出文件格式'
  });
}

function fluentCloseActionComboHtml() {
  return renderComboBox({
    id: 'close-action-combo',
    menuKey: 'close_action',
    items: CLOSE_ACTIONS,
    currentId: (appState.window && appState.window.close_action) || 'ask',
    onToggle: 'toggleSettingsCombo',
    onSelect: 'selectCloseAction'
  });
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

/* ---------------- MAIN VIEW SECTIONS ---------------- */

function renderHeaderSection() {
  const ts = appState.token_summary || { total: 0 };
  const upd = appState.update_info || {};
  return `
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
      </div>

      <div class="header-actions">
        <button type="button" onclick="openSettingsDialog(tsMissingKey() ? 'tokens' : 'appearance')" class="w-btn-std">
          ${ICONS.settings}
          <span>设置</span>
          ${ts.total === 0 ? `<span class="w-tag w-tag-warn">未配置 Key</span>` : ''}
          ${upd.has_update ? `<span class="update-dot" title="发现新版本"></span>` : ''}
        </button>
        ${!appState.is_desktop ? `
          <button type="button" onclick="shutdownService()" class="w-btn-subtle">
            ${ICONS.power}
            <span>退出服务</span>
          </button>
        ` : ''}
      </div>
    </header>
  `;
}

function renderAlertBannersSection() {
  let html = '';
  if (appState.recoverable_count > 0) {
    html += `
      <div class="infobar-info">
        <div class="infobar-left">
          <span class="infobar-info-icon">${ICONS.infoFilled}</span>
          <div>
            <div class="infobar-title">检测到上次还有 ${appState.recoverable_count} 本未完成的队列</div>
            <div class="chip-row" style="margin-top:4px;">
              ${(appState.recoverable_preview || []).map(name => `<span class="w-tag">${esc(name)}</span>`).join('')}
              ${appState.recoverable_count > 3 ? `<span class="w-tag">等共 ${appState.recoverable_count} 本</span>` : ''}
            </div>
          </div>
        </div>
        <div class="infobar-actions">
          <button type="button" onclick="restorePreviousSession(false)" class="w-btn-std btn-sm">恢复队列</button>
          <button type="button" onclick="restorePreviousSession(true)" class="w-btn-accent btn-sm">恢复队列并直接开始</button>
          <button type="button" onclick="dismissRecoverableSession()" class="w-btn-subtle btn-sm">取消</button>
        </div>
      </div>
    `;
  }
  if (appState.tokens_exhausted_alert) {
    html += `
      <div class="infobar-warn">
        <div class="infobar-left">
          <span class="infobar-icon">${ICONS.warnFilled}</span>
          <div>
            <div class="infobar-title">当前引擎（${esc(appState.options.engine)}）所有 API Key 今日额度已耗尽</div>
            <div class="infobar-desc">${esc(appState.exhausted_message || '已完成的分包进度已保存，不会重复扣费。')}</div>
            <div class="chip-row" style="margin-top:6px;">
              <span class="w-tag w-tag-warn">预计 ${formatCountdownToBeijingMidnight()}后（北京时间 00:01）自动续跑</span>
            </div>
          </div>
        </div>
        <div class="infobar-actions">
          <button type="button" onclick="openSettingsDialog('tokens')" class="w-btn-accent btn-sm">管理 API Key</button>
          <button type="button" onclick="dismissExhausted()" class="w-btn-subtle icon-only-sm" aria-label="关闭">${ICONS.close}</button>
        </div>
      </div>
    `;
  }
  return html;
}

function renderSetupSection() {
  return `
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
            <div class="split-left">
              <div id="drop-zone"
                   class="drop-zone ${ui.dropActive ? 'is-dragover' : ''}"
                   onclick="pickNativeFiles()"
                   title="拖放 PDF 文件或文件夹到此处，或点击选择文件">
                <span class="drop-zone-icon">${ICONS.dropUpload}</span>
                <div class="drop-zone-text">
                  <div class="drop-zone-title">将 PDF 文件或文件夹拖放到此处</div>
                </div>
              </div>

              <div class="upload-btn-pair">
                <button type="button" onclick="pickNativeFiles()" class="w-btn-accent">
                  ${ICONS.doc}<span>添加 PDF</span>
                </button>
                <button type="button" onclick="pickNativeFolder()" class="w-btn-std">
                  ${ICONS.folder}<span>添加文件夹</span>
                </button>
              </div>
            </div>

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

              ${settingRowToggle(ICONS.resize, '统一页面尺寸', OPTION_TIPS.normalize_size, 'normalize_size', true)}
              ${settingRowToggle(ICONS.layers, '强制覆盖现有文字层', OPTION_TIPS.force_overwrite, 'force_overwrite', false)}
              ${settingRowToggle(ICONS.contrast, 'CCITT压缩', OPTION_TIPS.ccitt_compress, 'ccitt_compress', true)}
            </div>
          </div>
        </div>
      ` : ''}
    </section>
  `;
}

function renderTaskRow(t, multiKey) {
  const pct = t.total_pages > 0 ? Math.min(100, Math.round((t.done_pages / t.total_pages) * 100)) : 0;
  return `
    <div class="w-task-row ${t.status === 'running' ? 'is-running' : ''}">
      <div class="task-main">
        <div class="task-title-row">
          <span class="task-name" title="${esc(t.pdf_path)}">${esc(t.display_name)}</span>
          <span class="status-pill ${bookStatusPillClass(t.status)}">${esc(t.status_text)}</span>
          ${multiKey && t.status === 'running' && t.active_token_index ? `<span class="w-tag">Key #${t.active_token_index}</span>` : ''}
          ${(t.tags || []).map(tag => `<span class="w-tag">${esc(tag)}</span>`).join('')}
        </div>
        <div class="task-meta-row">
          <button type="button"
                  class="task-dir-link"
                  title="点击打开所在目录并定位文件：${esc(t.source_dir)}"
                  onclick="openFolder('${t.id}')">
            ${ICONS.folderXs}<span>${esc(t.source_dir)}</span>
          </button>
        </div>
        ${t.error_message ? `<div class="task-error">${esc(t.error_message)}</div>` : ''}
      </div>

      <div class="task-right">
        ${t.status === 'error' ? `
          <button type="button" onclick="retryTask('${t.id}')" class="w-btn-std btn-sm" title="重试该文件">
            ${ICONS.retry}<span>重试</span>
          </button>
        ` : ''}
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
        <button type="button" onclick="removeTask('${t.id}')" class="w-btn-subtle icon-only-sm" title="移除任务" ${t.status === 'running' ? 'disabled' : ''}>
          ${ICONS.close}
        </button>
      </div>
    </div>
  `;
}

function renderQueueSection() {
  const allTasks = appState.tasks || [];
  const multiKey = Number((appState.token_summary || {}).total || 0) > 1;
  const totalPct = appState.total_pages > 0
    ? Math.min(100, Math.round((appState.done_pages / appState.total_pages) * 100))
    : 0;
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
    ? '当前队列为空'
    : (ui.taskFilter === 'done'
      ? '暂时还没有已完成的文件'
      : (ui.taskFilter === 'error' ? '当前没有异常文件' : '暂无待处理 PDF'));

  return `
    <section class="section-block z-queue">
      <div class="section-heading-row">
        <span class="section-heading">任务队列</span>
        <span class="section-meta">已完成 ${appState.done_pages.toLocaleString()} / ${appState.total_pages.toLocaleString()} 页（${totalPct}%）</span>
      </div>

      <div class="w-expander">
        <div class="queue-toolbar">
          <div class="queue-toolbar-left">
            <button type="button" onclick="startQueue()" class="w-btn-accent" ${appState.queue_running ? 'disabled' : ''}>
              ${ICONS.play}<span>${appState.queue_running ? '正在处理中' : '开始 / 继续'}</span>
            </button>
            <button type="button" onclick="pauseQueue()" class="w-btn-std" ${!appState.queue_running || appState.pause_requested ? 'disabled' : ''}>
              ${ICONS.pause}<span>${appState.pause_requested ? '正在暂停' : '暂停'}</span>
            </button>
            <button type="button" onclick="clearCompleted()" class="w-btn-subtle" ${countDone === 0 ? 'disabled' : ''}>清除已完成</button>
            <button type="button" onclick="openClearQueueDialog()" class="w-btn-subtle" ${appState.queue_running || countAll === 0 ? 'disabled' : ''}>清空队列</button>
          </div>

          <div class="queue-filter-bar" role="tablist" aria-label="任务状态筛选">
            <button type="button" role="tab" aria-selected="${ui.taskFilter === 'all'}"
                    class="queue-filter-tab ${ui.taskFilter === 'all' ? 'is-active' : ''}"
                    onclick="setTaskFilter('all')">
              <span>全部</span><span class="queue-filter-count">${countAll}</span>
            </button>
            <button type="button" role="tab" aria-selected="${ui.taskFilter === 'pending'}"
                    class="queue-filter-tab ${ui.taskFilter === 'pending' ? 'is-active' : ''}"
                    onclick="setTaskFilter('pending')">
              <span>队列</span><span class="queue-filter-count">${countPending}</span>
            </button>
            <button type="button" role="tab" aria-selected="${ui.taskFilter === 'done'}"
                    class="queue-filter-tab ${ui.taskFilter === 'done' ? 'is-active' : ''}"
                    onclick="setTaskFilter('done')">
              <span>完成</span><span class="queue-filter-count">${countDone}</span>
            </button>
            <button type="button" role="tab" aria-selected="${ui.taskFilter === 'error'}"
                    class="queue-filter-tab ${ui.taskFilter === 'error' ? 'is-active' : ''} ${countError > 0 ? 'has-error-badge' : ''}"
                    onclick="setTaskFilter('error')">
              <span>异常</span><span class="queue-filter-count">${countError}</span>
            </button>
          </div>
        </div>

        ${displayTasks.length === 0 ? `
          <div class="empty-queue">
            <div style="opacity:0.55;display:inline-flex;">${ICONS.inbox}</div>
            <div class="empty-queue-title">${emptyFilterMsg}</div>
          </div>
        ` : `
          <div>${displayTasks.map(t => renderTaskRow(t, multiKey)).join('')}</div>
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
}

function renderLogsSection() {
  const lastLog = appState.logs.length > 0 ? appState.logs[appState.logs.length - 1] : '等待任务加入...';
  return `
    <section class="section-block">
      <div class="section-heading-row"><span class="section-heading">运行日志</span></div>
      <div class="w-settings-card utility-card">
        <div class="utility-row">
          <div class="utility-row-left">
            <span class="expander-icon">${ICONS.terminal}</span>
            <span style="font-size:13px;font-weight:500;flex-shrink:0;">运行日志</span>
            <span class="log-preview">${esc(lastLog)}</span>
          </div>
          <div class="utility-row-actions">
            ${ui.logExpanded ? `
              <button type="button" onclick="copyLogs()" class="w-btn-std btn-sm">
                ${ICONS.copy}<span>复制日志</span>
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
              ${ICONS.folderOpen}<span>打开日志目录</span>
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
  root.innerHTML = [
    renderHeaderSection(),
    renderAlertBannersSection(),
    renderSetupSection(),
    renderQueueSection(),
    renderLogsSection()
  ].join('');

  if (ui.logExpanded) {
    const box = document.getElementById('log-scroll-box');
    if (box) box.scrollTop = box.scrollHeight;
  }
  requestAnimationFrame(updateOverlayScrollbar);
}

function tsMissingKey() {
  return Number((appState.token_summary || {}).total || 0) === 0;
}

/* ---------------- FILE PICKER TREE MODAL + MULTI-CONDITION FILTER ---------------- */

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
  return { ...node, files: matchedFiles, children: matchedChildren };
}

function computeNodeStats(node) {
  let total = 0, selectable = 0, selected = 0;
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

function matchesPickerFilterRules(item) {
  const active = [];
  if (pickerState.rulePdf) active.push(Boolean(item.has_ocr_pdf));
  if (pickerState.ruleMd) active.push(Boolean(item.has_ocr_md));
  if (pickerState.ruleText) active.push(Boolean(item.has_text_layer));
  if (active.length === 0) return false;
  return pickerState.matchMode === 'all' ? active.every(Boolean) : active.some(Boolean);
}

function handleScanResult(scan) {
  if (!scan || scan.cancelled) return;
  const cands = scan.candidates || [];
  if (cands.length === 0) {
    const extra = scan.ignored_ocr > 0 ? `（已跳过 ${scan.ignored_ocr} 个 *_OCR.pdf）` : '';
    showToast(`未发现可识别的 PDF 文件${extra}`);
    return;
  }

  // Fast path: 1 single PDF file (not from folder) with zero existing OCR/text-layer flags
  if (
    !scan.from_folder &&
    cands.length === 1 &&
    !cands[0].has_ocr_pdf &&
    !cands[0].has_ocr_md &&
    !cands[0].has_text_layer &&
    !cands[0].in_queue &&
    !cands[0].unreadable
  ) {
    confirmAddPaths([cands[0].pdf_path]);
    return;
  }

  pickerState.candidates = cands;
  pickerState.tree = Array.isArray(scan.tree) && scan.tree.length > 0 ? scan.tree : buildFallbackTree(cands);
  pickerState.collapsedDirs = new Set();
  pickerState.hasSubfolders = treeHasSubfolders(pickerState.tree);
  pickerState.searchQuery = '';
  pickerState.ocrConflictCount = scan.ocr_conflict_count || 0;
  pickerState.ignoredOcr = scan.ignored_ocr || 0;
  pickerState.selectedPaths = new Set();

  // Smartly preset exclusion filter checkboxes from current output format
  const fmt = (appState.options && appState.options.output_format) || 'both';
  const cntPdf = cands.filter(c => c.has_ocr_pdf).length;
  const cntMd = cands.filter(c => c.has_ocr_md).length;
  const cntText = cands.filter(c => c.has_text_layer).length;
  pickerState.rulePdf = cntPdf > 0 && (fmt === 'both' || fmt === 'pdf');
  pickerState.ruleMd = cntMd > 0 && (fmt === 'both' || fmt === 'md');
  pickerState.ruleText = !pickerState.rulePdf && !pickerState.ruleMd && cntText > 0;
  pickerState.matchMode = 'all';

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
  const isHit = matchesPickerFilterRules(item);
  const disabled = item.in_queue || item.unreadable;
  const safeAttr = esc(item.pdf_path);
  return `
    <label class="picker-file-row ${isHit ? 'is-conflict' : ''}">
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
          ${item.has_ocr_md ? `<span class="w-tag w-tag-warn">已有 MD</span>` : ''}
          ${item.has_text_layer ? `<span class="w-tag w-tag-warn">已有文字层</span>` : ''}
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
    bodyHtml = `
      <div class="tree-children ${depth === 0 ? 'tree-children-root' : ''}">
        ${files.map(renderPickerFileRow).join('')}
        ${children.map(ch => renderTreeNode(ch, depth + 1, forceExpand)).join('')}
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

  const chips = [`<span class="w-tag">共发现 ${cands.length} 本</span>`];
  if (pickerState.ignoredOcr > 0) {
    chips.push(`<span class="w-tag">已忽略 ${pickerState.ignoredOcr} 个 _OCR.pdf</span>`);
  }
  document.getElementById('picker-summary-chips').innerHTML = chips.join('');

  // Multi-condition exclusion filter checkbox bar
  const cntPdf = cands.filter(c => c.has_ocr_pdf).length;
  const cntMd = cands.filter(c => c.has_ocr_md).length;
  const cntText = cands.filter(c => c.has_text_layer).length;
  const filterBar = document.getElementById('picker-filter-bar');

  if (cntPdf + cntMd + cntText > 0) {
    const activeRules = (pickerState.rulePdf ? 1 : 0) + (pickerState.ruleMd ? 1 : 0) + (pickerState.ruleText ? 1 : 0);
    const matchedSelected = cands.filter(
      c => !c.in_queue && !c.unreadable && pickerState.selectedPaths.has(c.pdf_path) && matchesPickerFilterRules(c)
    );
    filterBar.classList.remove('hidden');
    filterBar.innerHTML = `
      <div class="picker-filter-checks">
        <label class="picker-filter-opt ${cntPdf === 0 ? 'is-empty' : ''}">
          <input type="checkbox" ${pickerState.rulePdf ? 'checked' : ''} ${cntPdf === 0 ? 'disabled' : ''}
                 onchange="pickerState.rulePdf = this.checked; renderPickerModal(true)" />
          <span>已有 _OCR.pdf（${cntPdf}）</span>
        </label>
        <label class="picker-filter-opt ${cntMd === 0 ? 'is-empty' : ''}">
          <input type="checkbox" ${pickerState.ruleMd ? 'checked' : ''} ${cntMd === 0 ? 'disabled' : ''}
                 onchange="pickerState.ruleMd = this.checked; renderPickerModal(true)" />
          <span>已有 MD（${cntMd}）</span>
        </label>
        <label class="picker-filter-opt ${cntText === 0 ? 'is-empty' : ''}">
          <input type="checkbox" ${pickerState.ruleText ? 'checked' : ''} ${cntText === 0 ? 'disabled' : ''}
                 onchange="pickerState.ruleText = this.checked; renderPickerModal(true)" />
          <span>PDF 已有文字层（${cntText}）</span>
        </label>
      </div>
      <div class="picker-filter-right">
        ${activeRules >= 2 ? `
          <div class="match-seg" title="多条件组合方式">
            <button type="button" class="match-seg-btn ${pickerState.matchMode === 'all' ? 'is-active' : ''}"
                    onclick="pickerState.matchMode = 'all'; renderPickerModal(true)">同时满足</button>
            <button type="button" class="match-seg-btn ${pickerState.matchMode === 'any' ? 'is-active' : ''}"
                    onclick="pickerState.matchMode = 'any'; renderPickerModal(true)">任一满足</button>
          </div>
        ` : ''}
        <button type="button"
                id="btn-picker-uncheck-matched"
                class="w-btn-std btn-sm"
                ${matchedSelected.length === 0 ? 'disabled' : ''}
                onclick="pickerUncheckMatched()">
          一键取消选中（${matchedSelected.length}）
        </button>
      </div>
    `;
  } else {
    filterBar.classList.add('hidden');
    filterBar.innerHTML = '';
  }

  const toggleExpandBtn = document.getElementById('btn-picker-toggle-expand');
  if (toggleExpandBtn) {
    if (pickerState.hasSubfolders) {
      toggleExpandBtn.classList.remove('hidden');
      toggleExpandBtn.textContent = pickerState.collapsedDirs.size > 0 ? '全部展开' : '全部收起';
    } else {
      toggleExpandBtn.classList.add('hidden');
    }
  }

  if (viewTree.length === 0) {
    listEl.innerHTML = `<div class="empty-queue" style="padding:24px;"><div class="empty-queue-sub">没有匹配筛选条件的文件夹或 PDF 文件</div></div>`;
  } else {
    const forceExpand = Boolean(q);
    listEl.innerHTML = viewTree.map(root => renderTreeNode(root, 0, forceExpand)).join('');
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
    const subPaths = [];
    for (const root of pickerState.tree) {
      for (const ch of root.children || []) {
        collectCollapsibleFolderPaths([ch], 1, subPaths);
      }
    }
    pickerState.collapsedDirs = new Set(subPaths.length > 0 ? subPaths : paths);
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

function pickerUncheckMatched() {
  let removed = 0;
  for (const c of pickerState.candidates) {
    if (pickerState.selectedPaths.has(c.pdf_path) && matchesPickerFilterRules(c)) {
      pickerState.selectedPaths.delete(c.pdf_path);
      removed += 1;
    }
  }
  renderPickerModal(true);
  showToast(removed > 0 ? `已取消选中 ${removed} 个命中文件` : '没有需要取消的命中文件');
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

/* ---------------- FIXED-SIZE 5-TAB SETTINGS CENTER ---------------- */

function getSettingsTabs() {
  const isMac = appState.platform === 'macos';
  const upd = appState.update_info || {};
  const tabs = [{ id: 'appearance', label: '外观' }];
  if (!isMac) tabs.push({ id: 'general', label: '常规' });
  tabs.push(
    { id: 'tokens', label: 'API Key' },
    { id: 'cache', label: '缓存' },
    { id: 'about', label: '关于', dot: Boolean(upd.has_update) }
  );
  return tabs;
}

function openSettingsDialog(tab) {
  const tabs = getSettingsTabs();
  const target = tabs.some(t => t.id === tab) ? tab : tabs[0].id;
  ui.settingsTab = target;
  ui.settingsOpen = true;
  ui.openCombo = null;
  renderMain();
  renderSettingsModal();
  document.getElementById('settings-dialog-overlay').classList.remove('hidden');
}

function closeSettingsDialog() {
  const draftEl = document.getElementById('token-bulk-input');
  if (draftEl) ui.tokenDraft = draftEl.value;
  ui.settingsOpen = false;
  ui.openCombo = null;
  document.getElementById('settings-dialog-overlay').classList.add('hidden');
}

function switchSettingsTab(tabId) {
  const draftEl = document.getElementById('token-bulk-input');
  if (draftEl) ui.tokenDraft = draftEl.value;
  ui.settingsTab = tabId;
  ui.openCombo = null;
  renderSettingsModal();
}

function renderSettingsAppearanceTab() {
  const app = appState.appearance || {};
  const acrylicOn = app.acrylic_enabled !== false;
  const isDark = appState.theme === 'dark';
  const tintPct = Math.round(Number(isDark ? (app.acrylic_tint_opacity_dark ?? 0.70) : (app.acrylic_tint_opacity_light ?? 0.72)) * 100);
  const bloomPct = Math.round(Number(app.bloom_opacity ?? 1.0) * 100);
  const curAccent = appState.accent_color || 'blue';

  return {
    bodyHtml: `
      <div class="settings-group">
        <div class="settings-row">
          <span class="settings-row-title">外观模式</span>
          <div class="theme-seg">
            <button type="button" class="theme-seg-btn ${!isDark ? 'is-active' : ''}" onclick="setThemeMode('light', event)">
              ${ICONS.sun}<span>浅色</span>
            </button>
            <button type="button" class="theme-seg-btn ${isDark ? 'is-active' : ''}" onclick="setThemeMode('dark', event)">
              ${ICONS.moon}<span>深色</span>
            </button>
          </div>
        </div>
        <div class="settings-row">
          <span class="settings-row-title">主题色</span>
          <div class="accent-picker">
            ${ACCENTS.map(a => {
              const sw = isDark ? a.dark : a.light;
              const checkColor = isDark ? '#000' : '#fff';
              const active = curAccent === a.id;
              return `
                <button type="button" class="accent-swatch-btn ${active ? 'is-selected' : ''}" onclick="selectAccentColor('${a.id}')">
                  <span class="accent-chip" style="background:${sw};color:${checkColor};">${active ? ICONS.check : ''}</span>
                  <span>${esc(a.name)}</span>
                </button>
              `;
            }).join('')}
          </div>
        </div>
        <div class="settings-row">
          <span class="settings-row-title">亚克力材质</span>
          <button type="button" role="switch" aria-label="亚克力材质" aria-checked="${acrylicOn}"
                  class="w-toggle" onclick="toggleAcrylicEnabled()"></button>
        </div>
        <div class="settings-row ${acrylicOn ? '' : 'is-disabled'}">
          <span class="settings-row-title">亚克力浓度（${isDark ? '深色' : '浅色'}）</span>
          <div class="slider-ctrl">
            <input type="range" class="w-slider" min="20" max="96" value="${tintPct}"
                   ${acrylicOn ? '' : 'disabled'}
                   oninput="onAcrylicTintInput(this.value)"
                   onchange="commitAcrylicTint(this.value)" />
            <span id="tint-val-label" class="slider-val">${tintPct}%</span>
          </div>
        </div>
        <div class="settings-row">
          <span class="settings-row-title">背景光晕强度</span>
          <div class="slider-ctrl">
            <input type="range" class="w-slider" min="0" max="100" value="${bloomPct}"
                   oninput="onBloomInput(this.value)"
                   onchange="commitBloomOpacity(this.value)" />
            <span id="bloom-val-label" class="slider-val">${bloomPct}%</span>
          </div>
        </div>
      </div>
    `,
    footerHtml: `<button type="button" class="w-btn-subtle" onclick="resetAppearanceDefaults()">恢复默认</button>`
  };
}

function renderSettingsGeneralTab() {
  const win = appState.window || { close_action: 'ask', tray_notifications: true };
  return {
    bodyHtml: `
      <div class="settings-group">
        <div class="settings-row">
          <span class="settings-row-title">关闭窗口时</span>
          ${fluentCloseActionComboHtml()}
        </div>
        <div class="settings-row">
          <span class="settings-row-title">后台气泡提醒</span>
          <button type="button" role="switch" aria-label="后台气泡提醒" aria-checked="${Boolean(win.tray_notifications)}"
                  class="w-toggle" onclick="toggleTrayNotifications()"></button>
        </div>
      </div>
    `,
    footerHtml: ''
  };
}

function renderSettingsTokensTab() {
  const tokens = appState.tokens || [];
  const engine = (appState.options && appState.options.engine) || 'PP-StructureV3';
  const tokenRowsHtml = tokens.length === 0
    ? `<div class="token-row"><div class="token-row-info"><div class="token-row-head" style="color:var(--w-text-secondary);">尚未添加 API Key</div></div></div>`
    : tokens.map((t, idx) => {
        let pill = `<span class="status-pill w-pill-wait">可用</span>`;
        if (t.status === 'active') pill = `<span class="status-pill w-pill-ok">使用中</span>`;
        else if (t.status === 'ready') pill = `<span class="status-pill w-pill-ok">可用</span>`;
        else if (t.status === 'cooldown') pill = `<span class="status-pill w-pill-warn">冷却 ${t.cooldown_remaining_sec || 60}s</span>`;
        else if (t.status === 'exhausted') pill = `<span class="status-pill w-pill-warn">今日已尽</span>`;
        else if (t.status === 'invalid') pill = `<span class="status-pill w-pill-err">无效</span>`;
        const isTesting = ui.testingTokenId === t.id;
        return `
          <div class="token-row">
            <div class="token-row-info">
              <div class="token-row-head">
                <span>Key #${t.index}</span>
                ${pill}
                <span class="w-tag">今日 ${Number(t.today_pages || 0)} 页</span>
              </div>
              <div class="token-masked">${esc(t.masked)}</div>
              ${t.last_error ? `<div class="token-err">${esc(t.last_error)}</div>` : ''}
            </div>
            <div class="token-row-actions">
              <button type="button" onclick="testSingleToken('${t.id}')" class="w-btn-std btn-sm" ${isTesting || ui.testingAll ? 'disabled' : ''}>
                ${isTesting ? '测试中' : '测试'}
              </button>
              ${t.status === 'exhausted' || t.status === 'invalid' || t.status === 'cooldown' ? `
                <button type="button" onclick="resetToken('${t.id}')" class="w-btn-std btn-sm">重置</button>
              ` : ''}
              ${idx > 0 ? `<button type="button" onclick="moveToken('${t.id}','up')" class="w-btn-subtle icon-only-sm" title="上移">${ICONS.arrowUp}</button>` : ''}
              ${idx < tokens.length - 1 ? `<button type="button" onclick="moveToken('${t.id}','down')" class="w-btn-subtle icon-only-sm" title="下移">${ICONS.arrowDown}</button>` : ''}
              <button type="button" onclick="deleteToken('${t.id}')" class="w-btn-subtle icon-only-sm" title="删除">${ICONS.trash}</button>
            </div>
          </div>
        `;
      }).join('');

  return {
    bodyHtml: `
      <div class="api-status-strip">
        <span class="section-meta">当前引擎</span>
        <span class="w-tag w-tag-accent">${esc(engine)}</span>
        <span class="w-tag">00:00 重置</span>
        ${helpTipHtml(OPTION_TIPS.api_rule, true)}
      </div>
      <div id="token-dialog-list" class="token-list">${tokenRowsHtml}</div>
      <div>
        <label for="token-bulk-input" class="field-label">新增 API Key</label>
        <div class="w-textbox-wrap textarea-wrap">
          <textarea id="token-bulk-input" rows="2" placeholder="粘贴 API Key，每行一个" class="w-textbox mono-textarea" oninput="ui.tokenDraft = this.value">${esc(ui.tokenDraft)}</textarea>
        </div>
      </div>
    `,
    footerHtml: `
      <button type="button" id="btn-test-all-tokens" onclick="testAllTokens()" class="w-btn-std" ${ui.testingAll || tokens.length === 0 ? 'disabled' : ''}>
        ${ui.testingAll ? '正在测试...' : '测试全部'}
      </button>
      <div class="dialog-footer-actions">
        <button type="button" id="btn-save-tokens" onclick="saveBulkTokens()" class="w-btn-accent min-w-96">添加并保存</button>
      </div>
    `
  };
}

function renderSettingsCacheTab() {
  const ci = appState.cache_info || {};
  const totalBytes = Number(ci.total_bytes || 0);
  const isEmpty = totalBytes === 0 && Number(ci.book_dirs || 0) === 0 && Number(ci.file_count || 0) === 0;
  const clearDisabled = appState.queue_running || isEmpty;
  return {
    bodyHtml: `
      <div class="cache-panel-card">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
          <span style="font-size:13px;font-weight:600;">OCR 缓存</span>
          <span class="w-tag">${isEmpty ? '当前为空' : `当前占用 ${fmtBytes(totalBytes)}`}</span>
        </div>
        <div class="cache-path-text">${esc(ci.cache_dir || '')}</div>
        <div class="cache-btn-row">
          <button type="button" onclick="openClearCacheDialog()" class="w-btn-std btn-sm" ${clearDisabled ? 'disabled' : ''}>
            ${ICONS.trash}<span>清空缓存</span>
          </button>
          <button type="button" onclick="openChangeCacheDirDialog()" class="w-btn-std btn-sm" ${appState.queue_running ? 'disabled' : ''}>
            ${ICONS.folderEdit}<span>修改目录</span>
          </button>
          <button type="button" onclick="openCacheDir()" class="w-btn-std btn-sm">
            ${ICONS.folderOpen}<span>打开目录</span>
          </button>
        </div>
      </div>
    `,
    footerHtml: ''
  };
}

function renderSettingsAboutTab() {
  const upd = appState.update_info || {};
  const repoUrl = appState.github_url || upd.repo_url || 'https://github.com/OMICRON1156/unSCAN';
  const releaseUrl = upd.release_url || `${repoUrl}/releases`;
  const statusText = ui.checkingUpdates ? '正在检查更新...' : (upd.status_text || `当前版本 ${appState.version || 'v0.2.0'}`);

  return {
    bodyHtml: `
      <div class="about-hero">
        <div class="about-brand">
          <img src="/app-icon.png?v=8" alt="" class="about-icon" />
          <div class="about-name">unSCAN</div>
        </div>
        <button type="button" class="w-btn-std btn-sm" onclick="openExternalUrl('${esc(repoUrl)}')">
          <span>GitHub 仓库</span>${ICONS.external}
        </button>
      </div>
      <div class="settings-group">
        <div class="settings-row">
          <span class="settings-row-title">${esc(statusText)}</span>
          <div style="display:flex;align-items:center;gap:8px;">
            ${upd.has_update ? `
              <button type="button" class="w-btn-accent btn-sm" onclick="openExternalUrl('${esc(releaseUrl)}')">
                <span>前往下载</span>${ICONS.external}
              </button>
            ` : ''}
            <button type="button" class="w-btn-std btn-sm" ${ui.checkingUpdates ? 'disabled' : ''} onclick="checkUpdatesNow()">
              ${ui.checkingUpdates ? '检查中...' : '检查更新'}
            </button>
          </div>
        </div>
        <div class="settings-row">
          <span class="settings-row-title">启动时自动检查更新</span>
          <button type="button" role="switch" aria-label="启动时自动检查更新"
                  aria-checked="${Boolean(appState.auto_check_updates)}"
                  class="w-toggle" onclick="toggleAutoCheckUpdates()"></button>
        </div>
      </div>
    `,
    footerHtml: ''
  };
}

function renderSettingsModal() {
  const tabsBar = document.getElementById('settings-tabs-bar');
  const body = document.getElementById('settings-panel-body');
  const footer = document.getElementById('settings-dialog-footer');
  if (!tabsBar || !body || !footer) return;

  const tabs = getSettingsTabs();
  if (!tabs.some(t => t.id === ui.settingsTab)) ui.settingsTab = tabs[0].id;

  tabsBar.innerHTML = tabs.map(tb => `
    <button type="button"
            role="tab"
            aria-selected="${ui.settingsTab === tb.id}"
            class="settings-tab ${ui.settingsTab === tb.id ? 'is-active' : ''}"
            onclick="switchSettingsTab('${tb.id}')">
      <span>${esc(tb.label)}</span>
      ${tb.dot ? `<span class="update-dot"></span>` : ''}
    </button>
  `).join('');

  const tabRenderers = {
    appearance: renderSettingsAppearanceTab,
    general: renderSettingsGeneralTab,
    tokens: renderSettingsTokensTab,
    cache: renderSettingsCacheTab,
    about: renderSettingsAboutTab
  };
  const { bodyHtml, footerHtml } = (tabRenderers[ui.settingsTab] || renderSettingsAppearanceTab)();
  body.innerHTML = bodyHtml;
  footer.innerHTML = footerHtml;
  footer.classList.toggle('hidden', !footerHtml);
}

/* ---------------- APPEARANCE, THEME, WINDOW & ABOUT ACTIONS ---------------- */

function syncThemeDomOnly(theme) {
  const mode = theme === 'dark' ? 'dark' : 'light';
  appState.theme = mode;
  applyAppearance();
  if (ui.settingsOpen) renderSettingsModal();
}

async function setThemeMode(targetTheme, evt) {
  const next = targetTheme === 'dark' ? 'dark' : 'light';
  const prev = appState.theme || 'light';
  if (next === prev || ui.themeSwitching) return;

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
    const x = evt && typeof evt.clientX === 'number' && evt.clientX > 0 ? Math.round(evt.clientX) : Math.round(window.innerWidth / 2);
    const y = evt && typeof evt.clientY === 'number' && evt.clientY > 0 ? Math.round(evt.clientY) : Math.round(window.innerHeight / 2);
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
      const timing = { duration: 340, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'forwards' };
      rootEl.animate(
        { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${endRadius}px at ${x}px ${y}px)`] },
        { ...timing, pseudoElement: '::view-transition-new(root)' }
      );
      rootEl.animate({ '--vt-r': ['0px', `${endRadius}px`] }, timing);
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

async function selectAccentColor(accentId) {
  appState.accent_color = accentId;
  applyAppearance();
  if (ui.settingsOpen) renderSettingsModal();
  try {
    const res = await api('/api/theme', 'POST', { accent_color: accentId });
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('更新主题色失败：' + e.message);
  }
}

async function toggleAcrylicEnabled() {
  const next = !(appState.appearance && appState.appearance.acrylic_enabled !== false);
  try {
    const res = await api('/api/appearance', 'POST', { acrylic_enabled: next });
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('更新亚克力设置失败：' + e.message);
  }
}

function onAcrylicTintInput(val) {
  const num = Number(val) / 100;
  if (!appState.appearance) appState.appearance = {};
  if (appState.theme === 'dark') appState.appearance.acrylic_tint_opacity_dark = num;
  else appState.appearance.acrylic_tint_opacity_light = num;
  const lbl = document.getElementById('tint-val-label');
  if (lbl) lbl.textContent = `${val}%`;
  applyAppearance();
}

async function commitAcrylicTint(val) {
  const num = Number(val) / 100;
  const patch = appState.theme === 'dark'
    ? { acrylic_tint_opacity_dark: num }
    : { acrylic_tint_opacity_light: num };
  try {
    const res = await api('/api/appearance', 'POST', patch);
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('保存亚克力浓度失败：' + e.message);
  }
}

function onBloomInput(val) {
  const num = Number(val) / 100;
  if (!appState.appearance) appState.appearance = {};
  appState.appearance.bloom_opacity = num;
  const lbl = document.getElementById('bloom-val-label');
  if (lbl) lbl.textContent = `${val}%`;
  applyAppearance();
}

async function commitBloomOpacity(val) {
  const num = Number(val) / 100;
  try {
    const res = await api('/api/appearance', 'POST', { bloom_opacity: num });
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('保存光晕强度失败：' + e.message);
  }
}

async function resetAppearanceDefaults() {
  try {
    const res = await api('/api/appearance', 'POST', { reset: true });
    if (res.snapshot) applySnapshot(res.snapshot);
    showToast('已恢复默认外观数值');
  } catch (e) {
    showToast('恢复默认失败：' + e.message);
  }
}

function toggleSettingsCombo(key) {
  ui.openCombo = ui.openCombo === key ? null : key;
  renderSettingsModal();
}

async function selectCloseAction(actionId) {
  ui.openCombo = null;
  try {
    const res = await api('/api/window/prefs', 'POST', { close_action: actionId });
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('保存关闭偏好失败：' + e.message);
  }
}

async function toggleTrayNotifications() {
  const cur = Boolean(appState.window && appState.window.tray_notifications);
  try {
    const res = await api('/api/window/prefs', 'POST', { tray_notifications: !cur });
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('保存通知设置失败：' + e.message);
  }
}

async function checkUpdatesNow() {
  ui.checkingUpdates = true;
  renderSettingsModal();
  try {
    const res = await api('/api/updates/check', 'POST');
    if (res.snapshot) applySnapshot(res.snapshot);
    const info = res.update_info || {};
    if (info.has_update) showToast(`发现新版本 ${info.latest_version}`);
    else if (info.ok) showToast(`当前已是最新版本`);
    else showToast(info.error || '检查更新失败');
  } catch (e) {
    showToast('检查更新失败：' + e.message);
  } finally {
    ui.checkingUpdates = false;
    if (ui.settingsOpen) renderSettingsModal();
  }
}

async function toggleAutoCheckUpdates() {
  const next = !Boolean(appState.auto_check_updates);
  try {
    const res = await api('/api/updates/prefs', 'POST', { auto_check_updates: next });
    if (res.snapshot) applySnapshot(res.snapshot);
  } catch (e) {
    showToast('保存更新设置失败：' + e.message);
  }
}

async function openExternalUrl(url) {
  try {
    await api('/api/open-external', 'POST', { url });
  } catch (e) {
    showToast('打开链接失败：' + e.message);
  }
}

/* ---------------- OPTIONS, QUEUE & TOKEN ACTIONS ---------------- */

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

async function restorePreviousSession(autoStart = false) {
  try {
    const res = await api('/api/session/restore', 'POST', { auto_start: Boolean(autoStart) });
    if (autoStart && res.started) {
      ui.setupExpanded = false;
      ui.openCombo = null;
    }
    applySnapshot(res.snapshot);
    if (autoStart) {
      showToast(res.started ? `已恢复 ${res.restored} 本未完成队列并开始处理` : (res.message || `已恢复 ${res.restored} 本未完成队列`));
    } else {
      showToast(`已恢复上次未完成的 ${res.restored} 本 PDF 到队列`);
    }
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

window.__openCloseChoiceDialog = function() {
  const chk = document.getElementById('chk-remember-close');
  if (chk) chk.checked = false;
  document.getElementById('close-choice-overlay').classList.remove('hidden');
};

function closeCloseChoiceDialog() {
  document.getElementById('close-choice-overlay').classList.add('hidden');
}

function submitCloseChoice(action) {
  const chk = document.getElementById('chk-remember-close');
  const remember = Boolean(chk && chk.checked);
  closeCloseChoiceDialog();
  const apiBridge = getNativeApi();
  if (apiBridge && apiBridge.choose_close_action) {
    apiBridge.choose_close_action(action, remember);
  } else if (action === 'exit') {
    shutdownService();
  }
}

window.__openExitConfirmDialog = function() {
  const running = (appState.tasks || []).find(t => t.status === 'running');
  const desc = document.getElementById('exit-confirm-desc');
  if (desc) {
    desc.textContent = running
      ? `正在识别「${running.display_name}」，直接退出会中断当前分包，已完成进度已自动保存。`
      : '直接退出将中断当前分包，已完成的分包进度已自动保存。';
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
    navigator.clipboard.writeText(text).then(() => showToast('已复制全部运行日志'));
  } else {
    showToast('请手动在日志框内选中复制');
  }
}

async function saveBulkTokens() {
  const ta = document.getElementById('token-bulk-input');
  const raw = (ta ? ta.value : ui.tokenDraft || '').trim();
  if (!raw) {
    showToast('请先粘贴 API Key');
    return;
  }
  try {
    const res = await api('/api/tokens/add', 'POST', { raw_text: raw });
    ui.tokenDraft = '';
    if (ta) ta.value = '';
    applySnapshot(res.snapshot);
    showToast(res.added > 0 ? `已保存 ${res.added} 个新 API Key` : '未检测到新的不重复 API Key');
  } catch (e) {
    showToast('保存 API Key 失败：' + e.message);
  }
}

async function testSingleToken(id) {
  ui.testingTokenId = id;
  if (ui.settingsOpen) renderSettingsModal();
  try {
    const res = await api(`/api/tokens/${id}/test`, 'POST');
    applySnapshot(res.snapshot);
    showToast(res.message || (res.ok ? '连接正常' : '测试未通过'));
  } catch (e) {
    showToast('测试失败：' + e.message);
  } finally {
    ui.testingTokenId = null;
    if (ui.settingsOpen) renderSettingsModal();
  }
}

async function testAllTokens() {
  ui.testingAll = true;
  if (ui.settingsOpen) renderSettingsModal();
  try {
    const res = await api('/api/tokens/test-all', 'POST');
    applySnapshot(res.snapshot);
    showToast(`全部测试完成：${res.ok_count} / ${res.total} 个鉴权正常`);
  } catch (e) {
    showToast('测试失败：' + e.message);
  } finally {
    ui.testingAll = false;
    if (ui.settingsOpen) renderSettingsModal();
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
    showToast('已重置该 API Key 状态为可用');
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
  if (pathEl) pathEl.textContent = ci.cache_dir ? `当前目录：${ci.cache_dir}` : '';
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
    if (picked.cancelled || !picked.path) return;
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
  const descEl = document.getElementById('cache-clear-desc');
  const metaEl = document.getElementById('cache-clear-size-meta');
  if (descEl) descEl.textContent = `将删除未完工分包缓存（${sizeText}），不影响已生成的成果与配置。`;
  if (metaEl) metaEl.textContent = `预计释放 ${sizeText}`;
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

/* ---------------- WINDOWS 11 FLUENT CHROME & OVERLAY SCROLLBAR ---------------- */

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
    let pendingDrag = false, startX = 0, startY = 0;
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
        if (apiBridge && apiBridge.start_drag) apiBridge.start_drag();
      }
    });
    window.addEventListener('mouseup', () => { pendingDrag = false; });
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

  document.querySelectorAll('.resize-edge').forEach((el) => {
    el.addEventListener('mousedown', (e) => {
      if (e.button !== 0) return;
      e.preventDefault();
      const edge = el.getAttribute('data-edge');
      const apiBridge = getNativeApi();
      if (edge && apiBridge && apiBridge.start_resize) apiBridge.start_resize(edge);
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
  thumb.style.height = `${thumbH}px`;
  thumb.style.transform = `translateY(${Math.round(ratio * maxThumbTop)}px)`;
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
    overlaySbFadeTimer = setTimeout(() => track.classList.remove('is-scrolling'), 900);
  }, { passive: true });

  window.addEventListener('resize', () => requestAnimationFrame(updateOverlayScrollbar));
  if (typeof ResizeObserver !== 'undefined' && root) {
    const ro = new ResizeObserver(() => requestAnimationFrame(updateOverlayScrollbar));
    ro.observe(root);
    ro.observe(viewport);
  }

  let dragging = false, dragStartY = 0, dragStartScrollTop = 0;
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
    viewport.scrollTop = dragStartScrollTop + ((e.clientY - dragStartY) / maxThumbTop) * maxScroll;
  });
  window.addEventListener('mouseup', () => {
    if (!dragging) return;
    dragging = false;
    track.classList.remove('is-dragging');
  });
  track.addEventListener('mousedown', (e) => {
    if (e.target === thumb || e.button !== 0) return;
    const rect = track.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (e.clientY - rect.top) / Math.max(1, rect.height)));
    viewport.scrollTo({ top: ratio * (viewport.scrollHeight - viewport.clientHeight), behavior: 'smooth' });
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
        if (msg.theme !== appState.theme) syncThemeDomOnly(msg.theme);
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

  bindDialogClose('btn-close-settings-x', null, closeSettingsDialog);

  bindDialogClose('btn-close-picker-x', 'btn-picker-cancel', closePickerDialog);
  document.getElementById('btn-picker-confirm').onclick = confirmPickerDialog;
  document.getElementById('btn-picker-toggle-expand').onclick = pickerToggleExpandAll;
  document.getElementById('btn-picker-all').onclick = pickerSelectAll;
  document.getElementById('btn-picker-invert').onclick = pickerInvertSelection;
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

  bindDialogClose('btn-close-choice-x', 'btn-close-choice-cancel', closeCloseChoiceDialog);
  document.getElementById('btn-close-choice-exit').onclick = () => submitCloseChoice('exit');
  document.getElementById('btn-close-choice-tray').onclick = () => submitCloseChoice('tray');

  bindDialogClose('btn-close-exit-x', 'btn-cancel-exit-app', closeExitConfirmDialog);
  document.getElementById('btn-confirm-exit-app').onclick = confirmExitApp;

  setInterval(updateRunningTaskTimers, 1000);
  setInterval(() => {
    if (appState.tokens_exhausted_alert) renderMain();
  }, 60000);

  document.addEventListener('dragleave', (e) => {
    if (e.relatedTarget === null) window.__setDropActive(false);
  });
  window.addEventListener('blur', () => window.__setDropActive(false));
  document.addEventListener('mousemove', () => {
    if (ui.dropActive) window.__setDropActive(false);
  });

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
      showToast('请点击「添加 PDF / 添加文件夹」或从桌面版直接拖放文件');
    }
  });

  document.addEventListener('click', () => {
    if (ui.openCombo) {
      ui.openCombo = null;
      renderMain();
      if (ui.settingsOpen) renderSettingsModal();
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (ui.openCombo) {
        ui.openCombo = null;
        renderMain();
        if (ui.settingsOpen) renderSettingsModal();
        return;
      }
      closeExitConfirmDialog();
      closeCloseChoiceDialog();
      closeClearQueueDialog();
      closeChangeCacheDirDialog();
      closeClearCacheDialog();
      closePickerDialog();
      closeSettingsDialog();
    }
  });

  try {
    const snap = await api('/api/state');
    document.documentElement.classList.add('is-theme-switching');
    applySnapshot(snap);
    requestAnimationFrame(() => document.documentElement.classList.remove('is-theme-switching'));
  } catch (e) {
    showToast('连接本机服务失败：' + e.message);
  }
  connectSSE();
});
