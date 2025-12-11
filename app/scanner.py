from app.errors import error
from app.token import TokenType, Token

class Scanner:
    keywords = {
        'and': TokenType.AND,
        'class': TokenType.CLASS,
        'else': TokenType.ELSE,
        'false': TokenType.FALSE,
        'for': TokenType.FOR,
        'fun': TokenType.FUN,
        'if': TokenType.IF,
        'nil': TokenType.NIL,
        'or': TokenType.OR,
        'print': TokenType.PRINT,
        'return': TokenType.RETURN,
        'super': TokenType.SUPER,
        'this': TokenType.THIS,
        'true': TokenType.TRUE,
        'var': TokenType.VAR,
        'while': TokenType.WHILE,
        'break': TokenType.BREAK
    }

    def __init__(self, src: str) -> None:
        self.src = src
        self.start = 0
        self.current = 0
        self.line = 1
        self.tokens = []
        self.had_error = False

    def is_at_end(self) -> bool:
        return self.current >= len(self.src)

    def add_token(self, token_type: TokenType, literal='null'):
        lexeme = self.src[self.start : self.current]
        token = Token(token_type, self.line, lexeme, literal)
        self.tokens.append(token)

    def scan_token(self):
        ch = self.advance()
        if ch == '(':
            self.add_token(TokenType.LEFT_PAREN)
        elif ch == ')':
            self.add_token(TokenType.RIGHT_PAREN)
        elif ch == '{':
            self.add_token(TokenType.LEFT_BRACE)
        elif ch == '}':
            self.add_token(TokenType.RIGHT_BRACE)
        elif ch == '+':
            self.add_token(TokenType.PLUS)
        elif ch == '-':
            self.add_token(TokenType.MINUS)
        elif ch == '*':
            self.add_token(TokenType.STAR)
        elif ch == ';':
            self.add_token(TokenType.SEMICOLON)
        elif ch == ':':
            self.add_token(TokenType.COLON)
        elif ch == ',':
            self.add_token(TokenType.COMMA)
        elif ch == '.':
            self.add_token(TokenType.DOT)
        elif ch == '=':
            if self.match('='):
                self.add_token(TokenType.EQUAL_EQUAL)
            else:
                self.add_token(TokenType.EQUAL)
        elif ch == '!':
            if self.match('='):
                self.add_token(TokenType.BANG_EQUAL)
            else:
                self.add_token(TokenType.BANG)
        elif ch == '<':
            if self.match('='):
                self.add_token(TokenType.LESS_EQUAL)
            else:
                self.add_token(TokenType.LESS)
        elif ch == '>':
            if self.match('='):
                self.add_token(TokenType.GREATER_EQUAL)
            else:
                self.add_token(TokenType.GREATER)
        elif ch == '/':
            if self.match('/'):
                # read the comment until a new line or EOF
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.SLASH)
        elif ch == '"':
            self.string()
        elif self.is_digit(ch):
            self.number()
        elif self.is_alpha(ch):
            self.identifier()
        elif ch == ' ' or ch == '\t' or ch == '\r':
            return
        elif ch == '\n':
            self.line += 1
        else:
            # print(f"[line {self.line}] Error: Unexpected character: {ch}", file=sys.stderr)
            error(self.line, f"Unexpected character: {ch}")
            self.had_error = True

    def match(self, expected):
        if (self.is_at_end()):
            return False
        if self.src[self.current] == expected:
            self.current += 1
            return True
        return False

    def peek(self):
        if (self.is_at_end()):
            return '\0'
        return self.src[self.current]

    def peek_next(self):
        if (self.current + 1 >= len(self.src)):
            return '\0'
        return self.src[self.current + 1]

    def advance(self):
        ch = self.src[self.current]
        self.current += 1
        return ch

    def string(self):
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == '\n':
                self.line += 1
            self.advance()

        if self.is_at_end():
            error(self.line, "Unterminated string.")
            # print(f"[line {self.line}] Error: Unterminated string.", file=sys.stderr)
            self.had_error = True
        else:
            self.advance() # consume closing double-quote
            value_str = self.src[self.start+1 : self.current-1]
            self.add_token(TokenType.STRING, value_str)

    def is_digit(self, ch):
        try:
            d = int(ch)
            return 0 <= d <= 9
        except:
            return False

    def number(self):
        while self.is_digit(self.peek()):
            self.advance()

        if self.peek() == '.' and self.is_digit(self.peek_next()):
            self.advance()
            while self.is_digit(self.peek()):
                self.advance()
        value_double = float(self.src[self.start : self.current])
        self.add_token(TokenType.NUMBER, value_double)

    def is_alpha(self, ch):
        return (
            ord(ch) >= ord('a') and ord(ch) <= ord('z')
        ) or (ord(ch) >= ord('A') and ord(ch) <= ord('Z')
        ) or (ord(ch) == ord('_'))

    def identifier(self):
        while not self.is_at_end() and (self.is_alpha(self.src[self.current]) or self.is_digit(self.src[self.current])):
            self.advance()
        text = self.src[self.start : self.current]
        if text in self.keywords:
            self.add_token(self.keywords[text])
        else:
            self.add_token(TokenType.IDENTIFIER)

    def scan(self):
        while not self.is_at_end():
            self.start = self.current
            self.scan_token()
        self.tokens.append(Token(TokenType.EOF, self.line))
