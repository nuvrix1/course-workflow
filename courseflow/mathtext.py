"""A bounded math grammar rendered to native, accessible MathML."""

import re
import unicodedata
from html import escape

from .common import Problem, require

SYMBOLS = {
    "times": "×", "cdot": "·", "div": "÷", "pm": "±", "parallel": "∥",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "approx": "≈",
    "simeq": "≃", "cong": "≅", "propto": "∝", "infty": "∞", "partial": "∂",
    "sum": "∑", "prod": "∏", "int": "∫", "ldots": "…", "cdots": "⋯", "prime": "′",
    "to": "→", "gets": "←", "leftarrow": "←", "leftrightarrow": "↔", "Rightarrow": "⇒",
    "implies": "⟹", "iff": "⟺", "longrightarrow": "⟶", "longleftrightarrow": "⟷",
    "Longrightarrow": "⟹", "Longleftrightarrow": "⟺", "uparrow": "↑", "downarrow": "↓",
    "mapsto": "↦", "longmapsto": "⟼", "in": "∈", "notin": "∉", "mid": "∣",
    "cap": "∩", "cup": "∪", "subseteq": "⊆", "setminus": "∖", "varnothing": "∅",
    "exists": "∃", "forall": "∀", "perp": "⊥", "ell": "ℓ", "langle": "⟨", "rangle": "⟩",
    "oplus": "⊕", "bigoplus": "⨁", "otimes": "⊗", "odot": "⊙", "circ": "∘", "star": "⋆",
    "Delta": "Δ", "Omega": "Ω", "Phi": "Φ", "pi": "π", "theta": "θ", "tau": "τ",
    "omega": "ω", "mu": "μ", "alpha": "α", "beta": "β", "sigma": "σ", "lambda": "λ",
    "rho": "ρ", "phi": "φ", "epsilon": "ε", "gamma": "γ", "eta": "η", "psi": "ψ",
    "delta": "δ", "sin": "sin", "cos": "cos", "log": "log", "ln": "ln",
    "min": "min", "max": "max", "ker": "ker", "deg": "deg", "dim": "dim", "det": "det",
    "|": "‖", "{": "{", "}": "}", "#": "#", "%": "%",
}
SPACES = {r"\,": "0.17", r"\;": "0.28", "\\ ": "0.33", r"\quad": "1", r"\qquad": "2"}
ACCENTS = {r"\bar": "¯", r"\overline": "¯", r"\widetilde": "~"}
ALPHABETS = {
    r"\mathbb": "DOUBLE-STRUCK", r"\mathcal": "SCRIPT",
    r"\mathsf": "SANS-SERIF", r"\mathbf": "BOLD",
}
TOKENS = re.compile(
    r"\\(?:text|operatorname|begin|end)\{[^{}]*\}|\\(?:[A-Za-z]+|.)|[0-9]+(?:\.[0-9]+)?|\S"
)


def styled_letter(style, value):
    """Use Unicode math alphabets since browsers only implement mathvariant=normal."""
    require(re.fullmatch("[a-zA-Z0-9]", value), "Expected one letter or digit")
    suffix = unicodedata.name(value).replace("LATIN ", "").replace("LETTER ", "")
    for prefix in ("MATHEMATICAL ", ""):
        try:
            letter = unicodedata.lookup(prefix + style + " " + suffix)
        except KeyError:
            continue
        tag = "mn" if value.isdigit() else "mi"
        return f'<{tag} mathvariant="normal">{letter}</{tag}>'
    raise Problem("Character unavailable in this math alphabet")


class Formula:
    def __init__(self, value):
        require(len(value) <= 8192, "Expected a short math expression")
        self.tokens = TOKENS.findall(value)
        require(0 < len(self.tokens) <= 300, "Expected a short math expression")
        self.i = 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def pop(self):
        token = self.peek()
        require(token is not None, "Incomplete math expression")
        self.i += 1
        return token

    def argument(self, depth):
        # A bare digit is one TeX argument even when followed by another digit.
        # For instance, \frac12 means one half and \frac{12}3 means twelve thirds.
        token = self.peek()
        if token and token.isascii() and token.isdigit() and len(token) > 1:
            self.tokens[self.i] = token[1:]
            return f"<mn>{token[0]}</mn>"
        return self.atom(depth + 1)

    def matrix(self, start, depth):
        require(start in (r"\begin{pmatrix}", r"\begin{array}"), "Unsupported matrix environment")
        end = start.replace("begin", "end")
        columns = divider = None
        if start == r"\begin{array}":
            require(self.pop() == "{", "Specify array columns")
            spec = ""
            while self.peek() != "}":
                spec += self.pop()
            self.pop()
            require(re.fullmatch(r"c+(?:\|c+)?", spec), "Use centered array columns")
            columns, divider = spec.count("c"), spec.find("|")
        rows = []
        while True:
            cells = []
            while True:
                cell = self.row(depth + 1, stops=("&", r"\\", end))
                border = ' style="border-left:0.06em solid"' if len(cells) == divider else ""
                cells.append(f"<mtd{border}>{cell}</mtd>")
                if self.peek() != "&":
                    break
                self.pop()
            columns = columns or len(cells)
            require(len(cells) == columns, "Inconsistent matrix row width")
            rows.append("<mtr>" + "".join(cells) + "</mtr>")
            if self.pop() == end:
                break
        table = "<mtable>" + "".join(rows) + "</mtable>"
        if start == r"\begin{pmatrix}":
            return "<mrow><mo>(</mo>" + table + "<mo>)</mo></mrow>"
        return table

    def fence(self):
        value = self.pop()
        require(value not in ("{", "}"), "Escape literal braces")
        if value.startswith("\\"):
            value = SYMBOLS.get(value[1:])
        require(value in ("(", ")", "[", "]", "{", "}", "|", "‖", "⟨", "⟩"), "Expected a fence")
        return f'<mo stretchy="true">{value}</mo>'

    def atom(self, depth, upright=False):
        require(depth < 32, "Group fewer nested expressions")
        value = self.pop()
        if value == "{":
            group = self.row(depth + 1, upright=upright)
            require(self.pop() == "}", "Unbalanced braces")
            return group
        if value in (r"\frac", r"\tfrac", r"\binom"):
            top, bottom = self.argument(depth), self.argument(depth)
            if value == r"\binom":
                column = f'<mfrac linethickness="0">{top}{bottom}</mfrac>'
                return f"<mrow><mo>(</mo>{column}<mo>)</mo></mrow>"
            return f"<mfrac>{top}{bottom}</mfrac>"
        if value == r"\sqrt":
            return f"<msqrt>{self.atom(depth + 1)}</msqrt>"
        if value.startswith(r"\begin{"):
            return self.matrix(value, depth)
        if value == r"\left":
            left = self.fence()
            body = self.row(depth + 1, stops=(r"\right",))
            require(self.pop() == r"\right", "Missing right fence")
            return f"<mrow>{left}{body}{self.fence()}</mrow>"
        if value == r"\big":
            return self.fence()
        if value in ACCENTS:
            accent = f'<mo stretchy="true">{ACCENTS[value]}</mo>'
            return f'<mover accent="true">{self.atom(depth + 1)}{accent}</mover>'
        if value == r"\underbrace":
            body = self.atom(depth + 1)
            mark = f'<munder accentunder="true">{body}<mo stretchy="true">⏟</mo></munder>'
            if self.peek() == "_":
                self.pop()
                return f"<munder>{mark}{self.atom(depth + 1)}</munder>"
            return mark
        if value in (r"\stackrel", r"\overset", r"\xrightarrow"):
            label = self.atom(depth + 1)
            base = (
                '<mo stretchy="true">⟶</mo>' if value == r"\xrightarrow" else self.atom(depth + 1)
            )
            return f'<mover accent="false">{base}{label}</mover>'
        if value in SPACES:
            return f'<mspace width="{SPACES[value]}em"/>'
        if value.startswith(r"\text{"):
            return f"<mtext>{escape(value[6:-1])}</mtext>"
        if value.startswith(r"\operatorname{"):
            name = value[len(r"\operatorname{"):-1]
            require(re.fullmatch("[A-Za-z]+", name), "Expected an operator name")
            return f'<mi mathvariant="normal">{name}</mi>'
        if value in ALPHABETS:
            letter = self.pop()
            if letter == "{":
                letter = self.pop()
                require(self.pop() == "}", "Expected one styled character")
            return styled_letter(ALPHABETS[value], letter)
        if value == r"\mathrm":
            return self.atom(depth + 1, upright=True)
        require(value not in ("^", "_", "}", "'"), "A script needs a base")
        if value.startswith("\\"):
            name = value[1:]
            if name not in SYMBOLS:
                raise Problem(f"Unsupported math command {name!r}")
            value = SYMBOLS[name]
        if value == "-":
            value = "−"
        kind = "mn" if value[0].isdigit() else "mi" if value.isalpha() else "mo"
        variant = ' mathvariant="normal"' if upright and kind == "mi" else ""
        return f"<{kind}{variant}>{escape(value)}</{kind}>"

    def row(self, depth=0, *, stops=(), upright=False, hidden=False):
        require(depth < 32, "Group fewer nested expressions")
        units = []
        while self.peek() not in (None, "}", *stops):
            # Keep the same row, operator spacing and stretchy delimiters
            # across reveals. Wrapping a suffix in mphantom changes all three.
            if self.peek() == r"\phantom":
                self.pop()
                require(self.pop() == "{", "Group a hidden expression")
                units.append(self.row(depth + 1, upright=upright, hidden=True))
                require(self.pop() == "}", "Unbalanced hidden expression")
                continue
            if self.peek() == r"\rm":
                self.pop()
                upright = True
            base = self.atom(depth, upright)
            scripts = {}
            while self.peek() in ("^", "_", "'"):
                which = self.pop()
                prime = which == "'"
                if prime:
                    which = "^"
                require(which not in scripts, "Group a repeated superscript or subscript")
                scripts[which] = "<mo>′</mo>" if prime else self.atom(depth + 1)
            if scripts:
                tag = "msubsup" if len(scripts) == 2 else "msub" if "_" in scripts else "msup"
                base = f"<{tag}>{base}{scripts.get('_', '')}{scripts.get('^', '')}</{tag}>"
            if hidden:
                base = re.sub(r"^<(\w+)", r'<\1 aria-hidden="true" style="visibility:hidden"', base)
            units.append(base)
        require(units, "Empty math group")
        if hidden:
            return "".join(units)
        return "<mrow>" + "".join(units) + "</mrow>"


def math(value):
    reader = Formula(value)
    row = reader.row()
    require(reader.peek() is None, "Unmatched closing brace")
    return f'<math xmlns="http://www.w3.org/1998/Math/MathML">{row}</math>'


def rich(text):
    """Plain text with explicit inline formulas. Never interpret user HTML."""
    parts = re.split(r"\\\((.+?)\\\)", text)
    return "".join(math(v) if i % 2 else escape(v) for i, v in enumerate(parts))
