# // --- start AI code ---
from environment import Environment


class OfferSignal(Exception):
    def __init__(self, value):
        self.value = value


class OlympusFunction:
    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments):
        environment = Environment(self.closure)

        for param, argument in zip(self.declaration.params, arguments):
            environment.define(param, argument)

        try:
            interpreter.execute_block(self.declaration.body, environment)
        except OfferSignal as offer:
            return offer.value

        return None

    def __str__(self):
        return f"<ritual {self.declaration.name.lexeme}>"


class NativeFunction:
    def __init__(self, name, arity, function):
        self.name = name
        self.arity_count = arity
        self.function = function

    def arity(self):
        return self.arity_count

    def call(self, interpreter, arguments):
        return self.function(*arguments)

    def __str__(self):
        return f"<built-in ritual {self.name}>"

# // --- end AI code ---
