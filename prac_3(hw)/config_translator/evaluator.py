from common import (
    ArrayExpr, ConfigError, ExpressionExpr, MAX_INT, MIN_INT,
    NameExpr, NumberExpr, Value,
)


class Evaluator:
    """Вычисляет AST-узлы и хранит ранее объявленные константы."""

    def __init__(self):
        """Создает пустой словарь вычисленных констант."""
        self.constants: dict[str, Value] = {}

    def evaluate(self, declarations) -> dict[str, Value]:
        """Последовательно вычисляет объявления и возвращает словарь констант."""
        for declaration in declarations:
            if declaration.name in self.constants:
                raise ConfigError(
                    f"повторное объявление константы {declaration.name}",
                )
            self.constants[declaration.name] = self.evaluate_value(declaration.value)
        return dict(self.constants)

    def evaluate_value(self, value) -> Value:
        """Рекурсивно вычисляет узел числа, имени, массива или выражения."""
        if isinstance(value, NumberExpr):
            return value.value
        if isinstance(value, NameExpr):
            if value.name not in self.constants:
                raise ConfigError(f"неизвестная константа {value.name}")
            return self.constants[value.name]
        if isinstance(value, ArrayExpr):
            return [self.evaluate_value(item) for item in value.items]
        if isinstance(value, ExpressionExpr):
            return self.evaluate_expression(value)
        raise ConfigError("неподдерживаемое значение")

    def evaluate_expression(self, expression: ExpressionExpr) -> Value:
        """Проверяет и выполняет сложение, len(), sort() или сообщает ошибку."""
        if expression.operator == "+":
            if len(expression.operands) != 2:
                raise ConfigError("операция сложения требует ровно два аргумента")
            left = self.evaluate_value(expression.operands[0])
            right = self.evaluate_value(expression.operands[1])
            if not isinstance(left, int) or not isinstance(right, int):
                raise ConfigError("сложение несовместимых типов")
            result = left + right
            if result < MIN_INT or result > MAX_INT:
                raise ConfigError("переполнение целого числа")
            return result

        if expression.operator == "len":
            if len(expression.operands) != 1:
                raise ConfigError("len() требует ровно один аргумент")
            value = self.evaluate_value(expression.operands[0])
            if not isinstance(value, list):
                raise ConfigError("len() применён к неподдерживаемому типу")
            return len(value)

        if expression.operator == "sort":
            if len(expression.operands) != 1:
                raise ConfigError("sort() требует ровно один аргумент")
            value = self.evaluate_value(expression.operands[0])
            if not isinstance(value, list):
                raise ConfigError("sort() применён к неподдерживаемому типу")
            if not all(isinstance(item, int) for item in value):
                raise ConfigError("sort() поддерживает только массивы чисел")
            return sorted(value)

        raise ConfigError(f"неизвестная операция {expression.operator}")
