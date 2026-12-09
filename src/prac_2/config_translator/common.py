from dataclasses import dataclass
from typing import Union


MIN_INT = -(2**63)
MAX_INT = 2**63 - 1


class ConfigError(Exception):
    """Хранит текст ошибки и координаты ошибки в исходном тексте."""

    def __init__(self, message: str, line: int = 1, column: int = 1):
        """Создает ошибку с описанием и номером строки и позиции."""
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

    def __str__(self) -> str:
        """Возвращает готовое сообщение об ошибке для вывода в stderr."""
        return (
            f"Ошибка: {self.message} "
            f"(строка {self.line}, позиция {self.column})"
        )


@dataclass(frozen=True)
class Token:
    """Представляет один значимый элемент исходного текста."""

    kind: str
    text: str
    line: int
    column: int


@dataclass(frozen=True)
class NumberExpr:
    """AST-узел целочисленного литерала."""

    value: int


@dataclass(frozen=True)
class NameExpr:
    """AST-узел ссылки на объявленную константу."""

    name: str


@dataclass(frozen=True)
class ArrayExpr:
    """AST-узел массива с вложенными значениями или выражениями."""

    items: tuple


@dataclass(frozen=True)
class ExpressionExpr:
    """AST-узел префиксного выражения с оператором и аргументами."""

    operator: str
    operands: tuple


@dataclass(frozen=True)
class Declaration:
    """Связывает имя константы с ее разобранным AST-значением."""

    name: str
    value: object


Value = Union[int, list]
