from app.token import TokenType, Token
from app.expr import *
from app.stmt import  *
from app.errors import compile_error


class ParseError(Exception):
    def __init__(self, msg):
        super().__init__(msg)

    @staticmethod
    def error(parser, token: Token, msg: str):
        parser.had_error = True
        compile_error(token, msg)
        return ParseError(msg)

class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.current = 0
        self.had_error = False

    def is_at_end(self):
        return self.peek().token_type == TokenType.EOF

    def check(self, token_type: TokenType) -> bool:
        if self.is_at_end():
            return False
        return self.peek().token_type == token_type

    def advance(self):
        if not self.is_at_end():
            self.current += 1

    def previous(self):
        return self.tokens[self.current - 1]

    def peek(self):
        return self.tokens[self.current]

    def match(self, *token_types) -> bool:
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def parse(self):
        statements = []
        while (not self.is_at_end()):
            statements.append(self.declaration())
        return statements

    def declaration(self):
        try:
            if (self.match(TokenType.CLASS)):
                return self.class_declaration()
            if (self.match(TokenType.FUN)):
                return self.function_declaration("function")
            if (self.match(TokenType.VAR)):
                return self.variable_declaration_statement()
            return self.statement()
        except ParseError:
            self.synchronize()
            return None

    def class_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect class name.")

        superclass = None
        if (self.match(TokenType.LESS)):
            self.consume(TokenType.IDENTIFIER, "Expect superclass name.")
            superclass = Variable(self.previous())

        self.consume(TokenType.LEFT_BRACE, "Expect '{' before class body.")
        methods = []
        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            methods.append(self.function_declaration("method"))
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after class body.")
        return ClassStmt(name, superclass, methods)

    def function_declaration(self, kind):
        name = self.consume(TokenType.IDENTIFIER, f"Expect {kind} name.")
        self.consume(TokenType.LEFT_PAREN, f"Expect '(' after {kind} name.")
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            parameters.append(self.consume(TokenType.IDENTIFIER, "Expect parameter name."))
            while self.match(TokenType.COMMA):
                if len(parameters) >= 255:
                    ParseError.error(self.peek(), "Can't have more than 255 parameters.")
                parameters.append(self.consume(TokenType.IDENTIFIER, "Expect parameter name."))
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after parameters.")

        self.consume(TokenType.LEFT_BRACE, f"Expect '{{' before {kind} body.")
        body = self.block_statement()
        return FunctionStmt(name, parameters, body)

    def variable_declaration_statement(self):
        var_name = self.consume(TokenType.IDENTIFIER, "Expect variable name.")
        initializer = None
        if self.match(TokenType.EQUAL):
            initializer = self.expression()

        self.consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")
        return VarStmt(var_name, initializer)

    def statement(self):
        if (self.match(TokenType.FOR)):
            return self.for_statement()
        if (self.match(TokenType.IF)):
            return self.if_statement()
        if (self.match(TokenType.PRINT)):
            return self.print_statement()
        if (self.match(TokenType.RETURN)):
            return self.return_statement()
        if (self.match(TokenType.WHILE)):
            return self.while_statement()
        if (self.match(TokenType.BREAK)):
            return self.break_statement()
        if (self.match(TokenType.LEFT_BRACE)):
            return BlockStmt(self.block_statement())
        return self.expression_statement()

    def for_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'for'.")
        # initializer
        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif (self.match(TokenType.VAR)):
            initializer = self.variable_declaration_statement()
        else:
            initializer = self.expression_statement()

        # condition
        condition = None
        if (not self.check(TokenType.SEMICOLON)):
            condition = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after loop condition.")

        # end of body expression
        increment = None
        if (not self.check(TokenType.RIGHT_PAREN)):
            increment = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after for clauses.")

        # loop body
        body = self.statement()

        # desugar for loop into while loop and some statements

        if (increment is not None):
            body = BlockStmt([body, increment])

        if (condition is None):
            condition = Literal(True)

        body = WhileStmt(condition, body)

        if initializer is not None:
            body = BlockStmt([initializer, body])

        return body


    def if_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after if condition.")

        then_branch = self.statement()
        else_branch = None

        if (self.match(TokenType.ELSE)):
            else_branch = self.statement()

        return IfStmt(condition, then_branch, else_branch)

    def print_statement(self):
        expr = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
        return PrintStmt(expr)

    def return_statement(self):
        keyword = self.previous()
        value = None
        if (not self.check(TokenType.SEMICOLON)):
            value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after return value.")
        return ReturnStmt(keyword, value)

    def while_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after condition.")
        body = self.statement()
        return WhileStmt(condition, body)

    def break_statement(self):
        keyword = self.previous()
        self.consume(TokenType.SEMICOLON, "Expect ';' after break.")
        return BreakStmt(keyword)

    def expression_statement(self):
        expr = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after expression.")
        return ExprStmt(expr)

    def block_statement(self):
        statements = []
        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            statements.append(self.declaration())
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    def expression(self):
        return self.assignment()

    def assignment(self):
        expr = self.or_()

        if self.match(TokenType.EQUAL):
            equals = self.previous()
            rvalue = self.assignment()

            if isinstance(expr, Variable):
                name = expr.name
                return Assign(name, rvalue)
            elif isinstance(expr, Get):
                return Set(expr.obj, expr.name, rvalue)
            ParseError.error(self, equals, "Invalid assignment target.")

        return expr

    def or_(self):
        expr = self.and_()
        while (self.match(TokenType.OR)):
            op = self.previous()
            right = self.and_()
            expr = Logical(expr, op, right)
        return expr

    def and_(self):
        expr = self.equality()
        while (self.match(TokenType.AND)):
            op = self.previous()
            right = self.equality()
            expr = Logical(expr, op, right)
        return expr


    def equality(self):
        expr = self.comparison()
        while self.match(
            TokenType.BANG_EQUAL,
            TokenType.EQUAL_EQUAL
        ):
            op = self.previous()
            right = self.comparison()
            expr = Binary(expr, op, right)
        return expr

    def comparison(self):
        expr = self.term()
        while self.match(
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
            TokenType.LESS,
            TokenType.LESS_EQUAL
        ):
            op = self.previous()
            right = self.term()
            expr = Binary(expr, op, right)
        return expr


    def term(self):
        expr = self.factor()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            op = self.previous()
            right = self.factor()
            expr = Binary(expr, op, right)

        return expr

    def factor(self):
        expr = self.unary()
        while self.match(TokenType.SLASH, TokenType.STAR):
            op = self.previous()
            right = self.unary()
            expr = Binary(expr, op, right)

        return expr

    def unary(self):
        if self.match(TokenType.BANG, TokenType.MINUS):
            op = self.previous()
            right = self.unary()
            return Unary(op, right)

        return self.call()

    def call(self):
        expr = self.primary()

        while (True):
            if self.match(TokenType.LEFT_PAREN):
                expr = self.finish_call(expr)
            elif self.match(TokenType.DOT):
                name = self.consume(TokenType.IDENTIFIER, "Expect property name after '.'.")
                expr = Get(expr, name)
            else:
                break
        return expr

    def finish_call(self, callee: Expr):
        arguments = []
        if not self.check(TokenType.RIGHT_PAREN):
            arguments.append(self.expression())
            while self.match(TokenType.COMMA):
                if len(arguments) >= 255: # not strictly necessary, check book to understand why
                    ParseError.error(self, self.peek(), "Can't have more than 255 arguments.")
                arguments.append(self.expression())
        closing_paren = self.consume(TokenType.RIGHT_PAREN, "Expect ')' after arguments.")
        return Call(callee, closing_paren, arguments)

    def primary(self):
        if self.match(TokenType.FALSE):
            return Literal(False)
        if self.match(TokenType.TRUE):
            return Literal(True)
        if self.match(TokenType.NIL):
            return Literal(None)
        if self.match(TokenType.NUMBER, TokenType.STRING):
            return Literal(self.previous().literal)
        if self.match(TokenType.LEFT_PAREN):
            expr = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "Expect ')' after expression.")
            return Grouping(expr)
        if self.match(TokenType.SUPER):
            keyword = self.previous()
            self.consume(TokenType.DOT, "Expect '.' after 'super'.")
            method = self.consume(TokenType.IDENTIFIER, "Expect superclass method name.")
            return Super(keyword, method)
        if self.match(TokenType.THIS):
            return This(self.previous())
        if self.match(TokenType.IDENTIFIER):
            return Variable(self.previous())
        raise ParseError.error(self, self.peek(), "Expect expression.")

    def consume(self, token_type, error_msg):
        if self.check(token_type):
            token = self.peek()
            self.advance()
            return token

        raise ParseError.error(self, self.peek(), error_msg)

    def synchronize(self):
        self.advance()
        while not self.is_at_end():
            if (self.previous().token_type == TokenType.SEMICOLON):
                return
            if (
                self.peek().token_type in {
                    TokenType.CLASS,
                    TokenType.FUN,
                    TokenType.VAR,
                    TokenType.FOR,
                    TokenType.IF,
                    TokenType.WHILE,
                    TokenType.PRINT,
                    TokenType.RETURN
                    }
                ):
                return
            self.advance() # discard tokens
