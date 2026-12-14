import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Base paths (support PyInstaller frozen executable and development mode)
if getattr(sys, "frozen", False):
    ROOT_DIR = Path(sys.executable).resolve().parent
else:
    ROOT_DIR = Path(__file__).resolve().parent.parent.parent

env_path = ROOT_DIR / ".env"
if env_path.exists():
    load_dotenv(env_path)

_env_storage = os.environ.get("WSPR_STORAGE_DIR", "").strip()
STORAGE_DIR = Path(_env_storage).resolve() if _env_storage else (ROOT_DIR / "storage")
GLYPHS_DIR = STORAGE_DIR / "glyphs"
OUTPUT_DIR = STORAGE_DIR / "output"
UPLOADS_DIR = STORAGE_DIR / "uploads"
MANIFEST_PATH = GLYPHS_DIR / "manifest.json"

for d in [STORAGE_DIR, GLYPHS_DIR, OUTPUT_DIR, UPLOADS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

DEFAULT_CHAR_SEQUENCE = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789"
    ".,!?:;-()\"'/"
)

DESCENDERS = set("gjpqy,;")
ASCENDERS = set("bdfhkltABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?()")
SMALL_CHARS = set("acemnorsuvwxz.:-")

INK_COLORS = {
    "black": (28, 30, 38),
    "blue": (22, 62, 155),
    "darkblue": (16, 36, 96),
    "red": (168, 32, 42),
}

MATH_SYMBOLS_MAP = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\theta": "θ",
    r"\lambda": "λ", r"\mu": "μ", r"\pi": "π", r"\sigma": "σ",
    r"\omega": "ω", r"\epsilon": "ε", r"\varepsilon": "ε", r"\delta": "δ",
    r"\rho": "ρ", r"\phi": "φ", r"\varphi": "φ", r"\psi": "ψ",
    r"\tau": "τ", r"\eta": "η", r"\nu": "ν", r"\xi": "ξ",
    r"\zeta": "ζ", r"\chi": "χ", r"\kappa": "κ",
    r"\Gamma": "Γ", r"\Delta": "Δ", r"\Theta": "Θ", r"\Lambda": "Λ",
    r"\Sigma": "Σ", r"\Phi": "Φ", r"\Psi": "Ψ", r"\Omega": "Ω",
    r"\nabla": "∇", r"\infty": "∞",
    r"\approx": "≈", r"\cong": "≅", r"\simeq": "≃", r"\sim": "~",
    r"\propto": "∝", r"\le": "≤", r"\leq": "≤", r"\ge": "≥",
    r"\geq": "≥", r"\neq": "≠", r"\ne": "≠", r"\equiv": "≡",
    r"\pm": "±", r"\mp": "∓", r"\times": "×", r"\div": "÷",
    r"\cdot": "·", r"\ast": "*", r"\star": "⋆", r"\circ": "∘", r"\bullet": "•",
    r"\in": "∈", r"\notin": "∉", r"\subset": "⊂", r"\subseteq": "⊆",
    r"\supset": "⊃", r"\supseteq": "⊇", r"\cup": "∪", r"\cap": "∩",
    r"\emptyset": "∅", r"\varnothing": "∅", r"\setminus": "\\",
    r"\to": "→", r"\rightarrow": "→", r"\leftarrow": "←",
    r"\leftrightarrow": "↔", r"\Rightarrow": "⇒", r"\Leftrightarrow": "⇔",
    r"\implies": "⇒", r"\iff": "⇔", r"\mapsto": "↦",
    r"\sum": "∑", r"\prod": "∏", r"\int": "∫", r"\oint": "∮",
    r"\partial": "∂", r"\forall": "∀", r"\exists": "∃",
    r"\neg": "¬", r"\land": "∧", r"\lor": "∨",
    r"\therefore": "∴", r"\because": "∵", r"\angle": "∠",
    r"\perp": "⊥", r"\parallel": "∥",
    r"\lfloor": "⌊", r"\rfloor": "⌋", r"\lceil": "⌈", r"\rceil": "⌉",
    r"\cdots": "⋯", r"\ldots": "…", r"\dots": "…",
    r"\degree": "°",
}
