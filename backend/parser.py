from backend.lexer import tokenize
from backend.ast_nodes import (
    Program,
    Declaration,
    Assignment,
    Number,
    Variable,
    BinaryOperation,
    PrintStatement,
    IfStatement,
    WhileStatement
)


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def check(self, token_type, value=None):
        token = self.current()

        return (
            token.type == token_type
            and (value is None or token.value == value)
        )

    def consume(self, token_type, value=None):
        token = self.current()

        if not self.check(token_type, value):
            expected = value or token_type

            raise SyntaxError(
                f"Expected {expected}, "
                f"found '{token.value or token.type}' "
                f"at line {token.line}, "
                f"column {token.column}"
            )

        self.pos += 1
        return token

    # Program → Statement*
    def parse(self):
        statements = []

        while not self.check("EOF"):
            statements.append(self.statement())

        return Program(statements)

    # Statement
    def statement(self):

        if self.check("LET"):
            return self.declaration()

        if self.check("ID"):
            return self.assignment()

        if self.check("PRINT"):
            return self.print_statement()

        if self.check("IF"):
            return self.if_statement()

        if self.check("WHILE"):
            return self.while_statement()

        token = self.current()

        raise SyntaxError(
            f"Unexpected token '{token.value}' "
            f"at line {token.line}, "
            f"column {token.column}"
        )

    # Declaration → let ID = Expression ;
    def declaration(self):
        self.consume("LET")
        name = self.consume("ID").value
        self.consume("OPERATOR", "=")

        expression = self.expression()

        self.consume("SEMICOLON")

        return Declaration(name, expression)

    # Assignment → ID = Expression ;
    def assignment(self):
        name = self.consume("ID").value
        self.consume("OPERATOR", "=")

        expression = self.expression()

        self.consume("SEMICOLON")

        return Assignment(name, expression)

    # Print → print ( Expression ) ;
    def print_statement(self):
        self.consume("PRINT")
        self.consume("LPAREN")

        expression = self.expression()

        self.consume("RPAREN")
        self.consume("SEMICOLON")

        return PrintStatement(expression)

    # If Statement
    def if_statement(self):
        self.consume("IF")
        self.consume("LPAREN")

        condition = self.condition()

        self.consume("RPAREN")

        then_block = self.block()
        else_block = None

        if self.check("ELSE"):
            self.consume("ELSE")
            else_block = self.block()

        return IfStatement(
            condition,
            then_block,
            else_block
        )

    # While Statement
    def while_statement(self):
        self.consume("WHILE")
        self.consume("LPAREN")

        condition = self.condition()

        self.consume("RPAREN")

        body = self.block()

        return WhileStatement(condition, body)

    # Block → { Statement* }
    def block(self):
        self.consume("LBRACE")

        statements = []

        while not self.check("RBRACE"):

            if self.check("EOF"):
                token = self.current()

                raise SyntaxError(
                    f"Missing closing brace at "
                    f"line {token.line}"
                )

            statements.append(self.statement())

        self.consume("RBRACE")

        return statements

    # Condition → Expression RelOp Expression
    def condition(self):
        left = self.expression()

        token = self.current()

        if (
            token.type != "OPERATOR"
            or token.value not in
            ["==", "!=", "<", ">", "<=", ">="]
        ):
            raise SyntaxError(
                f"Expected comparison operator "
                f"at line {token.line}, "
                f"column {token.column}"
            )

        operator = self.consume("OPERATOR").value

        right = self.expression()

        return BinaryOperation(
            left, operator, right
        )

    # Expression → Term ((+ | -) Term)*
    def expression(self):
        node = self.term()

        while (
            self.check("OPERATOR")
            and self.current().value in ["+", "-"]
        ):

            operator = self.consume("OPERATOR").value

            right = self.term()

            node = BinaryOperation(
                node, operator, right
            )

        return node

    # Term → Factor ((* | /) Factor)*
    def term(self):
        node = self.factor()

        while (
            self.check("OPERATOR")
            and self.current().value in ["*", "/"]
        ):

            operator = self.consume("OPERATOR").value

            right = self.factor()

            node = BinaryOperation(
                node, operator, right
            )

        return node

    # Factor → NUMBER | ID | ( Expression )
    def factor(self):
        token = self.current()

        if self.check("NUMBER"):
            self.consume("NUMBER")

            value = (
                float(token.value)
                if "." in token.value
                else int(token.value)
            )

            return Number(value)

        if self.check("ID"):
            self.consume("ID")
            return Variable(token.value)

        if self.check("LPAREN"):
            self.consume("LPAREN")

            node = self.expression()

            self.consume("RPAREN")

            return node

        raise SyntaxError(
            f"Invalid expression at "
            f"line {token.line}, "
            f"column {token.column}"
        )


def parse_code(code):
    tokens = tokenize(code)
    parser = Parser(tokens)
    return parser.parse()


if __name__ == "__main__":

    code = """
let a = 10;
let b = 20;
print(a + b);
"""

    ast = parse_code(code)

    print("Syntax validation successful!")
    print(ast)