from dataclasses import dataclass
from typing import Optional


# Base AST node
class ASTNode:
    pass


# Complete program
@dataclass
class Program(ASTNode):
    statements: list


# Variable declaration
@dataclass
class Declaration(ASTNode):
    name: str
    expression: ASTNode


# Variable assignment
@dataclass
class Assignment(ASTNode):
    name: str
    expression: ASTNode


# Number
@dataclass
class Number(ASTNode):
    value: float


# Variable
@dataclass
class Variable(ASTNode):
    name: str


# Arithmetic and comparison operations
@dataclass
class BinaryOperation(ASTNode):
    left: ASTNode
    operator: str
    right: ASTNode


# Print statement
@dataclass
class PrintStatement(ASTNode):
    expression: ASTNode


# If-else statement
@dataclass
class IfStatement(ASTNode):
    condition: ASTNode
    then_block: list
    else_block: Optional[list] = None


# While loop
@dataclass
class WhileStatement(ASTNode):
    condition: ASTNode
    body: list
    