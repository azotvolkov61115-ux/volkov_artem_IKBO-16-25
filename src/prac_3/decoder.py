"""Декодирует машинные слова УВМ в промежуточные команды."""

from .constants import (
    CONSTANT_MASK,
    FIELD_B_SHIFT,
    FIELD_C_SHIFT,
    FIELD_D_SHIFT,
    MEMORY_ADDRESS_MASK,
    MINIMUM_VALUE,
    OPCODE_MASK,
    REGISTER_MASK,
    WORD_SIZE_BYTES,
)
from .instructions import (
    Instruction,
    LOAD_CONSTANT,
    READ_MEMORY,
    ROTATE_LEFT,
    WRITE_MEMORY,
)

OPERATION_BY_OPCODE = {
    13: LOAD_CONSTANT,
    59: READ_MEMORY,
    2: WRITE_MEMORY,
    24: ROTATE_LEFT,
}


def decode_program(machine_code: bytes) -> list[Instruction]:
    """Декодирует последовательность слов команд."""
    if len(machine_code) % WORD_SIZE_BYTES != MINIMUM_VALUE:
        raise ValueError("размер машинного файла не кратен 5 байтам")
    return [
        decode_instruction(machine_code[offset : offset + WORD_SIZE_BYTES])
        for offset in range(0, len(machine_code), WORD_SIZE_BYTES)
    ]


def decode_instruction(encoded: bytes) -> Instruction:
    """Декодирует одно пятибайтное слово little-endian."""
    if len(encoded) != WORD_SIZE_BYTES:
        raise ValueError("машинная команда должна занимать 5 байт")
    word = int.from_bytes(encoded, byteorder="little")
    opcode = word & OPCODE_MASK
    operation = OPERATION_BY_OPCODE.get(opcode)
    if operation is None:
        raise ValueError(f"неизвестный код операции: {opcode}")
    return build_instruction(operation, opcode, word)


def build_instruction(operation: str, opcode: int, word: int) -> Instruction:
    """Извлекает поля для известного кода операции."""
    register_b = (word >> FIELD_B_SHIFT) & REGISTER_MASK
    field_c = word >> FIELD_C_SHIFT
    if operation == LOAD_CONSTANT:
        return Instruction(
            operation, opcode, register_b, field_c & CONSTANT_MASK
        )
    if operation == READ_MEMORY:
        return Instruction(
            operation, opcode, register_b, field_c & MEMORY_ADDRESS_MASK
        )
    register_c = field_c & REGISTER_MASK
    if operation == ROTATE_LEFT:
        register_d = (word >> FIELD_D_SHIFT) & REGISTER_MASK
        return Instruction(
            operation, opcode, register_b, register_c, register_d
        )
    return Instruction(operation, opcode, register_b, register_c)