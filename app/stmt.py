from abc import ABC
from app.expr import Expr, Variable
from app.token import Token

class StmtVisitor(ABC):
    def visit_expression_stmt(stmt):
        raise NotImplementedError()

    def visit_print_stmt(stmt):
        raise NotImplementedError()

    def visit_var_stmt(stmt):
        raise NotImplementedError()

    def visit_block_stmt(stmt):
        raise NotImplementedError()

    def visit_class_stmt(stmt):
        raise NotImplementedError()

    def visit_function_stmt(stmt):
        raise NotImplementedError()

    def visit_if_stmt(stmt):
        raise NotImplementedError()

    def visit_while_stmt(stmt):
        raise NotImplementedError()

    def visit_for_stmt(stmt):
        raise NotImplementedError()

    def visit_return_stmt(stmt):
        raise NotImplementedError()

    def visit_break_stmt(stmt):
        raise NotImplementedError()

class Stmt(ABC):
    def accept(self, visitor: StmtVisitor):
        raise NotImplementedError()

class ExprStmt(Stmt):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_expression_stmt(self)

class PrintStmt(Stmt):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_print_stmt(self)

class VarStmt(Stmt):
    def __init__(self, name: Token, initializer: Expr):
        self.name = name
        self.initializer = initializer

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_var_stmt(self)

class BlockStmt(Stmt):
    def __init__(self, statements:list[Stmt]):
        self.statements = statements

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_block_stmt(self)

class FunctionStmt(Stmt):
    def __init__(self, name: Token, params: list[Token], body: list[Stmt]):
        self.name = name
        self.params = params
        self.body = body

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_function_stmt(self)

class ClassStmt(Stmt):
    def __init__(self, name: Token, superclass: Variable, methods: list[FunctionStmt]):
        self.name = name
        self.superclass = superclass
        self.methods = methods

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_class_stmt(self)

class IfStmt(Stmt):
    def __init__(self, condition: Expr, then_branch: Stmt, else_branch: Stmt):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_if_stmt(self)

class WhileStmt(Stmt):
    def __init__(self, condition: Expr, body: Stmt):
        self.condition = condition
        self.body = body

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_while_stmt(self)

class ReturnStmt(Stmt):
    def __init__(self, keyword: Token, value: Expr):
        self.keyword = keyword
        self.value = value

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_return_stmt(self)

class BreakStmt(Stmt):
    def __init__(self, keyword: Token):
        self.keyword = keyword

    def accept(self, visitor: StmtVisitor):
        return visitor.visit_break_stmt(self)
