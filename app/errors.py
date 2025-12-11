import sys
from app.token import TokenType, Token
from app.runtime_error import LoxRuntimeError

def report(line, where, msg):
    print(f"[line {line}] Error{where}: {msg}", file=sys.stderr)

def error(line, msg):
    report(line, "", msg)

def compile_error(token: Token, msg):
    if token.token_type == TokenType.EOF:
        report(token.line, " at end", msg)
    else:
        report(token.line, f" at '{token.lexeme}'", msg)

def runtime_error(error: LoxRuntimeError):
    print(f"{error.message}\n[line {error.token.line}]", file=sys.stderr)
