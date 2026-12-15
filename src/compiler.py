"""Parse and evaluate the educational configuration language."""
import operator
from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import VisitError

PARSER = Lark.open(str(Path(__file__).with_name("grammar.lark")),
                   parser="lalr", maybe_placeholders=False)
OPERATORS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def numeric(value):
    """Require a numeric operand."""
    if not isinstance(value, (int, float)):
        raise ValueError("Ожидалось число")
    return value


class Evaluator(Transformer):
    """Evaluate parse-tree nodes in declaration order."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, items):
        return float(items[0])

    def integer(self, items):
        return int(items[0])

    def string(self, items):
        return str(items[0])[1:-1]

    def pair(self, items):
        return str(items[0]), items[1]

    def dictionary(self, items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Повтор ключа: {key}")
            result[key] = value
        return result

    def declaration(self, items):
        name, value = items
        if name in self.constants:
            raise ValueError(f"Повтор константы: {name}")
        self.constants[str(name)] = value
        return None

    def reference(self, items):
        name = str(items[0])
        if name not in self.constants:
            raise ValueError(f"Неизвестная константа: {name}")
        return self.constants[name]

    def binary(self, items):
        op, left, right = items
        return OPERATORS[str(op)](numeric(left), numeric(right))

    def minimum(self, items):
        return min(map(numeric, items))

    def modulo(self, items):
        return numeric(items[0]) % numeric(items[1])

    def expression(self, items):
        return items[0]

    def start(self, items):
        return next((item for item in items if item is not None),
                    self.constants)


def compile_config(source):
    """Return the evaluated configuration or raise a diagnostic error."""
    try:
        return Evaluator().transform(PARSER.parse(source))
    except VisitError as error:
        raise ValueError(str(error.orig_exc)) from error
