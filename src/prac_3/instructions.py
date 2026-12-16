"""Промежуточное представление команд учебной виртуальной машины."""

from dataclasses import dataclass


LOAD_CONSTANT = "load_constant"
READ_MEMORY = "read_memory"
WRITE_MEMORY = "write_memory"
ROTATE_LEFT = "rotate_left"


@dataclass(frozen=True)
class Instruction:
    """Хранит код операции и числовые поля A, B, C и D."""

    operation: str
    a: int
    b: int
    c: int
    d: int | None = None