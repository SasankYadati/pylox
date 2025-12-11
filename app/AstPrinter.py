from app.expr import *
from app.scanner import TokenType

class AstPrinter(ExprVisitor):
    def print(self, expr: Expr):
        return expr.accept(self)
    
    def visit_assign(self, expr: Assign):
        raise NotImplementedError()
    
    def visit_binary(self, expr: Binary):
        return self._parenthesize(expr.operator.lexeme, [expr.left, expr.right])
    
    def visit_call(self, expr):
        raise NotImplementedError()
    
    def visit_get(self, expr):
        raise NotImplementedError()
    
    def visit_grouping(self, expr: Grouping):
        return self._parenthesize("group", [expr.expression])
    
    def visit_literal(self, expr: Literal):
        if isinstance(expr.value, bool):
            return 'true' if expr.value else 'false'
        if isinstance(expr.value, int) or isinstance(expr.value, float):
            return str(expr.value)
        return str(expr.value) if expr.value else 'nil'
    
    def visit_logical(self, expr):
        raise NotImplementedError()
    
    def visit_set(self, expr):
        raise NotImplementedError()
    
    def visit_super(self, expr):
        raise NotImplementedError()
    
    def visit_this(self, expr):
        raise NotImplementedError()
    
    def visit_unary(self, expr: Unary):
        return self._parenthesize(expr.operator.lexeme, [expr.right])
    
    def visit_var(self, expr):
        raise NotImplementedError()
    
    def _parenthesize(self, name: str, exprs: list[Expr]) -> str:
        builder = ["(", name]
        for expr in exprs:
            builder.append(" ")
            builder.append(expr.accept(self))
        builder.append(")")
        return "".join(builder)
    
if __name__ == '__main__':
    expression = Binary(
        Unary(
            Token(TokenType.MINUS, 1, "-", None),
            Literal(123)
        ),
        Token(TokenType.STAR, 1, "*", None),
        Grouping(
            Literal(45.67)
        )
    )
    print(AstPrinter().print(expression))