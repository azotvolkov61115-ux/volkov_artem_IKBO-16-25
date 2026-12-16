"""Кодирует промежуточные команды в машинные слова УВМ."""

from .instructions import (
    Instruction,
    LOAD_CONSTANT,
    READ_MEMORY,
    ROTATE_LEFT,
    WRITE_MEMORY,
)

WORD_SIZE_BYTES = 5
FIELD_B_SHIFT = 6
FIELD_C_SHIFT = 11
FIELD_D_SHIFT = 16


def encode_instruction(instruction: Instruction) -> bytes:
    """Кодирует одну команду в 5 байт little-endian."""
    word = instruction.a | (instruction.b << FIELD_B_SHIFT)
    word |= instruction.c << FIELD_C_SHIFT
    if instruction.operation == ROTATE_LEFT:
        word |= (instruction.d or 0) << FIELD_D_SHIFT
    elif instruction.operation not in (
        LOAD_CONSTANT,
        READ_MEMORY,
        WRITE_MEMORY,
    ):
        raise ValueError(f"неизвестная команда: {instruction.operation}")
    return word.to_bytes(WORD_SIZE_BYTES, byteorder="little")


def encode_program(instructions: list[Instruction]) -> bytes:
    """Кодирует все команды программы подряд."""
    return b"".join(encode_instruction(item) for item in instructions)