from enum import Enum

TokenType = Enum(
    'TokenType',
    [
        'LEFT_PAREN', 'RIGHT_PAREN', 'LEFT_BRACE', 'RIGHT_BRACE',
        'PLUS', 'MINUS', 'STAR', 'SEMICOLON', 'COLON', 'COMMA', 'DOT', 'SLASH',

        'EQUAL', 'EQUAL_EQUAL', 'BANG', 'BANG_EQUAL',

        'GREATER', 'LESS', 'GREATER_EQUAL', 'LESS_EQUAL',

        'STRING', 'NUMBER',

        'IDENTIFIER',

        'AND', 'CLASS', 'ELSE', 'FALSE', 'FOR', 'FUN', 'IF',
        'NIL', 'OR', 'PRINT', 'RETURN', 'SUPER', 'THIS', 'TRUE',
        'VAR', 'WHILE', 'BREAK',

        'EOF',
    ]
)

class Token:
    def __init__(
        self,
        token_type: TokenType,
        line: int,
        lexeme: str = '',
        literal: str | float = 'null'
    ):
        self.token_type = token_type
        self.line = line
        self.lexeme = lexeme
        self.literal = literal

    def __repr__(self):
        return f"{self.token_type.name} {self.lexeme} {self.literal}"
