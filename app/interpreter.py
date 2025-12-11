from app.expr import *
from app.stmt import *
from app.token import TokenType, Token
from app.runtime_error import LoxRuntimeError
from app.errors import runtime_error
from app.utils import get_str_for_lox_value
from app.environment import Environment, UNINITIALIZED
from app.lox_callable import LoxCallable
from app.lox_function import LoxFunction
from app.lox_class import LoxClass
from app.lox_instance import LoxInstance
from app.native_fns import Clock, Len
from app.return_error import Return
from app.break_error import Break

class Interpreter(ExprVisitor, StmtVisitor):
    def __init__(self):
        self.had_runtime_error = False
        self.globals = Environment()
        self.environment = self.globals
        self.globals.define("clock", Clock())
        self.globals.define("len", Len())
        self.locals = {}

    def interpret_expression(self, expr: Expr):
        try:
            value = self.evaluate(expr)
            return value
        except LoxRuntimeError as err:
            self.had_runtime_error = True
            runtime_error(err)

    def interpret(self, statements: list[Stmt]):
        try:
            for stmt in statements:
                self.execute(stmt)
        except LoxRuntimeError as err:
            self.had_runtime_error = True
            runtime_error(err)

    def resolve(self, expr: Expr, depth: int):
        self.locals[expr] = depth

    def visit_expression_stmt(self, stmt: ExprStmt):
        self.evaluate(stmt.expression)
        return None

    def visit_function_stmt(self, stmt: FunctionStmt):
        function = LoxFunction(stmt, self.environment, False)
        self.environment.define(stmt.name.lexeme, function)
        return None

    def visit_class_stmt(self, stmt: ClassStmt):
        superclass = None
        if (stmt.superclass is not None):
            superclass = self.evaluate(stmt.superclass)
            if not isinstance(superclass, LoxClass):
                raise LoxRuntimeError(stmt.superclass.name, "Superclass must be a class.")

        self.environment.define(stmt.name.lexeme, None)
        if stmt.superclass is not None:
            self.environment = Environment(self.environment)
            self.environment.define("super", superclass)
        methods = {}
        for method in stmt.methods:
            is_initializer = method.name.lexeme == "init"
            function = LoxFunction(method, self.environment, is_initializer)
            methods[method.name.lexeme] = function
        klass = LoxClass(stmt.name.lexeme, superclass, methods)
        if stmt.superclass is not None:
            self.environment = self.environment.enclosing
        self.environment.assign(stmt.name, klass)
        return None

    def visit_if_stmt(self, stmt: IfStmt):
        is_cond_true = self.is_truthy(self.evaluate(stmt.condition))
        if (is_cond_true):
            self.execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self.execute(stmt.else_branch)
        return None

    def visit_logical(self, expr: Logical):
        left = self.evaluate(expr.left)

        # short-circuit
        if (expr.operator.token_type == TokenType.OR):
            if (self.is_truthy(left)):
                return left
        else:
            if (not self.is_truthy(left)):
                return left
        return self.evaluate(expr.right)

    def visit_print_stmt(self, stmt: PrintStmt):
        value = self.evaluate(stmt.expression)
        print(get_str_for_lox_value(value))
        return None

    def visit_return_stmt(self, stmt: ReturnStmt):
        value = None
        if (stmt.value is not None):
            value = self.evaluate(stmt.value)
        raise Return(value)

    def visit_while_stmt(self, stmt: WhileStmt):
        try:
            while (self.is_truthy(self.evaluate(stmt.condition))):
                self.execute(stmt.body)
        except Break:
            pass
        return None

    def visit_break_stmt(self, stmt: BreakStmt):
        raise Break()

    def visit_var_stmt(self, stmt: VarStmt):
        value = UNINITIALIZED
        if (stmt.initializer):
            value = self.evaluate(stmt.initializer)
        self.environment.define(stmt.name.lexeme, value)
        return None

    def visit_block_stmt(self, stmt: BlockStmt):
        self.execute_block(stmt.statements, Environment(self.environment))

    def execute_block(self, stmts: list[Stmt], current_env: Environment):
        enclosing_env = self.environment
        try:
            self.environment = current_env
            for stmt in stmts:
                self.execute(stmt)
        finally:
            self.environment = enclosing_env


    def visit_assign(self, expr: Assign):
        value = self.evaluate(expr.value)
        if expr in self.locals:
            distance = self.locals[expr]
            self.environment.assign_at(distance, expr.name, value)
        else:
            self.globals.assign(expr.name, value)
        return value

    def visit_binary(self, expr: Binary):
        op = expr.operator
        left_val = self.evaluate(expr.left)
        right_val = self.evaluate(expr.right)
        match op.token_type:
            case TokenType.STAR:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) * (float)(right_val)
            case TokenType.SLASH:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) / (float)(right_val)
            case TokenType.MINUS:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) - (float)(right_val)
            case TokenType.PLUS:
                if isinstance(left_val, float) and isinstance(right_val, float):
                    return (float)(left_val) + (float)(right_val)
                if isinstance(left_val, str) and isinstance(right_val, str):
                    return (str)(left_val) + (str(right_val))
                raise LoxRuntimeError(op, "Operands must be two numbers or two strings.")
            case TokenType.LESS:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) < (float)(right_val)
            case TokenType.LESS_EQUAL:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) <= (float)(right_val)
            case TokenType.GREATER:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) > (float)(right_val)
            case TokenType.GREATER_EQUAL:
                Interpreter.check_number_operands(op, left_val, right_val)
                return (float)(left_val) >= (float)(right_val)
            case TokenType.EQUAL_EQUAL:
                return Interpreter.is_equal(left_val, right_val)
            case TokenType.BANG_EQUAL:
                return not Interpreter.is_equal(left_val, right_val)

    def visit_call(self, expr: Call):
        function = self.evaluate(expr.callee)
        args = [self.evaluate(arg) for arg in expr.arguments]
        if not isinstance(function, LoxCallable):
            raise LoxRuntimeError(expr.closing_paren, "Can only call functions and classes.")
        if len(args) != function.arity():
            raise LoxRuntimeError(expr.closing_paren, f"Expected {function.arity()} arguments but got {len(args)}.")
        return function.call(self, args)

    def visit_get(self, expr: Get):
        obj = self.evaluate(expr.obj)
        if (isinstance(obj, LoxInstance)):
            return obj.get(expr.name)
        raise LoxRuntimeError(expr.name, "Only instances have properties.")

    def visit_set(self, expr: Set):
        obj = self.evaluate(expr.obj)
        if not isinstance(obj, LoxInstance):
            raise LoxRuntimeError(expr.name, "Only instances have fields.")
        value = self.evaluate(expr.value)
        obj.set(expr.name, value)
        return value

    def visit_super(self, expr: Super):
        distance = self.locals[expr]
        superclass = self.environment.get_at(distance, expr.keyword)
        obj = self.environment.get_at(distance - 1, Token(TokenType.THIS, -1, 'this'))
        method = superclass.find_method(expr.method.lexeme)
        if method is None:
            LoxRuntimeError(expr.method, f"Undefined property '{expr.method.lexeme}'.")
        return method.bind(obj)

    def visit_this(self, expr: This):
        return self.look_up_variable(expr.keyword, expr)

    def visit_literal(self, expr: Literal):
        return expr.value

    def visit_grouping(self, expr: Grouping):
        return self.evaluate(expr.expression)

    def visit_unary(self, expr: Unary):
        operator = expr.operator
        operand = self.evaluate(expr.right)
        match operator.token_type:
            case TokenType.MINUS:
                Interpreter.check_number_operand(operator, operand)
                return -(float)(operand)
            case TokenType.BANG:
                return not Interpreter.is_truthy(operand)

    def visit_var(self, expr: Variable):
        return self.look_up_variable(expr.name, expr)

    def look_up_variable(self, token, expr):
        if expr not in self.locals:
            return self.globals.get(token)
        else:
            distance = self.locals[expr]
            return self.environment.get_at(distance, token)

    @staticmethod
    def is_truthy(val):
        if (val == None):
            return False
        if isinstance(val, bool):
            return val
        return True

    def is_equal(a, b):
        if a == None and b == None:
            return True
        if a == None:
            return False
        return a == b # Lox uses Pythonic notion of equality

    def evaluate(self, expr: Expr):
        return expr.accept(self)

    def execute(self, stmt: Stmt):
        stmt.accept(self)

    @staticmethod
    def check_number_operand(operator: Token, operand):
        if not isinstance(operand, float):
            raise LoxRuntimeError(operator, "Operand must be a number.")

    @staticmethod
    def check_number_operands(operator: Token, left, right):
        if not isinstance(left, float) or not isinstance(right, float):
            raise LoxRuntimeError(operator, "Operands must be numbers.")
