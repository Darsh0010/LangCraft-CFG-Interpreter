from backend.parser import parse_code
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


class Interpreter:

    def __init__(self, max_steps=10000):
        self.variables = {}
        self.output = []
        self.steps = 0
        self.max_steps = max_steps

    def tick(self):
        self.steps += 1

        if self.steps > self.max_steps:
            raise RuntimeError(
                "Execution limit exceeded. "
                "Possible infinite loop."
            )

    def execute(self, node):

        self.tick()

        # Complete program
        if isinstance(node, Program):

            for statement in node.statements:
                self.execute(statement)

        # Variable declaration
        elif isinstance(node, Declaration):

            if node.name in self.variables:
                raise RuntimeError(
                    f"Variable '{node.name}' "
                    "is already declared"
                )

            self.variables[node.name] = (
                self.evaluate(node.expression)
            )

        # Variable assignment
        elif isinstance(node, Assignment):

            if node.name not in self.variables:
                raise RuntimeError(
                    f"Undefined variable '{node.name}'"
                )

            self.variables[node.name] = (
                self.evaluate(node.expression)
            )

        # Print statement
        elif isinstance(node, PrintStatement):

            value = self.evaluate(node.expression)

            self.output.append(str(value))

        # If-else condition
        elif isinstance(node, IfStatement):

            if self.evaluate(node.condition):

                for statement in node.then_block:
                    self.execute(statement)

            elif node.else_block is not None:

                for statement in node.else_block:
                    self.execute(statement)

        # While loop
        elif isinstance(node, WhileStatement):

            while self.evaluate(node.condition):

                self.tick()

                for statement in node.body:
                    self.execute(statement)

        else:
            raise RuntimeError(
                "Unknown statement type"
            )

    def evaluate(self, node):

        self.tick()

        # Number
        if isinstance(node, Number):
            return node.value

        # Variable
        if isinstance(node, Variable):

            if node.name not in self.variables:
                raise RuntimeError(
                    f"Undefined variable '{node.name}'"
                )

            return self.variables[node.name]

        # Arithmetic and comparison operations
        if isinstance(node, BinaryOperation):

            left = self.evaluate(node.left)
            right = self.evaluate(node.right)

            operator = node.operator

            if operator == "+":
                return left + right

            if operator == "-":
                return left - right

            if operator == "*":
                return left * right

            if operator == "/":

                if right == 0:
                    raise RuntimeError(
                        "Division by zero"
                    )

                return left / right

            if operator == "==":
                return left == right

            if operator == "!=":
                return left != right

            if operator == "<":
                return left < right

            if operator == ">":
                return left > right

            if operator == "<=":
                return left <= right

            if operator == ">=":
                return left >= right

            raise RuntimeError(
                f"Unknown operator '{operator}'"
            )

        raise RuntimeError(
            "Invalid expression"
        )


def run_code(code):

    ast = parse_code(code)

    interpreter = Interpreter()

    interpreter.execute(ast)

    return {
        "output": interpreter.output,
        "variables": interpreter.variables,
        "steps": interpreter.steps
    }


if __name__ == "__main__":

    code = """
let a = 10;
let b = 20;
let result = a + b;

print(result);

if (result > 20) {
    print(100);
} else {
    print(0);
}
"""

    try:

        result = run_code(code)

        print("Program executed successfully!")

        print("\nOutput:")

        for line in result["output"]:
            print(line)

        print("\nVariables:")
        print(result["variables"])

    except (SyntaxError, RuntimeError) as error:

        print(f"Error: {error}")