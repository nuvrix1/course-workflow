"""A deliberately small math grammar rendered to native, accessible MathML."""

import re
from html import escape

from .common import Problem, require

SYMBOLS = {
    "times": "×",
    "cdot": "·",
    "div": "÷",
    "pm": "±",
    "le": "≤",
    "ge": "≥",
    "ne": "≠",
    "to": "→",
    "approx": "≈",
    "infty": "∞",
    "sum": "∑",
    "int": "∫",
    "partial": "∂",
    "Delta": "Δ",
    "pi": "π",
    "theta": "θ",
    "tau": "τ",
    "omega": "ω",
    "mu": "μ",
    "alpha": "α",
    "beta": "β",
    "sigma": "σ",
    "lambda": "λ",
    "rho": "ρ",
    "phi": "φ",
    "epsilon": "ε",
    "sin": "sin",
    "cos": "cos",
    "log": "log",
    "ln": "ln",
}
TOKENS = re.compile(r"\\text\{[^{}]*\}|\\[A-Za-z]+|[0-9]+(?:\.[0-9]+)?|\S")


class Formula:
    def __init__(self, value):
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

    def atom(self, depth):
        require(depth < 32, "Group fewer nested expressions")
        value = self.pop()
        if value == "{":
            group = self.row(depth + 1)
            require(self.pop() == "}", "Unbalanced braces")
            return group
        if value == r"\frac":
            return f"<mfrac>{self.atom(depth + 1)}{self.atom(depth + 1)}</mfrac>"
        if value == r"\sqrt":
            return f"<msqrt>{self.atom(depth + 1)}</msqrt>"
        if value.startswith("\\text{"):
            return f"<mtext>{escape(value[6:-1])}</mtext>"
        if value.startswith("\\"):
            name = value[1:]
            if name not in SYMBOLS:
                raise Problem(f"Unsupported math command {name!r}")
            value = SYMBOLS[name]
        require(value not in ("^", "_", "}"), "A script needs a base")
        if value == "-":
            value = "−"
        kind = "mn" if value[0].isdigit() else "mi" if value.isalpha() else "mo"
        return f"<{kind}>{escape(value)}</{kind}>"

    def row(self, depth=0):
        units = []
        while self.peek() not in (None, "}"):
            base = self.atom(depth)
            scripts = {}
            while self.peek() in ("^", "_"):
                which = self.pop()
                require(which not in scripts, "Group a repeated superscript or subscript")
                scripts[which] = self.atom(depth + 1)
            if scripts:
                tag = "msubsup" if len(scripts) == 2 else "msub" if "_" in scripts else "msup"
                base = f"<{tag}>{base}{scripts.get('_', '')}{scripts.get('^', '')}</{tag}>"
            units.append(base)
        require(units, "Empty math group")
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
