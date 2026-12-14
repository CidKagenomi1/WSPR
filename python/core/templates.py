import os
import random
from PIL import Image, ImageDraw, ImageFont

from .config import OUTPUT_DIR, DEFAULT_CHAR_SEQUENCE


def generate_scan_template() -> dict:
    """
    Generates a clean printable template image & PDF with grid boxes for
    a-z, A-Z, 0-9, and symbols so the user can write their handwriting neatly and scan it.
    """
    w, h = 1240, 1754
    img = Image.new("RGB", (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    try:
        title_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 28)
        sub_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18)
        label_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 16)
    except Exception:
        title_font = ImageFont.load_default()
        sub_font = ImageFont.load_default()
        label_font = ImageFont.load_default()

    draw.text((70, 50), "LEMBAR TEMPLATE SCAN TULISAN TANGAN (WSPR STUDIO)", fill=(20, 25, 35), font=title_font)
    draw.text(
        (70, 90),
        "Tulis setiap karakter di tengah area putih menggunakan pulpen hitam/biru tua, lalu foto/scan dan upload ke aplikasi.",
        fill=(90, 100, 115),
        font=sub_font
    )

    cols = 10
    box_w = 102
    box_h = 124
    start_x = 70
    start_y = 145
    gap_x = 8
    gap_y = 14

    for idx, ch in enumerate(DEFAULT_CHAR_SEQUENCE):
        r = idx // cols
        c = idx % cols
        x1 = start_x + c * (box_w + gap_x)
        y1 = start_y + r * (box_h + gap_y)
        x2 = x1 + box_w
        y2 = y1 + box_h

        # Faint guide label in top-left outside writing zone
        draw.text((x1 + 4, y1 - 15), f"{ch}", fill=(160, 170, 185), font=label_font)
        # Faint baseline inside box
        by = y1 + int(box_h * 0.72)
        draw.line([(x1 + 10, by), (x2 - 10, by)], fill=(235, 240, 246), width=1)

    png_out = OUTPUT_DIR / "template_scan_huruf.png"
    pdf_out = OUTPUT_DIR / "template_scan_huruf.pdf"
    img.save(png_out, format="PNG")
    img.save(pdf_out, format="PDF", resolution=150.0)

    return {
        "success": True,
        "pngPath": str(png_out),
        "pdfPath": str(pdf_out),
        "charOrder": DEFAULT_CHAR_SEQUENCE
    }


def generate_sample_scan_sheet() -> dict:
    """
    Generates a sample handwritten scan sheet image (a-z, A-Z, 0-9) so the user can
    immediately test the 'Upload Scan -> AI Read & Map -> Save to Storage' workflow,
    or use it as a visual reference for how to write their own sheet.
    """
    w, h = 1240, 1100
    img = Image.new("RGB", (w, h), (248, 247, 242))
    draw = ImageDraw.Draw(img)

    font_candidates = [
        "C:/Windows/Fonts/inkfree.ttf",
        "C:/Windows/Fonts/segoepr.ttf",
        "C:/Windows/Fonts/comic.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    font = None
    for fp in font_candidates:
        if os.path.exists(fp):
            try:
                font = ImageFont.truetype(fp, 54)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()

    sample_seq = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    cols = 10
    cell_w = 106
    cell_h = 120
    start_x = 90
    start_y = 90

    for idx, ch in enumerate(sample_seq):
        r = idx // cols
        c = idx % cols
        cx = start_x + c * cell_w + random.randint(-4, 4)
        cy = start_y + r * cell_h + random.randint(-4, 4)
        draw.text((cx, cy), ch, fill=(24, 30, 48), font=font)

    sample_path = OUTPUT_DIR / "contoh_scan_tulisan_tangan.png"
    img.save(sample_path, format="PNG")
    return {
        "success": True,
        "samplePath": str(sample_path),
        "charOrder": sample_seq
    }
