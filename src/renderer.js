// =========================================================
//  WSPR — Handwriting Task Studio Renderer (v3.0)
//  Scan Handwriting -> AI Mapping -> Storage -> PDF Render
// =========================================================

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

// =========================================================
// 1. DOM REFERENCES
// =========================================================
const statusText          = $('#status-text');
const chatPreviewText     = $('#chat-preview-text');

// Sidebar & AI Settings
const sidebarToggle       = $('#sidebar-toggle');
const aiProviderSelect    = $('#ai-provider');
const ollamaModelSelect   = $('#ollama-model');
const refreshOllamaBtn    = $('#refresh-ollama');
const useAiVisionCheckbox = $('#use-ai-vision');

// User API Key & Tutorial Controls
const apiKeySection         = $('#api-key-section');
const apiKeyLabel           = $('#api-key-label');
const apiKeyBadge           = $('#api-key-badge');
const aiApiKeyInput         = $('#ai-api-key');
const btnClearApiKey        = $('#btn-clear-api-key');
const btnToggleApiTutorial  = $('#btn-toggle-api-tutorial');
const apiTutorialChevron    = $('#api-tutorial-chevron');
const apiTutorialBox        = $('#api-tutorial-box');
const apiTutorialList       = $('#api-tutorial-list');
const apiTutorialTip        = $('#api-tutorial-tip');
const btnOpenKeyPortal      = $('#btn-open-key-portal');
const chatApiKeyBanner      = $('#chat-api-key-banner');
const btnFocusApiKeyChat    = $('#btn-focus-api-key-chat');
const osApiKeyBanner        = $('#os-api-key-banner');
const btnFocusApiKeyOs      = $('#btn-focus-api-key-os');

// Storage & Dataset Controls
const sidebarGlyphCount   = $('#sidebar-glyph-count');
const glyphBadge          = $('#glyph-badge');
const btnOpenGlyphManager = $('#btn-open-glyph-manager');
const btnManageGlyphsTop  = $('#btn-manage-glyphs-top');
const btnTopOpenGlyphs    = $('#btn-top-open-glyphs');
const btnDownloadTemplate = $('#btn-download-template');
const btnLoadSampleScan   = $('#btn-load-sample-scan');
const btnOpenStorageDir   = $('#btn-open-storage-dir');

// Workspace Tab Controls (Clean 2 Tabs)
const tabBtnEditor        = $('#tab-btn-editor');
const tabBtnAi            = $('#tab-btn-ai');
const tabEditor           = $('#tab-editor');
const tabAi               = $('#tab-ai');

// Unified Editor Mode & One-Sheet Slim Controls
const modeBtnNormal       = $('#mode-btn-normal');
const modeBtnOnesheet     = $('#mode-btn-onesheet');
const osQuickActions      = $('#os-quick-actions');
const osOptionsBar        = $('#os-options-bar');
const osColumns           = $('#os-columns');
const osDensityPreset     = $('#os-density-preset');
const osTemplateSelect    = $('#os-template-select');
const btnOpenOnesheetAi   = $('#btn-open-onesheet-ai');
const osCapacityPill      = $('#os-capacity-pill');
const btnGenerateHwLabel  = $('#btn-generate-hw-label');

// One-Sheet AI Modal Controls
const onesheetAiModal     = $('#onesheet-ai-modal');
const btnCloseOnesheetAi  = $('#btn-close-onesheet-ai');
const btnCancelOnesheetAi = $('#btn-cancel-onesheet-ai');
const btnSubmitOnesheetAi = $('#btn-submit-onesheet-ai');
const aiOsCourse          = $('#ai-os-course');
const aiOsTopics          = $('#ai-os-topics');
const aiOsNotes           = $('#ai-os-notes');
const aiOsDensity         = $('#ai-os-density');
const aiOsStatusBox       = $('#ai-os-status-box');
const aiOsStatusText      = $('#ai-os-status-text');

// Scan Upload Controls
const scanFileInput       = $('#scan-file-input');
const scanDropzone        = $('#scan-dropzone');
const scanCharOrder       = $('#scan-char-order');

// Paper & Ink Settings
const hwPaperType         = $('#hw-paper-type');
const hwInkColor          = $('#hw-ink-color');
const hwSizePreset        = $('#hw-size-preset');
const hwCustomSizeBox     = $('#hw-custom-size-box');
const hwFontSize          = $('#hw-font-size');
const hwFontSizeVal       = $('#hw-font-size-val');
const hwLineSpacing       = $('#hw-line-spacing');
const hwLineSpacingVal    = $('#hw-line-spacing-val');
const hwJitter            = $('#hw-jitter');
const hwJitterVal         = $('#hw-jitter-val');
const hwTypoMode          = $('#hw-typo-mode');

// Editor Controls
const hwHeaderName        = $('#hw-header-name');
const hwHeaderNpm         = $('#hw-header-npm');
const hwHeaderClass       = $('#hw-header-class');
const hwHeaderCourse      = $('#hw-header-course');
const hwTextInput         = $('#hw-text-input');
const btnClearEditor      = $('#btn-clear-editor');
const btnGenerateHw       = $('#btn-generate-hw');
const btnSavePdf          = $('#btn-save-pdf');

// Preview & Page Controls
const previewMetaBadge    = $('#preview-meta-badge');
const paperPreviewImg     = $('#paper-preview-img');
const paperCanvasHolder   = $('#paper-canvas-holder');
const paperEmptyState     = $('#paper-empty-state');
const btnPrevPage         = $('#btn-prev-page');
const btnNextPage         = $('#btn-next-page');
const pageIndicator       = $('#page-indicator');
const btnZoomOut          = $('#btn-zoom-out');
const btnZoomIn           = $('#btn-zoom-in');
const zoomLabel           = $('#zoom-label');
const btnOpenPdfExternal  = $('#btn-open-pdf-external');

// Modals
const glyphModal          = $('#glyph-modal');
const btnCloseGlyphModal  = $('#btn-close-glyph-modal');
const btnModalUploadScan  = $('#btn-modal-upload-scan');
const btnModalClearGlyphs = $('#btn-modal-clear-glyphs');
const btnModalSampleScan  = $('#btn-modal-sample-scan');
const btnModalTemplate    = $('#btn-modal-template');
const glyphGridContainer  = $('#glyph-grid-container');

const btnAbout            = $('#btn-about');
const btnAboutDetail      = $('#btn-about-detail');
const aboutModal          = $('#about-modal');
const btnCloseAbout       = $('#btn-close-about');

const confirmModal        = $('#confirm-modal');
const confirmModalTitle   = $('#confirm-modal-title');
const confirmModalMsg     = $('#confirm-modal-message');
const btnCloseConfirm     = $('#btn-close-confirm-modal');
const btnConfirmCancel    = $('#btn-confirm-cancel');
const btnConfirmOk        = $('#btn-confirm-ok');

// AI Task Assistant Chat
const mainChatMessages      = $('#chat-messages');
const mainChatInput         = $('#chat-input');
const mainBtnSend           = $('#btn-send');
const mainBtnClearChat      = $('#btn-clear-chat');
const mainBtnAttach         = $('#btn-attach');
const mainFileUpload        = $('#file-upload');
const mainFileIndicator     = $('#file-indicator');
const mainActiveFilename    = $('#active-filename');
const mainBtnRemoveFile     = $('#btn-remove-file');

// Photo / Image Question Attachments
const btnAttachImage        = $('#btn-attach-image');
const imageUpload           = $('#image-upload');
const chatImagePreviewBar   = $('#chat-image-preview-bar');
const chatPreviewThumbnail  = $('#chat-preview-thumbnail');
const btnRemoveChatImage    = $('#btn-remove-chat-image');

// Toast Container Setup
let toastContainer = $('#toast-container');
if (!toastContainer) {
  toastContainer = document.createElement('div');
  toastContainer.id = 'toast-container';
  document.body.appendChild(toastContainer);
}

// =========================================================
// 2. UTILITIES & TOASTS
// =========================================================
function setStatus(msg) {
  if (statusText) statusText.textContent = msg;
}

function updateChatPreview(msg) {
  if (chatPreviewText) chatPreviewText.textContent = msg;
}

function escapeHtml(text) {
  const d = document.createElement('div');
  d.textContent = text;
  return d.innerHTML;
}

function showToast(message, typeOrDuration = 3200, customDuration) {
  const isType = typeof typeOrDuration === 'string';
  const type = isType ? typeOrDuration : 'ok';
  const duration = isType
    ? (typeof customDuration === 'number' ? customDuration : (type === 'error' ? 4500 : 3500))
    : typeOrDuration;

  const palette = {
    ok:    { dot: '#34d399', border: 'rgba(255, 255, 255, 0.12)' },
    info:  { dot: '#a1a1aa', border: 'rgba(255, 255, 255, 0.14)' },
    warn:  { dot: '#fbbf24', border: 'rgba(251, 191, 36, 0.35)' },
    error: { dot: '#f87171', border: 'rgba(248, 113, 113, 0.4)' },
  };
  const { dot, border } = palette[type] || palette.ok;

  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.setAttribute('role', type === 'error' ? 'alert' : 'status');
  toast.style.cssText =
    `background: #18181b; border: 1px solid ${border}; padding: 7px 14px; border-radius: 6px; font-size: 11.5px; color: #f4f4f5; box-shadow: 0 8px 24px rgba(0,0,0,0.6); backdrop-filter: blur(8px); margin-bottom: 8px; transition: all 0.25s ease; display: inline-flex; align-items: center; gap: 8px; font-family: var(--font-sans); max-width: 480px;`;
  toast.innerHTML = `<span style="display:inline-block; flex-shrink:0; width:6px; height:6px; border-radius:50%; background:${dot};"></span> <span>${escapeHtml(message)}</span>`;

  toastContainer.style.cssText =
    'position: fixed; bottom: 38px; left: 50%; transform: translateX(-50%); z-index: 2000; display: flex; flex-direction: column; align-items: center; pointer-events: none;';
  toastContainer.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(6px)';
    setTimeout(() => toast.remove(), 250);
  }, duration);
}

let activeConfirmResolve = null;

function closeConfirmDialog(result) {
  if (!confirmModal) return;
  confirmModal.classList.remove('active');
  if (activeConfirmResolve) {
    const resolve = activeConfirmResolve;
    activeConfirmResolve = null;
    resolve(result);
  }
}

function showConfirmDialog({ title = 'Konfirmasi', message = '', confirmLabel = 'Lanjutkan', danger = false } = {}) {
  if (!confirmModal) return Promise.resolve(false);
  if (confirmModalTitle) confirmModalTitle.textContent = title;
  if (confirmModalMsg) confirmModalMsg.textContent = message;
  if (btnConfirmOk) {
    btnConfirmOk.textContent = confirmLabel;
    btnConfirmOk.className = danger ? 'btn-danger' : 'btn-primary btn-sm';
  }
  confirmModal.classList.add('active');
  setTimeout(() => {
    if (btnConfirmCancel) btnConfirmCancel.focus();
  }, 30);
  return new Promise((resolve) => {
    activeConfirmResolve = resolve;
  });
}

if (btnCloseConfirm) btnCloseConfirm.addEventListener('click', () => closeConfirmDialog(false));
if (btnConfirmCancel) btnConfirmCancel.addEventListener('click', () => closeConfirmDialog(false));
if (btnConfirmOk) btnConfirmOk.addEventListener('click', () => closeConfirmDialog(true));
if (confirmModal) {
  confirmModal.addEventListener('click', (e) => {
    if (e.target === confirmModal) closeConfirmDialog(false);
  });
}

if (window.api && window.api.onStatusUpdate) {
  window.api.onStatusUpdate((msg) => setStatus(msg));
}

// =========================================================
// 3. AI MODELS & PROVIDER SETTINGS
// =========================================================
const OPENROUTER_MODELS = [
  'nvidia/nemotron-3.5-super-vl:free',
  'cohere/north-mini-code:free',
  'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free',
  'openrouter/free',
];

const CLOUD_MODELS = [
  'kimi-k2.5:cloud',
  'glm-5:cloud',
  'gemma4:31b-cloud',
  'qwen3-coder:480b-cloud',
  'gemma:2b',
];

async function loadOllamaModels() {
  const result = await window.api.getOllamaModels();
  const localModels = result.success ? result.models : [];
  const allModels = [...localModels, ...CLOUD_MODELS];

  if (allModels.length > 0) {
    ollamaModelSelect.innerHTML = allModels
      .map((m) => `<option value="${m}">${m}</option>`)
      .join('');
    syncSettings();
  }
}

const API_KEY_STORAGE_KEYS = {
  openrouter: 'wspr_user_openrouter_key',
  groq: 'wspr_user_groq_key',
};

function getCurrentApiKey(provider = aiProviderSelect ? aiProviderSelect.value : 'openrouter') {
  const storageKey = API_KEY_STORAGE_KEYS[provider];
  if (!storageKey) return '';
  try {
    const saved = (localStorage.getItem(storageKey) || '').trim();
    if (saved) return saved;
  } catch (e) {
    console.warn('Gagal membaca API Key dari localStorage:', e);
  }
  if (aiApiKeyInput && aiProviderSelect && aiProviderSelect.value === provider) {
    return aiApiKeyInput.value.trim();
  }
  return '';
}

function saveApiKeyForProvider(provider, keyVal) {
  const storageKey = API_KEY_STORAGE_KEYS[provider];
  if (!storageKey) return;
  try {
    const clean = (keyVal || '').trim();
    if (clean) {
      localStorage.setItem(storageKey, clean);
    } else {
      localStorage.removeItem(storageKey);
    }
  } catch (e) {
    console.warn('Gagal menyimpan API Key ke localStorage:', e);
  }
}

function setTutorialExpanded(expanded) {
  if (!apiTutorialBox) return;
  apiTutorialBox.classList.toggle('collapsed', !expanded);
  if (apiTutorialChevron) {
    apiTutorialChevron.textContent = expanded ? '▾' : '▸';
  }
  if (btnToggleApiTutorial) {
    btnToggleApiTutorial.setAttribute('aria-expanded', expanded ? 'true' : 'false');
  }
}

function updateTutorialContent(provider) {
  if (provider === 'groq') {
    if (apiKeyLabel) apiKeyLabel.textContent = 'API Key Groq';
    if (aiApiKeyInput) aiApiKeyInput.placeholder = 'gsk_...';
    if (apiTutorialList) {
      apiTutorialList.innerHTML = `
        <li>Klik tombol <strong>Buka Groq Console</strong> di bawah (<code>console.groq.com/keys</code>).</li>
        <li><strong>Login / Daftar gratis</strong> menggunakan akun <strong>Google</strong> atau <strong>GitHub</strong>.</li>
        <li>Klik tombol <strong>"Create API Key"</strong> lalu isi nama bebas.</li>
        <li><strong>Salin (Copy)</strong> kode API Key yang diawali <code>gsk_...</code>.</li>
        <li><strong>Tempel (Paste / Ctrl+V)</strong> ke kolom <strong>API Key Groq</strong> di atas.</li>
      `;
    }
    if (apiTutorialTip) {
      apiTutorialTip.innerHTML = 'API Key Groq gratis digunakan dengan kuota harian pribadi Anda.';
    }
    if (btnOpenKeyPortal) {
      btnOpenKeyPortal.textContent = '↗ Buka console.groq.com/keys';
    }
  } else {
    if (apiKeyLabel) apiKeyLabel.textContent = 'API Key OpenRouter';
    if (aiApiKeyInput) aiApiKeyInput.placeholder = 'sk-or-v1-...';
    if (apiTutorialList) {
      apiTutorialList.innerHTML = `
        <li>Klik tombol <strong>Buka OpenRouter Keys</strong> di bawah (atau kunjungi <code>openrouter.ai/keys</code>).</li>
        <li><strong>Login / Daftar gratis</strong> menggunakan akun <strong>Google</strong> atau <strong>GitHub</strong>.</li>
        <li>Klik tombol <strong>"Create API Key"</strong>.</li>
        <li>Isi nama bebas (misal: <code>WSPR Tugas</code>), kosongkan <em>Credit Limit</em>, lalu klik <strong>Create</strong>.</li>
        <li><strong>Salin (Copy)</strong> kode API Key yang muncul (diawali <code>sk-or-v1-...</code>).</li>
        <li><strong>Tempel (Paste / Ctrl+V)</strong> ke kolom <strong>API Key OpenRouter</strong> di atas.</li>
      `;
    }
    if (apiTutorialTip) {
      apiTutorialTip.innerHTML = 'Pilih model berlabel <code>:free</code> agar 100% gratis tanpa perlu isi saldo.';
    }
    if (btnOpenKeyPortal) {
      btnOpenKeyPortal.textContent = '↗ Buka openrouter.ai/keys';
    }
  }
}

function syncApiKeyUI(autoManageTutorial = false, reloadInput = false) {
  const provider = aiProviderSelect ? aiProviderSelect.value : 'openrouter';
  const needsKey = provider === 'openrouter' || provider === 'groq';

  if (apiKeySection) {
    apiKeySection.style.display = needsKey ? 'flex' : 'none';
  }

  if (!needsKey) {
    if (chatApiKeyBanner) chatApiKeyBanner.style.display = 'none';
    if (osApiKeyBanner) osApiKeyBanner.style.display = 'none';
    return;
  }

  updateTutorialContent(provider);

  const key = getCurrentApiKey(provider);
  if (reloadInput && aiApiKeyInput) {
    aiApiKeyInput.value = key;
  }

  const hasKey = key.length > 0;
  if (apiKeyBadge) {
    apiKeyBadge.textContent = hasKey ? 'Tersimpan ✓' : 'Belum Diisi';
    apiKeyBadge.classList.toggle('ok', hasKey);
    apiKeyBadge.classList.toggle('missing', !hasKey);
  }
  if (btnClearApiKey) {
    btnClearApiKey.style.display = hasKey ? 'inline-flex' : 'none';
  }
  if (chatApiKeyBanner) {
    chatApiKeyBanner.style.display = hasKey ? 'none' : 'flex';
  }
  if (osApiKeyBanner) {
    osApiKeyBanner.style.display = hasKey ? 'none' : 'flex';
  }

  if (autoManageTutorial && hasKey) {
    setTutorialExpanded(false);
  }
}

function focusApiKeySetup(closeOnesheetModal = false) {
  if (closeOnesheetModal && onesheetAiModal) {
    onesheetAiModal.classList.remove('active');
  }
  const sidebarEl = $('#sidebar');
  if (sidebarEl) sidebarEl.classList.remove('collapsed');

  if (aiProviderSelect && aiProviderSelect.value === 'ollama') {
    aiProviderSelect.value = 'openrouter';
    updateModelOptions();
  }

  setTutorialExpanded(true);
  if (apiKeySection) {
    apiKeySection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  if (aiApiKeyInput) {
    setTimeout(() => {
      aiApiKeyInput.focus();
      aiApiKeyInput.select();
    }, 120);
  }
}

function updateModelOptions() {
  const provider = aiProviderSelect.value;
  if (provider === 'openrouter') {
    ollamaModelSelect.innerHTML = OPENROUTER_MODELS.map((m, idx) => {
      const selected = idx === 0 ? 'selected' : '';
      return `<option value="${m}" ${selected}>${m}</option>`;
    }).join('');
    syncSettings();
  } else if (provider === 'groq') {
    ollamaModelSelect.innerHTML = `
      <option value="llama-3.2-90b-vision-preview">Llama 3.2 90B</option>
      <option value="mixtral-8x7b-32768">Mixtral 8x7B</option>
      <option value="gemma2-9b-it">Gemma 2 9B</option>
    `;
    syncSettings();
  } else {
    loadOllamaModels();
  }
  syncApiKeyUI(true, true);
}

function syncSettings() {
  const provider = aiProviderSelect.value;
  const model = ollamaModelSelect.value;
  updateChatPreview(`Model: ${model} (${provider.toUpperCase()})`);
}

if (aiApiKeyInput) {
  aiApiKeyInput.addEventListener('input', () => {
    const provider = aiProviderSelect ? aiProviderSelect.value : 'openrouter';
    saveApiKeyForProvider(provider, aiApiKeyInput.value);
    syncApiKeyUI(false, false);
  });
  aiApiKeyInput.addEventListener('paste', () => {
    setTimeout(() => {
      const provider = aiProviderSelect ? aiProviderSelect.value : 'openrouter';
      saveApiKeyForProvider(provider, aiApiKeyInput.value);
      syncApiKeyUI(false, false);
      if (aiApiKeyInput.value.trim()) {
        showToast('API Key berhasil disimpan di perangkat Anda!');
      }
    }, 0);
  });
}

if (btnClearApiKey && aiApiKeyInput) {
  btnClearApiKey.addEventListener('click', () => {
    const provider = aiProviderSelect ? aiProviderSelect.value : 'openrouter';
    aiApiKeyInput.value = '';
    saveApiKeyForProvider(provider, '');
    syncApiKeyUI(true, false);
    showToast('API Key dihapus dari perangkat ini.');
  });
}

if (btnToggleApiTutorial && apiTutorialBox) {
  btnToggleApiTutorial.addEventListener('click', () => {
    const currentlyCollapsed = apiTutorialBox.classList.contains('collapsed');
    setTutorialExpanded(currentlyCollapsed);
  });
}

if (btnOpenKeyPortal) {
  btnOpenKeyPortal.addEventListener('click', () => {
    const provider = aiProviderSelect ? aiProviderSelect.value : 'openrouter';
    const url = provider === 'groq' ? 'https://console.groq.com/keys' : 'https://openrouter.ai/keys';
    if (window.api && window.api.openExternalUrl) {
      window.api.openExternalUrl(url);
    } else {
      window.open(url, '_blank');
    }
  });
}

if (btnFocusApiKeyChat) {
  btnFocusApiKeyChat.addEventListener('click', () => focusApiKeySetup(false));
}
if (btnFocusApiKeyOs) {
  btnFocusApiKeyOs.addEventListener('click', () => focusApiKeySetup(true));
}

aiProviderSelect.addEventListener('change', updateModelOptions);
ollamaModelSelect.addEventListener('change', syncSettings);
refreshOllamaBtn.addEventListener('click', updateModelOptions);
updateModelOptions();

// Sidebar & Modal toggles
sidebarToggle.addEventListener('click', () => {
  $('#sidebar').classList.toggle('collapsed');
});

btnAbout.addEventListener('click', () => aboutModal.classList.add('active'));
if (btnAboutDetail) btnAboutDetail.addEventListener('click', () => aboutModal.classList.add('active'));
btnCloseAbout.addEventListener('click', () => aboutModal.classList.remove('active'));
aboutModal.addEventListener('click', (e) => {
  if (e.target === aboutModal) aboutModal.classList.remove('active');
});

document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (confirmModal && confirmModal.classList.contains('active')) {
    closeConfirmDialog(false);
  } else if (onesheetAiModal && onesheetAiModal.classList.contains('active')) {
    onesheetAiModal.classList.remove('active');
  } else if (glyphModal && glyphModal.classList.contains('active')) {
    glyphModal.classList.remove('active');
  } else if (aboutModal && aboutModal.classList.contains('active')) {
    aboutModal.classList.remove('active');
  }
});

// =========================================================
// 4. STORAGE & GLYPH DATASET MANAGEMENT
// =========================================================
let storedGlyphsMap = {};

async function refreshGlyphStorage() {
  if (!window.api || !window.api.hwListGlyphs) return;
  const res = await window.api.hwListGlyphs();
  if (!res.success) return;

  storedGlyphsMap = res.glyphs || {};
  const count = res.totalChars || 0;

  if (sidebarGlyphCount) sidebarGlyphCount.textContent = `${count} Karakter`;
  if (glyphBadge) glyphBadge.innerHTML = `<span class="toolbar-badge-dot"></span> <span>${count} Karakter Tersimpan</span>`;

  renderGlyphGrid();
}

function renderGlyphGrid() {
  if (!glyphGridContainer) return;
  const chars = Object.keys(storedGlyphsMap).sort((a, b) => a.localeCompare(b));

  if (chars.length === 0) {
    glyphGridContainer.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 36px; color: var(--text-muted);">
        <p style="font-size: 14px; margin-bottom: 8px;">Belum ada huruf hasil scan di Storage.</p>
        <p style="font-size: 12px;">Klik <strong>"+ Upload Scan Baru"</strong> atau <strong>"Muat Contoh Scan"</strong> di sidebar untuk mengisi dataset huruf Anda.</p>
      </div>
    `;
    return;
  }

  const cardsHtml = [];
  for (const ch of chars) {
    const variants = storedGlyphsMap[ch] || [];
    for (const item of variants) {
      const fileUrl = `file:///${item.fullPath.replace(/\\/g, '/')}?t=${Date.now()}`;
      const displayChar = ch === ' ' ? 'Space' : ch;
      cardsHtml.push(`
        <div class="glyph-card" data-char="${escapeHtml(ch)}" data-file="${escapeHtml(item.file)}">
          <button class="glyph-del-btn" title="Hapus huruf ini" onclick="deleteGlyphItem('${escapeHtml(ch).replace(/'/g, "\\'")}', '${escapeHtml(item.file)}')">
            <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
          </button>
          <div class="glyph-thumb-box">
            <img src="${fileUrl}" alt="${escapeHtml(ch)}" />
          </div>
          <button type="button" class="glyph-char-badge" title="Klik untuk ganti label karakter" onclick="promptRemapGlyph('${escapeHtml(ch).replace(/'/g, "\\'")}', '${escapeHtml(item.file)}')">
            '${escapeHtml(displayChar)}'
          </button>
        </div>
      `);
    }
  }
  glyphGridContainer.innerHTML = cardsHtml.join('');
}

window.deleteGlyphItem = async (ch, file) => {
  const res = await window.api.hwDeleteGlyph({ char: ch, file });
  if (res.success) {
    showToast(`Karakter '${ch}' dihapus dari storage`);
    await refreshGlyphStorage();
  }
};

window.promptRemapGlyph = async (oldChar, file) => {
  const newChar = prompt(`Ubah pemetaan karakter '${oldChar}' menjadi huruf/angka/simbol apa? (1 karakter):`, oldChar);
  if (!newChar || newChar === oldChar) return;
  if (newChar.length !== 1) {
    showToast('Harap masukkan tepat 1 karakter (misal: a, B, 7, ?)', 'warn');
    return;
  }
  const res = await window.api.hwRemapGlyph({ oldChar, file, newChar });
  if (res.success) {
    showToast(`Karakter dipetakan ulang: '${oldChar}' → '${newChar}'`);
    await refreshGlyphStorage();
  } else {
    showToast(`Gagal mengubah karakter: ${res.error}`, 'error');
  }
};

function openGlyphModal() {
  refreshGlyphStorage();
  glyphModal.classList.add('active');
}

function switchWorkspaceTab(tabId) {
  const tabs = [
    { btn: tabBtnEditor, content: tabEditor, id: 'tab-editor' },
    { btn: tabBtnAi, content: tabAi, id: 'tab-ai' },
  ];
  tabs.forEach((t) => {
    if (t.btn) t.btn.classList.toggle('active', t.id === tabId);
    if (t.content) t.content.classList.toggle('active', t.id === tabId);
  });
}

if (tabBtnEditor) tabBtnEditor.addEventListener('click', () => switchWorkspaceTab('tab-editor'));
if (tabBtnAi) tabBtnAi.addEventListener('click', () => switchWorkspaceTab('tab-ai'));

if (btnOpenGlyphManager) btnOpenGlyphManager.addEventListener('click', openGlyphModal);
if (btnManageGlyphsTop) btnManageGlyphsTop.addEventListener('click', openGlyphModal);
if (btnTopOpenGlyphs) btnTopOpenGlyphs.addEventListener('click', openGlyphModal);
if (glyphBadge) glyphBadge.addEventListener('click', openGlyphModal);
if (btnCloseGlyphModal) btnCloseGlyphModal.addEventListener('click', () => glyphModal.classList.remove('active'));
if (glyphModal) {
  glyphModal.addEventListener('click', (e) => {
    if (e.target === glyphModal) glyphModal.classList.remove('active');
  });
}

if (btnModalSampleScan) {
  btnModalSampleScan.addEventListener('click', async () => {
    setStatus('Memuat contoh scan tulisan tangan (62 karakter)...');
    showToast('Memuat contoh scan huruf tulisan tangan...');
    const res = await window.api.hwSampleScan();
    if (res.success) {
      showToast(`Contoh scan berhasil! ${res.mappedCount} karakter tersimpan.`);
      await refreshGlyphStorage();
      await generateHandwritingPreview();
    } else {
      showToast(`Gagal memuat contoh scan: ${res.error}`, 'error');
    }
  });
}

if (btnModalTemplate) {
  btnModalTemplate.addEventListener('click', async () => {
    const res = await window.api.hwGenerateTemplate();
    if (res.success) {
      showToast(`Template scan disimpan ke ${res.path}`);
      window.api.hwOpenPath(res.path);
    }
  });
}

// Upload Scan Image Flow
async function handleScanFile(file) {
  if (!file) return;
  setStatus(`Memproses gambar scan ${file.name}…`);
  showToast(`Memproses & memetakan huruf dari ${file.name}...`);

  const reader = new FileReader();
  reader.onload = async (ev) => {
    const dataUrl = ev.target.result;
    const res = await window.api.hwUploadScan({
      dataUrl,
      fileName: file.name,
      charOrder: scanCharOrder ? scanCharOrder.value : '',
      useAi: useAiVisionCheckbox ? useAiVisionCheckbox.checked : true,
      apiKey: getCurrentApiKey('openrouter'),
    });

    if (res.success) {
      showToast(`Berhasil! ${res.mappedCount} huruf dipetakan ke Storage.`);
      await refreshGlyphStorage();
      await generateHandwritingPreview();
    } else if (!res.canceled) {
      showToast(`Gagal memproses scan: ${res.error}`, 'error');
    }
  };
  reader.readAsDataURL(file);
}

if (scanDropzone && scanFileInput) {
  scanDropzone.addEventListener('click', () => scanFileInput.click());
  scanFileInput.addEventListener('change', (e) => {
    if (e.target.files && e.target.files[0]) {
      handleScanFile(e.target.files[0]);
      scanFileInput.value = '';
    }
  });

  scanDropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
    scanDropzone.classList.add('dragover');
  });
  scanDropzone.addEventListener('dragleave', () => {
    scanDropzone.classList.remove('dragover');
  });
  scanDropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    scanDropzone.classList.remove('dragover');
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleScanFile(e.dataTransfer.files[0]);
    }
  });
}

if (btnModalUploadScan) {
  btnModalUploadScan.addEventListener('click', async () => {
    const res = await window.api.hwUploadScan({
      charOrder: scanCharOrder ? scanCharOrder.value : '',
      useAi: useAiVisionCheckbox ? useAiVisionCheckbox.checked : true,
      apiKey: getCurrentApiKey('openrouter'),
    });
    if (res.success) {
      showToast(`Berhasil memetakan ${res.mappedCount} karakter ke Storage!`);
      await refreshGlyphStorage();
      await generateHandwritingPreview();
    } else if (res.error) {
      showToast(`Error: ${res.error}`, 'error');
    }
  });
}

if (btnModalClearGlyphs) {
  btnModalClearGlyphs.addEventListener('click', async () => {
    const confirmed = await showConfirmDialog({
      title: 'Reset Storage Karakter',
      message: 'Hapus semua huruf hasil scan di Storage? Tindakan ini tidak dapat dibatalkan.',
      confirmLabel: 'Hapus Semua',
      danger: true,
    });
    if (!confirmed) return;
    await window.api.hwClearGlyphs();
    showToast('Storage karakter telah dikosongkan');
    await refreshGlyphStorage();
  });
}

if (btnLoadSampleScan) {
  btnLoadSampleScan.addEventListener('click', async () => {
    setStatus('Membuat & memetakan contoh scan tulisan tangan (a-z, A-Z, 0-9)…');
    const res = await window.api.hwSampleScan(true);
    if (res.success) {
      showToast(`Contoh scan (${res.mappedCount} karakter) berhasil dimuat ke Storage!`);
      await refreshGlyphStorage();
      await generateHandwritingPreview();
    } else {
      showToast(`Gagal memuat contoh scan: ${res.error}`, 'error');
    }
  });
}

if (btnDownloadTemplate) {
  btnDownloadTemplate.addEventListener('click', async () => {
    const res = await window.api.hwGenerateTemplate();
    if (res.success && res.savedTo) {
      showToast('Template scan berhasil disimpan & dibuka!');
    }
  });
}

if (btnOpenStorageDir) {
  btnOpenStorageDir.addEventListener('click', () => {
    window.api.hwOpenPath('glyphs');
  });
}

// =========================================================
// 5. HANDWRITING RENDERING & MULTI-PAGE PDF EXPORT
// =========================================================
let renderedPages = [];
let currentPageIdx = 0;
let currentPdfPath = '';
let currentZoom = 1.0;

// Size Presets: Small, Medium, Large, Custom
const SIZE_PRESETS = {
  small:  { fontSize: 30, lineSpacing: 38 },
  medium: { fontSize: 38, lineSpacing: 46 },
  large:  { fontSize: 46, lineSpacing: 56 },
};

function applySizePreset(preset, triggerRender = true) {
  if (preset === 'custom') {
    if (hwCustomSizeBox) hwCustomSizeBox.style.display = 'inline-flex';
  } else {
    if (hwCustomSizeBox) hwCustomSizeBox.style.display = 'none';
    const cfg = SIZE_PRESETS[preset] || SIZE_PRESETS.medium;
    if (hwFontSize) {
      hwFontSize.value = cfg.fontSize;
      if (hwFontSizeVal) hwFontSizeVal.textContent = `${cfg.fontSize}px`;
    }
    if (hwLineSpacing) {
      hwLineSpacing.value = cfg.lineSpacing;
      if (hwLineSpacingVal) hwLineSpacingVal.textContent = `${cfg.lineSpacing}px`;
    }
  }

  saveHeaderAndPreferences();

  if (triggerRender) {
    generateHandwritingPreview();
  }
}

if (hwSizePreset) {
  hwSizePreset.addEventListener('change', () => {
    applySizePreset(hwSizePreset.value, true);
  });
}

// Update range slider labels & auto save
if (hwFontSize) {
  hwFontSize.addEventListener('input', () => {
    hwFontSizeVal.textContent = `${hwFontSize.value}px`;
    saveHeaderAndPreferences();
  });
  hwFontSize.addEventListener('change', () => generateHandwritingPreview());
}
if (hwLineSpacing) {
  hwLineSpacing.addEventListener('input', () => {
    hwLineSpacingVal.textContent = `${hwLineSpacing.value}px`;
    saveHeaderAndPreferences();
  });
  hwLineSpacing.addEventListener('change', () => generateHandwritingPreview());
}
if (hwJitter) {
  hwJitter.addEventListener('input', () => {
    hwJitterVal.textContent = Number(hwJitter.value).toFixed(1);
    saveHeaderAndPreferences();
  });
  hwJitter.addEventListener('change', () => generateHandwritingPreview());
}

// Remember Me Persistence: Student Header, Paper, Ink, and Size
function saveHeaderAndPreferences() {
  try {
    if (hwHeaderName) localStorage.setItem('wspr_header_name', hwHeaderName.value);
    if (hwHeaderClass) localStorage.setItem('wspr_header_class', hwHeaderClass.value);
    if (hwHeaderNpm) localStorage.setItem('wspr_header_npm', hwHeaderNpm.value);
    if (hwHeaderCourse) localStorage.setItem('wspr_header_course', hwHeaderCourse.value);
    if (hwPaperType) localStorage.setItem('wspr_paper_type', hwPaperType.value);
    if (hwInkColor) localStorage.setItem('wspr_ink_color', hwInkColor.value);
    if (hwSizePreset) localStorage.setItem('wspr_size_preset', hwSizePreset.value);
    if (hwFontSize) localStorage.setItem('wspr_font_size', hwFontSize.value);
    if (hwLineSpacing) localStorage.setItem('wspr_line_spacing', hwLineSpacing.value);
    if (hwJitter) localStorage.setItem('wspr_jitter', hwJitter.value);
    if (hwTypoMode) localStorage.setItem('wspr_typo_mode', hwTypoMode.value);
    if (hwTextInput) localStorage.setItem('wspr_editor_text', hwTextInput.value);
  } catch (e) {
    console.warn('Gagal menyimpan preferences:', e);
  }
}

function loadSavedPreferences() {
  try {
    if (hwHeaderName) hwHeaderName.value = localStorage.getItem('wspr_header_name') || '';
    if (hwHeaderClass) hwHeaderClass.value = localStorage.getItem('wspr_header_class') || '';
    if (hwHeaderNpm) hwHeaderNpm.value = localStorage.getItem('wspr_header_npm') || '';
    if (hwHeaderCourse) hwHeaderCourse.value = localStorage.getItem('wspr_header_course') || '';

    const savedPaper = localStorage.getItem('wspr_paper_type') || 'plain';
    if (hwPaperType) hwPaperType.value = savedPaper;

    const savedInk = localStorage.getItem('wspr_ink_color') || 'black';
    if (hwInkColor) hwInkColor.value = savedInk;
    syncInkSwatches(savedInk);

    const savedPreset = localStorage.getItem('wspr_size_preset') || 'medium';
    if (hwSizePreset) {
      hwSizePreset.value = savedPreset;
      applySizePreset(savedPreset, false);
    }

    const savedFontSize = localStorage.getItem('wspr_font_size');
    if (savedFontSize && hwFontSize) {
      hwFontSize.value = savedFontSize;
      if (hwFontSizeVal) hwFontSizeVal.textContent = `${savedFontSize}px`;
    }

    const savedLineSpacing = localStorage.getItem('wspr_line_spacing');
    if (savedLineSpacing && hwLineSpacing) {
      hwLineSpacing.value = savedLineSpacing;
      if (hwLineSpacingVal) hwLineSpacingVal.textContent = `${savedLineSpacing}px`;
    }

    const savedJitter = localStorage.getItem('wspr_jitter');
    if (savedJitter && hwJitter) {
      hwJitter.value = savedJitter;
      if (hwJitterVal) hwJitterVal.textContent = Number(savedJitter).toFixed(1);
    }

    const savedTypo = localStorage.getItem('wspr_typo_mode') || 'subtle';
    if (hwTypoMode) hwTypoMode.value = savedTypo;

    const savedEditorText = localStorage.getItem('wspr_editor_text');
    if (savedEditorText !== null && hwTextInput) {
      hwTextInput.value = savedEditorText;
    }
  } catch (e) {
    console.warn('Gagal memuat saved preferences:', e);
  }
}

// Attach input listeners for Student Header auto-save
[hwHeaderName, hwHeaderClass, hwHeaderNpm, hwHeaderCourse].forEach((inputElem) => {
  if (inputElem) {
    inputElem.addEventListener('input', saveHeaderAndPreferences);
  }
});
if (hwTextInput) {
  hwTextInput.addEventListener('input', saveHeaderAndPreferences);
}

function updatePageViewer() {
  if (!renderedPages.length) {
    if (paperEmptyState) paperEmptyState.style.display = 'flex';
    if (paperCanvasHolder) paperCanvasHolder.style.display = 'none';
    return;
  }
  if (paperEmptyState) paperEmptyState.style.display = 'none';
  if (paperCanvasHolder) paperCanvasHolder.style.display = 'block';

  const total = renderedPages.length;
  currentPageIdx = Math.max(0, Math.min(currentPageIdx, total - 1));

  const pagePath = renderedPages[currentPageIdx];
  const fileUrl = `file:///${pagePath.replace(/\\/g, '/')}?t=${Date.now()}`;
  paperPreviewImg.src = fileUrl;

  pageIndicator.textContent = `Hal ${currentPageIdx + 1} / ${total}`;
  btnPrevPage.disabled = currentPageIdx === 0;
  btnNextPage.disabled = currentPageIdx >= total - 1;
}

if (btnPrevPage) {
  btnPrevPage.addEventListener('click', () => {
    if (currentPageIdx > 0) {
      currentPageIdx--;
      updatePageViewer();
    }
  });
}

if (btnNextPage) {
  btnNextPage.addEventListener('click', () => {
    if (currentPageIdx < renderedPages.length - 1) {
      currentPageIdx++;
      updatePageViewer();
    }
  });
}

function applyZoom() {
  zoomLabel.textContent = `${Math.round(currentZoom * 100)}%`;
  paperCanvasHolder.style.transform = `scale(${currentZoom})`;
}

if (btnZoomIn) {
  btnZoomIn.addEventListener('click', () => {
    currentZoom = Math.min(2.0, +(currentZoom + 0.15).toFixed(2));
    applyZoom();
  });
}
if (btnZoomOut) {
  btnZoomOut.addEventListener('click', () => {
    currentZoom = Math.max(0.5, +(currentZoom - 0.15).toFixed(2));
    applyZoom();
  });
}

let editorMode = localStorage.getItem('wspr_editor_mode') || 'normal';

async function generateHandwritingPreview() {
  const text = hwTextInput.value.trim();
  if (!text) {
    showToast('Teks masih kosong!');
    return;
  }

  btnGenerateHw.disabled = true;
  btnGenerateHw.textContent = editorMode === 'onesheet' ? '⏳ Merender One-Sheet...' : '⏳ Merender Tulisan...';
  previewMetaBadge.textContent = 'Merender PDF...';

  let config;
  if (editorMode === 'onesheet') {
    const cols = parseInt(osColumns ? osColumns.value : 3, 10) || 3;
    const density = osDensityPreset ? osDensityPreset.value : 'micro';
    const densityMap = {
      ultra:   { fontSize: 15, lineSpacing: 20 },
      micro:   { fontSize: 18, lineSpacing: 24 },
      compact: { fontSize: 22, lineSpacing: 28 },
    };
    const sizeCfg = densityMap[density] || densityMap.micro;
    config = {
      text,
      isOneSheet: true,
      layoutMode: 'onesheet',
      columns: cols,
      fontSize: sizeCfg.fontSize,
      lineSpacing: sizeCfg.lineSpacing,
      paperType: hwPaperType ? hwPaperType.value : 'plain',
      inkColor: hwInkColor ? hwInkColor.value : 'black',
      jitter: 0.55,
      typoMode: hwTypoMode ? hwTypoMode.value : 'none',
      showColumnDividers: true,
      showTopicBoxes: true,
      showCompactHeader: true,
      headerName: hwHeaderName ? hwHeaderName.value.trim() : '',
      headerNpm: hwHeaderNpm ? hwHeaderNpm.value.trim() : '',
      headerClass: hwHeaderClass ? hwHeaderClass.value.trim() : '',
      headerCourse: hwHeaderCourse ? hwHeaderCourse.value.trim() : '',
    };
  } else {
    config = {
      text,
      paperType: hwPaperType.value,
      inkColor: hwInkColor.value,
      fontSize: parseInt(hwFontSize.value, 10) || 36,
      lineSpacing: parseInt(hwLineSpacing.value, 10) || 46,
      jitter: parseFloat(hwJitter.value) || 0.9,
      typoMode: hwTypoMode ? hwTypoMode.value : 'subtle',
      headerName: hwHeaderName ? hwHeaderName.value.trim() : '',
      headerNpm: hwHeaderNpm ? hwHeaderNpm.value.trim() : '',
      headerClass: hwHeaderClass ? hwHeaderClass.value.trim() : '',
      headerCourse: hwHeaderCourse ? hwHeaderCourse.value.trim() : '',
    };
  }

  const res = await window.api.hwRenderPdf(config);
  btnGenerateHw.disabled = false;
  const btnLabel = editorMode === 'onesheet' ? 'Generate One-Sheet (PDF)' : 'Generate Handwrite (PDF)';
  btnGenerateHw.innerHTML = `<svg class="ui-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right:6px;"><path d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z"></path></svg><span id="btn-generate-hw-label">${btnLabel}</span>`;

  if (res.success) {
    renderedPages = res.previewPages || [];
    currentPdfPath = res.pdfPath || '';
    currentPageIdx = 0;
    updatePageViewer();
    const check = res.preRenderCheck || {};
    const checkTag = check.passed
      ? ` • Check OK (Wave ~${check.avgWaveSpanPx || 0}px)`
      : (check.tablesChecked ? ' • Cek Margin!' : '');
    if (editorMode === 'onesheet') {
      previewMetaBadge.textContent = `One-Sheet (${res.pageCount} Hal, ${res.columns} Kolom — ${res.capacityStatus || ''}${checkTag})`;
      showToast(`One-Sheet selesai! ${res.capacityStatus || ''}${checkTag}`);
    } else {
      previewMetaBadge.textContent = `${res.pageCount} Halaman PDF Siap (${res.customGlyphsUsed} Karakter Storage)${checkTag}`;
      showToast(`Berhasil membuat ${res.pageCount} halaman tulisan tangan (PDF)!${checkTag}`);
    }
  } else {
    previewMetaBadge.textContent = 'Gagal Render';
    showToast(`Gagal merender tulisan tangan: ${res.error}`, 'error');
  }
}

if (btnGenerateHw) {
  btnGenerateHw.addEventListener('click', generateHandwritingPreview);
}

// Re-render and save preferences automatically when paper type or ink color changes
if (hwPaperType) {
  hwPaperType.addEventListener('change', () => {
    saveHeaderAndPreferences();
    generateHandwritingPreview();
  });
}
function syncInkSwatches(inkVal) {
  $$('.ink-swatch').forEach((btn) => {
    const isActive = btn.dataset.ink === inkVal;
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-checked', isActive ? 'true' : 'false');
  });
}

$$('.ink-swatch').forEach((btn) => {
  btn.addEventListener('click', () => {
    const ink = btn.dataset.ink;
    if (!ink || !hwInkColor) return;
    hwInkColor.value = ink;
    syncInkSwatches(ink);
    saveHeaderAndPreferences();
    generateHandwritingPreview();
  });
});

if (hwInkColor) {
  hwInkColor.addEventListener('change', () => {
    syncInkSwatches(hwInkColor.value);
    saveHeaderAndPreferences();
    generateHandwritingPreview();
  });
}
if (hwTypoMode) {
  hwTypoMode.addEventListener('change', () => {
    saveHeaderAndPreferences();
    generateHandwritingPreview();
  });
}

if (btnSavePdf) {
  btnSavePdf.addEventListener('click', async () => {
    if (!currentPdfPath) {
      await generateHandwritingPreview();
    }
    const res = await window.api.hwSavePdf(currentPdfPath);
    if (res.success) {
      showToast(`PDF disimpan ke: ${res.savedTo}`);
    } else if (res.error) {
      showToast(res.error, 'error');
    }
  });
}

if (btnOpenPdfExternal) {
  btnOpenPdfExternal.addEventListener('click', () => {
    if (currentPdfPath) {
      window.api.hwOpenPath(currentPdfPath);
    } else {
      window.api.hwOpenPath('output');
    }
  });
}

if (btnClearEditor) {
  btnClearEditor.addEventListener('click', () => {
    hwTextInput.value = '';
    hwTextInput.focus();
  });
}

// 2D Math & Code Snippet Toolbar
function insertSnippetIntoEditor(snippet) {
  if (!hwTextInput) return;
  const start = hwTextInput.selectionStart || 0;
  const end = hwTextInput.selectionEnd || 0;
  const curVal = hwTextInput.value;
  hwTextInput.value = curVal.slice(0, start) + snippet + curVal.slice(end);
  const newPos = start + snippet.length;
  hwTextInput.selectionStart = hwTextInput.selectionEnd = newPos;
  hwTextInput.focus();
}

$$('.btn-math-tool').forEach((btn) => {
  btn.addEventListener('click', () => {
    const ins = btn.dataset.insert;
    if (ins) insertSnippetIntoEditor(ins);
  });
});

const btnInsertSampleIter = $('#btn-insert-sample-iter');
if (btnInsertSampleIter) {
  btnInsertSampleIter.addEventListener('click', () => {
    const sampleIter = `Tugas Metode Numerik: Iterasi Newton-Raphson

1. Rumus Umum Iterasi:
x_{k+1} = x_k - \\frac{f(x_k)}{f'(x_k)}

2. Diketahui f(x) = x^3 - 2x - 5, maka f'(x) = 3x^2 - 2.
Rumus iterasi menjadi:
x_{k+1} = x_k - \\frac{x_k^3 - 2x_k - 5}{3x_k^2 - 2}

3. Langkah Perhitungan (x_0 = 2.0):
Iterasi 0: x_0 = 2.0
f(2.0) = (2)^3 - 2(2) - 5 = -1.0
f'(2.0) = 3(2)^2 - 2 = 10.0
x_1 = 2.0 - \\frac{-1.0}{10.0} = 2.1000

Iterasi 1: x_1 = 2.1000
f(2.1) = 0.0610,  f'(2.1) = 11.2300
x_2 = 2.1 - \\frac{0.0610}{11.2300} \\approx 2.0945

4. Nilai hampiran akar adalah x \\approx 2.0945.`;
    hwTextInput.value = sampleIter;
    showToast('Contoh rumus iterasi matematika 2D dimuat!');
    generateHandwritingPreview();
  });
}

const btnInsertSampleCode = $('#btn-insert-sample-code');
if (btnInsertSampleCode) {
  btnInsertSampleCode.addEventListener('click', () => {
    const sampleCode = `Contoh Implementasi Algoritma Pemrograman:

def biseksi(f, a, b, tol):
    iterasi = 0
    while (b - a) / 2.0 > tol:
        c = (a + b) / 2.0
        if f(c) == 0:
            return c
        elif f(a) * f(c) < 0:
            b = c
        else:
            a = c
        iterasi += 1
    return (a + b) / 2.0`;
    hwTextInput.value = sampleCode;
    showToast('Contoh kodingan algoritma dimuat!');
    generateHandwritingPreview();
  });
}

// =========================================================
// 6. ONE-SHEET EXAM STUDIO & MULTI-COLUMN CONTROLS
// =========================================================

const ONESHEET_TEMPLATES = {
  numerik: `[BAB 1: GALAT & AKAR PERSAMAAN]
• Galat Relatif: \\epsilon_r = \\frac{|x_{true} - x_{approx}|}{|x_{true}|} \\times 100%
• Biseksi: c = \\frac{a+b}{2}, stop jika |b-a| < \\epsilon. Konvergensi linier.
• Regula Falsi: c = \\frac{a \\cdot f(b) - b \\cdot f(a)}{f(b) - f(a)}. Lebih cepat dr biseksi.
• Newton-Raphson: x_{k+1} = x_k - \\frac{f(x_k)}{f'(x_k)}. Syarat: f'(x_k) \\ne 0. Konvergensi kuadratik.
• Secant: x_{k+1} = x_k - \\frac{f(x_k)(x_k - x_{k-1})}{f(x_k) - f(x_{k-1})}.
---
[BAB 2: SISTEM PERSAMAAN LINEAR]
• Eliminasi Gauss: OBE -> Matriks Segitiga Atas -> Substitusi Balik.
• Gauss-Jordan: OBE lanjut hingga terbentuk matriks identitas I.
• Dekomposisi LU: A = LU. L segitiga bawah (diag=1), U segitiga atas.
• Gauss-Seidel: x_i^{(k+1)} = \\frac{1}{a_{ii}} (b_i - \\sum_{j < i} a_{ij} x_j^{(k+1)} - \\sum_{j > i} a_{ij} x_j^{(k)}).
  [!] Syarat Konvergen: Dominan diagonal secara ketat |a_{ii}| > \\sum_{j \\ne i} |a_{ij}|.
---
[BAB 3: INTERPOLASI & REGRESI]
• Lagrange Orde-n: P_n(x) = \\sum_{i=0}^n L_i(x) y_i, dengan L_i(x) = \\prod_{j \\ne i} \\frac{x - x_j}{x_i - x_j}.
• Newton Beda Terbagi: P(x) = f[x_0] + (x-x_0)f[x_0,x_1] + (x-x_0)(x-x_1)f[x_0,x_1,x_2].
• Regresi Linear (Least Squares): y = mx + c
  m = \\frac{n\\sum xy - \\sum x \\sum y}{n\\sum x^2 - (\\sum x)^2}, c = \\bar{y} - m\\bar{x}.
---
[BAB 4: INTEGRASI NUMERIK]
• Trapesium: I = \\frac{h}{2} (f_0 + 2\\sum_{i=1}^{n-1} f_i + f_n), Galat O(h^2).
• Simpson 1/3 (n genap): I = \\frac{h}{3} (f_0 + 4\\sum_{ganjil} f_i + 2\\sum_{genap} f_i + f_n), Galat O(h^4).
• Simpson 3/8 (n kelipatan 3): I = \\frac{3h}{8} (f_0 + 3f_1 + 3f_2 + 2f_3 + ... + f_n).
---
[BAB 5: PERSAMAAN DIFERENSIAL BIASA]
• Euler: y_{k+1} = y_k + h \\cdot f(x_k, y_k). Galat lokal O(h^2).
• Heun: Prediktor y_{k+1}^* = y_k + h \\cdot f_k. Korektor y_{k+1} = y_k + \\frac{h}{2}(f_k + f(x_{k+1}, y_{k+1}^*)).
• Runge-Kutta Orde 4 (RK4):
  k_1 = h f(x_n, y_n)
  k_2 = h f(x_n + \\frac{h}{2}, y_n + \\frac{k_1}{2})
  k_3 = h f(x_n + \\frac{h}{2}, y_n + \\frac{k_2}{2})
  k_4 = h f(x_n + h, y_n + k_3)
  y_{n+1} = y_n + \\frac{1}{6}(k_1 + 2k_2 + 2k_3 + k_4).`,

  kalkulus: `[BAB 1: LIMIT & TURUNAN DASAR]
• L'Hopital: Jika bentuk \\frac{0}{0} atau \\frac{\\infty}{\\infty}, maka \\lim \\frac{f(x)}{g(x)} = \\lim \\frac{f'(x)}{g'(x)}.
• Perkalian: (uv)' = u'v + uv'. Pembagian: (\\frac{u}{v})' = \\frac{u'v - uv'}{v^2}.
• Aturan Rantai: \\frac{dy}{dx} = \\frac{dy}{du} \\cdot \\frac{du}{dx}.
• Turunan Implisit: F(x,y)=0 \\to \\frac{dy}{dx} = -\\frac{F_x}{F_y}.
---
[BAB 2: TEKNIK INTEGRAL]
• Parsial: \\int u \\, dv = uv - \\int v \\, du (Prioritas u: L-I-A-T-E).
• Substitusi Trigonometri:
  \\sqrt{a^2 - x^2} \\to x = a \\sin \\theta, dx = a \\cos \\theta d\\theta
  \\sqrt{a^2 + x^2} \\to x = a \\tan \\theta, dx = a \\sec^2 \\theta d\\theta
  \\sqrt{x^2 - a^2} \\to x = a \\sec \\theta, dx = a \\sec \\theta \\tan \\theta d\\theta
• Pecahan Parsial: \\frac{P(x)}{(x-a)(x-b)} = \\frac{A}{x-a} + \\frac{B}{x-b}.
---
[BAB 3: DERET & EKSPANSI TAYLOR]
• Deret Taylor di sekitar a: f(x) = \\sum_{n=0}^{\\infty} \\frac{f^{(n)}(a)}{n!} (x-a)^n.
• Deret Maclaurin (a=0):
  e^x = 1 + x + \\frac{x^2}{2!} + \\frac{x^3}{3!} + ...
  \\sin x = x - \\frac{x^3}{3!} + \\frac{x^5}{5!} - ...
  \\cos x = 1 - \\frac{x^2}{2!} + \\frac{x^4}{4!} - ...
  \\frac{1}{1-x} = 1 + x + x^2 + x^3 + ... (|x| < 1)
---
[BAB 4: VEKTOR & MATRIKS]
• Dot Product: u \\cdot v = |u||v| \\cos \\theta = u_1 v_1 + u_2 v_2 + u_3 v_3.
• Cross Product: u \\times v = (u_2 v_3 - u_3 v_2)i - (u_1 v_3 - u_3 v_1)j + (u_1 v_2 - u_2 v_1)k.
• Determinan Matriks 2\\times 2: \\det = ad - bc.
• Invers: A^{-1} = \\frac{1}{\\det(A)} \\begin{bmatrix} d & -b \\\\ -c & a \\end{bmatrix}.
• Nilai Eigen: \\det(A - \\lambda I) = 0. Vektor Eigen: (A - \\lambda I)v = 0.`,

  strukdat: `[BAB 1: KOMPLEKSITAS & BIG-O]
• Urutan: O(1) < O(\\log n) < O(n) < O(n \\log n) < O(n^2) < O(2^n) < O(n!).
• Master Theorem: T(n) = a T(\\frac{n}{b}) + O(n^d)
  1. d > \\log_b a \\to T(n) = O(n^d)
  2. d = \\log_b a \\to T(n) = O(n^d \\log n)
  3. d < \\log_b a \\to T(n) = O(n^{\\log_b a})
---
[BAB 2: STRUKTUR DATA LINEAR]
• Array: Akses O(1), Insert/Delete O(n). Memori kontigu.
• Linked List: Insert/Delete Head/Tail O(1), Search O(n). SLL vs DLL.
• Stack: LIFO (Last In First Out). Push/Pop O(1). Evaluasi postfix, DFS.
• Queue: FIFO (First In First Out). Enqueue/Dequeue O(1). BFS, buffering.
---
[BAB 3: POHON & HEAP]
• BST: Left < Node < Right. Inorder traversal = data terurut menaik.
• AVL Tree: Self-balancing BST. Balance Factor BF = h_L - h_R \\in \\{-1,0,1\\}.
  Rotasi: LL (Right), RR (Left), LR (Left-Right), RL (Right-Left).
• Min/Max-Heap: Complete binary tree.
  Parent = \\lfloor \\frac{i-1}{2} \\rfloor, Left = 2i+1, Right = 2i+2.
---
[BAB 4: GRAF & SHORTEST PATH]
• BFS: Queue, Jarak terpendek unweighted O(V + E).
• DFS: Stack / Rekursi, Topological Sort, Siklus O(V + E).
• Dijkstra: Single source shortest path bobot \\ge 0, O((V + E) \\log V).
• MST (Kruskal): Greedy urutkan edge + Union-Find (Disjoint Set) O(E \\log E).
• MST (Prim): Greedy tumbuhkan simpul via priority queue O(E \\log V).
---
[BAB 5: TABEL PERBANDINGAN SORTING]
| Algoritma | Best | Average | Worst | Ruang |
| QuickSort | O(n\\log n) | O(n\\log n) | O(n^2) | O(\\log n) |
| MergeSort | O(n\\log n) | O(n\\log n) | O(n\\log n) | O(n) |
| HeapSort  | O(n\\log n) | O(n\\log n) | O(n\\log n) | O(1) |`,

  fisika: `[BAB 1: KINEMATIKA & HUKUM NEWTON]
• GLBB: v_t = v_0 + at, s = v_0 t + \\frac{1}{2} at^2, v_t^2 = v_0^2 + 2as.
• Gerak Parabola: X = v_0 \\cos \\theta \\cdot t, Y = v_0 \\sin \\theta \\cdot t - \\frac{1}{2} gt^2.
• Hukum II Newton: \\sum F = m \\cdot a. Gaya Berat: W = mg.
• Gaya Gesek: Statis f_s \\le \\mu_s N, Kinetis f_k = \\mu_k N.
• Gaya Sentripetal: F_s = m \\frac{v^2}{R} = m \\omega^2 R.
---
[BAB 2: USAHA, ENERGI & MOMENTUM]
• Usaha: W = \\int F \\cdot dr = F \\cdot s \\cos \\theta.
• Energi: E_k = \\frac{1}{2} m v^2, E_p = mgh, E_{pegas} = \\frac{1}{2} k \\Delta x^2.
• Kekekalan Energi Mekanik: E_{k1} + E_{p1} = E_{k2} + E_{p2}.
• Momentum & Impuls: p = mv, I = \\Delta p = F \\cdot \\Delta t.
• Tumbukan: e = -\\frac{v_2' - v_1'}{v_2 - v_1}. Lenting sempurna e=1, lenting sebagian 0<e<1.
---
[BAB 3: ELEKTROSTATIKA]
• Hukum Coulomb: F = k \\frac{q_1 q_2}{r^2}, k = \\frac{1}{4\\pi \\epsilon_0} \\approx 9 \\times 10^9.
• Medan Listrik: E = \\frac{F}{q} = k \\frac{Q}{r^2}.
• Potensial Listrik: V = k \\frac{Q}{r}. Hubungan: E = -\\frac{dV}{dr}.
• Kapasitor Keping Sejajar: C = \\frac{\\epsilon_r \\epsilon_0 A}{d}. Energi U = \\frac{1}{2} C V^2.
---
[BAB 4: LISTRIK DINAMIS & RANGKAIAN]
• Hukum Ohm: V = I \\cdot R. Hambatan: R = \\rho \\frac{L}{A}.
• Rangkaian: Seri R_{tot} = \\sum R_i, Paralel \\frac{1}{R_{tot}} = \\sum \\frac{1}{R_i}.
• RLC Seri: Impedansi Z = \\sqrt{R^2 + (X_L - X_C)^2}.
  X_L = \\omega L, X_C = \\frac{1}{\\omega C}, Resonansi f_0 = \\frac{1}{2\\pi \\sqrt{LC}}.`
};

function updateOnesheetCapacity() {
  if (!hwTextInput || !osCapacityPill) return;
  const text = hwTextInput.value.trim();
  if (!text) {
    osCapacityPill.classList.remove('overflow');
    osCapacityPill.innerHTML = `<span>0% (Kosong)</span>`;
    return;
  }

  const lines = text.split('\n');
  const cols = parseInt(osColumns ? osColumns.value : 3, 10) || 3;
  const density = osDensityPreset ? osDensityPreset.value : 'micro';
  const linesPerCol = density === 'ultra' ? 80 : (density === 'micro' ? 68 : 56);
  const totalCapacity = linesPerCol * cols;

  let approxLines = 0;
  lines.forEach(l => {
    const trimmed = l.trim();
    if (!trimmed || trimmed.startsWith('|')) {
      approxLines += 1;
    } else {
      const charsPerCol = cols === 4 ? 26 : (cols === 3 ? 36 : 54);
      approxLines += Math.max(1, Math.ceil(trimmed.length / charsPerCol));
    }
  });

  const pct = Math.round((approxLines / totalCapacity) * 100);
  if (pct <= 100) {
    osCapacityPill.classList.remove('overflow');
    osCapacityPill.innerHTML = `<span>${pct}% (~${approxLines}/${totalCapacity} · Pas 1 Hal)</span>`;
  } else {
    osCapacityPill.classList.add('overflow');
    const pages = Math.ceil(approxLines / totalCapacity);
    osCapacityPill.innerHTML = `<span>${pct}% (~${pages} Hal)</span>`;
  }
}

function setEditorMode(mode, renderNow = false) {
  // Save current editor draft before switching
  if (hwTextInput) {
    if (editorMode === 'onesheet') {
      localStorage.setItem('wspr_os_text', hwTextInput.value);
    } else {
      localStorage.setItem('wspr_editor_text', hwTextInput.value);
    }
  }

  editorMode = mode === 'onesheet' ? 'onesheet' : 'normal';
  localStorage.setItem('wspr_editor_mode', editorMode);

  if (modeBtnNormal) modeBtnNormal.classList.toggle('active', editorMode === 'normal');
  if (modeBtnOnesheet) modeBtnOnesheet.classList.toggle('active', editorMode === 'onesheet');

  const isOs = editorMode === 'onesheet';
  if (osQuickActions) osQuickActions.style.display = isOs ? 'flex' : 'none';
  if (osOptionsBar) osOptionsBar.style.display = isOs ? 'flex' : 'none';

  $$('.os-only-tool').forEach(el => { el.style.display = isOs ? 'inline-flex' : 'none'; });
  $$('.normal-only-tool').forEach(el => { el.style.display = isOs ? 'none' : 'inline-flex'; });

  if (hwSizePreset) {
    hwSizePreset.disabled = isOs;
    hwSizePreset.title = isOs ? 'Ukuran diatur oleh Kepadatan One-Sheet' : '';
  }

  if (btnGenerateHwLabel) {
    btnGenerateHwLabel.textContent = isOs ? 'Generate One-Sheet (PDF)' : 'Generate Handwrite (PDF)';
  }

  // Load draft for target mode
  if (hwTextInput) {
    if (isOs) {
      const savedOs = localStorage.getItem('wspr_os_text');
      hwTextInput.value = savedOs !== null ? savedOs : ONESHEET_TEMPLATES.numerik;
      updateOnesheetCapacity();
    } else {
      const savedNormal = localStorage.getItem('wspr_editor_text');
      if (savedNormal !== null) hwTextInput.value = savedNormal;
    }
  }

  if (renderNow) {
    generateHandwritingPreview();
  }
}

if (modeBtnNormal) modeBtnNormal.addEventListener('click', () => setEditorMode('normal', true));
if (modeBtnOnesheet) modeBtnOnesheet.addEventListener('click', () => setEditorMode('onesheet', true));

function saveOnesheetPreferences() {
  try {
    if (osColumns) localStorage.setItem('wspr_os_columns', osColumns.value);
    if (osDensityPreset) localStorage.setItem('wspr_os_density', osDensityPreset.value);
    if (hwTextInput && editorMode === 'onesheet') localStorage.setItem('wspr_os_text', hwTextInput.value);
  } catch (e) {
    console.warn('Gagal menyimpan preferences One-Sheet:', e);
  }
}

function loadSavedOnesheetPreferences() {
  try {
    if (osColumns) osColumns.value = localStorage.getItem('wspr_os_columns') || '3';
    if (osDensityPreset) osDensityPreset.value = localStorage.getItem('wspr_os_density') || 'micro';
    setEditorMode(editorMode, false);
  } catch (e) {
    console.warn('Gagal memuat preferences One-Sheet:', e);
  }
}

if (hwTextInput) {
  hwTextInput.addEventListener('input', () => {
    if (editorMode === 'onesheet') {
      updateOnesheetCapacity();
      saveOnesheetPreferences();
    }
  });
}

if (osColumns) {
  osColumns.addEventListener('change', () => {
    updateOnesheetCapacity();
    saveOnesheetPreferences();
    if (editorMode === 'onesheet') generateHandwritingPreview();
  });
}

if (osDensityPreset) {
  osDensityPreset.addEventListener('change', () => {
    updateOnesheetCapacity();
    saveOnesheetPreferences();
    if (editorMode === 'onesheet') generateHandwritingPreview();
  });
}

// Template selector dropdown
if (osTemplateSelect) {
  osTemplateSelect.addEventListener('change', () => {
    const key = osTemplateSelect.value;
    if (ONESHEET_TEMPLATES[key] && hwTextInput) {
      hwTextInput.value = ONESHEET_TEMPLATES[key];
      const titles = {
        numerik: 'Metode Numerik — One-Sheet 1 Semester',
        kalkulus: 'Kalkulus 2 & Aljabar — One-Sheet 1 Semester',
        strukdat: 'Struktur Data & Algo — One-Sheet 1 Semester',
        fisika: 'Fisika Dasar — One-Sheet 1 Semester',
      };
      if (hwHeaderCourse && titles[key]) hwHeaderCourse.value = titles[key];
      showToast(`Template '${key.toUpperCase()}' dimuat!`);
      updateOnesheetCapacity();
      saveOnesheetPreferences();
      saveHeaderAndPreferences();
      generateHandwritingPreview();
    }
  });
}

// AI One-Sheet Generator Modal Events & Document Upload
const btnOsUploadDocs = $('#btn-os-upload-docs');
const aiOsDocsList    = $('#ai-os-docs-list');
let osUploadedDocs    = [];

function renderOsDocsList() {
  if (!aiOsDocsList) return;
  if (!osUploadedDocs.length) {
    aiOsDocsList.innerHTML = `<span style="font-size: 11px; color: var(--text-muted);">Belum ada dokumen dipilih (bisa pilih banyak file sekaligus: .pdf, .docx, .pptx, .txt)</span>`;
    return;
  }
  aiOsDocsList.innerHTML = osUploadedDocs.map((d, idx) => `
    <span class="os-doc-chip">
      <span>${escapeHtml(d.fileName)}</span>
      <span class="os-doc-chip-meta">(${d.unitCount} ${d.unitLabel})</span>
      <button type="button" class="os-doc-chip-del" title="Hapus dokumen" onclick="removeOsDoc(${idx})">×</button>
    </span>
  `).join('');
}

window.removeOsDoc = (idx) => {
  osUploadedDocs.splice(idx, 1);
  renderOsDocsList();
};

if (btnOsUploadDocs) {
  btnOsUploadDocs.addEventListener('click', async () => {
    btnOsUploadDocs.disabled = true;
    const origText = btnOsUploadDocs.innerHTML;
    btnOsUploadDocs.textContent = '⏳ Membaca…';
    try {
      const res = await window.api.extractDocument({ multiSelect: true, maxChars: 60000 });
      if (res && !res.canceled && res.success && Array.isArray(res.files)) {
        let added = 0;
        for (const f of res.files) {
          if (f.success) {
            osUploadedDocs.push(f);
            added++;
          } else if (f.error) {
            showToast(f.error, 'error');
          }
        }
        renderOsDocsList();
        if (added > 0) showToast(`${added} dokumen berhasil dibaca untuk One-Sheet!`);
      } else if (res && res.error) {
        showToast(res.error, 'error');
      }
    } catch (err) {
      showToast(`Gagal membaca dokumen: ${err.message}`, 'error');
    } finally {
      btnOsUploadDocs.disabled = false;
      btnOsUploadDocs.innerHTML = origText;
    }
  });
}

if (btnOpenOnesheetAi) {
  btnOpenOnesheetAi.addEventListener('click', () => {
    if (aiOsCourse && hwHeaderCourse) {
      aiOsCourse.value = hwHeaderCourse.value.replace(/—.*$/, '').trim();
    }
    syncApiKeyUI(false, false);
    onesheetAiModal.classList.add('active');
  });
}
if (btnCloseOnesheetAi) {
  btnCloseOnesheetAi.addEventListener('click', () => onesheetAiModal.classList.remove('active'));
}
if (btnCancelOnesheetAi) {
  btnCancelOnesheetAi.addEventListener('click', () => onesheetAiModal.classList.remove('active'));
}
if (onesheetAiModal) {
  onesheetAiModal.addEventListener('click', (e) => {
    if (e.target === onesheetAiModal) onesheetAiModal.classList.remove('active');
  });
}

if (btnSubmitOnesheetAi) {
  btnSubmitOnesheetAi.addEventListener('click', async () => {
    const course = aiOsCourse.value.trim();
    const topics = aiOsTopics.value.trim();
    const notes = aiOsNotes.value.trim();
    const density = aiOsDensity.value;
    const documentText = osUploadedDocs.length
      ? osUploadedDocs.map(d => `=== DOKUMEN: ${d.fileName} ===\n${d.text}`).join('\n\n')
      : '';

    if (!course && !topics && !documentText) {
      showToast('Harap isi nama mata kuliah, daftar bab, atau upload minimal 1 dokumen materi!', 'warn');
      return;
    }

    aiOsStatusBox.style.display = 'block';
    aiOsStatusText.textContent = documentText
      ? `AI sedang membaca ${osUploadedDocs.length} dokumen & merangkum menjadi One-Sheet padat…`
      : 'AI sedang merangkum materi 1 semester menjadi format One-Sheet super padat…';
    btnSubmitOnesheetAi.disabled = true;

    try {
      const provider = aiProviderSelect.value;
      const model = ollamaModelSelect.value;
      const apiKey = getCurrentApiKey(provider);

      if ((provider === 'openrouter' || provider === 'groq') && !apiKey) {
        aiOsStatusBox.style.display = 'none';
        btnSubmitOnesheetAi.disabled = false;
        showToast(`API Key ${provider === 'groq' ? 'Groq' : 'OpenRouter'} belum diisi! Ikuti tutorial di Sidebar Kiri.`, 'warn', 4500);
        focusApiKeySetup(true);
        return;
      }

      const res = await window.api.onesheetGenerate({
        course,
        topics,
        notes,
        documentText,
        density,
        provider,
        model,
        apiKey
      });

      if (res.success && res.content) {
        if (editorMode !== 'onesheet') setEditorMode('onesheet', false);
        if (hwTextInput) hwTextInput.value = res.content;
        if (hwHeaderCourse && course) hwHeaderCourse.value = `${course} — One-Sheet 1 Semester`;
        onesheetAiModal.classList.remove('active');
        showToast('Rangkuman One-Sheet AI berhasil dimuat ke editor!');
        updateOnesheetCapacity();
        saveOnesheetPreferences();
        saveHeaderAndPreferences();
        await generateHandwritingPreview();
      } else {
        showToast(`Gagal membuat rangkuman AI: ${res.error || 'Respons kosong'}`, 'error');
      }
    } catch (err) {
      showToast(`Terjadi kesalahan: ${err.message}`, 'error');
    } finally {
      aiOsStatusBox.style.display = 'none';
      btnSubmitOnesheetAi.disabled = false;
    }
  });
}

// Also call loadSavedOnesheetPreferences on startup
loadSavedOnesheetPreferences();

// =========================================================
// 6. AI TASK ASSISTANT (PENJAWAB SOAL -> KIRIM KE HANDWRITE)
// =========================================================
let mainChatHistory = [];
let mainAttachedFileContent = '';
let mainAttachedFileName = '';
let pastedImageDataUrl = null;
let pastedImageFileName = '';
let lastAssistantSolution = '';

mainChatInput.addEventListener('input', function () {
  this.style.height = 'auto';
  this.style.height = this.scrollHeight + 'px';
});

// Photo / Image Attachment & Paste Handling
function attachPastedImage(dataUrl, name = 'foto_soal.png') {
  pastedImageDataUrl = dataUrl;
  pastedImageFileName = name;
  if (chatPreviewThumbnail) chatPreviewThumbnail.src = dataUrl;
  if (chatImagePreviewBar) chatImagePreviewBar.style.display = 'flex';
  switchWorkspaceTab('tab-ai');
  showToast('Foto soal berhasil ditempel (paste). Tekan Kirim untuk dijawab AI.');
}

// Global Clipboard Paste: User can press Ctrl+V anywhere
window.addEventListener('paste', (e) => {
  const items = (e.clipboardData || e.originalEvent?.clipboardData)?.items;
  if (!items) return;
  for (const item of items) {
    if (item.type.indexOf('image') !== -1) {
      e.preventDefault();
      const file = item.getAsFile();
      if (file) {
        const reader = new FileReader();
        reader.onload = (ev) => {
          attachPastedImage(ev.target.result, file.name || 'foto_soal.png');
        };
        reader.readAsDataURL(file);
      }
      break;
    }
  }
});

// Camera / Image upload button
if (btnAttachImage && imageUpload) {
  btnAttachImage.addEventListener('click', () => imageUpload.click());
  imageUpload.addEventListener('change', (e) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      const reader = new FileReader();
      reader.onload = (ev) => {
        attachPastedImage(ev.target.result, file.name || 'foto_soal.png');
      };
      reader.readAsDataURL(file);
      imageUpload.value = '';
    }
  });
}

if (btnRemoveChatImage) {
  btnRemoveChatImage.addEventListener('click', () => {
    pastedImageDataUrl = null;
    pastedImageFileName = '';
    if (chatImagePreviewBar) chatImagePreviewBar.style.display = 'none';
    if (chatPreviewThumbnail) chatPreviewThumbnail.src = '';
  });
}

mainBtnAttach.addEventListener('click', async () => {
  if (window.api && window.api.extractDocument) {
    mainBtnAttach.disabled = true;
    try {
      const res = await window.api.extractDocument({ multiSelect: false, maxChars: 100000 });
      if (!res || res.canceled) return;
      if (res.success) {
        mainAttachedFileName = res.fileName;
        mainAttachedFileContent = res.text;
        mainActiveFilename.textContent = `${res.fileName} (${res.unitCount} ${res.unitLabel})`;
        mainFileIndicator.style.display = 'flex';
        showToast(`Dokumen ${mainAttachedFileName} berhasil dibaca!`);
        addMessageMain(
          'assistant',
          `Dokumen **${mainAttachedFileName}** (${res.unitCount} ${res.unitLabel}, ${res.charCount.toLocaleString()} karakter) siap dianalisis. Ketik instruksi atau pertanyaan Anda.`
        );
      } else if (res.error) {
        showToast(res.error, 'error');
      }
    } catch (err) {
      showToast(`Gagal membaca dokumen: ${err.message}`, 'error');
    } finally {
      mainBtnAttach.disabled = false;
    }
  } else {
    mainFileUpload.click();
  }
});

mainFileUpload.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (!file) return;

  mainAttachedFileName = file.name;
  mainActiveFilename.textContent = mainAttachedFileName;
  mainFileIndicator.style.display = 'flex';

  const reader = new FileReader();
  reader.onload = (event) => {
    mainAttachedFileContent = event.target.result;
    showToast(`File ${mainAttachedFileName} dilampirkan`);
    addMessageMain(
      'assistant',
      `File **${mainAttachedFileName}** siap dianalisis. Ketik instruksi pengerjaan tugas Anda.`
    );
  };
  reader.readAsText(file);
});

mainBtnRemoveFile.addEventListener('click', () => {
  mainAttachedFileContent = '';
  mainAttachedFileName = '';
  mainFileIndicator.style.display = 'none';
  mainFileUpload.value = '';
});

function stripMarkdownForHandwriting(rawText) {
  return rawText
    .replace(/```[\s\S]*?```/g, (m) => m.replace(/```\w*\n?/g, '').replace(/```/g, ''))
    .replace(/\$\$([\s\S]*?)\$\$/g, (_, inner) => inner.trim())
    .replace(/\\\[([\s\S]*?)\\\]/g, (_, inner) => inner.trim())
    .replace(/\\\(([\s\S]*?)\\\)/g, (_, inner) => inner.trim())
    .replace(/(?<!\\)\$([^$\n]+?)(?<!\\)\$(?!\d)/g, (_, inner) => inner.trim())
    .replace(/^#{1,3}\s+(.*)$/gm, '# $1')
    .replace(/^#{4,6}\s+/gm, '')
    .replace(/\*\*(.*?)\*\*/g, '$1')
    .replace(/(?<!\*)\*([^\s*](?:[^*]*[^\s*])?)\*(?!\*)/g, '$1')
    .replace(/__(.*?)__/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .trim();
}

function extractSolutionForPaper(rawText) {
  let clean = rawText || '';
  // Remove closing prompt question like "Mau dituliskan ke lembar kertas tugas?"
  clean = clean.replace(/mau\s+dituliskan[\s\S]*?\??/gi, '');
  // Remove common opening greetings
  clean = clean.replace(/^(tentu|halo|baik|berikut\s+adalah|ini\s+adalah|berikut\s+penyelesaian)[\s\S]*?:\s*\n+/i, '');
  // Clean markdown syntax
  clean = stripMarkdownForHandwriting(clean);
  return clean.trim();
}

function writeSolutionToPaper(content, mode = 'auto') {
  const cleanSolution = extractSolutionForPaper(content);
  const currentText = hwTextInput.value.trim();

  if (mode === 'append' && currentText.length > 0) {
    hwTextInput.value = currentText + '\n\n' + cleanSolution;
    showToast('Jawaban disambung di bawah tugas sebelumnya.');
  } else if (mode === 'replace' || !currentText.length) {
    hwTextInput.value = cleanSolution;
    showToast('Lembar tugas diisi dengan jawaban baru.');
  } else {
    // auto fallback when text exists: append!
    hwTextInput.value = currentText ? currentText + '\n\n' + cleanSolution : cleanSolution;
    showToast(currentText ? 'Jawaban disambung di bawah tugas sebelumnya.' : 'Jawaban dituliskan ke lembar tugas.');
  }

  saveHeaderAndPreferences();
  switchWorkspaceTab('tab-editor');
  generateHandwritingPreview();
}

function addMessageMain(role, content, allowSendToEditor = false, attachedImage = null) {
  const div = document.createElement('div');
  div.className = `research-msg research-msg-${role}`;

  let parsedContent = content;
  if (typeof marked !== 'undefined') {
    marked.setOptions({ breaks: true });
    parsedContent = marked.parse(content);
  } else {
    parsedContent = escapeHtml(content);
  }

  const bubble = document.createElement('div');
  bubble.className = 'research-msg-bubble';

  // If user attached an image, render preview inside the bubble
  if (attachedImage) {
    const imgElem = document.createElement('img');
    imgElem.src = attachedImage;
    imgElem.className = 'user-msg-image';
    imgElem.alt = 'Foto Soal';
    imgElem.title = 'Klik untuk melihat gambar penuh';
    imgElem.onclick = () => window.open(attachedImage);
    bubble.appendChild(imgElem);
  }

  const contentBox = document.createElement('div');
  contentBox.innerHTML = parsedContent;
  bubble.appendChild(contentBox);

  if (role === 'assistant') {
    lastAssistantSolution = content;

    if (allowSendToEditor) {
      const promptCard = document.createElement('div');
      promptCard.className = 'ai-write-prompt-box';

      const hasPreviousText = hwTextInput && hwTextInput.value.trim().length > 0;

      if (hasPreviousText) {
        promptCard.innerHTML = `
          <div class="ai-write-prompt-text">
            <span>Tuliskan jawaban ke lembar tugas?</span>
          </div>
          <div class="ai-write-btn-group">
            <button type="button" class="btn-ai-write-confirm btn-ai-write-append" title="Sambung di bawah jawaban sebelumnya (tidak menghapus soal lama)">
              Sambung di Bawahnya
            </button>
            <button type="button" class="btn-ai-write-confirm btn-ai-write-replace" title="Timpa editor dan buat lembaran jawaban baru">
              Jawaban Baru
            </button>
          </div>
        `;
        promptCard.querySelector('.btn-ai-write-append').addEventListener('click', () => {
          writeSolutionToPaper(content, 'append');
        });
        promptCard.querySelector('.btn-ai-write-replace').addEventListener('click', () => {
          writeSolutionToPaper(content, 'replace');
        });
      } else {
        promptCard.innerHTML = `
          <div class="ai-write-prompt-text">
            <span>Tuliskan jawaban ke lembar tugas?</span>
          </div>
          <button type="button" class="btn-ai-write-confirm">
            Tuliskan Sekarang
          </button>
        `;
        promptCard.querySelector('.btn-ai-write-confirm').addEventListener('click', () => {
          writeSolutionToPaper(content, 'replace');
        });
      }

      bubble.appendChild(promptCard);
    }
  }

  div.appendChild(bubble);
  mainChatMessages.appendChild(div);
  mainChatMessages.scrollTop = mainChatMessages.scrollHeight;
}

async function sendMessageMain() {
  const text = mainChatInput.value.trim();
  const currentImage = pastedImageDataUrl;

  if (!text && !currentImage) return;

  mainChatInput.style.height = 'auto';
  mainChatInput.value = '';

  // Reset attached image state
  if (currentImage) {
    pastedImageDataUrl = null;
    pastedImageFileName = '';
    if (chatImagePreviewBar) chatImagePreviewBar.style.display = 'none';
    if (chatPreviewThumbnail) chatPreviewThumbnail.src = '';
  }

  // Conversational Check 1: If user replied "sambung", "lanjut", "sambungin"
  const appendPattern = /^(sambung|sambungkan|sambungin|lanjut|lanjutkan|sambung\s+jawaban|di\s+bawahnya)\b/i;
  if (!currentImage && appendPattern.test(text) && lastAssistantSolution) {
    addMessageMain('user', text, false);
    addMessageMain('assistant', 'Baik, jawaban telah disambungkan ke lembar tugas.', false);
    writeSolutionToPaper(lastAssistantSolution, 'append');
    return;
  }

  // Conversational Check 2: If user replied "baru", "ganti", "timpa"
  const replacePattern = /^(baru|jawaban\s+baru|ganti|timpa|reset)\b/i;
  if (!currentImage && replacePattern.test(text) && lastAssistantSolution) {
    addMessageMain('user', text, false);
    addMessageMain('assistant', 'Baik, lembar tugas telah diisi dengan jawaban baru.', false);
    writeSolutionToPaper(lastAssistantSolution, 'replace');
    return;
  }

  // Conversational Check 3: General affirmative ("ya", "iya", "tuliskan", "gass", etc.)
  const affirmativePattern = /^(ya|iya|tuliskan|tulisin|tulis\s+ke\s+kertas|mau|oke|ok|gass|boleh|yap|yoi)\b/i;
  if (!currentImage && affirmativePattern.test(text) && lastAssistantSolution) {
    addMessageMain('user', text, false);
    const hasPrevious = hwTextInput && hwTextInput.value.trim().length > 0;
    if (hasPrevious) {
      addMessageMain('assistant', 'Baik, jawaban telah disambungkan ke lembar tugas.', false);
      writeSolutionToPaper(lastAssistantSolution, 'append');
    } else {
      addMessageMain('assistant', 'Baik, jawaban telah dituliskan ke lembar tugas.', false);
      writeSolutionToPaper(lastAssistantSolution, 'replace');
    }
    return;
  }

  const provider = aiProviderSelect.value;
  const model = ollamaModelSelect.value;
  const apiKey = getCurrentApiKey(provider);

  if ((provider === 'openrouter' || provider === 'groq') && !apiKey) {
    if (text) mainChatInput.value = text;
    if (currentImage) {
      pastedImageDataUrl = currentImage;
      if (chatPreviewThumbnail) chatPreviewThumbnail.src = currentImage;
      if (chatImagePreviewBar) chatImagePreviewBar.style.display = 'flex';
    }
    addMessageMain(
      'assistant',
      `**API Key ${provider === 'groq' ? 'Groq' : 'OpenRouter'} belum diisi.**\n\nSilakan ambil API Key gratis milik Anda sendiri lewat **Tutorial Ambil API Key Gratis** di sidebar kiri, lalu tempelkan ke kolom **API Key**.`,
      false
    );
    showToast('Masukkan API Key Anda terlebih dahulu di Sidebar Kiri.');
    setStatus('API Key belum diisi — lihat tutorial di sidebar kiri.');
    focusApiKeySetup(false);
    return;
  }

  let promptText = text;
  if (mainAttachedFileContent) {
    promptText = `[FILE SOAL/REFERENSI: ${mainAttachedFileName}]\n${mainAttachedFileContent}\n\n[INSTRUKSI USER]\n${text}`;
  } else if (text.toLowerCase().includes('editor')) {
    promptText = `[TEKS DI EDITOR SAAT INI]\n${hwTextInput.value}\n\n[INSTRUKSI USER]\n${text}`;
  } else if (currentImage && !text) {
    promptText = 'Tolong pecahkan dan selesaikan soal yang ada di foto ini secara lengkap dan jelas langkah demi langkah. Gunakan format matematika 2D (\\frac, x_{k+1}, x^2, dll) atau tabel bergaris jika metode iterasi.';
  }

  // Display user message in UI
  addMessageMain('user', text || 'Tolong pecahkan soal di foto ini.', false, currentImage);

  // Construct message payload for AI
  if (currentImage) {
    mainChatHistory.push({
      role: 'user',
      content: [
        { type: 'text', text: promptText },
        { type: 'image_url', image_url: { url: currentImage } }
      ]
    });
  } else {
    mainChatHistory.push({ role: 'user', content: promptText });
  }

  setStatus(`AI (${model}) sedang menganalisis & memecahkan soal…`);

  const result = await window.api.assistantChat(provider, model, mainChatHistory, apiKey);

  if (result.success) {
    addMessageMain('assistant', result.content, true);
    mainChatHistory.push({ role: 'assistant', content: result.content });
    setStatus('Soal selesai dipecahkan. Klik "Sambung di Bawahnya" atau "Jawaban Baru" untuk mencetaknya ke kertas.');
  } else {
    addMessageMain('assistant', `Error: ${result.error}`, false);
    setStatus('Gagal memanggil AI: ' + result.error);
  }
}

mainBtnSend.addEventListener('click', sendMessageMain);
mainChatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessageMain();
  }
});

$$('.quick-action-main').forEach((btn) => {
  btn.addEventListener('click', () => {
    const prompt = btn.dataset.prompt;
    mainChatInput.value = prompt;
    sendMessageMain();
  });
});

mainBtnClearChat.addEventListener('click', () => {
  mainChatHistory = [];
  mainChatMessages.innerHTML = '';
  showToast('Riwayat chat direset');
});

// =========================================================
// 7. INITIALIZATION ON STARTUP
// =========================================================
window.addEventListener('DOMContentLoaded', async () => {
  loadSavedPreferences();

  addMessageMain(
    'assistant',
    '**Selamat datang di WSPR Handwriting Studio**\n\n1. Atur Nama, Kelas, dan NPM (tersimpan otomatis).\n2. Format kertas default: **HVS Putih Polos** dengan tinta **Hitam**.\n3. Pilihan preset ukuran teks: **Small, Medium, Large**, atau **Custom**.\n4. Paste foto lembar soal (**Ctrl+V**) di tab ini, lalu pilih **"Sambung di Bawahnya"** untuk menyambungkan jawaban baru.',
    false
  );

  await refreshGlyphStorage();
  await generateHandwritingPreview();
});
