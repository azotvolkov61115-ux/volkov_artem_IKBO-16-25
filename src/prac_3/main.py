"""Командная строка ассемблера учебной виртуальной машины."""

import argparse
import sys
from pathlib import Path

from .assembler import AssemblyError, parse_source
from .machine_code import WORD_SIZE_BYTES, encode_program


def format_test_line(instruction, encoded: bytes) -> str:
    """Показывает поля и байты одной команды в тестовом режиме."""
    fields = f"A={instruction.a} B={instruction.b} C={instruction.c}"
    if instruction.d is not None:
        fields += f" D={instruction.d}"
    byte_text = " ".join(f"{byte:02X}" for byte in encoded)
    return f"{fields} -> {byte_text}"


def main() -> int:
    """Читает аргументы CLI и выводит разобранные поля команд."""
    argument_parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    argument_parser.add_argument("source", type=Path)
    argument_parser.add_argument("output", type=Path)
    argument_parser.add_argument("--test", action="store_true")
    arguments = argument_parser.parse_args()
    try:
        source = arguments.source.read_text(encoding="utf-8")
        instructions = parse_source(source)
        machine_code = encode_program(instructions)
        arguments.output.write_bytes(machine_code)
    except (OSError, AssemblyError) as error:
        print(str(error), file=sys.stderr)
        return 1

    if arguments.test:
        for index, instruction in enumerate(instructions):
            start = index * WORD_SIZE_BYTES
            encoded = machine_code[start : start + WORD_SIZE_BYTES]
            print(format_test_line(instruction, encoded))
    print(f"Ассемблировано команд: {len(instructions)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())