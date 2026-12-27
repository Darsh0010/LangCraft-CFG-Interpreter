from dataclasses import is_dataclass, fields
from backend.derivation import parse_with_trace
from fastapi import FastAPI
from pydantic import BaseModel
from backend.lexer import tokenize
from backend.parser import parse_code
from backend.interpreter import run_code


app = FastAPI(
    title="LangCraft",
    description="Programming Language Interpreter Using CFG",
    version="1.0.0"
)


class CodeRequest(BaseModel):
    code: str


# Convert AST into JSON format
def serialize_ast(node):

    if is_dataclass(node):

        result = {
            "type": type(node).__name__
        }

        for field in fields(node):

            result[field.name] = serialize_ast(
                getattr(node, field.name)
            )

        return result

    if isinstance(node, list):

        return [
            serialize_ast(item)
            for item in node
        ]

    return node


@app.get("/")
def home():

    return {
        "application": "LangCraft",
        "status": "Backend running",
        "version": "1.0.0"
    }


# Analyze source code
@app.post("/analyze")
def analyze(request: CodeRequest):

    if len(request.code) > 10000:
        return {
            "success": False,
            "error": "Source code is too large"
        }

    try:

        tokens = tokenize(request.code)

        ast, derivation = parse_with_trace(tokens)

        return {
            "success": True,

            "tokens": [
                {
                    "type": token.type,
                    "value": token.value,
                    "line": token.line,
                    "column": token.column
                }
                for token in tokens
            ],

            "ast": serialize_ast(ast),
            "derivation": derivation
        }

    except (SyntaxError, RecursionError, ValueError) as error:

        return {
            "success": False,
            "error": str(error)
        }


# Execute source code
@app.post("/run")
def execute(request: CodeRequest):

    if len(request.code) > 10000:
        return {
            "success": False,
            "error": "Source code is too large"
        }

    try:

        result = run_code(request.code)

        return {
            "success": True,
            "output": result["output"],
            "variables": result["variables"],
            "steps": result["steps"]
        }

    except (
        SyntaxError,
        RuntimeError,
        RecursionError,
        ValueError,
        OverflowError
    ) as error:

        return {
            "success": False,
            "error": str(error)
        }
    