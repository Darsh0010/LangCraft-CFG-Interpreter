GRAMMAR = """
Program     → Statement*

Statement   → Declaration
            | Assignment
            | Print
            | IfStatement
            | WhileStatement

Declaration → "let" ID "=" Expression ";"

Assignment  → ID "=" Expression ";"

Print       → "print" "(" Expression ")" ";"

IfStatement → "if" "(" Condition ")" Block
              ["else" Block]

WhileStatement → "while" "(" Condition ")" Block

Block       → "{" Statement* "}"

Condition   → Expression RelOp Expression

RelOp       → "==" | "!=" | "<" | ">" | "<=" | ">="

Expression  → Term (("+" | "-") Term)*

Term        → Factor (("*" | "/") Factor)*

Factor      → NUMBER | ID | "(" Expression ")"
"""