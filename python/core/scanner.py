import os
import json
import math
import base64
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageFilter

from .config import GLYPHS_DIR, DEFAULT_CHAR_SEQUENCE
from .glyph_storage import char_to_safe_filename, load_manifest, save_manifest


def find_connected_bboxes(binary_mask: np.ndarray, min_area: int = 25):
    """
    Pure NumPy connected-components / bounding-box finder + nearby dot merger (for 'i', 'j', '!', '?').
    binary_mask: 2D boolean array where True = ink pixel.
    """
    h, w = binary_mask.shape
    visited = np.zeros((h, w), dtype=bool)
    raw_boxes = []

    # Fast row/col scan
    ys, xs = np.where(binary_mask)
    for raw_y, raw_x in zip(ys, xs):
        start_y, start_x = int(raw_y), int(raw_x)
        if visited[start_y, start_x]:
            continue
        # BFS flood fill
        queue = [(start_y, start_x)]
        visited[start_y, start_x] = True
        min_x = max_x = start_x
        min_y = max_y = start_y
        count = 0

        idx = 0
        while idx < len(queue):
            cy, cx = queue[idx]
            idx += 1
            count += 1
            if cx < min_x: min_x = cx
            if cx > max_x: max_x = cx
            if cy < min_y: min_y = cy
            if cy > max_y: max_y = cy

            # 8-connectivity neighbors
            for ny in range(max(0, cy - 1), min(h, cy + 2)):
                for nx in range(max(0, cx - 1), min(w, cx + 2)):
                    if binary_mask[ny, nx] and not visited[ny, nx]:
                        visited[ny, nx] = True
                        queue.append((ny, nx))

        bw = max_x - min_x + 1
        bh = max_y - min_y + 1
        if count >= 3 and bw >= 2 and bh >= 2:
            # Ignore huge border lines (like table borders > 45% of image width/height)
            if bw < w * 0.45 and bh < h * 0.45:
                raw_boxes.append([min_x, min_y, max_x, max_y, count])

    if not raw_boxes:
        return []

    # Merge vertically aligned small dots (like the dot on 'i', 'j', '!', '?') with the stem below/above
    merged = True
    while merged:
        merged = False
        new_boxes = []
        used = [False] * len(raw_boxes)
        for i in range(len(raw_boxes)):
            if used[i]:
                continue
            bx1, by1, bx2, by2, area1 = raw_boxes[i]
            bw1 = bx2 - bx1 + 1
            bh1 = by2 - by1 + 1
            cx1 = (bx1 + bx2) / 2.0

            for j in range(i + 1, len(raw_boxes)):
                if used[j]:
                    continue
                ox1, oy1, ox2, oy2, area2 = raw_boxes[j]
                bw2 = ox2 - ox1 + 1
                bh2 = oy2 - oy1 + 1
                cx2 = (ox1 + ox2) / 2.0

                # Horizontal overlap or very close centers
                horiz_close = abs(cx1 - cx2) <= max(bw1, bw2) * 0.85
                # Vertical gap is small (e.g. dot above stem)
                vert_gap = max(0, max(by1, oy1) - min(by2, oy2))
                max_h = max(bh1, bh2)

                if horiz_close and vert_gap <= max_h * 0.85:
                    bx1 = min(bx1, ox1)
                    by1 = min(by1, oy1)
                    bx2 = max(bx2, ox2)
                    by2 = max(by2, oy2)
                    area1 += area2
                    used[j] = True
                    merged = True

            new_boxes.append([bx1, by1, bx2, by2, area1])
        raw_boxes = new_boxes

    # Filter out remaining tiny noise specks after dot merging
    raw_boxes = [
        b for b in raw_boxes
        if b[4] >= min_area and (b[2] - b[0] + 1) >= 3 and (b[3] - b[1] + 1) >= 5
    ]
    if not raw_boxes:
        return []

    # Sort boxes into rows (top to bottom), and within each row left to right
    raw_boxes.sort(key=lambda b: (b[1] + b[3]) / 2.0)
    heights = [b[3] - b[1] + 1 for b in raw_boxes]
    median_h = float(np.median(heights)) if heights else 30.0
    row_threshold = max(15.0, median_h * 0.7)

    rows = []
    for box in raw_boxes:
        cy = (box[1] + box[3]) / 2.0
        placed = False
        for row in rows:
            if abs(cy - row["mean_y"]) <= row_threshold:
                row["boxes"].append(box)
                row["mean_y"] = float(np.mean([(b[1] + b[3]) / 2.0 for b in row["boxes"]]))
                placed = True
                break
        if not placed:
            rows.append({"mean_y": cy, "boxes": [box]})

    rows.sort(key=lambda r: r["mean_y"])
    sorted_boxes = []
    for row in rows:
        row["boxes"].sort(key=lambda b: b[0])
        sorted_boxes.extend(row["boxes"])

    return sorted_boxes


def extract_glyph_rgba(gray_arr: np.ndarray, ink_mask: np.ndarray, box: list, target_height: int = 96) -> Image.Image:
    """
    Crop a character from the grayscale array and create a clean transparent RGBA image
    where dark ink strokes have smooth alpha and dark charcoal color.
    """
    x1, y1, x2, y2, _ = box
    pad = 3
    h, w = gray_arr.shape
    x1 = max(0, x1 - pad)
    y1 = max(0, y1 - pad)
    x2 = min(w - 1, x2 + pad)
    y2 = min(h - 1, y2 + pad)

    sub_gray = gray_arr[y1:y2 + 1, x1:x2 + 1].astype(np.float32)
    sub_mask = ink_mask[y1:y2 + 1, x1:x2 + 1]

    # Estimate local paper background brightness
    bg_val = float(np.percentile(sub_gray, 90)) if sub_gray.size > 0 else 240.0
    bg_val = max(bg_val, 140.0)

    # Calculate stroke darkness -> alpha (0 = transparent paper, 255 = solid ink)
    alpha = np.clip((bg_val - sub_gray) / (bg_val * 0.65) * 255.0, 0, 255)
    alpha = np.where(sub_mask, np.maximum(alpha, 90), alpha * 0.25)
    alpha = np.where(alpha < 35, 0, alpha).astype(np.uint8)

    ch_h, ch_w = alpha.shape
    rgba = np.zeros((ch_h, ch_w, 4), dtype=np.uint8)
    # Neutral dark ink base (will be tinted at render time)
    rgba[..., 0] = 25
    rgba[..., 1] = 28
    rgba[..., 2] = 35
    rgba[..., 3] = alpha

    pil_img = Image.fromarray(rgba, mode="RGBA")
    # Smooth edges slightly
    scale = target_height / max(ch_h, 1)
    new_w = max(8, round(ch_w * scale))
    new_h = max(8, round(ch_h * scale))
    pil_img = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    return pil_img


def create_numbered_grid_image(glyph_images: list) -> str:
    """
    Create a single composite grid image with index numbers (#0, #1, ...)
    so the AI Vision model can read all extracted characters in a single API call!
    Returns base64 data URL.
    """
    count = len(glyph_images)
    cols = min(10, max(1, count))
    rows = math.ceil(count / cols)
    cell_w, cell_h = 84, 96

    grid_img = Image.new("RGB", (cols * cell_w + 20, rows * cell_h + 20), (255, 255, 255))
    draw = ImageDraw.Draw(grid_img)

    for idx, g_img in enumerate(glyph_images):
        r = idx // cols
        c = idx % cols
        cx = 10 + c * cell_w
        cy = 10 + r * cell_h

        # Draw cell border
        draw.rectangle([cx + 2, cy + 2, cx + cell_w - 2, cy + cell_h - 2], outline=(210, 215, 225), width=1)
        # Draw index label at top-left
        draw.text((cx + 5, cy + 4), f"#{idx}", fill=(200, 50, 50))

        # Paste glyph centered in cell
        thumb = g_img.copy()
        thumb.thumbnail((cell_w - 16, cell_h - 28), Image.Resampling.LANCZOS)
        px = cx + (cell_w - thumb.width) // 2
        py = cy + 22 + (cell_h - 26 - thumb.height) // 2
        grid_img.paste(thumb, (px, py), thumb)

    buf = BytesIO()
    grid_img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def ask_ai_to_map_glyphs(grid_data_url: str, total_count: int, expected_order: str, api_key: str = "") -> dict:
    """
    Call OpenRouter Vision model (or fallback nicely) to identify each numbered glyph cell (#0 .. #N).
    """
    api_key = (api_key or "").strip()
    if not api_key or api_key.startswith("sk-or-v1-xxxx"):
        return {}

    try:
        from openai import OpenAI
        from openai.types.chat import ChatCompletion
        client = OpenAI(
            base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            api_key=api_key,
        )

        vision_models = [
            os.getenv("MODEL_VISION", "google/gemini-2.0-flash-exp:free"),
            "google/gemini-2.0-flash-001",
            "meta-llama/llama-3.2-11b-vision-instruct:free",
        ]

        prompt = (
            f"Gambar ini berisi {total_count} kotak karakter tulisan tangan yang diberi nomor #0 sampai #{total_count - 1}.\n"
            f"Urutan karakter yang diharapkan kurang lebih mengikuti: {expected_order}\n"
            "Tugasmu: Baca setiap kotak nomor #0, #1, dst. dan petakan ke karakter huruf/angka/simbol tunggal yang sesuai.\n"
            "Balas HANYA dengan format JSON murni seperti contoh ini tanpa markdown:\n"
            '{"0": "a", "1": "b", "2": "c"}'
        )

        for model_name in vision_models:
            try:
                resp = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": grid_data_url}},
                            ],
                        }
                    ],
                    stream=False,
                    timeout=25,
                )
                if not isinstance(resp, ChatCompletion) or not resp.choices:
                    continue
                content = resp.choices[0].message.content or ""
                # Extract JSON block
                start = content.find("{")
                end = content.rfind("}")
                if start != -1 and end != -1 and end > start:
                    parsed = json.loads(content[start:end + 1])
                    if isinstance(parsed, dict) and len(parsed) > 0:
                        return parsed
            except Exception:
                continue
    except Exception:
        pass

    return {}


def process_scan_image(image_path: str, char_order: str | None = None, use_ai: bool = True, api_key: str = "") -> dict:
    """
    Full pipeline:
    1. Load scanned image
    2. Threshold & segment characters
    3. Ask AI Vision (if enabled) + sequence mapping
    4. Save each character into storage/glyphs/ and update manifest.json
    """
    img_path = Path(image_path)
    if not img_path.exists():
        return {"success": False, "error": f"File tidak ditemukan: {image_path}"}

    seq = char_order.strip() if char_order and char_order.strip() else DEFAULT_CHAR_SEQUENCE

    pil_orig = Image.open(img_path).convert("RGB")
    # Resize if overly huge (> 2400px) for fast processing
    max_dim = 2200
    if max(pil_orig.width, pil_orig.height) > max_dim:
        pil_orig.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)

    gray_img = ImageOps.grayscale(pil_orig)
    gray_arr = np.array(gray_img, dtype=np.float32)

    # Adaptive local threshold using blurred background comparison
    blurred = gray_img.filter(ImageFilter.BoxBlur(radius=25))
    blur_arr = np.array(blurred, dtype=np.float32)

    # Pixel is ink if it is significantly darker than its local paper neighborhood
    diff = blur_arr - gray_arr
    threshold = max(18.0, float(np.percentile(diff, 88)) * 0.55)
    ink_mask = (diff > threshold) & (gray_arr < 215)

    min_area = max(16, int((pil_orig.width * pil_orig.height) / 45000))
    boxes = find_connected_bboxes(ink_mask, min_area=min_area)

    if not boxes:
        return {
            "success": False,
            "error": "Tidak ada goresan huruf yang terdeteksi. Pastikan foto/scan cukup jelas dan kontras."
        }

    glyph_imgs = [extract_glyph_rgba(gray_arr, ink_mask, b) for b in boxes]

    # Ask AI Vision to map if requested
    ai_mapping = {}
    if use_ai:
        grid_url = create_numbered_grid_image(glyph_imgs)
        ai_mapping = ask_ai_to_map_glyphs(grid_url, len(glyph_imgs), seq, api_key=api_key)

    manifest = load_manifest()
    if "glyphs" not in manifest:
        manifest["glyphs"] = {}

    mapped_results = []
    for idx, g_img in enumerate(glyph_imgs):
        # Determine character label from AI mapping or fallback to sequence order
        ch = ai_mapping.get(str(idx))
        if not ch or not isinstance(ch, str) or len(ch) != 1:
            if idx < len(seq):
                ch = seq[idx]
            else:
                continue

        safe_id = char_to_safe_filename(ch)
        existing_list = manifest["glyphs"].get(ch, [])
        variant_num = len(existing_list) + 1
        filename = f"{safe_id}_v{variant_num}.png"
        out_path = GLYPHS_DIR / filename
        g_img.save(out_path, format="PNG")

        entry = {
            "file": filename,
            "width": g_img.width,
            "height": g_img.height,
            "source": "scan_ai" if str(idx) in ai_mapping else "scan_seq"
        }
        existing_list.append(entry)
        manifest["glyphs"][ch] = existing_list
        mapped_results.append({
            "index": idx,
            "char": ch,
            "file": filename,
            "path": str(out_path),
            "mappedBy": "AI Vision" if str(idx) in ai_mapping else "Urutan Karakter"
        })

    save_manifest(manifest)

    return {
        "success": True,
        "detectedCount": len(boxes),
        "mappedCount": len(mapped_results),
        "aiUsed": len(ai_mapping) > 0,
        "mapped": mapped_results,
        "totalUniqueChars": len(manifest["glyphs"])
    }
