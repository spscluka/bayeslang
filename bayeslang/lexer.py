"""Leksička analiza za BayesLang.

tokenize(source) pretvara tekst programa u listu tokena.

Vrsta (kind) tokena:
  - "IDENT", "INT_LITERAL", "FLOAT_LITERAL", "EOF"
  - za ključne reči, operatore i znakove interpunkcije vrsta je sam tekst
    (npr. "model", "if", "&&", "->", "{"), što se poklapa sa terminalima
    u gramatici iz docs/specifikacija.md.

Probni ispis tokena za jedan fajl:
    python -m bayeslang.lexer examples/01_tri_novcica.bayes
"""
import re
import sys
from dataclasses import dataclass

KEYWORDS = {
    "fn", "model", "int", "float", "bool", "true", "false",
    "if", "else", "while", "for", "in", "return",
    "observe", "query", "expect",
}

# Redosled je bitan:
#  - "//" (komentar) mora pre "/" (deljenje)
#  - FLOAT mora pre INT, a traži cifre sa obe strane tačke, pa se "0..3"
#    čita kao INT, "..", INT (a ne kao "0." i ".3")
#  - dvoslovni operatori ("==", "->", "&&"...) moraju pre jednoslovnih
_TOKEN_SPEC = [
    ("COMMENT",       r"//[^\n]*"),
    ("WHITESPACE",    r"\s+"),
    ("FLOAT_LITERAL", r"\d+\.\d+"),
    ("INT_LITERAL",   r"\d+"),
    ("IDENT",         r"[A-Za-z_][A-Za-z_0-9]*"),
    ("OP",            r"->|\.\.|==|!=|<=|>=|&&|\|\||[+\-*/%<>=!]"),
    ("PUNCT",         r"[(){}\[\],;]"),
    ("MISMATCH",      r"."),
]
_MASTER = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in _TOKEN_SPEC))


@dataclass
class Token:
    kind: str
    value: str
    line: int
    col: int

    def __repr__(self):
        return f"{self.kind}({self.value!r}) @ {self.line}:{self.col}"


class LexerError(Exception):
    def __init__(self, message, line, col):
        super().__init__(f"{message} (red {line}, kolona {col})")
        self.line = line
        self.col = col


def tokenize(source: str) -> list:
    tokens = []
    line, line_start = 1, 0
    for m in _MASTER.finditer(source):
        kind, text = m.lastgroup, m.group()
        col = m.start() - line_start + 1
        if kind == "WHITESPACE":
            newlines = text.count("\n")
            if newlines:
                line += newlines
                line_start = m.start() + text.rfind("\n") + 1
        elif kind == "COMMENT":
            continue
        elif kind == "MISMATCH":
            raise LexerError(f"Nepoznat znak {text!r}", line, col)
        elif kind == "IDENT":
            tokens.append(Token(text if text in KEYWORDS else "IDENT", text, line, col))
        elif kind in ("OP", "PUNCT"):
            tokens.append(Token(text, text, line, col))
        else:  # INT_LITERAL, FLOAT_LITERAL
            tokens.append(Token(kind, text, line, col))
    tokens.append(Token("EOF", "", line, len(source) - line_start + 1))
    return tokens


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Upotreba: python -m bayeslang.lexer <fajl.bayes>")
    with open(sys.argv[1], encoding="utf-8") as f:
        try:
            for token in tokenize(f.read()):
                print(token)
        except LexerError as e:
            sys.exit(f"Leksička greška: {e}")
