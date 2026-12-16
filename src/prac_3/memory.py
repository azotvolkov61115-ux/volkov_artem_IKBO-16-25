"""Содержит регистры и разреженную память данных УВМ."""

from dataclasses import dataclass, field

from .constants import REGISTER_COUNT


@dataclass
class MachineState:
    """Хранит 32 регистра и ячейки памяти данных."""

    registers: list[int] = field(
        default_factory=lambda: [0] * REGISTER_COUNT
    )
    data_memory: dict[int, int] = field(default_factory=dict)

    def read_memory(self, address: int) -> int:
        """Читает память, возвращая ноль для незаписанного адреса."""
        return self.data_memory.get(address, 0)

    def write_memory(self, address: int, value: int) -> None:
        """Записывает значение в память данных."""
        self.data_memory[address] = value