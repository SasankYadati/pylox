from abc import ABC
from app.scanner import Token

class ExprVisitor(ABC):
    def visit_assign(expr):
        raise NotImplementedError()

    def visit_binary(expr):
        raise NotImplementedError()

    def visit_call(expr):
        raise NotImplementedError()

    def visit_get(expr):
        raise NotImplementedError()

    def visit_grouping(expr):
        raise NotImplementedError()

    def visit_literal(expr):
        raise NotImplementedError()

    def visit_logical(expr):
        raise NotImplementedError()

    def visit_set(expr):
        raise NotImplementedError()

    def visit_super(expr):
        raise NotImplementedError()

    def visit_this(expr):
        raise NotImplementedError()

    def visit_unary(expr):
        raise NotImplementedError()

    def visit_var(expr):
        raise NotImplementedError()


class Expr(ABC):
    def accept(self, visitor: ExprVisitor):
        raise NotImplementedError()


class Assign(Expr):
    def __init__(self, name: Token, value: Expr):
        self.name = name
        self.value = value

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_assign(self)


class Binary(Expr):
    def __init__(self, left: Expr, operator: Token, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_binary(self)

class Call(Expr):
    def __init__(self, callee: Expr, closing_paren: Token, arguments: list[Expr]):
        self.callee = callee
        self.closing_paren = closing_paren
        self.arguments = arguments

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_call(self)

class Get(Expr):
    def __init__(self, obj: Expr, name: Token):
        self.obj = obj
        self.name = name

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_get(self)

class Grouping(Expr):
    def __init__(self, expression: Expr):
        self.expression = expression

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_grouping(self)

class Literal(Expr):
    def __init__(self, value):
        self.value = value

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_literal(self)

class Logical(Expr):
    def __init__(self, left: Expr, operator: Token, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_logical(self)

class Set(Expr):
    def __init__(self, obj: Expr, name: Token, value: Expr):
        self.obj = obj
        self.name = name
        self.value = value

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_set(self)

class Super(Expr):
    def __init__(self, keyword: Token, method: Token):
        self.keyword = keyword
        self.method = method

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_super(self)

class This(Expr):
    def __init__(self, keyword: Token):
        self.keyword = keyword

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_this(self)

class Unary(Expr):
    def __init__(self, operator: Token, right: Expr):
        self.operator = operator
        self.right = right

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_unary(self)

class Variable(Expr):
    def __init__(self, name: Token):
        self.name = name

    def accept(self, visitor: ExprVisitor):
        return visitor.visit_var(self)

