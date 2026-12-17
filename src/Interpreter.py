# // --- start AI code ---

import sys

from environment import Environment
from expr import (
    Assign, Binary, Call, Grouping, Literal, Logical, Unary, Variable,
)
from olympus_error import OlympusRuntimeError
from olympus_function import NativeFunction, OfferSignal, OlympusFunction
from olympus_token import Token
from stmt import (
    Block, Expression, Function, If, Print, Return, Var, While,
)
from token_type import TokenType


class Interpreter:
    def __init__(self):
        self.environment = Environment()

        self.environment.define(
            Token(TokenType.IDENTIFIER, "essence", None, 0),
            NativeFunction("essence", 1, self.essence),
        )

    def essence(self, value):
        if value is None:
            return "void"

        if isinstance(value, bool):
            return "boolean"

        if isinstance(value, (int, float)):
            return "number"

        if isinstance(value, str):
            return "string"

        return "ritual"

    def interpret(self, statements):
        try:
            for statement in statements:
                self.execute(statement)
        except OlympusRuntimeError as error:
            print(f"Runtime error: {error}", file=sys.stderr)
            return False

        return True

    def execute(self, statement):
        if isinstance(statement, Print):
            value = self.evaluate(statement.expression)
            print(self.stringify(value))
            return

        if isinstance(statement, Expression):
            self.evaluate(statement.expression)
            return

        if isinstance(statement, Var):
            value = None
            if statement.initializer is not None:
                value = self.evaluate(statement.initializer)

            self.environment.define(statement.name, value)
            return

        if isinstance(statement, Function):
            function = OlympusFunction(statement, self.environment)
            self.environment.define(statement.name, function)
            return

        if isinstance(statement, Return):
            value = None
            if statement.value is not None:
                value = self.evaluate(statement.value)

            raise OfferSignal(value)

        if isinstance(statement, If):
            if self.is_truthy(self.evaluate(statement.condition)):
                self.execute(statement.then_branch)
            elif statement.else_branch is not None:
                self.execute(statement.else_branch)
            return

        if isinstance(statement, While):
            while self.is_truthy(self.evaluate(statement.condition)):
                self.execute(statement.body)
            return

        if isinstance(statement, Block):
            self.execute_block(
                statement.statements, Environment(self.environment)
            )
            return

        raise OlympusRuntimeError("Unknown statement.")

    def execute_block(self, statements, environment):
        previous = self.environment

        try:
            self.environment = environment

            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    def evaluate(self, expression):
        if isinstance(expression, Literal):
            return expression.value

        if isinstance(expression, Grouping):
            return self.evaluate(expression.expression)

        if isinstance(expression, Logical):
            left = self.evaluate(expression.left)

            if expression.operator.token_type == TokenType.EITHER:
                if self.is_truthy(left):
                    return left
            elif not self.is_truthy(left):
                return left

            return self.evaluate(expression.right)

        if isinstance(expression, Call):
            callee = self.evaluate(expression.callee)
            arguments = [
                self.evaluate(argument) for argument in expression.arguments
            ]

            if not isinstance(callee, (OlympusFunction, NativeFunction)):
                raise OlympusRuntimeError(
                    f"[line {expression.paren.line}] Can only call rituals."
                )

            if len(arguments) != callee.arity():
                raise OlympusRuntimeError(
                    f"[line {expression.paren.line}] Expected "
                    f"{callee.arity()} arguments but got {len(arguments)}."
                )

            return callee.call(self, arguments)

        if isinstance(expression, Variable):
            return self.environment.get(expression.name)

        if isinstance(expression, Assign):
            value = self.evaluate(expression.value)
            self.environment.assign(expression.name, value)
            return value

        if isinstance(expression, Unary):
            right = self.evaluate(expression.right)

            if expression.operator.token_type == TokenType.MINUS:
                return -self.as_number(right)

            if expression.operator.token_type == TokenType.BANG:
                return not self.is_truthy(right)

        if isinstance(expression, Binary):
            left = self.evaluate(expression.left)
            right = self.evaluate(expression.right)
            operator = expression.operator.token_type

            if operator == TokenType.PLUS:
                if isinstance(left, str) or isinstance(right, str):
                    return self.stringify(left) + self.stringify(right)

                return self.as_number(left) + self.as_number(right)

            if operator == TokenType.MINUS:
                return self.as_number(left) - self.as_number(right)

            if operator == TokenType.STAR:
                return self.as_number(left) * self.as_number(right)

            if operator == TokenType.SLASH:
                divisor = self.as_number(right)

                if divisor == 0:
                    raise OlympusRuntimeError("Division by zero.")

                return self.as_number(left) / divisor

            if operator == TokenType.PERCENT:
                divisor = self.as_number(right)

                if divisor == 0:
                    raise OlympusRuntimeError("Remainder by zero.")

                return self.as_number(left) % divisor

            if operator == TokenType.GREATER:
                return self.as_number(left) > self.as_number(right)

            if operator == TokenType.GREATER_EQUAL:
                return self.as_number(left) >= self.as_number(right)

            if operator == TokenType.LESS:
                return self.as_number(left) < self.as_number(right)

            if operator == TokenType.LESS_EQUAL:
                return self.as_number(left) <= self.as_number(right)

            if operator == TokenType.EQUAL_EQUAL:
                return self.are_equal(left, right)

            if operator == TokenType.BANG_EQUAL:
                return not self.are_equal(left, right)

        raise OlympusRuntimeError("Unknown expression.")

    def as_number(self, value):
        if isinstance(value, bool):
            return 1 if value else 0

        if isinstance(value, (int, float)):
            return value

        raise OlympusRuntimeError("Operand must be a number.")

    def is_truthy(self, value):
        if isinstance(value, bool):
            return value

        if isinstance(value, (int, float)):
            return value != 0

        return bool(value)

    def are_equal(self, left, right):
        numeric_types = (bool, int, float)

        if isinstance(left, numeric_types) and isinstance(right, numeric_types):
            return self.as_number(left) == self.as_number(right)

        return left == right

    def stringify(self, value):
        if value is None:
            return "void"

        if value is True:
            return "true"

        if value is False:
            return "false"

        if isinstance(value, float) and value.is_integer():
            return str(int(value))

        return str(value)


# // --- end AI code ---