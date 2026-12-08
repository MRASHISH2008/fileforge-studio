const ICONS = {
  layers: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
  scissors: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><line x1="20" y1="4" x2="8.12" y2="15.88"/><line x1="14.47" y1="14.48" x2="20" y2="20"/><line x1="8.12" y1="8.12" x2="12" y2="12"/></svg>',
  trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>',
  rotate: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-3-6.7"/><polyline points="21 3 21 9 15 9"/></svg>',
  minimize: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
  maximize: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
  image: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>',
  "file-plus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/></svg>',
  stamp: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 20h14"/><path d="M7 16h10l-1-4H8l-1 4z"/><path d="M12 12V7a2 2 0 1 0-4 0"/></svg>',
  hash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="9" x2="20" y2="9"/><line x1="4" y1="15" x2="20" y2="15"/><line x1="10" y1="3" x2="8" y2="21"/><line x1="16" y1="3" x2="14" y2="21"/></svg>',
  lock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
  unlock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 9.9-1"/></svg>',
  "file-text": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
  "file-edit": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>',
  sparkles: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m12 3-1.9 5.8L4.3 10.7l5.8 1.9L12 18.4l1.9-5.8 5.8-1.9-5.8-1.9Z"/></svg>',
  refresh: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>',
  crop: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6.13 1 6 16a2 2 0 0 0 2 2h15"/><path d="M1 6.13 16 6a2 2 0 0 1 2 2v15"/></svg>',
  shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
  table: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>',
  database: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/></svg>',
  "align-left": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="17" y1="10" x2="3" y2="10"/><line x1="21" y1="6" x2="3" y2="6"/><line x1="21" y1="14" x2="3" y2="14"/><line x1="17" y1="18" x2="3" y2="18"/></svg>',
  archive: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="21 8 21 21 3 21 3 8"/><rect x="1" y="3" width="22" height="5"/><line x1="10" y1="12" x2="14" y2="12"/></svg>',
  qr: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><path d="M14 14h3v3h-3z"/><path d="M18 18h3v3h-3z"/><path d="M14 20h2"/></svg>',
  wrench: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>',
  "eye-off": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><line x1="1" y1="1" x2="23" y2="23"/></svg>',
  "git-compare": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><path d="M11 18H8a2 2 0 0 1-2-2V9"/></svg>',
  sliders: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>',
  camera: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>',
  code: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>',
  presentation: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h20"/><path d="M21 3v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V3"/><path d="m7 21 5-5 5 5"/></svg>',
};

const state = {
  tools: [],
  categories: [],
  activeCategory: "All",
  searchQuery: "",
  activeTool: null,
  files: [],
  lastBlobUrl: null,
  lastBlob: null,
  lastFilename: null,
};

const els = {
  themeToggle: document.getElementById("theme-toggle"),
  catalogView: document.getElementById("catalog-view"),
  workspaceView: document.getElementById("workspace-view"),
  categoryTabs: document.getElementById("category-tabs"),
  toolsGrid: document.getElementById("tools-grid"),
  emptySearch: document.getElementById("empty-search"),
  toolSearch: document.getElementById("tool-search"),
  brandHome: document.getElementById("brand-home"),
  backToCatalog: document.getElementById("back-to-catalog"),
  workspaceTitleBlock: document.getElementById("workspace-title-block"),
  dropzone: document.getElementById("dropzone"),
  dropzoneHeading: document.getElementById("dropzone-heading"),
  dropzoneSub: document.getElementById("dropzone-sub"),
  dropzoneAccept: document.getElementById("dropzone-accept"),
  fileInput: document.getElementById("file-input"),
  fileQueueCard: document.getElementById("file-queue-card"),
  fileCount: document.getElementById("file-count"),
  fileList: document.getElementById("file-list"),
  clearFiles: document.getElementById("clear-files"),
  noUploadBanner: document.getElementById("no-upload-banner"),
  optionsForm: document.getElementById("options-form"),
  errorBox: document.getElementById("error-box"),
  runBtn: document.getElementById("run-btn"),
  runBtnLabel: document.getElementById("run-btn-label"),
  resultCard: document.getElementById("result-card"),
  resultFilename: document.getElementById("result-filename"),
  resultStats: document.getElementById("result-stats"),
  resultPreview: document.getElementById("result-preview"),
  resultDownload: document.getElementById("result-download"),
  footerCount: document.getElementById("footer-count"),
};

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes < 0) return "";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function getIcon(name) {
  return ICONS[name] || ICONS.layers;
}

async function init() {
  const res = await fetch("/api/tools");
  const data = await res.json();
  state.tools = data.tools || [];
  state.categories = ["All", ...(data.categories || [])];
  els.footerCount.textContent = `${state.tools.length} tools loaded`;
  renderCategoryTabs();
  renderCatalog();
}

function renderCategoryTabs() {
  els.categoryTabs.innerHTML = "";
  for (const cat of state.categories) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `tab-btn${state.activeCategory === cat ? " active" : ""}`;
    btn.textContent = cat;
    btn.addEventListener("click", () => {
      state.activeCategory = cat;
      if (!els.workspaceView.classList.contains("hidden")) {
        showCatalog();
      }
      renderCategoryTabs();
      renderCatalog();
    });
    els.categoryTabs.appendChild(btn);
  }
}

function renderCatalog() {
  const q = state.searchQuery.trim().toLowerCase();
  const filtered = state.tools.filter((tool) => {
    const catMatch = state.activeCategory === "All" || tool.category === state.activeCategory;
    if (!catMatch) return false;
    if (!q) return true;
    return (
      tool.name.toLowerCase().includes(q) ||
      tool.description.toLowerCase().includes(q) ||
      tool.category.toLowerCase().includes(q) ||
      tool.id.toLowerCase().includes(q)
    );
  });

  els.toolsGrid.innerHTML = "";
  els.emptySearch.classList.toggle("hidden", filtered.length > 0);

  for (const tool of filtered) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "tool-card";
    card.innerHTML = `
      <div class="tool-card-top">
        <span class="tool-icon" style="background:${tool.accent}">${getIcon(tool.icon)}</span>
        <span class="tool-cat">${tool.category}</span>
      </div>
      <h3>${tool.name}</h3>
      <p>${tool.description}</p>
    `;
    card.addEventListener("click", () => openTool(tool));
    els.toolsGrid.appendChild(card);
  }
}

function showCatalog() {
  state.activeTool = null;
  els.workspaceView.classList.add("hidden");
  els.catalogView.classList.remove("hidden");
}

function openTool(tool) {
  state.activeTool = tool;
  state.files = [];
  clearResult();
  hideError();

  els.catalogView.classList.add("hidden");
  els.workspaceView.classList.remove("hidden");

  els.workspaceTitleBlock.innerHTML = `
    <span class="tool-icon" style="background:${tool.accent}">${getIcon(tool.icon)}</span>
    <div>
      <h2>${tool.name}</h2>
      <p>${tool.description}</p>
    </div>
  `;

  const acceptsFiles = tool.max_files !== 0;
  els.dropzone.classList.toggle("hidden", !acceptsFiles);
  els.noUploadBanner.classList.toggle("hidden", acceptsFiles);

  if (acceptsFiles) {
    els.fileInput.value = "";
    els.fileInput.accept = tool.accept === "*" ? "" : tool.accept;
    els.fileInput.multiple = tool.max_files > 1;
    els.dropzoneHeading.textContent =
      tool.max_files === 1 ? "Drop 1 file here" : `Drop up to ${tool.max_files} files here`;
    els.dropzoneSub.textContent =
      tool.min_files === 0
        ? "Optional: upload a file or use the text box on the right"
        : "or click to browse from your computer";
    els.dropzoneAccept.textContent =
      tool.accept === "*" ? "Accepts: Any file" : `Accepts: ${tool.accept}`;
  }

  els.runBtnLabel.textContent = `Run ${tool.name}`;
  renderFileList();
  renderOptionsForm(tool);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function renderOptionsForm(tool) {
  els.optionsForm.innerHTML = "";
  if (!tool.options || tool.options.length === 0) {
    els.optionsForm.innerHTML =
      '<p class="no-options-note">No extra settings needed. Upload your file(s) and click Run.</p>';
    return;
  }

  for (const opt of tool.options) {
    const wrap = document.createElement("div");
    wrap.className = "field";

    const label = document.createElement("label");
    const inputId = `opt-${opt.name}`;
    label.setAttribute("for", inputId);
    label.textContent = opt.label;
    wrap.appendChild(label);

    let control;
    if (opt.type === "select") {
      control = document.createElement("select");
      for (const ch of opt.choices || []) {
        const optionEl = document.createElement("option");
        optionEl.value = ch.value;
        optionEl.textContent = ch.label;
        if (String(opt.default) === String(ch.value)) {
          optionEl.selected = true;
        }
        control.appendChild(optionEl);
      }
    } else if (opt.type === "textarea") {
      control = document.createElement("textarea");
      control.value = opt.default ?? "";
      if (opt.placeholder) control.placeholder = opt.placeholder;
    } else {
      control = document.createElement("input");
      control.type = opt.type || "text";
      control.value = opt.default ?? "";
      if (opt.placeholder) control.placeholder = opt.placeholder;
      if (opt.min !== undefined) control.min = opt.min;
      if (opt.max !== undefined) control.max = opt.max;
      if (opt.step !== undefined) control.step = opt.step;
    }

    control.id = inputId;
    control.name = opt.name;
    wrap.appendChild(control);
    els.optionsForm.appendChild(wrap);
  }
}

function addFiles(fileList) {
  if (!state.activeTool) return;
  const incoming = Array.from(fileList || []);
  if (!incoming.length) return;

  if (state.activeTool.max_files === 1) {
    state.files = [incoming[0]];
  } else {
    const merged = [...state.files, ...incoming];
    state.files = merged.slice(0, state.activeTool.max_files);
  }
  hideError();
  renderFileList();
}

function renderFileList() {
  const count = state.files.length;
  els.fileCount.textContent = String(count);
  els.fileQueueCard.classList.toggle("hidden", count === 0);
  els.fileList.innerHTML = "";

  state.files.forEach((file, idx) => {
    const li = document.createElement("li");
    li.className = "file-item";

    const meta = document.createElement("div");
    meta.className = "file-meta";
    meta.innerHTML = `
      <span class="file-name">${escapeHtml(file.name)}</span>
      <span class="file-size">${formatBytes(file.size)}</span>
    `;

    const actions = document.createElement("div");
    actions.className = "file-actions";

    if (count > 1) {
      const upBtn = document.createElement("button");
      upBtn.type = "button";
      upBtn.className = "icon-btn";
      upBtn.title = "Move up";
      upBtn.textContent = "↑";
      upBtn.disabled = idx === 0;
      upBtn.addEventListener("click", () => {
        [state.files[idx - 1], state.files[idx]] = [state.files[idx], state.files[idx - 1]];
        renderFileList();
      });

      const downBtn = document.createElement("button");
      downBtn.type = "button";
      downBtn.className = "icon-btn";
      downBtn.title = "Move down";
      downBtn.textContent = "↓";
      downBtn.disabled = idx === count - 1;
      downBtn.addEventListener("click", () => {
        [state.files[idx + 1], state.files[idx]] = [state.files[idx], state.files[idx + 1]];
        renderFileList();
      });
      actions.append(upBtn, downBtn);
    }

    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.className = "icon-btn";
    delBtn.title = "Remove";
    delBtn.textContent = "✕";
    delBtn.addEventListener("click", () => {
      state.files.splice(idx, 1);
      renderFileList();
    });
    actions.appendChild(delBtn);

    li.append(meta, actions);
    els.fileList.appendChild(li);
  });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function showError(msg) {
  els.errorBox.textContent = msg;
  els.errorBox.classList.remove("hidden");
}

function hideError() {
  els.errorBox.textContent = "";
  els.errorBox.classList.add("hidden");
}

function clearResult() {
  if (state.lastBlobUrl) {
    URL.revokeObjectURL(state.lastBlobUrl);
    state.lastBlobUrl = null;
  }
  els.resultCard.classList.add("hidden");
  els.resultPreview.classList.add("hidden");
  els.resultPreview.innerHTML = "";
}

function collectOptions() {
  const opts = {};
  const fields = els.optionsForm.querySelectorAll("input, select, textarea");
  for (const el of fields) {
    opts[el.name] = el.value;
  }
  return opts;
}

function parseFilenameFromHeader(disposition) {
  if (!disposition) return "result";
  const utfMatch = disposition.match(/filename\*=UTF-8''([^;]+)/i);
  if (utfMatch) {
    try {
      return decodeURIComponent(utfMatch[1]);
    } catch (_) {}
  }
  const match = disposition.match(/filename="([^"]+)"/i);
  return match ? match[1] : "result";
}

async function runActiveTool() {
  const tool = state.activeTool;
  if (!tool) return;
  hideError();
  clearResult();

  if (state.files.length < tool.min_files) {
    showError(`Please upload at least ${tool.min_files} file(s) for ${tool.name}.`);
    return;
  }

  const formData = new FormData();
  for (const file of state.files) {
    formData.append("files", file, file.name);
  }
  formData.append("options", JSON.stringify(collectOptions()));

  els.runBtn.disabled = true;
  els.runBtnLabel.textContent = "Processing...";

  try {
    const res = await fetch(`/api/process/${tool.id}`, {
      method: "POST",
      body: formData,
    });
    if (!res.ok) {
      let detail = `Error (${res.status})`;
      try {
        const err = await res.json();
        if (err.detail) detail = err.detail;
      } catch (_) {}
      throw new Error(detail);
    }

    const blob = await res.blob();
    const filename = parseFilenameFromHeader(res.headers.get("Content-Disposition"));
    const detailsRaw = res.headers.get("X-FileForge-Details");
    let details = {};
    if (detailsRaw) {
      try {
        details = JSON.parse(detailsRaw);
      } catch (_) {}
    }

    const url = URL.createObjectURL(blob);
    state.lastBlobUrl = url;
    state.lastBlob = blob;
    state.lastFilename = filename;

    els.resultFilename.textContent = filename;
    els.resultDownload.href = url;
    els.resultDownload.download = filename;
    const isDesktopApp = Boolean(window.pywebview?.api?.save_file);
    els.resultDownload.textContent = isDesktopApp ? "Save File As..." : "Download Result";

    const pills = [`Size: ${formatBytes(blob.size)}`];
    for (const [k, v] of Object.entries(details)) {
      if (k === "input_bytes" || k === "output_bytes") continue;
      pills.push(`${k.replace(/_/g, " ")}: ${v}`);
    }
    els.resultStats.innerHTML = pills
      .map((p) => `<span class="stat-pill">${escapeHtml(p)}</span>`)
      .join("");

    if (blob.type.startsWith("image/")) {
      els.resultPreview.innerHTML = `<img src="${url}" alt="${escapeHtml(filename)}" />`;
      els.resultPreview.classList.remove("hidden");
    }

    els.resultCard.classList.remove("hidden");
    if (!isDesktopApp) {
      els.resultDownload.click();
    }
  } catch (err) {
    showError(err.message || "Something went wrong.");
  } finally {
    els.runBtn.disabled = false;
    els.runBtnLabel.textContent = `Run ${tool.name}`;
  }
}

// Event listeners
els.toolSearch.addEventListener("input", (e) => {
  state.searchQuery = e.target.value;
  if (!els.workspaceView.classList.contains("hidden")) {
    showCatalog();
  }
  renderCatalog();
});

els.brandHome.addEventListener("click", showCatalog);
els.backToCatalog.addEventListener("click", showCatalog);

els.dropzone.addEventListener("click", () => els.fileInput.click());
els.dropzone.addEventListener("keydown", (e) => {
  if (e.key === "Enter" || e.key === " ") {
    e.preventDefault();
    els.fileInput.click();
  }
});
els.fileInput.addEventListener("change", (e) => addFiles(e.target.files));

els.dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  els.dropzone.classList.add("dragover");
});
els.dropzone.addEventListener("dragleave", () => {
  els.dropzone.classList.remove("dragover");
});
els.dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  els.dropzone.classList.remove("dragover");
  addFiles(e.dataTransfer.files);
});

els.clearFiles.addEventListener("click", () => {
  state.files = [];
  renderFileList();
});

els.runBtn.addEventListener("click", runActiveTool);

els.resultDownload.addEventListener("click", async (e) => {
  if (!window.pywebview?.api?.save_file || !state.lastBlob) return;
  e.preventDefault();
  try {
    const b64 = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const res = String(reader.result || "");
        resolve(res.includes(",") ? res.split(",", 2)[1] : res);
      };
      reader.onerror = () => reject(new Error("Could not encode file."));
      reader.readAsDataURL(state.lastBlob);
    });
    const saved = await window.pywebview.api.save_file(state.lastFilename || "output", b64);
    if (saved?.saved && saved?.path) {
      const pill = document.createElement("span");
      pill.className = "stat-pill";
      pill.textContent = `Saved: ${saved.path}`;
      els.resultStats.appendChild(pill);
    }
  } catch (err) {
    showError(err?.message || "Could not save file.");
  }
});

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("ff_theme", theme);
  if (els.themeToggle) {
    els.themeToggle.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
  }
}

const isDesktopParam = new URLSearchParams(window.location.search).get("desktop") === "1";
const savedTheme = localStorage.getItem("ff_theme") || (isDesktopParam ? "dark" : "light");
applyTheme(savedTheme);
els.themeToggle?.addEventListener("click", () => {
  const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
  applyTheme(cur === "dark" ? "light" : "dark");
});

init();
