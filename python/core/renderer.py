import math
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

from .config import OUTPUT_DIR, INK_COLORS, SMALL_CHARS, ASCENDERS, DESCENDERS
from .glyph_storage import load_manifest, get_char_glyph
from .paper import generate_paper_page
from .layout import (
    tokenize_math,
    measure_tokens_width,
    estimate_string_width,
    parse_document_blocks,
    apply_natural_typos
)
from .pre_render_check import (
    LineWaveProfile,
    create_line_wave_profile,
    prepare_table_layout,
    inspect_and_prepare_document,
    verify_rendered_page_bounds,
)


def tint_glyph(glyph_img: Image.Image, rgb_color: tuple, opacity_factor: float = 1.0) -> Image.Image:
    """Tint an RGBA glyph image with the chosen pen ink color and slight pressure variation."""
    arr = np.array(glyph_img, dtype=np.uint8)
    alpha = arr[..., 3].astype(np.float32) * opacity_factor
    arr[..., 0] = rgb_color[0]
    arr[..., 1] = rgb_color[1]
    arr[..., 2] = rgb_color[2]
    arr[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def draw_natural_pen_stroke(
    draw: ImageDraw.ImageDraw,
    p1: tuple,
    p2: tuple,
    ink_rgb: tuple,
    width: int = 2,
    jitter: float = 1.0
):
    """Draws a line with organic hand bow, wave, and tremor along the stroke normal."""
    x1, y1 = p1
    x2, y2 = p2
    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    nx = -dy / length
    ny = dx / length
    steps = max(4, int(length / 12))
    bow_amp = random.uniform(-2.6, 2.6) * jitter * min(1.0, length / 180.0)
    wave_amp = random.uniform(-1.1, 1.1) * jitter * min(1.0, length / 120.0)
    wave_phase = random.uniform(0.0, math.pi * 2.0)

    points = []
    for i in range(steps + 1):
        t = i / steps
        bx = x1 + dx * t
        by = y1 + dy * t
        if 0 < i < steps:
            bow = math.sin(t * math.pi) * bow_amp
            wave = math.sin(t * math.pi * 2.4 + wave_phase) * wave_amp
            tremor = random.uniform(-0.85, 0.85) * jitter
            offset = bow + wave + tremor
            bx += nx * offset + random.uniform(-0.35, 0.35) * jitter
            by += ny * offset
        points.append((bx, by))
    draw.line(points, fill=ink_rgb, width=width, joint="curve")


def draw_natural_strikethrough(
    draw: ImageDraw.ImageDraw,
    x1: float,
    x2: float,
    baseline_y: int,
    char_size: int,
    ink_rgb: tuple,
    jitter: float = 1.0,
    style: str | None = None,
    wave_profile: LineWaveProfile | None = None,
    origin_x: float = 0.0,
):
    """
    Renders authentic human pen strike-out lines / scribbles over a misspelled or corrected word.
    Features:
    - Organic overshoot (starts slightly before and ends slightly after the word)
    - Natural hand tilt, baseline wave alignment, and tremor along the stroke
    """
    if x2 <= x1:
        return

    if style is None:
        style = random.choices(["single", "double", "wavy"], weights=[0.45, 0.40, 0.15])[0]

    w1 = wave_profile.y_at(x1 - origin_x) if wave_profile is not None else 0.0
    w2 = wave_profile.y_at(x2 - origin_x) if wave_profile is not None else 0.0
    mid_y1 = baseline_y + w1 - int(char_size * 0.35)
    mid_y2 = baseline_y + w2 - int(char_size * 0.35)
    pad_left = random.uniform(3.0, 7.0)
    pad_right = random.uniform(4.0, 9.0)
    sx = x1 - pad_left
    ex = x2 + pad_right

    if style == "single":
        y_start = mid_y1 + random.uniform(-2.5, 2.0) * jitter
        y_end = mid_y2 + random.uniform(-2.0, 2.5) * jitter
        w = random.choice([2, 3])
        draw_natural_pen_stroke(draw, (sx, y_start), (ex, y_end), ink_rgb, width=w, jitter=jitter * 1.2)
    elif style == "double":
        y1_start = mid_y1 - random.uniform(1.2, 3.2)
        y1_end = mid_y2 - random.uniform(0.8, 2.8)
        draw_natural_pen_stroke(draw, (sx, y1_start), (ex, y1_end), ink_rgb, width=2, jitter=jitter * 1.1)

        y2_start = mid_y1 + random.uniform(1.0, 3.2)
        y2_end = mid_y2 + random.uniform(1.2, 3.8)
        draw_natural_pen_stroke(
            draw,
            (sx + random.uniform(0.5, 3.5), y2_start),
            (ex + random.uniform(-2.0, 3.0), y2_end),
            ink_rgb,
            width=2,
            jitter=jitter * 1.1
        )
    elif style == "wavy":
        width = ex - sx
        waves = max(2, int(width / 20))
        points = []
        steps = waves * 6
        amp = random.uniform(3.5, 5.5)
        for i in range(steps + 1):
            t = i / steps
            px = sx + width * t
            base_mid = mid_y1 + (mid_y2 - mid_y1) * t
            py = base_mid + math.sin(t * waves * 2 * math.pi) * amp + random.uniform(-0.8, 0.8) * jitter
            points.append((px, py))
        draw.line(points, fill=ink_rgb, width=2, joint="curve")


def render_simple_string(
    paper: Image.Image,
    text_str: str,
    start_x: float,
    baseline_y: int,
    char_size: int,
    ink_rgb: tuple,
    jitter: float,
    manifest: dict,
    glyph_cache: dict,
    wave_profile: LineWaveProfile | None = None,
    origin_x: float | None = None,
    word_counter: list | None = None,
    max_x_limit: float | None = None,
) -> float:
    """Renders raw text characters onto paper with continuous organic human baseline wave & slant."""
    cursor_x = start_x
    if origin_x is None:
        origin_x = start_x
    if word_counter is None:
        word_counter = [0]

    slant_seed = random.uniform(0.0, math.pi * 2.0)
    local_phase = random.uniform(0.0, math.pi * 2.0)

    for idx, ch in enumerate(text_str):
        if ch == " ":
            word_counter[0] += 1
            space_w = char_size * 0.48 * random.uniform(0.84, 1.24)
            cursor_x += space_w
            continue
        if ch == "\t":
            word_counter[0] += 1
            cursor_x += char_size * 1.95
            continue

        if max_x_limit is not None and cursor_x >= max_x_limit - 3:
            break

        base_glyph = get_char_glyph(ch, manifest, glyph_cache)

        if ch in SMALL_CHARS:
            rel_scale = 0.62
        elif ch in ASCENDERS:
            rel_scale = 0.95
        elif ch in DESCENDERS:
            rel_scale = 0.88
        elif ch in ".,'\"-":
            rel_scale = 0.35
        else:
            rel_scale = 0.78

        scale_jitter = random.uniform(1.0 - 0.075 * jitter, 1.0 + 0.075 * jitter)
        target_h = max(8, round(char_size * rel_scale * scale_jitter))
        aspect = base_glyph.width / max(1, base_glyph.height)
        target_w = max(5, round(target_h * aspect))

        if max_x_limit is not None and cursor_x + target_w * 0.65 > max_x_limit:
            break

        g = base_glyph.resize((target_w, target_h), Image.Resampling.LANCZOS)

        word_slant = math.sin(word_counter[0] * 1.7 + slant_seed) * 2.8 * jitter
        angle = max(-6.5 * jitter, min(6.5 * jitter, word_slant + random.uniform(-3.0, 3.0) * jitter))
        if abs(angle) > 0.2:
            g = g.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)

        pressure = random.uniform(0.84, 1.0)
        g = tint_glyph(g, ink_rgb, opacity_factor=pressure)

        rel_x = cursor_x - origin_x
        if wave_profile is not None:
            wave_y = wave_profile.y_at(rel_x, word_counter[0])
        else:
            wave_y = math.sin(local_phase + idx * 0.22) * 1.8 * jitter

        y_jitter = wave_y + random.uniform(-1.9, 1.9) * jitter
        if ch in DESCENDERS and ch not in ",;":
            draw_y = round(baseline_y - g.height * 0.65 + y_jitter)
        elif ch in ",;":
            draw_y = round(baseline_y - g.height * 0.45 + y_jitter)
        elif ch in ".'\"":
            if ch == ".":
                draw_y = round(baseline_y - g.height + y_jitter)
            else:
                draw_y = round(baseline_y - char_size * 0.85 + y_jitter)
        elif ch == "-":
            draw_y = round(baseline_y - char_size * 0.42 + y_jitter)
        else:
            draw_y = round(baseline_y - g.height + 2 + y_jitter)

        draw_x = round(cursor_x)
        paper.paste(g, (draw_x, draw_y), g)

        kerning = char_size * 0.055 * random.uniform(0.45, 1.45)
        cursor_x += g.width * 0.86 + kerning

    return cursor_x


def render_math_tokens(
    paper: Image.Image,
    draw: ImageDraw.ImageDraw,
    tokens: list,
    cursor_x: float,
    baseline_y: int,
    char_size: int,
    ink_rgb: tuple,
    jitter: float,
    manifest: dict,
    glyph_cache: dict,
    wave_profile: LineWaveProfile | None = None,
    origin_x: float | None = None,
    word_counter: list | None = None,
    max_x_limit: float | None = None,
) -> float:
    """Renders structured math/code tokens with true 2D spatial positioning and continuous wave."""
    if origin_x is None:
        origin_x = cursor_x
    if word_counter is None:
        word_counter = [0]

    def _local_wave(x_pos: float) -> float:
        if wave_profile is None:
            return 0.0
        return wave_profile.y_at(x_pos - origin_x, word_counter[0])

    for token in tokens:
        t_type = token[0]
        if t_type == "text":
            cursor_x = render_simple_string(
                paper, token[1], cursor_x, baseline_y, char_size, ink_rgb, jitter,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
        elif t_type == "strike":
            sx1 = cursor_x
            end_x = render_math_tokens(
                paper, draw, token[1], sx1, baseline_y, char_size, ink_rgb, jitter,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
            draw_natural_strikethrough(
                draw, sx1, end_x, baseline_y, char_size, ink_rgb, jitter,
                wave_profile=wave_profile, origin_x=origin_x,
            )
            cursor_x = end_x
        elif t_type == "overline":
            ox1 = cursor_x
            end_x = render_math_tokens(
                paper, draw, token[1], ox1, baseline_y, char_size, ink_rgb, jitter,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
            bar_y1 = baseline_y + _local_wave(ox1) - round(char_size * 0.86)
            bar_y2 = baseline_y + _local_wave(end_x) - round(char_size * 0.86)
            bar_w = 1 if char_size < 26 else 2
            draw_natural_pen_stroke(
                draw, (ox1 + 1, bar_y1), (max(ox1 + 6, end_x - 1), bar_y2), ink_rgb, width=bar_w, jitter=jitter * 0.5
            )
            cursor_x = end_x + 2.0
        elif t_type == "hat":
            ox1 = cursor_x
            end_x = render_math_tokens(
                paper, draw, token[1], ox1, baseline_y, char_size, ink_rgb, jitter,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
            mid_x = (ox1 + end_x) / 2.0
            hat_h = max(3, round(char_size * 0.16))
            hat_top_y = baseline_y + _local_wave(mid_x) - round(char_size * 0.94)
            bar_w = 1 if char_size < 26 else 2
            draw_natural_pen_stroke(draw, (ox1 + 1, hat_top_y + hat_h), (mid_x, hat_top_y), ink_rgb, width=bar_w, jitter=jitter * 0.4)
            draw_natural_pen_stroke(draw, (mid_x, hat_top_y), (max(ox1 + 6, end_x - 1), hat_top_y + hat_h), ink_rgb, width=bar_w, jitter=jitter * 0.4)
            cursor_x = end_x + 2.0
        elif t_type == "tilde":
            ox1 = cursor_x
            end_x = render_math_tokens(
                paper, draw, token[1], ox1, baseline_y, char_size, ink_rgb, jitter,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
            span_x = max(8.0, end_x - ox1 - 2.0)
            mid_y = baseline_y + _local_wave((ox1 + end_x) / 2.0) - round(char_size * 0.88)
            amp = max(1.8, char_size * 0.07)
            pts = []
            for s_i in range(9):
                t = s_i / 8.0
                pts.append((ox1 + 1.0 + span_x * t, mid_y - math.sin(t * 2.0 * math.pi) * amp))
            bar_w = 1 if char_size < 26 else 2
            draw.line(pts, fill=ink_rgb, width=bar_w, joint="curve")
            cursor_x = end_x + 2.0
        elif t_type == "sub":
            sub_size = max(8, int(char_size * 0.62))
            sub_base = baseline_y + int(char_size * 0.28)
            cursor_x = render_simple_string(
                paper, token[1], cursor_x, sub_base, sub_size, ink_rgb, jitter * 0.8,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
        elif t_type == "sup":
            sup_size = max(8, int(char_size * 0.62))
            sup_base = baseline_y - int(char_size * 0.40)
            cursor_x = render_simple_string(
                paper, token[1], cursor_x, sup_base, sup_size, ink_rgb, jitter * 0.8,
                manifest, glyph_cache,
                wave_profile=wave_profile, origin_x=origin_x,
                word_counter=word_counter, max_x_limit=max_x_limit,
            )
        elif t_type == "frac":
            sub_size = max(8, round(char_size * 0.62))
            nw = measure_tokens_width(token[1], sub_size, manifest, glyph_cache)
            dw = measure_tokens_width(token[2], sub_size, manifest, glyph_cache)
            pad_bar = 8.0 if char_size < 24 else 16.0
            bar_w = max(nw, dw) + pad_bar
            if max_x_limit is not None and cursor_x + bar_w > max_x_limit:
                bar_w = max(14.0, max_x_limit - cursor_x)

            local_wy = round(_local_wave(cursor_x + bar_w * 0.5))
            # Fraction bar (drawn with organic pen stroke)
            bar_y = baseline_y + local_wy - round(char_size * 0.28)
            bar_stroke_w = 1 if char_size < 26 else 2
            draw_natural_pen_stroke(
                draw, (cursor_x, bar_y), (cursor_x + bar_w, bar_y), ink_rgb, width=bar_stroke_w, jitter=jitter
            )

            # Numerator (raised cleanly above fraction bar)
            num_x = cursor_x + max(0.0, (bar_w - nw) / 2.0)
            num_base = bar_y - round(sub_size * 0.28) - 2
            render_math_tokens(
                paper, draw, token[1], num_x, num_base, sub_size, ink_rgb, jitter * 0.8,
                manifest, glyph_cache, wave_profile=None, max_x_limit=max_x_limit,
            )

            # Denominator (lowered cleanly below fraction bar)
            den_x = cursor_x + max(0.0, (bar_w - dw) / 2.0)
            den_base = bar_y + round(sub_size * 0.92) + 3
            render_math_tokens(
                paper, draw, token[2], den_x, den_base, sub_size, ink_rgb, jitter * 0.8,
                manifest, glyph_cache, wave_profile=None, max_x_limit=max_x_limit,
            )

            cursor_x += bar_w + (4.0 if char_size < 24 else 8.0)

        elif t_type == "sqrt":
            inner_size = max(10, int(char_size * 0.88))
            inner_w = measure_tokens_width(token[1], inner_size, manifest, glyph_cache)
            local_wy = round(_local_wave(cursor_x))
            eff_base = baseline_y + local_wy

            # Radical sign √ geometry scaled proportionally to char_size
            rx = cursor_x
            hook_w = max(10, round(char_size * 0.45))
            hook_mid_x = rx + max(3, round(hook_w * 0.28))
            inner_start_x = rx + hook_w + 4

            top_y = eff_base - int(char_size * 0.95)
            mid_y = eff_base - int(char_size * 0.35)
            bot_y = eff_base + int(char_size * 0.12)
            stroke_w = 1 if char_size < 26 else 2

            # Left hook and diagonal up
            draw.line([(rx, mid_y), (hook_mid_x, bot_y)], fill=ink_rgb, width=stroke_w)
            draw.line([(hook_mid_x, bot_y), (rx + hook_w, top_y)], fill=ink_rgb, width=stroke_w)

            # Render inner tokens under radical
            end_x = render_math_tokens(
                paper, draw, token[1], inner_start_x, eff_base, inner_size, ink_rgb, jitter,
                manifest, glyph_cache, wave_profile=None, max_x_limit=max_x_limit,
            )
            bar_end_x = max(end_x + 3, inner_start_x + inner_w + 3)
            if max_x_limit is not None:
                bar_end_x = min(bar_end_x, max_x_limit)

            # Overline bar extending cleanly over rendered content
            draw_natural_pen_stroke(
                draw, (rx + hook_w, top_y), (bar_end_x, top_y), ink_rgb, width=stroke_w, jitter=jitter
            )
            cursor_x = bar_end_x + 3.0

    return cursor_x


def render_text_Line_on_paper(
    paper: Image.Image,
    text_str: str,
    start_x: int,
    baseline_y: int,
    char_size: int,
    ink_rgb: tuple,
    jitter: float,
    manifest: dict,
    glyph_cache: dict,
    max_width: int | None = None,
    wave_profile: LineWaveProfile | None = None,
) -> float:
    """Draw a mathematical formula, code line, or normal text line onto `paper`."""
    draw = ImageDraw.Draw(paper)
    tokens = tokenize_math(text_str)

    if wave_profile is None and jitter > 0.05:
        wave_profile, _ = create_line_wave_profile(
            line_width=float(max_width or 600),
            jitter=jitter,
            line_spacing=max(24, int(char_size * 1.2)),
            paper_type="plain",
            intensity=0.75,
        )

    indent_dx = wave_profile.indent_dx if wave_profile is not None else random.uniform(-2.0, 3.0) * jitter
    if max_width is not None and max_width > 0:
        max_right_shift = min(14.0, max_width * 0.04)
        indent_dx = max(-8.0, min(max_right_shift, indent_dx))
        start_pos = float(start_x) + indent_dx
        effective_max = max(20.0, (max_width - max(0.0, indent_dx)) * 0.93)
        est_w = measure_tokens_width(tokens, char_size, manifest, glyph_cache)
        if est_w > effective_max:
            char_size = max(7, int(char_size * (effective_max / est_w)))
        max_x_limit = float(start_x + max_width - 2)
    else:
        start_pos = float(start_x) + indent_dx
        max_x_limit = None

    return render_math_tokens(
        paper, draw, tokens, start_pos, baseline_y, char_size, ink_rgb, jitter,
        manifest, glyph_cache,
        wave_profile=wave_profile, origin_x=start_pos,
        word_counter=[0], max_x_limit=max_x_limit,
    )


def render_table_block(
    paper: Image.Image,
    draw: ImageDraw.ImageDraw,
    table_rows: list,
    start_x: int,
    start_baseline_idx: int,
    baselines: list,
    char_size: int,
    line_spacing: int,
    ink_rgb: tuple,
    jitter: float,
    manifest: dict,
    glyph_cache: dict,
    max_width: int | None = None,
    table_layout: dict | None = None,
    top_y_override: int | None = None,
    is_onesheet: bool = False,
):
    """Renders a natural hand-drawn table with wrapped cells, fraction clearance, and bounded width."""
    if not table_rows:
        return
    if top_y_override is None and (not baselines or start_baseline_idx >= len(baselines)):
        return

    if table_layout is None:
        eff_max_w = max_width if (max_width is not None and max_width > 0) else 992
        table_layout = prepare_table_layout(
            table_rows=table_rows,
            max_width=eff_max_w,
            char_size=char_size,
            line_spacing=line_spacing,
            manifest=manifest,
            glyph_cache=glyph_cache,
            is_onesheet=is_onesheet,
        )

    num_cols = table_layout["num_cols"]
    if num_cols <= 0:
        return

    col_widths = table_layout["col_widths"]
    table_w = table_layout["table_w"]
    table_char_size = table_layout["table_char_size"]
    wrapped_rows = table_layout["wrapped_rows"]
    row_px_heights = table_layout["row_px_heights"]
    num_rows = len(wrapped_rows)
    if num_rows == 0:
        return

    top_y = (
        int(top_y_override)
        if top_y_override is not None
        else baselines[start_baseline_idx] - int(line_spacing * 0.72)
    )
    row_y_edges = [float(top_y)]
    for rh in row_px_heights:
        row_y_edges.append(row_y_edges[-1] + rh)
    bottom_y = row_y_edges[-1]

    # Outer horizontal borders & header separator (hand-drawn pen strokes)
    draw_natural_pen_stroke(draw, (start_x, top_y), (start_x + table_w, top_y), ink_rgb, width=2, jitter=jitter)
    if num_rows > 1:
        header_sep_y = row_y_edges[1]
        draw_natural_pen_stroke(draw, (start_x, header_sep_y), (start_x + table_w, header_sep_y), ink_rgb, width=2, jitter=jitter)
        # Subtle hand-drawn row dividers between data rows so wrapped/fraction rows read cleanly
        soft_ink = tuple(int(c + (255 - c) * 0.45) for c in ink_rgb)
        for edge_y in row_y_edges[2:-1]:
            draw_natural_pen_stroke(draw, (start_x, edge_y), (start_x + table_w, edge_y), soft_ink, width=1, jitter=jitter * 0.8)
    draw_natural_pen_stroke(draw, (start_x, bottom_y), (start_x + table_w, bottom_y), ink_rgb, width=2, jitter=jitter)

    # Vertical column dividers
    cur_x = float(start_x)
    for cw in col_widths:
        draw_natural_pen_stroke(draw, (cur_x, top_y), (cur_x, bottom_y), ink_rgb, width=1, jitter=jitter)
        cur_x += cw
    draw_natural_pen_stroke(draw, (start_x + table_w, top_y), (start_x + table_w, bottom_y), ink_rgb, width=1, jitter=jitter)

    frac_sub_h = max(line_spacing * 1.48, table_char_size * 2.15)
    math_sub_h = max(line_spacing * 0.96, table_char_size * 1.38)
    plain_sub_h = max(line_spacing * 0.84, table_char_size * 1.24)

    # Render wrapped cell contents with organic jitter inside cell bounds
    for r_idx in range(num_rows):
        row_top = row_y_edges[r_idx]
        row_h = row_px_heights[r_idx]
        cur_cx = float(start_x)

        for c_idx in range(num_cols):
            cell_lines = wrapped_rows[r_idx][c_idx]
            cw = col_widths[c_idx]
            inner_max_w = max(8, int(cw - 8))

            sub_heights = []
            for sub in cell_lines:
                if r"\frac" in sub:
                    sub_heights.append(frac_sub_h)
                elif any(k in sub for k in ("_", "^", r"\sqrt", r"\overline", r"\bar", r"\vec", r"\hat", r"\tilde")):
                    sub_heights.append(math_sub_h)
                else:
                    sub_heights.append(plain_sub_h)

            total_cell_h = sum(sub_heights)
            y_cursor = row_top + max(2.0, (row_h - total_cell_h) / 2.0)

            for sub, sh in zip(cell_lines, sub_heights):
                if r"\frac" in sub:
                    sub_baseline = round(y_cursor + sh * 0.56 + table_char_size * 0.22)
                else:
                    sub_baseline = round(y_cursor + sh * 0.50 + table_char_size * 0.32)

                tw = min(float(inner_max_w), estimate_string_width(sub, table_char_size, manifest, glyph_cache))
                pad_x = max(cur_cx + 4.0, cur_cx + (cw - tw) / 2.0)

                cell_wave, _ = create_line_wave_profile(
                    line_width=max(140.0, cw),
                    jitter=jitter * 0.72,
                    line_spacing=max(20, int(sh)),
                    paper_type="plain",
                    line_idx=r_idx + c_idx,
                    is_onesheet=is_onesheet,
                    intensity=0.55,
                )
                cell_wave.indent_dx = random.uniform(-2.0, 2.0) * jitter

                render_text_Line_on_paper(
                    paper, sub, int(pad_x), sub_baseline, table_char_size, ink_rgb, jitter * 0.68,
                    manifest, glyph_cache, max_width=inner_max_w, wave_profile=cell_wave,
                )
                y_cursor += sh
            cur_cx += cw


def render_onesheet_document(config: dict, manifest: dict, glyph_cache: dict) -> dict:
    """
    Dedicated Multi-Column Engine for Exam Cheat Sheets / Crib Sheets / One-Sheet.
    Features:
    - High-density multi-column layout (2, 3, or 4 columns)
    - Ultra-compact font sizing and tight line spacing
    - Hand-drawn pencil column divider lines
    - Student-style boxed section titles and horizontal divider rules
    - Minimalist top exam header box
    - Accurate capacity feedback (fill percentage & single-sheet fit validation)
    """
    text = config.get("text", "").strip()
    if not text:
        return {"success": False, "error": "Teks One-Sheet masih kosong."}

    col_count = max(1, min(4, int(config.get("columns", 3))))
    paper_type = config.get("paperType", "plain")
    ink_name = config.get("inkColor", "black")
    ink_rgb = INK_COLORS.get(ink_name, INK_COLORS["black"])
    char_size = int(config.get("fontSize", 18))
    line_spacing = int(config.get("lineSpacing", 24))
    jitter = float(config.get("jitter", 0.6))

    show_column_dividers = bool(config.get("showColumnDividers", True))
    show_topic_boxes = bool(config.get("showTopicBoxes", True))
    show_compact_header = bool(config.get("showCompactHeader", True))

    header_name = (config.get("headerName") or config.get("headerTitle", "")).strip()
    header_npm = config.get("headerNpm", "").strip()
    header_class = config.get("headerClass", "").strip()
    header_course = (config.get("headerCourse") or config.get("headerDate", "")).strip()
    output_pdf = config.get("outputPdfPath") or str(OUTPUT_DIR / "onesheet_ujian.pdf")

    # Natural Typo & Scratch-out (Coretan) Mode
    typo_mode = config.get("typoMode", "none")
    typo_rates = {
        "none": 0.0,
        "subtle": 0.020,
        "moderate": 0.050,
        "frequent": 0.090,
    }
    typo_rate = typo_rates.get(typo_mode, 0.0) if isinstance(typo_mode, str) else float(typo_mode)
    text = apply_natural_typos(text, typo_rate)

    page_w, page_h = 1240, 1754
    margin_left = int(config.get("marginLeft", 36))
    margin_right = int(config.get("marginRight", 36))
    margin_bottom = int(config.get("marginBottom", 38))
    margin_top = int(config.get("marginTop", 82 if show_compact_header else 38))

    col_gap = 16 if col_count == 4 else (20 if col_count == 3 else 26)
    usable_w = page_w - margin_left - margin_right
    col_w = int((usable_w - (col_count - 1) * col_gap) / col_count)

    blocks = parse_document_blocks(text, col_w, char_size, manifest, glyph_cache)

    # Clean old page previews
    for old_f in OUTPUT_DIR.glob("page_*.png"):
        try:
            old_f.unlink()
        except Exception:
            pass

    # Sample baselines
    _, sample_baselines = generate_paper_page(
        paper_type=paper_type,
        width=page_w,
        height=page_h,
        line_spacing=line_spacing,
        margin_left=margin_left,
        margin_top=margin_top,
        margin_bottom=margin_bottom,
        page_num=1
    )
    lines_per_col = max(1, len(sample_baselines))
    capacity_page1 = lines_per_col * col_count

    is_lined_paper = paper_type in ("folio", "notebook")
    col_max_w = max(40, col_w - 4)

    prepared_blocks, pre_check_report = inspect_and_prepare_document(
        blocks=blocks,
        usable_w=col_w,
        content_max_w=col_max_w,
        char_size=char_size,
        line_spacing=line_spacing,
        lines_per_page=lines_per_col,
        jitter=jitter,
        paper_type=paper_type,
        manifest=manifest,
        glyph_cache=glyph_cache,
        is_onesheet=True,
    )

    # Partition prepared blocks across columns and pages
    pages_data = []
    cur_page = [[] for _ in range(col_count)]
    cur_col_idx = 0
    cur_line_pos = 0.0
    total_lines_needed = 0.0

    for b in prepared_blocks:
        needed = float(b.get("linesNeeded", 1.0))
        check_span = b["tableLayout"]["total_lines"] if b["type"] == "table" else needed
        total_lines_needed += needed

        if cur_line_pos + check_span > lines_per_col + 0.05 and cur_line_pos > 0:
            cur_col_idx += 1
            cur_line_pos = 0.0
            if cur_col_idx >= col_count:
                pages_data.append(cur_page)
                cur_page = [[] for _ in range(col_count)]
                cur_col_idx = 0

        cur_page[cur_col_idx].append({
            'block': b,
            'start_line': cur_line_pos,
            'lines_needed': needed
        })
        cur_line_pos += needed

    if any(col for col in cur_page):
        pages_data.append(cur_page)

    if not pages_data:
        pages_data = [[[] for _ in range(col_count)]]

    rendered_pages = []
    preview_paths = []
    page_bounds = []

    for p_idx, page_cols in enumerate(pages_data):
        page_num = p_idx + 1
        paper, baselines = generate_paper_page(
            paper_type=paper_type,
            width=page_w,
            height=page_h,
            line_spacing=line_spacing,
            margin_left=margin_left,
            margin_top=margin_top,
            margin_bottom=margin_bottom,
            page_num=page_num
        )
        bg_paper = paper.copy()
        draw = ImageDraw.Draw(paper)
        bottom_limit = page_h - margin_bottom

        # 1. Compact One-Sheet Top Header
        if show_compact_header:
            hdr_box_y1 = 28
            hdr_box_y2 = 58
            draw.rectangle(
                [margin_left, hdr_box_y1, page_w - margin_right, hdr_box_y2],
                outline=(145, 160, 180),
                width=1
            )
            parts = ["[ONE-SHEET RINGKASAN UJIAN]"]
            if header_course: parts.append(header_course)
            if header_name: parts.append(header_name)
            if header_npm: parts.append(f"({header_npm})")
            if header_class: parts.append(f"Kls: {header_class}")
            hdr_str = "   |   ".join(parts)

            hdr_font_size = max(10, int(char_size * 0.75))
            render_text_Line_on_paper(
                paper=paper,
                text_str=hdr_str,
                start_x=margin_left + 8,
                baseline_y=hdr_box_y2 - 8,
                char_size=hdr_font_size,
                ink_rgb=ink_rgb,
                jitter=0.3,
                manifest=manifest,
                glyph_cache=glyph_cache,
                max_width=usable_w - 16
            )

        # 2. Vertical Column Dividers (Subtle pencil / fine-liner stroke)
        if show_column_dividers and col_count > 1:
            for c in range(1, col_count):
                div_x = margin_left + c * (col_w + col_gap) - int(col_gap / 2)
                draw_natural_pen_stroke(
                    draw,
                    (div_x, margin_top - 6),
                    (div_x, bottom_limit + 4),
                    (170, 184, 202),
                    width=1,
                    jitter=0.35
                )

        # 3. Render Items in Each Column
        for c_idx, col_items in enumerate(page_cols):
            col_start_x = margin_left + c_idx * (col_w + col_gap)
            col_end_x = col_start_x + col_w
            col_max_w = max(40, col_w - 4)

            for item in col_items:
                b = item['block']
                start_pos = item['start_line']
                if start_pos >= lines_per_col:
                    continue

                if is_lined_paper:
                    l_idx = min(len(baselines) - 1, round(start_pos))
                    if b['type'] == 'line' and b.get('hasFrac') and l_idx + 1 < len(baselines):
                        by = baselines[l_idx] + int(line_spacing * 0.35)
                    else:
                        by = baselines[l_idx]
                else:
                    offset = 0.0
                    if b['type'] == 'line' and b.get('hasFrac'):
                        offset = 0.22
                    elif b['type'] == 'header':
                        offset = 0.15
                    by = round(margin_top + (start_pos + offset) * line_spacing)

                if b['type'] == 'divider':
                    div_y = by - int(char_size * 0.35)
                    draw_natural_pen_stroke(
                        draw,
                        (col_start_x + 2, div_y),
                        (col_end_x - 2, div_y),
                        (175, 190, 208),
                        width=1,
                        jitter=0.5
                    )

                elif b['type'] == 'header':
                    hdr_title = b['text']
                    raw_w = estimate_string_width(hdr_title, char_size, manifest, glyph_cache)
                    hdr_size = char_size
                    if raw_w > col_w - 22:
                        hdr_size = max(10, int(char_size * ((col_w - 22) / raw_w)))

                    if show_topic_boxes:
                        box_top = by - hdr_size - 2
                        box_bot = by + 4
                        draw.rectangle(
                            [col_start_x, box_top, col_end_x, box_bot],
                            outline=ink_rgb,
                            width=1
                        )
                        render_text_Line_on_paper(
                            paper=paper,
                            text_str=hdr_title,
                            start_x=col_start_x + 6,
                            baseline_y=by,
                            char_size=hdr_size,
                            ink_rgb=ink_rgb,
                            jitter=jitter * 0.4,
                            manifest=manifest,
                            glyph_cache=glyph_cache,
                            max_width=max(30, col_w - 18),
                            wave_profile=b.get("waveProfile"),
                        )
                    else:
                        render_text_Line_on_paper(
                            paper=paper,
                            text_str=hdr_title,
                            start_x=col_start_x + 2,
                            baseline_y=by,
                            char_size=hdr_size,
                            ink_rgb=ink_rgb,
                            jitter=jitter * 0.4,
                            manifest=manifest,
                            glyph_cache=glyph_cache,
                            max_width=col_max_w,
                            wave_profile=b.get("waveProfile"),
                        )
                        draw_natural_pen_stroke(
                            draw,
                            (col_start_x + 2, by + 3),
                            (col_end_x - 2, by + 3),
                            ink_rgb,
                            width=1,
                            jitter=0.4
                        )

                elif b['type'] == 'line':
                    if b['text']:
                        render_text_Line_on_paper(
                            paper=paper,
                            text_str=b['text'],
                            start_x=col_start_x + 2,
                            baseline_y=by,
                            char_size=char_size,
                            ink_rgb=ink_rgb,
                            jitter=jitter,
                            manifest=manifest,
                            glyph_cache=glyph_cache,
                            max_width=col_max_w,
                            wave_profile=b.get("waveProfile"),
                        )

                elif b['type'] == 'table':
                    if is_lined_paper:
                        l_idx = min(len(baselines) - 1, round(start_pos))
                        table_top_y = baselines[l_idx] - int(line_spacing * 0.72)
                    else:
                        table_top_y = round(margin_top + start_pos * line_spacing) - int(line_spacing * 0.72)
                    render_table_block(
                        paper=paper,
                        draw=draw,
                        table_rows=b['rows'],
                        start_x=col_start_x + 1,
                        start_baseline_idx=0,
                        baselines=baselines,
                        char_size=char_size,
                        line_spacing=line_spacing,
                        ink_rgb=ink_rgb,
                        jitter=jitter,
                        manifest=manifest,
                        glyph_cache=glyph_cache,
                        max_width=col_max_w,
                        table_layout=b.get("tableLayout"),
                        top_y_override=table_top_y,
                        is_onesheet=True,
                    )

        bounds = verify_rendered_page_bounds(paper, bg_paper, margin_right, margin_bottom)
        page_bounds.append({"page": page_num, **bounds})
        if not (bounds["rightEdgeOk"] and bounds["bottomEdgeOk"]):
            pre_check_report["passed"] = False

        page_png_path = OUTPUT_DIR / f"page_{page_num}.png"
        paper.save(page_png_path, format="PNG")
        rendered_pages.append(paper)
        preview_paths.append(str(page_png_path))

    pre_check_report["pageBounds"] = page_bounds

    # Save multi-page PDF
    pdf_path = Path(output_pdf)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    first_page = rendered_pages[0]
    rest_pages = rendered_pages[1:]
    first_page.save(
        pdf_path,
        format="PDF",
        resolution=150.0,
        save_all=True,
        append_images=rest_pages
    )

    total_lines_int = round(total_lines_needed)
    fill_pct = round((total_lines_needed / max(1, capacity_page1)) * 100)
    if len(rendered_pages) == 1:
        cap_status = f"{fill_pct}% muat pas dalam 1 Lembar A4!"
    else:
        cap_status = f"{len(rendered_pages)} Halaman ({fill_pct}% dari Halaman 1)"

    return {
        "success": True,
        "isOneSheet": True,
        "pageCount": len(rendered_pages),
        "columns": col_count,
        "totalLines": total_lines_int,
        "capacityPerPage": capacity_page1,
        "fillPercentage": fill_pct,
        "capacityStatus": cap_status,
        "previewPages": preview_paths,
        "pdfPath": str(pdf_path),
        "customGlyphsUsed": len(manifest.get("glyphs", {})),
        "preRenderCheck": pre_check_report,
    }


def render_handwriting_document(config: dict) -> dict:
    """
    Main document renderer:
    - Generates 1 or more handwritten pages
    - Saves PNG previews for UI display
    - Exports a multi-page PDF document
    """
    text = config.get("text", "").strip()
    if not text:
        return {"success": False, "error": "Teks masih kosong. Masukkan teks terlebih dahulu."}

    manifest = load_manifest()
    glyph_cache = {}

    # Delegate to One-Sheet engine if requested
    if config.get("isOneSheet") or config.get("layoutMode") == "onesheet":
        return render_onesheet_document(config, manifest, glyph_cache)

    paper_type = config.get("paperType", "folio")
    ink_name = config.get("inkColor", "blue")
    ink_rgb = INK_COLORS.get(ink_name, INK_COLORS["blue"])
    char_size = int(config.get("fontSize", 38))
    line_spacing = int(config.get("lineSpacing", 46))
    jitter = float(config.get("jitter", 1.0))
    margin_left = int(config.get("marginLeft", 145))
    margin_right = int(config.get("marginRight", 75))
    margin_top = int(config.get("marginTop", 180))
    margin_bottom = int(config.get("marginBottom", 95))
    header_name = (config.get("headerName") or config.get("headerTitle", "")).strip()
    header_npm = config.get("headerNpm", "").strip()
    header_class = config.get("headerClass", "").strip()
    header_course = (config.get("headerCourse") or config.get("headerDate", "")).strip()
    output_pdf = config.get("outputPdfPath") or str(OUTPUT_DIR / "tugas_tulisan_tangan.pdf")

    # Natural Typo & Scratch-out (Coretan) Mode
    typo_mode = config.get("typoMode", "subtle")
    typo_rates = {
        "none": 0.0,
        "subtle": 0.032,     # ~1 typo per 30-35 words (approx 1-2 per page)
        "moderate": 0.070,   # ~1 typo per 14 words
        "frequent": 0.120,   # ~1 typo per 8 words
    }
    typo_rate = typo_rates.get(typo_mode, 0.032) if isinstance(typo_mode, str) else float(typo_mode)
    text = apply_natural_typos(text, typo_rate)

    page_w, page_h = 1240, 1754
    usable_w = page_w - margin_left - margin_right
    content_max_w = max(80, usable_w - 28)

    blocks = parse_document_blocks(text, usable_w, char_size, manifest, glyph_cache)

    # Generate first page to know how many baselines per page
    _, sample_baselines = generate_paper_page(
        paper_type=paper_type,
        width=page_w,
        height=page_h,
        line_spacing=line_spacing,
        margin_left=margin_left,
        margin_top=margin_top,
        margin_bottom=margin_bottom,
        page_num=1
    )
    lines_per_page = max(1, len(sample_baselines))
    is_lined_paper = paper_type in ("folio", "notebook")

    # Run Pre-Render Check: verify line crookedness ('bengkok-bengkok'), table fit & multi-page splits
    prepared_blocks, pre_check_report = inspect_and_prepare_document(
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
        is_onesheet=False,
    )

    # Clean old page previews
    for old_f in OUTPUT_DIR.glob("page_*.png"):
        try:
            old_f.unlink()
        except Exception:
            pass

    # Group prepared blocks into pages
    page_blocks = []
    current_page = []
    cur_line_count = 0.0

    for b in prepared_blocks:
        needed = float(b.get("linesNeeded", 1.0))
        check_span = b["tableLayout"]["total_lines"] if b["type"] == "table" else needed

        if cur_line_count + check_span > lines_per_page + 0.05 and cur_line_count > 0:
            page_blocks.append(current_page)
            current_page = [b]
            cur_line_count = needed
        else:
            current_page.append(b)
            cur_line_count += needed

    if current_page:
        page_blocks.append(current_page)

    if not page_blocks:
        page_blocks = [[]]

    rendered_pages = []
    preview_paths = []
    page_bounds = []

    for p_idx, page_item_list in enumerate(page_blocks):
        page_num = p_idx + 1
        paper, baselines = generate_paper_page(
            paper_type=paper_type,
            width=page_w,
            height=page_h,
            line_spacing=line_spacing,
            margin_left=margin_left,
            margin_top=margin_top,
            margin_bottom=margin_bottom,
            page_num=page_num
        )
        bg_paper = paper.copy()
        draw = ImageDraw.Draw(paper)

        # Render 4-slot header on Page 1
        if p_idx == 0:
            hdr_font_size = int(char_size * 0.82)
            right_col_x = page_w - margin_right - 440

            # Row 1: Nama (kiri) & Kelas (kanan)
            if header_name:
                render_text_Line_on_paper(
                    paper=paper,
                    text_str=header_name,
                    start_x=margin_left + 10,
                    baseline_y=margin_top - 88,
                    char_size=hdr_font_size,
                    ink_rgb=ink_rgb,
                    jitter=jitter * 0.7,
                    manifest=manifest,
                    glyph_cache=glyph_cache
                )
            if header_class:
                render_text_Line_on_paper(
                    paper=paper,
                    text_str=header_class,
                    start_x=right_col_x,
                    baseline_y=margin_top - 88,
                    char_size=hdr_font_size,
                    ink_rgb=ink_rgb,
                    jitter=jitter * 0.7,
                    manifest=manifest,
                    glyph_cache=glyph_cache
                )

            # Row 2: NPM (kiri) & Matkul/Tanggal (kanan)
            if header_npm:
                render_text_Line_on_paper(
                    paper=paper,
                    text_str=header_npm,
                    start_x=margin_left + 10,
                    baseline_y=margin_top - 50,
                    char_size=hdr_font_size,
                    ink_rgb=ink_rgb,
                    jitter=jitter * 0.7,
                    manifest=manifest,
                    glyph_cache=glyph_cache
                )
            if header_course:
                render_text_Line_on_paper(
                    paper=paper,
                    text_str=header_course,
                    start_x=right_col_x,
                    baseline_y=margin_top - 50,
                    char_size=hdr_font_size,
                    ink_rgb=ink_rgb,
                    jitter=jitter * 0.7,
                    manifest=manifest,
                    glyph_cache=glyph_cache
                )

        cur_line_pos = 0.0
        for b in page_item_list:
            if is_lined_paper and round(cur_line_pos) >= len(baselines):
                break

            needed = float(b.get("linesNeeded", 1.0))

            if b['type'] == 'divider':
                by = baselines[min(len(baselines) - 1, round(cur_line_pos))] if is_lined_paper else round(margin_top + cur_line_pos * line_spacing)
                div_y = by - int(char_size * 0.35)
                draw_natural_pen_stroke(
                    draw,
                    (margin_left + 14, div_y),
                    (page_w - margin_right - 14, div_y),
                    (140, 155, 175),
                    width=2,
                    jitter=jitter * 0.6
                )
                cur_line_pos += needed
            elif b['type'] == 'header':
                by = baselines[min(len(baselines) - 1, round(cur_line_pos))] if is_lined_paper else round(margin_top + cur_line_pos * line_spacing)
                hdr_text = b['text']
                if hdr_text:
                    wp = b.get("waveProfile")
                    end_x = render_text_Line_on_paper(
                        paper=paper,
                        text_str=hdr_text,
                        start_x=margin_left + 14,
                        baseline_y=by,
                        char_size=char_size,
                        ink_rgb=ink_rgb,
                        jitter=jitter * 0.75,
                        manifest=manifest,
                        glyph_cache=glyph_cache,
                        max_width=content_max_w,
                        wave_profile=wp,
                    )
                    line_start_x = margin_left + 14 + (wp.indent_dx if wp else 0.0)
                    line_end = min(page_w - margin_right - 14, max(line_start_x + 30, end_x + 4))
                    w_start = wp.y_at(0.0) if wp else 0.0
                    w_end = wp.y_at(max(0.0, line_end - line_start_x)) if wp else 0.0
                    draw_natural_pen_stroke(
                        draw,
                        (line_start_x, by + 5 + w_start),
                        (line_end, by + 5 + w_end),
                        ink_rgb,
                        width=2,
                        jitter=jitter * 0.6
                    )
                cur_line_pos += needed
            elif b['type'] == 'line':
                if b.get('hasFrac') and char_size >= 26:
                    if is_lined_paper:
                        idx = min(len(baselines) - 1, round(cur_line_pos))
                        by = baselines[idx] + int(line_spacing * 0.35) if idx + 1 < len(baselines) else baselines[idx]
                    else:
                        by = round(margin_top + (cur_line_pos + 0.42) * line_spacing)
                else:
                    by = baselines[min(len(baselines) - 1, round(cur_line_pos))] if is_lined_paper else round(margin_top + cur_line_pos * line_spacing)

                if b['text']:
                    render_text_Line_on_paper(
                        paper=paper,
                        text_str=b['text'],
                        start_x=margin_left + 14,
                        baseline_y=by,
                        char_size=char_size,
                        ink_rgb=ink_rgb,
                        jitter=jitter,
                        manifest=manifest,
                        glyph_cache=glyph_cache,
                        max_width=content_max_w,
                        wave_profile=b.get("waveProfile"),
                    )
                cur_line_pos += needed
            elif b['type'] == 'table':
                if is_lined_paper:
                    idx = min(len(baselines) - 1, round(cur_line_pos))
                    table_top_y = baselines[idx] - int(line_spacing * 0.72)
                else:
                    table_top_y = round(margin_top + cur_line_pos * line_spacing) - int(line_spacing * 0.72)

                render_table_block(
                    paper=paper,
                    draw=draw,
                    table_rows=b['rows'],
                    start_x=margin_left + 14,
                    start_baseline_idx=0,
                    baselines=baselines,
                    char_size=char_size,
                    line_spacing=line_spacing,
                    ink_rgb=ink_rgb,
                    jitter=jitter,
                    manifest=manifest,
                    glyph_cache=glyph_cache,
                    max_width=content_max_w,
                    table_layout=b.get("tableLayout"),
                    top_y_override=table_top_y,
                    is_onesheet=False,
                )
                cur_line_pos += needed

        bounds = verify_rendered_page_bounds(paper, bg_paper, margin_right, margin_bottom)
        page_bounds.append({"page": page_num, **bounds})
        if not (bounds["rightEdgeOk"] and bounds["bottomEdgeOk"]):
            pre_check_report["passed"] = False

        page_png_path = OUTPUT_DIR / f"page_{page_num}.png"
        paper.save(page_png_path, format="PNG")
        rendered_pages.append(paper)
        preview_paths.append(str(page_png_path))

    pre_check_report["pageBounds"] = page_bounds

    # Save multi-page PDF
    pdf_path = Path(output_pdf)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    first_page = rendered_pages[0]
    rest_pages = rendered_pages[1:]
    first_page.save(
        pdf_path,
        format="PDF",
        resolution=150.0,
        save_all=True,
        append_images=rest_pages
    )

    return {
        "success": True,
        "pageCount": len(rendered_pages),
        "previewPages": preview_paths,
        "pdfPath": str(pdf_path),
        "customGlyphsUsed": len(manifest.get("glyphs", {})),
        "preRenderCheck": pre_check_report,
    }
