const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  // LLM Providers (OpenRouter, Groq, Ollama)
  getOllamaModels: () => ipcRenderer.invoke('get-ollama-models'),
  ollamaChat: (model, prompt) => ipcRenderer.invoke('ollama-chat', model, prompt),
  groqChat: (model, messages, apiKey) => ipcRenderer.invoke('groq-chat', model, messages, apiKey),
  openRouterChat: (model, messages, apiKey) => ipcRenderer.invoke('openrouter-chat', model, messages, apiKey),

  // Assistant Chat (Soal & Tugas Solver)
  assistantChat: (provider, model, messages, apiKey) => ipcRenderer.invoke('assistant-chat', provider, model, messages, apiKey),
  onesheetGenerate: (options) => ipcRenderer.invoke('onesheet-generate', options),
  extractDocument: (options) => ipcRenderer.invoke('extract-document', options),

  // Screenshot capture
  captureScreenshot: () => ipcRenderer.invoke('capture-screenshot'),

  // Listen for status updates from main process
  onStatusUpdate: (callback) => {
    ipcRenderer.on('status-update', (_event, message) => callback(message));
  },

  // Open DevTools
  openDevTools: () => ipcRenderer.send('open-dev-tools'),

  // Open external URL in user's default browser
  openExternalUrl: (url) => ipcRenderer.invoke('open-external-url', url),

  // Handwriting Studio (Python Engine + AI Mapping + PDF Export)
  hwUploadScan: (options) => ipcRenderer.invoke('hw-upload-scan', options),
  hwListGlyphs: () => ipcRenderer.invoke('hw-list-glyphs'),
  hwRemapGlyph: (data) => ipcRenderer.invoke('hw-remap-glyph', data),
  hwDeleteGlyph: (data) => ipcRenderer.invoke('hw-delete-glyph', data),
  hwClearGlyphs: () => ipcRenderer.invoke('hw-clear-glyphs'),
  hwSampleScan: (autoImport) => ipcRenderer.invoke('hw-sample-scan', autoImport),
  hwGenerateTemplate: () => ipcRenderer.invoke('hw-generate-template'),
  hwRenderPdf: (config) => ipcRenderer.invoke('hw-render-pdf', config),
  hwSavePdf: (sourcePdfPath) => ipcRenderer.invoke('hw-save-pdf', sourcePdfPath),
  hwOpenPath: (target) => ipcRenderer.invoke('hw-open-path', target),
});
