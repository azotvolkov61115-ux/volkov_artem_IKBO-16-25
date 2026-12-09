try:
    from .common import Value
except ImportError:
    from common import Value


class TomlGenerator:
    """Преобразует вычисленные константы в текстовые строки TOML."""

    def generate(self, constants: dict[str, Value]) -> str:
        """Формирует одну строку TOML для каждой константы."""
        lines = []
        for name, value in constants.items():
            lines.append(f"{name} = {self.format_value(value)}")
        return "\n".join(lines)

    def format_value(self, value: Value) -> str:
        """Рекурсивно форматирует число или вложенный массив для TOML."""
        if isinstance(value, int):
            return str(value)
        if isinstance(value, list):
            return (
                "[" + ", ".join(self.format_value(item) for item in value) + "]"
            )
        raise TypeError(f"unsupported TOML value: {type(value).__name__}")
