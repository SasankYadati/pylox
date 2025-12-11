from app.token import Token
from app.runtime_error import LoxRuntimeError

class _Uninitialized:
    """Sentinel value to mark unintialized variables."""
    def __repr__(self):
        return "<uninitialized>"

UNINITIALIZED = _Uninitialized()

class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name: str, value):
        self.values[name] = value

    def get_at(self, distance: int, name: Token):
        value = self.ancestor(distance).values[name.lexeme]
        if value is UNINITIALIZED:
            raise LoxRuntimeError(name, f"Variable '{name.lexeme}' has not been initialized.")
        return value

    def assign_at(self, distance: int, name: Token, value):
        self.ancestor(distance).values[name.lexeme] = value

    def ancestor(self, distance: int):
        env = self
        for i in range(0, distance):
            env = env.enclosing
        return env

    def get(self, name: Token):
        if name.lexeme in self.values:
            value = self.values[name.lexeme]
            if value is UNINITIALIZED:
                raise LoxRuntimeError(name, f"Variable '{name.lexeme}' has not been initialized.")
            return value
        if self.enclosing:
            return self.enclosing.get(name)
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")

    def assign(self, name: Token, value):
        if name.lexeme in self.values: # current scope
            self.values[name.lexeme] = value
        elif self.enclosing: # enclosing scope
            self.enclosing.assign(name, value)
        else: # nowhere found
            raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
