from pathlib import Path

MAX_EXTRACTED_CHARS = 100000


def _read_pdf(path: Path) -> tuple[str, int]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages_text = []
    for idx, page in enumerate(reader.pages):
        txt = (page.extract_text() or "").strip()
        if txt:
            pages_text.append(f"--- Halaman {idx + 1} ---\n{txt}")
    return "\n\n".join(pages_text), len(reader.pages)


def _read_docx(path: Path) -> tuple[str, int]:
    from docx import Document

    doc = Document(str(path))
    parts = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if t:
            parts.append(t)

    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip().replace("\n", " ") for c in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))

    return "\n".join(parts), max(1, len(doc.paragraphs))


def _read_pptx(path: Path) -> tuple[str, int]:
    from pptx import Presentation

    prs = Presentation(str(path))
    slides_text = []
    for idx, slide in enumerate(prs.slides):
        items = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                t = shape.text_frame.text.strip()
                if t:
                    items.append(t)
            if shape.has_table:
                for row in shape.table.rows:
                    cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                    if any(cells):
                        items.append(" | ".join(cells))
        if items:
            slides_text.append(f"--- Slide {idx + 1} ---\n" + "\n".join(items))

    return "\n\n".join(slides_text), len(prs.slides)


def _read_plain_text(path: Path) -> tuple[str, int]:
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        content = path.read_text(encoding="latin-1", errors="replace")
    return content, max(1, len(content.splitlines()))


def extract_document_text(file_path: str, max_chars: int = MAX_EXTRACTED_CHARS) -> dict:
    """
    Extracts readable text from PDF, DOCX, PPTX, or plain text/code files
    so it can be sent cleanly to the AI assistant or One-Sheet generator.
    """
    if not file_path:
        return {"success": False, "error": "Path dokumen kosong."}

    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return {"success": False, "error": f"File tidak ditemukan: {path.name}"}

    ext = path.suffix.lower()
    try:
        if ext == ".pdf":
            text, unit_count = _read_pdf(path)
            unit_label = "halaman"
        elif ext == ".docx":
            text, unit_count = _read_docx(path)
            unit_label = "paragraf"
        elif ext == ".pptx":
            text, unit_count = _read_pptx(path)
            unit_label = "slide"
        elif ext in {".doc", ".ppt"}:
            return {
                "success": False,
                "error": f"Format lama ({ext}) belum didukung langsung. Silakan simpan ulang sebagai .{ext[1:]}x atau .pdf terlebih dahulu."
            }
        else:
            text, unit_count = _read_plain_text(path)
            unit_label = "baris"

        cleaned = text.strip()
        if not cleaned:
            if ext == ".pdf":
                return {
                    "success": False,
                    "error": f"File '{path.name}' tidak memiliki teks yang bisa dibaca (kemungkinan PDF hasil scan gambar). Gunakan PDF berbasis teks atau tempel screenshot halamannya di tab AI Solver."
                }
            return {"success": False, "error": f"Dokumen '{path.name}' kosong atau tidak berisi teks."}

        truncated = False
        if len(cleaned) > max_chars:
            cleaned = cleaned[:max_chars] + "\n\n[... Isi dokumen dipotong karena terlalu panjang ...]"
            truncated = True

        return {
            "success": True,
            "fileName": path.name,
            "ext": ext,
            "unitCount": unit_count,
            "unitLabel": unit_label,
            "charCount": len(cleaned),
            "truncated": truncated,
            "text": cleaned,
        }
    except Exception as e:
        return {"success": False, "error": f"Gagal membaca '{path.name}': {e}"}
