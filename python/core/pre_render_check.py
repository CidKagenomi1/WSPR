import math
import random
from dataclasses import dataclass
import numpy as np

from .layout import estimate_string_width, split_words_preserving_braces


@dataclass
class LineWaveProfile:
    """Continuous organic baseline & margin wave profile across a full handwritten line."""
    line_width: float
    jitter: float
    indent_dx: float
    slant_px: float
    arc_sag_px: float
    wave1_amp: float
    wave1_freq: float
    wave1_phase: float
    wave2_amp: float
    wave2_freq: float
    wave2_phase: float
    word_bounce_px: float
    word_phase: float
    max_excursion_px: float

    def y_at(self, rel_x: float, word_idx: int = 0) -> float:
        if self.jitter <= 0.001:
            return 0.0
        span = max(140.0, float(self.line_width))
        t = max(0.0, min(1.0, rel_x / span))

        # Tilt anchored slightly inside the left start so left edge stays near baseline
        slant_y = (t - 0.25) * self.slant_px
        # Parabolic mid-line arch or sag
        arc_y = 4.0 * t * (1.0 - t) * self.arc_sag_px
        # Dual-frequency sinusoidal hand drift along the horizontal span
        wave_y = (
            self.wave1_amp * math.sin(rel_x * self.wave1_freq + self.wave1_phase)
            + self.wave2_amp * math.sin(rel_x * self.wave2_freq + self.wave2_phase)
        )
        # Subtle word-to-word baseline bounce
        word_y = self.word_bounce_px * math.sin(word_idx * 2.13 + self.word_phase)

        raw = slant_y + arc_y + wave_y + word_y
        cap = max(3.5, float(self.max_excursion_px))
        if abs(raw) > cap:
            raw = math.tanh(raw / cap) * cap
        return raw


def audit_and_enforce_wobble(
    profile: LineWaveProfile,
    jitter: float,
    line_spacing: int = 46,
) -> dict:
    """
    Samples a LineWaveProfile across 25 points and enforces a minimum crookedness
    ('agak bengkok-bengkok') threshold whenever jitter > 0.1 so lines never render flat.
    """
    if jitter <= 0.1:
        return {"ptp_y": 0.0, "std_y": 0.0, "indent_dx": profile.indent_dx, "enforced": False}

    eval_width = max(320.0, float(profile.line_width))
    ls_scale = min(1.0, max(0.45, line_spacing / 38.0))
    min_ptp = 5.5 * jitter * ls_scale
    min_std = 1.6 * jitter * ls_scale

    def _sample() -> tuple[float, float]:
        ys = [
            profile.y_at((eval_width * i) / 24.0, word_idx=i % 6)
            for i in range(25)
        ]
        ptp = max(ys) - min(ys)
        mean_y = sum(ys) / len(ys)
        var_y = sum((y - mean_y) ** 2 for y in ys) / len(ys)
        return ptp, math.sqrt(var_y)

    ptp_y, std_y = _sample()
    enforced = False
    attempts = 0
    while (ptp_y < min_ptp or std_y < min_std) and attempts < 4:
        enforced = True
        attempts += 1
        slant_sign = 1.0 if profile.slant_px >= 0 else -1.0
        if abs(profile.slant_px) < 4.5 * jitter * ls_scale:
            profile.slant_px = slant_sign * random.uniform(6.0, 9.0) * jitter * ls_scale
        else:
            profile.slant_px *= 1.25

        arc_sign = 1.0 if profile.arc_sag_px >= 0 else -1.0
        if abs(profile.arc_sag_px) < 3.5 * jitter * ls_scale:
            profile.arc_sag_px = arc_sign * random.uniform(4.0, 6.5) * jitter * ls_scale
        else:
            profile.arc_sag_px *= 1.22

        profile.wave1_amp = max(profile.wave1_amp * 1.25, 3.4 * jitter * ls_scale)
        profile.wave2_amp = max(profile.wave2_amp * 1.20, 1.8 * jitter * ls_scale)
        profile.word_bounce_px = max(profile.word_bounce_px * 1.15, 1.4 * jitter * ls_scale)
        ptp_y, std_y = _sample()

    return {
        "ptp_y": round(ptp_y, 2),
        "std_y": round(std_y, 2),
        "indent_dx": round(profile.indent_dx, 2),
        "enforced": enforced,
    }


def create_line_wave_profile(
    line_width: float,
    jitter: float,
    line_spacing: int = 46,
    paper_type: str = "plain",
    line_idx: int = 0,
    page_margin_phase: float = 0.0,
    is_onesheet: bool = False,
    intensity: float = 1.0,
) -> tuple[LineWaveProfile, dict]:
    """Creates and audits an organic LineWaveProfile for a single line or table cell."""
    eff_jitter = max(0.0, float(jitter)) * float(intensity)
    ls_scale = min(1.0, max(0.45, line_spacing / 38.0))
    is_lined = paper_type in ("folio", "notebook")
    paper_scale = 0.72 if is_lined else 1.0
    if is_onesheet:
        paper_scale *= 0.80

    # Slow page-level left-margin drift + per-line jitter
    margin_drift = math.sin(line_idx * 0.45 + page_margin_phase) * 5.5 * eff_jitter * paper_scale
    indent_dx = margin_drift + random.uniform(-6.0, 7.5) * eff_jitter * paper_scale
    if is_onesheet:
        indent_dx = max(-3.0, min(5.0, indent_dx * 0.5))
    else:
        indent_dx = max(-8.0, min(14.0, indent_dx))

    slant_mag = random.uniform(4.5, 9.2) * eff_jitter * ls_scale * paper_scale
    slant_px = random.choice((-1.0, 1.0)) * slant_mag
    arc_mag = random.uniform(3.2, 6.8) * eff_jitter * ls_scale * paper_scale
    arc_sag_px = random.choice((-1.0, 1.0)) * arc_mag

    wave1_amp = random.uniform(2.4, 4.6) * eff_jitter * ls_scale * paper_scale
    wave1_freq = random.uniform(0.013, 0.025)
    wave1_phase = random.uniform(0.0, math.pi * 2.0)

    wave2_amp = random.uniform(1.2, 2.6) * eff_jitter * ls_scale * paper_scale
    wave2_freq = random.uniform(0.042, 0.072)
    wave2_phase = random.uniform(0.0, math.pi * 2.0)

    word_bounce_px = random.uniform(1.0, 2.2) * eff_jitter * ls_scale * paper_scale
    word_phase = random.uniform(0.0, math.pi * 2.0)

    max_excursion_px = max(4.5, line_spacing * (0.22 if is_lined else 0.27)) * max(0.4, min(1.8, eff_jitter))

    profile = LineWaveProfile(
        line_width=max(160.0, float(line_width)),
        jitter=eff_jitter,
        indent_dx=indent_dx,
        slant_px=slant_px,
        arc_sag_px=arc_sag_px,
        wave1_amp=wave1_amp,
        wave1_freq=wave1_freq,
        wave1_phase=wave1_phase,
        wave2_amp=wave2_amp,
        wave2_freq=wave2_freq,
        wave2_phase=wave2_phase,
        word_bounce_px=word_bounce_px,
        word_phase=word_phase,
        max_excursion_px=max_excursion_px,
    )
    audit = audit_and_enforce_wobble(profile, eff_jitter, line_spacing=line_spacing)
    return profile, audit


def wrap_cell_text(
    cell_text: str,
    max_cell_w: float,
    char_size: int,
    manifest: dict,
    glyph_cache: dict,
) -> list[str]:
    """Wraps table cell text cleanly across lines without breaking braced math expressions."""
    clean = (cell_text or "").strip()
    if not clean:
        return [""]
    if estimate_string_width(clean, char_size, manifest, glyph_cache) <= max_cell_w:
        return [clean]

    words = split_words_preserving_braces(clean)
    if not words:
        return [clean]

    lines = []
    cur = ""
    for word in words:
        candidate = word if not cur else f"{cur} {word}"
        if estimate_string_width(candidate, char_size, manifest, glyph_cache) <= max_cell_w:
            cur = candidate
        else:
            if cur:
                lines.append(cur)
                cur = ""
            has_math = any(c in word for c in ("\\", "{", "}", "_", "^", "$")) or "~~" in word
            if not has_math and estimate_string_width(word, char_size, manifest, glyph_cache) > max_cell_w and len(word) > 5:
                rem = word
                while estimate_string_width(rem, char_size, manifest, glyph_cache) > max_cell_w and len(rem) > 4:
                    split_idx = max(3, int(len(rem) * 0.58))
                    lines.append(rem[:split_idx] + "-")
                    rem = rem[split_idx:]
                cur = rem
            else:
                cur = word
    if cur:
        lines.append(cur)
    return lines or [clean]


def prepare_table_layout(
    table_rows: list,
    max_width: int,
    char_size: int,
    line_spacing: int,
    manifest: dict,
    glyph_cache: dict,
    is_onesheet: bool = False,
) -> dict:
    """
    Pre-calculates guaranteed non-overflowing column widths, wrapped cell lines,
    and per-row pixel/line heights for a Markdown table block.
    """
    if not table_rows:
        return {
            "num_cols": 0,
            "col_widths": [],
            "table_w": 0.0,
            "table_char_size": char_size,
            "pad_cell": 16.0,
            "wrapped_rows": [],
            "row_px_heights": [],
            "row_line_spans": [],
            "total_lines": 0.0,
            "wrapped_cell_count": 0,
            "fits_width": True,
        }

    num_cols = max(len(r) for r in table_rows)
    norm_rows = [
        [r[c] if c < len(r) else "" for c in range(num_cols)]
        for r in table_rows
    ]

    usable_table_w = max(80.0, float(max_width) - 8.0)
    safety_factor = 1.12
    min_floor_font = 9 if is_onesheet else 13
    start_font = max(min_floor_font, int(char_size * 0.85))
    wrap_pref_font = max(10 if is_onesheet else 22, int(char_size * 0.64))

    def _measure_cols(t_size: int, p_cell: float) -> tuple[list[float], list[float]]:
        nat_w = [0.0] * num_cols
        min_w = [0.0] * num_cols
        min_col_floor = 20.0 if is_onesheet else 28.0
        for row in norm_rows:
            for c_idx in range(num_cols):
                val = row[c_idx].strip()
                w_full = estimate_string_width(val, t_size, manifest, glyph_cache) * safety_factor + p_cell
                if w_full > nat_w[c_idx]:
                    nat_w[c_idx] = w_full

                words = split_words_preserving_braces(val) if val else [""]
                w_tok_max = 0.0
                for tok in words:
                    wt = estimate_string_width(tok, t_size, manifest, glyph_cache) * safety_factor + p_cell
                    if wt > w_tok_max:
                        w_tok_max = wt
                if w_tok_max > min_w[c_idx]:
                    min_w[c_idx] = w_tok_max

        nat_w = [max(min_col_floor, w) for w in nat_w]
        min_w = [max(min_col_floor, min(nat_w[i], min_w[i])) for i in range(num_cols)]
        return nat_w, min_w

    table_char_size = start_font
    pad_cell = 12.0 if table_char_size < 22 else 22.0
    nat_widths, min_widths = _measure_cols(table_char_size, pad_cell)

    # First try moderate uniform scaling down to wrap_pref_font if single-line fits cleanly
    if sum(nat_widths) > usable_table_w:
        scale_est = usable_table_w / max(1.0, sum(nat_widths))
        candidate_font = max(wrap_pref_font, int(table_char_size * scale_est))
        if candidate_font < table_char_size:
            table_char_size = candidate_font
            pad_cell = 10.0 if table_char_size < 22 else 18.0
            nat_widths, min_widths = _measure_cols(table_char_size, pad_cell)

    # Allocate column widths within usable_table_w, shrinking wide columns first to enable wrapping
    col_widths = list(nat_widths)
    while sum(col_widths) > usable_table_w:
        excess = sum(col_widths) - usable_table_w
        slacks = [max(0.0, col_widths[i] - min_widths[i]) for i in range(num_cols)]
        total_slack = sum(slacks)
        if total_slack >= excess and total_slack > 0.01:
            for i in range(num_cols):
                if slacks[i] > 0:
                    delta = min(slacks[i], excess * (slacks[i] / total_slack))
                    col_widths[i] -= delta
            break
        if table_char_size > min_floor_font:
            table_char_size -= 1
            pad_cell = 9.0 if table_char_size < 20 else 16.0
            nat_widths, min_widths = _measure_cols(table_char_size, pad_cell)
            col_widths = list(nat_widths)
        else:
            if total_slack > 1.0:
                for i in range(num_cols):
                    col_widths[i] -= slacks[i]
            col_scale = usable_table_w / max(1.0, sum(col_widths))
            col_widths = [w * col_scale for w in col_widths]
            break

    # Final hard clamp so sum(col_widths) never exceeds usable_table_w
    if sum(col_widths) > usable_table_w:
        col_scale = usable_table_w / max(1.0, sum(col_widths))
        col_widths = [w * col_scale for w in col_widths]

    # Wrap cell text inside each allocated column width
    wrapped_rows = []
    wrapped_cell_count = 0
    for row in norm_rows:
        w_row = []
        for c_idx in range(num_cols):
            avail_text_w = max(14.0, col_widths[c_idx] - max(8.0, pad_cell * 0.65))
            lines = wrap_cell_text(row[c_idx], avail_text_w, table_char_size, manifest, glyph_cache)
            if len(lines) > 1:
                wrapped_cell_count += 1
            w_row.append(lines)
        wrapped_rows.append(w_row)

    # Compute per-row pixel and baseline heights so fractions & wrapped cells never clip borders
    row_px_heights = []
    row_line_spans = []
    row_pad_y = max(8, int(table_char_size * 0.42))
    frac_sub_h = max(line_spacing * 1.48, table_char_size * 2.15)
    math_sub_h = max(line_spacing * 0.96, table_char_size * 1.38)
    plain_sub_h = max(line_spacing * 0.84, table_char_size * 1.24)

    for w_row in wrapped_rows:
        max_cell_h = 0.0
        for cell_lines in w_row:
            ch = 0.0
            for sub in cell_lines:
                if r"\frac" in sub:
                    ch += frac_sub_h
                elif any(k in sub for k in ("_", "^", r"\sqrt", r"\overline", r"\bar", r"\vec", r"\hat", r"\tilde")):
                    ch += math_sub_h
                else:
                    ch += plain_sub_h
            if ch > max_cell_h:
                max_cell_h = ch
        row_h = max(float(line_spacing), max_cell_h + row_pad_y)
        row_px_heights.append(row_h)
        row_line_spans.append(row_h / max(1.0, float(line_spacing)))

    table_w = sum(col_widths)
    return {
        "num_cols": num_cols,
        "col_widths": col_widths,
        "table_w": table_w,
        "table_char_size": table_char_size,
        "pad_cell": pad_cell,
        "wrapped_rows": wrapped_rows,
        "row_px_heights": row_px_heights,
        "row_line_spans": row_line_spans,
        "total_lines": sum(row_line_spans),
        "wrapped_cell_count": wrapped_cell_count,
        "fits_width": table_w <= max_width + 0.5,
    }


def _slice_table_layout(full_layout: dict, row_indices: list[int], orig_rows: list) -> dict:
    """Slices a pre-computed table layout for multi-page table continuation."""
    return {
        "num_cols": full_layout["num_cols"],
        "col_widths": list(full_layout["col_widths"]),
        "table_w": full_layout["table_w"],
        "table_char_size": full_layout["table_char_size"],
        "pad_cell": full_layout["pad_cell"],
        "wrapped_rows": [full_layout["wrapped_rows"][i] for i in row_indices],
        "row_px_heights": [full_layout["row_px_heights"][i] for i in row_indices],
        "row_line_spans": [full_layout["row_line_spans"][i] for i in row_indices],
        "total_lines": sum(full_layout["row_line_spans"][i] for i in row_indices),
        "wrapped_cell_count": full_layout["wrapped_cell_count"],
        "fits_width": full_layout["fits_width"],
    }


def _split_table_across_pages(
    rows: list,
    layout: dict,
    cur_line_pos: float,
    lines_per_page: int,
) -> list[tuple[list, dict]]:
    """
    Splits a tall table into page-fitting chunks, repeating row 0 (header)
    on continuation chunks so no table rows are ever truncated.
    """
    n_rows = len(rows)
    if n_rows <= 1:
        return [(rows, layout)]

    row_spans = layout["row_line_spans"]
    total_span = sum(row_spans)
    remaining_on_cur = max(0.0, float(lines_per_page) - float(cur_line_pos))

    if total_span <= remaining_on_cur + 0.05:
        return [(rows, layout)]

    # If the entire table fits on a fresh page and fewer than header + 2 data rows fit here,
    # move the whole table cleanly to the next page without splitting.
    min_here = row_spans[0] + sum(row_spans[1:min(n_rows, 3)])
    if total_span <= float(lines_per_page) + 0.05 and remaining_on_cur < min_here:
        return [(rows, layout)]

    chunks = []
    idx = 1
    avail = remaining_on_cur if remaining_on_cur >= min_here else float(lines_per_page)
    while idx < n_rows:
        chunk_indices = [0]
        used = row_spans[0]
        while idx < n_rows:
            r_span = row_spans[idx]
            if used + r_span <= avail + 0.05 or len(chunk_indices) == 1:
                chunk_indices.append(idx)
                used += r_span
                idx += 1
            else:
                break
        chunk_rows = [rows[i] for i in chunk_indices]
        chunk_layout = _slice_table_layout(layout, chunk_indices, rows)
        chunks.append((chunk_rows, chunk_layout))
        avail = float(lines_per_page)

    return chunks


def inspect_and_prepare_document(
    blocks: list,
    usable_w: int,
    content_max_w: int,
    char_size: int,
    line_spacing: int,
    lines_per_page: int,
    jitter: float,
    paper_type: str,
    manifest: dict,
    glyph_cache: dict,
    is_onesheet: bool = False,
) -> tuple[list, dict]:
    """
    Pre-render inspection pass that runs before final rendering:
    1. Audits and pre-generates LineWaveProfile for every line/header so writing looks
       naturally crooked ('agak bengkok-bengkok') and never flat.
    2. Pre-calculates table widths, cell text wrapping, and fraction row heights so tables
       never clip past the right margin or collide vertically.
    3. Splits tall tables across page/column boundaries with repeated headers so no rows are dropped.
    """
    prepared_blocks = []
    line_audits = []
    table_reports = []
    tables_split = 0
    enforced_wobble_count = 0

    cur_line_pos = 0.0
    line_idx = 0
    page_margin_phase = random.uniform(0.0, math.pi * 2.0)

    for b in blocks:
        b_type = b["type"]

        if b_type == "table":
            rows = b.get("rows", [])
            layout = prepare_table_layout(
                table_rows=rows,
                max_width=content_max_w,
                char_size=char_size,
                line_spacing=line_spacing,
                manifest=manifest,
                glyph_cache=glyph_cache,
                is_onesheet=is_onesheet,
            )
            chunks = _split_table_across_pages(rows, layout, cur_line_pos, lines_per_page)
            if len(chunks) > 1:
                tables_split += 1

            for c_idx, (c_rows, c_layout) in enumerate(chunks):
                is_lined = paper_type in ("folio", "notebook")
                table_lines = c_layout["total_lines"]
                if is_lined:
                    needed = float(math.ceil(table_lines))
                else:
                    needed = float(table_lines) + (0.15 if is_onesheet else 0.25)
                if cur_line_pos + table_lines > lines_per_page + 0.05 and cur_line_pos > 0:
                    cur_line_pos = 0.0
                    page_margin_phase = random.uniform(0.0, math.pi * 2.0)

                prepared_blocks.append({
                    "type": "table",
                    "rows": c_rows,
                    "rowCount": len(c_rows),
                    "tableLayout": c_layout,
                    "isContinuation": c_idx > 0,
                    "linesNeeded": needed,
                })
                cur_line_pos += needed
                table_reports.append({
                    "cols": c_layout["num_cols"],
                    "rows": len(c_rows),
                    "tableWidth": round(c_layout["table_w"], 1),
                    "maxWidth": content_max_w,
                    "tableFontSize": c_layout["table_char_size"],
                    "wrappedCells": c_layout["wrapped_cell_count"],
                    "fitsWidth": c_layout["fits_width"],
                    "isContinuation": c_idx > 0,
                })
            continue

        if b_type == "line" and b.get("hasFrac") and (char_size >= 26 or is_onesheet):
            needed = 2.0 if (not is_onesheet or paper_type in ("folio", "notebook")) else 1.45
        elif b_type == "header" and is_onesheet and paper_type not in ("folio", "notebook"):
            needed = 1.2
        else:
            needed = 1.0

        if cur_line_pos + needed > lines_per_page + 0.05 and cur_line_pos > 0:
            cur_line_pos = 0.0
            page_margin_phase = random.uniform(0.0, math.pi * 2.0)

        new_b = dict(b)
        new_b["linesNeeded"] = needed
        if b_type in ("line", "header") and b.get("text"):
            est_w = estimate_string_width(b["text"], char_size, manifest, glyph_cache)
            eval_w = min(float(content_max_w), max(320.0, est_w))
            intensity = 0.72 if b_type == "header" else 1.0
            profile, audit = create_line_wave_profile(
                line_width=eval_w,
                jitter=jitter,
                line_spacing=line_spacing,
                paper_type=paper_type,
                line_idx=line_idx,
                page_margin_phase=page_margin_phase,
                is_onesheet=is_onesheet,
                intensity=intensity,
            )
            new_b["waveProfile"] = profile
            new_b["waveAudit"] = audit
            line_audits.append(audit)
            if audit.get("enforced"):
                enforced_wobble_count += 1
            line_idx += 1

        prepared_blocks.append(new_b)
        cur_line_pos += needed

    avg_ptp = round(sum(a["ptp_y"] for a in line_audits) / max(1, len(line_audits)), 2)
    min_ptp = round(min((a["ptp_y"] for a in line_audits), default=0.0), 2)
    avg_std = round(sum(a["std_y"] for a in line_audits) / max(1, len(line_audits)), 2)
    all_tables_fit = all(t["fitsWidth"] for t in table_reports)

    report = {
        "passed": all_tables_fit and (jitter <= 0.1 or not line_audits or min_ptp >= 2.0 * jitter),
        "linesChecked": len(line_audits),
        "wobbleEnforcedLines": enforced_wobble_count,
        "avgWaveSpanPx": avg_ptp,
        "minWaveSpanPx": min_ptp,
        "avgWaveStdPx": avg_std,
        "tablesChecked": len(table_reports),
        "tablesSplit": tables_split,
        "allTablesFitWidth": all_tables_fit,
        "tables": table_reports,
    }
    return prepared_blocks, report


def verify_rendered_page_bounds(
    paper_img,
    bg_paper_img,
    margin_right: int,
    margin_bottom: int,
) -> dict:
    """
    Post-composite pixel audit confirming no rendered ink or table border
    exceeds the right/bottom page margins or gets clipped at the page edge.
    """
    arr = np.array(paper_img, dtype=np.int16)
    bg = np.array(bg_paper_img, dtype=np.int16)
    diff = np.abs(arr - bg).max(axis=2) > 25

    h, w = diff.shape
    ys, xs = np.where(diff)
    if len(xs) == 0:
        return {
            "rightEdgeOk": True,
            "bottomEdgeOk": True,
            "rightMarginOk": True,
            "maxInkX": 0,
            "maxInkY": 0,
            "rightLimitX": w - margin_right,
            "bottomLimitY": h - margin_bottom,
        }

    max_x = int(xs.max())
    max_y = int(ys.max())
    right_limit_x = w - max(0, int(margin_right))
    bottom_limit_y = h - max(0, int(margin_bottom))

    # Allow tiny organic pen overshoot (+12px) inside right/bottom margin, never near paper edge
    return {
        "rightEdgeOk": max_x < (w - 6),
        "bottomEdgeOk": max_y < (h - 6),
        "rightMarginOk": max_x <= (right_limit_x + 12),
        "maxInkX": max_x,
        "maxInkY": max_y,
        "rightLimitX": right_limit_x,
        "bottomLimitY": bottom_limit_y,
    }
