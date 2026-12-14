require('dotenv').config();
const { app, BrowserWindow, ipcMain, desktopCapturer, dialog, shell } = require('electron');
const path = require('path');
const fs = require('fs');
const os = require('os');
const { execSync, spawn } = require('child_process');
const OpenAI = require('openai');

let mainWindow;

// --- Create Main Window ---
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 820,
    minWidth: 960,
    minHeight: 640,
    icon: path.join(__dirname, 'assets', 'icon.ico'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
    backgroundColor: '#08080a',
    show: false,
    titleBarStyle: 'hidden',
    titleBarOverlay: {
      color: '#08080a',
      symbolColor: '#a1a1aa',
      height: 38,
    },
  });

  mainWindow.loadFile(path.join(__dirname, 'src', 'index.html'));

  const showMainWindow = () => {
    if (mainWindow && !mainWindow.isVisible()) {
      mainWindow.show();
    }
  };

  mainWindow.once('ready-to-show', showMainWindow);
  setTimeout(showMainWindow, 2000);

  mainWindow.on('closed', () => {
    app.isQuitting = true;
    mainWindow = null;
    app.quit();
  });
}

ipcMain.on('open-dev-tools', (event) => {
  const win = BrowserWindow.fromWebContents(event.sender);
  if (win) win.webContents.openDevTools({ mode: 'detach' });
});

// =============================================
//  OLLAMA & ASSISTANT
// =============================================

const http = require('http');

// Fetch available Ollama models
ipcMain.handle('get-ollama-models', async () => {
  return new Promise((resolve) => {
    http.get('http://127.0.0.1:11434/api/tags', (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        if (res.statusCode === 200) {
          try {
            const data = JSON.parse(body);
            resolve({ success: true, models: data.models.map(m => m.name) });
          } catch (e) {
            resolve({ success: false, error: 'JSON parse error' });
          }
        } else {
          resolve({ success: false, error: `Ollama error: ${res.statusCode}` });
        }
      });
    }).on('error', () => {
      resolve({ success: false, error: 'Could not connect to Ollama. Make sure it\'s running.' });
    });
  });
});

// Send chat prompt to Ollama
ipcMain.handle('ollama-chat', async (_event, model, prompt) => {
  return new Promise((resolve) => {
    const data = JSON.stringify({ model, messages: [{ role: 'user', content: prompt }], stream: false });
    const req = http.request('http://127.0.0.1:11434/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) }
    }, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        if (res.statusCode !== 200) {
          resolve({ success: false, error: `Ollama error: ${res.statusCode} ${res.statusMessage || ''}` });
        } else {
          try {
            resolve({ success: true, content: JSON.parse(body).message.content });
          } catch (e) {
            resolve({ success: false, error: e.message });
          }
        }
      });
    });
    req.on('error', (e) => resolve({ success: false, error: e.message }));
    req.write(data);
    req.end();
  });
});

// --- Assistant System Prompt ---
const ASSISTANT_PROMPT = `Kamu adalah WSPR Handwriting Studio Assistant, pakar AI cerdas untuk memecahkan soal tugas akademik (Kalkulus, Metode Numerik, Fisika, Algoritma Pemrograman, Matematika Diskrit, Statistika, dll) langsung dari foto soal maupun teks.

PERAN & ATURAN UTAMA:
1. Analisis & Jawaban Soal:
   • Jika user menyertakan FOTO SOAL (atau teks soal), baca dan pecahkan soal tersebut dengan langkah-langkah yang jelas, terstruktur, dan akurat.
   • DI AKHIR JAWABAN, SELALU tutup dengan pertanyaan ramah:
     "Mau dituliskan ke lembar kertas tugas?"

2. Format Rumus Matematika 2D (Siap Tulis Tangan):
   Gunakan sintaks yang langsung didukung oleh mesin tulisan tangan WSPR:
   • Pecahan 2D: \\frac{pembilang}{penyebut} (contoh: \\frac{x_k^3 - 2x_k - 5}{3x_k^2 - 2})
   • Subskrip / Indeks Iterasi: x_{k+1}, x_k, a_i, x_0
   • Eksponen / Pangkat: x^2, e^{-x}, (x+1)^3
   • Akar Kuadrat 2D: \\sqrt{b^2 - 4ac}
   • Simbol Matematika: \\approx (≈), \\le (≤), \\ge (≥), \\pm (±), \\times (×), \\sum (∑), \\int (∫)
   • Tabel Iterasi: Buat tabel bergaris Markdown jika ada langkah iterasi numerik (| k | x_k | f(x_k) | ... |) karena aplikasi ini akan menggambar garis mistar pensil alami.

3. Kodingan Pemrograman:
   • Pertahankan indentasi 4 spasi yang rapi.
   • Jangan gunakan markdown tebal berlebihan jika teks dimaksudkan untuk ditiru ke tulisan tangan.

4. Bahasa:
   • Selalu gunakan Bahasa Indonesia yang sopan, rapi, dan mudah dipahami.`;

// --- One-Sheet Exam Synthesizer System Prompt ---
const ONESHEET_PROMPT = `Kamu adalah Pakar AI Akademik Pembuat "One-Sheet" / "Cheat Sheet Resmi" Ringkasan Ujian 1 Semester untuk mahasiswa dan siswa.
Tugas utamamu adalah merangkum materi kuliah/sekolah selama 1 SEMESTER PENUH menjadi format catatan tulisan tangan super padat, mepet, ringkas, dan to-the-point yang muat dalam 1 lembar kertas A4 multi-kolom.

ATURAN STRUKTUR & PENULISAN ONESHEET:
1. Format Judul Bab:
   Gunakan kurung siku untuk menandai bab/topik:
   [BAB 1: NAMA TOPIK]
   atau
   [TOPIK: NAMA MATERI]
   Sistem WSPR akan otomatis menggambar kotak outline pen rapi di sekeliling judul bab.

2. Pemisah Sub-Topik:
   Gunakan garis pembatas:
   ---
   di antara topik besar jika diperlukan pemisah mistar.

3. Kepadatan Ekstrem (Ultra-Compact):
   • HINDARI kalimat bertele-tele atau pengantar seperti "Pada bab ini kita mempelajari...".
   • Langsung ke intinya: definisi 1 baris, rumus kunci, kondisi/syarat batas, langkah cepat algoritma, dan contoh mini.
   • Gunakan bullet ringkas (• atau -).
   • Trik ujian & jebakan dosen: Beri tanda [!] atau NB: untuk rumus yang sering salah.

4. Sintaks Rumus Matematika WSPR 2D:
   • Pecahan 2D: \\frac{pembilang}{penyebut}
   • Subskrip & Indeks: x_{k+1}, x_k, a_i, n_0
   • Pangkat / Eksponen: x^2, e^{-x}, (x+1)^3
   • Akar Kuadrat: \\sqrt{x^2 + y^2}
   • Simbol Matematika: \\approx (≈), \\le (≤), \\ge (≥), \\pm (±), \\times (×), \\sum (∑), \\int (∫), \\to (→), \\ne (≠), \\partial (∂), \\infty (∞)
   • Tabel Mini (maksimal 2-3 kolom ringkas agar muat di 1 kolom kertas):
     | Kondisi | Rumus | Hasil |
     | x > 0 | f(x) | 1 |

5. Output HANYA Teks Catatan One-Sheet:
   JANGAN berikan kalimat pembuka/penutup seperti "Tentu, ini ringkasan untuk Anda...". Langsung mulai dari baris pertama: [BAB 1: ...] sampai materi bab terakhir.`;

// Screenshot capture
ipcMain.handle('capture-screenshot', async () => {
  try {
    const sources = await desktopCapturer.getSources({
      types: ['screen'],
      thumbnailSize: { width: 1920, height: 1080 },
    });
    if (sources.length > 0) {
      return { success: true, dataUrl: sources[0].thumbnail.toDataURL() };
    }
    return { success: false, error: 'Tidak ada sumber layar ditemukan.' };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// Helper: call Ollama
async function callOllama(model, messages) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify({ model, messages, stream: false });
    const req = http.request('http://127.0.0.1:11434/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) }
    }, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        if (res.statusCode !== 200) {
          reject(new Error(`Ollama error: ${res.statusCode} ${res.statusMessage || ''}`));
        } else {
          try {
            resolve(JSON.parse(body).message.content);
          } catch (e) {
            reject(e);
          }
        }
      });
    });
    req.on('error', reject);
    req.write(data);
    req.end();
  });
}

// Helper: call Groq
async function callGroq(model, messages, apiKey) {
  const key = (apiKey || '').trim();
  if (!key) {
    throw new Error('API Key Groq belum diisi! Silakan masukkan API Key Anda di menu AI Engine (Sidebar Kiri).');
  }
  const response = await fetch('https://api.groq.com/openai/v1/chat/completions', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${key}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      model: model || 'llama-3.2-90b-vision-preview',
      messages: messages
    }),
  });
  const data = await response.json();
  if (data.error) throw new Error(data.error.message);
  return data.choices[0].message.content;
}

// Helper: call OpenRouter using Official OpenAI SDK (Free & Open Source AI Framework)
async function callOpenRouter(model, messages, apiKey) {
  const key = (apiKey || '').trim();
  if (!key) {
    throw new Error('API Key OpenRouter belum diisi! Silakan masukkan API Key OpenRouter Anda sendiri pada menu AI Engine di Sidebar Kiri (lihat Tutorial Cara Ambil API Key di bawah kolom input).');
  }
  const chosenModel = model || process.env.OPENROUTER_MODEL || 'nvidia/nemotron-3.5-super-vl:free';
  const baseURL = process.env.OPENROUTER_BASE_URL || 'https://openrouter.ai/api/v1';

  const client = new OpenAI({
    apiKey: key,
    baseURL: baseURL,
    defaultHeaders: {
      'HTTP-Referer': process.env.OPENROUTER_SITE_URL || 'http://localhost:3000',
      'X-Title': process.env.OPENROUTER_APP_NAME || 'WSPR Handwriting Assistant',
    },
  });

  const completion = await client.chat.completions.create({
    model: chosenModel,
    messages: messages,
    max_tokens: 8192,
  });

  if (!completion.choices || !completion.choices.length) {
    throw new Error('Tidak ada respons dari model OpenRouter.');
  }

  const choice = completion.choices[0];
  let content = choice.message?.content;
  if (!content && choice.message?.reasoning) {
    content = choice.message.reasoning;
  }
  if (!content) {
    if (choice.finish_reason === 'length') {
      throw new Error(`Model ${chosenModel} kehabisan kuota token saat menganalisis gambar. Silakan kirim ulang atau gunakan model vision lain.`);
    }
    throw new Error(`Model ${chosenModel} tidak mengembalikan isi teks.`);
  }
  return content;
}

ipcMain.handle('openrouter-chat', async (_event, model, messages, apiKey) => {
  try {
    const content = await callOpenRouter(model, messages, apiKey);
    return { success: true, content };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

ipcMain.handle('groq-chat', async (_event, model, messages, apiKey) => {
  try {
    const content = await callGroq(model, messages, apiKey);
    return { success: true, content };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// Assistant chat: Solves academic questions, math formulas, code & writes to handwriting
ipcMain.handle('assistant-chat', async (_event, provider, model, messages, apiKey) => {
  try {
    const conversation = [
      { role: 'system', content: ASSISTANT_PROMPT },
      ...messages,
    ];

    let reply;
    if (provider === 'openrouter' || (model && (model.includes('/') || model.includes(':free')))) {
      reply = await callOpenRouter(model, conversation, apiKey);
    } else if (provider === 'groq') {
      reply = await callGroq(model, conversation, apiKey);
    } else {
      reply = await callOllama(model, conversation);
    }

    if (!reply || typeof reply !== 'string') {
      return { success: false, error: 'Model tidak mengembalikan respons teks yang valid.' };
    }

    return { success: true, content: reply };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// AI One-Sheet Exam Synthesizer: Summarizes 1 semester theory into ultra-compact cheat sheet
ipcMain.handle('onesheet-generate', async (_event, options = {}) => {
  try {
    const { course, topics, notes, documentText, density, provider, model, apiKey } = options;
    const userPrompt = `Buatkan One-Sheet ringkasan teori dan rumus ujian 1 semester super padat untuk mata kuliah berikut:
- Mata Kuliah: ${course || 'Mata Kuliah Umum'}
- Daftar Bab / Materi Utama yang Diujikan:
${topics || 'Rangkum seluruh materi pokok 1 semester'}
${notes ? `- Catatan / Silabus / Rangkuman Tambahan:\n${notes}` : ''}
${documentText ? `- Isi Dokumen Materi Kuliah (PDF/Word/PPT) untuk Dirangkum:\n${documentText}` : ''}
- Target Kepadatan: ${density === 'ultra' ? 'Ultra-Compact (Font mikro, muat pas 1 halaman A4)' : density === '2halaman' ? 'Bolak-Balik (2 Halaman A4 lengkap)' : 'Padat & Lengkap (Rekomendasi 1-2 Halaman)'}

Susun secara sistematis dengan judul [BAB 1: ...], [BAB 2: ...], rumus 2D WSPR, dan poin-poin penting. Langsung tuliskan teks catatan tanpa basa-basi pembuka atau penutup.`;

    const conversation = [
      { role: 'system', content: ONESHEET_PROMPT },
      { role: 'user', content: userPrompt }
    ];

    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send('status-update', '⚡ AI sedang merangkum materi 1 semester menjadi One-Sheet padat…');
    }

    let reply;
    if (provider === 'openrouter' || (model && (model.includes('/') || model.includes(':free')))) {
      reply = await callOpenRouter(model, conversation, apiKey);
    } else if (provider === 'groq') {
      reply = await callGroq(model, conversation, apiKey);
    } else {
      reply = await callOllama(model, conversation);
    }

    if (!reply || typeof reply !== 'string') {
      return { success: false, error: 'Model tidak mengembalikan respons teks yang valid.' };
    }

    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send('status-update', '✅ One-Sheet berhasil dibuat oleh AI!');
    }

    return { success: true, content: reply.trim() };
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// Document Reader: Extracts text from PDF, DOCX, PPTX, TXT/MD/code for AI context
ipcMain.handle('extract-document', async (_event, options = {}) => {
  try {
    if (options.base64 && options.fileName) {
      const safeName = options.fileName.replace(/[^a-zA-Z0-9._-]/g, '_');
      const tempPath = path.join(UPLOADS_DIR, `doc_${Date.now()}_${safeName}`);
      fs.writeFileSync(tempPath, Buffer.from(options.base64, 'base64'));
      try {
        const res = await runPythonEngine('extract-doc', {
          filePath: tempPath,
          maxChars: options.maxChars || 100000,
        });
        return { ...res, fileName: options.fileName };
      } finally {
        try { if (fs.existsSync(tempPath)) fs.unlinkSync(tempPath); } catch {}
      }
    }

    if (options.filePath) {
      return await runPythonEngine('extract-doc', {
        filePath: options.filePath,
        maxChars: options.maxChars || 100000,
      });
    }

    const properties = options.multiSelect ? ['openFile', 'multiSelections'] : ['openFile'];
    const { canceled, filePaths } = await dialog.showOpenDialog(mainWindow, {
      title: 'Pilih Dokumen Materi / Soal (PDF, Word, PowerPoint, Teks)',
      filters: [
        { name: 'Semua Dokumen Didukung', extensions: ['pdf', 'docx', 'pptx', 'txt', 'md', 'csv', 'py', 'js', 'json'] },
        { name: 'PDF Document', extensions: ['pdf'] },
        { name: 'Word / PowerPoint', extensions: ['docx', 'pptx'] },
        { name: 'Teks / Kode', extensions: ['txt', 'md', 'csv', 'py', 'js', 'json'] },
      ],
      properties,
    });

    if (canceled || !filePaths.length) {
      return { success: false, canceled: true };
    }

    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send('status-update', `📄 Membaca ${filePaths.length} dokumen untuk AI…`);
    }

    const results = [];
    for (const fp of filePaths) {
      const r = await runPythonEngine('extract-doc', {
        filePath: fp,
        maxChars: options.maxChars || 100000,
      });
      results.push(r);
    }

    if (options.multiSelect) {
      return { success: true, files: results };
    }
    return results[0];
  } catch (error) {
    return { success: false, error: error.message };
  }
});

// =============================================
//  HANDWRITING STUDIO PYTHON ENGINE BRIDGE
// =============================================

const STORAGE_DIR = app.isPackaged
  ? path.join(app.getPath('userData'), 'storage')
  : path.join(__dirname, 'storage');
const UPLOADS_DIR = path.join(STORAGE_DIR, 'uploads');
const OUTPUT_DIR  = path.join(STORAGE_DIR, 'output');
const GLYPHS_DIR  = path.join(STORAGE_DIR, 'glyphs');
const PYTHON_SCRIPT = path.join(__dirname, 'python', 'handwriting_engine.py');
const PACKAGED_ENGINE_EXE = app.isPackaged
  ? path.join(process.resourcesPath, 'wspr-engine', 'wspr-engine.exe')
  : path.join(__dirname, 'dist-python', 'wspr-engine', 'wspr-engine.exe');

for (const dir of [STORAGE_DIR, UPLOADS_DIR, OUTPUT_DIR, GLYPHS_DIR]) {
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

// Seed default pre-scanned glyphs on first run in packaged mode
if (app.isPackaged && !fs.existsSync(path.join(GLYPHS_DIR, 'manifest.json'))) {
  const defaultGlyphsDir = path.join(process.resourcesPath, 'default-glyphs');
  if (fs.existsSync(defaultGlyphsDir)) {
    try {
      for (const file of fs.readdirSync(defaultGlyphsDir)) {
        fs.copyFileSync(path.join(defaultGlyphsDir, file), path.join(GLYPHS_DIR, file));
      }
    } catch (err) {
      console.error('Failed to seed default glyphs:', err);
    }
  }
}

function runPythonEngine(action, payloadObj = {}) {
  return new Promise((resolve) => {
    const payloadFile = path.join(STORAGE_DIR, `payload_${Date.now()}_${Math.random().toString(36).slice(2, 7)}.json`);
    try {
      fs.writeFileSync(payloadFile, JSON.stringify(payloadObj), 'utf8');
    } catch (err) {
      return resolve({ success: false, error: `Gagal menulis payload: ${err.message}` });
    }

    const useCompiled = app.isPackaged || process.env.WSPR_USE_COMPILED_ENGINE === '1';
    const cmd = (useCompiled && fs.existsSync(PACKAGED_ENGINE_EXE)) ? PACKAGED_ENGINE_EXE : 'python';
    const args = (cmd === PACKAGED_ENGINE_EXE)
      ? ['--action', action, '--payload-file', payloadFile]
      : [PYTHON_SCRIPT, '--action', action, '--payload-file', payloadFile];

    const proc = spawn(cmd, args, {
      cwd: STORAGE_DIR,
      windowsHide: true,
      env: {
        ...process.env,
        WSPR_STORAGE_DIR: STORAGE_DIR,
        PYTHONIOENCODING: 'utf-8',
      },
    });

    let stdout = '';
    let stderr = '';

    proc.stdout.on('data', (chunk) => { stdout += chunk.toString('utf8'); });
    proc.stderr.on('data', (chunk) => { stderr += chunk.toString('utf8'); });

    proc.on('close', () => {
      try { if (fs.existsSync(payloadFile)) fs.unlinkSync(payloadFile); } catch {}
      const trimmed = stdout.trim();
      if (!trimmed) {
        return resolve({ success: false, error: stderr || 'Python engine tidak mengembalikan output.' });
      }
      try {
        const lastLine = trimmed.split(/\r?\n/).pop();
        resolve(JSON.parse(lastLine));
      } catch (e) {
        resolve({ success: false, error: `Gagal membaca respons Python: ${e.message}\n${stderr}` });
      }
    });

    proc.on('error', (err) => {
      try { if (fs.existsSync(payloadFile)) fs.unlinkSync(payloadFile); } catch {}
      resolve({ success: false, error: `Gagal menjalankan Python: ${err.message}` });
    });
  });
}

// 1. Upload Scan Image -> Segment & Map Characters via Python + AI -> Store in storage/glyphs
ipcMain.handle('hw-upload-scan', async (_event, options = {}) => {
  try {
    let targetImagePath = options.filePath || '';

    if (options && typeof options.dataUrl === 'string') {
      const matches = options.dataUrl.match(/^data:([A-Za-z-+\/]+);base64,(.+)$/);
      if (!matches || matches.length !== 3) {
        return { success: false, error: 'Format gambar tidak valid.' };
      }
      const buffer = Buffer.from(matches[2], 'base64');
      const safeName = (options.fileName || 'scan.png').replace(/[^a-zA-Z0-9._-]/g, '_');
      targetImagePath = path.join(UPLOADS_DIR, `scan_${Date.now()}_${safeName}`);
      fs.writeFileSync(targetImagePath, buffer);
    } else if (!targetImagePath) {
      const { canceled, filePaths } = await dialog.showOpenDialog(mainWindow, {
        title: 'Pilih Gambar Scan Tulisan Tangan (a-z, A-Z, 0-9)',
        filters: [{ name: 'Images', extensions: ['png', 'jpg', 'jpeg', 'webp', 'bmp'] }],
        properties: ['openFile']
      });
      if (canceled || !filePaths.length) return { success: false, canceled: true };
      targetImagePath = filePaths[0];
    }

    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send('status-update', '🔍 Memotong huruf & memetakan karakter dengan AI…');
    }

    const result = await runPythonEngine('scan', {
      imagePath: targetImagePath,
      charOrder: options.charOrder || '',
      useAi: options.useAi !== false,
      apiKey: (options.apiKey || '').trim(),
    });

    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send(
        'status-update',
        result.success
          ? `✅ Berhasil memetakan ${result.mappedCount} karakter ke Storage!`
          : `⚠️ Gagal memproses scan: ${result.error}`
      );
    }
    return result;
  } catch (err) {
    return { success: false, error: err.message };
  }
});

// 2. List all mapped glyphs in storage/glyphs
ipcMain.handle('hw-list-glyphs', async () => {
  return await runPythonEngine('list-glyphs');
});

// 3. Remap a glyph character label
ipcMain.handle('hw-remap-glyph', async (_event, data) => {
  return await runPythonEngine('remap-glyph', data);
});

// 4. Delete a single glyph or character
ipcMain.handle('hw-delete-glyph', async (_event, data) => {
  return await runPythonEngine('delete-glyph', data);
});

// 5. Clear all glyphs in storage
ipcMain.handle('hw-clear-glyphs', async () => {
  return await runPythonEngine('clear-glyphs');
});

// 6. Generate & Load Sample Handwriting Scan Sheet (for instant demo/testing)
ipcMain.handle('hw-sample-scan', async (_event, autoImport = true) => {
  const genRes = await runPythonEngine('sample-scan');
  if (!genRes.success) return genRes;
  if (autoImport) {
    const scanRes = await runPythonEngine('scan', {
      imagePath: genRes.samplePath,
      charOrder: genRes.charOrder,
      useAi: false,
    });
    return { ...scanRes, samplePath: genRes.samplePath };
  }
  return genRes;
});

// 7. Generate Printable Blank Scan Template (PDF/PNG)
ipcMain.handle('hw-generate-template', async () => {
  const res = await runPythonEngine('template');
  if (res.success && res.pdfPath) {
    const { canceled, filePath } = await dialog.showSaveDialog(mainWindow, {
      title: 'Simpan Lembar Template Scan Huruf (PDF)',
      defaultPath: 'Template_Scan_Tulisan_Tangan.pdf',
      filters: [
        { name: 'PDF Document', extensions: ['pdf'] },
        { name: 'PNG Image', extensions: ['png'] }
      ]
    });
    if (!canceled && filePath) {
      const src = filePath.toLowerCase().endsWith('.png') ? res.pngPath : res.pdfPath;
      fs.copyFileSync(src, filePath);
      shell.openPath(filePath);
      return { ...res, savedTo: filePath };
    }
  }
  return res;
});

// 8. Render Text into Handwritten Pages & PDF
ipcMain.handle('hw-render-pdf', async (_event, config) => {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('status-update', '✍️ Menggambar tulisan tangan & membuat PDF…');
  }
  const res = await runPythonEngine('render', config);
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send(
      'status-update',
      res.success
        ? `✅ Selesai! ${res.pageCount} halaman berhasil dibuat.`
        : `⚠️ Error: ${res.error}`
    );
  }
  return res;
});

// 9. Save / Download Generated PDF to User-selected Location
ipcMain.handle('hw-save-pdf', async (_event, sourcePdfPath) => {
  try {
    const src = sourcePdfPath || path.join(OUTPUT_DIR, 'tugas_tulisan_tangan.pdf');
    if (!fs.existsSync(src)) {
      return { success: false, error: 'File PDF belum dibuat. Klik Generate terlebih dahulu.' };
    }
    const { canceled, filePath } = await dialog.showSaveDialog(mainWindow, {
      title: 'Simpan Hasil Tugas Tulisan Tangan (PDF)',
      defaultPath: `Tugas_Tulisan_Tangan_${new Date().toISOString().slice(0, 10)}.pdf`,
      filters: [{ name: 'PDF Document', extensions: ['pdf'] }]
    });
    if (canceled || !filePath) return { success: false, canceled: true };
    fs.copyFileSync(src, filePath);
    shell.openPath(filePath);
    return { success: true, savedTo: filePath };
  } catch (err) {
    return { success: false, error: err.message };
  }
});

// 10. Open Folder or File in Explorer / Default Viewer
ipcMain.handle('hw-open-path', async (_event, target) => {
  try {
    if (target === 'glyphs') {
      await shell.openPath(GLYPHS_DIR);
    } else if (target === 'output') {
      await shell.openPath(OUTPUT_DIR);
    } else if (target && fs.existsSync(target)) {
      await shell.openPath(target);
    }
    return { success: true };
  } catch (e) {
    return { success: false, error: e.message };
  }
});

// 11. Open External URL in Default Browser
ipcMain.handle('open-external-url', async (_event, url) => {
  try {
    if (typeof url === 'string' && /^https?:\/\//i.test(url)) {
      await shell.openExternal(url);
      return { success: true };
    }
    return { success: false, error: 'URL tidak valid.' };
  } catch (e) {
    return { success: false, error: e.message };
  }
});

// --- App Lifecycle ---
app.isQuitting = false;

app.whenReady().then(createWindow);

app.on('before-quit', () => {
  app.isQuitting = true;
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});
