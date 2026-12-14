import os
import json
import random
import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from .config import GLYPHS_DIR, MANIFEST_PATH


def char_to_safe_filename(ch: str) -> str:
    """Convert a single character into a safe filesystem identifier."""
    code = ord(ch)
    if ch.isalnum():
        prefix = f"upper_{ch}" if ch.isupper() else f"lower_{ch}"
        return f"{prefix}_{code}"
    return f"sym_{code}"


def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        try:
            with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"glyphs": {}, "updatedAt": ""}


def save_manifest(manifest: dict):
    manifest["updatedAt"] = datetime.datetime.now().isoformat()
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)


_FONT_CACHE = {}


def _font_has_glyph(font, ch: str) -> bool:
    """Checks whether `font` has a real non-missing glyph for character `ch`."""
    if not ch or ch.isspace():
        return True
    try:
        notdef = bytes(font.getmask("\uffff"))
        mask = bytes(font.getmask(ch))
        return len(mask) > 0 and mask != notdef
    except Exception:
        return False


def ensure_fallback_glyph(ch: str) -> Image.Image:
    """
    Creates an organic handwritten-looking glyph image on the fly if a character
    has not been scanned yet by the user, so rendering never fails or leaves blanks.
    """
    w, h = 64, 96
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Try common Windows handwriting-style fonts first, then Unicode math/symbol fonts
    font_candidates = [
        "C:/Windows/Fonts/segoepr.ttf",    # Segoe Print
        "C:/Windows/Fonts/inkfree.ttf",    # Ink Free
        "C:/Windows/Fonts/comic.ttf",      # Comic Sans MS
        "C:/Windows/Fonts/calibrii.ttf",   # Calibri Italic
        "C:/Windows/Fonts/seguisym.ttf",   # Segoe UI Symbol
        "C:/Windows/Fonts/cambria.ttc",    # Cambria Math/Serif
        "C:/Windows/Fonts/arial.ttf",
    ]
    font = None
    first_valid_font = None
    for fp in font_candidates:
        if os.path.exists(fp):
            try:
                if fp not in _FONT_CACHE:
                    _FONT_CACHE[fp] = ImageFont.truetype(fp, 58)
                candidate_font = _FONT_CACHE[fp]
                if first_valid_font is None:
                    first_valid_font = candidate_font
                if _font_has_glyph(candidate_font, ch):
                    font = candidate_font
                    break
            except Exception:
                pass
    if font is None:
        font = first_valid_font if first_valid_font is not None else ImageFont.load_default()

    bbox = draw.textbbox((0, 0), ch, font=font)
    tw = max(8, round(bbox[2] - bbox[0]))
    th = max(12, round(bbox[3] - bbox[1]))

    canvas = Image.new("RGBA", (tw + 16, th + 16), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(canvas)
    cdraw.text((8 - bbox[0], 8 - bbox[1]), ch, font=font, fill=(25, 28, 35, 245))
    return canvas


def get_char_glyph(ch: str, manifest: dict, cache: dict) -> Image.Image:
    """Retrieve a random scanned variant for character `ch`, or fallback synthetic glyph."""
    variants = manifest.get("glyphs", {}).get(ch, [])
    valid_variants = [v for v in variants if (GLYPHS_DIR / v["file"]).exists()]

    if valid_variants:
        chosen = random.choice(valid_variants)
        fpath = str(GLYPHS_DIR / chosen["file"])
        if fpath not in cache:
            cache[fpath] = Image.open(fpath).convert("RGBA")
        return cache[fpath]

    # Try case fallback if only lowercase or uppercase was scanned
    alt = ch.lower() if ch.isupper() else ch.upper()
    alt_variants = [v for v in manifest.get("glyphs", {}).get(alt, []) if (GLYPHS_DIR / v["file"]).exists()]
    if alt_variants:
        chosen = random.choice(alt_variants)
        fpath = str(GLYPHS_DIR / chosen["file"])
        if fpath not in cache:
            cache[fpath] = Image.open(fpath).convert("RGBA")
        return cache[fpath]

    # Fallback synthetic glyph
    cache_key = f"__synth_{ord(ch)}"
    if cache_key not in cache:
        cache[cache_key] = ensure_fallback_glyph(ch)
    return cache[cache_key]


def remap_glyph_char(old_char: str, filename: str, new_char: str) -> dict:
    """Reassign a stored glyph image file from old_char to new_char."""
    if not new_char or len(new_char) != 1:
        return {"success": False, "error": "Karakter baru harus berupa 1 huruf/simbol."}

    manifest = load_manifest()
    glyphs = manifest.get("glyphs", {})
    if old_char not in glyphs:
        return {"success": False, "error": f"Karakter '{old_char}' tidak ditemukan di storage."}

    target_entry = None
    remaining = []
    for item in glyphs[old_char]:
        if item.get("file") == filename and target_entry is None:
            target_entry = item
        else:
            remaining.append(item)

    if not target_entry:
        return {"success": False, "error": f"File '{filename}' tidak ditemukan."}

    if remaining:
        glyphs[old_char] = remaining
    else:
        del glyphs[old_char]

    glyphs.setdefault(new_char, []).append(target_entry)
    manifest["glyphs"] = glyphs
    save_manifest(manifest)
    return {"success": True, "oldChar": old_char, "newChar": new_char, "file": filename}
