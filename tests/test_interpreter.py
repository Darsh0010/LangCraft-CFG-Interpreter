import pytest

from backend.interpreter import run_code
from backend.parser import parse_code
from backend.lexer import tokenize


@pytest.mark.parametrize("code, expected", [
    ("print(10 + 20);", ["30"]),

    ("print(10 + 5 * 2);", ["20"]),

    ("let x = 10; x = 20; print(x);", ["20"]),

    (
        "if (10 > 5) { print(1); } else { print(0); }",
        ["1"]
    ),

    (
        "let x = 1; while (x <= 5) { print(x); x = x + 1; }",
        ["1", "2", "3", "4", "5"]
    )
])
def test_valid_programs(code, expected):
    assert run_code(code)["output"] == expected


@pytest.mark.parametrize("code", [
    "let x = 10",
    "let = 10;",
    "print(10 + );"
])
def test_syntax_errors(code):
    with pytest.raises(SyntaxError):
        parse_code(code)


@pytest.mark.parametrize("code", [
    "print(10 / 0);",
    "print(x);",
    "let x = 1; let x = 2;",
    "while (1 == 1) {}"
])
def test_runtime_errors(code):
    with pytest.raises(RuntimeError):
        run_code(code)


def test_lexer():
    tokens = tokenize("let x = 10;")

    assert tokens[0].type == "LET"
    assert tokens[1].type == "ID"
    assert tokens[-1].type == "EOF"