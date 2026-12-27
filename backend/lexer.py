import re
from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int


KEYWORDS = {
    "let": "LET",
    "print": "PRINT",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE"
}


TOKEN_PATTERNS = [
    ("NUMBER", r"\d+(\.\d+)?"),
    ("ID", r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("OPERATOR", r"==|!=|<=|>=|[+\-*/=<>]"),
    ("SEMICOLON", r";"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("NEWLINE", r"\n"),
    ("SPACE", r"[ \t\r]+"),
    ("MISMATCH", r".")
]


TOKEN_REGEX = re.compile(
    "|".join(
        f"(?P<{name}>{pattern})"
        for name, pattern in TOKEN_PATTERNS
    )
)


def tokenize(code):
    tokens = []
    line = 1
    line_start = 0

    for match in TOKEN_REGEX.finditer(code):

        kind = match.lastgroup
        value = match.group()
        column = match.start() - line_start + 1

        if kind == "NEWLINE":
            line += 1
            line_start = match.end()
            continue

        if kind == "SPACE":
            continue

        if kind == "MISMATCH":
            raise SyntaxError(
                f"Invalid character '{value}' "
                f"at line {line}, column {column}"
            )

        if kind == "ID":
            kind = KEYWORDS.get(value, "ID")

        tokens.append(
            Token(kind, value, line, column)
        )

    tokens.append(
        Token(
            "EOF",
            "",
            line,
            len(code) - line_start + 1
        )
    )

    return tokens


if __name__ == "__main__":

    code = """
let a = 10;
let b = 20;
print(a + b);
"""

    for token in tokenize(code):
        print(token)