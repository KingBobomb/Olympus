# // --- start AI code ---
from expr import (
    Assign, Binary, Call, Grouping, Literal, Logical, Unary, Variable,
)
from stmt import (
    Block, Expression, Function, If, Print, Return, Var, While,
)
from token_type import TokenType


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.errors = []
        self.function_depth = 0

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def is_at_end(self):
        return self.peek().token_type == TokenType.EOF

    def advance(self):
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def check(self, token_type):
        return self.peek().token_type == token_type

    def match(self, *token_types):
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def error(self, token, message):
        location = (
            "at end" if token.token_type == TokenType.EOF
            else f"at {token.lexeme!r}"
        )
        return ParseError(
            f"[line {token.line}] Error {location}: {message}"
        )

    def consume(self, token_type, message):
        if self.check(token_type):
            return self.advance()
        raise self.error(self.peek(), message)
    
    def parse(self):
        statements = []

        while not self.is_at_end():
            statement = self.declaration()

            if statement is not None:
                statements.append(statement)

        return statements

    def parse_expression(self):
        expression = self.expression()

        if not self.is_at_end():
            raise self.error(
                self.peek(), "Unexpected token after expression."
            )

        return expression

    def declaration(self):
        try:
            if self.match(TokenType.RITUAL):
                return self.function_declaration()

            if self.match(TokenType.FORGE):
                return self.var_declaration()

            return self.statement()
        except ParseError as error:
            self.errors.append(error)
            self.synchronize()
            return None

    def function_declaration(self):
        name = self.consume(
            TokenType.IDENTIFIER, "Expected ritual name after 'ritual'."
        )
        self.consume(
            TokenType.LEFT_PAREN, "Expected '(' after ritual name."
        )

        params = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                param = self.consume(
                    TokenType.IDENTIFIER, "Expected parameter name."
                )

                if any(p.lexeme == param.lexeme for p in params):
                    self.errors.append(
                        self.error(param, "Duplicate parameter name.")
                    )

                params.append(param)

                if not self.match(TokenType.COMMA):
                    break

        self.consume(
            TokenType.RIGHT_PAREN, "Expected ')' after parameters."
        )
        self.consume(
            TokenType.LEFT_BRACE, "Expected '{' before ritual body."
        )

        self.function_depth += 1
        try:
            body = self.block()
        finally:
            self.function_depth -= 1

        return Function(name, params, body)

    def var_declaration(self):
        name = self.consume(
            TokenType.IDENTIFIER, "Expected variable name after 'forge'."
        )

        initializer = None
        if self.match(TokenType.EQUAL):
            initializer = self.expression()

        self.consume(
            TokenType.SEMICOLON, "Expected ';' after variable declaration."
        )
        return Var(name, initializer)

    def statement(self):
        if self.match(TokenType.FATE):
            return self.if_statement()

        if self.match(TokenType.CYCLE):
            return self.while_statement()

        if self.match(TokenType.LABOR):
            return self.for_statement()

        if self.match(TokenType.PROCLAIM):
            return self.print_statement()

        if self.match(TokenType.OFFER):
            return self.return_statement()

        if self.match(TokenType.LEFT_BRACE):
            return Block(self.block())

        if self.check(TokenType.RIGHT_BRACE):
            raise self.error(self.peek(), "Unmatched '}'.")

        if self.check(TokenType.OTHERWISE):
            raise self.error(
                self.peek(), "Found 'otherwise' without a 'fate' before it."
            )

        return self.expression_statement()

    def body_statement(self, keyword):
        if self.check(TokenType.FORGE):
            raise self.error(
                self.peek(),
                f"A variable declaration can't be the body of '{keyword}'. "
                "Put it inside { }.",
            )

        return self.statement()

    def if_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'fate'.")
        condition = self.expression()
        self.consume(
            TokenType.RIGHT_PAREN, "Expected ')' after fate condition."
        )

        then_branch = self.body_statement("fate")
        else_branch = None

        if self.match(TokenType.OTHERWISE):
            else_branch = self.body_statement("otherwise")

        return If(condition, then_branch, else_branch)

    def while_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'cycle'.")
        condition = self.expression()
        self.consume(
            TokenType.RIGHT_PAREN, "Expected ')' after cycle condition."
        )

        body = self.body_statement("cycle")
        return While(condition, body)

    def for_statement(self):
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'labor'.")

        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.FORGE):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()

        condition = None
        if not self.check(TokenType.SEMICOLON):
            condition = self.expression()
        self.consume(
            TokenType.SEMICOLON, "Expected ';' after labor condition."
        )

        increment = None
        if not self.check(TokenType.RIGHT_PAREN):
            increment = self.expression()
        self.consume(
            TokenType.RIGHT_PAREN, "Expected ')' after labor clauses."
        )

        body = self.body_statement("labor")

        if increment is not None:
            body = Block([body, Expression(increment)])

        if condition is None:
            condition = Literal(True)
        body = While(condition, body)

        if initializer is not None:
            body = Block([initializer, body])

        return body

    def block(self):
        statements = []

        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end():
            statement = self.declaration()

            if statement is not None:
                statements.append(statement)

        self.consume(TokenType.RIGHT_BRACE, "Expected '}' after block.")
        return statements

    def return_statement(self):
        keyword = self.previous()

        if self.function_depth == 0:
            raise self.error(keyword, "Can't use 'offer' outside a ritual.")

        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.expression()

        self.consume(TokenType.SEMICOLON, "Expected ';' after offer value.")
        return Return(keyword, value)

    def print_statement(self):
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expected ';' after value.")
        return Print(value)

    def expression_statement(self):
        expression = self.expression()
        self.consume(
            TokenType.SEMICOLON, "Expected ';' after expression."
        )
        return Expression(expression)

    def synchronize(self):
        self.advance()

        while not self.is_at_end():
            if self.previous().token_type == TokenType.SEMICOLON:
                return

            if self.peek().token_type in (
                TokenType.FORGE,
                TokenType.PROCLAIM,
                TokenType.FATE,
                TokenType.CYCLE,
                TokenType.LABOR,
                TokenType.RITUAL,
                TokenType.OFFER,
            ):
                return

            self.advance()

    def expression(self):
        return self.assignment()

    def assignment(self):
        expression = self.or_expression()

        if self.match(TokenType.EQUAL):
            equals = self.previous()
            value = self.assignment()

            if isinstance(expression, Variable):
                return Assign(expression.name, value)

            self.errors.append(
                self.error(equals, "Invalid assignment target.")
            )

        return expression

    def or_expression(self):
        expression = self.and_expression()

        while self.match(TokenType.EITHER):
            operator = self.previous()
            right = self.and_expression()
            expression = Logical(expression, operator, right)

        return expression

    def and_expression(self):
        expression = self.equality()

        while self.match(TokenType.ALLIED):
            operator = self.previous()
            right = self.equality()
            expression = Logical(expression, operator, right)

        return expression

    def equality(self):
        expression = self.comparison()

        while self.match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator = self.previous()
            right = self.comparison()
            expression = Binary(expression, operator, right)

        return expression

    def comparison(self):
        expression = self.term()

        while self.match(
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
            TokenType.LESS,
            TokenType.LESS_EQUAL,
        ):
            operator = self.previous()
            right = self.term()
            expression = Binary(expression, operator, right)

        return expression

    def term(self):
        expression = self.factor()

        while self.match(TokenType.MINUS, TokenType.PLUS):
            operator = self.previous()
            right = self.factor()
            expression = Binary(expression, operator, right)

        return expression

    def factor(self):
        expression = self.unary()

        while self.match(
            TokenType.SLASH, TokenType.STAR, TokenType.PERCENT
        ):
            operator = self.previous()
            right = self.unary()
            expression = Binary(expression, operator, right)

        return expression

    def unary(self):
        if self.match(TokenType.BANG, TokenType.MINUS):
            operator = self.previous()
            right = self.unary()
            return Unary(operator, right)

        return self.call()

    def call(self):
        expression = self.primary()

        while self.match(TokenType.LEFT_PAREN):
            expression = self.finish_call(expression)

        return expression

    def finish_call(self, callee):
        arguments = []

        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                arguments.append(self.expression())

                if not self.match(TokenType.COMMA):
                    break

        paren = self.consume(
            TokenType.RIGHT_PAREN, "Expected ')' after arguments."
        )
        return Call(callee, paren, arguments)

    def primary(self):
        if self.match(TokenType.FALSE):
            return Literal(False)

        if self.match(TokenType.TRUE):
            return Literal(True)

        if self.match(TokenType.VOID):
            return Literal(None)

        if self.match(TokenType.NUMBER, TokenType.STRING):
            return Literal(self.previous().literal)

        if self.match(TokenType.IDENTIFIER):
            return Variable(self.previous())

        if self.match(TokenType.LEFT_PAREN):
            expression = self.expression()
            self.consume(
                TokenType.RIGHT_PAREN,
                "Expected ')' after expression.",
            )
            return Grouping(expression)

        raise self.error(self.peek(), "Expected expression.")

# // --- end AI code ---