import numpy as np
from PIL import Image, ImageDraw


def generate_paper_page(
    paper_type: str = "folio",
    width: int = 1240,
    height: int = 1754,
    line_spacing: int = 46,
    margin_left: int = 135,
    margin_top: int = 175,
    header_title: str = "",
    header_date: str = "",
    page_num: int = 1,
    margin_bottom: int = 95
) -> tuple:
    """
    Generate realistic paper background at A4 resolution (1240 x 1754 px @ 150 DPI).
    Returns (PIL.Image, list_of_baseline_y_positions).
    """
    # Subtle warm paper tone
    bg_color = (252, 251, 247) if paper_type != "plain" else (255, 255, 255)
    paper = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(paper)

    # Add subtle paper grain noise
    rng = np.random.default_rng(seed=100 + page_num)
    noise = rng.integers(-3, 4, size=(height, width, 1), dtype=np.int16)
    arr = np.clip(np.array(paper, dtype=np.int16) + noise, 0, 255).astype(np.uint8)
    paper = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(paper)

    baselines = []
    bottom_limit = height - margin_bottom

    if paper_type == "folio":
        # Double red top header line
        top_y = margin_top - 42
        draw.line([(0, top_y), (width, top_y)], fill=(218, 105, 115), width=3)
        draw.line([(0, top_y + 6), (width, top_y + 6)], fill=(218, 105, 115), width=1)

        # Horizontal ruled lines
        y = margin_top
        while y < bottom_limit:
            draw.line([(0, y), (width, y)], fill=(182, 204, 228), width=2)
            baselines.append(y)
            y += line_spacing

        # Vertical red left margin line (double line)
        draw.line([(margin_left, 0), (margin_left, height)], fill=(222, 115, 125), width=2)
        draw.line([(margin_left + 5, 0), (margin_left + 5, height)], fill=(222, 115, 125), width=1)

    elif paper_type == "notebook":
        # Buku tulis style
        top_y = margin_top - 40
        draw.line([(40, top_y), (width - 40, top_y)], fill=(150, 175, 210), width=3)
        draw.line([(40, top_y + 6), (width - 40, top_y + 6)], fill=(150, 175, 210), width=1)

        # Date / Page box on top right
        box_w, box_h = 260, 68
        bx1, by1 = width - box_w - 55, top_y - box_h - 14
        draw.rectangle([bx1, by1, bx1 + box_w, by1 + box_h], outline=(165, 185, 215), width=2)
        draw.line([(bx1, by1 + box_h // 2), (bx1 + box_w, by1 + box_h // 2)], fill=(185, 200, 225), width=1)

        y = margin_top
        while y < bottom_limit:
            draw.line([(40, y), (width - 40, y)], fill=(190, 208, 230), width=2)
            baselines.append(y)
            y += line_spacing

        draw.line([(margin_left, top_y), (margin_left, bottom_limit)], fill=(228, 125, 135), width=2)

    elif paper_type == "grid":
        grid_size = line_spacing
        for gx in range(50, width - 50, grid_size):
            draw.line([(gx, 80), (gx, height - 80)], fill=(212, 225, 238), width=1)
        y = margin_top
        while y < bottom_limit:
            draw.line([(50, y), (width - 50, y)], fill=(195, 214, 232), width=2)
            baselines.append(y)
            y += grid_size

    else:
        # Plain HVS paper (invisible baselines for natural alignment)
        y = margin_top
        while y < bottom_limit:
            baselines.append(y)
            y += line_spacing

    return paper, baselines
