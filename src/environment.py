# // --- start AI code ---
from olympus_error import OlympusRuntimeError


class Environment:
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name, value):
        if name.lexeme in self.values:
            raise OlympusRuntimeError(
                f"[line {name.line}] Sorry, that variable already exists."
            )

        self.values[name.lexeme] = value

    def get(self, name):
        if name.lexeme in self.values:
            return self.values[name.lexeme]

        if self.enclosing is not None:
            return self.enclosing.get(name)

        raise OlympusRuntimeError(
            f"[line {name.line}] Undefined variable '{name.lexeme}'."
        )

    def assign(self, name, value):
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return

        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return

        raise OlympusRuntimeError(
            f"[line {name.line}] Undefined variable '{name.lexeme}'."
        )

# // --- end AI code ---
