"""Разбирает исходный текст ассемблера в команды УВМ."""

import re

from .instructions import (
    Instruction,
    LOAD_CONSTANT,
    READ_MEMORY,
    ROTATE_LEFT,
    WRITE_MEMORY,
)
from .constants import (
    CONSTANT_MASK,
    MEMORY_ADDRESS_MASK,
    MINIMUM_VALUE,
    REGISTER_COUNT,
)

REGISTER_MAX = REGISTER_COUNT - 1
CONSTANT_MAX = CONSTANT_MASK
MEMORY_ADDRESS_MAX = MEMORY_ADDRESS_MASK
OPCODES = {
    LOAD_CONSTANT: 13,
    READ_MEMORY: 59,
    WRITE_MEMORY: 2,
    ROTATE_LEFT: 24,
}

LOAD_PATTERN = re.compile(r"r(\d+)\s*=\s*(\d+)")
READ_PATTERN = re.compile(r"r(\d+)\s*=\s*mem\[(\d+)\]")
WRITE_PATTERN = re.compile(r"mem\[r(\d+)\]\s*=\s*r(\d+)")
ROTATE_PATTERN = re.compile(
    r"r(\d+)\s*=\s*rol\(r(\d+),\s*mem\[r(\d+)\]\)"
)


class AssemblyError(ValueError):
    """Сообщает о синтаксической ошибке или выходе поля за разрядность."""


def parse_source(source: str) -> list[Instruction]:
    """Разбирает непустые строки исходной программы ассемблера."""
    instructions = []
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        try:
            instructions.append(parse_instruction(line))
        except AssemblyError as error:
            raise AssemblyError(f"строка {line_number}: {error}") from error
    return instructions


def parse_instruction(line: str) -> Instruction:
    """Разбирает одну строку и возвращает её промежуточную команду."""
    parsers = (
        (LOAD_PATTERN, parse_load),
        (READ_PATTERN, parse_read),
        (WRITE_PATTERN, parse_write),
        (ROTATE_PATTERN, parse_rotate),
    )
    for pattern, parser in parsers:
        match = pattern.fullmatch(line)
        if match:
            return parser(match)
    raise AssemblyError(f"неизвестная инструкция: {line}")


def parse_load(match: re.Match[str]) -> Instruction:
    """Создаёт команду загрузки константы."""
    register = int(match.group(1))
    constant = int(match.group(2))
    validate_register(register)
    validate_value(constant, CONSTANT_MAX, "константа")
    return Instruction(
        LOAD_CONSTANT, OPCODES[LOAD_CONSTANT], register, constant
    )


def parse_read(match: re.Match[str]) -> Instruction:
    """Создаёт команду чтения из ячейки памяти."""
    register = int(match.group(1))
    address = int(match.group(2))
    validate_register(register)
    validate_value(address, MEMORY_ADDRESS_MAX, "адрес памяти")
    return Instruction(READ_MEMORY, OPCODES[READ_MEMORY], register, address)


def parse_write(match: re.Match[str]) -> Instruction:
    """Создаёт команду записи регистра в память."""
    address_register = int(match.group(1))
    source_register = int(match.group(2))
    validate_register(address_register)
    validate_register(source_register)
    return Instruction(
        WRITE_MEMORY,
        OPCODES[WRITE_MEMORY],
        source_register,
        address_register,
    )


def parse_rotate(match: re.Match[str]) -> Instruction:
    """Создаёт команду циклического сдвига влево."""
    destination = int(match.group(1))
    source = int(match.group(2))
    count_register = int(match.group(3))
    for register in (destination, source, count_register):
        validate_register(register)
    return Instruction(
        ROTATE_LEFT,
        OPCODES[ROTATE_LEFT],
        source,
        count_register,
        destination,
    )


def validate_register(register: int) -> None:
    """Проверяет допустимый адрес одного из 32 регистров."""
    validate_value(register, REGISTER_MAX, "адрес регистра")


def validate_value(value: int, maximum: int, name: str) -> None:
    """Проверяет неотрицательное значение заданной разрядности."""
    if value < MINIMUM_VALUE or value > maximum:
        raise AssemblyError(f"{name} вне допустимого диапазона 0..{maximum}")