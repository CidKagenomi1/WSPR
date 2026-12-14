import re
import random
from .config import SMALL_CHARS, ASCENDERS, DESCENDERS, MATH_SYMBOLS_MAP
from .glyph_storage import get_char_glyph

_WRAPPER_COMMANDS = (
    r"\operatorname", r"\boldsymbol", r"\mathrm", r"\mathbf", r"\mathit",
    r"\mathcal", r"\mathbb", r"\mathsf", r"\mathtt", r"\textbf",
    r"\textit", r"\textrm", r"\text", r"\mbox",
)

_MATH_FUNC_RE = re.compile(
    r"\\(arcsin|arccos|arctan|sinh|cosh|tanh|sin|cos|tan|sec|csc|cot|"
    r"log|ln|lg|lim|det|max|min|sup|inf|pmod|bmod|mod|gcd|exp|deg|arg|Pr)(?![a-zA-Z])"
)

_MATRIX_ENV_RE = re.compile(
    r"\\begin\{(bmatrix|pmatrix|matrix|vmatrix|Vmatrix|Bmatrix|smallmatrix)\}(.*?)\\end\{\1\}",
    re.DOTALL,
)

_SORTED_SYMBOL_PATTERNS = []
for _sym, _uchar in sorted(MATH_SYMBOLS_MAP.items(), key=lambda kv: len(kv[0]), reverse=True):
    if _sym[-1].isalpha():
        _SORTED_SYMBOL_PATTERNS.append((re.compile(re.escape(_sym) + r"(?![a-zA-Z])"), _uchar))
    else:
        _SORTED_SYMBOL_PATTERNS.append((re.compile(re.escape(_sym)), _uchar))


def extract_balanced_braces(text: str, start_brace_idx: int) -> tuple:
    """Given index of '{', returns (inner_content, index_after_closing_brace)."""
    if start_brace_idx >= len(text) or text[start_brace_idx] != '{':
        return None, start_brace_idx
    depth = 0
    for i in range(start_brace_idx, len(text)):
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
            if depth == 0:
                return text[start_brace_idx + 1:i], i + 1
    return None, start_brace_idx


def _format_latex_matrix(match) -> str:
    env = match.group(1)
    body = match.group(2).strip()
    rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
    formatted_rows = []
    for row in rows:
        cells = [c.strip() for c in row.split("&")]
        formatted_rows.append(", ".join(cells))
    inner = "; ".join(formatted_rows)
    if env == "pmatrix":
        return f"({inner})"
    if env in ("vmatrix", "Vmatrix"):
        return f"|{inner}|"
    return f"[{inner}]"


def _unwrap_command_braces(text: str, cmd: str) -> str:
    """Removes `cmd{...}` wrapper while preserving inner content, handling nested braces."""
    cmd_len = len(cmd)
    out = []
    idx = 0
    n = len(text)
    while idx < n:
        pos = text.find(cmd, idx)
        if pos == -1:
            out.append(text[idx:])
            break
        # Ensure cmd is not a prefix of a longer command
        after = pos + cmd_len
        if after < n and text[after].isalpha():
            out.append(text[idx:after])
            idx = after
            continue
        brace_pos = after
        while brace_pos < n and text[brace_pos] == " ":
            brace_pos += 1
        if brace_pos < n and text[brace_pos] == "{":
            inner, end_idx = extract_balanced_braces(text, brace_pos)
            if inner is not None:
                out.append(text[idx:pos])
                out.append(_unwrap_command_braces(inner, cmd))
                idx = end_idx
                continue
        out.append(text[idx:after])
        idx = after
    return "".join(out)


def clean_math_syntax(text: str) -> str:
    """
    Normalizes LaTeX math wrappers, matrices, spacing, functions, and symbols
    into clean printable text + WSPR 2D tokens without prefix collisions.
    """
    if not text:
        return text

    # Preserve escaped literal \$ before stripping LaTeX math delimiters
    dollar_placeholder = "__WSPR_ESCAPED_DOLLAR__"
    text = text.replace(r"\$", dollar_placeholder)

    # 1. Strip display/inline math delimiters ($$...$$, \[...\], \(...\), $...$)
    text = re.sub(r"\$\$(.*?)\$\$", lambda m: m.group(1).strip(), text, flags=re.DOTALL)
    text = re.sub(r"\\\[(.*?)\\\]", lambda m: m.group(1).strip(), text, flags=re.DOTALL)
    text = re.sub(r"\\\((.*?)\\\)", lambda m: m.group(1).strip(), text, flags=re.DOTALL)
    text = re.sub(
        r"(?<!\\)\$([^$\n]+?)(?<!\\)\$",
        lambda m: m.group(1).strip(),
        text,
    )
    # Strip any remaining stray/unmatched LaTeX $ delimiters (preserving currency like $50)
    text = text.replace("$$", "")
    text = re.sub(r"(?<!\\)\$(?!\d)", "", text)
    text = text.replace(dollar_placeholder, "$")

    # Normalize \dfrac / \tfrac to \frac and wide accents to standard accents
    text = re.sub(r"\\(?:d|t)frac(?![a-zA-Z])", r"\\frac", text)
    text = re.sub(r"\\widehat(?![a-zA-Z])", r"\\hat", text)
    text = re.sub(r"\\widetilde(?![a-zA-Z])", r"\\tilde", text)

    # 2. Convert inline LaTeX matrices into compact [a, b; c, d] notation
    text = _MATRIX_ENV_RE.sub(_format_latex_matrix, text)

    # 3. Remove delimiter sizing commands (\left, \right, \bigl, etc.) & unescape braces
    text = re.sub(r"\\(?:left|right|[bB]igg?[lr]?)\s*\.", "", text)
    text = re.sub(r"\\(?:left|right|[bB]igg?[lr]?)(?![a-zA-Z])", "", text)
    text = text.replace(r"\{", "{").replace(r"\}", "}")
    text = text.replace(r"\|", "‖")

    # 4. Unwrap text/font commands (\text{...}, \mathrm{...}, \mathbf{...}, etc.)
    for cmd in _WRAPPER_COMMANDS:
        if cmd in text:
            text = _unwrap_command_braces(text, cmd)

    # 5. Clean LaTeX spacing commands
    text = re.sub(r"\\(?:qquad|quad)(?![a-zA-Z])", "  ", text)
    text = re.sub(r" *\\[,;:] *", " ", text)
    text = re.sub(r" *\\! *", "", text)

    # 6. Strip backslash from standard function names (\sin, \cos, \lim, \det, etc.)
    text = _MATH_FUNC_RE.sub(r"\1", text)

    # 7. Replace symbols in descending key-length order with command boundary checks
    for pattern, uchar in _SORTED_SYMBOL_PATTERNS:
        text = pattern.sub(lambda _m, u=uchar: u, text)

    return text


def tokenize_math(text: str) -> list:
    """
    Parses a string into a 2D structured token list:
    - ('text', str)
    - ('strike', inner_tokens)
    - ('overline', inner_tokens)
    - ('hat', inner_tokens)
    - ('tilde', inner_tokens)
    - ('frac', num_tokens, den_tokens)
    - ('sqrt', inner_tokens)
    - ('sub', str)
    - ('sup', str)
    Supports arbitrary nested LaTeX braces, subscripts in fractions, radicals, etc.
    """
    text = clean_math_syntax(text)
    tokens = []
    idx = 0
    cur_text = ""

    while idx < len(text):
        # 1. Strikethrough ~~strike~~
        if text[idx:idx+2] == "~~":
            end_s = text.find("~~", idx + 2)
            if end_s != -1:
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append(('strike', tokenize_math(text[idx+2:end_s])))
                idx = end_s + 2
                continue

        # 2. Overline / Bar / Vector / Hat / Tilde (\overline{...}, \bar{...}, \vec{...}, \hat{...}, \tilde{...})
        if text[idx:idx+9] == r"\overline" and idx + 9 < len(text) and text[idx+9] == "{":
            inner, end_idx = extract_balanced_braces(text, idx + 9)
            if inner is not None:
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append(('overline', tokenize_math(inner)))
                idx = end_idx
                continue

        if text[idx:idx+4] in (r"\bar", r"\vec", r"\hat") and idx + 4 < len(text):
            cmd = text[idx:idx+4]
            t_kind = 'hat' if cmd == r"\hat" else 'overline'
            if text[idx+4] == "{":
                inner, end_idx = extract_balanced_braces(text, idx + 4)
                if inner is not None:
                    if cur_text:
                        tokens.append(('text', cur_text))
                        cur_text = ""
                    tokens.append((t_kind, tokenize_math(inner)))
                    idx = end_idx
                    continue
            elif text[idx+4] == " " and idx + 5 < len(text) and text[idx+5].isalnum():
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append((t_kind, [('text', text[idx+5])]))
                idx += 6
                continue

        if text[idx:idx+6] == r"\tilde" and idx + 6 < len(text):
            if text[idx+6] == "{":
                inner, end_idx = extract_balanced_braces(text, idx + 6)
                if inner is not None:
                    if cur_text:
                        tokens.append(('text', cur_text))
                        cur_text = ""
                    tokens.append(('tilde', tokenize_math(inner)))
                    idx = end_idx
                    continue
            elif text[idx+6] == " " and idx + 7 < len(text) and text[idx+7].isalnum():
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append(('tilde', [('text', text[idx+7])]))
                idx += 8
                continue

        # 3. Fraction \frac{num}{den}
        if text[idx:idx+5] == r"\frac" and idx + 5 < len(text) and text[idx+5] == "{":
            num, n_idx = extract_balanced_braces(text, idx + 5)
            if num is not None and n_idx < len(text) and text[n_idx] == "{":
                den, end_idx = extract_balanced_braces(text, n_idx)
                if den is not None:
                    if cur_text:
                        tokens.append(('text', cur_text))
                        cur_text = ""
                    tokens.append(('frac', tokenize_math(num), tokenize_math(den)))
                    idx = end_idx
                    continue

        # 4. Square root \sqrt{inner}
        if text[idx:idx+5] == r"\sqrt" and idx + 5 < len(text) and text[idx+5] == "{":
            inner, end_idx = extract_balanced_braces(text, idx + 5)
            if inner is not None:
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append(('sqrt', tokenize_math(inner)))
                idx = end_idx
                continue

        # 5. Subscripts _{...} or _x
        if text[idx:idx+2] == "_{":
            inner, end_idx = extract_balanced_braces(text, idx + 1)
            if inner is not None:
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append(('sub', inner))
                idx = end_idx
                continue
        elif text[idx] == "_" and idx + 1 < len(text) and text[idx+1] not in (" ", "{", "_"):
            if cur_text:
                tokens.append(('text', cur_text))
                cur_text = ""
            tokens.append(('sub', text[idx+1]))
            idx += 2
            continue

        # 6. Superscripts ^{...} or ^x
        if text[idx:idx+2] == "^{":
            inner, end_idx = extract_balanced_braces(text, idx + 1)
            if inner is not None:
                if cur_text:
                    tokens.append(('text', cur_text))
                    cur_text = ""
                tokens.append(('sup', inner))
                idx = end_idx
                continue
        elif text[idx] == "^" and idx + 1 < len(text) and text[idx+1] not in (" ", "{", "^"):
            if cur_text:
                tokens.append(('text', cur_text))
                cur_text = ""
            tokens.append(('sup', text[idx+1]))
            idx += 2
            continue

        cur_text += text[idx]
        idx += 1

    if cur_text:
        tokens.append(('text', cur_text))

    return tokens


def measure_token_width(token: tuple, char_size: int, manifest: dict, glyph_cache: dict) -> float:
    t_type = token[0]
    if t_type == "text":
        return estimate_string_width(token[1], char_size, manifest, glyph_cache)
    elif t_type in ("strike", "overline", "hat", "tilde"):
        extra = 2.0 if t_type in ("overline", "hat", "tilde") else 0.0
        return measure_tokens_width(token[1], char_size, manifest, glyph_cache) + extra
    elif t_type == "sub":
        return estimate_string_width(token[1], int(char_size * 0.62), manifest, glyph_cache)
    elif t_type == "sup":
        return estimate_string_width(token[1], int(char_size * 0.62), manifest, glyph_cache)
    elif t_type == "sqrt":
        hook_w = max(10, round(char_size * 0.45))
        inner_size = max(10, int(char_size * 0.88))
        return measure_tokens_width(token[1], inner_size, manifest, glyph_cache) + hook_w + 9.0
    elif t_type == "frac":
        sub_size = max(8, round(char_size * 0.62))
        nw = measure_tokens_width(token[1], sub_size, manifest, glyph_cache)
        dw = measure_tokens_width(token[2], sub_size, manifest, glyph_cache)
        pad_bar = 8.0 if char_size < 24 else 16.0
        gap = 4.0 if char_size < 24 else 8.0
        return max(nw, dw) + pad_bar + gap
    return 0.0


def measure_tokens_width(tokens: list, char_size: int, manifest: dict, glyph_cache: dict) -> float:
    return sum(measure_token_width(t, char_size, manifest, glyph_cache) for t in tokens)


def generate_realistic_typo(word: str) -> str:
    """
    Produces a realistic human handwriting typo for `word`.
    Types of common handwriting slips:
    1. Transpose two adjacent letters in the middle (e.g. 'dengan' -> 'dnegan')
    2. Omit a letter or drop a vowel (e.g. 'persamaan' -> 'pesamaan')
    3. Double an internal letter (e.g. 'matriks' -> 'matriiks')
    4. Slip to a neighbor/similar letter (e.g. 'm' <-> 'n', 'u' <-> 'v', 'a' <-> 'e')
    """
    clean = word.rstrip('.,!?;:)')
    trailing = word[len(clean):]
    leading = ""
    while clean and clean[0] in "('\"[":
        leading += clean[0]
        clean = clean[1:]

    if len(clean) < 4 or clean.startswith('\\') or clean.startswith('http'):
        return word

    chars = list(clean)
    method = random.choices(['swap', 'drop', 'double', 'slip'], weights=[0.40, 0.25, 0.20, 0.15])[0]

    if method == 'swap' and len(chars) >= 4:
        idx = random.randint(1, len(chars) - 2)
        chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
    elif method == 'drop' and len(chars) >= 5:
        idx = random.randint(1, len(chars) - 2)
        del chars[idx]
    elif method == 'double' and len(chars) >= 4:
        idx = random.randint(1, len(chars) - 2)
        chars.insert(idx, chars[idx])
    elif method == 'slip' and len(chars) >= 4:
        slips = {
            'm': 'n', 'n': 'm', 'u': 'v', 'v': 'u',
            'i': 'e', 'e': 'a', 'a': 'e', 'c': 's',
            's': 'c', 'p': 'b', 'b': 'd', 'd': 'b',
            'k': 'c', 'g': 'q'
        }
        candidates = [i for i, c in enumerate(chars[1:-1], 1) if c.lower() in slips]
        if candidates:
            idx = random.choice(candidates)
            c = chars[idx]
            rep = slips[c.lower()]
            chars[idx] = rep.upper() if c.isupper() else rep
        else:
            idx = random.randint(1, len(chars) - 2)
            chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]

    res = "".join(chars)
    if res == clean:
        idx = max(1, len(chars) // 2)
        chars[idx], chars[idx - 1] = chars[idx - 1], chars[idx]
        res = "".join(chars)

    return f"{leading}{res}{trailing}"


def apply_natural_typos(text: str, typo_rate: float) -> str:
    """
    Injects natural human typos with pen scratch-outs (~~typo~~ correct)
    at the specified probability rate (typo_rate).
    Preserves:
    - Markdown tables (| ... |)
    - Code blocks / indentations
    - Existing strikethroughs (~~...~~)
    - Math formulas with LaTeX commands (\\frac, \\sqrt, etc.)
    """
    if typo_rate <= 0.001:
        return text

    new_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        # Skip tables, separators, or lines starting with code/header markdown
        if stripped.startswith('|') or stripped.startswith('```') or stripped.startswith('#'):
            new_lines.append(line)
            continue

        words = line.split(' ')
        new_words = []
        for w in words:
            # Skip empty, math formulas, commands, or already struck words
            if (
                not w
                or len(w) < 4
                or '~~' in w
                or '\\' in w
                or '{' in w
                or '}' in w
                or '_' in w
                or '^' in w
                or '$' in w
                or w.startswith('http')
            ):
                new_words.append(w)
                continue

            # Check if this word gets a natural typo
            if random.random() < typo_rate:
                typo_word = generate_realistic_typo(w)
                # Form: ~~typo~~ real_word
                new_words.append(f"~~{typo_word}~~ {w}")
            else:
                new_words.append(w)

        new_lines.append(' '.join(new_words))

    return '\n'.join(new_lines)


def estimate_string_width(text_str: str, char_size: int, manifest: dict, glyph_cache: dict) -> float:
    """Accurately estimate rendered pixel width of a string (plain text, math formula, or code)."""
    if any(k in text_str for k in ["\\frac", "\\sqrt", "\\bar", "\\overline", "\\vec", "\\hat", "\\tilde", "_", "^", "\\", "~~", "$"]):
        try:
            tokens = tokenize_math(text_str)
            return measure_tokens_width(tokens, char_size, manifest, glyph_cache)
        except Exception:
            pass

    total_w = 0.0
    for ch in text_str:
        if ch == " ":
            total_w += char_size * 0.56
            continue
        if ch == "\t":
            total_w += char_size * 2.05
            continue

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

        target_h = max(8, round(char_size * rel_scale * 1.04))
        aspect = base_glyph.width / max(1, base_glyph.height)
        target_w = max(5, round(target_h * aspect))
        # Account for PIL rotate(..., expand=True) width expansion (~sin(5 deg) * target_h)
        expanded_w = target_w + target_h * 0.11
        total_w += expanded_w * 0.90 + (char_size * 0.085)
    return total_w


def is_table_separator(line: str) -> bool:
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    return len(cells) > 0 and all(set(c).issubset({'-', ':', ' '}) for c in cells if c)


def split_words_preserving_braces(text: str) -> list:
    """Splits a line into words by whitespace, but preserves expressions inside { ... } together."""
    words = []
    cur = []
    depth = 0
    for ch in text:
        if ch == '{':
            depth += 1
            cur.append(ch)
        elif ch == '}':
            if depth > 0:
                depth -= 1
            cur.append(ch)
        elif ch == ' ' and depth == 0:
            if cur:
                words.append(''.join(cur))
                cur = []
        else:
            cur.append(ch)
    if cur:
        words.append(''.join(cur))
    return words


def _emit_line_block(blocks: list, line_text: str):
    blocks.append({
        'type': 'line',
        'text': line_text,
        'hasFrac': (r'\frac' in line_text),
    })


def parse_document_blocks(text: str, usable_width: int, char_size: int, manifest: dict | None = None, glyph_cache: dict | None = None) -> list:
    """
    Parses full document text into structured printable units:
    - {'type': 'line', 'text': str, 'hasFrac': bool}
    - {'type': 'header', 'text': str}
    - {'type': 'divider'}
    - {'type': 'table', 'rows': list_of_row_cells, 'rowCount': int}
    """
    if manifest is None:
        manifest = {}
    if glyph_cache is None:
        glyph_cache = {}

    text = clean_math_syntax(text)
    raw_lines = text.splitlines()
    blocks = []
    idx = 0

    while idx < len(raw_lines):
        line = raw_lines[idx]
        stripped = line.strip()

        # Check for horizontal divider line (e.g. '---', '***', '___')
        if stripped in ('---', '***', '___', '======'):
            blocks.append({'type': 'divider'})
            idx += 1
            continue

        # Check for section header (e.g. '[BAB 1: MATRIKS]', '# Judul', '## Subtopik', '=== RUMUS ===')
        is_header = False
        hdr_text = stripped
        if stripped.startswith('#'):
            is_header = True
            hdr_text = stripped.lstrip('#').strip()
        elif stripped.startswith('[') and stripped.endswith(']') and len(stripped) > 2:
            is_header = True
            hdr_text = stripped[1:-1].strip()
        elif stripped.startswith('===') and stripped.endswith('===') and len(stripped) > 6:
            is_header = True
            hdr_text = stripped.strip('=').strip()

        if is_header:
            blocks.append({'type': 'header', 'text': hdr_text})
            idx += 1
            continue

        # Check if start of a Markdown / ASCII table
        if stripped.startswith('|') and stripped.endswith('|') and stripped.count('|') >= 2:
            table_rows = []
            while idx < len(raw_lines) and raw_lines[idx].strip().startswith('|') and raw_lines[idx].strip().endswith('|'):
                cur_line = raw_lines[idx].strip()
                if not is_table_separator(cur_line):
                    cells = [c.strip() for c in cur_line[1:-1].split('|')]
                    table_rows.append(cells)
                idx += 1
            if table_rows:
                blocks.append({
                    'type': 'table',
                    'rows': table_rows,
                    'rowCount': len(table_rows)
                })
            continue

        # Regular empty line
        if not stripped:
            _emit_line_block(blocks, '')
            idx += 1
            continue

        # Wrap line according to column or page width
        safe_margin = 20 if usable_width < 600 else 36
        safe_width = max(60, usable_width - safe_margin)
        leading_spaces = len(line) - len(line.lstrip(" "))
        indent_str = " " * min(leading_spaces, 16)
        words = split_words_preserving_braces(stripped)

        current_line = indent_str
        for word in words:
            if not current_line.strip():
                candidate = current_line + word
            else:
                candidate = current_line + " " + word

            if estimate_string_width(candidate, char_size, manifest, glyph_cache) <= safe_width:
                current_line = candidate
            else:
                if current_line.strip():
                    _emit_line_block(blocks, current_line)
                    prefix = ""
                else:
                    prefix = indent_str

                has_math_syntax = any(c in word for c in ('\\', '{', '}', '_', '^', '$')) or '~~' in word
                if not has_math_syntax:
                    while estimate_string_width(word, char_size, manifest, glyph_cache) > safe_width and len(word) > 4:
                        split_idx = max(3, int(len(word) * 0.6))
                        _emit_line_block(blocks, prefix + word[:split_idx] + "-")
                        prefix = ""
                        word = word[split_idx:]
                current_line = prefix + word

        if current_line:
            _emit_line_block(blocks, current_line)
        idx += 1

    return blocks
