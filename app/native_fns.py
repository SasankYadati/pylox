from app.lox_callable import LoxCallable
from app.runtime_error import LoxRuntimeError
from app.token import Token, TokenType
import time

class Clock(LoxCallable):
    def arity(self):
        return 0

    def call(self, interpreter, arguments):
        return (float)(round(time.time()))

    def __str__(self):
        return "<native_fn_clock>"

class Len(LoxCallable):
    def arity(self):
        return 1

    def call(self, interpreter, arguments):
        value = arguments[0]
        if not isinstance(value, str):
            token = Token(TokenType.IDENTIFIER, 0, "len", "null")
            raise LoxRuntimeError(token, "Argument to len() must be a string.")
        return float(len(value))

    def __str__(self):
        return "<native_fn_len>"
