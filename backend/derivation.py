from backend.parser import Parser


class TracingParser(Parser):

    def __init__(self, tokens):
        super().__init__(tokens)
        self.trace = []

    def record(self, rule):

        token = self.current()

        self.trace.append({
            "step": len(self.trace) + 1,
            "rule": rule,
            "token": token.value or token.type,
            "line": token.line,
            "column": token.column
        })

    def parse(self):

        self.record("Program → Statement*")

        return super().parse()

    def statement(self):

        rules = {
            "LET": "Declaration",
            "ID": "Assignment",
            "PRINT": "Print",
            "IF": "IfStatement",
            "WHILE": "WhileStatement"
        }

        token_type = self.current().type

        if token_type in rules:

            self.record(
                f"Statement → {rules[token_type]}"
            )

        return super().statement()

    def declaration(self):

        self.record(
            'Declaration → "let" ID "=" Expression ";"'
        )

        return super().declaration()

    def assignment(self):

        self.record(
            'Assignment → ID "=" Expression ";"'
        )

        return super().assignment()

    def print_statement(self):

        self.record(
            'Print → "print" "(" Expression ")" ";"'
        )

        return super().print_statement()

    def if_statement(self):

        self.record(
            'IfStatement → "if" "(" Condition ")" '
            'Block ["else" Block]'
        )

        return super().if_statement()

    def while_statement(self):

        self.record(
            'WhileStatement → "while" '
            '"(" Condition ")" Block'
        )

        return super().while_statement()

    def block(self):

        self.record(
            'Block → "{" Statement* "}"'
        )

        return super().block()

    def condition(self):

        self.record(
            "Condition → Expression RelOp Expression"
        )

        return super().condition()

    def expression(self):

        self.record(
            "Expression → Term ((+ | -) Term)*"
        )

        return super().expression()

    def term(self):

        self.record(
            "Term → Factor ((* | /) Factor)*"
        )

        return super().term()

    def factor(self):

        if self.check("NUMBER"):

            self.record("Factor → NUMBER")

        elif self.check("ID"):

            self.record("Factor → ID")

        elif self.check("LPAREN"):

            self.record(
                'Factor → "(" Expression ")"'
            )

        return super().factor()


def parse_with_trace(tokens):

    parser = TracingParser(tokens)

    ast = parser.parse()

    return ast, parser.trace