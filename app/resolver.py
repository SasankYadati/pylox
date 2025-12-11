from app.expr import ExprVisitor, Assign, Expr
from app.stmt import StmtVisitor, BlockStmt, FunctionStmt, ClassStmt, IfStmt, ExprStmt, Stmt
from app.errors import compile_error
from app.token import Token
from collections import deque
from enum import Enum

FunctionType = Enum(
    'FunctionType',
    [
        'NONE', 'FUNCTION', 'METHOD', 'INITIALIZER'
    ]
)

ClassType = Enum(
    'ClassType',
    [
        'NONE', 'CLASS', 'SUBCLASS'
    ]
)

class ResolveError(Exception):
    def __init__(self, msg):
        super().__init__(msg)

    @staticmethod
    def error(resolver, token: Token, msg: str):
        resolver.had_error = True
        compile_error(token, msg)
        return ResolveError(msg)

class Resolver(ExprVisitor, StmtVisitor):
    def __init__(self, interpreter):
        self.interpreter = interpreter
        self.scopes = deque()
        self.current_function = FunctionType.NONE
        self.current_class = ClassType.NONE
        self.loop_depth = 0
        self.had_error = False

    def visit_block_stmt(self, stmt: BlockStmt):
        self.begin_scope()
        self.resolve(stmt.statements)
        self.end_scope()
        return None

    def resolve(self, stmt: list[Stmt] | Stmt | Expr):
        if isinstance(stmt, list):
            for st in stmt:
                self.resolve(st)
        elif isinstance(stmt, (Stmt, Expr)):
            stmt.accept(self)

    def begin_scope(self):
        self.scopes.append({})

    def end_scope(self):
        self.scopes.pop()

    def visit_var_stmt(self, stmt):
        self.declare(stmt.name)
        if (stmt.initializer):
            self.resolve(stmt.initializer)
        self.define(stmt.name)
        return None

    def declare(self, token):
        if (len(self.scopes) == 0):
            return
        if token.lexeme in self.scopes[-1]:
            ResolveError.error(self, token, "Already a variable with this name in this scope.")
        self.scopes[-1][token.lexeme] = False

    def define(self, token):
        if (len(self.scopes) == 0):
            return
        self.scopes[-1][token.lexeme] = True

    def visit_var(self, expr):
        if (len(self.scopes) != 0) and self.scopes[-1].get(expr.name.lexeme) is False:
            ResolveError.error(self, expr.name, "Can't read local variable in its own initializer.")

        self.resolve_local(expr, expr.name)
        return None

    def resolve_local(self, expr, token):
        for i in range(len(self.scopes)-1, -1, -1):
            if token.lexeme in self.scopes[i]:
                self.interpreter.resolve(expr, len(self.scopes) - 1 - i)
                return

    def visit_assign(self, expr: Assign):
        self.resolve(expr.value)
        self.resolve_local(expr, expr.name)
        return None

    def visit_function_stmt(self, stmt: FunctionStmt):
        self.declare(stmt.name)
        self.define(stmt.name)
        self.resolve_function(stmt, FunctionType.FUNCTION)
        return None

    def visit_class_stmt(self, stmt: ClassStmt):
        enclosing_class = self.current_class
        self.current_class = ClassType.CLASS
        self.declare(stmt.name)
        self.define(stmt.name)
        if (stmt.superclass is not None):
            if (stmt.name.lexeme == stmt.superclass.name.lexeme):
                ResolveError.error(self, stmt.superclass.name, "A class can't inherit from itself.")
            else:
                self.current_class = ClassType.SUBCLASS
                self.resolve(stmt.superclass)

        if (stmt.superclass is not None):
            self.begin_scope()
            self.scopes[-1]["super"] = True

        self.begin_scope()
        self.scopes[-1]["this"] = True
        for method in stmt.methods:
            if method.name.lexeme == "init":
                self.resolve_function(method, FunctionType.INITIALIZER)
            else:
                self.resolve_function(method, FunctionType.METHOD)
        self.end_scope()

        if stmt.superclass is not None:
            self.end_scope()

        self.current_class = enclosing_class
        return None

    def resolve_function(self, fn: FunctionStmt, type: FunctionType):
        enclosing_function = self.current_function
        self.current_function = type
        self.begin_scope()
        for param in fn.params:
            self.declare(param)
            self.define(param)
        self.resolve(fn.body)
        self.end_scope()
        self.current_function = enclosing_function

    def visit_expression_stmt(self, stmt: ExprStmt):
        self.resolve(stmt.expression)

    def visit_if_stmt(self, stmt: IfStmt):
        self.resolve(stmt.condition)
        self.resolve(stmt.then_branch)
        if stmt.else_branch:
            self.resolve(stmt.else_branch)

    def visit_print_stmt(self, stmt):
        self.resolve(stmt.expression)

    def visit_return_stmt(self, stmt):
        if self.current_function == FunctionType.NONE:
            return ResolveError.error(self, stmt.keyword, "Can't return from top-level code.")
        elif stmt.value:
            if self.current_function == FunctionType.INITIALIZER:
                ResolveError.error(self, stmt.keyword, "Can't return a value from an initializer.")
            else:
                self.resolve(stmt.value)

    def visit_while_stmt(self, stmt):
        self.resolve(stmt.condition)
        self.loop_depth += 1
        self.resolve(stmt.body)
        self.loop_depth -= 1

    def visit_break_stmt(self, stmt):
        if self.loop_depth == 0:
            ResolveError.error(self, stmt.keyword, "Can't use 'break' outside of a loop.")

    def visit_binary(self, expr):
        self.resolve(expr.left)
        self.resolve(expr.right)

    def visit_call(self, expr):
        self.resolve(expr.callee)
        for arg in expr.arguments:
            self.resolve(arg)

    def visit_get(self, expr):
        self.resolve(expr.obj)

    def visit_grouping(self, expr):
        self.resolve(expr.expression)

    def visit_literal(self, expr):
        return None

    def visit_logical(self, expr):
        self.resolve(expr.left)
        self.resolve(expr.right)

    def visit_set(self, expr):
        self.resolve(expr.value)
        self.resolve(expr.obj)

    def visit_super(self, expr):
        if self.current_class == ClassType.NONE:
            ResolveError.error(self, expr.keyword, "Can't use 'super' outside of a class.")
        elif self.current_class != ClassType.SUBCLASS:
            ResolveError.error(self, expr.keyword, "Can't use 'super' in a class with no superclass.")
        self.resolve_local(expr, expr.keyword)

    def visit_this(self, expr):
        if self.current_class == ClassType.NONE:
            ResolveError.error(self, expr.keyword, "Can't use 'this' outside of a class.")
            return None
        self.resolve_local(expr, expr.keyword)

    def visit_unary(self, expr):
        self.resolve(expr.right)
