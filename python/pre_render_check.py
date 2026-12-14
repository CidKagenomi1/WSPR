import io
import os
import sys
import json
import argparse
from pathlib import Path

# Ensure module path resolution works from any working directory
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from core.config import OUTPUT_DIR
from core.glyph_storage import load_manifest
from core.paper import generate_paper_page
from core.layout import clean_math_syntax, parse_document_blocks
from core.pre_render_check import inspect_and_prepare_document


UTS_SAMPLE_TEXT = r"""$$s_k = T(r_k) = \text{round}\left( (L-1) \sum_{j=0}^{k} p_r(r_j) \right) = \text{round}\left( 7 \sum_{j=0}^{k} \frac{n_j}{N} \right)$$

| $r_k$ | $n_k$ | $p_r(r_k) = \frac{n_k}{16}$ | $\sum p_r$ (Kumulatif) | $s_k = \text{round}(7 \times \text{Kumulatif})$ |
|:---:|:---:|:---:|:---:|:---:|
| 0 | 0 | $\frac{0}{16} = 0$ | $0$ | $7 \times 0 = \mathbf{0}$ |
| 1 | 4 | $\frac{4}{16} = 0.25$ | $0.25$ | $7 \times 0.25 = 1.75 \approx \mathbf{2}$ |
| 2 | 8 | $\frac{8}{16} = 0.50$ | $0.75$ | $7 \times 0.75 = 5.25 \approx \mathbf{5}$ |
| 3 | 4 | $\frac{4}{16} = 0.25$ | $1.00$ | $7 \times 1.00 = \mathbf{7}$ |
| 4 | 0 | $0$ | $1.00$ | $7$ |
| 5 | 0 | $0$ | $1.00$ | $7$ |
| 6 | 0 | $0$ | $1.00$ | $7$ |
| 7 | 0 | $0$ | $1.00$ | $7$ |

Hasil Mapping Intensitas:
- Intensitas asli $0 \rightarrow$ baru $0$
- Intensitas asli $1 \rightarrow$ baru $2$
- Intensitas asli $2 \rightarrow$ baru $5$
- Intensitas asli $3 \rightarrow$ baru $7$

---

2. Soal 3 & 5: Filter Rata-Rata (Mean Filter) pada Neighborhood A

Diberikan Neighborhood A ($I_A$) dan Mean Kernel ($H_m$):

$$I_A = \begin{bmatrix} 20 & 21 & 20 \\ 19 & 255 & 22 \\ 20 & 18 & 21 \end{bmatrix}, \quad H_m = \frac{1}{9}\begin{bmatrix} 1 & 1 & 1 \\ 1 & 1 & 1 \\ 1 & 1 & 1 \end{bmatrix}$$

Filter rata-rata menghitung nilai tengah (mean) dari semua piksel dalam jendela $3\times3$."""


def run_pre_render_check(config: dict) -> dict:
    """
    Runs a full pre-render audit on document text and layout settings before final rendering:
    - Checks LaTeX/math sanitization for stray delimiters or unparsed tokens
    - Audits line baseline waviness ('bengkok-bengkok') metrics and enforces minimum wobble
    - Verifies table column widths, cell wrapping, and multi-page splitting so no table is cut off
    """
    text = (config.get("text") or "").strip()
    if not text:
        return {"success": False, "passed": False, "error": "Teks masih kosong."}

    is_onesheet = bool(config.get("isOneSheet") or config.get("layoutMode") == "onesheet")
    paper_type = config.get("paperType", "plain")
    jitter = float(config.get("jitter", 0.6 if is_onesheet else 1.0))

    page_w, page_h = 1240, 1754
    if is_onesheet:
        col_count = max(1, min(4, int(config.get("columns", 3))))
        char_size = int(config.get("fontSize", 18))
        line_spacing = int(config.get("lineSpacing", 24))
        show_compact_header = bool(config.get("showCompactHeader", True))
        margin_left = int(config.get("marginLeft", 36))
        margin_right = int(config.get("marginRight", 36))
        margin_bottom = int(config.get("marginBottom", 38))
        margin_top = int(config.get("marginTop", 82 if show_compact_header else 38))
        col_gap = 16 if col_count == 4 else (20 if col_count == 3 else 26)
        usable_w = int((page_w - margin_left - margin_right - (col_count - 1) * col_gap) / col_count)
        content_max_w = max(40, usable_w - 4)
    else:
        char_size = int(config.get("fontSize", 38))
        line_spacing = int(config.get("lineSpacing", 46))
        margin_left = int(config.get("marginLeft", 145))
        margin_right = int(config.get("marginRight", 75))
        margin_bottom = int(config.get("marginBottom", 95))
        margin_top = int(config.get("marginTop", 180))
        usable_w = page_w - margin_left - margin_right
        content_max_w = max(80, usable_w - 28)

    manifest = load_manifest()
    glyph_cache = {}
    cleaned = clean_math_syntax(text)
    stray_dollars = cleaned.count("$")

    blocks = parse_document_blocks(text, usable_w, char_size, manifest, glyph_cache)
    _, sample_baselines = generate_paper_page(
        paper_type=paper_type,
        width=page_w,
        height=page_h,
        line_spacing=line_spacing,
        margin_left=margin_left,
        margin_top=margin_top,
        margin_bottom=margin_bottom,
        page_num=1,
    )
    lines_per_page = max(1, len(sample_baselines))

    prepared_blocks, report = inspect_and_prepare_document(
        blocks=blocks,
        usable_w=usable_w,
        content_max_w=content_max_w,
        char_size=char_size,
        line_spacing=line_spacing,
        lines_per_page=lines_per_page,
        jitter=jitter,
        paper_type=paper_type,
        manifest=manifest,
        glyph_cache=glyph_cache,
        is_onesheet=is_onesheet,
    )

    warnings = []
    if stray_dollars > 0:
        warnings.append(f"Terdeteksi {stray_dollars} tanda '$' sisa setelah sanitasi LaTeX.")
    if not report["allTablesFitWidth"]:
        warnings.append("Ada tabel yang masih melebihi batas lebar halaman.")
    if jitter <= 0.1:
        warnings.append("Jitter <= 0.1 sehingga tulisan akan tampak rata/lurus.")

    report["success"] = True
    report["mode"] = "onesheet" if is_onesheet else "regular"
    report["paperType"] = paper_type
    report["fontSize"] = char_size
    report["lineSpacing"] = line_spacing
    report["jitter"] = jitter
    report["usableWidth"] = usable_w
    report["contentMaxWidth"] = content_max_w
    report["linesPerPage"] = lines_per_page
    report["totalBlocks"] = len(prepared_blocks)
    report["strayDollars"] = stray_dollars
    report["warnings"] = warnings
    return report


def _format_human_report(rep: dict) -> str:
    if not rep.get("success"):
        return f"[PRE-RENDER CHECK GAGAL] {rep.get('error', 'Unknown error')}"

    lines = [
        "=== WSPR PRE-RENDER CHECK ===",
        f"Status         : {'PASS' if rep.get('passed') else 'FAIL'}",
        f"Mode / Kertas  : {rep.get('mode')} / {rep.get('paperType')} (font={rep.get('fontSize')}px, spasi={rep.get('lineSpacing')}px, jitter={rep.get('jitter')})",
        f"Area Konten    : maxWidth={rep.get('contentMaxWidth')}px, linesPerPage={rep.get('linesPerPage')}, totalBlocks={rep.get('totalBlocks')}",
        f"Wave Check     : {rep.get('linesChecked')} baris diperiksa | minSpan={rep.get('minWaveSpanPx')}px | avgSpan={rep.get('avgWaveSpanPx')}px | avgStd={rep.get('avgWaveStdPx')}px | enforced={rep.get('wobbleEnforcedLines')}",
        f"Table Check    : {rep.get('tablesChecked')} tabel diperiksa | split={rep.get('tablesSplit')} | allFitWidth={rep.get('allTablesFitWidth')}",
    ]
    for i, tbl in enumerate(rep.get("tables", []), start=1):
        lines.append(
            f"  - Tabel {i}: {tbl['rows']}x{tbl['cols']} | width={tbl['tableWidth']}/{tbl['maxWidth']}px | font={tbl['tableFontSize']}px | wrappedCells={tbl['wrappedCells']} | fit={tbl['fitsWidth']}"
        )
    if rep.get("warnings"):
        lines.append("Warnings:")
        for w in rep["warnings"]:
            lines.append(f"  ! {w}")
    return "\n".join(lines)


def main():
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if isinstance(sys.stderr, io.TextIOWrapper):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="WSPR Pre-Render Check Inspector")
    parser.add_argument("--text", type=str, default="", help="Raw document text to inspect")
    parser.add_argument("--text-file", type=str, default="", help="Path to UTF-8 text file to inspect")
    parser.add_argument("--payload-file", type=str, default="", help="Path to JSON render payload")
    parser.add_argument("--sample", action="store_true", help="Inspect the built-in UTS Pengolahan Citra sample")
    parser.add_argument("--paper", type=str, default="plain")
    parser.add_argument("--font-size", type=int, default=38)
    parser.add_argument("--line-spacing", type=int, default=46)
    parser.add_argument("--jitter", type=float, default=1.0)
    parser.add_argument("--onesheet", action="store_true")
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--json", action="store_true", help="Output JSON instead of text summary")
    args = parser.parse_args()

    if args.payload_file and os.path.exists(args.payload_file):
        with open(args.payload_file, "r", encoding="utf-8") as f:
            config = json.load(f)
    else:
        if args.text_file and os.path.exists(args.text_file):
            with open(args.text_file, "r", encoding="utf-8") as f:
                text = f.read()
        elif args.text:
            text = args.text
        else:
            text = UTS_SAMPLE_TEXT

        config = {
            "text": text,
            "paperType": args.paper,
            "fontSize": args.font_size,
            "lineSpacing": args.line_spacing,
            "jitter": args.jitter,
            "isOneSheet": args.onesheet,
            "columns": args.columns,
        }

    report = run_pre_render_check(config)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(_format_human_report(report))

    if not report.get("passed"):
        sys.exit(1)


if __name__ == "__main__":
    main()
