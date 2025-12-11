from app.lox_callable import LoxCallable
from app.environment import Environment
from app.return_error import Return
from app.token import TokenType, Token

class LoxFunction(LoxCallable):
    def __init__(self, declaration, closure, is_initializer):
        self.declaration = declaration
        self.closure = closure
        self.is_initializer = is_initializer

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments:list[any]):
        environment = Environment(self.closure)
        for param, argument in zip(self.declaration.params, arguments):
            environment.define(param.lexeme, argument)
        try:
            interpreter.execute_block(self.declaration.body, environment)
        except Return as err:
            if self.is_initializer:
                return self.closure.get_at(0, Token(TokenType.THIS, -1, "this"))
            return err.value
        if self.is_initializer:
            return self.closure.get_at(0, Token(TokenType.THIS, -1, "this"))
        return None

    def bind(self, lox_instance):
        env = Environment(self.closure)
        env.define("this", lox_instance)
        return LoxFunction(self.declaration, env, self.is_initializer)

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"
