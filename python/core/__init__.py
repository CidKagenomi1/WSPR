"""
WSPR Handwriting Studio - Core Python Engine
"""

from .config import (
    ROOT_DIR,
    STORAGE_DIR,
    GLYPHS_DIR,
    OUTPUT_DIR,
    UPLOADS_DIR,
    MANIFEST_PATH,
    DEFAULT_CHAR_SEQUENCE,
    INK_COLORS
)

from .glyph_storage import (
    char_to_safe_filename,
    load_manifest,
    save_manifest,
    ensure_fallback_glyph,
    get_char_glyph,
    remap_glyph_char
)

from .scanner import (
    find_connected_bboxes,
    extract_glyph_rgba,
    create_numbered_grid_image,
    ask_ai_to_map_glyphs,
    process_scan_image
)

from .paper import generate_paper_page
from .doc_reader import extract_document_text

from .layout import (
    clean_math_syntax,
    tokenize_math,
    estimate_string_width,
    parse_document_blocks,
    apply_natural_typos,
    generate_realistic_typo
)

from .renderer import (
    tint_glyph,
    draw_natural_pen_stroke,
    render_simple_string,
    render_math_tokens,
    render_text_Line_on_paper,
    render_table_block,
    render_handwriting_document
)

from .pre_render_check import (
    LineWaveProfile,
    audit_and_enforce_wobble,
    create_line_wave_profile,
    wrap_cell_text,
    prepare_table_layout,
    inspect_and_prepare_document,
    verify_rendered_page_bounds
)

from .templates import (
    generate_scan_template,
    generate_sample_scan_sheet
)

__all__ = [
    "ROOT_DIR",
    "STORAGE_DIR",
    "GLYPHS_DIR",
    "OUTPUT_DIR",
    "UPLOADS_DIR",
    "MANIFEST_PATH",
    "DEFAULT_CHAR_SEQUENCE",
    "INK_COLORS",
    "char_to_safe_filename",
    "load_manifest",
    "save_manifest",
    "ensure_fallback_glyph",
    "get_char_glyph",
    "remap_glyph_char",
    "find_connected_bboxes",
    "extract_glyph_rgba",
    "create_numbered_grid_image",
    "ask_ai_to_map_glyphs",
    "process_scan_image",
    "generate_paper_page",
    "clean_math_syntax",
    "tokenize_math",
    "estimate_string_width",
    "parse_document_blocks",
    "apply_natural_typos",
    "generate_realistic_typo",
    "tint_glyph",
    "draw_natural_pen_stroke",
    "render_simple_string",
    "render_math_tokens",
    "render_text_Line_on_paper",
    "render_table_block",
    "render_handwriting_document",
    "LineWaveProfile",
    "audit_and_enforce_wobble",
    "create_line_wave_profile",
    "wrap_cell_text",
    "prepare_table_layout",
    "inspect_and_prepare_document",
    "verify_rendered_page_bounds",
    "generate_scan_template",
    "generate_sample_scan_sheet",
]
